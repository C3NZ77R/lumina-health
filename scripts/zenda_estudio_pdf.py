"""Zenda · identidad de marca y estudio de packaging (16/12/2026) -> PDF horizontal 1280x720.
Usa los artes de zenda_packaging.py (salida/marcas_2026-12-16/zenda_estudio/artes) y las fotos de Flow (mockup_*.jpg).
Fondo verde profundo, títulos Anton, cuerpo Inter (regla de PDFs de Lumina)."""
import pathlib, subprocess, shutil
import zenda_packaging as zp

EST, ART, AS = zp.EST, zp.ART, zp.ASSETS
F = zp.FUENTES
PROF = '#0B3D2E'
P = {p['slug']: p for p in zp.PRODUCTOS}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def cmyk(h):
    r, g, b = (v / 255 for v in rgb(h)); k = 1 - max(r, g, b)
    if k >= 1: return (0, 0, 0, 100)
    return tuple(round(100 * v) for v in ((1 - r - k) / (1 - k), (1 - g - k) / (1 - k), (1 - b - k) / (1 - k), k))


CSS = f"""
@font-face{{font-family:Anton;src:url("file://{F}/anton-0.woff2")}}
@font-face{{font-family:Inter;src:url("file://{F}/inter-1.woff2");font-weight:100 900}}
@page{{size:1280px 720px;margin:0}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:Inter;color:#EAF5EE;background:{PROF};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
section{{width:1280px;height:720px;position:relative;overflow:hidden;page-break-after:always;background:{PROF};padding:64px 72px}}
h1{{font-family:Anton;font-weight:400;font-size:88px;line-height:.95;text-transform:uppercase}}
h2{{font-family:Anton;font-weight:400;font-size:52px;line-height:1;text-transform:uppercase;margin-bottom:22px}}
h3{{font-weight:700;font-size:17px;margin-bottom:6px}}
.k{{font-size:13px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:{zp.ESMERALDA};margin-bottom:12px}}
.s{{color:#B9D3C7;font-size:15px;line-height:1.5}}
.pie{{position:absolute;left:72px;right:72px;bottom:26px;display:flex;justify-content:space-between;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#8FB3A3}}
.card{{background:#114a38;border-radius:18px;padding:20px 22px}}
.img{{display:block;object-fit:contain}}
.cam{{position:absolute;left:0;top:0;width:100%;height:100%}}
.n{{display:inline-flex;width:30px;height:30px;border-radius:50%;background:#FFD23F;color:{zp.AZUL};font-weight:800;font-size:15px;align-items:center;justify-content:center;flex:none}}
.pin{{position:absolute;transform:translate(-50%,-50%);box-shadow:0 0 0 3px {PROF}}}
.li{{display:flex;gap:12px;align-items:flex-start;margin-bottom:11px;font-size:14.5px;line-height:1.4}}
.sw{{border-radius:16px;overflow:hidden;background:#114a38}}
.sw .c{{height:120px;padding:14px 16px;display:flex;flex-direction:column;justify-content:flex-end}}
.sw .c b{{font-family:Anton;font-weight:400;font-size:22px;text-transform:uppercase}}
.sw .d{{padding:12px 16px;font-size:12px;line-height:1.55;color:#B9D3C7}}
"""

n = [0]


def pagina(seccion, cuerpo, fondo=PROF, pie=True):
    n[0] += 1
    p = (f'<div class="pie"><span>Zenda · {seccion}</span><span>Identidad y packaging · 16.12.2026 · {n[0]:02d}</span></div>') if pie else ''
    return f'<section style="background:{fondo}">{cuerpo}{p}</section>'


def img(path, style=''):
    return f'<img class="img" src="file://{path}" style="{style}">'


def pins(lista):
    return ''.join(f'<span class="n pin" style="left:{x}%;top:{y}%">{i}</span>' for i, (x, y) in enumerate(lista, 1))


def leyenda(items):
    return ''.join(f'<div class="li"><span class="n">{i}</span><div><b>{a}</b><br><span class="s" style="font-size:13.5px">{b}</span></div></div>'
                   for i, (a, b) in enumerate(items, 1))


