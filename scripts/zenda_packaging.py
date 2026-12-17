"""Zenda · estudio de packaging (16/12/2026).
Dibuja en HTML los artes planos de cada empaque (frente y respaldo) y los pasa a PNG con Chrome headless.
Sistema: cuerpo verde esmeralda, logo y textos en azul noche, un color por línea de producto que vive en
«el camino» (la diagonal ondulada de la z convertida en gráfico de marca).
Salida: salida/marcas_2026-12-16/zenda_estudio/artes/*.png
Cantidades, sabores, tabla nutricional y registro son DE EJEMPLO: se reemplazan con la ficha técnica del fabricante."""
import pathlib, random, subprocess

RAIZ = pathlib.Path(__file__).resolve().parent.parent
EST = RAIZ / 'salida/marcas_2026-12-16/zenda_estudio'
ART, ASSETS = EST / 'artes', EST / 'assets'
FUENTES = RAIZ / 'web/assets/fonts'

ESMERALDA, AZUL, CREMA, BLANCO = '#12A36B', '#0B1A3F', '#F5F1E8', '#FFFFFF'
LEYENDA = 'Este producto es un suplemento dietario, no es un medicamento y no suple una alimentación equilibrada.'

# slug, nombre, descriptor, línea (color), formato, contenido, porción, sabor, uso, qué es, filas tabla
PRODUCTOS = [
    dict(slug='magnesio', nombre='magnesio', desc='en gomitas', sabor='frutos rojos', linea='#CDBBFF', nlinea='Lavanda',
         formato='frasco', cont='60 gomitas', porc='2 gomitas', porciones='30 porciones', sello='2 al día',
         que='Gomitas masticables con magnesio, sabor frutos rojos. Una forma fácil de sumar magnesio a tu día.',
         uso='Masticar 2 gomitas al día, preferiblemente en la noche. No exceder la porción indicada.',
         tabla=[('Calorías', '00 kcal'), ('Azúcares', '0 g'), ('Magnesio', '00 mg', '00 %')]),
    dict(slug='creatina', nombre='creatina', desc='monohidratada', sabor='sin sabor', linea='#FFB48A', nlinea='Durazno',
         formato='doypack', cont='300 g', porc='5 g (1 medida)', porciones='60 porciones', sello='5 g por porción',
         que='Creatina monohidratada en polvo, sin sabor. Se mezcla con agua, jugo o tu batido de siempre.',
         uso='Mezclar 1 medida (5 g) en 250 ml de agua o tu bebida favorita. Consumir 1 vez al día.',
         tabla=[('Calorías', '0 kcal'), ('Creatina monohidratada', '5 g')]),
    dict(slug='colageno', nombre='colágeno', desc='hidrolizado + vitamina C', sabor='maracuyá', linea='#FFC7D1', nlinea='Rosa',
         formato='doypack', cont='250 g', porc='10 g (2 medidas)', porciones='25 porciones', sello='con vitamina C',
         que='Colágeno hidrolizado en polvo con vitamina C, sabor maracuyá. Se disuelve en agua fría o al clima.',
         uso='Disolver 2 medidas (10 g) en 200 ml de agua. Consumir 1 vez al día.',
         tabla=[('Calorías', '00 kcal'), ('Proteína', '00 g'), ('Vitamina C', '00 mg', '00 %')]),
    dict(slug='omega3', nombre='omega 3', desc='aceite de pescado', sabor='cápsulas blandas', linea='#FFD65A', nlinea='Sol',
         formato='frasco', cont='60 cápsulas', porc='2 cápsulas', porciones='30 porciones', sello='2 al día',
         que='Cápsulas blandas de aceite de pescado, fuente de omega 3 (EPA y DHA).',
         uso='Tomar 2 cápsulas al día con una comida. No exceder la porción indicada.',
         tabla=[('Calorías', '00 kcal'), ('EPA', '000 mg'), ('DHA', '000 mg')]),
]

