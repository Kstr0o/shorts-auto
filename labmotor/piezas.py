# Piezas que se repiten en las escenas del LabMotor (caras, células, secciones de la piel, coche...) y el montaje por planos.
# Una escena hace `from base import *` y `from piezas import *`, y define PLANOS: un plano por frase del guion.
import base
from base import *

VERDE = '#7cd992'; ROJO = '#ff6b6b'; MORADO = '#8f5fc7'; SANGRE = '#d8434f'; HUESO = '#efe3c4'; ROSA = '#e48aa9'

# ---------- montaje ----------
def plano(fn, bg=None, osc=0., a=(270, 480, 1.), b=None, tit='', amarillo=False, giro=None, golpes=()):
    """fn(t, u) dibuja encima del fondo; la cámara va de a a b (x, y, zoom) durante la frase.
    giro = (grados al empezar, grados al acabar): cámara torcida. golpes = segundos del plano en que tiembla la cámara."""
    return dict(fn=fn, bg=bg, osc=osc, a=a, b=b or (a[0], a[1], a[2] * 1.06), tit=tit, am=amarillo, giro=giro, golpes=golpes)

_FIJO = []
def fijo(fn):
    """dibuja fn() lo último, encima de todo: los contadores no se tuercen ni tiemblan con la cámara"""
    _FIJO.append(fn)

def pelicula(planos, gancho):
    assert len(planos) == base.N, f'{len(planos)} planos para {base.N} frases'
    def frame(t):
        i, u, _ = phase(t); q = planos[i]
        T = t - base.marks[i]; tm = sum(math.exp(-(T - g) * 7) for g in q['golpes'] if T >= g)
        x, y, z = mix(q['a'], q['b'], e(u)); z *= 1 + .05 * min(1, tm)
        camset(x + 16 * tm * sin(T * 71), y + 20 * tm * cos(T * 83), z)
        im = background(fondo(q['bg'], q['osc']) if q['bg'] else dark()); canvas(im)
        q['fn'](t, u)
        if q['giro']:
            g = lerp(*q['giro'], e(u)); k = cos(math.radians(abs(g))) + 1.78 * sin(math.radians(abs(g))); w, h = 540 / k, 960 / k   # se agranda lo justo para que no asome el borde
            im = im.rotate(g, Image.Resampling.BICUBIC).resize((1080, 1920), Image.Resampling.BICUBIC, box=(540 - w, 960 - h, 540 + w, 960 + h)); canvas(im)
        while _FIJO: _FIJO.pop(0)()
        if i == 0: hook(gancho)
        elif q['tit']: stxt(270, 89, q['tit'], 38, Y if q['am'] else W_, 3)
        return im
    return frame

# ---------- gente ----------
def gente(x, y, m, t, pelo='#34223a', piel='#ffa772', **kw):
    """person() con otro pelo y otra piel; parpadea solo si no se dice nada de los ojos"""
    kw.setdefault('eyes', 1 if t < 1 else e(abs((t + .24 + x * .01) % 2.7 - 1.35) / .105))
    h, s = base.HAIR, base.SKIN; base.HAIR, base.SKIN = pelo, piel
    try: return person(x, y, m, t, **kw)
    finally: base.HAIR, base.SKIN = h, s

MAMA = dict(pelo='#7a3b22', coat='#b8557a'); PAPA = dict(pelo='#4a4a52', coat='#5b6b8c'); ABUELA = dict(pelo='#d9d9e2', coat='#8a62a8')
HERMANO = dict(pelo='#c9852f', coat='#d7703f'); AMIGO = dict(pelo='#20242e', piel='#c98556', coat='#c9a227')

