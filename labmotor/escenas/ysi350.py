# Escena: un coche que se hunde en un minuto y tú llamando a tu madre. Reloj de segundos arriba en todos los planos; el teléfono sigue sonando abajo.
from base import *
from piezas import *
TX = {'en': dict(hook='', mom='MOM', call='Calling Mom...', ring='RING', eng='ENGINE', lb='1,000 lb', tap='CLICK', belt='BELT', win='WINDOW', out='OUT', fine='FINE', hello='Honey? Are you driving?')}[LANG]
AGUA, AGUA2, CIELO, ROJOC, OSC = '#2b8fc4', '#8fdcf5', '#aee6fb', '#e0473a', '#23253a'

def reloj_(n, q=1.): fijo(lambda: _reloj(n, q))
def _reloj(n, q):
    c = ROJO if n <= 20 else Y; base._D[0].rounded_rectangle([v * S for v in (178, 62, 362, 178)], 30 * S, K, c, 6 * S); stxt(270, 120, '0:%02d' % n if n < 60 else '1:00', 62 + 10 * (1 - q), c, 0)
def letrero(x, y, s, c, n=54): fijo(lambda: _letrero(x, y, s, c, n))
def _letrero(x, y, s, c, n): w = font(n * S).getlength(s) / S / 2 + 20; base._D[0].rounded_rectangle([v * S for v in (x - w, y - n * .72, x + w, y + n * .72)], 18 * S, K, c, 4 * S); stxt(x, y, s, n, c, 0)
def ola(y, t, c, o=1., hasta=1040): pts = [(-60 + 35 * k, y + 8 * sin(t * 3.4 + k * .8)) for k in range(21)]; poly(pts + [(700, hasta), (-60, hasta)], col(c, o)); line(pts, W_, 8)
def pez(x, y, s, t, c='#ff9d3c', d=1):
    poly([(x - d * 44 * s, y), (x - d * 88 * s, y - 34 * s + 8 * s * sin(t * 14)), (x - d * 88 * s, y + 34 * s + 8 * s * sin(t * 14))], c, 5 * s); oval(x, y, 58 * s, 38 * s, c, 5 * s); dot(x + d * 26 * s, y - 8 * s, 15 * s, W_, 4 * s); dot(x + d * 29 * s, y - 7 * s, 7 * s, K); oval(x + d * 46 * s, y + 14 * s, 6 * s, 8 * s, '#592039')
def burbujas(x, y, t, n=6, alto=260, w=60): [dot(x + w * sin(k * 2.3 + t), y - alto * ((t * .6 + k / n) % 1), 7 + 4 * (k % 3), None, 4, W_) for k in range(n)]
def fono(x, y, s, t, suena=1, coge=0):
    """móvil de frente llamando a mamá"""
    x += suena * 5 * s * sin(t * 47); rect(x - 92 * s, y - 170 * s, 184 * s, 340 * s, OSC, 30 * s, 8 * s); rect(x - 76 * s, y - 148 * s, 152 * s, 296 * s, '#4b7be0' if not coge else '#3fae72', 16 * s)
    gente(x, y - 48 * s, .42 * s, t, **MAMA, smile=1); rect(x - 76 * s, y + 22 * s, 152 * s, 126 * s, '#4b7be0' if not coge else '#3fae72', 16 * s); stxt(*screen(x, y + 48 * s), TX['mom'], 44 * s * base.CAM[2], W_, 3); [dot(x + k * 40 * s, y + 112 * s, 24 * s, ROJO if k < 0 else VERDE, 5 * s) for k in (-1, 1)]
    if suena: [curve((x + k * (112 + 24 * j) * s, y - 60 * s), (x + k * (136 + 30 * j) * s, y), (x + k * (112 + 24 * j) * s, y + 60 * s), Y, 9 * s) for k in (-1, 1) for j in range(2) if (t * 5) % 3 > j]
