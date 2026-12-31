# python cuerpo3d/montar.py <video mudo> <salida.mp4> [ancho] [fps]     color, rotulos, subtitulos y sonido
import json, os, subprocess, sys, numpy as np; from PIL import Image, ImageDraw, ImageFilter, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(AQ + '/tiempos.json')); K = json.load(open(AQ + '/marcas.json')); ent, sal = sys.argv[1:3]; w = int(sys.argv[3]) if len(sys.argv) > 3 else 1920; fps = int(sys.argv[4]) if len(sys.argv) > 4 else 24; h = w * 9 // 16; k = w / 1920
P = {n: (a, b) for n, a, b in K['planos']}; norm = lambda s: ''.join(c for c in s.lower() if c.isalnum()); W = lambda q, x, n=0: round([p for p in T[q]['pal'] if norm(p[2]) == x][n][0] * 24)
F = lambda s: ImageFont.truetype(AQ + '/../assets/fuentes/Baloo2-ExtraBold.ttf', max(8, int(s * k))); AM = (255, 214, 64)
a, b = P['meses']; m = (b - a) / 3
# (primer fotograma, ultimo, texto, plano, punto, desplazamiento del texto respecto al punto)
R = [(W(4, 'bolsa'), W(4, 'bolsa') + 50, 'LA BOLSA', 'bolsa', 'pared', (330, -150)), (W(4, 'puntito'), P['bolsa'][1], 'EL PUNTO NEGRO', 'bolsa', 'punto', (400, -190)),
     (P['fuera'][0] + 4, P['fuera'][1], 'TU PIEL', 'fuera', 'piel', (-330, -190)), (W(9, 'bolsa'), W(9, 'bolsa') + 44, 'LA BOLSA', 'queda', 'pared', (330, -130))]
# (primer fotograma, ultimo, texto, altura, tamano, color), centrados
C = [(round(a + m * i), round(a + m * (i + 1)) - 2, f'MES {i + 1}', 170, 96, 'white') for i in range(3)] + [(W(5, 'revés') - 8, P['tira'][1], 'LA PARED', 330, 96, 'white'), (P['hacia'][0] + 2, P['hacia'][1], 'EL QUISTE', 540, 96, 'white')]
def texto(d, x, y, t, s, c, al=1.):
    f = F(s); q = d.textbbox((0, 0), t, font=f, stroke_width=int(7 * k)); d.text((x - (q[0] + q[2]) / 2, y - (q[1] + q[3]) / 2), t, font=f, fill=c, stroke_width=int(7 * k), stroke_fill=(12, 10, 16)); return (q[2] - q[0]) / 2, (q[3] - q[1]) / 2
def rotula(im, n):
    d = ImageDraw.Draw(im)
    for i, j, t, y, s, c in C:
        if i <= n < j: texto(d, w / 2, y * k, t, s * (1 + .14 * max(0, 1 - (n - i) / 4)), c)
    for i, j, t, pl, pt, (dx, dy) in R:
        if i <= n < j:
            u, v = K['pos'][str(n)][pt]; x, y = u * w, (1 - v) * h; e = min(1, (n - i + 1) / 5); tx, ty = min(x + dx * k * e, w - 40 * k - F(70).getlength(t) / 2), y + dy * k * e; d.line([(x, y), (tx, ty)], fill=(12, 10, 16), width=int(11 * k)); d.line([(x, y), (tx, ty)], fill='white', width=int(5 * k)); r = 11 * k; d.ellipse((x - r, y - r, x + r, y + r), fill=AM, outline=(12, 10, 16), width=max(1, int(3 * k)))
            texto(d, tx, ty, t, 70 * (.6 + .4 * e), 'white')
    return im
# subtitulos como los de los Shorts de Minecraft (ganchos-enero/montar.py): 1 a 3 palabras, la que suena en amarillo
FU = ImageFont.truetype(AQ + '/letra.ttf', round(88 * k)); AMS = (255, 214, 13); gr = []; may = lambda ps: ' '.join(ps).upper()
for q, f in enumerate(T):
    for i, j, p in f['pal']:
        u = gr[-1] if gr else None
        if u and u['fr'] == q and len(u['p']) < 3 and FU.getlength(may([x[2] for x in u['p']] + [p])) < 1100 * k and u['p'][-1][2][-1] not in '.,?!:' and i - u['p'][-1][1] < .45: u['p'].append((i, j, p))
        else: gr.append({'fr': q, 'p': [(i, j, p)]})
for g, sig in zip(gr, gr[1:] + [None]): g['i'] = g['p'][0][0] - .04; g['f'] = min([sig['p'][0][0] - .04 if sig else K['total'] / 24, g['p'][-1][1] + .35] + [a / 24 for a, _ in P.values() if a / 24 > g['p'][-1][0]])      # nunca pasa al plano siguiente
gr[0]['i'] = -.1; _l = {}
def linea(g, j):
    m = round(26 * k); t = [p[2].upper() + (' ' if n < len(g['p']) - 1 else '') for n, p in enumerate(g['p'])]; w_ = int(sum(map(FU.getlength, t))) + 2 * m; h_ = round(150 * k); B = Image.new('L', (w_, h_)); C_ = Image.new('RGB', (w_, h_)); x = m
    ImageDraw.Draw(B).text((m, h_ // 2), ''.join(t), font=FU, fill=255, anchor='lm', stroke_width=round(11 * k)); so = B.filter(ImageFilter.GaussianBlur(7 * k))
    for n, p in enumerate(t): ImageDraw.Draw(C_).text((x, h_ // 2), p, font=FU, fill=AMS if n == j else 'white', anchor='lm'); x += FU.getlength(p)
    A = np.maximum(np.asarray(B, float), np.roll(np.asarray(so, float), round(6 * k), 0) * .55); C_.putalpha(Image.fromarray(A.astype('uint8'))); return C_
def subtitula(im, t):
    for q, g in enumerate(gr):
        if g['i'] <= t < g['f']:
            j = max([n for n, p in enumerate(g['p']) if p[0] - .04 <= t] or [0]); L = _l.get((q, j)) or _l.setdefault((q, j), linea(g, j)); u = min(1, (t - g['i']) / .10); e = .82 + .18 * (1 + 1.6 * (u - 1) ** 3 + .6 * (u - 1) ** 2)
            if e != 1: L = L.resize((round(L.width * e), round(L.height * e)), Image.LANCZOS)
            im.paste(L, (round(w / 2 - L.width / 2), round(h * .875 - L.height / 2)), L); return im
    return im
if __name__ == '__main__':
    D = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', ent, '-vf', f'scale={w}:{h},eq=saturation=1.20:contrast=1.03,vignette=PI/6.5', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); n = 0
    E = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-i', AQ + '/mezcla.wav', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9,volume=2.6dB,alimiter=limit=0.84:attack=2:release=60:level=disabled,aresample=48000', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', sal], stdin=subprocess.PIPE)
    while len(b := D.stdout.read(w * h * 3)) == w * h * 3: q = n * 24 // fps; E.stdin.write(subtitula(rotula(Image.frombytes('RGB', (w, h), b), q), q / 24).tobytes()); n += 1
    E.stdin.close(); E.wait(); print(n, 'fotogramas')
