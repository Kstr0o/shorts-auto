# Escena: "¿Por qué te da calambre el pomo de la puerta?" (14 frases)
# 0-2 salón (pasa arrastrando calcetines, calambre) · 3-5 escala atómica · 6-10 cuerpo cargado y chispa · 11-13 vuelta y truco de la llave
from base import *

def electron(x, y, r=7, a=1.):
    dot(x, y, r + 4, col(A, .22 * a)); dot(x, y, r, col(A, a), 1.4)
    line([(x - r * .5, y), (x + r * .5, y)], col(K, a), 2.2)

TX = {
 'es': dict(hook='¿Calambre?', titles={3: 'A escala diminuta', 4: 'Átomos', 5: 'Electrones arrancados', 6: 'Te vas cargando', 7: 'Carga extra',
        8: 'El metal', 9: 'El camino más corto', 10: '¡Chispa!', 11: 'Descarga electrostática'},
        sock='Calcetín', rug='Alfombra', atom='Átomo', electron='Electrón', charge='Carga', metal='Metal: los electrones corren', gap='Aire',
        card1='Truco: tócalo antes con una llave', card2='La chispa salta en la llave'),
 'en': dict(hook='Doorknob shock?', titles={3: 'On a tiny scale', 4: 'Atoms', 5: 'Electrons pulled off', 6: 'Building up charge', 7: 'Extra charge',
        8: 'The metal', 9: 'The shortest path', 10: 'Spark!', 11: 'Electrostatic discharge'},
        sock='Sock', rug='Rug', atom='Atom', electron='Electron', charge='Charge', metal='Metal: electrons move freely', gap='Air',
        card1='Trick: touch it with a key first', card2='The spark hits the key'),
}[LANG]

ROOM = painted('estallido.png', (552, 0, 984, 768))
INT = dark()

KNOB_R = (126, 640)   # doorknob in the room world
def door():
    rect(-40, 300, 178, 500, '#2c5b62', 6, 4)
    for yy in (330, 560): rect(-10, yy, 120, 190, '#336b73', 8, 3)
    rect(146, 290, 14, 512, '#d9cbb0', 4, 3)
    rect(108, 600, 24, 82, '#c99a35', 8, 3)
    dot(*KNOB_R, 17, GOLD, 3); dot(KNOB_R[0] - 5, KNOB_R[1] - 6, 5, '#fff1b8')
def rug():
    oval(300, 790, 250, 44, '#9c3f33', 4)
    oval(300, 790, 214, 32, '#c4573f', 0)
    for j in range(9): curve((110 + j * 45, 770), (120 + j * 45, 790), (112 + j * 45, 812), '#e48a5c', 3)


NAME_T = [w for w in words if w[0] == 11][-2][2] - .05
ZAP_T = wt(2, -3) if LANG == 'es' else wt(2, -2)    # "te pica el dedo" / "finger stings"

ROOMCAM = (240, 591, 1.3)

def room_frame(t, i, u):
    if i == 2:
        k = e((u - .78) / .22); camset(*mix(ROOMCAM, (150, 640, 2.4), k))
    elif i == 0: camset(lerp(250, 240, e(u)), 591, 1.3)
    else: camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    x = 300; step = 0; reach = 0; scare = 0; key = 0; rub = 0; grim = 0; smile = 0; look = -.4; down = 0
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    if i <= 1: step = 1; x = 300 + 12 * sin(t * 1.3); look = -.6; down = .5
    zap = 0
    if i == 2:
        reach = e((u - .05) / .45) * (1 - e((t - ZAP_T - .1) / .25))
        zap = clamp(1 - abs(t - ZAP_T - .05) / .18) if t > ZAP_T - .13 else 0
        scare = .7 * e((t - ZAP_T) / .15)
    if i == 11: rub = 1; grim = 1
    if i == 12: rub = 1 - e(u / .5); grim = 1 - e(u / .4); smile = u > .45; look = 0
    if i >= 13:
        smile = 1; key = 1; reach = e(u / .3) * .97
    rug(); door()
    target = (KNOB_R[0] + 34 + 12 * (i == 2), KNOB_R[1] + 2) if not key else (KNOB_R[0] + 60, KNOB_R[1] + 2)
    tips = person(x, 494 + 2 * sin(t * 2.4) - 3 * step * abs(sin(t * 7)), 1., t, eyes=eyes, look=look, down=down, scare=scare, smile=smile,
                  step=step, reachL=target, reach=reach, key=key, rubfinger=rub, grimace=grim)
    if i <= 1:   # little static crackles at the socks
        rng = np.random.default_rng(int(t * 8))
        for j in range(2):
            if rng.random() < .6:
                xx = x + rng.normal() * 30; yy = 772 + rng.normal() * 6
                line([(xx, yy), (xx + 5, yy - 6), (xx + 2, yy - 2), (xx + 8, yy - 10)], A, 2.5)
    if zap > 0:
        a = tips['finger']; b = (KNOB_R[0] + 14, KNOB_R[1] - 2)
        dot(*mix(a, b, .5), 46 * zap, col(W_, .35 * zap)); bolt(a, b, t, W_, 4)
        for j in range(8):
            ang = j * pi / 4; r = 20 + 30 * zap
            line([(b[0] + cos(ang) * r * .6, b[1] + sin(ang) * r * .6), (b[0] + cos(ang) * r, b[1] + sin(ang) * r)], Y, 3)
    if i == 2 and t > ZAP_T + .2: ring(*mix(tips['finger'], KNOB_R, .5), 30, t)
    if i == 11 and u > .4:
        for j in range(3):
            ph = (t * 1.4 + j / 3) % 1; fx, fy = tips['finger'] if 'finger' in tips else (x, 600)
    if i >= 13:
        kt = tips.get('key')
        if kt and .32 < u < .5:
            z = clamp(1 - abs(u - .38) / .1); bolt(kt, (KNOB_R[0] + 15, KNOB_R[1]), t, W_, 3); dot(*kt, 22 * z, col(W_, .4 * z))
    return im

