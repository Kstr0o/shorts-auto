# Escena: "¿Por qué bostezas cuando ves bostezar a alguien en clase?" (14 frases)
# 0-2 aula (el compañero bosteza y tú también) · 3-8 corte de la cabeza: ojo, espejo, centro del bostezo, boca
# 9-10 amigo contra desconocido · 11-13 vuelta al aula, la palabra escrita y cierre
from base import *

TX = {
 'es': dict(hook='¿Bostezo contagioso?', inside='Dentro de tu cabeza', titles={4: 'Ojos al cerebro', 5: 'Neuronas espejo', 6: 'Copian lo que ven',
        7: 'Centro del bostezo', 8: 'Tu boca se abre', 9: 'Cercanía', 10: 'Amigo o desconocido', 11: 'Bostezo contagioso'},
        eye='Ojo', image='Imagen', mirror='Espejo', yawn='Bostezo', jaw='Mandíbula', see='Ver', do='Hacer',
        friend='Amigo', stranger='Desconocido', contagion='Contagio', word='BOSTEZO', nosleep='Sin sueño',
        card1='¿Has bostezado viendo esto?', card2='Tu espejo funciona de maravilla'),
}[LANG]

ROOM = fondo('22-aula')                                          # aula con pupitres y reloj
INT = fondo('45-interior-neuronas', .3)                          # neuronas

NAME_T = wt(11, -1) - .05
ROOMCAM = (270, 600, 1.25)

def desk(x, y, w=170):
    rect(x - w / 2, y, w, 26, '#c98f4f', 6, 3); rect(x - w / 2 + 8, y + 26, w - 16, 70, '#9a6534', 4, 3)

def yawn_amount(t0, t1, t):
    """0 -> 1 -> 0 entre t0 y t1"""
    if t1 <= t0: return 0
    u = clamp((t - t0) / (t1 - t0)); return e(u / .35) * (1 - e((u - .7) / .3))

ARRANQUE = at(2, .75)   # fotograma 0: el problema ya pasando
def room_frame(t, i, u):
    if i == 2: camset(*mix(ROOMCAM, (330, 560, 1.5), e((u - .55) / .3)))
    elif i == 11: camset(330, 560, 1.5)
    else: camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    # compañero (izquierda) y tú (derecha)
    mate = you = 0
    if i == 0: mate = yawn_amount(marks[0], marks[1], t)
    if i == 2: mate = yawn_amount(at(2, 0), at(2, .55), t); you = yawn_amount(at(2, .5), at(2, 1.), t)
    if i == 11: you = yawn_amount(at(11, 0), at(11, .9), t)
    if i == 12: you = yawn_amount(at(12, .45), at(12, 1.), t)
    look_y = -.2
    if i == 0 or (i == 2 and u < .5): look_y = -.9          # mira al compañero
    person(165, 520 + 2 * sin(t * 2.1), .8, t, eyes=min(eyes, 1 - mate), look=.4, scare=.75 * mate, sit=1, tilt=-.12 * mate, coat='#c0563d')
    tips = person(375, 520 + 2 * sin(t * 2.4), .8, t, eyes=min(eyes, 1 - you) if i != 12 else 1 - you, look=look_y, down=.6 if i == 12 else 0,
                  scare=.75 * you, sit=1, tilt=.1 * you, smile=i == 13)
    desk(165, 668); desk(375, 668)
    if i == 12:   # libro con la palabra
        rect(295, 616, 160, 60, W_, 6, 3); line([(375, 618), (375, 674)], '#c9bfae', 3)
        stxt(*screen(375, 646), TX['word'], 24, K, 0)
    if mate > .3 and i in (0, 2): ring(165, 560, 40, t)
    if you > .3: ring(375, 560, 40, t)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 46, Y, 4)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- corte de la cabeza (de perfil, mirando a la izquierda) ----------
HEAD = [(160, 250), (300, 200), (420, 260), (460, 380), (450, 520), (400, 620), (360, 700), (300, 760), (230, 770), (170, 740), (130, 690),
        (120, 640), (90, 610), (110, 580), (100, 545), (80, 500), (110, 470), (115, 400), (130, 320)]
