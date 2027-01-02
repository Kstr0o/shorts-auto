# Escena: te encoges a la mitad cada diez segundos. El gato del fotograma 0 es donde acabas. Mesa (0-4), hormiga y gota (5-7), dentro del gato (8-13)
from base import *
from piezas import *
TX = {'es': dict(hook='', cm=['1,60 m', '80 cm', '40 cm', '20 cm'], h1='80 cm', h2='20 cm', h3='10 cm', h4='5 cm', h5='3 mm', h6='2 mm', h7='1 mm', h8='0,006 mm', h9='0,0001 mm', h10='0,000001 mm', sube=['0,000001 mm', '1 mm', '5 cm', '40 cm', '1,60 m'], hola='HOLA', miau='¿miau?', aire='AIRE', no='¡NO!')}[LANG]
G1, G2, GR = '#f0913c', '#c9662a', '#ffe2b8'

def altura(s, n=46): fijo(lambda: _altura(s, n))
def _altura(s, n): x, y = 270, 150; w = font(n * S).getlength(s) / S / 2 + 24; base._D[0].rounded_rectangle([v * S for v in (x - w, y - n * .72, x + w, y + n * .72)], 24 * S, K, Y, 4 * S); stxt(x, y, s, n, Y, 0)
def oreja(x, y, s, k): poly([(x + k * 178 * s, y - 60 * s), (x + k * 168 * s, y - 262 * s), (x + k * 48 * s, y - 176 * s)], G1, 7 * s); poly([(x + k * 158 * s, y - 100 * s), (x + k * 154 * s, y - 214 * s), (x + k * 82 * s, y - 160 * s)], ROSA)
def gato(x, y, s, t, boca=0., pup=.5, mira=(0., 0.), tapa=1.):
    """cabeza de gato de frente; pup 0 raya .. 1 pupila enorme; boca 0..1; tapa = parpados abiertos"""
    for k in (-1, 1): oreja(x, y, s, k)
    oval(x, y, 200 * s, 172 * s, G1, 7 * s)
    for k in (-1, 0, 1): poly([(x + k * 52 * s - 15 * s, y - 166 * s + 9 * s * abs(k)), (x + k * 52 * s + 15 * s, y - 166 * s + 9 * s * abs(k)), (x + k * 36 * s, y - 92 * s)], G2)
    for k in (-1, 1):
        for j in range(2): poly([(x + k * 197 * s, y + (-6 + 46 * j) * s), (x + k * 190 * s, y + (18 + 46 * j) * s), (x + k * 140 * s, y + (8 + 40 * j) * s)], G2)
    oval(x, y + 82 * s, 98 * s, 66 * s, GR)
    if boca > .05:
        oval(x, y + (104 + 20 * boca) * s, (40 + 26 * boca) * s, 62 * boca * s + 6, '#5a1f33', 6 * s); oval(x, y + (128 + 34 * boca) * s, 36 * s, 26 * boca * s + 3, '#ff7d86')
        for k in (-1, 1): poly([(x + k * 44 * s, y + 80 * s), (x + k * 16 * s, y + 78 * s), (x + k * 30 * s, y + (92 + 44 * boca) * s)], W_, 3 * s)
    for k in (-1, 1):
        ex, ey = x + k * 82 * s, y - 22 * s
        oval(ex, ey, 56 * s, 54 * s * tapa, '#d9f25a', 7 * s)
        if tapa > .3: oval(ex + mira[0] * 16 * s, ey + mira[1] * 16 * s, (9 + 36 * pup) * s, 45 * s * tapa, K); dot(ex + mira[0] * 16 * s - 14 * s, ey - 20 * s, 9 * s, 'white')
        for j in range(3): line([(x + k * 74 * s, y + (62 + 14 * j) * s), (x + k * (236 + 8 * j) * s, y + (40 + 32 * j + 5 * sin(t * 9 + j)) * s)], W_, 4 * s)
        curve((x, y + 66 * s), (x + k * 22 * s, y + 88 * s), (x + k * 48 * s, y + 74 * s), K, 6 * s)
    body([(x - 24 * s, y + 38 * s), (x + 24 * s, y + 38 * s), (x, y + 66 * s)], '#e06a86', K, 4 * s)
