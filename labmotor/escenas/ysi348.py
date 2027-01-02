# Escena: te pica la nariz y tus uñas miden casi un metro. El picor (nariz roja) sigue en todos los planos; las uñas se parten en el 10.
from base import *
from piezas import *
TX = {'es': dict(hook='', m='90 cm', anos='30 AÑOS', mes='1 MES', seis='6 MESES', ano='1 AÑO', cuatro='4 cm', cinco='5 AÑOS', toc='TOC TOC', msg='hjjkkñ', muerta='MUERTA', viva='VIVA', crac='¡CRAC!', diez='10', puntos='...')}[LANG]
UNA, UNA2, SUELO = '#f6dfa8', '#c99a55', '#c9793f'

def una(x, y, a, L, w=15, enr=0., n=26, c=UNA):
    """uña larga que sale de (x, y) con ángulo a; enr = cuánto se enrosca (radianes al final)"""
    P, q = [(x, y)], a
    for k in range(n): q = a + enr * ((k + 1) / n) ** 1.6; P.append((P[-1][0] + L / n * cos(q), P[-1][1] + L / n * sin(q)))
    for k in range(n): v = w * (1 - .55 * k / n); line(P[k:k + 2], K, v + 8); dot(*P[k + 1], (v + 8) / 2 / 1, K) if enr else None
    for k in range(n): v = w * (1 - .55 * k / n); line(P[k:k + 2], c, v)
    line(P[2:n // 2], col(W_, .6), w * .22); return P[-1]
def manos(x, y, m, t, L, abre=.62, enr=.5, giro=(0., 0.)):
    """las diez uñas, desde las manos levantadas de gente(scare=1)"""
    for side in (-1, 1):
        hx, hy = x + side * 131 * m, y + (55 + 13 * sin(18 * t)) * m
        for k in range(5): una(hx, hy, -pi / 2 + side * (.30 + abre * (k - 1.4) / 2.4) + giro[0 if side < 0 else 1] + .03 * sin(t * 9 + k), L * (1 - .07 * abs(k - 2)), 15 * m, side * enr)
def pica(x, y, m, t, q=1.):
    """la nariz roja que late, con rayitas"""
    r = (21 + 5 * sin(t * 11)) * m * q; dot(x + 2 * m, y + 21 * m, r, '#ff4d3d', 4 * m); dot(x - 5 * m, y + 15 * m, r * .28, col(W_, .8))
    for k in range(5): a = -pi * (.1 + .2 * k); R = (40 + 8 * sin(t * 11)) * m; line([(x + R * cos(a), y + 21 * m + R * sin(a)), (x + (R + 18 * m) * cos(a), y + 21 * m + (R + 18 * m) * sin(a))], ROJO, 7 * m)
def pildora(s, n=56): fijo(lambda: _pildora(s, n))
def _pildora(s, n): w = font(n * S).getlength(s) / S / 2 + 26; base._D[0].rounded_rectangle([v * S for v in (270 - w, 84, 270 + w, 168)], 24 * S, K, Y, 4 * S); stxt(270, 126, s, n, Y, 0)
def yo(x, y, m, t, **k): return gente(x, y, m, t, **k)
def cota(a, b, s): arrow(a, b, W_, 7); arrow(b, a, W_, 7); stag((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, s, Y, 46)

def f0(t, u):
    b = .10 * sin(t * 7); q = e((t + .14) / .2); x, y, m = 236, 500, 1.28
    gente(478, 640 + 46 * e((t - .1) / .2), .82, t, scare=1, look=-.7, down=-.8, eyes=1, **MAMA)
    yo(x, y, m, t, scare=1, eyes=1, down=.8, tilt=b, look=.15 * sin(t * 7)); manos(x, y, m, t, 360 * q, .5, .12, (.10 + .22 * sin(t * 7), .16 + .22 * sin(t * 7))); pica(x + 8 * sin(t * 7), y, m, t, 1.15); pildora(TX['m'], 62)
def f1(t, u):
    rect(60, 540, 420, 190, '#3f7fc0', 30, 8); rect(30, 590, 90, 170, '#3f7fc0', 26, 8); rect(420, 590, 90, 170, '#3f7fc0', 26, 8); yo(270, 470, 1.05, t, sit=1, scare=1, eyes=1, down=.4); manos(270, 470, 1.05, t, 330, 1.1, 1.5, (-.5, .5)); pica(270, 470, 1.05, t)
    pildora(TX['anos']); rect(392, 226, 110, 120, W_, 8, 6); rect(392, 226, 110, 30, ROJO, 6, 6); stxt(*screen(447, 304), str(1 + int(u * 29.9)), 50, K, 0)
def f2(t, u):
    rect(70, 300, 400, 130, '#8a5a34', 20, 8); rect(110, 400, 320, 110, W_, 40, 7); a = .18 * sin(t * 6); yo(270, 440, 1.25, t, sleep=1, eyes=0, tilt=.12 + a * .3)
    for side in (-1, 1): hx = 270 + side * (120 - 40 * abs(sin(t * 6))); dot(hx, 520, 26, SKIN, 5); [una(hx - 16 + 11 * k, 500, -pi / 2 - side * .5, 30, 8) for k in range(4)]
    [line([(206 + 16 * k, 420), (218 + 16 * k, 474)], ROJO, 7) for k in range(3)] if u > .25 else None; [line([(306 + 16 * k, 474), (318 + 16 * k, 420)], ROJO, 7) for k in range(3)] if u > .55 else None
    rect(40, 590, 460, 300, '#5f7fd0', 30, 8); [dot(110 + 80 * k, 660 + 60 * (k % 2), 15, col(W_, .55)) for k in range(5)]; zzz(400, 330, t); pildora(TX['mes'])
def f3(t, u):
    p = abs(sin(t * 9)); rect(120, 220, 270, 520, '#1b2743', 40, 10); rect(142, 262, 226, 420, '#dff3ff', 14); rect(160, 300, 150, 62, VERDE, 16, 5); rect(196, 384, 160, 62, W_, 16, 5); stxt(*screen(276, 415), TX['msg'][:1 + int(u * 6)], 30, K, 0)
    [rect(154 + 34 * (k % 6), 540 + 44 * (k // 6), 27, 34, W_, 6, 3) for k in range(18)]; x, y = 470, 720; tube([(620, 900), (x + 20, y + 20)], SKIN, 92, 7); una(x - 10, y - 8, -pi * .78, 176 + 26 * p, 26, .12)
    golpe(322, 592, 44, t) if p > .8 else None; stxt(*screen(300, 500), TX['toc'], 44, ROJO, 5) if p > .55 else None; pildora(TX['seis'])
def f4(t, u):
    b = 8 * sin(t * 13); rect(60, 300, 420, 560, '#3b62b0', 40, 10); rect(60, 300, 420, 80, '#2d4c8f', 20, 8); line([(270, 380), (270, 860)], '#27427c', 10); dot(286, 342, 34, '#e9c25a', 8); dot(286, 342, 12, '#a77d22')
    for side in (-1, 1):
        hx, hy = 270 + side * (196 + b * side), 470; tube([(270 + side * 420, 700), (hx, hy)], SKIN, 120, 8); dot(hx, hy, 74, SKIN, 8); [una(hx - side * (10 + 24 * k), hy - 56 + 24 * k, -pi / 2 - side * (.55 + .26 * k) + .1 * sin(t * 13 + k), 112, 26) for k in range(4)]
    cota((120, 230), (420, 230), TX['cuatro']) if u > .2 else None; pildora(TX['ano'])
def f5(t, u):
    q = e(u / .7); rect(-60, 690, 700, 400, '#b9783f', 0, 8); tube([(-40, 760), (90, 560)], SKIN, 130, 8); una(120, 520, -.95, 620, 40, 9.4 * q, 60)
    line([(330, 740), (500, 560)], K, 50); line([(330, 740), (500, 560)], Y, 38); poly([(304, 732), (338, 766), (286, 786)], '#ffe2b8', 5); una(300, 700, -2.4, 250, 15, 9 * q, 40, '#e9a45a'); pildora(TX['cinco'])
def f6(t, u): x, y, m = 270, 500, 2.0; w = .14 * sin(t * 10); yo(x, y, m, t, scare=1, eyes=1, down=.9, tilt=w, look=.5 * sin(t * 5)); manos(x, y, m * .8, t, 460, .8, .3, (.35 + .2 * sin(t * 6), -.35 + .2 * sin(t * 6))); pica(x + 8, y - 4, m, t, 1.15 + .25 * u)
def f7(t, u):
    q = 20 * sin(t * 5); dedo(-10, 300, 0, 0) if 0 else None; body([(-60, 420), (200, 380), (330, 440), (360, 540), (330, 640), (200, 700), (-60, 680)], SKIN, K, 10); body([(-60, 560), (120, 540), (200, 580), (120, 640), (-60, 640)], HUESO, K, 7)
    poly([(150, 400), (560 + q, 300), (600 + q, 350), (200, 470)], UNA, 9); line([(210, 412), (540 + q, 330)], col(W_, .8), 9); [celula(90 + 62 * k + .5 * q, 462 - 8 * k, 32, t, '#ff8fa8', 'esfuerzo', k) for k in range(3)]; arrow((230, 530), (360 + q, 480), ROJO, 15)
    stag(430, 250, TX['muerta'], '#c7ccd6', 40); stag(140, 745, TX['viva'], '#ff8fa8', 40) if u > .45 else None
def f8(t, u):
    if u < .5: w = sin(t * 8); x, y, m = 270, 440, 1.55; yo(x, y, m, t, scare=.5, eyes=1, down=.9, look=.8, tilt=.25 + .06 * w); tube([(x + 78, y + 150), (x + 176, y + 74 + 12 * w), (x + 110, y + 250)], '#259b9e', 54, 7); dot(x + 176, y + 74 + 12 * w, 31, '#259b9e', 7); [una(x + 100, y + 262, 1.2 + .2 * k, 270, 15, .4) for k in range(4)]; pica(x + 10, y, m, t)
    else: w = 16 * sin(t * 11); rect(392, 120, 60, 760, '#8a5a34', 0, 9); puerta(452, 140, 220, 700, .1); x, y, m = 300, 470 + w, 1.35; yo(x, y, m, t, scare=.8, eyes=1, look=1, tilt=.18); manos(x, y, m, t, 330, .5, .3, (-.5, -1.1)); pica(x + 62, y, m, t, .9)
def f9(t, u):
    q = e((u - .35) / .3); rect(120, 170, 330, 620, '#1d1a2e', 0, 10); rect(96, 146, 378, 30, '#8a5a34', 4, 8); x, y, m = 130, 470, 1.2; yo(x, y, m, t, scare=1, eyes=1, look=1); [una(x + 150 * m * .9, y + 60, -.45 + .2 * k, 330, 20, .1) for k in range(5)]
    w = lerp(40, 330, q); poly([(450, 176), (450 - w, 176 - 34 * (1 - q)), (450 - w, 790 + 34 * (1 - q)), (450, 790)], '#a86b3c', 9); [poly([(450 - w * .84, yy), (450 - w * .16, yy), (450 - w * .16, yy + 220), (450 - w * .84, yy + 220)], '#8f5830', 6) for yy in (230, 520)]; dot(450 - w + 28, 490, 15, Y, 5); [line([(480 - 10 * k, 250 + 130 * k), (530 - 10 * k, 250 + 130 * k)], W_, 9) for k in range(4)] if u < .7 else None
def f10(t, u):
    golpe(270, 440, 330 * (1.1 - .3 * u), t, Y, 13); golpe(270, 440, 230 * (1.1 - .3 * u), t + 1, W_, 12); q = e(u / .5)
    for k in range(10): a = 2 * pi * k / 10 + .3; r = 60 + 330 * q; una(270 + r * cos(a), 440 + r * sin(a) * 1.1 + 160 * q * q, a + t * (5 if k % 2 else -5), 130, 20, .7)
    stxt(*screen(270, 440), TX['crac'], 92, ROJO, 8)
def f11(t, u):
    [una(60 + 46 * k, 772 - 46 * (k % 3), -.5 + .9 * sin(k * 2.1), 150, 16, 1.1 * (-1) ** k) for k in range(10)]; x, y, m = 270, 420, 1.15; yo(x, y, m, t, scare=1, eyes=1, down=1, look=.6 * sin(t * 2)); [[una(x + s * 131 * m - 20 + 10 * k, y + 46 * m, -pi / 2 - .3 + .15 * k, 16, 9) for k in range(4)] for s in (-1, 1)]; pica(x, y, m, t, .8); pildora(TX['diez'])
def f12(t, u):
    q = e(u / .5); w = u > .6; x, y, m = 270, 470, 1.95; yo(x, y, m, t, eyes=1, look=-.2 if not w else .0, down=.8 * (not w), scare=.35 * (not w), reachL=(lerp(60, 226, q), lerp(840, 530, q)), reach=1); pica(x, y, m, t, 1.1 * (1 - e((u - .5) / .12))) if u < .62 else None
    stxt(*screen(270, 180), TX['puntos'], 90, W_, 6) if u > .72 else None

PLANOS = [plano(f0, '01-salon-dia', 0, (270, 480, 1.0), (262, 480, 1.1), giro=(-6, 4), golpes=(.08, .9)), plano(f1, '01-salon-dia'), plano(f2, '04-dormitorio-manana', .15), plano(f3, '62-cuarto-adolescente', .2), plano(f4, '07-bano', .1), plano(f5, '10-escritorio', .1), plano(f6, '01-salon-dia', 0, (270, 480, 1.0), (270, 500, 1.18), giro=(4, -4)),
          plano(f7, '49-interior-piel'), plano(f8, '09-pasillo-puerta', .1), plano(f9, '09-pasillo-puerta', .1, golpes=(at(9, .62) - at(9, 0),)), plano(f10, '09-pasillo-puerta', .1, giro=(-5, 5), golpes=(0., .25)), plano(f11, '09-pasillo-puerta'), plano(f12, '09-pasillo-puerta', 0, (270, 480, 1.0), (270, 470, 1.15))]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    [note(.04 + .11 * k, .07, .04, 2600 - 120 * (k % 3), 2100, 8) for k in range(6)]; note(.02, .25, .07, 500, 1500, 5)
    [note(at(3, .15 + .17 * k), .05, .06, 1700, decay=9) for k in range(5)]; note(at(5, .05), .9, .04, 400, 1200, 2)
    note(at(9, .5), .3, .1, 130, 50, 5); [note(at(10, 0) + .035 * k, .09, .09, 0, decay=9, noise=2 + k % 3) for k in range(10)]; [note(at(11, .1) + .09 * k, .06, .04, 1500 - 70 * k, decay=9) for k in range(8)]
