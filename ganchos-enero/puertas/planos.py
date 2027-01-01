# En esta aldea una puerta nunca da dos veces al mismo sitio. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import puertas
from comun import *
import comun
from puertas import Q, rad, V

FRASES = ["In this village, a door never opens to the same place twice.", "And you just wanted to pee.", "Ocean. Desert. The baker's bath.", "So nobody here ever closes a door.", "Until the wind closes yours. With your brother on the other side.", "So you open it. Not him. Again. Not him.", "Four thousand times.",
          "And then, one night, it opens by itself.", "And it's him. With a beard.", "He's been opening doors, too.", "So you hug him. And behind you, the door goes click."]
PAUSA = [.2, .3, .3, .4, .5, .35, .5, .35, .4, .35, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 10)]
ENTRA = [0, (0, 1.42, 0), 1, (2, -.25, 0), (2, .46, 0), (2, 1.06, 0), 3, (3, .95, 0), 4, (4, 1.12, 0), 5, (5, 1.60, 0), 6, (6, .85, 0), (7, .22, 0), (7, 1.20, 0), (8, -.25, 0), (8, .42, 0), 9, 10, (10, .85, 0), (10, 2.62, 0)]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .9)
construir = puertas.Puertas
CAL, FRI, LUN, VEL = (255, 226, 190), (190, 214, 255), (186, 208, 255), (255, 186, 110); MOR, AZU, ORO = (190, 110, 255), (90, 180, 255), (255, 226, 170)
CALLE = ('mundo', 'casas', 'puertas', 'hoja', 'nubes'); NOCHE = ('mundo', 'casas', 'puertas', 'hoja', 'ventanas', 'estrellas')
RAY = ('ray0', 'ray1', 'ray2', 'ray3')


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def quieto(s, x, y, g, t, f=0., z=0, **p): r_ = math.sin(t * 2.2 + f); s.en(x, y, z, g); d = dict(braI=(8 + 3 * r_, 7), braD=(8 - 3 * r_, 7), antI=16, antD=16, tor=(2 + 1.5 * r_, 0), cab=(3 * r_, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def corre(s, f, k=1., **p): s_ = math.sin(f) * k; d = dict(musI=50 * s_, musD=-50 * s_, panI=-30 - 24 * s_, panD=-30 + 24 * s_, braI=(-54 * s_ + 14, 8), braD=(54 * s_ + 14, 8), antI=50, antD=50, tor=(14, 6 * s_), cab=(-6, -6 * s_)); d.update(p); s.pose(**d)
def v(*p): return (V.x + p[0], V.y + p[1], V.z + p[2])
def peces(E, t, x=-7.35, mira=0.):
    """Cuatro peces en el hueco, que se paran a mirarte."""
    for k, o in enumerate(E.pez): o.location = (x + .10 * (k % 2), .5 + (.24, -.22, .20, -.24)[k] + .04 * math.sin(t * 3 + k), .35 + .44 * k + .05 * math.sin(t * 2.3 + 2 * k)); o.rotation_euler = (rad(8 * math.sin(t * 5 + k)), 0, rad(90 + 18 * math.sin(t * 6 + k)))


# ---------- detras de tu puerta ----------
def _arranque(E, t, d):
    """La cabeza del dragon ha salido por tu puerta. Empujas la hoja contra su morro hasta que se mete, das el portazo y te quedas de espaldas a la puerta."""
    s = E.s; G = .84; k = .50 * en(t, .02, .22) - .46 * en(t, .24, .46) + .96 * en(t, .50, G); z_ = math.sin(t * 26) * (1 - k); E.abre(.62 * (1 - k ** 2) if t < G else 0); E.dragon(me(-5.55, -7.9, k ** 1.5), t, 34 + 8 * math.sin(t * 14) * (1 - k), cab=3 * z_, z=-1.12); v_ = en(t, G - .04, G + .40)
    s.en(me(me(-5.95, -6.2, k), -6.25, v_), me(me(-1.0, -.35, k), .5, v_), 0, me(me(118, 150, k), 0, v_)); s.pose(braI=(me(80, 20, v_), me(-4, 34, v_)), antI=me(16, 6, v_), braD=(me(80, 20, v_), me(-4, 34, v_)), antD=me(16, 6, v_), tor=(me(26, -4, v_), 0), cab=(me(-10, -4, v_), me(-58, 0, v_)), musI=me(36, 4, v_), panI=me(-10, -6, v_), musD=me(-32, 4, v_), panD=me(-18, -6, v_)); s.cara(susto=1, pena=.7, boca=me(.9, .5, v_), mira=-.5 * (1 - v_))
    foco(E.k1, (-2.6, 2.6, 4.2), (-6.4, .2, 1.1), 260, CAL, 1.6); foco(E.k2, (-2.8, -2.6, 2.4), (-6.2, -.2, 1.1), 130, FRI, 2.); bombilla(E.b1, (-7.6, .5, 1.9), 60 * (1 - .9 * k), MOR); q = su(t / d)
    E.mira(Vector((me(-1.3, -1.9, q), me(.0, .35, q), me(1.45, 1.5, q))) + temblor(t, .016 * (1 - k) + .05 * golpe(t, G, .2) * (t > G)), (-6.2, me(-.12, .30, q), me(1.10, 1.15, q)), 24, me(-5, 1, q))
def p01(E): E.base('dia', CALLE + ('morado',), 'sd')
def m01(E, t, d): _arranque(E, t, d)


def p02(E): E.base('dia', CALLE + ('mar', 'pez0', 'pez1', 'pez2', 'pez3'), 's')
def m02(E, t, d):
    """Vuelves a abrir, un dedo nada mas: el fondo del mar. Cuatro peces te miran."""
    s = E.s; k = en(t, .10, .55); E.abre(k); peces(E, t); s.en(me(-6.05, -5.75, k), me(.15, -.72, k), 0, me(160, 128, k)); s.pose(braI=(me(70, 64, k), 14), antI=20, braD=(20, 10), antD=20, tor=(me(4, 12, k), 0), cab=(0, me(-30, -64, k))); s.cara(susto=1, pena=.5, boca=.6 * k, mira=-.3); foco(E.k1, (-2.6, 2.6, 4.2), (-6.4, .2, 1.1), 230, CAL, 1.6); foco(E.k2, (-2.8, -2.6, 2.4), (-6.2, -.2, 1.1), 130, FRI, 2.); bombilla(E.b1, (-6.7, .5, 1.3), 46 * k, AZU); q = su(t / d); E.mira((me(-2.2, -2.8, q), me(.9, .5, q), me(1.4, 1.35, q)), (-6.5, me(-.22, -.12, q), 1.12), 24, me(3, -2, q))


def p03(E): E.base('dia', CALLE, 's')
def m03(E, t, d):
    """Solo querias ir al bano: rodillas juntas, saltitos."""
    s = E.s; a = abs(math.sin(t * 9)); w = math.sin(t * 9); s.en(-5.2, .5, .07 * a, 0); s.pose(musI=(20 - 8 * w, -7), panI=-34, musD=(20 + 8 * w, -7), panD=-34, braI=(44, -24), antI=34, braD=(44, -24), antD=34, tor=(16, 5 * w), cab=(-16, 6 * w, 7 * w), alto=-.9); s.cara(pena=1, susto=.25, parp=.45 * (math.sin(t * 4) > .2), boca=.35, mira=.6 * math.sin(t * 5)); foco(E.k1, (-2.2, 2.6, 3.8), (-5.2, .4, 1.2), 200, CAL, 1.6); foco(E.k2, (-2.2, -2.4, 2.2), (-5.2, .4, 1.2), 90, FRI, 2.); foco(E.k3, (-6.4, 1.6, 4.4), (-5.2, .5, 1.6), 90, FRI, 1.2); q = su(t / d); E.mira((me(-1.5, -2.1, q), me(.9, .6, q), me(1.2, 1.3, q)), (-5.2, .5, me(1.12, 1.26, q)), 25, me(-3, 3, q))


def p04(E): E.base('mar', ('marco', 'arena', 'algas', 'pez0', 'pez1', 'pez2', 'pez3'), 's')
def m04(E, t, d):
    """Mar: abres al fondo del oceano y se te pone el pelo... los carrillos llenos de aire."""
    s = E.s; k = en(t, 0, .22); w = math.sin(t * 8); E.abre2(k); s.en(V.x - .1, V.y, V.z, 0); s.pose(braI=(me(40, 20, k) + 10 * w, 50), antI=20, braD=(me(40, 20, k) - 10 * w, 50), antD=20, cab=(4 * w, 10 * w), tor=(8, 4 * w)); s.cara(susto=1, pena=.4, boca=.15, mira=.8 * math.sin(t * 7))
    for i, o in enumerate(E.pez): o.location = v(.9 + .3 * i, -1.5 + 2.3 * t * (1 if i % 2 else .7) + .55 * i - .6, (.42, .88, 2.28, 2.52)[i]); o.rotation_euler = (0, 0, rad(90 + 20 * math.sin(t * 12 + i)))
    E.burbujea(t, v(.5, 0, .9)); luz3(E, V, 1.5, 1.1, (190, 240, 255), (80, 170, 240)); q = su(t / d); E.mira(v(me(4.6, 3.9, q), me(-.5, .1, q), me(1.1, 1.4, q)), v(0, .02, 1.45), 24, me(-6, 4, q))
def p05(E): E.base('desierto', ('marco', 'arena', 'cactus', 'nubes'), 's')
def m05(E, t, d):
    """Desierto: el sol te da en la cara."""
    s = E.s; k = en(t, 0, .22); E.abre2(k); s.en(V.x - .1, V.y, V.z, 0); s.pose(braI=(me(20, 128, en(t, .1, .35)), -8), antI=me(20, 62, en(t, .1, .35)), braD=(20, 20), antD=30, cab=(-6, 8 * math.sin(t * 4)), tor=(4, 0)); s.cara(pena=.9, parp=.5, boca=.45); foco(E.k1, v(4, 2.5, 5), v(0, 0, 1.2), 420, ORO, 1.); q = su(t / d); E.mira(v(me(5.0, 4.3, q), me(.9, .2, q), me(1.5, 1.35, q)), v(0, .02, 1.50), 24, me(5, -2, q))
def p06(E): E.base('cuartodia', ('marco', 'bano', 'tina'), 'sp')
def m06(E, t, d):
    """La banera del panadero. Grita, se tapa. Tu te tapas los ojos."""
    s, p = E.s, E.p; k = en(t, 0, .2); b = en(t, .15, .36); w = math.sin(t * 24) * b; E.abre2(k); E.tina.location = v(1.55, .78, 0); s.en(V.x - .1, V.y, V.z, 0); s.pose(braI=(me(30, 118, b), me(20, -26, b)), antI=me(20, 50, b), braD=(me(30, 118, b), me(20, -26, b)), antD=me(20, 50, b), cab=(me(0, 8, b), 0), tor=(me(4, -10, b), 0)); s.cara(susto=1, parp=b, pena=.8, boca=.8 * b); p.en(V.x + 1.55, V.y + .98, V.z - .62, me(40, -6, b)); p.pose(braI=(me(30, 64, b), me(30, -24, b)), antI=me(60, 74, b), braD=(me(30, 64, b), me(30, -24, b)), antD=me(60, 74, b), cab=(-4, 5 * w), tor=(0, 3 * w)); p.cara(susto=1, boca=b, enfado=.7)
    foco(E.k1, v(4, 2.4, 3.4), v(1, 0, 1.2), 260, CAL, 1.4); foco(E.k2, v(3.4, -2.6, 2.4), v(1, 0, 1.2), 120, FRI, 1.8); q = su(t / d); E.mira(Vector(v(me(6.4, 5.8, q), me(-.5, .1, q), me(1.7, 1.75, q))) + temblor(t, .02 * b), v(.8, .42, 1.22), 24, me(-3, 2, q))


# ---------- nadie cierra ----------
def p07(E): E.base('dia', CALLE + ('claro',), 'bg')
def m07(E, t, d):
    """El carnicero, sentado contra su puerta abierta para que no se cierre. Con una gallina encima."""
    E.abre(1); q_ = E.b; z = math.sin(t * 2.4); q_.en(-6.45, -.34, -.12, -72); q_.raiz.location.z = -.62; q_.pose(braI=(30 + 2 * z, -24), antI=84, braD=(30 - 2 * z, -24), antD=84, cab=(-12 + 2 * z, 14), tor=(-4, 0), musI=88, musD=88); q_.cara(parp=.45 + .5 * parpadeo(t, .6), enfado=.3); E.g.en(-6.45, -.34, 1.32, -40); E.g.pose(cab=12 * math.sin(t * 5)); foco(E.k1, (-3.6, -3.4, 3.6), (-6.4, -.4, .9), 210, CAL, 1.6); foco(E.k2, (-3.0, .8, 2.2), (-6.4, -.4, .9), 90, FRI, 2.); q = su(t / d); E.mira((me(-4.0, -4.5, q), me(-3.9, -3.5, q), me(.62, .66, q)), (-6.55, -.15, me(.92, 1.0, q)), 24, me(3, -2, q))
def p08(E): E.base('dia', CALLE + ('claro',), 'wp')
def m08(E, t, d):
    """El panadero usa de tope una vaca. La palmea, satisfecho."""
    E.abre(1); w = E.w; w.en(-7.25, .52, 0, 0); w.pose(cab=(4 * math.sin(t * 3), 8 * math.sin(t * 2), 0)); w.mastica(t); p = E.p; b = abs(math.sin(t * 9)); p.en(-6.45, 1.50, 0, -30); p.pose(braD=(62 + 14 * b, -6), antD=10, braI=(16, 30), antI=70, cab=(0, 30), tor=(6, 0)); p.cara(boca=.5, susto=.2); foco(E.k1, (-2.6, 2.8, 4.), (-6.3, .8, 1.1), 230, CAL, 1.6); foco(E.k2, (-2.8, -2.2, 2.4), (-6.3, .6, 1.1), 110, FRI, 2.); q = su(t / d); E.mira((me(-1.9, -2.4, q), me(-.1, .4, q), me(1.3, 1.4, q)), (-6.4, me(.84, .90, q), 1.12), 24, me(-4, 2, q))


# ---------- tu hermano ----------
def p09(E): E.base('dia', CALLE + ('claro',), 'sh')
def m09(E, t, d):
    """Sales a por algo; tu hermano te dice adios desde dentro. Se levanta viento, y la puerta se mueve."""
    s, h = E.s, E.h; w = math.sin(t * 11); k = en(t, d * .45, d); E.abre(1 - .45 * k ** 2); E.viento(t, me(.5, 2.4, en(t, .2, d))); h.en(-7.3, .5, 0, 0); h.pose(braD=(158, 16 + 16 * w), antD=8, braI=(8, 8), cab=(0, 0, 5 * w)); h.cara(susto=.2, boca=.7); x = -5.5 + .8 * t; s.en(x, 1.36, 0, 8); anda(s, t * 7.5, .8, cab=(0, me(6, -14, k), 0)); s.cara(susto=me(.1, .9, k), pena=.5 * k, mira=me(0, -.6, k)); foco(E.k1, (-2.2, 2.8, 4.), (-6.2, .6, 1.2), 250, CAL, 1.6); foco(E.k2, (-2.6, -2.4, 2.4), (-6.2, .5, 1.2), 130, FRI, 2.); q = su(t / d); E.mira(Vector((me(-.9, -1.3, q), me(-.3, .2, q), me(1.3, 1.45, q))) + temblor(t, .012 * k), (-6.0, me(.86, 1.10, q), 1.22), 24, me(3, -3, q))
def p10(E): E.base('dia', CALLE + ('claro',), 'sh')
def m10(E, t, d):
    """La cara de tu hermano por la rendija, cada vez mas estrecha. Te lanzas. Portazo."""
    s, h = E.s, E.h; G = d * .80; k = min(1, max(0, t / G)); E.abre(.58 * (1 - k ** 2.2)); E.viento(t + 2, 2.6); h.en(-7.55, .62, 0, 0); h.pose(braD=(me(40, 86, k), me(20, -4, k)), antD=me(40, 6, k), braI=(30, 20), antI=40, tor=(10 * k, 0), cab=(0, 6)); h.cara(susto=1, pena=1, boca=.8 * k); u = en(t, G - .30, G + .04); s.en(me(-4.3, -6.15, u), me(-.55, .46, u), 0, me(150, 180, u)); corre(s, t * 18, 1 - u, braI=(me(40, 96, u), me(20, 16, u)), antI=me(40, 4, u), braD=(me(40, 96, u), me(20, 16, u)), antD=me(40, 4, u)); s.cara(susto=1); b = golpe(t, G, .25) * (t > G)
    foco(E.k1, (-2.6, 2.6, 4.), (-6.6, .5, 1.3), 230, CAL, 1.6); foco(E.k2, (-3., -2.2, 2.4), (-6.6, .5, 1.3), 120, FRI, 2.); q = su(t / d); E.mira(Vector((me(-4.1, -3.3, q), me(2.1, 1.9, q), me(1.55, 1.6, q))) + temblor(t, .006 + .06 * b), (-7.0, me(.72, .62, q), me(1.38, 1.22, q)), 25, me(-4, 2, q))


def _busca(E, t, d, G1):
    """Abres de golpe; lo que hay no es el; cierras y te quedas mirando."""
    s = E.s; k = en(t, .02, .30) * (1 - en(t, G1, G1 + .22)); E.abre(k); a = en(t, .22, .4) * (1 - en(t, G1 + .1, G1 + .3)); s.en(-5.72, -.78, 0, me(128, 118, a)); s.pose(braI=(68, 12), antI=14, braD=(me(20, 34, a), 14), antD=me(20, 40, a), tor=(me(4, 14, a), 0), cab=(me(0, -4, a), me(-62, -42, a))); s.cara(susto=me(.5, 1, a), pena=me(.9, .4, a), boca=.6 * a, mira=me(0, .6, a)); foco(E.k1, (-2.6, 2.6, 4.2), (-6.4, .2, 1.1), 230, CAL, 1.6); foco(E.k2, (-2.8, -2.6, 2.4), (-6.2, -.2, 1.1), 130, FRI, 2.); return k
def p11(E): E.base('dia', CALLE + ('claro', 'tina'), 'sp')
def m11(E, t, d):
    """Abres: otra vez el panadero en su banera. No es el."""
    k = _busca(E, t, d, d * .74); E.tina.location = (-8.5, .5, 0); E.tina.scale = (1, .5, 1); p = E.p; w = math.sin(t * 24); p.en(-8.45, .5, -.62, 0); p.pose(braI=(64, -24), antI=74, braD=(64, -24), antD=74, cab=(-4, 5 * w)); p.cara(susto=1, boca=.9, enfado=.9); bombilla(E.b1, (-7.2, .5, 1.8), 30 * k, CAL); q = su(t / d); E.mira((me(-2.3, -2.9, q), me(.75, .5, q), 1.45), (-6.5, me(-.02, .04, q), 1.18), 24, me(-3, 1, q))
def p12(E): E.base('desierto', CALLE + ('morado',), 'sd')
def m12(E, t, d):
    """Otra vez: el dragon. Tampoco."""
    k = _busca(E, t, d, d * .70); E.dragon(-6.9 + .25 * en(t, .2, .5) * k, t, 8 + 22 * en(t, .3, .5), cab=-4, z=-1.12); bombilla(E.b1, (-7.3, .5, 1.9), 50 * k, MOR); q = su(t / d); E.mira((me(-2.3, -2.9, q), me(-.1, .2, q), 1.35), (-6.5, me(-.06, .0, q), 1.18), 24, me(3, -2, q))


# ---------- cuatro mil veces ----------
def p13(E): E.base('dia', CALLE + RAY, 's')
def m13(E, t, d):
    """La fachada se llena de palotes. El sol da vueltas, y te crece la barba."""
    s = E.s; k = t / d; [E.ens(E.grupos[n], k > .04 + .20 * i) for i, n in enumerate(RAY)]; E.barba('s', me(.12, .55, k)); w = math.sin(t * 20); s.en(-6.25, .55, 0, 96); s.pose(braI=(110 + 8 * w, 30 + 8 * w), antI=14, braD=(10, 10), antD=14, tor=(6, 0), cab=(-4, -62)); s.cara(pena=.7, parp=.3, enfado=.1); g = k * 2 * math.pi; foco(E.k1, (-3.2, .6 + 4.2 * math.cos(g), 2.2 + 2.8 * math.sin(g * .5 + .6)), (-6.8, .6, 1.2), 330, CAL, .8); foco(E.k2, (-2.6, -1.4, 2.2), (-6.6, .6, 1.2), 110, FRI, 2.); q = su(k); E.mira((me(-3.0, -1.8, q), me(.9, .7, q), me(1.5, 1.45, q)), (-6.8, me(1.0, .75, q), me(1.46, 1.28, q)), 24, me(3, -2, q))
def p14(E): E.base('ocaso', CALLE + RAY, 's')
def m14(E, t, d):
    """Otra puerta mas. Nada. La cierras despacio. La barba te llega al pecho."""
    s = E.s; k = en(t, .05, d * .8); E.barba('s', me(.85, 1, k)); E.ojeras(1., 's'); E.abre(.34 * (1 - k)); s.en(-5.95, .16, 0, 24); s.pose(braD=(me(60, 20, k), 50), antD=20, braI=(10, 8), antI=14, tor=(me(6, 14, k), 0), cab=(me(2, 16, k), -18)); s.cara(pena=1, parp=me(.25, .6, k)); foco(E.k1, (-3.2, 2.4, 3.4), (-5.9, .2, 1.5), 180, VEL, 1.4); foco(E.k2, (-3., -2.2, 2.2), (-5.9, .2, 1.5), 90, LUN, 2.); foco(E.k3, (-6.6, 2.0, 3.6), (-5.9, .2, 1.6), 90, VEL, 1.); q = su(t / d); E.mira((me(-3.0, -3.5, q), me(.9, .6, q), 1.5), (-6.0, .2, me(1.46, 1.40, q)), 25, me(-2, 2, q))


# ---------- se abre sola ----------
def p15(E): E.base('luna', NOCHE + RAY + ('claro',), 's')
def m15(E, t, d):
    """De noche, dormido delante de la puerta. Detras de ti se abre sola, y sale luz."""
    s = E.s; k = en(t, d * .30, d * .95); E.barba('s', 1); z = math.sin(t * 2); E.abre(.95 * k); s.en(-4.5, -.35, 0, 0); s.pose(musI=(84, 12), panI=-66, musD=(84, 12), panD=-66, alto=-7.6, braI=(44, -10), antI=30, braD=(44, -10), antD=30, tor=(14 + z, 0), cab=(26 + 2 * z, 10, 8)); s.cara(parp=1, pena=.5); foco(E.k1, (-7.3, .5, 1.5), (-3, .2, .4), 420 * k, ORO, .8); foco(E.k2, (-1.6, -2.0, 2.0), (-4.4, -.3, .9), 130, LUN, 1.6); foco(E.k3, (-2.6, 2.8, 4.4), (-6.8, .4, 1.2), 90, LUN, 1.6); q = su(t / d); E.mira((me(-1.1, -1.5, q), me(-.9, -.3, q), me(1.15, 1.3, q)), (-5.6, me(.02, .15, q), me(1.0, 1.1, q)), 24, me(-3, 1, q))
def p16(E): E.base('luna', NOCHE, 's')
def m16(E, t, d):
    """La luz te da en la cara. Abres un ojo; luego los dos."""
    s = E.s; k = en(t, -.22, .30); u = en(t, .30, .72); E.barba('s', 1); s.en(-4.5, -.35, 0, 0); s.pose(musI=(84, 12), panI=-66, musD=(84, 12), panD=-66, alto=-7.6, braI=(44, -10), antI=30, braD=(44, -10), antD=30, tor=(me(14, 2, u), 0), cab=(me(26, -4, u), me(10, 42, u), me(8, 0, u))); s.cara(parp=1 - u, susto=u, pena=.6, boca=.5 * u, mira=.8 * u); foco(E.k1, (-5.4, 2.3, 1.7), (-4.4, -.3, 1.1), 130 * k, ORO, .5); foco(E.k2, (-2.0, -2.0, 2.4), (-4.4, -.3, 1.), 90, LUN, 1.4); foco(E.k4, (-2.7, 1.2, 1.5), (-4.4, -.3, 1.2), 30 * k, ORO, .8); q = su(t / d); E.mira((me(-2.4, -2.7, q), me(-.1, -.2, q), me(1.05, 1.15, q)), (-4.5, -.33, me(1.04, 1.14, q)), 26, me(3, -1, q))


def p17(E): E.base('luna', NOCHE + RAY + ('claro',), 'h')
def m17(E, t, d):
    """Una figura a contraluz en tu puerta."""
    h = E.h; k = en(t, .05, d); E.abre(1); E.barba('h', 1); x = me(-8.1, -7.5, k); h.en(x, .5, 0, 0); anda(h, t * 6, .5, cab=(0, 0)); h.cara(susto=.4, pena=.6); foco(E.k1, (-8.4, .5, 1.9), (-4, .4, .6), 520, ORO, .8); foco(E.k3, (-2.6, 2.8, 4.4), (-6.8, .4, 1.2), 70, LUN, 1.6); q = su(t / d); E.mira((me(-2.2, -3.2, q), me(-.2, .2, q), me(.9, 1.2, q)), (-7.2, .5, me(1.12, 1.25, q)), 24, me(4, 0, q))
def p18(E): E.base('luna', NOCHE + RAY + ('claro',), 'h')
def m18(E, t, d):
    """Es el. Con barba hasta la tripa."""
    h = E.h; k = en(t, .1, .5); E.abre(1); E.barba('h', 1); h.en(-6.7, .5, 0, 0); h.pose(braI=(me(8, 30, k), 20), antI=me(16, 50, k), braD=(me(8, 30, k), 20), antD=me(16, 50, k), cab=(me(8, -4, k), 0, 7 * k), tor=(2, 0)); h.cara(susto=.3, pena=.95, boca=.6 * k, parp=parpadeo(t, .12)); foco(E.k1, (-4.0, 2.4, 3.2), (-6.7, .5, 1.5), 130, ORO, 1.2); foco(E.k2, (-3.8, -1.8, 2.2), (-6.7, .5, 1.5), 60, LUN, 1.6); foco(E.k3, (-7.6, .5, 2.0), (-6.5, .5, 1.9), 60, ORO, .5); q = su(t / d); E.mira((me(-4.4, -4.9, q), me(.9, .6, q), me(1.45, 1.35, q)), (-6.7, .5, me(1.52, 1.36, q)), 25, me(-3, 2, q))


# ---------- al otro lado ----------
def p19(E): E.base('cuarto', ('sala', 'marco'), 'sh')
def m19(E, t, d):
    """Su lado: la pared entera llena de palotes. Te la ensena. Tu, en el hueco, con la boca abierta."""
    s, h = E.s, E.h; k = en(t, .12, .5); u = en(t, .3, .8); E.abre2(1); E.barba('s', 1); E.barba('h', 1); s.en(V.x + me(-.35, .05, u), V.y, V.z, 0); s.pose(braI=(10, 12), antI=20, braD=(10, 12), antD=20, cab=(me(0, -12, u), me(0, 46, u)), tor=(2, 0)); s.cara(susto=1, pena=.5, boca=.8 * u, mira=.8 * u); h.en(V.x + .60, V.y + 1.15, V.z, -14); h.pose(braI=(me(10, 140, k), me(8, 52, k)), antI=8, braD=(10, 10), antD=16, cab=(0, me(-30, -20, k), 5), tor=(0, 8 * k)); h.cara(susto=.2, pena=.7, boca=.5)
    foco(E.k1, v(5.5, 3.6, 4.4), v(0, .6, 1.7), 620, ORO, 2.); foco(E.k2, v(5.0, -3.6, 3.), v(0, 0, 1.7), 330, LUN, 2.); foco(E.k3, v(2.2, .2, 4.8), v(-.2, .4, 2.), 130, ORO, 1.2); q = su(t / d); E.mira(v(me(4.6, 7.4, q), me(.4, .3, q), me(1.5, 1.9, q)), v(0, me(.60, .55, q), me(1.50, 1.95, q)), 24, me(-3, 1, q))


def _abrazo(E, t, k, susto=0., w=0.):
    """Os abrazais delante de la puerta: a ti se te ve la cara por encima de su hombro."""
    s, h = E.s, E.h; E.barba('s', 1); E.barba('h', 1); s.en(V.x + me(.1, .95, k), V.y - .12, V.z, 0); s.pose(braI=(me(50, 84, k), me(40, -14, k)), antI=me(10, 40, k), braD=(me(50, 84, k), me(40, -14, k)), antD=me(10, 40, k), tor=(me(4, 10, k), w), cab=(me(-4, -14, k), 0, 10 * k)); h.en(V.x + me(2.0, 1.50, k), V.y + .22, V.z, 180); h.pose(braI=(me(50, 84, k), me(40, -14, k)), antI=me(10, 40, k), braD=(me(50, 84, k), me(40, -14, k)), antD=me(10, 40, k), tor=(me(4, 10, k), -w), cab=(6 * k, 0, 10 * k)); s.cara(parp=1 - susto if k > .6 else .1, pena=.95, susto=susto, boca=.35 * susto)
    foco(E.k1, v(3.6, -2.8, 3.8), v(.9, 0, 1.5), 260, ORO, 1.6); foco(E.k2, v(4.0, 2.8, 2.8), v(.9, 0, 1.5), 130, LUN, 2.); foco(E.k3, v(.4, .9, 3.9), v(1., 0, 1.8), 80, ORO, 1.)
def p20(E): E.base('cuarto', ('sala', 'marco'), 'sh')
def m20(E, t, d): E.abre2(1); _abrazo(E, t, en(t, .05, .42), 0, 2 * math.sin(t * 7)); q = su(t / d); E.mira(v(me(4.9, 4.3, q), me(-1.1, -.9, q), me(1.55, 1.75, q)), v(me(.9, .9, q), .0, me(1.35, 1.5, q)), 24, me(3, -1, q))
def p21(E): E.base('cuarto', ('sala', 'marco'), 'sh')
def m21(E, t, d):
    """Detras de ti la puerta se cierra sola. Clic. Abres los ojos."""
    G = d * .62; k = en(t, .1, G); E.abre2(1 - k); _abrazo(E, t, 1, en(t, G + .02, G + .16), 1.5 * math.sin(t * 5)); q = su(t / d); E.mira(v(me(4.1, 3.3, q), me(-1.0, -.85, q), me(1.8, 1.85, q)), v(.6, me(-.05, -.12, q), me(1.56, 1.66, q)), 24, me(-2, 1, q))
def p22(E): E.base('cuarto', ('sala', 'marco'), 'sh')
def m22(E, t, d):
    """Os volveis los dos hacia la camara, con la puerta cerrada en medio, tragando saliva."""
    s, h = E.s, E.h; k = en(t, .05, .4); E.abre2(0); E.barba('s', 1); E.barba('h', 1); a = en(t, .12, .5); s.en(V.x + .95, V.y - .66, V.z, me(60, 24, a)); s.pose(braI=(me(40, 96, k), me(0, 40, k)), antI=me(20, 6, k), braD=(10, 8), cab=(0, me(40, 0, a)), tor=(0, 6)); s.cara(susto=.9, pena=.8, mira=me(.6, 0, a), boca=.3); h.en(V.x + .95, V.y + .70, V.z, me(-60, -24, a)); h.pose(cab=(0, me(-40, 0, a)), braI=(8, 8), braD=(8, 8)); h.cara(susto=.9, pena=.8, mira=me(-.6, 0, a), boca=.3); foco(E.k1, v(3.6, 2.8, 3.8), v(.6, 0, 1.3), 280, ORO, 1.6); foco(E.k2, v(4.0, -2.8, 2.8), v(.6, 0, 1.3), 150, LUN, 2.); q = su(t / d); E.mira(v(me(4.9, 4.3, q), 0, me(1.6, 1.5, q)), v(.3, 0, me(1.25, 1.2, q)), 24, me(0, -5, q))


def _dos(m):
    """Dos pasadas: lo que mira a la camara usa la del fotograma y no la del plano anterior."""
    def f(E, t, d): m(E, t, d); m(E, t, d)
    return f
PLANOS = {'p%02d' % k: (globals()['p%02d' % k], _dos(globals()['m%02d' % k])) for k in range(1, 23)}