def bocadillo(x, y, s, n=26, pico=(0, 1), c='#ffffff'):
    """globo de diálogo en coordenadas de mundo; pico = hacia dónde está quien habla"""
    X, Yy = screen(x, y); w = font(n * S).getlength(s) / S + 40; h = n + 34; X = clamp((X - w / 2 - 8) / max(1, 524 - w)) * max(1, 524 - w) + w / 2 + 8
    D = base._D[0]
    px, py = X + pico[0] * 30, Yy + pico[1] * (h / 2 + 26)
    D.polygon([v * S for v in (X - 14 + pico[0] * 10, Yy, X + 14 + pico[0] * 10, Yy, px, py)], fill=c, outline=K, width=3 * S)
    D.rounded_rectangle([v * S for v in (X - w / 2, Yy - h / 2, X + w / 2, Yy + h / 2)], 20 * S, c, K, 3 * S)
    D.polygon([v * S for v in (X - 11 + pico[0] * 10, Yy + pico[1] * 6, X + 11 + pico[0] * 10, Yy + pico[1] * 6, px - pico[0] * 4, py - pico[1] * 9)], fill=c)
    D.text((X * S, Yy * S), s, font=font(n * S), fill=K, anchor='mm')

def golpe(x, y, r, t, c=Y, n=9):
    """estallido de cómic"""
    p = []
    for k in range(2 * n):
        a = pi * k / n + .1 * sin(t * 9); q = r * (1 if k % 2 == 0 else .55); p.append((x + q * cos(a), y + q * sin(a)))
    poly(p, c, 4)

def gota(x, y, r, c='#8fd3ff', b=2):
    poly([(x, y - 2 * r), (x + r * .86, y - r * .3), (x - r * .86, y - r * .3)], c); dot(x, y, r, c)
    if b: dot(x - r * .3, y, r * .25, col(W_, .8))

def celula(x, y, r, t, c=A, cara='normal', seed=0, ojos=1):
    """célula con cara: normal, enfado, susto, dormida, esfuerzo"""
    pts = [(x + r * (1 + .07 * sin(3 * k + t * 3 + seed)) * cos(2 * pi * k / 9), y + r * (1 + .07 * cos(2 * k + t * 3 + seed)) * sin(2 * pi * k / 9)) for k in range(9)]
    body(pts, c, K, max(2, r * .07)); oval(x - r * .35, y - r * .45, r * .2, r * .12, col(W_, .5))
    if not ojos: return
    for s in (-1, 1):
        ex, ey = x + s * r * .32, y - r * .05
        if cara == 'dormida': line([(ex - r * .16, ey), (ex + r * .16, ey)], K, max(2, r * .07)); continue
        if cara == 'esfuerzo': line([(ex - s * r * .14, ey - r * .1), (ex + s * r * .1, ey), (ex - s * r * .14, ey + r * .1)], K, max(2, r * .07)); continue
        dot(ex, ey, r * (.24 if cara == 'susto' else .19), W_, r * .04); dot(ex + r * .04 * sin(t * 2), ey + r * .02, r * .09, K)
        if cara == 'enfado': line([(ex + s * r * .22, ey - r * .34), (ex - s * r * .16, ey - r * .16)], K, max(2, r * .08))
    if cara == 'susto': oval(x, y + r * .42, r * .13, r * .17, K)
    elif cara in ('enfado', 'esfuerzo'): curve((x - r * .22, y + r * .5), (x, y + r * .3), (x + r * .22, y + r * .5), K, max(2, r * .07))
    else: curve((x - r * .2, y + r * .36), (x, y + r * .52), (x + r * .2, y + r * .36), K, max(2, r * .07))

# ---------- partes del cuerpo ----------
def dedo(x, y, w, h, c=SKIN, una=True):
    """dedo vertical con la punta arriba: (x, y) = punta, w ancho, h largo"""
    tube([(x, y + w / 2), (x, y + h)], c, w, 5)
    line([(x + w * .3, y + w * .5), (x + w * .3, y + h)], col('#c96f45', .5), w * .1)
    for q in (.42, .47): curve((x - w * .34, y + h * q), (x, y + h * q + 8), (x + w * .34, y + h * q), '#b7663f', 4)
    if una: oval(x, y + w * .55, w * .3, w * .38, '#ffd9c4', 4)

