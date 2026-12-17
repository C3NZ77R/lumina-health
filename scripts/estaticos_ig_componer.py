#!/usr/bin/env python3
"""Compone los estáticos de Instagram (1080x1440, 3:4): foto de Flow a sangre + logo, rótulo, titular serif y leyenda.
Uso: python3 scripts/estaticos_ig_componer.py <carpeta> [handle...]   (lee <carpeta>/lista.json y base/, escribe final/)
Los textos van en HTML (Chrome headless), no en la IA. Identidad: skill lumina-identidad."""
import html, json, pathlib, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parent.parent
A = R / ".claude/skills/lumina-identidad/assets"
STAR = '<svg viewBox="0 0 100 100"><path d="M50 0C54 32 68 46 100 50 68 54 54 68 50 100 46 68 32 54 0 50 32 46 46 32 50 0Z"/></svg>'
T = """<!doctype html><meta charset=utf-8><style>
@font-face{font-family:Inter;src:url("%(inter)s");font-weight:100 900}
*{margin:0;box-sizing:border-box}
body{width:1080px;height:1440px;overflow:hidden;background:#000 url("%(img)s") center/cover;color:#fff;font-family:Inter,sans-serif;text-align:center;position:relative}
body:before{content:"";position:absolute;inset:0;background:linear-gradient(#0008 0,#0004 17%%,#0000 29%%,#0000 72%%,#0009 86%%,#000d 100%%)}
body>*{position:relative}
.logo{display:flex;gap:14px;justify-content:center;align-items:center;padding-top:36px}
.logo .s{height:48px}.logo .l{height:17px;display:block}
.logo small{display:block;font:700 11px Inter;letter-spacing:.42em;color:#8fdcab;margin-top:6px;text-align:left}
.rot{margin-top:24px;font:700 21px Inter;letter-spacing:.28em;color:#ffffffd9;text-transform:uppercase;display:flex;gap:14px;justify-content:center;align-items:center}
.rot svg{width:16px;fill:#ffffffd9}
h1{margin-top:12px;font:700 108px/.97 "Noto Serif Display",serif;letter-spacing:-.02em;text-shadow:0 2px 28px #0005}
h1 span{display:table;margin:auto;white-space:nowrap}h1 i{font-weight:700}
.pie{position:absolute;left:70px;right:70px;bottom:40px}
.ap{font:500 31px/1.3 Inter;max-width:840px;margin:0 auto;text-wrap:balance;text-shadow:0 1px 12px #000a}
.pr{margin:20px 0 12px;font:700 17px Inter;letter-spacing:.24em;text-transform:uppercase;color:#ffffffcc}
.le{font:400 18px/1.35 Inter;color:#ffffffd9;text-wrap:balance}
</style>
<div class=logo><img class=s src="%(simbolo)s"><div><img class=l src="%(lumina)s"><small>HEALTH</small></div></div>
<div class=rot>%(star)s%(rotulo)s%(star)s</div>
<h1><span>%(t1)s</span><span><i>%(t2)s</i></span></h1>
<div class=pie><p class=ap>%(apoyo)s</p><p class=pr>Guárdalo · Envíaselo a alguien</p><p class=le>%(leyenda)s</p></div>
<script>// el titular baja de tamaño hasta caber en 960 px y en la zona libre de arriba
const h=document.querySelector('h1');let s=108;
while(s>64&&([...h.children].some(e=>e.offsetWidth>984)||h.getBoundingClientRect().bottom>352))h.style.fontSize=(--s)+'px';</script>"""

carpeta = pathlib.Path(sys.argv[1]).resolve(); solo = set(sys.argv[2:])
(carpeta / "final").mkdir(exist_ok=True)
n = 0
for it in json.load(open(carpeta / "lista.json", encoding="utf-8")):
    src = next((p for e in ("jpg", "png") if (p := carpeta / "base" / f'{it["handle"]}.{e}').exists()), None)
    if not src or (solo and it["handle"] not in solo):
        continue
    v = {k: html.escape(str(x)) for k, x in it.items()}
    v.update(img=src.as_uri(), inter=(R / "web/assets/fonts/inter-1.woff2").as_uri(), star=STAR,
             simbolo=(A / "simbolo_recortado.png").as_uri(), lumina=(A / "lumina_blanco.png").as_uri())
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(T % v)
    png = carpeta / "final" / f'{it["handle"]}.png'
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--hide-scrollbars", "--window-size=1080,1440",
                    "--virtual-time-budget=3000", f"--screenshot={png}", pathlib.Path(f.name).as_uri()],
                   check=True, capture_output=True)
    pathlib.Path(f.name).unlink()
    assert png.stat().st_size > 50_000, png  # captura vacía = algo falló
    n += 1
print("compuestos", n)
