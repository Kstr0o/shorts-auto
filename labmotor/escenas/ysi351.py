# Escena: los dos motores se paran a seis millas de altura y el de al lado sigue masticando. Regla de altura a la izquierda que baja en todos los planos.
from base import *
from piezas import *
TX = {'en': dict(hook='', mi=' MI', mph='15 MILES', one='1', chew='CHOMP', glide='GLIDER', isl='ISLAND', alto='TOO HIGH', bang='BANG!', vivos='306 ALIVE', min='19 MIN', click='CLICK')}[LANG]
TIPO = dict(pelo='#e07b2d', piel='#f0b48c', coat='#e0a92f'); CAP = dict(pelo='#4a4a52', coat='#22315c')
MAR, MAR2, AZUL, ALA = '#2b8fc4', '#8fdcf5', '#2f6fd6', '#c9d3e2'

def millas(h, q=1.): fijo(lambda: _millas(h, q))
def _millas(h, q):
    D = base._D[0]; x, y0, y1 = 26, 210, 690; D.rounded_rectangle([v * S for v in (x - 13, y0 - 13, x + 13, y1 + 13)], 13 * S, K, W_, 4 * S); y = lerp(y1, y0, h / 6); D.rounded_rectangle([v * S for v in (x - 7, y, x + 7, y1 + 7)], 8 * S, VERDE if h > 3.4 else Y if h > 1.4 else ROJO)
    s = ('%.1f' % h if h % 1 > .05 and h % 1 < .95 else '%d' % round(h)) + TX['mi']; n = 62 + 12 * (1 - q); w = font(n * S).getlength(s) / S / 2 + 28; D.rounded_rectangle([v * S for v in (270 - w, 78, 270 + w, 172)], 26 * S, K, Y, 5 * S); stxt(270, 125, s, n, Y, 0)
def letrero(x, y, s, c, n=54): fijo(lambda: _letrero(x, y, s, c, n))
def _letrero(x, y, s, c, n): w = font(n * S).getlength(s) / S / 2 + 20; base._D[0].rounded_rectangle([v * S for v in (x - w, y - n * .72, x + w, y + n * .72)], 18 * S, K, c, 4 * S); stxt(x, y, s, n, c, 0)
def mar(y, t): pts = [(-60 + 35 * k, y + 5 * sin(t * 2 + k * .9)) for k in range(21)]; poly(pts + [(700, 1040), (-60, 1040)], MAR); line(pts, W_, 7); [line([(40 + 150 * k + 20 * sin(t + k), y + 60 + 40 * (k % 3)), (86 + 150 * k + 20 * sin(t + k), y + 60 + 40 * (k % 3))], MAR2, 6) for k in range(4)]
def cielo(t, v=260, n=4, y0=200):
    for k in range(16): rect(-60, -60 + 70 * k, 700, 72, tuple(round(q) for q in mix((52, 152, 226), (196, 236, 255), k / 15)), 0)
    nubes(t, v, n, y0)
def nubes(t, v=260, n=4, y0=200): [(oval((x := 660 - (t * v * (1 + .2 * k) + 230 * k) % 800), y0 + 150 * k, 74, 26, W_), oval(x + 26, y0 - 22 + 150 * k, 40, 26, W_)) for k in range(n)]
def masca(x, y, m, t, **k):
    """el de al lado: mastica con la boca llena, no se entera de nada"""
    k.setdefault('look', -.2); gente(x, y, m, t, **TIPO, **k); q = abs(sin(t * 9)); oval(x, y + (47 + 4 * q) * m, (27 - 7 * q) * m, (5 + 12 * q) * m, '#592039', 3 * m); [oval(x + s * (56 + 5 * q) * m, y + 40 * m, 20 * m, 17 * m, '#e98562') for s in (-1, 1)]; oval(x - 4 * m, y + (52 + 6 * q) * m, 11 * m, 5 * m, Y)
