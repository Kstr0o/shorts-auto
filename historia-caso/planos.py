# El caso del aldeano. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import caso
from comun import *
import comun
from bichos import tinte, muere

FRASES = ["One of these three killed this villager.", "And all three can prove they didn't.", "Try to solve it before the detective does.", "The skeleton has the bow.", "But skeletons don't hunt villagers.",
          "If it was the creeper, there'd be no road.", "No houses.", "No village.", "So, the zombie.", "The only one here who hunts villagers.", "But on Hard, when a zombie kills a villager, he gets back up.", "Green.",
          "Three suspects. Three perfect alibis.", "Then the detective looks at the body again.", "And that's the problem.", "There's a body.", "Nothing in Minecraft leaves a body.", "You die, you go poof.", "So he's not dead.", "He's asleep.",
          "In the middle of the road.", "Because somebody stole his bed.", "So what's that in your hotbar?"]
PAUSA = [.2, .3, .45, .2, .4, .35, .4, 1.15, .3, .4, .3, .55, .4, .45, .3, .6, .25, .55, .5, .9, .2, .7, 0]
BLOQUES = [(0, 2), (3, 7), (8, 11), (12, 15), (16, 19), (20, 22)]
ENTRA = [0, 1, 2, 3, 4, 5, (5, -.36), 8, 9, 10, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, 2.2)
construir = caso.Caso
AZUL, CAL = (150, 184, 255), (255, 206, 160)


def de(E, n, k, fin=False): return E.T[k][1 if fin else 0] - E.ini[n]        # segundo del plano n en que empieza (o acaba) la frase k
def ojo(E, k=1., **p):
    """El detective se lleva el catalejo al ojo derecho."""
    d = dict(braD=(me(24, 118, k), me(4, -9, k), 0), antD=(me(30, 4, k), 0, 0), braI=(16, 6), antI=(20, 0), cab=(0, 0, 0)); d.update(p); E.h.pose(**d); E.cata.hide_render = k > .85; E.cato.hide_render = k <= .85


def p01(E): E.calle('noche', ('s', 'c', 'z', 'g'))
def m01(E, t, d):
    """Los tres en fila, el cuerpo delante, un rayo, y todos senalan al creeper."""
    s, c, z = E.s, E.c, E.z; E.farolas(t); E.filas(1.0); E.tumbado(1.55, 1.02, 82, t); a = en(t, .30, .50); w = math.sin(t * 14) * en(t, .5, .6); E.rayo(max(1. * (t < .10), golpe(t, .10, .22), .7 * golpe(t, 1.45, .25)))
    s.pose(braI=(me(10, 88, a), me(4, -74, a)), cab=(4, 40 * a), braD=(10, 4)); s.cara(susto=.4, enfado=.3); z.pose(braD=(me(88, 88, a), me(-4, -76, a)), braI=(88 - 70 * a, 0), cab=(4, -40 * a)); z.cara(susto=.4, enfado=.3); c.pose(cab=(6, 34 * w)); c.cara(pena=a)
    foco(E.k1, (3.9, -1.9, 3.4), (.6, 0, .9), 200, CAL, 1.6); foco(E.k2, (-3.4, 1.6, 3.6), (0, 0, 1.4), 420, AZUL, 1.6); q = t / d; E.mira(Vector((me(5.35, 4.95, q), 0, me(2.0, 1.92, q))) + temblor(t, .05 * golpe(t, .0, .3)), (.1, 0, me(1.04, 1.07, q)), 21, me(-3, 0, q)); E.astro(E.luna, 172, 27); E.luna.scale = (1.4,) * 3


