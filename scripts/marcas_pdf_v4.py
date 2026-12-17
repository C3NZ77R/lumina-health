"""Tercera ronda (15/12/2026): logotipos hechos completos en Google Flow, guiados por el benchmark de 100 marcas.
Entrada: salida/marcas_2026-12-15/v4/final/<slug>_{logo,sello,mockup}.jpg  ->  v4/Marcas_nuevas_v2.pdf"""
import shutil, subprocess
from collections import Counter
from PIL import Image
import marcas_pdf as mp
import marcas_pdf_v2  # noqa: F401  (carga textos de concepto en mp.MARCAS)

OUT = mp.OUT.parent / 'v4'
FIN = OUT / 'final'
BASE = {m['slug']: m for m in mp.MARCAS}


def hexc(c):
    return '#%02X%02X%02X' % c


def fondo_tinta(path):
    """Color de fondo (el más común) y de tinta (el más común lejos del fondo) del logo de Flow."""
    im = Image.open(path).convert('RGB').resize((344, 192))
    px = list(im.getdata())
    bg = Counter(px).most_common(1)[0][0]
    lejos = [p for p in px if sum(abs(a - b) for a, b in zip(p, bg)) > 180]
    return hexc(bg), hexc(Counter(lejos).most_common(1)[0][0])


assert hexc((255, 0, 16)) == '#FF0010'

