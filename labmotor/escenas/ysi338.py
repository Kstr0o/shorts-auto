# Escena: el airbag y el bache. En el coche (0-2, 5, 11-12, 20, 25-27) · sensores (3-4, 6-10, 13-19, 21-24)
from base import *
from piezas import *
TX = {'en': dict(hook="DON'T YOU DARE", nose='WRONG = NOSE', btn='BUTTON', tue='TUESDAY', hard='How hard?', mag='Magnet', years='FOR YEARS', same='SAME PUNCH', chip='Chip', hair='thinner than a hair', slap='SLAP', shove='SHOVE', still='STILL THERE?', ms=['0.005 s', '0.010 s', '0.012 s'], no='NOT TODAY', tire='MY TIRE!!')}[LANG]

def volante(x, y, s, cara='normal', t=0, bolsa=0.):
    if bolsa: body([(x + 190 * s * bolsa * cos(a) * (1 + .06 * sin(5 * a)), y + 170 * s * bolsa * sin(a)) for a in [k * pi / 6 for k in range(12)]], W_, K, 7 * s); [curve((x - 60 * s * bolsa, y - 80 * s * bolsa), (x - 90 * s * bolsa, y), (x - 50 * s * bolsa, y + 80 * s * bolsa), '#c9ced8', 6 * s)]; return
    dot(x, y, 150 * s, None, 40 * s); dot(x, y, 146 * s, None, 26 * s, '#39406b'); [line([(x, y), (x + 130 * s * cos(a), y + 130 * s * sin(a))], '#39406b', 30 * s) for a in (0.1, pi - .1, pi / 2)]; dot(x, y, 62 * s, '#4a5386', 7 * s)
    for k in (-1, 1): dot(x + k * 22 * s, y - 8 * s, 13 * s, W_, 4 * s); dot(x + k * 22 * s, y - 6 * s, 6 * s, K); (line([(x + k * 38 * s, y - 32 * s), (x + k * 10 * s, y - 20 * s)], K, 6 * s) if cara == 'enfado' else None)
    curve((x - 18 * s, y + 26 * s), (x, y + (34 if cara == 'normal' else 14) * s), (x + 18 * s, y + 26 * s), K, 5 * s)
def cabina(t, v=1.): 
    rect(-60, 60, 700, 330, '#141a30', 0, 8); [line([(270 + (k - 3) * 40, 230), (270 + (k - 3) * 200, 390)], col('#5a6178', .8), 6) for k in range(7)]; [oval(270, 240 + 150 * ((t * v + k / 4) % 1) ** 2, 4 + 10 * ((t * v + k / 4) % 1), 6 + 20 * ((t * v + k / 4) % 1), Y) for k in range(4)]; rect(-60, 380, 700, 620, '#23253a', 30, 8)
def bache(x, y, s=1.): oval(x, y, 80 * s, 20 * s, '#1d1a2e', 6 * s); oval(x, y - 3 * s, 60 * s, 11 * s, '#0d0b16')
def f0(t, u): 
    b = 14 * abs(sin(t * 17)) * math.exp(-t * .9); cabina(t); gente(210, 400 - b, 1.55, t, scare=1, look=.5); volante(330, 660 + b, 1.0, 'enfado', t); golpe(90, 800, 60, t); rect(300, 620, 0, 0, K)
def f1(t, u): 
    q = e(u / .25); volante(270, 620, 1.0, t=t, bolsa=q * 1.2); gente(270, 340 - 40 * q, 1.35, t, eyes=0, grimace=.8, tilt=.2 * q); golpe(276, 400, 50, t, ROJO); stag(270, 170, TX['nose'], ROJO, 34)
