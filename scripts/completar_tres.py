#!/usr/bin/env python3
"""Completa a 3 las fotos de catalogo/fotos_dropi/<CODIGO>/ con acercamientos de su primera foto real (nada generado).
Actualiza catalogo/fotos_dropi/listas.json. Uso: python3 scripts/completar_tres.py"""
import json, os
from PIL import Image
from tres_fotos import contenido, acercamientos
from fotos_aprobadas import cuadrar

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sys
LISTA = sys.argv[1] if len(sys.argv) > 1 else 'catalogo/fotos_dropi/listas.json'
L = json.load(open(LISTA))
for c, rutas in L.items():
    if len(rutas) >= 3: continue
    base = Image.open(rutas[0]).convert('RGB')
    for x, y, w, h in acercamientos(contenido(base)):
        if len(rutas) == 3: break
        r = os.path.abspath(f'catalogo/fotos_dropi/{c}/zoom{len(rutas) + 1}.jpg')
        cuadrar(base.crop((x, y, x + w, y + h))).save(r, quality=90); rutas.append(r)
assert all(len(v) == 3 for v in L.values())
json.dump(L, open(LISTA, 'w'), indent=1)
print('productos', len(L), 'todos con 3')