def pata(x, y, s, a=0., garras=1.):
    """pata vista de frente que baja desde arriba; (x, y) = planta"""
    tube([(x + 330 * s * sin(a), y - 1150 * s), (x, y - 50 * s)], G1, 150 * s, 7 * s); [line([(x - 60 * s + (60 + 45 * k) * s * sin(a), y - (190 + 90 * k) * s), (x + 60 * s + (60 + 45 * k) * s * sin(a), y - (180 + 90 * k) * s)], G2, 20 * s) for k in range(3)]
    oval(x, y - 30 * s, 112 * s, 74 * s, GR, 7 * s)
    for k in (-1.5, -.5, .5, 1.5):
        poly([(x + k * 50 * s - 11 * s, y + 18 * s), (x + k * 50 * s + 11 * s, y + 18 * s), (x + k * 54 * s, y + (22 + 44 * garras) * s)], W_, 4 * s); oval(x + k * 50 * s, y + 6 * s, 27 * s, 32 * s, GR, 5 * s)
def polvo(x, y, q, r=150):
    if 0 < q < 1: [dot(x + r * (.4 + q) * cos(a) * 1.3, y - r * .35 * q * abs(sin(a * 2 + 1)), 34 * (1 - q) + 5, col(W_, .85 * (1 - q))) for a in [k * pi / 5 for k in range(11)]]; [line([(x + r * (.5 + .6 * q) * cos(a), y - r * (.3 + .4 * q) * sin(a)), (x + r * (.8 + q) * cos(a), y - r * (.5 + .7 * q) * sin(a))], Y, 8 * (1 - q) + 1) for a in (.35, .8, 1.57, 2.3, 2.8)]
def tu(x, y, m, t, **k): return gente(x, y, m, t, **k)

T1, T2 = .16, 1.15     # los dos zarpazos
def f0(t, u):
    pasos = clamp(t / (at(1, 0) - .1)); c = lerp(160, 80, pasos)
    q1 = e(t / T1 + .35); q2 = e((t - T2 + .22) / .22); ido = e((t - .55) / .3)
    gato(265 + 8 * sin(t * 5), 330 + 26 * (q1 - ido + q2 * (t > T2 - .3)), 1.22, t, .75 + .25 * sin(t * 9), .95, (.1 + .5 * sin(t * 2), .9))
    x = 300 - 52 * min(t, 1.5) - 26 * sin(t * 3); y = 720 - 46 * abs(sin(t * 11)); m = lerp(.62, .36, pasos)
    pata(420 + 60 * ido, lerp(420, 800, q1) - 500 * ido, .82, -.3)
    tu(x - 90, y, m, t, scare=1, step=1.6, tilt=-.16 + .1 * sin(t * 12), look=.7)
    polvo(420, 820, (t - T1) / .5)
    if t > T2 - .24: pata(lerp(330, 250, q2), lerp(330, 812, q2) - 520 * e((t - 1.75) / .3), .82, .3); polvo(250, 830, (t - T2) / .5)
    altura(('%.2f m' % (c / 100)).replace('.', ',') if c >= 100 else '%d cm' % c, 54)
def f1(t, u):
    q = e(u / .35); gato(270, 520, 1.62, t, .9 * e((u - .35) / .2) * (.6 + .4 * sin(t * 9)), lerp(.02, 1, q), (0, .25), 1.02); [gota(270 + k * 62, 700 + 90 * ((t * 1.3 + k * .4) % 1), 11, '#bfe9ff') for k in (-1, 1)] if u > .5 else None
    for k in (-1, 1): tu(270 + k * 132 + 5, 486, .19, t, scare=1, step=1) if q > .5 else None
    altura(TX['h1'])
