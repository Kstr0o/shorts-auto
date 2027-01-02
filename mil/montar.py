# python mil/montar.py video_mudo.mp4 salida.mp4 [ancho]     color + espejo (los mayores, a la izquierda, como en el marcador) + marcador + subtitulos + mezcla de sonido
import json, os, subprocess, sys; from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); CASO = os.environ.get('MIL') or open(AQ + '/caso.txt').read().strip(); DC = f'{AQ}/{CASO}'; V = DC + '/voz/'; sys.path.insert(0, DC); import montaje; MARCA, GANCHO = montaje.marcador, getattr(montaje, 'GANCHO', {}); T = json.load(open(V + 'tiempos.json', encoding='utf-8')); B = json.load(open(V + 'planos.json')); ent, sal = sys.argv[1:3]; w = int(sys.argv[3]) if len(sys.argv) > 3 else 1080; h = w*16//9; k = w/1080
FN = lambda n, s: ImageFont.truetype(f'{AQ}/../assets/fuentes/{n}.ttf', max(6, int(s*k))); AM, AZ = (255, 176, 10), (28, 98, 240); COL = dict(narrador=(255, 255, 255), pequeno=(255, 206, 40), mayor=(120, 200, 255), papa=(150, 240, 130), papanoel=(255, 112, 100), rey=(205, 165, 255), hombre=(120, 200, 255), mujer=(255, 160, 205), cachas=(255, 112, 100), vago=(120, 200, 255), madre=(255, 160, 205), abuela=(205, 165, 255), nieto=(255, 206, 40), paisano=(150, 240, 130), urbano=(120, 200, 255), vecina=(205, 165, 255), zombi=(150, 240, 130), fantasma=(200, 195, 255), suegra=(255, 160, 205), yerno=(120, 200, 255), hija=(255, 206, 40), soltero=(255, 190, 60), novia=(255, 160, 205), novio=(255, 160, 205), perro=(255, 190, 110), gato=(170, 200, 255), humano=(150, 240, 130), bebe=(255, 206, 40), nino=(255, 206, 40))
MAR = MARCA(T, B); FIN = max(b for a, b in B.values())
def trozos():       # de 1 a 3 palabras por rotulo
    S = []
    for q, f in enumerate(T):
        if q in GANCHO: S.append((f['ini'] if S else 0, f['fin'] + .12, GANCHO[q], None)); continue
        P = f['texto'].split(); pal = f['pal']; G = [[]]
        for i, p in enumerate(P):
            if G[-1] and (len(G[-1]) == 3 or len(' '.join(P[j] for j in G[-1] + [i])) > 16 or P[G[-1][-1]][-1] in '.?!:' or P[G[-1][-1]][-1] == ','): G.append([])
            G[-1].append(i)
        for j, g in enumerate(G): S.append((0 if not S else f['ini'] if j == 0 else pal[g[0]][0], pal[G[j+1][0]][0] if j+1 < len(G) else f['fin'] + .12, ' '.join(P[i] for i in g), COL[f['quien']]))
    return [(a, min(b, S[i+1][0]) if i+1 < len(S) else FIN + 1, s, c) for i, (a, b, s, c) in enumerate(S)]
