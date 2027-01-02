# Escena: tu madre te llama a cenar y cada vez grita el doble. Contador de gritos y decibelios arriba; tú no sueltas el mando en ningún plano.
from base import *
from piezas import *
TX = {'es': dict(hook='', g='GRITO', cena='¡A CENAR!', voy='ya voy', voy2='¡QUE YA VOY!', tope='TOPE DEL AIRE', frio='se te ha enfriado', plas='CRAS')}[LANG]
AMA, TEJA, CIELO = '#ffd84a', '#c9573c', '#9fdcf5'

def grito(n, q=1.): fijo(lambda: _grito(n, q))
def _grito(n, q):
    D = base._D[0]; c = VERDE if n < 5 else Y if n < 9 else ROJO; D.rounded_rectangle([v * S for v in (70, 62, 470, 176)], 26 * S, K, c, 5 * S); stxt(160, 119, f"{TX['g']} {n}", 34, W_, 0); stxt(355, 119, f'{70 + 10 * n} dB' if n < 13 else '194 dB', 54 + 14 * (1 - q), c, 0)
def ondas(x, y, t, a=pi, n=4, r0=70, dr=62, abre=.5, w=13, c=AMA):
    for k in range(n): r = r0 + dr * ((k + t * 3.2) % n); line([(x + r * cos(a + b * abre / 6), y + r * sin(a + b * abre / 6)) for b in range(-6, 7)], col(c, clamp(1.25 - r / (r0 + dr * n))), w)
def madre(x, y, m, t, g=1., mira=-1, **k):
    """la madre gritando: g 0 boca cerrada .. 1 boca enorme"""
    k.setdefault('tilt', .05 * sin(t * 26) * g); gente(x, y, m, t, **MAMA, look=mira * .8, eyes=1, scare=0 if g < .3 else .25, smile=g < .1, **k)
    if g > .1:
        q = g * (.85 + .15 * sin(t * 30)); oval(x + mira * 10 * m, y + 50 * m, (20 + 24 * q) * m, (10 + 32 * q) * m, '#592039', 5 * m); oval(x + mira * 10 * m, y + (60 + 14 * q) * m, (12 + 16 * q) * m, (4 + 11 * q) * m, '#ff746d'); rect(x + mira * 10 * m - 20 * q * m, y + (42 - 26 * q) * m, 40 * q * m, 9 * m, W_, 3, 2 * m)
    for s in (-1, 1): line([(x + mira * 6 * m + s * 62 * m, y - 42 * m), (x + mira * 6 * m + s * 16 * m, y - 24 * m)], '#4f2415', 11 * m)
def tu(x, y, m, t, pelos=0., **k):
    """tú en el sofá con el mando"""
    k.setdefault('down', .5); gente(x, y, m, t, sit=1, lap=1, **k); rect(x - 44 * m, y + 152 * m, 88 * m, 42 * m, '#2a2c3d', 18 * m, 4 * m); dot(x - 22 * m, y + 172 * m, 9 * m, W_); [dot(x + 16 * m + 14 * m * j, y + (166 + 12 * j) * m, 6 * m, c) for j, c in enumerate((ROJO, VERDE))]
    if pelos: [line([(x - (50 - 26 * j) * m, y - 104 * m), (x - (50 - 26 * j + 86 * pelos + 10 * sin(t * 40 + j)) * m, y - (118 - 6 * j) * m)], '#34223a', 17 * m) for j in range(5)]
