# Escena: el ascensor de los ocho cables. El de al lado solo sabe pulsar un boton. Contador de cables arriba en todos los planos.
from base import *
from piezas import *
TX = {'en': dict(hook='', lob='LOBBY', cab='CABLES', ok='1 IS ENOUGH', spare='SPARES', rope='SPEED ROPE', clack='CLACK!', dots='...', piso='FLOOR')}[LANG]
TIPO = dict(pelo='#3a2b22', piel='#f0b48c', coat='#c2394a')
ACERO, OSC = '#c9ced8', '#23253a'

def cables(t, n, y0=-60, y1=250, rompe=None, q=0., x0=88, dx=52):
    """ocho cables de y0 a y1; quedan n; rompe = indice del que salta y q 0..1 su latigazo"""
    for k in range(8):
        x = x0 + dx * k
        if k == rompe and q > 0:
            for (ya, yb), d in (((y0, lerp((y0 + y1) / 2, y0, .75 * q)), 1), ((lerp((y0 + y1) / 2, y1, .55 * q), y1), -1)):
                p = [(x + d * 70 * q * sin(j * 1.1 + t * 26) * (j / 7 if d > 0 else 1 - j / 7), lerp(ya, yb, j / 7)) for j in range(8)]; line(p, K, 22); line(p, ACERO, 14)
        elif k < n:
            v = 3 * sin(t * 60 + k) * (rompe is not None) * (1 - q); line([(x + v, y0), (x - v, y1)], K, 22); line([(x + v, y0), (x - v, y1)], ACERO, 14); [line([(x - 6, y), (x + 6, y + 12)], '#8b93a8', 4) for y in range(int(y0), int(y1), 24)]
def chispas(x, y, q, n=12, r=170):
    if 0 < q < 1: [line([(x + r * q * cos(a) * (.5 + .5 * ((k * 7) % 5) / 4), y + r * q * sin(a) + 120 * q * q), (x + (r * q + 34 * (1 - q)) * cos(a) * (.5 + .5 * ((k * 7) % 5) / 4), y + (r * q + 34 * (1 - q)) * sin(a) + 120 * q * q)], Y if k % 2 else W_, 9 * (1 - q) + 2) for k, a in enumerate([2 * pi * j / n for j in range(n)])]
def cuenta(n, t=0, q=1): fijo(lambda: _cuenta(n, q))
def _cuenta(n, q):
    base._D[0].rounded_rectangle([v * S for v in (52, 60, 488, 142)], 22 * S, K, Y, 4 * S)
    for k in range(8): x = 88 + 38 * k; _D = base._D[0]; _D.rounded_rectangle([v * S for v in (x - 9, 78, x + 9, 124)], 6 * S, (VERDE if n > 3 else Y if n > 1 else ROJO) if k < n else '#3a3f5c')
    stxt(436, 101, str(n), 56 + 14 * (1 - q), W_, 3)
    base._D[0].rounded_rectangle([v * S for v in (168, 152, 372, 208)], 14 * S, K, ROJO, 4 * S); stxt(270, 180, f"{TX['piso']} {32 + n}", 34, ROJO, 0)   # un piso menos por cada cable
def cabina(y=250, h=560, luz=1., panel=1):
    """cabina abierta por delante: techo, paredes, suelo y botonera"""
    rect(30, y, 480, h, '#d9b98a' if luz else '#6a5a4a', 14, 9); rect(52, y + 34, 436, h - 96, '#8fa3b8' if luz else '#3b4458', 6, 6)
    [line([(52 + 109 * k, y + 34), (52 + 109 * k, y + h - 62)], '#6f8499' if luz else '#2d3547', 5) for k in range(1, 4)]; rect(52, y + h - 66, 436, 40, '#6b4a34', 4, 6)
    rect(180, y + 12, 180, 18, '#fff7c9' if luz else '#4a4f63', 6, 4)
    if panel: rect(424, y + 170, 52, 150, OSC, 8, 5); [dot(450, y + 196 + 33 * k, 12, W_ if k < 3 else ROJO, 3) for k in range(4)]
