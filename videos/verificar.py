"""Comprobaciones: `verificar.py datos`, `bases` y `salida <slug>`."""
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from armar import SFX, SLUGS, agrupar, cargar, eventos, retime  # noqa: E402

# El limitador topa en -2 dB; pasar de -1 dB es un chasquido del codificador.
PICO_MAX = -1.0
LUFS = (-12.0, -9.0)  # voz al frente: el usuario la oía muy suave a -14
DURACION = {"v1-bodega": 28.32, "v2-empaque": 45.40, "v3-anuncio": 28.49}


def datos():
    marca, _, _ = cargar("v3-anuncio")
    assert [n.replace(" ", "") for n in marca["numeros"]] == ["3152443105", "3148437455", "3004468536"]
    assert marca["id"] == "106996"

    k = [[1.55, 7.30], [7.70, 25.19]]
    assert retime(1.55, k) == 0 and retime(7.50, k) is None
    assert abs(retime(7.70, k) - 5.75) < 1e-6 and abs(retime(25.19, k) - 23.24) < 1e-6

    for slug in SLUGS:
        _, cfg, words = cargar(slug)
        assert cfg["slug"] == slug
        mudas = cfg.get("silenciar", [])  # una palabra callada puede quedar cortada: no se oye
        partidas = [(b, w["text"]) for seg in cfg["keep"] for b in seg for w in words if w["start"] < b < w["end"]
                    and not any(w["start"] < y and w["end"] > x for x, y in mudas)]
        assert not partidas, (slug, "corte dentro de una palabra", partidas)
        dur = sum(b - a for a, b in cfg["keep"]) + cfg["cola"]
        assert abs(dur - DURACION[slug]) < 1e-6, (slug, dur)
        # cada texto en pantalla cae en un tramo que se conserva
        for x in [cfg["gancho"], *cfg["beats"]]:
            for k in ("de", "a", "tope", "tag"):
                assert k not in x or retime(x[k], cfg["keep"]) is not None, (slug, k, x)
        # sonidos y golpes de cámara: dentro del video, con archivo existente
        ev = eventos(cfg)
        assert ev["sfx"] and all(0 <= c["t"] <= dur and (AQUI / "sfx" / SFX.get(c["nombre"], (c["nombre"],))[0]).exists()
                                 for c in ev["sfx"]), (slug, ev["sfx"])
        assert all(0 <= g["t"] <= dur - cfg["cola"] for g in ev["golpes"]), (slug, ev["golpes"])
        ts = [w["t"] for w in ev["gancho"]]
        assert ts == sorted(ts) and ts[0] >= 0.1 and any(w["hi"] for w in ev["gancho"]), (slug, ev["gancho"])
        grupos = agrupar(words, cfg)
        textos = [p["t"] for g in grupos for p in g["palabras"]]
        assert all(1 <= len(g["palabras"]) <= 3 for g in grupos), slug
        assert all(len(g["palabras"]) == 1 or len(" ".join(p["t"] for p in g["palabras"])) <= 18 for g in grupos), slug
        assert "" not in textos and "Vinergy" not in textos and "Ali." not in textos, (slug, textos)
        assert all(g["de"] < g["a"] for g in grupos) and all(x["a"] <= y["de"] + 1e-6 for x, y in zip(grupos, grupos[1:])), slug
        if slug == "v3-anuncio":
            assert "3.500" in textos and ".500" not in textos
            assert textos[0] == "les", textos[:3]  # "Bueno muchachos" quedó en silencio bajo el FAAAH
            assert [c for c in ev["sfx"] if c["nombre"] == "fah.mp3" and c["t"] == 0], ev["sfx"]
        if slug == "v1-bodega":
            assert "haciendo" not in textos and "138" in textos and "38" not in textos
            assert [b["hasta"] for b in cfg["beats"] if b["tipo"] == "contador"] == [138]
            assert cfg["gancho"]["texto"].startswith("*138 PEDIDOS*")
        if slug == "v2-empaque":
            assert "Binergy" in textos and "Yo," not in textos and "José," in textos


def sondear(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video)],
                       capture_output=True, text=True, check=True)
    return {s["codec_type"]: s for s in json.loads(r.stdout)["streams"]}


