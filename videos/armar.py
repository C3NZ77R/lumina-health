"""Arma un video de Lumina Health: `armar.py <slug> [--solo-base]`.

Los tiempos de los JSON son segundos del video original.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SLUGS = ("v3-anuncio", "v1-bodega", "v2-empaque")
FPS, ANCHO, ALTO = 30, 1080, 1440
HYPERFRAMES = ["npx", "--offline", "hyperframes@0.8.223"]
# Tope de memoria: un render sin límite congeló este equipo (5,7 GB); así se aborta el proceso y no el sistema.
LIMITE = ["systemd-run", "--user", "--scope", "--quiet", "-p", "MemoryMax=1200M", "-p", "MemorySwapMax=300M",
          "nice", "-n", "10"]
# El codificador AAC por defecto ("twoloop") mete chasquidos de hasta +2,3 dB en este material; "fast" no.
AAC = ["-c:a", "aac", "-aac_coder", "fast", "-b:a", "192k"]
# Efectos (videos/sfx): archivo y segundo donde está su golpe, para que el golpe caiga justo en el evento.
SFX = {"whoosh": ("whoosh.mp3", 0.161), "pop": ("pop.mp3", 0.119), "impact-bass-1": ("impact-bass-1.mp3", 0.073),
       "impact-bass-2": ("impact-bass-2.mp3", 0.361), "sparkle": ("sparkle.mp3", 0.025)}
ANTICIPA = 0.12  # cada elemento entra 0,12 s antes y aterriza en su tiempo
PALABRA = 0.11   # separación entre las palabras del gancho
# Voz: sin retumbe, menos ruido, más presencia y comprimida para que se oiga al frente.
VOZ = ("highpass=f=90,afftdn=nr=14:nf=-42:tn=1,equalizer=f=220:t=q:w=1.2:g=-3,equalizer=f=3200:t=q:w=1:g=4,"
       "equalizer=f=9000:t=h:w=2000:g=2,deesser=i=0.4,acompressor=threshold=-22dB:ratio=3.5:attack=6:release=90:makeup=3")
# Se corta el pico antes de loudnorm: con los picos de la voz comprimida loudnorm no subía de -12,6 LUFS.
PRELIMITE = "aresample=192000,alimiter=limit=0.3:level=false:attack=1:release=40,aresample=48000"
LOUDNORM = "loudnorm=I=-9.5:TP=-1.5:LRA=7"  # sale a -10,5 LUFS después del techo
TECHO = "aresample=192000,alimiter=limit=0.794:level=false:attack=2:release=60,aresample=48000"  # -2 dBFS
# Mezcla final a -3,5 dBFS: con la voz tan limitada, el AAC sube los picos ~1,9 dB y con -2 llegaba a -0,1 dBTP.
TECHO_FINAL = TECHO.replace("limit=0.794", "limit=0.668")
COLOR = ("hqdn3d=1.5:1.5:6:6,scale={w}:{h}:flags=lanczos,cas=strength=0.5,"
         "eq=contrast=1.12:saturation=1.28:gamma=0.98,colorbalance=rs=0.02:bs=-0.03:rh=0.04:bh=-0.04,vignette")


def cargar(slug):
    leer = lambda n: json.loads((AQUI / "datos" / n).read_text())
    return leer("marca.json"), leer(f"{slug}.json"), leer(f"{slug}.words.json")["words"]


def retime(t, keep):
    """Segundo del original -> segundo del final; None si ese instante se cortó."""
    previo = 0.0
    for a, b in keep:
        if a <= t <= b:
            return previo + t - a
        previo += b - a
    return None


def agrupar(words, cfg):
    """Subtítulos en tiempo final: grupos de 1 a 3 palabras."""
    grupos, anterior = [], None
    for w in words:
        texto = cfg["correcciones"].get(f"{w['start']:.2f}", w["text"])
        if not texto or any(de <= w["start"] < a for de, a in cfg["ocultar"]):
            continue
        tramo = next((i for i, (a, b) in enumerate(cfg["keep"]) if a <= w["start"] <= b), None)
        if tramo is None:
            continue
        de = retime(w["start"], cfg["keep"])
        a = retime(min(w["end"], cfg["keep"][tramo][1]), cfg["keep"])
        p = {"t": texto, "de": round(de, 3), "a": round(max(a, de + 0.05), 3)}
        g = grupos[-1]["palabras"] if grupos else None
        if (g is None or len(g) == 3 or g[-1]["t"][-1] in ".,?!" or tramo != anterior
                or de - g[-1]["a"] > 0.4 or len(" ".join([x["t"] for x in g] + [texto])) > 18):
            grupos.append({"palabras": [p], "tramo": tramo})
        else:
            g.append(p)
        anterior = tramo
    for i, g in enumerate(grupos):
        g["de"] = g["palabras"][0]["de"]
        a = g["palabras"][-1]["a"]
        if i + 1 < len(grupos) and grupos[i + 1]["tramo"] == g["tramo"]:
            sig = grupos[i + 1]["palabras"][0]["de"]
            a = sig if sig - a < 0.4 else a  # sin parpadeo entre grupos seguidos (nunca a través de un corte)
        g["a"] = a
    for g in grupos:
        del g["tramo"]
    return grupos


def duracion_video(cfg):
    return sum(round(b * FPS) - round(a * FPS) for a, b in cfg["keep"]) / FPS


def eventos(cfg):
    """Tiempos finales de cada golpe visual, su sonido y su sacudida de cámara (una sola fuente para todo)."""
    f = lambda t: round(retime(t, cfg["keep"]), 3)
    sfx, golpes = [], []
    suena = lambda nombre, t, vol: sfx.append({"nombre": nombre, "t": round(t, 3), "vol": vol})
    golpe = lambda t, amp, temblor=0: golpes.append({"t": round(t, 3), "amp": amp, "temblor": temblor})

    t0, marcada, palabras = f(cfg["gancho"]["de"]) + ANTICIPA, False, []
    for i, w in enumerate(cfg["gancho"]["texto"].split()):
        marcada = marcada or w.startswith("*")
        palabras.append({"txt": w.strip("*"), "hi": marcada, "t": round(t0 + i * PALABRA, 3)})
        marcada = marcada and not w.endswith("*")
    suena("whoosh", t0, 0.4)
    t_hi = next(w["t"] for w in palabras if w["hi"])
    suena("impact-bass-1", t_hi, 0.5)
    golpe(t_hi, 0.09, 14)

    beats = []
    for b in cfg["beats"]:
        b = {k: f(v) if k in ("de", "a", "tope", "tag") else v for k, v in b.items()}
        t = b["de"]
        if b["tipo"] in ("chip", "paso"):
            suena("whoosh", t, 0.4), suena("pop", t, 0.4), golpe(t, 0.04)
        elif b["tipo"] == "contador":
            suena("whoosh", t, 0.4), suena("pop", t, 0.4), golpe(t, 0.05)
            suena("impact-bass-1", b["tope"], 0.55), suena("sparkle", b["tope"], 0.3), golpe(b["tope"], 0.10, 16)
        elif b["tipo"] == "sticker":
            suena("pop", t, 0.5), suena("impact-bass-1", t, 0.45), golpe(t, 0.08, 12)
        elif b["tipo"] == "persona":
            suena("whoosh", b["tag"], 0.4), suena("impact-bass-1", b["tag"], 0.45), golpe(b["tag"], 0.07, 10)
        elif b["tipo"] == "contacto":
            suena("impact-bass-1", t, 0.55), golpe(t, 0.08, 12)
            b["t_numeros"] = [round(t + 0.35 + i * 0.14, 3) for i in range(3)]
            for tn in b["t_numeros"]:
                suena("pop", tn, 0.35)
        beats.append(b)

    v = duracion_video(cfg)
    cierre = {"t": v, "t_id": round(v + 0.35, 3), "t_numeros": [round(v + 0.65 + i * 0.14, 3) for i in range(3)],
              "t_cta": round(v + 1.15, 3)}
    suena("whoosh", v, 0.45), suena("impact-bass-2", cierre["t_id"], 0.55), suena("pop", cierre["t_cta"], 0.4)
    for tn in cierre["t_numeros"]:
        suena("pop", tn, 0.35)
    for s in cfg.get("sonidos", []):
        sfx.append({"nombre": s["archivo"], "t": f(s["t"]), "vol": s["vol"], "desde": s["desde"],
                    "hasta": s["hasta"], "fade": s["fade"]})
    return {"gancho": palabras, "beats": beats, "cierre": cierre, "golpes": golpes, "video": v,
            "sfx": sorted(sfx, key=lambda c: c["t"])}


def _lineal(puntos, j):
    """Expresión ffmpeg que interpola la columna j de [(t, cx, cy), ...] según T."""
    e = str(puntos[-1][j])
    for p, q in reversed(list(zip(puntos, puntos[1:]))):
        e = f"if(lt(T,{q[0]}),{p[j]}+({q[j]}-({p[j]}))*(T-{p[0]})/{q[0] - p[0]:.4f},{e})"
    return e


def _mascara_foco(focos):
    """geq: 255 = nítido. Una elipse suave sigue a cada persona; fuera de ella va desenfocado y con luz."""
    e = "255"
    for fo in reversed(focos):
        d = (f"hypot((X/W-({_lineal(fo['puntos'], 1)}))/{fo['rx']},"
             f"(Y/H-({_lineal(fo['puntos'], 2)}))/{fo['ry']})")
        e = f"if(between(T,{fo['de']},{fo['a']}),255*clip((1-{d})/0.18,0,1),{e})"
    return e


def _camara(cfg, ev):
    """zoompan: golpes de zoom y sacudidas en cada impacto, y acercamiento lento a la pantalla."""
    z, sx, sy = ["1"], ["0"], ["0"]
    for g in ev["golpes"]:
        t, u = g["t"], f"(it-{g['t']})"
        z.append(f"{g['amp']}*between(it,{t},{t + 0.8})*if(lt({u},0.05),{u}/0.05,exp(-({u}-0.05)/0.14))")
        if g["temblor"]:
            caida = f"{g['temblor']}*between(it,{t},{t + 0.35})*exp(-{u}/0.09)"
            sx.append(f"{caida}*sin({u}*95)")
            sy.append(f"0.6*{caida}*cos({u}*80)")
    if "enfoque" in cfg:
        e0, e1 = (round(retime(cfg["enfoque"][k], cfg["keep"]), 3) for k in ("de", "a"))
        z.append(f"0.12*between(it,{e0},{e1})*min(1,(it-{e0})/0.5)")
    z, sx, sy = "+".join(z), "+".join(sx), "+".join(sy)
    return (f"zoompan=z='{z}':x='clip((iw-iw/zoom)/2+{sx},0,iw-iw/zoom)':"
            f"y='clip((ih-ih/zoom)/2+{sy},0,ih-ih/zoom)':d=1:s={ANCHO}x{ALTO}:fps={FPS}")


def _filtro_video(cfg, dur_origen):
    pasos = [f"[0:v]fps={FPS}," + COLOR.format(w=ANCHO, h=ALTO) + "[g]"]
    focos = cfg.get("foco", [])
    if focos:
        cuando = "+".join(f"between(t,{fo['de']},{fo['a']})" for fo in focos)
        borrar = ",".join(f"gblur=sigma={fo['sigma']}:enable='between(t,{fo['de']},{fo['a']})'" for fo in focos)
        pasos += [f"[g]split[n][b0];[b0]{borrar},eq=brightness=0.05:saturation=1.15:enable='{cuando}'[b]",
                  f"color=c=white:s=270x360:r={FPS}:d={dur_origen:.3f},format=gray,"
                  f"geq=lum='{_mascara_foco(focos)}',scale={ANCHO}:{ALTO}[m]",
                  "[n][m]alphamerge[na];[b][na]overlay[v0]"]
    else:
        pasos.append("[g]null[v0]")
    n = len(cfg["keep"])
    pasos.append("[v0]split=" + str(n) + "".join(f"[s{i}]" for i in range(n)))
    for i, (a, b) in enumerate(cfg["keep"]):
        pasos.append(f"[s{i}]trim=start_frame={round(a * FPS)}:end_frame={round(b * FPS)},"
                     f"setpts=PTS-STARTPTS[t{i}]")
    nitidez = ""
    if "enfoque" in cfg:
        e0, e1 = (round(retime(cfg["enfoque"][k], cfg["keep"]), 3) for k in ("de", "a"))
        nitidez = f"cas=strength=0.9:enable='between(t,{e0},{e1})',"
    pasos.append("".join(f"[t{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,{nitidez}{_camara(cfg, eventos(cfg))}[v]")
    return ";".join(pasos)


def _filtro_audio(cfg, loudnorm):
    n, total = len(cfg["keep"]), 0.0
    callar = "+".join(f"between(t,{a},{b})" for a, b in cfg.get("silenciar", []))
    pasos = ["[0:a]" + (f"volume=0:enable='{callar}'," if callar else "") + f"asplit={n}"
             + "".join(f"[as{i}]" for i in range(n))]
    for i, (a, b) in enumerate(cfg["keep"]):
        a, b = round(a * FPS) / FPS, round(b * FPS) / FPS  # mismos cortes que el video
        d = b - a
        total += d
        # apad+atrim: un tramo que llega al final del archivo no queda corto
        pasos.append(f"[as{i}]atrim=start={a:.6f}:end={b:.6f},asetpts=PTS-STARTPTS,apad,atrim=end={d:.6f},"
                     f"afade=t=in:d=0.02,afade=t=out:st={d - 0.02:.6f}:d=0.02[at{i}]")
    # loudnorm deja un salto en las marcas de tiempo al final (las muestras siguen en sincronía):
    # asetpts las renumera y apad repone los ~33 ms que faltan al final.
    pasos.append("".join(f"[at{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,"
                 f"{VOZ},{PRELIMITE},{loudnorm},{TECHO},asetpts=N/SR/TB,apad,atrim=end={total:.6f}[a]")
    return ";".join(pasos)


def _ffmpeg(*args):
    r = subprocess.run([*LIMITE, "ffmpeg", "-hide_banner", "-nostats", "-y", *map(str, args)],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg falló ({r.returncode}; -9 o 137 = sin memoria)\n{r.stderr[-3000:]}")
    return r.stderr


def duracion(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration",
                        "-of", "csv=p=0", str(video)], capture_output=True, text=True, check=True)
    return float(r.stdout)


def base(cfg):
    """build/<slug>/base.mp4: cortado, con color, foco, golpes de cámara, vertical 1080x1440 y voz tratada.

    Deja también audio.wav sin comprimir: el final se codifica desde ahí, porque recomprimir el AAC sube los picos.
    """
    origen = AQUI / "fuente" / f"{cfg['slug']}.mp4"
    destino = AQUI / "build" / cfg["slug"] / "base.mp4"
    destino.parent.mkdir(parents=True, exist_ok=True)
    log = _ffmpeg("-i", origen, "-filter_complex", _filtro_audio(cfg, LOUDNORM + ":print_format=json"),
                  "-map", "[a]", "-f", "null", "-")
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    medido = (f"{LOUDNORM}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
              f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    _ffmpeg("-i", origen, "-filter_complex", _filtro_video(cfg, duracion(origen)) + ";" + _filtro_audio(cfg, medido)
            + ";[a]asplit=2[a1][a2]",
            "-map", "[a2]", "-c:a", "pcm_s16le", destino.with_name("audio.wav"),
            "-map", "[v]", "-map", "[a1]", "-r", FPS, "-c:v", "libx264", "-preset", "medium", "-crf", "16",
            "-g", FPS, "-keyint_min", FPS, "-pix_fmt", "yuv420p", *AAC,
            "-movflags", "+faststart", destino)
    return destino


def pagina(cfg, marca):
    """Copia la plantilla a build/<slug>/ con los textos y tiempos ya en tiempo final."""
    destino = AQUI / "build" / cfg["slug"]
    shutil.copytree(AQUI / "plantilla", destino, dirs_exist_ok=True)
    video = duracion(destino / "base.mp4")
    ev = eventos(cfg)
    datos = {"video": video, "marca": marca, "beats": ev["beats"], "cierre": ev["cierre"],
             "gancho": {"palabras": ev["gancho"], "a": round(retime(cfg["gancho"]["a"], cfg["keep"]), 3)},
             "subtitulos": agrupar(cargar(cfg["slug"])[2], cfg)}
    html = destino / "index.html"
    html.write_text(html.read_text()
                    .replace("{{DURACION}}", f"{video + cfg['cola']:.3f}")
                    .replace("/*DATOS*/", "window.DATOS = " + json.dumps(datos, ensure_ascii=False).replace("</", "<\\/") + ";"))
    return html


def _mezcla(ev, total, primera):
    """Voz (entrada 2) + efectos (desde la entrada `primera`), con el golpe de cada efecto en su tiempo."""
    entradas, pasos = [], [f"[2:a]apad=whole_dur={total:.6f}[voz]"]
    for k, c in enumerate(ev["sfx"]):
        archivo, pico = SFX.get(c["nombre"], (c["nombre"], 0.0))
        desde, inicio = c.get("desde", 0.0), c["t"] - pico
        if inicio < 0:
            desde, inicio = desde - inicio, 0.0
        corte = f"atrim=start={desde:.3f}" + (f":end={c['hasta']:.3f}" if "hasta" in c else "")
        fade = f",afade=t=out:st={c['hasta'] - desde - c['fade']:.3f}:d={c['fade']}" if "fade" in c else ""
        pasos.append(f"[{primera + k}:a]{corte},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
                     f"volume={c['vol']}{fade},adelay=delays={round(inicio * 1000)}:all=1[s{k}]")
        entradas += ["-i", AQUI / "sfx" / archivo]
    n = len(ev["sfx"])
    pasos.append("[voz]" + "".join(f"[s{k}]" for k in range(n)) + f"amix=inputs={n + 1}:normalize=0:duration=first,"
                 f"{TECHO_FINAL},asetpts=N/SR/TB,apad,atrim=end={total:.6f}[au]")
    return entradas, ";".join(pasos)


def render(cfg):
    """HyperFrames dibuja solo los textos (fondo transparente) y ffmpeg los pone sobre base.mp4 con los efectos."""
    slug = cfg["slug"]
    carpeta = AQUI / "build" / slug
    video, capas, final = carpeta / "base.mp4", carpeta / "capas", AQUI / "final" / f"{slug}.mp4"
    final.parent.mkdir(exist_ok=True)
    shutil.rmtree(capas, ignore_errors=True)
    subprocess.run([*LIMITE, *HYPERFRAMES, "render", str(carpeta), "-o", str(capas), "--format", "png-sequence",
                    "--fps", str(FPS), "--workers", "1", "--low-memory-mode", "--no-browser-gpu"],
                   check=True, env={**os.environ, "DO_NOT_TRACK": "1"})
    total, cuadros = duracion(video) + cfg["cola"], len(list(capas.glob("*.png")))
    if cuadros < round(total * FPS) - 1:
        sys.exit(f"faltan cuadros: {cuadros} de {round(total * FPS)} en {capas}")
    entradas, audio = _mezcla(eventos(cfg), total, primera=3)
    # Sin out_color_matrix, ffmpeg convierte el RGB con bt601 y los colores se corren.
    yuv = "scale=out_color_matrix=bt709:out_range=tv"
    filtro = (f"color=c=0x0B3D2E:s=1080x1920:r={FPS}:d={total:.6f},format=rgb24,{yuv},format=yuv420p[f];"
              "[f][0:v]overlay=0:240:eof_action=pass[a];"
              f"[1:v]{yuv},format=yuva420p[t];[a][t]overlay=0:0,format=yuv420p[v];{audio}")
    _ffmpeg("-i", video, "-framerate", FPS, "-pattern_type", "glob", "-i", capas / "*.png", "-i", carpeta / "audio.wav",
            *entradas, "-filter_complex", filtro, "-map", "[v]", "-map", "[au]", "-t", f"{total:.6f}", "-r", FPS,
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-threads", "4", "-x264-params", "rc-lookahead=20",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            *AAC, "-movflags", "+faststart", final)
    _ffmpeg("-ss", "1.0", "-i", final, "-frames:v", "1", "-q:v", "2", final.with_name(f"{slug}-portada.jpg"))
    shutil.rmtree(capas)
    return final


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in SLUGS:
        sys.exit(f"uso: armar.py <{'|'.join(SLUGS)}> [--solo-base]")
    marca, cfg, _ = cargar(sys.argv[1])
    print(base(cfg))
    if "--solo-base" not in sys.argv:
        pagina(cfg, marca)
        print(render(cfg))
