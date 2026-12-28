# Escena: "¿Y si buscaras tus gafas por toda la casa llevándolas puestas?" (14 frases)
# 0-2 salón (no las encuentra, mesa, sofá, cocina) · 3-10 el mapa del cerebro: lo que no cambia se borra, la búsqueda mira fuera
# 11-13 vuelta al salón: nombre, el móvil, tócate la cara
from base import *

TX = {
 'es': dict(hook='¿Dónde están?', inside='Dentro de tu cerebro', titles={4: 'Muchísima información', 5: 'Lo que no cambia, fuera',
        6: 'Siempre en el mismo sitio', 7: 'Borradas del mapa', 8: 'Ni el roce', 9: 'Buscas fuera', 10: 'Delante de ti',
        11: 'Adaptación sensorial', 12: '¿Y el móvil?'},
        table='Mesa', sofa='Sofá', kitchen='Cocina', no='No', glasses='Gafas', same='Igual', touch='Roce', here='¡Aquí!',
        search='Búsqueda', phone='¿Móvil?', card1='Antes de volverte loco', card2='tócate la cara'),
}[LANG]

ROOM = fondo('01-salon-dia')
INT = fondo('242-interior-cerebro', .45)

NAME_T = wt(11, -1) - .05
ROOMCAM = (270, 480, 1.)
PX, PY, PM = 300, 540, .78

def glasses(x, y, m, look=0, a=1.):
    c = col('#2b2b3a', a)
    for s in (-1, 1): dot(x + (37 * s + 7 * look) * m, y + 6 * m, 28 * m, None, 5 * m, c)
    line([(x + (-9 + 7 * look) * m, y + 2 * m), (x + (9 + 7 * look) * m, y + 2 * m)], c, 5 * m)

ARRANQUE = at(2, .92)   # fotograma 0: el problema ya pasando
def room_frame(t, i, u):
    camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    look = sin(t * 2.2) if i in (1, 2) else 0
    touch = e(u / .4) if i == 13 else 0
    person(PX, PY, PM, t, eyes=eyes, look=look, scare=.3 * (i == 2), grimace=.4 * (i in (1, 2)), smile=i == 13,
           reachL=(PX - 30 * PM, PY + 6 * PM), reach=touch, phone=1 if i == 12 else 0)
    glasses(PX, PY, PM, look)
    if i == 2:
        for k, (s_, x, y) in enumerate([(TX['table'], 110, 420), (TX['sofa'], 150, 650), (TX['kitchen'], 450, 400)]):
            if u > k * .3: stag(*screen(x, y), s_ + ': no', '#ff6b6b', 22)
    if i == 1: stxt(*screen(420, 380), '?', 60, Y, 4)
    if i == 12:
        stxt(270, 95, TX['titles'][12], 40, W_, 3)
        stag(*screen(430, 420), TX['phone'], W_, 22)
    if i == 13 and u > .4: tag(PX, PY - 40, TX['here'], Y, dx=120, dy=-60); ring(PX, PY + 6, 70, t)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 44, Y, 4)
    if i == N - 1 and u > .5: card(TX['card1'], TX['card2'])
    return im

# ---------- por dentro: el mapa del cerebro ----------
ITEMS = [(110, 330, 'table'), (430, 330, 'sofa'), (110, 640, 'kitchen')]
FACE = (270, 480)
def face(gl_a):
    oval(*FACE, 80, 90, SKIN, 4); oval(FACE[0], FACE[1] - 70, 80, 40, HAIR, 3)
    for s in (-1, 1): dot(FACE[0] + 30 * s, FACE[1], 8, K)
    if gl_a > 0: glasses(FACE[0], FACE[1] - 6, .82, 0, gl_a)
def item(x, y, k, a=1., grey=False):
    c = '#6d8fa6' if grey else W_
    rect(x - 50, y - 30, 100, 60, col('#0f1a33', .85), 12, 3, c)
    stxt(*screen(x, y), TX[k], 20, col(c, a), 0)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 480, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    gl_a = 1 - .9 * f(7.1, 7.8) if i <= 7 else .1
    face(gl_a)
    if i in (4, 5):
        for k in range(14):
            ph = (t * .8 + k / 14) % 1; a = 2 * pi * k / 14
            q = (FACE[0] + (100 + 160 * ph) * cos(a), FACE[1] + (100 + 200 * ph) * sin(a))
            grey = i == 5 and k % 3 != 0
            dot(*q, 7, '#6d8fa6' if grey else A)
        if i == 5: tag(430, 760, TX['same'] + ': fuera', '#6d8fa6', n=22)
    if i == 6:
        ring(FACE[0], FACE[1] - 6, 70, t); tag(FACE[0], FACE[1] - 100, TX['same'], Y, dy=-40)
    if i == 7:
        for x, y, k in ITEMS[:3]: item(x, y, k)
    if i == 8:
        for s in (-1, 1):
            q = (FACE[0] + 80 * s, FACE[1] - 4)
            dot(*q, 14 + 4 * sin(t * 6), col(Y, max(0, 1 - u * 1.3)))
        tag(FACE[0] + 80, FACE[1], TX['touch'], Y, dx=60, dy=-60)
    if i in (9, 10):
        for x, y, k in ITEMS[:3]: item(x, y, k)
        a = t * 1.6
        def P(r, d): return (FACE[0] + r * cos(a + d), FACE[1] + r * sin(a + d))
        poly([P(110, -.2), P(320, -.35), P(320, .35), P(110, .2)], col(Y, .25))
        tag(FACE[0], FACE[1] + 240, TX['search'], Y)
        if i == 10:
            glasses(FACE[0], FACE[1] - 6, .82, 0, .5 + .5 * sin(t * 8))
            tag(FACE[0], FACE[1] - 90, TX['here'], '#ff6b6b', dy=-40)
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
    for k in range(3): note(at(2, .1 + .3 * k), .15, .03, 300, 200)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(7, .2), .5, .02, 700, 300)
    note(at(10, .3), .2, .03, 1200)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
