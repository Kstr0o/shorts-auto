# Escena: "¿Por qué se te duerme el pie al cruzar las piernas?" (14 frases)
# 0-2 salón (sentado con pierna cruzada, se levanta, pie dormido) · 3-10 corte interior de la pierna · 11-13 vuelta al salón
from base import *

TX = {
 'es': dict(hook='¿Pierna cruzada?', inside='Dentro de la pierna', titles={4: 'Un nervio', 5: 'Peso encima', 6: 'Mensajes frenados', 7: 'Menos sangre',
        8: 'Sin noticias del pie', 9: 'Se libera', 10: 'Mensajes desordenados', 11: 'Parestesia'},
        nerve='Nervio', bone='Hueso', other='La otra pierna', squash='Aplastado', vessel='Vaso sanguíneo', brain='Cerebro', nosignal='Sin señal',
        tingle='Hormigueo', card1='¿Hormigueo a menudo sin motivo?', card2='Coméntalo con tu médico'),
 'en': dict(hook='Legs crossed?', inside='Inside the leg', titles={4: 'A nerve', 5: 'Weight on top', 6: 'Messages blocked', 7: 'Less blood',
        8: 'No news from the foot', 9: 'Released', 10: 'Scrambled messages', 11: 'Paresthesia'},
        nerve='Nerve', bone='Bone', other='Your other leg', squash='Squeezed', vessel='Blood vessel', brain='Brain', nosignal='No signal',
        tingle='Pins and needles', card1='Tingling often, for no reason?', card2='Talk to your doctor'),
}[LANG]

ROOM = painted('estallido.png', (552, 0, 984, 768))                 # salón con sofá
NEU = Image.blend(painted('estallido.png', (552, 768, 984, 1536)), Image.new('RGB', (1080, 1920), K), .45)   # neuronas

def sofa():
    rect(70, 540, 400, 160, '#2f6f78', 34, 4)
    for j in range(3): rect(92 + j * 122, 560, 114, 120, '#3c8590', 26, 3)
    for x0 in (36, 420):
        rect(x0, 606, 84, 166, '#2a636c', 30, 4); rect(x0 + 8, 612, 68, 34, '#3c8590', 16)
    rect(96, 680, 348, 44, '#4b98a2', 18, 4)
    rect(86, 716, 368, 56, '#245860', 12, 4)
    for x0 in (104, 420): rect(x0, 770, 16, 16, '#6b4428', 3, 2)

