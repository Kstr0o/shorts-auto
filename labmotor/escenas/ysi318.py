# Escena: el ojo morado de un golpe en la frente. Espejo (0-1) · el golpe (2-3) · corte del chichón (4-9) · hielo y noche (10-11)
# · la sangre baja por la cara (12-16) · colores (17-18) · clase (19-21)
from base import *
from piezas import *
TX = {'es': dict(hook='¡Pero si fue la FRENTE!', clase=['¿Quién ha sido?', '¿Te has pegado?', '¿Con quién?'], hueso='Hueso', piel='Piel', dia=['Día 2', 'Día 6', 'Día 9'])}[LANG]

def ojo(m, x, y, c='#6a3d8f', o=.8):
    oval(x + 37 * m, y + 6 * m, 29 * m, 30 * m, '#f0a27c'); dot(x + 37 * m, y + 8 * m, 36 * m, col(c, o * .45)); oval(x + 37 * m, y + 12 * m, 31 * m, 27 * m, col(c, o))
    line([(x + 14 * m, y + 8 * m), (x + 60 * m, y + 6 * m)], K, 4 * m); curve((x + 16 * m, y + 22 * m), (x + 37 * m, y + 32 * m), (x + 58 * m, y + 21 * m), '#3f2359', 3 * m)
def chichon(m, x, y, r): dot(x + 26 * m, y - 34 * m, r * m, '#ef6f5c', 3 * m); dot(x + 21 * m, y - 40 * m, r * .3 * m, '#ffc2ae')

def espejo(t, u, senala=1):
    rect(48, 150, 444, 610, '#c9d6e8', 40, 10); rect(66, 168, 408, 574, '#3d6c86', 30, 0)
    gente(270, 430, 1.75, t, scare=.35, reachL=(258, 372) if senala else None, reach=1, coat='#259b9e')
    ojo(1.75, 270, 430)
def f0(t, u): espejo(t, u)
def f1(t, u):
    espejo(t, u, 0); arrow((452, 330), (372, 425), Y, 9); stxt(*screen(438, 296), '?', 66, Y, 4)
def armario(ab):
    rect(300, 110, 230, 330, '#8a5a34', 6, 5); rect(312, 122, 206, 306, '#2a1c26', 0)
    for k in range(3): rect(324 + 62 * k, 330, 46, 90, ['#d7553f', '#e9b949', '#259b9e'][k], 6, 3)
    poly([(300, 118), (300 - 120 * ab, 150), (300 - 120 * ab, 462), (300, 430)], '#b87a48', 5); dot(300 - 104 * ab, 310, 9, GOLD, 3)
def f2(t, u):
    armario(1); y = lerp(720, 560, e(u / .45)); hit = u > .45
    gente(180, y, 1.1, t, scare=1 if hit else 0, eyes=.2 if hit else 1)
    if hit: golpe(208, 492, 74 * (1 + .1 * sin(t * 20)), t)
def f3(t, u):
    gente(270, 470, 1.9, t, scare=.5, reachL=(262, 330), reach=1); chichon(1.9, 270, 470, 8 + 20 * e(u))
def pierna(t, u):
    tube([(270, 60), (262, 420), (276, 900)], SKIN, 210, 6); oval(262, 300, 86, 40, col('#c96f45', .4))
    oval(270, 540, 80 * e(u / .4), 54 * e(u / .4), '#7a4b96'); oval(282, 546, 48 * e(u / .4), 30 * e(u / .4), '#5a2f7a'); golpe(392, 500, 40 * (u < .3), t)
def corte(sangre, bulto, t, flecha=0):
    pts = [(-40, 430)] + [(x, 430 - 170 * bulto * math.exp(-((x - 270) / 110) ** 2) + 3 * sin(x)) for x in range(0, 541, 20)] + [(580, 430)]
    poly(pts + [(580, 560), (-40, 560)], '#f2a57f'); line(pts, K, 7)
    if sangre: body([(270 - 170 * sangre, 545), (270 - 60, 545 - 150 * bulto * sangre - 10), (270, 540 - 190 * bulto * sangre - 14), (330, 545 - 150 * bulto * sangre - 10), (270 + 170 * sangre, 545), (270, 556)], SANGRE, '#8d1f2c', 4)
    rect(-40, 556, 640, 150, HUESO, 0, 6)
    for k in range(9): dot(20 + 64 * k, 610 + 24 * (k % 2), 9, '#cdbb8f')
    rect(-40, 700, 640, 320, '#d987a0', 0, 6)
