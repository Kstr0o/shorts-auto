# Uso: python montar.py --guion guion.json --clips carpeta --palabras palabras.json --audio mezcla.wav --salida video.mp4 [--crf 16] [--en 1.2,3.4 --fotos carpeta]
# Une los planos, anade resplandor, destellos, numeros y subtitulos con la letra del Minecraft instalado (MC_JAR).
import json, argparse, subprocess, os, io, zipfile, math, glob, numpy as np, cv2
a = argparse.ArgumentParser(); [a.add_argument('--' + k) for k in ('guion', 'clips', 'palabras', 'audio', 'salida', 'en', 'fotos')]; a.add_argument('--crf', default='16'); a.add_argument('--cada', type=int, default=1); A = a.parse_args(); W, H, FPS = 1080, 1920, 30
G = json.load(open(A.guion)); C = G['planos']; TOT = C[-1][2]; INI = {n: i / FPS for n, i, f in C}; DUR = {n: (f - i) / FPS for n, i, f in C}; PAL = json.load(open(A.palabras))       # [[inicio, fin, palabra, frase]]
JAR = os.environ.get('MC_JAR') or os.path.expandvars(r'%APPDATA%\.minecraft\versions\1.21.7\1.21.7.jar')
LET = cv2.imdecode(np.frombuffer(zipfile.ZipFile(JAR).read('assets/minecraft/textures/font/ascii.png'), np.uint8), cv2.IMREAD_UNCHANGED); LET = (LET[..., 3] if LET.shape[-1] == 4 else LET[..., 0]) > 100


