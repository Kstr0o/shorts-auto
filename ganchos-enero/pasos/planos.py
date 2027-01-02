# En esta aldea cada paso cuesta un ano. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import pasos
from comun import *
import comun
from pasos import Q, rad, entre

FRASES = ["In this village, every step costs you a year.", "And you just chased a chicken.", "Now you're ninety. And home is twenty steps away.", "So you take the pig.", "And halfway there, the pig retires.", "Then an old man whispers: try it backwards.", "So you do. Eighty. Fifty. Twenty.", "And you feel so good, you don't stop.", "Nine. Four. Oh no.", "Now you're a baby. And nobody moves.", "And then, you see the chicken."]
PAUSA = [.15, .35, .25, .25, .5, .3, .25, .3, .35, .5, 0]
BLOQUES = [(0, 1), (2, 2), (3, 4), (5, 6), (7, 8), (9, 10)]
ENTRA = [0, (0, 1.25, 0), 1, 2, (2, 1.25, 0), 3, 4, (4, .80, 0), 5, (5, 1.5, 0), 6, (6, 1.30, 0), (6, 1.92, 0), 7, 8, (8, .50, 0), (8, 1.10, 0), 9, (9, 1.05, 0), (10, -.30, 0), (10, .62, 0)]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .65)
construir = pasos.Pasos
CAL, FRI, ALB = (255, 226, 190), (190, 214, 255), (255, 190, 130)
CALLE = ('mundo', 'casas', 'puertas', 'hoja', 'nubes', 'edad')


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def cuenta(t, v=5.5): return 1 - en(t * v % 1, 0, .6)
def encorvado(t, k=1., **p):
    """Postura de abuelo: chepa, rodillas dobladas y manos que tiemblan."""
    w = math.sin(t * 19) * k; d = dict(tor=(28 * k, 0), cab=(-20 * k, 0), musI=(20 * k, 4), panI=-34 * k, musD=(20 * k, 4), panD=-34 * k, alto=-1.0 * k, braI=(24 * k + 2 * w, 8), antI=40 * k, braD=(30 * k - 2 * w, 8), antD=50 * k); d.update(p); return d


# ---------- la gallina ----------
def p01(E): E.base('dia', CALLE, 'sg')
def m01(E, t, d):
    """Corres hacia la camara detras de la gallina; a cada paso, un ano mas, y la barba crece."""
    x, n = E.corre(-1.2, 0, 0, t, 53, braI=(78 + 8 * math.sin(t * 25), 6), antI=12, braD=(78 - 8 * math.sin(t * 25), 6), antD=12); E.s.cara(susto=.55, boca=.5); E.pio('g', x + .80, .60, 8, t); E.g.raiz.location.z += .24 + .14 * abs(math.sin(t * 13)); E.g.cara(enfado=1); luz3(E, (x, 0), 1.25, 1., h=1.3); E.mira((x + 3.75, .42, 1.02), (x + .1, .22, 1.27), 24, 3 * math.sin(t * 13)); E.edad(n, E.sobre(E.s), .85, cuenta(t))
def p02(E): E.base('dia', CALLE, 'sgfpb')
def m02(E, t, d):
    """La calle entera quieta a medio paso; solo corres tu."""
    x, n = E.corre(-3.4, .1, 0, t, 62, dx=.46); E.s.cara(susto=.3, boca=.6); E.pio('g', x + 1.0, .3, 8, t); E.estatua('f', -.9, -1.15, 24, t, 0); E.estatua('p', -1.2, 1.25, -26, t, 2); E.estatua('b', -3.3, -1.35, 20, t, 1); m = entre(x, (-3.4, 0), (-1, .2)); [E.gente[k].cara(susto=.9, pena=.5, boca=.3, mira=(a, 0)) for k, a in (('f', .8 * m), ('p', -.8 * m), ('b', .6))]; luz3(E, (-.6, 0), 1.25, 1.3); q = su(t / d); E.mira((me(3.9, 3.7, q), .1, me(1.35, 1.2, q)), (-1., .05, me(1.16, 1.16, q)), 24, me(-2, 2, q)); E.edad(n, E.sobre(E.s), .9, cuenta(t))