def mano(x, y, s, c=SKIN, ab=1., sep=1.):
    """palma abierta con los dedos arriba"""
    tube([(x, y + 60 * s), (x, y + 260 * s)], c, 74 * s, 4)
    for a, l in [(-.42, 118), (-.14, 142), (.13, 136), (.40, 108)]:
        tube([(x + 60 * s * sin(a * 1.5), y - 20 * s), (x + l * s * sin(a * sep) * ab + 60 * s * sin(a * 1.5) * (1 - ab), y - l * s * cos(a * sep) * ab)], c, 31 * s, 4)
    tube([(x - 34 * s, y + 30 * s), (x - 108 * s, y - 28 * s)], c, 33 * s, 4)
    rect(x - 58 * s, y - 44 * s, 116 * s, 122 * s, c, 34 * s, 0); line([(x - 40 * s, y + 20 * s), (x + 30 * s, y + 36 * s)], '#c9794e', 4 * s)

def diente(x, y, s, raiz=1., c='#fff6e4', cara=None, t=0):
    """diente de leche: corona arriba (y = borde de la encía) y raíz hacia abajo, raiz 0..1"""
    if raiz > .03:
        for k in (-1, 1):
            L = 210 * s * raiz
            poly([(x + k * 62 * s, y - 6 * s), (x + k * 6 * s, y - 6 * s), (x + k * (26 + 26 * (1 - raiz)) * s, y + L), (x + k * (52 - 6 * (1 - raiz)) * s, y + L)], '#f0dfb4', 4 * s)
    body([(x - 66 * s, y - 4 * s), (x - 76 * s, y - 70 * s), (x - 44 * s, y - 112 * s), (x, y - 92 * s), (x + 44 * s, y - 112 * s), (x + 76 * s, y - 70 * s), (x + 66 * s, y - 4 * s), (x, y + 6 * s)], c, K, 5 * s)
    line([(x - 48 * s, y - 40 * s), (x - 50 * s, y - 74 * s)], '#ffffff', 10 * s)
    if cara:
        for k in (-1, 1): dot(x + k * 24 * s, y - 56 * s, 8 * s, K)
        if cara == 'triste': curve((x - 14 * s, y - 22 * s), (x, y - 36 * s), (x + 14 * s, y - 22 * s), K, 4 * s)
        else: curve((x - 14 * s, y - 34 * s), (x, y - 20 * s), (x + 14 * s, y - 34 * s), K, 4 * s)