def sofa(x, y, s, c='#3f7fc0'): rect(x - 170 * s, y - 120 * s, 340 * s, 230 * s, c, 34 * s, 8 * s); [rect(x + k * 190 * s - 36 * s, y - 40 * s, 72 * s, 180 * s, c, 26 * s, 8 * s) for k in (-1, 1)]; rect(x - 158 * s, y + 40 * s, 316 * s, 76 * s, c, 20 * s, 7 * s)
def plato(x, y, s, t, humo_=1): [curve((x + 26 * k * s, y - 24 * s), (x + (26 * k + 16 * sin(t * 5 + k)) * s, y - 52 * s), (x + 26 * k * s, y - 84 * s), col(W_, .85), 8 * s) for k in (-1, 0, 1)] if humo_ else None; oval(x, y, 78 * s, 22 * s, W_, 6 * s); oval(x, y - 8 * s, 52 * s, 15 * s, '#e0752f', 5 * s); [dot(x + 22 * k * s, y - 15 * s, 9 * s, '#8a4a20', 3 * s) for k in (-1, 0, 1)]
def perro(x, y, s, t, d=-1, paso=1.):
    R = lambda p, q: (x + d * p * s, y + q * s)
    [tube([R(k, 10), R(k + 20 * sin(t * 12 + k) * paso, 76)], '#d9964a', 24 * s, 5 * s) for k in (-62, -34, 40, 66)]; curve(R(-80, -16), R(-124, -50), R(-112, -96), K, 24 * s); curve(R(-80, -16), R(-124, -50), R(-112, -96), '#d9964a', 14 * s); body([R(-90, -30), R(0, -48), R(84, -34), R(90, 24), R(0, 36), R(-88, 28)], '#d9964a', K, 7 * s)
    oval(*R(112, -70), 54 * s, 48 * s, '#d9964a', 7 * s); oval(*R(152, -54), 30 * s, 22 * s, '#ffe2b8', 6 * s); dot(*R(176, -62), 10 * s, K); dot(*R(118, -84), 15 * s, W_, 4 * s); dot(*R(122, -82), 7 * s, K); body([R(76, -108), R(96, -112), R(92, -40), R(66, -34)], '#a5682c', K, 6 * s)
def cristales(x, y, q, t, n=12, r=220):
    for k in range(n): a = 2 * pi * k / n + .2; d = r * q * (.5 + .5 * ((k * 5) % 4) / 3); X, Y_ = x + d * cos(a), y + d * sin(a) + 160 * q * q; b = t * (4 + k % 3) + k; poly([(X + 26 * cos(b + j * 2.1) * (1 if j else 1.5), Y_ + 26 * sin(b + j * 2.1) * (1 if j else 1.5)) for j in range(3)], col('#cdf3ff', .92), 4)
def escombros(y, n=9, s=1.): [(poly([(x := -30 + 74 * k, y + 8 * (k % 3)), (x + 30, y - 46 * s * (1 + .5 * (k % 2))), (x + 74, y - 20), (x + 86, y + 40), (x - 10, y + 40)], ('#d8a07a', '#b8705a', '#c9b08a')[k % 3], 6)) for k in range(n)]

def f0(t, u):
    q = e((t + .1) / .2); sofa(150, 700, .92); tu(150, 596, 1.0, t, .5 + .5 * sin(t * 8), look=-.15, grimace=.6, tilt=-.10 - .03 * sin(t * 24)); m = 1.22 + .10 * abs(sin(t * 9)); madre(404, 470 + 6 * sin(t * 20), m, t, q); ondas(330, 500, t, pi * .97, 3, 50, 60, .5); plato(404, 742, .9, t)
    bocadillo(190, 318, TX['cena'], 40, (1, .25)); grito(1 if t < 1.5 else 2, e(t / .15) if t < 1.5 else e((t - 1.5) / .15))
def f1(t, u): sofa(270, 680, 1.25); tu(270, 560, 1.45, t, look=.2 * sin(t * 2)); bocadillo(360, 290, TX['voy'], 42, (-.5, 1)) if u > .2 else None; oval(270, 950, 260, 60, col('#8fd3ff', .35 + .15 * sin(t * 13))); grito(2)
def moto(x, y, s, t):
    for k in (-96, 96): dot(x + k * s, y, 52 * s, '#2a2c3d', 9 * s); dot(x + k * s, y, 24 * s, '#c7ccd6', 6 * s); a = t * 30; line([(x + k * s - 40 * s * cos(a), y - 40 * s * sin(a)), (x + k * s + 40 * s * cos(a), y + 40 * s * sin(a))], '#8b93a8', 7 * s)
    body([(x - 96 * s, y - 62 * s), (x + 10 * s, y - 66 * s), (x + 62 * s, y - 96 * s), (x + 84 * s, y - 50 * s), (x + 20 * s, y + 6 * s), (x - 56 * s, y + 4 * s)], ROJO, K, 8 * s); rect(x - 110 * s, y - 84 * s, 110 * s, 26 * s, '#2a2c3d', 12 * s, 6 * s); line([(x + 96 * s, y), (x + 62 * s, y - 120 * s), (x + 30 * s, y - 128 * s)], K, 14 * s); [dot(x - (130 + 60 * j + 20 * ((t * 6) % 1)) * s, y - 8 * s, (16 + 8 * j) * s, col('#9aa0ad', .8 - .2 * j)) for j in range(3)]