def hueco(t, v=0.):
    """pared del hueco del ascensor pasando a velocidad v (hacia arriba si caes)"""
    rect(-60, -60, 700, 1100, '#4a4066', 0)
    for k in range(9):
        y = (k * 130 - t * v) % 1170 - 130; rect(-60, y, 700, 14, '#2b2438', 0); [rect(40 + 230 * j + 60 * (k % 2), y + 34, 120, 52, '#463b57', 6, 4) for j in range(2)]
    for x in (14, 508): rect(x, -60, 20, 1100, '#8b93a8', 0, 6)
def yo(x, y, m, t, **k): return gente(x, y, m, t, coat='#2f8f5f', **k)
def el(x, y, m, t, **k): return gente(x, y, m, t, **k, **TIPO)

R1 = .12
def f0(t, u):
    hueco(t, -260); q = e((t + .10) / .22); n = 8 if t < .02 else 7; d = 26 * sin(t * 24) * math.exp(-3.2 * max(0, t - R1)); y = 400 + d + 10 * (t > R1)
    cables(t, 8, -60, y, 3, max(.12, q)); cabina(y, 620); yo(178, y + 235, 1.42, t, eyes=1, scare=1, look=-.2, down=-.7, tilt=-.10 + .05 * sin(t * 20)); el(372, y + 268, 1.15, t, eyes=1, scare=.9, look=.1, down=-.6, tilt=.12)
    chispas(244, 190, (t + .06) / .7, 22, 330); cuenta(n, t, e((t - .05) / .2)) if t > .02 else cuenta(8)
def f1(t, u): hueco(t, -260); cables(t, 7, -60, 250); cabina(); p = abs(sin(t * 13)); el(300, 510, 1.5, t, grimace=.8, look=.8, reachL=(452 - 30 * p, 545), reach=1); yo(110, 560, 1.05, t, look=.9, scare=.35); golpe(452, 549, 44 * (p < .3), t); stag(388, 700, TX['lob'], ROJO, 34); cuenta(7)
def f2(t, u): q = e((u - .06) / .16); hueco(t, -260); cables(t, 7, -60, 330, 6, q); cabina(330); yo(170, 560, 1.15, t, scare=.8 * (u < .5), down=-.5 if u < .5 else .9); el(380, 580, 1.0, t, scare=.6); chispas(400, 130, (u - .08) / .3, 14, 200); cuenta(7 if u < .08 else 6, t, e((u - .08) / .1))
def f3(t, u):
    hueco(t); line([(270, -60), (270, 330)], K, 78); line([(270, -60), (270, 330)], ACERO, 62); [line([(242, y), (298, y + 46)], '#8b93a8', 11) for y in range(-60, 330, 44)]
    cabina(330, 520, 1, 0); [gente(x, 560, .82, t, smile=1, look=.4 * sin(t * 2 + x), **k) for x, k in ((116, TIPO), (220, ABUELA), (322, dict(coat='#2f8f5f')), (426, PAPA))]; stag(270, 235, TX['ok'], VERDE, 38)
def f4(t, u): k = min(2, int(u * 3)); q = e((u * 3 - k) / .5); hueco(t); y = 330 + 12 * sin(t * 40) * (1 - q); cables(t, 6 - k, -60, y, 5 - k, q); cabina(y); yo(170, y + 230, 1.15, t, scare=1, down=-.6); el(380, y + 250, 1.0, t, scare=1, down=-.6); chispas(88 + 52 * (5 - k), 130, (u * 3 - k) / .8, 14, 210); cuenta(5 - k, t, q)
def f5(t, u): p = abs(sin(t * 17)); rect(-60, -60, 700, 1100, '#8fa3b8', 0); rect(300, 180, 210, 560, OSC, 22, 9); [dot(405, 260 + 120 * k, 44, W_, 7) for k in range(3)]; dot(405, 640, 58 + 8 * (1 - p), ROJO, 9); stxt(*screen(405, 640), 'L', 52, W_, 3); el(110, 470, 1.6, t, grimace=1, look=.9, tilt=.12 * p, reachL=(345 - 60 * p, 640), reach=1); golpe(405, 640, 130 * (p < .25), t); dot(405, 640, 50, ROJO, 8) if p < .25 else None; stag(405, 760, TX['lob'], ROJO, 36); cuenta(3)
def f6(t, u): k = min(1, int(u * 2)); q = e((u * 2 - k) / .35); hueco(t); y = 330 + 14 * sin(t * 44) * (1 - q); cables(t, 3 - k, -60, y, 2 - k, q); cabina(y); yo(170, y + 230, 1.15, t, scare=1, down=-.7); el(380, y + 250, 1.0, t, scare=1, down=-.7); chispas(88 + 52 * (2 - k), 130, (u * 2 - k) / .7, 14, 210); cuenta(2 - k, t, q)
def f7(t, u):
    hueco(t); [(line([(x, -60), (x + 20 * sin(t * 3 + k), 205 + 30 * (k % 3))], K, 18), line([(x, -60), (x + 20 * sin(t * 3 + k), 205 + 30 * (k % 3))], '#7d8496', 11)) for k, x in enumerate(range(140, 460, 52))]
    cables(t, 1, -60, 330); cabina(330); yo(190, 560, 1.15, t, look=.4 * sin(t * 2), smile=u > .5); el(380, 580, 1.0, t, grimace=.7); stag(330, 235, TX['spare'], '#9db0ea', 34) if u > .5 else None; cuenta(1)