def perfil(x, y, s, t=0, boca=.4, c=SKIN, tapa=0., pal=0.):
    """cabeza de perfil mirando a la izquierda, cortada: nariz, boca, y el cruce con la tráquea (delante) y el esófago (detrás).
    tapa 0 abierta, 1 cierra la tráquea; pal 0..1 cierra el paso a la nariz. Devuelve puntos útiles."""
    P = lambda a, b: (x + a * s, y + b * s)
    body([P(-150, -60), P(-120, -170), P(0, -225), P(130, -180), P(175, -60), P(150, 60), P(140, 330), P(-40, 330), P(-50, 175), P(-125, 165), P(-150, 105), P(-168, 60), P(-160, 20), P(-205, -5)], c, K, 6 * s)
    oval(*P(20, -120), 120 * s, 84 * s, ROSA, 4 * s)
    for k in range(4): curve(P(-60 + 40 * k, -165), P(-40 + 40 * k, -120), P(-65 + 42 * k, -80), '#b85f80', 4 * s)
    N_ = '#4a1f34'
    tube([P(-176, 12), P(-90, -4), P(20, 0), P(62, 50)], N_, 34 * s, 3 * s)                  # nariz
    tube([P(-150, 82 + 6 * boca), P(-60, 78), P(20, 74), P(64, 100)], N_, (26 + 40 * boca) * s, 3 * s)   # boca
    tube([P(62, 50), P(66, 130)], N_, 44 * s, 0)
    tube([P(66, 130), P(92, 200), P(96, 330)], '#6b2c3c', 34 * s, 3 * s)                     # esófago
    tube([P(56, 150), P(22, 210), P(20, 330)], '#27466b', 38 * s, 3 * s)                      # tráquea
    for k in range(4): line([P(3, 232 + 24 * k), P(38, 232 + 24 * k)], '#5d87b8', 5 * s)
    curve(P(-120, 104 + 16 * boca), P(-50, 78 + 14 * boca), P(26, 112), '#ff7d86', 26 * s)      # lengua
    rect(*P(-150, 52), 14 * s, 18 * s, W_, 4, 2 * s); rect(*P(-150, 96 + 18 * boca), 14 * s, 18 * s, W_, 4, 2 * s)
    a = lerp(-1.15, .28, tapa); q = P(8, 168)
    tube([q, (q[0] + 58 * s * cos(a), q[1] + 58 * s * sin(a))], '#ffcf55', 13 * s, 3 * s)       # la tapa
    if pal > .02: tube([P(20, 40), mix(P(52, 72), P(84, 22), pal)], '#ff9fae', 13 * s, 3 * s)    # paladar que cierra la nariz
    return dict(nariz=P(-190, 14), boca=P(-160, 84), cruce=P(62, 120), via=P(22, 220), eso=P(94, 220), cuerdas=P(22, 250), tapa=q)

def intestino(x, y, s):
    """colon en marco y delgado enrollado; devuelve el camino del colon de abajo (salida) a arriba"""
    co = [(x + 40 * s, y + 250 * s), (x + 50 * s, y + 200 * s), (x + 130 * s, y + 170 * s), (x + 150 * s, y + 40 * s), (x + 140 * s, y - 110 * s), (x, y - 90 * s), (x - 140 * s, y - 110 * s), (x - 150 * s, y + 60 * s), (x - 120 * s, y + 160 * s)]
    pts = smooth(co, closed=False)
    d = []
    for k in range(4): d += [(x - 90 * s, y + (-40 + 50 * k) * s), (x + 90 * s, y + (-25 + 50 * k) * s)] if k % 2 == 0 else [(x + 90 * s, y + (-40 + 50 * k) * s), (x - 90 * s, y + (-25 + 50 * k) * s)]
    tube(smooth(d, closed=False), '#f0a08c', 34 * s, 4 * s)
    tube(pts, '#d9737a', 58 * s, 5 * s)
    for k in range(8, len(pts), 7): dot(*pts[k], 5 * s, '#b04e5b')
    return pts

def camino(pts, u):
    """punto a u (0..1) de una lista de puntos"""
    f = clamp(u) * (len(pts) - 1); k = min(int(f), len(pts) - 2); return mix(pts[k], pts[k + 1], f - k)

def nube(x, y, r, t, c='#b7d65a', o=.85, cara=False):
    """el gas"""
    for k in range(7): dot(x + r * .62 * cos(k * .9 + t * .8), y + r * .45 * sin(k * .9 + t * .8), r * (.52 + .06 * sin(t * 3 + k)), col(c, o * .75))
    dot(x, y, r * .7, col(c, o))
    if cara:
        for k in (-1, 1): dot(x + k * r * .25, y - r * .1, r * .1, K)
        curve((x - r * .25, y + r * .18), (x, y + r * .42), (x + r * .25, y + r * .18), K, r * .09)

def piel(y, t=0, roto=0.):
    """corte de la piel que llena la pantalla de y hacia abajo: capa de fuera, capa viva y venas"""
    rect(-60, y, 700, 1000, '#c9604f', 0); rect(-60, y, 700, 210, '#ef9a7d', 0)
    pts = [(-60 + 35 * k, y + 8 * sin(k * 1.7)) for k in range(21)]
    poly(pts + [(700, y + 62), (-60, y + 62)], '#ffc79c'); line(pts, K, 6)
    line([(-60 + 35 * k, y + 62 + 7 * sin(k * 1.3)) for k in range(21)], '#d9805e', 5)
    for j in range(2): line(smooth([(-60 + 90 * k, y + 300 + 90 * j + 22 * sin(k * 1.4 + j)) for k in range(9)], closed=False), '#a02f3d' if j == 0 else '#4d5fa8', 26)