def mesa(y=690): rect(-60, y, 700, 70, '#b9783f', 0, 7); rect(-60, y + 70, 700, 400, '#7a4a2a', 0); line([(-60, y + 22), (640, y + 22)], '#d79a5c', 7)
def f2(t, u):
    mesa(); x = lerp(330, 480, u); g = lerp(60, 250, e(u))
    gato(g, 430 + 14 * sin(t * 8), 1.02, t, .55 + .4 * sin(t * 7), .9, (.9, .5)); [oval(g - 90 + 190 * ((k + t * 2.4) % 2) / 2 * 1.6, 700 - 40 * abs(sin(t * 7 + k * 1.5)), 62, 44, GR, 6) for k in range(2)]
    rect(440 - 60 * u, 560, 60, 130, W_, 8, 5); oval(470 - 60 * u, 562, 30, 9, '#6b3b1f', 4); tu(x, 632, .23, t, scare=1, step=1.6, tilt=.2); altura(TX['h2'])
def f3(t, u):
    [line([(60 + 105 * k, (k * 190 - t * 1500) % 1150 - 120), (60 + 105 * k, (k * 190 - t * 1500) % 1150)], col(W_, .8), 12) for k in range(5)] if u < .72 else None
    q = clamp(u / .72); r = 0 if u > .72 else 1
    if r: tu(270 + 40 * sin(t * 5), lerp(250, 600, q), .8, t, scare=1, tilt=.5 * sin(t * 6))
    else: b = abs(sin((u - .72) / .28 * pi * 1.5)) * 60 * (1 - (u - .72) / .28); tu(270, 560 - b, .8, t, smile=1); polvo(270, 780, (u - .72) / .25, 80)
    altura(TX['h3'])
def f4(t, u):
    x = 270 + 120 * sin(t * 2.2); y = lerp(300, 620, u); tu(x, y, .42, t, smile=1, tilt=.35 * cos(t * 2.2), scare=.35)
    for k in range(5): arrow((x - 100 + 50 * k, y + 250), (x - 100 + 50 * k, y + 170 - 14 * sin(t * 9 + k)), A, 9)
    px = 270 - 150 * sin(t * 2.2 + .6); py = y - 20; curve((px - 60, py + 30), (px, py - 20), (px + 66, py - 10), W_, 16); [line([(px - 40 + 22 * k, py + 16 - 9 * k), (px - 52 + 22 * k, py - 12 - 9 * k)], '#d8d2c2', 5) for k in range(5)]
    altura(TX['h4'])
def hormiga(x, y, s, t, c='#5b2a22', ab=.5):
    P = lambda a, b: (x + a * s, y + b * s)
    for k, a in enumerate((-60, 0, 60)):
        for d in (0, 1): w = 18 * sin(t * 12 + k * 2 + d * pi); tube([P(a * .6 + 60, 20), P(a * 1.5 + 60 + w, 70 - 60 * (1 - d)), P(a * 2.0 + 60 + w * 1.6, 160)], c if d else '#3f1a16', 13 * s, 3 * s)
    oval(*P(210, -10), 120 * s, 88 * s, c, 7 * s); oval(*P(60, 0), 66 * s, 50 * s, c, 7 * s); oval(*P(180, -46), 50 * s, 20 * s, col('#ffffff', .18))
    for k in (-1, 1): curve(P(-60, -70), P(-90, -170), P(-150 + 30 * k, -190 + 10 * sin(t * 9 + k)), K, 10 * s)
    oval(*P(-58, -8), 86 * s, 76 * s, c, 7 * s); dot(*P(-88, -26), 25 * s, W_, 5 * s); dot(*P(-95, -20), 12 * s, K)
    for k in (-1, 1): curve(P(-120, 16 + 14 * k), P(-196, 10 + (30 + 22 * ab) * k), P(-214, 8 + 9 * k), '#8a3b2a', 19 * s)
