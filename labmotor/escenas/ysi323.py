# Escena: el picante quema dos veces. La apuesta (0-2, 9-13) · la mentira (3-8) · el viaje (14-18) · el baño (19-21)
from base import *
from piezas import *
TX = {'es': dict(hook='¿Cómo que DOS?', frio='21 °C', alarma='Alarma de calor', msg='¡INCENDIO!', agua='Agua', leche='Leche', gana='10 €', ult='Última puerta', mismas='Las mismas', prisa='¡RÁPIDO!')}[LANG]
P_ = AMIGO

def chile(x, y, s, a=0., cara=None):
    pts = [(x + s * p * cos(a) - s * q * sin(a), y + s * p * sin(a) + s * q * cos(a)) for p, q in [(-60, -30), (-20, -40), (40, -20), (96, 30), (30, 24), (-30, 26), (-64, 6)]]
    body(pts, '#e0392f', K, 5 * s); x0, y0 = x - s * 62 * cos(a) + s * 12 * sin(a), y - s * 62 * sin(a) - s * 12 * cos(a); tube([(x0, y0), (x0 - 24 * s * cos(a - .5), y0 - 24 * s * sin(a - .5))], VERDE, 12 * s, 3 * s)
    if cara:
        for k in (-1, 1): dot(x - 10 * s + k * 14 * s, y - 8 * s, 6 * s, W_, 2 * s); dot(x - 10 * s + k * 14 * s, y - 7 * s, 3 * s, K)
        curve((x - 24 * s, y + 6 * s), (x - 10 * s, y + 18 * s), (x + 6 * s, y + 6 * s), K, 4 * s)
def bote(x, y, s): rect(x - 34 * s, y - 60 * s, 68 * s, 150 * s, '#e0392f', 14 * s, 5 * s); rect(x - 14 * s, y - 110 * s, 28 * s, 54 * s, '#e0392f', 4, 5 * s); rect(x - 20 * s, y - 132 * s, 40 * s, 26 * s, VERDE, 5, 4 * s); rect(x - 34 * s, y - 20 * s, 68 * s, 66 * s, '#fff1c9', 2, 4 * s); chile(x + 2 * s, y + 12 * s, .32 * s)
def fuego(x, y, s, t):
    for c, r in (('#ff5a2f', 1), ('#ffb02e', .66), ('#fff1a8', .34)):
        body([(x - 44 * s * r, y), (x - 50 * s * r, y - 40 * s * r), (x - 18 * s * r, y - 70 * s * r + 8 * sin(t * 13)), (x + 4 * s * r + 9 * sin(t * 9), y - 130 * s * r), (x + 26 * s * r, y - 66 * s * r), (x + 50 * s * r, y - 44 * s * r + 8 * cos(t * 11)), (x + 42 * s * r, y)], c, K if r == 1 else c, 4 * s)
def f0(t, u):
    gente(240, 440, 1.7, t, piel='#ff7a5c', scare=1); fuego(240, 640, 0.01, t)
    for k in range(3): fuego(290 + 62 * k, 545 - 10 * k, .5 + .3 * k, t + k)
    bote(440, 700, 1.0)
def f1(t, u): gente(390, 400, 1.1, t, smile=1, look=-.5, **P_); gente(130, 600, 1.0, t, scare=.7, look=.5); movil(280, 470, 1.0, t)
def f2(t, u): 
    gente(270, 420, 2.1, t, piel='#ff7a5c', scare=1, eyes=.4 + .6 * (sin(t * 9) > 0)); fuego(270, 560 + 10, .8, t)
def f3(t, u):
    bote(270, 520, 2.0); x = 270; rect(x - 13, 170, 26, 240, W_, 12, 5); dot(x, 420, 22, '#4f9fd0', 4); rect(x - 5, 360, 10, 60, '#4f9fd0', 2); stag(*screen(420, 250), TX['frio'], '#8fd3ff', 34)
def lengua(t, brillo=0): body([(-60, 520), (90, 440), (270, 420), (450, 440), (600, 520), (600, 1000), (-60, 1000)], '#ff7d86', K, 7); [dot(40 + 62 * k, 560 + 40 * (k % 2), 14, '#ff9fa8', 3, '#d85a66') for k in range(8)]
def f4(t, u):
    lengua(t); 
    if u < .33: fuego(270, 440, 1.2, t); line([(150, 260), (390, 460)], ROJO, 18); line([(390, 260), (150, 460)], ROJO, 18)
    else: chile(270, 350, 1.6, .1, cara=1)