def f8(t, u): q = e(u / .25); hueco(t); line([(270, -60), (270 + 90 * q * sin(t * 30), lerp(1040, 260, q))], K, 104); line([(270, -60), (270 + 90 * q * sin(t * 30), lerp(1040, 260, q))], ACERO, 84); chispas(270, 480, u / .9, 20, 420); cuenta(0, t, q)
def f9(t, u):
    hueco(t, 2600); [line([(50 + 88 * k, (k * 210 - t * 2900) % 1300 - 240), (50 + 88 * k, (k * 210 - t * 2900) % 1300)], col(W_, .75), 11) for k in range(6)]; y = 230 + 12 * sin(t * 50); cabina(y, 600, 0 if int(t * 12) % 3 == 0 else 1)
    yo(170, y + 190 + 14 * sin(t * 9), 1.25, t, scare=1, tilt=-.3 + .15 * sin(t * 7)); el(375, y + 210 - 14 * sin(t * 8), 1.1, t, scare=1, tilt=.35 + .15 * sin(t * 6)); cuenta(0)
def f10(t, u):
    hueco(t, 1300); x = 440; line([(x, -60), (x, 1020)], K, 20); line([(x, -60), (x, 1020)], Y, 11); R = 128; dot(x - 130, 330, R, '#6b7488', 9); dot(x - 130, 330, R * .72, '#8b93a8', 6); a = t * (7 + 9 * u)
    for k in range(3): b = a + 2 * pi * k / 3; r = 48 + 44 * e(u); line([(x - 130, 330), (x - 130 + r * cos(b), 330 + r * sin(b))], K, 12); dot(x - 130 + r * cos(b), 330 + r * sin(b), 23, Y, 6)
    [(dot(x - 130 + d * 40 - 6, 310, 17, W_, 4), dot(x - 130 + d * 40 + 8 * sin(t * 9), 312, 8, K)) for d in (-1, 1)] if u > .45 else None
    cabina(560 + 8 * sin(t * 40), 460, 1, 0); yo(150, 730, .85, t, scare=1); el(330, 740, .8, t, scare=1); stag(300, 505, TX['rope'], Y, 34)
def f11(t, u):
    q = e((u - .45) / .15); hueco(t, 1700 * (1 - q)); x = 300; line([(x, -60), (x, 1020)], K, 50); line([(x, -60), (x, 1020)], Y, 36); [line([(x - 16, (y - t * 1700 * (1 - q)) % 1080 - 60), (x + 16, (y - t * 1700 * (1 - q)) % 1080 - 34)], '#b98a1f', 7) for y in range(0, 1080, 60)]
    for d in (-1, 1): X = x + d * lerp(210, 74, q); body([(X - 62, 380), (X + 62, 380), (X + 62, 610), (X - 62, 610)], '#6b7488', K, 9); [poly([(X - d * 58, 400 + 52 * k), (X - d * 90, 422 + 52 * k), (X - d * 58, 444 + 52 * k)], ACERO, 4) for k in range(4)]
    chispas(x, 500, (u - .5) / .45, 18, 330); golpe(430, 250, 70 * (.5 < u < .85), t); stxt(*screen(270, 240), TX['clack'], 64, ROJO, 6) if u > .5 else None
