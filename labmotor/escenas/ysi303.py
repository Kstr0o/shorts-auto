# Escena: "¿Y si tu párpado subiera solo cada vez que masticas chicle?" (14 frases)
# 0-2 salón (chicle, el amigo lo ve) · 3-10 la cara por dentro: nervio del párpado, nervio de masticar, el cable cruzado
# 11-13 vuelta al salón: nombre, raro y sin dolor, un parpadeo de regalo
from base import *

TX = {
 'es': dict(hook='¿Tu ojo… baila?', inside='Dentro de tu cara', titles={4: 'El nervio del párpado', 5: 'El nervio de masticar',
        6: 'Antes de nacer', 7: 'Un cable cruzado', 8: 'La orden llega a los dos', 9: 'Masticas, sube', 10: 'Comer, chupar, de lado',
        11: 'Síndrome de Marcus Gunn', 12: 'Raro y sin dolor'},
        chew='ñam', friend='¡Tu ojo!', lid='Párpado', jaw='Mandíbula', brain='Cerebro', cross='Cruce', eat='Comer', suck='Chupar', side='De lado', card1='Un parpadeo de regalo',
        card2='con cada chicle'),
}[LANG]

ROOM = fondo('69-salon-lluvia')
INT = fondo('245-interior-nervio', .45)

NAME_T = wt(11, -1) - .05
ROOMCAM = (270, 520, 1.25)

def lid(x, y, m, up):
    """párpado izquierdo caído que sube 'up' (0..1)"""
    ex, ey = x - 37 * m, y + 6 * m
    h = lerp(20, 4, up) * m
    rect(ex - 26 * m, ey - 30 * m, 52 * m, 30 * m - 22 * m + h, SKIN, 10 * m)
    line([(ex - 24 * m, ey - 22 * m + h), (ex + 24 * m, ey - 22 * m + h)], K, 3 * m)

ARRANQUE = at(2, .5)   # fotograma 0: el problema ya pasando
def room_frame(t, i, u):
    camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    chew = max(0, sin(t * 7)) if i in (0, 1, 2, 13) else 0
    x, y, m = 330, 520, .8
    person(170, 560, .65, t + 1, eyes=eyes, look=1, coat='#6b6f86', scare=.4 * (i == 2), smile=i == 13)
    person(x, y, m, t, eyes=eyes, look=-.4, smile=i in (12, 13))
    lid(x, y, m, chew)
    if chew > .3: stag(*screen(x + 70, y + 70), TX['chew'], '#ff9ab8', 18)
    if i in (0, 2) and chew > .2: ring(x - 37 * m, y + 6 * m, 34, t)
    if i == 2 and u > .3: stag(*screen(170, 420), TX['friend'], Y, 22)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 38, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1 and u > .3: card(TX['card1'], TX['card2'])
    return im

# ---------- por dentro: dos nervios ----------
BR = (270, 180)
EYE = (340, 400); JAW = (190, 620)
N_LID = smooth([BR, (300, 260), (335, 330), EYE], closed=False, n=10)
N_JAW = smooth([BR, (210, 280), (140, 450), JAW], closed=False, n=10)
N_X = smooth([(146, 470), (250, 490), (330, 440)], closed=False, n=10)
def cumlen(p):
    c = [0.]
    for a, b in zip(p, p[1:]): c.append(c[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    return np.array(c)
def along(p, u):
    L = cumlen(p); s = clamp(u) * L[-1]; k = max(1, min(len(p) - 1, int(np.searchsorted(L, s))))
    f = (s - L[k - 1]) / max(1e-6, L[k] - L[k - 1]); return mix(p[k - 1], p[k], f)
def part(p, u): return [along(p, k / 30 * u) for k in range(31)]
def pulses(path, t, c, n=3, speed=.8):
    for j in range(n): q = along(path, (t * speed + j / n) % 1); dot(*q, 8, c, 2)
def face(lid_up, jaw_open):
    oval(270, 470, 200, 250, SKIN, 4); oval(270, 250, 200, 80, HAIR, 3)
    for s, ex in ((-1, 200), (1, 340)):
        oval(ex, 420, 40, 26, W_, 3); dot(ex, 422, 12, K)
    h = lerp(30, 6, lid_up)
    rect(300, 392, 80, h, SKIN, 8); line([(300, 392 + h), (380, 392 + h)], K, 4)
    oval(270, 600 + 14 * jaw_open, 50, 10 + 24 * jaw_open, '#8c2335', 3)
    oval(BR[0], BR[1] - 10, 90, 50, '#e48aa9', 3)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((200, 420, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    chew = max(0, sin(t * 6)) if i >= 8 else 0
    face(chew if i >= 8 else 0, chew)
    if i == 6: g = f(6.0, 6.9); line(part(N_LID, g), Y, 8); line(part(N_JAW, g), A, 8)
    else:
        if i >= 4: line(N_LID, Y, 8)
        if i >= 5: line(N_JAW, A, 8)
    if i >= 7:
        line(part(N_X, f(7.1, 7.7) if i == 7 else 1), A, 8)
        if i == 7: ring(250, 490, 40, t); tag(250, 490, TX['cross'], A, dy=70)
    if i == 4: tag(*EYE, TX['lid'], Y, dx=90, dy=-60); pulses(N_LID, t, Y)
    if i == 5: tag(*JAW, TX['jaw'], A, dx=-40, dy=80); pulses(N_JAW, t, A)
    if i >= 8: pulses(N_JAW, t, A); pulses(N_X, t, A, 2, 1.2)
    if i == 9 and chew > .3: ring(*EYE, 50, t)
    if i == 10:
        for k, s_ in enumerate((TX['eat'], TX['suck'], TX['side'])):
            if u > k * .25: tag(110 + 160 * k, 770, s_, Y)
    if 4 <= i <= 6: tag(*BR, TX['brain'], '#f4a6c4', dx=160)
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
    for k in range(4): note(at(1, .2 + .2 * k), .06, .02, 0, decay=8, noise=3)
    note(at(2, .4), .2, .03, 880)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(7, .4), .3, .03, 700, 1200)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
