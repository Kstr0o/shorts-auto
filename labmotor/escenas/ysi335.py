# Escena: la manguera que sabe parar. Gasolinera (0-3, 23-27) · la punta por dentro (7-17) · el mango (18-21)
from base import *
from piezas import *
TX = {'en': dict(hook='MY NEW SHOES!', hot='HOT', fl='Float', ok='WORKS!', cars='1,000,000,000 cars', spark='NO. NO. NO.', nowire='No wires', nocar='No help', air='Air', hole='Tiny hole', disc='Rubber disc', pin='Pin', dry='DRY')}[LANG]
GAS = '#f2b134'

def surtidor(x, y, s, txt='$38.40'):
    rect(x - 80 * s, y, 160 * s, 330 * s, '#c2394a', 14 * s, 6 * s); rect(x - 62 * s, y + 26 * s, 124 * s, 90 * s, '#0f1c2e', 8 * s, 5 * s); stxt(*screen(x, y + 72 * s), txt, 34 * s * base.CAM[2], '#7cf29a', 0); rect(x - 50 * s, y + 150 * s, 100 * s, 60 * s, W_, 6 * s, 4 * s)
def lado(t, x=330, y=640):
    """el costado del coche con la boca del depósito"""
    rect(x - 120, y - 420, 500, 380, '#4f7fd8', 60, 7); dot(x - 30, y - 290, 46, '#1d2a4a', 7); dot(x + 160, y - 20, 92, '#2a2c3d', 8); dot(x + 160, y - 20, 42, '#c7ccd6', 5)
def pistola(x, y, s, a=0., gat=1.):
    R = lambda p, q: (x + s * (p * cos(a) - q * sin(a)), y + s * (p * sin(a) + q * cos(a)))
    line([R(0, 0), R(-90, 0)], K, 30 * s); line([R(0, 0), R(-90, 0)], '#c7ccd6', 19 * s); body([R(-84, -26), R(-200, -30), R(-240, 10), R(-226, 90), R(-190, 92), R(-186, 34), R(-86, 24)], '#e0392f', K, 6 * s); line([R(-120, 30), R(-150 - 16 * gat, 76)], K, 17 * s); line([R(-120, 30), R(-150 - 16 * gat, 76)], '#c7ccd6', 9 * s)
def zapatos(x, y, s, moj=0): 
    for k in (0, 1): body([(x + (k * 100 - 50) * s, y - 40 * s), (x + (k * 100) * s, y - 40 * s), (x + (k * 100 + 44) * s, y - 10 * s), (x + (k * 100 + 40) * s, y + 14 * s), (x + (k * 100 - 54) * s, y + 14 * s)], GAS if moj else W_, K, 6 * s); line([(x + (k * 100 - 52) * s, y + 16 * s), (x + (k * 100 + 42) * s, y + 16 * s)], ROJO, 9 * s)
def chorro(t, x, y, y2):
    body([(x - 14, y), (x + 14, y), (x - 10 + 6 * sin(t * 9), y2), (x - 60 + 6 * sin(t * 9), y2)], GAS, '#a8741a', 4); [gota(x - 40 + 90 * sin(k * 2.3), y2 - 40 * ((t * 2 + k * .3) % 1), 10, GAS) for k in range(6)]
def f0(t, u): 
    lado(t); pistola(290, 350, .95, .12); chorro(t, 292, 380, 700); gente(110, 440, .95, t, scare=1, look=.6, down=.6, step=.4); zapatos(190, 745, 1.1); oval(240, 770, 190, 24, col(GAS, .9))
def f1(t, u): coche(270, 700, 1.6, 0, '#4f7fd8', 0); fuego(480, 560, .55, t); stag(440, 420, TX['hot'], ROJO, 34); oval(100, 716, 120 * (.5 + .5 * u), 20, GAS); humo(470, 500, 30, t, 4)
def f2(t, u): lado(t, 420); gente(170, 470, 1.35, t, phone=1, smile=1, down=.4, look=.3); pistola(390, 350, .8, .12)
def tanque(t, n, flot=0, x=270, y=500):
    rect(x - 200, y - 160, 400, 330, '#39406b', 40, 8); h = 300 * n; rect(x - 184, y + 154 - h, 368, h, GAS, 24, 0) if n > .06 else None; line([(x - 180 + 20 * k, y + 154 - h + 5 * sin(k + t * 4)) for k in range(19)], '#ffd97a', 6); tube([(x + 120, y - 160), (x + 170, y - 290)], '#39406b', 60, 7)
    if flot: q = y + 150 - h; line([(x - 60, y - 158), (x - 20, q)], W_, 8); dot(x - 20, q - 6, 34, ROJO, 6)
