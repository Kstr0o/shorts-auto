# Escena: "¿Y si tosieras cada vez que te limpias el oído?" (14 frases)
# 0-2 salón (bastoncillo en la oreja y tos) · 3-10 el nervio vago: del oído a la garganta y los pulmones, y el aviso confundido
# 11-13 vuelta al sofá: nombre, pocas personas, consejo
from base import *

TX = {
 'es': dict(hook='¿Tos por la oreja?', inside='Por dentro', titles={4: 'El nervio vago', 5: 'Garganta y pulmones', 6: 'Vigila al respirar',
        7: 'Algo roza: ¡tos!', 8: 'Rozas el oído', 9: '¿De dónde viene?', 10: 'Y toses', 11: 'Reflejo de Arnold', 12: 'Unas pocas de cada cien'},
        cough='COF COF', vagus='Nervio vago', ear='Oído', throat='Garganta', lungs='Pulmones', brain='Cerebro', swab='Bastoncillo',
        crumb='Miga', card1='Ojo: los médicos no aconsejan', card2='meter bastoncillos en el oído'),
}[LANG]

ROOM = fondo('68-salon-chimenea')
INT = fondo('244-interior-oido', .45)

NAME_T = wt(11, -1) - .05
COUGH_T = wt(2, -2)               # "la tos"
ROOMCAM = (270, 600, 1.3)

def sofa():
    rect(70, 540, 400, 160, '#2f6f78', 34, 4)
    for j in range(3): rect(92 + j * 122, 560, 114, 120, '#3c8590', 26, 3)
    for x0 in (36, 420): rect(x0, 606, 84, 166, '#2a636c', 30, 4)
    rect(96, 680, 348, 44, '#4b98a2', 18, 4); rect(86, 716, 368, 56, '#245860', 12, 4)

def coughs(x, y, a, t):
    for j in range(2):
        ph = (t * 1.6 + j / 2) % 1
        stxt(*screen(x - 30 * j - 30 * ph, y - 50 * ph - 25 * j), TX['cough'], 26, col(W_, (1 - ph) * a), 3)

ARRANQUE = COUGH_T + .1   # fotograma 0: el problema ya pasando
def room_frame(t, i, u):
    if i == 2: camset(*mix(ROOMCAM, (240, 560, 1.6), e(u / .4)))
    else: camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    x, y, m = 270, 514, 1.
    swab = i in (0, 1, 2)
    cg = (clamp((t - COUGH_T + .1) / .2) if i == 2 else 0) or (1. if i == 0 and u > .4 else 0)
    sofa()
    ear = (x - 88 * m, y + 13 * m)
    tips = person(x, y + 2 * sin(t * 2.4) + 4 * sin(t * 20) * cg, m, t, eyes=0 if cg > .3 and sin(t * 9) > 0 else eyes, sit=1, look=-.3,
                  reachL=(ear[0] + 6, ear[1] + 8), reach=.97 if swab else 0, scare=.3 * cg, tilt=-.1 * cg, smile=i == 12, lap=.6 * (not swab))
    if swab:
        line([(ear[0] - 4, ear[1] + 2), (ear[0] - 50, ear[1] + 22)], W_, 5); dot(ear[0] - 2, ear[1] + 1, 6, W_, 1.5); dot(ear[0] - 52, ear[1] + 23, 6, W_, 1.5)
        if i == 1 and u > .5: tag(*ear, TX['swab'], W_, dx=-60, dy=-90)
    if cg: coughs(x - 40, y - 60, cg, t); ring(x, y + 50, 40, t)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 48, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 38, W_, 3)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- por dentro: cabeza, cuello y pulmones con el nervio vago ----------
