#!/usr/bin/env python3
"""Arma lista.json de los 40 estáticos de Instagram: toma producto/foto de posters_150 y suma gancho + escena.
Solo entran códigos con estado=con y tipo suplemento/alimento en catalogo/invima.csv (falla si no)."""
import csv, json, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
inv = {r["codigo"]: r for r in csv.DictReader(open(R / "catalogo/invima.csv", encoding="utf-8-sig"), delimiter=";")}
p150 = {it["handle"].split("-")[-1].upper(): it for it in json.load(open(R / "salida/posters_150/lista.json"))}
p150["SIS092"] = {"handle": "citrulina-arginina-sis092", "file": str(R / "catalogo/imagenes/SIS092/1.jpg"),
                  "nombre": "L-Citrulline + L-Arginine", "marca": "Natural Systems"}
LUZ = "dramatic cinematic studio light, strong soft key light on the label, deep rich shadows, saturated color, glossy editorial magazine look, crisp fine detail."
# codigo: (rótulo, titular línea 1, línea 2 en itálica, apoyo, color de fondo, escena)
D = {
"HTY050": ("De dónde viene", "La maca crece a", "4.000 metros", "Es una raíz de los Andes peruanos, pariente del rábano y del brócoli.", "deep burgundy", "whole dried maca roots and a small mound of beige maca powder on dark volcanic stone, misty Andean mountain silhouette far behind"),
"FUN058": ("Dato curioso", "La maca viene", "en tres colores", "Amarilla, roja y negra. Las tres son la misma planta andina.", "warm terracotta", "three small piles of maca roots, yellow, red and black, in a row on rough clay surface"),
"SIS092": ("Dato curioso", "La citrulina se llama", "así por la sandía", "Su nombre viene de Citrullus, la sandía en latín. Ahí se aisló por primera vez.", "deep watermelon red", "juicy cut watermelon wedges with glistening water drops on a dark red glossy surface"),
"HTY080": ("Dato curioso", "El tiburón no tiene", "ni un solo hueso", "Todo su esqueleto es cartílago, más liviano y flexible que el hueso.", "deep ocean blue", "underwater caustic light rays on a dark blue surface, a faint blurred shark silhouette far in the background, wet slate"),
"HTY004": ("Dato curioso", "La proteína que más", "tienes es colágeno", "Cerca de un tercio de toda la proteína del cuerpo humano es colágeno.", "deep plum purple", "abstract woven silk fibers and fine threads in soft folds on a dark plum surface"),
"HTY007": ("Dato curioso", "El naranja de la zanahoria", "tiene nombre", "Se llama betacaroteno. También pinta la ahuyama y el mango.", "vivid deep orange", "fresh carrots with green tops, a halved mango and pumpkin slices on a dark orange surface"),
"HTY009": ("Dato curioso", "La biotina también es", "la vitamina B7", "En algunos países la llaman vitamina H. Está en el huevo y en las nueces.", "warm golden amber", "cracked egg with bright yolk, walnuts and almonds on a dark amber surface"),
"HTY010": ("Dato curioso", "Hay un aminoácido que", "tu cuerpo no fabrica", "El triptófano es esencial: solo llega con lo que comes.", "midnight indigo", "night bedside mood, pumpkin seeds, a glass of milk and a small ceramic dish on dark indigo linen, soft moonlight"),
"HTY011": ("En la etiqueta", "Fosfatidilserina:", "qué es eso", "Es un fosfolípido, un tipo de grasa que forma parte de la membrana de las células.", "deep teal", "soy beans and sunflower seeds on a dark teal surface, abstract soft glowing bubbles in the background"),
"HTY016": ("Dato curioso", "El verde de las hojas", "se llama clorofila", "Es el pigmento con el que las plantas atrapan la luz del sol.", "deep forest green", "fresh spinach leaves, mint and alfalfa sprouts with water drops on a dark green wet surface, backlit leaf"),
"HTY032": ("En la etiqueta", "Un probiótico es", "un ser vivo", "Son microorganismos vivos. Por eso la etiqueta los cuenta por millones.", "soft deep lavender", "a ceramic bowl of yogurt, kefir jar and a wooden spoon on a dark lavender surface"),
"HTY053": ("Dato curioso", "El arándano rojo", "flota", "Tiene cámaras de aire por dentro. Por eso lo cosechan inundando el cultivo.", "deep cranberry red", "hundreds of red cranberries floating on dark water with ripples, a few on the wet surface in front"),
"HTY066": ("Dato curioso", "El amarillo de la yema", "se llama luteína", "El mismo pigmento que pinta de dorado la flor de caléndula.", "rich marigold yellow", "orange marigold flowers and an egg yolk in a small dish on a dark golden surface"),
"HTY071": ("Mito o realidad", "El banano no es", "el rey del potasio", "Por cada 100 gramos, el aguacate trae más potasio que el banano.", "deep avocado green", "a halved avocado with its seed next to a peeled banana on a dark green surface"),
"HTY075": ("Dato curioso", "El krill mide", "seis centímetros", "Es un crustáceo diminuto de las aguas frías de la Antártida.", "icy deep navy", "chunks of clear ice and frosty mist on a dark navy wet surface, cold blue light"),
"HTY081": ("Mito o realidad", "La espirulina", "no es una planta", "Es una cianobacteria. Los aztecas ya la recogían en el lago de Texcoco.", "deep blue-green", "a mound of dark green spirulina powder and a swirl of green water on a dark blue-green surface"),
"HTY104": ("En la etiqueta", "¿Qué significa", "\"quelado\"?", "Que el mineral va unido a un aminoácido. Viene del griego chele, pinza.", "steel blue grey", "pumpkin seeds, cashews and raw mineral stones on a dark steel grey slate surface"),
"HTY106": ("Dato curioso", "La Q10 se descubrió", "en 1957", "También se llama ubiquinona, porque está en casi todas las células.", "deep crimson red", "abstract glowing warm orange light particles on a dark crimson surface, a few sesame seeds and pistachios"),
"HTY108": ("Dato curioso", "El selenio se llama", "así por la Luna", "Lo bautizaron en 1817 en honor a Selene, la diosa griega de la Luna.", "midnight blue", "a large glowing full moon in the dark night sky background, brazil nuts on a dark stone surface in front"),
"HTY116": ("De dónde viene", "La vitamina K2", "nace fermentando", "El natto, soya fermentada de Japón, es de los alimentos que más K2 traen.", "warm sunlit ochre", "a small japanese bowl of natto fermented soybeans with chopsticks on a dark ochre wooden surface, warm sun ray"),
"HTY117": ("En la etiqueta", "El glutatión son tres", "aminoácidos juntos", "Glutamato, cisteína y glicina, unidos en una sola molécula.", "pearl rose pink", "three smooth glass spheres connected together on a soft dark rose surface, elegant minimal"),
"HTY121": ("Dato curioso", "El aceite de coco", "se endurece a 24 °C", "Por debajo de esa temperatura se vuelve sólido y blanco. Con calor, líquido.", "tropical turquoise", "a cracked open coconut, coconut flakes and a spoon of solid white coconut oil on a dark turquoise surface"),
"HTY130": ("Mito o realidad", "No existe la vitamina B.", "Existen ocho", "B1, B2, B3, B5, B6, B7, B9 y B12. Juntas se llaman complejo B.", "bold royal blue", "whole grains, lentils, an egg and leafy greens arranged neatly on a dark royal blue surface"),
"HTY122": ("De dónde viene", "La betaína se descubrió", "en la remolacha", "Por eso se llama así: Beta vulgaris es el nombre de la remolacha.", "deep beet magenta", "sliced beetroots showing rings, with beet juice drops on a dark magenta surface"),
"SIS104": ("En la etiqueta", "La lisina es uno de", "los nueve esenciales", "Nueve aminoácidos que el cuerpo no fabrica y llegan con la comida.", "earthy olive green", "lentils, chickpeas and quinoa in small piles on a dark olive surface"),
"SIS130": ("Dato curioso", "El silicio es el segundo", "más abundante", "Después del oxígeno, es el elemento que más hay en la corteza terrestre.", "desert sand beige", "clear quartz crystals, fine sand dunes and horsetail plant sprigs on a dark sand colored surface"),
"FUN067": ("Dato curioso", "La cúrcuma es prima", "del jengibre", "Las dos son raíces de la misma familia de plantas, las zingiberáceas.", "golden turmeric yellow", "fresh turmeric roots, a cut ginger root and a mound of bright turmeric powder on a dark mustard surface"),
"FRE090": ("De dónde viene", "La soya lleva", "3.000 años con nosotros", "Se cultiva en Asia desde hace más de tres milenios. De ahí salen las isoflavonas.", "soft jade green", "green edamame pods and dry soybeans in a ceramic bowl on a dark jade surface"),
"FRE008": ("Dato curioso", "Un clásico con más", "de 200 años", "El aceite de hígado de bacalao está en las despensas del norte de Europa desde el siglo XVIII.", "nordic slate blue", "a nordic fishing harbor at dawn blurred in the background, coarse rope and a vintage spoon on a dark wet wooden dock"),
"FRE196": ("Dato curioso", "Tu cuerpo guarda", "4 gramos de hierro", "Más o menos lo que pesa un clavo pequeño.", "rust red", "lentils, spinach leaves and a few old iron nails on a dark rusty metal surface"),
"FRE032": ("Dato curioso", "El magnesio le debe", "su nombre a Grecia", "Viene de Magnesia, una región griega donde abundaba el mineral.", "aegean blue", "white mineral salt crystals and white marble pieces on a dark blue surface, mediterranean sea blurred behind"),
"BOT012": ("Dato curioso", "Lecitina significa", "yema de huevo", "Viene del griego lekithos. Ahí la encontraron por primera vez, en 1845.", "creamy yolk yellow", "a cracked egg with golden yolk next to dry soybeans on a dark yellow surface"),
"SIS009": ("Mito o realidad", "Probiótico y prebiótico", "no son lo mismo", "El probiótico es el microorganismo vivo. El prebiótico es la fibra que lo alimenta.", "fresh mint green", "a bowl of yogurt next to oats, a banana and asparagus on a dark mint green surface"),
"HTY100": ("Dato curioso", "La vitamina E se", "descubrió en 1922", "Su nombre técnico es tocoferol. Está en las almendras y las semillas de girasol.", "sunflower yellow", "a large sunflower head, sunflower seeds and almonds on a dark warm yellow surface"),
"FIT010": ("De dónde viene", "La chía ya era comida", "de los aztecas", "Una semilla diminuta que se cultiva en México desde hace siglos.", "deep aztec terracotta", "chia seeds spilling from a clay bowl, celery stalks beside it on a dark terracotta stone surface"),
"FRE247": ("De dónde viene", "El matcha crece", "a la sombra", "Tapan la planta semanas antes de la cosecha y muelen la hoja en piedra.", "vivid matcha green", "a bamboo matcha whisk, a bowl of frothy matcha and halved lulo fruit on a dark green surface"),
"JQN087": ("Dato curioso", "El rojo de la remolacha", "se llama betalaína", "Un pigmento que casi ninguna otra verdura tiene.", "intense beet purple", "whole beetroots with leaves, one cut in half, beet powder scattered on a dark purple surface"),
"NLB032": ("Dato curioso", "Colágeno significa", "\"pegamento\"", "Viene del griego kolla. Antiguamente se hervía para hacer cola.", "soft coral pink", "a glass of water with powder dissolving in swirls, a wooden scoop on a dark coral surface"),
"FUN026": ("Dato curioso", "La levadura es un hongo", "de una sola célula", "Tan pequeña que en una cucharada caben miles de millones.", "warm malt brown", "barley ears, hops and a mound of beige yeast flakes on a dark brown wooden surface"),
"MRL026": ("Mito o realidad", "El té verde y el negro", "son la misma planta", "Los dos salen de Camellia sinensis. Cambia cómo se procesa la hoja.", "fresh lime green", "green tea leaves and black tea leaves in two small piles, lemon slices on a dark green surface"),
}
out = []
for cod, (rot, t1, t2, apoyo, fondo, escena) in D.items():
    r, p = inv[cod], p150[cod]
    assert r["estado"] == "con" and r["tipo"] in ("suplemento", "alimento"), (cod, r["estado"], r["tipo"])
    ley = ("Este producto es un suplemento dietario, no es un medicamento y no suple una alimentación equilibrada."
           if r["tipo"] == "suplemento" else f'Alimento. Registro sanitario INVIMA: {r["registro"]}')
    it = {"handle": p["handle"], "codigo": cod, "nombre": p["nombre"], "marca": p["marca"], "rotulo": rot,
          "t1": t1, "t2": t2, "apoyo": apoyo, "leyenda": ley, "luz": LUZ,
          "escena": f"Backdrop and surface in {fondo}, one dominant color filling the whole frame. {escena}. Props stay low and to the sides, never covering the product."}
    it.update({k: p[k] for k in ("img", "file") if k in p})
    out.append(it)
assert len(out) == 40, len(out)
json.dump(out, open(pathlib.Path(__file__).parent / "lista.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "ok")
