# Escena: la espalda que se pela. Hoy (0-1, 20-22) · la playa (2-7) · la ducha (8-10) · la noche dentro de las células (11-17) · días (18-19)
from base import *
from piezas import *
TX = {'es': dict(hook='¡NO TIRES DE AHÍ!', nub='Nublado', calor='Calor', uv='Lo que quema', manual='MANUAL', h=['Hora 1', 'Hora 6'], dia=['Día 3', 'Día 5'], copia='COPIA', off='APAGAR', seguir='SEGUIR', resp='R.I.P.', esp='¡España!')}[LANG]
ROJA = '#ec6a55'; NUEVA = '#ffc9ac'

def espalda(t, x=230, y=520, m=1.5, c=ROJA, tira=0., cara=0):
    """tú de espaldas: nuca y espalda; tira 0..1 = trozo de piel levantado"""
    tube([(x - 80 * m, y + 60 * m), (x - 108 * m, y + 170 * m)], c, 40 * m, 4); tube([(x + 80 * m, y + 60 * m), (x + 108 * m, y + 170 * m)], c, 40 * m, 4)
    body([(x - 84 * m, y + 40 * m), (x, y + 24 * m), (x + 84 * m, y + 40 * m), (x + 76 * m, y + 150 * m), (x + 60 * m, y + 250 * m), (x - 60 * m, y + 250 * m), (x - 76 * m, y + 150 * m)], c, K, 6)
    line([(x, y + 60 * m), (x, y + 200 * m)], col('#a83a2c', .5), 5); dot(x, y - 34 * m, 74 * m, SKIN, 6)
    for a, b, r in [(-60, -50, 26), (-34, -92, 32), (8, -106, 34), (46, -84, 32), (62, -44, 26), (0, -50, 60), (-30, -20, 34), (32, -20, 34)]: dot(x + a * m, y + b * m, r * m, HAIR)
    if tira:
        body([(x - 10 * m, y + 70 * m), (x + 52 * m, y + 66 * m), (x + 58 * m, y + 160 * m), (x + 10 * m, y + 176 * m)], NUEVA, '#a83a2c', 4)
        a, b = x + (60 + 110 * tira) * m, y + (90 - 60 * tira) * m; w = 7 * sin(t * 4)
        body([(x + 52 * m, y + 66 * m), (a, b - 20 * m + w), (a + 24 * m, b + 26 * m), (a - 4 * m, b + 60 * m - w), (x + 56 * m, y + 158 * m)], '#f7b79b', K, 4)
        return a, b
def hermana(x, y, m, t, **kw):
    for k in (-1, 1): body([(x + k * 84 * m, y - 62 * m), (x + k * 128 * m, y - 70 * m), (x + k * 134 * m, y - 10 * m), (x + k * 112 * m, y + 44 * m), (x + k * 96 * m, y - 10 * m)], '#c9852f', K, 4 * m); dot(x + k * 88 * m, y - 52 * m, 11 * m, ROJO, 3 * m)
    return gente(x, y, m, t, **{**MAMA, 'pelo': '#c9852f', 'coat': '#e9b949', **kw})
def f0(t, u): 
    a, b = espalda(t, 190, 400, 1.55, tira=.55 + .15 * sin(t * 3)); hermana(440, 560, .95, t, smile=1, look=-.6, reachL=(a + 22, b + 20), reach=1)
def f1(t, u): 
    a, b = espalda(t, 170, 430, 1.7, tira=.5); dot(a + 40, b + 30, 36, SKIN, 5); tube([(a + 30, b + 14), (a + 4, b + 6)], SKIN, 20, 4); tube([(a + 60, b + 50), (600, 700)], '#e9b949', 60, 5); golpe(a, b - 30, 26, t)
