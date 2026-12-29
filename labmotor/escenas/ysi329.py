# Escena: el gusano del ojo. El cielo (0-3, 10-13) · dentro del ojo (4-9)
from base import *
from piezas import *
TX = {'es': dict(hook='¿QUÉ ES ESO?', pup='Pupila', gel='Gelatina', som='Sombra', borr='Borrado', perdon='...')}[LANG]

def gusano(x, y, s, t, o=.55, cara=0):
    P = smooth([(x + (-90 + 36 * k) * s, y + 26 * s * sin(k * 1.5 + t * 1.6)) for k in range(6)], closed=False)
    line(P, col('#1b2a4a', o * .7), 24 * s); line(P, col('#dff3ff', o), 14 * s); [dot(*P[k], 6 * s, None, 3 * s, col('#1b2a4a', o)) for k in range(4, len(P), 9)]
    if cara: q = P[-1]; dot(q[0] + 6 * s, q[1], 20 * s, col('#dff3ff', .95), 4 * s); dot(q[0] + 1 * s, q[1] - 4 * s, 4 * s, K); dot(q[0] + 13 * s, q[1] - 4 * s, 4 * s, K)
def ojog(t, x, y, r, look=0., dy=0.):
    body([(x - r * 1.9, y), (x - r, y - r * .95), (x, y - r * 1.2), (x + r, y - r * .95), (x + r * 1.9, y), (x + r, y + r * .9), (x, y + r * 1.1), (x - r, y + r * .9)], W_, K, 9); dot(x + look * r * .7, y + dy, r * .74, '#4f8f9e', 6); dot(x + look * r * .7, y + dy, r * .4, K); dot(x + look * r * .7 + r * .18, y - r * .2 + dy, r * .1, W_)
def f0(t, u): ojog(t, 270, 430, 180, .1 * sin(t)); gusano(262 + 20 * sin(t * 1.3), 440, 1.35, t, .95, 1)
def f1(t, u): q = e((u - .3) / .4); gente(270, 590, 1.3, t, look=q, down=-.8); gusano(lerp(230, 470, q), 250 - 40 * q, .9, t, .8, 1); [line([(lerp(130, 330, q) - 30 * k, 250 + 14 * k), (lerp(160, 360, q) - 30 * k, 250 + 14 * k)], col(K, .5 * q), 6) for k in range(2)]
def f2(t, u): q = sin(u * 5.5); gente(270, 590, 1.3, t, look=q * 1.3, down=-.5); gusano(270 + 170 * q, 240, .9, t, .8, 1); arrow((270, 360), (270 + 150 * (1 if q > 0 else -1), 360), Y, 10)
def f3(t, u): 
    r = u < .55; gente(270, 560, 1.5, t, eyes=0 if r else 1, scare=.3 if not r else 0); 
    if r: a = 10 * sin(t * 18); dot(212 + a, 575, 34, SKIN, 5); dot(328 - a, 575, 34, SKIN, 5)
    gusano(270, 260, 1.0, t, .85, 1)
def corteojo(t, look=0., luz=1, som=1, gx=260, gy=450):
    dot(290, 460, 230, '#ffe3d8', 10); dot(290, 460, 214, '#bfe6f2', 0); 
    for k in range(5): curve((130 + 60 * k, 330 + 20 * (k % 2)), (190 + 50 * k, 470), (150 + 60 * k, 610), col('#e8f7ff', .7), 5)
    if luz: poly([(0, 380), (92, 436), (496, 400), (496, 520), (92, 484), (0, 540)], col('#fff3a8', .5))
    oval(74, 460, 34, 80, '#dff3ff', 6); rect(80, 372, 18, 60, '#4f8f9e', 6, 4); rect(80, 488, 18, 60, '#4f8f9e', 6, 4); oval(112, 460, 24, 48, '#f4fbff', 5)
    line([(503 + -8 * abs(k) ** 1.6 * .9, 460 + 34 * k) for k in range(-4, 5)], '#e0574a', 15)
    if som: rect(484, 440, 18, 44, '#4a1626', 6)
def f4(t, u): corteojo(t, som=0); gusano(260, 460, .75, t, .95, 1); tag(90, 660, TX['pup'], '#8fd3ff', 26); arrow((90, 630), (90, 562), '#8fd3ff', 8)
def f5(t, u):
    corteojo(t, luz=0, som=0); [gusano(200 + 70 * k, 370 + 85 * ((k * 2) % 3), .5 * e(u * 2 - .4 * k), t + k, .95) for k in range(4)]; tag(290, 740, TX['gel'], A, 28)
def f6(t, u): corteojo(t, som=u > .5); [dot(lerp(-20, 480, (t * .7 + k / 6) % 1), 440 + 8 * k, 7, Y, 2) for k in range(6)]; gusano(270, 460, .75, t, .95)
def f7(t, u): corteojo(t); gusano(270, 460, .6, t, .9); arrow((400, 680), (480, 510), Y, 11); tag(370, 720, TX['som'], Y, 30)
def f8(t, u): a = 40 * sin(t * 3); ojog(t, 270, 430, 180, a / 90); gusano(270 + a * 2.2, 440, 1.1, t, .9, 1)
def f9(t, u): v = (t * 90) % 200; dot(120 + v, 470, 70, '#4f8f9e', 8); dot(130 + v, 470, 34, K); gusano(330 + v, 470, .8, t, .95, 1); [line([(20 + v - 30 * k, 430 + 40 * k), (50 + v - 20 * k, 430 + 40 * k)], W_, 7) for k in range(3)]
def f10(t, u): m = [.55, .9, 1.25][min(2, int(u * 3))]; gente(270, 700 - 160 * m, m, t, smile=1); gusano(380, 280, .7, t, .8, 1)
def f11(t, u): celula(270, 520, 130, t, ROSA); gusano(270, 260, 1.1, t, .9 * (1 - e(u / .8)), 0); x = 270 + 150 * sin(t * 8); rect(x - 50, 230, 100, 60, W_, 10, 6); rect(x - 50, 230, 36, 60, ROSA, 10, 6)
def f12(t, u): gente(270, 540, 1.5, t, smile=1, eyes=1)
def f13(t, u): gente(270, 540, 1.5, t, look=.3, down=-.8, scare=.3); gusano(290, 260, 1.5, t, .95 * e(u / .4 + .3), 1)

C_ = '44-azotea-cielo'; O = '243-interior-ojo'; PR = '202-pradera-flores'
PLANOS = [plano(f0, C_, .1, (270, 450, 1.0), (270, 440, 1.25)), plano(f1, C_), plano(f2, C_), plano(f3, C_), plano(f4, O, .1), plano(f5, O, .1), plano(f6, O, .1), plano(f7, O, .1, (270, 480, 1.1), (360, 520, 1.4)), plano(f8, C_, .2), plano(f9, C_, .3),
          plano(f10, PR), plano(f11, '242-interior-cerebro', .1), plano(f12, PR), plano(f13, PR, 0, (270, 480, 1.0), (270, 300, 1.35))]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(at(0, .05), 1.0, .014, 300, 380, 2); note(at(1, .3), .4, .02, 500, 1100); note(at(2, .1), .9, .014, 600, 500, 1); note(at(6, .5), .3, .03, 200, 120)
    note(at(9, .1), .8, .014, 400, 700, 1); note(at(11, .2), .8, .014, 0, decay=2, noise=8); note(at(13, .1), .8, .025, 300, 620, 2)
