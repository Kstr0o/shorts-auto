# En esta aldea llueve encima de quien miente. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import mentira
from comun import *
import comun

FRASES = ["In this village, it rains on whoever lies.", "And your house is on fire.", "So you run inside, and you lie.", "You say you're not scared. And it pours.", "The fire goes out. But somebody started it.",
          "So you line them up, and you ask. Was it you?", "They all say no. And they all stay dry.", "But your best friend's roof is dripping.", "So you pull him out from under it. And you ask again.",
          "He says it was an accident.", "He says he's sorry.", "Now the whole village is looking at you. Do you forgive him?", "And you say yes."]
PAUSA = [.2, .25, .25, .35, .35, .3, .35, .3, .3, .25, .35, .4, 0]
BLOQUES = [(0, 1), (2, 4), (5, 7), (8, 10), (11, 12)]
ENTRA = [0, (0, 1.10, 0), 1, 2, (2, .72, 0), (3, .82, 0), 4, (4, .69, 0), 5, (5, 1.18, 0), 6, (6, .68, 0), 7, 8, (8, 1.24, 0), 9, 10, 11, (11, 1.42, 0), 12]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .85)
construir = mentira.Aldea
CAL, FRI, NAR, GRI = (255, 226, 190), (190, 214, 255), (255, 150, 70), (150, 172, 206)