def p03(E): E.base('dia', CALLE, 'sg')
def m03(E, t, d):
    """La tienes. La levantas con las dos manos, orgulloso, y la barba se te desenrolla hasta el suelo."""
    k = en(t, .0, .3); u = en(t, .62, .95); n = 89 if t < .62 else 90; w = math.sin(t * 20); s = E.s; s.en(0, 0, 0, 0); s.pose(**encorvado(t, .55, braI=(28, 26), antI=60, braD=(me(60, 168, k) - 90 * u, 14), antD=me(60, 8, k) + 40 * u, cab=(me(-22, 16, u), 0))); s.cara(susto=.2 + .8 * u, boca=.7 * (1 - u), pena=.6 * u, parp=.35 * (1 - u)); E.anos(n); c = 'blanco'; E.bar[c].scale.z = me(.45, 1.25, sal(u)) + .10 * math.sin(min(1, max(0, t - .95) / .4) * 9.4) * (1 - en(t, .95, 1.35)); E.g.en(.22, .52, .62 + .02 * w, -8); E.g.pose(ala=40 + 34 * w, pI=30 * w, pD=-30 * w, cab=-6); E.g.cara(enfado=1); luz3(E, (0, 0), 1.2, 1., h=1.4); q = su(t / d); E.mira((me(3.6, 3.1, q), me(-.3, .1, q), 1.2), (.0, .0, me(1.50, 1.36, q)), 24, me(-3, 2, q)); E.edad(n, E.sobre(s, .30), .8, golpe(t, .62, .3))


# ---------- noventa anos ----------
def p04(E): E.base('dia', CALLE, 's')
def m04(E, t, d):
    """Tu cara de noventa anos, de cerca: entornas los ojos, tiemblas y miras tu numero."""
    k = en(t, .15, .45); w = math.sin(t * 21); s = E.s; s.en(0, 0, 0, 0); s.pose(**encorvado(t, 1, cab=(me(-10, -26, k) + .8 * w, 3 * w * .4, me(4, -6, k)), braD=(66, 14), antD=me(70, 96, k))); s.cara(parp=me(.55, .30, k), pena=.8, boca=.2 + .1 * w); E.anos(90); luz3(E, (.3, 0), .85, .9, h=1.5); q = su(t / d); E.mira((me(2.5, 2.1, q), me(.3, -.1, q), me(1.15, 1.3, q)), (.3, .0, me(1.42, 1.50, q)), 26, me(3, -3, q)); E.edad(90, E.sobre(s, .26), .62 * sal((t + .1) / .3), golpe(t, .0, .3))
def p05(E): E.base('dia', CALLE + ('lapida', 'pala', 'cien'), 'sf')
def m05(E, t, d):
    """Tu casa, al fondo de la calle. A medio camino, en los cien, una lapida con tu nombre; el granjero ya ha cavado."""
    s = E.s; s.en(2.2, .92, 0, 180); s.pose(**encorvado(t, 1)); s.cara(); E.anos(90); E.grupos['lapida'].location = (-1.5, -.42, -.0625); f = E.f; k = en(t, .35, .65); w = math.sin(t * 13); f.en(-1.9, -1.72, 0, 24); f.pose(braI=(18, 10), antI=60, braD=(me(20, 30, k), me(10, 122 + 16 * w, k)), antD=10, cab=(0, 14)); f.cara(boca=.5, parp=.2); h = E.mano(f, 'I'); E.pla.location = (h.x + .05, h.y, h.z + .1); E.pla.rotation_euler = (rad(-8), rad(180), rad(90)); luz3(E, (-1.2, -.3), 1.3, 1.5); q = su(t / d); E.mira((me(6.2, 5.6, q), me(.5, .25, q), me(2.3, 2.1, q)), (-1.2, .16, me(.95, .90, q)), 24, me(-3, 1, q))
    E.edad(90, E.sobre(s, .30), .8); E.dig2.location = (-1.5, -.46, 1.66 + .05 * math.sin(t * 6)); E.dig2.rotation_euler = (0, 0, rad(8)); E.dig2.scale = (max(.01, .74 * sal((t - .2) / .3)),) * 3