def delante(x, y, s, t, a=0., cara=None):
    """coche de frente: (x, y) = centro del parabrisas; cara(x, y) dibuja a quien va dentro"""
    P = lambda p, q: (x + s * (p * cos(a) - q * sin(a)), y + s * (p * sin(a) + q * cos(a)))
    body([P(-190, -150), P(0, -176), P(190, -150), P(232, 40), P(-232, 40)], ROJOC, K, 10 * s); poly([P(-168, -132), P(168, -132), P(206, 52), P(-206, 52)], '#4a5580', 8 * s)
    rect(*P(-104, -60), 208 * s, 130 * s, '#7c5a86', 26 * s, 7 * s)
    if cara: cara(*P(0, -6))
    oval(*P(0, 96), 84 * s, 62 * s, None, 20 * s, K); body([P(-246, 50), P(246, 50), P(268, 150), P(250, 262), P(-250, 262), P(-268, 150)], ROJOC, K, 10 * s); line([P(-150, 92), P(150, 92)], '#a92f27', 9 * s)
    for k in (-1, 1): dot(*P(k * 186, 158), 42 * s, '#fff6c2', 8 * s); oval(*P(k * 262, 20), 30 * s, 22 * s, ROJOC, 7 * s)
    rect(*P(-98, 138), 196 * s, 52 * s, OSC, 10 * s, 6 * s); [line([P(-80 + 32 * k, 144), P(-80 + 32 * k, 184)], '#7f8aa5', 6 * s) for k in range(6)]
def coche_(x, y, s, a, t, cara=None):
    """de lado, mirando a la derecha e inclinado a radianes; cara(x, y) dibuja a quien va en la ventana"""
    R = lambda p, q: (x + s * (p * cos(a) - q * sin(a)), y + s * (p * sin(a) + q * cos(a)))
    for k in (-128, 132): dot(*R(k, 30), 46 * s, '#2a2c3d', 8 * s); dot(*R(k, 30), 20 * s, '#c7ccd6', 5 * s)
    poly([R(-112, -60), R(-74, -150), R(64, -150), R(122, -60)], '#4a5580', 9 * s)
    if cara: cara(*R(0, -78))
    poly([R(-220, 20), R(-226, -44), R(-150, -62), R(140, -62), R(224, -34), R(230, 20)], ROJOC, 9 * s); poly([R(-84, -150), R(-64, -172), R(56, -172), R(74, -150)], ROJOC, 8 * s); line([R(-112, -62), R(-76, -150)], ROJOC, 16 * s); line([R(122, -62), R(66, -150)], ROJOC, 16 * s)
    line([R(-40, -56), R(-40, 14), R(70, 14), R(76, -56)], '#a92f27', 7 * s); line([R(36, -28), R(60, -28)], K, 9 * s); dot(*R(214, -14), 15 * s, '#fff6c2', 5 * s); oval(*R(-216, -18), 11 * s, 16 * s, '#ff3b2f', 5 * s); return R
def yo(x, y, m, t, **k): return gente(x, y, m, t, **k)

def f0(t, u):
    n = 60 - int(t * 1.0); b = 12 * sin(t * 5); ola(250, t, AGUA); [dot(40 + 92 * k, 262 - 46 * (1 - ((t * 2.2 + k * .3) % 1)), 11, W_) for k in range(6)]
    def cara(x, y): yo(x - 8, y - 16, .96, t, scare=.75, phone=1, eyes=1, look=.7 * sin(t * 4), tilt=.06 * sin(t * 9))
    delante(262, 430 + b, 1.14, t, .05 * sin(t * 4) + .05, cara=cara); y = lerp(590, 520, e(u)) + b * .4; ola(y, t + 1, AGUA, .62)
    pez(lerp(560, 474, e((t + .2) / .5)), 640 + 12 * sin(t * 5), .95, t, '#ffb02e', -1); pez(60 + 10 * sin(t * 3), 708, .7, t, '#ff7d9c', 1); burbujas(270, 800, t, 7, 240, 150)
    letrero(270, 216, TX['call'], W_, 36); reloj_(n, e(t / .15))
def f1(t, u): ola(600, t, AGUA); fono(270, 440, 1.25, t); [stxt(*screen(270 + k * 190, 300 - 26 * abs(sin(t * 9))), TX['ring'], 34, Y, 4) for k in (-1, 1)]; reloj_(55)
def f2(t, u):
    y = 520 + 9 * sin(t * 3); coche_(270, y, 1.02, .03 * sin(t * 2), t, lambda X, Y_: yo(X, Y_ - 14, .4, t, phone=1, smile=1, look=.3)); ola(548, t, AGUA, .78); pez(110, 690, .8, t, '#ffb02e'); pez(430, 740, .7, t, '#ff7d9c', -1); reloj_(53 - int(3 * u))
