# Escena: la máquina contra el de las monedas falsas. La máquina (0-1, 3, 7, 15-17, 22-25) · la ranura por dentro (2, 4-6, 8-14, 18-21)
from base import *
from piezas import *
TX = {'en': dict(hook='PAID: $0.00', free='FREE CANDY!', light='Too light', brass='Brass', steel='Steel', real='Real quarter', honey='HONEY', ret='COIN RETURN', one='1 quarter', forty='40 candy bars', string='It is on a string', for_='Foreign coin', eleven='11 coins in, 11 out')}[LANG]
LAD = dict(pelo='#8a4a24', piel='#f0b48c', coat='#4a4f6b')
LAT = '#e0b13c'

def maquina(t, x=270, y=130, s=1., cae=None, atasco=0):
    P = lambda a, b: (x + a * s, y + b * s)
    rect(*P(-170, 0), 340 * s, 600 * s, '#c2394a', 16 * s, 6 * s); rect(*P(-146, 26), 210 * s, 420 * s, '#1d2a4a', 8 * s, 5 * s)
    for j in range(4):
        rect(*P(-146, 112 + 100 * j), 210 * s, 9 * s, '#8b93a8', 0, 3 * s)
        for k in range(3): rect(*P(-128 + 64 * k, 60 + 100 * j), 44 * s, 52 * s, ['#e9b949', '#7cd992', '#ff8f5a', '#9db0ea'][(j + k) % 4], 6 * s, 4 * s)
    rect(*P(-146, 480), 210 * s, 84 * s, '#15121f', 8 * s, 5 * s); rect(*P(84, 60), 66 * s, 90 * s, '#23253a', 6 * s, 4 * s); rect(*P(108, 190), 16 * s, 54 * s, K, 5 * s, 3 * s); rect(*P(90, 178), 52 * s, 78 * s, None, 8 * s, 4 * s); rect(*P(88, 420), 60 * s, 50 * s, '#15121f', 6 * s, 4 * s)
    if cae is not None: rect(*P(-62, lerp(160, 506, cae)), 50 * s, 40 * s, '#e9b949', 6 * s, 4 * s)
    if atasco: rect(*P(-70, 442), 50 * s, 40 * s, '#e9b949', 6 * s, 4 * s)
def f0(t, u): maquina(t, 290, 130, 1.0, cae=e((t * 1.0) % 1.2)); gente(90, 560, .8, t, smile=1, look=.5, **LAD); x = 398; moneda(lerp(250, x, .5 + .3 * sin(t * 4)), 346, 34, hueco=1); 
def f1(t, u):
    gente(150, 480, 1.25, t, smile=1, phone=1, look=.4, **LAD); moneda(400, 300, 62, '#c9ced8'); moneda(400, 470, 62, '#9aa0ad', hueco=1); stxt(*screen(400, 385), '=', 50, Y, 4)
    for k in range(3): bocadillo(370, 600 + 0 * k, '...', 30, (-1, 0)) if k == int(u * 3) else None
def tubo(t, y0=60): 
    rect(-60, -60, 700, 1100, '#3a4470', 0)
    for k, (x, y, r) in enumerate([(60, 180, 70), (490, 250, 90), (40, 700, 90), (500, 690, 64)]):
        a0 = t * (.5 if k % 2 else -.5); [line([(x, y), (x + (r + 14) * cos(a0 + j * pi / 5), y + (r + 14) * sin(a0 + j * pi / 5))], '#313a61', 26) for j in range(10)]; dot(x, y, r, '#313a61'); dot(x, y, r * .35, '#3a4470')
    for j in range(5): [dot(x, 130 + 170 * j, 8, '#59659a', 3) for x in (18, 522)]