def toalla(y=640): poly([(20, y), (470, y - 26), (540, y + 80), (40, y + 120)], '#e85d75', 5); [poly([(20 + 100 * k, y - 6 * k), (60 + 100 * k, y - 2 - 6 * k), (90 + 108 * k, y + 116 - 9 * k), (44 + 108 * k, y + 118 - 9 * k)], W_) for k in range(5)]
def tumbado(t, c=SKIN):
    toalla(); body([(150, 600), (300, 580), (420, 590), (430, 650), (300, 668), (150, 656)], c, K, 6); tube([(420, 620), (520, 640)], c, 44, 5); rect(330, 584, 90, 76, '#4f7fd8', 12, 5); dot(110, 610, 62, SKIN, 6)
    for a, b, r in [(-30, -40, 30), (0, -52, 32), (34, -40, 30), (-10, -20, 40)]: dot(110 + a, 610 + b, r, HAIR)
    line([(74, 622), (94, 622)], K, 5); line([(110, 622), (130, 622)], K, 5)
def nubes(t, o=1.):
    for k in range(3): [dot(110 + 170 * k + 34 * j + 10 * sin(t + k), 230 + 26 * (k % 2) - 16 * (j == 1), 40, col('#dfe5ee', o)) for j in range(3)]
def f2(t, u): nubes(t); tumbado(t); line([(300, 520), (330, 500)], W_, 5)
def f3(t, u): nubes(t); gente(200, 540, 1.3, t, smile=1); rect(380, 520, 70, 150, Y, 12, 5); rect(396, 490, 38, 34, W_, 5, 4); line([(340, 480), (490, 700)], ROJO, 14); stag(270, 170, TX['nub'], W_, 26)
def sol(x, y, r, t): [line([(x + (r + 14) * cos(a), y + (r + 14) * sin(a)), (x + (r + 44) * cos(a), y + (r + 44) * sin(a))], Y, 9) for a in [k * pi / 5 + t * .4 for k in range(10)]]; dot(x, y, r, Y, 6)
def f4(t, u):
    sol(270, 250, 74, t); 
    for k in range(5): x = 60 + 38 * k; curve((x, 370), (x + 18 * sin(t * 4), 450), (x, 540), '#ff9f4a', 9)
    for k in range(5): x = 320 + 42 * k; arrow((x, 370), (x, 600), '#a66bff', 9)
    tag(130, 620, TX['calor'], '#ff9f4a', 26); tag(410, 660, TX['uv'], '#c9a2ff', 26)
def f5(t, u):
    sol(270, 210, 56, t); nubes(t, .9)
    for k in range(8): x = 40 + 66 * k; y = 290 + ((t * 340 + 90 * k) % 380); line([(x, 280), (x, 640)], col('#a66bff', .35), 6); line([(x, y), (x, y + 50)], '#c9a2ff', 9)
    tumbado(t)
def libro(x, y, s, rot=0., abre=1.):
    poly([(x, y - 60 * s), (x - 96 * s, y - 80 * s), (x - 96 * s, y + 60 * s), (x, y + 80 * s)], W_, 6 * s); poly([(x, y - 60 * s), (x + 96 * s, y - 80 * s), (x + 96 * s, y + 60 * s), (x, y + 80 * s)], W_, 6 * s)
    for j in range(5):
        for k in (-1, 1): 
            if rot * 10 > (j * 2 + (k > 0)): line([(x + k * 20 * s, y + (-40 + 22 * j) * s), (x + k * 34 * s, y + (-28 + 22 * j) * s), (x + k * 52 * s, y + (-48 + 22 * j) * s), (x + k * 82 * s, y + (-34 + 22 * j) * s)], ROJO, 6 * s)
            else: line([(x + k * 16 * s, y + (-38 + 22 * j) * s), (x + k * 82 * s, y + (-50 + 22 * j) * s)], '#8fa0c4', 5 * s)
def f6(t, u):
    celula(270, 470, 220, t * .3, '#ffb99a', ojos=0); libro(270, 480, 1.35, e(u))
    for k in range(5): y = 150 + ((t * 500 + 120 * k) % 330); line([(110 + 80 * k, y), (110 + 80 * k, y + 60)], '#c9a2ff', 10)
    if u > .2: golpe(330, 440, 30 + 10 * sin(t * 20), t, '#c9a2ff')
