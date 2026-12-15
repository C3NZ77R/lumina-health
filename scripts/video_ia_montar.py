#!/usr/bin/env python3
"""Monta un video IA vertical: subtítulos estilo TikTok, etiqueta de IA y cartón final con leyenda.
Uso: python3 scripts/video_ia_montar.py spec.json
spec = {"entrada": "clip.mp4", "salida": "final.mp4",
        "subs": [[0, 3, "texto"], ...], "cierre": "Pagas cuando te llega...", "leyenda": "Suplemento dietario...",
        "cola": 3}
"""
import json, subprocess, sys, tempfile, os

FONT = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
W, H = 720, 1280

def tf(texto, d):
    f = tempfile.NamedTemporaryFile("w", suffix=".txt", dir=d, delete=False, encoding="utf-8")
    f.write(texto); f.close()
    return f.name

def main(spec_path):
    s = json.load(open(spec_path, encoding="utf-8"))
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", s["entrada"]]).decode())
    cola = s.get("cola", 3)
    total = dur + cola
    d = tempfile.mkdtemp()
    f = [f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}",
         "eq=contrast=1.03:saturation=1.05", f"tpad=stop_mode=clone:stop_duration={cola}"]
    for a, b, t in s["subs"]:
        f.append(f"drawtext=fontfile={FONT}:textfile={tf(t, d)}:fontsize=40:fontcolor=white:borderw=4:bordercolor=black"
                 f":line_spacing=8:x=(w-text_w)/2:y=h*0.75:text_align=center:enable='between(t,{a},{b})'")
    # cartón final: velo oscuro + cierre + leyenda
    f.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.55:t=fill:enable='gte(t,{dur})'")
    f.append(f"drawtext=fontfile={FONT}:textfile={tf(s['cierre'], d)}:fontsize=38:fontcolor=white:borderw=3:bordercolor=black"
             f":line_spacing=10:x=(w-text_w)/2:y=h*0.40:text_align=center:enable='gte(t,{dur})'")
    f.append(f"drawtext=fontfile={FONT}:textfile={tf(s['leyenda'], d)}:fontsize=28:fontcolor=white:borderw=2:bordercolor=black"
             f":line_spacing=6:x=(w-text_w)/2:y=h*0.80:text_align=center:enable='gte(t,{dur})'")
    if s.get("etiqueta_ia", True):  # el dueño la quitó en los combos de Navidad (10/12)
        f.append(f"drawtext=fontfile={FONT}:text='Imágenes creadas con IA':fontsize=22:fontcolor=white@0.9"
                 f":box=1:boxcolor=black@0.45:boxborderw=8:x=w-text_w-24:y=40")
    a = f"apad=pad_dur={cola},afade=t=out:st={dur - 0.5}:d=1"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", s["entrada"], "-vf", ",".join(f), "-af", a,
           "-t", f"{total}", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k", "-r", "30", "-movflags", "+faststart", s["salida"]]
    subprocess.run(cmd, check=True)
    print(s["salida"], round(total, 1), "s")

if __name__ == "__main__":
    main(sys.argv[1])