# ---------- el cerdo ----------
def _monta(E, x, t, n, v=7., barba=0., alto=.0):
    """Tu encima del cerdo, que trota; el numero es el suyo."""
    c, s = E.c, E.s; f = math.pi * t * v; w = .7 * math.sin(f); z = .06 * abs(math.cos(f)); c.en(x, 0, z, 0); c.pose(p0=34 * w, p1=-34 * w, p2=-34 * w, p3=34 * w, cab=(-6 + 5 * w, 0), tor=(2 * w, 0)); E.ens(E.bac, barba > .03); E.ens(E.cec, barba > .5); E.bac.scale = (1, .8, max(.02, .42 * barba)); E.bac.rotation_euler.y = rad(-20)
    s.en(x - .12, 0, z - .18 + alto, 0); s.pose(**encorvado(t, .7, musI=(84, 34), panI=-64, musD=(84, 34), panD=-64, braI=(46 + 6 * w, 8), antI=24, braD=(46 - 6 * w, 8), antD=24)); s.raiz.location.z = z + .24 + alto; E.anos(90, -30); E.dig3.location = E.sobre(s, .28)
def p06(E): E.base('dia', CALLE + ('noventa',), 'scp')
def m06(E, t, d):
    """Tu, encima del cerdo, a todo trote y encantado. Ahora los anos los cumple el."""
    x = -1.6 + 2.0 * t; v = 7; n = 5 + int(t * v); _monta(E, x, t, n, v); E.s.cara(boca=.8, parp=.4); E.estatua('p', -2.2, -1.5, 20, t, 1); E.p.cara(susto=.7); luz3(E, (x, 0), 1.25, 1.1, h=1.); E.mira((x + 4.3, .75, 1.05), (x + .1, .24, 1.16), 24, 3 * math.sin(t * 11)); E.edad(n, (x + .80, .84, .78), .74, cuenta(t, v)); E.encara(E.dig3, .62)
def p07(E): E.base('dia', CALLE + ('noventa',), 'sc')
def m07(E, t, d):
    """El cerdo va frenando: le sale una barba blanca y jadea."""
    u = t / d; f = 5.5 * t - 2.0 * t * t / d; x = -.9 + .28 * f; n = 17 + int(f); k = en(t, .05, .6); _monta(E, x, f / 7., n, 7., k); E.c.j['cab'].rotation_euler.y += rad(18 * k); E.s.cara(susto=.6 * k, parp=.3 * (1 - k), pena=.4); luz3(E, (x, 0), 1.25, 1., h=.9); E.mira((x + me(4.2, 3.8, su(u)), me(-.5, -.3, u), .85), (x + .25, .24, 1.10), 24, me(3, -2, u)); E.edad(n, (x + .80, .70, .80), .64, 1 - en(f % 1, 0, .6)); E.encara(E.dig3, .62)