def bolsa(x, y, s): body([(x - 50 * s, y - 50 * s), (x + 50 * s, y - 50 * s), (x + 58 * s, y + 60 * s), (x - 58 * s, y + 60 * s)], ROJO, K, 6 * s); [dot(x - 34 * s + 17 * k * s, y - 58 * s + 6 * (k % 2) * s, 14 * s, '#f0cf8e', 4 * s) for k in range(5)]
def motor(x, y, s, t, on=0., hum=1):
    if hum: [dot(x - (60 + 200 * ((t * .9 + k / 7) % 1)) * s, y - 70 * s * ((t * .9 + k / 7) % 1) + 12 * sin(k * 3) * s, (24 + 44 * ((t * .9 + k / 7) % 1)) * s, col('#4a4a55', .85 * (1 - ((t * .9 + k / 7) % 1)))) for k in range(7)]
    body([(x - 96 * s, y - 40 * s), (x + 60 * s, y - 62 * s), (x + 96 * s, y - 50 * s), (x + 96 * s, y + 50 * s), (x + 60 * s, y + 62 * s), (x - 96 * s, y + 34 * s)], ALA, K, 8 * s); oval(x + 88 * s, y, 26 * s, 56 * s, '#2a2c3d', 8 * s)
    for k in range(4): a = t * 14 * on + k * pi / 4 + .3; line([(x + 88 * s - 18 * s * cos(a), y - 46 * s * sin(a)), (x + 88 * s + 18 * s * cos(a), y + 46 * s * sin(a))], '#8b93a8', 6 * s)
def avion(x, y, s, a, t, humo_=1, ruedas=0., d=1):
    """avión de pasajeros de lado, gordo; d = -1 vuela hacia la izquierda"""
    R = lambda p, q: (x + s * (d * p * cos(a) - q * sin(a)), y + s * (d * p * sin(a) + q * cos(a)))
    if humo_: [dot(*R(-60 - 230 * ((t * .8 + k / 8) % 1), 62 - 40 * ((t * .8 + k / 8) % 1)), (14 + 34 * ((t * .8 + k / 8) % 1)) * s, col('#4a4a55', .8 * (1 - ((t * .8 + k / 8) % 1)))) for k in range(8)]
    if ruedas: [(line([R(k, 50), R(k, 50 + 54 * ruedas)], K, 15 * s), dot(*R(k, 58 + 54 * ruedas), 21 * s, '#2a2c3d', 6 * s), dot(*R(k, 58 + 54 * ruedas), 8 * s, '#c7ccd6')) for k in (-36, 128)]
    poly([R(-196, -30), R(-250, -138), R(-204, -138), R(-120, -40)], AZUL, 8 * s); body([R(-226, -26), R(-120, -58), R(110, -60), R(196, -28), R(214, 10), R(150, 52), R(-90, 58), R(-190, 10)], W_, K, 9 * s); line([R(-186, 14), R(206, 14)], AZUL, 11 * s)
    poly([R(150, -38), R(186, -24), R(192, -6), R(148, -10)], '#8fd3ff', 6 * s); [oval(*R(-122 + 40 * k, -18), 12 * s, 14 * s, '#ffe27a', 5 * s) for k in range(6)]; poly([R(30, 20), R(64, 20), R(-44, 92), R(-92, 92)], ALA, 8 * s); body([R(-66, 60), R(14, 54), R(20, 90), R(-62, 88)], ALA, K, 7 * s); return R
def cabina(t, osc=0): rect(-60, -60, 700, 1100, '#8fd3d8' if not osc else '#34384f', 0); rect(-60, 760, 700, 400, '#31557f' if not osc else '#1d2740', 0, 8); [line([(-60, 190 + 4 * k), (640, 190 + 4 * k)], '#6fb9c2' if not osc else '#262a3d', 7) for k in (0, 130)]
def ventana(x, y, w, h, t, v=200, osc=0):
    rect(x - w / 2, y - h / 2, w, h, '#7fd0f5', 50, 0); oval(x - w * .2 + 30 * sin(t), y - h * .2, w * .22, h * .07, W_); rect(x - w / 2, y + h * .30, w, h * .2, MAR, 30); return lambda: (rect(x - w / 2 - 6, y - h / 2 - 6, w + 12, h + 12, None, 56, 24, W_ if not osc else '#6b7488'), rect(x - w / 2 - 17, y - h / 2 - 17, w + 34, h + 34, None, 66, 8))
def asiento(x, y, s, c='#3f86c9'): rect(x - 105 * s, y - 120 * s, 210 * s, 420 * s, c, 46 * s, 8 * s); rect(x - 62 * s, y - 158 * s, 124 * s, 84 * s, W_, 24 * s, 7 * s)
def yo(x, y, m, t, **k): return gente(x, y, m, t, **k)

