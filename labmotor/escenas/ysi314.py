# Scene: "What if you scratched your leg, and your back felt it?" (14 sentences)
# 0-2 bedroom (scratch the leg, the back itches) · 3-10 inside: itch wires to the spinal cord, addresses, close wires, the spillover
# 11-13 back: name and last hit (something on you itches)
from base import *

TX = {
 'en': dict(hook='Why does my BACK itch?', inside='Inside your body', titles={4: 'Itch goes to the spine', 5: 'Every spot, an address',
        6: 'Wires side by side', 7: 'Scratch = big burst', 8: 'It spills next door', 9: 'Wrong address', 10: 'Your own pairs',
        11: 'Referred itch', 12: 'Harmless and common'},
        leg='Leg', back='Back', cord='Spinal cord', brain='Brain', itch='"Back itch!"', scratch='scratch scratch',
        card1='Right about now…', card2='something on you itches'),
}[LANG]

ROOM = fondo('66-dormitorio-siesta')
INT = fondo('245-interior-nervio', .45)

NAME_T = wt(11, -1) - .05
BACK_T = wt(2, 6)                 # "back"

def room_frame(t, i, u):
    camset(270, 480, 1.)
    im = background(ROOM); canvas(im)
    x, y, m = 280, 440, .75
    scratch = i in (0, 1, 2)
    back = clamp((t - BACK_T + .1) / .2) if i == 2 else (1 if i == 0 else 0)
    knee = (x - 40 + 8 * sin(t * 25) * scratch, y + 200)
    person(x, y, m, t, reachL=knee, reach=1 if scratch else 0, scare=.3 * back, look=1 if back > .5 else 0, smile=i == 13)
    if scratch: stag(*screen(120, 700), TX['scratch'], W_, 20)
    if back > .3:
        ring(x + 40, y + 110, 26, t, '#ff6b6b'); stag(*screen(x + 150, y + 60), TX['back'] + '?!', '#ff6b6b', 26)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 48, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1 and u > .3: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: skin patches wired to the spinal cord ----------
BRN = (270, 200); LEG = (90, 660); BCK = (450, 420)
WL = [LEG, (180, 640), (255, 600)]; WB = [BCK, (380, 520), (285, 600)]
UP = [(270, 600), (270, 280)]
def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 600, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    oval(*BRN, 110, 70, '#e48aa9', 4)
    tube([(270, 260), (270, 780)], '#f4e6c8', 46, 4)                       # spinal cord
    for k in range(8): line([(250, 320 + 60 * k), (290, 320 + 60 * k)], '#c9b48a', 3)
    rect(LEG[0] - 50, LEG[1] - 40, 100, 80, col(SKIN, .9), 14, 3)
    rect(BCK[0] - 50, BCK[1] - 40, 100, 80, col(SKIN, .9), 14, 3)
    lit_b = 1 if i == 9 or (i == 8 and p > 8.5) else 0
    line(WL, Y, 6); line(WB, '#ff8a7a' if lit_b else '#9fd8ef', 6)
    burst = i in (7, 8)
    if i >= 4:
        n = 8 if burst else 3; sp = 2. if burst else .8
        for j in range(n):
            q = (t * sp + j / n) % 1
            dot(*(mix(WL[0], WL[1], q * 2) if q < .5 else mix(WL[1], WL[2], q * 2 - 1)), 7, Y, 2)
            if i < 8: dot(270, lerp(600, 280, (t * sp * .7 + j / n) % 1), 6, Y)
    if i in (8, 9):
        for j in range(4):
            q = (t * 1.2 + j / 4) % 1
            dot(*(mix(WB[2], WB[1], q * 2) if q < .5 else mix(WB[1], WB[0], q * 2 - 1)), 7, '#ff8a7a', 2)
            dot(270, lerp(600, 280, (t * .9 + j / 4) % 1), 6, '#ff8a7a')
    if i == 4: tag(*LEG, TX['leg'], Y, dy=70); tag(270, 760, TX['cord'], '#f4e6c8', dx=150); tag(*BRN, TX['brain'], '#e48aa9', dx=150, dy=-40)
    if i >= 5: tag(*LEG, TX['leg'], Y, dy=70); tag(*BCK, TX['back'], '#9fd8ef', dy=70)
    if i == 5: ring(255, 600, 26, t, Y); ring(285, 600, 26, t, '#9fd8ef')
    if i == 6: ring(270, 600, 50, t, W_)
    if i == 7: ring(*LEG, 70, t, Y)
    if i == 8: ring(285, 600, 40, t, '#ff8a7a')
    if i == 9: tag(*BRN, TX['itch'], '#ff8a7a', dx=160, dy=20); ring(*BCK, 70, t, '#ff8a7a')
    if i == 10:
        for k, (a, b, c) in enumerate([((60, 330), (480, 700), '#b388ff'), ((480, 260), (60, 480), '#7cc4ad')]):
            dot(*a, 20, c, 3); dot(*b, 20, c, 3); line([a, (270, 400 + 120 * k), b], col(c, .7), 4)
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
    for k in range(6): note(at(1, .2 + .1 * k), .07, .02, 0, decay=8, noise=8)
    note(BACK_T, .4, .03, 900, 1300)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(6): note(at(7, .2 + .08 * k), .06, .02, 1200)
    note(at(9, .2), .4, .03, 700, 1100)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
