# Escena: "¿Y si te desmayaras al levantarte por la noche a hacer pis?" (14 frases)
# 0-2 dormitorio de madrugada (te levantas, vas al baño, todo negro) · 3-10 el cuerpo por dentro: sangre, tensión, nervio vago, cerebro
# 11 nombre · 12 de madrugada y vejiga llena · 13 truco
from base import *

TX = {
 'es': dict(hook='¿Desmayo en el baño?', inside='Dentro de tu cuerpo', titles={4: 'Tumbado', 5: 'De pie de golpe', 6: 'Tensión baja',
        7: 'El nervio vago', 8: 'Late más lento', 9: 'El cerebro se apaga', 10: 'Al caer, despiertas', 11: 'Síncope miccional',
        12: 'De madrugada'},
        clock='3:00', wc='WC', blood='Sangre', legs='Piernas', pressure='Tensión', night='Noche', vagus='Nervio vago', bladder='Vejiga',
        heart='Corazón', brain='Cerebro', full='Llena', card1='Truco: levántate despacio', card2='Y de noche, siéntate'),
}[LANG]

ROOM = fondo('65-dormitorio-madrugada')
HALL = fondo('75-pasillo-noche')               # pasillo con la puerta del baño
INT = fondo('46-interior-sangre', .45)

PASOS = [(5, 'Piernas'), (6, 'Tensión'), (7, 'Vago'), (8, 'Corazón'), (9, 'Cerebro')]   # prueba "lista"
NAME_T = wt(11, -1) - .05
BLACK_T = wt(2, -3)               # "todo se vuelve negro"
ROOMCAM = (300, 560, 1.15)

def blanket():
    body([(110, 650), (250, 625), (420, 640), (520, 680), (540, 980), (90, 980)], '#4f9a86', '#7cc4ad', 4)
def wc_door():
    rect(235, 330, 70, 40, W_, 6, 3); stxt(*screen(270, 350), TX['wc'], 22, K, 0)

ARRANQUE = BLACK_T + .28   # fotograma 0: el problema ya pasando
def room_frame(t, i, u):
    camset(*ROOMCAM)
    im = background(HALL if i in (0, 2, 11) else ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105) * .55            # medio dormido
    if i == 2 or i == 0:
        walk = e((u - .05) / .7) if i == 2 else .3 + .1 * sin(t)
        x = lerp(470, 330, walk)
        dark_ = e((t - BLACK_T) / .4) if i == 2 else 0
        wc_door()
        person(x, 470 + 110 * dark_, .9, t, eyes=eyes * (1 - dark_), step=1 - dark_, sit=dark_, tilt=.25 * dark_, scare=.2 * dark_, lap=.6 * dark_)
        if dark_ > 0:
            im2 = Image.new('RGB', im.size, (0, 0, 0)); im = Image.blend(im, im2, .85 * dark_); canvas(im)
            if dark_ > .5: ring(x, 620, 60, t)
    elif i == 1:
        rise = e((u - .45) / .4)
        person(300, 520 + 3 * sin(t * 1.6), .9, t, eyes=0 if u < .3 else eyes, sit=1, tilt=.18 * (1 - rise), lap=.6, down=.5 * rise)
        blanket()
        if u > .3: tag(300, 360, '!', Y, 30)
    else:   # 11-13: despierto en el suelo, luego sentado bien
        if i == 11:
            wc_door(); person(330, 540, .9, t, eyes=e(u / .5), sit=1, tilt=.1, lap=.6, grimace=.4)
        else:
            person(300, 520 + 3 * sin(t * 1.6), .9, t, eyes=eyes if i == 12 else 1, sit=1, lap=.6, smile=i == 13); blanket()
    if i in (1, 12, 13):   # reloj de la mesilla
        rect(70, 440, 90, 44, K, 8, 3, '#6d8fa6'); stxt(*screen(115, 462), TX['clock'], 22, '#ff6d6d', 0)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 48, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3); ring(115, 462, 50, t)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- cuerpo por dentro (de frente; gira para tumbarse) ----------
SIL = [(0, -330), (55, -310), (62, -250), (30, -215), (110, -190), (130, -60), (115, 60), (80, 90), (70, 380), (20, 385), (8, 110),
       (-8, 110), (-20, 385), (-70, 380), (-80, 90), (-115, 60), (-130, -60), (-110, -190), (-30, -215), (-62, -250), (-55, -310)]
BRAIN = (0, -280); HEART = (-22, -120); BLAD = (0, 70)
LEGS = [(-45, 200), (45, 200), (-45, 300), (45, 300), (-40, 140), (40, 140), (-45, 250), (45, 250), (-42, 350), (42, 350)]
UPPER = [(0, -270), (-25, -290), (25, -285), (-60, -150), (60, -150), (-30, -60), (40, -30), (-80, -100), (80, -90), (0, 0), (-50, 30), (50, 20)]
def rotp(q, ang, cx=270, cy=480, s=1.):
    x, y = q; return (cx + s * (x * cos(ang) - y * sin(ang)), cy + s * (x * sin(ang) + y * cos(ang)))
