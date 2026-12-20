# Escena: "¿Y si al reírte se te doblaran las piernas?" (14 frases)
# 0-2 salón (chiste, carcajada, caes) · 3-10 el interruptor de los músculos, la orexina que lo bloquea y la risa que lo pulsa
# 11-13 vuelta al salón: nombre, evitar reírse y médico
from base import *

TX = {
 'es': dict(hook='¿Risa que tumba?', inside='Dentro de tu cerebro', titles={4: 'Al soñar', 5: 'Un interruptor', 6: 'Orexina', 7: 'Casi sin orexina',
        8: 'La risa lo pulsa', 9: 'Despierto, sin fuerza', 10: 'Vuelve en segundos', 11: 'Cataplexia'},
        joke='Chiste', laugh='JA JA', switch='Músculos', on='Encendidos', off='Apagados', orexin='Orexina', lock='Bloqueado',
        awake='Despierto', hears='Oye todo', narco='Narcolepsia', card1='¿Te pasa algo así?', card2='Cuéntaselo a tu médico'),
}[LANG]

ROOM = painted('estallido.png', (552, 0, 984, 768))
INT = Image.blend(painted('estallido.png', (552, 768, 984, 1536)), Image.new('RGB', (1080, 1920), K), .45)

NAME_T = wt(11, 3) - .05          # "cataplexia"
FALL_T = wt(2, -3)                # "caes"
ROOMCAM = (270, 600, 1.25)

def laughs(x, y, t, a=1.):
    for j in range(2):
        ph = (t * 1.1 + j / 2) % 1
        stxt(*screen(x + 30 * j + 20 * ph, y - 70 * ph - 30 * j), TX['laugh'], 26, col(Y, (1 - ph) * a), 3)

def room_frame(t, i, u):
    if i == 2: camset(*mix(ROOMCAM, (330, 660, 1.45), e((t - FALL_T) / .4)))
    else: camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    fall = e((t - FALL_T + .1) / .35) if i == 2 else (1 if i == 11 else 0)
    if i == 12: fall = 0
    mate_laughs = i in (0, 2, 12)
    laughing = i == 0 or (i == 2 and t < FALL_T + .3) or (i == 1 and u > .75)
    # amigo que cuenta el chiste
    person(140, 520 + 2 * sin(t * 2.2), .8, t, eyes=0 if mate_laughs else eyes, look=.6, smile=1, coat='#c0563d', reachL=(250, 560), reach=.5 * (i == 1) + .2 * sin(t * 4) * (i == 1))
    if i == 1 and u < .7: tag(140, 420, TX['joke'], W_, dy=-20)
    # tú: de pie, te ríes y te caes
    y = lerp(520, 640, fall)
    person(370, y + 2 * sin(t * 2.4), .8, t, eyes=0 if laughing else 1, look=-.4, smile=laughing, grimace=.6 * (i == 12), sit=fall, scare=.35 * fall,
           tilt=.08 * sin(t * 9) * laughing + .1 * fall, lap=.8 * fall)
    if laughing: laughs(400, 430, t)
    if i == 2 and t > FALL_T + .2: ring(370, y + 200, 50, t)
    if i == 12: laughs(170, 430, t); tag(370, 520, '...', W_, dx=110, dy=-40)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 50, Y, 4); tag(370, 640, TX['narco'], '#9db0ea', dx=-60, dy=-260)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- interruptor en el cerebro ----------
SW = (270, 290)
def brain_small(t):
    oval(270, 290, 200, 150, '#e48aa9', 4)
    for a, b, c in [((100, 260), (160, 190), (230, 230)), ((300, 210), (370, 180), (440, 240)), ((110, 360), (200, 330), (260, 380)), ((300, 370), (380, 340), (440, 380))]:
        curve(a, b, c, '#b65a80', 5)
def switch(x, y, down, t):
    rect(x - 60, y - 80, 120, 160, '#e8e4dc', 18, 4)
    tip = mix((x, y - 70), (x, y + 70), down)
    rect(x - 30, y - 60, 60, 120, '#8b93a6', 12, 3)
    rect(x - 26, tip[1] - 22, 52, 44, '#ff7a6b' if down > .5 else '#7cd992', 10, 3)
