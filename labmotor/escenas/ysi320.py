# Escena: un pedo de viaje. Clase (0-2) · intestino (3-10) · sangre y pulmones (11-13) · clase otra vez (14-16) · casa y litera (17-21)
from base import *
from piezas import *
TX = {'es': dict(hook='¡NO ABRAS LA BOCA!', cerrado='CERRADO', sangre='Sangre', higado='Hígado', cor='Corazón', pul='Pulmones', gana='TÚ 1 · PEDO 0', resto='Lo que queda')}[LANG]

def pupitre(y=640): rect(60, y, 420, 34, '#c99a5b', 8, 5); rect(90, y + 34, 22, 160, '#8a93a6', 4, 4); rect(428, y + 34, 22, 160, '#8a93a6', 4, 4)
def f0(t, u):
    gente(390, 300, .62, t, look=-.6 * (u > .5), **AMIGO); gente(230, 470, 1.45, t, scare=.85); pupitre(690)
    for k in range(4): ph = (t * .5 + k / 4) % 1; nube(258 + 190 * ph, 548 - 170 * ph, 24 + 62 * ph, t + k, o=1 - .6 * ph)
def f1(t, u):
    s = e(u / .3); gente(330, 420, 1.35, t, look=-s, grimace=.4 * (u > .4), **AMIGO); gente(110, 640, 1.0, t, scare=1, look=.5); nube(210, 520, 60, t, o=.7)
def f2(t, u): gente(270, 490, 1.3, t, grimace=.6 + .3 * sin(t * 9), lap=1); pupitre(700); reloj(440, 230, 62, 9 + u * .5)
C = dict()
def tripa(t, x=270, y=430, s=1.35): return intestino(x, y, s)
def f3(t, u):
    p = tripa(t); q = camino(p, .34 - .24 * e(u / .5)); nube(*q, 40, t, cara=True); rect(230, 754, 160, 34, '#8f5830', 6, 5)
    if u > .5: golpe(332, 700, 44, t); tag(310, 790, TX['cerrado'], ROJO, 22, dx=110, dy=-30)
def f4(t, u): p = tripa(t); nube(*camino(p, .1 + .3 * e(u)), 40, t, cara=True)
def f5(t, u):
    p = tripa(t); nube(*camino(p, .35 + .2 * u), 42, t, cara=True)
    for k in range(3): dot(270, 430, 190 + 60 * ((t * 1.5 + k / 3) % 1), None, 6, col(Y, 1 - (t * 1.5 + k / 3) % 1))
def f6(t, u): gente(270, 470, 1.45, t, scare=.5, eyes=0 if sin(t * 11) > 0 else 1, reachL=(262, 540), reach=1); pupitre(700); gente(450, 330, .6, t, look=-.7, **AMIGO); gente(80, 330, .6, t, look=.7, **HERMANO)
def f7(t, u):
    p = tripa(t); a = camino(p, .68); nube(a[0], a[1] + 10, 46 + 50 * e(u), t, cara=True); dot(a[0], a[1] + 10, 60 + 56 * e(u), None, 9, '#d9737a')
    for k in (-1, 1): curve((a[0] + k * (90 + 50 * u), a[1] - 40), (a[0] + k * (110 + 50 * u), a[1]), (a[0] + k * (90 + 50 * u), a[1] + 40), Y, 6)
def pared(t):
    rect(-60, 120, 330, 860, '#f3b3a0', 0); rect(250, 120, 60, 860, '#d9737a', 0, 5)
    for k in range(6): y = 170 + 120 * k; tube(smooth([(320, y), (400, y + 26), (480, y - 10), (640, y + 20)], closed=False), SANGRE, 26, 3)
    tube([(420, 60), (440, 480), (420, 960)], '#b7343f', 54, 4)
