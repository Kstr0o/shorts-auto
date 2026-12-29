# Escena: la astilla. Con mamá (0-2, 7, 20-22) · dentro del dedo (3-6, 8-17, 19) · diez años (18)
from base import *
from piezas import *
TX = {'es': dict(hook='¡YA ESTÁ FUERA!', sale='Ya ha salido...', h=['Hora 3', 'Día 3'], plan='PLAN B: EMPUJAR', enc='PLAN C: ENCERRARLA', aguja='¿Traigo la aguja?', anos='años', yo='Fuera: un puntito')}[LANG]
MAD = '#a86b3c'

def aguja(x, y, s=1., a=-.6): dx, dy = cos(a) * 90 * s, sin(a) * 90 * s; line([(x - dx, y - dy), (x + dx, y + dy)], K, 13 * s); line([(x - dx, y - dy), (x + dx, y + dy)], '#dfe5ee', 7 * s); dot(x + dx * .9, y + dy * .9, 4 * s, K)
def astilla(x, y, s=1., a=-1.2):
    P = [(-120, -10), (-60, -22), (40, -24), (110, -16), (130, 2), (96, 20), (0, 24), (-70, 16)]
    q = [(x + s * (p * cos(a) - r * sin(a)), y + s * (p * sin(a) + r * cos(a))) for p, r in P]; poly(q, MAD, 6 * s)
    for j in (-8, 6): line([(x + s * (-80 * cos(a) - j * sin(a)), y + s * (-80 * sin(a) + j * cos(a))), (x + s * (90 * cos(a) - j * sin(a)), y + s * (90 * sin(a) + j * cos(a)))], '#7a4a24', 4 * s)
def f0(t, u):
    gente(390, 330, 1.15, t, look=-.6, smile=1, **MAMA); aguja(262, 420 + 6 * sin(t * 3), 1.2, -.2); dot(300, 440, 24, SKIN, 4); tube([(340, 440), (306, 440)], '#b8557a', 34, 4)
    gente(150, 610, 1.05, t, scare=.6, look=.5); tube([(60, 960), (60, 560)], SKIN, 84, 6); oval(60, 556, 26, 34, '#ffd9c4', 4); astilla(78, 640, .42, -.9); golpe(118, 650, 24, t, ROJO)
def f1(t, u):
    gente(390, 330, 1.1, t, look=-.6, **MAMA); gente(180, 560, 1.2, t, smile=1, look=.4, lap=0); dot(98, 758, 22, ROJO, 4); bocadillo(180, 350, TX['sale'], 28)
def f2(t, u):
    if u < .5: gente(270, 440, 1.6, t, smile=1, **MAMA)
    else: gente(270, 440, 1.6, t, scare=.3); celula(270, 660, 74, t, '#b7a3e8', 'enfado')
def dentro(t, gris=0):
    piel(210, t); astilla(270, 420, 1.0)
CC = ['#b7a3e8', '#8fd0c8', '#f0b67a']
def f3(t, u):
    dentro(t); stag(270, 160, TX['h'][0], Y, 26)
    for k in range(7): x = lerp(-80 if k % 2 else 620, 270 + 150 * cos(k * .9 + 1), e(u * 1.3 - .05 * k)); celula(x, 430 + 160 * sin(k * 1.7), 40, t, CC[0], 'normal', k)
def bicho(x, y, s, t, c=VERDE):
    oval(x, y, 26 * s, 15 * s, c, 3); [line([(x + (-16 + 11 * k) * s, y + 12 * s), (x + (-20 + 11 * k) * s + 4 * sin(t * 12 + k), y + 24 * s)], K, 3) for k in range(4)]; dot(x - 10 * s, y - 3 * s, 4 * s, K); dot(x + 4 * s, y - 3 * s, 4 * s, K)
def f4(t, u):
    dentro(t)
    for k in range(4):
        x, y = [(120, 380), (420, 370), (130, 590), (420, 600)][k]; celula(x, y, 58 + 8 * abs(sin(t * 7 + k)), t, CC[0], 'normal', k)
        if u * 5 < k + 1: bicho(x + (70 if x < 270 else -70), y, 1.0, t)
def f5(t, u):
    piel(210, t); astilla(300, 440, 1.6, -.5); celula(130, 560, 88, t, CC[0], 'esfuerzo'); golpe(212, 520, 40 * abs(sin(t * 7)) + 6, t, W_)
    for k in range(3): poly([(190 + 26 * k, 640 + 80 * u), (206 + 26 * k, 640 + 80 * u), (198 + 26 * k, 662 + 80 * u)], W_, 3)