def caja(x, y, s, t, on): rect(x - 70 * s, y, 140 * s, 130 * s, '#39406b', 12 * s, 5 * s); sirena(x, y - 34 * s, 1.1 * s, t, on); dot(x, y + 56 * s, 17 * s, K); poly([(x - 9 * s, y + 60 * s), (x + 9 * s, y + 60 * s), (x + 14 * s, y + 104 * s), (x - 14 * s, y + 104 * s)], K)
def f5(t, u):
    lengua(t); [caja(110 + 160 * k, 400, .8, t + k, 1) for k in range(3)]; rect(150, 210, 240, 60, W_, 30, 5); oval(270, 212, 120, 22, '#f0a64a', 4)
    for k in range(3): curve((210 + 60 * k, 186), (226 + 60 * k + 8 * sin(t * 4), 160), (210 + 60 * k, 136), W_, 6)
def f6(t, u):
    lengua(t); q = e(u / .5); caja(330, 400, 1.35, t, u > .5); x = lerp(60, 330 - 40, q); chile(x - 60, 476, .9, 0, cara=1); line([(x - 0, 476), (x + 30, 476)], '#e0392f', 14)
    if u < .5: tag(330, 620, TX['alarma'], Y, 24)
def f7(t, u):
    gente(270, 520, 1.3, t, scare=1); celula(270, 250, 88, t, ROSA, 'susto'); sirena(420, 230, 1.1, t); bocadillo(200, 380, TX['msg'], 30, (0, -1))
    bolt((250, 440), (262, 340), t, Y, 5)
def f8(t, u): 
    celula(140, 270, 80, t, ROSA, 'enfado'); tube(smooth([(210, 290), (300, 300), (330, 380)], closed=False), '#d7433f', 34, 5); gente(330, 560, 1.3, t, scare=.7)
    for k in range(9): ph = (t * 1.2 + k / 9) % 1; gota(330 + 40 * sin(k * 2), 390 + 160 * ph, 12)
def f9(t, u):
    gente(270, 440, 2.1, t, piel='#ff8a6c', grimace=.8)
    for k in (-1, 1): gota(270 + k * 80, 480 + 130 * ((t * .8 + .3 * k) % 1), 13); gota(270 + k * 120, 300 + 60 * ((t * .6 + .2 * k) % 1), 9)
    for k in (-1, 1): tube([(262 + k * 9, 486), (262 + k * 9, 506 + 16 * abs(sin(t * 2)))], '#c9e07a', 10, 2)
def vaso(x, y, s, c): poly([(x - 50 * s, y - 80 * s), (x + 50 * s, y - 80 * s), (x + 38 * s, y + 80 * s), (x - 38 * s, y + 80 * s)], col('#dff3ff', .55), 5 * s); poly([(x - 45 * s, y - 46 * s), (x + 45 * s, y - 46 * s), (x + 36 * s, y + 76 * s), (x - 36 * s, y + 76 * s)], c, 0)
def f10(t, u):
    lengua(t); vaso(420, 250, 1.0, '#8fd3ff'); tag(420, 370, TX['agua'], '#8fd3ff', 26); rect(-60, 400, 700, 60, col('#8fd3ff', .6), 0)
    for k in range(6): x = (k * 100 + t * 130) % 640 - 50; dot(x, 432 + 8 * sin(t * 5 + k), 21, '#ff7a2f', 4); fuego(x, 420, .3, t + k)
def f11(t, u):
    lengua(t); vaso(420, 250, 1.0, '#ffffff'); tag(420, 370, TX['leche'], W_, 26); x = lerp(60, 200, e(u))
    for k in range(4): a = (x + 80 * k, 450 + 10 * sin(t * 4 + k)); celula(*a, 46, t, '#ffffff', 'normal', k); dot(a[0], a[1] - 28, 13, '#ff7a2f', 3)
def f12(t, u):
    q = perfil(330, 330, 1.05, t, boca=.3, tapa=1); P = [q['boca'], q['cruce'], q['eso'], (q['eso'][0] + 4, 900)]
    for k in range(3): dot(*camino(P, min(1, e(u) * 1.0 + .06 * k)), 19, '#ff7a2f', 4)
    arrow((90, 560), (90, 760), Y, 12)
def f13(t, u):
    gente(170, 470, 1.2, t, smile=1); rect(30, 210, 130, 70, VERDE, 6, 5); stxt(*screen(95, 245), TX['gana'], 32, K, 0); gente(400, 480, 1.15, t, grimace=.5, **P_); movil(300, 640, .7, t, rec=False)
def f14(t, u):
    estomago(290, 440, 1.65, .7, t=t); r = 1 - e(u / .7)
    if r > .05: rect(200, 440, 90 * r, 50 * r, '#c9763a', 20, 4); rect(320, 470, 80 * r, 44 * r, '#e9c98a', 14, 4)
    chile(290, 470, .85, .2 * sin(t * 2), cara=1); zzz(420, 250, t)
def f15(t, u):
    p = intestino(270, 440, 1.3); q = camino(p, 1 - e(u) * .75); chile(*q, .62, t * 6, cara=1); stag(270, 170, TX['prisa'], ROJO, 34)
    for k in range(3): dot(*camino(p, clamp(1 - e(u) * .75 + .05 * (k + 1))), 8, col('#ff7a2f', .7))
