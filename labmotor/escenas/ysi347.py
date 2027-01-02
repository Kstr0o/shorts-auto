# Escena: has quitado el tapón del mar. Tú con la cadena en la mano en todos los planos de la playa; contador de metros bajados arriba.
from base import *
from piezas import *
TX = {'es': dict(hook='', m=['-1 m', '-24 m', '-72 m', '-280 m', '-720 m', '-3.800 m', '-5.800 m', '-11.000 m'], gracias='¡GRACIAS!', fr='FRANCIA', ing='INGLATERRA', esp='ESPAÑA', mar='MARRUECOS', med='MEDITERRÁNEO', atl='ATLÁNTICO', hora='1 METRO CADA HORA', dia='DÍA 1', km='11 km', clac='¡CLOC!', puntos='...')}[LANG]
AGUA, AGUA2, ARENA, BARRO, GOMA = '#2fa9d8', '#7fd6f2', '#f0cf8e', '#9a6b43', '#e2453c'
ROPA = [dict(pelo='#c9852f', coat='#e0577a'), dict(pelo='#20242e', piel='#c98556', coat='#f2b632'), dict(pelo='#d9d9e2', coat='#8a62a8'), dict(pelo='#7a3b22', coat='#3f9f5f')]

def metros(k, q=1): fijo(lambda: _metros(TX['m'][k], q))
def _metros(s, q):
    n = 62 + 12 * (1 - q); w = font(n * S).getlength(s) / S / 2 + 30
    base._D[0].rounded_rectangle([v * S for v in (270 - w, 78, 270 + w, 172)], 26 * S, K, AGUA2, 5 * S); stxt(270, 125, s, n, W_, 3)
def cadena(a, b, comba=40, w=9):
    for k in range(1, 15):
        p = mix(a, b, k / 15); oval(p[0], p[1] + comba * sin(pi * k / 15), w, w * .72, None, 5, K); oval(p[0], p[1] + comba * sin(pi * k / 15), w, w * .72, None, 2.5, '#e4e8ef')
def tapon(x, y, s, puesto=0):
    """tapón de bañera: disco de goma con anilla; (x, y) = centro; puesto = ya metido en el agujero"""
    if not puesto: body([(x - 62 * s, y), (x + 62 * s, y), (x + 50 * s, y + 92 * s), (x - 50 * s, y + 92 * s)], '#8f2420', K, 7 * s), line([(x - 54 * s, y + 52 * s), (x + 54 * s, y + 52 * s)], '#5f1714', 7 * s)
    oval(x, y + 8 * s, 102 * s, 32 * s, '#b5302a', 7 * s); rect(x - 102 * s, y - 16 * s, 204 * s, 24 * s, '#b5302a', 0); [line([(x + k * 102 * s, y - 18 * s), (x + k * 102 * s, y + 9 * s)], K, 7 * s) for k in (-1, 1)]; oval(x, y - 18 * s, 102 * s, 32 * s, GOMA, 7 * s); oval(x - 30 * s, y - 26 * s, 38 * s, 8 * s, col(W_, .6)); dot(x, y - 44 * s, 20 * s, None, 11 * s, K); dot(x, y - 44 * s, 20 * s, None, 5 * s, '#e4e8ef')
def barco(x, y, s, a=0., c='#e2453c'):
    R = lambda p, q: (x + s * (p * cos(a) - q * sin(a)), y + s * (p * sin(a) + q * cos(a)))
    poly([R(-110, 0), R(110, 0), R(76, 56), R(-82, 56)], c, 6 * s); poly([R(-104, 14), R(104, 14), R(98, 26), R(-98, 26)], W_)
    poly([R(-50, 0), R(-50, -52), R(34, -52), R(46, 0)], W_, 6 * s); [oval(*R(-28 + 32 * k, -28), 10 * s, 10 * s, '#8fd3ff', 4 * s) for k in range(3)]; poly([R(-20, -52), R(-20, -92), R(10, -92), R(10, -52)], Y, 6 * s)
