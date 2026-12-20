# Scene: "What if a sudden noise made you fall over stiff as a board?" (14 sentences)
# 0-2 living room (a pan drops, you lock up and topple) · 3-10 startle switch in the brain stem and its glycine brake
# 11-13 back in the room: name, treatment, don't sneak up
from base import *

TX = {
 'en': dict(hook='Stiff as a board?', inside='Inside your brain', titles={4: 'A startle switch', 5: 'Bang!', 6: 'Glycine: the brake',
        7: 'A tiny startle', 8: 'Brake broken', 9: 'Full power', 10: 'Awake, but locked', 11: 'Hyperekplexia', 12: 'It can be treated'},
        clang='CLANG!', switch='Startle switch', stem='Brain stem', muscles='Muscles', brake='Glycine brake', gene='Faulty gene',
        blink='Blink', jump='Jump', awake='Awake', nohands='No hands out', power='Startle',
        card1="Friend startles hard?", card2="Never sneak up on them"),
}[LANG]

ROOM = painted('estallido.png', (552, 0, 984, 768))
INT = Image.blend(painted('estallido.png', (552, 768, 984, 1536)), Image.new('RGB', (1080, 1920), K), .45)

NAME_T = wt(11, -1) - .05
DROP_T = wt(1, 7)                 # "drops"
ROOMCAM = (270, 600, 1.2)

def rotated(fn, pivot, deg, im):
    """dibuja fn() en una capa y la gira 'deg' grados alrededor de pivot (mundo); vuelve al lienzo im"""
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); canvas(layer); fn()
    px, py = screen(*pivot)
    layer = layer.rotate(deg, Image.Resampling.BICUBIC, center=(px * S, py * S))
    im.paste(layer, (0, 0), layer); canvas(im)

def pan(x, y, ang):
    c, s_ = cos(ang), sin(ang)
    def T(a, b): return (x + a * c - b * s_, y + a * s_ + b * c)
    poly([T(-40, -10), T(40, -10), T(34, 12), T(-34, 12)], '#3b3f4a', 3)
    line([T(40, 0), T(100, -4)], K, 12); line([T(40, 0), T(100, -4)], '#6b4428', 7)

def room_frame(t, i, u):
    if i == 2: camset(*mix(ROOMCAM, (300, 640, 1.1), e(u / .5)))
    else: camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    stiff = 1 if i in (0, 2) else (1 - e(u / .4) if i == 11 else 0)
    fall = e((u - .25) / .55) if i == 2 else (1 if i == 0 or i == 11 else 0)
    if i == 0: fall = .55 + .1 * sin(t * 2)
    # amigo con la sartén
    drop = clamp((t - DROP_T) / .35) if i == 1 else (1 if i in (2, 11) else 0)
    person(430, 440, .62, t, eyes=eyes, look=-.5, scare=.4 * (i == 2), coat='#c0563d', reachL=(380, 500), reach=.6 * (1 - drop))
    if i in (0, 1, 2, 11):
        py_ = lerp(500, 610, e(drop)) if i == 1 else 610
        pan(380, py_, 2.8 * e(drop) if i == 1 else 3.0)
        if i == 1 and drop >= 1 or i == 0:
            k = .5 + .5 * sin(t * 12)
            stxt(*screen(420, 560 - 6 * k), TX['clang'], 34, Y, 3)
    x, feet = 140, 520 + 255 * .8
    def you():
        person(x, 520, .8, t, eyes=1 if stiff else eyes, scare=.3 * stiff, look=.6 if i == 1 and drop > 0 else 0, grimace=.8 * stiff)
    rotated(you, (x + 20, feet), -80 * fall, im)
    if i == 2 and u > .8: ring(x + 150, feet - 20, 50, t)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 50, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- inside: brain stem, switch, glycine brake ----------