def f5(t, u):
    corte(0, 0, t); tag(110, 490, TX['piel'], '#ffc79c', dx=0); tag(400, 632, TX['hueso'], HUESO); arrow((270, 200 + 60 * u), (270, 400), Y, 9)
def f6(t, u):
    corte(.15 + .3 * u, .1, t)
    for k in range(6):
        x = 130 + 56 * k; line([(x, 540), (x + 20, 500 - 10 * (k % 2))], '#a02f3d', 8); gota(x + 22, 520 + 26 * ((t * 1.4 + k * .3) % 1), 8, SANGRE)
def f7(t, u):
    corte(.6, .15, t)
    for k in range(4):
        b = abs(sin(t * 6 + k)); x = 150 + 80 * k; arrow((x, 480), (x, 520 + 26 * b), W_, 6)
    golpe(270, 566, 34 + 10 * abs(sin(t * 6)), t)
def f8(t, u):
    corte(1, .2 + .8 * e(u / .7), t)
    for k in (-1, 0, 1): arrow((270 + 60 * k, 470 - 40 * u), (270 + 80 * k, 400 - 150 * u), Y, 8)
def f9(t, u):
    s = e(u / .5); m = 1.8; gente(270, 500, m, t, scare=.6)
    x, y = 270 + 26 * m, 500 - 40 * m; poly([(x - 34, y + 6), (x + 34, y + 6), (x + 26, y - 150 * s)], '#ef6f5c', 6)
    for k in range(3): line([(x - 24 + 5 * k, y - 34 * k * s - 14), (x + 28 - 3 * k, y - 40 * k * s - 20)], '#a83f38', 5)
def f10(t, u):
    gente(270, 500, 1.7, t, smile=1, reachL=(296, 420), reach=1, eyes=.4 if u > .6 else 1); chichon(1.7, 270, 500, 22 - 14 * e(u))
    rect(252, 352, 104, 74, '#a9dcf5', 18, 5); rect(268, 366, 30, 24, W_, 6); rect(310, 384, 30, 24, W_, 6)
def cara_sangre(t, y0, o=1, ojos=1, abajo=0):
    m = 2.3; gente(270, 470, m, t, eyes=ojos); x, y = 270 + 34 * m, 470 - 40 * m
    q = lerp(y, 470 - 2 * m, y0)
    body([(x - 40, y - 12), (x, y - 22), (x + 40, y - 12), (x + 46, q), (x + 24, q + 34), (x, q + 42), (x - 26, q + 34), (x - 46, q)], col(SANGRE, .72 * o), col('#8d1f2c', o), 4)
    return x, q
def f11(t, u): cara_sangre(t, .12, 1, 0); zzz(430, 230, t)
def f12(t, u):
    a = 1 - e(u / .6)
    gente(230, lerp(430, 520, a), 1.05, t, eyes=e(u / .4)); chichon(1.05, 230, lerp(430, 520, a), 10); rect(60, 640, 420, 190, '#5b7fc0', 30, 5)
    arrow((440, 620), (440, 330), Y, 10)
def f13(t, u):
    x, q = cara_sangre(t, .15 + .25 * u); arrow((455, 330), (455, 330 + 220 * e(u)), Y, 10)
def f14(t, u):
    if u < .5: rect(40, 620, 460, 40, '#a86b3c', 8, 5); gente(270, 430, 1.25, t, smile=1); rect(330, 566, 60, 56, W_, 8, 4)
    else: rect(40, 640, 460, 40, '#c99a5b', 8, 5); gente(270, 450, 1.25, t); rect(200, 610, 140, 30, W_, 4, 4)
    m, y = 1.25, 430 if u < .5 else 450; body([(300, y - 50), (330, y - 50), (336, y - 38 + 40 * u), (314, y - 26 + 40 * u), (294, y - 38 + 40 * u)], col(SANGRE, .8), '#8d1f2c', 3)
