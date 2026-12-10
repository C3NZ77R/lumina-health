# Pósters épicos de producto: plan de implementación

**Meta:** un póster cinematográfico por cada uno de los 14 productos de la comunidad, con el envase real como héroe en medio de una escena gigante sacada de su ingrediente o de su promesa.

**Cómo:** la foto real del producto (`../refs/<COD>.jpg`) entra como referencia a Higgsfield y un súper prompt fijo arma el póster; lo único que cambia entre productos es el nombre, los textos de etiqueta y la escena. Una sola toma por producto, sin repetir.

**Herramientas:** Higgsfield MCP (`media_upload` → `curl PUT` → `media_confirm` → `generate_image_batch` → `jobs_wait`), modelo `gpt_image_2_6` (GPT Image 2.6, el modelo principal de imagen de Higgsfield y el que mejor copia etiquetas con foto de referencia).

## Reglas fijas

- Modelo `gpt_image_2_6`, calidad `max`, resolución `2k`, formato `2:3` (proporción de afiche de cine), 1 imagen por producto.
- Costo cotizado: 7 créditos por imagen, 98 en total (saldo antes de empezar: 768,6). En 4k serían 168 y WhatsApp igual lo comprime.
- Sin títulos ni texto añadido: con una sola toma no hay cómo corregir un error de ortografía, y cada dropshipper le pone su precio encima.
- El envase no se toca: misma forma, tapa, colores y textos que la foto real.
- Salida: `posters_epicos/<COD>_poster.png`.

## Qué puede salir mal (y se revisa al final)

1. Letra pequeña de la etiqueta cambiada. Se revisa con zoom producto por producto y se reporta; no se regenera.
2. Foto de referencia floja: FUN058 mide 802 px y JQN080 viene cortada por la derecha. A esos dos y a FUN045 se les pasan los textos exactos.
3. El envase sale chiquito y se pierde en la escena. El prompt fija que ocupe cerca del 40 % del alto.
4. Envase duplicado o sin tapa (pasó con MacaSource en Flow). El prompt pide una sola unidad y, en MacaSource, la tapa puesta.
5. Higgsfield rechaza un trabajo por marca o contenido. Ese producto queda sin póster y se avisa.

## Súper prompt (plantilla)

```text
Póster cinematográfico épico de producto, formato vertical 2:3, con el acabado del arte principal de una película de gran presupuesto: fotorrealista, escala monumental, atmósfera volumétrica, profundidad en capas y gradación de color de cine.

PRODUCTO, héroe absoluto del póster: reproduce EXACTAMENTE el envase de la imagen de referencia, «{nombre}». Misma forma, proporciones, tapa, colores, logotipos y todos los textos de la etiqueta, letra por letra y en el mismo idioma, sin cambiar, traducir, reordenar ni inventar nada. Una sola unidad, erguida y de frente a la cámara, en el centro inferior del cuadro, ocupa cerca del 40 % del alto, con enfoque nítido total y la etiqueta completa a la vista, sin que nada la tape. {textos}

ESCENA: {escena}

CÁMARA Y LUZ: gran angular en contrapicado leve que vuelve monumental al producto. Luz de contorno intensa que lo recorta contra el fondo y una luz principal suave sobre la etiqueta para que se lea perfecta. Rayos de luz, niebla volumétrica, partículas suspendidas en el aire, contraste alto.

REGLAS: el producto es real y conserva su aspecto de foto de catálogo; lo colosal es el mundo que lo rodea. Sin títulos, sin texto añadido, sin logotipos nuevos, sin marcas de agua, sin personas en la escena, sin duplicar el producto y sin deformar la etiqueta.
```

En las dos esencias florales (FUN060 y FUN078) «una sola unidad» se escribe «una sola unidad (un frasco gotero y su caja, lado a lado)».

`{textos}` solo va cuando hay textos fijados: «Los textos de la etiqueta deben leerse exactamente así: …».

## Escena por producto