def p02(E): E.calle('noche', ('s', 'c', 'z'))
def m02(E, t, d):
    """Pasada por las tres caras: yo no."""
    s, c, z = E.s, E.c, E.z; E.farolas(t); E.filas(); q = su(t / d); w = math.sin(t * 15) * 22; f = lambda a: max(0, 1 - abs(q - a) * 3.2)
    s.lleva(''); s.pose(braI=(150, 26), braD=(150, 26), antI=10, antD=10, cab=(2, w * f(.1))); s.cara(susto=.6, pena=.8); c.pose(cab=(4, w * 1.2 * f(.5))); c.cara(pena=1); z.pose(braI=(150, 24), braD=(150, 24), antI=8, antD=8, cab=(2, w * f(.9))); z.cara(susto=.6, pena=.8)
    y = me(-1.25, 1.25, q); foco(E.k1, (2.6, y - 1., 2.6), (0, y, 1.5), 90, CAL, 1.1); foco(E.k2, (-2.6, 1.2, 3.2), (0, 0, 1.6), 320, AZUL, 1.4); E.mira((2.05, y, 1.50), (0, y * .92, 1.60 - .28 * f(.5)), 24, 5 * math.cos(q * math.pi)); E.astro(E.luna, 190, 24)


def p03(E): E.calle('noche', ('h',))
def m03(E, t, d):
    """Llega el detective y se lleva el catalejo al ojo."""
    h = E.h; E.farolas(t, .8); fin = d * .55; x = me(6.9, 4.55, min(1, t / fin)); a = 1 - en(t, fin - .1, fin); h.en(x, .15, 0, 180); k = en(t, fin, fin + .30); w = math.sin(t * 10) * a
    ojo(E, k, musI=30 * w, musD=-30 * w, cab=(-2, 0, 6 * en(t, fin + .4, fin + .8))); h.cara(enfado=.5, parp=.35 * (1 - k)); E.rayo(.8 * golpe(t, fin + .32, .25))
    foco(E.k1, (2.6, -1.9, 2.5), (4.55, .15, 1.5), 110, CAL, 1.1); foco(E.k2, (8.4, 1.8, 3.6), (4.6, .1, 1.5), 520, AZUL, 1.4); q = t / d; E.mira((me(2.25, 2.55, q), me(-.75, -1.15, q), me(.80, 1.10, q)), (me(4.6, 4.45, q), .16, me(1.35, 1.5, q)), 20, me(6, -2, q)); E.astro(E.luna, -14, 23); E.luna.scale = (1.7,) * 3


def p04(E): E.calle('noche', ('s',))
def m04(E, t, d):
    """Contrapicado: tensa el arco hacia nosotros."""
    s = E.s; E.farolas(t); k = en(t, .1, .55); s.en(0, 0, 0, 0); s.lleva('tenso' if t > .30 else 'arco'); s.pose(tor=(0, 0), braI=(88, 6), antI=0, braD=(me(30, 76, k), 34 * k, 10), antD=(me(10, 92, k), 0, 26), cab=(4, 0, 5), musI=(20, 4), panI=(-14, 0), musD=(-22, 6), panD=(-16, 0), alto=-.9); s.cara(enfado=1.)
    foco(E.k1, (1.9, -2.2, 2.), (0, 0, 1.5), 110, CAL, 1.); foco(E.k2, (-2.6, 1.6, 3.2), (0, 0, 1.5), 380, AZUL, 1.4); q = t / d; E.mira((me(2.5, 2.1, q), me(-.55, -.42, q), .72), (0, .05, 1.38), 20, me(-9, -5, q)); E.astro(E.luna, 168, 34)


