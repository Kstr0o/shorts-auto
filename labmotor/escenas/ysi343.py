# Escena corta: la mesa que devuelve la blanca. Encima (0-1, 5, 8-10) · la rampa oscura (2-4, 6-7)
from base import *
from piezas import *
TX = {'en': dict(hook='NOT THAT ONE!', pay='$1.00', color="CAN'T SEE COLOR", big='a tiny bit bigger', metal='metal inside', funny='WOBBLE', cost='$100', gone='GULP')}[LANG]
COL = ['#e9b949', '#3f6fd8', '#e0392f', '#8a4fb0', '#e07a2e', '#2f8f5a', '#8a2a34']

def bola(x, y, r, n=0, t=0, cara=None):
    """n = 0 blanca"""
    c = '#fbf6ea' if n == 0 else ('#23253a' if n == 8 else COL[(n - 1) % 7]); dot(x, y, r, c, max(3, r * .1)); dot(x - r * .35, y - r * .4, r * .17, col('#ffffff', .8))
    if n: dot(x, y, r * .45, W_, r * .04); stxt(*screen(x, y), str(n), r * .62 * base.CAM[2], K, 0)
    if cara:
        for k in (-1, 1): dot(x + k * r * .3, y - r * .05, r * .13, K)
        curve((x - r * .25, y + r * .3), (x, y + r * (.5 if cara == 'feliz' else .15)), (x + r * .25, y + r * .3), K, r * .08)
def mesa(t, y=430, tol=1):
    rect(-60, y, 700, 330, '#7a4526', 14, 8); rect(-20, y - 70, 620, 90, '#2f8f5a', 12, 8); [dot(k, y - 46, 32, '#15121f', 6) for k in (30, 510)]; rect(150, y + 110, 240, 120, '#15121f', 14, 8)
    if tol: rect(430, y + 90, 70, 110, '#c7ccd6', 8, 6); rect(450, y + 120, 30, 10, K, 3)
def f0(t, u): gente(270, 200, 1.1, t, scare=1, down=.8); mesa(t, 440); v = (t * .8) % 1; bola(270, lerp(520, 640, min(1, v * 3)) if v < .33 else 640 - 10 * abs(sin(v * 12)), 62, 0, t, 'feliz'); line([(420, 160), (330, 400)], K, 17); line([(420, 160), (330, 400)], '#c99a5b', 10); [curve((190 - 20 * k, 600), (176 - 20 * k, 640), (190 - 20 * k, 680), Y, 7) for k in range(2)]
def f1(t, u): gente(170, 230, 1.0, t, down=.7, look=.6); mesa(t, 440); [bola(200 + 48 * k, 590 + 0 * k, 24, k + 1) for k in range(4)]; rect(150, 550, 240, 120, col('#bfe6f2', .35), 14, 8); [line([(170 + 40 * k, 552), (170 + 40 * k, 668)], '#8b93a8', 9) for k in range(6)]; moneda(465, 500, 30, a=t); stag(300, 740, TX['pay'], ROJO, 40)
def rampa(t, y0=300, y1=620): rect(-60, -60, 700, 1100, '#1a1420', 0); poly([(-60, y0), (600, y1), (600, y1 + 40), (-60, y0 + 40)], '#6b4426', 7)
def enr(x, y0=300, y1=620): return lerp(y0, y1, (x + 60) / 660)
def f2(t, u): rampa(t); [bola((k * 130 + t * 130) % 700 - 60, enr((k * 130 + t * 130) % 700 - 60) - 40, 36, [1, 0, 3, 8, 2][k]) for k in range(5)]; gente(420, 260, .1, t) if 0 else rect(150, 160, 240, 60, K, 14, 5); stag(270, 190, TX['color'], ROJO, 30); [dot(230 + 80 * k, 740, 26, '#2a2c3d', 5) for k in range(2)] if 0 else None
def f3(t, u): bola(150, 440, 100, 3); bola(390, 432, 112, 0, t, 'feliz'); line([(40, 330), (500, 330)], Y, 6); line([(40, 542), (500, 542)], Y, 6); arrow((390, 240), (390, 312), Y, 11); stag(330, 640, TX['big'], Y, 32)
def f4(t, u):
    rampa(t); xb = 250; rect(xb, 100, 26, enr(xb) - 100 - 84, '#c7ccd6', 4, 6); q = u; poly([(320, 640), (560, 760), (560, 790), (320, 672)], '#3a6f86', 6)
    x1 = lerp(-40, 560, clamp(q * 1.6)); bola(x1, enr(x1) - 38, 36, 5); x2 = lerp(-60, 205, clamp((q - .25) * 2.6)); 
    if q < .62: bola(x2, enr(x2) - 46, 44, 0, t, 'triste')
    else: p = (q - .62) / .38; bola(lerp(215, 480, p), lerp(390, 700, p), 44, 0, t, 'feliz')
    golpe(240, 330, 44, t) if .6 < q < .75 else None
