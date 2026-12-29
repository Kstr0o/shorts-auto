# Escena: el robo de la raíz. El diente en la mano (0-4) · rueda de reconocimiento (5-9) · la mandíbula por dentro (10-18) · el de cuarenta (19) · final (20-21)
from base import *
from piezas import *
TX = {'es': dict(hook='¿Y LA RAÍZ?', falta='Falta esto', sos='SOSPECHOSO', raiz='Raíz', nuevo='El nuevo', viejo='El viejo', ladron='CULPABLE', trozos='0 trozos', edad='40 años', pagado='Entero, ¿no?', mes=['Mes 1', 'Mes 3', 'Mes 6'])}[LANG]

def f0(t, u):
    mano(270, 640, 1.75, sep=.6); diente(270, 560 - 4 * sin(t * 4), 1.5, 0)
    line([(170 + 20 * k, 590 + 22 * (k % 2)) for k in range(11)], ROJO, 9)
    stxt(*screen(430, 600), '?', 74, Y, 4)
def f1(t, u):
    mano(270, 700, 2.0, sep=.6); s = 1.5; y = 540
    diente(270, y, s, 0, cara='triste')
    oval(270, y + 6, 92, 26 + 14 * u, '#2a1c26', 6); dot(270, y + 6, 14, '#5b3a4a')