def f7(t, u): nubes(t); tumbado(t, tuple(round(v) for v in mix((255, 167, 114), (246, 140, 104), u))); reloj(440, 380, 56, 1); zzz(150, 520, t); stag(270, 170, TX['h'][0], Y, 28)
def f8(t, u):
    rect(210, 130, 120, 30, '#b9c2cc', 12, 5); gente(270, 470, 1.5, t, piel='#f0826a', coat=ROJA, scare=1)
    for k in range(18): gota(170 + 12 * k, 180 + ((t * 420 + 71 * k) % 420), 7)
    stag(430, 250, TX['h'][1], ROJO, 26); golpe(130, 640, 40, t, ROJO)
def f9(t, u):
    piel(250, t); rect(-60, 250, 700, 210, col('#e0392f', .25 + .3 * e(u)), 0)
    for k in range(10): x = (k * 90 + t * 240) % 700 - 80; oval(x, 550 + 22 * sin(k), 34, 21, SANGRE, 4)
    for k in range(4): arrow((90 + 120 * k, 520), (90 + 120 * k, 400 - 20 * sin(t * 5)), ROJO, 11)
def f10(t, u): 
    espalda(t, 230, 420, 1.6); q = e(u / .35); d = u > .5
    if d: oval(270, 620, 26, 32, '#ffe6d8')
    x, y = mix((420, 700), (276, 640), q if not d else 1 - e((u - .5) / .3)); tube([(600, 860), (x + 60, y + 46)], '#e9b949', 56, 5); dot(x + 44, y + 32, 34, SKIN, 5); tube([(x + 34, y + 20), (x, y)], SKIN, 24, 4)