def f8(t, u): pared(t); nube(150 + 30 * sin(t * 5), 470, 84, t, cara=True); arrow((60, 640), (240, 640), Y, 10)
def f9(t, u):
    pared(t); nube(130, 470, 84 - 24 * u, t, cara=True)
    for k in range(8): ph = (t * .6 + k / 8) % 1; dot(200 + 230 * ph, 430 + 14 * k - 60 * ph + 60 * (k % 2), 11, '#b7d65a', 3)
def globulos(t, v=1, n=9):
    for k in range(n): x = (k * 83 + t * 170 * v) % 660 - 60; y = 340 + 260 * ((k * .37) % 1); oval(x, y, 44, 27, SANGRE, 4); oval(x, y, 20, 10, '#a92c38')
def f10(t, u): rect(-60, 270, 700, 400, '#8d1f2c', 0, 8); globulos(t); nube(270, 470, 66, t, cara=True); tag(270, 250, TX['sangre'], ROJO, 26)
def corazon(x, y, s, t):
    q = s * (1 + .08 * max(0, sin(t * 8))); body([(x, y + 90 * q), (x - 86 * q, y - 6 * q), (x - 60 * q, y - 76 * q), (x, y - 46 * q), (x + 60 * q, y - 76 * q), (x + 86 * q, y - 6 * q)], '#d8434f', K, 6 * s)
def pulmones(x, y, s, t):
    r = 1 + .05 * sin(t * 3)
    tube([(x, y - 210 * s), (x, y - 100 * s)], '#dfe7f5', 34 * s, 4 * s)
    for k in (-1, 1): tube([(x, y - 100 * s), (x + k * 60 * s, y - 60 * s)], '#dfe7f5', 24 * s, 4 * s); body([(x + k * 36 * s, y - 110 * s), (x + k * 110 * s * r, y - 90 * s), (x + k * 150 * s * r, y + 60 * s), (x + k * 130 * s * r, y + 130 * s), (x + k * 40 * s, y + 90 * s)], '#f0919c', K, 6 * s)
RUTA = [(100, 660), (180, 600), (150, 480), (270, 430), (370, 480)]
def f11(t, u):
    body([(60, 520), (260, 500), (250, 600), (120, 660), (50, 620)], '#9c4a3a', K, 6); corazon(400, 420, 1.15, t); tube([(210, 540), (330, 470)], '#b7343f', 26, 4)
    q = mix((140, 580), (400, 420), e(u)); nube(*q, 40, t, cara=True); tag(140, 700, TX['higado'], '#e7a08c', 24); tag(410, 570, TX['cor'], ROJO, 24)
def f12(t, u): pulmones(270, 430, 1.3, t); corazon(270, 620, .8, t); q = mix((270, 620), (400, 440), e(u)); nube(*q, 44, t, cara=True); tag(270, 170, TX['pul'], '#ffb3bb', 26)
def f13(t, u):
    pts = perfil(330, 420, 1.25, t, boca=.5 + .4 * sin(t * 3))
    for k in range(4): ph = (t * .6 + k / 4) % 1; nube(*camino([pts['via'], pts['cruce'], pts['boca'], (40, 520)], ph), 26 + 20 * ph, t + k)
def f14(t, u):
    gente(370, 330, .95, t, **AMIGO); rect(290, 236, 160, 140, '#20242e', 60, 0); gente(150, 560, 1.2, t, scare=.35, smile=1)
    for k in range(4): ph = (t * .55 + k / 4) % 1; nube(178 + 170 * ph, 610 - 290 * ph, 18 + 34 * ph, t + k, o=.9 - .5 * ph)
def f15(t, u):
    gente(330, 420, 1.35, t, look=-1 + 1.2 * e((u - .5) / .3), eyes=0 if u < .4 else 1, smile=1 if u > .5 else 0, **AMIGO); gente(100, 660, .95, t, scare=1 - e((u - .6) / .3))
