"""Zenda, variante 16/12/2026: mismo verde esmeralda (#12A36B) con letras azul oscuro (#0B1A3F).
Reusa el armado de marcas_pdf_v4 con solo Zenda y deja un PDF de 7 páginas.
Entrada: salida/marcas_2026-12-15/final_esmeralda_azul/final/zenda_{logo,sello,mockup}.jpg"""
import subprocess, tempfile
from pathlib import Path
import marcas_pdf_v4 as v4

OUT = v4.OUT.parent / 'final_esmeralda_azul'
v4.OUT, v4.FIN, v4.ORDEN = OUT, OUT / 'final', ['zenda']
v4.V4['zenda'].update(
    nombres=('Verde esmeralda', 'Azul noche'),
    porque=('El mismo esmeralda de la versión blanca: verde frío y saturado, más azulado que el verde hoja de Funat o Naturcol.',
            'Azul casi negro para las letras. Se lee firme sobre el esmeralda y le da un aire más serio y premium que el blanco.'),
    mockup='Bolsa y frasco en esmeralda mate con el logo en azul noche y tapa crema. El azul oscuro se lee como etiqueta impresa, sobria.')

v4.build()
full = OUT / 'Marcas_nuevas_v2.pdf'
dest = OUT / 'Zenda_identidad_azul_2026-12-16.pdf'
# portada, 2 de benchmark y vocabulario van antes; la última es la recomendación general
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['pdfseparate', '-f', '5', '-l', '11', str(full), f'{d}/p-%02d.pdf'], check=True)
    subprocess.run(['pdfunite', *sorted(map(str, Path(d).glob('p-*.pdf'))), str(dest)], check=True)
full.unlink()
OUT.joinpath('Marcas_nuevas_v2.html').unlink()
print(dest)
