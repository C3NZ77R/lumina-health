"""Quita el fondo a las fotos del giro y las deja como WebP con alfa, recortadas al producto."""
import sys, pathlib
from PIL import Image
from rembg import remove, new_session
src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); dst.mkdir(exist_ok=True)
s = new_session('isnet-general-use' if len(sys.argv) > 3 else 'u2net')
for f in sorted(src.glob('*.jpg')):
    im = remove(Image.open(f).convert('RGB'), session=s, alpha_matting=False)
    im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox())
    lado = max(im.size); lienzo = Image.new('RGBA', (lado, lado), (0, 0, 0, 0))
    lienzo.paste(im, ((lado - im.width) // 2, (lado - im.height) // 2))
    lienzo.thumbnail((900, 900), Image.LANCZOS)
    out = dst / (f.stem + '.webp'); lienzo.save(out, 'WEBP', quality=92, method=6)
    a = lienzo.getchannel('A'); assert a.getextrema()[0] == 0 and a.getextrema()[1] == 255, f  # hay transparencia y hay producto
    print(out.name, lienzo.size, out.stat().st_size // 1024, 'KB')