def f5(t, u):
    q = e(u / .4); x = lerp(560, 300, q); y = 540 - 60 * e((u - .5) / .3); hormiga(x + 40, y, 1.12, t, ab=.5 + .5 * (1 - q)); tu(x - 190, y - 20, .42, t, scare=1, tilt=.9 * e((u - .4) / .2), step=1.4); altura(TX['h5'])
def gotaza(t, o=.62): pts = [(270 + (215 + 7 * sin(t * 5 + k)) * cos(a), 760 - (330 + 7 * cos(t * 4 + k)) * max(0, sin(a)) ** .8) for k, a in enumerate([pi * j / 12 for j in range(13)])]; poly(pts, col('#7fd0ff', o)); line(pts, W_, 9); oval(180, 560, 28, 60, col('#ffffff', .75))
def f6(t, u):
    q = e((u - .35) / .25); tu(lerp(60, 130, q), 560, .62, t, scare=.3 + .6 * q, tilt=-.35 * q * abs(sin(t * 9)), step=1 - q, reachL=(60, 600), reach=q); gotaza(t)
    stxt(*screen(130, 420), TX['no'], 46, ROJO, 5) if u > .6 else None; altura(TX['h6'])
def f7(t, u):
    q = e(u / .45); w = e((u - .6) / .3); gato(270, lerp(-60, 210, q), 1.35, t, 1, .9, (0, 1)); 
    if w < 1: camset(270, 480 + 60 * w, 1 + .02 * w); gotaza(t, .62) if w < .5 else None; tu(270, lerp(620, 380, w), .4 * (1 - .5 * w), t, scare=1, tilt=t * 3 * w)
    tube([(270, lerp(-60, 210, q) + 200), (270, lerp(250, 700, q) - 260 * w), (300, lerp(260, 760, q) - 300 * w)], '#ff7d86', 104, 7); altura(TX['h7'])
def f8(t, u):
    [oval((90 + 170 * k - t * 420) % 860 - 160, 300 + 150 * ((k * 7) % 4) + 20 * sin(t * 3 + k), 104, 74, '#d8434f', 7) for k in range(5)]; [oval((90 + 170 * k - t * 420) % 860 - 160, 300 + 150 * ((k * 7) % 4) + 20 * sin(t * 3 + k), 52, 30, '#a92c3a') for k in range(5)]
    tu(250 + 30 * sin(t * 4), 480 + 130 * sin(t * 3.2), .4, t, scare=.8, step=1.6, tilt=.5 * cos(t * 3.2)); altura(TX['h8'])
def f9(t, u):
    q = e(u / .3); x = lerp(620, 380, q); R = 130
    for k in range(11): a = 2 * pi * k / 11 + t * .5; line([(x + R * cos(a), 480 + R * sin(a)), (x + (R + 44) * cos(a), 480 + (R + 44) * sin(a))], K, 20); dot(x + (R + 50) * cos(a), 480 + (R + 50) * sin(a), 21, '#ff8f4f', 6)
    dot(x, 480, R, MORADO, 8); [(dot(x + k * 46 - 10, 462, 34, W_, 6), dot(x + k * 46 - 22, 466, 15, K)) for k in (-1, 1)]; curve((x - 50, 530), (x - 6, 566), (x + 40, 530), K, 9)
    tu(130, 470, .72, t, scare=.5 + .5 * q, look=.9); bocadillo(x - 60, 270, TX['hola'], 40, (.6, 1)) if u > .45 else None; altura(TX['h9'])