def padlock(x, y, a):
    if a <= 0: return
    c = col(GOLD, a)
    arc = [(x + 22 * cos(pi + k * pi / 12), y - 28 + 22 * sin(pi + k * pi / 12)) for k in range(13)]
    line(arc, col(K, a), 10); line(arc, c, 6)
    rect(x - 30, y - 28, 60, 48, c, 8, 3, col(K, a)); dot(x, y - 6, 6, col(K, a))
def mini(x, y, limp, t, eyes=1):
    person(x, lerp(y, y + 100 * .45, limp), .45, t, eyes=eyes, sit=limp, tilt=.15 * limp, lap=.8 * limp, scare=.2 * limp)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 290, 2.2), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    brain_small(t)
    tube([(270, 430), (270, 520)], '#d97a9b', 40, 3)
    down = f(4.15, 4.4) * (1 - f(4.85, 5.0)) + f(8.35, 8.55) * (1 - f(10.15, 10.4))
    line([(270, 370), (270, 560), (270, 600)], col(A if down < .5 else '#ff7a6b', .8), 6)          # cable a los músculos
    switch(*SW, down, t)
    tag(SW[0], SW[1], TX['switch'], W_, dx=150, dy=-50)
    tag(SW[0], SW[1], TX['off'] if down > .5 else TX['on'], '#ff7a6b' if down > .5 else '#7cd992', dx=150, dy=10)
    # orexina: puntos verdes que sujetan el interruptor
    nox = 22 if p < 7 else int(lerp(22, 3, f(7.05, 7.6)))
    if 6 <= i:
        for k in range(nox):
            ang = k * 2.4 + t * .8; r = 95 + 12 * sin(k * 1.7 + t * 2)
            dot(SW[0] + r * cos(ang), SW[1] + r * .8 * sin(ang), 7, '#7cd992', 1.5)
        padlock(SW[0] - 130, SW[1] + 40, 1 - f(7.3, 7.7))
        if i == 6: tag(SW[0] - 130, SW[1] - 60, TX['orexin'], '#7cd992')
        if i in (6, 7): tag(SW[0] - 130, SW[1] + 110, TX['lock'], GOLD)
    # cuerpo abajo
    if i == 4:   # dormido y soñando: no se mueve
        mini(270, 650, 1, t, eyes=0); zzz(330, 610, t)
    elif i >= 8:
        limp = f(8.55, 8.8) * (1 - f(10.3, 10.6))
        mini(270, 650, limp, t, eyes=1)
        if i == 8:
            k = e(u / .4)
            stxt(*screen(lerp(60, SW[0] - 70, k), lerp(160, SW[1] - 40, k)), TX['laugh'], 34, Y, 3)
            if k < 1: arrow((90, 190), mix((90, 190), (SW[0] - 50, SW[1] - 40), k), Y, 4)
        if i == 9: tag(270, 650, TX['awake'], A, dx=-140, dy=60); tag(270, 650, TX['hears'], A, dx=140, dy=60)
    else:
        mini(270, 650, 0, t)
    tt = TX['inside'] if i == 3 else TX['titles'].get(i, '')
    if tt: stxt(270, 89, tt, 39, W_, 3)
    return im

def frame(t):
    i, u, p = phase(t)
    if 3 <= i <= 10:
        im = inside_frame(t, i, u, p)
        if i == 3 and u < .14: im = Image.blend(room_frame(t, 2, 1.), im, e(u / .14))
        return im
    return room_frame(t, i, u)

def sonidos(note, zap, rng):
    for k in range(6): note(at(0, .2) + .18 * k, .14, .012, 520 + 40 * (k % 2))
    note(FALL_T, .3, .07, 120, 50); note(FALL_T + .05, .3, .03, 0, decay=5, noise=12)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(4, .3), .08, .03, 1800); note(at(8, .5), .08, .04, 1800); note(at(10, .3), .08, .03, 2200)
    note(at(7, .4), .5, .014, 660, 330)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
