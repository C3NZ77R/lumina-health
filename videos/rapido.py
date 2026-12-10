"""Versión natural y rápida: `rapido.py <slug>`. Una sola pasada de ffmpeg, sin animaciones.

Pantalla completa 9:16, subtítulos simples, cierre de 2,5 s con ID y números.
"""
import subprocess
import sys
import time

import armar

COLA = 2.5
FUENTE = "DejaVu Sans"
ESTILOS = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: Sub,{FUENTE},62,&H00FFFFFF,&H00000000,&H80000000,1,1,5,1,2,90,90,520
Style: Titulo,{FUENTE},70,&H00FFFFFF,&H00000000,&H80000000,1,1,5,1,8,90,90,230
Style: Dato,{FUENTE},58,&H00FFFFFF,&H00000000,&H80000000,1,1,5,1,8,90,90,230
Style: Cierre,{FUENTE},76,&H00FFFFFF,&H00000000,&H80000000,1,1,4,0,5,90,90,0

[Events]
Format: Layer, Start, End, Style, Text
"""


def _t(s):
    return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"


def subtitulos(cfg, marca, words):
    """Texto ASS: título, subtítulos, datos puntuales y cierre."""
    f = lambda t: armar.retime(t, cfg["keep"])
    v = armar.duracion_video(cfg)
    linea = lambda a, b, estilo, txt: f"Dialogue: 0,{_t(a)},{_t(b)},{estilo},{txt}\n"
    contacto = f"ID de bodega: {marca['id']}\\N" + "\\N".join(marca["numeros"])
    g0 = f(cfg["gancho"]["de"])
    out = linea(g0, min(g0 + 3, v), "Titulo", cfg["gancho"]["texto"].replace("*", "").capitalize().replace("dropi", "Dropi"))
    tapado = []  # tramos donde hay un dato arriba o el contacto: ahí no van subtítulos encima
    for b in cfg["beats"]:
        if b["tipo"] == "contador":
            txt = f"{b['prefijo']}{b['hasta']:,}".replace(",", ".") + " " + b["etiqueta"].lower()
            out += linea(f(b["de"]), f(b["a"]), "Dato", txt)
        elif b["tipo"] == "persona":
            out += linea(f(b["tag"]), f(b["a"]), "Dato", b["nombre"].capitalize())
        elif b["tipo"] == "contacto":
            out += linea(f(b["de"]), v, "Dato", contacto)
            tapado.append(f(b["de"]))
    for g in armar.agrupar(words, cfg):
        if not any(g["a"] > t for t in tapado):
            out += linea(g["de"], g["a"], "Sub", " ".join(p["t"] for p in g["palabras"]))
    out += linea(v, v + COLA, "Cierre", f"{{\\fs84}}{marca['nombre']}\\N{{\\fs50}}{marca['lema']}\\N\\N"
                 f"{{\\fs56}}ID de bodega\\N{{\\fs130\\c&H3FD2FF&}}{marca['id']}{{\\c&HFFFFFF&}}\\N\\N{{\\fs76}}"
                 + "\\N".join(marca["numeros"]))
    return ESTILOS + out


def filtros(cfg, dur_origen):
    v, n = armar.duracion_video(cfg), len(cfg["keep"])
    pasos = [f"[0:v]fps={armar.FPS},scale=1440:1920:flags=lanczos,eq=contrast=1.04:saturation=1.08,"
             "unsharp=5:5:0.4[g]"]
    foco = cfg.get("foco", [])[:1]  # solo la toma con datos de clientes al fondo
    if foco:
        fo = foco[0]
        pasos += [f"[g]split[n][b0];[b0]gblur=sigma=30:enable='between(t,{fo['de']},{fo['a']})'[b]",
                  f"color=c=white:s=270x360:r={armar.FPS}:d={dur_origen:.3f},format=gray,"
                  f"geq=lum='{armar._mascara_foco(foco)}',scale=1440:1920[m]",
                  "[n][m]alphamerge[na];[b][na]overlay[v0]"]
    else:
        pasos.append("[g]null[v0]")
    pasos.append(f"[v0]split={n}" + "".join(f"[s{i}]" for i in range(n)))
    for i, (a, b) in enumerate(cfg["keep"]):
        pasos.append(f"[s{i}]trim=start_frame={round(a * armar.FPS)}:end_frame={round(b * armar.FPS)},"
                     f"setpts=PTS-STARTPTS[t{i}]")
    pasos.append("".join(f"[t{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,crop=1080:1920:180:0,"
                 f"tpad=stop_mode=clone:stop_duration={COLA},"
                 f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.7:t=fill:enable='gte(t,{v})',subtitles=subs.ass[v]")
    # Voz: limpieza leve y volumen normal de redes; sin compresión fuerte.
    armar.VOZ, armar.PRELIMITE, armar.TECHO = "highpass=f=90,afftdn=nr=10", "anull", "aresample=48000"
    pasos.append(armar._filtro_audio(cfg, "loudnorm=I=-11:TP=-2:LRA=11"))
    mezcla, entradas = "[a]", []
    for k, s in enumerate(cfg.get("sonidos", [])):
        entradas += ["-i", str(armar.AQUI / "sfx" / s["archivo"])]
        d = s["hasta"] - s["desde"]
        pasos.append(f"[{k + 1}:a]atrim=start={s['desde']}:end={s['hasta']},asetpts=PTS-STARTPTS,"
                     f"aformat=sample_rates=48000:channel_layouts=stereo,volume={s['vol'] / 2},"
                     f"afade=t=out:st={d - s['fade']}:d={s['fade']},"
                     f"adelay=delays={round(armar.retime(s['t'], cfg['keep']) * 1000)}:all=1[x{k}]")
        mezcla += f"[x{k}]"
    k = len(cfg.get("sonidos", []))
    pasos.append(f"{mezcla}amix=inputs={k + 1}:normalize=0:duration=first,apad=pad_dur={COLA},"
                 "alimiter=limit=0.7:level=false[au]")
    return entradas, ";".join(pasos)


if __name__ == "__main__":
    slug = sys.argv[1]
    marca, cfg, words = armar.cargar(slug)
    carpeta = armar.AQUI / "build" / slug
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "subs.ass").write_text(subtitulos(cfg, marca, words))
    origen, final = armar.AQUI / "fuente" / f"{slug}.mp4", armar.AQUI / "final" / f"natural-{slug}.mp4"
    entradas, fc = filtros(cfg, armar.duracion(origen))
    t0 = time.time()
    r = subprocess.run([*armar.LIMITE, "ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(origen), *entradas,
                        "-filter_complex", fc, "-map", "[v]", "-map", "[au]", "-r", str(armar.FPS),
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                        *armar.AAC, "-movflags", "+faststart", str(final)],
                       cwd=carpeta, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2500:])
    print(final, f"{time.time() - t0:.0f} s")
