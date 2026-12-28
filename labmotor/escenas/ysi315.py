# Scene: "What if a plane took off, and your tooth started screaming?" (14 sentences)
# 0-2 plane cabin (climbing, a tooth aches) · 3-10 inside the tooth: pulp and nerve, air under a filling, pressure drops, the pocket swells
# 11-13 back: name and last hit (at the dentist it doesn't hurt)
from base import *

TX = {
 'en': dict(hook='Ow! My tooth!', inside='Inside your tooth', titles={4: 'Pulp full of nerves', 5: 'A tiny air pocket',
        6: 'On the ground', 7: 'Cabin pressure drops', 8: 'The air expands', 9: 'It presses the nerve', 10: 'Landing: it shrinks',
        11: 'Barodontalgia', 12: 'See a dentist'},
        ow='OW!', pulp='Pulp', nerve='Nerves', filling='Old filling', air='Air', pressure='Pressure', up='Climbing',
        card1='At the dentist:', card2='it never hurts'),
}[LANG]

INT = fondo('250-interior-diente', .45)

NAME_T = wt(11, -1) - .05
PAIN_T = wt(2, 5)                 # "aching"

def cabin(t, tilt):
    rect(-20, 120, 580, 900, '#d9d2c3', 0)
    for k in range(2):
        x = 110 + 280 * k
        oval(x, 300, 62, 90, '#b8b0a0', 3); oval(x, 300, 48, 74, '#7fb8e6', 0)
        dx = 48 * cos(tilt); dy = 48 * sin(tilt)
        poly([(x - dx, 330 + dy), (x + dx, 330 - dy), (x + dx, 380), (x - dx, 380)], '#f2f2f2')
        oval(x, 300, 48, 74, None, 4, '#b8b0a0')
    rect(-20, 700, 580, 300, '#4d5d7a', 0)

def room_frame(t, i, u):
    camset(270, 480, 1.)
    im = background(INT); canvas(im)
    cabin(t, .25 if i in (0, 1, 2) else 0)
    pain = clamp((t - PAIN_T + .1) / .2) if i == 2 else (1 if i == 0 else 0)
    rect(150, 430, 240, 300, '#2f4f7f', 30, 4)                       # seat back
    person(270, 470, .7, t, sit=1, grimace=.8 * pain, scare=.2 * pain, smile=i == 13,
           reachL=(240, 500), reach=pain)
    if i == 1: stag(*screen(250, 190), TX['up'], '#7fb8e6', 24); arrow((215, 300), (295, 240), W_, 6)
    if pain > .3:
        for j in range(2): bolt((230, 500), (150, 440), t, Y, 4, j)
        stag(*screen(420, 420), TX['ow'], '#ff6b6b', 26)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 48, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1 and u > .3: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: one molar, cut in half ----------
TOOTH = [(140, 260), (210, 230), (270, 250), (330, 230), (400, 260), (410, 450), (380, 560), (360, 740), (310, 760),
         (290, 600), (250, 600), (230, 760), (180, 740), (160, 560), (130, 450)]
PULP = [(200, 380), (270, 360), (340, 380), (340, 470), (320, 560), (310, 700), (295, 700), (280, 560), (260, 560),
        (245, 700), (230, 700), (220, 560), (200, 470)]
def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 300, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    hurt = f(9.1, 9.5) if i == 9 else 0
    body(TOOTH, '#f4f1e8', K, 4)
    body(PULP, tuple(round(v) for v in mix((233, 138, 160), (230, 70, 70), hurt)), '#c0392b', 3)
    for xx in (237, 303): line([(xx, 690), (xx + (270 - xx) * .3, 520), (270, 420)], Y, 4)
    rect(230, 245, 80, 50, '#9aa3ad', 10, 3)                          # filling
    r = 0
    if i >= 5:
        r = 14
        if i == 7: r = 14
        if i == 8: r = lerp(14, 34, f(8.1, 8.8))
        if i == 9: r = 34
        if i == 10: r = lerp(34, 14, f(10.1, 10.7))
        oval(270, 315, r * 1.4, r, '#bfe6ff', 3, '#5aa9e6')
    if i == 4:
        tag(270, 470, TX['pulp'], '#ff8a7a', dx=-180); tag(303, 690, TX['nerve'], Y, dx=150)
    if i == 5:
        tag(270, 270, TX['filling'], '#c8d0d8', dx=180, dy=-30); tag(270, 315, TX['air'], '#9fd8ef', dx=-170, dy=40); ring(270, 315, 40, t, '#9fd8ef')
    press = 1 if i == 6 else (1 - f(7.1, 7.8) if i == 7 else 0)
    if i in (6, 7):
        for k in range(6):
            a = k / 6 * 2 * pi; c = (270 + 250 * cos(a), 480 + 300 * sin(a))
            arrow(c, mix(c, (270, 480), .2 * press + .05), col(W_, .3 + .6 * press), 5)
        bx, by = 40, 160
        rect(bx, by, 30, 120, col(W_, .2), 6, 2); rect(bx, by + 120 * (1 - (.3 + .7 * press)), 30, 120 * (.3 + .7 * press), '#7fb8e6', 6, 2)
        tag(bx + 15, by + 150, TX['pressure'], '#7fb8e6')
    if i == 8: ring(270, 315, 55, t, '#9fd8ef')
    if i == 9:
        for j in range(2): bolt((270, 345), (270, 450), t, Y, 5, j)
        ring(270, 400, 70, t, '#ff6b6b')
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
    note(at(1, 0), 2.5, .012, 70, 80, decay=.5, noise=10)
    note(PAIN_T, .4, .04, 1600, 900)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(8, .2), .9, .02, 300, 700, decay=1.5)
    note(at(9, .2), .4, .03, 1500, 900)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