def f2(t, u): cabina(t, 3); q = e(u / .7); gente(270, lerp(280, 440, q), lerp(1.3, 1.7, q), t, scare=1, eyes=1); volante(270, 720, 1.0, t=t); arrow((470, 330), (470, 560), ROJO, 13)
def f3(t, u): coche(210, 640, 1.4, 0, '#4f7fd8', 0); rect(424, 540, 30, 66, ROJO, 10, 6); x = lerp(620, 470, e(u / .5)); rect(x, 470, 160, 170, '#8b93a8', 6, 7); golpe(456, 570, 70 * (u > .5), t); tag(440, 470, TX['btn'], ROJO, 26, dx=-60) if u < .5 else None
def f4(t, u): coche(210, 700, 1.3, 0, '#4f7fd8', 0); x = lerp(560, 452, e(u / .6)); carrito(x + 40, 700, .9, t, 0); golpe(410, 640, 50 * (u > .6), t); dot(214, 560, 60 * e((u - .6) / .15), W_, 6) if u > .6 else None; stag(270, 260, TX['tue'], Y, 34)
def f5(t, u): cabina(t, 0); [dot(60 + (k * 97) % 430, 200 + (k * 61) % 500, 44 + 10 * (k % 3), col('#dfe3ea', .5)) for k in range(16)]; gente(270, 440, 1.6, t, eyes=.5, coat='#8a5a3a'); [gota(230 + 24 * k, 630 + 40 * ((t + k * .3) % 1), 9, '#6b4226') for k in range(5)]; rect(400, 590, 60, 70, W_, 8, 6)
def f6(t, u): gente(270, 560, .9, t, look=.4 * sin(t * 2)); [rect(80 + 50 * k, 360 - 22 * k, 36, 40 + 22 * k, (VERDE, VERDE, VERDE, Y, Y, Y, ROJO, ROJO)[k], 5, 5) for k in range(8)]; a = lerp(80, 440, .5 + .5 * sin(t * 3)); poly([(a, 430), (a + 16, 460), (a - 16, 460)], W_, 4); stag(270, 170, TX['hard'], Y, 36)
def tubo(t, q, x0=110, iman_=1):
    rect(60, 380, 420, 150, '#c7ccd6', 40, 8); rect(80, 400, 380, 110, '#23253a', 30, 0); iman(70, 455, 1.0, 0) if iman_ else None; [line([(440, 430 + 50 * k), (540, 430 + 50 * k)], '#d98a3a', 11) for k in range(2)]; x = lerp(166, 404, q); dot(x, 455, 46, '#9aa0ad', 6); dot(x - 14, 440, 11, W_)
