# Escena: el semáforo que no te ve. El cruce de noche (0-4, 16-27) · los inventos (5-9) · la espira bajo el asfalto (10-14, 18-22)
from base import *
from piezas import *
TX = {'en': dict(hook='HELLO?? GREEN??', nocar='NOBODY', crack='A crack?', clock='0:30', btn='CLICK', loop='Wire', note_='One steady note', car='CAR!', ele='NOT METAL', metal='METAL', air='mostly air', strong='Strongest here', ghost='GHOST')}[LANG]
YO = dict(coat='#e0a02e')

def semaforo(x, y, s, luz='r', t=0, tela=0):
    rect(x - 10 * s, y, 20 * s, 700, '#4a5170', 4, 5 * s); rect(x - 52 * s, y - 150 * s, 104 * s, 290 * s, '#23253a', 24 * s, 7 * s)
    for k, (n, c, o) in enumerate([('r', '#ff4a4a', '#5a2a34'), ('y', '#ffcf55', '#5a4a2a'), ('g', '#5fe08a', '#1f4a34')]):
        yy = y + (-98 + 92 * k) * s
        if n == luz: dot(x, yy, 58 * s, col(c, .3))
        dot(x, yy, 36 * s, c if n == luz else o, 5 * s)
    if tela: [line([(x - 52 * s, y - 150 * s), (x - 52 * s - 60 * s * sin(k * .5), y - 150 * s + 100 * s * cos(k * .5) - 60 * s)], col(W_, .7), 3) for k in range(4)]; line([(x - 70 * s, y - 150 * s), (x - 70 * s, y - 60 * s + 12 * sin(t * 2))], col(W_, .8), 3); dot(x - 70 * s, y - 50 * s + 12 * sin(t * 2), 11 * s, K)
def bici(x, y, s, t, v=0.):
    P = lambda a, b: (x + a * s, y + b * s)
    for k in (-78, 78): dot(*P(k, -50), 50 * s, None, 9 * s); dot(*P(k, -50), 50 * s, None, 4 * s, '#c7ccd6'); [line([P(k, -50), P(k + 44 * cos(t * 6 * v + j * pi / 3), -50 + 44 * sin(t * 6 * v + j * pi / 3))], '#8b93a8', 3 * s) for j in range(6)]
    line([P(-78, -50), P(-20, -50), P(40, -120), P(-40, -120), P(-78, -50)], K, 17 * s); line([P(-78, -50), P(-20, -50), P(40, -120), P(-40, -120), P(-78, -50)], '#e0392f', 10 * s); line([P(-40, -120), P(-20, -50)], '#e0392f', 10 * s); line([P(78, -50), P(50, -140), P(74, -156)], K, 15 * s); line([P(78, -50), P(50, -140), P(74, -156)], '#e0392f', 8 * s); line([P(-62, -138), P(-22, -138)], K, 15 * s)
def yob(x, y, m, t, v=0., **k):
    """tú en la bici; (x, y) = suelo"""
    bici(x, y, 1.5 * m, t, v); gente(x - 20 * m, y - 390 * m, 1.05 * m, t, **{**YO, **k})
def lluvia(t): [line([((k * 71 + t * 60) % 560 - 10, (k * 137 + t * 760) % 860), ((k * 71 + t * 60) % 560 - 18, (k * 137 + t * 760) % 860 + 34)], col('#9dc8f0', .6), 4) for k in range(26)]
def f0(t, u): semaforo(430, 330, 1.25, 'r', t, 1); yob(190, 780, 1.0, t, look=.6, down=-.7, grimace=.4); lluvia(t)
def f1(t, u): semaforo(270, 340, 2.0, 'r', t); [dot(270 + k * 26, 144 + 0, 11, W_, 4) for k in ()]; gente(90, 700, .55, t, look=.5, down=-.8, **YO); stxt(*screen(440, 180), '...', 60, W_, 4); lluvia(t)
def f2(t, u): yob(270, 740, .85, t, look=sin(t * 2), eyes=.6); stag(270, 170, TX['nocar'], Y, 40); lluvia(t)
def f3(t, u): semaforo(440, 330, 1.0, 'r', t); yob(200, 780, 1.0, t, look=.6, down=-.5, scare=1 if u < .5 else 0); lluvia(t); stxt(*screen(330, 500 + 8 * sin(t * 12)), 'RING! RING!', 34, Y, 4) if u > .5 else None
def asf(t, osc=0): 
    poly([(120, 160), (420, 160), (640, 1000), (-100, 1000)], '#3f4358', 0); [line([(270, 170 + 120 * k), (270, 220 + 130 * k)], W_, 8 + 2 * k) for k in ()]