CSS = f"""
@font-face{{font-family:Inter;src:url("file://{FUENTES}/inter-1.woff2") format("woff2");font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{background:transparent}}
body{{font-family:Inter,sans-serif;color:{AZUL};-webkit-font-smoothing:antialiased}}
.sp{{font-family:'League Spartan',sans-serif}}
.panel{{position:relative;overflow:hidden}}
.cam{{position:absolute;left:0;top:0;width:100%;height:100%}}
.eye{{font-weight:600;letter-spacing:.18em;text-transform:uppercase}}
table{{border-collapse:collapse;width:100%}}
td{{padding:.32em 0;border-bottom:1px solid currentColor}}
td.r{{text-align:right;font-weight:600;white-space:nowrap;padding-left:.6em}}
"""


def camino(color, w, h, y0=.62, y1=.38, grosor=.075, linea=True, extra=''):
    """La diagonal ondulada de la z hecha banda: entra por la izquierda abajo y sale por la derecha arriba."""
    g = grosor * h
    a, b = y0 * h, y1 * h
    d = (f'M {-0.05*w:.0f} {a:.0f} C {0.28*w:.0f} {a:.0f}, {0.30*w:.0f} {(a+b)/2+0.06*h:.0f}, {0.5*w:.0f} {(a+b)/2:.0f} '
         f'S {0.72*w:.0f} {b:.0f}, {1.05*w:.0f} {b:.0f}')
    centro = (f'<path d="{d}" fill="none" stroke="{AZUL}" stroke-width="{g*0.055:.1f}" stroke-dasharray="{g*0.32:.0f} {g*0.26:.0f}" '
              f'stroke-linecap="round" opacity=".55"/>') if linea else ''
    return (f'<svg class="cam" viewBox="0 0 {w} {h}" preserveAspectRatio="none">{extra}'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{g:.0f}"/>{centro}</svg>')


def barras(w, h, semilla):
    r = random.Random(semilla); x, out = 0, []
    while x < w - 6:
        bw = r.choice([2, 2, 3, 4, 6]); out.append(f'<rect x="{x}" y="0" width="{bw}" height="{h}"/>'); x += bw + r.choice([2, 3, 4, 5])
    fs = w / 13
    return (f'<svg width="{w}" height="{h+fs*1.35:.0f}" viewBox="0 0 {w} {h+fs*1.35:.0f}"><g fill="{AZUL}">{"".join(out)}</g>'
            f'<text x="{w/2}" y="{h+fs*1.15:.0f}" font-size="{fs:.0f}" text-anchor="middle" fill="{AZUL}" font-family="Inter" letter-spacing="3">7 700000 000000</text></svg>')


def seguimiento(n=30, d=34, color=AZUL, linea=None, cols=10):
    pts = ''.join(f'<span style="display:inline-block;width:{d}px;height:{d}px;border-radius:50%;border:3px solid {color};margin:0 9px 12px 0;'
                  f'font:600 {d*0.38:.0f}px Inter;color:{color};text-align:center;line-height:{d-6}px;'
                  f'{"background:" + linea + ";" if linea and i < 3 else ""}">{i+1}</span>' for i in range(n))
    return f'<div style="width:{(d+9)*cols}px">{pts}</div>'


def tabla(p, fs):
    filas = ''.join(f'<tr><td>{f[0]}</td><td class="r">{f[1]}</td><td class="r" style="width:22%">{f[2] if len(f) > 2 else ""}</td></tr>' for f in p['tabla'])
    return (f'<div style="border:3px solid {AZUL};padding:{fs*0.8:.0f}px {fs:.0f}px;font-size:{fs:.0f}px">'
            f'<div class="sp" style="font-weight:900;font-size:{fs*1.9:.0f}px;line-height:1">Información nutricional</div>'
            f'<div style="margin:.4em 0 .3em;border-bottom:6px solid {AZUL};padding-bottom:.4em">Tamaño por porción: {p["porc"]}<br>Porciones por envase: {p["porciones"].split()[0]}</div>'
            f'<table><tr><td style="font-weight:700">Cantidad por porción</td><td></td><td class="r">%VD*</td></tr>{filas}</table>'
            f'<div style="font-size:.78em;margin-top:.5em">*Porcentaje de valor diario. Valores de ejemplo: reemplazar con la ficha técnica.</div></div>')


def frente(p, w, h, s, suelto=True):
    """Cara frontal. s = escala tipográfica. suelto=False: sin fondo ni banda (la pone la etiqueta)."""
    return f"""<div class="panel" style="width:{w}px;height:{h}px;background:{ESMERALDA if suelto else 'transparent'}">
  {camino(p['linea'], w, h, .70, .50, .11) if suelto else ''}
  <div style="position:absolute;left:0;right:0;top:{h*0.085:.0f}px;text-align:center">
    <div class="eye" style="font-size:{22*s:.0f}px;opacity:.8">Suplemento dietario</div>
    <img src="file://{ASSETS}/logo_azul.png" style="width:{w*0.50:.0f}px;margin-top:{h*0.02:.0f}px">
    <div style="font-size:{19*s:.0f}px;letter-spacing:.14em;margin-top:{h*0.012:.0f}px;font-weight:500">TU CAMINO, CADA DÍA</div>
  </div>
  <div style="position:absolute;left:{w*0.08:.0f}px;right:{w*0.08:.0f}px;top:{h*0.36:.0f}px">
    <div class="sp" style="font-weight:900;font-size:{150*s:.0f}px;line-height:.86;letter-spacing:-.02em">{p['nombre']}</div>
    <div style="font-weight:600;font-size:{34*s:.0f}px;margin-top:{h*0.012:.0f}px">{p['desc']}</div>
    <div style="font-weight:400;font-size:{30*s:.0f}px;opacity:.85">{p['sabor']}</div>
  </div>
  <div style="position:absolute;right:{w*0.07:.0f}px;top:{h*0.615:.0f}px;width:{190*s:.0f}px;height:{190*s:.0f}px;border-radius:50%;
       background:{AZUL};color:{p['linea']};display:flex;align-items:center;justify-content:center;text-align:center;
       font-weight:700;font-size:{27*s:.0f}px;line-height:1.1;padding:{18*s:.0f}px">{p['sello']}</div>
  <div style="position:absolute;left:{w*0.08:.0f}px;right:{w*0.08:.0f}px;bottom:{h*0.06:.0f}px;display:flex;justify-content:space-between;align-items:flex-end;border-top:3px solid {AZUL};padding-top:{h*0.018:.0f}px">
    <div><div class="sp" style="font-weight:800;font-size:{56*s:.0f}px;line-height:1">{p['cont']}</div>
         <div style="font-size:{18*s:.0f}px;font-weight:500">{'contenido neto' if 'g' == p['cont'][-1] else p['porciones']}</div></div>
    <img src="file://{ASSETS}/sello_azul.png" style="height:{70*s:.0f}px">
  </div></div>"""


def respaldo(p, w, h, s):
    return f"""<div class="panel" style="width:{w}px;height:{h}px;background:{CREMA}">
  <div style="position:absolute;left:0;top:0;width:100%;height:{h*0.16:.0f}px;background:{ESMERALDA};overflow:hidden">
    {camino(p['linea'], w, int(h*0.16), .75, .35, .28, True)}
    <img src="file://{ASSETS}/logo_azul.png" style="position:absolute;left:{w*0.07:.0f}px;top:{h*0.045:.0f}px;height:{h*0.05:.0f}px">
    <div class="sp" style="position:absolute;right:{w*0.07:.0f}px;top:{h*0.05:.0f}px;font-weight:900;font-size:{56*s:.0f}px">{p['nombre']}</div>
  </div>
  <div style="position:absolute;left:{w*0.07:.0f}px;right:{w*0.07:.0f}px;top:{h*0.185:.0f}px;font-size:{17.5*s:.0f}px;line-height:1.36">
    <div class="eye" style="font-size:{15*s:.0f}px">Qué es</div><p style="margin:.2em 0 .9em">{p['que']}</p>
    <div class="eye" style="font-size:{15*s:.0f}px">Modo de uso</div><p style="margin:.2em 0 .9em">{p['uso']}</p>
    <div style="display:flex;gap:{w*0.05:.0f}px;align-items:flex-start">
      <div style="flex:1.3">{tabla(p, 15*s)}</div>
      <div style="flex:1">
        <div class="eye" style="font-size:{15*s:.0f}px;margin-bottom:.5em">Tu camino de 30 días</div>
        {seguimiento(30, int(27*s), AZUL, p['linea'])}
        <div style="font-size:{14*s:.0f}px;margin-top:.3em">Marca cada día que lo tomas. El hábito se hace caminando.</div>
      </div>
    </div>
    <div style="font-size:{14*s:.0f}px;margin-top:1em;line-height:1.38">
      <b>Ingredientes:</b> según ficha técnica del fabricante.<br>
      <b>Advertencias:</b> manténgase fuera del alcance de los niños. Consérvese en lugar fresco y seco, al abrigo de la luz.
      En embarazo, lactancia o si toma medicamentos, consulte a su médico antes de consumir.<br>
      <b>{LEYENDA}</b>
    </div>
  </div>
  <div style="position:absolute;left:{w*0.07:.0f}px;right:{w*0.07:.0f}px;bottom:{h*0.045:.0f}px;display:flex;justify-content:space-between;align-items:flex-end;font-size:{14*s:.0f}px;line-height:1.45">
    <div>Registro sanitario INVIMA: <b>por asignar</b><br>Lote: ______ · Vence: ______<br>Distribuido por Lumina Health · Hecho en Colombia</div>
    <div style="background:#fff;padding:10px 14px">{barras(int(210*s), int(70*s), p['slug'])}</div>
  </div></div>"""


def etiqueta_frasco(p, s=1.0):
    """Etiqueta envolvente del frasco: [respaldo info | frente | tabla + seguimiento]. 2400 x 900."""
    W, H = 2400, 900
    lado = f"""<div class="panel" style="width:800px;height:{H}px;padding:70px 60px;font-size:22px;line-height:1.42">
      <div style="position:relative"><img src="file://{ASSETS}/logo_azul.png" style="height:44px">
      <div class="eye" style="font-size:16px;margin:28px 0 4px">Qué es</div><p>{p['que']}</p>
      <div class="eye" style="font-size:16px;margin:22px 0 4px">Modo de uso</div><p>{p['uso']}</p>
      <p style="font-size:16px;margin-top:22px"><b>Ingredientes:</b> según ficha técnica del fabricante. <b>Advertencias:</b> manténgase fuera del alcance de los niños.
      Consérvese en lugar fresco y seco. En embarazo, lactancia o con medicamentos, consulte a su médico.</p>
      <p style="font-size:16px;margin-top:12px;font-weight:700">{LEYENDA}</p></div></div>"""
    der = f"""<div class="panel" style="width:800px;height:{H}px;background:{CREMA};padding:60px 60px;font-size:18px">
      <div style="display:flex;gap:36px"><div style="width:410px">{tabla(p, 18)}</div>
      <div><div class="eye" style="font-size:15px;margin-bottom:10px">Tu camino<br>de 30 días</div>{seguimiento(30, 30, AZUL, p['linea'], 6)}</div></div>
      <div style="position:absolute;left:60px;right:60px;bottom:50px;display:flex;justify-content:space-between;align-items:flex-end;font-size:15px;line-height:1.45">
        <div>Registro sanitario INVIMA: <b>por asignar</b><br>Lote: ______ · Vence: ______<br>Distribuido por Lumina Health · Colombia</div>
        <div style="background:#fff;padding:8px 12px">{barras(190, 60, p['slug'])}</div></div></div>"""
    verde = f'<div class="panel" style="width:1600px;height:{H}px;background:{ESMERALDA};display:flex">{camino(p["linea"], 1600, H, .97, .50, .11)}{lado}{frente(p, 800, H, 0.92, False)}</div>'
    return W, H, f'<div style="display:flex">{verde}{der}</div>'


def caja_envio():
    W, H = 2000, 1400
    cams = ''.join(camino(c, W, H, a, b, .085, True) for c, a, b in
                   [('#CDBBFF', .86, .64), ('#FFB48A', .74, .52), ('#FFC7D1', .62, .40), ('#FFD65A', .50, .28)])
    return W, H, f"""<div class="panel" style="width:{W}px;height:{H}px;background:{ESMERALDA}">{cams}
      <img src="file://{ASSETS}/logo_azul.png" style="position:absolute;left:150px;top:150px;width:640px">
      <div class="sp" style="position:absolute;left:150px;top:370px;font-weight:900;font-size:64px;line-height:1">tu camino,<br>cada día.</div>
      <div class="eye" style="position:absolute;right:150px;bottom:110px;font-size:24px">Abre aquí · zenda</div></div>"""


def caja_interior():
    W, H = 2000, 1400
    return W, H, f"""<div class="panel" style="width:{W}px;height:{H}px;background:{AZUL};color:{BLANCO}">
      {camino(ESMERALDA, W, H, .80, .25, .16, False)}
      <div style="position:absolute;left:150px;top:160px">
        <div class="eye" style="font-size:26px;color:{ESMERALDA}">Tu pedido llegó</div>
        <div class="sp" style="font-weight:900;font-size:150px;line-height:.9;margin-top:24px">el primer paso<br>ya lo diste.</div></div>
      <img src="file://{ASSETS}/sello_blanco.png" style="position:absolute;right:160px;bottom:140px;height:220px"></div>"""


def tarjeta():
    W, H = 1050, 1500
    return W, H, f"""<div class="panel" style="width:{W}px;height:{H}px;background:{CREMA};padding:110px 100px">
      <img src="file://{ASSETS}/logo_azul.png" style="height:70px">
      <div class="sp" style="font-weight:900;font-size:104px;line-height:.92;margin:70px 0 30px">gracias por<br>empezar tu<br>camino.</div>
      <p style="font-size:30px;line-height:1.45;max-width:780px">Los cambios que se notan son los que se repiten. Marca aquí tus primeros 30 días.</p>
      <div style="margin-top:50px">{seguimiento(30, 62, AZUL, ESMERALDA)}</div>
      <div style="position:absolute;left:0;bottom:0;width:100%;height:230px;background:{ESMERALDA};overflow:hidden">{camino('#FFB48A', W, 230, .8, .3, .3, True)}</div></div>"""


def sticker():
    W = 900
    texto = 'ZENDA · TU CAMINO, CADA DÍA · ZENDA · TU CAMINO, CADA DÍA · '
    return W, W, f"""<div class="panel" style="width:{W}px;height:{W}px;border-radius:50%;background:{ESMERALDA}">
      <svg class="cam" viewBox="0 0 900 900"><defs><path id="c" d="M450,450 m-345,0 a345,345 0 1,1 690,0 a345,345 0 1,1 -690,0"/></defs>
      <text font-family="Inter" font-weight="600" font-size="50" letter-spacing="9" fill="{AZUL}"><textPath href="#c">{texto}</textPath></text></svg>
      <img src="file://{ASSETS}/sello_azul.png" style="position:absolute;left:50%;top:50%;height:360px;transform:translate(-50%,-50%)"></div>"""


def render(nombre, w, h, cuerpo):
    html = ART / f'{nombre}.html'
    html.write_text(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{cuerpo}</body></html>', encoding='utf-8')
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    '--default-background-color=00000000', f'--window-size={w},{h}', f'--screenshot={ART / (nombre + ".png")}',
                    f'file://{html}'], check=True, capture_output=True)
    html.unlink()
    print(nombre, w, h)


def main():
    ART.mkdir(parents=True, exist_ok=True)
    for p in PRODUCTOS:
        if p['formato'] == 'doypack':
            render(f'{p["slug"]}_frente', 1600, 2300, frente(p, 1600, 2300, 2.2))
            render(f'{p["slug"]}_respaldo', 1600, 2300, respaldo(p, 1600, 2300, 2.2))
        else:
            w, h, c = etiqueta_frasco(p); render(f'{p["slug"]}_etiqueta', w, h, c)
            render(f'{p["slug"]}_frente', 800, 900, frente(p, 800, 900, 0.92))
    for n, f in [('caja_tapa', caja_envio), ('caja_interior', caja_interior), ('tarjeta', tarjeta), ('sticker', sticker)]:
        w, h, c = f(); render(n, w, h, c)


if __name__ == '__main__':
    main()