def gauge(x, y, v, t, label):
    dot(x, y, 58, K, 4, '#6d8fa6'); dot(x, y, 50, '#1d2a4a')
    for k in range(7):
        a = pi + k * pi / 6; line([(x + 40 * cos(a), y + 40 * sin(a)), (x + 48 * cos(a), y + 48 * sin(a))], W_, 3)
    a = pi + v * pi + .03 * sin(t * 8); line([(x, y), (x + 40 * cos(a), y + 40 * sin(a))], '#ff7a6b' if v < .4 else '#7cd992', 5); dot(x, y, 7, W_)
    stag(*screen(x, y + 80), label, A, 20)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    camset(270, 480, 1.) if i != 3 else camset(*mix((270, 200, 2.0), (270, 480, 1.0), e(u / .8)))
    im = background(INT); canvas(im)
    stand = f(4.95, 5.25) * (1 - f(10.05, 10.4))
    ang = (1 - stand) * pi / 2                                # 90°: tumbado (cabeza a la izquierda)
    s = lerp(.62, .95, stand)
    def R(q): return rotp(q, ang, s=s)
    poly([R(q) for q in smooth(SIL)], '#d98a72'); line([R(q) for q in smooth(SIL)] + [R(smooth(SIL)[0])], '#ffc49a', 4)
    # cerebro (se apaga en 9)
    off = f(9.1, 9.5) * (1 - f(10.2, 10.5))
    dot(*R(BRAIN), 34 * s, tuple(round(v) for v in mix((228, 138, 169), (90, 96, 120), off)), 3)
    # corazón (late más lento con el vago)
    slow = f(7.4, 7.8) * (1 - f(10.2, 10.5))
    rate = lerp(7.5, 3.2, slow); beat = .5 + .5 * sin(t * rate) ** 8
    hx, hy = R(HEART); dot(hx, hy, (24 + 6 * beat) * s, '#d12f45', 3)
    # vejiga
    full = 1 - f(7.05, 7.4) if p < 10.5 else 0
    bx, by = R(BLAD); oval(bx, by, 30 * s, (18 + 14 * full) * s, '#f2d35a' if full > .5 else '#e8d9a0', 3)
    # sangre: puntos rojos, arriba o en las piernas
    down = f(5.2, 5.6) * (1 - f(10.1, 10.5))
    for k, q in enumerate(UPPER):
        if k / len(UPPER) < .55 * down: q = LEGS[k % len(LEGS)]
        if off > .5 and k < 3: continue
        x, y = R((q[0] + 6 * sin(t * 2 + k), q[1] + 6 * cos(t * 2.3 + k)))
        dot(x, y, 7, '#ff5c6c', 1.5)
    for q in LEGS[:6]:
        x, y = R((q[0] + 5 * sin(t + q[1]), q[1])); dot(x, y, 7, '#ff5c6c', 1.5)
    # nervio vago
    if 7 <= i <= 8:
        path = [R(BLAD), R((10, -20)), R(HEART), R((12, -200)), R(BRAIN)]
        line(path, col(Y, .8), 5)
        for j in range(4):
            k = (t * .6 + j / 4) % 1; a, b = (path[0], path[2]) if k < .7 else (path[2], path[2])
            dot(*mix(path[0], path[2], min(1, k / .7)), 8, Y, 1.5)
        tag(*R((12, -40)), TX['vagus'], Y, dx=150)
    # rótulos
    if i == 4: tag(*R(HEART), TX['blood'], '#ff8c95', dy=-90)
    if i == 5: tag(*R((0, 280)), TX['legs'], '#ff8c95', dx=140); arrow(R((90, -60)), R((90, 200)), '#ff8c95', 5)
    if i == 6: gauge(450, 310, .28, t, TX['pressure']); tag(450, 310, TX['night'], '#9db0ea', dy=-90)
    if i == 7: tag(*R(BLAD), TX['bladder'], '#f2d35a', dx=-150)
    if i == 8:
        tag(*R(HEART), TX['heart'], '#ff8c95', dx=-150)
        for j in range(2): arrow(R((-70 + 140 * j, -150)), R((-70 + 140 * j, -230 + 10 * sin(t * 3))), col('#ff8c95', .5), 3)
    if i == 9:
        tag(*R(BRAIN), TX['brain'], '#9aa7b8', dx=140)
        im2 = Image.new('RGB', im.size, (0, 0, 0)); im = Image.blend(im, im2, .5 * clamp((u - .4) / .4)); canvas(im)
    if i == 10 and u > .4:
        for j in range(3): arrow(R((0, 100 - j * 80)), R((0, 40 - j * 80 - 60)), '#ff8c95', 4)   # la sangre vuelve a la cabeza
    tt = TX['inside'] if i == 3 else TX['titles'].get(i, '')
    if tt: stxt(270, 89, tt, 39, W_, 3)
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
    for k in range(int((marks[2] - marks[1]) / .5)): note(marks[1] + .3 + .5 * k, .15, .008, 0, decay=4, noise=30)   # pasos
    note(BLACK_T, 1.2, .02, 300, 80, decay=2)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(5, .3), .6, .014, 500, 200)
    for k in range(4): note(at(7, .5) + .9 * k, .12, .03, 70, 50)                       # latido lento
    note(at(10, .3), .3, .05, 120, 50)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
