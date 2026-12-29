# Escena: la puerta que canta. La tienda (0-3, 5, 18-27) · la etiqueta por dentro (6-17)
from base import *
from piezas import *
TX = {'en': dict(hook='I HAVE A RECEIPT!', paid='PAID', q='???', sing='SING', stop='STOP', listen='LISTEN', none='...', tag_='Sticker', nob='No battery', noc='No chip', ring_='Still ringing', out='Out of tune', month='1 month ago', other='ANOTHER STORE', sorry='Sorry!', quiet='Quiet')}[LANG]
GUA = dict(pelo='#2a2c3d', piel='#c98556', coat='#23253a')

def arco(t, on=0, x1=60, x2=480, y=250, canta=0):
    for x in (x1, x2):
        rect(x - 34, y, 68, 470, '#dfe5ee', 24, 7); rect(x - 20, y + 24, 40, 400, None, 16, 6, '#8b93a8'); rect(x - 24, y - 40, 48, 40, ROJO if on and sin(t * 16) > -.3 else '#8a5a56', 10, 6)
        if on: [dot(x, y - 20, 50 + 30 * k + 20 * ((t * 3) % 1), None, 6, col(ROJO, .7 - .2 * k)) for k in range(3)]
    if canta: [curve((x1 + 60 + 70 * k + 40 * ((t * 1.5) % 1), y + 90), (x1 + 90 + 70 * k + 40 * ((t * 1.5) % 1), y + 220), (x1 + 60 + 70 * k + 40 * ((t * 1.5) % 1), y + 350), col(A, .85), 8) for k in range(4)]
def bolsa(x, y, s, c='#e9b949'): rect(x - 60 * s, y - 80 * s, 120 * s, 150 * s, c, 8 * s, 6 * s); curve((x - 28 * s, y - 80 * s), (x, y - 140 * s), (x + 28 * s, y - 80 * s), K, 8 * s)
def recibo(x, y, s): rect(x - 34 * s, y - 60 * s, 68 * s, 120 * s, W_, 3, 5 * s); [line([(x - 22 * s, y + (-40 + 18 * k) * s), (x + 22 * s, y + (-40 + 18 * k) * s)], '#8b93a8', 5 * s) for k in range(4)]; stxt(*screen(x, y + 42 * s), TX['paid'], 20 * s * base.CAM[2], '#2f8f5a', 0)
def f0(t, u): arco(t, 1); gente(270, 440, 1.5, t, scare=1); bolsa(400, 690, .9); recibo(146, 470, 1.1)
def f1(t, u): 
    [gente(70 + 100 * k, 300 + 30 * (k % 2), .6, t + k, look=(270 - 70 - 100 * k) / 270, **[AMIGO, HERMANO, MAMA, PAPA, ABUELA][k]) for k in range(5)]; gente(270, 590, 1.1, t, scare=.8); [line([(70 + 100 * k, 340), (70 + 100 * k + (200 - 100 * k) * .45, 440)], col(ROJO, .6), 5) for k in range(5)]
def f2(t, u): gente(400, 420, 1.25, t, look=-.5, down=.6, **GUA); gente(130, 470, 1.05, t, look=.5); bolsa(260, 720, 1.1); recibo(270, 560 - 30 * e(u), 1.2)
def f3(t, u): on = u > .5; arco(t, on); gente(lerp(150, 270, e(u / .5)), 460, 1.3, t, step=.7 * (not on), smile=not on, scare=1 if on else 0); bolsa(400, 700, .8)
def f4(t, u): arco(t, 1, 270, 900, 170); [dot(270 + k * 0, 150, 1, K) for k in range(1)]; stxt(*screen(420, 300), TX['q'], 80, Y, 5); gente(110, 560, .9, t, look=.6, down=-.6)
def f5(t, u): 
    arco(t, 0, 270, 900, 200); [dot(270 + k * 14, 180, 0.1, K) for k in (-1, 1)]; k = u < .5
    gente(110, 420, .7, t) ; cruz(110, 420, 60); bolsa(110, 660, .8); cruz(110, 650, 60) ; [stxt(*screen(390 + 50 * (j % 2), 330 + 110 * j + 10 * sin(t * 4 + j)), '♪', 70, A, 4) for j in range(4)] if not k else None
