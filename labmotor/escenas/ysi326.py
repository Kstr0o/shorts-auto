# Escena: el guisante. La mesa (0-1, 7, 12, 16, 20-22) · la garganta por dentro (2-6, 8-10, 13-15, 17-19)
from base import *
from piezas import *
TX = {'es': dict(hook='¡NO ES RISA!', com='Comida', aire='Aire', veces='600 veces al día', abre='ABRE', cierra='CIERRA', cuerdas='Cuerdas vocales', uno='1 bala', ja='¡JA, JA, JA!', chiste='¿Y sabes el del pato?', malo='Pues tampoco era tan bueno')}[LANG]
TIO = dict(pelo='#8a4a24', coat='#4f8f5a')

def mesa(y=640): rect(-60, y, 700, 400, '#a86b3c', 0, 6); rect(-60, y, 700, 26, '#c99a5b', 0, 5)
def plato(x, y, s=1., g=6): oval(x, y, 84 * s, 24 * s, W_, 5); oval(x, y, 58 * s, 14 * s, '#e6e0d0', 2); [dot(x - 34 * s + 14 * s * k, y - 5 * s - 6 * s * (k % 2), 9 * s, VERDE, 2) for k in range(g)]
def f0(t, u):
    gente(90, 330, .85, t, smile=1, eyes=0, tilt=.08 * sin(t * 12), **TIO); gente(450, 330, .85, t, smile=1, eyes=0, tilt=-.08 * sin(t * 12), **PAPA)
    gente(270, 470, 1.55, t, piel='#c98ad0', scare=1, reachL=(236, 610), reach=1); tube([(330, 640), (300, 606)], '#259b9e', 44, 4); dot(296, 606, 28, '#c98ad0', 4); mesa(690); plato(270, 716)
def f1(t, u):
    for k, (x, y, q) in enumerate([(90, 350, TIO), (450, 350, PAPA), (110, 600, MAMA), (440, 600, ABUELA)]): gente(x, y, .85, t, smile=1, eyes=0, tilt=.1 * sin(t * 12 + k), **q)
    gente(270, 500, 1.0, t, piel='#c98ad0', scare=1); stag(270, 180, TX['ja'], Y, 34); mesa(740)
Q = lambda t, **kw: perfil(330, 400, 1.3, t, **kw)
def guis(p, r=20): dot(*p, r, VERDE, 5); dot(p[0] - r * .3, p[1] - r * .3, r * .25, W_)
def f2(t, u):
    q = Q(t); 
    if u > .4: tag(480, 640, TX['com'], '#ff9fae', 24, dy=0)
    if u > .7: tag(270, 640, TX['aire'], '#8fd3ff', 24, dx=-60)
    ring(*q['cruce'], 70, t)
def f3(t, u): q = Q(t); arrow((60, 490), (170, 500), VERDE, 11); arrow((60, 400), (110, 418), '#8fd3ff', 11); ring(*q['cruce'], 60 + 10 * sin(t * 6), t, ROJO)
def f4(t, u):
    q = Q(t, tapa=e(u / .3) * (1 - e((u - .85) / .15)), pal=1); P = [q['boca'], (270, 495), q['cruce'], q['eso'], (460, 860)]; guis(camino(P, u))
def f5(t, u):
    v = (t * 2.2) % 1; q = Q(t, tapa=1 if .2 < v < .8 else 0, pal=1); guis(camino([q['boca'], (270, 495), q['cruce'], q['eso'], (460, 860)], v), 14); stag(270, 760, TX['veces'], Y, 26)
def f6(t, u):
    q = Q(t, boca=.9); 
    for k in range(5): ph = (t * .9 + k / 5) % 1; dot(*camino([(356, 800), q['via'], q['cruce'], q['boca'], (40, 500)], ph), 13, '#8fd3ff', 3)
def f7(t, u): gente(270, 440, 2.1, t, scare=.7); guis((270, 545), 20); gente(60, 200, .5, t, smile=1, **TIO); bocadillo(300, 170, TX['chiste'], 24, (-1, 0))
def f8(t, u):
    a = sin(t * 14) > 0; q = Q(t, tapa=a, boca=.7); guis((q['cruce'][0] - 30, q['cruce'][1] - 20)); stag(120, 700, TX['abre'], '#8fd3ff' if not a else '#4a5570', 30); stag(420, 700, TX['cierra'], ROJO if a else '#4a5570', 30)
def f9(t, u): q = Q(t, boca=.6); guis(camino([(q['cruce'][0] - 30, q['cruce'][1] - 20), q['cruce'], (q['via'][0] + 16, q['via'][1] - 40), q['via']], e(u))); golpe(q['tapa'][0] - 30, q['tapa'][1] - 10, 24 * (u > .4), t)
def tubo(t, cierre=1., p=(270, 300), pres=0.):
    """la tráquea en primer plano con las cuerdas vocales"""
    rect(90, -40, 360, 1100, '#27466b', 0, 8); [line([(100, 620 + 62 * k), (440, 620 + 62 * k)], '#5d87b8', 14) for k in range(6)]
    for k in (-1, 1): body([(270 + k * 176, 420), (270 + k * (12 + 110 * (1 - cierre)), 452 - 22 * pres), (270 + k * (12 + 110 * (1 - cierre)), 486 - 22 * pres), (270 + k * 176, 540)], '#ffd9c4', K, 6)
    guis(p, 60)
