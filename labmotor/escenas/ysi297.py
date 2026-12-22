# Scene: "What if you jolted awake every night feeling like you fell off a cliff?" (14 sentences)
# 0-2 bedroom (drifting off, the fall, the jerk) · 3-10 the brain handover: wake and sleep systems, limp muscles, false alarm
# 11-13 back in bed: name, caffeine/stress, your brain overreacting
from base import *

TX = {
 'en': dict(hook='Falling?!', inside='Inside your brain', titles={4: 'A handover', 5: 'Sleep takes over', 6: 'Muscles go limp',
        7: 'Wake is half on', 8: '"We\'re falling!"', 9: 'Emergency signal', 10: 'The jolt', 11: 'Hypnic jerk',
        12: 'Caffeine, stress, late nights'},
        wake='Wake', sleep='Sleep', coffee='Caffeine', stress='Stress', limp='Limp', alarm='Catch!', fall='Falling?', card1="You're not falling",
        card2='your brain is overreacting'),
}[LANG]

ROOM = fondo('67-litera')
INT = fondo('245-interior-nervio', .45)

NAME_T = wt(11, -1) - .05
JERK_T = wt(2, 11)                 # "jerks"

def rotated(fn, pivot, deg, im):
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); canvas(layer); fn()
    px, py = screen(*pivot)
    layer = layer.rotate(deg, Image.Resampling.BICUBIC, center=(px * S, py * S))
    im.paste(layer, (0, 0), layer); canvas(im)

ARRANQUE = JERK_T + .04   # fotograma 0: el problema ya pasando
def room_frame(t, i, u):
    camset(270, 480, 1.)
    im = background(ROOM); canvas(im)
    jerk = (clamp((t - JERK_T + .05) / .08) * (1 - clamp((t - JERK_T - .25) / .2))) if i == 2 else (max(0, sin(t * 2.5)) ** 8 if i == 0 else 0)
    hx, hy = 250, 520 - 30 * jerk
    asleep = i in (1, 13) or (i == 2 and t < JERK_T) or i == 12
    shock = .6 if i == 2 and t > JERK_T else 0
    rotated(lambda: person(hx, hy, .7, t, eyes=0 if asleep else 1, scare=max(jerk, shock), smile=i == 13), (hx, hy), 90 - 6 * jerk, im)
    body([(330, 470), (450, 450), (540, 470), (540, 640), (330, 640)], '#4f9a86', '#7cc4ad', 4)
    if asleep: zzz(200, 400, t)
    if i == 2 and t > JERK_T - .3 and t < JERK_T + .1:
        for k in range(3): line([(150 + 40 * k, 300), (150 + 40 * k, 380)], col(W_, .6), 4)   # líneas de caída
    if jerk > .2:
        for k in range(3): dot(300, 520, 60 + 30 * k, None, 3, col(Y, jerk * (1 - k / 3)))
    if i == 12:
        for k, (s_, c) in enumerate(((TX['coffee'], '#c98f4f'), (TX['stress'], '#ff6b6b'), ('2:00 AM', '#9db0ea'))):
            if u > k * .25: tag(110 + 160 * k, 300, s_, c)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 50, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 32, W_, 3)
    if i == N - 1 and u > .3: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: two systems hand over ----------
def dial(x, y, lvl, c, label):
    rect(x - 60, y - 160, 120, 320, '#0f1a33', 18, 3, '#6d8fa6')
    h = 300 * lvl; rect(x - 50, y + 150 - h, 100, h, c, 12)
    stag(*screen(x, y + 200), label, c, 22)
def body_icon(limp, t):
    x, y = 270, 640
    tube([(x, y - 60), (x, y + 40)], '#9fd8ef', 26, 3)
    for s in (-1, 1):
        a = lerp(1.2, .25, limp)
        tube([(x, y - 40), (x + s * 70 * sin(a), y - 40 + 70 * cos(a))], '#9fd8ef', 18, 3)
        tube([(x, y + 40), (x + s * 40 * sin(a * .6), y + 120)], '#9fd8ef', 18, 3)
    dot(x, y - 90, 30, '#9fd8ef', 3)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 400, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    sl = f(4.2, 6.0) if i <= 5 else 1
    wk = 1 - .6 * sl
    if i == 10: wk = 1
    dial(110, 360, wk, Y, TX['wake']); dial(430, 360, sl, '#9db0ea', TX['sleep'])
    limp = f(6.0, 6.8) if i == 6 else (1 if i in (7, 8, 9) else 0)
    body_icon(limp, t)
    if i == 4: arrow((180, 300), (360, 300), W_, 6)
    if i == 6: tag(270, 640, TX['limp'], '#9fd8ef', dx=150)
    if i == 7: ring(110, 360, 100, t)
    if i == 8:
        arrow((270, 560), (160, 420), '#9fd8ef', 5)
        stag(*screen(160, 230), TX['fall'], '#ff6b6b', 24)
    if i == 9:
        for j in range(3): bolt((110, 520), (270, 600), t, Y, 4, j)
        stag(*screen(270, 230), TX['alarm'], Y, 26)
    if i == 10:
        k = abs(sin(t * 18)) * (1 - u)
        body_icon(-.3 * k, t)
        for r in (90, 130): dot(270, 640, r + 20 * k, None, 3, col(Y, .5 + .5 * k))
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
    note(JERK_T - .3, .3, .02, 600, 200)
    note(JERK_T, .12, .06, 0, decay=7, noise=3)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(8, .3), .3, .02, 600, 250)
    for k in range(3): note(at(9, .2 + .12 * k), .1, .03, 1200)
    note(at(10, .1), .12, .06, 0, decay=7, noise=3)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