STEM = (270, 290); EAR = (128, 300); THROAT = (270, 450); LL = (200, 610); LR = (340, 610)
def cumlen(p):
    c = [0.]
    for a, b in zip(p, p[1:]): c.append(c[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    return np.array(c)
def along(p, u):
    L = cumlen(p); s = clamp(u) * L[-1]; k = max(1, min(len(p) - 1, int(np.searchsorted(L, s))))
    f = (s - L[k - 1]) / max(1e-6, L[k] - L[k - 1]); return mix(p[k - 1], p[k], f)
EARB = smooth([STEM, (200, 320), EAR], closed=False, n=10)
TRUNK = smooth([STEM, (292, 360), (292, 430), THROAT], closed=False, n=10)
LUNGB = smooth([THROAT, (300, 500), (320, 560), LR], closed=False, n=10)
LUNGA = smooth([THROAT, (250, 500), (220, 560), LL], closed=False, n=10)
def pulses(path, t, c, n=4, a=1.):
    for j in range(n):
        q = along(path, (t * .7 + j / n) % 1); dot(*q, 10, col(c, .25 * a)); dot(*q, 5.5, col(c, a), 1.5)
def anatomy(t, vag):
    for cx in (LL, LR): oval(*cx, 75, 115, '#e98aa0', 4)
    tube([(270, 420), (270, 520)], '#f1d2c0', 26, 3)
    rect(225, 380, 90, 120, '#ffa772', 20, 0)
    oval(270, 250, 150, 140, '#ffa772', 4)
    oval(270, 200, 110, 70, '#e48aa9', 3)
    oval(EAR[0] - 10, EAR[1], 22, 30, '#ffa772', 4); line([(EAR[0] - 10, EAR[1]), (EAR[0] + 20, EAR[1])], '#7a3b2e', 8)
    curve((225, 350), (270, 372), (315, 350), K, 5)
    if vag > 0:
        for path in (EARB, TRUNK, LUNGA, LUNGB): line(path, col(Y, .9 * vag), 6)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((140, 300, 2.4), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    vag = f(4.1, 4.5) if i <= 4 else 1
    anatomy(t, vag)
    if i == 4: tag(*EAR, TX['ear'], W_, dx=-20, dy=-80); tag(292, 400, TX['vagus'], Y, dx=150)
    if i == 5: tag(*THROAT, TX['throat'], W_, dx=150); tag(*LR, TX['lungs'], '#ff8c95', dx=90, dy=130); pulses(TRUNK, t, Y); pulses(LUNGA, t, Y); pulses(LUNGB, t, Y)
    if i == 6:
        for j in range(3):   # aire que entra
            ph = (t * .8 + j / 3) % 1; dot(270, lerp(370, 520, ph), 6, col(A, 1 - ph))
        ring(*THROAT, 30, t)
    if i == 7:
        k = e(u / .4); dot(270 + 10 * sin(t * 6), lerp(360, 440, k), 9, '#d9a066', 2); tag(*THROAT, TX['crumb'], '#d9a066', dx=-130)
        pulses(list(reversed(TRUNK)), t, A)
        if u > .55: stxt(*screen(270, 330), TX['cough'], 34, Y, 3)
    if i == 8:
        rect(EAR[0] - 130, EAR[1] - 4, 110, 10, W_, 4, 2); dot(EAR[0] - 18, EAR[1] + 1, 9, W_, 2); ring(*EAR, 26, t)
        pulses(list(reversed(EARB)), t, Y)
    if i == 9:
        pulses(list(reversed(EARB)), t, Y); stxt(*screen(270 + 4 * sin(t * 3), 120), '?', 60, Y, 4)
        tag(270, 200, TX['brain'], '#f4a6c4', dx=150, dy=-50)
    if i == 10:
        pulses(TRUNK, t, A); coughs(300, 360, 1, t); ring(*THROAT, 30, t)
    tt = TX['inside'] if i == 3 else TX['titles'].get(i, '')
    if tt: stxt(270, 89 if i != 9 else 60, tt, 39, W_, 3)
    return im

def frame(t):
    i, u, p = phase(t)
    if 3 <= i <= 10:
        im = inside_frame(t, i, u, p)
        if i == 3 and u < .14: im = Image.blend(room_frame(t, 2, 1.), im, e(u / .14))
        return im
    return room_frame(t, i, u)

def sonidos(note, zap, rng):
    for k in range(2): note(COUGH_T + .32 * k, .2, .05, 0, decay=5, noise=5)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(2): note(at(7, .6) + .3 * k, .2, .04, 0, decay=5, noise=5)
    note(at(8, .3), .3, .012, 0, decay=4, noise=40)
    note(at(9, .4), .3, .014, 500, 700)
    for k in range(2): note(at(10, .5) + .3 * k, .2, .05, 0, decay=5, noise=5)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