def f0(t, u):
    cabina(t); g = ventana(186, 320, 268, 236, t); z = 1.0 + .06 * sin(t * 30) * (t < .6); motor(200, 356, 1.0 * z, t, 1 - e(t / .5)); g(); g = ventana(496, 320, 190, 236, t); motor(520, 356, .9 * z, t + .4, 1 - e(t / .5)); g()
    golpe(290, 356, 70, t) if t < .22 else None; asiento(196, 590, 1.05); asiento(430, 600, 1.05); b = 10 * math.exp(-3 * t) * sin(t * 40); yo(196, 566 + b, 1.14, t, scare=1, eyes=1, look=-.3 + .5 * sin(t * 3), down=-.7, tilt=-.06 + .05 * sin(t * 15)); masca(430, 586 + b, 1.05, t); bolsa(434, 736, .76); millas(6, e(t / .15))
def f1(t, u): cabina(t); g = ventana(420, 300, 200, 220, t); motor(430, 340, .7, t); g(); asiento(300, 560, 1.7); masca(310, 480, 1.9, t); yo(40, 590, 1.0, t, scare=.7, look=1, eyes=1); bolsa(330, 760, 1.15); stag(130 + 330 * (int(t * 3) % 2), 250 + 40 * (int(t * 3) % 2), TX['chew'], Y, 40); millas(5.8)
def f2(t, u): cielo(t); y = lerp(360, 430, u) + 10 * sin(t * 2); avion(280, y, 1.18, .10, t); mar(780, t); letrero(300, 630, TX['glide'], A) if u > .5 else None; [line([(40 + 60 * k, 560 + 20 * (k % 2)), (120 + 60 * k, 560 + 20 * (k % 2))], col(W_, .8), 7) for k in range(6)]; millas(lerp(5.7, 5.2, u))
def helice(x, y, s, t, v=1.):
    line([(x, y - 130 * s), (x, y)], K, 30 * s); line([(x, y - 130 * s), (x, y)], '#8b93a8', 18 * s); a = t * 26 * v; [poly([(x + 14 * s, y - 8 * s * k), (x + 20 * s, y + k * 100 * s * abs(sin(a)) - 10 * s), (x + 34 * s, y + k * 100 * s * abs(sin(a)) + 4 * s), (x + 30 * s, y + 8 * s * k)], ROJO if k > 0 else Y, 5 * s) for k in (-1, 1)]; oval(x + 24 * s, y, 24 * s, 21 * s, W_, 6 * s)
def f3(t, u):
    q = e((u - .42) / .2); cielo(t, 300, 3, 560); poly([(-60, -60), (700, -60), (700, 330), (430, 410), (-60, 400)], W_, 11); line([(-60, 260), (700, 230)], AZUL, 26); on = u < .25 and int(t * 11) % 2; [oval(60 + 110 * k, 140, 34, 42, '#ffe27a' if on else '#3b4458', 9) for k in range(5)]
    rect(214, 384, 120, 30, '#2a2c3d', 6, 7) if q > 0 else None; helice(270, lerp(330, 590, q), 1.25, t, .2 + u) if q > 0 else None; stag(420, 470, TX['click'], Y, 44) if .44 < u < .7 else None; [line([(520 - (t * 900 + 130 * k) % 640, 520 + 40 * k), (600 - (t * 900 + 130 * k) % 640, 520 + 40 * k)], W_, 8) for k in range(5)]; millas(5)