def p08(E): E.base('dia', CALLE + ('mecedora',), 'sc')
def m08(E, t, d):
    """El cerdo se jubila: en la mecedora, con su barba, balanceandose. Tu lo miras."""
    a = 9 * math.sin(t * 4.2); m = E.mec; m.location = (.2, .42, -.0625); m.rotation_euler = (0, rad(a), rad(-10)); c = E.c; bpy.context.view_layer.update(); p = m.matrix_world @ Vector((-.06, 0, .60)); c.en(p.x, p.y, .6, -10); c.raiz.location.z = p.z - .05; c.pose(cuerpo=-64 + a, p0=(30, 8), p1=(30, 8), p2=(-18, 10), p3=(-18, 10), cab=(58 - .4 * a, 0)); E.ens(E.bac, True); E.ens(E.cec, True); E.bac.scale = (1, 1, .8); E.bac.rotation_euler.y = rad(8)
    s = E.s; k = en(t, .2, .5); s.en(-.35, -.62, 0, me(0, 20, k)); s.pose(**encorvado(t, 1, cab=(me(-16, -2, k), me(0, 34, k)), braI=(16, 10), antI=14, braD=(16, 10), antD=14)); s.cara(parp=.45, pena=.4, mira=.7 * k); E.anos(90); luz3(E, (.1, .1), 1.2, 1., h=1.); q = su(t / d); E.mira((me(3.5, 3.1, q), me(-.2, .15, q), 1.15), (.0, .0, me(1.00, 1.04, q)), 24, me(-3, 2, q)); E.edad(20, (0, 0, -50))


# ---------- el viejo ----------
def p09(E): E.base('dia', CALLE, 'sv')
def m09(E, t, d):
    """Un viejo con mas barba que tu se acerca a tu oreja."""
    k = en(t, .05, .5); w = math.sin(t * 15); s, v = E.s, E.v; s.en(0, -.40, 0, 6); s.pose(**encorvado(t, 1, cab=(-16, me(0, -8, k), 0))); s.cara(parp=me(.45, .0, k), susto=.5 * k, mira=.9 * k, pena=.3); E.anos(90); v.en(me(-.45, -.16, k), me(1.05, .62, k), 0, me(-30, -46, k)); v.pose(tor=(me(8, 24, k), 0), cab=(me(-4, -12, k) + 1.5 * w, 0), braD=(40, 10), antD=70, braI=(me(30, 92, k), 4), antI=me(40, 66, k)); v.cara(parp=.35, boca=.25 + .25 * abs(w)); luz3(E, (.1, 0), 1., .9, h=1.5); q = su(t / d); E.mira((me(3.3, 2.9, q), me(.1, -.1, q), 1.28), (.0, .10, me(1.34, 1.36, q)), 24, me(3, -2, q)); E.edad(90, (0, 0, -50))
def p10(E): E.base('dia', CALLE, 'v')
def m10(E, t, d):
    """Su dedo, dando marcha atras; y te guina un ojo."""
    w = math.sin(t * 9); v = E.v; v.en(0, 0, 0, 0); v.pose(tor=(14, 0), cab=(-10, 8 * w * .4, 5), braD=(112 + 12 * w, 14), antD=44 + 22 * math.cos(t * 9), braI=(20, 8), antI=50); k = en(t, .55, .7) * (1 - en(t, 1.0, 1.15)); v.cara(boca=.35, parp=.2); v.par[1].hide_render = k < .04; v.par[1].scale.z = max(.02, k * 1.1); luz3(E, (.2, 0), .9, .9, h=1.5); q = su(t / d); E.mira((me(3.3, 2.9, q), me(-.3, .0, q), 1.35), (.15, -.08, me(1.62, 1.64, q)), 24, me(-4, 3, q)); E.edad(97, E.sobre(v, .46), .62)


# ---------- marcha atras ----------
def _atras(E, t, n0, x0, v, **p):
    return E.corre(x0, 0, 0, t, n0, v, dx=-.26, sg=-1, sopla=16, **p)
def p11(E): E.base('dia', CALLE, 'sf')
def m11(E, t, d):
    """Primer paso atras, con miedo. Ochenta y nueve. Otro. Y otro."""
    x, n = _atras(E, t, 86, .9, 6); E.s.cara(susto=.5, mira=-.3, pena=.2); E.estatua('f', -2.4, 1.35, -20, t, 1); E.f.cara(susto=.9); luz3(E, (x, 0), 1.2, 1., h=1.3); q = t / d; E.mira((3.6, me(.5, .2, q), 1.05), (x * .8, .05, 1.28), 24, me(3, 0, q)); E.edad(n, E.sobre(E.s), .85, cuenta(t, 6))