def f12(t, u):
    q = e((u - .15) / .15); v = 2200 * (1 - e((u - .3) / .5)); hueco(t, v); y = 90 + 8 * sin(t * 60) * (v > 60); cabina(y, 500, 1); yo(170, y + 215, 1.05, t, scare=1, lap=.3); el(370, y + 230, .95, t, scare=1)
    for d, x in ((-1, 24), (1, 518)): X = x - d * lerp(80, 14, q); poly([(X, 620), (X - d * 96, 640), (X - d * 96, 740), (X, 760)], Y, 9); [poly([(X, 632 + 32 * k), (X + d * 22, 646 + 32 * k), (X, 660 + 32 * k)], ACERO, 3) for k in range(4)]; [line([(x, 690), (x - d * (40 + 90 * ((t * 3 + k * .21) % 1)), 690 - (150 + 40 * k) * ((t * 3 + k * .21) % 1))], Y if k % 2 else ROJO, 8) for k in range(7)] if q > .5 and v > 30 else None
def f13(t, u):
    hueco(t); rect(-60, 505, 700, 50, '#5a4a3a', 0, 7); cabina(200, 600, 1 if u > .3 or int(t * 14) % 2 else 0); yo(170, 470, 1.35, t, look=.8 * (u > .55), eyes=1, step=0); el(372, 480, 1.2, t, look=-.8 * (u > .55), eyes=1); stxt(*screen(270, 262), TX['dots'], 60, W_, 4) if u > .5 else None
def f14(t, u):
    q = e((u - .15) / .4); p = u > .55; rect(-60, -60, 700, 1100, '#8fa3b8', 0); rect(290, 150, 220, 600, OSC, 22, 9); [dot(400, 235 + 125 * k, 46, W_, 7) for k in range(3)]; dot(400, 630, 62, ROJO if not p else '#ff9d8a', 9); stxt(*screen(400, 630), 'L', 56, W_, 3); stag(400, 725, TX['lob'], ROJO, 34)
    yo(60, 560, .95, t, look=1, eyes=1); el(190, 430, 1.5, t, look=.7, smile=p, eyes=1, reachL=(mix((210, 700), (352, 630), q)), reach=1); golpe(400, 630, 40, t) if .55 < u < .65 else None

L3 = [at(4, k / 3) - at(4, 0) for k in range(3)]; L2 = [at(6, k / 2) - at(6, 0) for k in range(2)]
PLANOS = [plano(f0, None, 0, (270, 470, 1.05), (262, 520, 1.16), giro=(-6, 4), golpes=(0., .62)), plano(f1, None), plano(f2, None, golpes=(.15,)), plano(f3, None), plano(f4, None, giro=(3, -3), golpes=L3), plano(f5, None), plano(f6, None, giro=(-3, 3), golpes=L2), plano(f7, None), plano(f8, None, golpes=(0.,)),
          plano(f9, None, giro=(-7, 7), a=(270, 480, 1.04)), plano(f10, None), plano(f11, None, golpes=(at(11, .5) - at(11, 0),)), plano(f12, None, golpes=(at(12, .2) - at(12, 0), at(12, .4) - at(12, 0))), plano(f13, None), plano(f14, None, 0, (270, 480, 1.0), (330, 560, 1.25))]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    def latigo(s, v=.07): note(s, .12, v, 2400, 300, 7); note(s, .2, v * .7, 0, decay=8, noise=3); note(s + .02, .5, v * .5, 190, 60, 5)
    latigo(.02, .1); latigo(at(2, .08)); [latigo(at(4, k / 3)) for k in range(3)]; [latigo(at(6, k / 2)) for k in range(2)]; latigo(at(8, .02), .11)
    [note(at(1, .1 + .12 * k), .05, .04, 1300, decay=9) for k in range(7)]; [note(at(5, .1 + .15 * k), .05, .05, 1300, decay=9) for k in range(6)]; note(at(9, .02), 1.2, .05, 900, 200, 1)
    note(at(11, .5), .2, .09, 1500, 200, 7); note(at(12, .2), 1.4, .05, 0, decay=3, noise=2); note(at(14, .55), .08, .05, 1300, decay=8)
