# Escena: el anillo de la abuela. Dormitorio con la escalera al fondo (0-2, 14, 20-22) · primer plano del dedo (3-6, 12, 16-19) · sangre (8-11)
from base import *
from piezas import *
TX = {'es': dict(hook='¡SAL, SAL, SAL!', entra='Entra', sale='No sale', jabon='Jabón', fria='Agua fría', azul='Yo usé el azul')}[LANG]
HILO = '#f4f4f8'

def dg(t, gordo=0., c=None, y=230, anillo_y=600, w=130, tir=0):
    """el dedo en primer plano: gordo 0..1 hincha por encima del anillo"""
    c = c or tuple(round(v) for v in mix((255, 167, 114), (150, 84, 170), gordo)); W2 = w * (1 + .45 * gordo)
    tube([(270, anillo_y), (270, 1000)], SKIN, w, 5)
    pts = [(270 - W2 * .46, y + 70), (270 - W2 * .3, y), (270, y - 22), (270 + W2 * .3, y), (270 + W2 * .46, y + 70), (270 + W2 * .5, y + 170), (270 + W2 * .58, y + 230), (270 + W2 * .46, y + 300), (270 + w * .42, anillo_y), (270 - w * .42, anillo_y), (270 - W2 * .46, y + 300), (270 - W2 * .58, y + 230), (270 - W2 * .5, y + 170)]
    body(pts, c, K, 6); oval(270, y + 48, W2 * .27, 46, '#ffd9c4', 4)
    for q in (212, 230, 248): curve((270 - W2 * .4, y + q), (270, y + q + 12), (270 + W2 * .4, y + q), '#a35a3a' if gordo < .5 else '#5e2f78', 4)
    anillo(270, anillo_y + tir, w)
def escalera(t, paso):
    for k in range(6): rect(330 + 36 * k, 640 - 52 * k + 0, 260, 60, '#a86b3c', 2, 4)
    gente(520 - 22 * paso, 360 + 0 * paso - 10 * abs(sin(t * 4)), .62, t, step=.6, **ABUELA)
def f0(t, u):
    m = 1.35; gente(170, 540, m, t, scare=.7, grimace=.5); dx = 6 * sin(t * 26)
    tube([(395, 760), (395, 470)], SKIN, 86, 6); body([(346, 470), (340, 330), (395, 270), (450, 330), (444, 470)], '#9654aa', K, 6); oval(395, 326, 26, 36, '#ffd9c4', 4); anillo(395, 500 + dx, 92)
    tube([(250, 650), (330, 540 + dx)], '#259b9e', 40, 4); dot(340, 520 + dx, 28, SKIN, 5); golpe(480, 440, 24, t)
def f1(t, u):
    gente(150, 580, 1.05, t, scare=1, look=1); 
    for k in range(7): rect(240 + 50 * k, 760 - 62 * k, 400, 64, '#a86b3c', 2, 5)
    q = u * 3; gente(470 - 40 * u, 330 - 0 + 40 * u - 10 * abs(sin(t * 5)), .8, t, step=.7, **ABUELA)
def cajon(t):
    rect(60, 470, 420, 260, '#8a5a34', 8, 6); rect(80, 490, 380, 200, '#3a2430', 4, 4)
    for k, c in enumerate(['#d7553f', '#4f7fd8', '#f4f4f8', '#7cd992']):
        x = 130 + 92 * k; rect(x - 30, 520, 60, 96, c, 6, 4); rect(x - 38, 508, 76, 16, '#d9b27c', 5, 4); rect(x - 38, 612, 76, 16, '#d9b27c', 5, 4)
        for j in range(4): line([(x - 28, 540 + 18 * j), (x + 28, 546 + 18 * j)], col(K, .3), 3)
    for k in range(3): line([(130 + 120 * k, 660), (200 + 120 * k, 646)], '#c7ccd6', 6)
def f2(t, u): gente(270, 340, 1.15, t, down=1, scare=.4); cajon(t)
def f3(t, u):
    dg(t, .15, tir=-10 * abs(sin(t * 7))); 
    for k in (-1, 1): arrow((270 + 150 * k, 620), (270 + 150 * k, 470 - 20 * abs(sin(t * 7))), Y, 11)
def f4(t, u):
    dg(t, .2, tir=-14); 
    for j in range(4): h = 16 + 8 * e(u); oval(270, 566 - 24 * j, 62 + 12 * e(u) - 3 * j, h, '#f39a6c', 4)
    arrow((440, 520), (356, 545), ROJO, 9)
