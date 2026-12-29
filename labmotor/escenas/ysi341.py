# Escena: dos billetes abrazados se fugan del cajero. Fuera (1, 24-26) · el viaje por dentro (0, 2-23)
from base import *
from piezas import *
TX = {'en': dict(hook='TAKE IT! TAKE IT!', one='You asked for: 1', g=['GUARD 1', 'GUARD 2', 'GUARD 3'], up='+$20', dark2='2 = darker', dark1='1', old='old bill', hair='1 hair', hair2='2 HAIRS', stop='STOP', bin='NOT TRUSTED', count='counting?', mind='changing its mind', card='YOUR CARD')}[LANG]
VB = '#8fc49a'

def billete(x, y, s, a=0., cara='feliz', c=VB, sucio=0):
    R = lambda p, q: (x + s * (p * cos(a) - q * sin(a)), y + s * (p * sin(a) + q * cos(a)))
    poly([R(-100, -46), R(100, -46), R(100, 46), R(-100, 46)], c, 6 * s); line([R(-86, -34), R(86, -34), R(86, 34), R(-86, 34), R(-86, -34)], '#3f7a52', 3 * s); dot(*R(0, 0), 30 * s, '#d8efd9', 4 * s)
    if sucio: [dot(*R(-60 + 40 * k, 20 - 14 * k), (9 + 4 * k) * s, '#7a5a34') for k in range(3)]
    if cara:
        for k in (-1, 1): dot(*R(k * 11, -5), 5 * s, K)
        curve(R(-10, 7), R(0, 16 if cara == 'feliz' else -1), R(10, 7), K, 4 * s)
        if cara == 'susto': dot(*R(0, 11), 6 * s, K)
    for k in (-1, 1): stxt(*screen(*R(k * 68, 0)), '20', 24 * s * base.CAM[2], '#2b5a3a', 0) if abs(a) < .3 else None
def pareja(x, y, s, a=0., cara='feliz'):
    billete(x + 12 * s, y + 16 * s, s, a, None, '#7ab088'); billete(x, y, s, a, cara); tube([(x + 60 * s, y + 52 * s), (x + 30 * s, y + 30 * s)], '#7ab088', 16 * s, 4 * s); tube([(x - 60 * s, y + 52 * s), (x - 30 * s, y + 30 * s)], '#7ab088', 16 * s, 4 * s)
def cinta_t(t, y=560, v=1.):
    rect(-60, y, 700, 40, '#39406b', 0, 7); [line([((k * 70 + t * 150 * v) % 700 - 60, y + 4), ((k * 70 + t * 150 * v) % 700 - 74, y + 36)], '#5b6ba8', 6) for k in range(10)]; [dot(60 + 140 * k, y + 74, 32, '#8b93a8', 6) for k in range(4)]; [line([(60 + 140 * k - 20 * cos(t * 5 * v), y + 74 - 20 * sin(t * 5 * v)), (60 + 140 * k + 20 * cos(t * 5 * v), y + 74 + 20 * sin(t * 5 * v))], K, 6) for k in range(4)]
