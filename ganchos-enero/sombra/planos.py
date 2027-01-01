# En esta aldea tu sombra se levanta de noche. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import sombra
from comun import *
import comun
from sombra import R, Q, rad

FRASES = ["In this village, your shadow gets up at night.", "And if it touches you, you trade places.", "So nobody lights a candle. No light, no shadow.", "But tonight, you hear footsteps.", "So you light one.", "You raise your hand. Your shadow doesn't.",
          "So you blow it out. And now it's all shadow.", "So you run. And it runs faster.", "But then the sun comes up. You made it.", "So why is everyone stepping on you?", "And why is your shadow walking home?", "So you lie there. And you wait for night."]
PAUSA = [.25, .35, .3, .35, .3, .5, .5, .35, .45, .35, .4, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11)]
ENTRA = [0, (0, 1.10, 0), 1, (1, .93, 0), 2, (2, 1.04, 0), 3, (3, .86, 0), 4, 5, (5, .80, 0), 6, (6, .86, 0), 7, (7, .53, 0), 8, (8, 1.14, 0), 9, 10, 11, (11, .58, 0)]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .4)
construir = sombra.Sombra
CAL, FRI, NAR, LUN = (255, 226, 190), (190, 214, 255), (255, 170, 100), (150, 184, 255)
r = lambda x, y, z: (R.x + x, R.y + y, R.z + z)


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def quieto(s, x, y, g, t, f=0., z=0, **p): w = math.sin(t * 2.2 + f); s.en(x, y, z, g); d = dict(braI=(8 + 3 * w, 7), braD=(8 - 3 * w, 7), antI=16, antD=16, tor=(2 + 1.5 * w, 0), cab=(3 * w, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def corre(s, f, k=1., **p): s_ = math.sin(f) * k; d = dict(musI=50 * s_, musD=-50 * s_, panI=-20 - 30 * max(0, -s_), panD=-20 - 30 * max(0, s_), braI=(-54 * s_ + 14, 8), braD=(54 * s_ + 14, 8), antI=50, antD=50, tor=(16, 6 * s_), cab=(-10, -6 * s_)); d.update(p); s.pose(**d)
def sinsombra(*g):
    for s in g: [setattr(o, 'visible_shadow', False) for o in s.raiz.children_recursive]
def consombra(E): [setattr(o, 'visible_shadow', True) for s in E.gente.values() for o in s.raiz.children_recursive]
def lleva(E, t, s, k=1., fuerza=55, **p): d = dict(braD=(66, -8), antD=34, braI=(10, 9), antI=14, tor=(4, 0)); d.update(p); s.pose(**d); h = E.mano(s); E.enciende(t, k, h + Vector((.05 * math.cos(s.raiz.rotation_euler.z), .05 * math.sin(s.raiz.rotation_euler.z), .05)), 0, fuerza)


def toca(E, o, p, n='D'):
    """Mueve a o (ya en postura) lo justo para que su mano caiga en el punto p."""
    h = E.mano(o, n); o.raiz.location += Vector((p[0] - h.x, p[1] - h.y, 0))


def _inicio(E, t, k, q, abre, d):
    """El encuadre con el que empieza y acaba: tu, de frente, con la vela; detras, tu sombra."""
    s, o = E.s, E.o; s.en(0, 0, 0, 0); lleva(E, t, s, 1., 60, cab=(4, 5 * math.sin(t * 1.7)), braI=(10 + 2 * math.sin(t * 3), 9)); E.tumba(o, -.85, .72, 172, k, 0, 1.38, braI=(me(20, 158, k) + 7 * math.sin(t * 9) * k, me(20, 52, k)), braD=(me(20, 158, k) - 7 * math.sin(t * 9) * k, me(20, 52, k)), antI=me(6, 30, k), antD=me(6, 30, k), cab=(me(0, 20, k), 0)); o.raiz.scale = Vector(o.raiz.scale) * me(1, 1.42, k); o.cara(parp=1 - abre, susto=.6)
    foco(E.k1, (2.4, 2.6, 3.4), (0, 0, 1.2), 130, LUN, 1.6); foco(E.k3, (-4.5, 2.6, 4.2), (-.8, .3, .8), 420, LUN, 1.4); foco(E.k2, (-6., -3., 2.5), (-1, .2, .6), 160, LUN, 2.); E.mira(Vector((me(3.5, 3.0, q), me(1.35, 1.15, q), me(1.55, 1.35, q))) + temblor(t, .008), (-.40, .20, me(1.30, 1.62, q)), me(20.5, 21.5, q), me(-3, 2, q))
def p01(E): E.base('luna', ('mundo', 'casas', 'puertas', 'vela', 'estrellas', 'nubes'), 'so'); consombra(E); sinsombra(E.s, E.o)
def m01(E, t, d):
    """Tu, con una vela. Detras, tu sombra se despega del suelo y abre los ojos."""
    E.s.cara(parp=parpadeo(t, .55), pena=.2); _inicio(E, t, me(.52, 1., en(t, -.25, d * .85)), su(t / d) * .5, 1, d)


def p02(E): E.base('luna', ('mundo', 'casas', 'puertas', 'vela', 'estrellas'), 'so'); consombra(E); sinsombra(E.s, E.o)
def m02(E, t, d):
    """De cerca: la mano negra va a por tu hombro y tu ni te enteras."""
    s, o = E.s, E.o; s.en(0, 0, 0, 0); lleva(E, t, s, 1., 50, braD=(74, -4), cab=(5, 6 * math.sin(t * 1.7))); s.cara(parp=parpadeo(t, .3), pena=.2, mira=me(0, .7, en(t, d * .62, d * .72)), susto=.8 * en(t, d * .62, d * .76)); k = en(t, -.1, d * .62); o.en(me(-1.05, -.44, k), 1.02, 0, -6); o.raiz.scale = (1.2,) * 3; o.pose(braD=(me(60, 99, k), me(26, -12, k)), antD=me(40, 2, k), braI=(me(70, 100, k), me(44, 26, k)), antI=30, tor=(14, -8), cab=(-4, 10 * math.sin(t * 2.3)), musI=10, musD=-12); toca(E, o, (me(-.62, .25, k), me(.66, .37, k))); o.cara(susto=.6)
    foco(E.k1, (2.4, 2.6, 3.2), (0, 0, 1.6), 70, LUN, 1.4); foco(E.k3, (-4., 2.4, 3.8), (-.6, .3, 1.4), 420, LUN, 1.2); foco(E.k2, (-5., -3., 2.5), (-1, .2, 1.2), 200, LUN, 2.); q = su(t / d); E.mira(Vector((me(2.9, 2.5, q), me(.95, .75, q), me(1.72, 1.74, q))) + temblor(t, .006), (-.28, .32, me(1.52, 1.56, q)), me(23, 25, q), me(2, -2, q))


def p03(E): E.base('luna', ('mundo', 'casas', 'puertas', 'vela', 'estrellas'), 'pq'); consombra(E); sinsombra(E.p, E.q)
def m03(E, t, d):
    """El panadero corre con su vela; su sombra le alcanza y le pone la mano encima."""
    p, q_ = E.p, E.q; x = me(-2.6, .2, sal(t / d)); f = t * 14; k = en(t, d * .35, d * .8); p.en(x, 0, .04 * abs(math.sin(f)), 0); corre(p, f, 1 - .6 * k, braD=(48, 26), antD=34, cab=(0, me(0, 34, k))); p.cara(susto=.4 + .6 * k, pena=1, boca=.6 * k); E.enciende(t, 1, E.mano(p) + Vector((.05, 0, .05)), 0, 60)
    q_.en(x - me(1.5, .86, k), me(1.15, 1.12, k), 0, me(-6, -14, k)); corre(q_, f + 1.2, 1 - .5 * k, braI=(me(110, 100, k), me(24, 20, k)), braD=(me(104, 86, k), me(24, -4, k)), antI=10, antD=10, tor=(22, 0)); q_.raiz.scale = (1.12,) * 3; toca(E, q_, (x + me(-.7, .12, k), me(.62, .40, k))); q_.cara(susto=.7)
    foco(E.k1, (3, 2.6, 3.4), (x, 0, 1.3), 120, LUN, 1.6); foco(E.k3, (max(x - 4., -5.), 2.6, 4), (x - .6, .3, 1.2), 480, LUN, 1.4); foco(E.k2, (x - 3, -4., 2.4), (x - .5, 0, 1), 200, LUN, 2.); q = su(t / d); E.mira(Vector((me(3.9, 3.5, q), me(-.5, -.5, q), me(1.05, 1.15, q))) + temblor(t, .012), (x - .35, .36, me(1.25, 1.35, q)), me(23, 25, q), me(4, -1, q))


def p04(E): E.base('luna', ('mundo', 'casas', 'puertas', 'vela', 'estrellas'), 'pq'); consombra(E); sinsombra(E.p, E.q)
def m04(E, t, d):
    """Se cambian: el se vuelve negro y se cae plano al suelo; la sombra coge color y se estira los brazos."""
    p, n = E.p, E.q; G = d * .26; f = en(t, G + .05, G + .62) ** 1.3; g = golpe(t, G, .3); a, b = (.35, -.15), (-.40, .85); n.raiz.scale = (1, 1, 1)
    if t < G: w = t * 30; p.en(*a, 0, 0); p.pose(braD=(70, 10), antD=30, braI=(60, 40), antI=30, tor=(-10, 0), cab=(-12, 34 + 4 * math.sin(w))); p.cara(susto=1, pena=1, boca=1); n.en(*b, 0, -40); n.pose(braI=(88, 0), antI=8, braD=(84, 0), antD=8, tor=(14, 0), cab=(0, 0)); n.cara(susto=.8)
    else: E.tumba(n, *a, 196, 1 - f, 0, 1.1, braI=(me(60, 20, f), me(40, 30, f)), braD=(me(70, 20, f), me(10, 30, f))); n.cara(susto=1); z = en(t, G + .25, G + .75); p.en(*b, 0, me(-40, -14, z)); p.pose(braI=(me(88, 26, z), me(0, 62, z)), antI=me(8, 90, z), braD=(me(84, 26, z), me(10, 62, z)), antD=me(8, 90, z), tor=(me(14, -8, z), 0), cab=(me(0, -10, z), 14 * math.sin(t * 4) * z)); p.cara(boca=.5 * z, parp=.35 * z, enfado=.3)
    E.enciende(t, 1 - .5 * g, (a[0] + .55, -.95, .03 + (.9 * max(0, 1 - (t / G)) if t < G else 0)), 0, 60)
    foco(E.k1, (3, 2.6, 3.4), (0, 0, 1.2), 160, LUN, 1.6); foco(E.k3, (-4., 2.6, 4), (-.3, .2, 1.), 420, LUN, 1.4); foco(E.k2, (-2, -4., 2.4), (0, 0, .8), 160, LUN, 2.); q = su(t / d); E.mira(Vector((me(4.0, 4.4, q), me(-.5, -.3, q), me(1.7, 2.5, q))) + temblor(t, .008 + .05 * g), (me(-.05, -.30, q), me(.22, .10, q), me(1.15, .70, q)), me(24, 23, q), me(-3, 2, q))


def p05(E): E.base('luna', ('mundo', 'casas', 'puertas', 'vela', 'estrellas'), 'b'); consombra(E)
def m05(E, t, d):
    """Un vecino sopla su vela en la puerta de casa."""
    b = E.b; G = d * .52; k = en(t, d * .1, G - .1); f = 1 - en(t, G, G + .07); b.en(-6.3, .1, 0, 14); b.pose(braD=(72, -14), antD=40, braI=(66, -14), antI=40, tor=(me(0, 14, k), 0), cab=(me(-8, 12, k), 0)); b.cara(boca=.55 * en(t, G - .14, G - .04), pena=.7, susto=.3 * (1 - k), parp=.4 * k); E.enciende(t, f, (E.mano(b) + E.mano(b, 'I')) / 2 + Vector((.06, 0, .06)), 0, 60); p = E.vela.location; E.hu.en(E.cam, t, (p.x, p.y, p.z + .4), (.02, .02), .5, .22, 1) if t > G else None
    foco(E.k1, (-3, 2.6, 3.4), (-6.3, 0, 1.5), 70, LUN, 1.6); foco(E.k3, (-6.6, 3., 3.6), (-6.3, 0, 1.5), 90, LUN, 1.); q = su(t / d); E.mira(Vector((me(-4.3, -4.5, q), me(-1.9, -1.7, q), 1.5)) + temblor(t, .006), (-5.90, .16, me(1.48, 1.50, q)), me(28, 30, q), me(-3, 2, q))


def p06(E): E.base('luna', ('mundo', 'casas', 'puertas', 'ventanas', 'estrellas', 'nubes'), ''); consombra(E)
def m06(E, t, d):
    """Tu casa y las de al lado: las ventanas se apagan de una en una."""
    for o, a in zip(E.luz, (.46, .68, .24, 0, 0, .10)): o.hide_render = t > d * a
    bombilla(E.b2, (-6.4, -1.5, 1.6), 70 * (t <= d * .46), (255, 190, 110)); bombilla(E.b3, (-6.4, 2.5, 1.6), 70 * (t <= d * .68), (255, 190, 110))
    foco(E.k1, (6, 6, 12), (-8, 0, 2), 900, LUN, 4.); q = su(t / d); E.mira(Vector((me(9.5, 8.2, q), me(-2.4, -1.4, q), me(4.8, 4.2, q))) + temblor(t, .008), (-8, .5, me(2.6, 2.8, q)), 19, me(3, -2, q))


def _cuarto(E, k=1.): foco(E.k3, r(-.5, 3.6, 3.2), r(-1.6, -1.2, .6), 120 * k, LUN, .9); foco(E.k1, r(3.2, 1.6, 3.4), r(-1.5, -.8, .8), 46 * k, LUN, 1.6)
def p07(E): E.base('cuarto', ('cuarto',), 's'); consombra(E)
def m07(E, t, d):
    """En la cama, a oscuras, con los ojos como platos."""
    s = E.s; w = math.sin(t * 34) * .5; k = en(t, d * .30, d * .52); s.en(R.x - 1.95, R.y - 2.5, R.z + .56 + .14 - .75, 0); s.pose(cuerpo=-90, braI=(6 + w, -2), braD=(6 - w, 6), antI=24, antD=24, cab=(me(24, 30, k), me(0, 38, k))); s.cara(susto=.9, pena=1, mira=me(0, .9, k), parp=parpadeo(t, .18)); _cuarto(E, 1.2); foco(E.k4, r(-1.2, -1.2, 2.6), r(-2.6, -2.5, .8), 40, LUN, .7); q = su(t / d); E.mira(Vector(r(me(-.55, -.85, q), me(-1.55, -1.75, q), me(2.05, 1.75, q))) + temblor(t, .006), r(-2.45, -2.45, .80), me(27, 30, q), me(-8, -3, q))


def p08(E): E.base('cuarto', ('cuarto',), 'o'); consombra(E)
def m08(E, t, d):
    """A ras de suelo, desde la cama: unos pies negros que se acercan."""
    o = E.o; f = t * 7.5; w = math.sin(f); o.en(R.x + me(1.5, .35, t / d), R.y + me(1.2, -.9, t / d), R.z, 226); corre(o, f, .55, braI=(30, 10), braD=(30, 10), tor=(6, 0)); o.cara(); _cuarto(E, 1.6); foco(E.k2, r(3.0, 3.0, 2.0), r(0, 0, .3), 90, LUN, 1.2); q = su(t / d); E.mira(Vector(r(-1.55, -2.0, .30)) + temblor(t, .004), r(me(.9, .5, q), me(.5, -.3, q), me(.62, .72, q)), me(24, 22, q), me(5, 2, q))


def _enpared(E, t, k=1.7, y=1.15, **p):
    """Tu sombra en la pared del fondo, plana y enorme."""
    o = E.o; o.en(R.x - 2.95, R.y + y, R.z + .02, 0); o.raiz.scale = (.03, k, k); d = dict(braI=(0, 8), braD=(0, 8)); d.update(p); o.pose(**d)
def p09(E): E.base('cuarto', ('cuarto', 'vela'), 'so'); consombra(E); sinsombra(E.s, E.o)
def m09(E, t, d):
    """Se enciende la vela: tu cara, y en la pared, tu sombra."""
    s = E.s; G = d * .28; k = en(t, G, G + .10) + .5 * golpe(t, G + .06, .2); s.en(R.x - .4, R.y - .60, R.z, 0); lleva(E, t, s, min(1.2, k), 70, cab=(me(10, 2, k), 0), braD=(70, -14), antD=44); s.cara(susto=.4 + .3 * (1 - min(1, k)), pena=.8, parp=.6 * golpe(t, G, .25)); _enpared(E, t); E.o.cara(parp=1); foco(E.k3, r(-.5, 3.4, 3.2), r(-1.6, -.4, 1), 80, LUN, .9); q = su(t / d); E.mira(Vector(r(me(2.9, 3.8, q), me(-.35, -.30, q), 1.55)) + temblor(t, .006), r(-1.0, me(-.35, .0, q), me(1.45, 1.55, q)), me(26, 24, q), me(3, 0, q)); foco(E.k4, r(1.2, .2, 2.2), r(-3, .35, 1.7), 90 * min(1, k), (255, 186, 110), .8)


def p10(E): E.base('cuarto', ('cuarto', 'vela'), 'so'); consombra(E); sinsombra(E.s, E.o)
def m10(E, t, d):
    """Levantas la mano. En la pared no se mueve nada."""
    s = E.s; k = en(t, d * .16, d * .60); s.en(R.x - .4, R.y - .60, R.z, 0); lleva(E, t, s, 1, 70, braD=(66, -14), antD=44, braI=(me(10, 174, k), me(9, 12, k)), antI=me(14, 10 + 8 * math.sin(t * 9), k), cab=(2, me(0, 34, en(t, d * .55, d * .85)))); s.cara(susto=.3, pena=.6, mira=me(0, .9, en(t, d * .5, d * .8))); _enpared(E, t); E.o.cara(parp=1); foco(E.k3, r(-.5, 3.4, 3.2), r(-1.6, -.4, 1), 30, LUN, .9); foco(E.k4, r(1.2, .2, 2.2), r(-3, .35, 1.7), 90, (255, 186, 110), .8); q = su(t / d); E.mira(Vector(r(me(4.2, 3.9, q), -.30, 1.6)) + temblor(t, .006), r(-1.0, .06, me(1.62, 1.66, q)), 24, me(-2, 1, q))


def p11(E): E.base('cuarto', ('cuarto', 'vela'), 'so'); consombra(E); sinsombra(E.s, E.o)
def m11(E, t, d):
    """La sombra ladea la cabeza, abre los ojos y se cruza de brazos."""
    s = E.s; k = en(t, d * .12, d * .55); a = en(t, d * .22, d * .34); s.en(R.x - .4, R.y - .95, R.z, 150); s.pose(braI=(168, 26), antI=10, braD=(66, -14), antD=44, cab=(-10, 10), tor=(-8 * a, 0)); s.cara(susto=1, boca=.6 * a); E.enciende(t, 1, r(-.55, -.35, 1.1), 0, 70); o = E.o; _enpared(E, t, 1.7, .35, cab=(0, 0, 24 * k), braI=(0, me(8, 34, k)), braD=(0, me(8, 34, k)), antI=(0, -96 * k), antD=(0, -96 * k)); o.cara(parp=1 - a, susto=.7); foco(E.k4, r(1.2, .2, 2.2), r(-3, .35, 2.1), 110, (255, 186, 110), .8); q = su(t / d); E.mira(Vector(r(me(1.9, 1.3, q), me(.55, .45, q), me(1.7, 1.9, q))) + temblor(t, .006), r(-2.9, me(.15, .30, q), me(2.15, 2.35, q)), me(28, 30, q), me(3, -3, q))


def p12(E): E.base('cuarto', ('cuarto', 'vela'), 's'); consombra(E)
def m12(E, t, d):
    """Soplas."""
    s = E.s; G = d * .50; k = en(t, .02, G - .08); f = 1 - en(t, G, G + .07); s.en(R.x - .4, R.y - .25, R.z, 0); s.pose(braD=(72, -14), antD=44, braI=(66, -14), antI=44, tor=(me(-6, 14, k), 0), cab=(me(-10, 10, k), 0)); s.cara(enfado=.5, boca=.6 * en(t, G - .12, G - .03), susto=.5 * (1 - f), pena=.5, parp=.3 * k * f); E.enciende(t, f, (E.mano(s) + E.mano(s, 'I')) / 2 + Vector((.06, 0, .05)), 0, 70); p = E.vela.location; E.hu.en(E.cam, t, (p.x, p.y, p.z + .4), (.02, .02), .5, .22, 1) if t > G else None; foco(E.k3, r(-.5, 3.4, 3.2), r(-.6, -.3, 1.4), 130, LUN, .9); q = su(t / d); E.mira(Vector(r(me(1.0, .8, q), me(-2.5, -2.3, q), 1.55)) + temblor(t, .006), r(-.05, -.2, me(1.44, 1.48, q)), me(30, 33, q), me(-3, 1, q))


_g = random.Random(5); OJ = []
for k in range(26):       # parejas de ojos repartidas por las dos paredes, sin pisar las dos siluetas ni otros ojos
    for _ in range(400):
        w = k % 2; a = _g.uniform(-2.6, 2.6); z = _g.uniform(.5, 3.6); e = _g.uniform(.9, 1.6)
        if w == 0 and any(abs(a - y) < h * .36 + .30 and z < h * 2.0 + .25 for y, h in ((2.05, 1.75), (.10, 1.45))): continue
        if any(q[4] == w and abs((q[1] - R.y if w == 0 else q[0] - R.x) - a) < .62 and abs(q[2] - R.z - z) < .30 for q in OJ): continue
        break
    OJ.append((R.x - 2.93, R.y + a, R.z + z, e, 0) if w == 0 else (R.x + a, R.y + 2.93, R.z + z, e, 1))
def p13(E): E.base('cuarto', ('cuarto',), 'sor'); consombra(E); sinsombra(E.s, E.o, E.o2)
def m13(E, t, d):
    """A oscuras: se abren ojos por todas las paredes."""
    s = E.s; k = en(t, d * .3, d * .55); _enpared(E, t, 1.75, 2.05, braI=(0, me(8, 60, k)), braD=(0, me(8, 60, k)), antI=(0, 40), antD=(0, 40)); o = E.o2; o.en(R.x - 2.94, R.y + .10, R.z + .02, 0); o.raiz.scale = (.03, 1.45, 1.45); o.pose(braI=(0, me(8, 70, k)), braD=(0, me(8, 70, k)), antI=(0, 40), antD=(0, 40)); [z.cara(susto=.8, parp=1 - en(t, a, a + .1)) for z, a in ((E.o, .02), (o, d * .14))]; E.ojos(t + 1, OJ, [en(t, .05 + d * .62 * (i / 26) ** 1.6, .15 + d * .62 * (i / 26) ** 1.6) for i in range(26)]); s.en(R.x - .4 + .5 * k, R.y - .25, R.z, 0); s.pose(braI=(me(66, 40, k), me(-14, 30, k)), braD=(me(72, 40, k), me(-14, 30, k)), antI=60, antD=60, tor=(-6 * k, 0), cab=(-4, 30 * math.sin(t * 5) * k)); s.cara(susto=1, pena=1, boca=.6 * k, mira=math.sin(t * 5) * k); foco(E.k1, r(2.6, 1.2, 2.6), r(-.4, -.2, 1.5), 75, LUN, .8); foco(E.k3, r(-1.6, 2.4, 3.2), r(-.4, -.2, 1.5), 46, LUN, .6); q = su(t / d); E.mira(Vector(r(me(2.3, 3.4, q), me(-1.3, -1.9, q), me(1.55, 1.7, q))) + temblor(t, .010), r(-.9, .35, me(1.5, 1.65, q)), me(27, 22, q), me(3, -3, q))


def p14(E): E.base('luna', ('mundo', 'casas', 'puertas', 'estrellas', 'nubes'), 'sor'); consombra(E)
def m14(E, t, d):
    """Sales corriendo hacia camara; detras, lo negro se come la calle."""
    s = E.s; x = me(-4.6, 1.4, t / d); f = t * 17; s.en(x, 0, .06 * abs(math.sin(f)), 0); corre(s, f, 1., cab=(-6, 26 * math.sin(t * 4))); s.cara(susto=1, pena=1, boca=.9); m = x - me(1.9, .9, t / d); E.mancha(t, m, -9, 0, 5.2); E.ojos(t, [(m - .5 - 1.3 * j - .3 * i, (i - 2) * .95 + .3 * (j % 2), me(.25, 1.9, ((i * 7 + j * 3) % 5) / 4), 1.3, 0) for j in range(3) for i in range(5)])
    for o, y, h in ((E.o, -.95, 0), (E.o2, 1.0, 1.7)): o.en(m - .55, y, 0, 0); o.raiz.scale = (1.15, 1.15, 1.15); corre(o, f + h + 1, 1., braI=(100 + 12 * math.sin(f), 12), braD=(100 - 12 * math.sin(f), 12), antI=10, antD=10, tor=(28, 0), cab=(-24, 0)); o.cara(susto=.8)
    foco(E.k1, (x + 3, 2.6, 3.4), (x, 0, 1.3), 200, LUN, 1.6); foco(E.k3, (x - 5., 3.6, 5), (x - 1, .3, 1.), 700, LUN, 1.6); foco(E.k2, (x + 1, -4., 2.4), (x, 0, 1), 160, LUN, 2.); q = t / d; E.mira(Vector((x + me(4.0, 3.6, q), me(.9, .6, q), me(.85, 1.0, q))) + temblor(t, .03), (x - .5, .05, me(1.25, 1.3, q)), 23, me(-5, 4, q))


def p15(E): E.base('luna', ('mundo', 'casas', 'puertas', 'estrellas'), 'so'); consombra(E); sinsombra(E.o)
def m15(E, t, d):
    """A ras de suelo: la sombra se desliza y su mano llega a tu bota."""
    s, o = E.s, E.o; x = me(-1.8, 3.4, t / d); f = t * 17; s.en(x, 0, .05 * abs(math.sin(f)), 0); corre(s, f, 1.); s.cara(susto=1, boca=1); k = en(t, 0, d * .92); w = math.sin(t * 19); o.en(x - me(3.1, 2.15, k), .10 + .05 * w, .02, 0); o.raiz.scale = (1.1, 1.1, .75); o.pose(cuerpo=84, alto=-9.5, braI=(186, 10 + 4 * w), braD=(me(130, 194, k), me(30, 0, k)), antI=2, antD=2, cab=(-54, 0), musI=(8 * w, 6), musD=(-8 * w, 6)); o.cara(susto=.9); E.mancha(t, x - me(2.6, 1.9, k), x - 9, .1, 3.4)
    foco(E.k1, (x + 2, 2.6, 2.6), (x - .5, 0, .4), 220, LUN, 1.4); foco(E.k3, (x - 4., -3., 3.4), (x - .8, .1, .2), 420, LUN, 1.4); q = t / d; E.mira(Vector((x + me(1.7, 1.2, q), me(-1.35, -1.15, q), me(.62, .50, q))) + temblor(t, .022), (x - me(.80, .60, q), .05, me(.42, .36, q)), me(20, 23, q), me(6, -2, q))


def p16(E): E.base('luna', ('mundo', 'casas', 'puertas', 'nubes'), 's'); consombra(E)
def m16(E, t, d):
    """Sale el sol y barre la calle; lo negro se encoge detras de ti. Estas de rodillas, sin aliento."""
    s = E.s; k = en(t, d * .10, d * .62); ambiente(E, 'luna', 'alba', k); E.mancha(t, me(1.3, -9.5, en(t, d * .08, d * .60)), -9.6, 0, 5.2); w = math.sin(t * 9); u = en(t, d * .55, d * .95); s.en(2.2, 0, 0, 0); s.pose(alto=me(-6, -5.6, u), musI=(me(8, 80, u), 5), musD=(4, 5), panI=me(-94, -90, u), panD=-92, tor=(me(34, 10, u) + 4 * w * (1 - u), 0), cab=(me(20, -14, u), 0), braI=(me(44, 20, u), 6), braD=(me(44, 20, u), 6), antI=6, antD=6); s.cara(parp=me(.2, .5, k) * (1 - u), pena=1 - u, boca=.35 + .2 * w, susto=.3 * (1 - u)); foco(E.k4, (9, 1.5, 3.0), (1.5, 0, 1.), 1500 * k, (255, 190, 112), 1.6); foco(E.k1, (4.5, 3, 3.2), (2.2, 0, 1), me(120, 60, k), LUN, 1.6); foco(E.k3, (-2, 3, 4), (2., 0, 1.), me(300, 160, k), FRI, 1.4); q = su(t / d); E.mira(Vector((me(5.8, 5.4, q), me(-1.7, -1.4, q), me(.75, .85, q))) + temblor(t, .008), (me(1.4, 1.9, q), .1, me(1.05, 1.15, q)), me(22, 25, q), me(-4, 1, q))


def p17(E): E.base('alba', ('mundo', 'casas', 'puertas', 'nubes'), 'sb'); consombra(E); sinsombra(E.s)
def m17(E, t, d):
    """Saltas con los brazos en alto. La camara baja hasta el suelo: ahi hay alguien."""
    s, o = E.s, E.o; w = abs(math.sin(t * 7.5)); k = en(t, 0, .22); s.en(2.2, 0, .32 * w, 0); s.pose(braI=(me(20, 168, k) + 10 * math.sin(t * 15), me(6, 24, k)), braD=(me(20, 168, k) - 10 * math.sin(t * 15), me(6, 24, k)), antI=10, antD=10, tor=(-8, 0), cab=(-14, 0), musI=(-14 * w, 7), musD=(14 * w, 7), panI=-24 * w, panD=-24 * w); s.cara(boca=1, parp=.5); quieto(E.b, -1.5, 1.6, 0, t, braI=(150 + 14 * math.sin(t * 11), 20)); E.b.cara(boca=.5, parp=.4); foco(E.k4, (8, 2.5, 3.6), (2.2, 0, 1.2), 900, (255, 196, 124), 1.6); foco(E.k1, (5, 3, 3.4), (2.2, 0, 1.2), 160, CAL, 1.6); foco(E.k3, (-1.5, 2.4, 4), (2.2, 0, 1.5), 220, FRI, 1.4); q = su(t / d); E.mira(Vector((me(5.6, 5.9, q), me(-1.2, -1.6, q), me(.55, .40, q))) + temblor(t, .010), (2.1, .0, me(1.55, 1.35, q)), me(25, 23, q), me(3, -3, q))


def p18(E): E.base('dia', ('mundo', 'casas', 'puertas', 'nubes'), 'bcd'); consombra(E)
def m18(E, t, d):
    """Desde el suelo: vienen de frente y te pasan por encima, bota a bota."""
    for s, a, y, v, f in ((E.b, 2.3, -.12, -2.2, 0.), (E.c, 4.6, .42, -2.4, 1.9), (E.d, 6.4, -.42, -2.6, .8)):
        s.en(a + v * t, y, 0, 180); w = math.sin(t * 9 + f); s.pose(musI=(40 * w, 3), musD=(-40 * w, 3), braI=(-26 * w, 5), braD=(26 * w, 5), tor=(4, 0), cab=(4, 0)); s.cara(parp=.2)
    foco(E.k1, (-1.4, 2.4, 1.6), (1, 0, 1.2), 170, CAL, 1.8); foco(E.k2, (-1.4, -2.4, .8), (1, 0, 1.), 90, FRI, 1.8); q = su(t / d); E.mira(Vector((0, .02, .0)) + temblor(t, .012), (1.2, me(.05, -.05, q), me(.50, .72, q)), me(17, 16, q), me(-6, 8, q))


def p19(E): E.base('dia', ('mundo', 'casas', 'puertas', 'nubes'), 'so'); consombra(E); sinsombra(E.s, E.o)
def m19(E, t, d):
    """Tu cuerpo se va a casa y te arrastra por los pies. Se gira: tiene los ojos blancos."""
    s, o = E.s, E.o; x = me(-1.4, -3.4, t / d); f = t * 9; k = en(t, d * .35, d * .62); s.en(x, 0, .03 * abs(math.sin(f)), 180); anda(s, f, .8, cab=(me(-4, 10, k), 128 * k * .62), tor=(-2, 40 * k), braI=(-24 * math.sin(f) * .8, 6), braD=(24 * math.sin(f) * .8, 6)); s.cara(boca=.45 * k, enfado=.7 * k, parp=.15 * k); [setattr(i, 'hide_render', k > .3) for i in s.iris]; E.tumba(o, x + .12, 0, 3 * math.sin(f * .5), 0, 0, 1.15, braI=(150 + 8 * math.sin(f), 26), braD=(150 - 8 * math.sin(f), 26), cab=(0, 0, 8 * math.sin(f))); o.cara(susto=.9, parp=parpadeo(t, d * .5)); luz3(E, (x + .6, 0), 1.3); q = su(t / d); E.mira(Vector((me(2.9, 1.6, q), me(-1.1, -.9, q), me(1.9, 1.75, q))) + temblor(t, .008), (me(-.55, -2.2, q), .0, me(.75, .85, q)), 24, me(-3, 2, q))


def p20(E): E.base('dia', ('mundo', 'casas', 'puertas', 'nubes'), 'sobc'); consombra(E); sinsombra(E.s, E.o)
def m20(E, t, d):
    """Pasa el dia entero: el sol cae y tu sigues ahi, en el suelo, parpadeando."""
    s, o = E.s, E.o; k = en(t, d * .20, d); ambiente(E, 'dia', 'ocaso', min(1, k * 2)) if k < .5 else ambiente(E, 'ocaso', 'luna', k * 2 - 1); s.en(-5.4, 0, 0, 0); s.pose(cruz=0, braI=(24, 44), braD=(24, 44), antI=(80, -70), antD=(80, -70), tor=(-6, 0), cab=(-4, 10 * math.sin(t * 5)), musI=(0, 5), musD=(0, 5)); s.cara(parp=.3, boca=.3); [setattr(i, 'hide_render', True) for i in s.iris]; E.tumba(o, -5.2, 0, 8, 0, 0, me(1.05, 1.5, k), braI=(14, 26), braD=(14, 26)); o.cara(susto=.8, parp=max(parpadeo(t, d * .25, d * .6), 0))
    for z, y, v, a in ((E.b, 1.9, 3.4, -9), (E.c, -2.0, -3.4, 2.)): z.en(a + v * t * 1.6, y, 0, 0 if v > 0 else 180); anda(z, t * 16, 1.)
    luz3(E, (-4.2, 0), me(1.3, 1.1, k), 1., me(1, 0, k) and tuple(me(a, b, k) for a, b in zip(CAL, LUN)), LUN); q = su(t / d); E.mira(Vector((me(-.6, -1.0, q), me(-1.0, -.6, q), me(2.6, 2.4, q))) + temblor(t, .006), (-4.6, .1, me(.70, .75, q)), 24, me(2, -2, q))


def p21(E): E.base('luna', ('mundo', 'casas', 'puertas', 'vela', 'estrellas', 'nubes'), 'so'); consombra(E); sinsombra(E.s, E.o)
def m21(E, t, d):
    """Es de noche. El que lleva tu cara enciende una vela, y tu abres los ojos y empiezas a levantarte: vuelve a empezar."""
    E.s.cara(parp=parpadeo(t, .35), pena=.2); _inicio(E, t - d, .52 * en(t, d * .42, d + .12), 0, en(t, d * .18, d * .36), d)


PLANOS = {'p%02d' % k: (globals()['p%02d' % k], globals()['m%02d' % k]) for k in range(1, 22)}