def f5(t, u): dg(t, .2 + .3 * u); golpe(410, 460, 30 * (1 + .3 * sin(t * 12)), t, ROJO); golpe(130, 460, 30 * (1 + .3 * cos(t * 12)), t, ROJO)
def f6(t, u):
    camset(270, 480, 1); dg(t, .55 * e(u), w=110); reloj(440, 250, 58, u / 60 * 12)
def f7(t, u): gente(270, 470, 2.0, t, scare=.4 + .6 * e(u), down=.6)
def corte(t, sale=0.):
    rect(110, 60, 320, 460, '#f0a07c', 130, 7); rect(130, 520, 280, 500, '#ffb48c', 20, 7)
    rect(245, 160, 50, 800, HUESO, 24, 4)
    for k in (-1, 1): tube([(270 + k * 52, 960), (270 + k * 52, 140)], '#d8434f', 26, 4)
    for k in (-1, 1): tube([(270 + k * 112, 960), (270 + k * 112, 590)], '#4d6fd0', 28, 4); tube([(270 + k * 112, 590), (270 + k * 112, 490)], '#4d6fd0', lerp(7, 28, sale), 4); tube([(270 + k * 112, 490), (270 + k * 118, 220)], '#4d6fd0', lerp(46, 28, sale), 4)
def aro(): 
    for k in (-1, 1): rect(270 + k * 172 - 34, 500, 68, 80, '#ffd75a', 14, 6)
    line([(110, 520), (430, 520)], col('#ffd75a', .55), 8); line([(110, 562), (430, 562)], col('#ffd75a', .55), 8)
def pulso(t, x, y0, y1, c, n=5):
    for k in range(n): ph = (t * .7 + k / n) % 1; dot(x, lerp(y0, y1, ph), 10, c, 2)
def f8(t, u): corte(t); aro(); [pulso(t, 270 + k * 52, 900, 160, '#ffc2c2') for k in (-1, 1)]; tag(270, 760, TX['entra'], ROJO, 28)
def f9(t, u):
    corte(t); aro(); [pulso(t, 270 + k * 114, 240, 480, '#c2d2ff', 4) for k in (-1, 1)]
    for k in (-1, 1): golpe(270 + k * 112, 490, 30 + 6 * sin(t * 10), t, ROJO)
    tag(270, 300, TX['sale'], '#9db0ea', 28)
def f10(t, u):
    r = 100 + 90 * e(u); c = tuple(round(v) for v in mix((235, 110, 110), (150, 84, 170), u)); oval(270, 400, r, r * 1.2, c, 7); oval(270 - r * .35, 400 - r * .5, r * .16, r * .24, col(W_, .6)); tube([(270, 400 + r * 1.2), (270, 860)], SKIN, 60, 5); anillo(270, 400 + r * 1.2 + 14, 62)
    dot(270 - r * .3, 400, 12, K); dot(270 + r * .3, 400, 12, K); oval(270, 440, 12, 18, K)
def f11(t, u): dg(t, .5 + .5 * e(u), c=tuple(round(v) for v in mix((232, 84, 72), (120, 62, 160), e((u - .3) / .4))))
def f12(t, u):
    y = lerp(600, 500, e(u / .5)); dg(t, .8); rect(150, y - 16, 240, 60, col('#dff3ff', 0), 0)
    for k in range(16): dot(270 + 90 * cos(k * 2.1 + t), 480 + 130 * sin(k * 1.3), 14 + 9 * (k % 3), col('#e8f7ff', .8), 2, '#8fc6e8')
    if u > .55: golpe(400, 470, 38, t, ROJO)
def f13(t, u):
    rect(-20, 520, 600, 460, col('#5aaee8', .9), 0, 6); 
    for k in range(5): x = 60 + 105 * k; rect(x, 540 + 12 * sin(t * 2 + k), 54, 46, '#dff3ff', 8, 4)
    tube([(270, 1000), (270, 420)], '#259b9e', 90, 6); mano(270, 400, 1.15, ab=1); tube([(286, 372), (290, 262)], '#a066b8', 44, 5); anillo(286, 366, 40); arrow((450, 480), (450, 270), W_, 10)
def f14(t, u):
    for k in range(5): rect(-20 + 60 * k, 700 - 80 * k, 700, 84, '#a86b3c', 2, 6)
    x = 370; y = 440 - 10 * e(u); 
    for k, dy in ((-1, 0), (1, -30 * max(0, sin(u * 6)))): oval(x + 50 * k, 356 + dy, 54, 26, '#8a62a8', 6); tube([(x + 50 * k + 14, 330 + dy), (x + 50 * k + 14, 100)], '#e9c9a8', 40, 5)
    golpe(320, 400, 30 * (sin(u * 6) < 0), t)
