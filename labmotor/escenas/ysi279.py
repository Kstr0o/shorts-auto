# Escena: "¿Y si te despertaras con una mano que no puedes levantar?" (14 frases)
# 0-2 dormitorio (brazo colgando, por la mañana la mano cae) · 3-10 corte del brazo: nervio radial, el borde lo aplasta, órdenes cortadas
# 11-13 vuelta: nombre, de dónde viene, médico
from base import *

TX = {
 'es': dict(hook='¿Mano dormida?', inside='Dentro del brazo', titles={4: 'El nervio radial', 5: 'Muñeca y dedos', 6: 'El borde aprieta',
        7: 'Sin riego', 8: 'Órdenes cortadas', 9: 'Puño sí, muñeca no', 10: 'Semanas', 11: 'Parálisis del sábado noche',
        12: 'Tras una fiesta'},
        nerve='Nervio radial', bone='Hueso', edge='Borde de la cama', up='Arriba', fist='Puño', wrist='Muñeca', brain='Cerebro',
        weeks='Semanas', card1='¿Te pasa?', card2='Que te vea un médico cuanto antes'),
}[LANG]

ROOM = painted('estallido.png', (40, 0, 472, 768))
INT = Image.blend(painted('estallido.png', (552, 768, 984, 1536)), Image.new('RGB', (1080, 1920), K), .45)

NAME_T = wt(11, 3) - .05          # "sábado"
ROOMCAM = (290, 580, 1.25)

def blanket():
    body([(110, 650), (250, 625), (420, 640), (520, 680), (540, 980), (90, 980)], '#4f9a86', '#7cc4ad', 4)

def droop_hand(x, y, droop, s=1.):
    """mano que cuelga de la muñeca: droop 0 = recta hacia delante, 1 = caída"""
    a = lerp(-.1, 1.35, droop)
    tip = (x + 34 * s * cos(a), y + 34 * s * sin(a))
    tube([(x, y), tip], SKIN, 22 * s, 2.5 * s)
    for k in (-1, 0, 1):
        q = (tip[0] + 9 * s * cos(a) - 6 * k * s * sin(a), tip[1] + 9 * s * sin(a) + 6 * k * s * cos(a))
        dot(*q, 5 * s, SKIN, 1.5 * s)

def rotated(fn, pivot, deg, im):
    """dibuja fn() en una capa y la gira 'deg' grados alrededor de pivot (mundo); vuelve al lienzo im"""
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); canvas(layer); fn()
    px, py = screen(*pivot)
    layer = layer.rotate(deg, Image.Resampling.BICUBIC, center=(px * S, py * S))
    im.paste(layer, (0, 0), layer); canvas(im)