def p12(E): E.base('dia', CALLE, 'sp')
def m12(E, t, d):
    """Cincuenta: la barba se encoge, la chepa se va."""
    x, n = _atras(E, t, 51, .5, 6.5, tor=(2, 0), cab=(0, 0)); E.s.cara(susto=.2, boca=.5); E.estatua('p', -2.2, -1.3, 20, t, 2); E.p.cara(susto=.9, boca=.4); luz3(E, (x, 0), 1.2, 1., h=1.4); q = t / d; E.mira((3.2, me(-.5, -.2, q), 1.15), (x * .8, .0, 1.34), 24, me(-3, 0, q)); E.edad(n, E.sobre(E.s), .85, cuenta(t, 6.5))
def p13(E): E.base('dia', CALLE, 'sfp')
def m13(E, t, d):
    """Veinte. Saltas."""
    k = en(t, .12, .36); z = .55 * math.sin(math.pi * min(1, max(0, (t - .1) / .55))) if t < .65 else 0; x, n = _atras(E, min(t, .24), 21, .2, 6); s = E.s; s.pose(braI=(20, me(10, 150, k)), antI=10, braD=(20, me(10, 150, k)), antD=10, musI=(30 * k, 16 * k), panI=-60 * k, musD=(8 * k, 16 * k), panD=-50 * k, cab=(-8 * k, 0)); s.raiz.location.z += z; s.cara(boca=1, susto=.45); E.anos(n); E.estatua('f', -2.5, 1.35, -20, t, 1); E.f.cara(boca=.6, susto=.3); E.estatua('p', -2.3, -1.35, 20, t, 0); E.p.cara(boca=.6, susto=.3); luz3(E, (0, 0), 1.3, 1.1, h=1.4); q = su(t / d); E.mira((me(4.2, 3.8, q), .2, .95), (.0, .0, me(1.35, 1.55, q)), 24, me(2, -2, q)); E.edad(n, E.sobre(s), .9, cuenta(t, 6))
def p14(E): E.base('dia', CALLE, 'sfpbv')
def m14(E, t, d):
    """Bailas hacia atras por toda la calle. Los vecinos aplauden y luego dejan de aplaudir."""
    v = 4.2; f = math.pi * t * v; w = math.sin(f); x, n = E.corre(1.6, 0, 0, t, 18, v, dx=-.24, sg=-1, braI=(20 + 40 * w, 60 + 40 * abs(w)), antI=40, braD=(20 - 40 * w, 60 + 40 * abs(w)), antD=40, tor=(-6, 16 * w, 6 * w), cab=(0, -14 * w, -8 * w)); E.s.raiz.rotation_euler.z = rad(20 * math.sin(f / 2)); E.s.cara(boca=.9, parp=.9 if t < d * .8 else 0); k = en(t, d * .5, d * .7); a = abs(math.sin(t * 15))
    for i, (q, px, py, g) in enumerate((('f', -1.5, -1.5, 30), ('p', -1.7, 1.5, -30), ('b', -3.0, -1.1, 14), ('v', -3.1, 1.15, -14))): r = E.gente[q]; r.en(px, py, 0, g); r.pose(braI=(66, me(4 - 18 * a, 30, k)), antI=me(40, 20, k), braD=(66, me(4 - 18 * a, 30, k)), antD=me(40, 20, k), tor=(4, 0), cab=(0, 0)); r.cara(boca=me(.5, .9, k), susto=.9 * k, parp=.3 * (1 - k), pena=.5 * k)
    luz3(E, (-.4, 0), 1.3, 1.3); q = su(t / d); E.mira((me(5.2, 4.3, q), me(.5, -.1, q), me(1.6, 1.25, q)), (me(-.4, -.9, q), 0, me(1.12, 1.02, q)), 24, me(-3, 2, q)); E.edad(n, E.sobre(E.s), .85, cuenta(t, v))