def espira(t, on=0, c='#15151f'):
    P = [(170, 330), (370, 330), (430, 680), (110, 680)]; line(P + [P[0]], c, 13); line([(430, 640), (560, 620)], c, 11)
    if on: line(P + [P[0]], col(A, .55 + .4 * sin(t * 9)), 7)
def f4(t, u): asf(t); espira(t); q = u; [arrow((60, 260), (150, 320), Y, 11)]; ring(270, 505, 220, t)
def f5(t, u): asf(t); espira(t); gente(420, 330, .75, t, smile=1, **PAPA); rect(320, 560, 0, 0, K); cartel(200, 250, 220, 66, TX['crack'], 34) if u < .5 else cruz(270, 500, 120)
def f6(t, u): semaforo(130, 330, 1.1, 'r', t); reloj(390, 270, 90, t * .3); [coche(330 + 120 * k, 740, .62, 0, ['#4f7fd8', '#c2394a'][k], 0) for k in range(2)]; zzz(360, 620, t); stag(390, 400, TX['clock'], Y, 30)
def f7(t, u): rect(-60, 700, 700, 300, '#3f4358', 0, 7); q = abs(sin(u * 5)); rect(230, 676 + 16 * (u > .5), 110, 34, ROJO, 10, 6); coche(lerp(20, 280, e(u / .5)), 700, 1.1, t, '#4f7fd8'); (golpe(330, 640, 50, t), stag(270, 330, TX['btn'], ROJO, 46)) if u > .5 else None
def f8(t, u): 
    rect(-60, 700, 700, 300, '#dfe8f0', 0, 7); x = lerp(-60, 420, u); body([(x - 150, 690), (x - 150, 560), (x - 40, 550), (x - 20, 470), (x + 60, 470), (x + 70, 690)], '#e9b949', K, 7); rect(x - 14, 490, 54, 60, '#bfe6f2', 5, 5); body([(x + 76, 520), (x + 120, 600), (x + 80, 710), (x + 104, 720), (x + 150, 610), (x + 96, 510)], '#8b93a8', K, 6); [dot(x + k, 690, 32, '#2a2c3d', 6) for k in (-110, 20)]; rect(x + 120, 620 - 20 * abs(sin(t * 9)), 80, 30, ROJO, 9, 6); [dot((k * 83 + t * 20) % 560, (k * 97 + t * 130) % 700, 7, W_) for k in range(24)]
def camara(x, y, s): rect(x - 90 * s, y - 50 * s, 180 * s, 100 * s, '#dfe5ee', 16 * s, 7 * s); dot(x + 96 * s, y, 42 * s, '#23253a', 7 * s); dot(x + 100 * s, y, 20 * s, '#4f8f9e', 4 * s)
def f9(t, u): 
    camara(230, 380, 1.5); 
    if u < .62: [dot(60 + 90 * k + 30 * sin(t + k), 330 + 60 * (k % 3), 80, col('#dfe5ee', .5)) for k in range(6)]
    else: x, y = 378, 380; [line([(x, y), (x + 92 * cos(k * pi / 4 + .3 + .1 * sin(t * 6)), y + 92 * sin(k * pi / 4 + .3))], K, 9) for k in range(8)]; dot(x, y, 42, '#3a2a4a', 6); [dot(x + k * 14, y - 8, 9, W_, 3) for k in (-1, 1)]
def f10(t, u): k = min(2, int(u * 3)); gente(270, 620, .9, t, look=.3 * sin(t * 3), **YO); [(rect(60 + 150 * j, 270, 124, 124, '#23253a', 18, 7), [lambda: (rect(82 + 150 * j, 340, 80, 26, ROJO, 8, 5)), lambda: [dot(100 + 150 * j + 20 * q, 330 + 10 * (q % 2), 12, '#7a5a34', 3) for q in range(4)], lambda: (oval(122 + 150 * j, 330, 40, 22, W_, 5), dot(122 + 150 * j, 330, 12, K))][j](), cruz(122 + 150 * j, 332, 46, ROJO, 13)) for j in range(k + 1)]
def f11(t, u): asf(t); q = e(u / .7) * 4; P = [(170, 330), (370, 330), (430, 680), (110, 680), (170, 330)]; n = min(3, int(q)); L = P[:n + 1] + [mix(P[n], P[n + 1], min(1, q - n))]; line(L, '#15151f', 15); line(L, '#d98a3a', 7); golpe(*L[-1], 34, t, W_) if u < .7 else stag(270, 750, TX['loop'], '#d98a3a', 32)
def onda(t, y, amp, f, c=A): line([(20 + 5 * k, y + amp * sin(k * f + t * 8)) for k in range(101)], c, 9)
def f12(t, u): asf(t); espira(t, 1); onda(t, 230, 26, .4); stag(270, 780, TX['note_'], A, 28)
def f13(t, u): asf(t); espira(t, 1); q = e(u / .5); coche(270, lerp(-60, 640, q), 1.5, t, '#c2394a', 1 - q); onda(t, 230, lerp(26, 34, q), lerp(.4, .75, q), Y if q > .8 else A)
def f14(t, u): 
    rect(-60, 180, 700, 500, '#8a5a34', 0, 8); dot(130, 430, 110, '#23150f', 9)
    for k in range(6): y = 350 + 32 * k; am = 14 * math.exp(-3 * u) * (k == 2) + (3 if k != 2 else 2); line([(-20 + 6 * j, y + am * sin(j * .3) * sin(t * 40)) for j in range(100)], '#dfe5ee', 4 + k * .7)
    tube([(420, 900), (360, 440)], SKIN, 70, 6) if u > .3 else None
