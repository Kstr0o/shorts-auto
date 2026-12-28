# Motor común de los shorts del Laboratorio (dibujo 2D, 9:16, 30 fps).
# Mundo de 540x960 con cámara; el personaje es el de los cortos de referencia.
# Una escena (escenas/<tema>.py) hace `from base import *` y define TX, frame(t) y sonidos().
import json, math, os, glob, shutil, subprocess as sp, sys, textwrap
from math import sin, cos, pi, atan2, hypot
from functools import lru_cache
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.resolve().parent / 'motor'))
import sonido
ASSETS = Path(os.environ.get('LAB_ASSETS', HERE / 'fondos'))
S = 2
K = '#161831'; W_ = '#fff5d9'; Y = '#ffcf55'; A = '#70ebee'; SKIN = '#ffa772'; HAIR = '#34223a'; SOCK = '#f3ead8'; GOLD = '#e9b949'

def _ffmpeg():
    if os.environ.get('FFMPEG'): return os.environ['FFMPEG']
    if shutil.which('ffmpeg'): return 'ffmpeg'
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
FF = _ffmpeg()
def _fontpath():
    for p in [os.environ.get('LAB_FONT', ''), 'C:/Windows/Fonts/arialbd.ttf', str(HERE / 'fuentes' / 'arialbd.ttf'),
              '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',  # Linux (Actions): misma medida que Arial Bold
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        if p and os.path.exists(p): return p
    raise FileNotFoundError('sin fuente: pon LAB_FONT')
FONT = _fontpath()
@lru_cache(None)
def font(n): return ImageFont.truetype(FONT, max(6, int(n)))
def clamp(a): return max(0., min(1., a))
def e(a): a = clamp(a); return a * a * (3 - 2 * a)
def lerp(a, b, u): return a + (b - a) * u
def mix(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))
def col(c, o): return tuple(bytes.fromhex(c[1:])) + (round(clamp(o) * 255),)

# ---------- cámara y dibujo ----------
CAM = [270., 480., 1.]
_D = [None]
def canvas(im): _D[0] = ImageDraw.Draw(im, 'RGBA'); return _D[0]
def camset(cx, cy, z):
    if z >= 1: cx = max(270 / z, min(540 - 270 / z, cx)); cy = max(480 / z, min(960 - 480 / z, cy))
    CAM[0], CAM[1], CAM[2] = cx, cy, z
def P2(x, y): cx, cy, z = CAM; return ((x - cx) * z + 270) * S, ((y - cy) * z + 480) * S
def B(a):
    out = []
    for i in range(0, len(a), 2): out += P2(a[i], a[i + 1])
    return tuple(round(v) for v in out)
def Wd(w): return max(1, round(w * S * CAM[2]))
def screen(x, y): cx, cy, z = CAM; return (x - cx) * z + 270, (y - cy) * z + 480
def oval(x, y, w, h, c, b=0, k=K): _D[0].ellipse(B((x - w, y - h, x + w, y + h)), c, k, Wd(b) if b else 0)
def dot(x, y, r, c, b=0, k=K): oval(x, y, r, r, c, b, k)
def rect(x, y, w, h, c, r=5, b=0, k=K): _D[0].rounded_rectangle(B((x, y, x + w, y + h)), Wd(r), c, k, Wd(b) if b else 0)
def line(p, c, w): _D[0].line([P2(*a) for a in p], c, Wd(w), joint='curve')
def poly(p, c, b=0):
    _D[0].polygon([P2(*a) for a in p], c)
    if b: line(list(p) + [p[0]], K, b)
def curve(a, b, c, co, w): line([mix(mix(a, b, n / 20), mix(b, c, n / 20), n / 20) for n in range(21)], co, w)
def tube(p, c, w, b=0):
    for color, width in [(K, w + 2 * b), (c, w)]:
        if width <= 0: continue
        line(p, color, width)
        for a in p: dot(*a, width / 2, color)
def smooth(points, closed=True, n=10):
    pts = []; L = len(points)
    for j in (range(L) if closed else range(L - 1)):
        if closed: a, b, c, f = [points[k % L] for k in (j - 1, j, j + 1, j + 2)]
        else: a, b, c, f = [points[max(0, min(L - 1, k))] for k in (j - 1, j, j + 1, j + 2)]
        for i in range(n):
            u = i / n
            pts.append(tuple(.5 * (2 * x + (-z + y) * u + (2 * z - 5 * x + 4 * y - h) * u * u + (-z + 3 * x - 3 * y + h) * u ** 3) for z, x, y, h in zip(a, b, c, f)))
    if not closed: pts.append(points[-1])
    return pts