def cajero(x, y, s, sale=0., tarj=0, txt='$20'):
    rect(x - 190 * s, y - 330 * s, 380 * s, 640 * s, '#4f7fd8', 24 * s, 8 * s); rect(x - 140 * s, y - 280 * s, 280 * s, 190 * s, '#0f1c2e', 12 * s, 6 * s); stxt(*screen(x, y - 185 * s), txt, 58 * s * base.CAM[2], '#7cf29a', 0, 250 * s)
    [rect(x + (-130 + 44 * (k % 3)) * s, y + (-50 + 40 * (k // 3)) * s, 34 * s, 30 * s, '#dfe5ee', 5 * s, 4 * s) for k in range(9)]; rect(x + 20 * s, y - 40 * s, 130 * s, 24 * s, '#15121f', 5 * s, 5 * s); rect(x - 130 * s, y + 140 * s, 260 * s, 30 * s, '#15121f', 6 * s, 5 * s)
    if tarj: rect(x + 40 * s, y - 30 * s, 90 * s, 62 * s, '#e0392f', 6 * s, 5 * s); rect(x + 40 * s, y + 4 * s, 90 * s, 12 * s, K, 0)
    if sale: billete(x, y + (155 + 50 * sale) * s, .9 * s, 0, None); rect(x - 130 * s, y + 128 * s, 260 * s, 24 * s, '#4f7fd8', 0); line([(x - 130 * s, y + 153 * s), (x + 130 * s, y + 153 * s)], K, 5 * s)
def f0(t, u): cinta_t(t, 600); pareja(lerp(230, 290, u) + 4 * sin(t * 9), 510, 1.7, .06 * sin(t * 5)); [line([(20 + 14 * k, 440 + 50 * k), (80 + 14 * k, 440 + 50 * k)], W_, 7) for k in range(3)]; stag(270, 230, '$40 = $20 ?', VERDE, 38)
def f1(t, u): cajero(330, 420, 1.0); gente(90, 540, .95, t, smile=1, look=.6); tube([(120, 640), (300, 640)], '#259b9e', 40, 5); [tube([(300, 640 + 12 * k), (352, 632 + 16 * k)], SKIN, 16, 4) for k in range(-1, 2)]; stag(330, 306, TX['one'], Y, 22)
def f2(t, u): cinta_t(t, 600); pareja(270, 510, 1.5, .05 * sin(t * 6)); [stxt(*screen(90 + 180 * k, 260 + 14 * sin(t * 8 + k)), 'GO!', 48, Y, 5) for k in range(3)]
def f3(t, u): rect(110, 240, 320, 460, '#23253a', 14, 9); [billete(270, 660 - 24 * k, 1.35, 0, None, VB if k % 2 else '#7ab088') for k in range(14)]; pareja(270, 320, 1.35, 0); [arrow((60 + 420 * k, 470), (104 + 332 * k, 470), Y, 10) for k in range(2)]
def f4(t, u): rect(60, 520, 420, 260, '#23253a', 14, 9); [billete(270, 750 - 24 * k, 1.35, 0, None, VB if k % 2 else '#7ab088') for k in range(8)]; q = e(u); billete(270 + 160 * q, 530 - 40 * q, 1.35, -.12 * q); dot(270, 380, 92, '#e0605a', 8); a = t * 4; line([(270 - 70 * cos(a), 380 - 70 * sin(a)), (270 + 70 * cos(a), 380 + 70 * sin(a))], K, 9); stag(110, 330, '1', VERDE, 48)
def corazon(x, y, s): body([(x, y + 26 * s), (x - 30 * s, y - 4 * s), (x - 16 * s, y - 26 * s), (x, y - 12 * s), (x + 16 * s, y - 26 * s), (x + 30 * s, y - 4 * s)], ROJO, K, 5 * s)
def f5(t, u): pareja(270, 430, 2.2, .04 * sin(t * 5)); [corazon(150 + 120 * k, 280 - 60 * ((t * .7 + k * .3) % 1), 1.1) for k in range(3)]; stag(270, 660, '2', ROJO, 60)
def f6(t, u): 
    cinta_t(t, 700, 0); pareja(70, 640, .6)
    for k in range(3): x = 190 + 130 * k; rect(x - 46, 400, 92, 200, ['#c2394a', '#e9b949', '#4f7fd8'][k], 20, 7); [dot(x + j * 18, 450, 14, W_, 4) for j in (-1, 1)]; [dot(x + j * 18 - 4, 452, 6, K) for j in (-1, 1)]; [line([(x + j * 34, 424), (x + j * 8, 436)], K, 7) for j in (-1, 1)]; stxt(*screen(x, 540), str(k + 1), 60, W_, 4)
def rodillo(x, y, r, a, c='#e0605a', ojos=1):
    dot(x, y, r, c, 8); [line([(x + r * .7 * cos(a + k * pi / 4), y + r * .7 * sin(a + k * pi / 4)), (x + r * .92 * cos(a + k * pi / 4), y + r * .92 * sin(a + k * pi / 4))], K, 8) for k in range(8)]
    if ojos: [(dot(x + j * r * .22, y, r * .15, W_, 4), dot(x + j * r * .22, y + 3, r * .07, K), line([(x + j * r * .4, y - r * .3), (x + j * r * .1, y - r * .18)], K, 7)) for j in (-1, 1)]
def f7(t, u): cinta_t(t, 620); rodillo(300, 380, 120, -t * 5); arrow((440, 300), (400, 240), Y, 11); pareja(lerp(20, 150, u), 560, 1.0); stag(270, 180, TX['g'][0], ROJO, 34)
def f8(t, u): cinta_t(t, 620); x = lerp(230, 440, e((u - .4) / .5)); pareja(x + 4 * sin(t * 40) * (u < .5), 560, 1.1, -.05, 'susto' if u < .5 else 'feliz'); rodillo(300, 380, 120, -t * 9); [golpe(300 + 30 * k, 500, 24, t + k) for k in range(2)] if u < .5 else None
def f9(t, u): cajero(330, 420, 1.0); gente(90, 540, .95, t, smile=1, look=.3); stag(330, 700, TX['up'], VERDE, 52)
def luzp(t, x, dos): rect(170, 180, 200, 80, '#23253a', 14, 7); poly([(200, 260), (340, 260), (400, 700), (140, 700)], col(Y, .5)); rect(140, 700, 260, 40, '#23253a', 8, 7)
def f10(t, u): luzp(t, 270, 1); x = 270; billete(x + 12, 496, 1.1, 0, None, '#4f8f62'); billete(x, 480, 1.1, 0, 'feliz', '#5a9a6c'); stag(270, 600, TX['dark2'], ROJO, 28); stag(90, 180, TX['g'][1], Y, 26)
def f11(t, u): [billete(150 + 240 * (k % 2), 300 + 170 * (k // 2), .95, [.1, -.12, .06, -.08][k], 'triste', '#6f9a62', 1) for k in range(4)]; [dot(120 + 90 * k, 640, 26 - 4 * k, None, 7, '#7a5a34') for k in range(4)]
def f12(t, u): luzp(t, 270, 1); pareja(lerp(230, 470, e(u)), 490, 1.0); stxt(*screen(270, 220), '???', 40, Y, 3)
def f13(t, u): cinta_t(t, 620); pareja(lerp(120, 420, u), 550, 1.2, .05 * sin(t * 8)); [curve((460 + 20 * k, 400), (484 + 20 * k, 440), (460 + 20 * k, 480), Y, 7) for k in range(2)]; gente(90, 300, .6, t, smile=1, look=.8)
def medida(t, n, x=None, traba=0):
    """dos rodillos de acero que se separan n pelos; el brazo largo lo exagera"""
    d = 14 * n; rodillo(200, 660, 84, t * 3 * (not traba), '#aab2c4', 0); rodillo(200, 484 - d, 84, -t * 3 * (not traba), '#aab2c4', 0); a = -.05 - .21 * n; P = (200 + 300 * cos(a), 484 - d + 300 * sin(a)); line([(200, 484 - d), P], K, 32); line([(200, 484 - d), P], Y, 20); dot(200, 484 - d, 18, '#c7ccd6', 6)
    rect(500, 180, 30, 330, '#23253a', 6, 6); [line([(504, 480 - 100 * k), (526, 480 - 100 * k)], [VERDE, VERDE, ROJO, ROJO][k], 9) for k in range(3)]; dot(*P, 15, ROJO, 5)
def f14(t, u): rodillo(270, 330, 120, t * 3, '#aab2c4'); rodillo(270, 584, 120, -t * 3, '#aab2c4', 0); stag(270, 180 - 0, TX['g'][2], A, 34)
def f15(t, u): q = e((u - .2) / .4); d = 12 * q; rodillo(270, 330 - d, 120, -t * 2, '#aab2c4', 0); rodillo(270, 574 + d, 120, t * 2, '#aab2c4', 0); rect(lerp(-300, 0, q), 446, 420, 13, VB, 2, 4); arrow((440, 330), (440, 430), Y, 9); arrow((440, 580), (440, 475), Y, 9); tag(440, 640, TX['hair'], Y, 28)
def f16(t, u): medida(t, .5 + .5 * sin(t * 4))
def f17(t, u): q = e(u / .3) * (1 - e((u - .8) / .15)); medida(t, q); rect(lerp(-260, 200, e(u)), 564, 200, 12, VB, 2, 4); stag(270, 180, TX['hair'] + ' = OK', VERDE, 32)
def f18(t, u): medida(t, 0); pareja(lerp(-40, 50, u), 570, .7)
def f19(t, u): medida(t, 2 * e(u / .25)); rect(-60, 556, 320, 13, VB, 2, 4); rect(-60, 571, 320, 13, '#7ab088', 2, 4); stag(270, 170, TX['hair2'], ROJO, 46)
def f20(t, u): medida(0, 2, traba=1); rect(-60, 556, 320, 13, VB, 2, 4); rect(-60, 571, 320, 13, '#7ab088', 2, 4); sirena(380, 700, 1.0, t); stag(270, 170, TX['stop'], ROJO, 60)
def f21(t, u): pareja(270, 400, 1.6, 0, 'susto'); [stxt(*screen(130 + 280 * k, 600), '?', 90, Y, 5) for k in range(2)]
def cubo(t, n=0): poly([(120, 540), (420, 540), (390, 790), (150, 790)], '#5a3a44', 8); cartel(270, 670, 230, 60, TX['bin'], 28, ROJO, W_)
def f22(t, u): q = e(u / .2); line([(0, 330), (180, 330)], K, 26); line([(180, 330), (180 + 110 * cos(1.2 * q), 330 + 110 * sin(1.2 * q))], K, 30); line([(180, 330), (180 + 110 * cos(1.2 * q), 330 + 110 * sin(1.2 * q))], Y, 18); pareja(lerp(110, 270, e((u - .1) / .3)), lerp(270, 600, e((u - .25) / .5)), .85, 1.0 * e((u - .2) / .4), 'susto'); cubo(t)
def f23(t, u): [billete(150 + 110 * k, 500 - 40 * (k % 2), .8, [.5, -.4, .7][k], 'triste', '#8aa67a', 1) for k in range(3)]; rect(210, 420, 90, 26, col('#e8f0f5', .8), 0, 3); pareja(330, 400, .8, -.3, 'susto'); cubo(t)
def f24(t, u): rect(60, 520, 420, 260, '#23253a', 14, 9); [billete(270, 750 - 24 * k, 1.35, 0, None, VB if k % 2 else '#7ab088') for k in range(7)]; q = e(u); billete(270 + 160 * q, 550 - 40 * q, 1.35, -.12 * q); dot(270, 380, 92, '#e0605a', 8); a = t * 4; line([(270 - 70 * cos(a), 380 - 70 * sin(a)), (270 + 70 * cos(a), 380 + 70 * sin(a))], K, 9)
def f25(t, u): cajero(330 + 3 * sin(t * 30), 420, 1.0, txt=TX['count'] if u < .55 else '...no.'); gente(90, 540, .95, t, look=.6); [curve((120 + 16 * k, 250), (140 + 16 * k, 290), (120 + 16 * k, 330), Y, 6) for k in range(2)]
def f26(t, u): gente(270, 400, 1.5, t, down=.8, eyes=.6); billete(270, 660 + 3 * sin(t * 8), 1.1, .04 * sin(t * 8), None); [dot(190 + 160 * k, 660 + 6 * sin(t * 12 + k), 24, SKIN, 5) for k in range(2)]; stag(430, 560, '1', VERDE, 44)
def f27(t, u): cajero(350, 440, 1.0, tarj=1, txt='BYE!'); gente(lerp(150, -40, e(u)), 520, .95, t, smile=1, step=.8, look=-.7); ring(435, 444, 78, t); [line([(410, 350 + 0 * k), (410, 351)], Y, 2) for k in range(1)]

A_ = '138-banco-caja-fuerte'; M = '57-dentro-maquina'; C = '18-calle-noche-lluvia'
PLANOS = [plano(f0, M, 0, (270, 500, 1.0), (280, 510, 1.18)), plano(f1, C), plano(f2, M), plano(f3, M), plano(f4, M), plano(f5, M), plano(f6, M), plano(f7, M), plano(f8, M), plano(f9, C), plano(f10, M), plano(f11, '132-teatro', .4), plano(f12, M), plano(f13, M), plano(f14, M), plano(f15, M), plano(f16, M), plano(f17, M), plano(f18, M), plano(f19, M),
          plano(f20, M), plano(f21, M), plano(f22, M), plano(f23, M), plano(f24, M), plano(f25, C), plano(f26, C), plano(f27, C)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    for i in (0, 4, 7, 8, 13, 24, 25): note(at(i, .02), 1.0, .014, 95, 105, .6)
    note(at(8, .1), .4, .03, 0, decay=3, noise=3); note(at(9, .4), .2, .03, 988); note(at(9, .5), .4, .03, 1319)
    note(at(19, .15), .2, .06, 500, 900); note(at(20, .02), .3, .08, 160, 60); note(at(22, .1), .12, .07, 900, 300, 8); note(at(22, .7), .2, .06, 130, 70); note(at(27, .4), .9, .025, 700, 350, 2)