def sonoridad(video):
    """(LUFS integrados, pico real dBTP)."""
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vn", "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    resumen = log[log.rindex("Summary:"):]
    return (float(re.search(r"I:\s+(-?[\d.]+) LUFS", resumen)[1]),
            float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", resumen)[1]))


def bases():
    fallos = []
    for slug in SLUGS:
        _, cfg, _ = cargar(slug)
        video = AQUI / "build" / slug / "base.mp4"
        s = sondear(video)
        v, a = s["video"], s["audio"]
        dv, da = float(v["duration"]), float(a["duration"])
        dw = float(sondear(video.with_name("audio.wav"))["audio"]["duration"])  # el audio que va al final
        lufs, pico = sonoridad(video.with_name("audio.wav"))
        print(f"{slug}: {v['width']}x{v['height']} {v['r_frame_rate']} video {dv:.3f}s audio {da:.3f}s {lufs} LUFS pico {pico} wav {dw:.3f}s")
        if not ((v["width"], v["height"], v["r_frame_rate"]) == (1080, 1440, "30/1")
                and abs(dv - sum(b - a_ for a_, b in cfg["keep"])) < 0.1 and abs(dv - da) < 0.05 and abs(dv - dw) < 0.005
                and LUFS[0] <= lufs <= LUFS[1] and pico <= -1.5):
            fallos.append(slug)
    assert not fallos, ("bases fuera de especificación", fallos)


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(c for c in t if c.isalnum())


def escuchar(video):
    """Palabras que Whisper (local) oye en el video."""
    import numpy as np
    from faster_whisper import WhisperModel

    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    modelo = next((Path.home() / ".cache/huggingface/hub/models--Systran--faster-whisper-small/snapshots").iterdir())
    tramos, _ = WhisperModel(str(modelo), device="cpu", compute_type="int8").transcribe(
        np.frombuffer(pcm, np.float32).copy(), language="es", beam_size=5, condition_on_previous_text=False)
    return {norm(p) for t in tramos for p in t.text.split()}


def diferencia(a, corte_a, b, corte_b, t):
    """Diferencia media (0-255) entre dos recortes del mismo instante."""
    import numpy as np

    def cuadro(video, corte):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(video), "-frames:v", "1", "-vf", corte,
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.uint8).astype(np.int16)

    return float(np.abs(cuadro(a, corte_a) - cuadro(b, corte_b)).mean())


def salida(slug):
    marca, cfg, words = cargar(slug)
    final = AQUI / "final" / f"{slug}.mp4"
    assert final.exists(), f"no existe {final}"
    s = sondear(final)
    v, au = s["video"], s["audio"]
    forma = (v["width"], v["height"], v["r_frame_rate"], v["codec_name"], v["pix_fmt"])
    assert forma == (1080, 1920, "30/1", "h264", "yuv420p"), forma
    assert (au["codec_name"], au["sample_rate"]) == ("aac", "48000")
    dur, esperada = float(v["duration"]), sum(b - a for a, b in cfg["keep"]) + cfg["cola"]
    assert abs(dur - esperada) < 0.1, (dur, esperada)
    assert abs(dur - float(au["duration"])) < 0.05, (dur, au["duration"])
    lufs, pico = sonoridad(final)
    print(f"{slug}: {dur:.3f}s {lufs} LUFS pico {pico}")
    assert LUFS[0] <= lufs <= LUFS[1] and pico <= PICO_MAX, (lufs, pico)
    # el video quedó debajo de los textos y sin cambio de color (zona libre de textos a los 2 s)
    dif = diferencia(final, "crop=1080:500:0:800", AQUI / "build" / slug / "base.mp4", "crop=1080:500:0:560", 2.0)
    assert dif < 8, f"la imagen no coincide con base.mp4: diferencia media {dif:.1f}"
    html = (AQUI / "build" / slug / "index.html").read_text()
    assert marca["id"] in html and all(n in html for n in marca["numeros"])
    # retranscribir el audio final: la primera y la última palabra visible siguen ahí
    visibles = [p["t"] for g in agrupar(words, cfg) for p in g["palabras"]]
    oido = escuchar(final)
    assert norm(visibles[0]) in oido and norm(visibles[-1]) in oido, (visibles[0], visibles[-1], sorted(oido))


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "datos":
        datos()
    elif modo == "bases":
        bases()
    elif modo == "salida" and len(sys.argv) > 2:
        salida(sys.argv[2])
    else:
        sys.exit("uso: verificar.py datos | bases | salida <slug>")
    print("OK")