def noche(t, n=0, cara='normal'):
    for k in range(12): x, y = 70 + 135 * (k % 4), 300 + 150 * (k // 4) + 20 * (k % 2); celula(x, y, 60, t, '#8a6f8f' if k < n else '#ffb99a', 'dormida' if k < n else cara, k)
def f11(t, u): rect(-60, 560, 700, 500, '#39406b', 40, 6); espalda(t, 270, 470, 1.2); zzz(330, 330, t); ring(270, 640, 110, t)
def f12(t, u): celula(270, 400, 170, t, '#ffb99a', 'susto'); libro(270, 660, .95, .6)
def f13(t, u):
    if u < .45: celula(270, 330, 110, t, '#ffb99a'); libro(270, 590, 1.1, .1); stxt(*screen(430, 480), '✓', 80, VERDE, 4) if 0 else line([(400, 480), (430, 512), (486, 440)], VERDE, 16)
    else:
        celula(270, 330, 110, t, '#ffb99a', 'susto'); libro(270, 540, .9, .7); rect(50, 680, 200, 70, VERDE, 18, 5); rect(290, 680, 200, 70, '#8b93a8', 18, 5); stxt(*screen(150, 715), TX['seguir'], 28, K, 0); stxt(*screen(390, 715), TX['off'], 28, K, 0)
def f14(t, u):
    n = [1, 2, 4, 8, 12][min(4, int(u * 5.5))]
    for k in range(n): celula(110 + 106 * (k % 4), 330 + 150 * (k // 4), 56, t, '#e58ac0', 'enfado', k); libro(110 + 106 * (k % 4), 392 + 150 * (k // 4), .28, .8)
def f15(t, u):
    for k in range(int(12 + 26 * u)): a = k * 2.4; r = 26 * math.sqrt(k); celula(270 + r * cos(a), 460 + r * sin(a), 40, t, '#b33a6b', 'enfado', k, ojos=k % 3 == 0)
def f16(t, u): celula(270, 400, 160, t * (1 - u), '#ffb99a' if u < .5 else '#8a6f8f', 'normal' if u < .5 else 'dormida'); rect(170, 640, 200, 90, '#8b93a8', 18, 6); stxt(*screen(270, 685), TX['off'], 34, K, 0); dot(270 + 70 * (1 - e(u / .4)), 760 - 40 * e(u / .4), 26, SKIN, 5)
def f17(t, u): noche(t, int(12 * e(u) + 1))
def capas(t, suelta=0.):
    rect(-60, 520, 700, 500, '#ef9a7d', 0); [celula(20 + 84 * k, 580, 44, t, NUEVA, 'normal', k) for k in range(7)]
    for k in range(7): y = 470 - 150 * suelta * max(0, k - 2) / 4 + 6 * sin(t * 3 + k) * suelta; celula(20 + 84 * k + 20 * suelta, y, 46, 0, '#8a6f8f', 'dormida', k)
def f18(t, u): capas(t); stag(270, 190, TX['dia'][0], Y, 32)
def f19(t, u): capas(t, e(u)); stag(270, 190, TX['dia'][1], Y, 32)
def f20(t, u):
    noche(0, 12); poly([(60, 640), (480, 640), (480, 700), (60, 700)], '#7a2f4a', 5) if 0 else None
    for k in range(5): x = 60 + 105 * k; line([(x, 780), (x + 10, 730)], VERDE, 6); dot(x + 10, 724, 18, ['#e85d75', Y, W_][k % 3], 4); dot(x + 10, 724, 7, GOLD)
def mapa(x, y, s): body([(x + a * s, y + b * s) for a, b in [(-118, -72), (-60, -84), (10, -78), (60, -66), (130, -52), (108, -14), (76, 14), (72, 50), (40, 78), (-10, 86), (-46, 98), (-70, 78), (-104, 64), (-98, 10), (-110, -34)]], '#f7b79b', K, 6); dot(x + 128 * s, y + 20 * s, 10 * s, '#f7b79b', 4); dot(x + 150 * s, y + 8 * s, 7 * s, '#f7b79b', 4)
def f21(t, u):
    q = e(u / .7); hermana(270, 560, 1.3, t, scare=.0, smile=1, look=0); mapa(270, lerp(520, 270, q), .6 + .5 * q)
    tube([(200, 700), (180, lerp(560, 340, q))], '#e9b949', 40, 4); dot(180, lerp(560, 340, q), 24, SKIN, 4)
def f22(t, u):
    sol(270, 260, 40, t) if 0 else dot(270, 330, 210, col('#fff3c4', .5)); mapa(270, 330, 1.35); hermana(150, 640, .9, t, smile=1, look=.6); espalda(t, 420, 640, .6, tira=0); bocadillo(300, 540, TX['esp'], 30, (-1, 1)) if u > .3 else None

PL = '30-playa-dia'; PI = '49-interior-piel'; CE = '253-interior-celula'; DO = '04-dormitorio-manana'
PLANOS = [plano(f0, DO, .1, (270, 480, 1.0), (300, 480, 1.15)), plano(f1, DO, .1), plano(f2, PL, .15), plano(f3, PL, .15), plano(f4, PL, .45), plano(f5, PL, .25), plano(f6, CE, .1), plano(f7, PL, .15), plano(f8, '74-ducha', .1), plano(f9, PI, .1),
          plano(f10, DO, .1), plano(f11, '03-dormitorio-noche', .1), plano(f12, CE, .1), plano(f13, CE, .1), plano(f14, CE, .1), plano(f15, CE, .2, (270, 480, 1.0), (270, 480, 1.35)), plano(f16, CE, .1), plano(f17, CE, .3), plano(f18, PI, .1), plano(f19, PI, .1),
          plano(f20, '31-playa-atardecer', .3), plano(f21, DO, .1), plano(f22, DO, .1)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(at(0, .05), .9, .014, 0, decay=2, noise=6); note(at(2, 0), 2.2, .008, 0, decay=1, noise=50)
    for k in range(4): note(at(6, .2 + .18 * k), .1, .03, 1400, 700, 8)
    note(at(8, .1), 1.5, .014, 0, decay=1, noise=10); note(at(8, .5), .4, .03, 600, 1000)
    for k in range(5): note(at(14, .05 + .18 * k), .15, .03, 300 + 90 * k)
    note(at(16, .4), .5, .04, 300, 60, 3)
    for k in range(8): note(at(17, .1 + .1 * k), .16, .02, 260 - 12 * k, 120)
    note(at(21, .1), .8, .016, 0, decay=2, noise=5); note(at(22, .3), .3, .02, 880); note(at(22, .42), .4, .02, 1175)
