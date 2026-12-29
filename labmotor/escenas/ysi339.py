# Escena: el cinturón que dice que no. En el coche (0-7, 13-15, 18, 20, 22-27) · el carrete por dentro (8-12, 16-17, 19, 21)
from base import *
from piezas import *
TX = {'en': dict(hook='COME ON!!', no='NO.', no2='NO!!', scared='AAH! CRASH?', strap='1900s', loose='LOOSE', wall='WALL', slow='SLOW', fast='FAST', inch='2 inches', ball='Ball', w1='Watches the car', w2='Watches you', late='LATE!', click='CLICK')}[LANG]
CIN = '#3d4a78'

def asiento(x=270): rect(x - 130, 250, 260, 330, '#6b4a3a', 50, 8); rect(x - 80, 170, 160, 110, '#6b4a3a', 40, 7); rect(x - 150, 540, 300, 260, '#7d5844', 40, 8)
def cinta(P, w=30): line(P, K, w + 10); line(P, CIN, w); line(P, '#5b6ba8', w * .3)
def f0(t, u): 
    coche_t = 0; asiento(320); j = 5 * sin(t * 28); gente(300, 400, 1.55, t, grimace=1, reachL=(150 + j, 520), reach=1, look=-.4); cinta([(60, 170), (150 + j, 520)], 34); rect(20, 120, 80, 100, '#23253a', 14, 7); golpe(70, 250, 44, t, ROJO); rect(410, 40, 0, 0, K); rect(-60, -60, 700, 140, '#c2394a', 0, 8); body([(400, 20), (470, 20), (462, 82), (408, 82)], W_, K, 6)
