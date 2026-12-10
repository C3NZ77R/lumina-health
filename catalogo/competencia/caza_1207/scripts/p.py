#!/usr/bin/env python3
"""p.py COD:0,2 ... -> tsv (primera imagen de cada candidato; COD:0*  todas)"""
import sys, json
from pathlib import Path
C = json.load(open(Path(__file__).resolve().parent.parent/'datos'/'cand.json'))
for a in sys.argv[1:]:
    c, ks = a.split(':')
    for k in ks.split(','):
        todo = k.endswith('*'); x = C[c][int(k.rstrip('*'))]
        for img in (x[3][:4] if todo else x[3][:1]): print(c, img, x[2], x[1].split(' {')[0].replace(' []',''), sep='\t')