def f2(t, u): madre(150, 430, 1.3, t, 1, 1); ondas(215, 500, t, .1, 4, 60, 70, .5); moto(lerp(330, 380, u) + 6 * sin(t * 50), 740 - 3 * abs(sin(t * 40)), 1.1, t); grito(3, e(u / .12))
def f3(t, u):
    r = clamp(u * 1.0); sofa(130, 640, .8); tu(130, 552, .88, t, grimace=.9, down=0, tilt=.06 * sin(t * 30)); [[curve((130 + s * (96 + 22 * j), 530 - 22), (130 + s * (118 + 26 * j), 560), (130 + s * (96 + 22 * j), 590), ROJO, 9) for j in range(2)] for s in (-1, 1)]
    x = lerp(300, 620, e((u - .3) / .7)); perro(x, 720, .95, t, 1); rect(x - 130, 660, 84, 70, '#8a5a34', 10, 6); line([(x - 104, 660), (x - 104, 644), (x - 72, 644), (x - 72, 660)], K, 8); grito(5, e(u / .12))
def jet(x, y, s, a, t):
    R = lambda p, q: (x + s * (p * cos(a) - q * sin(a)), y + s * (p * sin(a) + q * cos(a)))
    [dot(*R(-210 - 190 * ((t * 1.6 + k / 6) % 1), 20), (18 + 40 * ((t * 1.6 + k / 6) % 1)) * s, col('#ffb02e' if k % 2 else '#ffffff', .8 * (1 - ((t * 1.6 + k / 6) % 1)))) for k in range(6)]
    poly([R(-196, -30), R(-250, -138), R(-204, -138), R(-120, -40)], ROJO, 8 * s); body([R(-226, -26), R(-120, -58), R(110, -60), R(196, -28), R(214, 10), R(150, 52), R(-90, 58), R(-190, 10)], W_, K, 9 * s); line([R(-186, 14), R(206, 14)], ROJO, 11 * s); [oval(*R(-122 + 40 * k, -18), 12 * s, 14 * s, '#8fd3ff', 5 * s) for k in range(6)]; poly([R(30, 20), R(64, 20), R(-44, 92), R(-92, 92)], '#c9d3e2', 8 * s)