def pez(x, y, s, t, c='#ff9d3c', d=1, susto=0):
    poly([(x - d * 44 * s, y), (x - d * 88 * s, y - 34 * s + 8 * s * sin(t * 14)), (x - d * 88 * s, y + 34 * s + 8 * s * sin(t * 14))], c, 5 * s); oval(x, y, 58 * s, 38 * s, c, 5 * s); dot(x + d * 26 * s, y - 8 * s, 15 * s, W_, 4 * s); dot(x + d * 29 * s, y - 7 * s, 7 * s, K); oval(x + d * 46 * s, y + 14 * s, 6 * s, (4 + 7 * susto) * s, '#592039')
def remolino(x, y, r, t, k=.34):
    oval(x, y, r, r * k, '#1f7fb0', 6)
    for j in range(5): q = r * (.86 - .17 * j); a = t * (5 + 2 * j) + j; pts = [(x + q * cos(a + b * .22), y + q * k * sin(a + b * .22)) for b in range(15)]; line(pts, W_ if j % 2 == 0 else AGUA2, 9 - j)
    oval(x, y, r * .2, r * .2 * k, '#0d2c44')
def mar(y, t, c=AGUA): poly([(-60 + 35 * k, y + 6 * sin(t * 3 + k * .9)) for k in range(21)] + [(700, 1000), (-60, 1000)], c); line([(-60 + 35 * k, y + 6 * sin(t * 3 + k * .9)) for k in range(21)], W_, 8)
def yo(x, y, m, t, **k): return gente(x, y, m, t, **k)

def f0(t, u):
    q = e((t + .1) / .22); oval(270, 455, 330, 66, AGUA); remolino(350, 474, 214 + 10 * sin(t * 6), t, .25)
    a = t * 2.6; barco(360 + 128 * cos(a), 436 + 26 * sin(a), .62, -.5 + .2 * sin(t * 7), '#f2b632'); pez(360 + 110 * cos(a + 2.6), 440 - 46 * abs(sin(t * 5)), .55, t, '#ff7d5a', -1, 1)
    y = lerp(600, 490, q); h = (118 + 131 * 1.2, y + 55 * 1.2 + 14 * sin(18 * t)); p = (h[0] + 10 + 26 * sin(t * 6), lerp(770, 682, e((t + .02) / .2)))
    yo(118, y, 1.2, t, scare=1, look=.6, eyes=1, tilt=-.08 + .05 * sin(t * 17)); cadena(h, (p[0], p[1] - 44), 6, 12); tapon(*p, .92); [gota(p[0] - 50 + 34 * k, p[1] + 90 + ((t * 420 + k * 60) % 150), 8, AGUA2, 0) for k in range(4)]
    for k, (x, y, m) in enumerate(((408, 560, .6), (500, 590, .74), (452, 700, .84))): gente(x + 30 * (1 - e((t + .25 - .06 * k) / .2)), y, m, t, scare=.35 + .3 * (k == 1), look=-1, eyes=1, **ROPA[k])
    metros(0, e(t / .2))
def f1(t, u):
    y = lerp(420, 640, e(u)); rect(-60, -60, 700, 1100, '#bfe9ff', 0); poly([(-60, 300), (150, 300), (220, 800), (-60, 800)], '#c98d5a', 7)
    [line([(150 + 3, 340 + 52 * k), (196, 340 + 52 * k)], W_, 6) for k in range(6)]; mar(y, t); barco(370, y - 30, 1.05, .08 * sin(t * 5)); yo(84, 205, .62, t, scare=.5, look=.6, down=.9); None
    reloj(400, 262, 62, 3 + 3 * u); stag(300, 730, TX['hora'], Y, 34); metros(0)
