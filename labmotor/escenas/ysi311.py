# Scene: "What if your arm floated up on its own after you pushed against a wall?" (14 sentences)
# 0-2 living room doorway (push 30 s, step away, the arm rises) · 3-10 inside the body: steady signal, momentum, signal keeps flowing, the arm lifts
# 11-13 back: name, still debated, try it now
from base import *

TX = {
 'en': dict(hook='My arm is floating!', inside='Inside your body', titles={4: 'A steady signal', 5: 'Momentum builds up',
        6: 'You stop on purpose', 7: 'The signal keeps going', 8: 'Nothing stops the arm', 9: 'Weightless', 10: 'Hard to stop',
        11: 'Kohnstamm phenomenon', 12: 'Still a mystery'},
        push='Push!', brain='Brain', muscle='Shoulder muscle', frame='Door frame', momentum='Momentum', off='Off',
        stop='Stop?', card1='Try it now: 30 s', card2='against a door frame'),
}[LANG]

ROOM = fondo('25-gimnasio')
INT = fondo('246-interior-musculo', .45)

NAME_T = wt(11, -1) - .05
STEP_T = wt(2, 1)                 # "step"

def room_frame(t, i, u):
    camset(270, 480, 1.)
    im = background(ROOM); canvas(im)
    pushing = i == 1 or i == 13 or (i == 2 and t < STEP_T)
    x = 300 if pushing else 330
    rise = e(clamp((t - STEP_T - .4) / 1.2)) if i == 2 else (0 if pushing else 1)
    rect(176, 230, 26, 520, '#8a5a3a', 4, 3)                        # door frame
    hand = (x - 88, 640) if pushing else mix((x - 85, 640), (x - 175, 470), rise)
    person(x, 470, .72, t, reachL=hand, reach=1, grimace=.4 * pushing, scare=.4 * rise * (i != 13), smile=i in (12, 13) and rise < .5)
    if pushing:
        arrow((x - 60, 650), (x - 100, 650), '#ff6b6b', 6); stag(*screen(x - 40, 720), TX['push'], '#ff6b6b', 22)
        n = 30 if i == 1 and u > .9 else int(30 * u) if i in (1, 13) else 30
        stag(*screen(420, 300), f'{n} s', Y, 30)
    if rise > .3:
        for k in range(3): dot(hand[0] - 20 + 20 * k, hand[1] - 40 - 25 * ((t * .8 + k / 3) % 1), 4, col(W_, .8))
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 40, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1 and u > .3: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: head, nerve and shoulder (seen from the front) ----------
SH = (250, 430); BR = (300, 200)
def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((260, 440, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    a = 85 - 60 * f(8.1, 8.8) if i == 8 else (25 if i >= 9 else 85)
    if i == 10: a = 25 + 6 * sin(t * 6)
    hand = (SH[0] - 230 * cos(math.radians(a)), SH[1] + 230 * sin(math.radians(a)))
    rect(230, 390, 200, 330, '#259b9e', 30, 4)                         # torso
    dot(*BR, 90, col(SKIN, .9), 4); oval(BR[0], BR[1] - 20, 64, 46, '#e48aa9', 3)
    tube([SH, hand], '#ffc49a', 52, 4)
    oval(SH[0] - 10, SH[1] + 10, 44, 34, '#e27b7b', 3)                 # shoulder muscle
    wall = i <= 5
    if wall:
        rect(hand[0] - 52, 520, 26, 260, '#8a5a3a', 4, 3); arrow((hand[0] + 10, hand[1]), (hand[0] - 30, hand[1]), '#ff6b6b', 5)
    will = 0 if i >= 6 else 1
    nerve = [(BR[0] - 20, BR[1] + 30), (270, 330), SH]
    line(nerve, Y, 7)
    dot(BR[0] - 20, BR[1] - 20, 14, col(Y, .2 + .8 * will), 3)
    flow = will or i in (7, 8, 9) or (i == 10 and p < 10.6)
    if flow:
        for j in range(4): q = mix(nerve[1], SH, (t * 1.2 + j / 4) % 1) if j % 2 else mix(nerve[0], nerve[1], (t * 1.2 + j / 4) % 1); dot(*q, 8, Y, 2)
    if i == 4: tag(*BR, TX['brain'], '#e48aa9', dx=170); tag(SH[0] - 10, SH[1] + 10, TX['muscle'], '#ff8a7a', dx=180, dy=40)
    if i == 5:
        rect(330, 470, 160, 30, col(W_, .2), 8, 2); rect(330, 470, 160 * f(5.1, 5.9), 30, Y, 8, 2)
        tag(410, 530, TX['momentum'], Y)
    if i == 6: tag(BR[0] - 20, BR[1] - 20, TX['off'], '#6d8fa6', dx=120, dy=-30)
    if i == 7: ring(270, 330, 40, t, Y)
    if i == 9:
        for k in range(5): dot(hand[0] - 40 + 25 * k, hand[1] - 50 - 40 * ((t * .6 + k / 5) % 1), 5, col(W_, .8))
    if i == 10: tag(BR[0] - 20, BR[1] - 20, TX['stop'], '#ff6b6b', dx=120, dy=-30)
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
    note(at(1, .2), 1.2, .015, 90, 90, decay=1)
    note(STEP_T + .4, 1.2, .02, 400, 900, decay=1.5)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(8, .2), .9, .02, 500, 1000, decay=1.5)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