def body(points, c, edge, width): pts = smooth(points); poly(pts, c); line(pts + pts[:1], edge, width)
def arrow(a, b, c, w=4):
    ang = atan2(b[1] - a[1], b[0] - a[0])
    line([a, mix(a, b, .86)], c, w)
    poly([b] + [(b[0] - 15 * cos(ang + n), b[1] - 15 * sin(ang + n)) for n in [-.5, .5]], c)
def bolt(a, b, t, c=W_, w=5, seed=0):
    rng = np.random.default_rng(int(t * 30) + seed); n = 7; pts = [a]
    for k in range(1, n):
        q = mix(a, b, k / n); ang = atan2(b[1] - a[1], b[0] - a[0]) + pi / 2; o = rng.normal() * 9
        pts.append((q[0] + cos(ang) * o, q[1] + sin(ang) * o))
    pts.append(b); line(pts, col(Y, .45), w + 8); line(pts, c, w)
def ring(wx, wy, r, t, c=Y): dot(wx, wy, (r + 3 * sin(6 * t)) / CAM[2], None, 3 / CAM[2], c)
def zzz(x, y, t, a=1.):
    for j in range(3):
        ph = (t * .7 + j / 3) % 1
        stxt(*screen(x + 22 * ph + 5 * j, y - 60 * ph - 8 * j), 'z', 22 + 7 * j, col(W_, (1 - ph) * a), 3)

# ---------- texto en pantalla ----------
def stxt(x, y, s, n, c=W_, b=3, limit=472):
    while font(n * S).getlength(s) > limit * S: n -= 1
    _D[0].text((x * S, y * S), s, font=font(n * S), fill=c, anchor='mm', stroke_width=int(b * S), stroke_fill=K)
def stag(x, y, s, c=A, n=23):
    w = font(n * S).getlength(s) / S + 36; x = max(w / 2 + 10, min(530 - w / 2, x))
    _D[0].rounded_rectangle(tuple(v * S for v in (x - w / 2, y - 22, x + w / 2, y + 22)), 19 * S, K, c, 3)
    _D[0].text((x * S, y * S), s, font=font(n * S), fill=c, anchor='mm')
def tag(wx, wy, s, c=A, n=23, dx=0, dy=0): x, y = screen(wx, wy); stag(x + dx, y + dy, s, c, n)
def title(s, yellow=False, big=False): stxt(270, 89, s, 44 if big else 39, Y if yellow else W_, 3)
def hook(s): stxt(270, 95, s, 46, Y, 4)
def lista(items, t):
    """prueba "lista que se completa": casillas vacias desde el principio; items = [(frase en que se marca, texto)]"""
    w = 500 / len(items)
    _D[0].rounded_rectangle([v * S for v in (14, 118, 526, 194)], 18 * S, col(K, .88))
    for k, (i, s) in enumerate(items):
        x = 20 + w * (k + .5); on = t >= at(i, .5)
        _D[0].rounded_rectangle([v * S for v in (x - 15, 128, x + 15, 158)], 7 * S, '#7cd992' if on else '#1d2a4a', W_, 3 * S)
        if on: _D[0].line([v * S for v in (x - 8, 143, x - 2, 150, x + 9, 136)], K, 4 * S, joint='curve')
        stxt(x, 176, s if on else '?', 22, W_ if on else '#9db0ea', 2)
def card(a, b):
    _D[0].rounded_rectangle(tuple(v * S for v in (30, 52, 510, 162)), 26 * S, K)
    stxt(270, 86, a, 28, W_, 0, 452); stxt(270, 128, b, 30, Y, 0, 452)

# ---------- fondos ----------
@lru_cache(None)
def painted(name, box):
    """recorte 9:16 de un fondo pintado (assets/fondos/<name>), escalado al lienzo"""
    return Image.open(ASSETS / name).convert('RGB').crop(box).resize((1080, 1920), Image.Resampling.LANCZOS)
@lru_cache(None)
def fondo(nombre, oscurecer=0.):
    """fondo pintado de la biblioteca (fondos/lab/<nombre>.jpg, 1080x1920, ya en 9:16). Ver fondos/lab/catalogo.json.
    'escenario': vida diaria, suelo libre en el tercio de abajo para el personaje. 'interior': oscuro, centro vacio para el mecanismo.
    oscurecer 0..1 mezcla con el azul de fondo (p. ej. .45 para que resalten piezas encima)."""
    im = Image.open(ASSETS / 'lab' / (nombre + '.jpg')).convert('RGB')
    if im.size != (1080, 1920): im = im.resize((1080, 1920), Image.Resampling.LANCZOS)
    return Image.blend(im, Image.new('RGB', im.size, K), oscurecer) if oscurecer else im