def estomago(x, y, s, lleno=.4, flojo=0., t=0):
    P = lambda a, b: (x + a * s, y + b * s * (1 + .12 * flojo * sin(t * 2)))
    tube([P(-10, -200), P(0, -110)], '#d9737a', 44 * s, 5 * s)
    body([P(-20, -120), P(70, -130), P(120, -40), P(90, 90), P(-10, 130), P(-120, 100), P(-160, 60), P(-120, 40), P(-40, 30), P(-30, -40)], '#e88a86', K, 6 * s)
    if lleno: body([P(98 , 60 - 120 * lleno), P(80, 84), P(-10, 116), P(-104, 86), P(-96, 60), P(-28, 50 - 60 * lleno)], '#b7d65a', '#8aa63a', 3 * s)

# ---------- cosas ----------
def coche(x, y, s, t, c='#d7553f', rueda=1., ventana=True):
    """coche de lado mirando a la derecha; (x, y) = suelo en el centro"""
    P = lambda a, b: (x + a * s, y + b * s)
    body([P(-150, -30), P(-150, -78), P(-96, -92), P(-52, -146), P(48, -146), P(92, -92), P(152, -78), P(156, -30)], c, K, 6 * s)
    if ventana: poly([P(-78, -94), P(-42, -134), P(-4, -134), P(-4, -94)], '#bfe6f2', 4 * s); poly([P(8, -94), P(8, -134), P(40, -134), P(72, -94)], '#bfe6f2', 4 * s)
    dot(*P(146, -62), 9 * s, Y, 3 * s)
    for k in (-88, 90):
        dot(*P(k, -22), 32 * s, '#2a2c3d', 4 * s); dot(*P(k, -22), 14 * s, '#c7ccd6', 3 * s)
        a = t * 9 * rueda; line([P(k - 13 * cos(a), -22 - 13 * sin(a)), P(k + 13 * cos(a), -22 + 13 * sin(a))], K, 4 * s)

def movil(x, y, s, t, rec=True):
    rect(x - 44 * s, y - 84 * s, 88 * s, 168 * s, '#1b2743', 14 * s, 4 * s); rect(x - 36 * s, y - 72 * s, 72 * s, 140 * s, '#2b3f6b', 6 * s)
    dot(x, y - 34 * s, 16 * s, '#0d1220', 3 * s, '#8fd3ff')
    if rec and sin(t * 6) > -.4: dot(x + 22 * s, y + 46 * s, 8 * s, ROJO)

def reloj(x, y, r, h):
    dot(x, y, r, W_, r * .1)
    for k in range(12): line([(x + r * .78 * sin(k * pi / 6), y - r * .78 * cos(k * pi / 6)), (x + r * .9 * sin(k * pi / 6), y - r * .9 * cos(k * pi / 6))], K, r * .06)
    for a, l, w in [(h * 2 * pi / 12, .5, .11), (h * 2 * pi, .74, .07)]: line([(x, y), (x + l * r * sin(a), y - l * r * cos(a))], K, r * w)

def sirena(x, y, s, t, on=1):
    if on:
        for k in range(3): dot(x, y, (60 + 40 * k + 30 * ((t * 2) % 1)) * s, None, 4 * s, col(ROJO, .7 - .2 * k))
    rect(x - 34 * s, y + 14 * s, 68 * s, 20 * s, '#39406b', 5 * s, 4 * s); poly([(x - 26 * s, y + 14 * s), (x - 20 * s, y - 26 * s), (x + 20 * s, y - 26 * s), (x + 26 * s, y + 14 * s)], ROJO if on else '#7b4a5a', 4 * s)