def f1(t, u): j = 14 * sin(t * 30); rect(170, 130, 200, 230, '#23253a', 30, 8); [dot(270 + k * 44, 220, 24, W_, 6) for k in (-1, 1)]; [dot(270 + k * 44, 226, 11, K) for k in (-1, 1)]; [line([(270 + k * 74, 186), (270 + k * 24, 204)], W_, 9) for k in (-1, 1)]; line([(230, 300), (310, 300)], W_, 10); cinta([(270, 360), (270 + j, 900)], 90); tube([(560, 800), (300 + j, 640)], '#259b9e', 60, 6); dot(290 + j, 630, 46, SKIN, 6); bocadillo(420, 460, TX['no'] if u < .5 else TX['no2'], 50 if u < .5 else 66, (-1, -1))
def f2(t, u): j = 4 * sin(t * 40); rect(170 + j, 190, 200, 230, '#23253a', 30, 8); [dot(270 + j + k * 44, 290, 30, W_, 6) for k in (-1, 1)]; [dot(270 + j + k * 44, 292, 9, K) for k in (-1, 1)]; oval(270 + j, 372, 22, 26, W_); cinta([(270 + j, 420), (270, 900)], 90); bocadillo(270, 540, TX['scared'], 38, (0, -1))
def f3(t, u): asiento(); gente(270, 400, 1.5, t, grimace=.5, look=.7, eyes=1); cinta([(110, 590), (430, 590)], 44); rect(250, 566, 50, 50, GOLD, 6, 6); rect(440, 330, 90, 60, '#23253a', 8, 6); [dot(462 + 44 * k, 360, 12, Y, 4) for k in range(2)]; stag(130, 180, TX['strap'], Y, 26)
def f4(t, u): asiento(); gente(270, 400, 1.5, t, smile=1); [cinta(P, 30) for P in ([(60, 800), (90, 660), (160, 700)], [(480, 800), (450, 670), (390, 710)])]; [stxt(*screen(420 + 30 * sin(t * 2), 240), '♪', 60, Y, 4)]
def f5(t, u): q = .5 + .5 * sin(t * 2.2); asiento(160); gente(230 + 90 * q, 420, 1.35, t, smile=1, tilt=.12 * q); cinta([(70, 210), (150 + 90 * q, 560), (290 + 90 * q, 670)], 34); rect(30, 150, 84, 110, '#23253a', 14, 7); a = q * 6; dot(72, 205, 32, '#5b6ba8', 6); line([(72, 205), (72 + 28 * cos(a), 205 + 28 * sin(a))], K, 6)
def f6(t, u): q = e((u - .45) / .25); asiento(130); gente(200 + 190 * q, 420 + 30 * q, 1.35, t, smile=q < .1, scare=q, tilt=.5 * q); cinta([(70, 210), (120 + 190 * q, 560 + 40 * q), (260 + 190 * q, 680)], 34); rect(30, 150, 84, 110, '#23253a', 14, 7); (golpe(480, 430, 90, t), None) if q > .8 else None
def f7(t, u): cinta(smooth([(60, 300), (150, 380), (240, 300), (330, 380), (470, 300)], closed=False), 46); stag(270, 220, TX['loose'], VERDE, 36); rect(80, 520, 380, 190, '#a8563c', 4, 8); [line([(80, 567 + 47 * k), (460, 567 + 47 * k)], K, 5) for k in range(3)]; [line([(130 + 90 * j + 45 * (k % 2), 520 + 47 * k), (130 + 90 * j + 45 * (k % 2), 567 + 47 * k)], K, 5) for k in range(4) for j in range(4) if 130 + 90 * j + 45 * (k % 2) < 455]; stag(270, 470, TX['wall'], ROJO, 36)
def f8(t, u): gente(270, 640, .9, t, eyes=1, scare=.6); celula(270, 340, 0.1, t); rect(170, 180, 200, 230, '#23253a', 30, 8); [dot(270 + k * 44, 270, 28, W_, 6) for k in (-1, 1)]; [dot(270 + k * 44 + 12 * sin(t * 4), 270, 12, K) for k in (-1, 1)]; stxt(*screen(420, 200), '?', 70, Y, 5)
def carrete(t, w, pesas=0., traba=0, x=270, y=430, s=1.):
    """rueda dentada fija por fuera, tambor que gira con dos pesas"""
    n = 24; P = []
    for k in range(2 * n): a = pi * k / n; r = (196 if k % 2 else 166) * s; P.append((x + r * cos(a), y + r * sin(a)))
    dot(x, y, 226 * s, '#c7ccd6', 8 * s); poly(P, '#23253a', 6 * s); a = w; dot(x, y, 112 * s, '#5b6ba8', 7 * s); dot(x, y, 30 * s, '#c7ccd6', 6 * s)
    for k in range(3): b = a + k * 2 * pi / 3; r = lerp(96, 146, pesas) * s; X, Yy = x + r * cos(b), y + r * sin(b); line([(x + 60 * s * cos(b - .5), y + 60 * s * sin(b - .5)), (X, Yy)], K, 18 * s); line([(x + 60 * s * cos(b - .5), y + 60 * s * sin(b - .5)), (X, Yy)], '#8b93a8', 10 * s); dot(X, Yy, 27 * s, Y, 6 * s)
    if traba: golpe(x + 160 * s, y - 90 * s, 50 * s, t, ROJO)
def f9(t, u): 
    s = u < .5; gente(150, 400, 1.0, t, smile=s, scare=0 if s else 1, tilt=.1 if s else .5); q = (t * (.35 if s else 2.2)) % 1; cinta([(330, 200), (330, 760)], 70); [line([(300, 200 + ((560 * q + 112 * k) % 560)), (360, 200 + ((560 * q + 112 * k) % 560))], W_, 7) for k in range(5)]; stag(400 + 40, 180, TX['slow'] if s else TX['fast'], VERDE if s else ROJO, 34)
def f10(t, u): carrete(t, t * .8, 0); stag(270, 160, TX['slow'], VERDE, 34)
def f11(t, u): 
    if u < .55: carrete(t, t * 9, e(u / .3)); stag(270, 160, TX['fast'], ROJO, 34)
    else: a0 = t * 4; dot(270, 640, 210, '#c2394a', 8); poly([(60, 420), (270, 280), (480, 420)], Y, 8); rect(258, 420, 24, 220, '#c7ccd6', 0, 5); [gente(270 + 190 * cos(a0 + k * 2.1), 480 + 30 * sin(a0 + k * 2.1), .42, t, scare=1, tilt=.5 * cos(a0 + k * 2.1), **[HERMANO, AMIGO, MAMA][k]) for k in range(3)]