def swatch(nom, h, rol, why, oscuro):
    c = '#F5F1E8' if oscuro else zp.AZUL
    return (f'<div class="sw"><div class="c" style="background:{h};color:{c}"><small style="font-size:11px;letter-spacing:.16em;text-transform:uppercase">{rol}</small><b>{nom}</b></div>'
            f'<div class="d">HEX {h}<br>RGB {", ".join(map(str, rgb(h)))}<br>CMYK {" ".join(map(str, cmyk(h)))}<br><span style="color:#EAF5EE">{why}</span></div></div>')


def build():
    S = []
    # 1 portada
    S.append(pagina('', f'''
      {img(AS / 'logo_azul.png', 'position:absolute;left:72px;top:150px;width:720px')}
      <div style="position:absolute;left:76px;top:390px;font-family:Anton;font-size:40px;color:{zp.AZUL};text-transform:uppercase;line-height:1.1">Identidad de marca<br>y estudio de packaging</div>
      <div style="position:absolute;left:78px;bottom:58px;color:{zp.AZUL};font-size:15px;font-weight:600;letter-spacing:.16em">LUMINA HEALTH · 16.12.2026</div>
      {zp.camino('#FFB48A', 1280, 720, .98, .78, .07).replace('class="cam"', 'class="cam" style="position:absolute;left:0;top:0;width:100%;height:100%"')}
      {img(AS / 'sello_azul.png', 'position:absolute;right:90px;top:120px;height:300px')}''', zp.ESMERALDA, False))

    # 2 idea
    S.append(pagina('La idea', f'''
      <div style="display:grid;grid-template-columns:1.25fr 1fr;gap:56px;height:100%;align-items:center">
        <div><div class="k">La idea</div><h1>Tu camino,<br><span style="color:{zp.ESMERALDA}">cada día.</span></h1>
          <p class="s" style="font-size:17px;margin-top:26px;max-width:600px">Zenda viene de «senda»: el camino angosto que se hace caminando. La marca no promete milagros de una semana;
          acompaña un hábito que se repite. Por eso todo el sistema sale de una sola forma: la diagonal ondulada de la z, que en el empaque se vuelve un camino.</p>
          <div style="display:flex;gap:14px;margin-top:28px">{''.join(f'<div class="card" style="flex:1;padding:16px 18px"><h3>{a}</h3><p class="s" style="font-size:13px">{b}</p></div>' for a, b in
            [('Cercana', 'Minúsculas, formas redondas, se habla de tú.'), ('Constante', 'El hábito es el producto: 30 días, un paso a la vez.'), ('Clara', 'Lo que es, cuánto trae y cómo se toma. Sin promesas.')])}</div></div>
        <div style="background:{zp.ESMERALDA};border-radius:26px;height:520px;position:relative;overflow:hidden">
          {zp.camino('#FFB48A', 470, 520, .85, .35, .14)}
          {img(AS / 'sello_azul.png', 'position:absolute;left:50%;top:50%;height:250px;transform:translate(-50%,-50%)')}</div></div>'''))

    # 3 logotipo
    vers = [(zp.ESMERALDA, 'logo_azul.png', 'Principal'), (zp.AZUL, 'logo_blanco.png', 'Sobre azul noche'),
            (zp.CREMA, 'logo_azul.png', 'Sobre crema'), (zp.AZUL, 'logo_esmeralda.png', 'Acento')]
    S.append(pagina('Logotipo', f'''
      <div class="k">Logotipo</div><h2>El nombre es el logo</h2>
      <div style="display:grid;grid-template-columns:1.35fr 1fr;gap:28px">
        <div style="background:{zp.ESMERALDA};border-radius:22px;height:330px;display:flex;align-items:center;justify-content:center;position:relative">
          <div style="border:2px dashed rgba(11,26,63,.45);padding:44px 52px">{img(AS / 'logo_azul.png', 'width:460px')}</div>
          <div style="position:absolute;left:18px;bottom:12px;color:{zp.AZUL};font-size:12px;font-weight:600">Área de protección: la altura de la z por cada lado</div></div>
        <div class="s" style="font-size:15px">
          <div class="li"><span class="n">1</span><div><b>La z con camino.</b> La diagonal se dobla como una senda. Es el único gesto especial y vive dentro de la letra.</div></div>
          <div class="li"><span class="n">2</span><div><b>Minúsculas redondas y pesadas.</b> Se leen en un sachet pequeño y en una miniatura de TikTok.</div></div>
          <div class="li"><span class="n">3</span><div><b>Azul noche sobre esmeralda.</b> Contraste de 5:1, suficiente para leer de lejos en el estante.</div></div>
          <div class="li"><span class="n">4</span><div><b>Tamaño mínimo.</b> 18 mm de ancho impreso, 80 px en pantalla.</div></div></div></div>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:20px">{''.join(
        f'<div><div style="background:{bg};border-radius:14px;height:92px;display:flex;align-items:center;justify-content:center">{img(AS / f, "width:150px")}</div><div class="s" style="font-size:12px;margin-top:6px">{t}</div></div>' for bg, f, t in vers)}</div>'''))

    # 4 usos incorrectos
    mal = [('Deformarlo', 'transform:scaleX(1.45)'), ('Rotarlo', 'transform:rotate(-14deg)'),
           ('Cambiarle el color', 'filter:invert(28%) sepia(90%) saturate(3000%) hue-rotate(340deg)'), ('Ponerlo sin contraste', 'opacity:.18')]
    S.append(pagina('Usos incorrectos', f'''
      <div class="k">Cuidar el logo</div><h2>Lo que no se hace</h2>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:10px">{''.join(
        f'<div><div style="background:{zp.ESMERALDA};border-radius:18px;height:240px;display:flex;align-items:center;justify-content:center;position:relative;overflow:hidden">{img(AS / "logo_azul.png", "width:200px;" + st)}'
        f'<svg style="position:absolute;inset:0" viewBox="0 0 100 100" preserveAspectRatio="none"><line x1="8" y1="92" x2="92" y2="8" stroke="#E5484D" stroke-width="1.2"/></svg></div>'
        f'<h3 style="margin-top:12px">{t}</h3></div>' for t, st in mal)}</div>
      <p class="s" style="margin-top:24px;max-width:900px">Tampoco se le agregan sombras, contornos, degradados ni lemas pegados. El logo va solo, en uno de los cuatro pares de color de la página anterior.</p>'''))

    # 5 isotipo
    S.append(pagina('Isotipo', f'''
      <div class="k">Isotipo, imagotipo y sello</div><h2>La z sola también es Zenda</h2>
      <div style="display:grid;grid-template-columns:300px 1fr 300px;gap:18px;height:420px">
        <div style="background:{zp.ESMERALDA};border-radius:22px;display:flex;align-items:center;justify-content:center">{img(AS / 'sello_azul.png', 'height:200px')}</div>
        <div style="background:{zp.AZUL};border-radius:22px;display:flex;align-items:center;justify-content:center;gap:36px">{img(AS / 'sello_blanco.png', 'height:120px')}{img(AS / 'logo_blanco.png', 'width:340px')}</div>
        <div style="background:#114a38;border-radius:22px;display:flex;align-items:center;justify-content:center">{img(ART / 'sticker.png', 'width:250px')}</div></div>
      <div style="display:grid;grid-template-columns:300px 1fr 300px;gap:18px;margin-top:14px" class="s">
        <div><b style="color:#EAF5EE">Isotipo.</b> Foto de perfil, favicon, tapa del frasco y esquina de cada empaque.</div>
        <div><b style="color:#EAF5EE">Imagotipo.</b> z y nombre juntos para el encabezado de la tienda, facturas y cajas de envío.</div>
        <div><b style="color:#EAF5EE">Sello.</b> Sticker redondo para cerrar bolsas y cajas.</div></div>'''))

    # 6 paleta
    base = [('Esmeralda', zp.ESMERALDA, 'Principal', 'Cuerpo de todos los empaques. Frío y brillante: no es el verde hoja de siempre.', False),
            ('Azul noche', zp.AZUL, 'Tinta', 'Logo, nombres y textos. Casi negro, más cálido que el negro puro.', True),
            ('Crema', zp.CREMA, 'Apoyo', 'Respaldos, tapas y fondos de la tienda.', False),
            ('Verde profundo', PROF, 'Oscuro', 'Fondos de presentaciones, fotos y modo oscuro.', True)]
    S.append(pagina('Color', f'''
      <div class="k">Paleta</div><h2>Una base fija y un color por línea</h2>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px">{''.join(swatch(*b) for b in base)}</div>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:12px">{''.join(
        f'<div style="display:flex;align-items:center;gap:12px;background:#114a38;border-radius:14px;padding:10px 12px"><div style="width:54px;height:54px;border-radius:12px;background:{p["linea"]}"></div>'
        f'<div style="font-size:12.5px;line-height:1.45"><b style="font-size:14px">{p["nlinea"]} · {p["nombre"]}</b><br><span class="s" style="font-size:12px">HEX {p["linea"]} · CMYK {" ".join(map(str, cmyk(p["linea"])))}</span></div></div>'
        for p in zp.PRODUCTOS)}</div>
      <p class="s" style="margin-top:12px;font-size:13px">El esmeralda y el azul noche no cambian nunca. El color de línea solo vive en el camino, en el sello de porción y en los círculos del calendario: así cada producto se distingue sin romper la familia.</p>'''))

    # 7 tipografía
    S.append(pagina('Tipografía', f'''
      <div class="k">Tipografía</div><h2>Dos familias, cada una con su trabajo</h2>
      <div style="display:grid;grid-template-columns:1.2fr 1fr;gap:20px;height:440px">
        <div class="card" style="padding:30px"><div style="font-family:'League Spartan';font-weight:900;font-size:120px;line-height:.85;color:#FFB48A">creatina</div>
          <div style="font-family:'League Spartan';font-weight:900;font-size:26px;margin:20px 0 6px">League Spartan Black · en minúsculas</div>
          <p class="s">Nombres de producto y titulares. Es la más cercana al logotipo: redonda, pesada y geométrica. Siempre en minúsculas y con el espaciado un poco cerrado.</p>
          <div style="font-family:'League Spartan';font-weight:700;font-size:22px;margin-top:18px">abcdefghijklmnñopqrstuvwxyz 0123456789</div></div>
        <div class="card" style="padding:30px"><div style="font-family:Inter;font-weight:600;font-size:96px;line-height:.9;color:#CDBBFF">Aa</div>
          <div style="font-weight:700;font-size:24px;margin:20px 0 6px">Inter · Regular, SemiBold y Bold</div>
          <p class="s">Descriptores, tablas, modo de uso y textos legales. Clara a 6 puntos, que es el tamaño real de una tabla nutricional.</p>
          <div style="font-size:12px;letter-spacing:.2em;font-weight:600;margin-top:18px">SUPLEMENTO DIETARIO · TU CAMINO, CADA DÍA</div>
          <p style="font-size:14px;margin-top:10px">Mezclar 1 medida (5 g) en 250 ml de agua.</p></div></div>'''))

    # 8 el camino
    S.append(pagina('Gráfico de marca', f'''
      <div class="k">Gráfico de marca</div><h2>El camino</h2>
      <div style="display:grid;grid-template-columns:240px 60px 1fr;align-items:center;gap:10px">
        <div style="background:{zp.ESMERALDA};border-radius:20px;height:240px;display:flex;align-items:center;justify-content:center">{img(AS / 'sello_azul.png', 'height:160px')}</div>
        <div style="font-family:Anton;font-size:52px;text-align:center;color:{zp.ESMERALDA}">→</div>
        <div style="background:{zp.ESMERALDA};border-radius:20px;height:240px;position:relative;overflow:hidden">{zp.camino('#FFB48A', 860, 240, .9, .2, .28)}</div></div>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:26px">{''.join(f'<div class="card"><h3>{a}</h3><p class="s" style="font-size:13.5px">{b}</p></div>' for a, b in
        [('Sale de la z', 'Es la misma curva de la diagonal del logo, estirada a lo ancho del empaque.'),
         ('Siempre sube', 'Entra por la izquierda abajo y sale por la derecha arriba: avanzar.'),
         ('La línea punteada', 'Es el sendero. Va en azul noche al 55 % y nunca se quita.'),
         ('Un camino por pieza', 'Uno solo por cara, en el color de la línea. En la caja de envío van los cuatro juntos.')])}</div>'''))

    # 9 arquitectura frente
    cr = P['creatina']
    S.append(pagina('Arquitectura del frente', f'''
      <div style="display:grid;grid-template-columns:380px 1fr;gap:70px;height:100%;padding-left:14px">
        <div style="position:relative;height:546px">{img(ART / 'creatina_frente.png', 'height:546px')}
          {pins([(-6, 9), (-6, 15), (-6, 41), (-6, 53), (106, 58), (106, 71), (-6, 91), (106, 91)])}</div>
        <div><div class="k">Cómo se arma un empaque</div><h2>Arquitectura del frente</h2>{leyenda([
          ('Tipo de producto', '«Suplemento dietario» arriba y en pequeño: el cliente sabe qué es antes de leer el nombre.'),
          ('Marca', 'Logo en azul noche y el lema. Siempre en el mismo lugar en toda la línea.'),
          ('Nombre del producto', 'El texto más grande del empaque. Se lee a 3 metros en el estante o en una miniatura.'),
          ('Descriptor y sabor', 'Forma (polvo, gomitas, cápsulas) y sabor, en Inter.'),
          ('El camino', 'En el color de la línea: es lo que diferencia un producto de otro de un vistazo.'),
          ('Sello de uso', 'Dato práctico, nunca beneficio de salud: «5 g por porción», «2 al día».'),
          ('Contenido neto', 'Obligatorio en la cara principal. Gramos o unidades.'),
          ('Isotipo', 'La z cierra la composición y firma cada cara.')])}</div></div>'''))

    # 10 arquitectura respaldo
    S.append(pagina('Arquitectura del respaldo', f'''
      <div style="display:grid;grid-template-columns:380px 1fr;gap:70px;height:100%;padding-left:14px">
        <div style="position:relative;height:546px">{img(ART / 'creatina_respaldo.png', 'height:546px')}
          {pins([(106, 7), (-6, 21), (-6, 31), (-6, 50), (106, 40), (-6, 79), (-6, 92), (106, 92)])}</div>
        <div><div class="k">El respaldo informa</div><h2>Arquitectura del respaldo</h2>{leyenda([
          ('Franja de marca', 'Logo, nombre y el camino: el respaldo también se reconoce.'),
          ('Qué es', 'Una frase que describe el producto, sin prometer efectos.'),
          ('Modo de uso', 'Porción, con qué se mezcla y cuántas veces al día.'),
          ('Tabla nutricional', 'Formato de la Resolución 810 de 2021. Valores de la ficha técnica del fabricante.'),
          ('Tu camino de 30 días', 'Calendario para marcar cada toma. Es el hábito hecho objeto.'),
          ('Ingredientes y advertencias', 'Y la leyenda obligatoria de suplemento dietario en negrilla.'),
          ('Registro, lote y vence', 'Registro sanitario INVIMA, lote y fecha de vencimiento.'),
          ('Código de barras', 'EAN-13 de GS1 Colombia (prefijo 770), siempre sobre fondo blanco.')])}</div></div>'''))

    # 11-14 productos
    for slug in ('creatina', 'colageno', 'magnesio', 'omega3'):
        p = P[slug]
        if p['formato'] == 'doypack':
            planos = (f'<div style="display:flex;gap:16px">{img(ART / f"{slug}_frente.png", "height:420px")}{img(ART / f"{slug}_respaldo.png", "height:420px")}</div>'
                      f'<p class="s" style="font-size:12.5px;margin-top:10px">Doypack mate con zíper · 160 × 230 mm · frente y respaldo</p>')
        else:
            planos = (f'{img(ART / f"{slug}_etiqueta.png", "width:620px")}'
                      f'<p class="s" style="font-size:12.5px;margin-top:10px">Etiqueta envolvente · 240 × 90 mm · información | frente | tabla y calendario</p>'
                      f'<div class="card" style="margin-top:18px;padding:16px 18px"><h3>Frasco</h3><p class="s" style="font-size:13.5px">Cuerpo esmeralda mate y tapa crema. La etiqueta continúa el color del frasco, así el camino parece pintado sobre él.</p></div>')
        S.append(pagina(p['nombre'], f'''
          <div style="display:grid;grid-template-columns:470px 1fr;gap:44px;height:100%">
            <div style="border-radius:22px;overflow:hidden;height:592px">{img(EST / f"mockup_{slug}.jpg", "width:100%;height:100%;object-fit:cover")}</div>
            <div><div class="k" style="color:{p['linea']}">Línea {p['nlinea'].lower()} · {p['formato']}</div>
              <h2 style="font-family:'League Spartan';font-weight:900;text-transform:none;font-size:64px;letter-spacing:-.02em">{p['nombre']}</h2>
              {planos}</div></div>'''))

    # 15 familia
    S.append(pagina('Familia', f'''
      {img(EST / 'mockup_familia.jpg', 'position:absolute;inset:0;width:100%;height:100%;object-fit:cover')}
      <div style="position:absolute;left:72px;bottom:70px;background:rgba(11,61,46,.88);border-radius:16px;padding:18px 24px;max-width:520px">
        <div class="k">La familia</div><p style="font-size:15px;line-height:1.45">Un solo verde y un solo azul. El color de cada camino separa los productos sin romper la línea.</p></div>''', PROF, False))

    # 16 ecommerce
    S.append(pagina('E-commerce', f'''
      <div class="k">Tienda en línea</div><h2>Lo que llega a la casa</h2>
      <div style="display:grid;grid-template-columns:400px 400px 250px;gap:30px;align-items:start">
        <div>{img(ART / 'caja_tapa.png', 'width:400px;border-radius:12px')}<p class="s" style="font-size:12.5px;margin-top:8px">Caja de envío · tapa exterior. Los cuatro caminos juntos.</p></div>
        <div>{img(ART / 'caja_interior.png', 'width:400px;border-radius:12px')}<p class="s" style="font-size:12.5px;margin:8px 0 14px">Tapa interior: lo primero que se ve al abrir.</p>
          <div style="display:flex;gap:16px;align-items:center">{img(ART / 'sticker.png', 'width:130px')}<p class="s" style="font-size:12.5px">Sticker de cierre · 7 cm.<br>Cierra la caja y las bolsas de regalo.</p></div></div>
        <div>{img(ART / 'tarjeta.png', 'width:250px;border-radius:10px')}<p class="s" style="font-size:12.5px;margin-top:8px">Tarjeta de bienvenida · 10,5 × 15 cm con el calendario de 30 días.</p></div></div>'''))

    # 17 producción
    S.append(pagina('Para producción', f'''
      <div class="k">Antes de imprimir</div><h2>Lo que falta para producir</h2>
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px">{''.join(f'<div class="card"><h3>{a}</h3><p class="s" style="font-size:13.5px">{b}</p></div>' for a, b in [
        ('Ficha técnica', 'Tabla nutricional, ingredientes, porción y sabor salen de la ficha del fabricante. Los de este estudio son de ejemplo.'),
        ('Registro INVIMA', 'Cada producto necesita su registro antes de imprimir. Si es medicamento o fitoterapéutico, cambia la leyenda y no se pauta.'),
        ('Troqueles del proveedor', 'Medidas reales del doypack, del frasco y de la caja: el arte se ajusta al troquel, no al revés.'),
        ('Logo en vectores', 'El logotipo y la z se redibujan en SVG. Lo de este estudio es imagen.'),
        ('Color de imprenta', 'Elegir Pantone para esmeralda y azul noche y pedir prueba de color en el material final (mate).'),
        ('Códigos de barras', 'Afiliarse a GS1 Colombia para los EAN-13 reales. Los de este estudio son de relleno.')])}</div>
      <p class="s" style="margin-top:18px;font-size:12.5px">Las fotos de producto son referencias hechas con Google Flow a partir de los artes planos. En la foto de familia la IA altera algunos textos pequeños: los textos válidos son los de los artes planos.</p>'''))

    html = EST / 'Zenda_identidad_y_packaging.html'
    html.write_text(f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(S)}</body></html>', encoding='utf-8')
    pdf = EST / 'Zenda_identidad_y_packaging_2026-12-16.pdf'
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={pdf}', f'file://{html}'],
                   check=True, capture_output=True)
    html.unlink()
    shutil.copy(pdf, pathlib.Path.home() / 'Descargas' / pdf.name)
    print(pdf)


if __name__ == '__main__':
    build()