# slug -> (acento, apoyo, oscuro), trazos del logotipo, estilo de letra, tipografías de apoyo, de quién se aprendió
V4 = dict(
    quinde=dict(
        nombres=('Verde bosque', 'Crema pluma'),
        porque=('Verde profundo con crema: el territorio que el benchmark encontró libre en Colombia. Dice natural sin parecerse al verde medio de Funat o Naturcol.',
                'Neutro cálido para el nombre. Más suave que el blanco puro y se imprime bien en una tinta.'),
        extra=[('Fucsia néctar', '#F0357F', 'Acento de empaque', 'El color de las flores que busca el colibrí. No va en el logo: vive en tapas, botones y sellos de oferta.'),
               ('Turquesa ala', '#35D0C0', 'Apoyo', 'El destello de las plumas. Para diferenciar líneas de producto.'),
               ('Selva nocturna', '#06221D', 'Oscuro', 'Fondo de fotos y modo oscuro de la tienda.')],
        trazos=[('La Q es el colibrí', 'El símbolo no va al lado: está dentro de la primera letra, como la hoja en la i de Goli o la cara en la O de Olly.'),
                ('El punto', 'Un solo punto dentro de la Q hace de ojo. Es el detalle mínimo que vuelve propia la letra.'),
                ('La cola en pico', 'La cola de la Q se alarga recta y fina como el pico del colibrí. Apunta hacia adelante: precisión y dirección.'),
                ('Letras gruesas y geométricas', 'Sans redonda y pesada, legible en una miniatura de TikTok. Las curvas de la U y la D repiten el círculo de la Q.'),
                ('Dos colores planos', 'Sin degradados ni sombras, igual que las marcas que se rediseñaron en los últimos años.')],
        letra='Sans geométrica gruesa en mayúsculas, con la Q redibujada.',
        tipos=[('League Spartan', "font-family:'League Spartan';font-weight:800", 'Titulares', 'La fuente más cercana al logotipo. Geométrica y firme.'),
               ('Inter', "font-family:Inter;font-weight:500", 'Textos y etiquetas', 'Clara en tamaños pequeños, como la tabla nutricional.')],
        sello='La Q sola funciona como ícono: foto de perfil, favicon y tapa del frasco.',
        mockup='El verde oscuro deja que el fucsia marque sabor o línea. El logo no cambia; cambia el color del empaque.'),
    zenda=dict(
        nombres=('Verde esmeralda', 'Blanco'),
        porque=('Verde frío y saturado, de piedra preciosa. Más azulado y brillante que el verde hoja de Funat o Naturcol, así que se distingue en el estante sin dejar de decir natural.',
                'Letras blancas puras: el máximo contraste sobre el esmeralda, legible en sachet, frasco y celular.'),
        extra=[('Durazno', '#FFB48A', 'Acento de empaque', 'El complemento cálido del esmeralda. Para sellos tipo «nuevo», sabores y botones.'),
               ('Crema', '#F5F1E8', 'Apoyo', 'Neutro cálido para tapas, fondos de web y textos sobre foto.'),
               ('Verde profundo', '#0B3D2E', 'Oscuro', 'Fondo de fotos, modo oscuro y textos largos.')],
        trazos=[('La z con camino', 'La diagonal de la z se dobla como una senda. Es el único gesto especial, y está dentro de la letra.'),
                ('Todo en minúsculas', 'Cercana y actual, como Goli, Lemme o Natura. En Colombia casi todas las marcas gritan en mayúsculas.'),
                ('Formas redondas y pesadas', 'Letras rellenas, sin puntas: amables y fáciles de leer en un sachet pequeño.'),
                ('Cinco letras', 'Nombre corto: 15 de las 25 marcas modernas más fuertes tienen 6 letras o menos.')],
        letra='Sans redonda muy gruesa en minúsculas, con la z redibujada.',
        tipos=[('League Spartan Bold', "font-family:'League Spartan';font-weight:700;text-transform:lowercase", 'Titulares en minúsculas', 'Mantiene el tono redondo y cercano del logotipo.'),
               ('Inter', "font-family:Inter;font-weight:500", 'Textos, web y app', 'Tipografía de interfaz: refuerza el carácter digital.')],
        sello='La z sola es el ícono de la marca, pensada para app y tapa.',
        mockup='Bolsa y frasco en esmeralda mate con el logo en blanco y tapa crema. Un solo color fuerte: se reconoce desde lejos.'),
    aurea=dict(
        nombres=('Ébano', 'Oro viejo'),
        porque=('Negro cálido. Hace que el dorado se vea como estampado en caliente.',
                'El significado literal del nombre. Dorado mate, no amarillo brillante: lujo discreto.'),
        extra=[('Rosa nude', '#E8C4B8', 'Acento de empaque', 'Tono de piel sana. Conecta con cosmética.'),
               ('Vino', '#5A1F2E', 'Apoyo', 'Profundidad para ediciones especiales.'),
               ('Marfil', '#F7F0E6', 'Claro', 'Fondo claro de papel fino para web y cajas.')],
        trazos=[('La tilde es una gota', 'El acento de la Á se convierte en una gota: sérum, colágeno, hidratación. Mismo recurso que la raya sobre la e de Aesop.'),
                ('Serif de alto contraste', 'Trazos finos y gruesos como en una cabecera de revista de moda. Ninguna marca colombiana del nicho usa serif editorial.'),
                ('Mucho aire entre letras', 'El espaciado amplio es lo que más separa a las marcas premium de las genéricas en el benchmark.'),
                ('Solo oro sobre negro', 'Dos colores. El lujo está en lo que se quita.')],
        letra='Serif editorial de alto contraste en mayúsculas espaciadas, con la tilde redibujada.',
        tipos=[('Noto Serif Display', "font-family:'Noto Serif Display'", 'Titulares', 'La más cercana al logotipo: alto contraste y elegancia.'),
               ('Noto Serif Display Italic', "font-family:'Noto Serif Display';font-style:italic", 'Frases destacadas', 'La cursiva añade movimiento y feminidad.'),
               ('Lato Light', "font-family:Lato;font-weight:300", 'Textos', 'Fina y limpia; no compite con el serif.')],
        sello='La Á con su gota dentro de un aro fino: sello para tapas y cierre de cajas.',
        mockup='En frasco negro mate con el nombre en dorado se lee como cosmética, no como suplemento.'),
    monteclaro=dict(
        nombres=('Azul páramo', 'Nube'),
        porque=('El azul grisáceo de la montaña a lo lejos. Calma, altura y aire limpio; fuera del verde de siempre.',
                'Blanco cálido de neblina.'),
        extra=[('Sol frailejón', '#F2C14E', 'Acento de empaque', 'El amarillo de la flor del frailejón. El único punto cálido.'),
               ('Niebla salvia', '#B9CDBF', 'Apoyo', 'Verde grisáceo de la vegetación de altura.'),
               ('Piedra', '#16242B', 'Oscuro', 'Gris azulado profundo para textos y fondos.')],
        trazos=[('La O es el sol', 'La O de MONTE va rellena: un sol saliendo dentro del nombre.'),
                ('La A es la montaña', 'La A de CLARO no tiene travesaño y queda como un pico. El paisaje se arma con dos letras.'),
                ('Trazo fino', 'Letras delgadas: ligereza y silencio. Es la marca que no grita.'),
                ('Espaciado muy amplio', 'El aire entre letras es el «claro» del nombre.')],
        letra='Sans geométrica fina en mayúsculas muy espaciadas, con la O rellena y la A sin travesaño.',
        tipos=[('League Spartan', "font-family:'League Spartan';font-weight:400;letter-spacing:.12em", 'Titulares', 'Geométrica y aireada como el logotipo.'),
               ('C059 Italic', "font-family:C059;font-style:italic", 'Frases y citas', 'Serif de libro, serena.'),
               ('Lato', "font-family:Lato", 'Textos', 'Humanista y tranquila.')],
        sello='El sol sobre el pico dentro de un aro: sello de calidad para la tapa.',
        mockup='Etiqueta casi vacía. Entre menos elementos, más cara se ve.'),
    madreselva=dict(
        nombres=('Terracota', 'Crema'),
        porque=('Tono tierra cálido: barro, cerámica, botica. El benchmark lo marcó como color libre en Colombia.',
                'Papel de etiqueta antigua, cálido y artesanal.'),
        extra=[('Verde selva', '#1F5B3A', 'Acento de empaque', 'El follaje. Complementa al terracota y separa líneas de producto.'),
               ('Miel', '#E9B44C', 'Apoyo', 'El néctar de la flor y los remedios caseros.'),
               ('Cacao', '#20140F', 'Oscuro', 'Café profundo para textos y fondos.')],
        trazos=[('La S es un zarcillo', 'La S de SELVA se enrosca como una trepadora. Es la madreselva dentro de la letra.'),
                ('Serif de botica', 'Letras gruesas con remates redondeados, como rótulo de farmacia antigua. Da herencia sin poner fechas falsas.'),
                ('Dos líneas apiladas', 'El bloque compacto cabe en una etiqueta redonda o cuadrada.'),
                ('Crema sobre terracota', 'Dos colores planos, cálidos. Nada de verde con hoja.')],
        letra='Serif gruesa de remates redondeados, apilada en dos líneas, con la S redibujada.',
        tipos=[('URW Bookman Demi', "font-family:'URW Bookman';font-weight:600", 'Titulares', 'La más cercana al logotipo: curvas generosas de botica.'),
               ('Yellowtail', "font-family:Yellowtail;font-size:1.2em", 'Acentos', 'Cursiva de pincel para frases cortas.'),
               ('Lato', "font-family:Lato", 'Textos', 'Redondeada y amable.')],
        sello='La S con zarcillo dentro de un aro, como sello de boticario.',
        mockup='En frasco ámbar con etiqueta terracota se ve como jarabe de botica con historia.'),
)
ORDEN = ['quinde', 'zenda', 'aurea', 'monteclaro', 'madreselva']

