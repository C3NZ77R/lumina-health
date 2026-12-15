"""Colecciones «por necesidad» para la tienda Shopify.

Lee shopify/productos_shopify.csv (no lo modifica) y escribe en salida/colecciones_2026-12-14/:
  colecciones.csv   Handle, Title, Type, colecciones (tags separados por «|», 0 a 3), motivo
  COLECCIONES.md    tabla de colecciones, destacados y menú propuesto

Cada colección se define con una etiqueta «nec-…» para crear en Shopify una colección
automática («Product tag is equal to nec-cabello»).

Criterio: un producto entra a una colección solo si su nombre (o el primer párrafo / el
«Uso terapéutico» de su ficha) trae la palabra clave. No se deduce por ingrediente a qué
necesidad sirve: «Biotina» va a Vitaminas, no a Cabello; «Valeriana» va a Plantas y solo entra a
Sueño si su ficha declara el uso («sedante», «trastornos del sueño»).

Uso: python3 scripts/colecciones.py
"""
import csv
import html
import re
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUENTE = RAIZ / 'shopify' / 'productos_shopify.csv'
JUAN = RAIZ / 'shopify' / 'seleccion_juan_ecommerce.csv'
SALIDA = RAIZ / 'salida' / 'colecciones_2026-12-14'
MAX_COLECCIONES = 3
N_DESTACADOS = 8

CAPILAR, PERSONAL, JABONES = 'Cuidado capilar', 'Cuidado personal', 'Jabones'
VITAMINAS, POLVOS, JARABES = 'Vitaminas y suplementos', 'Polvos, fibras y alimentos', 'Jarabes y tónicos'
GOTAS, PROTEINAS, TES = 'Gotas y esencias', 'Proteínas y nutrición deportiva', 'Tés e infusiones'
COSMETICOS = {CAPILAR, PERSONAL, JABONES}
INGERIBLES = {VITAMINAS, POLVOS, JARABES, GOTAS, PROTEINAS, TES}

# La ficha se declara cosmético o de uso externo aunque el Type diga suplemento (p. ej. «Sérum Vitamina C … x 60 Cap»).
ES_TOPICO = (r'\bcosmetic[oa]s?\b|\bdermocosmetic\w+\b|\buso (externo|topico)\b|\baplicacion topica\b|\bno es para ingerir\b|'
             r'\btwist caps\b|\bserum facial\b|\bcrema (emoliente|humectante)\b|\bprotector solar\b|\bpara masajes\b')

PLANTAS = (
    r'alcach\w*|boldo|diente de leon|calendula|ortiga|castano de indias|castano indias|centella|gotu kola|'
    r'gin[kg]+o|biloba|e[cq][hu]inacea|valeriana|pas+iflora|moringa|curcuma|turmeric|chancapiedra|'
    r'cascara sagrada|saw palmet+o|ash[wa]+[ag]+a?ndh?a|ginseng|tribulus|garcinia|harpagofito|'
    r'st johns? wort|hierba (de )?san juan|hypericum|hamamelis|vira vira|sauco|sangre de drago|'
    r'spirulina|clorofil\w*|chlorophyll|reishi|ganoderma|shiitake|melena de leon|lions mane|'
    r'cardo mariano|milk thistle|silimarina|aloe|sabila|maca|ajo|garlic|cebolla|quina|sen|apio|'
    r'manzanilla|anis|toronjil|cidron|oregano|romero|arnica|fenogreco|nopal|equisetum|fucus|tilo|'
    r'belladona|drosera|pulsatilla|sello dorado|muerdago|bidens|hiedra|flor de jamaica|borojo|'
    r'chontaduro|cranberry|arandano|evening primrose|totumo|eucalipto|ruda|noni|te verde|matcha'
)