def f15(t, u): gente(270, 340, 1.15, t, down=1, smile=u > .4); cajon(t); ring(314, 566, 70, t)
def vueltas(n, y0=560, dy=-19, w=62, c=HILO):
    for k in range(int(n)): curve((270 - w, y0 + dy * k), (270, y0 + dy * k + 12), (270 + w, y0 + dy * k), K, 15); curve((270 - w, y0 + dy * k), (270, y0 + dy * k + 12), (270 + w, y0 + dy * k), c, 10)
def f16(t, u):
    dg(t, .8 * (1 - u)); vueltas(12 * e(u / .85), w=66); curve((330, 620), (400, 700), (380, 800), HILO, 9)
    n = 12 * e(u / .85); y = 560 - 19 * n; curve((336, y), (450, y - 20), (520, y + 120), HILO, 9)
def f17(t, u):
    dg(t, 0); vueltas(12, w=60)
    for k in (-1, 1): arrow((270 + k * 190, 440), (270 + k * 96, 440), VERDE, 11)
def f18(t, u):
    dg(t, 0, anillo_y=600, w=120); vueltas(12 * (1 - .4 * u), y0=560 - 90 * u, w=58); x = 270 + 130 * cos(t * 7); curve((290, 590), (x, 560), (440, 500 + 30 * sin(t * 7)), HILO, 9); arrow((450, 760), (450, 600), Y, 9)
def f19(t, u):
    y = lerp(520, 120, e(u)); dg(t, 0, anillo_y=640, w=116, tir=2000); vueltas(10 * (1 - e(u / .9)), y0=y - 34 if y > 260 else 220, w=56); anillo(270, y, 118)
    if u > .8: golpe(270, 150, 70, t); anillo(270, y, 118)
def f20(t, u):
    puerta(300, 240, 190, 470, e(u / .5)); gente(150, 540, 1.1, t, smile=1, look=.6, lap=1)
    if u > .3: gente(400, 420, .85, t, **ABUELA)
    rect(40, 700, 120, 60, '#7a2f4a', 8, 5); anillo(100, 700, 44)
def f21(t, u):
    gente(390, 330, 1.35, t, look=-.6, down=.8, grimace=.2, **ABUELA)
    tube([(150, 960), (150, 480)], SKIN, 110, 6); oval(150, 480, 34, 42, '#ffd9c4', 4)
    for k in range(9): curve((98, 560 + 24 * k), (150, 576 + 24 * k), (202, 560 + 24 * k), '#d06a4a', 6)
    ring(150, 660, 130, t)
def f22(t, u):
    gente(180, 440, 1.45, t, smile=1, look=.5, **ABUELA); gente(420, 640, .8, t, scare=.9, look=-.5)
    x, y = 330, 520; rect(x - 30, y - 48, 60, 96, '#4f7fd8', 6, 5); rect(x - 40, y - 60, 80, 16, '#d9b27c', 5, 4); rect(x - 40, y + 44, 80, 16, '#d9b27c', 5, 4)
    if u > .3: bocadillo(330, 190, TX['azul'], 32, (-1, 1))

H = '03-dormitorio-noche'; D = '04-dormitorio-manana'; V = '256-capilares'
PLANOS = [plano(f0, D, .1, (300, 480, 1.0), (330, 460, 1.18)), plano(f1, '76-escalera-casa', .3), plano(f2, D, .2), plano(f3, D, .4), plano(f4, D, .4, (270, 500, 1.2), (270, 520, 1.4)), plano(f5, D, .4), plano(f6, D, .4),
          plano(f7, D, .1), plano(f8, V, .1), plano(f9, V, .1, (270, 480, 1.1), (270, 480, 1.3)), plano(f10, V, .1), plano(f11, D, .4), plano(f12, '07-bano', .2), plano(f13, '07-bano', .2), plano(f14, '76-escalera-casa', .4),
          plano(f15, D, .2, (270, 480, 1.05), (300, 540, 1.4)), plano(f16, D, .4), plano(f17, D, .4), plano(f18, D, .4), plano(f19, D, .4), plano(f20, D, .1), plano(f21, D, .1), plano(f22, D, .1)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    for i in (1, 14):
        for k in range(3): note(at(i, .1 + .3 * k), .14, .05, 110, 70, 8)
    note(at(3, .2), .4, .02, 300, 500); note(at(5, .1), .6, .016, 200, 420)
    for k in range(5): note(at(8, .1 + .17 * k), .12, .04, 85, 60, 7)
    note(at(9, .3), .2, .03, 300, 120); note(at(16, .1), 1.2, .01, 700, 1100, 2); note(at(18, .1), 1.0, .01, 1100, 700, 2)
    for a, h in ((.8, 1047), (.87, 1568)): note(at(19, a), .4, .025, h)
