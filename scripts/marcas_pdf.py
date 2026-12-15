"""Manual de 5 marcas nuevas (reemplazo de Lumina Health) -> salida/marcas_2026-12-15/Marcas_nuevas.pdf
Los isotipos vienen de Google Flow (negro sobre blanco) y aquí se pasan a PNG transparente en cada color exacto."""
import shutil, subprocess
from pathlib import Path
from PIL import Image, ImageOps

RAIZ = Path(__file__).resolve().parent.parent
OUT = RAIZ / 'salida/marcas_2026-12-15'
FONTS = RAIZ / 'web/assets/fonts'


def cmyk(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    k = 1 - max(r, g, b)
    if k >= 1:
        return 0, 0, 0, 100
    return tuple(round(v * 100) for v in ((1 - r - k) / (1 - k), (1 - g - k) / (1 - k), (1 - b - k) / (1 - k), k))


assert cmyk('#000000') == (0, 0, 0, 100) and cmyk('#FFFFFF') == (0, 0, 0, 0) and cmyk('#FF0000') == (0, 100, 100, 0)


def rgb(hexc):
    return tuple(int(hexc[i:i + 2], 16) for i in (1, 3, 5))


def tinted(src, hexc, slug):
    """Isotipo negro sobre blanco -> PNG transparente del color dado, recortado."""
    dst = OUT / 'iso' / f'{slug}_{hexc[1:]}.png'
    if dst.exists():
        return dst
    g = ImageOps.grayscale(Image.open(src))
    a = g.point(lambda L: max(0, min(255, int((255 - L - 25) * 255 / 200))))
    a = a.crop(a.point(lambda v: 255 if v > 40 else 0).getbbox())
    im = Image.new('RGBA', a.size, rgb(hexc) + (0,))
    im.putalpha(a)
    pad = int(max(a.size) * .06)
    canvas = Image.new('RGBA', (a.width + 2 * pad, a.height + 2 * pad), (0, 0, 0, 0))
    canvas.paste(im, (pad, pad))
    dst.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(dst)
    return dst


# --- Las 5 marcas -----------------------------------------------------------
MARCAS = [
    dict(
        slug='vitae', nombre='VITAÉ', palabras='1 palabra', idea='Energía y vitalidad',
        lema='Energía que se nota.',
        significado='Viene del latín <i>vitae</i>, «de la vida». La tilde en la É corre el acento al final (vi-ta-É) y le da un remate con fuerza, como una exclamación. Es corta, se pronuncia igual en cualquier país y no se parece en nada a Lumina.',
        dice='Habla de rendimiento diario: levantarse con energía, entrenar, aguantar la jornada. Es la marca para los productos que prometen un cambio que la persona siente en el cuerpo.',
        publico='Hombres y mujeres de 25 a 45 años, activos, que compran por TikTok e Instagram y quieren resultados rápidos.',
        categorias='Vitaminas, proteínas, energizantes, colágeno, multivitamínicos.',
        fuente_logo='Anton', css_logo="font-family:Anton;letter-spacing:.06em", texto_logo='VITA<span class="acc">É</span>',
        tipos=[('Anton', "font-family:Anton", 'Titulares y logotipo', 'Condensada y pesada: ocupa poco ancho y grita mucho. Se lee incluso en la miniatura de un video de TikTok, que es donde esta marca se va a jugar la venta.'),
               ('Inter', "font-family:Inter;font-weight:500", 'Textos, etiquetas y web', 'Diseñada para pantallas. Sus letras abiertas se leen en tamaños de 8 pt, como la tabla nutricional de un frasco.')],
        colores=[('Esmeralda vital', '#0F6B4F', 'Principal', 'El verde dice natural y salud, pero este es profundo y azulado: se siente confiable y no infantil. Es el color de la hoja del isotipo.'),
                 ('Coral pulso', '#FF5A4E', 'Acento', 'Es el color del corazón y de la acción. Al ser casi complementario del verde, vibra a su lado y jala la mirada hacia la tilde y los botones de compra.'),
                 ('Lima chispa', '#C8F25C', 'Apoyo', 'Frescura, vitaminas, limón. Destaca en el feed oscuro y sirve para sellos tipo «nuevo» o «+ energía».'),
                 ('Bosque noche', '#08231B', 'Fondo', 'Un casi negro teñido de verde: da aire premium a las fotos de producto y mantiene la familia de color.'),
                 ('Crema hueso', '#F5F1E6', 'Claro', 'El blanco de la marca. Es más cálido que el blanco puro y no cansa la vista en textos largos.')],
        iso_flow='vitae', trazos=[
            ('Contorno de hoja', 'El origen natural de los productos. La punta hacia arriba indica crecimiento.'),
            ('Pulso cardíaco', 'Atraviesa la hoja de lado a lado: la planta convertida en vida y en cuerpo que funciona. Es la promesa de la marca hecha línea.'),
            ('La V interior', 'Inicial de VITAÉ. Nace del pulso y baja hasta la punta, como la energía que entra al cuerpo y se queda.'),
            ('Trazo grueso y constante', 'Un solo grosor en todo el dibujo: firmeza y constancia. Además aguanta reducirse a favicon sin perderse.'),
            ('Aberturas laterales', 'La hoja no se cierra del todo: deja respirar la forma y le quita rigidez.')]),
    dict(
        slug='kuyay', nombre='KUYAY', palabras='1 palabra', idea='Cuidado ancestral',
        lema='Cuidarte es quererte.',
        significado='En quechua <i>kuyay</i> significa «amar» y también «cuidar con cariño». Es una palabra viva en los Andes, fácil de decir (ku-YAI) y con una historia que se puede contar en cada empaque.',
        dice='Habla de sabiduría de las plantas, de la abuela que sabía qué hierba servía para qué. Es la marca del bienestar con raíz latinoamericana: cálida, cercana y con orgullo de origen.',
        publico='Mujeres y familias de 30 a 60 años que confían en lo natural y en la tradición, y compran también para sus papás.',
        categorias='Jarabes, tónicos, tés, infusiones, gotas y esencias.',
        fuente_logo='URW Bookman', css_logo="font-family:'URW Bookman';font-weight:600;letter-spacing:.08em", texto_logo='KUYAY',
        tipos=[('URW Bookman Demi', "font-family:'URW Bookman';font-weight:600", 'Logotipo y titulares', 'Serif robusta de curvas suaves. Recuerda los rótulos de botica antigua y las letras talladas: transmite oficio y tradición sin verse vieja.'),
               ('Lato', "font-family:Lato", 'Textos y etiquetas', 'Humanista y redondeada, se siente amable. Equilibra la seriedad del serif con un tono cercano.')],
        colores=[('Terracota', '#B9502F', 'Principal', 'El color del barro y de la cerámica andina. Habla de tierra, de manos que trabajan y de algo hecho con cuidado.'),
                 ('Ocre Inti', '#E3A33B', 'Acento', 'El sol (Inti) y el maíz. Aporta calidez y luz, y resalta precios y llamados a la acción sobre el terracota.'),
                 ('Maíz morado', '#5E2B5F', 'Apoyo', 'El de la chicha morada, rico en antioxidantes. Le da a la marca un punto distinto y elegante que ninguna marca natural verde tiene.'),
                 ('Tierra honda', '#2A1711', 'Fondo', 'Café casi negro, como la tierra fértil. Fondo para fotos de producto y redes.'),
                 ('Lana cruda', '#F3E8D6', 'Claro', 'El tono de la lana de alpaca sin teñir: natural, artesanal y suave a la vista.')],
        iso_flow='kuyay', trazos=[
            ('Dos manos abiertas', 'Son las manos que cuidan y que ofrecen. Juntas cierran el gesto de entregar algo valioso.'),
            ('El corazón', 'Las manos al unirse dibujan un corazón: es el significado literal de <i>kuyay</i>, amar.'),
            ('La chakana', 'La cruz andina escalonada en el centro. Representa los cuatro puntos cardinales y el equilibrio entre el mundo de arriba y el de abajo; aquí es la semilla protegida.'),
            ('Escalones', 'Los quiebres en ángulo recto de la chakana vienen de los tejidos andinos. Dan identidad cultural sin caer en lo folclórico.')]),
    dict(
        slug='equilibra', nombre='EQUILIBRA', palabras='1 palabra', idea='Balance con ciencia',
        lema='Tu cuerpo en su punto.',
        significado='Es el verbo «equilibrar» conjugado: la marca no promete equilibrio, lo hace. Es una palabra del español común, así que se entiende a la primera y suena seria, casi de farmacia.',
        dice='Habla de bienestar integral con respaldo: dormir bien, digerir bien, manejar el estrés, regular el cuerpo. Es la marca de los productos que se toman a diario y por largo tiempo.',
        publico='Adultos de 28 a 55 años que leen etiquetas, comparan ingredientes y desconfían de las promesas milagrosas.',
        categorias='Suplementos para sueño, estrés, digestión, fibras, magnesio, omega.',
        fuente_logo='League Spartan', css_logo="font-family:'League Spartan';font-weight:800;letter-spacing:.12em", texto_logo='EQUILIBRA',
        tipos=[('League Spartan', "font-family:'League Spartan';font-weight:800", 'Logotipo y titulares', 'Geométrica, construida con círculos y rectas casi perfectas. Esa precisión transmite método y ciencia, que es justo lo que esta marca vende.'),
               ('Inter', "font-family:Inter;font-weight:500", 'Textos, fichas y tablas', 'Neutra y muy legible. Ideal para fichas técnicas, dosis y tablas comparativas.')],
        colores=[('Azul profundo', '#14365C', 'Principal', 'El azul de la confianza, de la farmacia y del laboratorio. Saca a la marca del cliché de «todo verde» de lo natural.'),
                 ('Menta clínica', '#6CD4B6', 'Acento', 'Frescura y limpieza. Es el punto de salud y de vida sobre el azul serio, y conecta con la hoja del isotipo.'),
                 ('Lavanda calma', '#B6A8F0', 'Apoyo', 'Asociada al sueño y a la relajación. Sirve para la línea de descanso y estrés, y suaviza la paleta.'),
                 ('Tinta', '#0A1626', 'Fondo', 'Azul noche para fondos y textos largos. Más sofisticado que el negro.'),
                 ('Niebla', '#EDF3F6', 'Claro', 'Un claro apenas azulado, limpio como un consultorio pero sin frialdad.')],
        iso_flow='equilibra', trazos=[
            ('Piedras apiladas', 'Una apacheta o cairn: piedras que se sostienen una sobre otra. El equilibrio se construye por capas, igual que un hábito.'),
            ('Formas redondeadas', 'Sin puntas ni aristas: nada agresivo, todo amable con el cuerpo.'),
            ('La hoja en la cima', 'Lo natural corona el proceso. Es el resultado que aparece cuando lo de abajo está en su sitio.'),
            ('Círculo abierto', 'El ciclo del cuerpo y la idea de algo completo. Va abierto porque el bienestar no es un sistema cerrado: siempre se puede ajustar.')]),
    dict(
        slug='raizviva', nombre='RAÍZ VIVA', palabras='2 palabras', idea='Origen botánico',
        lema='Natural desde la raíz.',
        significado='Dos palabras que se entienden solas: la raíz es el origen, lo que no se ve y alimenta todo; «viva» dice que el producto conserva su fuerza. Juntas suenan a algo fresco, recién sacado de la tierra.',
        dice='Habla de ingredientes puros: hierbas, raíces, extractos, cúrcuma, jengibre, moringa. Es la marca de lo botánico sin adornos, para quien quiere saber exactamente de qué planta viene lo que se toma.',
        publico='Personas de 25 a 50 años interesadas en lo orgánico, la cocina saludable y los remedios de plantas.',
        categorias='Polvos, fibras, cápsulas de hierbas, extractos, jabones naturales.',
        fuente_logo='Anton + Yellowtail', css_logo="font-family:Anton;letter-spacing:.05em", texto_logo='RAÍZ <span class="scr">Viva</span>',
        tipos=[('Anton', "font-family:Anton", '«RAÍZ» y titulares', 'Pesada y vertical como un tronco: es la parte firme del nombre, la que sostiene.'),
               ('Yellowtail', "font-family:Yellowtail;font-size:1.25em", '«Viva» y acentos', 'Cursiva de trazo continuo, como una enredadera creciendo. El choque entre las dos letras cuenta la marca: raíz firme, vida en movimiento.'),
               ('Lato', "font-family:Lato", 'Textos', 'Humanista y tranquila para descripciones e ingredientes.')],
        colores=[('Verde musgo', '#3F6B30', 'Principal', 'Verde de hoja real, terroso, nada fosforescente. Dice planta y campo sin parecer químico.'),
                 ('Raíz tostada', '#8B5A3C', 'Secundario', 'El color de la raíz y de la madera. Ancla el verde y aporta calidez de algo hecho a mano.'),
                 ('Cúrcuma', '#F2B705', 'Acento', 'El amarillo de la cúrcuma y el polen. Es el destello que hace vender: precios, sellos y botones.'),
                 ('Suelo', '#1D1A12', 'Fondo', 'Negro de tierra mojada. Hace brillar el verde y el amarillo en las fotos.'),
                 ('Arena', '#EFE5D0', 'Claro', 'Papel kraft y semilla seca: el blanco orgánico de la marca.')],
        iso_flow='raizviva', trazos=[
            ('El brote', 'Dos hojas que se abren hacia arriba: crecimiento y frescura, lo «vivo» del nombre.'),
            ('Línea de tierra', 'La horizontal divide lo que se ve de lo que alimenta. Es la base firme de la marca.'),
            ('Raíces en espejo', 'Lo de abajo repite lo de arriba: lo que no se ve sostiene lo que se ve. Por eso el producto funciona.'),
            ('Simetría', 'El símbolo se lee como un árbol de la vida completo. La simetría da calma y sensación de equilibrio natural.')]),
    dict(
        slug='alba', nombre='ALBA NATURAL', palabras='2 palabras', idea='Nuevo comienzo',
        lema='Cada mañana empieza contigo.',
        significado='El alba es la primera luz del día. Conserva la idea de luz que tenía Lumina, pero nadie la conecta con el nombre anterior. «Natural» aclara la categoría y ayuda en búsquedas de Google y Shopify.',
        dice='Habla de rutina, de autocuidado y de empezar bien el día. Es la marca más femenina y estética de las cinco: piel, cabello, belleza que se ve desde adentro.',
        publico='Mujeres de 22 a 45 años que siguen rutinas de autocuidado en redes y compran por estética tanto como por función.',
        categorias='Cuidado capilar, cuidado personal, colágeno, biotina, belleza.',
        fuente_logo='Noto Serif Display + League Spartan', css_logo="font-family:'Noto Serif Display';font-style:italic;font-weight:500", texto_logo='Alba <span class="sub">NATURAL</span>',
        tipos=[('Noto Serif Display Italic', "font-family:'Noto Serif Display';font-style:italic", '«Alba» y titulares', 'Serif de alto contraste e inclinada: elegante, femenina y con aire editorial de revista de belleza.'),
               ('League Spartan Light', "font-family:'League Spartan';font-weight:300;letter-spacing:.3em", '«NATURAL» y subtítulos', 'Geométrica, fina y espaciada. Equilibra la curva de la cursiva con orden y modernidad.'),
               ('Inter', "font-family:Inter", 'Textos', 'Legible y neutra para descripciones y modo de uso.')],
        colores=[('Naranja amanecer', '#FF8A3D', 'Principal', 'El primer sol: optimismo, energía suave y calidez. Es el color del isotipo sobre fondos claros y de los botones de compra.'),
                 ('Rosa alba', '#F5B3A5', 'Secundario', 'El rosado del cielo justo antes de salir el sol. Aporta delicadeza y conecta con piel y belleza.'),
                 ('Índigo madrugada', '#2C2E6F', 'Contraste', 'La noche que se va. Da profundidad y seriedad, y hace que el naranja brille más.'),
                 ('Noche', '#13132F', 'Fondo', 'Fondo nocturno para que la marca «amanezca» encima.'),
                 ('Luz de mañana', '#FFF3E3', 'Claro', 'Blanco cálido de primera hora. Limpio y luminoso, sin el frío del blanco puro.')],
        iso_flow='alba', trazos=[
            ('Medio sol', 'El sol asomando: un comienzo, no un final. Es la idea de empezar de nuevo cada día.'),
            ('Horizonte recto', 'Línea limpia que da calma y estabilidad. Separa la noche del día.'),
            ('Rayos en forma de hoja', 'La luz de esta marca es natural: cada rayo es una hoja. Une belleza y origen vegetal en un solo gesto.'),
            ('Abanico', 'Los rayos se abren como un abanico: expansión, brillo y algo que florece.')]),
]

# ---------------------------------------------------------------------------
CSS = """
@font-face{font-family:Anton;src:url(fonts/anton-0.woff2) format('woff2')}
@font-face{font-family:Inter;src:url(fonts/inter-1.woff2) format('woff2');font-weight:100 900}
@font-face{font-family:Yellowtail;src:url(fonts/yellowtail-2.woff2) format('woff2')}
@page{size:1280px 720px;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#0b0b10}
body{font-family:Inter,sans-serif;color:var(--cl);-webkit-print-color-adjust:exact;print-color-adjust:exact;font-size:16px;line-height:1.45}
.p{color:var(--cl);width:1280px;height:720px;position:relative;overflow:hidden;page-break-after:always;padding:70px 72px 64px;
  background:radial-gradient(900px 560px at 100% 0%,color-mix(in srgb,var(--c1) 38%,transparent),transparent 62%),
             radial-gradient(700px 480px at 0% 100%,color-mix(in srgb,var(--c2) 16%,transparent),transparent 60%),var(--bg)}
.top{position:absolute;top:28px;left:72px;right:72px;display:flex;justify-content:space-between;font-size:11.5px;letter-spacing:.24em;text-transform:uppercase;opacity:.7}
.foot{position:absolute;bottom:24px;left:72px;right:72px;display:flex;justify-content:space-between;font-size:11.5px;opacity:.5}
h1,h2{font-family:Anton;font-weight:400;text-transform:uppercase;line-height:.95}
h2{font-size:56px;margin-bottom:22px}
.scr{font-family:Yellowtail;text-transform:none;color:var(--c2);letter-spacing:0;font-weight:400}
.kick{font-size:12.5px;letter-spacing:.26em;text-transform:uppercase;color:var(--c2);font-weight:700;margin-bottom:12px}
.soft{color:color-mix(in srgb,var(--cl) 74%,transparent)}
.card{background:color-mix(in srgb,var(--cl) 6%,transparent);border:1px solid color-mix(in srgb,var(--cl) 14%,transparent);border-radius:20px;padding:20px 22px}
.card h3{font-size:16px;font-weight:750;margin-bottom:5px}
.card p{font-size:14.5px}
.grid{display:grid;gap:16px}
.acc{color:var(--c2)}
.sub{font-family:'League Spartan';font-style:normal;font-weight:300;font-size:.32em;letter-spacing:.42em;vertical-align:middle;margin-left:.3em}
.big{font-size:150px;line-height:.9}
.sw{border-radius:18px;overflow:hidden;border:1px solid color-mix(in srgb,var(--cl) 14%,transparent);display:flex;flex-direction:column}
.sw .c{height:200px;padding:14px 16px;display:flex;flex-direction:column;justify-content:flex-end}
.sw .c b{font-family:Anton;font-weight:400;font-size:24px;text-transform:uppercase;line-height:1}
.sw .c small{font-size:11px;letter-spacing:.18em;text-transform:uppercase;opacity:.8}
.sw .d{padding:14px 16px;background:color-mix(in srgb,var(--cl) 5%,transparent);font-size:13px;flex:1}
.sw .d code{font-family:Inter;font-weight:700;font-size:13.5px;display:block;line-height:1.55}
.sw .d p{margin-top:10px;font-size:13.2px;line-height:1.42}
.logo{display:flex;align-items:center;justify-content:center;border-radius:20px;position:relative}
.logo .lbl{position:absolute;top:12px;left:16px;font-size:10.5px;letter-spacing:.22em;text-transform:uppercase;font-weight:700;opacity:.75}
ol.tr{list-style:none;counter-reset:t}
ol.tr li{counter-increment:t;position:relative;padding-left:42px;margin:0 0 12px;font-size:14px}
ol.tr li:before{content:counter(t);position:absolute;left:0;top:0;width:28px;height:28px;border-radius:50%;background:var(--c2);color:var(--bg);font-family:Anton;font-size:15px;display:flex;align-items:center;justify-content:center}
ol.tr li b{display:block;font-size:15px}
"""

THEME_MASTER = dict(bg='#0d0b14', c1='#5b2bd6', c2='#ffcf4a', cl='#f6f1e8')


def page(theme, top, body, n):
    st = ';'.join(f'--{k}:{v}' for k, v in theme.items())
    return (f'<section class="p" style="{st}"><div class="top"><span>{top}</span><span>Propuesta de marca · 15.12.2026</span></div>'
            f'{body}<div class="foot"><span>Nuevas marcas · reemplazo de Lumina Health</span><span>{n:02d}</span></div></section>')


def theme(m):
    c = [x[1] for x in m['colores']]
    return dict(bg=c[3], c1=c[0], c2=c[m.get('acc_i', 2 if m['slug'] == 'raizviva' else 1)], cl=c[4])


def logo_html(m, color, size=74):
    return f'<span style="{m["css_logo"]};font-size:{size}px;color:{color};white-space:nowrap;line-height:1">{m["texto_logo"]}</span>'


def build():
    shutil.copytree(FONTS, OUT / 'fonts', dirs_exist_ok=True)
    pages, n = [], 1
    T = THEME_MASTER
    # Portada
    pages.append(page(T, 'Manual de identidad', f'''
      <div style="position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;padding:0 72px">
        <div class="kick">Cinco caminos para la nueva marca</div>
        <h1 class="big" style="margin-top:28px">Adiós <span class="scr" style="font-size:.8em">Lumina,</span><br>hola marca nueva</h1>
        <p class="soft" style="font-size:20px;max-width:760px;margin-top:26px">Cinco nombres, cinco ideas distintas. Cada una con su isotipo, logotipo, imagotipo, paleta en RGB y CMYK, tipografías y el porqué de cada decisión.</p>
      </div>
      <div style="position:absolute;right:72px;bottom:90px;display:flex;gap:14px">{''.join(f'<img src="{tinted(iso_src(m), theme(m)["c2"], m["slug"]).relative_to(OUT)}" style="height:64px">' for m in MARCAS)}</div>''', n)); n += 1
    # Por qué
    pages.append(page(T, 'El porqué', f'''
      <div class="kick">La razón del cambio</div>
      <h2>Una tienda propia <span class="scr">sin rastro</span> de la bodega</h2>
      <div class="grid" style="grid-template-columns:1.2fr 1fr;gap:28px;margin-top:10px">
        <div class="soft" style="font-size:18px">
          <p>Lumina Health es el nombre que ven los dropshippers en Dropi. Si la tienda online usa el mismo nombre, cualquiera de ellos la encuentra, compara precios y llega pidiendo rebaja.</p>
          <p style="margin-top:16px">La salida es que la venta directa tenga una marca propia, sin ninguna pista visual ni verbal de Lumina: otro nombre, otros colores, otra tipografía. Las cinco propuestas cumplen esa regla y cada una apunta a un cliente distinto.</p>
        </div>
        <div class="grid">{''.join(f'<div class="card" style="display:flex;justify-content:space-between;align-items:center"><span style="font-family:Anton;font-size:26px;text-transform:uppercase">{m["nombre"]}</span><span class="soft" style="font-size:13px;text-align:right">{m["idea"]}<br><small>{m["palabras"]}</small></span></div>' for m in MARCAS)}</div>
      </div>''', n)); n += 1
    # Glosario
    pages.append(page(T, 'Vocabulario', '''
      <div class="kick">Antes de empezar</div>
      <h2>Logo, logotipo, isotipo, <span class="scr">imagotipo</span> e isologo</h2>
      <div class="grid" style="grid-template-columns:repeat(5,1fr);margin-top:14px">
        <div class="card"><h3>Logo</h3><p class="soft">La palabra general para la firma visual de una marca. En la calle se usa para todo lo de abajo.</p></div>
        <div class="card"><h3>Logotipo</h3><p class="soft">Solo letras. El nombre escrito con una tipografía y un tratamiento propios. Ejemplo: Google, Coca-Cola.</p></div>
        <div class="card"><h3>Isotipo</h3><p class="soft">Solo símbolo, sin letras. Se reconoce aunque no diga el nombre. Ejemplo: la manzana de Apple.</p></div>
        <div class="card"><h3>Imagotipo</h3><p class="soft">Símbolo + letras uno al lado del otro, y se pueden separar. Ejemplo: Nike con su chulo y su nombre.</p></div>
        <div class="card"><h3>Isologo</h3><p class="soft">Símbolo y letras fundidos en una sola pieza que no se separa. Ejemplo: Burger King.</p></div>
      </div>
      <p class="soft" style="margin-top:26px;font-size:16px;max-width:900px">Cada marca de este manual trae su isotipo (hecho en Google Flow y pasado a los colores exactos), su logotipo y su imagotipo en versión horizontal y vertical. El isotipo solo sirve para la foto de perfil, el favicon y el sello del empaque.</p>''', n)); n += 1

    for i, m in enumerate(MARCAS, 1):
        t = theme(m)
        c = [x[1] for x in m['colores']]
        main, acc, light, dark = c[0], t['c2'], c[4], c[3]
        iso_acc = tinted(iso_src(m), acc, m['slug']).relative_to(OUT)
        iso_main = tinted(iso_src(m), main, m['slug']).relative_to(OUT)
        iso_light = tinted(iso_src(m), light, m['slug']).relative_to(OUT)
        iso_dark = tinted(iso_src(m), dark, m['slug']).relative_to(OUT)
        # 1. Concepto
        pages.append(page(t, f'Marca {i} de 5 · {m["palabras"]}', f'''
          <div class="grid" style="grid-template-columns:1.25fr 1fr;gap:40px;height:100%;align-items:center">
            <div>
              <div class="kick">{m["idea"]}</div>
              <div style="margin-bottom:18px">{logo_html(m, light, 104)}</div>
              <p class="scr" style="font-size:44px;margin-bottom:22px">{m["lema"]}</p>
              <p class="soft" style="font-size:16.5px">{m["significado"]}</p>
            </div>
            <div class="grid">
              <div class="card"><h3>Qué dice la marca</h3><p class="soft">{m["dice"]}</p></div>
              <div class="card"><h3>Para quién</h3><p class="soft">{m["publico"]}</p></div>
              <div class="card"><h3>Qué vende mejor</h3><p class="soft">{m["categorias"]}</p></div>
            </div>
          </div>''', n)); n += 1
        # 1b. Portada de marca a sangre
        pages.append(f'<section class="p" style="padding:0;background:{main};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:26px">'
                     f'<img src="{iso_light}" style="height:300px">{logo_html(m, light, 110)}'
                     f'<p style="font-family:Yellowtail;font-size:40px;color:{acc if acc != main else light}">{m["lema"]}</p></section>'); n += 1
        # 2. Isotipo + trazos
        pages.append(page(t, f'{m["nombre"]} · Isotipo', f'''
          <div class="grid" style="grid-template-columns:430px 1fr;gap:46px;align-items:center;height:100%">
            <div class="logo" style="height:500px;background:color-mix(in srgb,{light} 6%,transparent);border:1px solid color-mix(in srgb,{light} 14%,transparent)">
              <span class="lbl">Isotipo</span><img src="{iso_acc}" style="max-width:330px;max-height:360px">
            </div>
            <div>
              <div class="kick">El porqué de cada trazo</div>
              <h2 style="font-size:46px">Un símbolo que <span class="scr">cuenta</span> la marca</h2>
              <ol class="tr">{''.join(f'<li><b>{a}</b><span class="soft">{b}</span></li>' for a, b in m["trazos"])}</ol>
            </div>
          </div>''', n)); n += 1
        # 3. Logotipo + imagotipo + versiones
        pages.append(page(t, f'{m["nombre"]} · Logotipo e imagotipo', f'''
          <div class="kick">Firmas de la marca</div>
          <div class="grid" style="grid-template-columns:1fr 1fr;grid-template-rows:200px 200px;gap:16px;margin-top:6px">
            <div class="logo" style="background:{dark};border:1px solid color-mix(in srgb,{light} 14%,transparent)"><span class="lbl" style="color:{light}">Logotipo</span>{logo_html(m, light, 78)}</div>
            <div class="logo" style="background:{dark};border:1px solid color-mix(in srgb,{light} 14%,transparent);gap:22px"><span class="lbl" style="color:{light}">Imagotipo horizontal</span><img src="{iso_acc}" style="height:104px">{logo_html(m, light, 64)}</div>
            <div class="logo" style="background:{light};flex-direction:column;gap:6px"><span class="lbl" style="color:{dark}">Imagotipo vertical · fondo claro</span><img src="{iso_main}" style="height:96px">{logo_html(m, main, 46)}</div>
            <div class="logo" style="background:{main};gap:20px"><span class="lbl" style="color:{light}">Versión monocromática</span><img src="{iso_light}" style="height:96px">{logo_html(m, light, 56)}</div>
          </div>
          <p class="soft" style="margin-top:18px;font-size:14.5px">Logotipo en {m["fuente_logo"]}. El imagotipo horizontal va en web, encabezado de tienda y facturas; el vertical en etiquetas y empaques; la versión de un solo color para sellos, bordados y fondos de foto.</p>''', n)); n += 1
        # 4. Color
        pages.append(page(t, f'{m["nombre"]} · Colores de marca', f'''
          <div class="kick">Paleta</div>
          <h2 style="font-size:46px;margin-bottom:18px">Colores con <span class="scr">intención</span></h2>
          <div class="grid" style="grid-template-columns:repeat(5,1fr);gap:12px;height:500px">{''.join(
            f'<div class="sw"><div class="c" style="background:{h};color:{light if k in (0, 2, 3) and _dark(h) else dark}"><small>{rol}</small><b>{nom}</b></div>'
            f'<div class="d"><code>HEX {h}</code><code>RGB {", ".join(map(str, rgb(h)))}</code><code>CMYK {" ".join(map(str, cmyk(h)))}</code><p class="soft">{why}</p></div></div>'
            for k, (nom, h, rol, why) in enumerate(m["colores"]))}</div>''', n)); n += 1
        # 5. Tipografía
        pages.append(page(t, f'{m["nombre"]} · Tipografía', f'''
          <div class="kick">Tipografía</div>
          <h2 style="font-size:46px;margin-bottom:20px">Letras que <span class="scr">hablan</span></h2>
          <div class="grid" style="grid-template-columns:repeat({len(m["tipos"])},minmax(0,1fr));height:470px">{''.join(
            f'<div class="card"><div style="{css};font-size:{96 if len(m["tipos"]) < 3 else 78}px;line-height:1.05;color:{acc}">Aa Bb</div>'
            f'<div style="{css};font-size:{24 if len(m["tipos"]) < 3 else 18}px;line-height:1.3;margin:14px 0 22px;word-break:break-all">ABCDEFGHIJKLMNÑOPQRSTUVWXYZ<br>abcdefghijklmnñopqrstuvwxyz 0123456789</div>'
            f'<h3>{nom} · <span class="soft" style="font-weight:500">{uso}</span></h3><p class="soft">{why}</p></div>'
            for nom, css, uso, why in m["tipos"])}</div>''', n)); n += 1

        # 6. Mockup (si existe salida/.../mockups/<slug>.jpg)
        mk = OUT / 'mockups' / f'{m["slug"]}.jpg'
        if mk.exists():
            pages.append(page(t, f'{m["nombre"]} · En la vida real', f'''
              <div class="grid" style="grid-template-columns:1fr 520px;gap:44px;align-items:center;height:100%">
                <div><div class="kick">Aplicación</div><h2 style="font-size:52px">Así se vería <span class="scr">en la mano</span> del cliente</h2>
                <p class="soft" style="font-size:17px">{m["mockup_txt"]}</p>
                <p class="soft" style="font-size:12.5px;margin-top:18px;opacity:.7">Imagen de referencia generada en Google Flow a partir del imagotipo. No es el empaque final.</p></div>
                <img src="mockups/{m["slug"]}.jpg" style="width:520px;height:520px;object-fit:cover;border-radius:24px;box-shadow:0 30px 60px rgba(0,0,0,.5)">
              </div>''', n)); n += 1
    # Cierre
    pages.append(page(T, 'Siguiente paso', f'''
      <div class="kick">Recomendación</div>
      <h2>Mi apuesta: <span style="color:var(--c2)">{APUESTA}</span></h2>
      <div class="grid" style="grid-template-columns:1.1fr 1fr;gap:30px">
        <div class="soft" style="font-size:17px">
          {CIERRE}
        </div>
        <div class="card"><h3>Antes de decidir, revisar</h3><ol class="tr" style="margin-top:10px">
          <li><b>Registro en la SIC</b><span class="soft">Buscar el nombre en la clase 5 (suplementos) y 3 (cosméticos). No lo he verificado.</span></li>
          <li><b>Dominio y redes</b><span class="soft">.com / .co y el @ en Instagram y TikTok.</span></li>
          <li><b>Empaque</b><span class="soft">Probar el imagotipo vertical en una etiqueta real antes de imprimir.</span></li></ol></div>
      </div>
      <div style="position:absolute;left:72px;right:72px;bottom:74px;display:flex;justify-content:space-between;align-items:center">{''.join(
        f'<div style="display:flex;align-items:center;gap:10px"><img src="{tinted(iso_src(m), theme(m)["c2"], m["slug"]).relative_to(OUT)}" style="height:44px">{logo_html(m, "#f6f1e8", 24)}</div>' for m in MARCAS)}</div>''', n))

    html = f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Nuevas marcas</title><style>{CSS}</style></head><body>{"".join(pages)}</body></html>'
    base = OUT / 'Marcas_nuevas_propuesta'
    (base.with_suffix('.html')).write_text(html, encoding='utf-8')
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={base}.pdf',
                    'file://' + str(base) + '.html'], check=True, capture_output=True)
    print(base.with_suffix('.pdf'))


def _dark(h):
    r, g, b = rgb(h)
    return (0.299 * r + 0.587 * g + 0.114 * b) < 150


APUESTA = 'VITAÉ'
CIERRE = '''<p>Es la más corta, sirve para todo el catálogo (vitaminas, polvos, tónicos y cuidado personal) y se ve fuerte en un video de 3 segundos. KUYAY es la más diferente y con mejor historia si se quiere una marca con alma; EQUILIBRA, la más seria para productos de uso diario.</p><p style="margin-top:14px">ALBA NATURAL y RAÍZ VIVA funcionan muy bien como submarcas: Alba para belleza y cuidado capilar, Raíz Viva para la línea de hierbas y polvos.</p>'''
ELEGIDOS = {'equilibra': '2026-12-15T16-37-04-minimalist-flat-vector-logo-symbol-isoty-2.jpg'}  # slug -> archivo elegido en flow/<slug>/ (por defecto el -1)


def iso_src(m):
    d = OUT / 'flow' / m['iso_flow']
    f = ELEGIDOS.get(m['slug'])
    return d / f if f else sorted(d.glob('*-1.jpg'))[0]


if __name__ == '__main__':
    build()