def catalogo(tipo=None):
    c = json.load(open(ASSETS / 'lab' / 'catalogo.json', encoding='utf8'))
    return [f for f in c if tipo is None or f['tipo'] == tipo]
@lru_cache(None)
def dark(seed=0):
    im = Image.new('RGB', (1080, 1920), K); d = ImageDraw.Draw(im)
    for j in range(1920):
        g = math.exp(-((j - 900) / 620) ** 2); d.line([(0, j), (1080, j)], (12 + int(10 * g), 20 + int(30 * g), 44 + int(40 * g)))
    for j in range(0, 1920, 72): d.line([(0, j), (1080, j)], '#193449', 1); d.line([(j, 0), (j, 1920)], '#193449', 1)
    return im
def background(img):
    cx, cy, z = CAM; w, h = 270 / z, 480 / z
    box = ((cx - w) * S, (cy - h) * S, (cx + w) * S, (cy + h) * S)
    if z >= 1: return img.resize((1080, 1920), Image.Resampling.BICUBIC, box=box)
    out = Image.new('RGB', (1080, 1920), K)
    big = img.resize((round(1080 * z), round(1920 * z)), Image.Resampling.BICUBIC)
    out.paste(big, (round(-box[0] * z), round(-box[1] * z))); return out

# ---------- personaje (diseño de los cortos de referencia) ----------
def person(x, y, m, t, eyes=1, look=0, down=0, scare=0, smile=0, tilt=0, phone=0, sit=0, cross=0, sleep=0, shake=0,
           lap=0, grimace=0, step=0, reachL=None, reach=0, key=0, rubfinger=0, glow=0, coat='#259b9e'):
    """devuelve {'finger','key','foot'}: puntos útiles para anclar efectos"""
    skin0 = SKIN; hc = HAIR
    def P(a, b): return (x + a * m, y + b * m)
    def H(a, b): return P(a * cos(tilt) - b * sin(tilt) + look * 7, b * cos(tilt) + a * sin(tilt))
    def O(a, b, r, s, c, w=0): oval(*H(a, b), r * m, s * m, c, w * m)
    def D(a, b, r, c, w=0): O(a, b, r, r, c, w)
    def fc(a, b, c, color, w): curve(H(*a), H(*b), H(*c), color, w * m)
    tips = {}
    if glow: dot(x, y + 110 * m, 190 * m, col(A, .10 * glow)); dot(x, y + 110 * m, 150 * m, col(A, .08 * glow))
    def legs():
        for side in (-1, 1):
            u = t * 7 + pi * (side == 1)
            k = mix((26 * side + 10 * step * cos(u + .6), 211 - 4 * step * max(0, sin(u))), (30 * side, 186), sit)
            f = mix((29 * side + 16 * step * cos(u), 255 - 5 * step * max(0, sin(u))), (33 * side, 228), sit)
            if side == 1: k = mix(k, (-8, 176), cross); f = mix(f, (-62, 232), cross)
            if side == 1 and shake: f = (f[0] + shake * 8 * sin(t * 31), f[1] - shake * abs(5 * sin(t * 31)))
            tube([P(27 * side, 157), P(*k), P(*f)], '#233862', 35 * m, 3 * m)
            fx, fy = P(*f)
            sc = tuple(round(v) for v in mix(tuple(bytes.fromhex(SOCK[1:])), (157, 176, 234), sleep if side == 1 else 0))
            oval(fx + 3 * m, fy + 8 * m, 25 * m, 14 * m, sc, 3 * m)
            line([(fx - 15 * m, fy - 1 * m), (fx + 17 * m, fy - 1 * m)], '#c9bfae' if side < 0 or sleep < .5 else '#7f90c9', 4 * m)
            if side == 1: tips['foot'] = (fx + 3 * m, fy + 8 * m)
    if sit < .5: legs()
    rect(*P(-60, 67), 120 * m, 116 * m, coat, 24 * m, 4 * m)
    poly([P(-54, 152), P(-39, 163), P(58, 149), P(53, 174), P(-50, 177)], '#1e5066')
    tube([P(-13, 50), P(-6, 88)], skin0, 33 * m, 3 * m)
    line([P(-34, 77), P(0, 104), P(31, 77)], W_, 5 * m)
    for j in range(3): dot(*P(0, 114 + 16 * j), 3 * m, Y)
    if sit >= .5: legs()
    def hand_pos(side):
        hand = P(78 * side + side * step * 10 * sin(t * 7), 163 - 9 * sin(3 * t + side))
        hand = mix(hand, P(side * 131, 55 + 13 * sin(18 * t)), scare)
        hand = mix(hand, P(36 * side, 178), lap)
        if side == -1 and reachL: hand = mix(hand, reachL, reach)
        if side == 1: hand = mix(hand, H(96, 30), phone); hand = mix(hand, P(18, 120), rubfinger)
        return hand
    for side in (-1, 1):
        sh = P(46 * side, 90); hand = hand_pos(side)
        el = mix(sh, hand, .49); el = (el[0] + m * side * 15, el[1] + m * 17)
        tube([sh, el, hand], coat, 33 * m, 3 * m)
        tube([mix(el, hand, .62), mix(el, hand, .71)], W_, 32 * m)
    for side in [-1, 1]:
        D(88 * side, 13, 23, skin0, 3); D(90 * side, 15, 12, '#c6644c')
    O(0, 0, 92, 88, skin0, 4); O(2, 30, 78, 53, skin0); O(-4, 39, 68, 41, '#ffc28c')
    for side in [-1, 1]:
        a = side * 37; h = eyes * (22 + scare * 7)
        if h > 2:
            O(a, 6, 22 + 3 * scare, h, W_, 2.8)
            px = a + look * 10; py = 6 + 2 * sin(2 * t) + down * 9
            O(px, py, 9 - 2 * scare, h * .68, K); D(px + 3, py - h * .28, min(3, h * .21), 'white')
        else: fc((a - 20, 7), (a, 18), (a + 19, 7), K, 4)
        brow = -20 - 13 * scare + 3 * sin(3 * t + side) + grimace * 6 * side
        fc((a - 17, brow + side * 5), (a, brow - 10), (a + 18, brow - side * 4), hc, 5)
        O(62 * side, 34, 13, 7, '#e98562')
        for j in range(3): D(side * (46 + j * 6), 31 + 4 * (j % 2), 1.5, '#9b4536')
    fc((-4, 15), (12, 23), (1, 25), '#b7563a', 3)
    if grimace > .3: fc((-20, 50), (0, 42 + 4 * sin(9 * t)), (20, 50), K, 4); fc((-20, 50), (0, 56), (20, 50), K, 3)
    elif scare > .3: O(0, 49, 10 + scare * 6, 7 + scare * 7, '#592039', 2); O(0, 55, 9, 4, '#ff746d')
    elif smile: fc((-23, 42), (0, 64), (23, 42), K, 4)
    else: fc((-16, 50), (0, 39 + 3 * sin(4 * t)), (17, 50), K, 3.8)
    O(0, -65, 90, 44, hc, 3)
    for j, (a, b, r) in enumerate([(-76, -37, 22), (-66, -69, 31), (-38, -86, 32), (-5, -87, 32), (25, -81, 35), (64, -66, 32), (78, -37, 20)]):
        D(a, b + scare * 5 * sin(18 * t + j), r + 4 * sin(j), hc)
    fc((-73, -71), (-61, -96), (-40, -91), '#875065', 4)
    fc((5, -101), (30, -131), (49, -105), hc, 8)
    for side in (-1, 1):
        hx, hy = hand_pos(side)
        if side == 1 and phone > .1:
            rect(hx - 14 * m, hy - 55 * m, 30 * m, 73 * m, '#1b2743', 6 * m, 2 * m); rect(hx - 8 * m, hy - 49 * m, 18 * m, 26 * m, A, 3 * m)
        if side == -1 and key > .1:
            line([(hx - 10 * m, hy), (hx - 44 * m, hy)], '#b9c2cc', 7 * m)
            for q in (-30, -38): line([(hx + q * m, hy), (hx + q * m, hy + 8 * m)], '#b9c2cc', 4 * m)
            dot(hx + 2 * m, hy - 2 * m, 13 * m, '#b9c2cc', 2 * m); dot(hx + 2 * m, hy - 2 * m, 4 * m, K)
            tips['key'] = (hx - 46 * m, hy)
        oval(hx, hy, 18 * m, 19 * m, skin0, 2.5 * m)
        if side == -1 and (reachL is not None):
            tube([(hx - 8 * m, hy - 3 * m), (hx - 26 * m, hy - 5 * m)], skin0, 9 * m, 1.8 * m)
            tips['finger'] = (hx - 31 * m, hy - 5 * m)
        else: dot(hx - 14 * m * side, hy - 4 * m, 7 * m, skin0, 1.4 * m)
    return tips

