# Escena: el arroz de la abuela. Cocina (0-7, 14-16, 24-27) · debajo de la olla (8-13, 17-23)
from base import *
from piezas import *
TX = {'en': dict(hook='NOT AGAIN!!', soup='SOUP', puck='PUCK', t15='15:00', t20='20:00', f='212 °F', f3='300 °F', stuck='STUCK', done='DONE!', mag='Magnet', quit='OFF', spr='Spring', up=['+1°', '+2°', '+5°'], burnt="Where's the burnt part?")}[LANG]

def olla(x, y, s, t, cont='arroz', tapa=0., c='#c7ccd6'):
    P = lambda a, b: (x + a * s, y + b * s)
    for k in (-1, 1): tube([P(k * 130, -60), P(k * 168, -56)], '#39406b', 24 * s, 5 * s)
    rect(*P(-130, -100), 260 * s, 150 * s, c, 30 * s, 7 * s)
    if cont == 'arroz': oval(*P(0, -100), 122 * s, 30 * s, W_, 6 * s); [oval(*P(-90 + 22 * k, -104 + 9 * (k % 3 - 1)), 9 * s, 4 * s, '#ffffff', 2 * s) for k in range(9)]
    elif cont == 'quemado': oval(*P(0, -100), 122 * s, 30 * s, '#2a1c1a', 6 * s); [oval(*P(-90 + 22 * k, -104 + 9 * (k % 3 - 1)), 9 * s, 4 * s, '#5a3a2a', 0) for k in range(9)]
    elif cont == 'sopa': oval(*P(0, -100), 122 * s, 30 * s, '#bfe6f2', 6 * s); [oval(*P(-90 + 26 * k, -102 + 6 * sin(t * 3 + k)), 8 * s, 4 * s, '#ffffff', 2 * s) for k in range(8)]
    if tapa is not None and tapa > 0: q = 60 * (1 - tapa); body([P(-126, -106 - q), P(-80, -146 - q), P(0, -160 - q), P(80, -146 - q), P(126, -106 - q)], '#9db0ea', K, 6 * s); dot(*P(0, -168 - q), 15 * s, '#39406b', 5 * s)
def cocina(y=640): rect(-60, y, 700, 400, '#8a5a34', 0, 7); rect(-60, y, 700, 30, '#c99a5b', 0, 5)
def f0(t, u): gente(170, 400, 1.25, t, scare=1, look=.4); cocina(650); olla(330, 640, 1.15, t, 'quemado'); fuego(330, 530, .9, t); humo(330, 500, 70, t, 6, '#4a4a58', 330)
def f1(t, u): gente(270, 450, 1.9, t, eyes=.5, grimace=.1, **ABUELA)
def crono(x, y, s, txt): rect(x - 90 * s, y - 44 * s, 180 * s, 88 * s, '#23253a', 14 * s, 6 * s); stxt(*screen(x, y), txt, 44 * s * base.CAM[2], '#7cf29a', 0)
def f2(t, u): gente(150, 420, 1.15, t, smile=1); cocina(); olla(350, 630, 1.0, t, tapa=1); crono(360, 330, 1.3, TX['t15'])
def f3(t, u): cocina(); olla(270, 640, 1.6, t, 'sopa'); stag(270, 260, TX['soup'], '#8fd3ff', 42); gente(90, 320, .7, t, scare=.5)
def f4(t, u): 
    cocina(); crono(400, 220, 1.0, TX['t20']); y = 640 - 60 * abs(sin(min(u * 8, 9.4))) * (1 - u); oval(270, y, 120, 34, '#2a1c1a', 7); rect(150, y - 50, 240, 50, '#2a1c1a', 0); oval(270, y - 50, 120, 34, '#3d2b26', 7); stag(270, 330, TX['puck'], ROJO, 42)
def f5(t, u): cocina(); [olla(100 + 170 * k, 640 - 0 * k, [.45, .6, .75][k], t, tapa=1, c=['#e9b949', '#c7ccd6', '#d7703f'][k]) for k in range(3)]; stxt(*screen(270, 380), '?', 110, Y, 5)
def f6(t, u): gente(130, 370, 1.0, t, look=.5, down=.7, scare=.3); cocina(); olla(320, 640, 1.3, t, 'arroz', tapa=.001); body([(170, 330), (240, 290), (340, 270), (440, 290), (480, 330)], '#9db0ea', K, 7); humo(320, 500, 80, t, 7, '#ffffff', 300)
def f7(t, u): 
    rect(110, 170, 320, 600, '#39406b', 10, 8); rect(130, 190, 280, 560, '#c9a86a', 0); gente(270, 460, 1.15, t, smile=1, **ABUELA); rect(180, 110, 180, 52, '#15121f', 8, 5); stxt(*screen(270, 136), f'{min(9, 3 + int(u * 7))} ↑'.replace('↑', '^'), 34, Y, 0)
