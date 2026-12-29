# Escena: la alarma y la tostada. Pasillo de noche (0-1, 24-27) · desayuno (2-5) · la alarma por dentro (6-13, 18-21) · el sofá (14-17)
from base import *
from piezas import *
TX = {'en': dict(hook="IT'S JUST TOAST!", blind="CAN'T SEE", rad='Radioactive speck', on='QUIET', off='SCREAM', toast='Toast: millions', couch='Couch: a few', eye='Eye', beam='Light', both='BOTH', flames='Flames', couches='Couches', end='THE END OF THE WORLD', meh='meh.', sorry="I'm sorry!", bat='BATTERY')}[LANG]

def alarma(x, y, s, t, on=0, cara=1, pila=1):
    if on: [dot(x, y, (120 + 50 * k + 50 * ((t * 2.5) % 1)) * s, None, 7 * s, col(ROJO, .8 - .22 * k)) for k in range(3)]
    dot(x, y, 100 * s, W_, 7 * s); dot(x, y, 78 * s, '#e6e0d0', 4 * s); [line([(x - 40 * s, y + (28 + 12 * k) * s), (x + 40 * s, y + (28 + 12 * k) * s)], '#8b93a8', 5 * s) for k in range(3)]; dot(x + 52 * s, y - 40 * s, 9 * s, ROJO if on else VERDE, 3 * s)
    if cara: 
        for k in (-1, 1): line([(x + k * 32 * s - 13 * s, y - 14 * s), (x + k * 32 * s + 13 * s, y - 14 * s)], K, 7 * s) if not on else dot(x + k * 32 * s, y - 14 * s, 13 * s, W_, 5 * s)
        if on: oval(x, y + 14 * s, 14 * s, 11 * s, K)
    if not pila: rect(x - 34 * s, y + 20 * s, 68 * s, 44 * s, '#15121f', 5 * s, 5 * s); poly([(x - 34 * s, y + 64 * s), (x + 34 * s, y + 64 * s), (x + 48 * s, y + 118 * s), (x - 20 * s, y + 118 * s)], '#d6cfbd', 5 * s)
def tostada(x, y, s, c='#c98a4a'): body([(x - 66 * s, y + 60 * s), (x - 62 * s, y - 30 * s), (x - 50 * s, y - 66 * s), (x, y - 72 * s), (x + 50 * s, y - 66 * s), (x + 62 * s, y - 30 * s), (x + 66 * s, y + 60 * s)], c, K, 6 * s); rect(x - 42 * s, y - 40 * s, 84 * s, 82 * s, '#e0ad6a', 14 * s)
def tostador(x, y, s, t, sube=0., c='#a86a34'): tostada(x, y - 70 * s - 50 * sube * s, .9 * s, c); rect(x - 100 * s, y - 60 * s, 200 * s, 130 * s, '#c2394a', 30 * s, 7 * s); rect(x - 74 * s, y - 60 * s, 148 * s, 14 * s, K, 5 * s); rect(x + 100 * s, y - 20 * s, 22 * s, 40 * s, '#23253a', 4 * s, 4 * s)
def f0(t, u): 
    rect(-60, 80, 700, 60, '#8a5a34', 0, 6); alarma(330, 230, 1.0, t, 1); gente(180, 510, 1.35, t, scare=1, look=.5, down=-.8); x = 300 + 40 * sin(t * 13); body([(x - 20, 420), (x + 90, 380), (x + 110, 520), (x + 10, 560)], '#8fd3ff', K, 6); tostador(430, 720, .7, t, 1); humo(430, 600, 22, t, 3)
