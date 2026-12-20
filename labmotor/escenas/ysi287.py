# Scene: "What if you couldn't stop sneezing for almost three years?" (14 sentences)
# 0-2 classroom (tickle, sneeze after sneeze) · 3-9 the sneeze as a loop: sensor, sneeze center, blast, off switch, stuck on
# 10-13 back in class: 1981, 977 days and a million sneezes, the record, lucky
from base import *

TX = {
 'en': dict(hook='Achoo... x977 days?', inside='Inside a sneeze', titles={4: 'A reflex loop', 5: 'Nose sensors', 6: 'Sneeze center',
        7: 'Breathe, shut, blast', 8: 'Switch off', 9: 'Again and again', 10: '1981, England', 11: '977 days', 12: 'World record'},
        achoo='ACHOO!', sensor='Tickle sensor', center='Brain stem', blast='Blast!', off='OFF', on='ON', lungs='Lungs fill',
        eyes='Eyes shut', stuck='Stuck', days='Days', sneezes='Sneezes in year one', million='~1,000,000', loops='Loops',
        card1='Three in a row?', card2='Count yourself lucky'),
}[LANG]

ROOM = painted('estallido.png', (40, 768, 472, 1536))
INT = dark()

SNEEZE_T = wt(2, 1)               # "sneeze"
ROOMCAM = (300, 600, 1.3)

def sneeze_fx(x, y, a, t):
    rng = np.random.default_rng(int(t * 10))
    for k in range(14):
        ang = -.6 + rng.random() * 1.2 + pi; r = 30 + 90 * a * rng.random()
        dot(x + r * cos(ang), y + r * sin(ang) * .6, 3 + 3 * rng.random(), col(W_, .8 * (1 - a * .5)))

def burst(t, t0, period):
    """0..1 pulse every 'period' seconds after t0 (one sneeze each)."""
    if t < t0: return 0
    k = ((t - t0) % period) / period
    return clamp(k / .12) * (1 - clamp((k - .25) / .2))

def counter_card(lines, y=150):
    cam = tuple(CAM); camset(270, 480, 1.)
    rect(70, y - 46, 400, 46 + 58 * len(lines), col('#0f1a33', .88), 18, 3, '#6d8fa6')
    for j, (s, c, n) in enumerate(lines): stxt(270, y - 12 + 58 * j, s, n, c, 3)
    camset(*cam)

def room_frame(t, i, u):
    if i == 2: camset(*mix(ROOMCAM, (320, 560, 1.55), e(u / .3)))
    else: camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    if i == 2: sn = burst(t, SNEEZE_T - .15, 1.1)
    elif i == 0: sn = burst(t, .2, 1.0)
    elif i in (10, 11, 12): sn = burst(t, at(i, 0), 1.6)
    else: sn = 0
    x, y = 330, 520
    person(x, y + 2 * sin(t * 2.4), .85, t, eyes=0 if sn > .3 else eyes, sit=1, tilt=-.15 * sn, scare=.5 * sn,
           grimace=.3 * (i in (1, 2)), smile=i == 13)
    nose = (x - 4, y + 30)
    if i == 1: ring(*nose, 18, t); tag(*nose, '...', W_, dx=-90, dy=-20)
    if sn > 0:
        sneeze_fx(x - 40, y + 40, sn, t)
        if i < 10: stxt(*screen(x + 50, y - 150), TX['achoo'], 46, col(Y, sn), 4)
    if i == 2 and t > SNEEZE_T:
        n = 1 + int((t - SNEEZE_T + .15) / 1.1)
        stxt(80, 240, f'x{n}', 54, Y, 4)
    if i == 0: hook(TX['hook'])
    if i == 10: counter_card([(TX['titles'][10], Y, 44)])
    if i == 11:
        d = int(lerp(1, 977, e(u / .7)))
        counter_card([(f"{TX['days']}: {d}", Y, 44), (TX['million'] if u > .55 else '', W_, 40), (TX['sneezes'] if u > .55 else '', '#9db0ea', 26)])
    if i == 12:
        counter_card([(TX['titles'][12], Y, 46)])
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: the sneeze loop ----------
CX, CY, R = 270, 440, 165
def on_loop(a): return (CX + R * cos(a), CY + .92 * R * sin(a))
A_SENS, A_CEN, A_ACT, A_SW = pi, -pi / 2, 0, pi / 2          # left, top, right, bottom
def arc(a0, a1, c, w, n=40): line([on_loop(lerp(a0, a1, k / n)) for k in range(n + 1)], c, w)
def pulses(t, c, speed, n=4, upto=2 * pi):
    for j in range(n):
        a = A_SENS + ((t * speed + j / n) % 1) * upto
        q = on_loop(a); dot(*q, 12, col(c, .25)); dot(*q, 6.5, c, 1.5)

def nose_icon(x, y, lit):
    oval(x, y, 46, 40, SKIN, 4)
    for s in (-1, 1): oval(x + 15 * s, y + 12, 8, 6, '#b7563a')
    if lit:
        for k in range(3): curve((x - 30 + 20 * k, y - 50), (x - 24 + 20 * k, y - 62), (x - 18 + 20 * k, y - 50), Y, 3)