def f3(t, u): tanque(t, lerp(.2, .95, u), 1); tag(250, 200, TX['fl'], ROJO, 26)
def f4(t, u): coche(270, 660, 1.6, 0, '#4f7fd8', 0); stag(270, 330, TX['ok'], VERDE, 40); [golpe(120 + 300 * k, 420, 26, t) for k in range(2)]
def f5(t, u): [coche((80 + 130 * (k % 4) + t * 60 * (1 if (k // 4) % 2 else -1)) % 640 - 50, 300 + 110 * (k // 4), .42, t, ['#4f7fd8', '#e9b949', '#d7553f', '#7cd992', '#8a62a8'][k % 5]) for k in range(20)]; stag(270, 170, TX['cars'], Y, 32)
def f6(t, u): cruz(170, 330, 60) if u > .3 else None; coche(170, 370, .7, 0, '#4f7fd8', 0); pistola(420, 590, 1.3, .1); ring(420, 590, 80, t) if u > .5 else None
def f7(t, u): pistola(430, 480, 1.7, 0); rect(410, 452, 50, 56, VERDE, 8, 5); line([(410, 480), (200, 480), (120, 640)], '#ff6b6b', 7); dot(436, 480, 10, Y if sin(t * 9) > 0 else K, 3)
def f8(t, u): 
    s = max(0, 1 - u * 1.4); tanque(t, .7); pistola(410 - 0 * u, 240, 1.0, .9); [bolt((400, 330), (330 + 50 * k, 480), t, W_, 5, k) for k in range(3)] if u < .45 else None; stag(270, 760, TX['spark'], ROJO, 36); gente(90, 250, .7, t, scare=1, look=.6)
def f9(t, u): coche(140, 420, .8, 0, '#4f7fd8', 0); cruz(140, 370, 70) ; stag(140, 520, TX['nocar'], ROJO, 26); bolt((400, 280), (400, 440), t, Y, 8) ; (cruz(400, 370, 70), stag(400, 520, TX['nowire'], ROJO, 26)) if u > .5 else None
def punta(t, nivel=1000, paja=1, aire=1, gas=1, corr=1):
    """la punta en corte: chorro que baja y el tubito que chupa"""
    rect(170, -60, 200, 620, '#c7ccd6', 0, 8); rect(190, -60, 160, 624, '#23253a', 0)
    if gas: [rect(236, ((k * 90 + t * 700) % 640) - 80, 100, 56, GAS, 20, 0) for k in range(8)]; rect(236, 540, 100, 500, col(GAS, .85), 0)
    if paja: rect(194, -60, 30, 560, '#eaf6ff', 0, 4); dot(172, 486, 17, K, 5)
    if aire: [dot(*camino([(40, 540), (120, 500), (172, 486), (209, 470), (209, -40)], (t * .7 + k / 7) % 1), 12, A, 3) for k in range(7)]
    if nivel < 960: body([(-60, nivel), (90, nivel + 8 * sin(t * 5)), (270, nivel - 6), (440, nivel + 8 * cos(t * 5)), (600, nivel), (600, 1100), (-60, 1100)], GAS, '#a8741a', 6)
def f10(t, u): punta(t, paja=0, aire=0)
def f11(t, u): coche(lerp(-260, 800, e(u)), 620, 2.0, t, '#c2394a', ventana=False); rect(lerp(-520, 540, e(u)), 330, 240, 200, W_, 10, 7); gente(270, 640, .75, t, scare=.5, tilt=.25 * math.exp(-((u - .55) / .2) ** 2)); [line([(lerp(-300, 600, u) - 50 * k, 480 + 40 * k), (lerp(-300, 600, u) - 50 * k - 90, 480 + 40 * k)], W_, 7) for k in range(4)]
def f12(t, u): punta(t, aire=0, paja=u > .45); (arrow((60, 420), (150, 478), Y, 11), tag(80, 380, TX['hole'], Y, 24, dx=20))
def f13(t, u): punta(t); tag(90, 600, TX['air'], A, 26)
def f14(t, u): punta(t, lerp(900, 600, u), aire=1); arrow((470, 800), (470, 640), GAS, 13)
def f15(t, u): punta(t, lerp(600, 440, e(u / .6)), aire=u < .4); ring(172, 486, 50, t, ROJO)
def f16(t, u): punta(t, 440, aire=0, gas=0); [arrow((209, 420 - 120 * k), (209, 350 - 120 * k - 20 * abs(sin(t * 8))), ROJO, 10) for k in range(3)]
def mango(t, q=0., suelto=0.):
    rect(60, 200, 420, 420, '#8d2430', 50, 8); rect(90, 230, 360, 360, '#2a1c26', 36, 0); rect(120, 130, 34, 160, '#eaf6ff', 0, 5); body([(110, 300 - 30 * q), (270, 330 - 60 * q), (430, 300 - 30 * q), (430, 326 - 30 * q), (270, 362 - 60 * q), (110, 326 - 30 * q)], '#ff8f5a', K, 6)
    y = 380 - 80 * q; rect(256, y, 28, 130, '#dfe5ee', 6, 5); g = .5 * suelto; a = (150, 640); b = (150 + 270 * cos(g), 560 + 60 * 0 + 270 * sin(g)); line([(150, 540), (150 + 260 * cos(g), 540 + 260 * sin(g))], K, 40); line([(150, 540), (150 + 260 * cos(g), 540 + 260 * sin(g))], '#c7ccd6', 28); dot(150, 540, 16, '#8b93a8', 5)
def f17(t, u): mango(t, 0); [arrow((137, 280), (137, 170 - 20 * abs(sin(t * 8))), ROJO, 10)]; tag(400, 300, TX['disc'], '#ff8f5a', 24, dy=-50)
def f18(t, u): mango(t, .9 * e(u / .6)); arrow((400, 450), (400, 350), Y, 11); tag(270, 420, TX['pin'], W_, 24, dx=90)
def f19(t, u): mango(t, .9 + .1 * e(u)); ring(270, 470, 60, t); tag(270, 660, TX['pin'], W_, 24)
def f20(t, u): mango(t, 1, e(u / .25)); golpe(400, 640, 60 * (u < .7), t)
def f21(t, u): punta(t, 440, aire=0, gas=0); celula(420, 250, 60, t, A, 'susto'); cruz(209, 330, 34, ROJO, 11)
def f22(t, u): zapatos(250, 600, 2.4); stag(270, 300, TX['dry'], VERDE, 44); [golpe(120 + 300 * k, 430, 20 + 8 * sin(t * 6), t, W_) for k in range(2)]
def f23(t, u): surtidor(270, 170, 1.9, '$38.40'); gente(80, 640, .8, t, look=.6, down=-.7)
def f24(t, u): c = sin(t * 11) > 0; pistola(400, 420, 1.5, .1, 1 if c else 0); golpe(210, 580, 44 * (not c), t); gente(100, 250, .75, t, grimace=1, look=.5)
def f25(t, u): tanque(t, .985); gente(270, 640, .85, t, grimace=.8); bocadillo(200, 380, 'FULL!', 40, (0, 1)) if u < .5 else bocadillo(330, 420, 'MORE!', 40, (0, 1))
def f26(t, u): surtidor(270, 170, 1.9, '$39.98' if u < .5 else '$39.99'); gente(80, 640, .8, t, scare=.6, look=.6, down=-.7)
def f27(t, u): 
    if u < .4: surtidor(270, 170, 1.9, '$40.01'); gente(80, 640, .8, t, scare=1, look=.6)
    else: chorro(t, 300, 60, 560); zapatos(230, 640, 2.2, 1); oval(270, 690, 260, 34, GAS)

G = '159-gasolinera'; M = '57-dentro-maquina'
PLANOS = [plano(f0, G, .1, (250, 520, 1.0), (240, 560, 1.18)), plano(f1, G, .1), plano(f2, G, .1), plano(f3, M, .1), plano(f4, G, .1), plano(f5, '156-autopista-noche', .3), plano(f6, G, .4), plano(f7, G, .4), plano(f8, G, .4), plano(f9, G, .5), plano(f10, M), plano(f11, '154-carretera-desierto'),
          plano(f12, M), plano(f13, M), plano(f14, M), plano(f15, M, 0, (250, 480, 1.1), (200, 490, 1.5)), plano(f16, M), plano(f17, M), plano(f18, M), plano(f19, M, 0, (270, 470, 1.2), (270, 470, 1.4)), plano(f20, M), plano(f21, M), plano(f22, G, .2), plano(f23, G, .2),
          plano(f24, G, .2), plano(f25, G, .4), plano(f26, G, .2), plano(f27, G, .2)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(at(0, .02), 1.4, .016, 0, decay=1, noise=8); note(at(8, .05), .3, .03, 3000, 1500); note(at(11, .2), 1.0, .02, 0, decay=3, noise=30)
    note(at(13, .1), 1.2, .012, 700, 760, 1); note(at(15, .4), .4, .03, 700, 200); note(at(20, .1), .1, .1, 1600, 700, 9)
    for a in (.45, .8): note(at(24, a), .08, .08, 1600, 700, 9)
    note(at(27, .4), .8, .02, 0, decay=2, noise=8)
