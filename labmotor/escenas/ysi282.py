# Scene: "What if touching cool and warm bars together felt like burning?" (14 sentences)
# 0-2 classroom (hand on the bars, it feels like fire) · 3-10 skin sensors: cold, warm, pain, and the cold brake on the pain alarm
# 11-13 back in class: name, 1896, only the brain was fooled
from base import *

TX = {
 'en': dict(hook='Cool + warm = fire?', inside='Inside your skin', titles={4: 'Three sensors', 5: 'Cold sensors fire', 6: 'A brake on pain',
        7: 'Warm weakens cold', 8: 'Pain alarm: on', 9: 'Which bar is which?', 10: 'Burning!', 11: 'Thermal grill illusion',
        12: 'Since 1896'},
        ouch='OUCH!', cool='Cool', warm='Warm', cold_s='Cold', warm_s='Warm', pain_s='Pain', brain='Brain', brake='Brake',
        card1='Your hand is fine', card2='Only your brain got fooled'),
}[LANG]

ROOM = fondo('83-laboratorio-fisica')
INT = fondo('49-interior-piel', .45)

NAME_T = wt(11, -1) - .05
FIRE_T = wt(2, -1)                # "fire"
ROOMCAM = (270, 600, 1.25)
BLUE, RED = '#5fb6ff', '#ff7a5c'

def grill(x0, y, n=6, w=26, gap=10, glow=0, t=0):
    rect(x0 - 16, y + 18, n * (w + gap) + 22, 20, '#6b4428', 6, 3)
    for k in range(n):
        c = BLUE if k % 2 == 0 else RED
        rect(x0 + k * (w + gap), y - 6, w, 26, c, 8, 3)
def flames(x, y, a, t):
    for k in range(5):
        h = 40 + 25 * sin(t * 9 + k * 1.7)
        poly([(x - 60 + 30 * k, y), (x - 45 + 30 * k, y - h), (x - 30 + 30 * k, y)], col('#ff9b3d', .6 * a))
        poly([(x - 52 + 30 * k, y), (x - 45 + 30 * k, y - h * .6), (x - 38 + 30 * k, y)], col(Y, .7 * a))

def room_frame(t, i, u):
    camset(*ROOMCAM) if i != 2 else camset(*mix(ROOMCAM, (300, 640, 1.6), e(u / .5)))
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    hand = (300, 668)
    on = e(u / .4) if i == 1 else (1 if i in (0, 2) else 0)
    fire = clamp((t - FIRE_T + .1) / .2) if i == 2 else (1 if i == 0 else 0)
    person(250, 520 + 2 * sin(t * 2.4), .85, t, eyes=eyes, look=.5, down=.6, reachL=hand, reach=.95 * on * (1 - fire * .2) if i < 3 else 0,
           scare=.7 * fire, smile=i == 13)
    rect(180, 690, 260, 24, '#c98f4f', 6, 3); rect(190, 714, 240, 70, '#9a6534', 4, 3)
    grill(205, 668, glow=fire, t=t)
    if i == 1 and u > .5: tag(222, 668, TX['cool'], BLUE, dy=70, dx=-30); tag(258, 668, TX['warm'], RED, dy=70, dx=60)
    if fire > 0: flames(310, 668, fire, t); stxt(*screen(380, 520), TX['ouch'], 40, col(Y, fire), 4)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 42, Y, 4, 500)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: skin cross-section ----------
SC, SW, SP = (150, 450), (270, 450), (390, 450)
BRAIN = (270, 640)
def skin(t):
    rect(-20, 300, 580, 60, '#ffc49a', 0, 0); rect(-20, 360, 580, 200, '#e9a48a', 0, 0); line([(-20, 300), (560, 300)], K, 4)
    for k in range(6):
        rect(30 + k * 84, 230, 64, 60, BLUE if k % 2 == 0 else RED, 12, 3)
def sensor(x, y, c, on, t, lab):
    dot(x, y, 34 + 6 * on * (.5 + .5 * sin(t * 10)), col(c, .3 * on)); dot(x, y, 24, c if on > .2 else '#6b6f86', 3)
    stag(*screen(x, y + 46), lab, c, 22)
def wire(a, b, c, on, t):
    line([a, b], col(c, .3 + .5 * on), 5)
    if on > .2:
        for j in range(3): dot(*mix(a, b, (t * .9 + j / 3) % 1), 6, c, 1.5)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 280, 2.4), (270, 470, 1.3), e(u / .8)))
    else: camset(270, 470, 1.3)
    im = background(INT); canvas(im)
    skin(t)
    cold = 1 if 5 <= i else 0
    cold_w = cold * (1 - .75 * f(7.2, 7.6))
    warm = 1 if i >= 7 else 0
    pain = f(8.1, 8.4) if i >= 8 else 0
    brake = (1 - f(7.6, 8.0)) if i >= 6 else 0
    sensor(*SC, BLUE, cold_w, t, TX['cold_s']); sensor(*SW, RED, warm, t, TX['warm_s']); sensor(*SP, Y, pain, t, TX['pain_s'])
    dot(*BRAIN, 50, '#e48aa9', 4); stag(*screen(BRAIN[0] + 110, BRAIN[1]), TX['brain'], '#f4a6c4', 22)
    for s_, c, on in [(SC, BLUE, cold_w), (SW, RED, warm), (SP, Y, pain)]: wire((s_[0], s_[1] + 70), (BRAIN[0] + (s_[0] - 270) * .3, BRAIN[1] - 40), c, on, t)
    if brake > 0:   # el frío frena la alarma de dolor
        line([(SC[0] + 30, SC[1] - 20), (SP[0] - 30, SP[1] - 20)], col(BLUE, .8 * brake), 5)
        dot(SP[0] - 40, SP[1] - 20, 16, col('#ff4d4d', brake), 3); line([(SP[0] - 50, SP[1] - 20), (SP[0] - 30, SP[1] - 20)], col(W_, brake), 5)
        if i == 6: tag(270, 400, TX['brake'], BLUE, dy=-20)
    if i == 7:
        for k in range(2): arrow((SW[0] - 30 - 40 * k, SW[1] - 10), (SC[0] + 40, SC[1] - 10), col(RED, .6), 4)
    if i == 8: ring(*SP, 34, t)
    if i == 9: stxt(*screen(BRAIN[0] - 90 + 5 * sin(t * 3), BRAIN[1]), '?', 56, Y, 4)
    if i == 10: dot(*BRAIN, 56 + 8 * sin(t * 10), col('#ff9b3d', .5)); stxt(*screen(BRAIN[0] - 120, BRAIN[1]), TX['ouch'], 40, Y, 4)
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
    note(FIRE_T, .6, .03, 0, decay=3, noise=6); note(FIRE_T, .3, .03, 300, 700)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(5, .3), .1, .02, 1200); note(at(8, .3), .4, .03, 880, 1320)
    note(at(10, .3), .6, .03, 0, decay=3, noise=6)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