EYE = (150, 430); VIS = (400, 430); MIR = (290, 330); YC = (320, 590); JAW = (150, 640)
OPTIC = smooth([EYE, (220, 445), (300, 450), VIS], closed=False, n=12)
TOMIR = smooth([VIS, (380, 360), MIR], closed=False, n=12)
TOYC = smooth([MIR, (260, 420), (300, 520), YC], closed=False, n=12)
TOJAW = smooth([YC, (250, 640), JAW], closed=False, n=12)
def cumlen(p):
    c = [0.]
    for a, b in zip(p, p[1:]): c.append(c[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    return np.array(c)
def along(p, u):
    L = cumlen(p); s = clamp(u) * L[-1]; i = max(1, min(len(p) - 1, int(np.searchsorted(L, s))))
    f = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); return mix(p[i - 1], p[i], f)
def signal(path, t, on, speed=.6, n=5, c=A):
    if on <= 0: return
    line(path, col(c, .35 * on), 6)
    for j in range(n):
        x, y = along(path, (t * speed + j / n) % 1)
        dot(x, y, 10, col(c, .25 * on)); dot(x, y, 5.5, col(c, on), 1.5)
def mouth_face(x, y, r, open_, c='#ffa772'):
    dot(x, y, r, c, 3)
    for s in (-1, 1): fc = (x + s * r * .38, y - r * .2); dot(*fc, r * .1, K)
    oval(x, y + r * .4, r * .25, r * (.06 + .3 * open_), '#592039', 2)
def head(t, yawn, light_eye, light_mir, light_yc, glow_mir):
    body(HEAD, '#d98a72', '#ffc49a', 4)
    body([(150, 250), (300, 195), (425, 255), (462, 370), (440, 300), (380, 240), (300, 230), (200, 260)], HAIR, K, 3)   # pelo
    poly([(108, 520), (78, 560), (108, 572)], '#d98a72'); line([(108, 520), (78, 560), (108, 572)], '#ffc49a', 4)          # nariz
    oval(300, 380, 140, 120, '#e48aa9', 3)                                  # cerebro
    for a, b, c in [((180, 360), (220, 300), (270, 340)), ((270, 300), (320, 270), (380, 320)), ((200, 420), (260, 380), (330, 430)),
                    ((340, 360), (390, 400), (420, 380)), ((240, 460), (300, 440), (380, 470))]:
        curve(a, b, c, '#b65a80', 4)
    tube([(300, 480), (310, 560), (320, 640)], '#d97a9b', 34, 3)               # tronco del encefalo
    oval(*EYE, 28, 24, W_, 3); dot(EYE[0] - 10, EYE[1], 11, K); dot(EYE[0] - 13, EYE[1] - 4, 3, 'white')
    # boca y mandíbula
    oy = 22 + 70 * yawn
    poly([(118, 620), (200, 640), (200, 640 + oy * .6), (130, 620 + oy)], '#592039', 3)
    line([(110, 620), (200, 640)], K, 4); line([(130, 620 + oy), (200, 640 + oy * .6)], K, 4)
    oval(150, 628 + oy * .55, 22, 5 + 6 * yawn, '#ff746d')
    if glow_mir: dot(*MIR, 70 + 6 * sin(5 * t), col(Y, .22 * glow_mir)); dot(*MIR, 44, col(Y, .3 * glow_mir))

def compare(t, p):
    """amigo y desconocido: el contagio llega antes y más fuerte desde el amigo"""
    for x, who, strength, delay, c in [(150, TX['friend'], 1., 0, '#c0563d'), (390, TX['stranger'], .45, .5, '#6b6f86')]:
        y0 = 300
        ya = yawn_amount(at(9, .1), at(9, .5), t) if p < 10.5 else yawn_amount(at(10, .05), at(10, .45), t)
        person(x, y0, .55, t, eyes=1 - ya, scare=.75 * ya, coat=c)
        stag(x, 240, who, W_ if x > 200 else Y)
        # barra de contagio
        rect(x - 80, 462, 160, 28, K, 12, 3, '#6d8fa6')
        k = e((p - 9.3 - delay) / .5) * strength
        if k > .02: rect(x - 75, 467, 150 * k, 18, Y if x < 200 else '#9db0ea', 8)
        stag(x, 512, TX['contagion'], A, 20)
        if k > .3: arrow((x, 540), mix((x, 540), (270, 600), .8), col(Y if x < 200 else '#9db0ea', k), 3 + 4 * k)
    you = yawn_amount(at(10, .3), at(10, .95), t)
    person(270, 640, .5, t, eyes=1 - you, scare=.75 * you, look=-.5 if p < 10.5 else .5)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if 9 <= i <= 10:
        camset(270, 480, 1.); im = background(INT); canvas(im); compare(t, p); return im
    if i == 3: camset(*mix((150, 600, 2.4), (280, 480, 1.0), e(u / .8)))
    elif i == 5 or i == 6: camset(*mix((280, 480, 1.0), (300, 400, 1.3), f(5, 5.4)))
    elif i == 7: camset(*mix((300, 400, 1.3), (280, 480, 1.0), f(7, 7.4)))
    else: camset(280, 480, 1.)
    im = background(INT); canvas(im)
    yawn = yawn_amount(at(8, .05), at(8, 1.0), t) if i == 8 else (yawn_amount(at(11, 0), at(11, .9), t) if i == 11 else 0)
    head(t, yawn, 0, 0, 0, f(5.2, 5.5))
    if i == 4:   # la boca abierta del compañero entra por el ojo
        mouth_face(55, 430, 34, .6 + .4 * sin(3 * t))
        arrow((92, 430), (118, 430), Y, 4)
        signal(OPTIC, t, f(4.2, 4.5))
        tag(*EYE, TX['eye'], W_, dx=-20, dy=-80)
        if u > .5: tag(*VIS, TX['image'], A, dx=-20, dy=-70)
    if i >= 5 and i <= 8: signal(OPTIC, t, 1, n=3)
    if 5 <= i <= 6:
        signal(TOMIR, t, f(5.0, 5.3), n=3)
        tag(*MIR, TX['mirror'], Y, dy=-120); ring(*MIR, 50, t)
        if i == 6:   # ver = hacer: dos bocas que se abren a la vez
            op = .5 + .5 * sin(4 * t)
            mouth_face(230, 330, 26, op); mouth_face(350, 330, 26, op)
            stag(*screen(230, 285), TX['see'], W_, 20); stag(*screen(350, 285), TX['do'], W_, 20)
    if i >= 7 and i <= 8:
        signal(TOYC, t, f(7.0, 7.3), c=Y)
        dot(*YC, 30 + 4 * sin(6 * t), col(Y, .35 * f(7.3, 7.6)))
        if i == 7: tag(*YC, TX['yawn'], Y, dx=120)
    if i == 8:
        signal(TOJAW, t, 1, c=Y); tag(*JAW, TX['jaw'], W_, dx=-10, dy=120)
        if u > .5: tag(400, 680, TX['nosleep'], '#9db0ea')
    tt = TX['inside'] if i == 3 else TX['titles'].get(i, '')
    if i == 11 and t < NAME_T: tt = ''
    if tt: stxt(270, 89, tt, 39 if i != 11 else 46, Y if i == 11 else W_, 3)
    return im

def frame(t):
    i, u, p = phase(t)
    if 3 <= i <= 10:
        im = inside_frame(t, i, u, p)
        if i == 3 and u < .14: im = Image.blend(room_frame(t, 2, 1.), im, e(u / .14))
        if i == 9 and u < .12: im = Image.blend(inside_frame(t, 8, 1., 8.999), im, e(u / .12))
        return im
    return room_frame(t, i, u)

def sonidos(note, zap, rng):
    note(at(0, .2), .9, .02, 220, 150, decay=2)                       # bostezo del compañero
    note(at(2, .1), .9, .02, 220, 150, decay=2); note(at(2, .6), .9, .02, 200, 140, decay=2)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(4): note(at(4, .3 + k * .12), .1, .012, 880 + 110 * k)
    note(at(5, .3), .5, .016, 660, 880); note(at(7, .3), .5, .016, 440, 660)
    note(at(8, .2), 1.0, .02, 200, 130, decay=2)
    for k in range(3): note(at(9, .4 + k * .15), .12, .012, 520 + 80 * k)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740), (.75, 880)]: note(at(13, a), .45, .016, h)
