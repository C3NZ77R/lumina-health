#!/usr/bin/env python3
"""Zenda: logo y sello sobre un degradado sutil de tres verdes (lima más oscuro -> lima brote -> lima más claro) a 100°,
con letras blancas y con letras azul cobalto.

Uso: python3 scripts/zenda_degradado.py -> salida/marcas_2026-12-15/v6_degradado/
La forma de las letras sale tal cual de las piezas lima/blanco de v5 (máscara por el canal azul), así no depende de la IA.
"""
import math, os
from PIL import Image, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V5 = os.path.join(RAIZ, 'salida/marcas_2026-12-15/v5_lima/final')
OUT = os.path.join(RAIZ, 'salida/marcas_2026-12-15/v8_verde_oscuro')
LIMA, BLANCO, COBALTO, MEDIANOCHE = (0xB8, 0xF2, 0x3A), (255, 255, 255), (0x1B, 0x2F, 0x8A), (0x0B, 0x10, 0x30)
# casi el mismo verde: se nota el movimiento, no el cambio de color
VERDES = ((0x8C, 0xC4, 0x1C), LIMA, (0xC8, 0xF6, 0x62))
ANGULO = 100  # grados, como en CSS: 0 = hacia arriba, 90 = hacia la derecha


def mascara(img):
    """Letras blancas sobre lima: el azul vale ~50 en el fondo y 255 en la letra."""
    b = img.convert('RGB').getchannel('B')
    return b.point(lambda v: max(0, min(255, round((v - 70) * 255 / 160))))


def degradado(w, h, a=ANGULO):
    dx, dy = math.sin(math.radians(a)), -math.cos(math.radians(a))  # en ejes de imagen (y hacia abajo): 100° = derecha y un poco abajo
    largo = abs(w * dx) + abs(h * dy)
    t = Image.new('P', (w, h))
    t.putdata([max(0, min(255, round(((x - w / 2) * dx + (y - h / 2) * dy) / largo * 255 + 127.5)))
               for y in range(h) for x in range(w)])
    a, b, c = VERDES
    mezcla = lambda p, q, f: tuple(round(p[i] + (q[i] - p[i]) * f) for i in range(3))
    paleta = [mezcla(a, b, i / 127.5) if i < 128 else mezcla(b, c, (i - 127.5) / 127.5) for i in range(256)]
    t.putpalette([v for col in paleta for v in col])
    return t.convert('RGB')


def componer(base, m, color):
    w, h = base.size
    # énfasis: sombra suave bajo las letras para que se despeguen del fondo, más fuerte en las blancas
    op = 0.30 if color == BLANCO else 0.15
    sombra = m.filter(ImageFilter.GaussianBlur(w / 140)).point(lambda v: round(v * op))
    desp = Image.new('L', (w, h)); desp.paste(sombra, (0, round(h / 90)))
    img = Image.composite(Image.new('RGB', (w, h), MEDIANOCHE), base, desp)
    return Image.composite(Image.new('RGB', (w, h), color), img, m)


os.makedirs(OUT, exist_ok=True)
for pieza in ('logo', 'sello'):
    src = Image.open(os.path.join(V5, f'zenda_{pieza}.jpg'))
    m = mascara(src)
    # una letra completa ocupa el 10-30 % del cuadro: si no, la máscara salió mal
    cubre = sum(1 for v in m.getdata() if v > 128) / (m.width * m.height)
    assert 0.08 < cubre < 0.35, (pieza, cubre)
    fondo = degradado(*src.size)
    for nombre, color in (('blancas', BLANCO), ('azules', COBALTO)):
        componer(fondo, m, color).save(os.path.join(OUT, f'zenda_{pieza}_{nombre}.jpg'), quality=95)
        print(pieza, nombre, round(cubre, 3))