def puertaf(t, on):
    for k in range(2): body([(270 + (-1) ** k * x, y) for x, y in [(0, 560), (120, 540), (330, 500), (330, 900), (120, 800), (20, 700)]], '#d9737a', K, 6)
    rect(150, 600, 240, 34, '#8f5830', 8, 6)
    [caja(120 + 150 * k, 430, .75, t + k, on) for k in range(3)]
def f16(t, u): puertaf(t, 0); chile(270, lerp(120, 330, e(u)), 1.0, 1.2, cara=1); tag(270, 690, TX['ult'], Y, 26)
def f17(t, u):
    rect(-60, 480, 700, 24, '#39406b', 0, 5); [caja(120 + 150 * k, 240, .95, t + k, 0) for k in range(3)]; body([(-60, 420), (270, 372), (600, 420), (600, 474), (-60, 474)], '#ff7d86', K, 6)
    [caja(120 + 150 * k, 600, .95, t + k, u > .5) for k in range(3)]; rect(-60, 740, 700, 200, '#d9737a', 0, 6)
def f18(t, u):
    s = 1 if sin(t * 9) > 0 else 0; [caja(120 + 150 * k, 430, .95, t + k, 1) for k in range(3)]; chile(140, 270, .8, 0, cara=1); fuego(400, 330, .9, t); stxt(*screen(275, 280), '=', 80, Y, 4); rect(-60, 552, 700, 400, '#d9737a', 0, 6); stag(270, 690, TX['mismas'], ROJO, 34)
def bano(t): rect(330, 430, 220, 60, W_, 20, 6); rect(400, 490, 80, 300, '#e6e0d0', 6, 5); tube([(470, 430), (470, 380), (430, 380), (430, 398)], '#b9c2cc', 16, 4)
def f19(t, u): bano(t); gente(210, 470, 1.25, t, piel='#ff8a6c', scare=.8, reachL=None, shake=1); sirena(210, 720, .8, t)
def f20(t, u): gente(270, 440, 2.1, t, piel='#ff6a52', grimace=1, eyes=0 if u > .3 else .5); gota(410, 330 + 60 * u, 12); rect(236, 530, 70, 26, W_, 6, 4); [line([(248 + 14 * k, 532), (248 + 14 * k, 554)], K, 3) for k in range(4)]
def f21(t, u):
    rect(60, 100, 420, 560, '#a86b3c', 8, 7); rect(110, 150, 320, 190, '#8f5830', 6, 4); rect(110, 390, 320, 210, '#8f5830', 6, 4); rect(-60, 660, 700, 40, '#15121f', 0, 5); rect(-60, 700, 700, 300, '#d8e4e8', 0, 5)
    for k in range(6): line([(100 * k - 20, 700), (130 * k - 90, 960)], '#a9bcc4', 4)
    y = lerp(640, 742, e(u / .7)); rect(200, y - 70, 150, 92, '#1b2743', 14, 5); dot(275, y - 26, 20, '#0d1220', 4, '#8fd3ff'); dot(326, y - 48, 9, ROJO if sin(t * 6) > -.4 else '#5b2a34')
    rect(-60, 640, 700, 24, '#a86b3c', 0, 5) if 0 else None

S_ = '46-interior-sangre'; C_ = '11-comedor'
PLANOS = [plano(f0, C_, .1, (260, 480, 1.0), (260, 460, 1.12)), plano(f1, C_), plano(f2, C_, .2), plano(f3, C_, .3, (270, 460, 1.0), (270, 420, 1.2)), plano(f4, S_, .1), plano(f5, S_, .1), plano(f6, S_, .1, (270, 480, 1.0), (300, 470, 1.2)), plano(f7, S_, .1),
          plano(f8, S_, .1), plano(f9, C_, .2), plano(f10, S_, .1), plano(f11, S_, .1), plano(f12, S_, .1), plano(f13, C_), plano(f14, '48-interior-estomago', 0), plano(f15, '247-interior-intestino', 0), plano(f16, '247-interior-intestino', 0),
          plano(f17, '247-interior-intestino', 0), plano(f18, '247-interior-intestino', 0), plano(f19, '07-bano'), plano(f20, '07-bano', .2), plano(f21, '07-bano', .2, (270, 480, 1.0), (275, 640, 1.5))]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(at(0, .1), 1.0, .014, 0, decay=2, noise=12); note(at(6, .5), .12, .05, 900)
    for i in (6, 7, 17, 18):
        for k in range(3): note(at(i, .55 + .13 * k), .16, .02, 880 if k % 2 else 660, decay=1)
    note(at(12, .1), .8, .016, 600, 200); note(at(15, .1), 1.0, .016, 300, 800, 2); note(at(16, .1), .7, .016, 500, 180)
    note(at(21, .75), .1, .04, 1500); note(at(21, .82), .12, .04, 1900)