def f1(t, u): rect(-60, 80, 700, 60, '#5a3a24', 0, 6); alarma(270, 240, 1.0, t, 0, 1, 0); humo(270, 800, 170, t, 9, '#6b7080', 420); rect(0, 690, 0, 0, K); [fuego(60 + 420 * k, 800, 1.2, t + k) for k in range(2)]
def f2(t, u): [line([(270 + (120 + 60 * k) * cos(a + t * -3), 430 + (120 + 60 * k) * sin(a + t * -3)) for a in [j * .2 for j in range(24)]], Y, 9) for k in range(3)]; tostada(270, 430, 1.0); poly([(236, 430), (290, 390), (290, 470)], K, 0)
def mesa(y=650): rect(-60, y, 700, 400, '#8a5a34', 0, 7); rect(-60, y, 700, 26, '#c99a5b', 0, 5)
def f3(t, u): gente(140, 410, 1.1, t, smile=1, look=.5); mesa(); tostador(360, 640, 1.2, t, e(u / .3), '#b87a3c')
def f4(t, u): rect(-60, 100, 700, 60, '#8a5a34', 0, 6); alarma(270 + 9 * sin(t * 40), 360, 1.7, t, 1); [bolt((270 + 230 * k, 200), (270 + 150 * k, 300), t, Y, 5, k + 2) for k in (-1, 1)]
def f5(t, u):
    alarma(400, 210, .8, t, 1); k = min(2, int(u * 3)); gente(200, 500, 1.35, t, scare=1 if k < 2 else 0, look=.6, down=-.7, lap=k == 2)
    if k == 0: x = 300 + 50 * sin(t * 15); body([(x - 20, 380), (x + 90, 340), (x + 110, 470), (x + 10, 510)], '#8fd3ff', K, 6)
    if k == 1: bocadillo(200, 260, 'STOP!!', 36)
    if k == 2: bocadillo(200, 260, TX['sorry'], 32)
def f6(t, u): alarma(270, 420, 1.7, t, 0); rect(150, 360, 240, 60, K, 14, 5); stag(270, 700, TX['blind'], ROJO, 34)
def camara(t, ion=1, corr=1.):
    rect(70, 300, 400, 34, '#c7ccd6', 6, 6); rect(70, 600, 400, 34, '#c7ccd6', 6, 6); dot(270, 640, 26, VERDE, 6); [dot(270, 640, 40 + 14 * k, None, 4, col(VERDE, .6 - .15 * k)) for k in range(3)]
    if ion:
        for k in range(int(14 * corr)): ph = (t * .8 + k * .137) % 1; x = 100 + (k * 71) % 350; dot(x, lerp(590, 344, ph), 10, A if k % 2 else Y, 3); stxt(*screen(x, lerp(590, 344, ph)), '+' if k % 2 else '-', 16 * base.CAM[2], K, 0)
    line([(470, 317), (510, 317), (510, 617), (470, 617)], '#d98a3a', 9)
def medidor(t, v, x=270, y=190):
    rect(x - 130, y - 40, 260, 80, '#23253a', 14, 6); [rect(x - 116 + 30 * k, y - 26, 22, 52, (VERDE if v > .5 else ROJO) if k < v * 8 else '#39406b', 4, 0) for k in range(8)]