def f15(t, u):
    x, q = cara_sangre(t, .45 + .55 * e(u / .8)); ring(x + 8, 484, 88, t)
def f16(t, u): gente(270, 470, 2.3, t); ojo(2.3, 270, 470, '#6a3d8f', .85)
CO = ['#6a3d8f', '#4f8f5a', '#d8b93c']
def f17(t, u):
    k = min(2, int(u * 3)); gente(270, 470, 2.3, t); ojo(2.3, 270, 470, CO[k], .8)
    for j in range(k + 1): dot(130 + 140 * j, 700, 38, CO[j], 5); stxt(*screen(130 + 140 * j, 762), TX['dia'][j], 24, W_, 3)
def f18(t, u):
    body([(90, 250), (450, 230), (470, 640), (80, 650)], '#f2a57f', K, 6)
    for k in range(3):
        a = t * .9 + k * 2.1; celula(270 + 120 * cos(a), 440 + 110 * sin(a), 52, t, ['#d9d3f5', '#cfeede', '#f6eab8'][k], 'esfuerzo', k); dot(270 + 178 * cos(a), 440 + 165 * sin(a), 22, CO[k], 4)
    dot(270, 440, 44, SANGRE, 5)
def f19(t, u):
    gente(270, 560, 1.0, t); ojo(1.0, 270, 560)
    for k, (x, y, q) in enumerate([(90, 470, AMIGO), (450, 470, HERMANO), (110, 700, MAMA)]): gente(x, y, .72, t, look=.8 if x < 270 else -.8, scare=.3, **q)
    k = min(2, int(u * 3)); bocadillo([170, 380, 200][k], [350, 340, 590][k], TX['clase'][k], 27)
def f20(t, u): gente(270, 470, 1.9, t, look=.6 * sin(t * 2)); ojo(1.9, 270, 470)
def f21(t, u):
    armario(.55); dot(380, 200, 15, W_); dot(450, 200, 15, W_); curve((375, 250), (415, 290), (455, 250), W_, 9)
    gente(170, 520, 1.1, t, reachL=(60, 470), reach=1, look=.8); ojo(1.1, 170, 520); arrow((262, 470), (330, 330), Y, 8)

B, C, D = '07-bano', '22-aula', '256-capilares'
PLANOS = [plano(f0, B, 0, (270, 440, 1.0), (270, 430, 1.1)), plano(f1, B, 0, (300, 430, 1.15), (320, 430, 1.35)), plano(f2, '05-cocina'), plano(f3, '05-cocina', .25),
          plano(pierna, '29-parque-dia', .3), plano(f5, D, .1), plano(f6, D, .1, (270, 500, 1.2), (270, 500, 1.4)), plano(f7, D, .1, (270, 500, 1.3)), plano(f8, D, .1), plano(f9, B, .2),
          plano(f10, '02-salon-noche'), plano(f11, '03-dormitorio-noche', .3), plano(f12, '04-dormitorio-manana'), plano(f13, '49-interior-piel', .15), plano(f14, '71-cocina-amanecer'),
          plano(f15, '49-interior-piel', .15, (300, 440, 1.1), (340, 470, 1.6)), plano(f16, '49-interior-piel', .2, (330, 470, 1.5), (345, 480, 1.7)), plano(f17, B, .3), plano(f18, '49-interior-piel', .15),
          plano(f19, C), plano(f20, C, 0, b=(270, 450, 1.25)), plano(f21, '05-cocina')]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(at(2, .45), .18, .06, 900, 300, 8); note(at(2, .45), .15, .05, 0, decay=8, noise=6)
    note(at(3, .2), .6, .015, 220, 520); note(at(8, .1), .7, .016, 200, 480); note(at(9, 0), .5, .016, 300, 700)
    note(at(13, .1), .8, .015, 520, 220); note(at(15, .3), .5, .016, 400, 250)
    for a in (0, .33, .66): note(at(17, a), .25, .016, 440 + 300 * a)