# ---------- tiempos (voz.wav, frases.json, palabras.json) ----------
root = None; LANG = None; F = []; N = 0; DUR = 0; marks = []; words = []; chunks = []
def load(folder, lang):
    global root, LANG, F, N, DUR, marks, words, chunks
    root = Path(folder); LANG = lang
    J = json.load(open(root / 'frases.json', encoding='utf8')); F = J['frases']; DUR = J['duracion']; N = len(F)
    marks = [0] + [(a['fin'] + b['ini']) / 2 for a, b in zip(F, F[1:])] + [DUR]
    words = json.load(open(root / 'palabras.json', encoding='utf8'))
    chunks = []
    for j in range(N):
        ws = [w for w in words if w[0] == j]; cur = []
        for k, w in enumerate(ws):
            cur.append(w)
            if k == len(ws) - 1 or len(cur) >= 4 or (len(cur) >= 2 and w[1][-1] in ',:;'):
                chunks.append((max(marks[j], cur[0][2] - .03), ' '.join(x[1] for x in cur))); cur = []
def phase(t):
    """(frase i, avance u 0..1, p = i+u)"""
    i = max(n for n in range(N) if t >= marks[n]); u = clamp((t - marks[i]) / max(marks[i + 1] - marks[i], 1e-6)); return i, u, i + u   # una frase quitada dura 0
