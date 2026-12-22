# Scene: "What if the room spun every time you lay down in bed?" (14 sentences)
# 0-2 bedroom (you lie back, the room spins) · 3-10 inner ear: three fluid loops, hairs, crystals that break loose and tumble
# 11-13 back: name, under a minute, a doctor rolls them back
from base import *

TX = {
 'en': dict(hook='Is the room spinning?', inside='Inside your ear', titles={4: 'Three loops', 5: 'Fluid bends hairs', 6: 'You turn = spin',
        7: 'Tiny crystals', 8: 'Some break loose', 9: 'They tumble', 10: 'Still... spinning?', 11: 'BPPV', 12: 'Under a minute'},
        loops='Fluid loops', hairs='Tiny hairs', crystals='Crystals', loose='Loose', brain='"Spinning!"', fluid='Fluid',
        name2='Positional vertigo', card1='A doctor can roll them back', card2='with a few head moves'),
}[LANG]

ROOM = fondo('63-dormitorio-tormenta')
INT = fondo('244-interior-oido', .45)

NAME_T = wt(11, 2) - .05          # "positional"
ROOMCAM = (290, 580, 1.2)

def rotated(fn, pivot, deg, im):
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); canvas(layer); fn()
    px, py = screen(*pivot)
    layer = layer.rotate(deg, Image.Resampling.BICUBIC, center=(px * S, py * S))
    im.paste(layer, (0, 0), layer); canvas(im)

ARRANQUE = at(2, .5)   # fotograma 0: el problema ya pasando
def room_frame(t, i, u):
    camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    lie = e(u / .6) if i == 1 else (1 if i in (0, 2, 11, 12) else 0)
    spin = (e(u / .2) if i == 2 else (1 if i == 0 else 0))
    hx, hy = lerp(340, 255, lie), lerp(520, 610, lie)
    def you():
        person(340, 520, .85, t, eyes=1 if spin else eyes, scare=.6 * spin, grimace=.4 * spin, smile=i == 13, lap=.6)
    rotated(you, (340, 520 + 200 * .85), 90 * lie, im)
    if spin > 0:
        for k in range(3):   # espirales de mareo
            a0 = t * 4 + k * 2.1
            pts = [(140 + (18 + 3 * j) * cos(a0 + j * .5), 470 + (18 + 3 * j) * sin(a0 + j * .5) * .6) for j in range(14)]
            line(pts, col(Y, .8), 3)
        im = im.rotate(6 * spin * sin(t * 5), Image.Resampling.BICUBIC, fillcolor=K); canvas(im)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 56, Y, 4); stxt(270, 150, TX['name2'], 30, W_, 3)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: inner ear ----------
LOOPS = [((210, 300), 95, 120, 0), ((340, 330), 120, 80, .5), ((260, 420), 130, 70, -.3)]
SAC = (290, 560)
def loop_pts(c, rx, ry, rot, n=40):
    return [(c[0] + rx * cos(a) * cos(rot) - ry * sin(a) * sin(rot), c[1] + rx * cos(a) * sin(rot) + ry * sin(a) * cos(rot)) for a in [k * 2 * pi / n for k in range(n + 1)]]
def ear(t, swirl, loose, tumble):
    for c, rx, ry, rot in LOOPS:
        pts = loop_pts(c, rx, ry, rot)
        line(pts, K, 30); line(pts, '#ead6b8', 24); line(pts, '#9fd8ef', 12)
    body([(200, 520), (380, 520), (400, 600), (330, 640), (220, 630), (180, 580)], '#ead6b8', K, 4)
    rect(220, 560, 150, 22, '#c9e6c0', 8, 2)                                    # gel
    for k in range(10):
        if k < 3 and loose > 0: continue
        rect(228 + 14 * k, 548, 10, 10, W_, 2, 1.5)
    # fluid particles in the first loop
    pts = loop_pts(*LOOPS[0], n=60)
    for j in range(8):
        a = (j / 8 + swirl * t * .25) % 1
        q = pts[int(a * 60)]; dot(*q, 4, A)
    # hair tuft (cupula) at the bottom of loop 0
    base = pts[15]; bend = 18 * clamp(swirl)
    for k in range(5): line([(base[0] - 8 + 4 * k, base[1] + 8), (base[0] - 8 + 4 * k + bend, base[1] - 22)], Y, 3)
    if loose > 0:
        for k in range(3):
            if tumble > 0: q = pts[int(((k * .06 + t * .3 * tumble) % 1) * 60)]
            else: q = mix((228 + 14 * k, 548), pts[45 + 3 * k], loose)
            rect(q[0] - 6, q[1] - 6, 12, 12, W_, 2, 2)
    return pts

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((250, 400, 2.4), (290, 470, 1.15), e(u / .8)))
    else: camset(290, 470, 1.15)
    im = background(INT); canvas(im)
    swirl = 1 if i in (5, 6) else (1 if i >= 9 else 0)
    loose = f(8.2, 8.7) if i >= 8 else 0
    tumble = 1 if i >= 9 else 0
    pts = ear(t, swirl, loose, tumble)
    if i == 4: tag(210, 300, TX['loops'], '#9fd8ef', dy=-125)
    if i == 5: tag(*pts[15], TX['hairs'], Y, dx=-90, dy=60)
    if i == 6 or i == 10:
        dot(430, 270, 46, "#e48aa9", 3); tag(430, 270, TX['brain'], Y, dx=-20, dy=-70)
        for k in range(2): arrow(pts[15], (400, 300), col(Y, .6), 4)
    if i == 7: tag(290, 548, TX['crystals'], W_, dy=110); ring(290, 552, 50, t)
    if i == 8: tag(240, 548, TX['loose'], '#ff7a6b', dy=110)
    if i == 10:
        im = im.rotate(5 * sin(t * 5), Image.Resampling.BICUBIC, fillcolor=K); canvas(im)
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
    note(at(1, .2), .6, .012, 0, decay=3, noise=30)
    note(at(2, .1), 1.6, .02, 300, 200, decay=1); note(at(2, .3), 1.4, .015, 303, 203, decay=1)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(3): note(at(8, .3) + .12 * k, .08, .02, 1600 - 200 * k)
    note(at(9, .2), 1.2, .015, 200, 260, decay=1)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
