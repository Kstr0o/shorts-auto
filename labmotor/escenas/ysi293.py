# Escena: "¿Y si te durmieras tres segundos en clase sin darte cuenta?" (14 frases)
# 0-2 aula (sueño, el profe explica, te pierdes media frase) · 3-10 el cerebro: adenosina, zonas que se apagan, pausa
# 11-13 vuelta al aula: nombre, al volante, dormir más
from base import *

TX = {
 'es': dict(hook='¿Qué ha dicho?', inside='Dentro de tu cerebro', titles={4: 'Adenosina', 5: 'Aguanta… a duras penas',
        6: 'Zonas que se apagan', 7: 'Ojos abiertos, nada dentro', 8: 'Pausa', 9: 'Vuelve sin avisar', 10: 'El cabezazo',
        11: 'Microsueño', 12: 'Al volante: peligro'},
        sleep='Sueño', lost='…media frase…', eyes='Ojos abiertos', zero='0 %', back='¿Eh?', meters='3 s = decenas de metros',
        card1='La única cura de verdad', card2='es dormir más'),
}[LANG]

ROOM = fondo('22-aula')
INT = fondo('45-interior-neuronas', .45)

NAME_T = wt(11, -1) - .05
ROOMCAM = (300, 600, 1.3)

ARRANQUE = at(2, .55)   # fotograma 0: el problema ya pasando
def room_frame(t, i, u):
    camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    blink = e(abs((t + .24) % 2.7 - 1.35) / .105)
    heavy = .55 if i in (1, 2, 10) else 1
    nod = (e((u - .15) / .2) * (1 - e((u - .75) / .15))) if i == 10 else (.3 * max(0, sin(t * 1.2)) if i == 0 else 0)
    person(330, 520 + 2 * sin(t * 2.4) + 20 * nod, .85, t, eyes=min(blink, heavy), sit=1, tilt=.35 * nod, down=.4 * (i == 1),
           scare=.4 * (i == 10 and u > .7), smile=i == 13)
    if i in (1, 2):
        stag(*screen(150, 420), 'bla bla bla', W_, 22)
    if i == 2 and u > .4:
        stag(*screen(160, 480), TX['lost'], '#9db0ea', 22); stxt(*screen(460, 430), '?', 60, Y, 4)
    if i == 12:
        stxt(270, 95, TX['titles'][12], 40, '#ff6b6b', 3)
        camset(270, 480, 1.); rect(70, 160, 400, 70, col('#0f1a33', .88), 16, 3, '#ff6b6b')
        stxt(270, 196, TX['meters'], 26, W_, 2); camset(*ROOMCAM)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 50, Y, 4)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- por dentro: zonas del cerebro que se apagan ----------
ZONES = [(190, 400), (290, 370), (380, 410), (170, 500), (270, 480), (370, 510), (240, 580), (340, 590)]
def brain():
    oval(275, 480, 190, 150, '#e48aa9', 4)
    for a, b, c in [((120, 430), (200, 380), (300, 420)), ((260, 400), (340, 370), (430, 420)), ((140, 540), (240, 510), (330, 550)), ((300, 560), (380, 540), (440, 570))]:
        curve(a, b, c, '#b65a80', 5)
def zones(on):
    for k, (x, y) in enumerate(ZONES):
        o = on[k]
        dot(x, y, 26, col(Y, .15 + .85 * o), 3)
def adenosine(n, t):
    rng = np.random.default_rng(3)
    for k in range(n):
        x = 110 + 330 * rng.random(); y = 360 + 240 * rng.random()
        dot(x + 4 * sin(t * 3 + k), y + 4 * cos(t * 2 + k), 10, '#c9d4ff', 2)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 480, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    brain()
    n = int(lerp(5, 40, f(4.0, 5.9))) if i <= 5 else 40
    adenosine(n, t)
    off = [1] * 8
    if 6 <= i <= 8:
        k_off = int(lerp(0, 5, f(6.0, 6.8))) if i == 6 else 5
        for k in range(k_off): off[(k * 3) % 8] = 0
    if i == 9:
        for k in range(5): off[(k * 3) % 8] = e((u - .2 * k / 5) / .3)
    if i == 5: off = [.6 + .4 * sin(t * 10 + k) for k in range(8)]
    zones(off)
    if i == 4: tag(370, 600, TX['sleep'], '#9db0ea', dy=100)
    if i == 7:
        oval(270, 250, 60, 34, W_, 4); dot(270, 250, 18, K)
        tag(270, 250, TX['eyes'], W_, dy=-70); tag(270, 680, TX['zero'], '#ff6b6b', n=30)
    if i == 8:
        rect(215, 190, 36, 100, W_, 8, 3); rect(289, 190, 36, 100, W_, 8, 3)
    if i == 9 and u > .5: tag(270, 300, TX['back'], Y, dy=-60)
    tt = TX['inside'] if i == 3 else TX['titles'].get(i, '')
    if tt: stxt(270, 89, tt, 38, W_, 3)
    return im

def frame(t):
    i, u, p = phase(t)
    if 3 <= i <= 9:
        im = inside_frame(t, i, u, p)
        if i == 3 and u < .14: im = Image.blend(room_frame(t, 2, 1.), im, e(u / .14))
        return im
    return room_frame(t, i, u)

def sonidos(note, zap, rng):
    note(at(2, .4), .4, .02, 500, 250)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(5): note(at(6, .1 + .15 * k), .1, .02, 900 - 120 * k)
    note(at(8, .1), .5, .02, 300)
    note(at(10, .55), .1, .05, 0, decay=7, noise=3)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
