#!/usr/bin/env python3
"""Copia la transcripción del agente que leyó Dropi (list_products) y le suma las respuestas grandes que el arnés guardó aparte.
Uso: python3 scripts/registro_agente.py <agentId> <destino.jsonl>   -> sirve para comprobar_dropi.py / nuevos.py verificar"""
import glob, json, re, sys


def leer(p):
    x = open(p).read()
    try: return json.loads(x)
    except Exception: return x


src = glob.glob(f'/home/camilo/.claude/projects/-home-camilo-Escritorio-lumina-health/*/subagents/agent-{sys.argv[1]}.jsonl')[0]
t = open(src).read()
extra = [json.dumps({'content': leer(p)}) for p in re.findall(r'Full output saved to: (\S+?\.(?:txt|json))', t)]
open(sys.argv[2], 'w').write(t + ''.join(a + '\n' for a in extra))
print(src, len(extra))