def f2(t, u):
    oval(270, 420, 320, 26, AGUA); [(line([(x, 470), (x, 330)], K, 11), poly([(x - 70, 350), (x, 286), (x + 70, 350)], c, 6)) for x, c in ((420, ROJO), (70, Y))]
    yo(160, 600, 1.1, t, smile=1, look=.5); tapon(238, 690, .62); [gente(x, y - 16 * abs(sin(t * 7 + k)), m, t, smile=1, look=-.8, scare=.0, **ROPA[k]) for k, (x, y, m) in enumerate(((330, 500, .62), (446, 560, .8), (360, 660, .86)))]
    bocadillo(400, 400, TX['gracias'], 38, (.2, 1)) if u > .25 else None; stag(90, 250, TX['dia'], Y, 34); metros(1)
def f3(t, u):
    rect(-60, -60, 700, 1100, '#9fdcf5', 0); poly([(-60, 420), (60, 400), (110, 600), (-60, 600)], '#7cb86a', 6); poly([(600, 380), (480, 400), (440, 600), (600, 600)], '#f6f4ec', 6); rect(-60, 590, 700, 500, ARENA, 0, 7); [oval(90 + 120 * k, 660 + 70 * (k % 2), 46, 10, '#d9b06a') for k in range(5)]
    barco(390, 560, 1.0, .5, '#3f9f5f'); barco(150, 700, .8, -.62, '#e2453c'); cartel(100, 350, 150, 50, TX['fr'], 28, Y); cartel(426, 330, 200, 50, TX['ing'], 28, Y)
    for k in range(3): x = -40 + 210 * k + 190 * u; gente(x, 560 + 46 * (k % 2), .62, t, step=1.2, smile=k != 1, look=.8, **ROPA[k]); rect(x + 46, 640 + 46 * (k % 2), 44, 40, '#8a5a34', 6, 5)
    metros(2)
def f4(t, u):
    q = e((u - .15) / .35); rect(-60, -60, 700, 1100, '#e0b768', 0); poly([(-60, 120), (60, 220), (40, 360), (96, 430), (40, 520), (70, 700), (-60, 1000)], AGUA, 9); [line([(300 + 90 * k, 690 + 30 * (k % 2)), (330 + 90 * k, 690 + 30 * (k % 2))], '#c99c4f', 8) for k in range(3)]
    if q < 1: line([(70, 430), (210, 430)], K, 62 * (1 - q) + 14); line([(60, 430), (215, 430)], AGUA, 62 * (1 - q) + 2)
    z = 1 - .22 * e((u - .5) / .5); C = lambda a, b: (350 + (a - 350) * z, 450 + (b - 450) * z); body([C(190, 420), C(260, 340), C(350, 380), C(420, 330), C(520, 400), C(530, 500), C(420, 570), C(300, 530), C(200, 480)], AGUA, K, 9); golpe(140, 430, 74 * (.48 < u < .62), t)
    for k in (-1, 1): dot(350 + 52 * k, 438, 30, W_, 6); dot(350 + 52 * k - 10 * (u > .5), 444 + 4 * sin(t * 3), 14, K)
    curve((318, 506), (350, 480 - 12 * (u > .5) + 26 * (u < .5)), (382, 506), K, 8); gota(300, 478 + 60 * ((t * .9) % 1), 9) if u > .6 else None
    cartel(190, 250, 170, 50, TX['esp'], 30); cartel(220, 640, 220, 50, TX['mar'], 28); stag(370, 300, TX['med'], A, 26); metros(3, e(u / .15))
def f5(t, u):
    q = e(u / .6); rect(-60, -60, 700, 1100, '#8fd6f2', 0)
    for x, h, w, c in ((110, 330, 130, '#8a7a9c'), (300, 430, 170, '#75688a'), (480, 300, 130, '#8a7a9c')): y = 620; top = y - h * q; poly([(x - w, y + 40), (x, top), (x + w, y + 40)], c, 7); poly([(x - w * .24, top + h * q * .24), (x, top), (x + w * .24, top + h * q * .24), (x + w * .08, top + h * q * .2), (x - w * .05, top + h * q * .3)], '#7cd992', 4)
    mar(600, t); rect(-60, 700, 700, 400, ARENA, 0, 7); yo(270, 590, .95, t, look=sin(t * 2), down=.3, eyes=1); tapon(350, 700, .5)
    for k, x in enumerate((70, 470)):
        r = ROPA[k]; X = x + (-34 if k == 0 else 34) * e(u); rect(X - 62, 600, 124, 130, r['coat'], 26, 6); dot(X, 540, 76, r['pelo'], 6); tube([(X - 54, 620), (X - 20, 680), (X + 30, 660)], r['coat'], 30, 5)   # de espaldas
    metros(4, e(u / .15))