def f4(t, u): jet(lerp(250, 400, u), lerp(400, 280, e(u)), .95, -.34, t); madre(180, 590, 1.25, t, 1, 1); ondas(240, 660, t, -.25, 5, 60, 74, .5); grito(7, e(u / .12))
def f5(t, u): sofa(270, 680, 1.25); tu(270, 560, 1.45, t, .9, look=.1, grimace=.7, tilt=-.06); bocadillo(340, 300, TX['voy2'], 44, (-.3, 1)) if u > .15 else None; [line([(560 - (t * 1300 + 190 * k) % 760, 420 + 70 * k), (640 - (t * 1300 + 190 * k) % 760, 420 + 70 * k)], W_, 9) for k in range(5)]; grito(8)
def casa(x, y, w, h, c, t, roto=0., nv=3):
    rect(x, y, w, h, c, 6, 9); poly([(x - 16, y), (x + w / 2, y - 80), (x + w + 16, y)], TEJA, 9)
    for k in range(nv * 2): X, Y_ = x + w * (.14 + .46 * (k % 2)), y + 40 + (h - 60) / nv * (k // 2); rect(X, Y_, w * .27, 62, '#23253a' if roto else '#cdf3ff', 5, 6); [line([(X + w * .13, Y_ + 31), (X + w * .13 + 30 * cos(a), Y_ + 31 + 30 * sin(a))], W_, 4) for a in (.5, 2.1, 3.6, 5.2)] if roto else None
def f6(t, u):
    q = (u - .12) / .5; b = 9 * sin(t * 50) * (q > 0) * (1 - clamp(q)); casa(40 + b, 320, 210, 520, '#f2b98a', t, q > 0); casa(300 - b, 260, 210, 580, '#9ecbe0', t, (u - .5) > 0); cristales(145, 520, clamp(q), t, 14, 260) if 0 < q < 1 else None; cristales(405, 480, clamp((u - .5) / .45), t, 14, 260) if u > .5 else None
    stxt(*screen(150, 300), TX['plas'], 64, ROJO, 6) if 0 < q < .5 else None; stxt(*screen(400, 236), TX['plas'], 64, ROJO, 6) if .5 < u < .8 else None; grito(9, e(u / .12))
def f7(t, u):
    q = e((u - .05) / .4); [(poly([(X + (-34) * cos(a) - h / 2 * sin(a) * s, Y0 - h * cos(a)), (X + 34, Y0 - h * cos(a) + 10), (X + 34, Y0), (X - 34, Y0)], c, 9)) for X, s, h, c, Y0 in ((40, -1, 560 * (1 - q) + 40, '#f2b98a', 800), (500, 1, 560 * (1 - q) + 40, '#f2b98a', 800)) for a in (0,)]
    humo(70, 790, 60, t, 6, '#e6d5bd', 200); humo(470, 790, 60, t + .5, 6, '#e6d5bd', 200); sofa(270, 690, 1.1); tu(270, 580, 1.25, t, .8, look=.1); [poly([(60 + 110 * k, y := lerp(-80, 760, clamp(u * 2.2 - .12 * k))), (110 + 110 * k, y - 20), (126 + 110 * k, y + 26), (70 + 110 * k, y + 34)], '#b8705a', 6) for k in range(5) if u < .62]; grito(11, e(u / .12))
def f8(t, u):
    R = lerp(30, 620, e(u / .8)); rect(-60, 650, 700, 420, '#7cb86a', 0, 9); [casa(x, 560 + 20 * (k % 2), 90, 100, c, t, 0, 1) for k, (x, c) in enumerate(((-10, '#f2b98a'), (110, '#9ecbe0'), (350, '#f2d27a'), (460, '#e7a5b5'))) if R < abs(x + 45 - 270) + 30]
    for k in range(4): r = max(5, R - 34 * k); oval(270, 620, r, r * .82, col(W_, .10), 14 - 3 * k, (W_, AMA, '#ff9d3c', ROJO)[k])
    madre(270, 560, .8, t, 1.1, 0); stag(270, 752, TX['tope'], ROJO, 34) if u > .5 else None; grito(13, e(u / .12))
def f9(t, u): escombros(740); humo(120, 760, 110, t, 7, '#efe0c8', 420); humo(400, 760, 120, t + .4, 7, '#efe0c8', 460); sofa(270, 700, .8, '#7f8fa5'); tu(270, 610, .9, t, .3, look=.9 * sin(t * 3), eyes=1, down=0, scare=.5)
def f10(t, u): escombros(790); madre(lerp(430, 350, e(u / .5)), 480, 1.4, t, 0, -1, step=1 - e(u / .5)); plato(lerp(330, 250, e(u / .5)), 690, 1.15, t, 0); tu(70, 640, .8, t, .2, scare=.8, look=.9, down=-.3)
def f11(t, u): madre(300, 500, 1.95, t, .12 + .12 * abs(sin(t * 7)), -1); bocadillo(200, 232, TX['frio'], 28, (.5, 1)) if u > .1 else None; plato(190, 800, 1.3, t, 0)

CASA, RUINA = '01-salon-dia', '36-desierto'
PLANOS = [plano(f0, CASA, 0, (270, 500, 1.0), (270, 500, 1.1), giro=(6, -5), golpes=(.05, .75, 1.5)), plano(f1, CASA), plano(f2, '09-pasillo-puerta', golpes=(.05, .5)), plano(f3, CASA), plano(f4, '148-aeropuerto-pista', giro=(-4, 3), golpes=(.05, .6)), plano(f5, CASA, 0, (270, 480, 1.0), (270, 500, 1.12)), plano(f6, '174-calle-verano', .1, golpes=(at(6, .12) - at(6, 0), at(6, .5) - at(6, 0))),
          plano(f7, '44-azotea-cielo', golpes=(.1, .5)), plano(f8, '201-valle-primavera', giro=(-4, 4), golpes=(.05, .5, 1.)), plano(f9, RUINA), plano(f10, RUINA), plano(f11, RUINA, 0, (270, 480, 1.0), (270, 480, 1.1))]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(.03, .3, .07, 330, 420, 3); note(.75, .3, .09, 340, 470, 3); note(at(2, .05), 1.2, .06, 70, 120, 1); note(at(3, .1), 1.4, .03, 3800, decay=1); note(at(4, .05), 1.4, .08, 0, decay=1, noise=14)
    [[note(at(6, q) + .03 * k, .12, .06, 2400 + 500 * (k % 4), decay=7) for k in range(7)] for q in (.12, .5)]; note(at(7, .08), .7, .1, 0, decay=3, noise=30); note(at(8, .02), 1.3, .13, 90, 30, 2); note(at(8, .02), .6, .08, 0, decay=3, noise=20)