def f6(t, u): arco(t, 0, canta=1); stag(270, 760, TX['sing'], A, 36)
def f7(t, u): s = u < .4; arco(t, 0); stag(270, 420, TX['stop'] if s else TX['listen'], ROJO if s else Y, 48); [curve((110 + 20 * k, 440), (126 + 20 * k, 480), (110 + 20 * k, 520), col(Y, .8), 6) for k in range(2)] if not s else None
def f8(t, u): k = int(t * 6) % 3; arco(t, 0, canta=k == 0); stag(270, 430, [TX['sing'], TX['stop'], TX['listen']][k], [A, ROJO, Y][k], 48)
def f9(t, u): arco(t, 0); [gente(200 + 70 * k, 480 + 10 * k, .8, t + k, step=.6, smile=1, **[AMIGO, ABUELA, MAMA][k]) for k in range(3)]; stxt(*screen(270, 330), TX['none'], 80, W_, 5)
def f10(t, u): rect(120, 200, 300, 420, '#4f9e8f', 16, 8); cartel(270, 290, 230, 60, 'SHAMPOO', 34); rect(210, 430, 170, 70, W_, 8, 6); [line([(226 + 11 * k, 442), (226 + 11 * k, 488)], K, 4 + 3 * (k % 3 == 0)) for k in range(13)]; ring(295, 465, 120, t); tag(295, 660, TX['tag_'], Y, 28)
def etiqueta(t, vib=0., mag=1, x=270, y=430):
    rect(x - 210, y - 100, 420, 200, W_, 20, 9); rect(x - 186, y - 76, 372, 152, '#e6eaf2', 12, 5); a = 16 * vib * sin(t * 50); P = [(x - 160 + 16 * k, y - 26 + a * sin(pi * k / 20)) for k in range(21)]; line(P, K, 30); line(P, '#c7ccd6', 20); rect(x - 160, y + 26, 320, 26, '#8d96a8' if mag else '#5a6070', 4, 5)
    if vib > .1: [line([(x - 160 + 16 * k, y - 26 - a * sin(pi * k / 20) * .8) for k in range(21)], col('#c7ccd6', .5), 8), [curve((x + j * (225 + 24 * k), y - 70), (x + j * (250 + 24 * k), y - 20), (x + j * (225 + 24 * k), y + 30), col(Y, .8), 7) for j in (-1, 1) for k in range(2)]]
def f11(t, u): etiqueta(t); stag(150, 640, TX['nob'], ROJO, 26); stag(400, 640, TX['noc'], ROJO, 26); body([(220, 250), (240, 180), (270, 160), (300, 180), (320, 250)], GOLD, K, 6); dot(270 + 12 * sin(t * 5), 262, 14, '#c7ccd6', 5)
def nota(t, y, f, c, amp=40, n=120, fin=1.): line([(20 + 500 * k / n, y + amp * sin(k / n * f + t * 9)) for k in range(int(n * fin) + 1)], c, 8)
def f12(t, u): nota(t, 260, 40, A); nota(t, 640, 40, Y); etiqueta(t, .3); stxt(*screen(270, 545), '=', 0, Y) if 0 else None
def f13(t, u):
    a, b = u < .35, u < .6; etiqueta(t, 1, y=520); nota(t, 260, 40, A) if b else line([(20, 260), (520, 260)], '#4a5170', 8); stag(270, 360, TX['sing'] if b else TX['ring_'], A if b else Y, 34)
def f14(t, u): line([(20, 250), (520, 250)], '#4a5170', 8); nota(t, 330, 40, Y, 14); etiqueta(t, .5, y=520); arco(t, 1, -60, 600, 130) if u > .6 else None
def f15(t, u): arco(t, 0); [gente(170 + 100 * k, 460, .85, t + k, smile=1, **[AMIGO, ABUELA, MAMA][k]) for k in range(3)]; [bolsa(170 + 100 * k, 710, .55, ['#e85d75', '#7cd992', '#9db0ea'][k]) for k in range(3)]; stxt(*screen(270, 260), '?', 80, Y, 5)
def f16(t, u): rect(-60, 620, 700, 400, '#8a5a34', 0, 7); rect(120, 590, 300, 40, '#23253a', 10, 6); [oval(270, 610, 130 + 24 * k, 14 + 7 * k, None, 5, col(MORADO, .9 - .2 * k)) for k in range(4)]; x = lerp(60, 480, u); rect(x - 60, 440, 120, 140, '#4f9e8f', 12, 7); golpe(x, 600, 40 * (.4 < u < .7), t, MORADO); gente(270, 270, .9, t, down=.8, **MAMA)
def f17(t, u): nota(t, 250, 40, A); etiqueta(t, .0, 0, y=440); nota(t, 640, 17, '#8a6fb0', 22); stag(270, 740, TX['out'], MORADO if 0 else '#c9a2ff', 34)
def f18(t, u): [rect(70 + 150 * k, 420, 110, 160, ['#4f9e8f', '#e9b949', '#9db0ea'][k], 12, 7) for k in range(3)]; [rect(90 + 150 * k, 510, 70, 34, W_, 5, 5) for k in range(3)]; gente(270, 640, .8, t, look=.6 * sin(t * 3), down=-.4, **GUA); stxt(*screen(270, 300), '?', 100, Y, 5)
def f19(t, u): k = min(2, int(u * 3)); arco(t, 0); gente(150, 430, 1.0, t, look=.6, **GUA); x, y = 330, 430 + 14 * sin(t * 8); rect(x - 60, y - 80, 120, 170, ['#4f9e8f', '#e9b949', '#9db0ea'][k], 14, 7); stxt(*screen(x, y), ['SHAMPOO', 'BATTERIES', 'RAZORS'][k], 24, K, 0, 110); tube([(230, 560), (x - 50, y + 40)], '#23253a', 36, 5); stag(330, 700, TX['quiet'], VERDE, 34)
def f20(t, u): arco(t, 1); body([(190, 480), (350, 480), (370, 640), (170, 640)], '#e9b949', K, 7); oval(270, 482, 80, 20, '#5a4420', 6); gente(270, 300, .8, t, scare=1); stxt(*screen(270, 570), '0', 50, K, 0)
def f21(t, u): gente(150, 420, 1.3, t, look=.9, down=.5, eyes=.6, **GUA); gente(400, 460, 1.3, t, scare=.5, look=-.5); ring(400, 620, 90, t)
def f22(t, u): cartel(270, 230, 380, 80, TX['other'], 36, '#c2394a', W_); gente(270, 500, 1.35, t, smile=1); stag(270, 340, TX['month'], Y, 28)
def f23(t, u): 
    body([(60, 260), (480, 260), (520, 760), (20, 760)], '#259b9e', K, 9); poly([(150, 256), (390, 256), (330, 400), (210, 400)], '#1a6f72', 7); rect(190, 330, 160, 110, W_, 6, 6); stxt(*screen(270, 385), 'M', 60, K, 0); q = e(u / .5); etiqueta(t, .7, x=270, y=560) if q > .9 else rect(200, 440, 140, 60 * q, '#e6eaf2', 5, 5)
