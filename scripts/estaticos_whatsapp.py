#!/usr/bin/env python3
"""Estáticos de fotomontaje para la comunidad de WhatsApp: 5 planos por producto con Google Flow.

Uso:
  python3 scripts/estaticos_whatsapp.py salida/estaticos_whatsapp/productos.json
      [--solo BIO033,PRO002] [--planos 1,3] [--modelo pro|2|lite] [--formato 3:4]

productos.json es una lista de:
  {"codigo": "BIO033", "nombre": "Vitamina C y Zinc Biopronat 500 g",
   "foto": "/ruta/a/la/foto_real.jpg", "ambiente": "cocina",
   "acompanantes": "naranjas frescas y rodajas de naranja",
   "textos": "«VITAMINA C Y ZINC», «500 g»"}   <- opcional; en las pruebas no corrigió la letra pequeña

Se puede cortar y volver a lanzar: los planos que ya existen en disco no se repiten.
Flow maneja una sola acción a la vez, así que todo va en serie.
"""
import argparse
import json
import pathlib
import subprocess
import sys
import time

FLOW = pathlib.Path.home() / "srzGoogleFlowMCP"
CLI = ["node", str(FLOW / "src" / "cli.js")]

BASE = (
    "Fotografía publicitaria realista de producto. Usa EXACTAMENTE el envase de @{{{codigo}}}: "
    "misma forma, misma etiqueta, mismos textos, colores y logotipos, sin cambiar, traducir ni "
    "inventar nada del empaque. El producto es «{nombre}». "
)
CIERRE = (
    " Una sola unidad del producto, proporciones reales, etiqueta legible y sin deformar. "
    "Sin texto añadido, sin logotipos nuevos, sin marcas de agua. Encuadre vertical."
)

# Dónde ocurre el plano de uso y el de mano, según el tipo de producto.
AMBIENTES = {
    "cocina": {
        "uso": "sobre un mesón de cocina de madera clara, con {acomp} al lado y un vaso de agua, luz natural de mañana entrando por una ventana",
        "mano": "en una cocina luminosa de casa",
        "acomp": "frutas frescas",
    },
    "gimnasio": {
        "uso": "sobre una banca de gimnasio junto a un shaker y una toalla, con {acomp} cerca, pesas desenfocadas al fondo, luz lateral cálida",
        "mano": "en un gimnasio moderno",
        "acomp": "una botella de agua",
    },
    "bano": {
        "uso": "sobre una repisa de baño de mármol claro junto a una toalla doblada y {acomp}, luz suave de mañana",
        "mano": "en un baño claro y ordenado",
        "acomp": "una planta pequeña",
    },
    "bienestar": {
        "uso": "sobre una mesa de noche de madera junto a una taza de infusión y {acomp}, luz cálida de tarde",
        "mano": "en una sala de casa con plantas",
        "acomp": "hojas verdes frescas",
    },
}

# (número, nombre corto, texto del plano). {uso}, {mano} y {acomp} salen del ambiente.
PLANOS = [
    (1, "estudio",
     "Plano medio frontal de estudio: el producto centrado sobre una base cilíndrica, fondo liso de un "
     "color tomado del empaque, luz de estudio suave desde arriba a la izquierda y sombra limpia."),
    (2, "uso",
     "Plano general en ángulo de tres cuartos: el producto {uso}. Fondo desenfocado."),
    (3, "detalle",
     "Primer plano cerrado desde un ángulo bajo, la etiqueta frontal ocupa casi todo el cuadro y se "
     "lee nítida, poca profundidad de campo, fondo cálido muy desenfocado con luces suaves."),
    (4, "cenital",
     "Plano cenital desde arriba: el producto acostado con la etiqueta hacia la cámara sobre una "
     "superficie de piedra clara, rodeado de {acomp} bien ordenados, sombras suaves, composición limpia."),
    (5, "mano",
     "Plano medio corto: una mano sostiene el producto de frente a la cámara {mano}, se ve el tamaño "
     "real, fondo desenfocado, luz natural."),
]


def correr(args, intentos=3, **kw):
    # La página de Flow a veces no responde a un clic si el equipo está cargado: se reintenta.
    for n in range(intentos):
        try:
            r = subprocess.run(CLI + args, cwd=FLOW, capture_output=True, text=True, **kw)
        except subprocess.TimeoutExpired:
            r = subprocess.CompletedProcess(args, 1, "", "se pasó del tiempo de espera")
        if r.returncode == 0:
            break
        time.sleep(5)
    return r


def prompt_de(prod, texto):
    amb = AMBIENTES[prod.get("ambiente", "cocina")]
    acomp = prod.get("acompanantes") or amb["acomp"]
    plano = texto.format(uso=amb["uso"].format(acomp=acomp), mano=amb["mano"], acomp=acomp)
    textos = prod.get("textos")
    etiqueta = (f" Los textos de la etiqueta deben leerse exactamente así, letra por letra: {textos}."
                if textos else "")
    return BASE.format(codigo=prod["codigo"], nombre=prod["nombre"]) + plano + etiqueta + CIERRE


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lista")
    ap.add_argument("--solo", default="")
    ap.add_argument("--planos", default="")
    ap.add_argument("--modelo", default="pro")
    ap.add_argument("--formato", default="3:4")
    a = ap.parse_args()

    lista = pathlib.Path(a.lista).resolve()
    salida = lista.parent
    productos = json.loads(lista.read_text(encoding="utf-8"))
    solo = {c for c in a.solo.split(",") if c}
    planos = {int(n) for n in a.planos.split(",") if n}
    fallos = 0

    for prod in productos:
        cod = prod["codigo"]
        if solo and cod not in solo:
            continue
        carpeta = salida / cod
        carpeta.mkdir(parents=True, exist_ok=True)
        pendientes = [p for p in PLANOS
                      if (not planos or p[0] in planos)
                      and not any((carpeta / f"{cod}_{p[0]}_{p[1]}{ext}").exists()
                                  for ext in (".jpg", ".png"))]
        if not pendientes:
            print(f"{cod}: ya está completo", flush=True)
            continue

        r = correr(["upload", str(pathlib.Path(prod["foto"]).resolve()), "--name", cod], timeout=300)
        if r.returncode:
            print(f"{cod}: no se pudo subir la foto: {r.stderr.strip()}", flush=True)
            fallos += len(pendientes)
            continue

        for num, corto, texto in pendientes:
            archivo_prompt = carpeta / f"{cod}_{num}_{corto}.prompt.txt"
            archivo_prompt.write_text(prompt_de(prod, texto), encoding="utf-8")
            r = correr(["--prompt-file", str(archivo_prompt), "--aspect", a.formato, "--count", "1",
                        "--model", a.modelo, "--out", str(carpeta), "--json"], timeout=420)
            if r.returncode:
                print(f"{cod} plano {num} ({corto}): FALLÓ: {r.stderr.strip()[:300]}", flush=True)
                fallos += 1
                continue
            hecho = pathlib.Path(json.loads(r.stdout.strip().splitlines()[-1])["files"][0])
            destino = carpeta / f"{cod}_{num}_{corto}{hecho.suffix}"
            hecho.rename(destino)
            print(f"{cod} plano {num} ({corto}): {destino}", flush=True)

    print(f"Terminado con {fallos} fallo(s).", flush=True)
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