def glifo(c):
    if c == ' ': return np.zeros((8, 4), bool)
    k = ord(c); g = LET[k // 16 * 8:k // 16 * 8 + 8, k % 16 * 8:k % 16 * 8 + 8]; w = np.where(g.any(0))[0]; return np.pad(g[:, :w[-1] + 1], ((0, 0), (0, 1)))
def linea(trozos, e):
    """trozos: [(texto, color)]. Devuelve imagen RGBA con la sombra del propio juego y un borde fino para que se lea sobre todo."""
    M = [(glifo(c), col) for t, col in trozos for c in t]; w = sum(g.shape[1] for g, _ in M); I = np.zeros((8, w, 3), np.float32); K = np.zeros((8, w), np.float32); x = 0
    for g, col in M: K[:, x:x + g.shape[1]][g] = 1; I[:, x:x + g.shape[1]][g] = col; x += g.shape[1]
    G2 = lambda z: np.repeat(np.repeat(z, e, 0), e, 1); m = e + 6; Q = np.zeros((8 * e + 2 * m, w * e + 2 * m), np.float32); c = np.zeros(Q.shape + (3,), np.float32); s = G2(K); Q2 = Q.copy(); Q2[m + e:m + e + 8 * e, m + e:m + e + w * e] = s; Q1 = Q.copy(); Q1[m:m + 8 * e, m:m + w * e] = s
    b = cv2.dilate(np.maximum(Q1, Q2), np.ones((9, 9))); b = cv2.GaussianBlur(b, (0, 0), 1.2); cs = np.zeros_like(c); cs[m + e:m + e + 8 * e, m + e:m + e + w * e] = G2(I) * .25; c1 = np.zeros_like(c); c1[m:m + 8 * e, m:m + w * e] = G2(I)
    col = np.where(Q1[..., None] > 0, c1, np.where(Q2[..., None] > 0, cs, 0)); return col, np.maximum(np.maximum(Q1, Q2), b * .85)
def pega(im, capa, x, y, op=1., esc=1.):
    c, al = capa
    if esc != 1: c, al = cv2.resize(c, None, fx=esc, fy=esc, interpolation=cv2.INTER_NEAREST if esc > 1.2 else cv2.INTER_LINEAR), cv2.resize(al, None, fx=esc, fy=esc)
    h, w = al.shape; x0, y0 = int(x - w / 2), int(y - h / 2); a0, b0 = max(0, -x0), max(0, -y0); x1, y1 = min(W, x0 + w), min(H, y0 + h)
    if x0 >= W: return   # aun fuera de la pantalla
    z = al[b0:y1 - y0, a0:x1 - x0, None] * op; r = im[max(0, y0):y1, max(0, x0):x1]; r[:] = r * (1 - z) + c[b0:y1 - y0, a0:x1 - x0] * z

BL, AM, RO = (1., 1., 1.), (1 / 3, 1., 1.), (1 / 3, 1 / 3, 1.)      # colores del chat del juego en BGR: blanco, amarillo, rojo
# grupos de 1 a 3 palabras que caben en una linea
_ttf = os.path.join(os.environ.get('HISTORIA') or os.path.dirname(os.path.abspath(__file__)), 'letra.ttf'); FU = None
if os.path.exists(_ttf): from PIL import Image, ImageDraw, ImageFont; FU = ImageFont.truetype(_ttf, 88)
AMS = (.05, .84, 1.) if FU else AM
E_ = 11; gr = []; ancho = (lambda ps: FU.getlength(' '.join(ps))) if FU else lambda ps: sum(glifo(c).shape[1] for c in ' '.join(ps)) * E_
for k, (i, f, p, fr) in enumerate(PAL):
    u = gr[-1] if gr else None
    if u and u['fr'] == fr and len(u['p']) < 3 and ancho([q[2] for q in u['p']] + [p]) < 960 and u['p'][-1][2][-1] not in '.,?!' and i - u['p'][-1][1] < .45: u['p'].append((i, f, p))
    else: gr.append({'fr': fr, 'p': [(i, f, p)]})
for k, g in enumerate(gr): g['i'] = g['p'][0][0] - .04; sig = gr[k + 1]['p'][0][0] - .04 if k + 1 < len(gr) else TOT / FPS; g['f'] = min([sig, g['p'][-1][1] + .35] + [i / FPS for _, i, _ in C if i / FPS > g['p'][-1][0] + .12])      # nunca pasa al plano siguiente, salvo si acaba de salir su ultima palabra
gr[0]['i'] = -.1                                                       # las primeras palabras ya estan en el fotograma 0
if FU:
    def linea_sub(trozos):
        """Subtitulo en Montserrat con borde negro grueso y sombra suave: (imagen BGR, alfa)."""
        m = 26; w = int(sum(FU.getlength(t) for t, _ in trozos)) + 2 * m; h = 150; B = Image.new('L', (w, h)); col = Image.new('RGB', (w, h)); x = m
        ImageDraw.Draw(B).text((m, h // 2), ''.join(t for t, _ in trozos), font=FU, fill=255, anchor='lm', stroke_width=11); f = Image.new('L', (w, h))
        for t, c in trozos: ImageDraw.Draw(f).text((x, h // 2), t, font=FU, fill=255, anchor='lm'); ImageDraw.Draw(col).rectangle((x, 0, x + FU.getlength(t), h), fill=tuple(int(v * 255) for v in c)); x += FU.getlength(t)
        f, B, col = np.float32(f)[..., None] / 255, np.float32(B) / 255, np.float32(col) / 255; so = np.roll(cv2.GaussianBlur(B, (0, 0), 7), 6, 0) * .55; return col * f, np.maximum(B, so)
else: linea_sub = lambda trozos: linea(trozos, E_)
_l = {}
def subtitulo(im, t):
    for k, g in enumerate(gr):
        if g['i'] <= t < g['f']:
            j = max([n for n, q in enumerate(g['p']) if q[0] - .04 <= t] or [0])
            if (k, j) not in _l: _l[(k, j)] = linea_sub([(q[2] + (' ' if n < len(g['p']) - 1 else ''), AMS if n == j else BL) for n, q in enumerate(g['p'])])
            u = min(1, (t - g['i']) / .10); pega(im, _l[(k, j)], W / 2, H * globals().get('ALTO', {}).get(next((n for n, a, b in C if a / FPS <= t < b / FPS), ''), .715), 1., .82 + .18 * (1 + 1.6 * (u - 1) ** 3 + .6 * (u - 1) ** 2) if u < 1 else 1.); return
# lo propio de cada historia: NUM numeros grandes, FL destellos, LOGROS avisos, HONDO planos bajo el agua, SUAVE planos con menos resplandor, ACERCA segundos de zoom del gancho, CORTES {plano: cambios de encuadre}, ALTO {plano: altura del subtitulo}, EXTRA(imagen, plano, segundo del plano, segundo) dibuja lo demas
exec(compile(open(os.path.join(os.environ.get('HISTORIA') or os.path.dirname(os.path.abspath(__file__)), 'estilo.py'), encoding='utf-8').read(), 'estilo.py', 'exec'))
# numeros grandes, como un titulo del juego
_n = {}
def numero(im, t):
    for p, n, col in NUM:
        u = t - INI[p] - .12
        if 0 <= u < DUR[p] - .12:
            if p not in _n: _n[p] = linea([(n, col)], 46)
            e = 1 + 1.3 * math.exp(-u * 16); s = math.exp(-u * 7) * 14; pega(im, _n[p], W * .5 + math.sin(u * 70) * s, H * .185 + math.cos(u * 63) * s, min(1, u / .04), e)
def _png(n): a = cv2.imdecode(np.frombuffer(zipfile.ZipFile(JAR).read('assets/minecraft/textures/%s.png' % n), np.uint8), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; return a if a.shape[2] == 4 else np.dstack([a, np.ones(a.shape[:2], np.float32)])
_a = {}
def logro(im, n, u):
    """Aviso de logro del juego: entra por la derecha, se queda y se va."""
    for p, t0, dur, tit, des, ico, col in LOGROS:
        v = u - t0
        if p != n or not 0 <= v < dur: continue
        if tit + des not in _a:
            c = _png('gui/sprites/toast/advancement').copy(); q = _png(ico); r = c[8:24, 8:24]; r[:] = r * (1 - q[..., 3:]) + q * q[..., 3:]; r[..., 3] = 1
            for y, txt, k in ((7, tit, col), (18, des, BL)):
                x = 30
                for l in txt: g = glifo(l); c[y:y + 8, x:x + g.shape[1], :3][g] = k; x += g.shape[1]
            c = np.repeat(np.repeat(c, 6, 0), 6, 1); _a[tit + des] = (c[..., :3], c[..., 3])
        s = min(1, v / .28, (dur - v) / .28); s = s * s * (3 - 2 * s); pega(im, _a[tit + des], W - 480 - 24 + (1 - s) * 1000, 250)
yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32); vin = 1 - .30 * np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H * .9) * 1.55 - .45, 0, 1) ** 1.6; vin = cv2.resize(vin, (W, H))[..., None]


def acaba(im, n, t):
    u = t - INI[n]
    if n == 'p01' and u < ACERCA: z = 1 + .12 * (u / ACERCA) ** 1.3; im = cv2.warpAffine(im, np.float32([[z, 0, W * .42 * (1 - z)], [0, z, H * .45 * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC)      # la camara se acerca durante el gancho
    k = [q for q in globals().get('CORTES', {}).get(n, ()) if q[0] <= u]      # cambia de encuadre dentro del plano: (segundo, zoom, centro x, centro y); con zoom, se acerca un poco mas mientras dura
    if k and k[-1][1] > 1: a, z, cx, cy = k[-1]; z *= 1 + .035 * (u - a); im = cv2.warpAffine(im, np.float32([[z, 0, min(0, max(W * (1 - z), W * (.5 - z * cx)))], [0, z, min(0, max(H * (1 - z), H * (.46 - z * cy)))]]), (W, H), flags=cv2.INTER_CUBIC)
    g = im.astype(np.float32) / 255; g = g ** LUZ[n] if n in globals().get('LUZ', ()) else g; p = cv2.resize(g, (W // 4, H // 4), interpolation=cv2.INTER_AREA); l = p.max(2, keepdims=True); br = p * np.clip((l - .72) / .28, 0, 1); hondo = n in HONDO
    if hondo: br = np.maximum(br, p * .16)
    b = cv2.GaussianBlur(br, (0, 0), 4) * .55 + cv2.GaussianBlur(br, (0, 0), 14) * .55 + cv2.GaussianBlur(br, (0, 0), 34) * .35; b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR); g = 1 - (1 - np.clip(g, 0, 1)) * (1 - np.clip(b * (.62 if n in SUAVE else .85), 0, 1))
    m = g.mean(2, keepdims=True); g = m + (g - m) * 1.10; g *= vin
    for q, s, f, c, v in FL:
        if q == n and u >= s: k = f * math.exp(-(u - s) / v); g = g + (np.array(c, np.float32) - g) * k if k > .01 else g
    if 'EXTRA' in globals(): EXTRA(g, n, u, t)
    subtitulo(g, t); numero(g, t); logro(g, n, u); return (np.clip(g, 0, 1) * 255 + .5).astype(np.uint8)
def fotograma(n, i, k):
    f = os.path.join(A.clips, '%s_%05d.webp' % (n, k)); return cv2.resize(cv2.imread(f), (W, H), interpolation=cv2.INTER_LANCZOS4) if os.path.exists(f) else None
def leeclip(n):
    f = os.path.join(A.clips, n + '.mp4'); q = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-'], stdout=subprocess.PIPE)
    while True:
        b = q.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
if A.en:
    os.makedirs(A.fotos, exist_ok=True)
    for t in map(float, A.en.split(',')):
        n, i, f = [c for c in C if c[1] <= int(t * FPS) < c[2]][0]; k = int(t * FPS); im = fotograma(n, i, k)
        for z in range(1, 3):
            if im is None: im = fotograma(n, i, k - z)
        if im is None:
            r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str((k - i) / FPS), '-i', os.path.join(A.clips, n + '.mp4'), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-'], capture_output=True).stdout; im = np.frombuffer(r, np.uint8).reshape(H, W, 3)
        cv2.imwrite(os.path.join(A.fotos, 't%06.2f.jpg' % t), acaba(im, n, t), [1, 92])
    raise SystemExit
sal = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-'] + (['-i', A.audio] if A.audio else []) + ['-c:v', 'libx264', '-preset', 'slow', '-crf', A.crf, '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', A.salida], stdin=subprocess.PIPE)
for n, i, f in C:
    k = i
    for im in leeclip(n) if os.path.exists(os.path.join(A.clips, n + '.mp4')) else (fotograma(n, i, i + (q - i) // A.cada * A.cada) for q in range(i, f)):
        sal.stdin.write(acaba(im, n, k / FPS).tobytes()); k += 1
    assert k == f, (n, k, f); print(n, flush=True)
sal.stdin.close(); sal.wait(); print('listo', A.salida)