# Orden = prioridad cuando un producto cumple más de MAX_COLECCIONES reglas.
# titulo/ficha: regex sobre texto en minúsculas y sin tildes. tipos: Type que entra completo.
# solo: Types permitidos. sin_titulo: regex que anula la regla. sin_topico: no aplica a cosméticos.
COLECCIONES = [
    dict(tag='nec-tintes', entra='Tintes en crema, sin amoníaco y de 5 minutos',
         nombre='Tintes y color', handle='tintes-y-color',
         titulo=r'\btintes?\b|\bablandador canas\b',
         ficha=r'\bcoloracion (permanente|en crema)\b'),
    dict(tag='nec-cabello', entra='Shampoo, bálsamo, tratamientos, aceites capilares, minoxidil',
         nombre='Cabello', handle='cabello',
         titulo=r'\bshampo+\b|\bacond\w*\b|\bbalsamo\b|\bcapilar\b|\bcrece pelo\b|\bpeinar\b|\bkeratina\b|'
                r'\bhair\b|\bminoxidil\b|\banticaida\b|\bcaspa\b|\bcera moldeadora\b|\brepolarizante\b|\bbiosil\b',
         ficha=r'^[^|]*(\bpara (el )?cabello\b|\bcuidado del cabello\b|\b(piel y cabello|cabello y piel)\b|\bcapilar\b|'
               r'\bcuero cabelludo\b)',
         tipos={CAPILAR}, sin_titulo=r'\btintes?\b|\bablandador canas\b'),
    dict(tag='nec-piel', entra='Cremas, faciales, protector solar, aceites corporales, pomadas',
         nombre='Piel y rostro', handle='piel-y-rostro',
         titulo=r'\bcrema\b|\bcream\b|\bcrem\b|\bfacial\b|\bcontorno\b|\bserum\b|\bmicelar\b|\bagua de rosas\b|'
                r'\bsolar\b|\bspf\d*\b|\bsundark\b|\barawak\b|\bara dia\b|\bpomada\b|\bacne\b|\bantiacne\b|'
                r'\bantigne\b|\burea\b|\bantiedad\b|\bdespig\w*\b|\bdesmanchadora\b|\bskin\b|\bwrinkle\b|'
                r'\bface lift\b|\bpielcalen\b|\bcicatrifort\b|\bhumectante\b|\bhidratante\b|\bgel aloe\b|'
                r'\bregenadora\b|\bantiage\b|\bpiel\b|\bretinol\b|\brosa mosqueta\b',
         ficha=r'^[^|]*(\bpara (la |el )?(piel|rostro|cara)\b|\bcabello y piel\b|\b(hidrata|hidratante de|cuidado (diario )?de) la piel\b|'
               r'\btodo tipo de piel\b|\b(serum|suero|crema \w+|protector solar) facial\b|\b(crema|gel|aceite) corporal\b|'
               r'\b(aceite|ideal) para (todo tipo de )?masajes\b|\bdermocosmetic\w+\b|\bpieles secas\b)',
         solo=COSMETICOS | {VITAMINAS, POLVOS, GOTAS},
         sin_titulo=r'\bpeinar\b|\bdental\b|\btintes?\b|\bcookies\b|\bantihemorroidal\b|\bshampo+\b|\bjabon\b|'
                    r'\belectrofort\b|\bgel oral\b|\bintimo\b|\bartri\w*\b'),
    dict(tag='nec-higiene', entra='Jabones, desodorantes, cuidado bucal',
         nombre='Higiene y jabones', handle='higiene-y-jabones',
         titulo=r'\bjabon\b|\bdesodorante\b|\bantisudoral\b|\bantitranspirante\b|\broll-?on\b|\benjuague bucal\b|'
                r'\bdental\b|\bbucocare\b|\bcolonia\b',
         ficha=r'\bhigiene (intima|bucal|oral)\b|\benjuague bucal\b',
         tipos={JABONES}, solo=COSMETICOS, sin_titulo=r'\bartrl\b'),
    dict(tag='nec-colageno', entra='Colágeno para tomar: polvo, líquido, cápsulas y gomitas',
         nombre='Colágeno', handle='colageno',
         titulo=r'\bcol+age\w*\b|\bcolag\w+\b|\bcolastiv\b|\bcolavital\b|\bgelicol\b|\bvitagel\b|\bbiocolageno\b|'
                r'\bedercolag\b|\bclg\b',
         solo=INGERIBLES, sin_topico=True),
    dict(tag='nec-gym', entra='Whey, creatina, aminoácidos, carbohidratos',
         nombre='Gym y proteína', handle='gym-y-proteina',
         titulo=r'\bwhey\b|\bprotein[a]?\b|\bcreatin\w*\b|\bcreatech\b|\bcrea stack\b|\bbcaa\b|\bl-glutamina\b|'
                r'\bl-arginina\b|\bcitrulina\b|\bcarbs\b|\bisolate\b|\bprovegan\b|\bburner\b',
         ficha=r'^[^|]*\bl-carnitina\b', tipos={PROTEINAS}, solo=INGERIBLES, sin_topico=True),
    dict(tag='nec-ninos', entra='Productos que se nombran Kids, Niños, Baby o Jr',
         nombre='Niños', handle='ninos',
         titulo=r'\b\w*k[iy]ds\b|\bninos?\b|\bbaby\b|\bbebes?\b|\bjr\b|\bjunior\b|\bchildren\b|\bnutrichildren\b|'
                r'\binfantil\b|\bpediatr\w*\b|\bkinder\b',
         ficha=r'^[^.|]*\b(para (ninos|bebes)|infantil)\b'),
    dict(tag='nec-ellas', entra='Productos que se nombran para mujer, mamás o menopausia',
         nombre='Para ellas', handle='para-ellas',
         titulo=r'\bwom[ae]n\b|\bfemale\b|\bfemin\w*\b|\bfems\b|\bmujer\b|\bmenop\w*\b|\w*pausia\b|\bclimaterix\b|'
                r'\bmamas?\b|\bp-natal\b|\bdm\b',
         ficha=r'^[^.]*\b(para (la )?mujer(es)?|femenin[oa]|menopausia|zona vulvar|prenatal)\b'),
    dict(tag='nec-ellos', entra='Productos que se nombran para hombre o próstata',
         nombre='Para ellos', handle='para-ellos',
         titulo=r'\b(for )?men\b|\bmale\b|\bhombres?\b|\bprost\w*\b|\bprosmen\b|\bpros formula\b|\bproslan\b|'
                r'\bpsa\b|\bhm\b|\bpapichulo\b',
         ficha=r'^[^.]*\b(para (el )?hombres?|masculin[oa]|prostata)\b'),
    dict(tag='nec-sueno', entra='Melatonina y productos que se nombran sueño, relax, estrés o ansiedad',
         nombre='Sueño y relajación', handle='sueno-y-relajacion',
         titulo=r'\bmelaton\w*\b|\bsleep\b|\bsuenos?\b|\bsomni\w*\b|\bsogno\w*\b|\bsiesta\b|\bnuit\b|\brelax\b|'
                r'\bestr?es+\b|\bantstres\b|\bansie\w*\b|\bansio\w*\b|\bansias\b|\bangustia\b|\bnerv(san|iux|in)\b|'
                r'\bpassycalm\b|\btranquil\w*\b',
         ficha=r'\bsedante\b|\btrastornos del sueno\b|\bconciliar el sueno\b|\binsomnio\b',
         solo=INGERIBLES, sin_topico=True),
    dict(tag='nec-digestion', entra='Fibra, psyllium, linaza, probióticos, enzimas',
         nombre='Digestión y fibra', handle='digestion-y-fibra',
         titulo=r'\b\w*fibra\w*\b|\b\w*fib[ae]r\b|\bpsyllium\b|\blinaza\b|\bprobiot\w*\b|\bprebiot\w*\b|\blactobacil\w*\b|'
                r'\bdigest\w*\b|\benzy\w+\b|\benzo\w+\b|\bgastro\w*\b|\bstomatique\b|\blax\w+\b|\bnutralax\b|'
                r'\bcolon\w*\b|\breflu\b|\bfloraphilus\b|\benterophylus\b|\bnaturflora\b|\bcranbiotic\b|\bpapayenz\b',
         ficha=r'\blaxante\b|\bestrenimiento\b|\bdigestiv[oa]s?\b|\bprobiotic[oa]s?\b|\bantiacido\b|\bgastritis\b|'
               r'\bflora intestinal\b|\btransito intestinal\b|\bfibra (dietaria|natural|soluble)\b|'
               r'^[^|]*\b(psyllium|lactobacillus|bacillus coagulans)\b',
         solo=INGERIBLES, sin_topico=True),
    dict(tag='nec-infusiones', entra='Tés, tisanas, matcha, miel, propóleo, jengibre, totumo',
         nombre='Infusiones, miel y propóleo', handle='infusiones-miel-y-propoleo',
         titulo=r'^t[e] |\btisanas?\b|\bmatcha\b|\bprop[o]l\w*\b|\bpropomielito\b|\bbiopromiel\b|\bmiel\w*\b|'
                r'\btotum\w*\b|\bjengibre\b|\bapithos\b|\bpanela\b',
         ficha=r'^[^|]*\b(infusion|tisana|bebida instantanea|propoleo|miel de abejas|a base de miel|totumo)\b',
         tipos={TES}, solo=INGERIBLES, sin_topico=True, sin_titulo=r'^fibra\b|^linaza\b'),
    dict(tag='nec-vitaminas', entra='Vitaminas, multivitamínicos, biotina, omega, magnesio, zinc, calcio',
         nombre='Vitaminas del día a día', handle='vitaminas-del-dia-a-dia',
         titulo=r'\bvit(amina?)?\.? [abcdek]\d*\b|\bvitaminas?\b|\bmultivit\w*\b|\bcomplejo b\b|\bb-?complex\b|'
                r'\bb-100\b|\bb12\b|\bgrupo b\b|\bbiotin[a]?\b|\bacido folico\b|\bbetacaroteno\b|\bvitaday\b|'
                r'\babsorb d3\b|\bduovit\b|\bomega\b|\bkrill\b|\bfish oil\b|\bhigado( de)? bacalao\b|\bvit c\b|'
                r'\bmitrum\b|\bgeriavital\b|\bvitaton\b|'
                # minerales («Mg» solo como símbolo suelto, no la unidad de «500 mg»)
                r'\bmagnesi\w*\b|\bmagenesio\b|(?<!\d)(?<!\d )\bmg\b|\bzinc\b|\bzin\b|\bcalci\w*\b|\bcal-?mag\b|'
                r'\bcal mag\b|\bpotasi\w*\b|\bpotassium\b|\bhierro\b|\bferro\w+\b|\bseleni\w*\b|\bchromium\b|'
                r'\bcromo\b|\bosteocalcio\b|\bremineral\b|\bsilicio\b|\bpentamagnesio\b|\bcitramag\b',
         ficha=r'^[^|]*\b(multivitaminico|suplemento vitaminico|suplemento de vitaminas?|vitaminas(,| y) minerales|complejo b)\b',
         solo=INGERIBLES, sin_topico=True),
    dict(tag='nec-plantas', entra='Extractos de una planta u hongo: alcachofa, caléndula, ginkgo, valeriana…',
         nombre='Plantas y extractos', handle='plantas-y-extractos',
         titulo=r'\b(' + PLANTAS + r')\b', ficha=r'^[^|]*\b(' + PLANTAS + r')\b', solo=INGERIBLES, sin_topico=True,
         sin_titulo=r'^fibra\b|^linaza\b'),
]