def p05(E): E.calle('noche', ('s', 'v'))
def m05(E, t, d):
    """Un aldeano se le cruza; el esqueleto baja el arco y le deja pasar."""
    s, v = E.s, E.v; E.farolas(t); a = en(t, .15, .50); s.en(-1.35, .9 - .0 * a, 0, -90 + 24 * a); s.lleva('tenso' if t < .28 else 'arco'); s.pose(tor=(10 * a, 0), braI=(me(88, 22, a), 6), braD=(me(70, 118, a), me(30, 26, a)), antD=(me(90, 30, a), 0, 20 * (1 - a)), cab=(me(4, 16, en(t, .6, .9)) - 12 * en(t, 1.0, 1.25), 26 * a), musI=6, musD=-6); s.cara(pena=.5 * a, enfado=1 - a, parp=.4 * a)
    x = me(-3.6, 2.4, t / d); v.en(x, -.75, 0, 0); anda(v, t * 9.5, .8, cab=(0, 34 * (1 - en(t, .8, 1.3)), 0)); v.cara(parp=.12); foco(E.k1, (1.2, -3.4, 2.6), (-1, 0, 1.2), 170, CAL, 1.4); foco(E.k2, (-3.4, 2.8, 3.6), (-1.2, .5, 1.4), 330, AZUL, 1.5)
    q = t / d; E.mira((me(.9, 1.3, q), me(-3.1, -3.0, q), 1.25), (me(-1.10, -.80, q), .3, 1.12), 18.5, 2)


def p06(E): E.calle('noche', ('c',))
def m06(E, t, d):
    """El creeper se hincha y parpadea en blanco."""
    c = E.c; E.farolas(t); c.en(0, 0, 0, 0); u = t / d; f = math.sin(t * 26 * (1 + .5 * u)) > 0; tinte(c, (255, 255, 255), .75 if f and t > .12 else 0); e = 1 + .22 * u ** 2 + .02 * math.sin(t * 60); c.raiz.scale = (e * (1 + .10 * u), e * (1 + .10 * u), e * (1 - .03 * u)); c.pose(cab=(-4, 0)); c.cara(enfado=1)
    foco(E.k1, (2.4, -1.8, 2.2), (0, 0, 1.2), 100, CAL, 1.1); foco(E.k2, (-2.6, 1.8, 3.), (0, 0, 1.2), 320, AZUL, 1.4); E.b1.location = (.9, 0, 1.3); E.b1.data.energy = 130 * f * u; E.b1.data.color = (1, 1, 1); E.mira(Vector((me(3.1, 1.75, su(u)), -.1, me(1.05, 1.2, u))) + temblor(t, .05 * u), (0, 0, me(1.0, 1.24, u)), 19, me(-4, 4, u)); E.astro(E.luna, 168, 30)


def p07(E): E.calle('noche', ('c',), ('hoyo', 'trozo0', 'trozo1', 'trozo2', 'puerta')); E.mundo.hide_render = True; [setattr(o, 'hide_render', True) for o in E.mundo.children_recursive]; E.c.raiz.scale = (1, 1, 1)
def m07(E, t, d):
    """Tres explosiones: el camino, las casas y todo lo demas. Queda una puerta, y se cae."""
    B = [.10, de(E, 'p07', 6) + .05, de(E, 'p07', 7) + .05]; E.c.en(0, 0, 0, 0); E.c.ver(t < B[0]); tinte(E.c, (255, 255, 255), .8); kf = [t < b for b in B]; E.farolas(t); [setattr(l.data, 'energy', 0) for j, l in enumerate(E.puntos) if j < 6 and t >= B[0 if j in (0,) else 1 if j < 4 else 2]]; g = [golpe(t, b, .35) for b in B]
    for k in range(3):
        for o in [E.trozo[k]] + list(E.trozo[k].children_recursive): o.hide_render = not kf[k]
        E.saltan[k].ojo = (11.2, -.6, 3.); E.saltan[k].en(t - B[k]); E.nube[k].en(E.cam, t - B[k]); E.bola[k].en(E.cam, t - B[k])
    c = t - B[2] - 1.0; u = max(0, c); a = min(90, 90 * (u / .5) ** 2.2); E.puerta.location = (3.4, 1.1, -1.05); E.puerta.rotation_euler = (0, math.radians(-a), .25); E.puerta.hide_render = t < B[2]
    for o in E.puerta.children_recursive: o.hide_render = t < B[2]
    q = t / d; s = temblor(t, .30 * g[0] + .5 * g[1] + .6 * g[2]); f = en(t, B[2] + .2, B[2] + 1.); foco(E.k2, (-8, 9, 12), (0, 0, 0), 5200, AZUL, 6); foco(E.k1, (9, -4, 4), (2, 0, 0), 700, CAL, 3); E.b7 = E.puntos[6]; E.b7.location = (0, 0, 2.2); E.b7.data.color = lin((255, 150, 70)); E.b7.data.energy = 5200 * max(g[0] * .5, g[1], g[2]); E.b7.data.shadow_soft_size = 1.
    E.mira(Vector((me(11.8, 10.6, q), me(-.9, -.4, q), me(3.4, 2.9, q))) + s, Vector((me(0, 1.6, f), .2, me(1.7, .2, f))) + s, 19, me(3, -2, q)); E.astro(E.luna, 166, 33)