def puerta(x, y, w, h, ab=0., c='#a86b3c'):
    """(x, y) = esquina de arriba a la izquierda; ab 0 cerrada .. 1 abierta hacia la izquierda"""
    rect(x - 12, y - 12, w + 24, h + 14, '#6d4526', 4, 4); rect(x, y, w, h, '#1d1a2e', 0)
    q = w * (1 - .82 * ab); d = 26 * ab
    poly([(x, y), (x + q, y - d), (x + q, y + h + d), (x, y + h)], c, 5)
    for a, b in ((.1, .44), (.54, .9)): poly([(x + q * .18, y + h * a), (x + q * .82, y + h * a - d * .4), (x + q * .82, y + h * b + d * .4), (x + q * .18, y + h * b)], '#8f5830', 3)
    dot(x + q * .86, y + h * .5, 9, GOLD, 3)

def anillo(x, y, w, t=0):
    oval(x, y, w * .62, w * .2, None, 15, '#8a6a17'); oval(x, y, w * .62, w * .2, None, 9, '#ffd75a')
    poly([(x - 16, y + w * .16), (x + 16, y + w * .16), (x + 22, y + w * .16 + 14), (x, y + w * .16 + 36), (x - 22, y + w * .16 + 14)], '#ff5c7a', 3)

def mosquito(x, y, s, t, lleno=0., pica=0.):
    P = lambda a, b: (x + a * s, y + b * s); f = sin(t * 60) * (1 - pica)
    for k in (-1, 1): oval(*P(16 + 22 * k, -52 - 8 * f * k), 26 * s, 44 * s, col('#dff3ff', .6), 2 * s)
    for k in range(3): line([P(-6 + 20 * k, 6), P(-26 + 30 * k, 44), P(-34 + 34 * k, 84)], K, 4 * s)
    oval(*P(56, 14), (46 + 18 * lleno) * s, (18 + 26 * lleno) * s, tuple(round(v) for v in mix((112, 98, 110), (214, 50, 62), lleno)), 4 * s)
    oval(*P(0, 0), 26 * s, 24 * s, '#5d5365', 4 * s); dot(*P(-32, 6), 18 * s, '#5d5365', 4 * s)
    dot(*P(-38, 0), 8 * s, W_, 2 * s); dot(*P(-39, 1), 3.5 * s, K); line([P(-42, 18), P(-52, 84)], K, 5 * s)

def arrow(a, b, c, w=4):
    """como la de base pero con la punta en proporción al grosor"""
    ang = atan2(b[1] - a[1], b[0] - a[0]); q = 10 + 3 * w
    line([a, (b[0] - q * .7 * cos(ang), b[1] - q * .7 * sin(ang))], c, w)
    poly([b] + [(b[0] - q * cos(ang + n), b[1] - q * sin(ang + n)) for n in (-.5, .5)], c)

def moneda(x, y, r, c='#c9ced8', s='$', a=0., hueco=0):
    dot(x, y, r, c, max(3, r * .09)); dot(x, y, r * .76, None, max(2, r * .05), col(K, .45))
    if hueco: dot(x, y, r * .34, '#1d1a2e', max(2, r * .07))
    elif s: stxt(*screen(x, y), s, r * 1.0 * base.CAM[2], '#5b6378', 0)
    for k in range(4): b = a + k * pi / 2; line([(x + r * .86 * cos(b), y + r * .86 * sin(b)), (x + r * .96 * cos(b), y + r * .96 * sin(b))], K, max(2, r * .05))

def iman(x, y, s, a=0.):
    """imán de herradura con las puntas hacia el ángulo a"""
    R = lambda p, q: (x + s * (p * cos(a) - q * sin(a)), y + s * (p * sin(a) + q * cos(a)))
    P = [R(60, -36), R(0, -36)] + [R(-36 * sin(k * pi / 8), -36 * cos(k * pi / 8)) for k in range(1, 8)] + [R(0, 36), R(60, 36)]
    line(P, K, 38 * s); line(P, '#e0392f', 28 * s)
    for q in (-36, 36): line([R(42, q), R(64, q)], K, 38 * s); line([R(44, q), R(61, q)], W_, 28 * s)

