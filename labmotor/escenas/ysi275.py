# Scene: "What if you sneezed every time you plucked an eyebrow?" (14 sentences)
# 0-2 living room (tweezers, tug, sneeze) · 3-10 the trigeminal nerve: eyebrow and nose share it, the signal spills into the sneeze center
# 11-13 back on the couch: name, sunlight, crossed wires
from base import *

TX = {
 'en': dict(hook='Pluck... ACHOO?', inside='Inside your face', titles={4: 'The trigeminal nerve', 5: 'They all meet', 6: 'Nose: sneeze!',
        7: 'Eyebrow: ouch!', 8: 'Side by side', 9: 'It spills over', 10: 'The sneeze', 11: 'Trigeminal reflex', 12: 'Tweezers or sunlight'},
        achoo='ACHOO!', nerve='Trigeminal nerve', brow='Eyebrow', nose='Nose', stem='Brain stem', sneeze='Sneeze center', tug='Tug',
        tickle='Tickle', breath='Breath in', eyes='Eyes shut', blast='Blast!', card1='Next time it happens', card2='you know which wires crossed'),
}[LANG]

ROOM = fondo('01-salon-dia')
INT = fondo('245-interior-nervio', .45)

NAME_T = wt(11, -2) - .05
SNEEZE_T = wt(2, -1)              # "sneeze"
ROOMCAM = (270, 600, 1.3)

def sofa():
    rect(70, 540, 400, 160, '#2f6f78', 34, 4)
    for j in range(3): rect(92 + j * 122, 560, 114, 120, '#3c8590', 26, 3)
    for x0 in (36, 420): rect(x0, 606, 84, 166, '#2a636c', 30, 4)
    rect(96, 680, 348, 44, '#4b98a2', 18, 4); rect(86, 716, 368, 56, '#245860', 12, 4)

def sneeze_fx(x, y, a, t):
    rng = np.random.default_rng(int(t * 10))
    for k in range(14):
        ang = -.5 + rng.random() * 1.0 + pi; r = 30 + 90 * a * rng.random()
        dot(x + r * cos(ang), y + r * sin(ang) * .6, 3 + 3 * rng.random(), col(W_, .8 * (1 - a * .5)))

ARRANQUE = SNEEZE_T + .15   # fotograma 0: el problema ya pasando
def room_frame(t, i, u):
    if i == 2: camset(*mix(ROOMCAM, (270, 560, 1.6), e(u / .4)))
    else: camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    x, y, m = 270, 514, 1.
    pluck = i in (0, 1, 2, 12)
    sn = clamp((t - SNEEZE_T + .15) / .3) * (1 - clamp((t - SNEEZE_T - .6) / .3)) if i == 2 else (.8 if i == 0 and u > .5 else 0)
    sofa()
    brow = (x - 37 * m - 10, y - 26 * m)
    person(x, y + 2 * sin(t * 2.4), m, t, eyes=0 if sn > .3 else eyes, sit=1, look=-.2, reachL=(brow[0] - 20, brow[1] + 10), reach=.95 if pluck and sn < .3 else 0,
           phone=0, tilt=-.15 * sn, scare=.6 * sn, smile=i == 13, lap=.6 * (not pluck))
    if pluck and sn < .3:
        tw = (brow[0] - 28, brow[1] + 6)
        line([tw, (tw[0] - 44, tw[1] + 34)], '#b9c2cc', 4); line([(tw[0] + 6, tw[1] + 4), (tw[0] - 40, tw[1] + 38)], '#b9c2cc', 4)
        if i == 2 and u > .25: ring(*brow, 22, t)
        # espejito
        oval(x + 120, y + 70, 34, 42, '#cfe7ef', 4); rect(x + 112, y + 108, 16, 40, '#6b4428', 4, 2)
    if sn > 0:
        sneeze_fx(x - 30, y + 50, sn, t); stxt(*screen(x + 40, y - 150), TX['achoo'], 50, col(Y, sn), 4)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 48, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3); dot(420, 380, 36 + 3 * sin(t * 3), Y, 3)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: face from the front, trigeminal branches ----------
