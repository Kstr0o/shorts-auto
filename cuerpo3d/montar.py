# python cuerpo3d/montar.py <carpeta de fotogramas> <salida.mp4> [ancho] [fps]     color, rotulos y sonido
import glob, json, os, subprocess, sys; from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(AQ + '/tiempos.json')); K = json.load(open(AQ + '/marcas.json')); ent, sal = sys.argv[1:3]; w = int(sys.argv[3]) if len(sys.argv) > 3 else 1920; fps = int(sys.argv[4]) if len(sys.argv) > 4 else 24; h = w * 9 // 16; k = w / 1920
P = {n: (a, b) for n, a, b in K['planos']}; norm = lambda s: ''.join(c for c in s.lower() if c.isalnum()); W = lambda q, x, n=0: round([p for p in T[q]['pal'] if norm(p[2]) == x][n][0] * 24)
F = lambda s: ImageFont.truetype(AQ + '/../assets/fuentes/Baloo2-ExtraBold.ttf', max(8, int(s * k))); AM = (255, 214, 64)
a, b = P['meses']; m = (b - a) / 3
# (primer fotograma, ultimo, texto, plano, punto, desplazamiento del texto respecto al punto)
R = [(W(4, 'bolsa'), W(4, 'bolsa') + 50, 'LA BOLSA', 'bolsa', 'pared', (330, -150)), (W(4, 'puntito'), P['bolsa'][1], 'EL PUNTO NEGRO', 'bolsa', 'punto', (400, -190)), (W(5, 'superficie'), W(5, 'revés') - 22, 'TU PIEL', 'tira', 'piel', (240, -210)), (W(5, 'revés') + 10, P['tira'][1], 'LA PARED DEL QUISTE', 'tira', 'pared', (330, 60)),
     (P['fuera'][0] + 4, P['fuera'][1], 'TU PIEL', 'fuera', 'piel', (-330, -190)), (P['hacia'][0] + 2, P['hacia'][1], 'EL QUISTE', 'hacia', 'pared', (330, -60)), (W(9, 'bolsa'), W(9, 'bolsa') + 44, 'LA BOLSA', 'queda', 'pared', (330, -130))]
C = [(round(a + m * i), round(a + m * (i + 1)) - 2, f'MES {i + 1}', 930) for i in range(3)] + [(W(8, 'piel'), P['muerta'][1], 'PIEL MUERTA', 905)]
def texto(d, x, y, t, s, c, al=1.):
    f = F(s); q = d.textbbox((0, 0), t, font=f, stroke_width=int(7 * k)); d.text((x - (q[0] + q[2]) / 2, y - (q[1] + q[3]) / 2), t, font=f, fill=c, stroke_width=int(7 * k), stroke_fill=(12, 10, 16)); return (q[2] - q[0]) / 2, (q[3] - q[1]) / 2
def rotula(im, n):
    d = ImageDraw.Draw(im)
    for i, j, t, y in C:
        if i <= n < j: texto(d, w / 2, y * k, t, (96 if t[0] == 'M' else 128) * (1 + .14 * max(0, 1 - (n - i) / 4)), 'white' if t[0] == 'M' else AM)
    for i, j, t, pl, pt, (dx, dy) in R:
        if i <= n < j:
            u, v = K['pos'][str(n)][pt]; x, y = u * w, (1 - v) * h; e = min(1, (n - i + 1) / 5); tx, ty = x + dx * k * e, y + dy * k * e; d.line([(x, y), (tx, ty)], fill=(12, 10, 16), width=int(11 * k)); d.line([(x, y), (tx, ty)], fill='white', width=int(5 * k)); r = 11 * k; d.ellipse((x - r, y - r, x + r, y + r), fill=AM, outline=(12, 10, 16), width=max(1, int(3 * k)))
            texto(d, tx, ty, t, 70 * (.6 + .4 * e), 'white')
    return im
if __name__ == '__main__':
    fs = sorted(glob.glob(ent + '/[0-9]*.jpg')); E = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-i', AQ + '/mezcla.wav', '-vf', 'eq=saturation=1.20:contrast=1.03,vignette=PI/6.5,format=yuv420p', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', sal], stdin=subprocess.PIPE)
    for f in fs: im = Image.open(f).convert('RGB'); im = im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS); E.stdin.write(rotula(im, int(os.path.basename(f)[:5])).tobytes())
    E.stdin.close(); E.wait(); print(len(fs), 'fotogramas')