SWX, SWY = 270, 380
def lever(x, y, a, t):
    rect(x - 70, y + 10, 140, 50, '#8b93a6', 12, 3)
    tip = (x + 80 * sin(a), y + 20 - 80 * cos(a)); tube([(x, y + 20), tip], '#e8e4dc', 14, 3); dot(*tip, 18, '#ff7a6b', 3)
    return tip

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 300, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    oval(270, 200, 210, 140, '#e48aa9', 4)
    for a, b, c in [((100, 180), (170, 110), (240, 150)), ((300, 130), (370, 100), (440, 160)), ((120, 260), (210, 230), (280, 270))]: curve(a, b, c, '#b65a80', 5)
    tube([(270, 300), (270, 470)], '#d97a9b', 70, 4)
    # fuerza del sobresalto
    bang = clamp(1 - abs(p - 5.45) / .4) if 5 <= p < 6 else 0
    small = clamp(1 - abs(p - 7.4) / .35) if 7 <= p < 8 else 0
    full = f(9.0, 9.25) * (1 - f(10.8, 11))
    a = lerp(-.7, .7, max(bang, small * .35, full))
    tip = lever(SWX, SWY, a, t)
    if i >= 4: tag(SWX, SWY, TX['switch'], Y, dx=-170, dy=-30)
    if i == 4: tag(270, 470, TX['stem'], '#f4a6c4', dx=-150, dy=10)
    # freno de glicina: una zapata que sujeta la palanca
    brake = 1 if 6 <= i <= 7 else (1 - f(8.3, 8.7) if i == 8 else 0)
    if brake > 0:
        bx = SWX + 120 + 40 * (1 - brake)
        rect(bx - 20, SWY - 50, 40, 90, col('#7cd992', brake), 10, 3, col(K, brake))
        for k in range(6): dot(bx - 34 + 10 * sin(t * 3 + k), SWY - 60 + 22 * k, 5, col('#7cd992', brake), 1)
        tag(bx, SWY - 60, TX['brake'], '#7cd992', dy=-40)
    if i == 8:
        k = f(8.3, 8.7)
        for j in range(5):   # trozos del freno roto
            ang = j * 1.3; r = 80 * k
            rect(SWX + 120 + r * cos(ang) - 8, SWY + r * sin(ang) - 8, 16, 16, '#7cd992', 4, 2)
        tag(SWX + 120, SWY + 120, TX['gene'], '#ff7a6b')
    # señal a los músculos y figura
    strength = max(bang, small * .35, full)
    if strength > .05:
        for j in range(3): bolt((270, 470), (150 + 120 * j, 600), t, W_ if strength > .5 else A, 3, j)
    rect(390, 520, 34, 220, K, 14, 3, '#6d8fa6')
    if strength > .02: rect(395, 735 - 210 * strength, 24, 210 * strength, '#ff7a6b' if strength > .6 else Y, 10)
    stag(*screen(407, 770), TX['power'], A, 20)
    stiff = full; lie = f(10.05, 10.5)
    def mini():
        person(200, 600 - 20 * small, .45, t, eyes=1 - small * .9 if small > .5 else 1, scare=.9 * stiff + .3 * bang, grimace=.6 * stiff)
    rotated(mini, (210, 600 + 255 * .45), -80 * lie, im)
    if i == 7: tag(200, 600, TX['blink'], A, dx=-110, dy=-40); tag(200, 600, TX['jump'], A, dx=-110, dy=20)
    if i == 10 and u > .4: tag(260, 700, TX['awake'], A, dy=-200); tag(260, 700, TX['nohands'], '#ff7a6b', dy=-150)
    if i == 5 and u < .7: stxt(*screen(110, 250), 'BANG!', 40, Y, 4)
    tt = TX['inside'] if i == 3 else TX['titles'].get(i, '')
    if tt: stxt(270, 89, tt, 39, W_ if i != 9 else Y, 3)
    return im

def frame(t):
    i, u, p = phase(t)
    if 3 <= i <= 10:
        im = inside_frame(t, i, u, p)
        if i == 3 and u < .14: im = Image.blend(room_frame(t, 2, 1.), im, e(u / .14))
        return im
    return room_frame(t, i, u)

def sonidos(note, zap, rng):
    for k in range(3): note(DROP_T + .33 + .09 * k, .5, .06 / (k + 1), 1700 + 300 * k, decay=6)   # clang
    note(DROP_T + .33, .3, .04, 0, decay=6, noise=4)
    note(at(2, .75), .4, .07, 110, 45); note(at(2, .78), .3, .03, 0, decay=5, noise=10)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(5, .45), .4, .05, 0, decay=5, noise=6)
    note(at(8, .45), .3, .03, 0, decay=5, noise=4); note(at(8, .45), .25, .02, 900, 300)
    note(at(9, .3), .6, .03, 140, 70)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