# ---------- el bebe ----------
def p15(E): E.base('dia', CALLE, 'sp')
def m15(E, t, d):
    """Nueve."""
    x, n = _atras(E, t, 12, .6, 8, dx=-.16) if 0 else E.corre(.6, 0, 0, t, 10, 4., dx=-.20, sg=-1, tor=(0, 0), cab=(-4, 0)); E.s.cara(boca=.8, susto=.2); E.estatua('p', -1.5, 1.2, -22, t, 1, tor=(20, 0)); E.p.cara(susto=1, boca=.8); luz3(E, (x, 0), 1.2, .9, h=1.); E.mira((3.0, -.3, .85), (x * .7, .1, 1.02), 24, -3); E.edad(n, E.sobre(E.s, .28), .7, cuenta(t, 4.))
def p16(E): E.base('dia', CALLE, 'sb')
def m16(E, t, d):
    """Cuatro."""
    x, n = E.corre(.4, 0, 0, t, 4, 3.5, dx=-.12, sg=-1, tor=(0, 0), cab=(-4, 0)); E.s.cara(boca=.3, susto=.6); E.estatua('b', -1.3, -1.0, 22, t, 2); E.b.cara(susto=1, boca=.8); luz3(E, (x, 0), 1.2, .8, h=.8); E.mira((2.6, .3, .7), (x * .7, .0, .82), 24, 3); E.edad(max(n, 3), E.sobre(E.s, .24), .62, cuenta(t, 3.5))
def p17(E): E.base('dia', CALLE, 's')
def m17(E, t, d):
    """Oh, no. Un bebe con panal se mira las manos."""
    k = en(t, .0, .25); w = math.sin(t * 9); s = E.s; s.en(0, 0, 0, 0); s.pose(braI=(me(20, 82, k), 16), antI=50 + 6 * w, braD=(me(20, 82, k), 16), antD=50 - 6 * w, cab=(me(0, 14, k) - 18 * en(t, .45, .62), 0), tor=(4 * w * .3, 0)); s.cara(susto=1, boca=.35 * en(t, .45, .6), pena=.5); E.anos(1); luz3(E, (0, 0), .9, .55, h=.7); q = su(t / d); E.mira((me(1.55, 1.25, q), me(-.25, 0, q), me(.55, .6, q)), (.0, .0, me(.60, .64, q)), 24, me(-5, 2, q)); E.edad(1, E.sobre(s, .20), .42, golpe(t, 0, .3))
def _corro(E, t, k=0.):
    """Todos en corro, quietos, con las manos hacia el bebe."""
    for i, (n, x, y, g) in enumerate((('f', -1.0, -1.05, 42), ('p', -1.0, 1.05, -42), ('b', -1.7, -.42, 14), ('v', -1.75, .48, -14))): r = E.gente[n]; w = math.sin(t * 21 + i * 2); r.en(x, y, 0, g); r.pose(tor=(26, 0), cab=(-4, 0), braI=(58 + 2 * w, 12), antI=10, braD=(58 - 2 * w, 12), antD=10, musI=(18, 6), panI=-30, musD=(-6, 6), panD=-14, alto=-.6); r.cara(susto=1, pena=.7, boca=.25)
def _sienta(E, t, **p):
    s = E.s; s.en(.1, 0, 0, 0); s.pose(**{**dict(alto=-9.4, musI=(86, 20), panI=-6, musD=(86, 20), panD=-6, braI=(30, 14), antI=20, braD=(30, 14), antD=20), **p}); E.anos(1)
