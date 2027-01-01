# En esta aldea, si uno se hace dano, lo sienten todos. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import dolor
from comun import *
import comun
from dolor import Q, rad, D

FRASES = ["In this village, when one person gets hurt, everybody feels it.", "And the baker just sat on a cactus.", "So you wrap everything in wool. The doors. The floor. The baker.", "And for a whole year, nobody feels a thing.", "Until one night, everyone wakes up crying.", "No blood. No bruises. Nobody's hurt.",
          "So you go door to door. Is it you? Is it you?", "And in the last house, there's an old man, and two chairs.", "So you sit in the other one.", "And the whole village stops crying.", "That's why nobody ever moves away."]
PAUSA = [.2, .35, .3, .4, .35, .3, .45, .5, .5, .45, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 10)]
ENTRA = [0, (0, 1.45, 0), 1, 2, (2, 1.50, 0), (2, 2.16, 0), (2, 2.77, 0), 3, 4, (4, 1.15, 0), 5, (5, 1.18, 0), 6, (6, 1.05, 0), (6, 1.80, 0), 7, (7, 1.74, 0), 8, 9, 10, (10, 1.30, 0)]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .9)
construir = dolor.Dolor
CAL, FRI, LUN, VEL = (255, 226, 190), (190, 214, 255), (186, 208, 255), (255, 186, 110)
CALLE = ('mundo', 'casas', 'puertas', 'hoja', 'nubes'); NOCHE = ('mundo', 'casas', 'puertas', 'hoja', 'ventanas', 'estrellas'); LANA = ('lanacasa', 'lanasuelo', 'lanapuerta', 'coj'); ULT = ('ultima', 'mesa', 'silla0', 'silla1', 'vela', 'cuadro')


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def quieto(s, x, y, g, t, f=0., z=0, **p): r_ = math.sin(t * 2.2 + f); s.en(x, y, z, g); d = dict(braI=(8 + 3 * r_, 7), braD=(8 - 3 * r_, 7), antI=16, antD=16, tor=(2 + 1.5 * r_, 0), cab=(3 * r_, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def q3(*p): return (D.x + p[0], D.y + p[1], D.z + p[2])
def ay(E, n, x, y, g, t, t0=0., f=0.):
    """Salto de dolor con las dos manos en el culo. t0: cuando le duele."""
    s = E.gente[n]; u = t - t0; k = en(u, -.06, .06) if t0 > 0 else 1.; w = math.sin(u * 30 + f) * golpe(u, 0, .6) * k; z = max(0., .52 * math.sin(min(math.pi, max(0., (u + .16 if t0 <= 0 else u) / .52 * math.pi)))) if u > -.2 else 0
    s.en(x, y, z, g); s.pose(braI=(me(8, -38, k), me(7, 4, k)), antI=me(16, 34, k), braD=(me(8, -38, k), me(7, 4, k)), antD=me(16, 34, k), tor=(-12 * k + 2 * w, 6 * w), cab=(-16 * k, 8 * w, 5 * w), musI=(24 * k * (z > .02) + 6 * w, 10 * k), musD=(-18 * k * (z > .02) - 6 * w, 10 * k)); s.cara(susto=.9 * k, pena=.6 * k, boca=k); E.duele(n, t, t0)


def _todos(E, t, d, t0=0.):
    """Los cuatro dan el mismo salto a la vez, en rojo. Y otra vez: ahora, la cabeza."""
    B = t0 + .86; h = en(t, B - .20, B + .02)
    for i, (n, x, y, g) in enumerate((('s', .15, -.10, 4), ('b', -1.15, -1.05, 12), ('f', -1.05, .98, -12), ('v', -2.5, .25, 0))):
        ay(E, n, x, y, g, t, t0, i * 1.3)
        if h > 0: s = E.gente[n]; u = t - B; w = math.sin(u * 30 + i) * golpe(u, 0, .6); J = n == 's'; s.raiz.location.z += max(0., .40 * math.sin(min(math.pi, max(0., u / .46 * math.pi)))); s.pose(braI=(me(-38, 158 if J else 150, h), me(4, -16, h)), antI=me(34, 50 if J else 30, h), braD=(me(-38, 158 if J else 150, h), me(4, -16, h)), antD=me(34, 50 if J else 30, h), tor=(me(-12, 12, h), 5 * w), cab=(me(-16, 14, h), 6 * w, 5 * w), musI=(6, 10), musD=(-6, 10)); s.cara(susto=.9 * (1 - h), pena=.6 + .4 * h, boca=1, parp=.8 * h); E.duele(n, t, B) if u >= 0 else None
    luz3(E, (-.4, 0), 1.2); q = su(t / d); E.mira(Vector((me(5.3, 4.5, q), me(-.5, .15, q), me(1.0, 1.35, q))) + temblor(t, .02 * golpe(t, t0, .3)), (-.3, .0, me(1.36, 1.30, q)), 24, me(-4, 2, q))
def p01(E): E.base('dia', CALLE, 'sbfv')
def m01(E, t, d): _todos(E, t, d)
def p02(E): E.base('dia', CALLE, 's')
def m02(E, t, d):
    """Tu, frotandote, sin entender quien ha sido."""
    s = E.s; w = math.sin(t * 16); k = en(t, .15, .5); s.en(0, 0, 0, me(40, 14, k)); s.pose(braI=(-36, 4), antI=36 + 8 * w, braD=(-36, 4), antD=36 - 8 * w, tor=(8, 5 * w), cab=(-4, me(-50, 46, k))); s.cara(susto=.6, pena=1, boca=.35, mira=me(-.8, .8, k)); luz3(E, (0, 0), 1.2); q = su(t / d); E.mira((me(2.9, 2.5, q), me(.4, .1, q), me(1.3, 1.45, q)), (0, .03, me(1.30, 1.40, q)), 25, me(3, -2, q))


def p03(E): E.base('dia', CALLE + ('cactus',), 'p')
def m03(E, t, d):
    """El panadero, sentado encima de un cactus. Se levanta despacio, tieso."""
    p = E.p; k = en(t, d * .42, d * .62); w = math.sin(t * 34) * (1 - k) * .8; E.cac.location = (-.2, 0, -.06); p.en(-.1 + .1 * k, 0, 0, 0); p.pose(alto=me(1.4, 9.5, k), musI=(me(80, 30, k), 12), musD=(me(80, -10, k), 12), braI=(me(20, 120, k), me(40, 60, k)), antI=20, braD=(me(20, 120, k), me(40, 60, k)), antD=20, tor=(me(-4, -14, k), w), cab=(me(4, -14, k), w)); p.cara(susto=me(.5, 1, k), pena=1 - k, boca=me(.1, 1, k), parp=.0, mira=(0, -.9 * (1 - k))); E.duele('p', t, d * .45) if t > d * .45 else None; luz3(E, (-.1, 0), 1.2); q = su(t / d); E.mira(Vector((me(3.3, 3.9, q), me(-.6, -.1, q), me(1.0, 1.2, q))) + temblor(t, .012 * k), (-.1, 0, me(1.25, 1.50, q)), 24, me(-3, 3, q))


# ---------- la lana ----------
def p04(E): E.base('dia', CALLE + ('rollo0', 'rollo1', 'rollo2'), 's')
def m04(E, t, d):
    """Corres hacia la camara con una torre de lana en brazos que no te deja ver."""
    s = E.s; a = t * 15; w = math.sin(a); x = -2.2 + 1.15 * t; s.en(x, 0, 0, 0); anda(s, a, 1.1, braI=(84, -8), antI=14, braD=(84, -8), antD=14, tor=(-10, 3 * w), cab=(0, -34 * math.cos(t * 3), 8)); s.cara(susto=.3, boca=.4, enfado=.4)
    for k, o in enumerate(E.rol): o.location = (x + .74, (.34, -.34, .0)[k], (1.02, 1.02, .44)[k] + .04 * abs(w)); o.rotation_euler = (rad(4 * w), 0, rad((5, -6, 2)[k]))
    bpy.context.view_layer.update(); M = s.j['cab'].matrix_world; o.location = M @ Vector((0, 0, .83 + .03 * abs(w))); o.rotation_euler = M.to_euler(); o.rotation_euler.x += rad(4 * w)     # el tercero, en equilibrio en la cabeza
    luz3(E, (x, 0), 1.2); q = su(t / d); E.mira((x + me(4.2, 3.7, q), me(.7, .3, q), me(1.2, 1.4, q)), (x + .2, -.08, me(1.16, 1.22, q)), 24, me(3, -3, q))
def p05(E): E.base('dia', CALLE + ('lanacasa', 'lanapuerta'), 's')
def m05(E, t, d):
    """Las puertas: le pegas un almohadon a la tuya de un empujon."""
    s = E.s; k = en(t, .02, .28); b = golpe(t, .28, .3) * (t > .28); E.lp.location = (1.15 * (1 - k), 0, 0); E.lp.scale = (1, 1 + .05 * b, 1 - .05 * b); s.en(-5.95 + .95 * (1 - k), -.35, 0, 148); s.pose(braI=(84, 6), antI=6, braD=(84, 6), antD=6, tor=(10 + 8 * k, 0), cab=(0, -58), musI=26, panI=-10, musD=-24, panD=-12); s.cara(enfado=.5, boca=.4); foco(E.k1, (-2.6, 2.6, 4.2), (-6.4, .2, 1.1), 250, CAL, 1.6); foco(E.k2, (-2.8, -2.6, 2.4), (-6.2, -.2, 1.1), 130, FRI, 2.); q = su(t / d); E.mira(Vector((me(-2.0, -2.4, q), me(.9, .7, q), me(1.4, 1.35, q))) + temblor(t, .03 * b), (-6.5, .12, 1.15), 24, me(-3, 1, q))
def p06(E): E.base('dia', CALLE + LANA[:3], 'bf')
def m06(E, t, d):
    """El suelo: dos vecinos botan como en una cama."""
    for i, (q_, y) in enumerate(((E.b, -.62), (E.f, .62))): a = t * 6.2 + i * 1.5; z = .75 * abs(math.sin(a)); q_.en(-.2, y, z + .06, 8 - 16 * i); q_.pose(braI=(20, 60 + 50 * z), antI=14, braD=(20, 60 + 50 * z), antD=14, musI=(14, 8), musD=(-10, 8), cab=(-6, 0)); q_.cara(boca=.8, susto=.25)
    luz3(E, (0, 0), 1.2); q = su(t / d); E.mira((me(4.6, 4.2, q), me(.5, .1, q), me(.7, .8, q)), (0, 0, me(1.45, 1.5, q)), 24, me(4, -2, q))
def p07(E): E.base('dia', CALLE + LANA[:3] + ('ovillo',), 'ps')
def m07(E, t, d):
    """El panadero, hecho un ovillo: solo le asoma la cara. Le das la ultima palmada y se queda bamboleando."""
    p, s = E.p, E.s; G = .30; b = golpe(t, G, .8) * (t > G); w = 11 * math.sin((t - G) * 13) * b; p.en(0, .12, .05, 0); p.raiz.rotation_euler = (rad(w), 0, 0); p.pose(braI=(0, 88), antI=10, braD=(0, 88), antD=10, cab=(0, 0)); p.cara(pena=.5, susto=.35, enfado=.0, mira=(-.8, 0), parp=parpadeo(t, .2)); k = en(t, .05, G) * (1 - en(t, G + .05, G + .3)); s.en(-.35, -1.12, 0, 46); s.pose(braI=(me(30, 86, k), 20), antI=10, braD=(10, 8), cab=(0, -24)); s.cara(boca=.5, susto=.1); luz3(E, (0, 0), 1.2); q = su(t / d); E.mira((me(4.3, 3.7, q), me(.4, .0, q), me(1.1, 1.25, q)), (0, -.20, me(1.12, 1.18, q)), 24, me(-4, 2, q))


def p08(E): E.base('dia', CALLE + LANA, 'sbfv')
def m08(E, t, d):
    """Un ano entero: uno cae de cabeza desde el tejado, rebota y saluda. Nadie siente nada."""
    b = E.b; G = .55; u = t - G; z = me(4.6, .0, min(1, max(0, t / G)) ** 2) if u < 0 else 1.15 * abs(math.sin(min(u / .62, 1) * math.pi)) + (.35 * abs(math.sin(min((u - .62) / .4, 1) * math.pi)) if u > .62 else 0); g = 180 * (1 - en(u, .0, .55)); b.en(-.1, -.15, 0, 0); b.raiz.location.z = z - .06 + .05 + 1.55 * (g / 180); b.raiz.rotation_euler = (rad(g), 0, 0); v = en(u, .6, .8); b.pose(braI=(me(150, 20, v), me(20, 20, v)), antI=10, braD=(me(150, 158, v), 20 + 14 * math.sin(t * 13) * v), antD=10, musI=(10, 8), musD=(-10, 8)); b.cara(boca=.7, susto=.2)
    for i, (q_, x, y, g_) in enumerate(((E.s, -1.5, -1.15, 26), (E.f, -1.5, 1.12, -24), (E.v, -2.9, .35, 0))): a = abs(math.sin(t * 7 + i)); quieto(q_, x, y, g_, t, i, z=.05, braI=(60 + 24 * a, -16), antI=40, braD=(60 + 24 * a, -16), antD=40, cab=(-10 * (u < 0), 0)); q_.cara(boca=.6, susto=.15, **({} if q_ is E.s else dict(mira=(0, .5 * (u < 0)))))
    luz3(E, (-.4, 0), 1.2); q = su(t / d); E.mira(Vector((me(5.6, 4.8, q), me(-.6, .1, q), me(1.1, 1.4, q))) + temblor(t, .02 * golpe(t, G, .2) * (t > G)), (-.5, -.05, me(1.55, 1.30, q)), 24, me(-4, 2, q))


# ---------- lloran ----------
def p09(E): E.base('cuarto', ('cuarto',), 's')
def m09(E, t, d):
    """De noche te despiertas de golpe, llorando a mares. Te tocas la cara: no sabes por que."""
    R = dolor.olvido.R; r = lambda *p: (R.x + p[0], R.y + p[1], R.z + p[2]); s = E.s; k = en(t, .0, .25); u = en(t, .45, .8); s.en(R.x - 1.75, R.y - 2.45, R.z + .56 + .14 - .75, 0); s.pose(musI=(88, 4), musD=(88, 4), panI=-20, panD=-20, braI=(me(14, 78, u), me(14, -8, u)), antI=me(40, 66, u), braD=(14, 14), antD=40, tor=(me(-50, 2, k), 0), cab=(me(20, 4, k), 12, 4)); s.cara(parp=1 - en(t, .05, .2), susto=.9, pena=1, boca=.5, mira=.3); E.llora('s', en(t, .12, .3), t)
    foco(E.k3, r(-.5, 3.6, 3.2), r(-1.6, -1.2, .6), 170, LUN, .9); foco(E.k4, r(-.6, -1.6, 2.6), r(-1.9, -2.5, 1.2), 70, LUN, .7); q = su(t / d); E.mira(r(me(1.5, .9, q), me(-1.5, -1.9, q), me(1.7, 1.6, q)), r(-1.75, -2.4, me(1.25, 1.32, q)), 26, me(-4, 1, q))
def _lloran(E, t, k=1., gente='bpfs'):
    """La calle de noche, todos fuera llorando."""
    for i, (n, x, y, g) in enumerate((('p', .05, .10, 0), ('b', -.95, -.98, 14), ('f', -.90, 1.06, -14), ('s', -2.1, .55, 0))):
        if n not in gente: continue
        q_ = E.gente[n]; w = math.sin(t * 9 + i * 1.7); quieto(q_, x, y, g, t, i, z=.05, tor=(6 + 3 * w * k, 2 * w), cab=(-10 * k + 4 * w * k, 0, 6 * w * k), braI=(14, 24), braD=(14, 24), antI=40, antD=40); q_.cara(pena=1, susto=.3, boca=(.55 + .3 * w) * k, parp=.35 * k); E.llora(n, k, t + i * .37)
def p10(E): E.base('luna', NOCHE + LANA[:3], 'pbfs')
def m10(E, t, d): _lloran(E, t); luz3(E, (-.3, 0), .85, 1.2, LUN, LUN); q = su(t / d); E.mira((me(5.1, 4.4, q), me(-.5, .1, q), me(1.1, 1.3, q)), (-.3, 0, me(1.35, 1.38, q)), 24, me(3, -1, q))


def p11(E): E.base('luna', NOCHE + LANA[:3] + ('vela',), 'sb')
def m11(E, t, d):
    """Con una vela, le miras de arriba abajo: ni sangre..."""
    s, b = E.s, E.b; k = en(t, .1, .5); w = math.sin(t * 9); quieto(b, -.3, .42, -22, t, 0, z=.05, braI=(8, 96), antI=4, braD=(8, 96), antD=4, cab=(-8, 10)); b.cara(pena=1, susto=.3, boca=.5); E.llora('b', 1, t); s.en(.15, -.80, .05, 62); s.pose(tor=(me(4, 24, k), 0), cab=(me(0, 10, k), me(-20, -44, k)), braI=(66, 10), antI=30, braD=(20, 10), antD=20); s.cara(pena=.9, susto=.3, mira=.5); E.llora('s', .8, t + .3); h = E.mano(s, 'I'); E.enciende(t, 1, h + Vector((0, 0, -.05)), 70); luz3(E, (-.1, 0), .55, 1.1, LUN, LUN); q = su(t / d); E.mira((me(3.6, 3.1, q), me(-.3, .1, q), me(1.1, 1.3, q)), (-.1, -.10, me(1.28, 1.30, q)), 24, me(-3, 2, q))
def p12(E): E.base('luna', NOCHE + LANA[:3], 'pf')
def m12(E, t, d):
    """Se miran el uno al otro, se encogen de hombros. Y siguen llorando."""
    k = en(t, .15, .45) * (1 - en(t, .8, 1.1))
    for i, (n, y, g) in enumerate((('p', -.52, 30), ('f', .52, -30))): q_ = E.gente[n]; quieto(q_, 0, y, g, t, i, z=.05, braI=(me(14, 30, k), me(14, 46, k)), antI=me(20, 74, k), braD=(me(14, 30, k), me(14, 46, k)), antD=me(20, 74, k), cab=(0, 0, 9 * k * (1 - 2 * i))); q_.cara(pena=1, susto=.5, boca=.4); E.llora(n, 1, t + .5 * i)
    luz3(E, (0, 0), .85, 1., LUN, LUN); q = su(t / d); E.mira((me(3.5, 3.0, q), me(.4, .0, q), me(1.3, 1.4, q)), (0, 0, me(1.42, 1.46, q)), 24, me(3, -1, q))


# ---------- puerta a puerta ----------
def p13(E): E.base('luna', NOCHE + ('vela',), 's')
def m13(E, t, d):
    """Corres calle abajo con la vela."""
    s = E.s; a = t * 15; w = math.sin(a); x = -3.4 + 2.2 * t; s.en(x, 0, 0, 0); s.pose(musI=50 * w, musD=-50 * w, panI=-30 - 24 * w, panD=-30 + 24 * w, braI=(70, 16), antI=40, braD=(50 * w, 8), antD=50, tor=(12, 5 * w), cab=(-6, 24 * math.sin(t * 5))); s.cara(pena=1, susto=.5, boca=.5, mira=.6 * math.sin(t * 5)); E.llora('s', 1, t); h = E.mano(s, 'I'); E.enciende(t, 1, h + Vector((.05, 0, -.05)), 80); luz3(E, (x, 0), .7, 1.1, LUN, LUN); q = su(t / d); E.mira(Vector((x + me(3.9, 3.3, q), me(-.6, .2, q), me(1.1, 1.3, q))) + temblor(t, .008), (x, .03, me(1.24, 1.34, q)), 24, me(4, -3, q))
def _llama(E, t, n, pon):
    """Un vecino abre llorando y dice que no con la cabeza. Tu, de espaldas, con la vela."""
    q_ = E.gente[n]; E.abre(1); w = math.sin(t * 15) * en(t, .22, .35); q_.en(-7.25, .5, 0, 0); q_.pose(braI=(10, 12), braD=(10, 12), antI=20, antD=20, cab=(-4, 26 * w), tor=(2, 4 * w)); q_.cara(pena=1, susto=.4, boca=.4); E.llora(n, 1, t); s = E.s; s.en(-5.35, -.72, 0, 150); s.pose(braI=(66, 10), antI=30, braD=(14, 10), antD=20, tor=(6, 0), cab=(0, 6)); s.cara(); h = E.mano(s, 'I'); E.enciende(t, 1, h + Vector((-.05, 0, -.05)), 80); foco(E.k1, (-3.4, 2.4, 3.2), (-7.1, .5, 1.3), 150, LUN, 1.4); foco(E.k2, (-3.4, -2.2, 2.6), (-6.4, .2, 1.3), 80, LUN, 1.6)
def p14(E): E.base('luna', NOCHE + ('vela',), 'sb')
def m14(E, t, d): _llama(E, t, 'b', 0); q = su(t / d); E.mira((me(-3.2, -3.8, q), me(.3, .45, q), me(1.55, 1.5, q)), (-7.0, me(.30, .34, q), 1.32), 24, me(-3, 1, q))
def p15(E): E.base('luna', NOCHE + ('vela', 'ovillo'), 'sp')
def m15(E, t, d): _llama(E, t, 'p', 1); E.p.en(-6.72, .5, 0, 0); E.p.pose(braI=(0, 88), antI=10, braD=(0, 88), antD=10, cab=(-4, 22 * math.sin(t * 15) * en(t, .22, .35))); E.llora('p', 1, t); q = su(t / d); E.mira((me(-3.2, -3.8, q), me(.9, .5, q), me(1.3, 1.45, q)), (-7.0, me(.44, .40, q), 1.28), 24, me(3, -1, q))


# ---------- la ultima casa ----------
def _mesa(E, t, k=1.):
    E.silla(0, D.x - 1.0, D.y - 1.30, 90, D.z); E.silla(1, D.x - 1.0, D.y + 1.30, -90, D.z); E.enciende(t, 1, D + Vector((-1.0, 0, .86)), 46 * k)
    foco(E.k3, q3(-3.2, -.2, 2.4), q3(-1, 0, .9), 110, LUN, 1.); foco(E.k1, q3(2.6, 2.2, 3.4), q3(-1, 0, 1.1), 90 * k, VEL, 1.8); foco(E.k2, q3(2.4, -2.4, 2.4), q3(-1, -.6, 1.1), 50, LUN, 1.8)
def p16(E): E.base('cuarto', ULT, 'v')
def m16(E, t, d):
    """Un viejo a la mesa, dos tazas, dos sillas. Una esta vacia. El tambien llora, sin hacer ruido."""
    _mesa(E, t); v = E.v; k = en(t, d * .55, d * .9); E.sienta(v, 0, t, 0, braI=(46, -12), antI=34, braD=(46, -12), antD=34, tor=(14, 0), cab=(me(16, 2, k), me(-44, -58, k))); v.cara(pena=1, parp=me(.5, .2, k), mira=(0, -.4)); E.llora('v', .8, t); foco(E.k4, q3(1.6, -.2, 1.7), q3(-1.0, -1.2, 1.25), 95, VEL, 1.0); q = su(t / (d * .85)); E.mira(q3(me(5.0, 2.3, q), me(.5, -.10, q), me(1.85, 1.5, q)), q3(-1.1, me(-.05, -.78, q), me(1.14, 1.22, q)), 24, me(2, 0, q))
def p17(E): E.base('cuarto', ULT, 'v')
def m17(E, t, d):
    """La otra silla, vacia, con su taza; detras, su retrato en la pared."""
    _mesa(E, t); v = E.v; E.sienta(v, 0, t, 0, braI=(46, -12), antI=34, braD=(46, -12), antD=34, tor=(14, 0), cab=(6, -14)); v.cara(pena=1, parp=.25); E.llora('v', .8, t); foco(E.k4, q3(-.6, 2.0, 3.2), q3(-1.6, 1.4, 1.2), 46, VEL, .7); q = su(t / d); E.mira(q3(me(1.9, 1.3, q), me(-.9, -.5, q), me(1.75, 1.7, q)), q3(-1.7, me(1.15, 1.25, q), me(1.40, 1.50, q)), 25, me(-3, 1, q))
def p18(E): E.base('cuarto', ULT, 'vs')
def m18(E, t, d):
    """Te sientas en la otra. El viejo levanta la vista."""
    _mesa(E, t, 1.15); v, s = E.v, E.s; k = en(t, .05, .55); u = en(t, .5, 1.); E.sienta(s, 1, t, 1, braI=(me(10, 46, u), -12), antI=me(10, 34, u), braD=(me(10, 46, u), -12), antD=me(10, 34, u), tor=(me(26, 10, k), 0), cab=(me(-4, 4, u), me(20, 34, k))); s.raiz.location.z += .42 * (1 - k); s.raiz.location.y += .35 * (1 - k); s.cara(pena=.9, susto=.2, mira=.3, parp=parpadeo(t, .6)); E.llora('s', .8 * (1 - u), t); E.sienta(v, 0, t, 0, braI=(46, -12), antI=34, braD=(46, -12), antD=34, tor=(me(16, 6, u), 0), cab=(me(14, -4, u), me(-8, -36, u))); v.cara(pena=1, susto=.5 * u, parp=.3 * (1 - u), boca=.2 * u); E.llora('v', .8 * (1 - .9 * u), t); q = su(t / d); E.mira(q3(me(5.2, 4.3, q), me(-.3, .1, q), me(1.7, 1.55, q)), q3(-1.0, 0, me(1.15, 1.20, q)), 24, me(-2, 1, q))


def p19(E): E.base('luna', NOCHE + LANA[:3], 'pbf')
def m19(E, t, d):
    """En la calle, a todos a la vez se les corta el llanto. Se tocan la cara."""
    G = d * .34; k = 1 - en(t, G, G + .30); u = en(t, G + .15, G + .55); _lloran(E, t if k > .02 else t, k, 'pbf')
    for i, n in enumerate('pbf'): q_ = E.gente[n]; q_.cara(pena=me(1, .1, u), susto=.3 + .5 * u * (1 - en(t, G + .6, G + .9)), boca=.5 * k + .5 * en(t, G + .6, G + .9), parp=.35 * k); k > .99 or q_.pose(braI=(14, 24), antI=40, braD=(me(14, 84, u), me(24, -6, u)), antD=me(40, 70, u), cab=(me(-10, -2, u), 0, 6 * u), tor=(me(6, 0, u), 0))
    luz3(E, (-.3, 0), me(.85, 1.15, u), 1.2, LUN, LUN); foco(E.k4, (1.8, 0, .8), (-.2, 0, 1.3), 60 * u, VEL, 1.2); q = su(t / d); E.mira((me(4.6, 3.9, q), me(.5, .0, q), me(1.2, 1.35, q)), (-.2, 0, me(1.38, 1.42, q)), 24, me(-3, 1, q))


def _comida(E, t, d):
    """La casa del viejo, llena: todos alrededor de su mesa."""
    E.silla(0, D.x - 1.0, D.y - 1.30, 90, D.z); E.silla(1, D.x - 1.0, D.y + 1.30, -90, D.z); E.silla(2, D.x - 2.05, D.y - .48, 0, D.z); E.silla(3, D.x - 2.05, D.y + .50, 0, D.z); E.enciende(t, 1, D + Vector((-1.0, 0, .86)), 70); w = math.sin(t * 8)
    for i, (q_, k, g) in enumerate(((E.v, 0, -40), (E.s, 1, 40), (E.b, 2, 4), (E.f, 3, -4))): a = math.sin(t * 9 + i * 1.6); E.sienta(q_, k, t, i, braI=(50 + 10 * a, 4), antI=40, braD=(50 - 10 * a, 4), antD=40, tor=(6 + 5 * a, 0), cab=(-8 + 5 * a, g, 4 * a)); q_.cara(boca=.55 + .3 * a, susto=.15, parp=.35)
    foco(E.k1, q3(2.6, 2.2, 3.4), q3(-1, 0, 1.1), 260, VEL, 1.8); foco(E.k2, q3(2.4, -2.4, 2.6), q3(-1, -.4, 1.1), 170, CAL, 1.8); foco(E.k3, q3(-3.2, 0, 3.6), q3(-1.2, 0, 1.2), 90, VEL, 1.)
COM = ('ultima', 'mesa', 'silla0', 'silla1', 'silla2', 'silla3', 'vela', 'cuadro')
def p20(E): E.base('cuartodia', COM, 'vsbf')
def m20(E, t, d): _comida(E, t, d); q = su(t / d); E.mira(q3(me(3.8, 4.7, q), me(-.5, .0, q), me(1.7, 1.75, q)), q3(-1.1, .0, me(1.15, 1.12, q)), 24, me(3, -1, q))
def p21(E): E.base('cuartodia', COM + ('silla4', 'tiesto'), 'vsbfp')
def m21(E, t, d):
    """Llega el panadero, saluda y, sin mirar, se va a sentar en un tiesto de cactus. Se corta justo antes."""
    _comida(E, t, d); E.grupos['silla4'].location = (0, 0, -400); E.tie.location = D + Vector((.85, -.42, 0)); E.tie.scale = (.62,) * 3; k = en(t, .0, .35); u = en(t, d * .45, d * 1.12); p = E.p; p.en(D.x + .85, D.y + me(1.0, .42, k) - .55 * u, D.z, 84); p.pose(alto=me(0, -1.6, u), musI=(me(0, 66, u), 4), musD=(me(0, 66, u), 4), tor=(me(2, 24, u), 0), braI=(me(150, 50, u), 30), braD=(me(20, 50, u), 20), antI=20, antD=20, cab=(me(0, -20, u), -52)); p.cara(boca=.7, susto=.1, parp=.3)
    q = su(t / d); E.mira(q3(me(5.4, 5.0, q), me(-.5, -.1, q), me(1.3, 1.25, q)), q3(0, me(.10, .02, q), me(1.15, 1.10, q)), 24, me(-3, 1, q))


def _dos(m):
    """Dos pasadas: lo que mira a la camara usa la del fotograma y no la del plano anterior."""
    def f(E, t, d): m(E, t, d); m(E, t, d)
    return f
PLANOS = {'p%02d' % k: (globals()['p%02d' % k], _dos(globals()['m%02d' % k])) for k in range(1, 22)}