def wt(j, k): return [w for w in words if w[0] == j][k][2]
def at(i, u): return lerp(marks[i], marks[i + 1], u)
def subtitles(im, t):
    canvas(im)
    j = max([k for k, (st, _) in enumerate(chunks) if st <= t] or [0])
    lines = textwrap.wrap(chunks[j][1], 22, break_long_words=False)
    for n, s in enumerate(lines): stxt(270, 838 + (n - (len(lines) - 1) / 2) * 46, s, 40, W_, 4, 470)
    return im

# ---------- sonido y montaje ----------
def soundtrack(sonidos):
    voice, s = sf.read(root / 'voz.wav')
    if voice.ndim > 1: voice = voice.mean(1)
    fx = np.zeros_like(voice); rng = np.random.default_rng(7)
    def note(start, dur, vol, f0, f1=None, decay=5, noise=0):
        a = int(start * s); n = min(len(fx) - a, int(s * dur)); tt = np.arange(n) / s
        if n <= 0 or a < 0: return
        if noise: wave = np.convolve(rng.normal(size=n), np.ones(noise) / math.sqrt(noise), 'same')
        else:
            if f1 is None: f1 = f0
            wave = np.sin(2 * pi * tt * (f0 + .5 * (f1 - f0) * tt / dur))
        env = np.minimum(1, tt * 260) * np.minimum(1, (dur - tt) * 60) * np.exp(-decay * tt / dur)
        fx[a:a + n] += wave * env * vol
    def zap(t0, vol):
        note(t0, .16, vol, 0, decay=6, noise=2)
        for k in range(5): note(t0 + .012 * k, .03, vol * .6, 2600 + 500 * k)
    sonidos(note, zap, rng)
    if np.std(fx) > 0: fx *= min(1, .25 * np.std(voice) / np.std(fx))
    y = voice + fx
    if sonido.CATALOGO and os.environ.get('LAB_MUSICA'):   # musica del dueno (28/12): "ysi306_es misterio"
        y = sonido.mezclar_short(y.astype(np.float32), s, [], *os.environ['LAB_MUSICA'].split())
        (root / 'musica.json').write_text(json.dumps(sonido.USADAS))
    y *= .87 / max(abs(y))
    sf.write(root / 'mezcla.wav', y, s)
def render(frame, sonidos, name):
    soundtrack(sonidos)
    out = root / (name + '.mp4')
    p = sp.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', '-', '-i', str(root / 'mezcla.wav'),
                  '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', str(out)], stdin=sp.PIPE)
    for j in range(math.ceil(DUR * 30)):
        p.stdin.write(subtitles(frame(j / 30), j / 30).tobytes())
        if not j % 150: print(j, flush=True)
    p.stdin.close(); assert p.wait() == 0
    final = root / (name + '-final.mp4')
    sp.run([FF, '-v', 'error', '-y', '-i', str(out), '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(final)], check=True)
    out.unlink(); return final
def preview(frame, ts=None, path=None):
    if ts is None:
        ts = [0]  # lo primero que se ve al deslizar
        for k in range(N): ts += [at(k, .3), at(k, .8)]
    cols = 7; rows = math.ceil(len(ts) / cols)
    grid = Image.new('RGB', (cols * 216, rows * 384))
    for k, t in enumerate(ts): grid.paste(subtitles(frame(t), t).resize((216, 384)), (216 * (k % cols), 384 * (k // cols)))
    grid.save(path or (root / 'prev.jpg'), quality=92); return path or (root / 'prev.jpg')