def titanic(x, y, s, a=0.):
    R = lambda p, q: (x + s * (p * cos(a) - q * sin(a)), y + s * (p * sin(a) + q * cos(a)))
    poly([R(-300, -40), R(210, -40), R(180, 90), R(-250, 90)], '#3b3340', 8 * s); poly([R(-292, -40), R(206, -40), R(203, -18), R(-286, -18)], '#c9b08a'); poly([R(-210, -40), R(-210, -92), R(140, -92), R(140, -40)], '#d9cfc0', 7 * s)
    [poly([R(-170 + 82 * k, -92), R(-164 + 82 * k, -190), R(-118 + 82 * k, -190), R(-112 + 82 * k, -92)], '#c98a3f', 7 * s) for k in range(4)]; [dot(*R(-250 + 46 * k, 20), 9 * s, '#8fd3ff', 4 * s) for k in range(10)]; [line([R(-270 + 70 * k, 60), R(-262 + 70 * k, 88)], '#b5622f', 12 * s) for k in range(7)]
def f6(t, u):
    rect(-60, -60, 700, 1100, '#8fd6f2', 0); rect(-60, 560, 700, 500, BARRO, 0, 7); titanic(300, 470, .92, -.07)
    for k in range(5): x = 606 - 116 * k + 20 * u; gente(x, 640 + 8 * (k % 2), .66, t, smile=k % 2, look=-.5, eyes=1, **(ROPA + [PAPA])[k])
    w = (u * 2.2) % 1; movil(56, 640, .62, t, 0); base._D[0].rectangle([0, 0, 1080, 1920], fill=col('#ffffff', .8 * max(0, 1 - w * 7))) if u > .3 and w < .14 else None; metros(5, e(u / .15))
def grieta(x, y, w, h, t):
    pts = [(x - w, y), (x - w * .5, y - h * .7), (x, y - h), (x + w * .6, y - h * .6), (x + w, y), (x + w * .5, y + h * .8), (x - w * .1, y + h), (x - w * .7, y + h * .6)]; body(pts, AGUA, '#5f3f26', 12)
def f7(t, u):
    rect(-60, -60, 700, 1100, '#e9c69a', 0); rect(-60, 330, 700, 800, BARRO, 0, 7); [line([(-40 + 110 * k, 360 + 60 * ((k * 3) % 4)), (20 + 110 * k, 420 + 60 * ((k * 3) % 4)), (-6 + 110 * k, 500 + 60 * ((k * 3) % 4))], '#6f4a2c', 8) for k in range(6)]
    grieta(130, 450, 84, 34, t); grieta(420, 520, 100, 40, t); grieta(150, 680, 110, 44, t); grieta(440, 720, 80, 34, t); yo(290, 560, .7, t, look=sin(t * 2.4), scare=.3, eyes=1); tapon(352, 660, .42); metros(6, e(u / .15))
def f8(t, u):
    rect(-60, -60, 700, 1100, BARRO, 0); body([(20, 420), (120, 300), (300, 260), (470, 320), (530, 470), (490, 650), (330, 760), (130, 720), (30, 580)], AGUA, '#5f3f26', 16)
    oval(300, 420, 190, 96, '#4d6f9c', 8); [dot(300 + k * 80, 390, 26, W_, 6) for k in (-1, 1)]; [dot(300 + k * 80 - 4, 382, 12, K) for k in (-1, 1)]; line([(210, 460), (390, 460)], '#dfe8f2', 12)
    for k, (x, y, s, c) in enumerate(((110, 520, .95, '#ff9d3c'), (240, 570, 1.0, '#ffd84a'), (380, 560, .95, '#7cd992'), (460, 480, .8, '#ff7d9c'), (180, 650, .95, '#c78be0'), (330, 670, 1.0, '#ff7d5a'), (430, 640, .7, '#8fe0d2'))): pez(x + 5 * sin(t * 9 + k), y + 5 * cos(t * 8 + k), s, t, c, 1 if k % 2 else -1, .6)
    q = e((u - .45) / .2); yo(462, lerp(60, 268, q), .5, t, scare=.5, look=-.6, down=.9, eyes=1) if q > 0 else None; metros(6)