| Código | Producto | De dónde sale la idea | Escena |
|---|---|---|---|
| BOT048 | K-Citrate limón, tarro crema y azul | sabor limón | Volcán de limones en erupción |
| NLB019 | VTR, botella negra y amarilla | bebida energizante de borojó, chontaduro y guaraná | Rayo amarillo sobre un pico de obsidiana |
| FUN046 | Goomii Vitamina C y Zinc | naranja y mandarina | Ola gigante de jugo de naranja |
| FUN045 | Goomii Colágeno y Biotina | frutos rojos, belleza | Caverna de cuarzo rosa con torbellino de frutos rojos |
| FRE194 | Té Rojo Esbelt | té rojo chino con arándano | Dragón de té rojo en las montañas de té |
| FUN060 | Esencia Floral Rescate | "rescate", flores | Rayo de luz que abre la tormenta sobre un islote florecido |
| SIS001 | Aloe Vera y Vitamina E | aloe, perlas doradas | Aloe colosal con cascada de gel y perlas flotando |
| FUN078 | Esencia Floral Echinacea | defensas | Escudo de luz en un campo de equinácea contra la tormenta |
| JQN080 | Melatonina D3 | sueño (luna) y D3 (sol) | Luna gigante sobre un mar de nubes con el amanecer asomando |
| FUN057 | Passy Calm | pasiflora, calma | Isla flotante de pasifloras gigantes al atardecer |
| FIT030 | Vitagel mango | sabor mango | Lluvia de meteoritos de mango sobre un mar tropical |
| FUN072 | Melena de León | el hongo y su nombre | León colosal con melena de hongos en un bosque antiguo |
| FRE238 | Fungi Reishi | hongo de la longevidad | Montaña sagrada de reishis gigantes como pagodas |
| FUN058 | MacaSource | maca de los Andes | Altar inca en la cima de los Andes con raíces de maca brotando |

### Texto de cada escena

- **BOT048:** El tarro está sobre una roca volcánica negra en primer plano, al pie de un volcán colosal hecho por completo de limones amarillos apilados. El volcán está en plena erupción: del cráter sale una columna de jugo de limón brillante y una lluvia de limones, rodajas, gajos y hojas de limonero que vuelan por el aire, y ríos de jugo dorado bajan por las laderas como lava. Cielo de tormenta azul cobalto con relámpagos, que repite el azul de la etiqueta. El resplandor amarillo de la erupción llega a contraluz.
- **NLB019:** La botella está de pie en la cima de un pico de obsidiana negra en medio de una tormenta eléctrica. Un rayo amarillo enorme cae justo detrás de ella y se ramifica por todo el cielo; la roca se agrieta en fisuras que brillan en amarillo, con fragmentos de piedra y chispas suspendidos en el aire. Abajo, una selva tropical oscura azotada por el viento y racimos de chontaduro y guaraná entre las rocas. Paleta negra y amarillo eléctrico.
- **FUN046:** El frasco está sobre una roca en medio de un mar de jugo de naranja. Detrás se levanta una ola gigantesca de jugo de naranja, congelada en el instante en que rompe, llena de naranjas enteras, mitades, rodajas y mandarinas que salen disparadas. Un sol enorme de atardecer brilla detrás de la ola, la atraviesa y la vuelve translúcida y luminosa. Cielo turquesa y dorado.
- **FUN045:** El frasco está sobre un pedestal de cuarzo rosa en el centro de una caverna colosal de cristales rosados y violetas. Alrededor estalla un torbellino de fresas, frambuesas, moras y cerezas, con salpicaduras de jugo de frutos rojos congeladas en el aire. Del techo de la caverna cae un haz de luz sobre el frasco y el aire está lleno de polvo brillante. Paleta magenta, violeta y rosa.
- **FRE194:** La lata está sobre un altar de piedra antigua en la cima de una montaña, entre picos de roca envueltos en niebla y terrazas de cultivo de té al amanecer. Un dragón oriental enorme, formado por té rojo líquido y vapor, se enrosca en espiral alrededor del altar sin tapar la lata y sube hacia el cielo; hojas de té, arándanos rojos y frutos rojos giran con él. Un sol rojo nace entre la niebla.
- **FUN060:** El frasco gotero y su caja amarilla, juntos, están sobre un islote de roca en medio de un mar embravecido de noche, con olas gigantes y nubes de tormenta negras. Justo encima, las nubes se abren en un círculo y baja un rayo colosal de luz dorada que ilumina el islote; donde toca la luz, la roca está cubierta de flores silvestres amarillas y blancas en plena floración y los pétalos suben flotando. El mar queda en calma en un anillo alrededor.
- **SIS001:** El frasco está en el corazón de una planta de aloe vera colosal, cuyas hojas carnosas se elevan alrededor como torres verdes en un oasis del desierto. De una hoja gigante cortada cae una cascada de gel de aloe transparente que salpica alrededor del frasco; perlas doradas translúcidas flotan en el aire como planetas encendidos por el sol. Dunas y sol de amanecer al fondo. Paleta verde esmeralda, dorado y blanco.
- **FUN078:** El frasco gotero y su caja, juntos, están sobre una colina en un campo infinito de flores de equinácea púrpura. Alrededor de ellos se levanta una cúpula translúcida de energía dorada, como un escudo hecho de luz y pétalos; fuera de la cúpula ruge una tormenta oscura con rayos que chocan contra el escudo y se deshacen en chispas. Pétalos magenta vuelan en espiral.
- **JQN080:** El frasco está sobre la cima de una nube, por encima de un mar de nubes que llega hasta el horizonte, de noche. Detrás, una luna llena gigantesca que ocupa media imagen, con la Vía Láctea y una aurora turquesa cruzando el cielo; en el horizonte asoma la primera línea dorada del amanecer. Estrellas fugaces y polvo de estrellas caen suavemente alrededor del frasco. Paleta azul noche, turquesa y plata.
- **FUN057:** El frasco gotero está sobre una isla flotante en el cielo al atardecer, cubierta de enredaderas de pasiflora con flores de pasionaria gigantes, moradas y blancas, y frutos de maracuyá. De la isla caen cascadas hacia un mar de nubes rosadas y lavanda; otras islas flotan a lo lejos y una bandada de aves cruza la luz dorada. Todo transmite una calma inmensa.
- **FIT030:** El tarro está sobre un acantilado de roca frente a un mar tropical al atardecer. Del cielo violeta y naranja cae una lluvia de meteoritos que son mangos gigantes envueltos en estelas de fuego dorado; uno acaba de caer al mar detrás del tarro y levanta una corona enorme de néctar de mango con cubos y mitades de mango volando. Palmeras dobladas por la onda expansiva.
- **FUN072:** El tarro está sobre una roca cubierta de musgo en un bosque antiguo y brumoso de árboles gigantes. Detrás se alza un león colosal y majestuoso, sereno y mirando al frente, cuya melena está formada por hongos melena de león blancos que caen en cascadas de filamentos. Rayos de sol atraviesan la niebla, hay esporas luminosas en el aire y hongos que brillan entre las raíces. Paleta verde bosque, blanco y dorado.
- **FRE238:** El frasco está sobre el sombrero de un hongo reishi gigante, rojo laqueado y brillante, que sobresale de un acantilado. Detrás, una montaña sagrada cubierta de hongos reishi colosales, escalonados como los techos de una pagoda, entre pinos retorcidos, cascadas y niebla, con un templo antiguo en lo alto. Esporas doradas flotan como luciérnagas en la luz ámbar del amanecer.
- **FUN058:** El frasco, cerrado con su tapa oscura puesta, está sobre un altar de piedra inca en la cima de los Andes. Detrás, picos nevados inmensos y terrazas incas al amanecer; la tierra se abre alrededor del altar y de las grietas brotan raíces de maca enormes con polvo dorado estallando en el aire. Un cóndor cruza el cielo y un rayo de sol atraviesa las nubes justo sobre el frasco.