def room_frame(t, i, u):
    camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    asleep = i == 1
    lift = e((u - .2) / .4) if i == 2 else (1 if i in (0, 11) else 0)
    hand_t = mix((170, 650), (190, 570), lift)
    if i == 1:   # tumbado en la cama, con el brazo colgando por el borde
        hx, hy = 215, 610
        rotated(lambda: person(hx, hy, .85, t, eyes=0, reachL=(hx - 200, hy + 30), reach=1.), (hx, hy), 90, im)
        zzz(255, 520, t)
        if u > .4: ring(287, 690, 40, t); tag(287, 690, TX['edge'], '#7cc4ad', dx=150, dy=-20)
    elif i in (0, 2, 11):
        person(300, 520 + 3 * sin(t * 1.6), .9, t, eyes=0 if asleep else eyes, sit=1, tilt=.18 * asleep, reachL=hand_t, reach=1.,
               scare=.3 * lift * (i == 2), down=.6 * lift, look=-.5 * lift)
        blanket()
        droop_hand(hand_t[0] - 14, hand_t[1] + 4, 1, .9)
        if lift > .5: ring(hand_t[0] - 4, hand_t[1] + 24, 34, t)
    else:
        person(300, 520 + 3 * sin(t * 1.6), .9, t, eyes=eyes, sit=1, lap=.6, smile=i == 13)
        blanket()
        if i == 12:
            for k in range(3): dot(120 + 40 * k, 300 - 12 * k + 6 * sin(t * 3 + k), 8, [Y, A, '#ff9bd2'][k], 2)   # confeti de fiesta
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 40, Y, 4, 500)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- corte del brazo (horizontal) ----------
SH, EL, WR = (30, 420), (300, 440), (430, 450)
BONE = [(40, 430), (300, 446)]
NERVE = smooth([(20, 380), (90, 400), (150, 470), (200, 470), (240, 400), (300, 420), (380, 440), WR], closed=False, n=10)
PIN = (175, 478)
def cumlen(p):
    c = [0.]
    for a, b in zip(p, p[1:]): c.append(c[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    return np.array(c)
NL = cumlen(NERVE)
def along(u):
    s = clamp(u) * NL[-1]; k = max(1, min(len(NERVE) - 1, int(np.searchsorted(NL, s))))
    f = (s - NL[k - 1]) / max(1e-6, NL[k] - NL[k - 1]); return mix(NERVE[k - 1], NERVE[k], f)
UPIN = NL[int(np.argmin([hypot(x - PIN[0], y - PIN[1]) for x, y in NERVE]))] / NL[-1]
def arm(t, droop, fist, press, block, dim):
    body([(-40, 360), (120, 352), (300, 380), (440, 410), (440, 500), (300, 512), (120, 508), (-40, 500)], '#d98a72', '#ffc49a', 4)
    tube(BONE, '#f1e6cf', 30, 2); tube([(300, 446), (430, 456)], '#e4d6bb', 18, 2)
    line(NERVE, K, 12); line(NERVE, tuple(round(v) for v in mix((255, 213, 74), (150, 140, 110), dim)), 8)
    # mano (pivota en la muñeca)
    a = lerp(-.05, 1.25, droop)
    def R(dx, dy): return (WR[0] + dx * cos(a) - dy * sin(a), WR[1] + dx * sin(a) + dy * cos(a))
    poly([R(0, -38), R(70, -36), R(76, 34), R(0, 40)], '#d98a72', 4)
    for k in range(4):
        L = lerp(60, 22, fist); y0 = -28 + 19 * k
        tube([R(70, y0), R(70 + L, y0 + 4 * fist)], '#d98a72', 14, 3)
    # mensajes del cerebro a la mano
    for j in range(6):
        u = (t * .35 + j / 6) % 1
        if block > .5 and u > UPIN - .02: u = UPIN - .03 - .02 * (j % 3)
        x, y = along(u); dot(x, y, 9, col(A, .25)); dot(x, y, 5, A, 1.5)
    if press > .01:
        dy = 120 * (1 - press)
        rect(100, 500 + dy, 170, 160, '#3f8270', 14, 4); line([(100, 500 + dy), (270, 500 + dy)], '#7cc4ad', 6)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((430, 450, 2.2), (240, 480, 1.0), e(u / .8)))
    elif 6 <= i <= 8: camset(*mix((240, 480, 1.), (200, 470, 1.4), f(6, 6.4)))
    else: camset(240, 480, 1.)
    im = background(INT); canvas(im)
    press = f(6.1, 6.5) * (1 - f(9.9, 10.3))
    block = f(8.0, 8.3) * (1 - f(10.2, 10.6))
    droop = lerp(0, 1, f(8.3, 8.7)) * (1 - f(10.3, 10.9))
    if i == 5: droop = .5 + .5 * sin(t * 3)                # sube y baja: la muñeca funciona
    fist = (f(9.1, 9.4) * (1 - f(9.9, 10.1))) if i == 9 else 0
    arm(t, droop, fist, press, block, f(7.2, 7.6) * (1 - f(10.2, 10.6)))
    if i == 4: tag(150, 470, TX['nerve'], Y, dy=-150); tag(220, 440, TX['bone'], W_, dy=110)
    if i == 5: tag(470, 450, TX['wrist'], A, dy=-110); arrow((520, 470), (520, 400), A, 4)
    if i in (6, 7): tag(185, 600, TX['edge'], '#7cc4ad', dy=60); ring(*PIN, 30, t)
    if i == 7:
        for k in range(3): dot(PIN[0] - 30 + 30 * k, PIN[1] - 60 + 5 * sin(t * 3 + k), 6, col('#ff5c6c', .5), 1)
    if i == 8: tag(60, 380, TX['brain'], '#f4a6c4', dy=-60); stxt(*screen(PIN[0], PIN[1] - 70), 'X', 46, '#ff7a6b', 4)
    if i == 9: tag(510, 450, TX['fist'], '#7cd992', dy=-100); tag(510, 450, TX['wrist'], '#ff7a6b', dy=100)
    if i == 10:
        for k in range(4):
            rect(70 + 105 * k, 610, 80, 70, W_ if k <= u * 4 else '#9aa7b8', 8, 3); rect(70 + 105 * k, 610, 80, 18, '#ff7a6b', 4)
        tag(270, 700, TX['weeks'], W_)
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
    note(at(2, .6), .5, .014, 400, 200)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(6, .3), .3, .05, 120, 50)
    note(at(8, .5), .3, .02, 600, 300)
    for k in range(4): note(at(10, .1 + .22 * k), .12, .014, 520 + 80 * k)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