def f12(t, u): carrete(t, .4 + 3 * min(u, .12), 1, u > .12)
def f13(t, u): gente(270, 440, 1.6, t, smile=u < .55, eyes=0 if u < .55 else 1, look=.5 if u > .55 else 0)
def f14(t, u): asiento(120); x = lerp(180, 300, u); gente(x, 420, 1.35, t, scare=1, tilt=.35 * u); [line([(x - 230 - 20 * k, 330 + 70 * k), (x - 150 - 20 * k, 330 + 70 * k)], W_, 8) for k in range(4)]; cinta([(40, 210), (x - 80, 560), (x + 60, 680)], 34)
def f15(t, u): asiento(100); gente(240, 420, 1.35, t, scare=1, tilt=.25); dot(500, 520, 110, None, 34); dot(500, 520, 107, None, 22, '#39406b'); [line([(x, 250), (x, 640)], Y, 6) for x in (372, 420)]; arrow((330, 680), (372, 680), Y, 6) if 0 else None; line([(372, 660), (420, 660)], Y, 10); stag(400, 710, TX['inch'], Y, 30)
def f16(t, u): coche(270, 600, 1.4, t, '#c2394a'); [oval(270 + 0, 380, 90 + 40 * k, 44 + 16 * k, None, 6, col(A, .8 - .25 * k)) for k in range(3)]; dot(270, 380, 40, W_, 7); dot(270 + 10 * sin(t * 2), 392, 16, K); gente(90, 270, .5, t); cruz(90, 280, 50)
def copa(t, q=0., inc=0.):
    """la bola en su copa: q 0..1 rueda por la pared y levanta la palanca hacia los dientes"""
    R = lambda a, b: (270 + a * cos(inc) - b * sin(inc), 520 + a * sin(inc) + b * cos(inc))
    [poly([(60 + 70 * k, 150), (130 + 70 * k, 150), (95 + 70 * k, 214)], '#c7ccd6', 6) for k in range(6)]; rect(40, 110, 460, 44, '#c7ccd6', 6, 7)
    line([R(-190, -40), R(-150, 60), R(-60, 110), R(60, 110), R(150, 60), R(190, -40)], K, 34); line([R(-190, -40), R(-150, 60), R(-60, 110), R(60, 110), R(150, 60), R(190, -40)], '#8b93a8', 22)
    b = R(120 * q, 40 - 50 * q * q); dot(*b, 56, '#9aa0ad', 7); dot(b[0] - 18, b[1] - 18, 13, W_); a = lerp(330, 236, q); line([(60, 360), (270 + 60 * q, a)], K, 32); line([(60, 360), (270 + 60 * q, a)], Y, 20); dot(60, 360, 18, '#c7ccd6', 6)
