#!/usr/bin/env python3
"""Escribe una ruta en el selector de archivos nativo (X11) que acaba de abrirse.

Sirve cuando el botón "Add file" vive en un iframe que la extensión del navegador
no alcanza (ej. Shopify > Online Store > Import > Upload zip file).

Uso:
  1. wmctrl -l | awk '{print $1}' > /tmp/antes.txt      (antes de abrir el diálogo)
  2. clic en "Add file" desde el navegador
  3. python3 elegir_archivo_dialogo.py /ruta/al/archivo /tmp/antes.txt

Necesita: wmctrl, xclip, python3-xlib. Solo teclea si el diálogo tiene el foco.
"""
import subprocess
import sys
import time

from Xlib import X, XK, display
from Xlib.ext import xtest

ruta, antes = sys.argv[1], set(open(sys.argv[2]).read().split())


def ventanas():
    out = subprocess.run(['wmctrl', '-l'], capture_output=True, text=True).stdout
    return {l.split()[0] for l in out.splitlines() if l.strip()}


nueva = None
for _ in range(20):
    extra = ventanas() - antes
    if extra:
        nueva = extra.pop()
        break
    time.sleep(0.5)
if not nueva:
    sys.exit('no apareció ningún diálogo')

d = display.Display()


def tiene_foco():
    subprocess.run(['wmctrl', '-i', '-a', nueva])
    time.sleep(0.8)
    activa = d.screen().root.get_full_property(
        d.intern_atom('_NET_ACTIVE_WINDOW'), X.AnyPropertyType).value[0]
    return activa == int(nueva, 16)


def tecla(sym, mods=()):
    codes = [d.keysym_to_keycode(XK.string_to_keysym(m)) for m in mods]
    kc = d.keysym_to_keycode(XK.string_to_keysym(sym))
    for c in codes:
        xtest.fake_input(d, X.KeyPress, c)
    xtest.fake_input(d, X.KeyPress, kc)
    xtest.fake_input(d, X.KeyRelease, kc)
    for c in reversed(codes):
        xtest.fake_input(d, X.KeyRelease, c)
    d.sync()
    time.sleep(0.5)


if not tiene_foco():
    sys.exit('el diálogo no tiene el foco, no se tecleó nada')

# xclip queda vivo como dueño del portapapeles: sin DEVNULL cuelga al que lo llama
subprocess.run(['xclip', '-selection', 'clipboard'], input=ruta.encode(),
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
tecla('l', ['Control_L'])  # GTK: abre la caja de ubicación
tecla('a', ['Control_L'])
tecla('v', ['Control_L'])
time.sleep(1)
# el primer Enter a veces solo cierra el autocompletado: se repite mientras siga abierto
for _ in range(3):
    if nueva not in ventanas() or not tiene_foco():
        break
    tecla('Return')
    time.sleep(1.5)
print('diálogo cerrado' if nueva not in ventanas() else 'el diálogo sigue abierto')