def f3(t, u):
    a = lerp(.04, .5, e(u / .7)); R = coche_(250, lerp(500, 540, u), 1.02, a, t, lambda X, Y_: yo(X, Y_ - 14, .4, t, phone=1, scare=.8, down=.8)); ola(560, t, AGUA, .72); q = R(160, 10); arrow((q[0], q[1] - 190), (q[0], q[1] - 40), ROJO, 20); letrero(400, 330, TX['eng'], ROJO, 36); burbujas(q[0], q[1] + 200, t, 6, 180, 40); reloj_(47 - int(3 * u))
def f4(t, u):
    w = 8 * sin(t * 15); rect(-60, -60, 700, 1100, '#5b6590', 0); ola(700, t, AGUA, .85); rect(300, 200, 120, 660, ROJOC, 20, 10); rect(322, 250, 76, 210, AGUA2, 10, 7); rect(306, 540, 44, 20, OSC, 6, 5); rect(420, -60, 300, 1100, AGUA, 0); line([(420, -60), (420, 1020)], K, 10); [arrow((530, 300 + 110 * k), (432 - 6 * abs(sin(t * 9)), 300 + 110 * k), W_, 18) for k in range(5)]
    yo(170 + w * .5, 470, 1.25, t, grimace=1, look=1, tilt=.14, step=.5); tube([(222 + w * .5, 600), (300, 480 + w)], '#259b9e', 44, 6); dot(300, 480 + w, 25, SKIN, 5); pez(490, 800, .6, t, '#ffb02e', -1); letrero(400, 232, TX['lb'], Y, 42); reloj_(40 - int(3 * u))
def f5(t, u): ola(470, t, AGUA); fono(270, 450, 1.25, t); ola(640, t, AGUA, .6); burbujas(270, 800, t, 6, 300, 170); [stxt(*screen(270 + k * 190, 300 - 26 * abs(sin(t * 9))), TX['ring'], 34, Y, 4) for k in (-1, 1)]; reloj_(35)
def f6(t, u):
    q = e((u - .3) / .5); rect(-60, -60, 700, 1100, ROJOC, 0); rect(70, 210, 400, 330, CIELO, 30, 11); rect(75, lerp(214, 520, q), 390, max(8, 322 - lerp(0, 306, q)), col('#dff6ff', .75), 20, 6); rect(-60, 540, 700, 600, '#c23b30', 0, 10); rect(70, 600, 400, 130, OSC, 26, 9)
    p = u > .25; rect(220, 634 + 8 * p, 110, 62, '#7f8aa5', 12, 6); arrow((275, 648 + 8 * p), (275, 690 + 8 * p), W_, 9); tube([(560, 900), (330, 700 + 6 * p)], SKIN, 70, 7); dot(322, 692 + 6 * p, 30, SKIN, 6); golpe(160, 640, 50, t) if .25 < u < .45 else None; letrero(150, 640, TX['tap'], Y, 34) if p else None; bolt((430, 560), (480, 640), t); reloj_(30 - int(5 * u))
def f7(t, u):
    y = lerp(640, 330, e(u)); rect(-60, -60, 700, 1100, '#5b6590', 0); yo(160, 470, 1.25, t, scare=1, look=1, phone=1, eyes=1); rect(330, 200, 260, 380, CIELO, 30, 0); poly([(330, y), (600, y - 6 * sin(t * 6)), (600, 580), (330, 580)], AGUA); line([(330, y), (600, y - 6 * sin(t * 6))], W_, 9); rect(330, 200, 260, 380, None, 30, 12); pez(470, y + 90, .7, t, '#ffb02e', -1) if y < 470 else None
    ola(lerp(800, 690, u), t, AGUA, .7); reloj_(22 - int(3 * u))
