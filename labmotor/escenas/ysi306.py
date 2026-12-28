# Escena: "¿Y si te despertaras con la mano más grande que la puerta?" (14 frases)
# 0-2 dormitorio de noche con fiebre (el cuarto se aleja, como de juguete) · 3-10 el cerebro calcula tamaños y se equivoca
# 11-13 vuelta: nombre y último golpe (mide la mano con la puerta)
from base import *

TX = {
 'es': dict(hook='¿Esa mano es MÍA?', inside='Dentro de tu cerebro', titles={4: 'Los ojos ven formas', 5: 'La calculadora de atrás',
        6: 'Fiebre alta', 7: 'Cuentas mal', 8: 'Paredes lejos, manos enormes', 9: 'El error es del cerebro', 10: 'Y de golpe, se va',
        11: 'Síndrome de Alicia', 12: 'Niños, fiebre o migraña'},
        fever='39,5 °C', eye='Ojo', zone='Calcula tamaños', see='Lo que ves', feel='Lo que sientes', real='Real', wrong='Calculado',
        ok='Ojos: bien', card1='Mano: 18 cm', card2='Puerta: 2 metros. Bien.'),
}[LANG]

ROOM = fondo('65-dormitorio-madrugada')
INT = fondo('242-interior-cerebro', .45)

NAME_T = wt(11, -1) - .05

def thermo(x, y):
    rect(x - 8, y - 50, 16, 80, W_, 8, 3); dot(x, y + 34, 14, '#e0505a', 3); rect(x - 3, y - 30, 6, 60, '#e0505a', 3)

def hand(x, y, s, t):                                             # la mano gigante, con el brazo que sale del personaje
    w = .06 * sin(t * 3)
    tube([(330, 575), (x, y + 60 * s)], '#2a9d9a', 44 * s, 4)
    for a, l in [(-.42, 118), (-.14, 140), (.13, 134), (.40, 108)]:
        tube([(x + 60 * s * sin(a * 1.5), y - 30 * s), (x + l * s * sin(a + w), y - l * s * cos(a + w))], SKIN, 30 * s, 4)
    tube([(x - 30 * s, y + 25 * s), (x - 105 * s, y - 35 * s)], SKIN, 32 * s, 4)
    oval(x, y + 10 * s, 58 * s, 62 * s, SKIN, 4)

def room_frame(t, i, u):
    shrink = e(u / .6) if i == 2 else (1 if i == 0 else 0)
    camset(270, 480, lerp(1., .62, shrink))
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    camset(270, 480, 1.)
    sick = i <= 2
    person(210, 470, .8, t, eyes=eyes * (.7 if sick else 1), sit=1, scare=.4 * shrink, grimace=.3 * sick, smile=i == 13)
    body([(60, 640), (250, 615), (440, 630), (540, 670), (540, 980), (40, 980)], '#4f9a86', '#7cc4ad', 4)
    if sick:
        thermo(60, 560); stag(*screen(90, 640), TX['fever'], '#ff6b6b', 22)
        for k in range(2): dot(150 + 120 * k, 430 + 6 * sin(t * 3 + k), 6, '#9fd8ef')
    if shrink > .1: hand(405, 420, 1.55 * shrink, t)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 44, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 38, W_, 3)
    if i == N - 1 and u > .3: card(TX['card1'], TX['card2'])
    return im

# ---------- por dentro: la calculadora de tamaños ----------
def head():
    oval(270, 420, 210, 200, None, 5, '#ffa772')
    oval(240, 390, 150, 110, '#e48aa9', 4)
    oval(130, 440, 36, 24, W_, 3); dot(130, 440, 11, K)
def zone(lit, glitch, t):
    c = '#ff6b6b' if glitch else Y
    dot(340, 400, 46 + 4 * sin(t * 5) * lit, col(c, .3 + .7 * lit), 3)
def box(s, x=270, y=720, c=W_):
    rect(x - 60 * s, y - 50 * s, 120 * s, 100 * s, None, 8, 4, c)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((130, 440, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    head()
    glitch = i in (6, 7, 8, 9)
    zone(1 if i >= 5 else 0, glitch, t)
    if i == 4:
        for k in range(4):
            ph = (t * .7 + k / 4) % 1; dot(lerp(130, 310, ph), lerp(440, 405, ph), 7, A)
        tag(130, 440, TX['eye'], W_, dy=60)
    if i == 5:
        tag(340, 400, TX['zone'], Y, dy=-90)
        arrow((150, 440), (300, 410), A, 5); arrow((340, 700), (340, 450), '#7cd992', 5)
        tag(130, 490, TX['see'], A, dy=40); tag(340, 700, TX['feel'], '#7cd992', dy=40)
    if i == 6:
        thermo(470, 200); stag(*screen(440, 150), TX['fever'], '#ff6b6b', 22)
        for j in range(2): bolt((470, 240), (350, 390), t, '#ff6b6b', 3, j)
    if i == 7:
        box(1, 170); tag(170, 720, TX['real'], W_, dy=-70)
        box(.45 + .1 * sin(t * 4), 380, c='#ff6b6b'); tag(380, 720, TX['wrong'], '#ff6b6b', dy=-70)
    if i == 8:
        box(lerp(1, .4, (t * .4) % 1), c='#ff6b6b')
        for s in (-1, 1): dot(270 + 150 * s, 720, 40 + 10 * sin(t * 2), SKIN, 3)
    if i == 9:
        tag(130, 440, TX['ok'], '#7cd992', dy=60); ring(340, 400, 60, t, '#ff6b6b')
    if i == 10:
        dot(440, 250, 44, W_, 4); line([(440, 250), (440 + 30 * cos(t * 3), 250 + 30 * sin(t * 3))], K, 5)
        box(lerp(.4, 1, e(u / .8)))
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
    note(at(2, .1), 1.2, .02, 400, 150)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(6, .2), .4, .02, 800, 500)
    note(at(8, .1), 1.0, .015, 300, 120)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
