# Escena: "¿Y si oyeras tu nombre en una sala llena de ruido sin estar escuchando?" (14 frases)
# 0-2 fiesta en el salón (charla, alguien dice tu nombre, te giras) · 3-10 el filtro del cerebro: portero, lista, alarma
# 11-13 vuelta a la fiesta: nombre, palabras parecidas, cierre
from base import *

TX = {
 'es': dict(hook='¿Te han llamado?', inside='Dentro de tu cerebro', titles={4: 'Todas las voces a la vez', 5: 'Solo pasa una', 6: 'El portero',
        7: 'Vigila por debajo', 8: 'Su lista', 9: '¡Alarma!', 10: 'Menos de medio segundo', 11: 'Efecto fiesta de cóctel',
        12: '¿Me llamaban?'},
        name='¡...tu nombre!', bla='bla bla', friend='Tu amigo', filt='Filtro', ears='Oídos', list1='1. Tu nombre', list2='2. ¡Cuidado!',
        list3='3. Tu móvil', time='0,5 s', similar='¿...tu nom-?', card1='Tu cerebro nunca deja de escuchar', card2='aunque tú no lo hagas'),
}[LANG]

ROOM = fondo('122-cafeteria')
INT = fondo('259-ondas-sonoras', .45)

NAME_T = wt(11, -1) - .05
CALL_T = wt(2, 5)                 # "nombre"
ROOMCAM = (270, 480, 1.)

def bubble(x, y, s, c=W_, n=20): stag(*screen(x, y), s, c, n)

def notes(t):
    for k in range(4):
        ph = (t * .4 + k / 4) % 1
        stxt(*screen(80 + 110 * k, 330 - 60 * ph), '♪', 30, col(Y, .7 * (1 - ph)), 2)

def room_frame(t, i, u):
    camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    turn = e((t - CALL_T - .1) / .25) if i == 2 else (1 if i in (0, 12) else 0)
    notes(t)
    person(440, 470, .45, t + 1, eyes=eyes, look=-1, coat='#c0563d', smile=1)
    person(140, 580, .66, t + 2, eyes=eyes, look=1, coat='#6b6f86', smile=1)
    person(310, 560, .74, t, eyes=eyes, look=lerp(-.8, 1, turn), scare=.35 * (i == 2) * turn, smile=i in (1, 13))
    if i in (1, 2) and turn < .5:
        bubble(150, 470, TX['bla'], W_)
    if (i == 2 and t > CALL_T - .1) or i == 0 or i == 12:
        stag(*screen(420, 390), TX['similar'] if i == 12 else TX['name'], Y, 22)
        ring(440, 470, 44, t)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 42, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- por dentro: el portero del cerebro ----------
GATE = (275, 470)
def brain(lit=0):
    oval(410, 470, 100, 140, '#e48aa9', 4)
    for a, b, c in [((340, 400), (400, 360), (470, 400)), ((330, 480), (410, 450), (490, 500)), ((345, 560), (410, 530), (475, 580))]:
        curve(a, b, c, '#b65a80', 5)
    if lit: dot(410, 470, 140, col('#ff6b6b', .25 * lit))
def gate(open_=0):
    rect(GATE[0] - 18, 330, 36, 280, '#2c3a5c', 8, 4, '#6d8fa6')
    for k in range(5):
        yy = 350 + 52 * k
        line([(GATE[0] - 10, yy), (GATE[0] + 10, yy)], '#9db0ea', 6)
def voices(t, n, passing, blocked=True):
    """burbujas que vienen de la izquierda; la de tu amigo pasa, el resto rebota en el filtro"""
    for k in range(n):
        ph = (t * .5 + k / n) % 1
        y = 360 + 40 * k % 240
        x = 40 + 230 * ph
        if k == 0 and passing:
            x = 40 + 370 * ph; c = '#7cd992'
        else:
            if blocked and x > GATE[0] - 40: x = GATE[0] - 40 - 20 * sin(ph * 20)
            c = '#9aa3b5'
        dot(x, y, 14, c, 3)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((330, 470, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    brain(lit=(1 if i == 9 else 0) * (.6 + .4 * sin(t * 12)))
    oval(40, 470, 26, 46, SKIN, 4)                              # oído
    if i >= 6: gate()
    if i == 4:
        voices(t, 8, False, blocked=False); tag(40, 470, TX['ears'], SKIN, dy=80)
    if i == 5: voices(t, 8, True, blocked=False); tag(200, 400, TX['friend'], '#7cd992', dy=-80)
    if i == 6: voices(t, 8, True); tag(*GATE, TX['filt'], '#9db0ea', dy=-180)
    if i == 7:
        voices(t, 8, True)
        for k in range(3): dot(GATE[0], 330 + 40 * k + 20 * sin(t * 3 + k), 6, col(Y, .8))   # el ojo del portero
        oval(GATE[0], 300, 26, 16, W_, 3); dot(GATE[0] + 6 * sin(t * 2), 300, 8, K)
    if i == 8:
        voices(t, 6, True)
        rect(90, 640, 360, 130, col('#0f1a33', .9), 16, 3, Y)
        for k, s_ in enumerate((TX['list1'], TX['list2'], TX['list3'])):
            stxt(*screen(270, 668 + 38 * k), s_, 26 if k == 0 else 22, Y if k == 0 else W_, 2)
    if i == 9:
        voices(t, 6, False)
        nx = lerp(60, 410, e(u / .5)); dot(nx, 470, 18, '#ff6b6b', 3)
        if u > .5: ring(410, 470, 110, t, '#ff6b6b')
    if i == 10:
        gate(); dot(410, 470, 18, '#ff6b6b', 3)
        rect(160, 650, 220, 90, col('#0f1a33', .9), 16, 3, Y); stxt(*screen(270, 695), TX['time'], 46, Y, 3)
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
    note(0, 2.5, .006, 0, decay=.5, noise=18)
    note(CALL_T, .3, .03, 880, 990)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(3): note(at(9, .1 + .15 * k), .12, .03, 1100)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