def dedoh(t, k=1., y=230, rojo=1):
    c = tuple(round(v) for v in mix((255, 167, 114), (236, 96, 80), rojo * k)); w = 170 * (1 + .25 * k * (1 + .12 * sin(t * 8))); dedo(270, y, w, 760, c); dot(270 + 34, y + 190, 9, MAD, 3)
def f6(t, u): 
    dedoh(t, e(u / .5))
    for k in range(3): dot(300, 420, 60 + 60 * ((t * 1.3 + k / 3) % 1) * 2, None, 6, col(ROJO, 1 - (t * 1.3 + k / 3) % 1))
def f7(t, u):
    gente(400, 380, 1.05, t, look=-.7, grimace=.2, **MAMA); gente(150, 460, 1.15, t, look=0, smile=1, reachL=(76, 610), reach=1); line([(60, 600), (110, 560)], '#dfe5ee', 8); rect(-60, 660, 700, 400, '#a86b3c', 0, 6); oval(150, 690, 90, 24, W_, 5); oval(400, 690, 90, 24, W_, 5); dot(230, 700, 17, ROJO, 4)
def pus(t, n): 
    for k in range(n): celula(270 + (60 + 34 * (k % 3)) * cos(k * 2.4), 440 + (110 + 26 * (k % 3)) * sin(k * 2.4), 28, 0, '#e8e2a0', 'dormida', k)
def f8(t, u): dentro(t); stag(270, 160, TX['h'][1], Y, 26); celula(110, 560, 60, t, CC[0], 'enfado'); celula(440, 540, 60, t, CC[1], 'enfado', 3); stxt(*screen(270, 700), TX['plan'], 34, Y, 4)
def f9(t, u): 
    dentro(t); pus(t, int(5 + 20 * e(u / .7)))
    for k in (-1, 0, 1): arrow((270 + 80 * k, 720), (270 + 80 * k, 600 - 30 * u), Y, 12)
def f10(t, u):
    y = lerp(420, 60, e(u / .8)); piel(210, t); body([(200, 214), (230, 180), (310, 180), (340, 214), (320, 560), (220, 560)], '#e8e2a0', '#b0a558', 5); astilla(270, y, .9, -1.5)
def f11(t, u): 
    piel(120, t); q = 610 + 10 * sin(t * 4); astilla(270, q, .8); arrow((450, 190), (450, 600), Y, 12); pus(t, 0)
    [celula(170 + 100 * k, 500, 26, 0, '#e8e2a0', 'dormida', k) for k in range(3)]
def fusion(t, q):
    if q < .98: 
        for k in range(6): a = k * pi / 3 + t * .3; celula(270 + 170 * (1 - q) * cos(a), 460 + 170 * (1 - q) * sin(a), 62, t, CC[k % 3], 'susto' if q < .3 else 'normal', k)
def f12(t, u): 
    for k in range(6): a = k * pi / 3 + t * .3; celula(270 + 170 * cos(a), 460 + 170 * sin(a), 62, t, CC[k % 3], 'susto', k)
    stxt(*screen(270, 460), '?!', 70, Y, 4)
def giga(x, y, r, t, cara='normal'):
    celula(x, y, r, t, '#a58be0', cara)
    for k in range(9): a = pi * (.95 + .14 * k) ; oval(x + r * .78 * cos(a), y + r * .78 * sin(a), r * .09, r * .12, '#5d3fa8', 3)
def f13(t, u): 
    q = e(u / .55); fusion(t, q)
    if q > .7: giga(270, 460, lerp(70, 200, e((u - .4) / .4)), t)
def f14(t, u): giga(270, 460, 210, t, 'esfuerzo'); astilla(270, 610, .95, -.05); [oval(270 + k * 130, 610, 46, 34, '#a58be0', 6) for k in (-1, 1)]; golpe(270, 700, 28 * abs(sin(t * 9)), t, ROJO)
def ladrillos(x, y, r, f):
    n = 18
    for j in range(2):
        for k in range(int(n * clamp(f * 2 - j))): a = 2 * pi * (k + .5 * j) / n - pi / 2; q = r + 34 * j; X, Yy = x + q * cos(a), y + q * sin(a); poly([(X + 27 * cos(a + b), Yy + 27 * sin(a + b)) for b in (.6, pi - .6, pi + .6, -.6)], '#e8b48a' if (k + j) % 2 else '#d99a6c', 4)
