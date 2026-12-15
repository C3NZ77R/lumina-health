"""Collages 1920x1080 JPG por nicho: foto + ID Dropi + nombre, solo productos con foto real.

Uso: python3 scripts/collage_nichos.py [carpeta_fotos_por_id_dropi=catalogo/fotos_por_id] [salida]
Fuente: shopify/productos_shopify.csv (Type = nicho, Tags = dropi-<ID>).
Si falta la foto de Dropi (o es su cartel "FOTO PENDIENTE"), busca la local por SKU; si no hay, el producto no sale.
Estilo: colores y fuentes de la web (web/assets/lumina.css): Anton + Inter, verde Lumina, menta y amarillo.
"""
import csv, glob, hashlib, json, math, os, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, COLS, ROWS = 1920, 1080, 6, 3
CACHE = sys.argv[1] if len(sys.argv) > 1 else "catalogo/fotos_por_id"
OUT = sys.argv[2] if len(sys.argv) > 2 else 'salida/collages_nichos_2026-12-14'
EXCLUSIVOS = 'shopify/exclusivos.csv'  # columna dropi_id; esos productos no salen en el catálogo
PENDIENTE = '885e2b1d4fcf51b053a3968dac42b00a'  # md5 del cartel "FOTO PENDIENTE" de Dropi
BG, INK, INK2, GREEN, MINT, SUN, LINE = '#f5f8f3', '#0b3d2e', '#48655a', '#1fa971', '#e6f4ec', '#ffd23f', '#dbe6de'


def anton(s):
    return ImageFont.truetype('web/assets/fonts/anton-0.woff2', s)


def inter(s, peso=400):
    f = ImageFont.truetype('web/assets/fonts/inter-1.woff2', s)
    f.set_variation_by_axes([peso])  # Inter variable: el único eje es el peso
    return f


# shortcut: skincare se separa de "Cuidado personal" por palabras clave; ajustar la lista si algo cae mal.
SKIN = re.compile(r'crema|protector|solar|facial|contorno|serum|suero|glicol|desmanch|locion|loción|mascarilla|'
                  r'antiedad|acne|acné|humectante|hidratante|aplicacion|aplicación|exfoli|micelar|cicatri|despig|sundark|gel', re.I)
NO_SKIN = re.compile(r'dental|bucal|hemorroid|varic|desodor|antisudor|rol on|dolo|artr|oral', re.I)


def nicho(r):
    t = r['Type'] or 'Otros'
    if t == 'Cuidado personal' and SKIN.search(r['Title']) and not NO_SKIN.search(r['Title']):
        return 'Skincare'
    return t


def foto(i, sku):
    p = f'{CACHE}/{i}.jpg'
    if os.path.exists(p) and os.path.getsize(p) and hashlib.md5(open(p, 'rb').read()).hexdigest() != PENDIENTE:
        return p
    for pat in (f'catalogo/imagenes/{sku}/*', f'catalogo/fotos_dropi/{sku}/*', f'salida/fotos_v2/{sku}_*', f'salida/fotos470/{sku}_*'):
        g = sorted(glob.glob(pat)) if sku else []
        if g:
            return g[0]


def cargar(src):
    """Abre la foto, la aplana sobre blanco y le quita el borde blanco. None si no abre."""
    try:
        p = Image.open(src)
        p.draft('RGB', (900, 900))  # los JPG grandes se decodifican ya reducidos
        p = ImageOps.exif_transpose(p).convert('RGBA')
        p.thumbnail((900, 900))  # en memoria solo hace falta el tamaño de la tarjeta
    except OSError:
        return None
    plano = Image.alpha_composite(Image.new('RGBA', p.size, 'white'), p).convert('RGB')
    caja = ImageChops.difference(plano, Image.new('RGB', p.size, 'white')).point(lambda v: 255 if v > 18 else 0).getbbox()
    return plano.crop(caja) if caja else None  # foto toda blanca = sin producto