def f5(t, u): gente(270, 290, 1.1, t, grimace=.8, down=.5, **PAPA); mesa(t, 520, 0); x = lerp(60, 460, u); bola(x, 470 + 16 * sin(u * 30), 50, 0, t, 'triste'); stag(270, 690, TX['funny'], ROJO, 36)
def f6(t, u): q = e(u / .4); dot(250, 380, 140, '#fbf6ea', 9); poly([(250, 380), (250 + 140, 330), (250 + 140, 430)], '#1a1420', 0) if 0 else None; dot(250, 380, 92 * q, '#8b93a8', 7); [dot(250 + 50 * cos(k * 2.4) * q, 380 + 50 * sin(k * 2.4) * q, 9, '#5a6378') for k in range(6)]; tag(250, 570, TX['metal'], '#c7ccd6', 30); iman(430, 720, 1.2 * e((u - .5) / .3) + .01, -pi / 2) if u > .5 else None
def f7(t, u):
    rampa(t); iman(300, 700, 1.4, -pi / 2 + .2); q = u
    for k, n in enumerate([14, 15, 6]): x = lerp(-60 - 90 * k, 760 - 90 * k, clamp(q * 1.5)); bola(x, enr(x) - 38, 38, n)
    p = clamp((q - .3) * 1.6); x = lerp(-60, 270, clamp(p * 2)); y = enr(x) - 38
    if p > .5: x = lerp(270, 310, (p - .5) * 2); y = lerp(enr(270) - 38, 640, e((p - .5) * 2))
    bola(x, y, 38, 0, t, 'susto' if p > .5 else 'feliz')
def f8(t, u): gente(200, 470, 1.35, t, smile=1, look=.4, **AMIGO); bola(410, 420 + 6 * sin(t * 3), 70, 0); [line([(410 + 90 * cos(k * pi / 4 + t), 420 + 90 * sin(k * pi / 4 + t)), (410 + 116 * cos(k * pi / 4 + t), 420 + 116 * sin(k * pi / 4 + t))], Y, 8) for k in range(8)]; stag(410, 580, TX['cost'], VERDE, 40)
def f9(t, u): rect(-60, 340, 700, 700, '#2f8f5a', 0, 9); dot(410, 440, 84, '#15121f', 10); q = e(u / .6); bola(lerp(120, 410, q), lerp(700, 440, q), lerp(60, 34, q) * (1 - .4 * (q > .97)), 0); line([(-30, 900), (lerp(60, 90, q), 750)], '#c99a5b', 20)
def f10(t, u): gente(165, 240, 1.0, t, scare=.9, down=.8, look=.3, **AMIGO); gente(395, 240, 1.0, t, smile=1, down=.4, look=-.4); mesa(t, 440); stag(270, 760, TX['gone'], ROJO, 44) if u > .4 else None; [dot(230 + 80 * k, 600, 20, W_, 6) for k in range(2)]; [dot(230 + 80 * k, 604, 9, K) for k in range(2)]; curve((220, 640), (270, 662), (320, 640), W_, 8)

S_ = '02-salon-noche'
PLANOS = [plano(f0, S_, .1, (270, 480, 1.0), (270, 490, 1.08)), plano(f1, S_, .1), plano(f2), plano(f3, S_, .5), plano(f4), plano(f5, S_, .1), plano(f6, S_, .5), plano(f7), plano(f8, S_), plano(f9, S_), plano(f10, S_, .1)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(at(0, .02), .9, .02, 0, decay=2, noise=30); note(at(0, .25), .1, .08, 1300, 900, 9); note(at(2, .05), 1.6, .018, 0, decay=1, noise=40)
    note(at(4, .6), .1, .08, 1400, 900, 9); note(at(7, .75), .1, .08, 1300, 800, 9); note(at(9, .02), .08, .09, 1700, 1200, 9); note(at(9, .6), .25, .07, 200, 90); note(at(10, .35), .4, .06, 130, 60, 4)