def norm(texto):
    """Minúsculas, sin tildes ni apóstrofos: «Té» → «te», «Lion's» → «lions»."""
    t = unicodedata.normalize('NFKD', texto.lower().replace("'", '').replace('’', ''))
    return re.sub(r'\s+', ' ', ''.join(c for c in t if not unicodedata.combining(c))).strip()


def texto_ficha(body):
    """Primer párrafo de la ficha y, si los hay, los de uso declarado. El resto (composición, modo de uso,
    advertencias) no se mira: ahí «niños», «embarazo» o un ingrediente no describen para qué es el producto."""
    if 'Ficha en construcción' in body:
        return ''
    parrafos = [norm(html.unescape(re.sub(r'<[^>]+>', ' ', p))) for p in re.split(r'</p>', body) if p.strip()]
    if not parrafos:
        return ''
    usos = [p for p in parrafos[1:] if re.match(r'(uso terapeutico|efectos cosmeticos|indicaciones|usos?)\b', p)]
    return ' | '.join([parrafos[0]] + usos)


def clasificar(titulo, body, tipo):
    """→ lista de (tag, motivo), máximo MAX_COLECCIONES, en orden de prioridad."""
    t, f = norm(titulo), texto_ficha(body)
    topico = tipo in COSMETICOS or bool(re.search(ES_TOPICO, f))
    salida = []
    for c in COLECCIONES:
        if c.get('sin_topico') and topico:
            continue
        if not topico and 'solo' in c and tipo not in c['solo']:
            continue
        if topico and 'solo' in c and not (c['solo'] & COSMETICOS):
            continue
        if c.get('sin_titulo') and re.search(c['sin_titulo'], t):
            continue
        m = re.search(c['titulo'], t)
        if m:
            motivo = m.group(0).strip()
        elif c.get('ficha') and re.search(c['ficha'], f):
            motivo = 'ficha: ' + re.search(c['ficha'], f).group(0).strip()[-40:]
        elif tipo in c.get('tipos', ()):
            motivo = 'tipo: ' + tipo
        else:
            continue
        salida.append((c['tag'], motivo))
    return salida[:MAX_COLECCIONES]