def p08(E): E.calle('noche', ('s', 'c', 'z', 'g'))
def m08(E, t, d):
    """Los otros dos se vuelven hacia el zombi."""
    s, c, z = E.s, E.c, E.z; E.farolas(t); E.filas(1.0); E.tumbado(1.55, 1.02, 82, t); a = [en(t, .08 + .12 * k, .28 + .12 * k) for k in range(2)]; s.en(0, -1.0, 0, 50 * a[0]); s.pose(cab=(4, 30 * a[0]), braI=(14, 5), braD=(14, 5)); s.cara(enfado=a[0]); c.en(-.1, 0, 0, 46 * a[1]); c.pose(cab=(2, 34 * a[1])); c.cara(enfado=a[1])
    b = en(t, .46, .66); z.zombi(t, cab=(2, me(0, -38, b)), braI=(88 - 60 * b, 0), braD=(88 - 60 * b, 0)); z.cara(susto=.9 * b, pena=.8 * b, mira=-1 * b); E.rayo(golpe(t, .46, .3)); foco(E.k1, (3.6, -1.6, 3.), (0, .3, 1.2), 170, CAL, 1.4); foco(E.k2, (-3., 1.8, 3.4), (0, .6, 1.4), 420, AZUL, 1.5)
    q = su(t / d); E.mira((me(4.1, 3.3, q), me(-.5, -.1, q), me(1.75, 1.66, q)), (0, me(.15, .62, q), me(1.25, 1.38, q)), 21, 3); E.astro(E.luna, 186, 26)


def p09(E): E.calle('noche', ('z', 'c', 's'))
def m09(E, t, d):
    """Primer plano del zombi: mira a los lados y traga saliva."""
    z = E.z; E.farolas(t); E.filas(1.05); E.s.pose(cab=(2, 70), braI=(14, 5)); E.s.cara(enfado=1); E.c.pose(cab=(0, 70)); E.c.cara(enfado=1); m = me(-1, 1, en(t, d * .30, d * .42)) * (1 - en(t, d * .70, d * .78)); tr = golpe(t, d * .80, .2); z.pose(braI=(30, 10), braD=(30, 10), antI=80, antD=80, cab=(4 + 5 * tr, 20 * m, 0), tor=(4, 0), alto=-.6 * tr); z.cara(susto=.7, pena=1., mira=m, parp=parpadeo(t, d * .72), boca=.3 * (1 - en(t, d * .72, d * .8)))
    foco(E.k1, (1.7, .2, 2.3), (0, 1.05, 1.65), 46, CAL, .7); foco(E.k2, (-1.8, 2.6, 2.9), (0, 1.05, 1.6), 260, AZUL, 1.2); q = t / d; E.mira((me(1.75, 1.2, su(q)), me(.75, .85, q), me(1.62, 1.70, q)), (0, 1.02, 1.66), 22, me(-4, 2, q)); E.astro(E.luna, 196, 24)