def corte(t, agua=1., calor=0., fuego_=1):
    """fondo de la olla en corte: agua con burbujas y arroz"""
    rect(40, 180, 460, 400, '#c7ccd6', 26, 8); rect(64, 160, 412, 390, '#23253a', 14, 0); [oval(90 + (k * 53) % 370, 520 - 26 * (k // 8), 20, 10, W_, 3) for k in range(40)]
    if agua > .02: h = 290 * agua; rect(64, 548 - h, 412, h, col('#8fd3ff', .6), 8, 0); [dot(90 + (k * 67) % 360, 540 - ((t * 190 + 47 * k) % max(20, h)), 6 + k % 4, col(W_, .9), 2) for k in range(int(14 * agua) + 2)]
    rect(40, 550, 460, 34, tuple(round(v) for v in mix((199, 206, 216), (255, 90, 50), calor)), 6, 7)
    if fuego_: [fuego(110 + 80 * k, 700, .75, t + k) for k in range(5)]
def f8(t, u): gente(270, 640, 1.0, t, look=0, down=-.8); olla(270, 380, 1.3, t, 'sopa'); [dot(170 + 26 * k, 260 - 60 * ((t + .3 * k) % 1), 9, '#8fd3ff', 3) for k in range(8)]
def termo(x, y, h, n, txt, c=ROJO): rect(x - 16, y - h, 32, h, W_, 14, 5); dot(x, y + 14, 28, c, 5); rect(x - 7, y - h * n, 14, h * n + 10, c, 4); stag(*screen(x, y - h * n), txt, c, 24) if 0 else tag(x, y - h - 30, txt, c, 26)
def f9(t, u): corte(t, 1); termo(270, 420, 200, .7, TX['f']); [fuego(110 + 80 * k, 740, .75 + .5 * u, t + k) for k in range(5)]
def f10(t, u): corte(t, lerp(.5, .06, u)); tag(270, 566, TX['stuck'], '#8fd3ff', 30); tag(270, 250, TX['f'], ROJO, 28)
def f11(t, u): corte(t, .05 * (1 - e(u / .2)), e(u)); [arrow((120 + 100 * k, 620), (120 + 100 * k, 500 - 60 * u), ROJO, 11) for k in range(4)]
def f12(t, u): corte(t, 0, .6 + .4 * u); stag(270, 260, TX['done'], VERDE, 46); humo(270, 520, 50 * u, t, 4, '#4a4a58') 
def f13(t, u): gente(270, 440, 1.3, t, look=.4 * sin(t * 3), down=.4); stxt(*screen(270, 210), '?', 90, Y, 5)
def interr(t, on=1, x=270): rect(x - 120, 560, 240, 44, '#39406b', 10, 6); line([(x - 100, 540), (x + 110, 540 - (0 if on else 80))], K, 26); line([(x - 100, 540), (x + 110, 540 - (0 if on else 80))], Y, 16)
def f14(t, u): 
    rect(-60, 120, 260, 700, '#dfe5ee', 20, 8); rect(150, 300, 14, 120, '#8b93a8', 5, 4); q = e(u / .6); iman(*mix((90, 380), (360, 470), q), 1.1, pi / 2); interr(t, 1, 360); fuego(360, 760, .8, t); gente(420, 250, .6, t, smile=1)
def f15(t, u):
    k = min(2, int(u * 3)); olla(270, 470, 1.2, t, 'quemado' if k else 'arroz'); [fuego(150 + 60 * j, 640, .6 + .3 * k, t + j) for j in range(5)]; iman(270, 720, 1.0, -pi / 2); stag(270, 170, [TX['f'], TX['f3'], '!!!'][k], ROJO, 42)
    if k == 2: [fuego(30 + 480 * j, 460, 1.7, t + j) for j in range(2)]
def f16(t, u): cocina(); x, y = 270, 470; iman(x, y, 2.2, pi / 2); [dot(x + k * 40, y - 70, 16, W_, 5) for k in (-1, 1)]; [dot(x + k * 40, y - 66, 7, K) for k in (-1, 1)]; rect(x - 70, y - 220, 140, 80, W_, 40, 6); rect(x - 56, y - 160, 112, 34, W_, 4, 6)
def f17(t, u):
    off = u > .55; x, y = 270, 400; iman(x, y, 2.2, pi / 2); fuego(270, 260 + 0, 0.01, t); q = 0 if not off else e((u - .55) / .3)
    [dot(200 + 48 * k, 640 + 200 * q, 22, '#8b93a8', 5) for k in range(4)]; stag(270, 220, TX['quit'], ROJO, 40) if off else [curve((180 + 60 * k, 600), (200 + 60 * k, 570), (180 + 60 * k, 545), Y, 6) for k in range(4)]
def f18(t, u): iman(150, 420, 1.5, 0); cruz(330, 420, 0.1); [dot(330, 330 + 80 * k, 24, '#8b93a8', 5) for k in range(3)]; stxt(*screen(270, 640), '=/=', 50, ROJO, 4); celula(430, 420, 56, t, '#c7ccd6', 'dormida')
def f19(t, u): 
    body([(150, 460), (390, 460), (360, 660), (180, 660)], '#4a5170', K, 8); oval(270, 462, 118, 28, '#ff9f4a', 6); a = t * 4; line([(270 + 70 * cos(a), 455 + 14 * sin(a)), (330, 220)], '#c98556', 18); termo(450, 560, 240, .62, '215 °F', Y)
def meca(t, son=0., esp=0., agua=1., cal=0.):
    """debajo de la olla: imán pegado al fondo y el muelle que tira hacia abajo"""
    rect(-60, 100, 660, 190, '#23253a', 0, 0); [oval(20 + (k * 57) % 520, 262 - 20 * (k // 10), 20, 10, W_, 3) for k in range(30)]; rect(-60, 290 - 180 * agua, 660, 180 * agua, col('#8fd3ff', .6), 0) if agua > .02 else None
    rect(-60, 290, 660, 36, tuple(round(v) for v in mix((199, 206, 216), (255, 90, 50), cal)), 0, 7); y = 330 + 150 * son; rect(190, y, 160, 60, '#e0392f' if not son else '#8a5a56', 8, 7); stxt(*screen(270, y + 30), TX['mag'], 24 * base.CAM[2], W_, 2); muelle((270, y + 62), (270, 700), 44, 8); rect(150, 700, 240, 30, '#39406b', 6, 6)
def f20(t, u): meca(t); arrow((420, 420), (420, 560), Y, 11); tag(420, 610, TX['spr'], Y, 26)
def f21(t, u): meca(t, 0, 0, .9); [curve((150 + 240 * k, 330), (150 + 240 * k + (k * 2 - 1) * 20, 360), (150 + 240 * k, 392), Y, 6) for k in range(2)]
def f22(t, u): meca(t, 0, 0, max(0, .15 - u), u); k = min(2, int(u * 3)); stag(270, 170, TX['up'][k], ROJO, 46)
def f23(t, u): q = e((u - .15) / .15); meca(t, q, 0, 0, 1 - .5 * q); golpe(430, 480, 60 * (.2 < u < .7), t)
def f24(t, u): cocina(); olla(130, 640, .55, t); [olla(370, 640, 1.05, t)]; celula(270, 330, 0.1, t); rect(170, 240, 200, 110, W_, 50, 5); stxt(*screen(270, 295), 'rice??', 40, K, 0)
def f25(t, u): gente(120, 420, 1.0, t, smile=1, look=.5); cocina(); olla(330, 640, 1.25, t); [golpe(230 + 100 * k, 440 - 40 * (k % 2), 18 + 8 * sin(t * 7 + k), t, W_) for k in range(3)]; humo(330, 500, 50, t, 5, '#ffffff', 200)
def f26(t, u): gente(270, 400, 1.55, t, grimace=.3 * (sin(t * 9) > 0) * (u < .6), down=1 if u > .6 else 0, **ABUELA); cocina(690); olla(270, 740, .8, t)
def f27(t, u): gente(270, 440, 1.6, t, look=0, **ABUELA); cocina(720); olla(270, 780, .8, t); bocadillo(270, 200, TX['burnt'], 34)

C_ = '06-cocina-noche'; C2 = '05-cocina'; M = '57-dentro-maquina'
PLANOS = [plano(f0, C_, 0, (270, 480, 1.0), (300, 500, 1.15)), plano(f1, '09-pasillo-puerta'), plano(f2, C_), plano(f3, C_), plano(f4, C_), plano(f5, C_), plano(f6, C_), plano(f7, '27-ascensor', .2), plano(f8, C_, .3), plano(f9, M, .1), plano(f10, M, .1), plano(f11, M, .1), plano(f12, M, .1), plano(f13, C_),
          plano(f14, C_, .1), plano(f15, C_, .3), plano(f16, C_), plano(f17, M, .1), plano(f18, M, .1), plano(f19, '94-taller-tecnologia', .3), plano(f20, M, .1), plano(f21, M, .1), plano(f22, M, .1), plano(f23, M, .1), plano(f24, C_), plano(f25, C_), plano(f26, C2), plano(f27, C2)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(at(0, .02), 1.2, .014, 0, decay=1, noise=10); note(at(2, .6), .15, .04, 1300); note(at(4, .1), .2, .06, 220, 120, 8)
    note(at(7, .3), .4, .025, 1175, decay=4); note(at(9, .1), 1.4, .012, 0, decay=1, noise=40)
    for a, h in ((.05, 500), (.4, 600), (.7, 760)): note(at(22, a), .15, .025, h)
    note(at(23, .22), .15, .1, 400, 110, 8)
    for a, h in ((.05, 988), (.2, 784)): note(at(25, a), .5, .03, h, decay=4)