def f7(t, u): tubo(t, 0); tag(90, 600, TX['mag'], ROJO, 28, dx=20)
def f8(t, u): tubo(t, .06 * abs(sin(t * 9))); arrow((230, 640), (400, 640), Y, 12); [curve((210 + 20 * k, 420), (222 + 20 * k, 455), (210 + 20 * k, 490), col(ROJO, .8), 5) for k in range(2)]; coche(270, 330, .7, 0, '#4f7fd8', 0); [line([(100 - 20 * k, 330 - 14 * k), (150 - 20 * k, 330 - 14 * k)], ROJO, 6) for k in range(3)]
def f9(t, u): tubo(t, e((u - .4) / .15)); [coche(lerp(120, 250, e(u / .4)), 330, .7, t, '#4f7fd8', 1), rect(360, 160, 90, 180, '#a8563c', 4, 7)]; golpe(350, 270, 46 * (.38 < u < .8), t); (golpe(480, 455, 60, t), stag(270, 680, 'BOOM', ROJO, 56)) if u > .55 else None
def f10(t, u): dot(270, 360, 120, '#9aa0ad', 9); dot(232, 320, 26, W_); [coche((80 + 190 * k + t * 90) % 700 - 70, 660, .6, t, ['#c2394a', '#e9b949', '#4f8f5a', '#4f7fd8'][k]) for k in range(4)]; stag(270, 730, TX['years'], Y, 34)
def f11(t, u): rect(-60, 640, 700, 400, '#474b5e', 0, 7); bache(270, 700, 2.4); [line([(270 + 190 * cos(a), 700 + 50 * sin(a)), (270 + 250 * cos(a + .1), 700 + 80 * sin(a + .1))], K, 6) for a in (0.4, 1.2, 2.2, 3.0, 4.0, 5.4)]
def f12(t, u): coche(130, 420, .62, t, '#4f7fd8'); bache(200, 426, .7); golpe(200, 400, 34, t); line([(270, 220), (270, 720)], W_, 6); coche(370, 420, .62, 0, '#4f7fd8', 0); rect(464, 280, 60, 150, '#a8563c', 4, 6); golpe(456, 380, 34, t); [rect(100 + 270 * k, 520, 60, 150, ROJO, 6, 6) for k in range(2)]; stag(270, 740, TX['same'], ROJO, 34)
def chip(t, x, y, s, vib=0., cara='normal'):
    [(rect(x + (-150 + 50 * k) * s, y - 150 * s, 20 * s, 40 * s, GOLD, 3, 4 * s), rect(x + (-150 + 50 * k) * s, y + 110 * s, 20 * s, 40 * s, GOLD, 3, 4 * s)) for k in range(7)]; rect(x - 170 * s, y - 120 * s, 340 * s, 240 * s, '#23253a', 20 * s, 7 * s); rect(x - 130 * s, y - 84 * s, 260 * s, 168 * s, '#39406b', 10 * s, 0)
    d = 26 * vib * sin(t * 40) * s; muelle((x - 126 * s, y), (x - 44 * s + d, y), 16 * s, 5, g=5 * s); muelle((x + 44 * s + d, y), (x + 126 * s, y), 16 * s, 5, g=5 * s); rect(x - 44 * s + d, y - 50 * s, 88 * s, 100 * s, A, 8 * s, 5 * s)
    for k in (-1, 1): dot(x + d + k * 17 * s, y - 10 * s, 10 * s, W_, 3 * s); dot(x + d + k * 17 * s, y - 9 * s, 5 * s, K)
    if cara == 'enfado': [line([(x + d + k * 30 * s, y - 32 * s), (x + d + k * 6 * s, y - 22 * s)], K, 5 * s) for k in (-1, 1)]
def f13(t, u): chip(t, 270, 430, 1.35, .15); tag(270, 680, TX['hair'], A, 26)
def onda(t, y, f, c, x0=30, w=480, n=120, g=8): line([(x0 + w * k / n, y - f(k / n)) for k in range(n + 1)], c, g)
SL = lambda q: 190 * math.exp(-((q - .3) / .035) ** 2) + 8 * sin(q * 60)
SH = lambda q: 190 * e((q - .24) / .07) * (1 - .15 * q) + 8 * sin(q * 60)
def f14(t, u): chip(t, 270, 300, .9, .6); onda(t, 620, lambda q: 26 * sin(q * 50 + t * 12) + 16 * sin(q * 93 + t * 20), A)
def f15(t, u): chip(t, 270, 430, 1.35, 1, 'enfado'); [gota(120 + 100 * k, 220 + 30 * ((t * 2 + k * .3) % 1), 11) for k in range(4)]; stxt(*screen(270, 690), 'AAAAAH', 50, ROJO, 4) if u < .5 else None
def f16(t, u): q = (u * 3) % 1; k = int(u * 3); rect(440, 330, 90, 380, '#a8563c', 4, 8); coche(lerp(60, 330, e(q / .5)), 700, 1.0, t, ['#c2394a', '#e9b949', '#4f8f5a', '#4f8f5a'][k]); golpe(430, 620, 80 * (q > .5), t); [rect(30 + 30 * j, 200, 6, 40, W_) for j in range(k * 5 + int(q * 5) + 1)]
def f17(t, u): coche(270, 380, .8, t, '#4f7fd8'); bache(330, 386, .9); onda(t, 660, lambda q: SL(q) if q < u * 1.3 else 0, A); stag(400, 520, TX['slap'], A, 36)
def f18(t, u): coche(250, 380, .8, 0, '#4f7fd8', 0); rect(376, 230, 80, 160, '#a8563c', 4, 7); onda(t, 700, lambda q: SH(q) if q < u * 1.3 else 0, ROJO); stag(400, 440, TX['shove'], ROJO, 36)
def f19(t, u): chip(t, 270, 480, 1.2, .1); bocadillo(270, 230, TX['still'], 40)
def f20(t, u): rect(-60, 700, 700, 300, '#2a2d40', 0, 7); x = lerp(60, 330, e(u / .5)); b = 40 * math.exp(-((u - .55) / .1) ** 2); bache(330, 716, 1.3); coche(x, 710 + b * .3, 1.35, t, '#4f7fd8'); golpe(400, 690, 80 * (.48 < u < .85), t)
def f21(t, u): chip(t, 270, 400, 1.2, .5, 'enfado'); rect(170, 640, 200, 80, ROJO, 20, 7); stxt(*screen(270, 680), 'BOOM', 38, W_, 0); tube([(400, 540), (350, 600), (300, 630 + 5 * sin(t * 12))], A, 24, 5)
def cuenta(t, u, k, lib=0): 
    q = [.36, .44, .5][k]; f = SL if 1 else SH; onda(t, 640, lambda z: (190 * e((z - .24) / .05) * (1 - (e((z - .42) / .05) if lib else 0)) + 5 * sin(z * 60)) if z < .3 + .14 * (k + u) else 0, ROJO if not lib else A); stxt(*screen(270, 290), TX['ms'][k], 92, Y if not lib else VERDE, 5)
