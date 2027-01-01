# En esta aldea las manos hacen lo que quieren. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import manos
from comun import *
import comun
from manos import Q, rad, K, N

FRASES = ["In this village, your hands do whatever they want.", "And yours just slapped the blacksmith.", "So you tie them up.", "But at night, they drag you out of bed.", "Across the village. Up the hill. Into the mine.", "And they start digging.", "You beg them to stop. And then, something knocks back.",
          "And they pull out another hand.", "It's the baker. Three days in the dark.", "And only the blacksmith knew.", "So in the morning, you don't stop them."]
PAUSA = [.2, .35, .35, .3, .3, .35, .75, .4, .5, .5, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 10)]
ENTRA = [0, (0, 1.10, 0), 1, 2, 3, (3, .80, 0), 4, (4, 1.02, 0), (4, 1.80, 0), 5, 6, (6, 1.18, 0), 7, 8, (8, .80, 0), 9, (9, .80, 0), 10, (10, .62, 0)]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .30)
construir = manos.Manos
CAL, FRI, LUN, VEL, ALB = (255, 226, 190), (190, 214, 255), (186, 208, 255), (255, 180, 96), (255, 196, 140)
CALLE = ('mundo', 'casas', 'puertas', 'hoja', 'nubes'); NOCHE = ('mundo', 'casas', 'puertas', 'hoja', 'ventanas', 'estrellas')


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def quieto(s, x, y, g, t, f=0., z=0, **p): r_ = math.sin(t * 2.2 + f); s.en(x, y, z, g); d = dict(braI=(8 + 3 * r_, 7), braD=(8 - 3 * r_, 7), antI=16, antD=16, tor=(2 + 1.5 * r_, 0), cab=(3 * r_, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def k3(*p): return (K.x + p[0], K.y + p[1], K.z + p[2])
def n3(*p): return (N.x + p[0], N.y + p[1], N.z + p[2])
def arrastra(E, x, y, z, g, t, pende=0., v=1., **p):
    """Las manos tiran de ti boca abajo: avanzan a zarpazos y tu cuerpo va detras a rastras. x, y, z: la cadera."""
    s = E.s; a = t * 15; w = math.sin(a) * v; s.en(x, y, 0, g); s.raiz.location.z = z - .75 + .15 + .05 * abs(w); d = dict(cuerpo=84 - pende, cab=(-70, 10 * math.sin(t * 4), 0), braI=(158 + 20 * w, 10), antI=18 - 18 * w, braD=(158 - 20 * w, 10), antD=18 + 18 * w, musI=(-4 + 7 * w, 10), musD=(-4 - 7 * w, 10), panI=-16 - 12 * w, panD=-16 + 12 * w, tor=(0, 5 * w)); d.update(p); s.pose(**d)


# ---------- la bofetada ----------
def _golpe(E, t, G, rojo=0.):
    """Tu (de perfil, a la izquierda) y el herrero (a la derecha). Fuera de G, la mano va cargada; en G le da en la mejilla."""
    s, h = E.s, E.h; u = t - G; k = en(u, -.13, -.0) if u < 0 else 1 - .0 * u; r_ = golpe(u, 0, .5) if u >= 0 else 0.; w = math.sin(u * 42) * r_; m = en(u, .16, .42) if u > 0 else 0.
    s.en(.0, -.44, 0, 90); s.pose(braD=(me(me(70, 116, k), 60, m), me(me(64, -6, k), 70, m)), antD=me(me(50, 4, k), 30, m), braI=(20, 30), antI=50, tor=(4, me(-26, 22, k) * (1 - m) - 20 * m), cab=(0, me(20, -14, k) - 8 * m)); s.cara(susto=1, boca=.8, pena=.6, mira=.6)
    p = r_ * (1 if u >= 0 else 0); h.en(-.02, .46, 0, -90); h.pose(tor=(-10 * p, 10 * p, 8 * p), cab=(-6 * p, 34 + 26 * p + 8 * w, 16 * p), braI=(10 + 40 * p, 20 + 30 * p), braD=(10 + 40 * p, 20 + 30 * p), antI=20, antD=20); h.j['cab'].scale = (1 + .16 * p, 1 - .24 * p, 1 + .05 * p); h.cara(susto=p, boca=p, enfado=.8 * (1 - p), parp=.0)
def p01(E): E.base('dia', CALLE + ('falta',), 'shf')
def m01(E, t, d):
    """Zas: el primer fotograma es el golpe. Te miras la mano. Y otra vez."""
    B = .62; _golpe(E, t, 0 if t < B - .15 else B); E.ens(E.mar, t > .2); f = E.f; quieto(f, -2.6, -1.5, 20, t, braI=(112, -20), antI=62, braD=(112, -20), antD=62); f.cara(susto=1); v = E.grupos['falta']; v.location = (-6.9, .05, 3.55); v.scale = (1.35,) * 3; luz3(E, (0, 0), 1.25, 1., h=1.5); g = max(golpe(t, 0, .2), golpe(t, B, .2) if t >= B else 0); foco(E.k4, (1.6, .3, 2.2), (0, .3, 1.6), 50, CAL, .5); q = su(t / d); E.mira(Vector((me(3.0, 2.6, q), me(-.3, .2, q), me(1.55, 1.6, q))) + temblor(t, .03 * g), (0, .0, me(1.50, 1.52, q)), 25, me(-5, 3, q))
def p02(E): E.base('dia', CALLE + ('falta', 'marca'), 'shfb')
def m02(E, t, d):
    """Toda la calle peleandose con sus manos: el granjero se tapa los ojos con su ala, el pescador se estira de la nariz, tu luchas con las tuyas."""
    w = math.sin(t * 17); f, b, s = E.f, E.b, E.s; f.en(-1.3, -1.25, 0, 16); f.pose(braI=(104, -14), antI=40 + 34 * w, braD=(104, -14), antD=40 - 34 * w, tor=(0, 6 * w), cab=(-10, 26 * w)); f.cara(boca=.8, pena=.7, susto=.5); a = abs(math.sin(t * 8)); b.en(-1.5, 1.30, 0, -16); b.pose(braD=(168 + 10 * a, 20 + 30 * a), antD=10, braI=(168 + 10 * a, 20 + 30 * a), antI=10, tor=(-4, 0), cab=(-16, 0), musI=(10 * w, 8), musD=(-10 * w, 8)); b.raiz.location.z += .28 * a; b.cara(susto=1, boca=.7)
    s.en(.35, .0, 0, 8); s.pose(braD=(me(150, 70, .5 + .5 * w), 30 * w), antD=40, braI=(100 - 30 * w, -24), antI=70, tor=(-6, 12 * w), cab=(-10, 16 * w, 6 * w), musI=(10, 12), musD=(-14, 12)); s.cara(susto=.8, boca=.7, pena=.6); quieto(E.h, -3.1, .1, 0, t, cab=(8, 0), braI=(30, 34), braD=(30, 34), antI=70, antD=70); E.h.cara(enfado=1); E.grupos['falta'].location = (-6.9, .05, 3.55); luz3(E, (-.4, 0), 1.25, 1.2); q = su(t / d); E.mira((me(5.2, 4.5, q), me(.5, .0, q), me(1.5, 1.6, q)), (-.5, .0, me(1.42, 1.44, q)), 24, me(3, -2, q))
def p03(E): E.base('dia', CALLE + ('marca', 'falta'), 'sh')
def m03(E, t, d):
    """El herrero, con tu mano marcada en la cara, se gira muy despacio. Tu escondes las manos detras."""
    k = en(t, .2, .95); w = math.sin(t * 30) * (1 - k); h, s = E.h, E.s; E.grupos['falta'].location = (-6.9, .05, 3.55); h.en(.0, .28, 0, 74 - 46 * k); h.pose(cab=(4, me(30, 12, k), -4), tor=(8 * k, 0), braI=(20, 30), braD=(20, 30), antI=60 * k, antD=60 * k); h.cara(enfado=1, boca=0, parp=parpadeo(t, .5)); manos.tinte(h, (255, 60, 40), .16 * k); s.en(-1.25, -.72, 0, 20); s.pose(braI=(-38, 4), antI=44 + 6 * w, braD=(-38, 4), antD=44 - 6 * w, tor=(-6, 0), cab=(-4, 26)); s.cara(susto=.9, pena=1, boca=.25, mira=.7); luz3(E, (-.1, 0), 1.15, .95, h=1.5); q = su(t / d); E.mira((me(2.9, 2.2, q), me(.5, .3, q), me(1.45, 1.55, q)), (-.3, me(-.02, .06, q), me(1.58, 1.64, q)), 26, me(-3, 2, q))


# ---------- las atas ----------
def p04(E): E.base('dia', CALLE + ('sogas', 'nudo'), 'sf')
def m04(E, t, d):
    """El granjero aprieta el nudo con todo el cuerpo y tus manos patalean."""
    w = math.sin(t * 24); k = en(t, .1, .5); s = E.s; s.en(-.15, -.42, 0, 42); s.pose(braI=(68 + 4 * w, -26), antI=18, braD=(68 + 4 * w, -26), antD=18, tor=(-6 - 6 * k, 0), cab=(6, 10)); s.cara(enfado=.6, boca=.5, parp=.4 * k); bpy.context.view_layer.update(); a, b = E.mano(s, 'I'), E.mano(s, 'D'); c = (a + b) / 2; E.nud.location = c + Vector((.02, .02, .12)); E.nud.rotation_euler = (0, rad(6 * w), rad(42)); f = E.f; f.en(.15, .78 + .10 * k, 0, -112); f.pose(braI=(74, -8), antI=14, braD=(74, -8), antD=14, tor=(6 - 20 * k, 0), cab=(6, 0), musI=(20 * k, 6), musD=(-16 * k, 6)); f.cara(enfado=.7, boca=.4 * k); luz3(E, (0, .1), 1.2, 1., h=1.3); q = su(t / d); E.mira((me(3.4, 2.8, q), me(-.5, .1, q), me(1.7, 1.6, q)), (0, .12, me(1.28, 1.30, q)), 25, me(4, -2, q))


# ---------- de noche ----------
def _cuarto(E): r = lambda *p: (manos.olvido.R.x + p[0], manos.olvido.R.y + p[1], manos.olvido.R.z + p[2]); foco(E.k3, r(-.5, 3.6, 3.2), r(-1.6, -1.2, .6), 260, LUN, .9); foco(E.k4, r(1.2, -.4, 2.8), r(-1.9, -2.3, 1.1), 210, LUN, 1.0); return r
def p05(E): E.base('cuarto', ('cuarto', 'sogas'), 's')
def m05(E, t, d):
    """Duermes. Las manos, atadas, se levantan solas, miran a un lado y a otro, y tiran."""
    r = _cuarto(E); R = manos.olvido.R; s = E.s; k = en(t, .05, .4); m = 24 * math.sin(t * 8) * k * (1 - en(t, .8, .95)); u = en(t, .9, 1.25); s.en(R.x - 1.85 + .9 * u, R.y - 2.45 + .15 * u, R.z + .56 + .14 - .75, 0); s.pose(cuerpo=-90 + 34 * u, braI=(me(10, 92, k) + 20 * u, -14), antI=me(0, 46, k) * (1 - u), braD=(me(10, 92, k) + 20 * u, -14), antD=me(0, 46, k) * (1 - u), cab=(me(16, -20, u), m * .0, 0), musI=(20 * u, 4), musD=(20 * u, 4)); s.j['antI'].rotation_euler.z = rad(m); s.j['antD'].rotation_euler.z = rad(m); s.cara(parp=1 - en(t, .95, 1.05), susto=u, boca=.25 + .6 * u); q = su(t / d); E.mira(r(me(.9, .5, q), me(-.6, -.9, q), me(2.1, 1.95, q)), r(-1.95, -2.35, me(1.05, 1.15, q)), 25, me(-4, 2, q))
def p06(E): E.base('luna', NOCHE + ('sogas',), 's')
def m06(E, t, d):
    """Sales por la puerta a rastras, con la boca abierta."""
    E.abre(1); x = me(-7.3, -5.0, su(t / d) * .9 + .1 * t / d); arrastra(E, x, .48, .02, 0, t); E.s.cara(susto=1, boca=1, pena=.5); foco(E.k1, (-3.0, 2.6, 2.8), (-5.4, .4, .4), 190, LUN, 1.2); foco(E.k2, (-3.0, -2.2, 2.2), (-5.6, .3, .4), 100, LUN, 1.6); foco(E.k3, (-9.4, .6, 2.4), (-6.4, .5, .4), 120, VEL, .8); q = su(t / d); E.mira(Vector((me(-1.9, -1.5, q), me(1.0, .3, q), me(.62, .74, q))) + temblor(t, .01), (me(-5.8, -4.6, q), .45, me(.62, .50, q)), 24, me(5, -3, q))


# ---------- calle, monte y mina ----------
def p07(E): E.base('luna', NOCHE + ('sogas',), 'sf')
def m07(E, t, d):
    """Cruzas la aldea boca abajo, a toda velocidad. El granjero lo ve desde su puerta."""
    x = me(-3.4, 1.0, t / d); arrastra(E, x, .0, .02, 0, t * 1.25); E.s.cara(susto=1, boca=.7, pena=.6); quieto(E.f, -3.6, 1.45, -22, t, cab=(20, me(10, -24, t / d))); E.f.cara(susto=.9, boca=.6); E.nube_de(t, (x - .9, 0, -.1), .5) if t < .5 else None; luz3(E, (x, 0), 1.0, 1., LUN, LUN, h=.6); q = su(t / d); E.mira(Vector((x + me(3.3, 2.6, q), me(-.9, .5, q), me(.9, 1.0, q))) + temblor(t, .012), (x + .1, .05, me(.72, .60, q)), 23, me(-6, 4, q))
def p08(E): E.base('luna', ('monte', 'estrellas', 'sogas', 'luna'), 's')
def m08(E, t, d):
    """Monte arriba, escalon a escalon, dando con la barbilla en cada uno."""
    x = me(2.9, -.7, t / d); z = (3 - x) * .75 + 1.25; b = abs(math.sin(t * 15)); arrastra(E, N.x + x, N.y - .5, N.z + z + .10 * b, 180, t * 1.2, pende=34, cab=(-78 + 16 * b, 0, 0)); E.s.cara(susto=.9, boca=.6, parp=.7 * b); E.luna.location = n3(-60, -16, 42); E.luna.scale = (.25,) * 3; foco(E.k1, n3(x - 3.0, 1.9, z + 4.4), n3(x - .4, -.5, z), 230, LUN, 1.4); foco(E.k2, n3(x - 2.8, -2.9, z + 3.6), n3(x - .4, -.5, z), 120, LUN, 1.6); foco(E.k3, n3(x + 3.2, .4, z + 3.), n3(x, -.5, z), 190, LUN, 1.); q = su(t / d); E.mira(Vector(n3(x - me(3.1, 2.7, q), me(.5, -.9, q), z + me(3.1, 2.9, q))) + temblor(t, .012), n3(x - .35, -.5, z + me(.35, .30, q)), 23, me(-5, 4, q))
def p09(E): E.base('luna', ('monte', 'estrellas', 'sogas', 'farol'), 's')
def m09(E, t, d):
    """Las manos te meten en la mina. Clavas los pies; no sirve de nada."""
    k = en(t, .1, d * .5); u = en(t, d * .5, d); x = -4.3 - .45 * k - 2.6 * u; w = math.sin(t * 30) * (1 - u); s = E.s; s.en(N.x + x, N.y - .5, N.z + 5, 180); s.pose(braI=(96, -6), antI=2, braD=(96, -6), antD=2, tor=(-22 + 50 * u, 34 * (1 - u)), cab=(-10, 82 * (1 - u), 6), musI=(44 - 70 * u + 3 * w, 9), panI=-6 - 30 * u, musD=(30 - 70 * u - 3 * w, 9), panD=-6 - 40 * u, cuerpo=-6 + 34 * u); s.cara(susto=1, boca=1, pena=.5); E.far.location = n3(-5.5, 1.15, 5); bombilla(E.b1, n3(-5.3, 1.15, 5.5), 46 * llama(t), VEL); foco(E.k1, n3(.2, 2.6, 8.6), n3(x, -.5, 6), 210, LUN, 1.4); foco(E.k2, n3(-.4, -3.4, 7.4), n3(x, -.5, 6), 110, LUN, 1.6); q = su(t / d); E.mira(n3(me(.2, -.9, q), me(-1.4, -.7, q), me(6.1, 6.3, q)), n3(-5.6, -.40, me(6.5, 6.4, q)), 24, me(4, -2, q))


# ---------- la mina ----------
MINA = ('galeria', 'farol', 'sogas')
def _mina(E, t, far=(.2, 1.25, 0), k=1.): E.far.location = k3(*far); bombilla(E.b1, k3(far[0], far[1], far[2] + .55), 80 * k * llama(t), VEL); foco(E.k1, k3(2.6, 1.5, 2.5), k3(-1.2, 0, 1.0), 190 * k, VEL, .9); foco(E.k2, k3(2.5, -1.5, 2.2), k3(-1.4, 0, 1.0), 110 * k, LUN, 1.2)
def p10(E): E.base('mina', MINA + ('tabique',), 's')
def m10(E, t, d):
    """Cavan solas, a puñados. Tu apartas la cara."""
    _mina(E, t); a = t * 21; w = math.sin(a); s = E.s; s.en(K.x - 1.18, K.y + .0, K.z, 180); s.pose(braI=(84 + 34 * w, -4), antI=20 - 16 * w, braD=(84 - 34 * w, -4), antD=20 + 16 * w, tor=(14, 9 * w), cab=(-6, me(58, 70, t / d), 8), musI=(20, 8), panI=-20, musD=(-16, 8)); s.cara(boca=.8, pena=.6, parp=.75, susto=.2); E.astilla(t, k3(-1.95, 0, 1.0), 1.); q = su(t / d); E.mira(Vector(k3(me(1.7, 1.2, q), me(1.25, .95, q), me(1.15, 1.25, q))) + temblor(t, .010), k3(-1.45, -.05, me(1.12, 1.16, q)), 23, me(-5, 3, q))
def p11(E): E.base('mina', MINA + ('tabique',), 's')
def m11(E, t, d):
    """De rodillas, de cara a camara, les suplicas a tus propias manos."""
    _mina(E, t, (-1.4, -1.3, 0)); w = math.sin(t * 22); s = E.s; s.en(K.x - .55, K.y + .05, K.z, 4); s.pose(alto=-5.6, musI=(16, 8), panI=-96, musD=(16, 8), panD=-96, tor=(8, 4 * w), cab=(16, 5 * math.sin(t * 4), 4), braI=(64 + 5 * w, -12), antI=74 + 8 * w, braD=(64 - 5 * w, -12), antD=74 - 8 * w); s.cara(pena=1, boca=.35 + .3 * math.sin(t * 13), susto=.25); foco(E.k3, k3(-1.8, 1.2, 2.5), k3(-.5, 0, 1.1), 60, VEL, .6); q = su(t / d); E.mira(k3(me(1.55, 1.2, q), me(.35, .1, q), me(1.15, 1.2, q)), k3(-.5, .03, me(1.10, 1.14, q)), 24, me(4, -2, q))
def p12(E): E.base('mina', MINA + ('tabique', 'aro0', 'aro1', 'aro2'), 's')
def m12(E, t, d):
    """Las manos se quedan quietas. Tres golpes, desde el otro lado de la pared."""
    G = d - .66; _mina(E, t); k = en(t, 0, .25); g = sum(golpe(t, G + .17 * i, .12) for i in range(3) if t >= G + .17 * i); u = en(t, G + .1, G + .4); s = E.s; s.en(K.x - .98 + .30 * u, K.y - .42, K.z, 166); s.pose(braI=(me(60, 78, k), 8), antI=me(70, 40, k), braD=(me(60, 78, k), 8), antD=me(70, 40, k), tor=(6 - 12 * u, 0), cab=(0, me(0, -14, u))); s.cara(); v = E.grupos['tabique']; v.location = K + Vector((.035 * g, 0, 0)); E.golpea(t - G, k3(-1.96, .22, 1.05), .85); E.polvillo(t, k3(-1.6, .1, 2.9), (1., 1.8, 2.8), en(t, G, G + .2)); q = su(t / d); E.mira(Vector(k3(me(1.5, .95, q), me(.85, .55, q), me(1.35, 1.3, q))) + temblor(t, .02 * g), k3(-1.9, me(.0, .12, q), me(1.15, 1.10, q)), 24, me(-3, 2, q))
def p13(E):
    E.base('mina', MINA + ('roto', 'negro'), 'sp')
    for n, o in E.p.j.items():
        if n not in ('braI', 'antI'): [setattr(q, 'hide_render', True) for q in [o] + [c for c in o.children if c not in (E.p.j['braI'],)]]
    [setattr(q, 'hide_render', True) for q in E.p.j['cab'].children_recursive]
def m13(E, t, d):
    """Del agujero sale una mano. Las tuyas la agarran y tiran."""
    _mina(E, t); k = en(t, .0, .35); u = en(t, .5, .75); v = en(t, .8, d); w = math.sin(t * 26) * v; p = E.p; p.en(K.x - 2.50 + .22 * v, K.y - .28, K.z - .80 + .12 * v, 0); p.pose(braI=(me(70, 152, k), 4 + 5 * math.sin(t * 17) * (1 - u)), antI=me(30, 8, k), braD=(20, 4), tor=(14, 0), cab=(10, 0), alto=-2); p.cara(susto=.8); foco(E.k4, k3(.5, -1.0, 2.0), k3(-2.2, -.1, 1.0), 190, VEL, .6); m = E.mano(p, 'I'); s = E.s; s.en(K.x - .72 + .12 * v, K.y + .46, K.z, 192); s.pose(braI=(me(40, 76, u), me(20, -8, u)), antI=me(60, 10, u), braD=(me(40, 76, u), me(20, -6, u)), antD=me(60, 10, u), tor=(me(0, -14, v), 2 * w), cab=(4, 0), musI=(24 * v, 6), musD=(-18 * v, 6)); o = s.raiz.location.copy(); E.toca(s, (m.x + .06, m.y + .05, 0), 'I'); s.raiz.location = o.lerp(s.raiz.location, u); s.cara(susto=1, boca=.5); E.astilla(t, k3(-2.0, 0, .9), .5 * (1 - en(t, .2, .6))); q = su(t / d); E.mira(Vector(k3(me(.9, .45, q), me(-1.15, -.95, q), me(1.35, 1.35, q))) + temblor(t, .008 * v), k3(-1.85, me(.0, -.02, q), me(1.08, 1.12, q)), 24, me(4, -3, q))
def p14(E): E.base('mina', MINA + ('roto', 'palotes'), 'sp')
def m14(E, t, d):
    """Es el panadero. Parpadea con la luz, lleno de polvo."""
    _mina(E, t, (-.6, 1.3, 0)); k = en(t, .0, .5); p = E.p; p.en(K.x - 2.2 + .55 * k, K.y - .02, K.z, 0); p.pose(tor=(me(30, 8, k), 0), cab=(me(20, -2, k), 0), braI=(me(84, 104, k), me(-10, -12, k)), antI=me(4, 66, k), braD=(30, 8), antD=30, musI=(24 * (1 - k), 4)); p.cara(pena=1, susto=.3, parp=me(.95, .45, k) if t < .9 else parpadeo(t, 1.05), boca=.3); manos.tinte(p, (150, 146, 140), .34); E.polvillo(t, k3(-1.6, 0, 2.2), (.7, .8, 2.1), .8); s = E.s; s.en(K.x - .55, K.y - 1.0, K.z, 140); s.pose(braI=(60, 10), antI=40, braD=(30, 10), antD=40, tor=(-6, 0), cab=(0, 12)); s.cara(susto=1, boca=.7); foco(E.k3, k3(.6, .2, 2.4), k3(-1.7, 0, 1.5), 60, VEL, .5); q = su(t / d); E.mira(k3(me(1.5, .95, q), me(.5, .25, q), me(1.35, 1.5, q)), k3(-1.7, -.04, me(1.45, 1.55, q)), 24, me(-4, 2, q))
def p15(E): E.base('mina', ('galeria', 'farol', 'palotes'), 'sp')
def m15(E, t, d):
    """Su agujero por dentro: toca con la mano los tres palotes que hizo en la pared."""
    k = en(t, .1, .45); w = math.sin(t * 4); p = E.p; p.en(K.x - 4.15, K.y - .52, K.z, 158); p.pose(braD=(me(40, 88, k), -14), antD=me(40, 6, k), braI=(20, 10), antI=30, tor=(8, 0), cab=(me(14, 2, k), -30, 4 * w)); p.cara(pena=1, parp=.3); manos.tinte(p, (150, 146, 140), .30); E.s.en(0, 0, -500, 0); E.far.location = k3(-3.3, .62, 0); bombilla(E.b1, k3(-3.25, .55, .75), 60 * llama(t), VEL); foco(E.k4, k3(-2.9, .7, 1.8), k3(-5, .45, 1.2), 46, VEL, .4); q = su(t / d); E.mira(k3(me(-.9, -1.6, q), me(.66, .60, q), me(1.45, 1.40, q)), k3(-5, me(-.30, -.16, q), me(1.18, 1.20, q)), 22, me(3, -2, q))


# ---------- solo el herrero ----------
def p16(E): E.base('mina', ('galeria', 'farol', 'tresde', 'faltaun'), 'hp')
def m16(E, t, d):
    """Hace tres noches: el herrero encaja la ultima piedra delante de la cara del panadero."""
    _mina(E, t, (-.5, -1.3, 0), .9); k = en(t, .42, .84); g = golpe(t, .84, .2) * (t > .84); h, p = E.h, E.p; p.en(K.x - 3.75, K.y - .12, K.z, 8); p.pose(braI=(me(70, 96, k), -4), antI=20, braD=(40, 6), antD=30, tor=(10, 0), cab=(-2, 0)); p.cara(susto=1, boca=.9)
    E.fal.location = k3(me(-1.55, -2.5, k), me(1.28, .5, en(t, .38, .68)), me(.86, 1.0, k)); E.fal.scale = (me(.92, 1, k),) * 3; h.en(K.x - 1.30, K.y + .46, K.z, 180); h.pose(braI=(84, -12 * k), antI=8, braD=(84, me(34, -6, k)), antD=8, tor=(me(4, 14, k), me(-16, 0, k)), cab=(4, me(10, 0, k))); h.cara(enfado=1, mira=(.2, 0))
    foco(E.k4, k3(-2.3, -.1, 2.0), k3(-1.5, .45, 1.6), 150, VEL, .5); foco(E.k3, k3(-4.9, -.3, 2.1), k3(-3.0, .3, 1.3), 34, LUN, .8); foco(E.k1, k3(.4, -.4, 2.5), k3(-1.3, .5, 1.5), 160, VEL, .8); q = su(t / d); E.mira(Vector(k3(me(-4.75, -4.45, q), me(.62, .56, q), me(1.62, 1.58, q))) + temblor(t, .03 * g), k3(-1.5, .42, me(1.52, 1.50, q)), 25, me(-3, 2, q))
def p17(E): E.base('mina', ('galeria', 'farol', 'tabique'), 'h')
def m17(E, t, d):
    """Se sacude las manos, coge el farol y te mira de reojo."""
    k = en(t, .06, .42); h = E.h; h.en(K.x - .9, K.y + .05, K.z, me(150, 24, k)); h.pose(tor=(6, 0), cab=(6, me(40, -8, k)), braI=(me(50, 84, k), me(8, -8, k)), antI=me(70, 34, k), braD=(me(50, 10, k), 4), antD=me(70, 16, k)); h.cara(enfado=.55, mira=(.5, 0), parp=parpadeo(t, .9)); m = E.mano(h, 'I'); _mina(E, t, (.2, 1.25, -30), .5); E.far.location = m + Vector((.02, 0, -.62)); bombilla(E.b1, m + Vector((.12, .02, -.10)), 62 * llama(t), VEL); q = su(t / d); E.mira(k3(me(1.5, 1.05, q), me(.25, .05, q), me(1.2, 1.35, q)), k3(-.8, .20, me(1.42, 1.50, q)), 22, me(3, -2, q))


# ---------- por la manana ----------
def p18(E): E.base('alba', CALLE, 'shpfb')
def m18(E, t, d):
    """De dia, delante de todos. Las manos tiemblan de ganas. Y tu las sueltas."""
    w = math.sin(t * 38); k = en(t, .5, .8); s = E.s; s.en(-.0, -.95, 0, 84); s.pose(braI=(30 + 2 * w, 20), antI=30, braD=(me(30, 52, k) + 3 * w, me(20, 46, k)), antD=me(30, 60, k) + 3 * w, tor=(0, -14 * k), cab=(0, me(-50, -6, k))); s.cara(enfado=.9, parp=0, mira=-.6 * (1 - k)); quieto(E.h, -.05, .78, -90, t, cab=(0, 26 + 14 * math.sin(t * 9))); E.h.cara(susto=.6, pena=.5); quieto(E.p, -1.9, -.55, 10, t, 1, tor=(4, 0), braI=(112, -20), antI=64, braD=(112, -20), antD=64, cab=(0, 14)); E.p.cara(enfado=.8); manos.tinte(E.p, (150, 146, 140), .25); quieto(E.f, -2.3, .55, -6, t, 2, cab=(4, -14)); E.f.cara(enfado=.8); quieto(E.b, -2.6, 1.5, -20, t, 3, cab=(4, -10)); E.b.cara(enfado=.8); luz3(E, (-.1, 0), 1.2, 1.1, ALB, FRI, h=1.4); q = su(t / d); E.mira((me(4.3, 3.7, q), me(-.7, -.2, q), me(1.45, 1.5, q)), (-.2, -.02, me(1.42, 1.46, q)), 24, me(3, -1, q))
def p19(E): E.base('alba', CALLE, 'shpf')
def m19(E, t, d):
    """Carga la mano hasta atras del todo. Se corta justo cuando llega a la mejilla."""
    _golpe(E, t, d + .03); k = en(t, 0, d * .55); u = en(t, d - .13, d + .03); s, h = E.s, E.h; s.pose(braD=(me(me(40, 70, k), 116, u), me(me(40, 82, k), -6, u)), antD=me(me(30, 74, k), 4, u), braI=(30, 20), antI=50, tor=(4, me(me(0, -40, k), 22, u)), cab=(0, me(me(0, 34, k), -14, u))); s.cara(enfado=1, boca=.5 * k); h.cara(susto=k, boca=.5 * k, pena=.5); h.pose(tor=(-8 * k, 0), cab=(-4 * k, 34), braI=(20, 20), braD=(20, 20), antI=40 * k, antD=40 * k); quieto(E.p, -2.0, -1.1, 14, t, 1, braI=(150, 20), braD=(150, 20), antI=20, antD=20); E.p.cara(boca=.8); manos.tinte(E.p, (150, 146, 140), .25); quieto(E.f, -2.6, 1.2, -14, t, 2); E.f.cara(boca=.6, enfado=.5); luz3(E, (0, 0), 1.25, 1., ALB, FRI, h=1.5); foco(E.k4, (1.6, .3, 2.2), (0, .3, 1.6), 50, CAL, .5); q = su(t / d); a = 1 - en(t, d * .62, d); E.mira((me(3.6, 3.0, q), me(.3, -.3, q), me(1.5, 1.55, q)), (0, -.42 * a, me(1.48, 1.50, q)), 25 - 6.5 * a, me(3, -5, q))


def _dos(m):
    """Dos pasadas: lo que mira a la camara usa la del fotograma y no la del plano anterior."""
    def f(E, t, d): m(E, t, d); m(E, t, d)
    return f
PLANOS = {'p%02d' % k: (globals()['p%02d' % k], _dos(globals()['m%02d' % k])) for k in range(1, 20)}