def f2(t, u):
    diente(270, 330, 1.25, 0)
    L = 262 * e(u / .6)
    for k in (-1, 1):
        for j in range(int(L // 26)): line([(270 + k * (74 - .12 * 26 * j), 340 + 26 * j), (270 + k * (73 - .12 * 26 * j), 354 + 26 * j)], Y, 6)
    if u > .5: tag(270, 470, TX['falta'], Y, 26); arrow((452, 330), (452, 598), Y, 8); arrow((452, 330), (452, 200), W_, 8)
def f3(t, u):
    if u < .5: dot(270, 480, 130, '#d7433f', 6); dot(350, 440, 62, '#f8efd0', 5); line([(270, 356), (290, 300)], '#6d4526', 12); oval(320, 306, 36, 16, VERDE, 4); stxt(*screen(350, 440), '?', 50, K, 0)
    else: gente(270, 450, 1.4, t); estomago(270, 700, .75, .3); stxt(*screen(276, 700), '?', 60, W_, 4)
def f4(t, u):
    gente(180, 480, 1.25, t, scare=.4, look=.8); diente(410, 420, .9, 0); x = 410 + 60 * cos(t * 3); dot(x, 460 + 26 * sin(t * 3), 58, col('#bfe6f2', .45), 8); line([(x + 40, 500 + 26 * sin(t * 3)), (x + 84, 556 + 26 * sin(t * 3))], '#6d4526', 14)
def ficha(s):
    rect(60, 160, 420, 70, W_, 6, 5); stxt(*screen(270, 196), s, 32, K, 0)
    for k in range(5): line([(40, 290 + 90 * k), (500, 290 + 90 * k)], col(W_, .25), 3)
def f5(t, u):
    ficha(TX['sos'] + ' 1'); puerta(350, 330, 150, 400); gente(160, 500, 1.15, t, smile=1, **PAPA); line([(230, 650), (330, 600 + 10 * sin(t * 3)), (478, 530)], W_, 5); diente(236, 640, .3, 0)
def f6(t, u):
    gente(270, 470, 2.1, t, eyes=1, scare=.9); a = 12 * sin(t * 9); diente(270 + a, 574, .36, 0); line([(270 + a, 560), (440, 620), (560, 560)], W_, 5)
    for k in (-1, 1): curve((270 + k * 44, 552), (270 + k * 56, 568), (270 + k * 44, 586), Y, 5)
def f7(t, u):
    ficha(TX['sos'] + ' 2'); diente(270, 560 - 30 * abs(sin(t * 3)), 1.35, 1, cara='feliz')
    for k in (-1, 1): arrow((270 + 150 * k, 640), (270 + 150 * k, 520 - 30 * abs(sin(t * 3))), VERDE, 9)
def f8(t, u):
    ficha(TX['sos'] + ' 2'); diente(270, 590, 1.2, 1, cara='triste')
    for k in range(4):
        x, y = [(70, 420), (470, 420), (90, 660), (450, 660)][k]; arrow((x, y), mix((x, y), (270, 540), .45 + .06 * sin(t * 8 + k)), ROJO, 11)
def f9(t, u):
    diente(270, 420, 1.0, .35); 
    for k in range(6): a = 1.1 * k; q = 1 - e(u / .4); poly([(150 + 48 * k, 600 + 40 * (k % 2)), (180 + 48 * k, 585 + 40 * (k % 2)), (172 + 48 * k, 630 + 40 * (k % 2))], col('#f0dfb4', max(.12, q)), 0)
    if u > .4: stag(*screen(270, 620), TX['trozos'], ROJO, 30)
def mandibula(t, raiz, y0=380, sube=0., baile=0.):
    rect(-60, y0, 700, 560, HUESO, 0, 6)
    for k in range(26): dot(-10 + (k * 97) % 560, y0 + 90 + (k * 61) % 400, 9 + k % 5, '#d5c294')
    rect(-60, y0 - 34, 700, 62, '#f08a92', 26, 5)
    oval(270, y0 + 300 - sube, 112, 120, '#c9788a', 5); diente(270, y0 + 350 - sube, 1.05, .0 + .25, c='#ffffff')
    for x in (60, 480): diente(x, y0, .95, .9)
    a = 10 * baile * sin(t * 8); diente(270 + a, y0, .95, raiz)
def f10(t, u): gente(270, 440, lerp(1.6, 2.6, e(u)), t, scare=.8); ring(270, 440 + 49 * lerp(1.6, 2.6, e(u)), 60, t)
def f11(t, u): mandibula(t, 1); tag(270, 740, TX['nuevo'], VERDE, 24); tag(270, 292, TX['viejo'], Y, 24, dy=-40)
def f12(t, u):
    mandibula(t, 1); 
    for k in range(3): dot(270, 690, 60 + 50 * ((t * .8 + k / 3) % 1) * 3, None, 5, col(VERDE, 1 - (t * .8 + k / 3) % 1))
    stxt(*screen(420, 560), '!', 60, VERDE, 4)
def babosas(t, n, r=30):
    for k in range(n):
        s = -1 if k % 2 else 1; y = 430 + 48 * (k // 2); celula(270 + s * (82 - 8 * (k // 2)), y, r, t, '#b7a3e8', 'normal', k)
def f13(t, u): mandibula(t, 1); babosas(t, int(1 + 6 * e(u / .7)))
def f14(t, u):
    mandibula(t, lerp(1, .7, u)); babosas(t, 6, 33)
    for k in range(9): ph = (t * .9 + k * .21) % 1; dot(270 + 66 * cos(k * 2.3), 440 + 130 * ((k * .37) % 1) + 30 * ph, 9 * (1 - ph) + 2, VERDE, 2)
def f15(t, u):
    k = min(2, int(u * 3)); mandibula(t, [.7, .45, .25][k], sube=30 + 40 * k); babosas(t, 4 if k < 2 else 2)
    stag(270, 170, TX['mes'][k], Y, 28); dot(270, 246 - 20 * abs(sin(t * 6)), 34, '#c98556', 4)
def f16(t, u): mandibula(t, .02, sube=110, baile=.6)
def f17(t, u): gente(270, 460, 2.2, t, smile=1); a = 14 * sin(t * 9); rect(256 + a, 560, 28, 30, W_, 6, 3); gota(300, 610, 6, SANGRE)
def f18(t, u):
    y0 = 380; rect(-60, y0, 700, 560, HUESO, 0, 6)
    for k in range(26): dot(-10 + (k * 97) % 560, y0 + 90 + (k * 61) % 400, 9 + k % 5, '#d5c294')
    rect(-60, y0 - 34, 700, 62, '#f08a92', 26, 5)
    for x in (60, 270, 480): diente(x, y0, .95, .95, cara='feliz' if x == 270 else None)
    stxt(*screen(270, 690), '?', 80, K, 0)
def f19(t, u):
    gente(270, 450, 1.75, t, smile=1, pelo='#6b6f7c', coat='#5b6b8c'); rect(262, 528, 18, 20, '#ffffff', 4, 3); arrow((420, 640), (292, 548), Y, 8); stag(*screen(420, 670), TX['edad'], Y, 26)
def f20(t, u):
    ficha(TX['ladron']); gente(270, 470, 1.6, t, scare=.8); 
    for k in range(9): rect(30 + 58 * k, 250, 13, 520, '#8b93a8', 4, 3)
def f21(t, u):
    rect(-20, 600, 600, 300, '#6d8fd0', 30, 6); rect(120, 520, 300, 130, W_, 40, 6); diente(330, 610, .62, 0)
    x = lerp(-60, 170, e(u / .6)); y = 560
    oval(x, y, 58, 48, '#b9b4c6', 5); dot(x + 46, y - 26, 34, '#b9b4c6', 5); dot(x + 26, y - 62, 22, '#e9b9c6', 4); dot(x + 58, y - 34, 6, K); dot(x + 80, y - 20, 8, ROSA, 2); curve((x - 56, y + 10), (x - 110, y + 30), (x - 120, y - 40), '#e9b9c6', 8)
    dot(x + 60, y + 34, 26, GOLD, 5)
    if u > .45: bocadillo(330, 330, TX['pagado'], 30, (-1, 1))

M = '250-interior-diente'
PLANOS = [plano(f0, '04-dormitorio-manana', .25, (270, 540, 1.1), (270, 540, 1.3)), plano(f1, '04-dormitorio-manana', .4, (270, 500, 1.1), (270, 540, 1.5)), plano(f2, M, .2), plano(f3, '05-cocina', .3), plano(f4, '62-cuarto-adolescente', .1),
          plano(f5, '09-pasillo-puerta', .5), plano(f6, '01-salon-dia', .2), plano(f7, '92-colegio-pasillo', .55), plano(f8, '92-colegio-pasillo', .55, (270, 480, 1.1)), plano(f9, M, .2),
          plano(f10, '61-cuarto-infantil', .1), plano(f11, M, .2), plano(f12, M, .2, (270, 560, 1.15), (270, 600, 1.35)), plano(f13, M, .2, (270, 480, 1.3)), plano(f14, M, .2, (270, 480, 1.5), (270, 480, 1.7)),
          plano(f15, M, .2), plano(f16, M, .2, (270, 430, 1.2)), plano(f17, '01-salon-dia', .1), plano(f18, M, .2), plano(f19, '123-restaurante', .1), plano(f20, '177-callejon-noche', .3), plano(f21, '65-dormitorio-madrugada', .2)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(at(0, .1), .4, .02, 700, 300); note(at(5, 0), .3, .02, 300, 300); note(at(7, 0), .3, .02, 300, 300)
    note(at(12, .2), .7, .016, 420, 840); note(at(14, .1), 1.2, .012, 0, decay=2, noise=20)
    note(at(17, .1), .3, .016, 700, 900); note(at(20, 0), .5, .03, 160, 90)
    for a, h in ((.5, 988), (.6, 1319)): note(at(21, a), .35, .02, h)