def f15(t, u): rect(110, 250, 200, 420, '#8b93a8', 14, 9); [dot(210 + k * 40, 340, 26, W_, 6) for k in (-1, 1)]; [dot(210 + k * 40 + 6, 344, 12, K) for k in (-1, 1)]; onda(t, 480, 20, .75, Y) if 0 else line([(140 + 4 * k, 470 + 20 * sin(k * .75 + t * 8)) for k in range(36)], Y, 8); bocadillo(420, 280, TX['car'], 40, (-1, 1)); semaforo(440, 560, .8, 'r' if u < .5 else 'g')
def f16(t, u): 
    rect(-60, 720, 700, 300, '#3f4358', 0, 7); line([(110, 740), (430, 740)], col(A, .8), 9); x, y = 270, 560; body([(x - 150, y - 90), (x - 40, y - 140), (x + 90, y - 110), (x + 130, y), (x + 120, y + 70), (x - 140, y + 70)], '#9aa0b8', K, 8); [rect(x + k, y + 40, 52, 120, '#9aa0b8', 12, 7) for k in (-134, -70, 20, 76)]; dot(x - 150, y - 60, 84, '#9aa0b8', 8); body([(x - 130, y - 130), (x - 60, y - 120), (x - 54, y - 20), (x - 110, y)], '#7f86a0', K, 6); tube(smooth([(x - 220, y - 40), (x - 240, y + 40), (x - 220, y + 90 + 8 * sin(t * 3))], closed=False), '#9aa0b8', 32, 6); dot(x - 180, y - 76, 9, K); semaforo(450, 260, .7, 'r', t); stag(200, 260, TX['ele'], ROJO, 30)
