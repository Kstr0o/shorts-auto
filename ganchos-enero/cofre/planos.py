# En esta aldea nadie abre su cofre. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import cofre
from comun import *
import comun
from cofre import Q, rad, EC, GI

FRASES = ["In this village, nobody opens their chest.", "And yours is already open.", "Just a crack. And there's a light on in there.", "So the whole street piles on top of it.", "And you wait until they're all asleep.", "And you look.", "It's a village. A tiny one.", "With a tiny chest. And a tiny you, looking in.", "So you poke him.", "And something pokes you.", "You look up. And it's you.", "So you close the lid. Slowly. Slowly.", "Because yours is closing, too."]
PAUSA = [.2, .3, .35, .35, .3, .45, .6, .35, .45, .55, .9, .35, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 10), (11, 12)]
ENTRA = [0, (0, 1.15, 0), 1, 2, (2, .95, 0), 3, 4, 5, 6, (6, .95, 0), 7, (7, 1.2, 0), 8, 9, 10, (10, .62, 0), 11, (11, 1.4, 0), 12]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .45)
construir = cofre.Aldea
CAL, FRI, ALB, ORO = (255, 226, 190), (190, 214, 255), (255, 190, 130), (255, 206, 120)
CALLE = ('mundo', 'casas', 'puertas', 'hoja', 'nubes'); ZZ = tuple('zz%d' % k for k in range(9)); OTR = ('otro0', 'otro1', 'otro2'); GIG = ('mundo', 'casas', 'puertas', 'hoja', 'ventanas', 'paredes')


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def quieto(s, x, y, g, t, f=0., z=0, **p): r_ = math.sin(t * 2.2 + f); s.en(x, y, z, g); d = dict(braI=(8 + 3 * r_, 7), braD=(8 - 3 * r_, 7), antI=16, antD=16, tor=(2 + 1.5 * r_, 0), cab=(3 * r_, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def asoma(s, t, k=1., **p):
    """Steve inclinado sobre el cofre, con las manos en el borde."""
    d = dict(tor=(26 * k, 0), cab=(6 * k, 0), braI=(58 * k, 12), antI=26 * k, braD=(58 * k, 12), antD=26 * k, musI=(10 * k, 4), musD=(-8 * k, 4)); d.update(p); s.pose(**d)
CX, CY = .75, .0


# ---------- el cofre ----------
def p01(E): E.base('dia', CALLE + ('cofre',), 'sfpb')
def m01(E, t, d):
    """Abres el cofre: sale luz. Tres vecinos gritan, tiran de ti y empujan la tapa hacia abajo."""
    w, u = math.sin(t * 24), math.sin(t * 9); k = .27 + .10 * u; E.abre_cofre(t + 3, .95, -.05, k); s = E.s; s.en(-.22, .10 + .05 * u, 0, 0); asoma(s, t, 1, tor=(12 - 12 * (.5 + .5 * u), 4 * u), cab=(0, 6 * u), braI=(66, 16), braD=(66, 16)); s.cara(susto=.7, boca=.3)
    for n, x, y, g, a in (('f', -.50, -1.02, 44, 1), ('p', -.50, 1.02, -44, -1), ('b', -1.15, .10, 2, 0)): r = E.gente[n]; r.en(x - .08 * u, y, 0, g); r.pose(tor=(-10 + 8 * u, 0), cab=(6, 0), braI=(84 + 4 * w, -8), antI=10, braD=(84 - 4 * w, -8), antD=10, musI=(-20, 8), musD=(22, 8), panD=-14); r.cara(susto=1, boca=1, pena=.5)
    luz3(E, (0, 0), 1.2, 1.1, h=1.4); q = su(t / d); E.mira((me(4.4, 3.9, q), me(.3, .1, q), me(2.15, 2.05, q)), (-.1, .0, me(1.12, 1.14, q)), 24, me(-3, 2, q))
def p02(E): E.base('dia', CALLE + OTR, 'fpb')
def m02(E, t, d):
    """Cada vecino, sentado encima de su cofre, con los brazos cruzados. El del medio niega con la cabeza."""
    for i, (n, x, y, g) in enumerate((('f', -.5, -1.15, 12), ('b', .1, .0, 0), ('p', -.5, 1.15, -12))): E.otr[i].en(x, y, -.0625, g, .05 * max(0, math.sin(t * 13 + i * 2)) * (i != 1) * 0, 1.05); r = E.gente[n]; r.en(x - .10, y, .46 + .03 * math.sin(t * 8 + i), g); r.pose(musI=(86, 10), musD=(86, 10), braI=(44, -20), antI=84, braD=(44, -20), antD=84, tor=(4, 0), cab=(6, (26 if i == 1 else 8) * math.sin(t * (9 if i == 1 else 3) + i))); r.cara(enfado=1, parp=.2)
    luz3(E, (0, 0), 1.25, 1.1, h=1.3); q = su(t / d); E.mira((me(4.5, 3.9, q), me(-.4, .2, q), 1.35), (-.2, .0, me(1.22, 1.26, q)), 24, me(3, -2, q))
def p03(E): E.base('dia', CALLE + ('cofre',), 'sf')
def m03(E, t, d):
    """Tu cofre, a tu espalda, entreabierto y brillando. Te giras despacio."""
    k = en(t, .3, .7); E.abre_cofre(t + 3, .85, -.42, .13 + .03 * math.sin(t * 6), g=0, fuerza=1.6); s = E.s; s.en(-.35, .50, 0, me(40, -22, k)); s.pose(cab=(me(0, 16, k), me(10, -24, k)), tor=(me(0, 8, k), 0), braI=(10, me(6, 30, k)), braD=(me(8, 30, k), me(6, 24, k)), antI=16, antD=30); s.cara(susto=.9 * k, mira=-.6 * k, boca=.4 * k); f = E.f; w = math.sin(t * 19); f.en(-1.9, -1.0, 0, 16); f.pose(braI=(70, 120 + 5 * w), antI=100, braD=(80, 6), antD=6, tor=(4, 0)); f.cara(susto=1, boca=.8); luz3(E, (0, 0), 1.1, 1., h=1.1); q = su(t / d); E.mira((me(3.9, 3.3, q), me(.4, .05, q), 1.25), (.0, .02, me(1.14, 1.04, q)), 24, me(-3, 2, q))
def p04(E): E.base('ocaso', CALLE + ('cofre',), 's')
def m04(E, t, d):
    """De cerca: la rendija. Algo pasa por delante de la luz."""
    E.abre_cofre(t + 3, 0, 0, .12 + .05 * en(t, .2, .9) + .012 * math.sin(t * 17), g=0, fuerza=2.2); E.s.en(0, 0, -60); luz3(E, (0, 0), .45, .6, ALB, FRI, h=.7); foco(E.k2, (1.9, .3, .55), (0, 0, .75), 14, ORO, .5); q = su(t / d); E.mira((me(2.3, 1.75, q), me(.55, .15, q), me(.95, .86, q)), (.2, .0, me(.76, .80, q)), 26, me(5, -2, q))
def p05(E): E.base('ocaso', CALLE + ('cofre',), 's')
def m05(E, t, d):
    """Tu cara, con una raya de luz que te cruza los ojos. Te acercas."""
    k = su(t / d); s = E.s; E.abre_cofre(t + 3, .72, .0, .16 + .03 * math.sin(t * 7), fuerza=1.3); s.en(-.48 + .12 * k, 0, 0, 0); asoma(s, t, 1, tor=(me(24, 36, k), 0), cab=(me(-8, -16, k), 8 * math.sin(t * 3))); s.cara(susto=.75, boca=.25, mira=.5 * math.sin(t * 6)); luz3(E, (0, 0), .8, .9, ALB, FRI, h=1.5); E.mira((me(2.9, 2.5, k), me(-.35, .05, k), 1.52), (-.1, .0, me(1.34, 1.30, k)), 26, me(-4, 2, k))


# ---------- el monton ----------
def _monton(E, t, L, dorm=0.):
    """Todos encima del cofre, unos sobre otros. L: cuanto ha caido cada uno, de 0 a 1."""
    E.cof.en(0, 0, -.0625, 90, 0., EC); w = lambda i: math.sin(t * (2.2 if dorm else 13) + i * 1.7) * (.4 if dorm else 1); cae = lambda i: 3.2 * (1 - min(1, L[i])) ** 2
    def y(n, i, x, y_, z, g, **p): q = E.gente[n]; q.en(x, y_, z + cae(i) - .05 * math.exp(-((L[i] - 1.25) / .15) ** 2), g); q.pose(**p); return q
    f = y('f', 0, -.02, -.30, .48, 8, musI=(86, 14), musD=(86, 14), braI=(40, -10 + 3 * w(0)), antI=70, braD=(40, -10), antD=70, tor=(6 + 10 * dorm, 0), cab=(2 + 8 * dorm + 2 * w(0), 0, -10 * dorm)); b = y('b', 1, -.02, .34, .48, -8, musI=(86, 14), musD=(86, 14), braI=(40, -10), antI=70, braD=(40, -10 + 3 * w(1)), antD=70, tor=(6 + 10 * dorm, 0), cab=(2 + 8 * dorm, 0, 10 * dorm + 2 * w(1)))
    p = y('p', 2, -.10, .02, 2.14 - .10 * dorm, 0, musI=(80, 34), musD=(80, 34), braI=(20, 40 + 8 * w(2)), antI=20, braD=(20, 40 - 8 * w(2)), antD=20, tor=(4 + 12 * dorm, 0, 3 * w(2)), cab=(4 + 20 * dorm, 0, 12 * dorm)); g = E.g; g.en(-.10, .02, 3.72 - .2 * dorm + cae(3), 10 * w(3)); g.pose(ala=(6 + 50 * abs(w(3)) * (1 - dorm)), cab=30 * dorm, tor=10 * dorm)
    for q in (f, b, p): q.cara(parp=dorm, enfado=.9 * (1 - dorm), boca=.3 * dorm)
    g.cara(enfado=1 - dorm)
def p06(E): E.base('dia', CALLE + ('cofre',), 'fbpg')
def m06(E, t, d):
    """Pum, pum, pum: uno tras otro se tiran encima del cofre. La gallina, la ultima."""
    c = d / 1.6; L = [min(1.6, max(0, (t / c - .24 * i) / .24)) + (0 if t / c > .24 * i else -.0) for i in range(4)]; L[0] = max(L[0], .35 + 2 * t); _monton(E, t, L); luz3(E, (0, 0), 1.3, 1.3, h=1.8); q = su(t / d); E.mira((me(4.6, 6.2, q), me(.5, .1, q), me(1.1, 1.5, q)), (.0, .0, me(1.15, 2.12, q)), 22, me(-3, 2, q))
def p07(E): E.base('ocaso', CALLE + ('cofre',) + ZZ, 'fbpgs')
def m07(E, t, d):
    """Atardece. Todos dormidos encima del cofre. Tu asomas por detras, de puntillas."""
    k = en(t, .2, .8); _monton(E, t, [2.] * 4, 1.); s = E.s; s.en(-.35, me(2.1, 1.12, k), 0, me(-60, -18, k)); s.pose(musI=(18 * math.sin(t * 9) * (1 - k), 3), musD=(-18 * math.sin(t * 9) * (1 - k), 3), tor=(12, 0), cab=(me(0, -10, k), me(0, -16, k)), braI=(30, 10), antI=80, braD=(30, 10), antD=80); s.cara(susto=.4, mira=-.7 * k); luz3(E, (0, 0), 1.2, 1.3, ALB, FRI, h=1.6); q = su(t / d); E.mira((me(5.2, 4.7, q), me(-.4, .3, q), me(1.5, 1.4, q)), (-.1, .22, me(1.95, 1.75, q)), 22, me(2, -2, q)); E.duerme(t + 2, [(.1, -.42, 2.25), (.1, .50, 2.25), (.1, .05, 3.9)], .9)
def p08(E): E.base('ocaso', CALLE + ('cofre',), 's')
def m08(E, t, d):
    """Levantas la tapa del todo. La luz te da en la cara."""
    k = en(t, .0, .55); E.abre_cofre(t + 3, CX, 0, me(.1, 1., k), fuerza=me(.6, .30, k)); E.b2.data.energy *= .3; s = E.s; s.en(-.22, .0, 0, 0); asoma(s, t, 1, tor=(me(20, 26, k), 0), cab=(me(10, 4, k), 0), braI=(me(60, 54, k), 12), braD=(me(64, 96, k), 24)); s.cara(susto=me(.3, 1, k), boca=.7 * k); luz3(E, (0, 0), 1., 1., ALB, FRI, h=1.4); q = su(t / d); E.mira((me(3.7, 2.9, q), me(.3, .0, q), me(1.85, 1.75, q)), (-.05, .0, me(1.22, 1.38, q)), 24, me(-3, 2, q))


# ---------- la aldea de dentro ----------
def p09(E): E.base('ocaso', CALLE + ('cofre', 'mini'), '')
def m09(E, t, d):
    """Dentro del cofre: tu casa, tu calle y sus ventanas encendidas, del tamano de un juguete."""
    z = .30; E.cof.en(0, 0, 0, 90, 1., 1.5); E.cof.f.hide_render = True; E.replica(t, .22, 0, z, 0, .049); q = su(t / d); foco(E.k1, (.9, .7, 2.6), (0, 0, z), 92, ORO, .5); foco(E.k2, (1.4, -.9, 1.9), (0, 0, z), 52, FRI, .8); foco(E.k3, (-.9, .2, 1.9), (0, 0, z), 50, ALB, .5); E.mira((me(1.45, .95, q), me(.35, .05, q), me(2.45, 1.85, q)), (me(.0, -.14, q), .0, me(.46, .40, q)), 26, me(8, -2, q))
def tilt(E, p, h, f, g, ap=.6):
    """Camara alta con poco fondo enfocado: la calle parece una maqueta."""
    E.mira(p, h, f, g); c = E.cam.data.dof; c.use_dof = True; c.focus_distance = (Vector(p) - Vector(h)).length; c.aperture_fstop = ap
def p10(E): E.base('ocaso', GIG, 'fpw')
def m10(E, t, d):
    """Mas cerca: vecinos del tamano de una una que van y vienen. Al fondo, las paredes de madera del cofre."""
    w = math.sin(t * 10)
    for n, x, y, g, v in (('f', 2.6, -3.2, 90, 1.1), ('p', -2.2, 3.4, -90, 1.2)): r = E.gente[n]; r.en(x, y + v * t * (1 if g > 0 else -1), 0, g); r.pose(musI=32 * w, musD=-32 * w, braI=(40, -14), antI=70, braD=(40, -14), antD=70)
    E.w.en(-4.2, -4.4, 0, 30); E.w.pose(cab=20 + 6 * math.sin(t * 4)); luz3(E, (-2, 0), 1.25, 2.6, ORO, FRI, h=1.); q = su(t / d); tilt(E, (me(13.5, 11.5, q), me(3.5, 1.5, q), me(15., 12.5, q)), (-2.2, .0, me(1.0, .8, q)), 26, me(-5, 2, q), .35)
def _tuyo(E, t, k=1., ab=.9, fu=1., **p):
    """Tu, pequeno, asomado a tu cofre en medio de la calle."""
    E.abre_cofre(t + 3, CX, 0, ab, fuerza=fu); s = E.s; s.en(-.30, 0, 0, 0); asoma(s, t, k, **{**dict(cab=(20 + 4 * math.sin(t * 5), 0), tor=(34, 0)), **p})
def p11(E): E.base('ocaso', GIG + ('cofre',), 's')
def m11(E, t, d):
    """Un cofre pequeno en medio de la calle pequena, abierto, con luz."""
    E.abre_cofre(t + 3, CX, 0, .9, fuerza=1.4); E.s.en(0, 0, -60); luz3(E, (.4, 0), 1.15, 1.5, ALB, FRI, h=.6); q = su(t / d); tilt(E, (me(7.2, 5.6, q), me(-1.6, -.6, q), me(7.4, 5.4, q)), (.5, .0, me(.40, .50, q)), 26, me(6, -2, q), .5)
def p12(E): E.base('ocaso', GIG + ('cofre',), 's')
def m12(E, t, d):
    """Y tu, pequeno, asomado a el."""
    _tuyo(E, t); E.s.cara(susto=.8, boca=.3); luz3(E, (.2, 0), 1.2, 1.3, ALB, FRI, h=1.1); q = su(t / d); tilt(E, (me(5.6, 3.9, q), me(.9, .2, q), me(4.4, 2.5, q)), (.05, .0, me(1.0, 1.12, q)), 25, me(-5, 2, q), 1.2)


# ---------- el palo ----------
def p13(E): E.base('ocaso', CALLE + ('cofre', 'mini', 'palop'), 's')
def m13(E, t, d):
    """Con un palito, desde arriba, le das en la espalda al de dentro."""
    z = .30; k = en(t, .12, .34) * (1 - .55 * en(t, .40, .58)) + .55 * en(t, .62, .78); E.cof.en(0, 0, 0, 90, 1., 1.5); E.cof.f.hide_render = True; E.replica(t, .22, 0, z, 0, .049); g = .25 * golpe(t, .34, .2); E.mim.raiz.rotation_euler.y = rad(30 * g * 3); p = E.mim.raiz.matrix_world.translation; E.pap.location = (.195, .02, me(z + .34, z + .105, k)); E.pap.rotation_euler = (rad(-14), rad(-16), 0); E.s.en(0, 0, -60); foco(E.k1, (.9, .7, 2.6), (0, 0, z), 80, ORO, .5); foco(E.k2, (1.4, -.9, 1.9), (0, 0, z), 46, FRI, .8); foco(E.k3, (-.9, .2, 1.9), (0, 0, z), 30, ALB, .5); q = su(t / d); E.mira((me(.82, .74, q), me(-.14, .04, q), me(1.36, 1.26, q)), (.13, .0, me(.40, .39, q)), 34, me(-5, 2, q))
def p14(E): E.base('ocaso', GIG + ('cofre', 'palog'), 's')
def m14(E, t, d):
    """Un palo enorme baja del cielo y te da a ti en la espalda."""
    k = en(t, .10, .36); b = en(t, .50, .80); g = en(t, .31, .42) * golpe(max(t, .42), .42, .25); _tuyo(E, t, 1, fu=.26, tor=(34 + 30 * g, 0), cab=(20 - 46 * en(t, .34, .58), 0), braI=(58, 12 + 50 * g), braD=(58, 12 + 50 * g)); E.b2.data.energy *= .3; E.s.raiz.location.z -= .10 * g; E.s.cara(susto=1, boca=en(t, .34, .42), parp=parpadeo(t, .38)); E.pag.location = (-.62, .05, me(6.5, 1.55, k) + 1.3 * b); E.pag.rotation_euler = (rad(-9), rad(-13), 0); luz3(E, (.1, 0), 1.25, 1.3, ALB, FRI, h=1.3); q = su(t / d); E.mira((me(5.2, 4.6, q), me(.6, .2, q), me(1.3, 1.15, q)), (-.1, .0, me(1.60, 1.55, q)), 22, me(3, -3, q) + 2 * g * math.sin(t * 50))


# ---------- eres tu ----------
def p15(E): E.base('ocaso', GIG + ('cofre',), 's')
def m15(E, t, d):
    """Levantas la cabeza muy despacio."""
    k = en(t, .1, .7); _tuyo(E, t, 1, .9, tor=(me(30, 2, k), 0), cab=(me(14, -40, k), 0), braI=(me(50, 20, k), 14), braD=(me(50, 20, k), 14)); E.s.cara(susto=1, boca=.5 * k); luz3(E, (-.2, 0), 1., .9, ALB, FRI, h=1.6); foco(E.k4, (-.6, 0, 5.), (-.3, 0, 1.8), 90 * k, ORO, 1.); q = su(t / d); E.mira((me(2.7, 2.2, q), me(-.5, .0, q), me(1.5, 2.9, q)), (-.25, .0, me(1.48, 1.62, q)), 24, me(4, 0, q))
def p16(E): E.base('ocaso', GIG + ('cofre',), 'si')
def m16(E, t, d):
    """Por encima del tejado, enorme, tu propia cara, mirandote."""
    k = en(t, .0, .5); E.gigante(t, -24, 0, me(-7, 1.5, k)); E.i.cara(susto=.8, boca=.3 * en(t, .7, .9), mira=0); s = E.s; E.abre_cofre(t + 3, 3.6, 0, .9); s.en(2.5, .0, 0, 180); s.pose(cab=(-40, 0), tor=(-4, 0), braI=(12, 14), antI=10, braD=(12, 14), antD=10); luz3(E, (2.5, 0), 1., 1., ALB, FRI, h=1.4); foco(E.b1 if 0 else E.k4, (2, 6, 12), (-20, 0, 22), 9000, ORO, 6.); q = su(t / d); E.mira((me(9.6, 9.0, q), me(-.6, .2, q), .7), (-2., .0, me(4.4, 5.1, q)), 17, me(-3, 2, q))


# ---------- la tapa ----------
def p17(E): E.base('ocaso', GIG + ('cofre',), 's')
def m17(E, t, d):
    """Bajas la tapa con dos dedos, sudando, sin dejar de mirar arriba."""
    k = su(t / d); E.abre_cofre(t + 3, CX, 0, me(.95, .66, k), fuerza=.7); s = E.s; s.en(-.20, .24, 0, 0); w = math.sin(t * 27); s.pose(tor=(14, 0), cab=(-26, 5 * math.sin(t * 4)), braI=(50, 10), antI=40, braD=(me(104, 78, k) + w, me(30, 18, k)), antD=12); s.cara(susto=.9, boca=.25, pena=.7); luz3(E, (0, 0), 1.15, 1.1, ALB, FRI, h=1.4); E.mira((me(4.1, 3.6, k), me(-.2, .3, k), 1.65), (.0, .10, me(1.24, 1.22, k)), 24, me(-3, 2, k))
def p18(E): E.base('ocaso', GIG + ('cofre',), 's')
def m18(E, t, d):
    """De cerca: la raya de luz se hace mas fina sobre tu cara."""
    k = su(t / d); E.abre_cofre(t + 3, .72, .0, me(.30, .13, k), fuerza=1.); s = E.s; s.en(-.34, 0, 0, 0); w = math.sin(t * 27); asoma(s, t, 1, tor=(28, 0), cab=(-20, 0), braD=(66 + w, 14)); s.cara(susto=.8, pena=.8, boca=.15, mira=-.3 * math.sin(t * 5)); luz3(E, (0, 0), me(.9, .7, k), .9, ALB, FRI, h=1.5); E.mira((me(2.8, 2.5, k), me(.3, .0, k), 1.50), (-.05, .0, me(1.33, 1.36, k)), 26, me(4, -2, k))
def p19(E): E.base('ocaso', GIG + ('cofre', 'tapag'), 'sfpb')
def m19(E, t, d):
    """Sobre toda la aldea baja una tapa del tamano del cielo. Solo queda una raya de luz."""
    k = su(t / (d * .95)); E.tap.rotation_euler.x = rad(me(74, 11, k)); E.abre_cofre(t + 3, 3.4, 0, me(.20, .06, k)); s = E.s; s.en(2.3, .0, 0, 180); s.pose(cab=(-36, 0), tor=(-4, 0), braI=(40, 10), antI=10, braD=(40, 10), antD=10); w = math.sin(t * 17)
    for n, x, y, g in (('f', -.5, -2.1, 150), ('p', -.8, 2.0, 205), ('b', -2.6, -.6, 170)): r = E.gente[n]; r.en(x, y, 0, g); r.pose(cab=(-36, 0), braI=(70, 120 + 5 * w), antI=100, braD=(70, 120 - 5 * w), antD=100)
    luz3(E, (1, 0), me(1.2, .8, k), 1.5, ALB, FRI, h=1.6); q = su(t / d); E.mira((me(9.4, 8.6, q), me(-.8, .2, q), .75), (-2., .0, me(4.6, 4.0, q)), 17, me(3, -1, q))


def _dos(m):
    """Dos pasadas: lo que mira a la camara usa la del fotograma y no la del plano anterior."""
    def f(E, t, d): m(E, t, d); m(E, t, d)
    return f
PLANOS = {'p%02d' % k: (globals()['p%02d' % k], _dos(globals()['m%02d' % k])) for k in range(1, 20)}