def leer_fuente():
    with open(FUENTE, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def filas_clasificadas(productos=None):
    filas = []
    for p in productos or leer_fuente():
        r = clasificar(p['Title'], p['Body (HTML)'], p['Type'])
        filas.append({'Handle': p['Handle'], 'Title': p['Title'], 'Type': p['Type'],
                      'colecciones': '|'.join(tag for tag, _ in r), 'motivo': '|'.join(m for _, m in r)})
    return filas


def destacados(tag, filas, por_handle, juan):
    """8 sugeridos: primero los de Juan, luego con foto, ficha completa, regla por nombre y marcas variadas."""
    def motivo_de(f):
        m = dict(zip(f['colecciones'].split('|'), f['motivo'].split('|')))[tag]
        return 'ficha' if m.startswith('ficha:') else m

    def clave(f):
        p = por_handle[f['Handle']]
        return (f['Handle'] not in juan, not p['Image Src'].strip(), p['Status'] != 'active',
                'Ficha en construcción' in p['Body (HTML)'], motivo_de(f) in ('ficha', 'tipo: ' + p['Type']), f['Handle'])
    candidatos = sorted(((f, por_handle[f['Handle']]['Vendor'], motivo_de(f)) for f in filas
                         if tag in f['colecciones'].split('|')), key=lambda c: clave(c[0]))
    elegidos, cuenta = [], {}
    for tope_marca, tope_motivo in ((3, 2), (99, 99)):  # primera pasada: variedad de marcas y de tipo de producto
        for f, marca, motivo in candidatos:
            if f in elegidos or len(elegidos) >= N_DESTACADOS:
                continue
            if f['Handle'] in juan or (cuenta.get(marca, 0) < tope_marca and cuenta.get(motivo, 0) < tope_motivo):
                elegidos.append(f)
                cuenta[marca] = cuenta.get(marca, 0) + 1
                cuenta[motivo] = cuenta.get(motivo, 0) + 1
    return elegidos


MENU = [
    ('Cabello', ['nec-cabello', 'nec-tintes']),
    ('Piel e higiene', ['nec-piel', 'nec-higiene']),
    ('Vitaminas y colágeno', ['nec-vitaminas', 'nec-colageno']),
    ('Gym y proteína', ['nec-gym']),
    ('Bienestar natural', ['nec-digestion', 'nec-sueno', 'nec-plantas', 'nec-infusiones']),
    ('Para ellas · ellos · niños', ['nec-ellas', 'nec-ellos', 'nec-ninos']),
    ('Todo el catálogo', []),
]


def escribir_md(filas, productos):
    por_handle = {p['Handle']: p for p in productos}
    with open(JUAN, encoding='utf-8', newline='') as f:
        juan = {r['handle'] for r in csv.DictReader(f)}
    nombre = {c['tag']: c['nombre'] for c in COLECCIONES}
    total = len(filas)
    con = sum(1 for f in filas if f['colecciones'])
    L = ['# Colecciones por necesidad · 14 dic 2026', '',
         f'Fuente: `shopify/productos_shopify.csv` ({total} productos). Generado con `python3 scripts/colecciones.py`; '
         'el detalle producto por producto está en `colecciones.csv`.', '',
         f'- Con al menos una colección: **{con}** ({con * 100 / total:.1f}%).',
         f'- Sin ninguna colección: **{total - con}** ({(total - con) * 100 / total:.1f}%). '
         'Siguen visibles por su «Type» y en «Todo el catálogo».',
         '- Cada colección es automática en Shopify con la condición «Product tag is equal to» + la etiqueta. '
         'Las etiquetas todavía no están en la tienda: hay que agregarlas a la columna Tags al importar.',
         '- «Activos» son los que tienen Status active en el CSV; los demás están en borrador y no se ven en la tienda. '
         '«Con foto» cuenta los productos con Image Src no vacío. ★ marca los productos de la lista de Juan.', '',
         '| Colección | Handle sugerido | Etiqueta | Productos | Activos | Con foto | Qué entra |', '|---|---|---|---:|---:|---:|---|']
    detalle = ['', '## Destacados sugeridos (8 por colección)', '']
    for c in COLECCIONES:
        mias = [f for f in filas if c['tag'] in f['colecciones'].split('|')]
        fotos = sum(1 for f in mias if por_handle[f['Handle']]['Image Src'].strip())
        activos = sum(1 for f in mias if por_handle[f['Handle']]['Status'] == 'active')
        L.append(f"| {c['nombre']} | `{c['handle']}` | `{c['tag']}` | {len(mias)} | {activos} | {fotos} | {c['entra']} |")
        detalle += [f"### {c['nombre']} (`{c['tag']}`)", '']
        for i, f in enumerate(destacados(c['tag'], filas, por_handle, juan), 1):
            foto = '' if por_handle[f['Handle']]['Image Src'].strip() else ' (sin foto)'
            detalle.append(f"{i}. {'★ ' if f['Handle'] in juan else ''}{f['Title']}{foto} · `{f['Handle']}`")
        detalle.append('')
    L += detalle + ['## Menú principal propuesto', '']
    for i, (entrada, tags) in enumerate(MENU, 1):
        sub = ' → ' + ', '.join(nombre[t] for t in tags) if tags else ' → /collections/all'
        L.append(f'{i}. **{entrada}**{sub}')
    L += ['', 'Para la portada: Cabello, Piel y rostro, Colágeno, Vitaminas del día a día, Gym y proteína y Digestión y fibra '
          'son las seis con más producto y foto.']
    sin = [f for f in filas if not f['colecciones']]
    por_tipo = {}
    for f in sin:
        por_tipo[f['Type']] = por_tipo.get(f['Type'], 0) + 1
    L += ['', '## Sin colección, por Type', '', '| Type | Productos |', '|---|---:|']
    L += [f'| {t} | {n} |' for t, n in sorted(por_tipo.items(), key=lambda x: -x[1])]
    L += ['', 'Son sobre todo nombres de marca que no dicen qué es el producto (Biofull, Vtl 100, Multi Plex, sprays '
          'Jaquin) con la ficha en construcción; al completar la ficha y volver a correr el script, varios se ubican solos. '
          'También quedan fuera, por no tener colección propia: esencias florales, vinagre de manzana, estevia, lecitina, '
          'resveratrol, calostro, glucosamina y cartílago.', '']
    (SALIDA / 'COLECCIONES.md').write_text('\n'.join(L), encoding='utf-8')


def main():
    productos = leer_fuente()
    filas = filas_clasificadas(productos)
    SALIDA.mkdir(parents=True, exist_ok=True)
    with open(SALIDA / 'colecciones.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['Handle', 'Title', 'Type', 'colecciones', 'motivo'])
        w.writeheader()
        w.writerows(filas)
    escribir_md(filas, productos)
    con = sum(1 for f in filas if f['colecciones'])
    print(f'{len(filas)} productos, {con} con colección ({con * 100 / len(filas):.1f}%)')
    for c in COLECCIONES:
        print(f"  {c['nombre']:<28} {sum(1 for f in filas if c['tag'] in f['colecciones'].split('|'))}")


if __name__ == '__main__':
    main()