# ---------- micro scene: sock rubbing the rug ----------
RUGA = [(95, 640), (205, 640), (315, 640), (425, 640)]
SOCKA = [(150, 400), (260, 400), (370, 400), (480, 400), (40, 400)]
def atom(x, y, t, n_e, ph=0, ex=()):
    dot(x, y, 46, col(W_, .05)); oval(x, y, 44, 20, None, 1.4, col(W_, .35))
    for a, b, c in [(-6, -4, '#ff695c'), (6, -3, '#9aa7b8'), (0, 6, '#ff695c'), (-5, 7, '#9aa7b8'), (7, 6, '#ff695c')]: dot(x + a, y + b, 7, c, 1.5)
    pts = []
    for k in range(n_e):
        ang = t * 2.4 + ph + k * 2 * pi / max(1, n_e)
        pts.append((x + 44 * cos(ang), y + 20 * sin(ang)))
    return pts
def micro(t, p, rub, moved):
    # bands
    sx = 26 * sin(t * 7) * rub
    rect(-20 + sx, 250, 600, 200, '#efe4cf', 0, 0)
    for r in range(4):
        for c in range(-1, 12):
            xx = c * 52 + sx + (r % 2) * 26; yy = 270 + r * 46
            line([(xx, yy), (xx + 13, yy + 26), (xx + 26, yy)], '#d8c9ad', 6)
    line([(-20, 452), (560, 452)], '#c8b896', 5)
    rect(-20, 600, 600, 220, '#b4553f', 0, 0)
    for c in range(30):
        xx = c * 20 + 6 * sin(c); curve((xx, 820), (xx + 8 * sin(c * 3), 700), (xx + 3, 598), '#d06a4c', 5)
    line([(-20, 598), (560, 598)], '#8a3a2c', 5)
    # atoms and electrons
    for k, (x, y) in enumerate(RUGA):
        pts = atom(x, y, t, 2, k)
        for j, q in enumerate(pts):
            if j == 1 and moved[k] > 0: continue
            electron(*q)
    for k, (x, y) in enumerate(SOCKA):
        pts = atom(x + sx, y, t, 2, k + 1)
        for q in pts: electron(*q)
    hops = []
    for k, (x, y) in enumerate(RUGA):
        if moved[k] <= 0: continue
        ang = t * 2.4 + k + pi
        a = (x + 44 * cos(ang), y + 20 * sin(ang))
        tx, ty = SOCKA[k][0] + sx + 30 * cos(t * 3 + k), SOCKA[k][1] + 40 + 10 * sin(t * 4 + k)
        q = mix(a, (tx, ty), e(moved[k])); q = (q[0], q[1] - 40 * sin(pi * moved[k]))
        electron(*q); hops.append(q)
    return hops

