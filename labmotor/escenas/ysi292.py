# Escena: "¿Y si te mordieras la lengua dormido todas las noches?" (14 frases)
# 0-2 dormitorio (a dormir, despierta con la lengua mordida) · 3-10 la boca de perfil: lengua que se adelanta, mandíbula que aprieta
# 11-13 vuelta al dormitorio: férula y a dormir tranquilo
from base import *

TX = {
 'es': dict(hook='¡Ay, mi lengua!', inside='Dentro de tu boca', titles={4: 'Todo se relaja', 5: 'La lengua se adelanta',
        6: 'La mandíbula aprieta', 7: 'Bruxismo', 8: 'Justo en el borde', 9: 'No te enteras', 10: 'Las marcas',
        11: 'Una férula', 12: 'Protector de plástico'},
        tongue='Lengua', jaw='Mandíbula', teeth='Dientes', stress='Estrés', pain='Dolor', brain='Cerebro dormido', ouch='¡Ay!',
        splint='Férula', card1='Y tu lengua', card2='por fin descansa'),
}[LANG]

ROOM = fondo('03-dormitorio-noche')
INT = fondo('255-sinapsis', .45)

ROOMCAM = (270, 480, 1.)

def rotated(fn, pivot, deg, im):
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); canvas(layer); fn()
    px, py = screen(*pivot)
    layer = layer.rotate(deg, Image.Resampling.BICUBIC, center=(px * S, py * S))
    im.paste(layer, (0, 0), layer); canvas(im)

def blanket():
    body([(90, 640), (250, 615), (420, 630), (520, 670), (540, 980), (70, 980)], '#4f9a86', '#7cc4ad', 4)

def room_frame(t, i, u):
    camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    if i in (1, 13):          # dormido, tumbado
        hx, hy = 250, 520
        rotated(lambda: person(hx, hy, .7, t, eyes=0, smile=i == 13), (hx, hy), 90, im)
        body([(330, 470), (450, 450), (540, 470), (540, 640), (330, 640)], '#4f9a86', '#7cc4ad', 4); zzz(200, 400, t)
        if i == 13 and u > .3: card(TX['card1'], TX['card2'])
    else:
        sore = i in (0, 2)
        person(300, 470 + 2 * sin(t * 2), .8, t, eyes=eyes, sit=1, grimace=.6 * sore, scare=.2 * sore,
               reachL=(300 - 20, 470 + 46), reach=.9 if sore else 0, smile=i == 12)
        blanket()
        if sore:
            stag(*screen(420, 380), TX['ouch'], '#ff6b6b', 26)
            oval(300, 512, 14, 5, '#e05d6f', 2)
        if i in (11, 12):
            rect(380, 560, 110, 50, col('#d8f1ff', .8), 20, 3, A); tag(435, 585, TX['splint'], A, dy=-50)
    if i == 0: hook(TX['hook'])
    if i in (11, 12): stxt(270, 95, TX['titles'][i], 42 if i == 11 else 36, Y if i == 11 else W_, 3)
    return im

# ---------- por dentro: la boca de perfil (mira a la derecha) ----------
def mouth(t, fwd, close, marks=0):
    body([(90, 300), (380, 280), (450, 360), (470, 470), (440, 600), (330, 680), (120, 680)], '#ffa772', K, 4)  # cara de perfil
    rect(130, 360, 300, 260, '#5b1f33', 60, 3)                       # boca abierta por dentro
    for k in range(7): rect(150 + 38 * k, 370, 30, 40, W_, 6, 2)      # dientes de arriba
    ly = lerp(560, 470, close)
    for k in range(7): rect(150 + 38 * k, ly, 30, 40, W_, 6, 2)       # dientes de abajo
    tx = lerp(250, 300, fwd)
    oval(tx, lerp(520, 470, close * .5) + 20, 130, 34, '#e76f8a', 3)   # lengua
    for k in range(int(marks * 5)): dot(tx + 70 + 10 * k, 470 + 20, 5, '#8c2335')

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((300, 480, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    fwd = f(5.0, 5.7) if i <= 5 else 1
    bite = max(0, sin(t * 3)) ** 3 if i >= 6 else 0
    mouth(t, fwd, bite, marks=1 if i >= 10 else 0)
    if i == 4:
        for k in range(3): stxt(*screen(150 + 140 * k, 720), 'z', 30 + 6 * k, col(W_, .6), 2)
        tag(250, 540, TX['tongue'], '#e76f8a', dy=120)
    if i == 5: arrow((220, 650), (380, 650), Y, 6); tag(300, 500, TX['tongue'], '#e76f8a', dy=-180)
    if i >= 6 and i <= 9: arrow((280, 760), (280, 680 - 40 * bite), col(Y, .4 + .6 * bite), 6)
    if i == 6: tag(280, 600, TX['jaw'], Y, dy=180)
    if i == 7:
        dot(420, 250, 34, '#ff6b6b', 3); tag(420, 250, TX['stress'], '#ff6b6b', dy=-60)
        for j in range(2): bolt((420, 280), (330, 420), t, Y, 3, j)
    if i == 8 and bite > .5: ring(380, 490, 40, t, '#ff6b6b')
    if i == 9:
        dot(120, 230, 50, '#e48aa9', 3); tag(120, 230, TX['brain'], '#f4a6c4', dx=60, dy=-80)
        for k in range(3): stxt(*screen(60 + 18 * k, 300 - 14 * k), 'z', 22, W_, 2)
        q = lerp(380, 160, (t * .6) % 1)
        dot(q, lerp(490, 260, (t * .6) % 1), 9, col('#ff6b6b', 1 - (t * .6) % 1))
        tag(380, 490, TX['pain'], '#ff6b6b', dx=50, dy=60)
    if i == 10: ring(380, 490, 50, t)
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
    note(at(2, .2), .2, .03, 500, 300)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(3): note(at(8, .1 + .3 * k), .08, .04, 0, decay=6, noise=4)
    note(at(11, .2), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