def f8(t, u):
    k = min(3, int(u * 4)); b = u * 4 - k; ola(330, t, AGUA, .9); y = 480
    if k == 0: yo(200, y, 1.2, t, look=.8, down=.7, eyes=1); fono(410, lerp(420, 860, e(b)), .7, t)
    elif k == 1: yo(270, y, 1.3, t, grimace=.8, down=.9); line([(196, 560), (360 + 120 * e(b), 700 - 80 * e(b))], K, 44); line([(196, 560), (360 + 120 * e(b), 700 - 80 * e(b))], '#c7ccd6', 30); letrero(270, 260, TX['belt'], Y, 60)
    elif k == 2: rect(90, 220, 360, 420, None, 40, 26, ROJOC); rect(80, 210, 380, 440, None, 46, 8); rect(104, lerp(250, 560, e(b)), 332, 60, col('#dff6ff', .8), 10, 6); yo(270, 520, 1.0, t, look=.4, scare=.4, eyes=1); letrero(270, 720, TX['win'], Y, 60)
    else: q = e(b); rect(-60, 250, 250, 440, None, 40, 30, ROJOC); yo(lerp(100, 380, q), 440 - 30 * q, 1.15, t, tilt=.5, step=1.6, grimace=.5, look=1); burbujas(200, 700, t, 7, 260, 120); letrero(390, 260, TX['out'], VERDE, 66)
    reloj_([17, 13, 9, 5][k])
def f9(t, u):
    rect(-60, -60, 700, 1100, '#1f6f9f', 0); ola(150, t, AGUA2, .35); R = coche_(360, lerp(600, 800, u), .95, .75, t); q = R(-216, -18); dot(*q, 60 + 10 * sin(t * 8), col('#ff3b2f', .35)); burbujas(360, 640, t, 9, 330, 110); yo(lerp(230, 170, u), lerp(440, 230, e(u)), .85, t, step=2, look=.5, scare=.3, tilt=-.3); pez(460, 380, .8, t, '#ffb02e', -1); reloj_(max(0, 4 - int(5 * u)))
def f10(t, u):
    yo(270, 500, 1.3, t, eyes=1, look=.4 * sin(t * 2), smile=u > .6); [gota(170 + 40 * k, 420 + ((t * 300 + 97 * k) % 380), 9) for k in range(6)]; oval(270, 842, 170, 24, AGUA2); letrero(270, 262, TX['fine'], VERDE, 50) if u > .66 else None; reloj_(0)
def f11(t, u):
    rect(-60, -60, 700, 1100, '#15486b', 0); ola(60, t, AGUA2, .2); coche_(250, 720, 1.0, .22, t); rect(-60, 790, 700, 300, '#7a6a4a', 0, 8); q = u > .45; fono(330, 420 - 10 * sin(t * 3), .95, t, not q, q); dot(330, 420, 230, col('#ffffff', .12)) if q else None; pez(90, 420, 1.0, t, '#ffb02e', 1); pez(484, 660, .8, t, '#ff7d9c', -1); burbujas(200, 600, t, 6, 380, 60)
def f12(t, u):
    gente(270, 520, 1.7, t, phone=1, look=-.3 + .5 * sin(t * 1.5), eyes=1, scare=.15, **MAMA); bocadillo(270, 190, TX['hello'], 40, (0, 1))

LAGO = '181-lago-alpino'
T8 = [at(8, k / 4) - at(8, 0) for k in range(1, 4)]
PLANOS = [plano(f0, LAGO, 0, (270, 480, 1.0), (266, 480, 1.1), giro=(-7, 5), golpes=(.06, .9)), plano(f1, LAGO), plano(f2, LAGO), plano(f3, LAGO, 0, giro=(0, 5)), plano(f4, None, giro=(3, -3)), plano(f5, LAGO, .15), plano(f6), plano(f7, None, giro=(-3, 3)), plano(f8, LAGO, 0, golpes=T8),
          plano(f9), plano(f10, LAGO), plano(f11), plano(f12, '05-cocina', 0, (270, 480, 1.0), (270, 480, 1.14))]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    def ring(s): [note(s + .06 * k, .05, .05, 1250 if k % 2 else 1500, decay=3) for k in range(7)]
    note(.02, .7, .1, 0, decay=4, noise=9); ring(at(0, .7)); ring(at(1, .1)); ring(at(5, .1)); ring(at(5, .7)); [note(at(4, .2) + .5 * k, .16, .07, 110, 60, 6) for k in range(3)]
    note(at(6, .25), .04, .07, 1900, decay=8); note(at(6, .32), .8, .03, 240, 300, 1); [note(at(8, k / 4), .12, .07, 700 - 90 * k, 300, 7) for k in range(4)]; note(at(9, .1), 1.2, .05, 0, decay=2, noise=12); ring(at(11, .05)); note(at(11, .45), .09, .06, 900, 1400, 5)
