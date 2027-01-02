"""Hojas con el primer fotograma de Shorts publicos, para estudiar arranques. python f0.py lista.txt salida.jpg...
lista: numero, canal, T (exploto) o B (no), visitas, id. Las imagenes solo pasan por memoria."""
import io, sys, urllib.request, concurrent.futures as cf
from PIL import Image, ImageDraw
L = [l.rstrip('\n').split('\t') for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
W, H = 150, 267


def trae(l):
    for n in ('frame0', 'oardefault', 'hqdefault'):
        try: return n, Image.open(io.BytesIO(urllib.request.urlopen(f'https://i.ytimg.com/vi/{l[4]}/{n}.jpg', timeout=15).read())).convert('RGB')
        except Exception: pass
    return 'nada', Image.new('RGB', (W, H))


with cf.ThreadPoolExecutor(8) as x: I = list(x.map(trae, L))
filas = []
for l, (n, im) in zip(L, I):
    if not filas or filas[-1][0] != (l[1], l[2]): filas.append(((l[1], l[2]), []))
    k = max(W / im.width, H / im.height); im = im.resize((round(im.width * k), round(im.height * k))); x0 = (im.width - W) // 2; im = im.crop((x0, 0, x0 + W, H)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 13), fill=(0, 90, 0) if l[2] == 'T' else (120, 0, 0)); d.text((2, 1), f"{l[0]} {l[2]} {l[3]}{'' if n == 'frame0' else ' (' + n[:3] + ')'}", fill=(255, 255, 255)); filas[-1][1].append(im)
for q in range(0, len(filas), 8):                                           # cuatro canales por hoja: a la izquierda los que explotaron, a la derecha los que no
    P = filas[q:q + 8]; S = Image.new('RGB', (W * 12 + 10, H * 4))
    for j, (_, r) in enumerate(P):
        for i, im in enumerate(r): S.paste(im, ((j % 2) * (W * 6 + 10) + i * W, (j // 2) * H))
    S.save(f'f0_{q // 8}.jpg', quality=82)
print(len(L), 'pedidas;', sum(n == 'frame0' for n, _ in I), 'con primer fotograma;', sum(n == 'nada' for n, _ in I), 'sin imagen')