def f15(t, u): astilla(270, 450, .8); ladrillos(270, 450, 160, .25 * e(u)); celula(80, 660, 54, t, CC[0], 'normal'); celula(460, 660, 54, t, CC[1], 'normal', 2); stag(270, 170, TX['enc'], Y, 28)
def f16(t, u): astilla(270, 450, .8); ladrillos(270, 450, 160, .25 + .75 * e(u / .8)); [celula(270 + 236 * cos(a + t * .2), 450 + 236 * sin(a + t * .2), 34, t, CC[k % 3], 'normal', k) for k, a in enumerate([.3, 1.8, 3.4, 4.9])]
def f17(t, u): dedoh(t, 1 - e(u / .4), rojo=1 - e(u / .4)); tag(302, 420, TX['yo'], W_, 22, dx=110)
def f18(t, u):
    n = int(clamp(u * 1.15) * 10); m = lerp(.8, 1.35, u); gente(270, 700 - 200 * m, m, t, smile=1); stxt(270, 170, f'{n} ' + TX['anos'], 64, Y, 5)
def f19(t, u): astilla(270, 450, .8, -1.2 + .05 * sin(t * 9) * (u > .4)); ladrillos(270, 450, 160, 1); [celula(x, y, 52, t, CC[k % 3], 'enfado', k) for k, (x, y) in enumerate([(70, 280), (470, 290), (70, 640), (470, 640)])]
def f20(t, u):
    gente(400, 370, 1.0, t, **{**MAMA, 'pelo': '#a58a80'}); gente(150, 440, 1.25, t, scare=.4, down=1); rect(-60, 640, 700, 400, '#a86b3c', 0, 6); oval(400, 676, 90, 24, W_, 5); tube([(100, 660), (200, 610)], SKIN, 34, 4); ring(206, 606, 34, t)
def f21(t, u):
    dedo(270, 200, 190, 800); q = e((u - .3) / .4); 
    for k in (-1, 1): dot(270 + k * (150 - 40 * e(u / .3)), 420, 46, '#ffb98f', 5); 
    oval(300, 420, 26, 16, '#e58a72', 4)
    if q: poly([(290, 420), (310, 420), (306, 420 - 70 * q), (298, 420 - 78 * q)], MAD, 5)
    if u > .6: golpe(360, 330, 24, t)
def f22(t, u):
    gente(270, 440, 1.7, t, down=1, eyes=.35, smile=0, **{**MAMA, 'pelo': '#a58a80'}); rect(-60, 690, 700, 400, '#a86b3c', 0, 6); oval(270, 720, 150, 34, W_, 5)
    if u > .45: bocadillo(270, 200, TX['aguja'], 34)

T = '14-garaje'; PI = '49-interior-piel'; C_ = '05-cocina'
PLANOS = [plano(f0, T, .1, (250, 500, 1.0), (240, 520, 1.15)), plano(f1, T, .1), plano(f2, T, .1), plano(f3, PI, .1), plano(f4, PI, .1), plano(f5, PI, .1), plano(f6, T, .4), plano(f7, '06-cocina-noche', .1), plano(f8, PI, .1), plano(f9, PI, .1), plano(f10, PI, .1), plano(f11, PI, .1),
          plano(f12, PI, .1), plano(f13, PI, .1), plano(f14, PI, .1), plano(f15, PI, .1), plano(f16, PI, .1), plano(f17, '62-cuarto-adolescente', .3), plano(f18, '29-parque-dia', .2), plano(f19, PI, .1), plano(f20, C_), plano(f21, C_, .3), plano(f22, C_)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(at(0, .02), .12, .05, 0, decay=9, noise=3)
    for k in range(4): note(at(4, .1 + .2 * k), .12, .03, 500, 200, 8)
    for i in (6,):
        for k in range(4): note(at(i, .1 + .22 * k), .16, .05, 80, 55, 7)
    note(at(9, .1), .8, .016, 180, 420); note(at(10, .1), .8, .016, 300, 900); note(at(13, .1), .9, .018, 180, 520, 2)
    for k in range(9): note(at(16, .05 + .09 * k), .06, .03, 900 - 30 * k, 400, 9)
    note(at(21, .5), .15, .04, 700, 1300)