def f9(t, u):
    q = e(u / .8); y0 = lerp(0, -1400, q); rect(-60, -60, 700, 1100, tuple(round(v) for v in mix((143, 214, 242), (38, 34, 58), q)), 0); poly([(-60, 420 + y0), (230, 420 + y0), (262, 900 + y0), (190, 1300 + y0), (250, 1900 + y0), (210, 2100 + y0), (620, 2100 + y0), (620, 2700 + y0), (-60, 2700 + y0)], BARRO, 9)
    line([(-60, 424 + y0), (230, 424 + y0)], ARENA, 22); gente(160, 300 + y0, .42, t, scare=.5, look=.6, down=.8, eyes=1); arrow((330, 430 + y0), (330, 2060 + y0), Y, 15); stag(430, 420, TX['km'], Y, 40) if u > .25 else None
    oval(440, 2110 + y0, 90, 20, AGUA, 7); oval(440, 2106 + y0, 60, 8, AGUA2); metros(7, e(u / .15))
def f10(t, u):
    q = e((u - .45) / .2); oval(330, 700, 110, 34, '#1c1626', 9); x = lerp(-40, 190, e(u / .4))
    yo(x, 480, 1.15, t, step=1 - e(u / .4), look=.6, down=.6, eyes=1); tapon(lerp(x + 92, 330, q), lerp(560, 700, q) - 90 * sin(pi * q), 1.0, q > .97); golpe(330, 690, 170 * (.66 < u < .78), t); tapon(330, 700, 1.0, 1) if .66 < u < .78 else None; stxt(*screen(330, 560), TX['clac'], 60, Y, 6) if u > .66 else None; metros(7)
def f11(t, u):
    tapon(270, 690, 1.3, 1); yo(270, 420, 1.05, t, look=.9 * sin(t * 2), eyes=1, step=0); pez(440, 706 - 30 * abs(sin(t * 8)), .8, t, '#ff9d3c', -1, 1); pez(96, 716 - 20 * abs(sin(t * 7 + 1)), .7, t, '#ffd84a', 1, 1)
    stxt(*screen(270, 240), TX['puntos'], 70, W_, 5) if u > .55 else None; metros(7)

PLANOS = [plano(f0, '30-playa-dia', 0, (270, 500, 1.0), (270, 520, 1.1), giro=(5, -4), golpes=(.1, .95)), plano(f1), plano(f2, '30-playa-dia'), plano(f3), plano(f4, None, golpes=(at(4, .5) - at(4, 0),)), plano(f5), plano(f6), plano(f7), plano(f8, None, 0, (270, 500, 1.0), (270, 500, 1.08)),
          plano(f9), plano(f10, '210-canon-rojo', 0, golpes=(at(10, .66) - at(10, 0),)), plano(f11, '210-canon-rojo', 0, (270, 480, 1.0), (270, 470, 1.18))]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(.02, .25, .09, 190, 900, 5); note(.1, 2.6, .05, 0, decay=1, noise=9); [note(.4 + .22 * k, .12, .04, 300 + 60 * (k % 3), 160, 7) for k in range(9)]
    note(at(4, .5), .25, .08, 110, 50, 6); [note(at(6, .3) + k * (at(6, .75) - at(6, .3)), .07, .05, 2200, decay=8) for k in range(2)]; note(at(10, .66), .3, .1, 420, 120, 6); note(at(11, .6), .2, .05, 700, 300, 7)