def lineas(d, txt, f, w, n=2):
    """Parte el nombre en hasta n líneas que quepan en w; la última se corta con …"""
    out, palabras = [], txt.split()
    while palabras and len(out) < n:
        l = palabras.pop(0)
        while palabras and d.textlength(l + ' ' + palabras[0], font=f) <= w:
            l += ' ' + palabras.pop(0)
        out.append(l)
    if palabras or d.textlength(out[-1], font=f) > w:
        l = out[-1]
        while d.textlength(l + '…', font=f) > w:
            l = l[:-1]
        out[-1] = l.rstrip() + '…'
    return out


def ajusta(d, palabras, ancho, grande, chico):
    """Tamaño de Anton más grande con el que la palabra más larga del nicho cabe en la barra."""
    for t in range(grande, chico - 1, -4):
        if max(d.textlength(w, font=anton(t)) for w in palabras) <= ancho:
            return t
    return chico


def hoja(nom, prods, pg, pags, total):
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)

    # Barra lateral de marca: verde profundo con un halo verde claro abajo.
    SB = 460
    d.rectangle((0, 0, SB, H), fill=INK)
    halo = Image.new('L', (W, H), 0)
    ImageDraw.Draw(halo).ellipse((-260, H - 420, 420, H + 260), fill=110)
    im.paste(Image.new('RGB', (W, H), GREEN), (0, 0), halo.filter(ImageFilter.GaussianBlur(120)))
    d.rectangle((SB, 0, W, H), fill=BG)  # el halo no se sale de la barra
    d.text((56, 64), 'LUMINA HEALTH', font=inter(22, 700), fill='#bfebd8')
    d.text((56, 96), 'Catálogo por nicho', font=inter(20, 400), fill='#8fb8a6')
    palabras = nom.upper().split()
    # palabras cortas como "Y" van pegadas a la anterior; el tamaño se ajusta al renglón más ancho
    renglones = []
    for w in palabras:
        if renglones and len(w) <= 2:
            renglones[-1] += ' ' + w
        else:
            renglones.append(w)
    t = ajusta(d, renglones, SB - 110, 120, 56)
    y = 250
    for r in renglones:
        d.text((52, y), r, font=anton(t), fill='white')
        y += int(t * 1.08)
    d.rectangle((56, y + 26, 156, y + 34), fill=SUN)
    d.text((56, y + 60), f'{total} productos', font=inter(30, 600), fill='white')
    d.text((56, H - 170), 'HOJA', font=inter(20, 700), fill='#8fb8a6')
    d.text((52, H - 142), f'{pg:02d}', font=anton(96), fill=SUN)
    d.text((52 + d.textlength(f'{pg:02d}', font=anton(96)) + 12, H - 100), f'/ {pags:02d}', font=inter(30, 500), fill='#bfebd8')
    d.text((SB - 40, H - 64), 'Pide con el ID', font=inter(20, 500), fill='#bfebd8', anchor='rm')

    # Cuadrícula de tarjetas.
    m, gap = 44, 20
    cw = (W - SB - 2 * m - (COLS - 1) * gap) // COLS
    ch = (H - 2 * m - (ROWS - 1) * gap) // ROWS
    filas_usadas = math.ceil(len(prods) / COLS)
    top = (H - filas_usadas * ch - (filas_usadas - 1) * gap) // 2
    cajas = [(SB + m + (k % COLS) * (cw + gap), top + (k // COLS) * (ch + gap)) for k in range(len(prods))]
    sombra = Image.new('L', (W, H), 0)
    sd = ImageDraw.Draw(sombra)
    for x, y in cajas:
        sd.rounded_rectangle((x + 2, y + 10, x + cw - 2, y + ch + 8), 24, fill=34)
    im.paste(Image.new('RGB', (W, H), INK), (0, 0), sombra.filter(ImageFilter.GaussianBlur(14)))

    fid, fnom = inter(20, 700), inter(16, 500)
    for (x, y), (i, titulo, p) in zip(cajas, prods):
        d.rounded_rectangle((x, y, x + cw, y + ch), 24, fill='white')
        bw, bh = cw - 36, ch - 142
        f_ = ImageOps.contain(p, (bw, bh), Image.LANCZOS)
        mascara = Image.new('L', f_.size, 0)
        ImageDraw.Draw(mascara).rounded_rectangle((0, 0, f_.width - 1, f_.height - 1), 14, fill=255)
        im.paste(f_, (x + (cw - f_.width) // 2, y + 18 + (bh - f_.height) // 2), mascara)
        py = y + ch - 114
        d.line((x + 18, py, x + cw - 18, py), fill=LINE, width=2)
        tid = f'ID {i}'
        iw = d.textlength(tid, font=fid)
        d.rounded_rectangle((x + 16, py + 14, x + 16 + iw + 26, py + 46), 16, fill=SUN)
        d.text((x + 29, py + 30), tid, font=fid, fill=INK, anchor='lm')
        for n, l in enumerate(lineas(d, titulo, fnom, cw - 32)):
            d.text((x + 17, py + 56 + n * 20), l, font=fnom, fill=INK2)
    return im


def main():
    solo = os.environ.get('NICHO')  # prueba: NICHO=Skincare HOJAS=1 python3 scripts/collage_nichos.py
    max_hojas = int(os.environ.get('HOJAS', 999))
    sku = {d['id']: d['sku'] for d in json.load(open('salida/catalogo_aura_2026-12-09/dropi_todo.json'))}
    filas = list(csv.DictReader(open('shopify/productos_shopify.csv')))
    # Los exclusivos del ecommerce no salen en el catálogo para dropshippers.
    excl = {r['dropi_id'] for r in csv.DictReader(open(EXCLUSIVOS))} if os.path.exists(EXCLUSIVOS) else set()
    filas = [r for r in filas if r['Tags'].split('dropi-')[1].split(',')[0].strip() not in excl]
    print('exclusivos fuera del catálogo:', len(excl))
    grupos = {}
    for r in filas:
        grupos.setdefault(nicho(r), []).append((r['Tags'].split('dropi-')[1].split(',')[0].strip(), r['Title'].strip('"\' ')))
    os.makedirs(OUT, exist_ok=True)
    if not solo:
        for viejo in glob.glob(f'{OUT}/*.jpg'):
            os.remove(viejo)  # la cantidad de hojas cambia según las fotos; no dejar hojas huérfanas
    por_hoja, total, fuera = COLS * ROWS, 0, []
    for n, (nom, base) in enumerate(sorted(grupos.items(), key=lambda kv: -len(kv[1])), 1):
        if solo and nom != solo:
            continue
        prods = []
        for i, titulo in sorted(base, key=lambda b: b[1].lower()):
            src = foto(i, sku.get(i))
            p = cargar(src) if src else None
            if p is None:
                fuera.append(f'{i}\t{titulo}')
            else:
                prods.append((i, titulo, p))
        pags = math.ceil(len(prods) / por_hoja)
        por_hoja_n = math.ceil(len(prods) / pags) if pags else por_hoja  # reparte parejo: 22 = 11 + 11, no 18 + 4
        slug = re.sub(r'[^a-z0-9]+', '_', nom.lower().translate(str.maketrans('áéíóúñ', 'aeioun'))).strip('_')
        for pg in range(min(pags, max_hojas)):
            trozo = prods[pg * por_hoja_n:(pg + 1) * por_hoja_n]
            hoja(nom, trozo, pg + 1, pags, len(prods)).save(
                f'{OUT}/{n:02d}_{slug}_{pg + 1:02d}.jpg', quality=95, subsampling=0, dpi=(144, 144))
        total += len(prods)
        print(f'{nom}: {len(prods)} con foto, {pags} hojas', flush=True)
    if not solo:
        open(f'{OUT}/sin_foto.txt', 'w').write('\n'.join(fuera) + '\n')
        assert total + len(fuera) == len(filas), (total, len(fuera), len(filas))  # nadie se pierde ni se repite
    print('con foto', total, '· sin foto', len(fuera))


if __name__ == '__main__':
    main()
