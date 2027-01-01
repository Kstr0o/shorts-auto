# En esta aldea todos oyen lo que piensas. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import pensar
from comun import *
import comun
from pensar import Q, rad, R, W, H

FRASES = ["In this village, everyone can hear what you're thinking.", "And you just thought about the baker's nose.", "So you try to think about nothing.", "Which is when you remember the diamonds under your bed.", "By night, you don't have a floor.", "So you learn a song, and you think it all day.",
          "Now the whole village is humming it. Even the cows.", "And at three in the morning, everyone stops.", "And for the first time, you hear what they're thinking.", "He can hear us.", "Act normal. Start again."]
PAUSA = [.25, .35, .3, .35, .5, .3, .4, .6, .45, .6, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 8), (9, 10)]
ENTRA = [0, (0, 1.30, 0), 1, (1, 1.15, 0), (2, .15, 0), 3, (3, 1.20, 0), 4, (4, .75, 0), 5, 6, (6, 1.43, 0), 7, (7, 1.55, 0), 8, (8, 1.16, 0), 9, 10, (10, .80, 0)]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .9)
construir = pensar.Pensar
CAL, FRI, LUN, VEL = (255, 226, 190), (190, 214, 255), (186, 208, 255), (255, 186, 110)
CALLE = ('mundo', 'casas', 'puertas', 'hoja', 'nubes'); NOCHE = ('mundo', 'casas', 'puertas', 'hoja', 'ventanas', 'estrellas')


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def quieto(s, x, y, g, t, f=0., z=0, **p): r_ = math.sin(t * 2.2 + f); s.en(x, y, z, g); d = dict(braI=(8 + 3 * r_, 7), braD=(8 - 3 * r_, 7), antI=16, antD=16, tor=(2 + 1.5 * r_, 0), cab=(3 * r_, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def corre(s, f, k=1., **p): s_ = math.sin(f) * k; d = dict(musI=50 * s_, musD=-50 * s_, panI=-30 - 24 * s_, panD=-30 + 24 * s_, braI=(-54 * s_ + 14, 8), braD=(54 * s_ + 14, 8), antI=50, antD=50, tor=(14, 6 * s_), cab=(-6, -6 * s_)); d.update(p); s.pose(**d)
def r(*p): return (R.x + p[0], R.y + p[1], R.z + p[2])
def h(*p): return (H.x + p[0], H.y + p[1], H.z + p[2])
def late(t, v=math.pi / .30): return math.sin(t * v)                                       # el compas de la cancion


def _inicio(E, t, d, n=1.):
    """Encuadre con el que empieza y acaba: vienes hacia la camara pensando en la nariz del panadero, y todos te miran."""
    s = E.s; x = -1.0 + .55 * t; s.en(x, .05, 0, 0); anda(s, t * 8, .7, braI=(10, 6), braD=(10, 6), antI=20, antD=20, cab=(-4, 0)); s.cara(susto=.3 + .5 * en(t, .3, .6), pena=.4, mira=.9 * math.sin(t * 5) * (t > .35), boca=.3 * en(t, .3, .6)); E.piensa(0, t, s, 'nariz', 1.05 + .10 * golpe(t, .25, .25) * (t > .25), dz=.02)
    for q, px, py, f in ((E.p, -2.6, 1.15, 0), (E.b, -2.9, -1.05, 1), (E.f, -4.4, .75, 2)): a = math.degrees(math.atan2(.05 - py, x + 3.2 - px)); quieto(q, px, py, a * .6, t, f, cab=(2, a * .5), braI=(8, 7), braD=(8, 7)); q.cara(enfado=.9 if q is E.p else .1, susto=.5)
    luz3(E, (x, 0), 1.2); k = t / d; E.mira(Vector((me(3.9, 3.5, k), me(-.5, -.3, k), me(1.35, 1.45, k))) + temblor(t, .006), (-.4, .04, me(1.92, 1.98, k)), 24, me(-3, 1, k))
def p01(E): E.base('dia', CALLE, 'spbf')
def m01(E, t, d): _inicio(E, t, d)


def p02(E): E.base('dia', CALLE, 'pbf')
def m02(E, t, d):
    """Los tres giran la cabeza a la vez, con la mano en la oreja. Cada uno ve tu pensamiento."""
    k = en(t, .05, .42)
    for i, (q, y) in enumerate(((E.b, -.86), (E.p, 0), (E.f, .86))): quieto(q, -.25 * (i != 1), y, me((70, 84, -70)[i], 0, k), t, i, braD=(me(8, 128, k), me(7, 34, k)), antD=me(16, 96, k), cab=(0, 0, -12 * k)); q.cara(susto=.6 * k, enfado=(0, .8, 0)[i] * k); E.piensa(i, t, q, 'nariz', .74 * sal((t - .22 - .07 * i) / .2), dz=-.08 + .1 * (i == 1))
    luz3(E, (0, 0), 1.2); q = su(t / d); E.mira((me(4.7, 4.1, q), me(.5, .2, q), 1.5), (0, 0, me(1.86, 1.92, q)), 25, me(3, -2, q))


def p03(E): E.base('dia', CALLE, 'p')
def m03(E, t, d):
    """El panadero se toca la nariz. Ofendido."""
    p = E.p; k = en(t, .15, .55); v = en(t, .7, 1.); quieto(p, 0, 0, me(-16, 4, k), t, 0, braD=(me(10, 84, k), me(7, -34, k)), antD=me(16, 52, k), braI=(10, 8), cab=(me(4, -6, v), 0, 0)); p.cara(enfado=v, susto=.7 * (1 - v), pena=.4 * (1 - v), boca=.5 * k, mira=(0, -.8 * (1 - v))); luz3(E, (0, 0), 1.2, h=1.7); q = su(t / d); E.mira((me(3.3, 2.5, q), me(-.9, -.6, q), me(1.55, 1.68, q)), (0, 0, me(1.62, 1.70, q)), 27, me(-4, 2, q))


def p04(E): E.base('dia', CALLE, 'sp')
def m04(E, t, d):
    """Intentas tapar tu nube con las manos: la bajas, y vuelve a subir."""
    s = E.s; k = en(t, .05, .35) * (1 - en(t, .62, .8)); w = math.sin(t * 22); s.en(0, 0, 0, 0); s.pose(braI=(me(150, 176, k) + 4 * w, me(30, 8, k)), antI=me(20, 2, k), braD=(me(150, 176, k) - 4 * w, me(30, 8, k)), antD=me(20, 2, k), tor=(-4, 3 * w), cab=(-14 + 10 * k, 4 * w), alto=-.8 * k); s.cara(susto=1, pena=.8, boca=.7); E.piensa(0, t, s, 'nariz', 1.0 + .12 * golpe(t, .72, .2) * (t > .72), dz=.24 - .30 * k, giro=5 * w * k)
    p = E.p; quieto(p, -1.9, .95, -22, t, 0, tor=(8, 0), braI=(20, 50), antI=90, braD=(20, 50), antD=90); p.cara(enfado=1); luz3(E, (0, 0), 1.2); q = su(t / d); E.mira(Vector((me(3.7, 3.3, q), me(.5, .3, q), 1.4)) + temblor(t, .012), (-.1, .10, 1.98), 24, me(4, -2, q))


def p05(E): E.base('dia', CALLE, 'spbf')
def m05(E, t, d):
    """Sentado en el suelo, ojos cerrados, pensando en nada. Los tres se inclinan a mirar tu nube vacia."""
    s = E.s; k = en(t, .1, .9); z = .04 * math.sin(t * 2); s.en(.25, 0, 0, 0); s.pose(musI=(86, 34, -40), panI=-96, musD=(86, 34, -40), panD=-96, alto=-9.4, braI=(38, 30), antI=36, braD=(38, 30), antD=36, cab=(-4, 0), tor=(0, 0)); s.cara(parp=1, pena=.2); E.piensa(0, t, s, 'puntos', .86, alto=2.34, dz=z)
    for i, (q, x, y, g) in enumerate(((E.b, -.55, -1.02, 40), (E.p, -1.5, .0, 0), (E.f, -.50, 1.04, -40))): quieto(q, x, y, g, t, i, tor=(me(6, 16, k), 0), cab=(me(0, 10, k), 0), braI=(30, 6), braD=(30, 6), antI=50, antD=50); q.cara(susto=.7, mira=(0, -.3))
    luz3(E, (0, 0), 1.2); q = su(t / d); E.mira((me(5.3, 4.6, q), me(-.3, .0, q), me(1.9, 1.7, q)), (-.1, .02, me(1.50, 1.54, q)), 24, me(-3, 1, q))


def p06(E): E.base('dia', CALLE, 's')
def m06(E, t, d):
    """Abres un ojo: se te escapa un diamante."""
    s = E.s; G = .55; k = en(t, G, G + .15); s.en(.25, 0, 0, 0); s.pose(musI=(86, 34, -40), panI=-96, musD=(86, 34, -40), panD=-96, alto=-9.4, braI=(38, 30), antI=36, braD=(38, 30), antD=36, cab=(me(-4, -10, k), 6 * math.sin(t * 20) * k)); s.cara(parp=1 - k, susto=k, pena=.6 * k, boca=.5 * k, mira=.8 * math.sin(t * 8) * k); E.piensa(0, t, s, 'puntos' if t < G else 'diamante', (1. if t < G else .7 + .4 * sal((t - G) / .12) + .12 * math.sin((t - G) * 24) * golpe(t, G, .3)) * .84, alto=2.22); luz3(E, (.2, 0), 1.2, h=1.); bombilla(E.b1, (.7, 0, 2.0), 30 * k, (120, 240, 240)); q = su(t / d); E.mira((me(3.5, 2.8, q), me(.3, .1, q), me(1.2, 1.35, q)), (.2, .02, me(1.52, 1.66, q)), 25, me(3, -2, q))


def p07(E): E.base('dia', CALLE + ('picos',), 'pbf')
def m07(E, t, d):
    """Tres nubes con un diamante. Salen corriendo con picos y palas."""
    G = .42
    for i, (q, y) in enumerate(((E.b, -.90), (E.p, 0), (E.f, .90))):
        v = max(0, t - G - .05 * i); k = en(t, G - .30, G); u = en(v, 0, .32); x = -1.2 + 4.2 * max(0, v - .16 * sal(v / .32)); a = v * 17 + i; w = math.sin(a) * u; q.en(x, y, 0, 0)
        q.pose(musI=50 * w, musD=-50 * w, braI=(me(8, 14, k) - 54 * w, 8), antI=me(16, 50, k), braD=(me(20, 118, k) + 14 * w, 16), antD=20, tor=(16 * k, 6 * w), cab=(-6 * k, -6 * w), alto=-2.2 * k * (1 - u))
        q.cara(susto=1, boca=.9, enfado=.3); E.piensa(i, t, q, 'diamante', .76 * sal((t + .1 - .05 * i) / .15), dz=-.02); E.pi[i].rotation_euler = (0, rad(90), 0)
    luz3(E, (-.4, 0), 1.2); E.mira(Vector((me(4.3, 4.7, t / d), -.3, me(1.15, 1.0, t / d))) + temblor(t, .01 + .03 * en(t, G, G + .3)), (-.6, 0, 1.78), 24, me(3, -3, t / d))


def p08(E): E.base('cuarto', ('pozo', 'vela', 'picos'), 'spbf')
def m08(E, t, d):
    """De noche, entero: tu cama en lo alto de una columna y, donde estaba tu suelo, un pozo con los tres cavando."""
    s = E.s; s.en(H.x - 1.1, H.y + .5, H.z + .56 + .14 - .75, 0); s.pose(musI=(88, 8), musD=(88, 8), panI=-30, panD=-30, braI=(150, 40), braD=(150, 40), antI=20, antD=20, tor=(4, 0), cab=(24, 0)); s.cara(susto=1, pena=.7, boca=.8)
    for i, (q, x, y, g) in enumerate(((E.b, .5, -1.45, 200), (E.p, 1.5, .05, 180), (E.f, .4, 1.45, 160))):
        f = t * 9 + i * 2.1; w_ = .5 + .5 * math.sin(f); q.en(H.x + x, H.y + y, H.z - 7, g - 180); q.pose(braD=(me(40, 150, w_), 6), antD=10, braI=(me(40, 140, w_), -14), antI=16, tor=(me(34, 0, w_), 0), cab=(me(10, -4, w_), 0), musI=14, musD=-14); q.cara(enfado=.6, boca=.3, susto=.4); E.pi[i].rotation_euler = (0, rad(90), 0); E.piensa(i, t, q, 'diamante', .80, dz=.0)
    E.cava(t, h(1.1, 0, -7.)); E.enciende(t, 1, Vector(h(1.9, -1.2, -7)), 90); foco(E.k1, h(5.6, 2.8, -2.4), h(.3, 0, -5.8), 700, VEL, 2.); foco(E.k2, h(6, -2.5, 2.5), h(-1, 0, .5), 520, LUN, 2.); foco(E.k3, h(2.5, 0, 3.4), h(-.6, 0, -2), 300, LUN, 1.4); q = su(t / d); E.mira(Vector(h(me(10.4, 9.4, q), me(-.8, -.2, q), me(-1.6, -2.0, q))) + temblor(t, .012), h(0, 0, me(-3.1, -2.7, q)), 24, me(-3, 1, q))


def p09(E): E.base('cuarto', ('pozo', 'vela'), 'spbf')
def m09(E, t, d):
    """Tu cama, en lo alto de una columna. Te asomas."""
    s = E.s; k = en(t, .1, .5); w = math.sin(t * 7) * 2; s.en(H.x - 1.1, H.y + .5, H.z + .56 + .14 - .75, 0); s.pose(musI=(88, 8), musD=(88, 8), panI=-70, panD=-70, braI=(me(20, 34, k), 30), braD=(me(20, 34, k), 30), antI=10, antD=10, tor=(me(-10, 22, k), w), cab=(me(0, 30, k), w)); s.cara(susto=1, pena=.8, boca=.6 * k, parp=parpadeo(t, .1))
    for i, (q, x, y, g) in enumerate(((E.b, .3, -1.6, 30), (E.p, 1.2, .2, 180), (E.f, .2, 1.8, -30))): quieto(q, H.x + x, H.y + y, g, t, i, z=H.z - 7, cab=(-40, 0)); q.cara(susto=.6)
    E.enciende(t, 1, Vector(h(1.9, -1.2, -7)), 110); foco(E.k1, h(2.6, 1.4, 1.6), h(-1, .5, .9), 330, LUN, 1.4); foco(E.k2, h(2.4, -2.2, 1.2), h(-1, .5, .9), 170, VEL, 1.4); foco(E.k3, h(.5, 0, -3.), h(0, .3, -7), 130, VEL, 1.); q = su(t / d); E.mira(h(me(2.4, 2.9, q), me(-.1, .2, q), me(-1.3, -1.9, q)), h(-.9, .5, me(1.15, .75, q)), 24, me(3, -3, q))


def p10(E): E.base('dia', CALLE, 'sp')
def m10(E, t, d):
    """Por la calle, marcando el paso, con una cancion en la cabeza. Muy satisfecho."""
    s = E.s; a = late(t); x = -2.6 + .9 * t; s.en(x, 0, 0, 0); anda(s, t * 9, .9, braI=(30 + 30 * a, 20), antI=70, braD=(30 - 30 * a, 20), antD=70, cab=(0, 0, 12 * a), tor=(0, 8 * a)); s.cara(parp=.45, boca=.3 + .2 * a, susto=.1); E.piensa(0, t, s, 'nota', 1. + .08 * abs(a), giro=8 * a); p = E.p; quieto(p, -3.4, 1.35, -14, t, 0, braI=(40, 40), antI=90, cab=(0, 10)); p.cara(enfado=.6, mira=(-.5, 0)); luz3(E, (x, 0), 1.2); u = (t - 1.) / (d - 1.)
    if u < 0: E.mira((x + 3.9, me(-.6, -.25, su(t)), 1.35), (x - .1, .04, 1.95), 24, me(-3, 0, su(t)))
    else: E.mira((x + me(2.75, 2.4, su(u)), me(1.25, .9, su(u)), me(1.35, 1.45, su(u))), (x, .0, me(1.84, 1.90, su(u))), 25, me(5, -2, su(u)))     # corte: 'and you think it all day'


def p11(E): E.base('dia', CALLE, 'spbfg')
def m11(E, t, d):
    """Toda la aldea en fila detras de ti, tarareando."""
    a = late(t); x = .4 + .5 * t
    for i, (q, dx, y) in enumerate(((E.s, 0, 0), (E.p, -1.3, .74), (E.b, -1.7, -.72), (E.f, -2.9, .42))): w_ = math.sin(t * 9 + .0 * i); q.en(x + dx, y, 0, 0); anda(q, t * 9, .9, braI=(30 + 34 * w_, 24), antI=50, braD=(30 - 34 * w_, 24), antD=50, cab=(0, 0, 13 * w_), tor=(0, 9 * w_)); q.cara(parp=.5 if q is E.s else .3, boca=.3 + .4 * abs(w_)); E.piensa(i, t, q, 'nota', (.92, .72, .72, .66)[i] * (1 + .07 * abs(a)), giro=9 * a, dz=(.06, -.02, -.02, .1)[i])
    E.g.en(x - .3, 1.15, 0, 0); E.g.pose(cab=20 * max(0, a), pI=40 * a, pD=-40 * a, ala=30 * abs(a)); luz3(E, (x - .6, 0), 1.2); q = su(t / d); E.mira((x + me(4.8, 4.4, q), me(-.9, -.3, q), me(1.5, 1.6, q)), (x - .6, .0, 1.86), 24, me(-4, 2, q))


def p12(E): E.base('dia', CALLE, 'w')
def m12(E, t, d):
    """La vaca, tambien."""
    a = late(t); w = E.w; w.en(-.4, .15, 0, -14); w.pose(cab=(6 * a, 0, 14 * a), p0=10 * a, p1=-10 * a); w.mastica(t); E.piensa(0, t, (.30, .1, 2.34), 'nota', .8 * (1 + .08 * abs(a)), giro=10 * a); luz3(E, (.3, 0), 1.2, h=1.1); q = su(t / d); E.mira((me(3.4, 2.9, q), me(.5, .1, q), 1.3), (.1, .05, me(1.44, 1.50, q)), 25, me(3, -2, q))


def _calle_noche(E, t, k, abre=0.):
    """Seis... cuatro en la calle, mirando a tu ventana. k: cuanto se mueven al compas."""
    a = late(t) * k
    for i, (q, x, y) in enumerate(((E.b, -.5, -.95), (E.p, .15, -.05), (E.f, -.4, .92))): q.en(x, y, 0, 0); q.pose(braI=(8 + 20 * a, 8 + 10 * k), antI=20 + 30 * k, braD=(8 - 20 * a, 8 + 10 * k), antD=20 + 30 * k, cab=(0, 0, 12 * a), tor=(0, 7 * a)); q.cara(parp=.4 * k, susto=.55 * (1 - k))
def p13(E): E.base('luna', NOCHE, 'pbf')
def m13(E, t, d):
    """Las tres de la madrugada. Siguen tarareando en la calle... y se paran todos a la vez."""
    G = d * .74; k = 1 - en(t, G, G + .08); tc = min(t, G + .04); _calle_noche(E, tc, k); [E.piensa(i, tc, q, 'nota', .72 * (1 - en(t, G + .15, G + .3)), dz=-.05 - .6 * en(t, G, G + .3) ** 2, giro=9 * late(tc)) for i, q in enumerate((E.b, E.p, E.f))]; luz3(E, (0, 0), .75, 1.2, LUN, LUN); q = su(t / d); E.mira((me(5.2, 4.4, q), me(-.5, 0, q), 1.5), (0, 0, 1.78), 24, me(-3, 0, q))


def p14(E): E.base('cuarto', ('cuarto',), 's')
def m14(E, t, d):
    """Tu, en la cama, abres los ojos."""
    s = E.s; k = en(t, .1, .3); s.en(R.x - 1.75, R.y - 2.45, R.z + .56 + .14 - .75, 0); s.pose(musI=(88, 4), musD=(88, 4), panI=-20, panD=-20, braI=(14, 14), antI=40, braD=(14, 14), antD=40, tor=(me(-30, 2, k), 0), cab=(0, 40 * en(t, .5, .75), 0)); s.cara(parp=1 - k, susto=.8 * k, pena=.6, mira=.8 * en(t, .45, .6)); foco(E.k3, r(-.5, 3.6, 3.2), r(-1.6, -1.2, .6), 150, LUN, .9); foco(E.k4, r(-1.2, -1.2, 2.6), r(-2.6, -2.5, .8), 46, LUN, .7); q = su(t / d); E.mira(r(me(1.5, .9, q), me(-1.5, -1.9, q), me(1.7, 1.6, q)), r(-1.75, -2.4, me(1.25, 1.35, q)), 26, me(-4, 1, q))


def p15(E): E.base('luna', NOCHE, 'spbf')
def m15(E, t, d):
    """Sales a la puerta. Estan todos quietos, mirandote. Sobre cada uno sale una nube negra."""
    s = E.s; quieto(s, 1.7, -.62, 176, t, 0, cab=(0, 6), braI=(20, 20), braD=(20, 20), antI=60, antD=60); s.cara(susto=1)
    for i, (q, x, y) in enumerate(((E.b, -1.5, -.70), (E.p, -1.1, .42), (E.f, -2.2, 1.35))): a = math.degrees(math.atan2(-.72 - y, 1.9 - x)); q.en(x, y, 0, a); q.pose(braI=(4, 5), braD=(4, 5), antI=6, antD=6); q.cara(susto=.55); G = (.55, .8, 1.0)[i]; E.piensa(i, t, q, 'puntos', .80 * sal((t - G) / .25), negra=True)
    luz3(E, (-1.2, .3), .8, 1.2, LUN, LUN); q = su(t / d); E.mira((me(5.9, 5.2, q), me(-.3, -.1, q), me(1.8, 1.9, q)), (-1.0, .15, me(1.72, 1.86, q)), 25, me(3, -1, q))


def p16(E): E.base('luna', NOCHE, 'p')
def m16(E, t, d):
    """El panadero, sin parpadear. Dentro de su nube negra, tu cara."""
    p = E.p; p.en(0, 0, 0, 0); p.pose(braI=(4, 5), braD=(4, 5), antI=6, antD=6, cab=(3, 0, 10 * en(t, .1, d))); p.cara(susto=.6); E.piensa(0, t, p, 'tu', .95 * sal(t / .18), dz=-.06, negra=True); luz3(E, (0, 0), .8, 1., LUN, LUN, 1.7); foco(E.k4, (1.6, .3, .6), (0, 0, 1.8), 26, (200, 255, 220), .5); q = su(t / d); E.mira((me(3.4, 2.7, q), me(.3, .05, q), me(1.5, 1.7, q)), (0, .02, me(2.06, 2.12, q)), 25, me(-2, 2, q))


def p17(E): E.base('luna', NOCHE, 'pbf')
def m17(E, t, d):
    """Los tres a la vez, la misma nube, la misma cara: la tuya."""
    for i, (q, y) in enumerate(((E.b, -.86), (E.p, 0), (E.f, .86))): q.en(-.25 * (i != 1), y, 0, 0); q.pose(braI=(4, 5), braD=(4, 5), antI=6, antD=6, cab=(4, 0)); q.cara(susto=.6); E.piensa(i, t, q, 'tu', .76, dz=-.08 + .1 * (i == 1), negra=True)
    luz3(E, (0, 0), .8, 1.2, LUN, LUN); q = su(t / d); E.mira((me(4.9, 3.9, q), me(-.3, .0, q), me(1.2, 1.5, q)), (0, 0, me(1.92, 1.96, q)), 25, me(-4, 0, q))


def p18(E): E.base('luna', NOCHE, 'pbf')
def m18(E, t, d):
    """Act normal: de golpe, los tres saludan y sonrien, tiesos."""
    k = en(t, .12, .42); w = math.sin(t * 12) * k
    for i, (q, y) in enumerate(((E.b, -.94), (E.p, 0), (E.f, .94))): q.en(-.25 * (i != 1), y, 0, 0); A, B = ((4, 5), 6), ((me(4, 158, k), me(5, (30 if i == 1 else 17) + 11 * w, k)), me(6, 8, k)); I_, D_ = (A, B) if i < 2 else (B, A); q.pose(braI=I_[0], antI=I_[1], braD=D_[0], antD=D_[1], cab=(0, 0, 9 * k * (1 - 2 * (i % 2)))); q.cara(susto=.6 - .2 * k, boca=.9 * k, mira=(.9 * k * math.sin(t * 9), 0)); E.piensa(i, t, q, 'tu', .76 * (1 - en(t, .1, .25)), dz=-.08 + .1 * (i == 1), negra=True)
    luz3(E, (0, 0), me(.8, 1.2, k), 1.2, LUN, LUN); q = su(t / d); E.mira((me(6.5, 6.1, q), .0, 1.5), (0, 0, 1.80), 25, me(0, 2, q))
def p19(E): E.base('dia', CALLE, 'spbf')
def m19(E, t, d):
    """De dia otra vez: el mismo plano del principio."""
    _inicio(E, max(0, t - d) * .5, d)


def _dos(m):
    """Dos pasadas: lo que mira a la camara usa la del fotograma y no la del plano anterior."""
    def f(E, t, d): m(E, t, d); m(E, t, d)
    return f
PLANOS = {'p%02d' % k: (globals()['p%02d' % k], _dos(globals()['m%02d' % k])) for k in range(1, 20)}
