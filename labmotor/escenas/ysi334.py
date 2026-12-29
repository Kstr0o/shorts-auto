# Escena: los carros del súper y el vecino. Calle y aparcamiento, el cable enterrado (15-20) y la rueda que frena (21-25)
from base import *
from piezas import *
TX = {'en': dict(hook="HEY! THAT'S MINE!", n='#9', cost='$200', sign='CARTS STAY HERE', deal='$0.25? DEAL.', edge='THE EDGE', basket='Just a basket', wire='Wire', feet='2 feet', ant='Antenna', bat='Battery', brk='Brake', quiet='...', hear='!!', please='Please?')}[LANG]
VEC = dict(pelo='#5a3a22', piel='#f0b48c', coat='#d7703f')

def calle(t, y=690): pass
def yo_t(x, y, m, t, **k): return gente(x, y, m, t, coat='#2f8f5f', **k)
def f0(t, u): 
    [carrito(420 - 10 * k, 420 - 34 * k, .42, 0, 0, 0) for k in range(4)]; x = 230 + 14 * sin(t * 2); gente(x - 130, 510, 1.15, t, smile=1, look=.6, step=.7, reachL=None, **VEC); carrito(x + 110, 760, 1.35, t); stag(430, 250, TX['n'], Y, 34)
def f1(t, u): gente(170, 480, 1.35, t, smile=1, eyes=0 if u < .3 else 1, step=.5, **VEC); carrito(390, 750, 1.2, t); [curve((330 + 40 * k, 250), (346 + 40 * k, 230), (346 + 40 * k, 200), Y, 6) for k in range(3)]
def f2(t, u): 
    n = int(9 * e(u / .7)) + 0
    for k in range(9): (carrito(100 + 165 * (k % 3), 430 + 140 * (k // 3), .75, 0, 0, 0), None) if k <= n else None
    stag(270, 210, TX['cost'], VERDE, 40)
def poste(x, y, s): rect(x - 9, y, 18, 330, '#8b93a8', 4, 4); cartel(x, y, 380, 100, s, 34)
def f3(t, u): poste(270, 330, TX['sign']); yo_t(270, 640, .8, t, smile=1)
def f4(t, u): poste(200, 280, TX['sign']); [rect(80 + 90 * k, 330, 66, 90, ['#c98556', '#7cd992', '#9db0ea'][k], 8, 5) for k in range(3)]; gente(420, 500, 1.0, t, smile=1, **VEC); carrito(330, 780, 1.0, 0, 1, 0)
def f5(t, u): [carrito(120 + 70 * k, 700 - 6 * k, 1.05, 0, 0, 0) for k in range(4)]; [curve((60 + 70 * k, 570), (100 + 70 * k, 620), (130 + 70 * k, 565), GOLD, 9) for k in range(4)]; moneda(270, 300 + 90 * e(u / .5), 62, '#c9ced8'); yo_t(440, 330, .8, t, smile=1)
def f6(t, u): gente(270, 500, 1.6, t, smile=1, look=.3 * sin(t * 3), **VEC); moneda(110, 270, 50); carrito(420, 330, .8, 0, 0, 0); stxt(*screen(230, 270), '<', 60, Y, 4); stag(270, 740, TX['deal'], VERDE, 34) if u > .5 else None
def postes(t, n=5): [(rect(60 + 95 * k, 430, 34, 270, '#ffcf55', 8, 6), [rect(60 + 95 * k, 460 + 70 * j, 34, 28, K, 0) for j in range(3)]) for k in range(n)]
def f7(t, u): carrito(270, 640, 1.3, 0, 1, 0); postes(t); golpe(400, 520, 40, t, ROJO)
def f8(t, u): gente(150, 420, .9, t, scare=.4, **PAPA); gente(390, 420, .9, t, grimace=.6, **MAMA); postes(t); coche(270, 330, .45, 0, rueda=0)
def f9(t, u): a = gente(200, 420, 1.35, t, look=.9, grimace=.3, step=.4, **ABUELA); oval(300, 690, 150, 86, '#2f8f4a', 7); [curve((200 + 50 * k, 620), (190 + 52 * k, 690), (200 + 50 * k, 760), '#1d5f33', 11) for k in range(5)]; [line([(60 + 20 * k, 750), (120 + 10 * k, 750)], W_, 6) for k in range(2)]
def f10(t, u): yo_t(270, 430, 1.4, t, grimace=.4, eyes=.5); [tube([(90 + 110 * k, 760), (180 + 100 * k, 640 - 30 * k)], '#ffcf55', 32, 5) for k in range(3)]
def mapa(t, on=0, borde=1):
    rect(60, 170, 420, 540, '#5a6178', 20, 6); [line([(130 + 70 * k, 420), (130 + 70 * k, 540)], W_, 6) for k in range(5)]; rect(150, 200, 240, 130, '#c2394a', 8, 6); cartel(270, 250, 170, 50, 'MARKET', 26); [coche(165 + 70 * k, 520, .2, 0, ['#4f7fd8', '#e9b949', '#7cd992'][k % 3], 0) for k in range(4)]
    if borde: line([(60, 170), (480, 170), (480, 710), (60, 710), (60, 170)], ROJO if not on else Y, 12)
def f11(t, u): mapa(t, 0, int(t * 5) % 2 == 0); stag(270, 760, TX['edge'], ROJO, 32)
def f12(t, u): carrito(270, 620, 2.0, 0, 0, 0); stxt(*screen(270, 220), '?', 90, Y, 4); tag(270, 700, TX['basket'], W_, 28)
def f13(t, u): yo_t(180, 430, 1.2, t, look=.6); carrito(390, 760, 1.2, 0, 0, 0); bocadillo(360, 330, '...', 40, (-1, 0))
def f14(t, u):
    mapa(t, 0, 0); q = e(u / .85) * 4; P = [(60, 170), (480, 170), (480, 710), (60, 710), (60, 170)]; n = int(q); L = P[:n + 1] + ([mix(P[n], P[n + 1], q - n)] if n < 4 else []); line(L, Y, 13) if len(L) > 1 else None; yo_t(L[-1][0], L[-1][1] - 60, .36, t)
def suelo(t, sig=1):
    rect(-60, 560, 700, 440, '#7a5a3e', 0); rect(-60, 560, 700, 60, '#5a6178', 0, 6); rect(258, 560, 24, 80, '#23253a', 0); dot(270, 650, 20, '#d98a3a', 6)
    if sig:
        for k in range(3): r = 60 + 50 * ((t * 1.2 + k / 3) % 1) * 2; line([(270 + r * cos(a), 650 + r * sin(a)) for a in [pi + pi * j / 16 for j in range(17)]], col(A, .9 * (1 - (r - 60) / 110)), 7)
def f15(t, u): suelo(t); tag(270, 730, TX['wire'], '#d98a3a', 26); arrow((420, 540), (420, 440), A, 9); arrow((420, 440), (420, 540), A, 9); tag(420, 390, TX['feet'], A, 24)
def f16(t, u):
    suelo(t); x = 150 - 20 * sin(t * 3); body([(x - 70, 440), (x + 60, 430), (x + 66, 500), (x - 70, 506)], '#b98a5a', K, 6); dot(x + 82, 400, 42, '#b98a5a', 5); body([(x + 60, 370), (x + 44, 376), (x + 44, 430), (x + 62, 420)], '#7a5434', K, 4); [tube([(x + a, 500), (x + a, 548)], '#b98a5a', 18, 4) for a in (-56, -30, 26, 50)]; dot(x + 96, 392, 6, K); dot(x + 122, 404, 8, K); line([(x + 52, 440), (x + 100, 444)], ROJO, 10)
    [rect(390 + 40 * k, 400, 20, 160, W_, 6, 4) for k in range(4)]
def f17(t, u): carrito(270, 640, 1.7, 0, 0, 0); q = e(u / .6); oval(270 + 136, lerp(300, 610, q), 70, 20, None, 16, ROJO); dot(406, lerp(330, 640, q), 15, GOLD, 4)
def rueda(t, on=0, shell=0., giro=1.):
    dot(270, 450, 200, '#2a2c3d', 9); dot(270, 450, 150, '#4a5170', 6); a = t * 2 * giro
    R = lambda r, b: (270 + r * cos(b + a), 450 + r * sin(b + a))
    q = R(86, 0); line([q, (q[0], q[1] - 46)], A, 9); [dot(q[0], q[1] - 46, 14 + 12 * k, None, 4, col(A, .9 - .3 * k)) for k in range(3)] if on else dot(q[0], q[1] - 46, 9, A, 3)
    q2 = R(86, 2.1); rect(q2[0] - 26, q2[1] - 18, 52, 36, VERDE, 5, 5); q3 = R(86, 4.2); rect(q3[0] - 24, q3[1] - 24, 48, 48, ROJO, 8, 5); dot(270, 450, 26, '#c7ccd6', 6)
    if shell: body([(270 + (226 * cos(b)), 450 + 226 * sin(b) + 0) for b in [pi * .5 + (k - 6) / 6 * 1.45 * shell for k in range(13)]] + [(270 + (196 * cos(b)), 450 + 196 * sin(b)) for b in [pi * .5 + (6 - k) / 6 * 1.45 * shell for k in range(13)]], Y, K, 7)
    return q, q2, q3
def f18(t, u): 
    q, w, r = rueda(0, 1, giro=0); tag(q[0], q[1], TX['ant'], A, 24, dx=70, dy=-110); tag(w[0], w[1], TX['bat'], VERDE, 24, dx=-60, dy=50); tag(r[0], r[1], TX['brk'], ROJO, 24, dx=-40, dy=-60)
def f19(t, u): rueda(t, 0, giro=2.4); line([(-60, 654), (600, 654)], K, 9); [line([((k * 130 - t * 300) % 660 - 60, 690), ((k * 130 - t * 300) % 660 + 0, 690)], W_, 8) for k in range(5)]; stxt(*screen(430, 220), TX['quiet'], 60, W_, 4)
def f20(t, u): x = lerp(130, 300, u); gente(x - 110, 520, 1.0, t, smile=1, step=.8, look=.6, **VEC); carrito(x + 70, 760, 1.15, t); line([(470, 640), (500, 800)], Y, 12); stxt(*screen(x - 30, 380 + 8 * sin(t * 5)), '♪', 50, Y, 3)
def f21(t, u): suelo(t); x = lerp(60, 270, e(u / .5)); dot(x, 470, 90, '#2a2c3d', 8); dot(x, 470, 40, '#c7ccd6', 5); [stxt(*screen(400, 330), TX['hear'], 90, Y, 5)] if u > .5 else None
def f22(t, u): q = e((u - .1) / .15); rueda(1, 1, q, 0); line([(-60, 682), (600, 682)], K, 9); golpe(440, 640, 50 * (.12 < u < .5), t)
def f23(t, u): 
    q = e((u - .3) / .25); carrito(340, 760, 1.3, 0, 1, 0, zapato=1); line([(440, 640), (470, 800)], Y, 12); gente(lerp(110, 250, q), lerp(520, 470, q), 1.1, t, tilt=.9 * q, scare=q, step=.6 * (1 - q), **VEC); golpe(330, 520, 60 * (q > .8), t)
def f24(t, u): 
    k = min(2, int(u * 3)); a = 8 * sin(t * 24) if k < 2 else 0; carrito(350 + a, 760, 1.25, 0, 1, 0, zapato=1); gente([130, 170, 150][k], 510, 1.15, t, look=.7, grimace=.8 if k < 2 else 0, smile=k == 2, lap=k == 2, shake=k == 1, **VEC); bocadillo(300, 330, TX['please'], 30, (-1, 1)) if k == 2 else None
def f25(t, u): puerta(40, 180, 460, 560, 0, '#3a6f86'); yo_t(270, 440, 1.45, t, smile=1); rect(330, 560, 60, 54, W_, 8, 5); humo(360, 556, 16, t, 3, '#ffffff', 90)
def casa(x, y, s): rect(x - 70 * s, y - 90 * s, 140 * s, 90 * s, '#f1dfb0', 3, 5); poly([(x - 90 * s, y - 88 * s), (x, y - 160 * s), (x + 90 * s, y - 88 * s)], '#c2394a', 5); rect(x - 18 * s, y - 50 * s, 36 * s, 50 * s, '#8a5a34', 2, 4)
def f26(t, u): casa(440, 400, .8); [carrito(350 + 40 * k, 430, .3, 0, 0, 0) for k in range(4)]; gente(170, 510, 1.2, t, look=-.6 if u < .45 else .9, down=.4 if u < .45 else -.3, **VEC); carrito(330, 780, .9, 0, 1, 0, zapato=1)
def f27(t, u): casa(450, 380, .8); carrito(270, 380, 1.4, 0, 1, 0, zapato=1); gente(250 + 40 * u, 520, 1.25, t, grimace=.5, scare=1, step=1, **VEC)

A1 = '17-calle-dia'; A2 = '139-aparcamiento-subterraneo'; S_ = '21-supermercado'; T_ = '55-bajo-tierra'
PLANOS = [plano(f0, A1, 0, (270, 480, 1.0), (270, 500, 1.12)), plano(f1, A1), plano(f2, '79-jardin-casa'), plano(f3, S_, .1), plano(f4, S_, .1), plano(f5, S_), plano(f6, S_, .1), plano(f7, S_), plano(f8, S_), plano(f9, '174-calle-verano'), plano(f10, S_),
          plano(f11), plano(f12, S_, .3), plano(f13, S_), plano(f14), plano(f15, '174-calle-verano', .2), plano(f16, '79-jardin-casa', .2), plano(f17, S_, .3), plano(f18, '57-dentro-maquina', .1), plano(f19, '57-dentro-maquina', .1), plano(f20, '174-calle-verano'),
          plano(f21, '174-calle-verano', .2), plano(f22, '57-dentro-maquina', .1), plano(f23, '174-calle-verano'), plano(f24, '174-calle-verano'), plano(f25, S_, .1), plano(f26, '174-calle-verano'), plano(f27, '174-calle-verano')]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    for k in range(6): note(at(0, .1 + .14 * k), .05, .03, 1700 + 200 * (k % 3), decay=9)
    note(at(5, .5), .12, .05, 1900, 1500, 8); note(at(7, .2), .2, .05, 300, 120, 8); note(at(14, .05), 1.2, .012, 0, decay=1, noise=12)
    note(at(15, .1), 1.2, .02, 130, decay=1); note(at(20, .2), .7, .014, 900, 1300, 1); note(at(22, .1), .15, .08, 500, 120, 8); note(at(23, .5), .3, .06, 120, 60)