def muelle(a, b, w, n=8, c='#c7ccd6', g=7):
    """muelle de a a b"""
    ang = atan2(b[1] - a[1], b[0] - a[0]) + pi / 2
    P = [a] + [(lerp(a[0], b[0], (k + .5) / n) + w * (1 if k % 2 else -1) * cos(ang), lerp(a[1], b[1], (k + .5) / n) + w * (1 if k % 2 else -1) * sin(ang)) for k in range(n)] + [b]
    line(P, K, g + 6); line(P, c, g)

def carrito(x, y, s, t, lleno=1, rueda=1., zapato=0):
    """carro del súper de lado, hacia la derecha; (x, y) = suelo bajo el centro"""
    P = lambda a, b: (x + a * s, y + b * s)
    if lleno: rect(*P(-60, -190), 44 * s, 70 * s, '#e9b949', 5 * s, 4 * s); rect(*P(-8, -176), 50 * s, 60 * s, '#7cd992', 5 * s, 4 * s); dot(*P(66, -148), 24 * s, '#e0392f', 4 * s)
    poly([P(-92, -150), P(108, -134), P(84, -58), P(-68, -58)], col('#c7ccd6', .55), 6 * s)
    for k in range(5): line([P(-56 + 36 * k, -147 + 3 * k), P(-46 + 30 * k, -60)], '#6b7488', 4 * s)
    line([P(-80, -104), P(96, -96)], '#6b7488', 4 * s)
    line([P(-92, -150), P(-128, -168)], '#e0392f', 14 * s); line([P(-68, -58), P(-72, -28), P(88, -28)], '#6b7488', 9 * s)
    for k, q in ((-60, 0), (80, zapato)):
        if q: body([P(k - 30, -30), P(k + 24, -34), P(k + 34, -6), P(k + 30, 2), P(k - 34, 2)], '#ffcf55', K, 5 * s)
        dot(*P(k, -14), 15 * s, '#2a2c3d', 4 * s); a = t * 9 * rueda * (1 - q); line([P(k - 9 * cos(a), -14 - 9 * sin(a)), P(k + 9 * cos(a), -14 + 9 * sin(a))], '#c7ccd6', 4 * s)

def humo(x, y, r, t, n=5, c='#9aa0ad', alto=220):
    for k in range(n): ph = (t * .35 + k / n) % 1; dot(x + r * .5 * sin(t + k * 2) * ph, y - alto * ph, r * (.4 + .8 * ph), col(c, .75 * (1 - ph)))

def fuego(x, y, s, t):
    for c, r in (('#ff5a2f', 1), ('#ffb02e', .66), ('#fff1a8', .34)):
        body([(x - 44 * s * r, y), (x - 50 * s * r, y - 40 * s * r), (x - 18 * s * r, y - 70 * s * r + 8 * s * sin(t * 13)), (x + 4 * s * r + 9 * s * sin(t * 9), y - 130 * s * r), (x + 26 * s * r, y - 66 * s * r), (x + 50 * s * r, y - 44 * s * r + 8 * s * cos(t * 11)), (x + 42 * s * r, y)], c, K if r == 1 else c, 4 * s)

def cartel(x, y, w, h, s, n=30, c=W_, tc=K):
    rect(x - w / 2, y - h / 2, w, h, c, 8, 5); stxt(*screen(x, y), s, n * base.CAM[2], tc, 0, w * base.CAM[2] - 12)

def cruz(x, y, r, c=ROJO, w=16):
    line([(x - r, y - r), (x + r, y + r)], c, w); line([(x + r, y - r), (x - r, y + r)], c, w)
