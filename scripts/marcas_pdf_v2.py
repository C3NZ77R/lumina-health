"""Segunda ronda de marcas (15/12/2026): mismos moldes de marcas_pdf.py con 5 marcas nuevas.
Salida: salida/marcas_2026-12-15/v2/Marcas_nuevas_propuesta.pdf"""
import marcas_pdf as mp

mp.OUT = mp.OUT / 'v2'
mp.ELEGIDOS = {}  # slug -> archivo elegido en v2/flow/<slug>/
mp.APUESTA = 'QUINDE'
mp.CIERRE = '''<p>Tiene el símbolo más reconocible (un colibrí se identifica a diez metros y en un favicon), un nombre corto que nadie más usa en suplementos y una historia fácil de contar en un video. Sirve para todo el catálogo.</p>
<p style="margin-top:14px">ZENDA es la opción más moderna y neutra si se quiere algo tipo marca tecnológica. ÁUREA y MADRE SELVA funcionan como líneas: Áurea para belleza y cabello, Madre Selva para jarabes, tónicos y hierbas. MONTE CLARO es la más tranquila y premium.</p>'''

mp.MARCAS = [
    dict(
        slug='quinde', nombre='QUINDE', palabras='1 palabra', idea='Energía con origen', acc_i=1,
        lema='Energía que vuela.',
        significado='<i>Quinde</i> es como se le dice al colibrí en el sur de Colombia y en Ecuador; viene del quechua <i>q\'inti</i>. Es el ave que más energía gasta y más rápido la recupera, y solo vive en América. Corta, sonora y propia.',
        dice='Habla de vitalidad ligera: energía sin pesadez, precisión, constancia. El colibrí visita miles de flores al día; la marca promete lo mismo, rendir todo el día con lo que da la naturaleza.',
        publico='Hombres y mujeres de 22 a 45 años, activos, que compran por redes y quieren sentirse con pilas sin tomar químicos raros.',
        categorias='Vitaminas, multivitamínicos, energizantes, proteínas, colágeno.',
        fuente_logo='League Spartan ExtraBold', css_logo="font-family:'League Spartan';font-weight:800;letter-spacing:.14em", texto_logo='QUINDE',
        tipos=[('League Spartan ExtraBold', "font-family:'League Spartan';font-weight:800", 'Logotipo y titulares', 'Geométrica y firme, con una Q redonda que hace eco del ojo y del cuerpo del colibrí. El espaciado amplio le da aire, como el ave suspendida.'),
               ('Inter', "font-family:Inter;font-weight:500", 'Textos y etiquetas', 'Clara en tamaños pequeños. Deja que el símbolo sea el protagonista.')],
        colores=[('Verde tornasol', '#0E8F6E', 'Principal', 'El verde metálico del pecho del colibrí. Dice natural, pero con brillo y movimiento; no es el verde plano de siempre.'),
                 ('Fucsia néctar', '#F0357F', 'Acento', 'El color de las flores que busca el colibrí. Es el opuesto del verde en el círculo cromático, por eso salta a la vista en un botón de compra.'),
                 ('Turquesa ala', '#35D0C0', 'Apoyo', 'El destello azulado de las plumas al girar. Aporta frescura y sirve para sellos y fondos de historias.'),
                 ('Selva nocturna', '#06221D', 'Fondo', 'Verde casi negro. Hace que el fucsia y el turquesa brillen como plumas con luz.'),
                 ('Pluma clara', '#F3F7F2', 'Claro', 'Blanco apenas verdoso, limpio y fresco para fondos de producto.')],
        iso_flow='quinde', trazos=[
            ('Pico recto y largo', 'Apunta hacia adelante: dirección, precisión y la idea de ir directo a lo que nutre.'),
            ('Ala como cuchilla', 'Barrida hacia atrás, da la sensación de velocidad incluso estando quieto el logo.'),
            ('Cortes en negativo', 'Los espacios vacíos separan ala, cuerpo y cola. Dan ligereza: el ave pesa tres gramos y el símbolo también se siente liviano.'),
            ('Arcos de círculo', 'Todas las curvas salen de círculos. Por eso el dibujo se ve ordenado y se puede reducir sin deformarse.'),
            ('Cola abierta', 'El remate en dos puntas equilibra el pico y cierra la silueta.')],
        mockup_txt='El colibrí funciona solo en la tapa y con el nombre en la etiqueta. El fondo verde oscuro deja que el fucsia marque el sabor o la línea de producto.'),
    dict(
        slug='zenda', nombre='ZENDA', palabras='1 palabra', idea='Hábito diario', acc_i=1,
        lema='Tu camino, cada día.',
        significado='Viene de «senda», el camino angosto que se hace caminando. La Z la vuelve nombre propio, le da un sonido más fuerte y deja una inicial muy gráfica. Dos sílabas, se escribe como suena.',
        dice='Habla de constancia: el bienestar como un camino que se recorre a diario, no como un milagro de una semana. Es la más moderna de las cinco, con aire de aplicación o de marca deportiva.',
        publico='Adultos de 25 a 40 años que llevan rutinas, miden sus hábitos y compran por suscripción o por recompra.',
        categorias='Suplementos de uso diario: magnesio, omega, fibras, probióticos, proteína.',
        fuente_logo='League Spartan Bold', css_logo="font-family:'League Spartan';font-weight:700;letter-spacing:.02em;text-transform:lowercase", texto_logo='zenda',
        tipos=[('League Spartan Bold', "font-family:'League Spartan';font-weight:700", 'Logotipo (en minúsculas) y titulares', 'En minúsculas se ve cercana y actual. Las formas redondas de la «e», la «d» y la «a» repiten las curvas del monograma.'),
               ('Inter', "font-family:Inter;font-weight:500", 'Textos, app y web', 'La tipografía de interfaz por excelencia: refuerza el carácter digital de la marca.')],
        colores=[('Azul ruta', '#2447F9', 'Principal', 'Un azul eléctrico que casi ninguna marca natural usa. Dice confianza y tecnología, y separa a Zenda del mar de etiquetas verdes.'),
                 ('Lima brote', '#B8F23A', 'Acento', 'El brote que remata la Z. Es el punto natural de la marca y vibra fuerte sobre el azul.'),
                 ('Durazno', '#FFB48A', 'Apoyo', 'Un tono piel, humano y cálido, para que la marca no se sienta fría ni de laboratorio.'),
                 ('Medianoche', '#0B1030', 'Fondo', 'Azul muy oscuro para fondos, empaques premium y modo oscuro.'),
                 ('Papel', '#F4F5FA', 'Claro', 'Blanco frío y limpio, como una pantalla.')],
        iso_flow='zenda', trazos=[
            ('La Z de un solo trazo', 'Una cinta continua, sin levantar la mano: el hábito que no se interrumpe.'),
            ('Diagonal sinuosa', 'El centro de la Z es un camino con curva. Ningún proceso de salud es una línea recta.'),
            ('Remate en hoja', 'El trazo termina en un brote: a dónde lleva el camino. Es el único gesto natural y por eso se nota.'),
            ('Terminales redondeadas', 'Sin puntas agresivas: amable, humano, fácil de animar en video.'),
            ('Proporción cuadrada', 'Cabe perfecto en un ícono de app, una tapa o una foto de perfil.')],
        mockup_txt='El monograma funciona como sello grande en el frente del empaque. El azul sobre un estante lleno de verdes y cafés se ve desde lejos.'),
    dict(
        slug='aurea', nombre='ÁUREA', palabras='1 palabra', idea='Belleza desde adentro', acc_i=1,
        lema='Brilla desde adentro.',
        significado='<i>Áurea</i> significa «dorada» en latín, y da nombre a la proporción áurea, la medida que se repite en las conchas, los girasoles y el rostro humano. Es la belleza que sale de la naturaleza y de la armonía.',
        dice='Habla de belleza cuidada con calma: piel, cabello y uñas que mejoran porque el cuerpo está bien nutrido. Es la marca más elegante y con el ticket más alto de las cinco.',
        publico='Mujeres de 25 a 50 años que invierten en autocuidado y comparan con marcas de cosmética, no con suplementos.',
        categorias='Colágeno, biotina, cuidado capilar, cuidado personal, antioxidantes.',
        fuente_logo='Noto Serif Display', css_logo="font-family:'Noto Serif Display';font-weight:400;letter-spacing:.2em", texto_logo='ÁUREA',
        tipos=[('Noto Serif Display', "font-family:'Noto Serif Display'", 'Logotipo y titulares', 'Serif de alto contraste, con trazos finos y gruesos como una pluma. Es el lenguaje de las casas de perfume y de las revistas de moda.'),
               ('Noto Serif Display Italic', "font-family:'Noto Serif Display';font-style:italic", 'Frases y destacados', 'La cursiva añade movimiento y feminidad, y repite la curva de la espiral.'),
               ('Lato Light', "font-family:Lato;font-weight:300", 'Textos', 'Fina y limpia. Acompaña sin competir con el serif.')],
        colores=[('Oro viejo', '#C9A24B', 'Principal', 'El significado literal del nombre. Es un dorado mate, no amarillo brillante: lujo discreto, no joyería de fantasía.'),
                 ('Rosa nude', '#E8C4B8', 'Acento', 'El tono de la piel sana. Conecta con cosmética y suaviza el dorado.'),
                 ('Vino', '#5A1F2E', 'Apoyo', 'Profundidad y sofisticación, como un labial clásico. Para detalles y ediciones especiales.'),
                 ('Ébano', '#17110F', 'Fondo', 'Negro cálido. Sobre él, el dorado se ve como estampado en caliente.'),
                 ('Marfil', '#F7F0E6', 'Claro', 'Blanco cremoso de papel fino y de frasco de crema.')],
        iso_flow='aurea', trazos=[
            ('La espiral áurea', 'La proporción que da nombre a la marca. Crece desde el centro hacia afuera: la belleza que nace adentro.'),
            ('Silueta de gota', 'La espiral cierra en forma de gota: sérum, colágeno, hidratación.'),
            ('Trazo fino a grueso', 'Como un trazo de pincel o de delineador. Da elegancia y hace que el símbolo se sienta hecho a mano.'),
            ('Una sola línea', 'Sin adornos ni rellenos. La sencillez es lo que lo hace ver costoso.')],
        mockup_txt='El símbolo dorado sobre fondo oscuro pide acabado en estampado metálico. En frasco ámbar o blanco mate se lee como cosmética de farmacia francesa.'),
    dict(
        slug='monteclaro', nombre='MONTE CLARO', palabras='2 palabras', idea='Pureza y calma', acc_i=1,
        lema='Puro como el páramo.',
        significado='Dos palabras sencillas que arman una imagen: la montaña despejada en la mañana. Remite al páramo, donde nace el agua de Colombia. «Claro» también significa transparente y honesto.',
        dice='Habla de pureza, de ingredientes limpios y de calma mental. Es la marca que no grita: transmite confianza con silencio y espacio, como una botella de agua mineral buena.',
        publico='Adultos de 30 a 60 años que buscan productos limpios, sin colorantes ni promesas exageradas, para ellos y su familia.',
        categorias='Tés, infusiones, gotas, esencias, productos para sueño y estrés, jabones.',
        fuente_logo='League Spartan Light + C059', css_logo="font-family:'League Spartan';font-weight:400;letter-spacing:.3em", texto_logo='MONTE <span style="font-weight:700">CLARO</span>',
        tipos=[('League Spartan', "font-family:'League Spartan';font-weight:400;letter-spacing:.12em", 'Logotipo y titulares', 'Fina y muy espaciada: deja entrar el aire entre las letras, igual que el símbolo deja ver el cielo. «CLARO» va en negrita para dar el acento.'),
               ('C059 Italic', "font-family:C059;font-style:italic", 'Frases y citas', 'Serif clásica de libro. Aporta calidez y un tono sereno, de lectura lenta.'),
               ('Lato', "font-family:Lato", 'Textos', 'Humanista y tranquila para descripciones.')],
        colores=[('Azul páramo', '#3D6E8C', 'Principal', 'El azul grisáceo de la montaña a lo lejos. Transmite calma, altura y aire limpio.'),
                 ('Sol frailejón', '#F2C14E', 'Acento', 'El amarillo de la flor del frailejón y del primer sol. Es el punto cálido en una paleta fría.'),
                 ('Niebla salvia', '#B9CDBF', 'Apoyo', 'Verde grisáceo de la vegetación de altura. Suave, natural, nada estridente.'),
                 ('Piedra', '#16242B', 'Fondo', 'Gris azulado profundo, como roca mojada.'),
                 ('Nube', '#F2F5F3', 'Claro', 'Blanco de neblina. Da la sensación de espacio y limpieza.')],
        iso_flow='monteclaro', trazos=[
            ('El círculo', 'Un sello. Encierra el paisaje como una ventana y sirve de estampilla de calidad en el empaque.'),
            ('Tres líneas de cumbre', 'Las montañas en capas, una detrás de otra: profundidad y distancia, la sensación de respirar hondo.'),
            ('El sol', 'Sale detrás del pico más alto. Es la claridad del nombre.'),
            ('Línea que se vuelve agua', 'La cumbre más baja termina en onda: del páramo nace el agua. Origen puro.'),
            ('Trazo fino y parejo', 'Líneas delgadas del mismo grosor: ligereza, silencio y precisión.')],
        mockup_txt='El sello circular va centrado arriba y el nombre debajo, con mucho espacio vacío. Entre menos elementos tenga la etiqueta, más cara se ve.'),
    dict(
        slug='madreselva', nombre='MADRE SELVA', palabras='2 palabras', idea='Botica ancestral', acc_i=1,
        lema='Lo que la selva sabe.',
        significado='La madreselva es una flor trepadora de perfume dulce, usada en remedios caseros. Separado en dos palabras, el nombre también dice «madre selva»: la Amazonía como la gran farmacia de donde salen las plantas.',
        dice='Habla de remedios con tradición, de la mamá y la abuela que curaban con plantas. Es la marca más cálida y emocional: abundancia, protección y sabor a casa.',
        publico='Mujeres de 30 a 60 años que cuidan a la familia y confían en lo natural de siempre.',
        categorias='Jarabes, tónicos, polvos, fibras, hierbas, extractos.',
        fuente_logo='URW Bookman + Yellowtail', css_logo="font-family:'URW Bookman';font-weight:600;letter-spacing:.06em", texto_logo='MADRE <span class="scr" style="font-size:1.15em">Selva</span>',
        tipos=[('URW Bookman Demi', "font-family:'URW Bookman';font-weight:600", '«MADRE» y titulares', 'Serif gruesa de curvas generosas, como los rótulos de las boticas antiguas. Es la parte firme y protectora del nombre.'),
               ('Yellowtail', "font-family:Yellowtail;font-size:1.2em", '«Selva» y acentos', 'Cursiva de pincel que se enreda como una trepadora. Es la parte viva y silvestre.'),
               ('Lato', "font-family:Lato", 'Textos', 'Redondeada y amable para descripciones e ingredientes.')],
        colores=[('Verde selva', '#1F5B3A', 'Principal', 'El verde oscuro y húmedo del follaje amazónico. Abundancia y vida.'),
                 ('Guayaba', '#F26B5B', 'Acento', 'El rosado coral de la flor de madreselva y de la fruta madura. Dulzura y apetito.'),
                 ('Miel', '#E9B44C', 'Apoyo', 'El néctar de la flor y la miel de los remedios caseros. Calidez de hogar.'),
                 ('Cacao', '#20140F', 'Fondo', 'Café muy oscuro, de tierra y de semilla tostada.'),
                 ('Crema', '#F6EEDD', 'Claro', 'Papel de etiqueta antigua, cálido y artesanal.')],
        iso_flow='madreselva', trazos=[
            ('Dos hojas en espejo', 'Se curvan hacia arriba como brazos que abrazan. Es la «madre» del nombre: protección.'),
            ('La semilla central', 'Lo que se cuida y lo que se entrega: el ingrediente, el origen de todo.'),
            ('La M en negativo', 'El vacío entre las hojas dibuja una M. La inicial aparece sin escribirla.'),
            ('Simetría', 'Da equilibrio y carácter de escudo o sello de botica.'),
            ('Formas llenas', 'Masas sólidas, con carácter de grabado en linóleo: se siente artesanal y aguanta bien la impresión en una sola tinta.')],
        mockup_txt='En frasco ámbar con etiqueta crema se ve como jarabe de botica. El coral se usa poco, solo para el nombre del producto.'),
]

if __name__ == '__main__':
    mp.build()
