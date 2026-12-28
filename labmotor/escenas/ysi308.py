# Escena: "¿Y si el agua te supiera a moneda durante dos semanas?" (14 frases)
# 0-2 salón (piñones, dos días después todo a metal) · 3-10 la lengua: receptores, el del amargo se queda encendido, calendario
# 11-13 vuelta: nombre y último golpe (la ensalada lleva piñones)
from base import *

TX = {
 'es': dict(hook='¿¿Es una moneda??', inside='Dentro de tu boca', titles={4: 'Un receptor por sabor', 5: 'Algo en los piñones',
        6: 'Aún es un misterio', 7: 'Amargo: encendido', 8: 'Todo sabe a metal', 9: 'Empieza días después', 10: 'Hasta 2 semanas',
        11: 'Boca de piñón', 12: 'No es peligroso'},
        nuts='Piñones', day2='2 días después', metal='¡Metal!', sweet='Dulce', salty='Salado', bitter='Amargo', sour='Ácido',
        water='Agua', coffee='Café', bread='Bocadillo', day='Día', card1='Ensalada del domingo', card2='ingrediente secreto: piñones'),
}[LANG]

ROOM = fondo('11-comedor')
INT = fondo('48-interior-estomago', .45)

NAME_T = wt(11, -1) - .05
ROOMCAM = (270, 520, 1.15)

def bowl(x, y):
    oval(x, y, 50, 18, '#c98f4f', 3)
    for k in range(7): oval(x - 30 + 10 * k, y - 10 - 4 * (k % 2), 6, 9, '#f2e2b8', 1.5)

def room_frame(t, i, u):
    camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    x, y, m = 300, 500, .82
    bitter = i in (0, 2) and (i == 0 or u > .3)
    person(x, y + 2 * sin(t * 2.4), m, t, eyes=eyes, sit=1, grimace=.6 * bitter, scare=.2 * bitter, smile=i == 1 or i == 13,
           reachL=(x - 20, y + 40), reach=(.9 * max(0, sin(t * 4))) if i == 1 else 0)
    rect(160, 650, 280, 22, '#9a6534', 6, 3)
    if i in (1, 12, 13): bowl(200, 640)
    if i in (0, 2):
        if i == 0:                                                    # vaso de agua que sabe a moneda
            poly([(150, 530), (240, 530), (230, 648), (160, 648)], '#e8f6fd'); poly([(153, 560), (237, 560), (230, 648), (160, 648)], '#6fc3ee')
            line([(150, 530), (160, 648), (230, 648), (240, 530)], K, 4)
            oval(195, 610 + 4 * sin(t * 3), 24, 24, '#e9b949', 4); oval(195, 610 + 4 * sin(t * 3), 14, 14, '#ffd97a', 2)
        else: rect(170, 610, 70, 34, '#e7c27d', 10, 3)                # bocadillo
        if bitter: stag(*screen(430, 420), TX['metal'], '#b9c2cc', 24)
    if i == 2: stag(*screen(140, 400), TX['day2'], Y, 22)
    if i == 1: tag(200, 640, TX['nuts'], '#f2e2b8', dy=-60)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 50, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1 and u > .3: card(TX['card1'], TX['card2'])
    return im

# ---------- por dentro: la lengua y sus receptores ----------
REC = [('sweet', (270, 640), '#ff9ab8'), ('salty', (170, 520), '#9fd8ef'), ('sour', (370, 520), '#c7e86b'), ('bitter', (270, 360), '#b9c2cc')]
def tongue():
    body([(150, 280), (390, 280), (440, 450), (400, 650), (270, 740), (140, 650), (100, 450)], '#e76f8a', K, 4)
    line([(270, 300), (270, 700)], '#c4506d', 4)
def receptor(name, q, c, on, t):
    dot(*q, 40, col(c, .25 + .75 * on), 3)
    if on > .5: dot(*q, 52 + 5 * sin(t * 6), None, 4, col(Y, .9))
    stag(*screen(q[0], q[1] + 62), TX[name], c, 18)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 500, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    tongue()
    bitter_on = 1 if i >= 7 else (f(5.4, 5.9) if i == 5 else (1 if i == 6 else 0))
    for k, (name, q, c) in enumerate(REC):
        on = (1 if (int(t * 1.5) % 4) == k else .3) if i == 4 else (bitter_on if name == 'bitter' else .3)
        receptor(name, q, c, on, t)
    if i == 5:
        for k in range(3):
            ph = (t * .5 + k / 3) % 1; oval(lerp(80, 250, ph), lerp(200, 350, ph), 8, 12, '#f2e2b8', 2)
        tag(90, 200, TX['nuts'], '#f2e2b8', dy=-40)
    if i == 6: stxt(*screen(270, 220), '?', 80, Y, 4)
    if i == 8:
        for k, s_ in enumerate((TX['water'], TX['coffee'], TX['bread'])):
            if u > k * .25: tag(110 + 160 * k, 200, s_ + ' = metal', '#b9c2cc', n=18)
    if i in (9, 10):
        days = 2 if i == 9 else int(lerp(2, 14, e(u / .7)))
        rect(380, 170, 120, 110, W_, 12, 4); rect(380, 170, 120, 32, '#e0505a', 12, 4)
        stxt(*screen(440, 240), str(days), 44, K, 0); stag(*screen(440, 300), TX['day'], W_, 18)
    tt = TX['inside'] if i == 3 else TX['titles'].get(i, '')
    if tt: stxt(270, 89, tt, 38, W_, 3)
    return im

def frame(t):
    i, u, p = phase(t)
    if 3 <= i <= 10:
        im = inside_frame(t, i, u, p)
        if i == 3 and u < .14: im = Image.blend(room_frame(t, 2, 1.), im, e(u / .14))
        return im
    return room_frame(t, i, u)

def sonidos(note, zap, rng):
    for k in range(3): note(at(1, .2 + .2 * k), .05, .02, 0, decay=9, noise=3)
    note(at(2, .4), .4, .02, 1800, 1700)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(7, .2), .5, .02, 1800, 1750)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