def rampa(t, osc=1): poly([(-60, 420), (420, 560), (420, 600), (-60, 460)], '#8b93a8', 6)
def f2(t, u):
    tubo(t); bal = .16 * e(u / .4) * (1 if u < 2 else 0); cx, cy = 270, 430
    line([(cx - 160 * cos(bal), cy + 160 * sin(-bal)), (cx + 160 * cos(bal), cy - 160 * sin(-bal))], '#c7ccd6', 16); poly([(cx, cy), (cx - 46, cy + 130), (cx + 46, cy + 130)], '#8b93a8', 5)
    a = (cx - 160 * cos(bal), cy - 160 * sin(bal)); b = (cx + 160 * cos(bal), cy + 160 * sin(bal)); moneda(b[0], b[1] - 44, 40); 
    y = a[1] - 44 + (900 * e((u - .5) / .4) if u > .5 else 0); moneda(a[0], y, 40, '#9aa0ad', hueco=1); tag(110, 250, TX['light'], ROJO, 26)
def f3(t, u): maquina(t, 340, 130, .9, cae=e(u / .7)); gente(120, 500, 1.05, t, smile=1, look=.6, **LAD); moneda(230, 300, 44, '#8d96a8', s=''); stag(270, 760 - 0, TX['free'], VERDE, 32) if u > .4 else None
def f4(t, u): 
    tubo(t); rect(236, -60, 100, 1100, '#15182b', 0, 5); q = e(u / .5)
    if u < .55: moneda(lerp(286, 200, q), lerp(80, 430, q), 46, '#8d96a8', s=''); tag(120, 560, TX['steel'], '#c7ccd6', 26)
    else: moneda(200, 430, 46, '#8d96a8', s=''); moneda(286, lerp(60, 1000, e((u - .55) / .4)), 46); tag(420, 430, TX['real'], VERDE, 24)
    iman(90, 430, 1.1, 0)
def f5(t, u): tubo(t); rect(236, -60, 100, 1100, '#15182b', 0, 5); iman(120, 560, 1.1, 0); moneda(236, 560, 50, '#8d96a8', s=''); [moneda(286, 460 - 96 * k + 6 * abs(sin(t * 8)), 44) for k in range(5)]; cruz(420, 420, 60)
def f6(t, u):
    tubo(t); rect(236, -60, 100, 1100, '#15182b', 0, 5); iman(90, 400, 1.1, 0); q = e((u - .15) / .35); rect(160, 230 + 160 * q, 60, 34, Y, 6, 5); line([(190, 246 + 160 * q), (460, 200 + 160 * q)], Y, 14); dot(460, 200 + 160 * q, 24, ROJO, 5)
    moneda(206 + 60 * q, 430 + 700 * e((u - .4) / .4), 46, '#8d96a8', s=''); stag(270, 740, TX['ret'], Y, 28)
def f7(t, u): gente(230, 470, 1.7, t, smile=1, **LAD); moneda(420, 480 + 8 * sin(t * 3), 70, LAT, s=''); tag(420, 590, TX['brass'], LAT, 28)
def f8(t, u): tubo(t); iman(130, 440, 1.6, 0); moneda(390 + 4 * sin(t * 2), 440, 74, LAT, s=''); [curve((250 + 24 * k, 380), (270 + 24 * k, 440), (250 + 24 * k, 500), col('#9db0ea', .6), 6) for k in range(2)]; stxt(*screen(300, 250), '0', 0, W_) if 0 else None
def f9(t, u): tubo(t); v = (t * 1.0) % 1; [moneda(-60 + 660 * max(0, v - .05 * k), 440, 66, LAT, s='', a=t * 8) for k in range(1)]; [line([(-100 + 660 * v - 30 * k, 400 + 30 * k), (-40 + 660 * v - 60 - 30 * k, 400 + 30 * k)], W_, 7) for k in range(3)]; iman(270, 620, 1.3, -pi / 2)
def f10(t, u):
    tubo(t); rect(150, 330, 240, 260, '#f0a62e', 30, 6); [gota(180 + 60 * k, 600 + 20 * sin(t * 2 + k), 16, '#f0a62e') for k in range(4)]; q = u; x = -40 + (420 * q if q < .35 else 147 + 200 * (q - .35)) if 1 else 0
    moneda(clamp((u * 1.1)) * 340 + 20, 460, 60, LAT, s='', a=u * 6); [iman(270, y, 1.0, a) for y, a in ((220, pi / 2), (700, -pi / 2))]; tag(270, 300, TX['honey'], '#f0a62e', 26, dy=-10) if 0 else None