def f17(t, u): copa(t, .06 * sin(t * 3)); tag(270, 690, TX['ball'], W_, 28)
def f18(t, u): q = e((u - .15) / .3); copa(t, q); golpe(310, 200, 60 * (q > .95), t, ROJO); [line([(40, 740 + 20 * k), (150, 740 + 20 * k)], ROJO, 8) for k in range(2)] if u < .4 else None
def f19(t, u): asiento(); gente(270, 400, 1.5, t, smile=0, eyes=1); cinta([(60, 230), (170, 560), (380, 690)], 38); golpe(80, 240, 50, t); cinta([(110, 640), (430, 640)], 36)
def f20(t, u): poly([(-60, 640), (600, 400), (600, 1100), (-60, 1100)], '#5a6178', 8); line([(-60, 640), (600, 400)], VERDE, 12); x, y = 290, 512; s = 1.0; coche(x, y, s, 0, '#c2394a', 0); dot(120, 300, 70, '#23253a', 6); line([(66, 310), (90, 340), (150, 318), (170, 282)], '#c7ccd6', 9); dot(108, 322, 15, '#9aa0ad', 4)
def f21(t, u): [(rect(130 + 210 * k - 60, 330, 160, 190, '#23253a', 26, 8), [dot(150 + 210 * k + j * 34, 410, 22, W_, 5) for j in (-1, 1)], [dot(150 + 210 * k + j * 34 + (-8 if k == 0 else 8), 410 + (8 if k else -4), 10, K) for j in (-1, 1)], rect(96 + 210 * k, 296, 108, 42, '#4f7fd8', 10, 6)) for k in range(2)]; tag(150, 570, TX['w1'], A, 23); tag(380, 620, TX['w2'], Y, 23)
def f22(t, u): coche(150, 420, .8, 0, '#c2394a', 0); golpe(270, 380, 60, t, ROJO); stxt(*screen(390, 330), '=', 90, Y, 5) if 0 else None; gente(400, 470, .95, t, scare=.7, step=1); stag(400, 780, TX['late'], ROJO, 30); stxt(*screen(270, 640), '= ?', 60, Y, 5)
def f23(t, u): asiento(); gente(270, 400, 1.55, t, eyes=0, smile=0); cinta([(110, 200), (110 + 40 * (1 - e(u)), 420)], 34); [curve((330 + 26 * k, 480), (380 + 30 * k, 470 + 8 * sin(t * 3)), (410 + 34 * k, 490), col(W_, .8), 7) for k in range(2)]
def f24(t, u): asiento(); gente(270, 400, 1.55, t, eyes=.5, smile=1, reachL=(lerp(120, 230, u), lerp(300, 560, u)), reach=1); cinta([(100, 190), (lerp(120, 230, u), lerp(300, 560, u))], 34)
def f25(t, u): q = e(u / .3); rect(270, 400, 200, 230, '#23253a', 20, 8); rect(300, 430, 140, 60, ROJO, 10, 6); x = lerp(60, 200, q); rect(x - 90, 520, 130, 60, CIN, 6, 7); rect(x + 40, 526, 80, 48, '#c7ccd6', 6, 6); (golpe(280, 550, 70, t), stag(270, 260, TX['click'], VERDE, 50)) if q > .95 else None
def f26(t, u): asiento(); gente(270, 400, 1.55, t, smile=1); cinta([(60, 230), (170, 560), (380, 690)], 38); rect(-60, -60, 700, 130, '#c2394a', 0, 8)
def f27(t, u): coche(270, 640, 1.7, t, '#c2394a'); x, y = 262, 392; b = 3 * abs(sin(t * 14)); body([(x - 34, y - 60 - b), (x + 34, y - 60 - b), (x + 26, y - b), (x - 26, y - b)], W_, K, 7); rect(x - 38, y - 74 - b, 76, 18, '#8a5a34', 6, 6); humo(x, y - 80, 20, t, 3, '#ffffff', 90); [line([(20 - 0 * k, 560 + 40 * k), (-60 + 140, 560 + 40 * k)], W_, 7) for k in range(0)]; ring(x, y - 36, 80, t)

C = '14-garaje'; M = '57-dentro-maquina'; R_ = '174-calle-verano'
PLANOS = [plano(f0, C, .1, (270, 480, 1.0), (250, 480, 1.12)), plano(f1, C, .4), plano(f2, C, .4), plano(f3, '154-carretera-desierto'), plano(f4, '154-carretera-desierto'), plano(f5, R_, .1), plano(f6, R_, .1), plano(f7, M, .1), plano(f8, C, .3), plano(f9, M, .1), plano(f10, M, .1), plano(f11, M, .1), plano(f12, M, .1), plano(f13, C), plano(f14, R_, .1), plano(f15, R_, .1),
          plano(f16, R_, .3), plano(f17, M, .1), plano(f18, M, .1), plano(f19, R_, .1), plano(f20, '33-montana-cima', .1), plano(f21, M, .1), plano(f22, R_, .4), plano(f23, C, .1), plano(f24, C, .1), plano(f25, C, .4), plano(f26, C, .1), plano(f27, R_, 0, (270, 480, 1.0), (265, 400, 1.35))]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    for i, a in ((0, .02), (0, .4), (1, .05), (1, .5), (12, .12), (18, .45), (19, .1)): note(at(i, a), .12, .08, 700, 180, 8)
    note(at(6, .65), .4, .09, 0, decay=7, noise=8); note(at(11, .05), .8, .02, 200, 900, 1); note(at(23, .1), .9, .014, 0, decay=2, noise=30)
    note(at(25, .3), .1, .1, 1500, 900, 9); note(at(27, .1), 1.2, .02, 90, 160, 1)
