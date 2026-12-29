# Escena corta: el tapón que no se deja. Tú contra el bote (0-2, 10-11) · los dos tapones (3-5) · la prueba con niños (6-9)
from base import *
from piezas import *
TX = {'en': dict(hook='OPEN! PLEASE!', hat='just a hat', outer='Outside', inner='Real one', push='PUSH', turn='TURN', t='5:00', trash='FAIL', foil='PULL HERE')}[LANG]

def bote(x, y, s, t, giro=0., baja=0., tapa=1, ab=0.):
    rect(x - 80 * s, y - 60 * s, 160 * s, 250 * s, '#e58a2e', 22 * s, 7 * s); rect(x - 80 * s, y, 160 * s, 110 * s, W_, 0, 5 * s); [dot(x + k * 26 * s, y + 40 * s, 10 * s, K) for k in (-1, 1)]; curve((x - 22 * s, y + 66 * s), (x, y + 86 * s), (x + 22 * s, y + 66 * s), K, 6 * s)
    if tapa: tapon(x, y - (96 + 90 * ab) * s + baja * 12 * s, s, giro)
def tapon(x, y, s, giro=0., c='#f4f6fb', w=94):
    rect(x - w * s, y - 42 * s, 2 * w * s, 84 * s, c, 12 * s, 7 * s)
    for k in range(12): a = (k / 12 + giro) % 1; q = -cos(a * pi); line([(x + q * (w - 8) * s, y - 32 * s), (x + q * (w - 8) * s, y + 32 * s)], '#9aa6c0', 5 * s)
def nene(x, y, m, t, **k): return gente(x, y, m, t, **{**dict(pelo='#c9852f', coat='#7cd992', piel='#ffbf98'), **k})
def f0(t, u): j = 6 * sin(t * 30); gente(230, 380, 1.5, t, grimace=1, eyes=.5, look=.2); bote(360, 640, .95, t, t * 1.2); tube([(260, 700), (290 + j, 560)], '#259b9e', 40, 5); dot(300 + j, 552, 30, SKIN, 5); dot(436 - j, 556, 30, SKIN, 5); [golpe(120, 230, 34, t, ROJO)]
def f1(t, u): gente(230, 430, 1.7, t, eyes=.35, grimace=.3); [golpe(110 + 240 * k, 290, 34 + 14 * abs(sin(t * 6 + k)), t + k, ROJO) for k in range(2)]; bote(420, 660, .7, t)
def f2(t, u): bote(270, 470, 1.7, t, t * 1.4); k = int(t * 5) % 3; [stxt(*screen(100 + 160 * j, 200 + 20 * (j % 2)), 'click', 40, Y if j == k else '#7b88b0', 4) for j in range(3)]; a = t * 4; curve((110, 330), (270, 390), (430, 330), Y, 9); poly([(430, 306), (462, 328), (426, 352)], Y)
def f3(t, u): bote(270, 600, 1.2, t, 0, tapa=0); tapon(270, 500, 1.0, 0, '#8fc6e8', 78); q = 30 * abs(sin(t * 3)); tapon(270, 330 - q, 1.35, t * .8); rect(180, 200 - q, 180, 80, ROJO, 8, 7); rect(130, 272 - q, 280, 20, ROJO, 8, 7); stag(270, 760, TX['hat'], Y, 34)
def corte(t, baja, giro, junto):
    x = 270; rect(x - 110, 470, 220, 400, '#e58a2e', 14, 8); [line([(x - 118, 500 + 34 * k), (x + 118, 488 + 34 * k)], '#b8681c', 9) for k in range(3)]
    rect(x - 150, 380, 300, 200, '#8fc6e8', 14, 8); rect(x - 112, 420, 224, 170, '#1d2a4a', 6, 0); g2 = giro if junto else 0
    [rect(x - 140 + ((k * 56 + g2 * 280) % 260), 346, 30, 40, '#8fc6e8', 4, 6) for k in range(5)]
    y = 230 + baja * 62; body([(x - 200, y), (x + 200, y), (x + 200, y + 330), (x + 172, y + 330), (x + 172, y + 40), (x - 172, y + 40), (x - 172, y + 330), (x - 200, y + 330)], '#f4f6fb', K, 7) if 0 else (rect(x - 200, y, 400, 44, '#f4f6fb', 10, 7), rect(x - 200, y, 34, 330, '#f4f6fb', 8, 7), rect(x + 166, y, 34, 330, '#f4f6fb', 8, 7))
    [rect(x - 112 + ((k * 56 + giro * 280) % 260) - 0, y + 40, 24, 34, '#e0392f', 4, 6) for k in range(5)]
