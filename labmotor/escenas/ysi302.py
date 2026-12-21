# Scene: "What if you forgot why you walked into a room every single time?" (14 sentences)
# 0-2 living room (the plan, walk through the door, blank) · 3-10 inside the brain: memory cut into scenes, the doorway cut, plan left behind
# 11-13 back: name, virtual rooms, walk back through the door
from base import *

TX = {
 'en': dict(hook='Wait... why am I here?', inside='Inside your brain', titles={4: 'Not one long video', 5: 'Cut into scenes',
        6: 'Doorway = scene cut', 7: 'Old scene closes', 8: 'The plan stayed here', 9: 'Hard to find', 10: 'Walk back, find it',
        11: 'The doorway effect', 12: 'Even on a screen'},
        plan='Get the scissors', plan2='Scissors!', what='???', video='One long video', room1='Living room', room2='Kitchen',
        scene='Scene', card1='Forgot? Walk back', card2='through the door'),
}[LANG]

ROOM = fondo('09-pasillo-puerta')
INT = fondo('242-interior-cerebro', .45)

NAME_T = wt(11, -1) - .05
CROSS_T = wt(2, 2)                # "through"
DOOR = (400, 250, 110, 420)

def door():
    x, y, w, h = DOOR
    rect(x - 12, y - 12, w + 24, h + 12, '#8a5a3a', 6, 3)
    rect(x, y, w, h, '#2b2230', 4, 3)

def bubble(x, y, s, t):
    for k, r in enumerate((8, 12)): dot(x - 40 + 22 * k, y + 70 - 26 * k, r, W_, 2)
    stag(*screen(x, y), s, W_, 24)

def room_frame(t, i, u):
    camset(270, 480, 1.)
    im = background(ROOM); canvas(im); door()
    walk = clamp((t - at(2, 0)) / max(.1, CROSS_T - at(2, 0) + .4)) if i == 2 else (1 if i in (0, 11, 12) else 0)
    if i == 13: walk = 1 - e(clamp(u / .5))
    x = lerp(170, 455, e(walk)); m = .72
    blank = walk > .85
    person(x, 470, m, t, step=1 if 0 < walk < 1 else 0, scare=.3 * blank, look=-1 if blank else 0, smile=i == 13)
    if i == 1 or (i == 13 and u > .55): bubble(x + 70, 300, TX['plan'], t)
    if blank and i != 12: bubble(x - 60, 300, TX['what'], t)
    if i == 12:
        rect(90, 200, 220, 150, '#20303f', 10, 4); rect(110, 220, 70, 110, '#2b2230', 3, 2); rect(200, 240, 90, 70, '#5f8fb0', 3, 2)
        line([(200, 350), (200, 380)], K, 6); line([(160, 380), (240, 380)], K, 6)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 46, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1 and u > .3: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: the memory as a film strip of scenes ----------
L = (40, 300, 210, 260); R = (290, 300, 210, 260)
def panel(b, name, on, c):
    x, y, w, h = b
    rect(x, y, w, h, col(c, .25 + .6 * on), 12, 4)
    for k in range(5): rect(x + 12 + 40 * k, y - 26, 22, 14, W_, 3); rect(x + 12 + 40 * k, y + h + 12, 22, 14, W_, 3)
    tag(x + w / 2, y + 40, name, c)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((300, 380, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    if i <= 4:
        oval(270, 430, 210, 150, '#e48aa9', 4)
        for k in range(4): curve((110 + 90 * k, 340), (150 + 90 * k, 430), (110 + 90 * k, 520), '#c96a8c', 4)
        if i == 4:
            rect(30, 640, 480, 70, '#5f8fb0', 10, 4); tag(270, 675, TX['video'], W_)
            if p > 4.5: line([(40, 630), (500, 720)], '#ff6b6b', 10); line([(40, 720), (500, 630)], '#ff6b6b', 10)
    elif i == 5:
        for k in range(3):
            a = f(5.1 + .2 * k, 5.4 + .2 * k)
            if a > 0: rect(30 + 165 * k, 360 - 30 * (1 - a), 150, 200, col('#5f8fb0', a), 10, 4); tag(105 + 165 * k, 400, f"{TX['scene']} {k + 1}", W_)
    else:
        on_old = 1 - f(7.1, 7.6) if i == 7 else (1 if i == 6 else 0)
        on_new = f(7.1, 7.6) if i == 7 else (1 if i >= 8 and i != 10 else (0 if i == 6 else .4))
        if i == 10: on_old = f(10.1, 10.6); on_new = .4
        panel(L, TX['room1'], on_old, '#ffcf55'); panel(R, TX['room2'], on_new, '#7cc4ad')
        rect(250, 280, 30, 300, '#8a5a3a', 4, 3)          # the doorway between scenes
        if i == 6: ring(265, 430, 60, t, Y)
        if i >= 8:
            nx, ny = 145, 470
            tag(nx, ny, TX['plan2'], Y if i in (8, 10) else '#6d8fa6', 20)
            if i in (8, 10): ring(nx, ny, 70, t, Y)
        if i == 9:
            sx = 395 + 50 * sin(t * 2)
            dot(sx, 470, 36, None, 7, W_); line([(sx + 26, 496), (sx + 60, 530)], W_, 9)
            tag(395, 380, '?', '#ff6b6b', 40)
        if i == 10: arrow((380, 600), (160, 600), Y, 7)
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
    for k in range(4): note(at(2, .1 + .12 * k), .08, .018, 0, decay=6, noise=6)
    note(CROSS_T + .3, .5, .03, 500, 300)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(7, .2), .3, .02, 400, 200); note(at(7, .5), .3, .02, 600, 900)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