def luz3(E, c, k=1., a=CAL, b=FRI, z=2.4):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y = c; foco(E.k1, (x + 3.0, y + 2.4, z + 1.2), (x, y, 1.2), 190 * k, a, 1.6); foco(E.k2, (x + 2.6, y - 2.8, z), (x, y, 1.1), 90 * k, b, 2.); foco(E.k3, (x - 3.0, y + .8, z + 1.8), (x, y, 1.6), 170 * k, b, 1.2)
def quieto(s, x, y, g, t, f=0., **p): r = math.sin(t * 2.2 + f); s.en(x, y, 0, g); d = dict(braI=(8 + 3 * r, 7), braD=(8 - 3 * r, 7), antI=16, antD=16, tor=(2 + 1.5 * r, 0), cab=(3 * r, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def corre(s, f, k=1., **p): s_ = math.sin(f) * k; d = dict(musI=46 * s_, musD=-46 * s_, braI=(-50 * s_ + 14, 6), braD=(50 * s_ + 14, 6), tor=(14, 6 * s_), cab=(0, -6 * s_)); d.update(p); s.pose(**d)
def corro(E, t, x=0., y=0., k=1., quien='nbcd', **p):
    """Vecinos en corro alrededor de alguien, echados hacia atras: a ellos no les cae nada."""
    S = dict(n=(E.n, -.55, 1.55, -70, .4), b=(E.b, -1.75, 1.15, -34, 0), c=(E.c, -1.9, -.75, 22, 2), d=(E.d, -.45, -1.75, 74, 4), p=(E.p, -2.9, .25, -5, 1), a=(E.a, -1.2, 1.7, -50, 3))
    for q in quien: s, a, b, g, f = S[q]; quieto(s, x + a, y + b, g, t, f, tor=(-7 * k, 0), cab=(-2, 0), **p); s.cara(susto=.55 * k, mira=(0, 0), parp=parpadeo(t, .6 + f * .2), boca=.25 * k)


def _panadero(E, t, ant=62, e=1.):
    """Jura que no con la cabeza y una mano; en la otra, a la espalda, la hogaza."""
    p = E.p; n = math.sin(t * 13); p.en(0, 0, 0, 0); p.pose(cab=(6, 20 * n), tor=(5, 5 * n), braI=(62 + 8 * math.sin(t * 9), 20), antI=44, braD=(-34, -16), antD=ant, musI=3 * n, musD=-3 * n); p.cara(susto=.8, pena=1, parp=.25 + .75 * parpadeo(t, .5, 1.1), boca=.4 + .4 * abs(math.sin(t * 11)))
    E.pan.location = (0, 0, -.02 - .16 * (e - 1)); E.pan.rotation_euler = (rad(90), 0, rad(20)); E.pan.scale = (e,) * 3; E.nube('nub1', (0, 0), 3.25 + .03 * math.sin(t * 5), 1.); E.moja((.05, 0), 1.); E.l1.en(t + 3, (0, 0), .92, 3.4, 1., 0, 2.12); E.chorrea(p, t + 2)
MAL = ('mundo', 'casa', 'nub1', 'charco')
def p01(E): E.base('dia', MAL + ('nubes', 'pan'), 'pnbcd')
def _senala(E, t, k=1.):
    """Los secos lo senalan con el brazo recto."""
    for s, x, y, g, f in ((E.n, -.30, 1.42, -82, .4), (E.b, -1.45, 1.10, -38, 0), (E.c, -1.35, -1.05, 40, 2), (E.d, -.15, -1.62, 80, 4)):
        w = 3 * math.sin(t * 9 + f); quieto(s, x, y, g, t, f, tor=(-3, 0), cab=(-2, 0), braD=(84 + w, -4), antD=3, braI=(10, 8)); s.cara(enfado=.9, boca=.35 + .3 * abs(math.sin(t * 9 + f)), parp=parpadeo(t, .6 + f * .2))
def m01(E, t, d):
    """Un solo hombre bajo un chaparron, con sol en toda la calle: niega con la cabeza y todos se apartan."""
    _panadero(E, t, 98, 1.1); bpy.context.view_layer.update(); M = E.pan.matrix_world.copy(); _panadero(E, t); bpy.context.view_layer.update(); M.translation = (-.30, -.47, .98 + .02 * math.sin(t * 13)); E.pan.matrix_world = M; _senala(E, t); E.l1.en(t + 3, (0, 0), .80, 3.1, 1., 0, 2.12); luz3(E, (.3, 0), 1.9, CAL, CAL); foco(E.k4, (3.4, -1.2, 2.6), (0, 0, 1.6), 150, CAL, 1.); q = su(t / d); E.mira(Vector((me(3.9, 3.3, q), me(-.9, -.6, q), me(1.35, 1.45, q))) + temblor(t, .012), (-.1, 0, me(1.72, 1.80, q)), 25, me(-3, 0, q))


def p02(E): E.base('dia', MAL + ('pan',), 'pnbcd')
def m02(E, t, d):
    """Por detras: la hogaza que esconde a la espalda, chorreando, y el nino que la senala."""
    _panadero(E, t + 1.3, 98, 1.25); [(quieto(q, x, y, g, t, f, tor=(-5, 0), braI=(b, 10)), q.cara(susto=.8, enfado=.2, boca=.3)) for q, x, y, g, f, b in ((E.b, 1.75, .75, 203, 0, 14), (E.c, 1.95, -.55, 164, 2, 70), (E.d, 2.9, .2, 184, 4, 10))]; s = sal((t - .15) / .16); E.n.en(-.95, .95, 0, -55); E.n.pose(braD=(me(20, 88, s), 6), antD=4, braI=(10, 8), tor=(4, 0), cab=(0, 0)); E.n.cara(susto=.7, boca=.8, enfado=.3)
    foco(E.k1, (-2.6, -1.6, 2.4), (0, 0, 1.0), 200, CAL, 1.2); foco(E.k2, (-2.4, 1.8, 1.4), (0, 0, 1.), 90, FRI, 1.6); q = su(t / d); E.mira(Vector((me(-2.9, -2.2, q), me(-1.75, -1.45, q), me(1.45, 1.3, q))) + temblor(t, .01), (.05, me(-.06, -.24, q), me(1.05, 1.0, q)), 28, me(5, 0, q))


def _arde(E, t, k=1.): E.f1.en(t, k); E.hu.en(E.cam, t + 9, (-11, 0, 5.6), (2.6, 2.), 2.2, 2.6, k); E.ascuas(t, (-10.5, 0, 3), 3., 5., k); f = llama(t); bombilla(E.b1, (-6.4, -1.8, 2.4), 420 * f * k, NAR); bombilla(E.b2, (-6.4, 2., 2.2), 420 * llama(t, 2) * k, NAR); bombilla(E.b3, (-10.5, 0, 7.8), 900 * f * k, NAR); bombilla(E.b4, (-10, 0, 1.4), 260 * f * k, NAR)
def p03(E): E.base('dia', ('mundo', 'casa', 'nubes'), 'sabcp')
def m03(E, t, d):
    """Tu casa en llamas de arriba abajo; te llevas las manos a la cabeza."""
    s = E.s; _arde(E, t); k = en(t, .0, .3); s.en(-1.6, -.30, 0, 180); s.pose(braI=(me(40, 128, k), 40), braD=(me(40, 128, k), 40), antI=me(20, 96, k), antD=me(20, 96, k), tor=(-6, 0), cab=(-10 + 3 * math.sin(t * 14), 5 * math.sin(t * 9)), musI=6, musD=-6)
    quieto(E.a, -2.6, 2.0, 170, t, 0, braI=(60, 10)); quieto(E.b, -3.6, -2.3, 195, t, 2, braD=(120, 14)); quieto(E.c, -.6, 2.7, 175, t, 3); quieto(E.p, -.2, -2.7, 190, t, 1)
    foco(E.k1, (1.6, -2.6, 3.), (-1.6, -.3, 1.4), 160, FRI, 2.); q = su(t / d); E.mira(Vector((me(2.6, 1.5, q), me(-1.5, -1.1, q), me(1.05, 1.25, q))) + temblor(t, .02), (-7.5, .1, me(2.7, 2.9, q)), me(23, 25, q), me(-3, 1, q))


def _dentro(E, t, k=1., sin=(), hueco=1.):
    """Luz del incendio visto desde dentro."""
    m = np.full(len(E.f2.L), float(k)); m[list(sin)] = 0; E.f2.en(t, m); E.f1.en(t, np.array([k * (hueco if -13 < x < -9 and abs(y - .5) < 2.5 else 1) for x, y, *_ in E.f1.L])); E.ascuas(t, (-11, 0, .2), 2., 4., k); [bombilla(b, p, e * llama(t, i) * (.12 + .88 * k), NAR) for i, (b, p, e) in enumerate(((E.b1, (-12.3, 1.3, 1.2), 150), (E.b2, (-12.3, -1.6, 1.2), 150), (E.b3, (-9.4, 2., 1.0), 90), (E.b4, (-9.4, -2., 1.0), 90)))]
def p04(E): E.base('dia', ('mundo', 'casa'), 's')
def m04(E, t, d):
    """Desde dentro: entra corriendo por la puerta entre las llamas, con el brazo delante de la cara."""
    s = E.s; q = t / d; x = me(-5.4, -9.7, sal(t / (d * .85))); s.en(x, .02, .05 * abs(math.sin(t * 16)), 180); corre(s, t * 17, 1 - .7 * en(t, d * .6, d), braD=(108 + 8 * math.sin(t * 9), -34), antD=60, cab=(16, 0), tor=(18, 0)); s.cara(susto=.5, pena=.8, parp=.4, enfado=.4)
    _dentro(E, t, 1, (1, 2, 3, 9, 10)); foco(E.k1, (-12.4, -1.4, 2.4), (-10, 0, 1.3), 90, NAR, 1.); foco(E.k3, (-7.6, .3, 2.6), (-10, 0, 1.2), 120, FRI, 1.); E.mira(Vector((me(-11.9, -12.1, q), me(1.15, .95, q), me(.7, .95, q))) + temblor(t, .025), (-9.0, 0, me(1.05, 1.25, q)), me(20, 22, q), me(6, 0, q))


def _valiente(E, t, k=1.):
    """Brazos en jarras y barbilla alta; las rodillas, temblando."""
    s = E.s; w = math.sin(t * 34) * k; s.en(-11, 0, 0, 0); s.pose(braI=(me(10, -14, k), 46 * k), braD=(me(10, -14, k), 46 * k), antI=(82 * k, -70 * k), antD=(82 * k, -70 * k), tor=(-8 * k, 0), cab=(-10 * k, 3 * math.sin(t * 40)), musI=(7 * w, 7), musD=(-7 * w, 7), panI=-6 * abs(w), panD=-6 * abs(w)); return s
def p05(E): E.base('dia', ('mundo', 'casa'), 's')
def m05(E, t, d):
    """'No tengo miedo': saca pecho entre las llamas y le tiembla todo."""
    s = _valiente(E, t, en(t, .02, .3)); s.cara(enfado=.5, pena=.6, susto=.35 * abs(math.sin(t * 3)), boca=.5 * abs(math.sin(t * 9)), mira=.4 * math.sin(t * 5)); _dentro(E, t); foco(E.k1, (-9., 1.6, 2.4), (-11, 0, 1.3), 120, CAL, 1.); foco(E.k2, (-9., -1.8, 1.2), (-11, 0, 1.2), 70, NAR, 1.4)
    q = su(t / d); E.mira(Vector((me(-8.7, -9.1, q), me(-.75, -.5, q), me(.75, 1.1, q))) + temblor(t, .012), (-11, 0, me(1.05, 1.35, q)), me(23, 27, q), me(-5, 0, q))


def p06(E): E.base('dia', ('mundo', 'casa', 'nub1', 'charco'), 's')
def m06(E, t, d):
    """Se cierra una nube en el agujero del tejado y el chaparron aplasta el fuego y a el."""
    G = .28; u = max(0, t - G); s = _valiente(E, t, 1 - .85 * en(u, 0, .25)); k = 1 - en(u, .15, 1.0); s.cara(susto=.6 * en(u, 0, .2) * (1 - en(u, .5, .8)), parp=.7 * en(u, .1, .25), pena=1, boca=.5 * en(u, 0, .2)); s.j['cab'].rotation_euler.y = rad(me(-10, 26, en(u, 0, .18)))
    ambiente(E, 'dia', 'nublado', en(t, 0, .4)); E.nube('nub1', (-11, 0), 5.7, me(.4, 2.3, sal(t / .35))); _dentro(E, t, k, hueco=0.); E.moja((-11, 0), 1.6 * en(u, .1, .6)); E.va.en(E.cam, t, (-12.5, 0, .3), (.6, 2.2), 1.7, 1.2, .55 * en(u, .1, .5))
    if u > 0: E.l2.en(t + 2, (-11, 0), 1.45, 5.8, en(u, 0, .12), 0, 2.02); E.chorrea(s, t)
    foco(E.k1, (-9., 1.6, 2.6), (-11, 0, 1.3), 110, FRI, 1.); foco(E.k3, (-12.4, .4, 5.4), (-11, 0, 1), 300 * en(u, 0, .3), FRI, 1.6); q = su(t / d); E.mira(Vector((me(-8.5, -8.15, q), me(-.6, -.8, q), me(.55, .75, q))) + temblor(t, .012 + .05 * golpe(t, G)), (-11.1, 0, me(1.9, 1.35, en(t, G, G + .5))), 20, me(4, -2, q))


def p07(E): E.base('dia', ('mundo', 'ruina', 'nubes', 'charco'), 'sabc')
def m07(E, t, d):
    """Apagada: tu casa es un esqueleto negro que humea. Sales chorreando y tu mejor amigo te pasa el brazo por el hombro."""
    s, a = E.s, E.a; q = su(t / d); s.en(-3.4, -.32, 0, 6); s.pose(braI=(8, 6), braD=(8, 6), antI=14, antD=14, tor=(10, 0), cab=(24, 4 * math.sin(t * 3))); s.cara(pena=1, parp=.35 + .65 * parpadeo(t, .7)); h = sal((t - .08) / .3); a.en(-3.52, .66, 0, -6); a.pose(braD=(me(20, 78, h), me(10, 34, h), 0), antD=me(10, 20, h), braI=(10, 6), antI=14, tor=(4, -10 * h), cab=(12, -26 * h)); a.cara(pena=.8, parp=parpadeo(t, .4))
    E.hu.en(E.cam, t + 9, (-11, 0, 2.6), (2.4, 2.), 1.9, 2.1, .8); E.moja((-3.4, -.3), .8); E.chorrea(s, t, .45); quieto(E.b, -5.4, -1.9, 20, t, 2, cab=(16, 0)); quieto(E.c, -5.8, 1.9, -20, t, 3, cab=(16, 0))
    luz3(E, (-3.4, 0), 1.); E.mira(Vector((me(.35, -.15, q), me(-1.35, -1.0, q), me(1.35, 1.45, q))) + temblor(t, .008), (-3.7, .08, me(1.6, 1.55, q)), 25, me(-3, 1, q))


SUELO = (-6.35, -.55)
def p08(E): E.base('dia', ('mundo', 'ruina', 'mechero', 'charco'), 's')
def m08(E, t, d):
    """En la ceniza de la puerta hay un mechero: tu mano lo levanta y te lo acerca a la cara."""
    s = E.s; g = en(t, .22, .42); k = en(t, .5, d * .92); s.en(SUELO[0] - .62, SUELO[1] + .10, 0, -10); s.pose(alto=-5.8, musI=80, panI=-94, musD=-10, panD=-80, tor=(me(44, 20, k), 0), cab=(me(10, 16, k), 0), braD=(me(me(14, 46, en(t, 0, .28)), 58, max(g * .2, k)), -8), antD=me(4, 40, k), braI=(30, 8), antI=30); s.cara(susto=.8 * en(t, .3, .6), pena=.4, enfado=.6 * k)
    E.deja((SUELO[0], SUELO[1], .05), (90, 0, 30)); u = en(t, .26, .46)
    if u > 0:
        bpy.context.view_layer.update(); A = E.mec.matrix_world.copy(); E.da(s, 'D', (50 * k, 60, 90), (.05, .03, -.02)); bpy.context.view_layer.update(); B = E.mec.matrix_world.copy()
        if u < 1: E.mec.parent = None; E.mec.matrix_world = A.lerp(B, u)
    E.moja(SUELO, .5); E.hu.en(E.cam, t + 9, (-10.5, 0, 1.), (2., 2.), 1.6, 1.2, .4); foco(E.k1, (SUELO[0] + 1.6, SUELO[1] - 1.6, 2.2), (*SUELO, .5), 120, CAL, 1.); foco(E.k2, (SUELO[0] + 1.6, SUELO[1] + 1.6, 1.2), (*SUELO, .5), 50, FRI, 1.4)
    q = su(t / d); E.mira(Vector((SUELO[0] + me(1.35, 1.7, q), SUELO[1] - me(.75, .6, q), me(.42, 1.0, k))) + temblor(t, .006), (SUELO[0] - me(.02, .30, k), SUELO[1], me(.10, .98, k)), me(27, 30, q), me(-6, 0, q))


FILA = (('d', -4.2), ('n', -3.05), ('p', -1.9), ('b', -.6), ('c', .7))
def fila(E, t, no=0., susto=.3, **p):
    """Los vecinos en fila, de espaldas a su acera, mirando hacia ti; tu amigo, el ultimo, bajo su porche."""
    for i, (q, x) in enumerate(FILA): s = getattr(E, q); n = math.sin(t * 13 - i * .9) * no * en(t, i * .10, i * .10 + .12); quieto(s, x, 1.5, -90, t, i * 1.3, cab=(0, 24 * n), tor=(2, 4 * n), braI=(me(8, 52, no), 14), antI=me(16, 50, no), **p); s.cara(susto=susto, pena=.5, parp=parpadeo(t, .4 + i * .23), boca=.5 * no * abs(math.sin(t * 9 + i)))
def _amigo(E, t, k=1.): a = E.a; quieto(a, 4., 3.9, -90, t, 5, braI=(24, -8), braD=(24, -8), antI=66, antD=66, cab=(4, 10 * math.sin(t * 2.3)), tor=(3, 0)); a.cara(susto=.35 * k, pena=.9, mira=(.8 * math.sin(t * 3.1), 0), parp=parpadeo(t, .35, .55, 1.1), boca=.2)
def p09(E): E.base('dia', ('mundo', 'casa', 'mechero'), 'sanpbcd'); E.grupos['casa'].hide_render = True; E.grupos['ruina'].hide_render = False
def m09(E, t, d):
    """Pasas revista a la fila con el mechero en alto."""
    s = E.s; q = t / d; x = me(-3.9, -.9, q); s.en(x, -.12, 0, 0); anda(s, t * 9, .9, braI=(86, 14), antI=18, tor=(4, 22), cab=(0, 34)); s.cara(enfado=.9); E.da(s, 'I', (0, 60, 90), (.05, 0, 0)); fila(E, t, 0, .45); _amigo(E, t)
    luz3(E, (x + .6, .6), 1.1); E.mira(Vector((x + me(3.2, 2.8, q), me(-2.2, -2.0, q), me(1.3, 1.45, q))) + temblor(t, .012), (x + .1, .55, 1.25), 21, me(-4, 2, q))


def p10(E): p09(E)
def m10(E, t, d):
    """'Has sido tu?': le planta el mechero en la cara al panadero."""
    s = E.s; k = sal((t - .03) / .16); s.en(-1.95, .02, 0, 90); s.pose(braD=(me(40, 92, k), -8), antD=me(50, 4, k), braI=(12, 10), antI=20, tor=(14 * k, 0), cab=(4 * k, 0), musI=22 * k, musD=-18 * k); s.cara(enfado=1, boca=.6); E.da(s, 'D', (0, 60, 90), (.05, 0, -.02)); fila(E, t, 0, .8); E.p.pose(tor=(-14 * k, 0), cab=(-6 * k, 6 * math.sin(t * 17)), braI=(60 * k, 26), braD=(60 * k, 26), antI=50, antD=50); E.p.cara(susto=1, pena=1, boca=.4); _amigo(E, t)
    foco(E.k1, (.2, -1.2, 2.8), (-1.9, 1.2, 1.5), 170, CAL, 1.4); foco(E.k2, (-3.9, -.6, 2.), (-1.9, 1.2, 1.5), 90, FRI, 1.6); q = su(t / d); E.mira(Vector((me(-.45, -.60, q), me(-.75, -.62, q), me(1.72, 1.66, q))) + temblor(t, .01 + .05 * golpe(t, .16)), (-1.93, 1.18, me(1.48, 1.52, q)), 27, me(5, -2, q))


def p11(E): p09(E)
def m11(E, t, d):
    """Todos que no, uno detras de otro; al fondo, el amigo tambien."""
    fila(E, t, 1., .4); _amigo(E, t); E.a.j['cab'].rotation_euler.z = rad(22 * math.sin(t * 12)); E.s.en(-9, -2, 0, 30)
    luz3(E, (-1.5, .6), 1.1); q = su(t / d); E.mira(Vector((me(-5.4, -4.6, q), me(-1.5, -1.2, q), me(1.4, 1.45, q))) + temblor(t, .008), (me(-1.6, -1.1, q), 1.4, 1.25), 22, me(4, -1, q))


def p12(E): E.base('dia', ('mundo', 'nubes', 'ruina'), 'snpbcd')
def m12(E, t, d):
    """Pones la mano y miras al cielo: azul, ni una gota."""
    s = E.s; k = en(t, .02, .35); fila(E, t, 0, .2); s.en(-1.6, -.1, 0, -60); s.pose(cab=(-34 * k, 0), tor=(-6 * k, 0), braD=(me(20, 74, k), 14), antD=me(30, 22, k), braI=(6, 6)); s.cara(susto=.3, enfado=.4, parp=.2); [setattr(q.j['cab'].rotation_euler, 'y', rad(-26 * k)) for q in (E.p, E.b, E.n, E.c)]
    foco(E.k1, (0, -2.6, 2.2), (-1.6, -.1, 1.6), 130, CAL, 1.4); foco(E.k2, (-3, -2, .8), (-1.6, 0, 1.4), 70, FRI, 1.6); q = su(t / d); E.mira(Vector((me(-.55, -.75, q), me(-2.0, -1.75, q), me(.55, .45, q))) + temblor(t, .006), (-1.62, .0, me(1.75, 2.0, q)), 23, me(-6, 4, q))


def _techo(E, t, k=1.): E.nube('nub1', (4., 5.0), 8.0, 2.7 * k); E.l2.en(t + 4, (4., 4.6), 1., 7.8, k, 4.3, None, (7.5, 4.5)); E.l3.en(t + 1, (4., 1.93), 1., 3.0, k, 0, None, (8.2, .10), 7.5); E.moja((4., 1.95), 1.5 * k)
def p13(E): E.base('dia', ('mundo', 'nub1', 'charco', 'nubes', 'ruina'), 'sac')
def m13(E, t, d):
    """Tu mejor amigo, seco bajo su porche, detras de una cortina de agua; la camara sube y encima de su tejado hay una nube negra."""
    _techo(E, t); _amigo(E, t); s = E.s; k = en(t, d * .30, d * .85); s.en(2.7, -.55, 0, 62); s.pose(cab=(me(0, -26, k), 0), tor=(-3, 0), braD=(12, 8), antD=20, braI=(10, 8)); c = E.c; quieto(c, .9, .6, 60, t); c.cara(susto=.6)
    foco(E.k1, (6., .4, 2.6), (4, 3.9, 1.4), 170, CAL, 1.4); foco(E.k2, (2., .8, 1.6), (4, 3.9, 1.4), 80, FRI, 1.8); foco(E.k3, (4., 5.4, 2.7), (4, 3.6, 1.6), 60, FRI, 1.); E.mira(Vector((me(4.4, 4.9, k), me(-.7, -6.6, k), me(1.3, 1.9, k))) + temblor(t, .008), (4., 4.2, me(1.5, 5.0, k)), me(25, 21, k), me(-2, 2, k))


def p14(E): E.base('dia', ('mundo', 'nub1', 'charco', 'ruina'), 'sac')
def m14(E, t, d):
    """Lo sacas de un tiron por la muneca a traves de la cortina de agua."""
    s, a = E.s, E.a; G = d * .28; u = en(t, G - .08, G + d * .5); y = me(3.7, .15, u); _techo(E, t); tir = en(t, G * .4, G); s.en(4.05, y - 1.42, 0, 90 - 0); w = t * 15 * (t > G); s.pose(braD=(me(82, 84, u), -8), antD=6, braI=(me(82, 84, u), -8), antI=6, tor=(me(4, -24, tir), 0), cab=(6, 0), musI=30 * math.cos(w) * (u < .98), musD=-30 * math.cos(w) * (u < .98)); s.cara(enfado=1, boca=.4)
    a.en(4.0, y, .06 * abs(math.sin(w * .6)) * (u < .98), -90); a.pose(braI=(me(30, 92, tir), -10), braD=(me(30, 92, tir), -10), antI=8, antD=8, tor=(me(-4, 26, u) * (1 - .6 * en(u, .9, 1)), 0), cab=(-14, 0), musI=-34 * math.cos(w) * (u < .98), musD=34 * math.cos(w) * (u < .98)); a.cara(susto=1, pena=1, boca=.9); quieto(E.c, 1.1, .5, 40, t); E.c.cara(susto=.6)
    foco(E.k1, (6.4, .2, 2.8), (4, 1.6, 1.3), 190, CAL, 1.5); foco(E.k2, (2., -.8, 1.8), (4, 1.6, 1.3), 90, FRI, 1.8); q = su(t / d); E.mira(Vector((me(7.6, 7.2, q), me(1.1, -.9, q), me(1.15, 1.2, q))) + temblor(t, .012 + .05 * golpe(t, G)), (4., me(2.7, -.55, su(u)), 1.12), 21, me(4, -2, q))


SOL = (2.6, -.1)      # donde lo interrogas, en mitad de la calle
def _duo(E, t, juro=0.):
    """Cara a cara: tu a la izquierda con el mechero, el amigo a la derecha."""
    s, a = E.s, E.a; s.en(SOL[0] - .62, SOL[1], 0, 0); s.pose(braD=(76, -20), antD=36, braI=(10, 8), antI=20, tor=(8, 0), cab=(2, 0)); s.cara(enfado=.9); E.da(s, 'D', (0, 60, 90), (.05, 0, -.02)); a.en(SOL[0] + .62, SOL[1], 0, 180); w = math.sin(t * 10); a.pose(braI=(me(16, 66, juro), 22), braD=(me(16, 66, juro), 22), antI=me(20, 44 + 8 * w, juro), antD=me(20, 44 - 8 * w, juro), tor=(-5, 0), cab=(-4, 5 * math.sin(t * 6))); a.cara(susto=.6, pena=1, boca=.35 * juro * abs(math.sin(t * 9)))
def p15(E): E.base('dia', ('mundo', 'mechero', 'ruina'), 'sabcp')
def m15(E, t, d):
    """Otra vez la pregunta, nariz con nariz; todavia no llueve."""
    _duo(E, t); quieto(E.b, 1.8, 2.3, -70, t, 1); quieto(E.c, 3.3, 2.5, -95, t, 2); quieto(E.p, .4, 2.1, -50, t, 3); [q.cara(susto=.5) for q in (E.b, E.c, E.p)]; foco(E.k1, (3.4, -2.6, 3.), (*SOL, 1.4), 170, CAL, 1.4); foco(E.k2, (1.2, -2.6, 1.8), (*SOL, 1.4), 80, FRI, 1.6); q = su(t / d); E.mira(Vector((SOL[0] + me(-.2, .15, q), SOL[1] - me(3.7, 3.1, q), me(1.45, 1.55, q))) + temblor(t, .008), (SOL[0] + .06, SOL[1], 1.42), 27, me(-4, 2, q))


def p16(E): E.base('dia', ('mundo', 'nub1', 'ruina'), 'asbc')
def m16(E, t, d):
    """'Fue un accidente': se le hace sombra en la cara y le cae la primera gota en la nariz."""
    _duo(E, t, 1); a = E.a; G = d * .55; k = en(t, d * .15, d * .6); E.nube('nub1', (SOL[0] + .62, SOL[1]), 3.3, sal((t - d * .10) / .4)); g = golpe(t, G, .3); a.cara(susto=.5 + .5 * en(t, G, G + .08), pena=1, boca=.5 * (t < G) * abs(math.sin(t * 9)) + .2, parp=.8 * (G < t < G + .09)); a.j['cab'].rotation_euler.y = rad(me(-4, -20, en(t, G + .08, G + .35)))
    bpy.context.view_layer.update(); na = a.j['cab'].matrix_world @ Vector((6.6 * Q_, 0, 1.4 * Q_)); P = np.full((26, 3), -700.); T = np.zeros((26, 3)); u = t - G
    if u < 0: P[0] = na + Vector((0, 0, 9 * -u)); T[0] = (.05, .05, .11)
    else: r = E.gr; m = 14; w = 6.2832 * r[:m, 0]; P[:m] = np.stack([na.x + np.cos(w) * .5 * u, na.y + np.sin(w) * .5 * u, na.z + (.6 + r[:m, 1]) * u - 5 * u * u], 1); T[:m] = .034 * max(0, 1 - u / .45)
    E.gota.pon(P, T); quieto(E.b, 1.8, 2.3, -70, t, 1); quieto(E.c, 4.6, 2.4, -120, t, 2); x, y = SOL[0] + .62, SOL[1]; foco(E.k1, (x - 2.4, y - 1.8, 2.8), (x, y, 1.6), 170 * (1 - .62 * k), CAL, 1.2); foco(E.k2, (x - 2., y + 2., 1.6), (x, y, 1.6), 80, GRI, 1.6); foco(E.k3, (x + 2.4, y - .6, 3.), (x, y, 1.8), 150, FRI, 1.)
    q = su(t / d); E.mira(Vector((x - me(1.45, 1.2, q), y - me(1.45, 1.2, q), me(1.62, 1.58, q))) + temblor(t, .006), (x - .05, y, me(1.72, 1.80, q)), 30, me(4, 0, q))
Q_ = 1 / 16


def p17(E): E.base('dia', ('mundo', 'nub1', 'charco', 'ruina'), 'asbcp')
def m17(E, t, d):
    """'Lo siento': se le viene encima el diluvio y lo dobla; tu das un paso atras, seco."""
    s, a = E.s, E.a; _duo(E, t, 1); x, y = SOL[0] + .62, SOL[1]; G = d * .22; k = en(t, G, G + .12); a.pose(tor=(me(-5, 22, k), 0), cab=(me(-4, 20, k), 6 * math.sin(t * 8)), braI=(me(66, 52, k), 26), braD=(me(66, 52, k), 26), antI=60, antD=60, musI=(10 * k, 5), musD=(-6 * k, 5), alto=-.8 * k); a.cara(parp=.7 * k, pena=1, boca=.5 * abs(math.sin(t * 9)))
    b = en(t, G, G + .3); s.en(SOL[0] - .62 - .65 * b, y, 0, 0); s.pose(tor=(8 - 16 * b, 0), cab=(0, 0), braI=(10 + 40 * b, 20), braD=(76 - 20 * b, -10), antD=36, musI=-20 * b * (1 - en(t, G + .3, G + .5)), musD=14 * b); s.cara(susto=.6 * b, enfado=.8 * (1 - b)); ambiente(E, 'dia', 'nublado', .35 * k); E.nube('nub1', (x, y), 3.35, 1. + .45 * k); E.l1.en(t + 3, (x, y), 1.05, 3.4, max(.12, k), 0, 2.05); E.l2.en(t + 5, (x, y), 1.0, 3.4, k, 0, 2.05); E.moja((x, y), 1.15 * k); E.chorrea(a, t + 2)
    quieto(E.b, 1.6, 2.2, -66, t, 1, tor=(-8, 0)); quieto(E.c, 4.6, 2.3, -120, t, 2, tor=(-8, 0)); quieto(E.p, .1, 1.7, -40, t, 3); [q.cara(susto=.8, boca=.3) for q in (E.b, E.c, E.p)]
    foco(E.k1, (x - .6, y - 3., 3.), (x, y, 1.3), 180, CAL, 1.4); foco(E.k2, (x - 2.6, y - 2.2, 1.6), (x - .6, y, 1.3), 80, FRI, 1.6); foco(E.k3, (x + 2.2, y + 1.8, 3.4), (x, y, 1.4), 220, FRI, 1.); q = su(t / d); E.mira(Vector((SOL[0] + me(-.1, .25, q), y - me(3.5, 3.2, q), me(1.15, 1.25, q))) + temblor(t, .012 + .05 * golpe(t, G)), (SOL[0] + .05, y, me(1.60, 1.64, q)), 20, me(3, -2, q))


def p18(E): E.base('dia', ('mundo', 'nubes', 'ruina'), 'snpbcd')
def m18(E, t, d):
    """Todos giran la cabeza hacia ti a la vez; tu, en medio."""
    P = ((E.n, 1.0, .95, 0), (E.p, 2.1, 1.3, 1), (E.b, 2.5, .1, 2), (E.c, 2.2, -1.2, 3), (E.d, 1.1, -1.35, 4))
    for i, (s, x, y, f) in enumerate(P): g = math.degrees(math.atan2(-y, -x)); k = en(t, .10 + .05 * i, .46 + .05 * i); quieto(s, x, y, me(g + (70 if y > 0 else -70), g, k), t, f, cab=(4, me(30 if y > 0 else -30, 0, k)), tor=(3, 0)); s.cara(enfado=.35 * k, susto=.1, parp=parpadeo(t, .9 + .04 * i))
    s = E.s; q = su(t / d); s.en(0, 0, 0, 0); s.pose(cab=(6, 34 * math.sin(t * 3.4)), tor=(4, 8 * math.sin(t * 3.4)), braI=(10, 8), braD=(10, 8), antI=24, antD=24); luz3(E, (1.4, 0), .5); foco(E.k1, (-.8, 1.8, 3.2), (1.9, 0, 1.4), 200, CAL, 1.6); foco(E.k2, (-.8, -2.4, 2.4), (1.9, 0, 1.4), 120, FRI, 1.8)
    E.mira(Vector((me(-2.0, -1.5, q), me(-1.6, -1.4, q), me(2.3, 2.1, q))) + temblor(t, .008), (1.6, .05, 1.22), 19, me(-3, 1, q))


def p19(E): E.base('dia', ('mundo', 'charco', 'ruina'), 'asbc')
def m19(E, t, d):
    """Tu amigo, empapado, te tiende la mano; tu se la miras."""
    a, s = E.a, E.s; h = sal((t - .1) / .35); c = d * .52; a.en(.95, 0, 0, 180); a.pose(braD=(me(10, 78, h), 2), antD=me(30, 8, h), braI=(10, 6), antI=20, tor=(8, 0), cab=(6, 0)); a.cara(pena=1, susto=.3, parp=parpadeo(t, .6)); E.moja((.95, 0), .9); E.chorrea(a, t + 3); s.en(-.22, .0, 0, 0); k = en(t, c, c + .35); s.pose(cab=(me(20, 4, k), 0), tor=(2, 0), braI=(8, 6), braD=(8, 6), antI=20, antD=20); s.cara(pena=.35, enfado=.55, mira=0, parp=parpadeo(t, c + .5))
    quieto(E.b, -1.75, 1.15, -34, t, 0); quieto(E.c, -1.9, -.75, 22, t, 2); q = su(t / d)
    if t < c: foco(E.k1, (-1.4, -1.7, 2.6), (.95, 0, 1.5), 160, CAL, 1.2); foco(E.k2, (-1.2, 1.7, 1.6), (.95, 0, 1.5), 80, FRI, 1.6); E.mira((me(-.75, -.65, q), me(-1.75, -1.6, q), me(1.72, 1.68, q)), (.62, .02, me(1.32, 1.36, q)), 27, 3)
    else: foco(E.k1, (2., 1.8, 2.8), (-.2, 0, 1.6), 150, CAL, 1.2); foco(E.k2, (2., -1.8, 1.8), (-.2, 0, 1.6), 80, FRI, 1.6); a.ver(False); E.gota.nada(); E.mira((me(2.0, 1.45, (t - c) / (d - c)), -.32, 1.66), (-.22, 0, 1.68), 34, -2)


def p20(E): E.base('dia', ('mundo', 'ruina', 'nub1', 'charco', 'nubes'), 'snbcd')
def m20(E, t, d):
    """El mismo encuadre del principio: dices que si, se te hace una nube encima y empieza a llover."""
    s = E.s; G = d * .34; k = en(t, .02, .22) - en(t, .22, .42); u = max(0, t - G); s.en(0, 0, 0, 0); s.pose(cab=(26 * k - 24 * en(u, .1, .4) * (1 - en(u, .6, .9)), 0), tor=(3, 0), braI=(8, 6), braD=(8, 6), antI=18, antD=18); s.cara(pena=.7, susto=.7 * en(u, .1, .4), boca=.6 * k, mira=0, parp=parpadeo(t, .3)); E.nube('nub1', (0, 0), 3.25 + .03 * math.sin(t * 5), sal(t / (d * .4)))
    corro(E, t, k=en(u, .0, .5)); w = en(u, 0, d - G); E.l1.en(t + 3, (0, 0), .92, 3.4, w ** .6, 0, 2.02) if u > 0 else None; E.moja((.05, 0), w); E.chorrea(s, t, w); luz3(E, (0, 0), 1.); E.mira(Vector((4.7, -1.5, 1.0)) + temblor(t, .012), (-.1, 0, 1.62), 25, -3)


PLANOS = {'p%02d' % k: (globals()['p%02d' % k], globals()['m%02d' % k]) for k in range(1, 21)}