def f7(t, u): camara(t, 0); arrow((420, 750), (306, 660), VERDE, 11); tag(420, 780, TX['rad'], VERDE, 24, dx=-60); rect(200, 676, 140, 26, '#8b93a8', 6, 4)
def f8(t, u): camara(t); medidor(t, 1)
def f9(t, u): camara(t); medidor(t, .95 + .05 * sin(t * 5)); stag(270, 740, TX['on'], VERDE, 36)
def motas(t, n, r, seed=0, x0=70, x1=470, y0=340, y1=596, c='#7a7f8e'): [dot(x0 + (k * 97 + seed * 31) % (x1 - x0) + 10 * sin(t * 2 + k), y0 + (k * 61 + seed * 17) % (y1 - y0) + 8 * cos(t * 2 + k), r, c, max(1.5, r * .14)) for k in range(n)]
def f10(t, u): q = e(u / .6); camara(t, 1, 1 - .75 * q); motas(t, int(30 * q), 12); medidor(t, 1 - .8 * q); stag(270, 740, TX['off'], ROJO, 40) if u > .6 else None
def f11(t, u): celula(270, 450, 170, t, '#c7ccd6'); rect(150, 640, 240, 60, '#23253a', 14, 5); stxt(*screen(270, 670), 'IQ: 2', 36, Y, 0)
def f12(t, u): motas(t, 5, 44, 0, 60, 250, 260, 640); line([(270, 200), (270, 720)], W_, 7); motas(t, 60, 9, 1, 300, 500, 240, 660, '#c98a4a'); arrow((400, 780), (400, 700), Y, 12)
def f13(t, u): tostador(270, 690, 1.0, t, 1, '#8a5426'); motas(t, int(40 + 120 * u), 5, 0, 20, 520, 170, 560, '#e0ad6a'); stag(270, 150, TX['toast'], Y, 32)
def f14(t, u): alarma(270, 330, 1.2, t, 1); [fuego(60 + 105 * k, 800, 1.4, t + k) for k in range(5)]; stag(270, 560, TX['end'], ROJO, 34)
def sofa(x, y, s, t, h=0.): 
    rect(x - 200 * s, y - 170 * s, 400 * s, 170 * s, '#4f7f9e', 40 * s, 7 * s); [rect(x + (-168 + 170 * k) * s, y - 96 * s, 166 * s, 74 * s, '#6fa3c4', 22 * s, 6 * s) for k in range(2)]; [rect(x + k * s, y - 120 * s, 56 * s, 130 * s, '#4f7f9e', 24 * s, 7 * s) for k in (-232, 176)]; rect(x - 196 * s, y - 30 * s, 392 * s, 50 * s, '#3f6a86', 12 * s, 6 * s)
    if h: dot(x + 60 * s, y - 60 * s, 50 * s * h, col('#ff5a2f', .7)); dot(x + 60 * s, y - 60 * s, 26 * s * h, col(Y, .8))
def f15(t, u): sofa(270, 700, 1.1, t, .5 + .5 * u); line([(500, 780), (430, 660), (340, 640)], K, 8); rect(300, 616, 54, 36, W_, 6, 5); bolt((330, 610), (350, 560), t, Y, 4)
def f16(t, u): sofa(270, 740, 1.1, t, 1); [dot(336 + 60 * sin(k * 1.9 + t * .6), 660 - 420 * ((t * .14 + k / 9) % 1), 34 + 20 * (k % 3), col('#7a7f8e', .85), 4) for k in range(9)]
def f17(t, u): alarma(270, 330, 1.6, t, 0); motas(t, 5, 46, 3, 40, 500, 520, 720); bocadillo(420, 150, TX['meh'], 38, (-1, 1))
def foto(t, h=0., on=0):
    rect(40, 230, 460, 430, '#15182b', 24, 9); rect(40, 340, 70, 60, '#c7ccd6', 8, 6); poly([(110, 356), (500, 340), (500, 400), (110, 386)], col(Y, .75)); x, y = 270, 610; oval(x, y, 60, 36, W_, 6); dot(x, y - 4, 20, '#4f8f9e', 5); dot(x, y - 4, 9, K)
    rect(150, 500, 20, 150, '#39406b', 3, 4); rect(370, 500, 20, 150, '#39406b', 3, 4)
    if h: motas(t, int(9 * h), 34, 2, 130, 470, 300, 470); [line([(200 + 40 * k, 380), (250 + 10 * k, 560)], col(Y, .8 * h), 7) for k in range(5)]
def f18(t, u): foto(t); tag(75, 300, TX['beam'], Y, 24, dx=20); tag(270, 700, TX['eye'], W_, 26)
def f19(t, u): foto(t, e(u / .8))
def f20(t, u): foto(t, 1); alarma(270, 440, 1.3, t, 1) if u > .5 else ring(270, 606, 70, t)
def f21(t, u): 
    if u < .5: tostador(170, 640, .9, t, 1); alarma(390, 330, .9, t, 0); zzz(440, 280, t)
    else: sofa(200, 740, .8, t, 1); humo(240, 640, 60, t, 6, '#7a7f8e', 300); alarma(400, 300, .9, t, 1)