def f22(t, u): cuenta(t, u, 0)
def f23(t, u): cuenta(t, u, 1)
def f24(t, u): cuenta(t, u, 2, u > .3)
def f25(t, u): chip(t, 270, 380, 1.2, 0); tube([(400, 520), (440, 600), (430, 700)], A, 24, 5); rect(170, 640, 200, 80, '#5a4450', 20, 7); stxt(*screen(270, 680), 'BOOM', 38, '#8b7a86', 0)
def f26(t, u): cabina(t, 1); gente(200, 420, 1.5, t, smile=1, look=.3); volante(350, 680, 1.0, 'normal', t); bocadillo(400, 480, TX['no'], 28, (0, 1)) if u > .4 else None
def f27(t, u): coche(330, 560, 1.4, 0, '#4f7fd8', 0); dot(204, 720, 90, '#2a2c3d', 8); poly([(130, 760), (280, 760), (300, 806), (110, 806)], '#2a2c3d', 7); dot(204, 720, 40, '#c7ccd6', 6); gente(400, 470, 1.15, t, grimace=1, scare=0, look=-.6); bocadillo(330, 250, TX['tire'], 38, (1, 1))

C = '156-autopista-noche'; M = '57-dentro-maquina'; P = '139-aparcamiento-subterraneo'
PLANOS = [plano(f0, C, 0, (270, 480, 1.0), (280, 500, 1.15)), plano(f1, C, .3), plano(f2, C), plano(f3, P, .1), plano(f4, P), plano(f5, P), plano(f6, M, .1), plano(f7, M, .1), plano(f8, M, .1), plano(f9, M, .1), plano(f10, '17-calle-dia', .3), plano(f11, '172-calle-niebla', .1), plano(f12, '172-calle-niebla', .4), plano(f13, M, .1), plano(f14, M, .1),
          plano(f15, M, .1), plano(f16, '149-hangar', .1), plano(f17, M, .1), plano(f18, M, .1), plano(f19, M, .1), plano(f20, C, .1), plano(f21, M, .1), plano(f22, M, .1), plano(f23, M, .1), plano(f24, M, .1), plano(f25, M, .1), plano(f26, C), plano(f27, C, .1)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(0, .3, .09, 120, 50, 7); note(at(1, .02), .35, .09, 0, decay=6, noise=8)
    for i, a in ((3, .5), (4, .6), (9, .55)): note(at(i, a), .35, .08, 0, decay=7, noise=8)
    note(at(8, .1), .3, .02, 700, 500); note(at(10, .1), .1, .05, 1500, 1200, 8); note(at(20, .5), .3, .1, 110, 45, 7)
    for i in (22, 23): [note(at(i, .1 + .2 * k), .07, .03, 1200, decay=8) for k in range(4)]
    note(at(24, .3), .5, .03, 700, 250, 3)