CSS2 = """
.full{width:1280px;height:720px;page-break-after:always;overflow:hidden}
.full img{width:1280px;height:720px;object-fit:cover;display:block}
.crop{border-radius:22px;overflow:hidden}
.crop img{display:block;width:100%;height:100%;object-fit:cover}
.sw .c{height:190px}
"""


def build():
    shutil.copytree(mp.FONTS, OUT / 'fonts', dirs_exist_ok=True)
    T = mp.THEME_MASTER
    page = mp.page
    pages, n = [], 1
    img = lambda s, k: f'final/{s}_{k}.jpg'
    tiene = lambda s, k: (FIN / f'{s}_{k}.jpg').exists()

    pages.append(page(T, 'Manual de identidad · segunda ronda', f'''
      <div style="position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;padding:0 72px">
        <div class="kick">Cinco marcas nuevas, guiadas por las 100 mejores del nicho</div>
        <h1 class="big" style="margin-top:20px">Menos dibujo,<br>más <span class="scr" style="font-size:.85em">marca</span></h1>
        <p class="soft" style="font-size:20px;max-width:800px;margin-top:26px">Analizamos 100 marcas de suplementos, bienestar y belleza natural. Lo que hacen bien las mejores quedó aplicado en estas cinco propuestas.</p>
      </div>''', n)); n += 1
    pages.append(page(T, 'Benchmark', '''
      <div class="kick">Lo que hacen las 100 mejores</div>
      <h2>Seis reglas que <span class="scr">se repiten</span></h2>
      <div class="grid" style="grid-template-columns:repeat(3,1fr)">
        <div class="card"><div class="num" style="font-family:Anton;font-size:46px;color:var(--c2)">22 / 25</div><h3>El nombre es el logo</h3><p class="soft">En las marcas modernas (Ritual, AG1, Seed, Huel) casi ninguna usa símbolo aparte.</p></div>
        <div class="card"><div class="num" style="font-family:Anton;font-size:46px;color:var(--c2)">1 letra</div><h3>Un detalle propio</h3><p class="soft">La hoja en la i de Goli, la cara en la O de Olly, la raya sobre la e de Aesop.</p></div>
        <div class="card"><div class="num" style="font-family:Anton;font-size:46px;color:var(--c2)">2 colores</div><h3>Planos, uno neutro</h3><p class="soft">El color fuerte vive en el empaque. Los degradados y las sombras delatan un logo viejo.</p></div>
        <div class="card"><div class="num" style="font-family:Anton;font-size:46px;color:var(--c2)">≤ 6 letras</div><h3>Nombres cortos</h3><p class="soft">15 de 25 marcas modernas: Seed, Olly, Goli, Huel, Bloom.</p></div>
        <div class="card"><div class="num" style="font-family:Anton;font-size:46px;color:var(--c2)">7 / 25</div><h3>La hoja verde ya es de todos</h3><p class="soft">En Latinoamérica 7 de 25 usan verde y 7 una hoja literal. No diferencia.</p></div>
        <div class="card"><div class="num" style="font-family:Anton;font-size:46px;color:var(--c2)">1 sello</div><h3>Ícono secundario</h3><p class="soft">Una versión mínima para tapa, sticker y foto de perfil, como la G de Glossier.</p></div>
      </div>
      <p class="soft" style="font-size:12.5px;margin-top:16px;opacity:.75">Fuente: revisión propia de 100 marcas en 4 grupos de 25. Parte se confirmó con miniaturas y prensa de diseño; cerca de 30 filas quedaron sin verificar y los conteos tienen margen de 1 o 2.</p>''', n)); n += 1
    pages.append(page(T, 'Benchmark', '''
      <div class="kick">Dónde hay espacio en Colombia</div>
      <h2>El hueco que <span class="scr">nadie</span> ocupa</h2>
      <div class="grid" style="grid-template-columns:1fr 1fr 1fr">
        <div class="card"><h3>Lo saturado</h3><p class="soft">Verde medio con hoja (Funat, Naturcol, Labfarve, Medick). Bandera de EE. UU. y caduceo (Healthy America, Millenium). Itálicas deportivas. Lemas y «desde 19xx» pegados al logo.</p></div>
        <div class="card"><h3>Lo libre</h3><p class="soft">Tonos tierra, verde bosque con crema, azul profundo. Serif editorial de alto contraste. Minúsculas cálidas. Fauna y territorio colombiano en trazo simple.</p></div>
        <div class="card"><h3>Lo que separa premium de genérico</h3><p class="soft">Máximo dos colores, uno neutro. Tipografía con mucho aire. Nada de lemas dentro del logo. De las 7 marcas latinas que se ven premium, solo una es colombiana.</p></div>
      </div>
      <div class="grid" style="grid-template-columns:repeat(5,1fr);margin-top:18px">''' + ''.join(
        f'<div class="card" style="padding:14px 16px"><h3 style="font-family:Anton;font-weight:400;font-size:22px;text-transform:uppercase">{BASE[s]["nombre"]}</h3><p class="soft" style="font-size:13px">{t}</p></div>'
        for s, t in [('quinde', 'Detalle en una letra + verde bosque con crema.'), ('zenda', 'Minúsculas cálidas + un color dueño.'), ('aurea', 'Serif editorial + tilde propia.'), ('monteclaro', 'Aire, trazo fino y azul fuera del verde.'), ('madreselva', 'Tono tierra + herencia de botica.')]) + '</div>', n)); n += 1
    pages.append(page(T, 'Vocabulario', '''
      <div class="kick">Antes de empezar</div>
      <h2>Logo, logotipo, isotipo e <span class="scr">imagotipo</span></h2>
      <div class="grid" style="grid-template-columns:repeat(4,1fr);margin-top:14px">
        <div class="card"><h3>Logo</h3><p class="soft">La palabra general para la firma visual de una marca.</p></div>
        <div class="card"><h3>Logotipo</h3><p class="soft">Solo letras: el nombre con un dibujo de letra propio. Aquí es la pieza principal de cada marca.</p></div>
        <div class="card"><h3>Isotipo</h3><p class="soft">Solo símbolo. Aquí es el sello secundario que sale de una letra del logotipo.</p></div>
        <div class="card"><h3>Imagotipo</h3><p class="soft">Símbolo + letras juntos y separables: el sello al lado del logotipo.</p></div>
      </div>''', n)); n += 1

    for i, s in enumerate(ORDEN, 1):
        m, v = BASE[s], V4[s]
        bg, ink = fondo_tinta(FIN / f'{s}_logo.jpg')
        cols = [(v['nombres'][0], bg, 'Principal', v['porque'][0]), (v['nombres'][1], ink, 'Tinta del logo', v['porque'][1])] + v['extra']
        acc, osc = cols[2][1], cols[4][1]
        t = dict(bg=bg, c1=bg, c2=ink if mp._dark(bg) else osc, cl=ink if mp._dark(bg) else osc)
        t2 = dict(bg=osc if mp._dark(osc) else '#14110f', c1=bg, c2=cols[3][1] if mp._dark(acc) else acc, cl='#F5F1E8')
        pages.append(f'<section class="full"><img src="{img(s, "logo")}"></section>'); n += 1
        pages.append(page(t2, f'Marca {i} de 5 · {m["palabras"]}', f'''
          <div class="grid" style="grid-template-columns:1.2fr 1fr;gap:40px;height:100%;align-items:center">
            <div><div class="kick">{m["idea"]}</div>
              <h2 style="font-size:92px;margin-bottom:10px">{m["nombre"]}</h2>
              <p class="scr" style="font-size:42px;margin-bottom:20px">{m["lema"]}</p>
              <p class="soft" style="font-size:16.5px">{m["significado"]}</p></div>
            <div class="grid">
              <div class="card"><h3>Qué dice la marca</h3><p class="soft">{m["dice"]}</p></div>
              <div class="card"><h3>Para quién</h3><p class="soft">{m["publico"]}</p></div>
              <div class="card"><h3>Qué vende mejor</h3><p class="soft">{m["categorias"]}</p></div>
            </div></div>''', n)); n += 1
        pages.append(page(t2, f'{m["nombre"]} · Logotipo', f'''
          <div class="grid" style="grid-template-columns:520px 1fr;gap:44px;align-items:center;height:100%">
            <div class="crop" style="height:420px;background:{bg}"><img src="{img(s, "logo")}" style="object-fit:contain"></div>
            <div><div class="kick">El porqué de cada trazo</div>
              <h2 style="font-size:44px">El nombre <span class="scr">es</span> el logo</h2>
              <ol class="tr">{''.join(f'<li><b>{a}</b><span class="soft">{b}</span></li>' for a, b in v["trazos"])}</ol></div>
          </div>''', n)); n += 1
        if tiene(s, 'sello'):
            pages.append(page(t2, f'{m["nombre"]} · Isotipo e imagotipo', f'''
              <div class="kick">Sello secundario</div>
              <h2 style="font-size:44px;margin-bottom:16px">Isotipo e <span class="scr">imagotipo</span></h2>
              <div class="grid" style="grid-template-columns:400px 1fr;gap:18px">
                <div class="crop" style="height:400px;position:relative"><img src="{img(s, "sello")}"></div>
                <div class="crop" style="height:400px;background:{bg};display:flex;align-items:center;justify-content:center;gap:0">
                  <img src="{img(s, "sello")}" style="width:190px;height:190px;border-radius:50%;flex:none">
                  <img src="{img(s, "logo")}" style="width:560px;height:313px;flex:none"></div>
              </div>
              <p class="soft" style="margin-top:16px;font-size:15px"><b style="color:var(--cl)">Isotipo:</b> {v["sello"]} <b style="color:var(--cl)">Imagotipo:</b> sello y logotipo juntos, para encabezado de tienda, facturas y cajas de envío. Los dos se pueden usar por separado.</p>''', n)); n += 1
        pages.append(page(t2, f'{m["nombre"]} · Colores de marca', f'''
          <div class="kick">Paleta</div>
          <h2 style="font-size:46px;margin-bottom:18px">Colores con <span class="scr">intención</span></h2>
          <div class="grid" style="grid-template-columns:repeat(5,1fr);gap:12px;height:500px">{''.join(
            f'<div class="sw"><div class="c" style="background:{h};color:{"#F5F1E8" if mp._dark(h) else "#14110f"}"><small>{rol}</small><b>{nom}</b></div>'
            f'<div class="d"><code>HEX {h}</code><code>RGB {", ".join(map(str, mp.rgb(h)))}</code><code>CMYK {" ".join(map(str, mp.cmyk(h)))}</code><p class="soft">{why}</p></div></div>'
            for nom, h, rol, why in cols)}</div>''', n)); n += 1
        k = len(v['tipos']) + 1
        pages.append(page(t2, f'{m["nombre"]} · Tipografía', f'''
          <div class="kick">Tipografía</div>
          <h2 style="font-size:46px;margin-bottom:20px">Letras que <span class="scr">hablan</span></h2>
          <div class="grid" style="grid-template-columns:repeat({k},minmax(0,1fr));height:470px">
            <div class="card"><div class="crop" style="height:150px;margin-bottom:16px;background:{bg}"><img src="{img(s, "logo")}" style="object-fit:contain"></div>
              <h3>Logotipo · <span class="soft" style="font-weight:500">letras a medida</span></h3><p class="soft">{v["letra"]} No es una fuente de catálogo: 13 de las 25 marcas modernas más fuertes dibujan o retocan sus letras.</p></div>{''.join(
            f'<div class="card"><div style="{css};font-size:{80 if k < 4 else 62}px;line-height:1.05;color:{acc}">Aa Bb</div>'
            f'<div style="{css};font-size:{20 if k < 4 else 16}px;line-height:1.3;margin:12px 0 18px;word-break:break-all">ABCDEFGHIJKLMNÑOPQRSTUVWXYZ<br>abcdefghijklmnñopqrstuvwxyz 0123456789</div>'
            f'<h3>{nom} · <span class="soft" style="font-weight:500">{uso}</span></h3><p class="soft">{why}</p></div>'
            for nom, css, uso, why in v["tipos"])}</div>''', n)); n += 1
        if tiene(s, 'mockup'):
            pages.append(page(t2, f'{m["nombre"]} · En la vida real', f'''
              <div class="grid" style="grid-template-columns:1fr 540px;gap:44px;align-items:center;height:100%">
                <div><div class="kick">Aplicación</div><h2 style="font-size:52px">Así se vería <span class="scr">en la mano</span> del cliente</h2>
                <p class="soft" style="font-size:17px">{v["mockup"]}</p>
                <p class="soft" style="font-size:12.5px;margin-top:18px;opacity:.7">Imagen de referencia generada en Google Flow a partir del logotipo. No es el empaque final.</p></div>
                <div class="crop" style="width:540px;height:540px;box-shadow:0 30px 60px rgba(0,0,0,.5)"><img src="{img(s, "mockup")}"></div>
              </div>''', n)); n += 1

    pages.append(page(T, 'Siguiente paso', f'''
      <div class="kick">Recomendación</div>
      <h2>Mi apuesta: <span style="color:var(--c2)">QUINDE</span></h2>
      <div class="grid" style="grid-template-columns:1.1fr 1fr;gap:30px">
        <div class="soft" style="font-size:17px">
          <p>Nombre corto, propio de la región y con un detalle (la Q colibrí) que se reconoce en una tapa de frasco. Sirve para todo el catálogo y ocupa un territorio de color que nadie tiene en Colombia.</p>
          <p style="margin-top:14px">ZENDA es la más moderna y la que mejor se ve en un anuncio. ÁUREA y MADRE SELVA funcionan como líneas: Áurea para belleza y cabello, Madre Selva para jarabes y hierbas. MONTE CLARO es la más tranquila y premium.</p>
        </div>
        <div class="card"><h3>Antes de decidir, revisar</h3><ol class="tr" style="margin-top:10px">
          <li><b>Registro en la SIC</b><span class="soft">Buscar el nombre en clase 5 (suplementos) y 3 (cosméticos). No está verificado.</span></li>
          <li><b>Dominio y redes</b><span class="soft">.com / .co y el @ en Instagram y TikTok.</span></li>
          <li><b>Vectorizar</b><span class="soft">El logotipo elegido hay que redibujarlo en vectores (SVG) antes de imprimir. Lo de este manual es imagen.</span></li></ol></div>
      </div>
      <div style="position:absolute;left:72px;right:72px;bottom:64px;display:grid;grid-template-columns:repeat(5,1fr);gap:10px">{''.join(
        f'<div class="crop" style="height:120px;border-radius:14px"><img src="{img(s, "logo")}"></div>' for s in ORDEN)}</div>''', n))

    html = f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Nuevas marcas v2</title><style>{mp.CSS}{CSS2}</style></head><body>{"".join(pages)}</body></html>'
    base = OUT / 'Marcas_nuevas_v2'
    base.with_suffix('.html').write_text(html, encoding='utf-8')
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={base}.pdf',
                    'file://' + str(base) + '.html'], check=True, capture_output=True)
    print(base.with_suffix('.pdf'))


if __name__ == '__main__':
    build()
