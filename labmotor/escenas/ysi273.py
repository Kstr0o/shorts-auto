# Scene: "What if you felt your phone buzz in your pocket when it never did?" (14 sentences)
# 0-2 classroom (waiting, buzz on the leg, nothing) · 3-10 signals from the skin, the brain's bar, a twitch slips over
# 11-13 back in class: name, how common, switch off vibration
from base import *

TX = {
 'en': dict(hook='Did it buzz?', inside='Inside your brain', titles={4: 'Tiny signals', 5: 'Noise: ignored', 6: 'Buzz = important',
        7: 'The bar drops', 8: 'A twitch slips over', 9: '"That was my phone!"', 10: 'A false alarm', 11: 'Phantom vibration',
        12: 'Nearly 9 in 10 students'},
        skin='Skin signals', bar='Buzz bar', noise='Noise', twitch='Twitch', phone='Phone?', nothing='No messages', name='...your name?',
        card1='Turn off vibration for a while', card2='and watch it fade'),
}[LANG]

ROOM = fondo('91-universidad')
INT = fondo('242-interior-cerebro', .45)

NAME_T = wt(11, -1) - .05
BUZZ_T = wt(2, 3)                 # "buzz"
ROOMCAM = (300, 600, 1.3)

def phone_icon(x, y, s=1., buzz=0, t=0, screen_on=False):
    rect(x - 18 * s, y - 34 * s, 36 * s, 68 * s, '#1b2743', 7 * s, 3)
    rect(x - 13 * s, y - 27 * s, 26 * s, 50 * s, A if screen_on else '#2c3a5c', 3 * s)
    if buzz > 0:
        for side in (-1, 1):
            for k in range(2):
                xx = x + side * (28 + 10 * k) * s
                line([(xx, y - 14 * s), (xx + 4 * side * s, y - 4 * s), (xx, y + 6 * s), (xx + 4 * side * s, y + 16 * s)], col(Y, buzz), 3)

ARRANQUE = at(2, .5)   # fotograma 0: el problema ya pasando
def room_frame(t, i, u):
    if i == 2: camset(*mix(ROOMCAM, (330, 620, 1.55), e(u / .4)))
    else: camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    grab = e((t - BUZZ_T - .4) / .4) if i == 2 else (1 if i in (0, 10) else 0)
    buzz = (1 if 0 < t - BUZZ_T < .5 else 0) if i == 2 else (.8 * (sin(t * 9) > 0) if i == 0 else 0)
    person(330, 520 + 2 * sin(t * 2.4), .85, t, eyes=eyes, sit=1, look=-.4 if i == 1 else 0, down=.6 if grab > .5 else 0,
           phone=grab, scare=.25 * (i == 2 and grab > .5), smile=i == 13)
    if grab < .5:                                                                        # en el bolsillo del pantalón
        rect(338, 640, 40, 46, '#1e2f55', 6, 2); phone_icon(358, 650, .55, buzz, t)
        if buzz: ring(358, 660, 34, t)
    if grab > .5 and i == 2: tag(420, 450, TX['nothing'], '#9db0ea', dy=-50); stxt(*screen(470, 520), '?', 50, Y, 4)
    if i == 1: tag(220, 400, '...', W_)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 46, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: the brain's buzz bar ----------
SP = [(.05, .3), (.13, .2), (.2, .45), (.28, .25), (.37, .35), (.45, .18), (.52, .5), (.6, .28), (.68, .22), (.76, .4), (.84, .3), (.92, .26)]
X0, X1, YB, H = 50, 490, 640, 240
def chart(t, bar, twitch, discard):
    rect(X0 - 10, YB - H - 20, X1 - X0 + 20, H + 40, col('#0f1a33', .85), 16, 3, '#6d8fa6')
    line([(X0, YB), (X1, YB)], '#6d8fa6', 3)
    sh = (t * .12) % 1
    for k, (x, h) in enumerate(SP):
        xx = X0 + ((x - sh) % 1) * (X1 - X0)
        hh = h * H
        over = hh > bar * H
        c = Y if over else ('#6d8fa6' if discard else A)
        line([(xx - 8, YB), (xx, YB - hh), (xx + 8, YB)], c, 4)
    if twitch > 0:
        xx = X0 + .7 * (X1 - X0); hh = .5 * H
        line([(xx - 10, YB), (xx, YB - hh * twitch), (xx + 10, YB)], Y, 6); return (xx, YB - hh * twitch)
    return None

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 220, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    oval(270, 230, 180, 110, '#e48aa9', 4)
    for a, b, c in [((120, 220), (180, 160), (250, 200)), ((290, 170), (360, 140), (420, 200)), ((140, 280), (230, 250), (300, 290))]: curve(a, b, c, '#b65a80', 5)
    bar = lerp(.85, .45, f(7.1, 7.7))
    twitch = f(8.1, 8.4)
    crowd = i == 10 and u > .4
    tip = None if crowd else chart(t, bar, twitch, discard=i >= 5)
    if i >= 5 and not crowd:
        yb = YB - bar * H
        line([(X0, yb), (X1, yb)], col(Y, .9), 4); stag(*screen(X0 + 70, yb - 30), TX['bar'], Y, 20)
    if i == 4: stag(*screen(270, YB - H - 50), TX['skin'], A, 22)
    if i == 5: stag(*screen(150, YB + 50), TX['noise'], '#9aa7b8', 20); stxt(*screen(220, 260), 'X', 50, '#ff7a6b', 4)
    if i == 6:
        phone_icon(270, 240, 1.4, .5 + .5 * sin(t * 10), t, True); stag(*screen(270, 330), '!', Y, 28)
    if i == 7: arrow((480, YB - .85 * H), (480, YB - .5 * H), Y, 5)
    if i >= 8 and tip:
        ring(*tip, 30, t); tag(*tip, TX['twitch'], Y, dy=-50)
        if i >= 8: arrow(tip, (300, 330), col(Y, f(8.4, 8.8)), 5)
    if i == 9 or i == 10:
        phone_icon(270, 230, 1.5, .5 + .5 * sin(t * 10) if i == 9 else 0, t, True)
        if i == 10: stxt(*screen(270, 230), 'X', 90, '#ff7a6b', 5)
    if crowd:
        for k in range(5): person(70 + 100 * k, 520 + 20 * (k % 2), .32, t + k, look=.3 * (k - 2))
        tag(370, 480, TX['name'], Y, dy=-60)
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
    for k in range(4): note(BUZZ_T + .1 * k, .08, .03, 140, 140, decay=1)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(7, .3), .6, .014, 600, 300)
    note(at(8, .4), .1, .03, 900); note(at(9, .2), .1, .03, 140, decay=1); note(at(9, .25), .1, .03, 140, decay=1)
    note(at(10, .3), .3, .02, 300, 200)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