def f16(t, u):
    rect(-60, 270, 700, 400, '#8d1f2c', 0, 8); globulos(t, .4, 6); nube(330 + 60 * u, 470, 52, t, '#dfe7f5', cara=True)
    for k in range(3): celula(110, 370 + 100 * k, 40, t, '#b7a3e8', 'enfado', k); dot(168, 370 + 100 * k, 13, '#7a9a1f', 3)
def f17(t, u): puerta(340, 300, 150, 420, .6); gente(200, 490, 1.25, t, smile=1, scare=.0, reachL=(110, 400), reach=1); stag(270, 150, TX['gana'], VERDE, 32)
def f18(t, u):
    p = tripa(t)
    for k in range(6): nube(*camino(p, .12 + .13 * k), 46, t + k, cara=True)
    nube(60, 170, 20, t); tag(270, 770, TX['resto'], Y, 24)
def litera(t, gas=0):
    for x in (40, 484): rect(x, 180, 22, 640, '#8a5a34', 4, 5)
    for y, q in ((360, {}), (680, HERMANO)):
        rect(50, y, 446, 60, '#e8e2d2', 10, 5); gente(140, y - 62, .72, t, eyes=0, smile=1 if y < 500 and gas else 0, **q); rect(200, y - 52, 290, 74, '#6d8fd0' if y < 500 else '#d79a4a', 26, 5)
    zzz(200, 270, t)
def f19(t, u): 
    litera(t, u > .6)
    if u > .55: 
        for k in range(3): ph = (t * .5 + k / 3) % 1; nube(410, 420 + 60 * ph, 24 + 30 * ph, t + k, o=1 - .5 * ph)
def f20(t, u):
    litera(t, 1); 
    for k in range(5): ph = (t * .4 + k / 5) % 1; nube(410 - 90 * ph, 420 + 90 * ph, 26 + 40 * ph, t + k)
def f21(t, u):
    q = e(u / .5); x, y = 250, 470
    gente(x, y, 1.7, t, eyes=0 if u < .35 else 1, scare=.0 if u < .35 else 1, **HERMANO); rect(40, 640, 460, 300, '#d79a4a', 40, 6)
    for k in range(6): nube(80 + 78 * k, 190 + 120 * q + 16 * sin(k * 2), 74, t + k, o=.8, cara=k == 3)

I = '247-interior-intestino'; A_ = '22-aula'; Sg = '46-interior-sangre'
PLANOS = [plano(f0, A_, 0, (270, 480, 1.0), (260, 480, 1.12)), plano(f1, A_, 0), plano(f2, A_, .1), plano(f3, I, .1, (290, 560, 1.15)), plano(f4, I, .1), plano(f5, I, .1), plano(f6, A_),
          plano(f7, I, .1, (270, 420, 1.0), (190, 420, 1.5)), plano(f8, I, .2), plano(f9, I, .2), plano(f10, Sg, .2), plano(f11, Sg, .2), plano(f12, '47-interior-pulmon', .2), plano(f13, '47-interior-pulmon', .4),
          plano(f14, A_), plano(f15, A_), plano(f16, Sg, .2), plano(f17, '09-pasillo-puerta', .15), plano(f18, I, .1), plano(f19, '67-litera', .45), plano(f20, '67-litera', .45, (330, 480, 1.1), (330, 520, 1.4)), plano(f21, '67-litera', .5)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(at(0, .5), .6, .02, 130, 70, 3); note(at(3, .5), .2, .05, 160, 80, 8)
    for k in range(4): note(at(5, .1 + .2 * k), .3, .03, 90 + 25 * k, 70, 3)
    note(at(7, .1), .9, .014, 200, 480); note(at(9, .1), .8, .012, 0, decay=3, noise=20)
    for k in range(4): note(at(12, .1 + .22 * k), .14, .05, 80, 55, 7)
    for a, h in ((.3, 784), (.45, 1047)): note(at(17, a), .3, .018, h)
    note(at(19, .55), 1.0, .03, 140, 60, 2); note(at(21, .35), .3, .03, 500, 900)