def p10(E): E.calle('noche', ('z', 'v', 'w'))
def m10(E, t, d):
    """El zombi alcanza a un aldeano por la espalda; cae rojo y se levanta verde."""
    z, v, w = E.z, E.v, E.w; E.farolas(t); a = d * .30; le = de(E, 'p10', 11) - .55; g = golpe(t, a, .3); caido = en(t, a, a + .32); arr = en(t, le, le + .40); f = t * 12; k = en(t, 0, a); co = t < a; z.en(me(-2.6, -.35, k), -.34, 0, 6); z.zombi(t * 4, musI=30 * math.sin(f) * co, musD=-30 * math.sin(f) * co, tor=(20 * g, 0), braI=(88 + 40 * golpe(t, a - .12, .25), -4), braD=(88 + 40 * golpe(t, a - .12, .25), -4), cab=(0, me(6, 34, en(t, le + .45, le + .7)))); z.cara(enfado=1 - arr, susto=.25 * arr)
    q = v if t < le else w; v.ver(t < le); w.ver(t >= le); x = me(-1.2, .75, k); q.en(x, .36, .20 * caido * (1 - arr), 0); q.raiz.rotation_euler.y = math.pi / 2 * caido * (1 - arr); tinte(v, (255, 30, 30), .5 * (t >= a) * (1 - en(t, a + .5, a + .8)))
    if q is v: v.pose(braI=(150 + 20 * math.sin(f), 20), braD=(150 - 20 * math.sin(f), 20), musI=-34 * math.sin(f) * co, musD=34 * math.sin(f) * co, cab=(-8, 0)); v.cara(susto=1 - caido, boca=1 - caido, parp=caido)
    else: w.pose(braI=(88 * arr, -4), braD=(88 * arr, -4), cab=(0, me(0, -22, en(t, le + .45, le + .7)), 7 * math.sin(t * 3))); w.cara(susto=.3, parp=1 - en(t, le + .25, le + .35))
    E.cura.s.o.location = (x + .3, .36, 0); E.cura.en(E.cam, t - le + .1); foco(E.k1, (3.4, -2.2, 2.8), (.3, 0, 1.), 170, CAL, 1.3); foco(E.k2, (-2.8, 1.8, 3.4), (0, 0, 1.2), 380, AZUL, 1.4); E.b7 = E.puntos[6]; E.b7.location = (x + .9, -.5, 1.1); E.b7.data.color = lin((120, 255, 70)); E.b7.data.energy = 90 * golpe(t, le, .7)
    k = t / d; E.mira(Vector((me(4.0, 3.75, k), me(-.75, -.45, k), me(1.95, 1.8, k))) + temblor(t, .06 * g), (.1, .05, me(.95, 1.10, k)), 20, me(-3, 2, k)); E.astro(E.luna, 178, 25)


def p11(E): E.calle('noche', ('s', 'c', 'z', 'g', 'h'))
def m11(E, t, d):
    """Los tres tan tranquilos; el detective da vueltas delante."""
    E.cato.hide_render = True; s, c, z, h = E.s, E.c, E.z, E.h; E.farolas(t); E.filas(); E.tumbado(1.62, .98, 84, t); s.pose(braI=(24, 30), antI=(80, 0), braD=(24, 30), antD=(80, 0), cab=(0, 0, 6)); s.lleva(''); s.cara(parp=.45); c.pose(cab=(-4, 0, -6)); c.cara(parp=.5); z.pose(braI=(24, 30), antI=(80, 0), braD=(24, 30), antD=(80, 0), cab=(0, 0, -6)); z.cara(parp=.45)
    x = me(-1.9, 1.5, t / d); h.en(2.75, x, 0, 90); anda(h, t * 8, .8, tor=(12, 0), cab=(16, 0), braD=(30, 0), antD=(100, 0), braI=(-26, -10)); h.cara(enfado=.7, parp=.3); foco(E.k1, (4.2, -1.9, 3.4), (.6, 0, 1.), 200, CAL, 1.6); foco(E.k2, (-3.4, 1.6, 3.6), (0, 0, 1.4), 420, AZUL, 1.6); q = t / d; E.mira((me(5.7, 5.35, q), me(-.35, .1, q), 1.85), (.2, me(-.1, .05, q), 1.02), 21, 0); E.astro(E.luna, 172, 27); E.luna.scale = (1.4,) * 3


