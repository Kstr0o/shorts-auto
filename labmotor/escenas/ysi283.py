# Scene: "What if your eyelid twitched on its own for a whole week?" (14 sentences)
# 0-2 bedroom at night (late, coffee, the lower lid flickers) · 3-10 the ring muscle, its nerve endings and the jumpy ones
# 11-13 back: name, harmless, advice
from base import *

TX = {
 'en': dict(hook='Twitch, twitch...', inside='Your eyelid, up close', titles={4: 'A ring of muscle', 5: 'Nerve endings', 6: 'Fire on order',
        7: 'Jumpy endings', 8: 'No order at all', 9: 'Squeeze, let go', 10: 'The flicker', 11: 'Eyelid myokymia', 12: 'Harmless'},
        coffee='Coffee', late='2:00', ring='Ring muscle', ending='Nerve ending', brain='Brain', order='Order', tired='Tired',
        caffeine='Caffeine', stress='Stress', days='Days or weeks', card1='Sleep more, cut the coffee', card2="If it lasts, see a doctor"),
}[LANG]

ROOM = fondo('62-cuarto-adolescente')
INT = fondo('246-interior-musculo', .45)

NAME_T = wt(11, -1) - .05
ROOMCAM = (290, 580, 1.2)
EYE = (270, 430)

def blanket():
    body([(110, 650), (250, 625), (420, 640), (520, 680), (540, 980), (90, 980)], '#4f9a86', '#7cc4ad', 4)
def mug(x, y):
    rect(x - 16, y - 20, 32, 38, W_, 6, 3); line([(x + 16, y - 10), (x + 26, y - 4), (x + 16, y + 6)], K, 4)
    rect(x - 12, y - 16, 24, 8, '#6b4428', 3)

def room_frame(t, i, u):
    if i == 2: camset(*mix(ROOMCAM, (264, 505, 3.0), e(u / .45)))
    elif i == 0: camset(264, 505, 2.6)
    else: camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    person(300, 520 + 3 * sin(t * 1.6), .9, t, eyes=eyes * .8, sit=1, phone=1 if i <= 2 else 0, lap=.6 * (i > 2), down=.3, smile=i == 13)
    blanket()
    for k in range(3): mug(90 + 34 * k, 590)
    if i == 1: tag(124, 590, TX['coffee'], '#d9a066', dy=55)
    rect(70, 440, 80, 40, K, 8, 3, '#6d8fa6'); stxt(*screen(110, 460), TX['late'], 20, '#ff6d6d', 0)
    if i in (0, 2):   # el párpado de abajo tiembla
        lid = (300 - 33 * .9 + 7 * 0, 520 + 6 * .9 + 18)
        for k in range(3):
            if sin(t * 25 + k * 2) > 0:
                line([(lid[0] - 14 + 14 * k, lid[1] + 4), (lid[0] - 10 + 14 * k, lid[1] + 10)], Y, 1.6)
        ring(lid[0], lid[1] - 4, 22, t)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 46, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3); tag(270, 300, TX['days'], A)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: the eye and its ring muscle ----------
def ring_muscle(t, twitch, glow):
    for k in range(48):
        a = k * 2 * pi / 48
        r0, r1 = 150, 210
        tw = 0
        if twitch > 0 and .9 < a < 2.2: tw = twitch * (8 + 8 * sin(t * 30 + k))
        c = '#e05a6a' if not (glow and .9 < a < 2.2) else '#ffd0d6'
        line([(EYE[0] + (r0 - tw) * cos(a), EYE[1] + (r0 - tw) * sin(a) * .8), (EYE[0] + (r1 - tw) * cos(a), EYE[1] + (r1 - tw) * sin(a) * .8)], c, 7)
def eye():
    oval(*EYE, 135, 80, W_, 4); dot(*EYE, 44, '#4a8fd1', 3); dot(*EYE, 20, K); dot(EYE[0] - 12, EYE[1] - 14, 7, 'white')
ENDS = [(EYE[0] + 180 * cos(a), EYE[1] + 180 * sin(a) * .8) for a in [.3, .8, 1.25, 1.65, 2.1, 2.6, 3.4, 4.2, 5.0, 5.7]]
JUMPY = {2, 3, 4}

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 520, 2.4), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    oval(*EYE, 250, 215, '#ffa772', 4)
    twitch = (f(9.0, 9.2) if i == 9 or i == 10 else 0) * (1 if sin(t * 6) > -.2 else 0)
    if i == 8: twitch = .6 * (sin(t * 7) > .3)
    ring_muscle(t, twitch, twitch > 0)
    eye()
    if i == 4: tag(EYE[0], EYE[1] - 190, TX['ring'], '#ff8c95', dy=-20)
    if i >= 5:
        brain = (60, 250)
        for k, q in enumerate(ENDS):
            line([brain, mix(brain, q, .5), q], col(Y, .35), 3)
            fire = 0
            if i == 6: fire = 1 if (t * 2 + k * .1) % 1 < .25 else 0
            if i >= 7 and k in JUMPY: fire = .5 + .5 * sin(t * 18 + k)
            dot(*q, 9 + 5 * fire, Y if fire > .3 else '#b39a3e', 2)
            if fire > .5 and i >= 8 and k in JUMPY: bolt(q, (q[0] + 30, q[1] + 30), t, Y, 2, k)
        dot(*brain, 40, '#e48aa9', 3); stag(*screen(brain[0] + 10, brain[1] - 60), TX['brain'], '#f4a6c4', 20)
        if i == 5: tag(*ENDS[0], TX['ending'], Y, dx=40, dy=60)
        if i == 6:
            for j in range(3): dot(*mix(brain, ENDS[0], (t * .8 + j / 3) % 1), 7, A, 1.5)
            tag(*brain, TX['order'], A, dx=60, dy=60)
        if i == 7:
            for k, s_ in enumerate([TX['tired'], TX['caffeine'], TX['stress']]):
                if u > k * .25: tag(130 + 140 * k, 720, s_, [W_, '#d9a066', '#ff7a6b'][k])
        if i == 8: stxt(*screen(brain[0] + 120, brain[1] + 10), 'X', 40, '#ff7a6b', 4)
    if i in (9, 10): ring(EYE[0] - 30, EYE[1] + 160, 60, t)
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
    for k in range(6): note(at(2, .4) + .16 * k, .05, .012, 1800)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(4): note(at(6, .2) + .3 * k, .06, .012, 1000)
    for k in range(10): note(at(8, .2) + .1 * k + .03 * rng.random(), .05, .01, 1500 + 400 * rng.random())
    for k in range(6): note(at(9, .2) + .2 * k, .06, .014, 700 + 200 * (k % 2))
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
