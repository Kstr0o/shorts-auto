# Scene: "What if your fingers wrinkled in the bath because your nerves told them to?" (14 sentences)
# 0-2 bath (relaxing, raisin fingers) · 3-10 inside a fingertip: the soaking myth, the cut-nerve finger, vessels that shrink, ridges
# 11-13 back: name, drying off, rain tires
from base import *

TX = {
 'en': dict(hook='Raisin fingers?', inside='Inside your finger', titles={4: 'Just soaking?', 5: 'Something strange', 6: 'Cut nerve: no wrinkles',
        7: 'Nerves on purpose', 8: 'Vessels shrink', 9: 'Skin folds', 10: 'Tire treads', 11: 'A nerve reflex', 12: 'Dry: smooth again'},
        water='Water', nerve='Nerve', vessel='Vessels', cut='Cut', smooth='Smooth', grip='Grip!', card1='Your fingers', card2='put on rain tires'),
}[LANG]

INT = fondo('49-interior-piel', .45)

NAME_T = wt(11, 0) - .05

def bath(t):
    for k in range(8): line([(0, 300 + 60 * k), (540, 300 + 60 * k)], '#2d5672', 2)
    body([(40, 560), (500, 560), (480, 760), (60, 760)], W_, K, 4)
    for k in range(9):
        q = (80 + 48 * k, 565 + 6 * sin(t * 2 + k)); dot(*q, 22, col('#e8f6ff', .95), 2)
def big_hand(x, y, wr, t):
    oval(x, y, 70, 60, SKIN, 4)
    for k in range(4):
        fx = x - 54 + 36 * k
        rect(fx - 14, y - 150, 28, 110, SKIN, 14, 4)
        for j in range(5): curve((fx - 12, y - 130 + 16 * j), (fx, y - 138 + 16 * j), (fx + 12, y - 130 + 16 * j), col('#9a4a26', wr), 4)

def room_frame(t, i, u):
    camset(270, 480, 1.)
    im = INT.copy(); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    person(270, 420 + 3 * sin(t * 1.5), .8, t, eyes=eyes * (.6 if i == 1 else 1), sit=1, smile=i in (1, 13), scare=.3 * (i in (0, 2)))
    bath(t)
    if i in (0, 2, 11): big_hand(420, 470, 1 if i != 2 else e(u / .5), t)
    if i == 12:
        big_hand(420, 470, 1 - e(u / .7), t); tag(420, 470, TX['smooth'], Y, dy=90)
        rect(90, 380, 110, 140, '#9fd8ef', 14, 3)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 46, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 38, W_, 3)
    if i == N - 1 and u > .3: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: a fingertip slice ----------
def finger(folds, vw, nerve_on, cut, t):
    top = [(60 + 10 * k, 330 + folds * 22 * sin(k * .9)) for k in range(43)]
    poly(top + [(480, 720), (60, 720)], '#ffc49a', 0); line(top, '#d77a55', 6)
    for y in (460, 560):
        tube([(60, y), (480, y)], '#c0392b', 12 + 18 * vw, 3)
    xs = [(60, 650), (200, 640), (300, 655)]
    if cut: line(xs[:2], Y, 7); line([(240, 645), (480, 660)], Y, 7); line([(214, 620), (226, 670)], '#ff6b6b', 5)
    else:
        line([(60, 650), (480, 660)], Y, 7)
        if nerve_on:
            for j in range(4): q = (60 + ((t * 200 + j * 110) % 420), 652); dot(*q, 8, Y, 2)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 420, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    vw = 1 - f(8.1, 8.8) if i == 8 else (0 if i in (9, 10) else 1)
    folds = f(9.1, 9.7) if i == 9 else (1 if i == 10 else 0)
    finger(folds, vw, i >= 7, i == 6, t)
    if i == 4:
        for k in range(5):
            ph = (t * .6 + k / 5) % 1; dot(80 + 90 * k, lerp(200, 330, ph), 8, '#9fd8ef')
        tag(270, 230, TX['water'] + ' = ?', '#9fd8ef', dy=-40)
    if i == 5: stxt(*screen(270, 240), '!', 90, Y, 4)
    if i == 6: tag(220, 650, TX['cut'], '#ff6b6b', dy=70); tag(270, 330, TX['smooth'], W_, dy=-80)
    if i == 7: tag(400, 660, TX['nerve'], Y, dy=60)
    if i == 8: tag(400, 460, TX['vessel'], '#ff8a7a', dy=-60)
    if i == 10:
        dot(270, 220, 50, '#9fd8ef', 3)
        for k in range(5): line([(225 + 22 * k, 270), (235 + 22 * k, 300)], K, 4)
        tag(270, 220, TX['grip'], Y, dx=130)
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
    note(0, 2.0, .005, 0, decay=.5, noise=12)
    note(at(2, .3), .3, .02, 500, 700)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(6, .2), .1, .04, 0, decay=7, noise=3)
    note(at(9, .2), .6, .02, 400, 250)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