# ---------- body scene: charge builds up, then the spark ----------
KNOB_B = (92, 560)
BODYPTS = np.random.default_rng(3).random((46, 2))
def body_scene(t, p, charge, crowd, reach, spark, after):
    door_x = 40
    rect(-60, 120, door_x + 60, 840, '#1f3f46', 4, 3)
    rect(door_x, 110, 14, 860, '#3a5560', 3, 3)
    rect(54, 500, 30, 120, '#a8822e', 10, 3)
    dot(*KNOB_B, 34, GOLD, 3); dot(KNOB_B[0] - 10, KNOB_B[1] - 12, 9, '#fff1b8')
    for k in range(9):   # free electrons racing inside the metal
        ang = t * (5 + k % 3) + k * .7; r = 8 + 17 * ((k * 7) % 5) / 4
        electron(KNOB_B[0] + r * cos(ang), KNOB_B[1] + r * .8 * sin(ang), 4.2, .9)
    x, y, m = 318, 360, 1.25
    target = (KNOB_B[0] + 34 + 70 + 14, KNOB_B[1] + 4)
    tips = person(x, y + 2 * sin(t * 2.4), m, t, look=-.5, reachL=target, reach=reach, scare=.6 * spark, glow=charge)
    ft = tips['finger']
    n = int(len(BODYPTS) * charge)
    for k in range(n):
        bx = x - 65 + 130 * BODYPTS[k, 0] + 4 * sin(t * 3 + k); by = y + 80 * m + 200 * BODYPTS[k, 1] + 4 * cos(t * 2.6 + k)
        q = mix((bx, by), (ft[0] + 12 * cos(k * 2.3) + 10, ft[1] + 10 * sin(k * 1.7)), crowd * (.6 + .4 * ((k * 13) % 7) / 6))
        if after > 0: q = mix(q, (KNOB_B[0] + 10 * cos(k), KNOB_B[1] + 10 * sin(k)), clamp(after * 1.6 - (k % 9) / 12))
        if after > .95: continue
        electron(*q, 5.5)
    if spark > 0:
        a = ft; b = (KNOB_B[0] + 32, KNOB_B[1] - 2)
        dot(*mix(a, b, .5), 70 * spark, col(W_, .35 * spark)); bolt(a, b, t, W_, 6); bolt(a, b, t, A, 3, 5)
    # charge meter
    rect(470, 290, 34, 300, K, 14, 3, '#6d8fa6'); h = 290 * charge * (1 - after)
    if h > 2: rect(475, 585 - h, 24, h, A, 10)
    return ft

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i <= 5:
        if i == 3: camset(*mix((300, 600, 2.6), (262, 528, 1.45), e(u / .7)))
        else: camset(262 + 4 * sin(t * .5), 528 + 6 * sin(t * .8), 1.45)
        im = background(INT); canvas(im)
        rub = f(5.0, 5.2)
        moved = [clamp((p - (5.25 + .14 * k)) / .3) for k in range(4)]
        hops = micro(t, p, rub, moved)
        if i <= 4:
            tag(150, 470, TX['sock'], W_); tag(150, 575, TX['rug'], '#ffb38a')
        if i == 4:
            tag(205, 640, TX['atom'], Y, dx=-40, dy=95); ring(205, 640, 52, t)
            q = atom(315, 640, t, 2, 2)[0]; tag(*q, TX['electron'], A, dx=60, dy=-55)
        if i == 5 and hops: ring(*hops[0], 18, t); tag(*hops[0], TX['electron'], A, dx=70, dy=-40)
        return im
    # body scene
    if 8 <= i <= 10: k = f(8.6, 9.2) if i <= 9 else 1; camset(*mix((270, 480, 1.0), (205, 520, 1.55), k * (1 - f(10.7, 11))))
    else: camset(270, 480, 1.0)
    im = background(INT); canvas(im)
    charge = f(6.1, 7.6)
    crowd = f(9.15, 9.8)
    reach = f(9.0, 9.5)
    spark = clamp(1 - abs(p - 10.25) / .22) if 10.0 < p < 10.5 else 0
    after = f(10.2, 10.75)
    ft = body_scene(t, p, charge, crowd, reach, spark, after)
    if i in (6, 7): tag(487, 290, TX['charge'], A, dy=-40)
    if i == 8: tag(*KNOB_B, TX['metal'], Y, dx=170, dy=-130); ring(*KNOB_B, 44, t)
    if i == 9 and crowd > .3:
        ring(*mix(ft, (KNOB_B[0] + 34, KNOB_B[1]), .5), 30, t); tag(*mix(ft, KNOB_B, .5), TX['gap'], W_, dy=-80)
    return im

def ui(im, t, i, u, inside):
    canvas(im)
    if inside:
        title = TX['titles'].get(i, '')
        if i == 11 and t < NAME_T: title = ''
        if title: stxt(270, 89, title, 39 if i != 11 else 44, Y if i in (10, 11) else W_, 3)
    else:
        if i == 0: stxt(270, 95, TX['hook'], 46, Y, 4)
        if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 44, Y, 4)
        if i == N - 1:
            card(TX['card1'], TX['card2'])
    return im

def frame(t):
    i, u, p = phase(t)
    inside = 3 <= i <= 10 or (i == 11 and u < .5)
    if inside:
        im = inside_frame(t, i, u, p)
        if i == 3 and u < .14: im = Image.blend(room_frame(t, 2, 1.), im, e(u / .14))
        if i == 6 and u < .12: im = Image.blend(inside_frame(t, 5, 1., 5.999), im, e(u / .12))
        if i == 11 and u > .36: im = Image.blend(im, room_frame(t, 11, u), e((u - .36) / .14))
    else: im = room_frame(t, i, u)
    return ui(im, t, i, u, inside if i != 11 else u < .43)

def sonidos(note, zap, rng):
    for k in range(int((marks[2] - .3) / .29)): note(.15 + k * .29, .2, .010, 0, decay=4, noise=40)   # shuffling
    zap(ZAP_T + .02, .06)
    note(at(2, .8), .6, .012, 0, decay=3, noise=30); note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(4): note(at(5, .25 + k * .14), .1, .012, 900 + 120 * k, 1300 + 120 * k)
    note(at(6, .1), lerp(marks[6], marks[8], 1) - at(6, .1), .006, 90, 180, decay=.5)   # charge hum
    zap(at(10, .25), .08); note(at(10, .25), .3, .04, 140, 60)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(12, a), .45, .016, h)
    zap(at(13, .37), .03)