def f10(t, u):
    tu(270, 420, 1.45, t, scare=.9 + .1 * sin(t * 20), eyes=1, look=.4 * sin(t * 3))
    for k in range(6): a = t * (1.1 + .2 * k) + k * 1.1; x, y = 270 + (190 + 50 * sin(k)) * cos(a), 500 + 260 * sin(a * 1.2 + k); [dot(x + d * 34 * cos(a * 2), y + d * 34 * sin(a * 2), 47, '#8fd3ff', 7) for d in (-1, 1)]
    q = abs(sin(t * 6)); [dot(270 + d * 40, 640 - 90 * q, 58, '#8fd3ff', 8) for d in (-1, 1)]; stag(270, 780, TX['aire'], '#8fd3ff', 30); altura(TX['h10'])
def f11(t, u): tu(270, 470, .16, t, eyes=1); [dot(270 + 300 * cos(k * 2.4), 480 + 400 * sin(k * 1.7), 3, col(W_, .5)) for k in range(30)]; altura(TX['h10'])
def f12(t, u):
    k = min(4, int(u * 5)); b = u * 5 - k; m = [.16, .32, .64, 1.1, 1.75][k] * (1 + .12 * sin(min(1, b * 3) * pi)); tu(270, 460 - 30 * m, m, t, scare=.4 + .15 * k); golpe(270, 470, 330 * m * (1 - b), t) if b < .3 else None; tu(270, 460 - 30 * m, m, t, scare=.4 + .15 * k) if b < .3 else None; altura(TX['sube'][k])
def f13(t, u):
    s = 1 + .05 * sin(t * 16) * u; oval(270, 760, 230 * s, 230 * s, G1, 8); oval(270, 780, 150 * s, 180 * s, GR); oval(270, 748, 140 * s, 128 * s, '#7a2c44', 8); m = lerp(.45, .8, e(u / .6)) * (1 - .5 * e((u - .72) / .28)); tu(270, 748 - 40 * m, m, t, scare=1, sit=1)
    for k in (-1, 1): a = 40 * abs(sin(t * 10 + k)); tube([(270 + k * 70, 760), (270 + k * (150 + a), 690 - a * .5)], GR, 60, 0); curve((270 + k * (120 + a), 660 - a), (270 + k * (190 + a), 680 - a), (270 + k * (180 + a), 740 - a), K, 7)
    gato(270 + 5 * sin(t * 31), 380, 1.12, t, 0, lerp(.1, 1, e(u / .3)), (0, .9), 1.05); stxt(*screen(270, 170), TX['miau'], 54, W_, 5) if u > .3 else None

_, D_ = None, '48-interior-estomago'
PLANOS = [plano(f0, '68-salon-chimenea', 0, (270, 520, 1.06), (262, 540, 1.16), giro=(5, -5), golpes=(T1, T2)), plano(f1, '68-salon-chimenea', .25, (270, 500, 1.0), (270, 500, 1.22)), plano(f2, '68-salon-chimenea', .1, giro=(-3, 3)),
          plano(f3, '68-salon-chimenea', .15, (270, 480, 1.05)), plano(f4, '68-salon-chimenea', .15), plano(f5, '79-jardin-casa', .2), plano(f6, '79-jardin-casa', .3), plano(f7, '79-jardin-casa', .3), plano(f8, '46-interior-sangre', .2), plano(f9, D_, .3), plano(f10, D_, .55), plano(f11, None), plano(f12, D_, .4), plano(f13, '68-salon-chimenea', .1, (270, 480, 1.0), (270, 440, 1.14))]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    for g in (T1, T2): note(g, .22, .09, 130, 45, 6); note(g, .16, .05, 0, decay=7, noise=6)
    note(at(3, .72), .16, .05, 220, 90, 8); note(at(5, .4), .1, .05, 700, 300, 8); note(at(6, .5), .3, .04, 500, 900, 4); note(at(7, .5), .35, .05, 900, 250, 4)
    for k in range(5): note(at(12, k / 5), .16, .05, 300 * 1.4 ** k, 420 * 1.4 ** k, 4)