def f24(t, u): x = lerp(110, 430, u); gente(x, 480, 1.2, t, smile=1, step=.8, look=.5); body([(x - 20, 330), (x, 290), (x + 20, 330)], GOLD, K, 5) if 0 else None; [curve((x + j * (150 + 26 * k), 560), (x + j * (170 + 26 * k), 600), (x + j * (150 + 26 * k), 640), col(Y, .8), 7) for j in (-1, 1) for k in range(2)]
def f25(t, u): gente(150, 420, 1.2, t, smile=1, look=.5, **GUA); gente(410, 440, 1.2, t, look=-.4); etiqueta(t, .4 * 0, x=lerp(200, 330, e(u / .7)), y=660) if 0 else (rect(lerp(200, 330, e(u / .7)) - 50, 630, 100, 44, W_, 8, 6), bocadillo(190, 210, TX['sorry'], 36))
def f26(t, u): q = e(u / .6); gente(270, 430, 1.5, t, smile=1); rect(300, 640, 90, 80, '#1a6f72', 10, 6) if 0 else None; rect(300, lerp(480, 640, q), 100, 44, W_, 8, 6) if q < .97 else None; rect(290, 650, 120, 70, '#1e5066', 12, 6)
def f27(t, u): arco(t, 1, 40, 500); [gente(90 + 90 * k, 300, .5, t + k, look=(180 - 90 * k) / 200, **[AMIGO, HERMANO, MAMA, PAPA, ABUELA][k]) for k in range(5)]; gente(270, 540, 1.3, t, eyes=1, scare=0, grimace=1, look=0)

T = '133-centro-comercial'; M = '57-dentro-maquina'; S_ = '21-supermercado'
PLANOS = [plano(f0, T, .1, (270, 480, 1.0), (270, 470, 1.15)), plano(f1, T), plano(f2, T), plano(f3, T), plano(f4, T, .3), plano(f5, T, .3), plano(f6, T, .5), plano(f7, T, .5), plano(f8, T, .5), plano(f9, T), plano(f10, S_, .3), plano(f11, M, .1), plano(f12, M, .1), plano(f13, M, .1), plano(f14, M, .1), plano(f15, T), plano(f16, S_), plano(f17, M, .1),
          plano(f18, T, .3), plano(f19, T, .1), plano(f20, T), plano(f21, T), plano(f22, '127-tienda-ropa'), plano(f23, T, .4), plano(f24, '17-calle-dia'), plano(f25, T), plano(f26, T), plano(f27, T)]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    for i, a, n in ((0, .01, 4), (3, .5, 3), (4, .05, 3), (14, .6, 2), (20, .05, 4), (27, .05, 5)):
        for k in range(n): note(at(i, a) + .2 * k, .12, .035, 1500 if k % 2 else 1900, decay=.8)
    for i in (6, 8, 12): note(at(i, .1), .5, .014, 1760, decay=1)
    note(at(13, .1), 1.6, .025, 2637, decay=3); note(at(16, .45), .3, .03, 300, 90); note(at(17, .4), .6, .02, 1300, 1180, 2)
    for a in (.2, .52, .85): note(at(19, a), .1, .02, 500)