def f11(t, u): 
    tubo(t)
    for k, (c, h, s) in enumerate([('#c9ced8', 130, '$'), (LAT, 80, ''), ('#c98556', 170, '')]): x = 100 + 170 * k; rect(x - 60, 640 - h * 1.6, 120, h * 1.6, '#f0a62e', 14, 5); moneda(x, 330, 52, c, s=s)
def salto(t, v, c, s, bueno):
    tubo(t); poly([(-60, 300), (250, 420), (250, 456), (-60, 336)], '#8b93a8', 6); iman(130, 470, 1.0, -pi / 2 + .35); rect(270, 600, 120, 200, '#2f6b4a', 8, 6); rect(420, 520, 160, 40, '#8b93a8', 6, 6)
    if v < .5: q = v / .5; x, y = lerp(-40, 250, q), lerp(260, 372, q)
    else:
        q = (v - .5) / .5; x = lerp(250, 328 if bueno else 520, q); y = 372 + ((300 * q * q) if bueno else (-60 * sin(pi * q) + 110 * q))
    moneda(x, y, 38, c, s=s, a=v * 7)
def f12(t, u): salto(t, .3, '#c9ced8', '$', 1) if u < 0 else (tubo(t), poly([(-60, 300), (250, 420), (250, 456), (-60, 336)], '#8b93a8', 6) if u > .15 else None, iman(130, 470, 1.0, -pi / 2 + .35) if u > .4 else None, (rect(270, 600, 120, 200, '#2f6b4a', 8, 6), rect(420, 520, 160, 40, '#8b93a8', 6, 6), arrow((335, 300), (335, 420), Y, 10)) if u > .65 else None)
def f13(t, u): salto(t, clamp(u * 1.1), '#c9ced8', '$', 1); tag(330, 740, TX['real'], VERDE, 24)
def f14(t, u): salto(t, clamp(u * 1.4), LAT, '', 0); tag(470, 650, TX['brass'], LAT, 24)
def caja(t, n=1): poly([(110, 420), (430, 420), (460, 640), (80, 640)], '#2f6b4a', 7); rect(120, 440, 300, 180, '#15241d', 8, 0); moneda(270, 540, 52)
def f15(t, u):
    if u < .35: gente(270, 460, 1.6, t, smile=1, eyes=0); [stxt(*screen(150 + 60 * k, 200), '✓', 40, VERDE, 3) for k in range(0)]
    else: caja(t); stag(270, 240, TX['forty'], ROJO, 32); stag(270, 320, TX['one'], VERDE, 32); gente(270, 740, .5, t, scare=1)
def f16(t, u): caja(t); moneda(270, 520 - 160 * e(u / .6), 70); line([(270, 450 - 160 * e(u / .6)), (270 + 14 * sin(t * 3), -40)], W_, 6)
def f17(t, u):
    tubo(t); rect(210, -60, 120, 1100, '#15182b', 0, 5); c = u > .55; y = lerp(620, 520, e((u - .2) / .3)) if not c else 640; moneda(270, y, 50); line([(270, 460 if not c else 300), (270, -60)] if not c else [(270, 330), (290, 200), (270, -60)], W_, 6)
    poly([(210, 470), (320, 440 if u < .3 else 474), (320, 462 if u < .3 else 496), (210, 492)], Y, 5)
    if .5 < u < .75: golpe(270, 400, 46, t)
