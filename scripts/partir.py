#!/usr/bin/env python3
"""Parte un Excel de carga en trozos sin los SKU dados. Uso: python3 scripts/partir.py archivo.xlsx N [SKU_excluir...]"""
import sys, os
from excel_dropi import xlsx, COLS
from tres_fotos import leer
f, n, fuera = sys.argv[1], int(sys.argv[2]), set(sys.argv[3:])
R = [r for r in leer(f) if r[7] not in fuera]
k = -(-len(R) // n)
for i in range(n):
    p = R[i * k:(i + 1) * k]
    if p:
        ruta = f.replace('.xlsx', f'_p{i + 1}.xlsx'); xlsx(ruta, [COLS] + p); print(ruta, len(p), p[0][7], p[-1][7])