def p12(E): E.calle('noche', ('g', 's', 'c', 'z'))
def m12(E, t, d):
    """Por el catalejo: recorre el cuerpo y se para en la cara."""
    E.farolas(t); E.filas(); E.tumbado(1.55, 1.02, 82, t, 1.3); q = su(t / (d * .72)); s = Vector((.012 * math.sin(t * 2.3 + 1), .012 * math.sin(t * 3.1), 0)); p = E.cuerpo(me(.1, 1.72, q)); foco(E.k1, (3.4, -1.9, 3.), (1.5, 0, .3), 120, CAL, 1.2); foco(E.k2, (-1.4, 1.6, 2.6), (1.5, 0, .3), 160, AZUL, 1.2); E.mira(p + Vector((1.25, .75, 1.9)) + s, p + s * 2.5, 34, 8 * (1 - q))


def p13(E): E.calle('noche', ('h',))
def m13(E, t, d):
    """Baja el catalejo; se le abren los ojos."""
    h = E.h; E.farolas(t, .7); a = d * .30; k = 1 - en(t, a, a + .25); h.en(4.4, -.2, 0, 180); ojo(E, k, cab=(me(16, 8, 1 - k), 0)); b = en(t, a + .15, a + .3); h.cara(susto=.95 * b, enfado=.5 * (1 - b)); E.rayo(golpe(t, a + .2, .28)); foco(E.k1, (3., -1.4, 2.3), (4.4, -.2, 1.6), 46, CAL, .7); foco(E.k2, (6.2, 1.2, 3.), (4.4, -.2, 1.6), 300, AZUL, 1.2); q = t / d; E.mira((me(2.75, 3.12, su(q)), me(-.30, -.22, q), me(1.52, 1.62, q)), (4.4, -.2, 1.60), 24, me(4, -2, q)); E.astro(E.luna, -16, 24)


def p14(E): E.calle('noche', ('g', 's', 'c', 'z', 'h'))
def m14(E, t, d):
    """Cenital del cuerpo entre las sombras de todos."""
    E.farolas(t); E.filas(); E.tumbado(1.62, .98, 84, t, 1.2); E.h.en(3.0, .3, 0, 190); ojo(E, 0, cab=(34, 0)); E.h.cara(susto=.6); E.s.pose(cab=(30, 0), braI=(10, 5)); E.c.pose(cab=(26, 0)); E.z.pose(cab=(30, 0), braI=(20, 5), braD=(20, 5)); foco(E.k1, (2.6, -2.6, 3.4), (1.6, 0, .2), 210, CAL, 1.1); foco(E.k2, (-2., 2.4, 3.4), (1.6, 0, .4), 260, AZUL, 1.4); q = sal(t / .5); E.mira((1.5, -.02, me(3.0, 5.2, q) - .15 * t), (1.46, 0, 0), 19, 90 + me(-16, -6, q) - 2 * t)