# ---------- pierna en corte ----------
NERVE = smooth([(270, 205), (272, 240), (292, 280), (322, 312), (344, 340), (338, 372), (318, 410), (304, 500), (292, 620), (285, 735), (296, 785), (340, 812), (400, 826), (440, 832)], closed=False, n=12)
VESSEL = smooth([(244, 238), (252, 285), (300, 312), (330, 336), (356, 348), (352, 380), (330, 416), (316, 500), (304, 620), (298, 735), (309, 780), (350, 803), (410, 816), (442, 820)], closed=False, n=12)
def cumlen(p):
    c = [0.]
    for a, b in zip(p, p[1:]): c.append(c[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    return np.array(c)
NL = cumlen(NERVE); VL = cumlen(VESSEL)
def along(p, L, u):
    s = clamp(u) * L[-1]; i = int(np.searchsorted(L, s)); i = max(1, min(len(p) - 1, i))
    a, b = p[i - 1], p[i]; f = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); return mix(a, b, f)
PIN = (346, 345)
UP = NL[int(np.argmin([hypot(x - PIN[0], y - PIN[1]) for x, y in NERVE]))] / NL[-1]
UV = VL[int(np.argmin([hypot(x - PIN[0], y - PIN[1]) for x, y in VESSEL]))] / VL[-1]
LEG = [(196, 240), (352, 240), (374, 300), (368, 372), (342, 440), (328, 560), (316, 700), (320, 760), (372, 790), (440, 806), (456, 838), (420, 860), (300, 862), (232, 856), (214, 820), (222, 760), (220, 640), (206, 470), (188, 370), (184, 300)]
FOOT = [(222, 770), (320, 770), (372, 790), (440, 806), (456, 838), (420, 860), (300, 862), (232, 856), (214, 820)]
def squeeze_width(p, L, u0, w, press):
    return [w * (1 - .7 * press * math.exp(-((s - u0) * L[-1] / 26) ** 2)) for s in L / L[-1]]
def draw_path(p, widths, c, edge=2, skip_to=0):
    for k in range(skip_to, len(p) - 1):
        line([p[k], p[k + 1]], K, widths[k] + 2 * edge); dot(*p[k], (widths[k] + 2 * edge) / 2, K)
    for k in range(skip_to, len(p) - 1):
        line([p[k], p[k + 1]], c, widths[k]); dot(*p[k], widths[k] / 2, c)
def brain(x, y, t, q=0):
    oval(x, y, 54, 39, '#e48aa9', 3)
    for a, b, c in [((x - 40, y - 6), (x - 20, y - 28), (x, y - 8)), ((x, y - 8), (x + 22, y - 30), (x + 40, y - 4)), ((x - 30, y + 14), (x - 4, y), (x + 30, y + 16)), ((x - 2, y - 36), (x + 4, y - 16), (x - 6, y + 4))]:
        curve(a, b, c, '#b65a80', 4)
    if q: stxt(*screen(x + 74, y - 18 + 3 * sin(5 * t)), '?', 50, col(Y, q), 4)
def cutaway(t, press, block, blood, nonews, chaos):
    body(LEG, '#d98a72', '#ffc49a', 4)
    line(smooth([(214, 300), (226, 470), (238, 640)], closed=False), '#e9a48a', 10)
    if nonews > 0: poly(smooth(FOOT), col('#8ea4ff', .38 * nonews))
    tube([(262, 258), (262, 330), (258, 520), (256, 772)], '#f1e6cf', 30, 2); dot(262, 262, 30, '#f1e6cf', 2)
    tube([(318, 352), (306, 520), (292, 762)], '#e4d6bb', 14, 2); dot(318, 352, 20, '#e4d6bb', 2)
    tube([(256, 772), (300, 800), (420, 826)], '#f1e6cf', 18, 2)
    draw_path(VESSEL, squeeze_width(VESSEL, VL, UV, 9, press), '#a8203a', 1.5)
    n = int(lerp(9, 4, blood))
    for j in range(n):
        u = (t * lerp(.16, .05, blood) + j / n) % 1
        if blood > .5 and u > UV + .02: continue
        dot(*along(VESSEL, VL, u), 3.2, '#ff8c95')
    for k in range(8): dot(*mix((270, 205), (272, 240), k / 8), 2.5, col(Y, .7))
    draw_path(NERVE, squeeze_width(NERVE, NL, UP, 10, press), '#ffd54a', 2, skip_to=4)
    if chaos <= .01:   # mensajes del pie al cerebro
        for j in range(7):
            u = 1 - ((t * .34 + j / 7) % 1); a = 1.
            if block > .5 and u < UP + .015: u = UP + .015 + .018 * (j % 4); a = .55 + .45 * sin(9 * t + j)
            x, y = along(NERVE, NL, u)
            dot(x, y, 10, col(A, .25 * a)); dot(x, y, 5.5, col(A, a), 1.5); dot(x - 1.5, y - 1.5, 1.8, W_)
    else:
        rng = np.random.default_rng(int(t * 15))
        for j in range(int(26 * chaos)):
            x, y = along(NERVE, NL, .1 + .9 * rng.random())
            dot(x + rng.normal() * 7, y + rng.normal() * 7, 4 + 3 * rng.random(), [A, Y, W_, '#ff9bd2'][j % 4], 1.2)
        for j in range(int(14 * chaos)):
            x = 250 + 190 * rng.random(); y = 790 + 60 * rng.random(); a = rng.random() * pi
            line([(x, y), (x + 9 * cos(a), y + 9 * sin(a)), (x + 4 * cos(a + 1), y + 4 * sin(a + 1) + 6), (x + 14 * cos(a), y + 14 * sin(a))], [Y, W_, A][j % 3], 3)
    if press > .01:   # la otra pierna aprieta
        dy = -170 * (1 - press) - (4 * sin(3 * t) if press > .9 else 0)
        tube([(700, 140 + dy), (400, 288 + dy)], '#233862', 118, 3)
        line([(690, 128 + dy), (420, 262 + dy)], '#30497a', 14); line([(700, 190 + dy), (440, 318 + dy)], '#1a2b4d', 8)
    if CAM[2] < 1.2: brain(270, 168, t, nonews)
    if nonews > .05:
        for j in range(3):
            ph = (t * .7 + j / 3) % 1
            stxt(*screen(452 + 30 * ph + 6 * j, 790 - 70 * ph - 10 * j), 'z', 24 + 8 * j, col(W_, (1 - ph) * nonews), 3)

NAME_T = wt(11, -1) - .05     # el nombre técnico aparece cuando se dice
ROOMCAM = (270, 630, 1.3); INCAM = (270, 525, .92); PINCAM = (330, 395, 1.75)

def room_frame(t, i, u):
    if i <= 1:
        k = e((t - marks[1]) / (marks[2] - marks[1])) if i == 1 else 0
        camset(270, lerp(630, 650, k), lerp(1.3, 1.42, k) + .01 * sin(t))
    elif i == 2: k = e((u - .7) / .3); camset(lerp(270, 306, k), lerp(640, 742, k), lerp(1.36, 2.1, k))
    else: camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    x = 270; sit = cross = phone = lap = sleep = scare = down = shake = grim = smile = 0; tilt = .03 * sin(t * 3)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    if i <= 1: sit = cross = 1; phone = 1; lap = .6; down = .3
    if i == 2:
        rise = e((u - .05) / .35); sit = cross = 1 - rise; phone = 1 - e(u / .25); lap = .6 * (1 - rise)
        sleep = e((u - .55) / .2); scare = .55 * sleep; down = .4 + .6 * sleep; tilt = -.08 * sleep * sin(t * 5)
    if i == 11: sleep = .65; shake = 1; grim = 1; down = .8
    if i == 12: sleep = .65 * (1 - e(u / .7)); shake = 1 - e(u / .5); grim = 1 - e(u / .4); smile = u > .5; down = .8 * (1 - e(u))
    if i >= 13: smile = 1
    sofa()
    person(x, lerp(494, 514, sit) + 2 * sin(t * 2.4), 1., t, eyes=eyes, look=-.1 + .1 * sin(t), down=down, scare=scare, smile=smile, tilt=tilt,
           phone=phone, sit=sit, cross=cross, sleep=sleep, shake=shake, lap=lap, grimace=grim)
    foot = (x + 36, 757)
    if sleep > .3: ring(*foot, 34, t); zzz(foot[0] + 26, foot[1] - 20, t, sleep)
    if shake > .05:
        rng = np.random.default_rng(int(t * 12))
        for j in range(9):
            a = rng.random() * 2 * pi; r = 30 + 22 * rng.random(); x0 = foot[0] + cos(a) * r; y0 = foot[1] + sin(a) * r * .7
            line([(x0, y0), (x0 + 6, y0 - 4), (x0 + 3, y0 + 3), (x0 + 10, y0 - 1)], [Y, W_, A][j % 3], 2.5)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 50, Y, 4)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((430, 820, 2.3), INCAM, e(u / .8)))
    elif 5 <= i <= 7: camset(*mix(INCAM, PINCAM, f(5, 5.35)))
    elif i == 8: camset(*mix(PINCAM, INCAM, f(8, 8.4)))
    else: camset(*INCAM)
    im = background(NEU); canvas(im)
    press = f(5.25, 5.6) * (1 - f(9.15, 9.55))
    cutaway(t, press, f(6.05, 6.4) * (1 - f(9.3, 9.6)), f(7.1, 7.5) * (1 - f(9.3, 9.6)), f(8.25, 8.6) * (1 - f(9.4, 9.8)), f(10.05, 10.25) * (1 - f(11.7, 11.95)))
    dy = -170 * (1 - press)
    if i == 4: tag(306, 560, TX['nerve'], Y, dx=110); line([(318, 560), (370, 560)], Y, 3); tag(256, 600, TX['bone'], W_, dx=-110)
    if i == 5 and press > .05:
        if press > .6: tag(470, 330 + dy, TX['other'], A, dy=20)
        for j in range(2):
            xx = 405 + j * 50; yy = 229 - (xx - 400) * .49 + dy
            arrow((xx, yy - 58 + 5 * sin(t * 6)), (xx, yy - 8), Y, 4)
    if i in (5, 6) and press > .5: ring(*PIN, 34, t)
    if i == 6: tag(*PIN, TX['squash'], Y, dx=-120, dy=60)
    if i == 7: tag(355, 470, TX['vessel'], '#ff8c95', dx=40)
    if i == 8 and CAM[2] < 1.2: tag(270, 168, TX['brain'], '#f4a6c4', dx=-150); tag(440, 800, TX['nosignal'], '#9db0ea', dx=-40, dy=-95)
    if i == 10: tag(380, 840, TX['tingle'], Y, dy=-120)
    tt = TX['inside'] if i == 3 else TX['titles'].get(i, '')
    if i == 11 and t < NAME_T: tt = ''
    if tt: stxt(270, 89, tt, 39 if i != 11 else 48, Y if i == 11 else W_, 3)
    return im

def frame(t):
    i, u, p = phase(t)
    if 3 <= i <= 10 or (i == 11 and u < .5):
        im = inside_frame(t, i, u, p)
        if i == 3 and u < .14: im = Image.blend(room_frame(t, 2, 1.), im, e(u / .14))
        if i == 11 and u > .36: im = Image.blend(im, room_frame(t, 11, u), e((u - .36) / .14))
        return im
    return room_frame(t, i, u)

def sonidos(note, zap, rng):
    note(at(2, .5), .2, .05, 140, 60); note(at(2, .75), .6, .012, 0, decay=3, noise=30); note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(4): note(at(4, .2 + k * .18), .12, .012, 880 + 110 * k)
    note(at(5, .45), .25, .06, 120, 48); note(at(5, .47), .2, .03, 90, 40)
    for k in range(3): note(at(6, .3 + k * .2), .08, .014, 520)
    note(at(8, .4), .5, .015, 660, 440); note(at(9, .35), .6, .014, 0, decay=3, noise=18)
    for k in range(18): note(at(10, .05 + k * .05) + .02 * rng.random(), .07, .009, 1400 + 900 * rng.random())
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740), (.75, 880)]: note(at(12, a), .45, .016, h)
