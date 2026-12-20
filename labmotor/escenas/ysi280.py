# Escena: "¿Y si te rugieran las tripas tan fuerte que lo oyera toda la clase?" (14 frases)
# 0-2 aula en examen (silencio, rugido, todos se giran) · 3-10 tubo digestivo: la ola de limpieza, aire y jugos, sin comida que amortigüe
# 11-13 vuelta al aula: nombre, normal, truco
from base import *

TX = {
 'es': dict(hook='¿Quién ha sido?', inside='Por dentro', titles={4: 'Tubos que se mueven', 5: 'Cada hora y media', 6: 'Una ola de limpieza',
        7: 'Aire y jugos', 8: 'Burbujas en las curvas', 9: 'Sin comida, más ruido', 10: 'Hasta que comes', 11: 'Borborigmo',
        12: 'Le pasa a todo el mundo'},
        growl='GRRR', exam='EXAMEN', stomach='Estómago', gut='Intestinos', wave='Ola', air='Aire', juice='Jugos', empty='Vacío',
        food='Con comida', time='1 h 30', card1='Truco: desayuna antes del examen', card2='y harán menos ruido'),
}[LANG]

ROOM = painted('estallido.png', (40, 768, 472, 1536))
INT = dark()

NAME_T = wt(11, -1) - .05
GROWL_T = wt(2, 3)                # "suena"
ROOMCAM = (270, 600, 1.15)

def growl(x, y, a, t):
    for k in range(3):
        ph = (t * 1.3 + k / 3) % 1
        dot(x, y, 20 + 90 * ph, None, 4, col(Y, a * (1 - ph)))
    stxt(*screen(x + 120, y - 20 + 4 * sin(t * 14)), TX['growl'], 32, col(Y, a), 3)

def desk(x, y, w=150):
    rect(x - w / 2, y, w, 22, '#c98f4f', 6, 3); rect(x - w / 2 + 8, y + 22, w - 16, 60, '#9a6534', 4, 3)

def room_frame(t, i, u):
    camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    g = (clamp((t - GROWL_T) / .2) * (1 - clamp((t - GROWL_T - 1.4) / .4))) if i == 2 else (.8 if i == 0 else 0)
    turn = e((t - GROWL_T - .3) / .3) if i == 2 else (1 if i == 0 else 0)
    # compañeros detrás (más pequeños) que se giran
    for k, (x, y) in enumerate([(110, 400), (430, 400)]):
        person(x, y, .55, t + k, eyes=eyes, look=(1 if x < 270 else -1) * .8 * turn, scare=.25 * turn, coat=['#c0563d', '#6b6f86'][k], sit=1)
        desk(x, y + 95, 120)
    blush = g > .3 or i == 11
    person(270, 560 + 2 * sin(t * 2.4), .85, t, eyes=eyes, sit=1, down=.7 if i in (1, 13) else .2, scare=.35 * g, grimace=.5 * blush, smile=i == 13)
    desk(270, 690, 190)
    rect(225, 672, 90, 26, W_, 3, 2); stxt(*screen(270, 685), TX['exam'], 14, K, 0)
    if g > 0: growl(270, 650, g, t)
    if i == 1: stxt(*screen(430, 300), '...', 40, col(W_, .7), 3)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 50, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 38, W_, 3)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- por dentro: estómago e intestinos ----------
GUT = smooth([(300, 330), (330, 380), (300, 420), (190, 430), (160, 470), (200, 505), (330, 505), (370, 540), (330, 575), (190, 575),
              (160, 610), (200, 645), (340, 645), (380, 680), (340, 715), (220, 715)], closed=False, n=10)
def cumlen(p):
    c = [0.]
    for a, b in zip(p, p[1:]): c.append(c[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    return np.array(c)
GL = cumlen(GUT)
def along(u):
    s = clamp(u) * GL[-1]; k = max(1, min(len(GUT) - 1, int(np.searchsorted(GL, s))))
    f = (s - GL[k - 1]) / max(1e-6, GL[k] - GL[k - 1]); return mix(GUT[k - 1], GUT[k], f)
def gut(t, wave_u, food, bubbles, loud):
    body([(130, 180), (410, 180), (450, 300), (440, 760), (100, 760), (90, 300)], '#d98a72', '#ffc49a', 4)     # tronco
    body([(220, 220), (300, 200), (350, 240), (345, 300), (300, 335), (250, 320), (230, 280)], '#e98aa0', K, 4)   # estómago
    U = GL / GL[-1]
    for k in range(len(GUT) - 1):
        w = 30
        if wave_u is not None: w *= 1 - .7 * math.exp(-((U[k] - wave_u) * GL[-1] / 30) ** 2)
        line([GUT[k], GUT[k + 1]], K, w + 6); dot(*GUT[k], (w + 6) / 2, K)
    for k in range(len(GUT) - 1):
        w = 30
        if wave_u is not None: w *= 1 - .7 * math.exp(-((U[k] - wave_u) * GL[-1] / 30) ** 2)
        line([GUT[k], GUT[k + 1]], '#f4a3b4', w); dot(*GUT[k], w / 2, '#f4a3b4')
    if food:
        for k in range(9): dot(*along(.05 + k * .1), 9, '#b7793f', 2)
    if bubbles and wave_u is not None:
        for k in range(6):
            q = along(wave_u + .02 + .015 * k); dot(q[0] + 4 * sin(t * 9 + k), q[1] + 4 * cos(t * 8 + k), 6 + 2 * (k % 2), W_, 1.5)
    if loud > 0:
        q = along(min(.95, (wave_u or .5) + .04))
        for k in range(3):
            ph = (t * 1.5 + k / 3) % 1; dot(*q, 20 + 70 * ph * loud, None, 3, col(Y, loud * (1 - ph)))

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 600, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    wave_u = ((t * .09) % 1) if 6 <= i <= 10 else None
    if i == 9:
        cmp = u > .45
        gut(t, wave_u, cmp, True, .3 if cmp else 1.)
        tag(450, 300, TX['food'] if cmp else TX['empty'], '#b7793f' if cmp else Y, dx=-40, dy=-120)
    else:
        gut(t, wave_u, False, i >= 7, 1. if i == 8 else 0)
    if i == 4: tag(300, 260, TX['stomach'], '#f4a3b4', dx=150, dy=-80); tag(380, 620, TX['gut'], '#f4a3b4', dx=40, dy=110)
    if i == 5:
        dot(440, 230, 48, W_, 4); line([(440, 230), (440, 196)], K, 5); line([(440, 230), (466, 244)], K, 5)
        stag(*screen(440, 310), TX['time'], Y, 22)
    if i == 6 and wave_u is not None: q = along(wave_u); ring(*q, 32, t); tag(*q, TX['wave'], Y, dx=-130)
    if i == 7: tag(*along(wave_u + .05), TX['air'], W_, dx=150, dy=-30); tag(*along(wave_u + .05), TX['juice'], '#7cd992', dx=150, dy=30)
    if i == 8: ring(*along(min(.95, wave_u + .04)), 34, t)
    if i == 10:
        q = along(wave_u); ring(*q, 32, t)
        for k in range(3): arrow(along((wave_u - .1 * k - .08) % 1), along((wave_u - .1 * k - .03) % 1), col(Y, .7), 4)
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
    note(GROWL_T, 1.3, .05, 90, 60, decay=1.5); note(GROWL_T + .2, 1.0, .03, 0, decay=2, noise=40)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(5): note(at(8, .2 + .12 * k), .1, .02, 300 + 60 * (k % 3), 200)
    note(at(9, .1), 1.0, .03, 80, 60, decay=1.5)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
