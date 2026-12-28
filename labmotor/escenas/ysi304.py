# Escena: "¿Y si te salieran ronchas cada vez que sales de la ducha al frío?" (14 frases)
# 0-2 dormitorio frío al salir de la ducha (vapor, ronchas) · 3-10 la piel por dentro: mastocitos, histamina, vasos, roncha
# 11-13 vuelta: nombre, cuidado con el agua helada, sécate y abrígate
from base import *

TX = {
 'es': dict(hook='¿Alergia… al frío?', inside='Dentro de tu piel', titles={4: 'Mastocitos', 5: 'Histamina dentro', 6: 'Solo si hay peligro',
        7: 'El frío las dispara', 8: 'Los vasos se abren', 9: 'Ronchas y picor', 10: 'Calor: se van', 11: 'Urticaria por frío',
        12: 'Ojo con el agua helada'},
        cold='Frío', hot='Ducha caliente', itch='¡Pica!', mast='Mastocito', hist='Histamina', wound='Herida', allergy='Alergia',
        vessel='Vaso', liquid='Líquido', hour='1 h', card1='Sécate rápido', card2='y abrígate antes de salir'),
}[LANG]

ROOM = fondo('64-dormitorio-invierno')
INT = fondo('49-interior-piel', .45)

NAME_T = wt(11, -1) - .05
ROOMCAM = (270, 480, 1.)
WELTS = [(-50, 110), (40, 130), (-20, 160), (60, 95), (-70, 150), (10, 105), (-40, 40), (45, 20)]

def towel(x, y, m):
    rect(x - 64 * m, y + 130 * m, 128 * m, 70 * m, W_, 14 * m, 3 * m, '#bcd')
    for k in range(3): line([(x - 50 * m, y + (145 + 18 * k) * m), (x + 50 * m, y + (145 + 18 * k) * m)], '#cfdde6', 3 * m)

def room_frame(t, i, u):
    camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    x, y, m = 290, 440, .85
    welts = e((u - .2) / .5) if i == 2 else (1 if i in (0, 11) else 0)
    person(x, y + 2 * sin(t * 3), m, t, eyes=eyes, coat=SKIN, shake=.5 * (i in (1, 2)), scare=.4 * welts, grimace=.3 * (i == 1),
           smile=i == 13, reachL=(x - 20, y + 120), reach=.7 * welts)
    if i < 13: towel(x, y, m)
    for k, (a, b) in enumerate(WELTS):
        if welts * len(WELTS) > k: oval(x + a * m, y + b * m, 12 * m, 9 * m, col('#e0505a', .85), 2)
    if i == 1:
        for k in range(4):
            ph = (t * .5 + k / 4) % 1
            stxt(*screen(x - 80 + 50 * k, y - 140 - 120 * ph), '~', 40, col(W_, .6 * (1 - ph)), 2)
        tag(110, 300, TX['cold'], '#9fd8ef')
    if i in (0, 2) and welts > .3: stag(*screen(420, 400), TX['itch'], '#ff6b6b', 24)
    if i == 13:
        rect(x - 64 * m, y + 60 * m, 128 * m, 130 * m, '#c0563d', 20 * m, 3)       # jersey
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 44, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 38, W_, 3)
    if i == N - 1 and u > .3: card(TX['card1'], TX['card2'])
    return im

# ---------- por dentro: corte de piel ----------
CELLS = [(150, 560), (290, 590), (420, 560)]
def skin(bump=0):
    top = [(40 + 10 * k, 360 - 70 * bump * math.exp(-((40 + 10 * k - 290) / 80) ** 2)) for k in range(47)]
    poly(top + [(500, 800), (40, 800)], '#ffc49a', 0)
    line(top, '#e08f6a', 6)
    line([(40, 440), (500, 440)], col('#e08f6a', .5), 3)
def vessel(w, leak, t):
    tube([(40, 700), (180, 690), (320, 710), (500, 700)], '#c0392b', 24 + 20 * w, 3)
    if leak:
        rng = np.random.default_rng(int(t * 6))
        for k in range(10): dot(200 + 200 * rng.random(), 640 - 180 * rng.random() * leak, 6, col('#9fd8ef', .9))
def mast(x, y, burst, t):
    dot(x, y, 38, '#d8a6ff', 3)
    rng = np.random.default_rng(x)
    for k in range(9):
        a = rng.random() * 6.28; r = 22 * rng.random() + burst * (40 + 60 * ((t * .7 + k / 9) % 1))
        dot(x + r * cos(a), y + r * sin(a), 5, '#6d2b9e' if not burst else col('#6d2b9e', 1 - .5 * burst))

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((290, 450, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    bump = f(9.0, 9.6) if i == 9 else (1 - f(10.2, 10.9) if i == 10 else 0)
    skin(bump)
    vessel(f(8.0, 8.6) if i == 8 else (1 if i == 9 else (1 - f(10.2, 10.9) if i == 10 else 0)), f(8.3, 8.9) if i == 8 else (1 if i == 9 else 0), t)
    burst = f(7.3, 7.8) if i == 7 else (1 if i in (8, 9) else 0)
    for c in CELLS: mast(*c, burst, t)
    if i == 4: tag(*CELLS[1], TX['mast'], '#d8a6ff', dy=-70)
    if i == 5: ring(*CELLS[1], 46, t); tag(*CELLS[1], TX['hist'], '#b37be8', dy=-70)
    if i == 6: tag(120, 250, TX['wound'], '#ff6b6b'); tag(380, 250, TX['allergy'], Y)
    if i == 7:
        for k in range(6):
            q = (60 + 80 * k, lerp(160, 330, (t * .6 + k / 6) % 1)); stxt(*screen(*q), '*', 40, '#9fd8ef', 2)
        tag(270, 220, TX['cold'], '#9fd8ef')
    if i == 8: tag(420, 700, TX['vessel'], '#ff8a7a', dy=80); tag(300, 560, TX['liquid'], '#9fd8ef', dx=-150, dy=-60)
    if i == 9:
        for k in range(3): line([(250 + 30 * k, 250 - 8 * sin(t * 12 + k)), (262 + 30 * k, 230), (274 + 30 * k, 250)], '#ff6b6b', 4)
        stxt(*screen(270, 200), TX['itch'], 40, '#ff6b6b', 3)
    if i == 10:
        dot(440, 220, 40 + 3 * sin(t * 3), Y, 3); tag(440, 220, TX['hour'], Y, dy=70)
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
    note(0, 1.5, .006, 0, decay=.6, noise=30)
    note(at(2, .3), .3, .02, 700, 500)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(3): note(at(7, .4 + .1 * k), .08, .03, 1400 - 200 * k)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