def stem_icon(x, y, lit):
    oval(x, y, 62, 40, '#e48aa9', 4); curve((x - 40, y), (x, y - 18), (x + 40, y), '#b65a80', 5)
    if lit: dot(x, y, 52 + 6 * sin(lit * 9), col(Y, .25))
def blast_icon(x, y, a, t):
    oval(x, y, 44, 44, col('#9fd8ef', .9), 4)
    for k in range(3): line([(x - 20, y - 14 + 14 * k), (x + 20 + 14 * a * sin(t * 9 + k), y - 14 + 14 * k)], W_, 4)
def switch_icon(x, y, on, t, stuck=False):
    rect(x - 52, y - 30, 104, 60, '#2c3a5c', 14, 4, '#6d8fa6')
    ang = lerp(-.7, .7, on)
    line([(x, y + 14), (x + 46 * sin(ang), y + 14 - 46 * cos(ang))], W_, 9); dot(x + 46 * sin(ang), y + 14 - 46 * cos(ang), 11, A if on > .5 else '#ff6b6b', 3)
    stag(*screen(x - 70, y + 4), TX['off'], '#ff6b6b' if on < .5 else '#6d8fa6', 18)
    stag(*screen(x + 70, y + 4), TX['on'], A if on > .5 else '#6d8fa6', 18)
    if stuck:
        for j in range(3): bolt((x - 40, y - 40), (x + 40, y - 40), t, Y, 3, j)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((CX - R, CY, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    draw = f(3.3, 4.6) if i <= 4 else 1
    alive = 1 - .7 * f(8.3, 8.7) if i == 8 else 1
    if draw > 0:
        line([on_loop(lerp(A_SENS, A_SENS + 2 * pi, k / 80)) for k in range(int(80 * draw) + 1)], col(A, .25 + .55 * alive), 12)
        for a in (A_CEN, A_ACT, A_SW):
            if draw > (a - A_SENS) % (2 * pi) / (2 * pi): arrow(on_loop(a - .25), on_loop(a - .12), col(A, alive), 5)
    nose_icon(*on_loop(A_SENS), lit=i in (5, 9) or i == 4)
    stem_icon(*on_loop(A_CEN), lit=t if i in (6, 9) else 0)
    blast_icon(*on_loop(A_ACT), 1 if i in (7, 9) else 0, t)
    on = 1 - f(8.2, 8.5) if i == 8 else (0 if i < 8 else 1)
    if i >= 8: switch_icon(*on_loop(A_SW), on, t, stuck=i == 9)
    if i == 4: tag(CX, CY, TX['titles'][4], A, n=26)
    if i == 5:
        tag(*on_loop(A_SENS), TX['sensor'], Y, dy=78); ring(*on_loop(A_SENS), 56, t)
        pulses(t, Y, .6, 3, upto=pi / 2)
    if i == 6:
        tag(*on_loop(A_CEN), TX['center'], '#f4a6c4', dy=-72); ring(*on_loop(A_CEN), 70, t)
        pulses(t, Y, .6, 3, upto=pi / 2)
    if i == 7:
        steps = [(TX['lungs'], A), (TX['eyes'], W_), (TX['blast'], Y)]
        for j, (s_, c) in enumerate(steps):
            if u > j * .28: tag(CX, CY - 60 + 60 * j, s_, c, n=24)
        pulses(t, Y, .6, 3, upto=pi)
        if u > .6: sneeze_fx(CX + R + 60, CY, clamp((u - .6) / .3), t)
    if i == 8:
        if alive > .4: pulses(t, Y, .5, 3, upto=3 * pi / 2)
        if on < .5: tag(*on_loop(A_SW), TX['off'], '#ff6b6b', dy=70)
    if i == 9:
        pulses(t, Y, 1.4, 6)
        tag(*on_loop(A_SW), TX['stuck'], Y, dy=70)
        stxt(*screen(CX, CY), f"{TX['loops']}: {int((t - at(9, 0)) * 1.4) + 1}", 30, Y, 3)
    tt = TX['inside'] if i == 3 else TX['titles'].get(i, '')
    if tt: stxt(270, 89, tt, 39, W_, 3)
    return im

def frame(t):
    i, u, p = phase(t)
    if 3 <= i <= 9:
        im = inside_frame(t, i, u, p)
        if i == 3 and u < .14: im = Image.blend(room_frame(t, 2, 1.), im, e(u / .14))
        return im
    return room_frame(t, i, u)

def sonidos(note, zap, rng):
    for k in range(4): note(SNEEZE_T + .1 + 1.1 * k, .4, .05, 0, decay=5, noise=3)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(7, .7), .4, .05, 0, decay=5, noise=3)
    note(at(8, .3), .08, .03, 1500)
    for k in range(4): note(at(9, .2 + .18 * k), .1, .02, 1200 + 150 * k)
    note(at(10, .1), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
