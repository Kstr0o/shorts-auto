# Scene: "What if your leg cramped so hard at night it woke you up screaming?" (14 sentences)
# 0-2 bedroom (asleep, the calf locks) · 3-10 inside the leg: nerve, tendon brake, pointed foot, nonstop firing, the knot
# 11-13 back: name, pull your toes up, grab your toes
from base import *

TX = {
 'en': dict(hook='AAAH! My leg!', inside='Inside your leg', titles={4: 'Nerve says: move', 5: 'The brake sensor', 6: 'Foot points down',
        7: 'Muscle short, brake quiet', 8: 'Nonstop firing', 9: 'Squeeze, and hold', 10: 'The knot', 11: 'Night leg cramp',
        12: 'Toes toward your knee'},
        nerve='Nerve', calf='Calf', brake='Brake', ow='OW!', knot='Knot', card1='Next time, grab your toes',
        card2='not the pillow'),
}[LANG]

ROOM = fondo('03-dormitorio-noche')
INT = fondo('246-interior-musculo', .45)

PASOS = [(6, 'Short'), (7, 'No brake'), (8, 'Nerve'), (9, 'Locked')]   # prueba "lista"
NAME_T = wt(11, -1) - .05
CRAMP_T = wt(2, 3)                # "locks"

def rotated(fn, pivot, deg, im):
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); canvas(layer); fn()
    px, py = screen(*pivot)
    layer = layer.rotate(deg, Image.Resampling.BICUBIC, center=(px * S, py * S))
    im.paste(layer, (0, 0), layer); canvas(im)

def room_frame(t, i, u):
    camset(270, 480, 1.)
    im = background(ROOM); canvas(im)
    cramp = clamp((t - CRAMP_T) / .2) if i == 2 else (1 if i in (0, 11) else 0)
    asleep = i == 1 or (i == 2 and cramp < .5)
    if i in (12, 13):
        person(290, 470, .8, t, sit=1, smile=i == 13, reachL=(200, 640), reach=.9 if i == 12 else 0, grimace=.3 * (i == 12))
        body([(60, 640), (250, 615), (440, 630), (540, 670), (540, 980), (40, 980)], '#4f9a86', '#7cc4ad', 4)
        if i == 12: oval(190, 640, 30, 20, SOCK, 3); arrow((190, 610), (230, 560), Y, 5)
    else:
        hx, hy = 250, 520
        rotated(lambda: person(hx, hy, .7, t, eyes=0 if asleep else 1, scare=.8 * cramp, grimace=.5 * cramp), (hx, hy), 90, im)
        body([(330, 470), (450, 450), (540, 470), (540, 640), (330, 640)], '#4f9a86', '#7cc4ad', 4)
        if asleep: zzz(200, 400, t)
        if cramp > .3:
            oval(470, 470, 40, 26 + 3 * sin(t * 20), '#4f9a86', 4); ring(470, 470, 50, t, '#ff6b6b')
            stag(*screen(450, 360), TX['ow'], '#ff6b6b', 26)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 46, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 38, W_, 3)
    if i == N - 1 and u > .3: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: the lower leg from the side ----------
KNEE = (300, 230); ANK = (300, 620)
def leg(foot_a, short, squeeze, t):
    tube([KNEE, ANK], '#ffc49a', 80, 4)                           # shin
    toes = (ANK[0] + 150 * cos(foot_a), ANK[1] + 150 * sin(foot_a))
    tube([ANK, toes], '#ffc49a', 60, 4)
    h = lerp(150, 105, short); cy = lerp(400, 380, short)
    sh = 3 * sin(t * 30) * squeeze
    oval(230 + sh, cy, lerp(52, 66, short), h, tuple(round(v) for v in mix((226, 120, 120), (200, 40, 50), squeeze)), 4)
    line([(230, cy + h), (232, ANK[1] + 10)], W_, 10)              # tendon
    return (232, cy + h + 40)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((230, 400, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    foot_a = math.radians(lerp(-10, 45, f(6.1, 6.8))) if i == 6 else math.radians(45 if i >= 7 else -10)
    short = f(6.1, 6.8) if i == 6 else (1 if i >= 7 else 0)
    squeeze = f(9.1, 9.5) if i == 9 else (1 if i == 10 else 0)
    sensor = leg(foot_a, short, squeeze, t)
    line([(150, 150), (190, 250), (220, 330)], Y, 7)             # nerve
    speed = 2.5 if i in (8, 9, 10) else .8
    if i >= 4:
        for j in range(4 if speed < 2 else 9):
            q = mix((150, 150), (220, 330), (t * speed + j / (4 if speed < 2 else 9)) % 1); dot(*q, 8, Y, 2)
    brake_on = 0 if i >= 7 else 1
    if i >= 5:
        dot(*sensor, 12, col(A, .25 + .75 * brake_on), 3)
        if brake_on:
            for j in range(2): q = mix(sensor, (160, 200), (t * .8 + j / 2) % 1); dot(*q, 6, A)
    if i == 4: tag(150, 150, TX['nerve'], Y, dx=-70, dy=80); tag(230, 400, TX['calf'], '#ff8a7a', dx=-130)
    if i == 5: tag(*sensor, TX['brake'], A, dx=-110); ring(*sensor, 30, t, A)
    if i == 7: tag(*sensor, TX['brake'] + ': zzz', '#6d8fa6', dx=-130)
    if i == 10: ring(230, 380, 90, t, '#ff6b6b'); tag(230, 380, TX['knot'], '#ff6b6b', dx=150)
    tt = TX['inside'] if i == 3 else TX['titles'].get(i, '')
    if tt: stxt(270, 89, tt, 38, W_, 3)
    return im

def frame(t):
    i, u, p = phase(t)
    if 3 <= i <= 10:
        im = inside_frame(t, i, u, p)
        if i == 3 and u < .14: im = Image.blend(room_frame(t, 2, 1.), im, e(u / .14))
    else: im = room_frame(t, i, u)
    if i < N - 1: canvas(im); lista(PASOS, t)
    return im

def sonidos(note, zap, rng):
    note(CRAMP_T, .5, .04, 300, 900)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(6): note(at(8, .1 + .1 * k), .06, .02, 1300)
    note(at(9, .2), .8, .02, 90, 70, decay=1.5)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
