# Escena: la llave y la vejiga. El felpudo (0-1, 8, 10-12) · por dentro (2-7, 9) · el pasillo (12-13)
from base import *
from piezas import *
TX = {'es': dict(hook='¡AHORA NO, AHORA NO!', igual='Igual de llena', ocup='¡Ocupado!', x='x 1.000')}[LANG]

def llave(x, y, s, a=0., c=GOLD):
    R = lambda p, q: (x + s * (p * cos(a) - q * sin(a)), y + s * (p * sin(a) + q * cos(a)))
    line([R(0, 0), R(110, 0)], K, 26 * s); line([R(0, 0), R(110, 0)], c, 16 * s); [line([R(p, 6), R(p, 28)], c, 12 * s) for p in (78, 102)]; dot(*R(-18, 0), 34 * s, c, 5 * s); dot(*R(-18, 0), 13 * s, K)
def vejiga(x, y, s, t, ll=.75, cara='normal', prieta=0.):
    w = 1 - .22 * prieta * abs(sin(t * 7)); body([(x - 120 * s * w, y - 60 * s), (x - 60 * s, y - 130 * s * w), (x + 60 * s, y - 130 * s * w), (x + 120 * s * w, y - 60 * s), (x + 90 * s * w, y + 70 * s), (x + 26 * s, y + 130 * s), (x - 26 * s, y + 130 * s), (x - 90 * s * w, y + 70 * s)], '#f0a08c', K, 7 * s)
    top = y + (80 - 170 * ll) * s; body([(x - 92 * s * w, top), (x, top + 8 * sin(t * 4)), (x + 92 * s * w, top), (x + 74 * s * w, y + 62 * s), (x, y + 106 * s), (x - 74 * s * w, y + 62 * s)], '#ffe07a', '#d9ae3a', 4)
    tube([(x, y + 130 * s), (x, y + 200 * s)], '#d9737a', 30 * s, 5 * s)
    for k in (-1, 1): dot(x + k * 34 * s, y - 20 * s, 17 * s, W_, 4 * s); dot(x + k * 34 * s, y - 16 * s, 8 * s, K)
    if cara == 'susto': oval(x, y + 30 * s, 13 * s, 18 * s, K)
    else: curve((x - 22 * s, y + 20 * s), (x, y + 38 * s), (x + 22 * s, y + 20 * s), K, 6 * s)
def puertag(t): puerta(290, 130, 220, 560); rect(60, 690, 420, 40, '#8a5a34', 6, 4)
def yo(t, x=170, y=420, m=1.25, **kw): a = 8 * sin(t * 12); return gente(x + a, y, m, t, cross=1, shake=1, **{'grimace': .8, **kw})
def f0(t, u): puertag(t); yo(t, scare=0, reachL=None); llave(320 + 5 * sin(t * 30), 440, .8, 0); [gota(170 + 40 * k, 690 + 40 * ((t * 1.2 + k * .5) % 1), 8, '#ffe07a') for k in range(2)]
def f1(t, u): rect(-60, -60, 700, 1100, '#a86b3c', 0); dot(400, 440, 110, GOLD, 8); rect(384, 400, 32, 90, K, 12); llave(150 + 60 * e(u / .3) - 6 * abs(sin(t * 16)), 440, 1.3, 0, '#c7ccd6'); golpe(330, 380, 40, t, ROJO); line([(110, 560), (250, 700)], ROJO, 18); line([(250, 560), (110, 700)], ROJO, 18)
def f2(t, u): gente(270, 470, 1.4, t, smile=1)
def f3(t, u): vejiga(270, 450, 1.5, t); [line([(60, 420), (110, 420)], Y, 8)]; stag(270, 170, TX['igual'], Y, 30)
def f4(t, u): puerta(130, 150, 280, 580); golpe(270, 440, 0.1, t); ring(270, 440, 180, t)
ICO = [lambda x, y, t: llave(x - 10, y, .5, 0), lambda x, y, t: (rect(x - 40, y - 34, 80, 68, '#c99a5b', 4, 4), line([(x - 40, y + 34), (x - 10, y - 8), (x + 10, y - 8), (x + 40, y + 34)], K, 4)), lambda x, y, t: (oval(x, y + 6, 34, 20, W_, 5), rect(x - 30, y - 46, 60, 34, W_, 6, 5)), lambda x, y, t: (dot(x, y, 34, SKIN, 5), curve((x - 16, y + 6), (x, y + 24), (x + 16, y + 6), K, 5), line([(x - 18, y - 8), (x - 6, y - 8)], K, 5), line([(x + 6, y - 8), (x + 18, y - 8)], K, 5))]
def cadena(t, u, y=330, n=4):
    for k in range(n):
        x = 80 + 126 * k
        if u * 4.6 > k: rect(x - 54, y - 60, 108, 120, '#f1dfb0', 12, 5); ICO[k](x, y, t); (arrow((x + 52, y + 84), (x + 78, y + 84), Y, 7) if k < 3 else None)