def p18(E): E.base('dia', CALLE, 'sfpbv')
def m18(E, t, d):
    """Un bebe sentado en la calle y toda la aldea agachada alrededor."""
    w = math.sin(t * 10); _corro(E, t); _sienta(E, t, braI=(40 + 30 * w, 20), braD=(40 - 30 * w, 20), cab=(0, 10 * math.sin(t * 4))); E.s.cara(boca=.5); luz3(E, (-.2, 0), 1.25, 1.1, h=.9); q = su(t / d); E.mira((me(3.7, 3.2, q), me(-.3, .1, q), me(1.15, .95, q)), (-.45, 0, me(.74, .66, q)), 24, me(3, -2, q)); E.edad(1, E.sobre(E.s, .20), .5)
def p19(E): E.base('dia', CALLE, 'sfpbv')
def m19(E, t, d):
    """Desde detras del bebe: cuatro caras aterradas que no respiran."""
    _corro(E, t); _sienta(E, t); E.s.raiz.location.x = .25; E.s.raiz.rotation_euler.z = rad(180); E.s.cara(); luz3(E, (-.6, 0), 1.25, 1.1, h=1.2); q = su(t / d); E.mira((me(2.1, 1.7, q), me(.35, .15, q), me(.80, .74, q)), (-1.0, .0, me(.98, 1.0, q)), 20, me(-2, 2, q)); E.edad(1, (0, 0, -50))
def p20(E): E.base('dia', CALLE, 'sg')
def m20(E, t, d):
    """Pasa la gallina por delante. Los ojos del bebe se abren."""
    k = en(t, .25, .5); y = me(-1.25, -.66, su(t / (d * .8))); _sienta(E, t, cab=(-4, me(0, -26, k)), braI=(me(20, 70, k), 20), braD=(me(20, 70, k), 20)); E.s.raiz.location.x = -.3; E.s.cara(susto=k, boca=.8 * k, mira=-.8 * k); E.pio('g', .05, y, me(90, 30, en(t, d * .6, d * .85)), t, .6); E.g.cara(enfado=0); luz3(E, (0, 0), 1., .6, h=.6); q = su(t / d); E.mira((me(2.3, 2.0, q), me(-.2, .1, q), .50), (-.1, -.06, me(.56, .60, q)), 24, me(-4, 3, q)); E.edad(1, E.sobre(E.s, .18), .42)
def p21(E): E.base('dia', CALLE, 'sgfp')
def m21(E, t, d):
    """Y echas a correr detras. Dos. Tres. Cuatro. Los vecinos se llevan las manos a la cabeza."""
    x, n = E.corre(-1.5, 0, 0, t, 2, 6, dx=.36, braI=(78, 10), antI=12, braD=(78, 10), antD=12); E.s.cara(boca=1, susto=.3); E.pio('g', x + .95, .58, 8, t); E.g.raiz.location.z += .10 * abs(math.sin(t * 13)); E.g.cara(enfado=1); w = math.sin(t * 17)
    for q, y, g in (('f', -1.1, 20), ('p', 1.15, -20)): r = E.gente[q]; r.en(-2.5, y, 0, g); r.pose(braI=(60, 128 + 5 * w), antI=100, braD=(60, 128 - 5 * w), antD=100, tor=(6, 0)); r.cara(susto=1, boca=1)
    luz3(E, (x, 0), 1.25, 1., h=1.); h = entre(n, (2, 11), (.72, 1.2)); E.mira((x + 3.75, .42, 1.02), (x + .1, .20, me(.95, 1.24, t / d)), 24, 3 * math.sin(t * 13)); E.edad(n, E.sobre(E.s, .28), .7, cuenta(t, 6))


def _dos(m):
    """Dos pasadas: lo que mira a la camara usa la del fotograma y no la del plano anterior."""
    def f(E, t, d): m(E, t, d); m(E, t, d)
    return f
PLANOS = {'p%02d' % k: (globals()['p%02d' % k], _dos(globals()['m%02d' % k])) for k in range(1, 22)}