def f10(t, u): tubo(t, e((u - .3) / .1), (270, lerp(180, 385, e(u / .35)))); tag(270, 610, TX['cuerdas'], '#ffd9c4', 26); golpe(420, 400, 36 * (.32 < u < .6), t)
def f11(t, u): gente(270, 450, 2.0, t, piel='#c98ad0', scare=1); line([(200, 590), (340, 500)], ROJO, 16); line([(340, 590), (200, 500)], ROJO, 16)
def f12(t, u): gente(390, 420, 1.15, t, smile=1, look=-.6, **PAPA); gente(170, 520, 1.15, t, piel='#c98ad0', scare=1); y = 600 + 12 * abs(sin(t * 9)); tube([(350, 560), (290, y - 10)], '#5b6b8c', 40, 4); dot(276, y, 24, SKIN, 4); mesa(730); golpe(262, 560, 22, t)
def f13(t, u):
    tubo(t, 1, (270, 385)); [dot(180 + 60 * (k % 4), 640 + 60 * (k // 4) + 8 * sin(t * 4 + k), 20, '#8fd3ff', 4) for k in range(8)]; stag(270, 190, TX['uno'], Y, 34)
def f14(t, u):
    p = e(u); tubo(t, 1, (270, 385 - 10 * p), p)
    for k in range(14): dot(140 + 42 * (k % 7), 700 - 130 * p + (60 - 26 * p) * (k // 7) + 5 * sin(t * 20 + k), 19, '#8fd3ff', 4)
    for k in range(3): arrow((150 + 120 * k, 800), (150 + 120 * k, 700 - 40 * p), Y, 13)
def f15(t, u):
    o = 1 - e((u - .5) / .15); y = 385 - 230 * e(u / .3) if u < .45 else lerp(155, 385, e((u - .45) / .3)); tubo(t, 0 if u < .5 else 1 - o, (270, y))
    if u < .5: [line([(150 + 60 * k, 700), (150 + 60 * k, 540 - 60 * (k % 2))], '#8fd3ff', 9) for k in range(5)]
def f16(t, u):
    gente(270, 440, 1.8, t, piel='#c98ad0', scare=1, eyes=.3); [gota(270 + k * 66, 480 + 90 * ((t + .3 * k) % 1), 11) for k in (-1, 1)]
    gente(70, 640, .75, t, smile=1, eyes=0, tilt=.12 * sin(t * 13), **TIO); gente(470, 640, .75, t, smile=1, eyes=0, tilt=.12 * sin(t * 13 + 2), **PAPA); stag(270, 175, TX['ja'], Y, 30)
def f17(t, u):
    q = e(u / .5); tubo(t, 0, (270, 385 - 700 * q)); [line([(130 + 56 * k, 860), (130 + 56 * k, 420 - 90 * (k % 2))], W_, 11) for k in range(6)]; golpe(270, 470, 90 * (u < .4), t)
def f18(t, u):
    q = Q(t, boca=.5); guis((q['cruce'][0], q['cruce'][1] - 30 * sin(t * 6))); arrow((q['cruce'][0], q['cruce'][1] - 20), (q['cruce'][0] - 8, q['cruce'][1] - 110), Y, 12); line([(130, 540), (210, 480)], ROJO, 13); line([(210, 540), (130, 480)], ROJO, 13)
def f19(t, u): q = Q(t, boca=.2); guis(camino([q['cruce'], (400, 440), (330, 398), (200, 392), q['nariz'], (30, 300)], e(u / .8)), 19)
def f20(t, u):
    for k, (x, y, a) in enumerate([(90, 370, TIO), (450, 370, PAPA), (110, 600, MAMA), (440, 600, ABUELA)]): gente(x, y, .85, t, eyes=1, look=.6 if x < 270 else -.6, **a)
    gente(270, 480, 1.0, t, scare=.4); mesa(740)
def f21(t, u): gente(270, 420, 1.55, t, eyes=1, down=1, **TIO); mesa(680); plato(270, 712, 1.5, 0); y = lerp(300, 700, e(u / .3)); y = y - 40 * abs(sin((u - .3) * 9)) * (.3 < u < .65); guis((270, y), 18)
def f22(t, u): gente(270, 470, 1.55, t, look=.5, eyes=.6, **TIO); mesa(720); plato(330, 746, 1.2, 0); guis((330, 738), 15); bocadillo(270, 230, TX['malo'], 30)

C_ = '11-comedor'; G = '248-interior-traquea'
PLANOS = [plano(f0, C_, 0, (270, 480, 1.0), (270, 480, 1.14)), plano(f1, C_), plano(f2, G), plano(f3, G), plano(f4, G), plano(f5, G), plano(f6, G), plano(f7, C_), plano(f8, G), plano(f9, G, 0, (330, 540, 1.2), (350, 600, 1.6)), plano(f10, G), plano(f11, C_, .3),
          plano(f12, C_), plano(f13, G), plano(f14, G), plano(f15, G), plano(f16, C_), plano(f17, G), plano(f18, G), plano(f19, G), plano(f20, C_), plano(f21, C_), plano(f22, C_)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(at(9, .5), .4, .03, 700, 200); note(at(10, .3), .15, .05, 160, 80, 8); note(at(14, .1), 1.2, .02, 120, 420, 1)
    for i, v in ((15, .03), (17, .05)): note(at(i, .02), .25, v, 0, decay=6, noise=8)
    note(at(17, .03), .15, .05, 500, 1200); note(at(19, .1), .7, .018, 300, 1100)
    for a, v in ((.3, .05), (.45, .03), (.56, .02)): note(at(21, a), .08, v, 1800, 1500, 8)