def f4(t, u):
    rect(-60, -60, 700, 1100, '#3b4254', 0); rect(30, 200, 480, 230, '#7fd0f5', 30, 11); oval(160, 300, 60, 20, W_); rect(-60, 640, 700, 500, '#2b2f3a', 0, 9); [dot(90 + 90 * k, 690, 32, '#10131b', 6) for k in range(5)]; [line([(90 + 90 * k, 690), (90 + 90 * k + 20 * cos(t * 2 + k), 690 - 20 * abs(sin(t * 2 + k)))], VERDE, 6) for k in range(5)]
    a = .22 * sin(t * 2.4); gente(270, 430, 1.35, t, tilt=a * .5, look=a * 2, eyes=1, lap=1, **CAP); poly([(190, 318), (350, 318), (372, 346), (168, 346)], '#22315c', 7); rect(196, 262, 148, 60, '#22315c', 20, 7); dot(270, 296, 14, Y, 4)
    P = lambda p, q: (270 + p * cos(a) - q * sin(a), 650 + p * sin(a) + q * cos(a)); [(line([P(k * 20, 30), P(k * 96, 10), P(k * 100, -52)], K, 40), line([P(k * 20, 30), P(k * 96, 10), P(k * 100, -52)], '#10131b', 26)) for k in (-1, 1)]; [bolt((60, 760), (190, 690), t, Y, 9, k) for k in range(2)]; millas(lerp(4.6, 4.2, u))
def f5(t, u):
    cielo(t, 120, 2, 250); mar(760, t); A0, B0 = (80, 380), (500, 520); line([A0, B0], W_, 9); line([A0, (80, 520), B0], Y, 11); stxt(*screen(112, 450), TX['one'], 52, Y, 5); stxt(*screen(300, 566), TX['mph'], 54, Y, 5) if u > .45 else None; p = mix(A0, B0, .12 + .74 * e(u)); avion(p[0], p[1] - 56, .5, .31, t); millas(4)
def isla(x, y, s, t): body([(x - 190 * s, y + 26 * s), (x - 120 * s, y - 24 * s), (x + 110 * s, y - 28 * s), (x + 196 * s, y + 26 * s), (x + 40 * s, y + 54 * s)], '#f0cf8e', K, 8 * s); body([(x - 120 * s, y + 8 * s), (x - 70 * s, y - 40 * s), (x + 60 * s, y - 40 * s), (x + 120 * s, y + 6 * s)], '#5fb56a', K, 6 * s); poly([(x - 84 * s, y + 18 * s), (x + 96 * s, y + 8 * s), (x + 100 * s, y + 24 * s), (x - 88 * s, y + 34 * s)], '#3a3f5c', 5 * s); [line([(x + (-60 + 44 * k) * s, y + (25 - 2.4 * k) * s), (x + (-38 + 44 * k) * s, y + (23.6 - 2.4 * k) * s)], W_, 5 * s) for k in range(4)]; tube([(x - 130 * s, y), (x - 138 * s, y - 84 * s)], '#a86b3c', 14 * s, 4 * s); [curve((x - 138 * s, y - 84 * s), (x + (-138 + 50 * d) * s, y - 118 * s), (x + (-138 + 74 * d) * s, y - 70 * s), '#3f9f5f', 15 * s) for d in (-1, 1)]
def f6(t, u):
    cielo(t, 60, 2, 240); mar(600, t); isla(380, 620, lerp(.7, 1.05, e(u)), t); gente(150, 430, 1.25, t, look=1, eyes=1, smile=u > .6, **CAP); rect(92, 196 + 52, 118, 52, '#22315c', 20, 7); poly([(70, 300), (236, 300), (250, 326), (60, 326)], '#22315c', 7); letrero(400, 500, TX['isl'], VERDE, 48) if u > .6 else None; millas(3)
def f7(t, u): cielo(t, 120, 2, 260); mar(700, t); isla(290, 730, .9, t); avion(lerp(160, 360, u), 320 + 10 * sin(t * 2), .8, .05, t); arrow((430, 640), (430, 420), ROJO, 18); arrow((430, 420), (430, 640), ROJO, 18); letrero(270, 540, TX['alto'], ROJO, 48); millas(2)
def f8(t, u):
    cielo(t, 60, 2, 240); mar(560, t); isla(280, 650, 1.0, t); a = -2.2 + 6.2 * u; pts = [(280 + 200 * cos(-2.2 + 6.2 * u * k / 30), lerp(330, 430, u * k / 30) + 100 * sin(-2.2 + 6.2 * u * k / 30)) for k in range(31)]; [line(pts[k:k + 2], Y, 10) for k in range(0, 30, 2)]; d = 1 if sin(a) < 0 else -1; avion(*pts[-1], .42, .1 * d, t, 0, 0, d); millas(lerp(1.9, 1.2, u))
