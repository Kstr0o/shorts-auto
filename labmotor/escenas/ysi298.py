# Scene: "What if every slushie gave you a headache behind your eyes for a minute?" (14 sentences)
# 0-2 living room on a hot day (slushie too fast, stab in the forehead) · 3-10 the head in profile: cold palate, artery widens, nerve, wrong address
# 11-13 back: name, tongue trick, slow down
from base import *

TX = {
 'en': dict(hook='OW. My brain!', inside='Inside your head', titles={4: 'Roof of your mouth', 5: 'Chilled in seconds',
        6: 'An artery widens', 7: 'Pain sensors', 8: 'A big face nerve', 9: 'Wrong address', 10: 'Warm again',
        11: 'Brain freeze', 12: 'Tongue on the roof'},
        hot='32 °C', slush='Slushie', ow='OW!', palate='Palate', ice='Ice', artery='Artery', warm='Warm blood', sensor='Sensors',
        nerve='Nerve', here='"It\'s here!"', card1='Or just slow down', card2='on that slushie'),
}[LANG]

ROOM = painted('estallido.png', (552, 0, 984, 768))
INT = dark()

NAME_T = wt(11, -1) - .05
PAIN_T = wt(2, 4)                 # "stabs"
ROOMCAM = (270, 480, 1.)

def cup(x, y):
    poly([(x - 20, y - 40), (x + 20, y - 40), (x + 14, y + 30), (x - 14, y + 30)], '#ff5d8f', 3)
    rect(x - 22, y - 46, 44, 10, W_, 4, 2); line([(x + 6, y - 46), (x + 18, y - 80)], '#ffcf55', 5)

def room_frame(t, i, u):
    camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    x, y, m = 300, 500, .8
    pain = clamp((t - PAIN_T + .1) / .2) if i == 2 else (1 if i == 0 else 0)
    drink = i in (1, 12, 13) or (i == 2 and pain < .5)
    person(x, y, m, t, eyes=0 if pain > .5 else eyes, phone=0, grimace=.8 * pain, scare=.2 * pain, smile=i == 13,
           reachL=(x - 30 * m, y - 40 * m), reach=pain)
    if drink: cup(x + 60, y + 50)
    else: cup(x + 80, y + 150)
    if i == 1: stag(*screen(120, 330), TX['hot'], '#ff9f43', 24); dot(120, 260, 34, Y, 3)
    if pain > .3:
        for j in range(2): bolt((x - 20, y - 70), (x + 40, y - 120), t, Y, 4, j)
        stag(*screen(430, 380), TX['ow'], '#ff6b6b', 26)
    if i == 12: ring(x, y + 40, 30, t)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 50, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1 and u > .3: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: the head in profile (facing right) ----------
PAL = [(230, 560), (300, 545), (370, 555), (420, 580)]
ART = [(250, 700), (260, 600), (290, 520), (320, 420), (330, 330)]
NRV = [(310, 470), (360, 400), (400, 330), (420, 280)]
def head(cold):
    body([(120, 300), (260, 180), (420, 200), (470, 300), (480, 420), (500, 520), (470, 620), (420, 700), (250, 760), (120, 640)], col(SKIN, .9), K, 4)
    oval(260, 290, 150, 100, '#e48aa9', 3)                     # brain
    oval(420, 330, 30, 20, W_, 3); dot(430, 332, 9, K)          # eye
    line(PAL, tuple(round(v) for v in mix((233, 138, 160), (110, 190, 240), cold)), 10)
    for k, q in enumerate(PAL): dot(q[0], q[1] - 12, 7, '#c0392b' if cold < .5 else '#6fb7e8', 2)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((330, 560, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    cold = f(5.1, 5.6) if i == 5 else (1 if 6 <= i <= 9 else 0)
    head(cold)
    w = 14 + (14 * f(6.1, 6.7) if i == 6 else (14 if i in (7, 8, 9) else (14 * (1 - f(10.1, 10.7)) if i == 10 else 0)))
    if i >= 6: tube(ART, '#c0392b', w, 3)
    if i == 4: tag(PAL[1][0], PAL[1][1], TX['palate'], '#e98aa0', dy=90); ring(*PAL[1], 40, t)
    if i == 5:
        for k in range(3): rect(300 + 30 * k - 20, 590 + 10 * sin(t * 3 + k), 28, 28, col('#d8f1ff', .9), 6, 2)
        tag(330, 620, TX['ice'], '#9fd8ef', dy=90)
    if i == 6:
        tag(*ART[2], TX['artery'], '#ff8a7a', dx=-140); tag(*ART[0], TX['warm'], '#ff8a7a', dx=-130)
        for k in range(3): dot(*ART[int((t * 3 + k) % 4)], 8, Y)
    if i == 7:
        for k in range(1, 4): dot(ART[k][0] + 18, ART[k][1], 9 + 3 * sin(t * 9 + k), '#ff6b6b', 2)
        tag(*ART[2], TX['sensor'], '#ff6b6b', dx=-150)
    if i >= 8 and i <= 9:
        line(NRV, Y, 7)
        for j in range(3): q = mix(NRV[0], NRV[-1], (t * .8 + j / 3) % 1); dot(*q, 8, Y, 2)
        if i == 8: tag(*NRV[2], TX['nerve'], Y, dx=90)
    if i == 9:
        ring(400, 250, 40, t, '#ff6b6b'); tag(400, 250, TX['here'], '#ff6b6b', dy=-60)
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
    for k in range(3): note(at(1, .3 + .15 * k), .1, .02, 0, decay=6, noise=6)
    note(PAIN_T, .4, .04, 1600, 900)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(7, .3), .3, .02, 1300)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