def f18(t, u): gente(200, 460, 1.5, t, smile=1, look=.4, **LAD); moneda(410, 330, 56); moneda(410, 500, 56, '#c9ced8', s='₤'); stag(410, 610, TX['for_'], Y, 24)
def bobinas(t, on=1):
    tubo(t); rect(200, -60, 140, 1100, '#15182b', 0, 5)
    for k in (-1, 1):
        for j in range(7): oval(270 + k * 130, 350 + 30 * j, 56, 16, None, 9, '#d98a3a')
        if on: [curve((270 + k * 70, 350 + 60 * j), (270 + k * 40, 372 + 60 * j + 8 * sin(t * 8)), (270 + k * 70, 394 + 60 * j), col(A, .8), 5) for j in range(3)]
def f19(t, u): 
    if u < .4: tubo(t); [poly([(80 + 90 * k, 380 + 600 * e(u / .4) * (1 + .2 * k)), (200 + 90 * k, 420 + 600 * e(u / .4)), (190 + 90 * k, 450 + 600 * e(u / .4)), (70 + 90 * k, 410 + 600 * e(u / .4))], '#8b93a8', 6) for k in range(4)]; gente(270, 260, .9, t, grimace=.7)
    else: bobinas(t)
def onda(t, amp, x0, y, c, deform): line([(x0 + 4 * k, y + amp * sin(k * .35 + t * 6) * (1 + deform * math.exp(-((k - 50) / 14) ** 2))) for k in range(110)], c, 7)
def f20(t, u): bobinas(t); moneda(270, lerp(40, 760, u), 50); onda(t, 16, 50, 680, A, 2.4 * math.exp(-((u - .5) / .18) ** 2))
def f21(t, u): tubo(t); [(moneda(90, 270 + 190 * k, 48, c, s=s), onda(t, 14, 160 - 60 + 60, 270 + 190 * k, [VERDE, ROJO, ROJO][k], d)) for k, (c, s, d) in enumerate([('#c9ced8', '$', 2.6), (LAT, '', .6), ('#c98556', '', -1.4)])]
def f22(t, u): maquina(t, 360, 130, .9); gente(120, 470, 1.0, t, grimace=.6, look=.5, **LAD); n = int(u * 11) + 1; [moneda(60 + 44 * (k % 11), 740 - 6 * (k % 2), 24, ['#8d96a8', LAT, '#c98556'][k % 3], s='') for k in range(n)]; stag(270, 90, TX['eleven'], ROJO, 26)
def f23(t, u): maquina(t, 370, 130, .9); gente(150, 480, 1.15, t, eyes=.45, look=.6, **LAD)
def f24(t, u): maquina(t, 370, 130, .9, cae=None); gente(140, 480, 1.1, t, look=.6, **LAD); moneda(lerp(250, 466, e(u / .7)), lerp(420, 318, e(u / .7)), 40); golpe(466, 318, 30 * (u > .7), t)
def f25(t, u): maquina(t, 270, 60, 1.25, atasco=1); y = 700; gente(110, y, .85, t, scare=1, look=.4, **LAD); ring(215, 640, 70, t)

C_ = '92-colegio-pasillo'; M = '57-dentro-maquina'
PLANOS = [plano(f0, C_, .1, (270, 480, 1.0), (300, 470, 1.15)), plano(f1, C_, .1)] + [plano(f, M if f not in (f3, f7, f15, f16, f18, f22, f23, f24, f25) else C_, .1) for f in (f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15, f16, f17, f18, f19, f20, f21, f22, f23, f24, f25)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(at(0, .1), .1, .05, 2200, 1700, 8); note(at(0, .5), .2, .05, 120, 70, 8); note(at(2, .5), .15, .03, 1900, 900); note(at(4, .4), .08, .06, 900, 500, 9)
    note(at(6, .3), .12, .05, 500, 200); note(at(10, .1), 1.0, .014, 260, 120, 2); note(at(13, .8), .1, .05, 1800, 1400, 8); note(at(14, .6), .1, .05, 1500, 2000, 8)
    note(at(17, .52), .12, .06, 0, decay=9, noise=2); note(at(20, .3), .6, .02, 500, 900, 2)
    for k in range(11): note(at(22, .06 + .08 * k), .06, .03, 1500 + 90 * (k % 4), decay=9)
    note(at(25, .3), .25, .05, 140, 60)