def f4(t, u): corte(t, 0, (t * .35) % 1, 0); tag(120, 190, TX['outer'], W_, 28); tag(270, 640, TX['inner'], '#8fc6e8', 28)
def f5(t, u): q = e(u / .3); g = max(0, u - .4) * .8; corte(t, q, g, 1); [arrow((90 + 360 * k, 110), (90 + 360 * k, 210), ROJO, 13) for k in range(2)] if u < .45 else None; stag(270, 700, TX['push'] if u < .4 else TX['push'] + ' + ' + TX['turn'], Y, 38)
def f6(t, u): nene(270, 400, 1.45, t, scare=.4, look=.4 * sin(t * 5)); bote(270, 720, .55, t, t); [stag(120 + 300 * k, 200, [TX['push'], TX['turn']][k], [ROJO, VERDE][k], 34) for k in range(2)]
def f7(t, u): [(nene(100 + 170 * (k % 3), 330 + 220 * (k // 3), .75, t + k, smile=k % 2, scare=.5 * (k % 2 == 0), pelo=['#c9852f', '#34223a', '#7a3b22', '#20242e', '#e0b050', '#5a3a22'][k], coat=['#7cd992', '#e85d75', '#8fc6e8', '#e9b949', '#b7a3e8', '#ff9f6b'][k]), bote(100 + 170 * (k % 3), 330 + 220 * (k // 3) + 116, .3, t, t + k)) for k in range(6)]; reloj(270, 190, 64, 5 + u * 2)
def f8(t, u): 
    nene(270, 390, 1.6, t, eyes=0, grimace=1); j = 5 * sin(t * 26); bote(270 + j, 590, .75, t, 0); rect(206 + j, 470, 130, 22, W_, 5, 5); [line([(222 + j + 18 * k, 470), (222 + j + 18 * k, 492)], K, 3) for k in range(6)]; stag(430, 210, TX['t'], Y, 36)
def f9(t, u): poly([(150, 480), (390, 480), (360, 780), (180, 780)], '#6b7488', 8); [line([(200 + 46 * k, 500), (206 + 42 * k, 760)], K, 6) for k in range(4)]; q = e(u / .5); tapon(270, lerp(200, 520, q), .8, u * 2) if q < .95 else None; stag(270, 330, TX['trash'], ROJO, 50) if u > .5 else None; [nene(90 + 360 * k, 330, .7, t + k, smile=1) for k in range(2)]
def f10(t, u): q = e((u - .35) / .3); gente(200, 400, 1.4, t, smile=1, scare=0); bote(370, 650, 1.0, t, u, ab=q); [golpe(370, 500, 60, t)] if q > .7 else None
def f11(t, u): 
    s = 1.7; x, y = 270, 520; rect(x - 80 * s, y, 160 * s, 300 * s, '#e58a2e', 22 * s, 9); oval(x, y, 84 * s, 34 * s, '#dfe5ee', 9); oval(x, y, 66 * s, 24 * s, '#f6f9ff', 4); [line([(x - 90 + 44 * k, y - 16), (x - 70 + 44 * k, y + 18)], '#aab6cc', 5) for k in range(5)]; poly([(x + 110, y - 30), (x + 138, y - 46), (x + 144, y - 20)], '#dfe5ee', 5); gente(270, 260, 1.0, t, eyes=.55, down=1); stag(410, 400, TX['foil'], ROJO, 20) if u > .3 else None

B = '73-bano-noche'; M = '57-dentro-maquina'; C = '61-cuarto-infantil'
PLANOS = [plano(f0, B, .1, (270, 480, 1.0), (300, 500, 1.15)), plano(f1, B, .2), plano(f2, B, .4), plano(f3, M, .1), plano(f4, M, .1), plano(f5, M, .1), plano(f6, C), plano(f7, C), plano(f8, C), plano(f9, C, .1), plano(f10, B, .1), plano(f11, B, .2, (270, 480, 1.0), (270, 520, 1.25))]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    for i, n in ((0, 5), (2, 9), (6, 4)):
        for k in range(n): note(at(i, .06 + .09 * k), .05, .06, 1900 + 200 * (k % 2), 1300, 9)
    note(at(1, .1), .3, .06, 90, 60, 5); note(at(1, .5), .3, .06, 90, 60, 5); note(at(5, .28), .1, .08, 700, 300, 9); note(at(8, .1), .5, .02, 0, decay=2, noise=3); note(at(9, .5), .25, .07, 300, 100)
    note(at(10, .6), .12, .08, 500, 1300, 8); note(at(11, .35), .5, .04, 400, 180, 3)