def f9(t, u):
    q = e((u - .35) / .2); cielo(t, 420, 2, 620); poly([(-60, -60), (700, -60), (700, 360), (430, 430), (-60, 420)], W_, 11); line([(-60, 290), (700, 260)], AZUL, 26); [oval(60 + 110 * k, 180, 34, 42, '#3b4458', 9) for k in range(5)]; rect(120, 400, 300, 34, '#2a2c3d', 8, 8); y = lerp(440, 690, q) + 14 * sin(t * 40) * math.exp(-8 * max(0, u - .55)) * (q > .95)
    line([(270, 420), (270, y)], K, 44); line([(270, 420), (270, y)], '#8b93a8', 28); [(dot(270 + k * 66, y, 62, '#2a2c3d', 10), dot(270 + k * 66, y, 26, '#c7ccd6', 7)) for k in (-1, 1)]; golpe(270, 440, 110, t) if .5 < u < .62 else None; millas(1)
def f10(t, u):
    v = 1 - e(u / .7); rect(-60, 660, 700, 400, '#3a3f5c', 0, 9); [line([(660 - (t * 900 * v + 170 * k) % 800, 760), (740 - (t * 900 * v + 170 * k) % 800, 760)], W_, 15) for k in range(5)]; avion(270, 540 + 8 * sin(t * 50) * v, 1.15, .03, t, 0, .9); [(golpe(270 + k, 676, 74 * (u < .4), t), [line([(270 + k, 690), (270 + k - 160 * ((t * 3 + j * .2) % 1), 690 - 90 * ((t * 3 + j * .27) % 1))], Y if j % 2 else ROJO, 8) for j in range(6)] if v > .1 else None) for k in (-41, 147)]; stxt(*screen(300, 330), TX['bang'], 84, ROJO, 7) if u < .5 else None; millas(0)
def f11(t, u):
    rect(-60, 640, 700, 420, '#3a3f5c', 0, 9); avion(300, 400, 1.15, 0, t, 0, .8); [gente(70 + 100 * k, 640 - 22 * abs(sin(t * 7 + k)), .62, t, smile=1, scare=.9 * (k % 2), look=.4, **o) for k, o in enumerate((ABUELA, dict(), PAPA, MAMA, HERMANO))]; fijo(lambda: (base._D[0].rounded_rectangle([v * S for v in (70, 78, 470, 172)], 26 * S, K, VERDE, 5 * S), stxt(270, 125, TX['min'] if u < .5 else TX['vivos'], 58, VERDE, 0)))
def f12(t, u):
    cabina(t); g = ventana(190, 320, 290, 250, t); motor(210, 356, 1.05, t, 1 - e((u - .6) / .3), u > .6); g(); asiento(180, 600, 1.15, '#3f9f5f'); asiento(420, 606, 1.15, '#3f9f5f'); yo(180, 580, 1.2, t, look=.9 if u < .5 else -.9, eyes=1, scare=.9 * (u > .6), smile=u < .5); masca(416, 596, 1.15, t); bolsa(420, 756, .8); millas(6) if u > .5 else None

PLANOS = [plano(f0, None, 0, (270, 480, 1.0), (262, 470, 1.1), giro=(-7, 6), golpes=(.02, .2, .8)), plano(f1), plano(f2), plano(f3), plano(f4, None, giro=(-4, 4)), plano(f5), plano(f6), plano(f7), plano(f8),
          plano(f9, golpes=(at(9, .55) - at(9, 0),)), plano(f10, '148-aeropuerto-pista', giro=(-3, 2), golpes=(0., .25)), plano(f11, '148-aeropuerto-pista'), plano(f12, None, 0, (270, 480, 1.0), (270, 470, 1.1))]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(.0, .3, .1, 120, 45, 5); note(.02, 1.1, .07, 520, 60, 2); [note(at(1, .08) + .24 * k, .06, .06, 0, decay=7, noise=3) for k in range(5)]; note(at(3, .44), .08, .07, 900, 300, 7); note(at(3, .6), 1.0, .04, 200, 620, 1)
    note(at(9, .55), .25, .1, 150, 60, 6); note(at(10, .02), .3, .12, 0, decay=6, noise=5); note(at(10, .1), 1.2, .05, 1700, 500, 3); [note(at(12, .05) + .24 * k, .06, .05, 0, decay=7, noise=3) for k in range(4)]; note(at(12, .62), .9, .06, 520, 70, 2)