GANG = (420, 400); BROW = (330, 300); NOSE = (285, 440); JAW = (360, 540)
STEM = (400, 700); SNC = (200, 700)
V1 = smooth([GANG, (400, 340), BROW], closed=False, n=10); V2 = smooth([GANG, (350, 430), NOSE], closed=False, n=10)
V3 = smooth([GANG, (410, 480), JAW], closed=False, n=10); ROOT = smooth([GANG, (470, 520), (450, 640), STEM], closed=False, n=10)
def cumlen(p):
    c = [0.]
    for a, b in zip(p, p[1:]): c.append(c[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    return np.array(c)
def along(p, u):
    L = cumlen(p); s = clamp(u) * L[-1]; k = max(1, min(len(p) - 1, int(np.searchsorted(L, s))))
    f = (s - L[k - 1]) / max(1e-6, L[k] - L[k - 1]); return mix(p[k - 1], p[k], f)
def pulses(path, t, c, n=4, speed=.7, a=1.):
    for j in range(n):
        q = along(path, (t * speed + j / n) % 1); dot(*q, 10, col(c, .25 * a)); dot(*q, 5.5, col(c, a), 1.5)
def face():
    oval(270, 380, 190, 230, '#ffa772', 4)
    for s in (-1, 1):
        oval(270 + 70 * s, 370, 28, 22, W_, 3); dot(270 + 70 * s, 372, 10, K)
        curve((270 + 40 * s, 320), (270 + 70 * s, 300), (270 + 100 * s, 318), HAIR, 10)
    curve((270, 380), (300, 440), (268, 452), '#b7563a', 5)
    curve((225, 520), (270, 540), (315, 520), K, 5)
    oval(270, 180, 190, 70, HAIR, 3)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((300, 320, 2.2), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    face()
    nerve_a = f(4.1, 4.5) if i <= 4 else 1
    for path in (V1, V2, V3, ROOT): line(path, col(Y, .85 * nerve_a), 7)
    dot(*GANG, 16, col(Y, nerve_a), 3)
    if i == 4: tag(*GANG, TX['nerve'], Y, dx=-30, dy=-170); ring(*BROW, 30, t); ring(*NOSE, 30, t)
    # brain stem panel
    if i >= 5:
        rect(120, 650, 360, 100, col('#d97a9b', .9), 26, 3)
        stag(*screen(300, 630), TX['stem'], '#f4a6c4', 20)
        dot(*STEM, 26, Y, 3); dot(*SNC, 30, A, 3)
        line([(STEM[0] - 30, STEM[1]), (SNC[0] + 32, SNC[1])], col(W_, .25), 4)
        if i >= 6: tag(*SNC, TX['sneeze'], A, dy=72)
    if i == 5: pulses(ROOT, t, Y)
    if i == 6:
        pulses(list(reversed(V2)), t, A); pulses(ROOT, t, A); tag(*NOSE, TX['tickle'], A, dx=-120)
        arrow((STEM[0] - 30, STEM[1] + 2), (SNC[0] + 36, SNC[1] + 2), A, 5)
    if i >= 7 and i <= 9:
        pulses(list(reversed(V1)), t, Y, 5, .9); pulses(ROOT, t, Y, 5, .9)
        if i == 7: tag(*BROW, TX['tug'], Y, dx=-130, dy=-30); ring(*BROW, 28, t)
    if i == 8:
        line([(STEM[0] - 30, STEM[1] - 12), (SNC[0] + 32, SNC[1] - 12)], col(Y, .6), 4); line([(STEM[0] - 30, STEM[1] + 12), (SNC[0] + 32, SNC[1] + 12)], col(A, .6), 4)
    if i == 9:
        k = (t * 1.2) % 1
        for j in range(4): bolt(STEM, SNC, t, Y, 3, j)
        dot(*SNC, 30 + 10 * sin(t * 12), col(A, .5))
    if i == 10:
        steps = [TX['breath'], TX['eyes'], TX['blast']]
        for j, s_ in enumerate(steps):
            if u > j * .3: stag(*screen(130 + 140 * j, 230), s_, [A, W_, Y][j], 22)
        if u > .6: sneeze_fx(270, 530, clamp((u - .6) / .3), t)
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
    note(at(2, .2), .08, .03, 1500); note(SNEEZE_T - .1, .25, .02, 300, 600); note(SNEEZE_T + .15, .4, .06, 0, decay=5, noise=3)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(7, .3), .08, .03, 1500)
    for k in range(3): note(at(9, .3 + .12 * k), .1, .02, 1200 + 200 * k)
    note(at(10, .7), .4, .05, 0, decay=5, noise=3)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