def p15(E): E.calle('noche', ('g', 'p', 'h'), ('chuleta',))
def m15(E, t, d):
    """Un cerdo se muere al lado: puf. Gary sigue ahi."""
    p = E.p; E.farolas(t); E.tumbado(.55, 1.02, 90, t); a = de(E, 'p15', 17) - .10; b = de(E, 'p15', 17, True) - .42; u = t - a; p.en(2.45, .1, 0, -34); p.ver(t < b); p.pose(cab=(6 * math.sin(t * 6) * (t < a), 0)); h = E.h; h.en(1.75, -1.15, 0, 55); k = en(t, a - .28, a) * (1 - en(t, a + .15, a + .4)); ojo(E, 0, braD=(me(20, 86, k), -10), antD=(me(20, 0, k), 0), tor=(16 * k, 0), cab=(24, 0)); h.cara(parp=.25)
    if t < b: muere(p, u, -90)
    if u < 0: tinte(p)
    v = t - b; [q.s.o.__setattr__('location', (2.5, .1, .1)) for q in E.puf]; E.puf[0].en(E.cam, v); E.puf[1].en(E.cam, v - .03); E.chuleta.location = (2.5, .1, .34 + .25 * max(0, math.sin(min(1, max(0, v) / .35) * math.pi)) + .04 * math.sin(t * 4)); E.chuleta.rotation_euler = (0, 0, t * 2.2)
    for o in E.chuleta.children_recursive: o.hide_render = v < 0
    foco(E.k1, (4.4, -2.2, 2.8), (1.9, .2, .4), 170, CAL, 1.3); foco(E.k2, (-1.6, 2.2, 3.2), (1.6, .3, .6), 320, AZUL, 1.4); q = t / d; E.mira((me(5.2, 4.8, q), me(-.35, -.15, q), me(2.75, 2.6, q)), (1.45, -.02, .52), 22, me(-3, 0, q)); E.astro(E.luna, 175, 22)


def p16(E): E.calle('noche', ('s', 'c', 'z', 'h'))
def m16(E, t, d):
    """Los ojos de Gary: cuatro cabezas se asoman."""
    c = Vector((1.62, .5, .30)); L = ((E.h, -35, 1.10), (E.s, 55, 1.12), (E.z, 145, 1.15), (E.c, 235, 1.08)); E.farolas(t, .7); E.s.lleva('')
    for k, (q, an, r) in enumerate(L):
        a = en(t, .02 + .10 * k, .30 + .10 * k); an = math.radians(an); q.en(c.x + r * math.cos(an), c.y + r * math.sin(an), 0, math.degrees(an) + 180); i = me(4, 40, a); w = 6 * math.sin(t * 5 + k) * a
        if q is E.c: q.pose(tor=(i * .55, 0), cab=(i * .8, 0, w))
        elif q is E.h: ojo(E, 0, tor=(i, 0), cab=(i * .5, 0, w))
        else: q.pose(tor=(i, 0), cab=(i * .5, 0, w), braI=(10, 5), braD=(10, 5))
    E.s.cara(susto=.5); E.z.cara(susto=.5); E.c.cara(pena=.6); E.h.cara(susto=.3); foco(E.k1, (1.62, .5, .12), (1.62, .5, 3), 20, CAL, .8); foco(E.k2, (.2, 2.6, 4.2), (1.6, .5, 1.6), 420, AZUL, 1.2); E.mira(c + Vector((0, 0, 0)), c + Vector((.03, .02, 2)), 12.5, 55 + 5 * t); E.astro(E.luna, 40, 78, 900)


def p17(E): E.calle('noche', ('g',))
def m17(E, t, d):
    """Primer plano: ronca."""
    g = E.g; E.farolas(t); E.tumbado(1.55, 1.02, 82, t, 1.6); b = .5 + .5 * math.sin(t * 5.2 - .6); g.cara(parp=1, boca=.55 * b); g.j['cab'].rotation_euler.y = rad(-3 * b); c = E.cuerpo(1.80, .42); foco(E.k1, c + Vector((1.5, .2, 1.4)), c, 46, CAL, .7); foco(E.k2, c + Vector((-1.3, -.2, 1.6)), c, 110, AZUL, 1.); q = t / d; E.mira(E.cuerpo(.95, me(1.42, 1.34, q)) + Vector((me(.42, .34, q), 0, 0)), c, 25, -8 + 4 * q)