def f5(t, u): cadena(t, u, 300); celula(270, 610, 120, t, ROSA)
def f6(t, u): [cadena(t, 1, 240 + 150 * j) for j in range(1 + min(3, int(u * 5)))]; stag(270, 770, TX['x'], Y, 30)
def f7(t, u): celula(270, 260, 110, t, ROSA, 'normal' if u < .4 else 'enfado'); llave(80, 420, .7, .2 * sin(t * 20)); [curve((120 + 24 * k, 360), (140 + 24 * k, 390), (120 + 24 * k, 420), Y, 6) for k in range(2)]; vejiga(300, 610, .75, t, cara='susto' if u > .4 else 'normal', prieta=u > .4); (bolt((270, 370), (296, 500), t, Y, 6) if u > .4 else None)
def f8(t, u):
    x, y = 300, 560; body([(170, 520), (330, 500), (430, 540), (430, 640), (180, 640)], '#b98a5a', K, 6); [tube([(x0, 630), (x0, 730)], '#b98a5a', 30, 5) for x0 in (200, 250, 370, 410)]; dot(150, 440, 84, '#b98a5a', 6); [body([(150 + k * 60, 390), (150 + k * 104, 400), (150 + k * 100, 500), (150 + k * 70, 470)], '#7a5434', K, 5) for k in (-1, 1)]
    dot(120, 430, 12, K); dot(176, 430, 12, K); oval(148, 468, 20, 14, K); [gota(140 + 14 * k, 520 + 90 * ((t * .8 + k * .4) % 1), 10) for k in range(3)]; curve((430, 540), (500, 500 + 20 * sin(t * 9)), (490, 440), '#b98a5a', 18)
    a = .4 * sin(t * 9); bx, by = 400, 250; body([(bx - 60, by + 50), (bx - 34, by - 40), (bx, by - 60), (bx + 34, by - 40), (bx + 60, by + 50)], Y, K, 6); dot(bx + 50 * a, by + 62, 15, GOLD, 4); oval(360, 700, 60, 18, '#8fd3ff', 5)
def f9(t, u): gente(270, 440, 1.7, t, scare=.4); [body([(270 + k * 100, 370), (270 + k * 176, 390), (270 + k * 170, 540), (270 + k * 130, 500)], '#7a5434', K, 6) for k in (-1, 1)]; llave(230, 690, .8, .25 * sin(t * 9))
def f10(t, u): puertag(t); yo(t); llave(320 + 6 * sin(t * 30), 440, .8, 0, '#8fd0c8'); golpe(410, 380, 34, t, ROJO)
def f11(t, u):
    puerta(290, 130, 220, 560, e((u - .7) / .25)); yo(t, scare=1 if u > .7 else 0, eyes=0 if u < .5 else 1)
    if u < .75: llave(330, 440, .8, 1.5 * e((u - .5) / .2))
def f12(t, u): [line([(0, 200 + 90 * k), (130 + 40 * sin(k), 200 + 90 * k)], col(W_, .7), 7) for k in range(7)]; gente(lerp(120, 400, u), 460, 1.25, t * 1.6, step=1.6, scare=1, look=.8)
def f13(t, u): puerta(60, 110, 420, 640, c='#dfe5ee'); dot(400, 500, 20, ROJO, 5); gente(270, 620, .8, t, scare=1, cross=1, shake=1); (bocadillo(270, 330, TX['ocup'], 44, (0, -1)) if u > .25 else None)

P = '09-pasillo-puerta'; V = '251-interior-rinon'
PLANOS = [plano(f0, P, .2, (250, 480, 1.0), (250, 470, 1.15)), plano(f1), plano(f2, '27-ascensor'), plano(f3, V, .1), plano(f4, P, .3), plano(f5, '242-interior-cerebro', .1), plano(f6, '242-interior-cerebro', .1), plano(f7, V, .1), plano(f8, '83-laboratorio-fisica', .1), plano(f9, P, .2),
          plano(f10, P, .2), plano(f11, P, .2), plano(f12, '75-pasillo-noche', .1), plano(f13, '75-pasillo-noche', .2)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    for i in (0, 1, 7, 10):
        for k in range(5): note(at(i, .1 + .09 * k), .05, .03, 2400 + 300 * (k % 3), 1800, 8)
    note(at(7, .42), .4, .03, 200, 500); note(at(8, .1), .9, .03, 1175, decay=4); note(at(11, .55), .1, .05, 500, 200, 9)
    for k in range(6): note(at(12, .08 + .14 * k), .07, .04, 140, 80, 8)
