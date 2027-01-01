# En esta aldea nadie pisa el suelo. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import suelo
from comun import *
import comun
from suelo import Q, rad, H, Z

FRASES = ["In this village, nobody touches the floor.", "And you just fell out of bed.", "Everybody stops breathing.", "One second. Two. Nothing.", "So you stand up. You laugh. You jump.", "And the floor breathes in.", "Up go the cows. The well. The houses.",
          "It was never a floor. It's somebody's back.", "And you just woke her up.", "So the whole village sings to her. Very, very softly.", "And she closes her eyes.", "So you tiptoe back to bed. And you roll over."]
PAUSA = [.2, .35, .35, .45, .3, .3, .35, 1.0, .6, .45, .55, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11)]
ENTRA = [0, (0, 1.05, 0), 1, 2, 3, (3, 1.25, 0), (3, 2.0, 0), 4, (4, .64, 0), (4, 1.22, 0), 5, 6, (6, .86, 0), (6, 1.42, 0), 7, (7, 1.05, 0), 8, 9, (9, .98, 0), (9, 1.62, 0), 10, 11, (11, 1.28, 0)]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .35)
construir = suelo.Suelo
CAL, FRI = (255, 226, 190), (190, 214, 255)
CALLE = ('mundo', 'casas', 'puertas', 'hoja', 'nubes'); CAMA = ('postes', 'lecho'); ZAN = ('zancos',)


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2, sx=1):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra. sx = -1: la camara esta en -x."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + sx * dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def zanco(s, x, y, g, t, f=0., v=0., z=0, **p):
    """De pie en zancos: se balancea y busca el equilibrio. v: cuanto anda."""
    w = math.sin(t * 2.6 + f); a = math.sin(t * 6.5 + f); s.en(x, y, z + .02 * abs(a) * v, g); d = dict(musI=(16 * a * v + 2 * w, 3), musD=(-16 * a * v - 2 * w, 3), braI=(10 + 6 * w, 24 + 8 * w), braD=(10 - 6 * w, 24 - 8 * w), antI=20, antD=20, tor=(2 * w, 0, 2 * w), cab=(3 * w, 6 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def vaca(E, x, y, g, t, v=0., **p): a = math.sin(t * 6 + 1); E.w.en(x, y, 0, g); E.w.pose(**{**dict(p0=14 * a * v, p1=-14 * a * v, p2=-14 * a * v, p3=14 * a * v), **p}); E.w.mastica(t)
def gallo(E, x, y, g, t, v=0., **p): a = math.sin(t * 9); E.g.en(x, y, 0, g); E.g.pose(**{**dict(pI=20 * a * v, pD=-20 * a * v, ala=10 + 8 * a, cab=6 * math.sin(t * 5)), **p})
def cama(E, x=-1.15, y=.1, g=0.): E.grupos['postes'].location = (x, y, -.06); E.grupos['postes'].rotation_euler.z = rad(g); E.lec.location = (x, y, 2.0); E.lec.rotation_euler.z = rad(90 + g)
def tumbado(E, x, y, g, z=.0, **p):
    """Boca abajo en el suelo, con la cara levantada hacia delante. x, y: la cadera."""
    s = E.s; s.en(x, y, 0, g); s.raiz.location.z += z - .75 + .14; d = dict(cuerpo=86, cab=(-74, 0), braI=(150, 30), braD=(150, 30), antI=30, antD=30, musI=(-3, 9), musD=(-3, 9)); d.update(p); s.pose(**d)
def vecinos(E, t, mira=True, susto=.9, v=0.):
    """Todos en zancos alrededor del hueco donde has caido."""
    for i, (n, x, y, g) in enumerate((('f', -3.9, -1.9, 24), ('p', -2.0, 1.42, -24), ('b', -4.6, .35, 0))): q = E.gente[n]; zanco(q, x, y, g, t, i * 1.7, v, **(dict(cab=(24, 0), tor=(8, 0)) if mira else {})); q.cara(susto=susto, boca=.5 * susto, mira=(0, -.8 * mira))
    vaca(E, -1.75, -1.42, 20, t, v); gallo(E, -3.3, -.45, 10, t, v)


# ---------- te caes ----------
def p01(E): E.base('dia', CALLE + CAMA + ZAN, 'sfpbwg')
def m01(E, t, d):
    """Caes de la cama de boca hacia la camara y te pegas el planchazo."""
    cama(E); vecinos(E, t); G = .34; z = me(1.35, 0, min(1, (t / G)) ** 1.7) if t < G else .16 * abs(math.sin(min(1, (t - G) / .24) * math.pi)); k = en(t, G - .06, G + .03); w = math.sin(t * 38) * (1 - k); tumbado(E, .55, .05, 0, z, cuerpo=me(64, 86, min(1, t / G)), cab=(me(-58, -66, k), 0), braI=(me(112, 92, k) + 12 * w, me(44, 72, k)), braD=(me(112, 92, k) - 12 * w, me(44, 72, k)), antI=me(20, 6, k), antD=me(20, 6, k), musI=(-14 + 12 * w, 16), musD=(-14 - 12 * w, 16), panI=me(-40, -6, k), panD=me(-26, -6, k)); E.s.cara(susto=1 - .9 * k, boca=1 - .6 * k, parp=k * (1 - en(t, G + .35, G + .5)))
    if t > G: E.nube_de(t - G, (.2, .05, -.12), .45, 1.5)
    luz3(E, (.2, 0), 1.2); q = su(t / d); E.mira(Vector((me(5.1, 4.6, q), me(.9, .6, q), me(1.15, 1.0, q))) + temblor(t, .05 * golpe(t, G, .3)), (-.4, .0, me(1.75, 1.30, q)), 24, me(-4, 2, q))
def p02(E): E.base('dia', CALLE + CAMA + ZAN, 'sfpbwg')
def m02(E, t, d):
    """Toda la calle en zancos, hasta la vaca y la gallina, y tu en el suelo. Se paran en seco."""
    cama(E, -2.6, -.6, 30); k = en(t, .15, .5); tumbado(E, .15, .0, -14, 0, cab=(me(-50, -66, k), 0), braI=(92, 72), braD=(92, 72), antI=6, antD=6); E.s.cara(susto=.4, pena=.6, parp=1 - en(t, .1, .3))
    for i, (n, x, y, g, x0) in enumerate((('f', .4, -1.55, 60, .3), ('p', -3.5, 1.1, -20, .3), ('b', -5.4, .2, -10, .3))): q = E.gente[n]; zanco(q, x - x0 * (1 - k), y, g, t, i * 1.7, 1 - k, cab=(me(2, 34, k), 0), tor=(me(2, 12, k), 0)); q.cara(susto=k, boca=.7 * k, mira=(0, -.8 * k))
    vaca(E, -1.5, 1.35, -30, t, 1 - k); gallo(E, .5 - .25 * (1 - k), 1.15, -60, t, 1 - k, cab=30 * k); luz3(E, (-.4, 0), 1.3, 1.2); q = su(t / d); E.mira((me(6.6, 5.8, q), me(-.2, .4, q), me(3.3, 3.5, q)), (-1.0, .0, me(1.45, 1.40, q)), 23, me(3, -2, q))
def p03(E): E.base('dia', CALLE + CAMA + ZAN, 'sf')
def m03(E, t, d):
    """Cara aplastada contra la tierra. Abres los ojos y ves donde estas."""
    cama(E, -1.5, .1); zanco(E.f, -2.6, -1.35, 30, t, 0, cab=(24, 0)); E.f.cara(susto=1, boca=.6, mira=(0, -.8)); k = en(t, .25, .55); w = math.sin(t * 40) * golpe(t, .5, .5) * (t > .5); tumbado(E, -.1, .0, 0, .02 + .10 * k, cab=(me(-44, -70, k), me(18, 0, k), me(16, 0, k) + 3 * w), cuerpo=me(88, 80, k), braI=(96, 62), antI=me(40, 62, k), braD=(96, 62), antD=me(40, 62, k)); E.s.cara(parp=1 - en(t, .18, .32), susto=1.0 * k, boca=.7 * en(t, .5, .7), mira=.7 * math.sin(t * 7) * (1 - en(t, .7, .9)))
    luz3(E, (1.0, 0), 1., .9, h=.5); foco(E.k4, (2.8, .7, .9), (1.3, 0, .4), 42, CAL, .8); q = su(t / d); E.mira((me(3.2, 2.75, q), me(.35, .12, q), me(.42, .50, q)), (.6, .02, me(.52, .60, q)), 24, me(-3, 2, q))


# ---------- nadie respira ----------
def p04(E): E.base('dia', CALLE + ZAN, 'fpb')
def m04(E, t, d):
    """Desde el suelo: tres caras asomadas sobre ti, las manos a la boca a la vez, y se hinchan de aire."""
    k = en(t, .25, .5); u = en(t, .5, d)
    for i, (n, x, y, g) in enumerate((('f', -1.3, -.92, 30), ('p', -1.3, .92, -30), ('b', -2.1, .0, 0))): q = E.gente[n]; w = math.sin(t * 30 + i) * u; zanco(q, x, y, g, t, i, 0, tor=(26, 0), cab=(14 - 10 * k, 0, .8 * w), braI=(me(50, 6, k), me(30, 34 + 2 * w, k)), antI=me(40, 4, k), braD=(me(50, 6, k), me(30, 34 - 2 * w, k)), antD=me(40, 4, k)); q.cara(susto=1, boca=(1 - k), mira=(0, -.9)); bichos_tinte(q, .25 * k + .75 * u)
    foco(E.k1, (2.2, 1.6, .5), (-1.3, 0, 2.9), 210, CAL, 1.6); foco(E.k2, (1.8, -2.2, 1.), (-1.3, 0, 2.8), 120, FRI, 2.); foco(E.k3, (-3.4, .6, 6.2), (-1.5, 0, 3.), 190, FRI, 1.); q = su(t / d); E.mira((me(1.5, 1.25, q), me(.25, -.05, q), .35), (-1.45, 0, me(2.75, 2.85, q)), 24, me(-5, 3, q))
def bichos_tinte(q, k):
    """Aguanta el aire: se pone morado y se le hincha la cabeza."""
    suelo.tinte(q, (120, 60, 200), .42 * k); q.j['cab'].scale = (1 + .08 * k, 1 + .20 * k, 1 + .10 * k)
def p05(E): E.base('dia', CALLE + CAMA + ZAN, 'sf')
def m05(E, t, d):
    """Un segundo: tu, de puntillas de manos y pies, sin tocar casi, sudando."""
    cama(E, -2.0, .3); zanco(E.f, -2.6, -1.35, 30, t, 0, cab=(24, 0), braI=(6, 34), antI=4, braD=(6, 34), antD=4); E.f.cara(susto=1, mira=(0, -.8)); bichos_tinte(E.f, 1); w = math.sin(t * 46) * .8; tumbado(E, -.2, 0, 14, .46, cuerpo=74, cab=(-66, 0, w), braI=(80 + w, 10), antI=4, braD=(80 - w, 10), antD=4, musI=(-8, 12), musD=(-8, 12)); E.s.cara(susto=1, boca=.25, mira=(.9 if t % .5 < .25 else -.9) if t > .2 else 0); E.suda(t, E.s); luz3(E, (.8, 0), 1.1, .9, h=.7); q = su(t / d); E.mira((me(3.9, 3.2, q), me(.7, .5, q), me(.9, .85, q)), (.55, .12, me(.85, .90, q)), 24, me(3, -2, q))
def p06(E): E.base('dia', CALLE + ZAN, 'wg')
def m06(E, t, d):
    """Dos: la vaca y la gallina, en zancos, aguantando el aire, moradas."""
    w = math.sin(t * 40); vaca(E, -1.9, .45, -14, 0); E.w.j['cab'].rotation_euler.y = rad(6); E.w.j['cab'].rotation_euler.x = rad(.8 * w); E.g.en(.1, -.50, 0, 10); E.g.pose(cab=-6 + w, ala=4); k = en(t, 0, d); bichos_tinte(E.w, .5 + .5 * k); bichos_tinte(E.g, .5 + .5 * k); e = 1 + .10 * k; E.w.cad.scale = (1, e, e); E.g.cad.scale = (1, e, e)
    luz3(E, (-.3, 0), 1.2, 1., h=2.); q = su(t / d); E.mira((me(3.6, 3.1, q), me(-.5, -.1, q), me(2.0, 2.1, q)), (-.6, .03, me(2.10, 2.16, q)), 24, me(-3, 2, q))
def p07(E): E.base('dia', CALLE + CAMA + ZAN, 'sfp')
def m07(E, t, d):
    """Nada. Miras a un lado, a otro, y te encoges de hombros."""
    cama(E, -2.0, .1); k = en(t, .35, .65)
    for i, (n, y, g) in enumerate((('f', -1.35, 24), ('p', 1.35, -24))): q = E.gente[n]; zanco(q, -1.9, y, g, t, i, cab=(28, 0), braI=(6, 34), antI=4, braD=(6, 34), antD=4); q.cara(susto=1, mira=(0, -.8)); bichos_tinte(q, 1)
    s = E.s; s.en(.0, .0, 0, 0); s.pose(alto=-5.2, musI=(84, 20), panI=-96, musD=(84, 20), panD=-96, tor=(6, 0), cab=(-6, 40 * math.sin(t * 7) * (1 - k), 9 * k), braI=(me(20, 34, k), me(10, 52, k)), antI=me(20, 84, k), braD=(me(20, 34, k), me(10, 52, k)), antD=me(20, 84, k)); s.cara(susto=.4, mira=.9 * math.sin(t * 7) * (1 - k), boca=.15); luz3(E, (.2, 0), 1.2, h=.9); q = su(t / d); E.mira((me(4.2, 3.7, q), me(.4, .0, q), me(1.1, 1.2, q)), (-.1, 0, me(1.30, 1.34, q)), 24, me(3, -2, q))


# ---------- te levantas, te ries, saltas ----------
def _fila(E, t, k=0.):
    for i, (n, x, y, g) in enumerate((('f', -2.0, -1.45, 26), ('p', -2.2, 1.45, -26), ('b', -3.8, -.3, 0))): q = E.gente[n]; w = math.sin(t * 15 + i); zanco(q, x, y, g, t, i, cab=(22, 24 * w * k), braI=(60, 30), antI=40, braD=(60, 30), antD=40); q.cara(susto=1, boca=.6, mira=(0, -.7))
def p08(E): E.base('dia', CALLE + ZAN, 'sfpb')
def m08(E, t, d):
    """Te pones de pie, un pie y luego el otro."""
    _fila(E, t, 1); k = en(t, .05, .55); s = E.s; s.en(.1, 0, 0, 0); s.pose(alto=me(-5.2, 0, k), musI=(me(84, 4, k), 8), panI=me(-96, 0, k), musD=(me(84, -4, k), 8), panD=me(-96, 0, k), tor=(me(24, 0, k), 0), braI=(me(50, 20, k), me(20, 76, k)), antI=10, braD=(me(50, 20, k), me(20, 76, k)), antD=10, cab=(me(10, -4, k), me(-24, 14, k))); s.cara(susto=.4 * (1 - k) + .2, boca=.2 + .4 * k); luz3(E, (0, 0), 1.2); q = su(t / d); E.mira((me(5.0, 4.5, q), me(-.6, -.2, q), me(.8, 1.1, q)), (-.3, 0, me(1.35, 1.62, q)), 24, me(-3, 1, q))
def p09(E): E.base('dia', CALLE + ZAN, 'sfp')
def m09(E, t, d):
    """Te ries señalandolos."""
    _fila(E, t, 1); s = E.s; w = math.sin(t * 20); s.en(.5, 0, 0, 8); s.pose(tor=(-10 + 4 * w, 0), cab=(-14 + 5 * w, 20), braI=(14, -2), antI=92, braD=(70, 58), antD=6 + 4 * w, musI=(4, 10), musD=(-4, 10)); s.cara(boca=.8 + .2 * w, parp=.75, susto=.1); luz3(E, (.5, 0), 1.2); q = su(t / d); E.mira((me(3.2, 2.8, q), me(.5, .2, q), me(1.45, 1.55, q)), (.0, -.03, me(1.62, 1.66, q)), 24, me(4, -2, q))
def _salto(t, G, T=.56, h=1.05): u = (t - G) / T; return h * math.sin(u * math.pi) if 0 < u < 1 else 0.
def p10(E): E.base('dia', CALLE + ZAN, 'sfpbg')
def m10(E, t, d):
    """Saltas con las dos piernas encogidas. Todos dicen que no."""
    _fila(E, t, 1); gallo(E, -.9, 1.2, -30, t); s = E.s; T = .46; z = _salto(t, .02, T, 1.0); k = min(1, z / .9); c = golpe(t, .02 + T, .25) * en(t, .02 + T, .08 + T); s.en(.2, 0, z, 0); s.pose(alto=-3.4 * c, musI=(70 * k + 46 * c, 12), panI=-88 * k - 60 * c, musD=(60 * k + 46 * c, 12), panD=-80 * k - 60 * c, braI=(me(20, 150, k), me(20, 30, k)), braD=(me(20, 150, k), me(20, 30, k)), antI=10, antD=10, tor=(6 + 10 * c, 0), cab=(-10, 0)); s.cara(boca=.9, parp=.6 * (z > .3)); luz3(E, (0, 0), 1.25)
    if t > .02 + T: E.nube_de(t - .02 - T, (.3, 0, -.05), 1.)
    q = su(t / d); E.mira(Vector((me(5.0, 4.5, q), me(-.7, -.1, q), me(.5, .6, q))) + temblor(t, .04 * c), (-.2, .0, me(1.55, 1.50, q)), 24, me(4, -3, q))


# ---------- el suelo respira ----------
def p11(E): E.base('dia', CALLE + ZAN, 'sfpb')
def m11(E, t, d):
    """La calle entera se hincha debajo de ti, y las casas se echan hacia atras."""
    k = su(t / (d * .95)); E.hincha(k, (-4., 0.), 16., 4.2); s = E.s; w = math.sin(t * 22)
    for i, (n, x, y, g) in enumerate((('f', -2.4, -1.9, 26), ('p', -2.6, 1.9, -26), ('b', -4.6, -.3, 0))): q = E.gente[n]; zanco(q, x, y, g, t * 2, i, .6, braI=(40, 80 + 14 * w), antI=10, braD=(40, 80 - 14 * w), antD=10, cab=(20, 0), tor=(4 * w, 0, 7 * w)); q.cara(susto=1, boca=1)
    s.en(-.2, 0, 0, 0); s.pose(alto=-1.6, musI=(26, 22), panI=-34, musD=(26, 22), panD=-34, braI=(30, 78 + 10 * w), antI=10, braD=(30, 78 - 10 * w), antD=10, tor=(10, 4 * w), cab=(me(-4, 34, en(t, .2, .5)), 0)); s.cara(susto=1, boca=.5 + .5 * k); luz3(E, (-.2, 0, E.zs(-.2, 0)), 1.2); q = su(t / d); E.mira(Vector((me(5.6, 6.2, q), me(.9, .2, q), _sobre(E, me(5.6, 6.2, q), me(.9, .2, q), me(.9, .7, q)))) + temblor(t, .02 * k), (-.8, 0, me(1.5, 3.9, q)), 22, me(-5, 3, q))


# ---------- arriba van ----------
def _sobre(E, x, y, a): return E.zs(x, y) + a                                   # la camara, siempre por encima de la loma
def _loma(E, t, d, k0=.55): E.hincha(me(k0, 1., sal(t / d)), (-4., 0.), 16., 5.2)
def p12(E): E.base('dia', CALLE + ZAN, 'wg')
def m12(E, t, d):
    """La vaca sale volando con sus cuatro zancos, y la gallina detras."""
    _loma(E, t, d); z = me(.6, 3.4, sal(t / d)); a = t * 11; E.w.en(-2.4, .25, z, -26); E.w.raiz.rotation_euler = (rad(-10 + 16 * t), rad(-16 - 10 * t), rad(-26)); w = math.sin(a); E.w.pose(p0=(30 + 20 * w, 22), p1=(30 - 20 * w, -22), p2=(-30 - 20 * w, 22), p3=(-30 + 20 * w, -22)); E.w.j['cab'].rotation_euler.y = rad(-14); E.w.j['jaw'].location.z = (-5.4) * Q; E.g.en(-.4, -1.15, z + .5, 30); E.g.raiz.rotation_euler.x = rad(18 * w); E.g.pose(ala=70 + 50 * math.sin(t * 34), pI=40, pD=-30, cab=-16)
    zc = E.zs(-1.5, 0) + z; luz3(E, (-1.5, 0, zc - .4), 1.3, 1.1); q = su(t / d); E.mira((me(4.3, 4.0, q), me(.6, .2, q), _sobre(E, 4.2, .4, me(.9, 1.3, q))), (-1.5, -.25, zc + 1.45), 29, me(6, -4, q))
def p13(E): E.base('dia', CALLE + ZAN + ('pozo',), 'b')
def m13(E, t, d):
    """El pozo sube como un tapon, con el pescador abrazado y el agua saltando."""
    _loma(E, t, d); z = E.zs(-2., 0) + me(.1, 1.3, sal(t / d)); v = E.grupos['pozo']; w = math.sin(t * 18); v.location = (-2., 0, z - .2); v.rotation_euler = (rad(4 * w), rad(-10), rad(20)); E.chorrea(t + .4, (-2., 0, z + .7), .7); q_ = E.b; q_.raiz.location = (-2. + .05, .0, z - .2 + me(-.3, .62, sal(t / .35))); q_.raiz.rotation_euler = (rad(4 * w), 0, rad(6)); [setattr(o, 'hide_render', True) for o in E.zan['b']]; q_.pose(braI=(150 + 10 * w, 40), antI=20, braD=(150 - 10 * w, 40), antD=20, tor=(6, 0), cab=(0, 8 * w)); q_.cara(susto=1, boca=1)
    luz3(E, (-1.5, 0, z - .2), 1.3, 1.1); q = su(t / d); E.mira((me(4.1, 3.7, q), me(-1.3, -.8, q), z + me(.2, .5, q)), (-1.7, -.05, z + me(1.35, 1.55, q)), 23, me(-5, 3, q))
def p14(E): E.base('dia', CALLE + ZAN, 'fps')
def m14(E, t, d):
    """Las casas se levantan y se tumban hacia atras; todos resbalan cuesta abajo hacia la camara."""
    E.hincha(me(.4, 1.25, sal(t / d)), (-9., me(0, -6., t / d)), 19., 8.); w = math.sin(t * 19); x = me(-3.2, -.6, su(t / d))
    for i, (q_, dx, y, g) in enumerate(((E.f, -.4, -1.35, 14), (E.p, -1.2, 1.25, -14))): zanco(q_, x + dx, y, g, t * 2, i, .5, braI=(60, 90 + 16 * w), antI=10, braD=(60, 90 - 16 * w), antD=10, tor=(-14, 0, 9 * w), musI=(34, 6), musD=(20, 6), cab=(6, 0)); q_.cara(susto=1, boca=1)
    s = E.s; xs = x + .9; s.en(xs, .0, 0, 0); s.pose(alto=-7.5, musI=(84, 14), musD=(84, 14), panI=-10, panD=-16, tor=(-16, 0), braI=(120, 50 + 10 * w), braD=(120, 50 - 10 * w), antI=10, antD=10, cab=(10, 0)); s.cara(susto=1, boca=1); luz3(E, (x + .4, 0, E.zs(x + .4, 0)), 1.3, 1.1); q = su(t / d); c = (me(4.4, 5.2, q), me(.8, .2, q)); E.mira(Vector((*c, _sobre(E, *c, me(1.9, 2.2, q)))) + temblor(t, .03), (x - .6, 0, _sobre(E, x - .6, 0, me(2.1, 1.9, q))), 19, me(8, -14, q))


# ---------- nunca fue un suelo ----------
def p15(E): E.base('dia', ('trozo', 'pelo', 'tapa'), 's')
def m15(E, t, d):
    """Levantas un trozo de camino. Debajo hay pelo naranja, caliente, que sube y baja."""
    k = en(t, .1, .55); u = en(t, .6, .9); w = math.sin(t * 7); h = lambda *p: (H.x + p[0], H.y + p[1], H.z + p[2]); E.pel.scale = (1, 1, 1.1 + .22 * w); E.pel.location = h(0, 0, .02 + .05 * w); E.tap.location = h(me(0, -.30, k), me(0, .98, k), me(-.5, .30, k)); E.tap.rotation_euler = (rad(-22 * k), rad(-10 * k), rad(14 * k)); s = E.s; s.en(H.x - 1.12, H.y, H.z - .0625, 0); s.pose(alto=-5.6, musI=(70, 20), panI=-110, musD=(70, 20), panD=-110, tor=(40 - 16 * k, 20 * k), cab=(me(10, 2, k), -22 * k), braI=(me(62, 84, k), me(6, 26, k)), antI=me(10, 6, k), braD=(me(62, 84, k), me(6, -30, k)), antD=me(10, 6, k)); s.cara(susto=.2 + .8 * u, boca=.7 * u, mira=0)
    foco(E.k1, h(2.4, 1.9, 3.4), h(0, 0, 0), 190, CAL, 1.2); foco(E.k2, h(1.8, -2.4, 2.6), h(-.3, 0, .4), 90, FRI, 1.8); foco(E.k3, h(-2.4, .6, 3.4), h(-.6, 0, .8), 120, FRI, 1.); q = su(t / d); E.mira(h(me(2.9, 2.4, q), me(-.5, -.3, q), me(2.1, 2.0, q)), h(-.45, .12, me(.42, .36, q)), 25, me(-5, 3, q))
def p16(E): E.base('lomo', ('lomo', 'casas', 'puertas', 'hoja', 'nubes', 'cabeza'), '')
def m16(E, t, d):
    """La camara se aleja de la aldea: es la espalda de una gata dormida."""
    q = su(min(1, t / (d * .78))) ** .9; r = .3 * (t / d); E.gata((-41, 0, -27), 180, 0, cabeceo=1.2 * math.sin(t * 2)); E.mira((me(-24, -96, q) - 2 * r, me(17, 60, q) + r, me(12, 30, q)), (me(-8, -14, q), me(2, 1, q), me(2, -9, q)), me(24, 25, q), me(-5, 0, q))
CALLEJON = ('lomo', 'casas', 'puertas', 'hoja', 'nubes', 'cabeza')


def _ojo(E, t, d, abre, pup, s_=None): E.gata((-24.6, 11.5, -7.9), 0, abre, pup)
def p17(E): E.base('lomo', CALLEJON, 's')
def m17(E, t, d):
    """Entre dos casas, un ojo tan grande como una puerta de castillo se abre y te mira."""
    a = en(t, .12, .50); b = en(t, .85, 1.15); k = en(t, .2, .5); _ojo(E, t, d, .55 * a + .45 * b, me(1.5, .45, b)); s = E.s; E.muros(False); s.en(-16.0 + .55 * k, 4.15, 0, 180); w = math.sin(t * 34) * .7 * k; s.pose(braI=(me(14, 30, k), me(8, 62, k)), braD=(me(14, 30, k), me(8, 62, k)), antI=16, antD=16, tor=(-10 * k, w), cab=(-12 * k, 0, w), musI=(-16 * k, 8), musD=(8 * k, 8)); foco(E.k1, (-11.5, 7.6, 4.2), (-15, 5.2, 1.3), 130, CAL, 1.2); foco(E.k4, (-14.5, 3.5, 9.5), (-24, 5.5, 2), 900, CAL, 3.); q = su(t / d); E.mira(Vector((me(-8.2, -9.6, q), me(4.9, 5.6, q), me(1.5, 1.7, q))) + temblor(t, .012 * b), (-20, 5.5, me(2.5, 2.8, q)), 24, me(3, -1, q))


# ---------- le cantan ----------
def _coro(E, t, x, y, g, n, i, v=.35, **p):
    q = E.gente[n]; w = math.sin(t * 3.4 + i * .2); o = .5 + .5 * math.sin(t * 6.8 + i); zanco(q, x, y, g, t, i, 0, **{**dict(tor=(-3, 6 * w, 6 * w), cab=(-12, 0, 6 * w), braI=(50 + 6 * w, 22), antI=50, braD=(50 - 6 * w, 22), antD=50), **p}); q.cara(boca=.25 + v * o, parp=.55, pena=.35)
    return q
def p18(E): E.base('dia', CALLE + ZAN + ('cabeza',) + tuple('nota%d' % k for k in range(6)), 'sfpbwg')
def m18(E, t, d):
    """La cabeza de la gata asoma por encima de los tejados y todos, de espaldas, le cantan."""
    k = sal(t / .6); w = math.sin(t * 2.4); E.gata((-34 + .6 * w, 0, me(-6., 6.5, k)), 0, .78 - .12 * en(t, .6, d), 1., cabeceo=4, lado=3 * w)
    for i, (n, x, y, g) in enumerate((('f', .0, -1.45, 172), ('p', -.1, 1.45, 188), ('b', -3.2, -.1, 180))): _coro(E, t, x, y, g, n, i, cab=(-26, 0, 6 * math.sin(t * 3.4)))
    s = E.s; s.en(1.3, .0, 0, 180); s.pose(braI=(60, 20), antI=50, braD=(60, 20), antD=50, cab=(-30, 0, 5 * math.sin(t * 3.4)), tor=(-4, 0, 4 * math.sin(t * 3.4))); vaca(E, -3.0, 2.0, 196, t); gallo(E, -2.2, -1.7, 176, t, cab=-20); E.notas(t, [(-.3, -1.1, 3.0), (-.4, 1.1, 3.0), (-2.2, -.1, 3.1)], .5, 2.6, 1.25, (-3., 0)); luz3(E, (.2, 0), 1.1, 1.2); foco(E.k4, (-14, 10, 28), (-34, 0, 17), 7000, CAL, 6.); q = su(t / d); E.mira((me(6.8, 6.2, q), me(-.5, .1, q), me(1.7, 2.0, q)), (-6, 0, me(4.2, 4.5, q)), 21, me(-2, 1, q))
def p19(E): E.base('dia', ('mundo', 'nubes') + ZAN + tuple('nota%d' % k for k in range(6)), 'sfpbwg')
def m19(E, t, d):
    """El coro de frente, balanceandose con los ojos medio cerrados. La vaca tambien."""
    for i, (n, x, y, g) in enumerate((('p', -2.2, .95, 176), ('f', -2.2, -.95, 184), ('b', -.7, .05, 180))): _coro(E, t, x, y, g, n, i)
    vaca(E, .6, 1.75, 190, t); E.w.j['cab'].rotation_euler = (rad(8 * math.sin(t * 3.4)), rad(-10), 0); E.w.j['jaw'].location.z = (-4.6 - .5 * abs(math.sin(t * 6.8))) * Q; gallo(E, -2.6, -.05, 180, t, cab=-14); s = E.s; s.en(-3.4, .0, 0, 180); w = math.sin(t * 3.4); s.pose(braI=(40, 20), antI=70, braD=(40, 20), antD=70, tor=(0, 4 * w, 5 * w), cab=(-8, 0, 6 * w)); s.cara(boca=.35 + .3 * math.sin(t * 6.8), parp=.5, pena=.3); E.notas(t, [(-2.7, .95, 2.95), (-2.7, -.95, 2.95), (-3.8, 0, 1.7)], .6, 1.5, .9, (-.6, 0)); luz3(E, (-2.2, 0), 1.2, 1.1, sx=-1); q = su(t / d); E.mira((me(-8.2, -7.6, q), me(.7, .2, q), me(1.7, 1.9, q)), (-2., .05, me(1.95, 2.05, q)), 22, me(3, -2, q))
def p20(E): E.base('dia', ('mundo', 'nubes') + ZAN + ('nota0', 'nota1', 'nota2'), 'pg')
def m20(E, t, d):
    """Muy, muy bajito: el panadero canta con el dedo en los labios y la gallina en la cabeza."""
    k = en(t, .05, .35); p = _coro(E, t, -2., .0, 180, 'p', 0, .15, braD=(me(50, 64, k), me(22, -28, k)), antD=me(50, 78, k), braI=(24, 10), antI=30, tor=(-2, 0, 3), cab=(4, 0, 5 * math.sin(t * 3))); bpy.context.view_layer.update(); M = p.j['cab'].matrix_world; E.alza['g'] = 0; [setattr(o, 'hide_render', True) for o in E.zan['g']]; E.g.raiz.location = M @ Vector((0, 0, .62)); E.g.raiz.rotation_euler = M.to_euler(); E.g.pose(cab=-6, ala=4, pI=0, pD=0); E.notas(t, [(-2.5, -.12, 2.95)], .5, .7, .5, (-.5, .0), 3); luz3(E, (-2., 0, 1.2), 1.1, .9, sx=-1); q = su(t / d); E.mira((me(-5.0, -4.6, q), me(-.5, -.1, q), me(2.9, 2.95, q)), (-2., .02, me(3.20, 3.27, q)), 22, me(-3, 2, q))


def p21(E): E.base('dia', CALLE + ZAN + ('cabeza',) + tuple('nota%d' % k for k in range(6)), 'sfpb')
def m21(E, t, d):
    """Los ojos de la gata, por encima de los tejados, se van cerrando mientras suben las notas."""
    a = en(t, .15, d * .72); E.gata((-34 + .5 * math.sin(t * 2.4), 0, me(2.6, 1.4, a)), 0, .66 * (1 - a), me(1., 1.4, a), cabeceo=me(4, 8, a), lado=2.5 * math.sin(t * 2.4 + 2.6)); E.notas(t, [(-15., -3.6, 6.0), (-15., 3.9, 5.8), (-15., 1.4, 5.4)], .45, 5.5, 2.0, (-3, 0)); foco(E.k1, (-8, 12, 22), (-30, 0, 8), 9000, CAL, 6.); foco(E.k2, (-8, -14, 14), (-30, 0, 8), 4500, FRI, 8.); foco(E.k3, (-26, .0, 30), (-33, 0, 12), 3000, CAL, 5.)
    q = su(t / d); E.mira((me(.5, -3., q), me(1.6, .8, q), me(9.6, 10.0, q)), (-34, .2, me(8.4, 7.8, q)), 21, me(3, -2, q))


# ---------- a la cama ----------
def p22(E): E.base('dia', CALLE + CAMA + ZAN, 'sfpb')
def m22(E, t, d):
    """Vuelves de puntillas, rodillas altas, y todos con el dedo en los labios."""
    cama(E, -3.3, .2); a = t * 7.5; w = math.sin(a); c = math.cos(a); x = me(1.5, -.3, t / d); s = E.s; s.en(x, .15, .07 + .05 * abs(w), 192); s.pose(musI=(me(4, 74, max(0, w)), 4), panI=-80 * max(0, w), musD=(me(4, 74, max(0, -w)), 4), panD=-80 * max(0, -w), tor=(14, 0), braI=(64, 30), antI=-0 + 60, braD=(64, 30), antD=60, cab=(0, -46 * en(t, .3, .6) * (1 - en(t, 1.0, 1.3)))); s.cara(susto=.5, mira=.4)
    for i, (n, x_, y, g, m) in enumerate((('f', -.5, -1.6, 20, 'D'), ('p', -1.3, 1.65, -26, 'I'), ('b', -3.7, -1.7, 24, 'D'))): q = E.gente[n]; zanco(q, x_, y, g, t, i, 0, cab=(16, 0), **{'bra' + m: (104, -14), 'ant' + m: 74}); q.cara(susto=.3, parp=.2, mira=(0, -.6))
    luz3(E, (.2, 0), 1.2, 1.1); q = su(t / d); E.mira((me(6.2, 5.6, q), me(-.4, .2, q), me(1.5, 1.6, q)), (-.5, .05, me(1.66, 1.74, q)), 23, me(3, -2, q))
def p23(E): E.base('dia', CALLE + CAMA + ZAN, 'sfpbwg')
def m23(E, t, d):
    """En la cama, a gusto. Te das la vuelta. Y otra vez al aire."""
    cama(E); vecinos(E, t, False, 0.); [q.cara(parp=.5, boca=.1) for q in (E.f, E.p, E.b)]; s = E.s; k = en(t, d * .34, d * .80); u = max(0., (t - d * .80) / (d * .20 + 1e-3)); w = math.sin(t * 38) * min(1, u * 2)
    if u <= 0:
        z = 2.0 + .56 + .14 - .75 - .0625 + .22 * math.sin(math.pi * k); s.en(-1.15 + .30 * k, .34, z, 90); s.raiz.location.z = z; s.pose(cuerpo=-90, braI=(6, 4), braD=(6, 4), antI=10, antD=10, cab=(me(26, 0, k), 0)); s.raiz.rotation_euler = (0, 0, rad(90)); s.cad.rotation_euler = (rad(0), rad(-90), 0); s.cad.rotation_mode = 'XYZ'; s.cad.rotation_euler = (Matrix.Rotation(rad(150 * k), 4, 'X') @ Matrix.Rotation(rad(-90), 4, 'Y')).to_euler(); s.cara(parp=1, boca=.15)
    else: tumbado(E, me(-.25, .55, u), .05, me(40, 0, u), me(2.0, 1.35, u), cuerpo=me(80, 64, u), cab=(-58, 0), braI=(112 + 12 * w, 44), braD=(112 - 12 * w, 44), antI=20, antD=20, musI=(-14 + 12 * w, 16), musD=(-14 - 12 * w, 16), panI=-40, panD=-26); s.cara(susto=u, boca=u)
    luz3(E, (.2, 0), 1.2); q = su(t / (d * .8))
    if u <= 0: E.mira((me(3.3, 2.7, q), me(-.5, .1, q), me(4.2, 3.9, q)), (-.95, me(.02, -.22, q), me(2.55, 2.62, q)), 22, me(3, -2, q))
    else: E.mira((5.1, .9, 1.15), (-.4, 0, 1.75), 24, -4)                             # la misma camara con la que empieza el video


def _dos(m):
    """Dos pasadas: lo que mira a la camara usa la del fotograma y no la del plano anterior."""
    def f(E, t, d): m(E, t, d); m(E, t, d)
    return f
PLANOS = {'p%02d' % k: (globals()['p%02d' % k], _dos(globals()['m%02d' % k])) for k in range(1, 24)}