def f17(t, u): rect(-60, 700, 700, 300, '#3f4358', 0, 7); rect(110, 620, 320, 60, '#aab2c4', 8, 8); [arrow((160 + 110 * k, 520), (160 + 110 * k, 600), Y, 11) for k in range(3)]; stag(270, 440, TX['metal'], '#c7ccd6', 46); line([(110, 730), (430, 730)], col(A, .6 + .4 * sin(t * 9)), 10)
def f18(t, u): yob(270, 760, 1.0, t, eyes=.5); lluvia(t); arrow((270, 170), (270, 240), Y, 14)
def f19(t, u): bici(200, 560, 1.4, t); q = e(u / .4); x, y = 420, 480; body([(x - 70, y + 20), (x, y - 40), (x + 70, y + 20)], '#e9c98a', K, 6); rect(x - 74, y + 18, 148, 20, VERDE, 8, 5); rect(x - 70, y + 36, 140, 22, '#e85d75', 5, 5); rect(x - 72, y + 56, 144, 30, '#e9c98a', 10, 6); [gota(x - 60 + 40 * k, y + 110 + 50 * ((t + k * .3) % 1), 9) for k in range(4)]; lluvia(t); stag(200, 640, TX['air'], W_, 26)
def f20(t, u): asf(t); espira(t, 1); onda(t, 230, 26, .4); o = .5 + .3 * sin(t * 4); x, y = 270, 520; body([(x - 70, y + 120), (x - 76, y - 40), (x, y - 120), (x + 76, y - 40), (x + 70, y + 120), (x + 36, y + 90), (x, y + 124), (x - 36, y + 90)], col('#ffffff', o), '#9db0ea', 6); [dot(x + k * 28, y - 34, 13, K) for k in (-1, 1)]; stag(270, 770, TX['ghost'], W_, 34)
def f21(t, u): asf(t); espira(t, 1); [[dot(170 + 200 * k + (-12 if not k else 12) * j / 4 * 4, 330 + 80 * j + 10, 16 + 6 * sin(t * 7 + j), col(Y, .75)) for j in range(5)] for k in range(2)]; arrow((490, 330), (410, 420), Y, 12); tag(430, 280, TX['strong'], Y, 26, dx=-40)
def f22(t, u): asf(t); espira(t, 1); y = lerp(880, 690, e(u / .7)); x = 395; [oval(x + 16 + (y0 - 520) * .16, y0 + (y - 690), 13, 54, None, 9) for y0 in (440, 620)]; line([(x + 4, 440 + y - 690), (x + 32, 620 + y - 690)], '#e0392f', 13); gente(x + 14, 430 + (y - 690), .42, t, look=0, down=.8, **YO); arrow((300, 700), (380, 640), VERDE, 10)
def f23(t, u): rect(-60, 660, 700, 400, '#3f4358', 0, 7); line([(30, 680), (510, 680)], '#15151f', 18); line([(30, 680), (510, 680)], col(A, .6 + .4 * sin(t * 9)), 8); [(dot(150 + 240 * k, 540, 118, None, 20), dot(150 + 240 * k, 540, 118, None, 10, '#dfe5ee'), [oval(150 + 240 * k, 668, 60 + 26 * j, 14 + 7 * j, None, 5, col(Y, .8 - .2 * j)) for j in range(3)]) for k in range(2)]
def f24(t, u): onda(t, 420, 26 + 10 * e(u), .4 + .06 * e((u - .3) / .3), Y); onda(t, 420, 26, .4, col(A, .35)); rect(60, 560, 420, 60, '#23253a', 12, 6); a = lerp(-.1, .25, e((u - .3) / .3)) + .05 * sin(t * 20); line([(270, 740), (270 + 150 * sin(a), 740 - 150 * cos(a))], ROJO, 10)
def f25(t, u): semaforo(170, 380, 1.5, 'y' if u < .55 else 'r', t); semaforo(410, 380, 1.5, 'r', t); arrow((170, 90 + 90), (170, 130), Y, 1) if 0 else None
def f26(t, u): semaforo(440, 330, 1.2, 'g' if u > .05 else 'r', t); yob(190, 780, 1.0, t, scare=1, smile=1, eyes=1, look=.3); [golpe(60 + 130 * k, 200 + 60 * (k % 2), 22, t + k, [Y, VERDE, ROJO][k]) for k in range(3)]
def f27(t, u): 
    r = u > .72; semaforo(440, 330, 1.2, 'r' if r else 'g', t); yob(190, 780, 1.0, t, tilt=.35 * sin(u * 9) * (not r) if u > .3 else 0, smile=not r, eyes=0 if .35 < u < .68 else 1, scare=.5 if r else 0, look=.6 if r else 0); stxt(*screen(170, 250), 'RING!', 38, Y, 4) if u < .3 else None

N_ = '18-calle-noche-lluvia'; P_ = '176-calle-apagon'; I = '55-bajo-tierra'
PLANOS = [plano(f0, N_, .1, (270, 480, 1.0), (300, 460, 1.15)), plano(f1, N_, .1), plano(f2, N_, .1), plano(f3, N_, .1), plano(f4, P_, .2), plano(f5, P_, .2), plano(f6, '156-autopista-noche', .1), plano(f7, '17-calle-dia'), plano(f8, '173-calle-nevada'), plano(f9, '172-calle-niebla'), plano(f10, '94-taller-tecnologia', .3), plano(f11, P_, .2),
          plano(f12, P_, .2), plano(f13, P_, .2), plano(f14, '95-sala-musica', .2), plano(f15, P_, .2), plano(f16, P_), plano(f17, P_, .2), plano(f18, N_, .1), plano(f19, N_, .2), plano(f20, P_, .3), plano(f21, P_, .2), plano(f22, P_, .2), plano(f23, P_, .3), plano(f24, '57-dentro-maquina', .1),
          plano(f25, N_, .1), plano(f26, N_, .1), plano(f27, N_, .1)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(0, 5, .007, 0, decay=.5, noise=3)
    for k in range(3): note(at(3, .55 + .13 * k), .25, .03, 2400, decay=5)
    note(at(7, .5), .1, .08, 1200, 500, 8); note(at(8, .2), .9, .03, 0, decay=2, noise=30); note(at(12, .05), 1.6, .018, 220, decay=.8); note(at(13, .1), 1.4, .02, 220, 300, 1)
    note(at(14, .1), .9, .035, 330, decay=3); note(at(24, .1), 1.0, .02, 220, 235, 1); note(at(26, .05), .2, .03, 784); note(at(26, .2), .4, .03, 1175); note(at(27, .72), .5, .05, 300, 120, 3)
