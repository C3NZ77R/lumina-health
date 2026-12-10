#!/usr/bin/env python3
"""Pone los textos de marca sobre la imagen base de cada póster (Flow).

Uso: python3 scripts/posters_componer.py <lista.json> <carpeta>   (lee <carpeta>/base, escribe <carpeta>/final)
Textos en Anton + Inter (fuentes de la tienda), sin precio. Así la ortografía no depende de la IA.
"""
import json, sys, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = pathlib.Path("/tmp/claude-1000/s/486582265101/scratchpad/fonts")
if not FONTS.exists():  # shortcut: fuentes convertidas en el scratchpad; copiar a assets si se reusa
    FONTS = pathlib.Path(__file__).resolve().parent.parent / "salida/posters_150/fuentes"
ANTON, INTER = str(FONTS / "anton-0.ttf"), str(FONTS / "inter-1.ttf")
W, H = 1080, 1440
DEEP, INK = (11, 61, 46), (6, 20, 15)


def inter(size, weight):
    f = ImageFont.truetype(INTER, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + [cur] if cur else lines


def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def componer(it, src, dst):
    im = Image.open(src).convert("RGB")
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS).crop((0, 0, W, H))
    acento = hexrgb(it.get("acento") or "#1fa971")

    # velo claro arriba para que el título siempre se lea
    veil = Image.new("L", (1, H))
    for y in range(H):
        veil.putpixel((0, y), int(150 * max(0, 1 - y / 520)))
    im = Image.composite(Image.new("RGB", (W, H), (245, 248, 243)), im, veil.resize((W, H)))
    d = ImageDraw.Draw(im)

    # marca de la tienda
    f = inter(24, 650)
    t = "L U M I N A   H E A L T H"
    d.text(((W - d.textlength(t, font=f)) / 2, 54), t, font=f, fill=DEEP)
    d.line([(W / 2 - 40, 96), (W / 2 + 40, 96)], fill=acento, width=4)

    # nombre (Anton): una línea si cabe a buen tamaño; si no, dos líneas parejas
    nombre = it["nombre"].upper()
    for size in range(104, 78, -4):
        fn = ImageFont.truetype(ANTON, size)
        if d.textlength(nombre, font=fn) <= W - 120:
            lines = [nombre]; break
    else:
        words = nombre.split()
        cut = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))), default=1)
        lines = [" ".join(words[:cut]), " ".join(words[cut:])] if len(words) > 1 else [nombre]
        for size in range(96, 50, -4):
            fn = ImageFont.truetype(ANTON, size)
            if max(d.textlength(l, font=fn) for l in lines) <= W - 120:
                break
    y = 122
    for ln in lines:
        d.text(((W - d.textlength(ln, font=fn)) / 2, y), ln, font=fn, fill=DEEP)
        y += fn.getbbox(ln)[3] + 14
    fl = inter(30, 500)
    sub = f'{it["linea"]} · {it["marca"]}'
    if d.textlength(sub, font=fl) > W - 120:
        sub = it["linea"]
    d.text(((W - d.textlength(sub, font=fl)) / 2, y + 8), sub, font=fl, fill=INK)

    # tarjeta de beneficios abajo (vidrio esmerilado)
    cx0, cy0, cx1, cy1 = 36, H - 250, W - 36, H - 30
    box = im.crop((cx0, cy0, cx1, cy1)).filter(ImageFilter.GaussianBlur(18))
    box = Image.blend(box, Image.new("RGB", box.size, (255, 255, 255)), 0.82)
    mask = Image.new("L", box.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, *box.size), 34, fill=255)
    im.paste(box, (cx0, cy0), mask)
    d = ImageDraw.Draw(im)

    col = (cx1 - cx0) / 3
    fb = inter(29, 650)
    for i, b in enumerate(it["beneficios"][:3]):
        x = cx0 + col * i + col / 2
        r = 24
        d.ellipse((x - r, cy0 + 26, x + r, cy0 + 26 + 2 * r), fill=acento)
        d.line([(x - 10, cy0 + 51), (x - 3, cy0 + 58), (x + 11, cy0 + 42)], fill=DEEP if sum(acento) > 560 else "white", width=5)
        yy = cy0 + 88
        for ln in wrap(d, b, fb, col - 30)[:3]:
            d.text((x - d.textlength(ln, font=fb) / 2, yy), ln, font=fb, fill=DEEP)
            yy += 37
        if i:
            d.line([(cx0 + col * i, cy0 + 30), (cx0 + col * i, cy0 + 170)], fill=(219, 230, 222), width=2)
    fz = inter(19, 500)
    d.text(((W - d.textlength(it["leyenda"], font=fz)) / 2, cy1 - 40), it["leyenda"], font=fz, fill=(70, 90, 80))
    im.save(dst, quality=92)


if __name__ == "__main__":
    lista, carpeta = json.load(open(sys.argv[1], encoding="utf-8")), pathlib.Path(sys.argv[2])
    (carpeta / "final").mkdir(exist_ok=True)
    hechos = faltan = 0
    for it in lista:
        src = next((carpeta / "base" / f'{it["handle"]}.{e}' for e in ("jpg", "png")
                    if (carpeta / "base" / f'{it["handle"]}.{e}').exists()), None)
        if not src:
            faltan += 1; continue
        componer(it, src, carpeta / "final" / f'{it["handle"]}.jpg')
        hechos += 1
    print(f"compuestos={hechos} sin_base={faltan}")