S = trozos()
def marcador(d, t):
    izq, der, na, nb, ca, cb, *_ = next(x for x in reversed(MAR) if t >= x[6]); ca, cb = (AZ, AM) if ca is None else (ca, cb); ga, gb = ([x[6] for i, x in enumerate(MAR) if i and x[:2] == MAR[i-1][:2] and int(x[j]) > int(MAR[i-1][j])] for j in (2, 3))
    y0, y1 = 118*k, 226*k; x0, x1 = 60*k, w - 60*k; m = w/2; gol = lambda G: max([0] + [1 - abs(t - q - .10)/.18 for q in G if q <= t < q + .3])
    d.rounded_rectangle((x0 - 7*k, y0 - 7*k, x1 + 7*k, y1 + 7*k), 40*k, fill=(255, 255, 255)); d.rounded_rectangle((x0, y0, m + 30*k, y1), 34*k, fill=ca); d.rounded_rectangle((m - 30*k, y0, x1, y1), 34*k, fill=cb); d.rectangle((m - 30*k, y0, m, y1), fill=ca); d.rectangle((m, y0, m + 30*k, y1), fill=cb)
    for s, x, c in ((izq, (x0 + m - 118*k)/2, 0), (der, (x1 + m + 118*k)/2, 0)): f = next(f for f in (FN('Baloo2-ExtraBold', q) for q in range(66, 30, -2)) if f.getlength(s) < 350*k); b = d.textbbox((0, 0), s, font=f); d.text((x - (b[0]+b[2])/2, (y0+y1)/2 - (b[1]+b[3])/2), s, font=f, fill='white')
    a = 126 if na != '2000' else 176; d.rounded_rectangle((m - a*k, y0 - 14*k, m + a*k, y1 + 14*k), 34*k, fill=(22, 24, 38))
    for s, x, e in ((na, m - (60 if na != '2000' else 62)*k, gol(ga)), (nb, m + (60 if na != '2000' else 118)*k, gol(gb)), ('-', m + (0 if na != '2000' else 66)*k, 0)): f = FN('Anton-Regular', (96 if s != '2000' else 84)*(1 + .9*e)); b = d.textbbox((0, 0), s, font=f); d.text((x - (b[0]+b[2])/2, (y0+y1)/2 - (b[1]+b[3])/2), s, font=f, fill=(255, 235, 90) if e or s == '-' else 'white')
def letrero(d, L, e):       # las frases del gancho, en grande: una linea blanca y debajo la palabra clave en amarillo
    for s, y, m, c in ((L[0], 1165, 120, 'white'), (L[1], 1335, 235, (255, 225, 40))): q = int(13*k); f = next(f for f in (FN('Anton-Regular', z*e) for z in range(m, 30, -4)) if f.getlength(s) < w*.90*e); x = d.textbbox((0, 0), s, font=f, stroke_width=q); d.text((w/2 - (x[0]+x[2])/2, y*k - (x[1]+x[3])/2), s, font=f, fill=c, stroke_width=q, stroke_fill=(10, 10, 18))
def rotula(im, t):
    d = ImageDraw.Draw(im); marcador(d, t)
    for a, b, s, c in S:
        if a <= t < b and c is None: letrero(d, s, 1 + .10*max(0, 1 - (t-a)/.10) if a else 1)
        elif a <= t < b:
            e = 1 + .14*max(0, 1 - (t-a)/.10) if a else 1; f = FN('Baloo2-ExtraBold', 116*e); q = int(12*k); x = d.textbbox((0, 0), s, font=f, stroke_width=q)
            if x[2]-x[0] > w*.93: f = FN('Baloo2-ExtraBold', 116*e*w*.93/(x[2]-x[0])); x = d.textbbox((0, 0), s, font=f, stroke_width=q)
            d.text((w/2 - (x[0]+x[2])/2, 1375*k - (x[1]+x[3])/2), s, font=f, fill=c, stroke_width=q, stroke_fill=(10, 10, 18))
    return im
if __name__ == '__main__':
    fps = 24; L = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', ent, '-vf', f'fps={fps},scale={w}:{h}:flags=lanczos,hflip,eq=saturation=1.35:contrast=1.06', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    E = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-i', V + 'mezcla.flac', '-af', 'pan=stereo|c0=c1|c1=c0,loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', sal], stdin=subprocess.PIPE)
    i = 0
    while len(b := L.stdout.read(w*h*3)) == w*h*3: E.stdin.write(rotula(Image.frombytes('RGB', (w, h), b), i/fps).tobytes()); i += 1
    E.stdin.close(); E.wait(); print(i, 'fotogramas')