def p18(E): E.calle('noche', ('g', 's', 'c', 'z', 'h'), ('cartel',))
def m18(E, t, d):
    """Desde arriba: dormido en medio del camino, y al lado su casa con la puerta abierta."""
    E.farolas(t); E.tumbado(1.2, .6, 100, t); L = ((E.h, -.35, -.75, 25), (E.s, -.75, .30, -5), (E.z, .15, 1.45, -65), (E.c, 2.35, 1.35, 215))
    for q, x, y, a in L: q.en(x, y, 0, a); q.pose(cab=(30, 0)) if q is not E.h else ojo(E, 0, cab=(30, 0))
    foco(E.k1, (4, -3, 5), (.8, 0, .5), 420, CAL, 2.); bombilla(E.puntos[6], (-.5, 6.2, 1.9), 60); q = su(t / d); E.mira((me(3.6, 3.3, q), me(-2.4, -3.4, q), me(3.4, 4.6, q)), (me(1.1, .2, q), me(0, 1.6, q), .3), 20, me(-6, 0, q))


def p19(E): E.calle('noche', (), ('cartel',))
def m19(E, t, d):
    """La casa: el hueco de la cama y su cartel."""
    E.farolas(t, .6); bombilla(E.puntos[6], (-.55, 7.2, 1.95), 40 * llama(t)); foco(E.k1, (.3, 5.3, 2.5), (-1.5, 7., .2), 30, CAL, .5); q = su(t / d); E.mira((me(.55, .35, q), me(5.35, 5.5, q), me(1.85, 1.70, q)), (me(-1.35, -1.46, q), 7.5, me(.42, .55, q)), 16, me(4, 0, q))


def p20(E): E.calle('noche', ('g', 's', 'c', 'z', 'h'))
def m20(E, t, d):
    """Todos se vuelven hacia nosotros. Hasta Gary."""
    s, c, z, h, g = E.s, E.c, E.z, E.h, E.g; E.farolas(t); a = [en(t, .10 + .09 * k, .34 + .09 * k) for k in range(5)]; s.en(-.75, -1.55, 0, 8); s.lleva('arco'); s.pose(cab=(me(30, 2, a[1]), 0), braI=(14, 5), braD=(14, 5)); s.cara(enfado=a[1]); c.en(-.35, .14, .42 * abs(math.sin(t * 7)) * en(t, .8, 1.), 0); c.pose(cab=(me(26, 0, a[2]), 0)); c.cara(enfado=a[2]); z.en(.35, 1.0, 0, -6); z.pose(cab=(me(30, 2, a[3]), 0), braI=(30, 5), braD=(30, 5)); z.cara(enfado=a[3])
    h.en(.75, -.72, 0, me(40, 4, a[0])); ojo(E, en(t, .5, .85), cab=(me(26, 0, a[0]), 0)); h.cara(enfado=a[0]); u = en(t, .75, 1.0); g.en(1.75, .20, -.55, 0); g.raiz.rotation_euler.y = 0; g.pose(musI=88, musD=88, tor=(me(-70, 14, u), 0), cab=(me(-10, -12, u), 0), braI=(20, 8), braD=(20, 8)); g.cara(parp=me(1, .38, en(t, .95, 1.1)), enfado=u)
    E.rayo(max(golpe(t, .40, .25), .9 * golpe(t, d - 1.0, .3))); foco(E.k1, (4.2, -1.9, 3.2), (.6, 0, 1.), 190, CAL, 1.6); foco(E.k2, (-3.4, 1.6, 3.6), (0, 0, 1.4), 420, AZUL, 1.6); q = t / d; E.mira((me(5.35, 4.95, q), 0, me(2.0, 1.92, q)), (.1, 0, 1.06), 21, 0); E.astro(E.luna, 172, 27); E.luna.scale = (1.4,) * 3


PLANOS = {'p%02d' % (k + 1): (globals()['p%02d' % (k + 1)], globals()['m%02d' % (k + 1)]) for k in range(len(ENTRA))}