def f22(t, u): alarma(270, 330, 1.5, t, 0); line([(270, 180), (270, 480)], K, 6); fuego(140, 660, 1.0, t); sofa(400, 660, .42, t, 1); tag(140, 720, TX['flames'], ROJO, 26); tag(400, 720, TX['couches'], '#8fd3ff', 26)
def f23(t, u): rect(120, 250, 300, 400, '#4f7fd8', 14, 7); alarma(270, 420, 1.1, t, 0, 0); cartel(270, 600, 240, 56, '2 IN 1', 34); reloj(450, 230, 0.1, 0); [rect(60, 700, 420, 20, '#8a5a34', 4, 5)]
def f24(t, u): rect(-60, 640, 700, 400, '#39406b', 30, 6); gente(270, 500, 1.5, t, eyes=e(u / .4), scare=.4 * (u > .5)); [curve((60 + 80 * k, 330 + 20 * sin(t * 2 + k)), (130 + 80 * k, 280), (190 + 60 * k, 340), col('#9aa0ad', .8), 14) for k in range(4)]
def f25(t, u): humo(270, 820, 220, t, 9, '#6b7080', 480); gente(270, 520, 1.3, t, scare=1, down=-1, step=1 if u < .5 else 0)
def f26(t, u): rect(-60, 80, 700, 60, '#5a3a24', 0, 6); alarma(270, 380, 1.7, t, 0, 1, 0); humo(270, 900, 200, t, 7, '#6b7080', 400)
def f27(t, u): 
    s = 1.9; x, y = 270, 430; rect(x - 60 * s, y - 150 * s, 120 * s, 300 * s, '#23253a', 24 * s, 7 * s); dot(x, y - 118 * s, 14 * s, ROJO, 5); [dot(x + (-34 + 34 * (k % 3)) * s, y + (-76 + 30 * (k // 3)) * s, 11 * s, '#8b93a8', 4) for k in range(9)]
    rect(x - 38 * s, y + 24 * s, 76 * s, 104 * s, '#15121f', 6, 5); rect(x - 26 * s, y + 38 * s, 52 * s, 80 * s, GOLD, 5, 6); rect(x - 26 * s, y + 38 * s, 52 * s, 22 * s, K, 5); [rect(x + (-16 + 20 * k) * s, y + 30 * s, 12 * s, 10 * s, '#c7ccd6', 2, 4) for k in range(2)]; tag(x, y + 84 * s, '9V', K, 30) if 0 else stxt(*screen(x, y + 88 * s), '9V', 40, K, 0)

N_ = '75-pasillo-noche'; D_ = '71-cocina-amanecer'; I = '57-dentro-maquina'; S_ = '02-salon-noche'
PLANOS = [plano(f0, D_, 0, (270, 480, 1.0), (290, 460, 1.15)), plano(f1, N_, .3), plano(f2, D_, .5), plano(f3, D_), plano(f4, D_, .1), plano(f5, D_), plano(f6, D_, .3), plano(f7, I, .1), plano(f8, I, .1), plano(f9, I, .1), plano(f10, I, .1), plano(f11, I, .1), plano(f12, I, .1), plano(f13, D_, .3),
          plano(f14, D_, .5), plano(f15, S_), plano(f16, S_, .1), plano(f17, S_, .2), plano(f18, I, .1), plano(f19, I, .1), plano(f20, I, .1), plano(f21, S_, .1), plano(f22, I, .1), plano(f23, '15-desvan', .2), plano(f24, '03-dormitorio-noche', .2), plano(f25, N_, .3), plano(f26, N_, .4), plano(f27, S_, .4)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    for i, n in ((0, 3), (4, 4), (5, 3), (10, 2), (14, 3), (20, 2)):
        for k in range(n): note(at(i, .5 if i in (10, 20) else .03) + .22 * k, .13, .03, 3100, decay=.6)
    note(at(2, 0), .7, .02, 900, 200, 2); note(at(9, .1), 1.0, .012, 180, decay=1); note(at(16, .1), 1.4, .014, 0, decay=1, noise=60); note(at(27, .1), .6, .03, 160, 60, 3)