## Pasos

- [x] **1. Subir referencias.** `media_upload` con los 14 `refs/<COD>.jpg`, `curl -X PUT` de cada archivo a su `upload_url`, `media_confirm`. Hecho cuando los 14 `media_id` quedan confirmados.
- [x] **2. Generar.** `generate_image_batch` (12 + 2) con la plantilla, la escena y el `media_id` de cada producto. Hecho cuando hay 14 trabajos enviados, uno por producto.
- [x] **3. Esperar y bajar.** `jobs_wait` hasta estado final y descarga de cada `result_url` a `posters_epicos/<COD>_poster.png`. Hecho cuando la carpeta tiene un PNG por cada trabajo terminado.
- [x] **4. Revisar.** Hoja de contacto de los 14 y zoom a cada etiqueta contra `refs/`. Se anota qué quedó fiel y qué no, sin regenerar.

## Resultado (06/12/2026)

14 de 14 generados en una sola toma, 1360×2048 px, 98 créditos. Higgsfield solo deja 8 trabajos a la vez, así que salieron en dos tandas (8 y 6).

Revisión con zoom contra `refs/`: envase, tapa, colores y textos principales fieles en los 14. Dos errores en letra pequeña, sin regenerar:

- **NLB019 (VTR):** en la lista de frutas dice «SOROdO» donde va «BOROJÓ».
- **FIT030 (Vitagel):** dice «SABOR DÉNTICO AL NATURAL» donde va «SABOR IDÉNTICO AL NATURAL».

Vista rápida de todos: `hoja_14_posters.jpg`.
