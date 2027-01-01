# En esta aldea no puedes soltar nada de lo que agarras. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import soltar
from comun import *
import comun
from soltar import GA, CIMA, Q, rad

FRASES = ["In this village, you can't let go of anything you grab.", "So you haven't touched anything in nine years.", "And today, you trip.", "So you grab the first thing you see.", "It's a rocket. And it's lit.",
          "Past the roof. Through the henhouse. Past the clouds.", "And then it burns out.", "Now you're falling. And the only thing up here is a chicken.", "So you grab it. And it starts to flap.", "And it carries you all the way down.",
          "And your neighbor gives you a hand.", "And you take it."]
PAUSA = [.25, .3, .3, .3, .35, .3, .4, .35, .3, .35, .3, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11)]
ENTRA = [0, (0, 1.05, 0), (0, 1.65, 0), 1, (1, .98, 0), 2, 3, 4, (4, 1.08, 0), 5, (5, .64, 0), (5, 1.40, 0), 6, 7, (7, .87, 0), 8, (8, .70, 0), 9, 10, 11, (11, .47, 0)]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .5)
construir = soltar.Soltar
CAL, FRI, NAR = (255, 226, 190), (190, 214, 255), (255, 170, 100)


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def quieto(s, x, y, g, t, f=0., **p): r = math.sin(t * 2.2 + f); s.en(x, y, 0, g); d = dict(braI=(8 + 3 * r, 7), braD=(8 - 3 * r, 7), antI=16, antD=16, tor=(2 + 1.5 * r, 0), cab=(3 * r, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def corre(s, f, k=1., **p): s_ = math.sin(f) * k; d = dict(musI=50 * s_, musD=-50 * s_, braI=(-54 * s_ + 14, 8), braD=(54 * s_ + 14, 8), antI=30, antD=30, tor=(16, 6 * s_), cab=(-6, -6 * s_)); d.update(p); s.pose(**d)
def cae(s, x, y, z, g, t, cuerpo=0., k=1., **p):
    """En el aire, braceando."""
    w, v = math.sin(t * 13) * k, math.sin(t * 11 + 1) * k; s.en(x, y, z, g); d = dict(braI=(60 + 40 * w, 46), braD=(60 - 40 * w, 46), antI=30, antD=30, musI=(18 + 24 * v, 12), musD=(18 - 24 * v, 12), panI=-30 + 16 * v, panD=-30 - 16 * v, tor=(0, 6 * w), cab=(-8, 0)); d.update(p); d['cuerpo'] = cuerpo; s.pose(**d)


def prende(s, p, q):
    """Lleva a s hasta que su mano, que ahora esta en q, caiga en p."""
    s.raiz.location += Vector(p) - q
def p01(E): E.base('dia', ('mundo', 'nubis'), 'svqbcz'); E.grupos['nubis'].location.z = 0
def m01(E, t, d):
    """Un cerdo desbocado arrastra por la calle a tu vecino, cogido de la cola; tu vuelas cogido del vecino, y la gallina, cogida de ti. Nadie puede soltarse."""
    s, v, z = E.s, E.v, E.z; f = t * 24; w = math.sin(f); o = lambda k: math.sin(t * 9 - k); x = -2.2 + 3.4 * t; y = .15 * o(0)
    z.raiz.scale = (1.15,) * 3; z.en(x, y, .16 * abs(math.sin(f / 2)), 10 * o(1)); z.pose(p0=48 * w, p1=48 * w, p2=-48 * w, p3=-48 * w, tor=(9 * math.sin(f + .8), 0), cab=(-16, 12 * o(0)))
    c = Vector((x - .78, y - .05 * o(1), z.raiz.location.z + .84))
    v.en(c.x - 1.8, y, .6, 7 * o(1.2)); v.pose(cuerpo=98 + 6 * o(1), braI=(120, 2), antI=4, braD=(-64, 4), antD=4, tor=(-16, 8 * o(1)), cab=(-60, -6), musI=(16 + 22 * o(1.5), 10), musD=(-4 - 22 * o(1.5), 10), panI=-26, panD=-40); v.cara(susto=.9, pena=.6, boca=.7 + .3 * math.sin(t * 17)); prende(v, c, E.mano(v, 'I')); h = E.mano(v, 'D')
    s.en(h.x - 1.8, h.y, .9, -9 * o(2.)); s.pose(cuerpo=98 + 8 * o(2), braI=(112, 2), antI=4, braD=(-62, 30), antD=10, tor=(-16, 10 * o(2)), cab=(-50, -6), musI=(18 - 24 * o(2.4), 12), musD=(-2 + 24 * o(2.4), 12), panI=-30, panD=-44); s.cara(susto=1, pena=.4, boca=.7 + .3 * math.sin(t * 15 + 1)); prende(s, h, E.mano(s, 'I')); g = E.mano(s, 'D'); E.gallina(g, 8 + 12 * math.sin(t * 7), **E.aletea(t)); E.plumas(t + .25, g + Vector((0, 0, .3)))
    for a, X, Y, G, k in ((E.b, -3.4, 1.7, -50, 0), (E.c, -5.0, -2.3, 40, 2)): u = en(t, .05, .5); a.en(X, Y + .5 * u * (1 if Y > 0 else -1), .25 * math.sin(math.pi * u), G); a.pose(braI=(150 + 14 * math.sin(t * 15 + k), 24), braD=(150 - 14 * math.sin(t * 15 + k), 24), tor=(-14, 0), cab=(6, 0), musI=10, musD=-16); a.cara(susto=1, boca=.9)
    E.nube_de(t % .5 + .08, (x - .7 - 1.2 * (t % .5), y, .05), .34); luz3(E, (x - 1, y), 1.35, 1.5); q = su(t / d); E.mira(Vector((x + me(4.9, 4.6, q), me(-.85, -.75, q), me(1.15, 1.30, q))) + temblor(t, .02), (x - 1.25, me(-.42, -.50, q), me(1.34, 1.44, q)), 22.5, me(5, -3, q))


def p02(E): E.base('dia', ('mundo', 'puerta'), 'pb')
def m02(E, t, d):
    """El panadero se vuelve a saludar y la puerta que lleva pegada a la mano barre al pescador."""
    p, b = E.p, E.b; G = d * .42; g = me(88, -62, en(t, d * .06, G + .16)); p.en(0, 0, 0, g); p.pose(braD=(82, 4), antD=6, braI=(me(20, 140, en(t, 0, .2)), 20), antI=16, tor=(4, 0), cab=(0, 10), musI=8, musD=-8); p.cara(susto=.1, boca=.4); h = E.mano(p); a = rad(g); E.puerta.location = (h.x - .04 * math.cos(a), h.y - .04 * math.sin(a), h.z - 1.02); E.puerta.rotation_euler = (0, 0, a)
    u = max(0, t - G); x = 1.62 - .30 * min(t, G) / G; y = -.45; b.en(x + 1.0 * u, y - 2.4 * u, .05 * abs(math.sin(t * 12)) * (u == 0) + max(0, 2.6 * u - 5.0 * u * u), 176); (anda(b, t * 13, 1., braD=(110, 10), antD=20) if u == 0 else cae(b, x + 2.4 * u, y - 1.3 * u, max(0, 2.6 * u - 4.4 * u * u), 176 - 200 * u, t, -70 * en(u, 0, .25), min(1., u * 4 + .25))); b.cara(susto=en(t, G - .04, G), boca=en(t, G - .04, G), parp=.2)
    luz3(E, (.4, -.2), 1.); q = su(t / d); E.mira(Vector((me(1.9, 1.6, q), me(-5.0, -4.7, q), 1.3)) + temblor(t, .008 + .10 * golpe(t, G, .3)), (.80, 0, 1.22), 36, me(3, -3, q))


def p03(E): E.base('dia', ('mundo', 'yunque'), 'hn')
def m03(E, t, d):
    """El herrero arrastra el yunque por la calle, a tirones."""
    h = E.h; k = abs(math.sin(t * 5.2 + .5)); x = .9 * t + .05 * k; h.en(x, .05, 0, 4); h.pose(braI=(me(-60, -78, k), -8), braD=(me(-60, -78, k), -8), antI=2, antD=2, tor=(me(24, 38, k), 0), cab=(me(-14, -30, k), 5 * math.sin(t * 5)), musI=(24 * math.sin(t * 10), 6), musD=(-24 * math.sin(t * 10), 6)); h.cara(enfado=.9, parp=.55, boca=.7, susto=.2)
    p = (E.mano(h, 'I') + E.mano(h, 'D')) / 2; E.yunque.location = (p.x - .52, p.y, -.0625 + .02 * k); E.yunque.rotation_euler = (0, rad(-3 * k), rad(3 * k)); n = E.n; n.en(p.x - .55, p.y, 1.0, 0); n.pose(alto=-5.5, musI=(86, 12), musD=(86, 12), braI=(150 + 12 * math.sin(t * 13), 24), braD=(150 - 12 * math.sin(t * 13), 24), cab=(-6, 12 * math.sin(t * 6))); n.cara(boca=1, parp=.7)
    E.nube_de(t % 1.2 + .1, (p.x - .9, .05, 0), .3); luz3(E, (0, 0), 1.); q = su(t / d); E.mira(Vector((me(4.6, 5.3, q), me(-1.7, -1.8, q), me(.85, .95, q))) + temblor(t, .012), (me(-.35, .25, q), 0, 1.0), 32, me(-5, -2, q))


def p04(E): E.base('dia', ('mundo',), 'svpb')
def m04(E, t, d):
    """Cruzas la calle con las manos bien altas, esquivando todo lo que te ofrecen."""
    s = E.s; q = t / d; x = me(-1.6, 1.0, q); y = .30 * math.sin(q * 7.5); s.en(x, y, .04 * abs(math.sin(t * 11)), 10 * math.cos(q * 7.5)); w = math.sin(q * 7.5 + .5); anda(s, t * 11, 1., braI=(172, 14 + 8 * w), braD=(172, 14 - 8 * w), antI=4, antD=4, tor=(-4, 0, 16 * w), cab=(4, 0, -10 * w)); s.cara(susto=.7, pena=.4, mira=-.8 * w, boca=.25)
    for v, vx, vy, g, f in ((E.v, -.75, 1.02, -78, 0), (E.p, .10, -1.08, 84, 1), (E.b, .95, 1.10, -84, 2)): c = me(0, 1, en(t, (vx + 1.6) / 2.6 * d - .5, (vx + 1.6) / 2.6 * d - .1)); quieto(v, vx, vy, g, t, f, braD=(me(20, 84, c), 0), antD=me(16, 2, c), cab=(4, 0)); v.cara(boca=.5 * c, susto=.2)
    luz3(E, (0, 0), 1.05); z = su(q); E.mira(Vector((me(4.5, 4.1, z), me(-.55, .15, z), me(1.5, 1.6, z))) + temblor(t, .006), (0, 0, 1.38), 29, me(2, -2, z))


def p05(E): E.base('dia', ('mundo', 'tarta'), 's')
def m05(E, t, d):
    """Comes a mordiscos, con las manos lejos: metes la cara entera en la tarta y sales con ella puesta."""
    s = E.s; k = en(t, .05, d * .34) - en(t, d * .60, d * .86); E.tarta.location = (0, 0, 0); s.en(-1.16, 0, 0, 0); m = math.sin(t * 34) * (d * .34 < t < d * .62); s.pose(tor=(me(8, 52, k), 0), cab=(me(0, -6, k) + 5 * m, 5 * m), braI=(-me(28, 62, k), 20), braD=(-me(28, 62, k), 20), antI=8, antD=8, musI=(-10 * k, 4), musD=(-10 * k, 4)); s.cara(parp=k, boca=1 - .5 * k, susto=.1, mira=0)
    c = en(t, d * .3, d * .36); r = E.pr[:26]; bpy.context.view_layer.update(); M = s.j['cab'].matrix_world; P = np.array([M @ Vector((4.5 * Q, a * 3.6 * Q, (3.6 + 3.2 * b) * Q)) for a, b in zip(r[:, 0], r[:, 1])]); E.mig.pon(P, (.05 + .025 * r[:, 2])[:, None] * c * np.array((.6, 1.2, 1.)))
    luz3(E, (-.4, 0), .95); q = su(t / d); E.mira(Vector((me(1.5, 1.2, q), me(-3.0, -2.7, q), me(2.6, 2.5, q))) + temblor(t, .006), (-.38, 0, 1.42), 31, me(4, -2, q))


def p06(E): E.base('dia', ('mundo', 'yunque'), 'sh')
def m06(E, t, d):
    """A ras de suelo: tu pie se engancha en el yunque del herrero y te vas de morros con los brazos dando vueltas."""
    s = E.s; G = d * .34; u = max(0, t - G); E.yunque.location = (.02, 0, -.0625); E.yunque.rotation_euler = (0, 0, rad(90)); f = en(u, 0, d - G)
    if u == 0: s.en(-1.35 + 2.3 * t, -.46, 0, 0); anda(s, t * 12, 1., braI=(160, 14), braD=(160, 14), cab=(-10, 0))
    else: s.en(-1.35 + 2.3 * G + 1.15 * f, -.46, .55 * math.sin(math.pi * min(1, f * .8)) * .7, 0); w = t * 17; v = en(u, 0, .22); s.pose(cuerpo=74 * f, braI=(me(160, 120 + 70 * math.sin(w), v), me(14, 34, v)), braD=(me(160, 30 - 60 * math.sin(w), v), me(14, 40, v)), musI=(me(20, -34, f), 6), musD=(me(-20, -6, f), 6), panI=-30, panD=-50 * f, tor=(0, 0), cab=(-34 * f, 0))
    s.cara(susto=en(t, G, G + .08), boca=en(t, G, G + .08), pena=.5); h = E.h; quieto(h, -.55, 1.25, -40, t, 1, braI=(56, -8), braD=(56, -8), cab=(16, 0)); h.cara(susto=en(t, G, G + .1), boca=.5)
    E.nube_de(u, (-.4, 0, .1), .35) if u > 0 else None; luz3(E, (.2, 0), 1.); q = su(t / d); E.mira(Vector((me(1.5, 2.1, q), me(-3.3, -3.1, q), me(.35, .50, q))) + temblor(t, .008 + .09 * golpe(t, G, .3)), (me(-.30, .75, q), 0, me(.90, 1.10, f)), me(29, 25, q), me(-8, 4, q))


def caja(E): E.otros.location = (-.2, 0, 0)
def p07(E): E.base('dia', ('mundo', 'cohete', 'otros'), 'sn')
def m07(E, t, d):
    """Vienes volando hacia la camara y la mano se cierra en el primer palo que pilla."""
    s = E.s; G = d * .46; k = en(t, 0, G); u = max(0, t - G); E.cohete((0, 0, .72), (0, -10 * en(u, 0, .12), 3 * math.sin(t * 40) * golpe(t, G, .3))); z = me(1.0, .30, k); s.en(me(-2.25, -1.32, sal(t / G)), .30, z, 0); s.pose(cuerpo=me(48, 64, k), braD=(me(150, 122, k), -4), antD=me(30, 2, k), braI=(130 + 40 * math.sin(t * 15), 30), antI=20, cab=(-44, 0), musI=-20, musD=(-4, 6), panI=-30, panD=-50); s.cara(susto=1, boca=1)
    p = E.mano(s); s.raiz.location += (Vector((0, 0, .78)) - p) * en(t, G - .3, G)
    n = E.n; quieto(n, -.45, -1.25, 30, t, 1, braD=(74, 0), antD=6); n.cara(susto=en(t, G, G + .1), boca=en(t, G, G + .1)); E.mecha(t, (.10, 0, 1.30), 1); luz3(E, (-.3, 0), 1.); q = su(t / d); E.mira(Vector((me(2.0, 1.7, q), me(1.55, 1.25, q), me(.62, .70, q))) + temblor(t, .008 + .05 * golpe(t, G, .25)), (-.12, .20, me(.98, .92, q)), 36, me(6, -3, q))
    E.otros.location = (-1.5, .9, -.66)


def p08(E): E.base('dia', ('mundo', 'cohete', 'otros'), 'sn')
def m08(E, t, d):
    """De rodillas, con el cohete en la mano; el nino, con cara de culpable, se tapa los oidos."""
    s, n = E.s, E.n; E.otros.location = (-1.6, 1.0, -.66); k = en(t, .05, .4); s.en(-.55, .22, 0, 0); s.pose(alto=-5.8, musI=80, panI=-94, musD=-10, panD=-80, braD=(74, 4), antD=me(30, 18, k), braI=(me(60, 30, k), 26), antI=30, tor=(me(24, 2, k), 0), cab=(me(10, -16, k), -8 * k)); s.cara(susto=k, boca=.3 * k, mira=0); p = E.mano(s); E.cohete((p.x, p.y, p.z), (0, 3 * math.sin(t * 38), 0)); E.mecha(t + 1, p + Vector((.10, 0, .56)), 1, 1.2)
    quieto(n, -1.45, -.66, 16, t, 1, braI=(142, -24), braD=(142, -24), antI=70, antD=70, cab=(6, 0)); n.cara(susto=.4, pena=1, parp=en(t, .3, .5), boca=.8); luz3(E, (-.3, 0), 1.); bombilla(E.b1, p + Vector((.3, -.1, .6)), 14 * llama(t), NAR); q = su(t / d); E.mira(Vector((me(3.3, 2.9, q), me(-.9, -.6, q), me(1.0, 1.15, q))) + temblor(t, .006), (-.42, -.16, me(1.08, 1.24, q)), 34, me(-4, 2, q))


def p09(E): E.base('dia', ('mundo', 'cohete'), 's')
def m09(E, t, d):
    """La mecha se consume delante de tu cara; miras a la mano, miras a camara."""
    s = E.s; s.en(-.42, 0, 0, 0); s.pose(alto=-5.8, musI=80, panI=-94, musD=-10, panD=-80, braD=(100, -12), antD=30, braI=(100, -12), antI=30, tor=(4, 0), cab=(4, 0)); a = d * .55; s.cara(susto=1, boca=en(t, a, a + .1), mira=-1 * (t < a), pena=.8); p = Vector((.16, -.20, .95)); E.cohete(p + Vector((0, 0, -.35 + .03 * math.sin(t * 50) * en(t, a, d))), (2 * math.sin(t * 60), -4, 0)); E.mecha(t + 2, p + Vector((.13, 0, .36 - .15 * t / d)), 1, .8)
    foco(E.k1, (1.6, 1.4, 2.2), (-.3, 0, 1.2), 70, CAL, .9); foco(E.k2, (1.4, -1.6, 1.2), (-.3, 0, 1.2), 26, FRI, 1.); foco(E.k3, (-1.4, .4, 2.6), (-.3, 0, 1.3), 80, FRI, .8); bombilla(E.b1, p + Vector((.22, .05, .35)), 9 * llama(t), NAR); q = su(t / d); E.mira(Vector((me(2.0, 1.6, q), me(-.35, -.18, q), me(1.10, 1.22, q))) + temblor(t, .006 + .012 * en(t, a, d)), (-.22, -.03, 1.22), 30, me(-5, 3, q))


def vuela(E, x, y, z, g, t, al=0., **p):
    """Agarrado con una mano al palo del cohete, el cuerpo colgando. al: inclinacion del cohete."""
    s = E.s; w = math.sin(t * 16); d = dict(braD=(172, -4), antD=4, braI=(60 + 34 * math.sin(t * 13), 44), antI=20, musI=(14 + 16 * w, 8), musD=(8 - 16 * w, 8), panI=-20 - 10 * w, panD=-34 + 10 * w, tor=(0, 0), cab=(-12, 0)); d.update(p); s.en(x, y, z, g); s.pose(cuerpo=al, **d); h = E.mano(s); a = rad(al); E.cohete(h - Vector((math.sin(a) * .35 * math.cos(rad(g)), math.sin(a) * .35 * math.sin(rad(g)), .35 * math.cos(a))), (0, al, g)); return h
def p10(E): E.base('dia', ('mundo', 'cohete', 'nubis'), 'snvp'); E.grupos['nubis'].location.z = 0
def m10(E, t, d):
    """Desde el suelo: el cohete arranca y te lleva colgando hacia arriba, por encima de los tejados."""
    G = .10; u = max(0, t - G); z = 3.2 * u + 9.5 * u * u; h = vuela(E, -.2, 0, z, -20 + 90 * u, t, 6 * math.sin(t * 9)); E.s.cara(susto=1, boca=1, pena=.5); c = E.coh.location + Vector((0, 0, .74)); E.chorro(t, c, 1, 2.2, .7); E.hu.en(E.cam, t + 2, (-.2, 0, z * .55), (.3 + .1 * z, .3 + .1 * z), -.4 - z * .35, .9 + .15 * z, 1)
    for v, x, y, g, f in ((E.n, -1.5, -1.1, 30, 0), (E.v, -2.1, 1.1, -30, 1), (E.p, -2.9, -.4, 0, 2)): quieto(v, x, y, g, t, f, cab=(me(0, -44, en(t, .1, .4)), 0), braI=(60, 20), braD=(60, 20), tor=(-8 * en(t, .1, .4), 0)); v.cara(susto=1, boca=1)
    luz3(E, (-.2, 0, z * .7), 1.); bombilla(E.b1, (-.2 + .5, -.3, z + 1.2), 60, NAR); E.mira(Vector((3.3, -1.3, .42)) + temblor(t, .02 + .05 * golpe(t, G, .5)), (-.3, 0, me(1.3, z + 1.3, en(t, 0, G + .4))), 40, me(-6, 6, t / d))


def p11(E): E.base('dia', ('gallinero', 'tapa', 'cohete'), 'sq')
def m11(E, t, d):
    """Dentro del gallinero: la gallina sestea en la paja, el suelo revienta y pasas de largo llevandotela puesta."""
    G = d * .36; u = t - G; q = E.ga; x, y, z = GA
    for o in E.tapa.children_recursive: o.hide_render = u >= 0
    E.tapa.location = GA + Vector((0, 0, .05 * abs(math.sin(t * 44)) * en(t, G - .16, G))); Z = z - 2.6 + 9.5 * (u + .16)
    k = en(t, G - .16, G - .02); q.raiz.location = (x - .2, y + .05, z + .02 + .06 * abs(math.sin(t * 40)) * k); q.raiz.rotation_euler = (0, 0, rad(-14)); q.pose(tor=4 * math.sin(t * 3), cab=me(14, -14, k), gira=30 * k, ala=6); q.cara(enfado=0)
    if u >= -.16:
        vuela(E, x - .2, y, Z, 0, t, 0, cab=(-4, 0)); E.s.cara(susto=1, boca=1); E.chorro(t, E.coh.location + Vector((0, 0, .74)), 1, 1.8, .6)
        if u >= 0: E.tablas.en(u); E.nube_de(u, (x, y, z), .6); E.plumas(u, (x - .2, y, z + .6), (0, 0, .4), 1.3)
        if Z + 2.0 > z: q.raiz.location = (x - .24, y + .02, max(z, Z + 2.02)); q.pose(**E.aletea(t))
    else: E.s.en(x, y, z - 30); E.cohete((x, y, z - 30))
    foco(E.k1, (x + 3.2, y + 2.2, z + 3.2), (x, y, z + .8), 260, CAL, 1.6); foco(E.k2, (x + 3., y - 2.6, z + 1.6), (x, y, z + .8), 110, FRI, 2.); foco(E.k3, (x - 2.4, y + 1., z + 3.6), (x, y, z + .8), 160, CAL, 1.2); s_ = su(t / d); E.mira(Vector((x + me(4.7, 4.4, s_), y + me(-.9, -.5, s_), z + me(1.0, 1.2, s_))) + temblor(t, .006 + .14 * golpe(t, G, .3)), (x - .3, y, z + me(.95, 1.5, en(t, G, d))), 34, me(3, -3, s_))


def p12(E): E.base('dia', ('nubis', 'campo', 'mundo', 'cohete'), 'sq'); E.grupos['nubis'].location.z = 0
def m12(E, t, d):
    """Sales disparado de las nubes al sol, con la gallina de sombrero, y todo se va quedando sin prisa."""
    z = CIMA - 15 + 17 * sal(t / d * .9); h = vuela(E, 0, 0, z, 20 + 40 * t, t, 5 * math.sin(t * 6)); E.s.cara(susto=1, boca=1); sombrero(E, t); E.chorro(t, E.coh.location + Vector((0, 0, .74)), 1, 2., .62); E.hu.en(E.cam, t + 2, (0, 0, z + 1.6), (.25, .25), -5.5, 1.1, 1)
    luz3(E, (0, 0, z), 1.1); q = su(t / d); E.mira(Vector((me(4.6, 4.0, q), me(-2.8, -2.4, q), z + me(3.4, 2.4, q))) + temblor(t, .03), (0, 0, z + 1.5), 36, me(8, -4, q))
def sombrero(E, t, **k):
    """La gallina, de pie en tu cabeza."""
    bpy.context.view_layer.update(); p = E.s.j['cab'].matrix_world @ Vector((0, 0, 8 * Q)); q = E.ga; q.raiz.location = p; q.raiz.rotation_euler = (0, 0, E.s.raiz.rotation_euler.z + rad(k.pop('g', 0))); q.pose(**(k or E.aletea(t))); q.cara(enfado=.3)


def flota(E, t, z, **p):
    """En lo mas alto: el cuerpo sin peso, quieto un instante."""
    s = E.s; w = math.sin(t * 3.1); d = dict(braD=(118, -6), antD=26, braI=(46 + 8 * w, 30), antI=30, musI=(14 + 7 * w, 8), musD=(24 - 7 * w, 8), panI=-30, panD=-44, tor=(4, 0), cab=(-6, -8)); d.update(p); s.en(0, 0, z, 0); s.pose(**d)
def p13(E): E.base('dia', ('nubis', 'campo', 'cohete'), 'sq'); E.grupos['nubis'].location.z = 0
def m13(E, t, d):
    """El cohete tose, se vuelve ceniza entre tus dedos y te quedas mirando la mano vacia."""
    G = d * .36; u = t - G; z = CIMA + .3 * math.sin(min(1, t / d) * 2.4); k = en(t, G + .25, G + .5); flota(E, t, z, braD=(me(118, 96, k), -10), antD=me(26, 40, k)); s = E.s; s.cara(susto=.5 + .5 * k, mira=-.9, boca=.6 * en(t, d * .8, d), pena=.4 + .6 * k); sombrero(E, t, g=-6, cab=me(0, 24, k), gira=-24 * k, ala=8); h = E.mano(s); eje = Vector((.16, -.10, .98)).normalized()
    E.cohete(h - eje * .25, (6, 9, 0)); E.coh.scale = (1, 1, 1)
    for o in E.coh.children_recursive: o.hide_render = u > .02
    E.ceniza(u, h - eje * .25, eje, (.5, .9, -.25)); E.chorro(t, E.coh.location + eje * .74, max(0, 1 - t / G) * (.5 + .5 * (math.sin(t * 60) > 0)), .9, .4)
    luz3(E, (0, 0, z), 1., e=.9, h=1.7); q = su(t / d); E.mira(Vector((me(2.9, 2.5, q), me(-.95, -.75, q), z + me(1.95, 2.0, q))) + temblor(t, .004), (.12, -.08, z + 1.98), 31, me(-4, 2, q))


def p14(E): E.base('dia', ('nubis', 'campo', 'mundo'), 'sq'); E.grupos['nubis'].location.z = 0
def m14(E, t, d):
    """Desde arriba: te caes de espaldas alejandote de la camara, con la aldea diminuta debajo."""
    z = CIMA - 1.0 - 4.5 * t - 3.0 * t * t; s = E.s; g = 40 * t; cae(s, 0, 0, z, g, t, -84, 1., cab=(20, 0)); s.cara(susto=1, boca=1, pena=1); q = E.ga; q.raiz.location = (.9 + .2 * math.sin(t * 3), .75, z + 1.0 + .5 * t); q.raiz.rotation_euler = (rad(20 * math.sin(t * 7)), rad(30), rad(200 + 60 * t)); q.pose(**E.aletea(t, .8)); q.cara(enfado=0); E.plumas(t + .2, (.9, .75, z + 1.6), (0, 0, 4.5))
    luz3(E, (0, 0, z), 1.); foco(E.k4, (1, -1, z + 5), (0, 0, z), 260, CAL, 2.); E.mira(Vector((-1.2, -.35, CIMA + 2.6 - 1.4 * t)) + temblor(t, .02), (.05, .05, z), 38, me(-20, 30, su(t / d)))


def p15(E): E.base('dia', ('nubis', 'campo'), 'sq'); E.ga.j['pI'].scale.y = E.ga.j['pD'].scale.y = .96       # patas algo mas estrechas: pegadas al cuerpo daban un parche negro
def m15(E, t, d):
    """Los dos cayendo, cara a cara. Os mirais."""
    E.grupos['nubis'].location.z = 9 * t; z = CIMA; s, q = E.s, E.ga; w = math.sin(t * 15); s.en(-.62, 0, z + .04 * math.sin(t * 9), 0); s.pose(cuerpo=62, braI=(118 + 9 * w, 52), braD=(118 - 9 * w, 52), antI=24, antD=24, musI=(-8 + 8 * w, 16), musD=(-8 - 8 * w, 16), panI=-40, panD=-40, cab=(-50, -20)); a = d * .45; s.cara(susto=me(1, .5, en(t, a, a + .2)), boca=me(1, .15, en(t, a, a + .1)), enfado=.3 * en(t, d * .7, d), parp=parpadeo(t, a + .02))
    q.raiz.location = (1.02 + .02 * w, -.02, z + 1.05 + .05 * math.sin(t * 7)); q.raiz.rotation_euler = (0, 0, math.pi); q.pose(tor=-16, cab=me(-10, 16, en(t, a, a + .15)), gira=me(18, 44, en(t, d * .62, d * .74)), ala=74 + 14 * math.sin(t * 40), pI=30 * w, pD=-30 * w); q.cara(enfado=0)
    r = E.pr; f = (t * 2.2 + (r[:, 0] + 1) / 2) % 1; E.plu.pon(np.stack([r[:, 1] * 1.9 + .2, .5 + r[:, 2] * 1.6, z - 2 + 6.5 * f], 1), np.stack([np.full(40, .012), np.full(40, .012), .28 + .16 * r[:, 3]], 1) * (abs(r[:, 4:5]) < .7)); luz3(E, (.2, 0, z), 1., h=1.1); e = su(t / d); E.mira(Vector((me(1.25, 1.0, e), me(-4.1, -3.6, e), z + me(1.35, 1.25, e))) + temblor(t, .016), (.50, 0, z + 1.16), 38, me(5, -4, e))


def p16(E): E.base('dia', ('nubis', 'campo'), 'sq')
def m16(E, t, d):
    """Tu mano se cierra en las dos patas: la gallina pega un grito y suelta plumas."""
    E.grupos['nubis'].location.z = 9 + 9 * t; z = CIMA; s, q = E.s, E.ga; G = d * .40; k = en(t, d * .08, G); g = golpe(t, G, .4); p = Vector((.62, -.02, z + 1.42)); s.en(me(-1.0, -.72, k), .20, z + me(-.12, 0, k), 0); s.pose(cuerpo=me(56, 46, k), braD=(me(96, 134, k), -4), antD=me(50, 2, k), braI=(36 + 16 * math.sin(t * 14), 64), antI=24, cab=(-46, 16), musI=(-10, 14), musD=(6, 14), panI=-40, panD=-30); s.cara(susto=.5, enfado=.8 * k, boca=.5)
    s.raiz.location += (p - E.mano(s)) * en(t, G - .3, G)
    q.raiz.location = p + Vector((0, 0, -.10)); q.raiz.rotation_euler = (0, 0, rad(me(196, 118, en(t, G - .04, G + .12)) + 14 * math.sin(t * 38) * g)); q.pose(**(E.aletea(t, .5, ala=40 + 12 * math.sin(t * 30), cab=6) if t < G else E.aletea(t, cab=-26 * g, tor=-12 * g))); q.cara(enfado=float(t > G)); E.plumas(t - G, p + Vector((0, 0, .35)), (0, 0, 2.6), 1.1)
    luz3(E, (.3, 0, z), .9, h=1.4); e = su(t / d); E.mira(Vector((me(1.25, 1.05, e), me(3.3, 3.0, e), z + me(1.25, 1.35, e))) + temblor(t, .014 + .05 * g), (.22, 0, z + me(1.36, 1.46, e)), 29, me(-6, 3, e))


def cuelga(E, t, x, y, z, g, b=0., **p):
    """Colgado de las patas de la gallina. b: balanceo."""
    s = E.s; w = math.sin(t * 5) * b; d = dict(braD=(174, -4), antD=2, braI=(30 + 14 * math.sin(t * 6), 24), antI=26, musI=(10 + 12 * w, 6), musD=(-4 + 12 * w, 6), panI=-18, panD=-26, cab=(-8, 0)); d.update(p); s.en(x, y, z, g); s.pose(cuerpo=7 * w, **d); h = E.mano(s); E.gallina(h, g, **E.aletea(t)); return h
def p17(E): E.base('dia', ('nubis', 'campo'), 'sq')
def m17(E, t, d):
    """Las alas se abren de golpe: tiron, y te quedas colgando en el aire."""
    G = .16; u = max(0, t - G); f = 1 - en(t, G, G + .5); E.grupos['nubis'].location.z = 9 * min(t, G) + 2.2 * (1 - math.exp(-4 * u)); z = CIMA; g = golpe(t, G, .5); h = cuelga(E, t, 0, 0, z - .35 * g * math.cos(u * 11) * en(u, 0, .12), 14, 1., musI=(me(10, -50, f), 10), musD=(me(-4, -70, f), 10)); s = E.s; k = en(t, d * .55, d * .8); s.cara(susto=1 - .6 * k, boca=1 - .5 * k, pena=.3); E.ga.cara(enfado=1); E.plumas(u, h + Vector((0, 0, .3)), (0, 0, .3), 1.1)
    luz3(E, (0, 0, z), 1.05, h=1.6); e = su(t / d); E.mira(Vector((me(3.4, 4.3, e), me(-1.9, -2.3, e), z + me(.9, 1.2, e))) + temblor(t, .012 + .08 * g), (0, 0, z + me(1.75, 1.62, e)), 36, me(-7, 2, e))


def p18(E): E.base('dia', ('mundo', 'nubis', 'campo'), 'sqvpnbc'); E.grupos['nubis'].location.z = 0
def m18(E, t, d):
    """Bajas planeando hacia la calle, dando vueltas despacio, y toda la aldea te mira."""
    q = t / d; z = me(5.2, .55, q ** .85) + .12 * math.sin(t * 9); cuelga(E, t, -.4, .3 * math.sin(t * 2.4), z, 20 + 60 * math.sin(t * 1.5), 1.); E.s.cara(susto=.3, boca=.5); E.plumas(t + .3, (-.4, 0, 6.5), (0, 0, -.6), 1.)
    for v, x, y, f in ((E.v, 1.25, .95, 0), (E.p, .1, -1.75, 1), (E.n, 1.35, -1.45, 2), (E.b, -2.4, 1.2, 3), (E.c, -2.7, -1.1, 4)): g = math.degrees(math.atan2(-y, -.4 - x)); quieto(v, x, y, g, t, f, cab=(-me(52, 12, q) + 3 * math.sin(t * 5 + f), 0), braI=(me(130, 30, q) + 10 * math.sin(t * 9 + f), 20), braD=(16, 8), tor=(-7 * (1 - q), 0)); v.cara(susto=.8, boca=.6)
    luz3(E, (-.4, 0, z * .6), 1.1); e = su(q); E.mira(Vector((me(6.6, 5.6, e), me(-1.6, -1.2, e), me(.75, 1.5, e))) + temblor(t, .008), (-.3, 0, me(z + .9, 1.75, e * e)), me(40, 36, e), me(5, -2, e))


def sentado(s, x, y, t, **p): d = dict(alto=-10.6, musI=(84, 10), musD=(66, 10), panI=-14, panD=-62, tor=(-8, 0), cab=(-14, 0), braI=(-26, 20), antI=10); d.update(p); s.en(x, y, .02, 0); s.pose(**d)
def p19(E): E.base('dia', ('mundo', 'nubes'), 'svqpn')
def m19(E, t, d):
    """En el suelo, por encima de tu hombro: el vecino se agacha y te ofrece la mano, sonriente."""
    s, v = E.s, E.v; k = en(t, .10, d * .50); sentado(s, .55, 0, t, braD=(60, 34), antD=30); s.raiz.rotation_euler.z = math.pi; h = E.mano(s); E.gallina(h, 20, tor=3 * math.sin(t * 5), cab=10 * math.sin(t * 4), gira=24 * math.sin(t * 3), ala=8 + 6 * max(0, math.sin(t * 22)) * (t > d * .6))
    for o in [s.j['cab']] + list(s.j['cab'].children_recursive): o.hide_render = True                     # la camara son tus ojos
    v.en(me(-2.0, -1.5, k), .16, 0, -2); v.pose(tor=(me(4, 30, k), 0), cab=(me(0, -6, k), 0), braD=(me(10, 82, k), -10), antD=me(20, 2, k), braI=(me(8, -14, k), 12), antI=30, musI=(-12 * k, 5), musD=(14 * k, 5)); v.cara(boca=.45, susto=.12, parp=parpadeo(t, d * .62))
    quieto(E.p, -2.7, 1.15, -18, t, 1); quieto(E.n, -2.4, -1.05, 18, t, 2, braI=(140 + 14 * math.sin(t * 12), 20), braD=(140 - 14 * math.sin(t * 12), 20)); E.n.cara(boca=.8, parp=.4); luz3(E, (-.4, 0), 1.); q = su(t / d); E.mira(Vector((me(1.05, .95, q), me(-.06, 0, q), me(.92, .98, q))) + temblor(t, .008), (-1.2, .10, me(1.20, 1.28, q)), 21, me(5, -2, q))


def p20(E): E.base('dia', ('mundo',), 'sv')
def m20(E, t, d):
    """Las dos manos se cierran, de cerca."""
    s, v = E.s, E.v; G = d * .42; k = en(t, 0, G); s.en(-.62, 0, 0, 0); s.pose(braI=(me(56, 92, k), -4), antI=me(50, 4, k), tor=(0, 0), braD=(10, 6)); v.en(.72, 0, 0, 180); v.pose(braD=(92, -4), antD=4, braI=(8, 6)); a, b = E.mano(s, 'I'), E.mano(v, 'D'); k2 = en(t, G * .5, G); p = E.une(s, v) if t >= G else Vector((0, .36, 1.36)); w = .035 * math.sin(t * 38) * golpe(t, G, .4)
    if t < G: E.une(s, v); v.raiz.location.x += .55 * (1 - k)
    for q in (s, v): q.raiz.location.z += w; q.cara()
    foco(E.k1, (1.2, 2.2, 2.6), (0, .3, 1.36), 60, CAL, .7); foco(E.k2, (-1.2, 2.4, 1.3), (0, .3, 1.3), 24, FRI, 1.); foco(E.k3, (0, -1.4, 2.4), (0, .3, 1.4), 50, FRI, .7); e = su(t / d); E.mira(Vector((me(.15, .05, e), me(2.5, 2.25, e), me(1.72, 1.62, e))) + temblor(t, .004 + .03 * golpe(t, G, .3)), (.0, .36, 1.40), 32, me(6, -4, e))


def p21(E): E.base('dia', ('mundo', 'nubis'), 'svqbcz'); E.grupos['nubis'].location.z = 0
def m21(E, t, d):
    """Cogido de tu vecino... que tiene la otra mano en la cola de un cerdo. Y el cerdo arranca: acaba justo en la postura del principio."""
    G = d * .34; T = t - d; u = max(0, t - G) / (d - G); k = en(u, .10, 1.); c = en(t, G - .05, G + .05); m = lambda a, b: me(a, b, k); o = lambda q: math.sin(T * 9 - q); f = T * 24; w = math.sin(f); s, v, z = E.s, E.v, E.z; x = -2.75 + .55 * u * u; y = .15 * o(0) * k
    z.raiz.scale = (1.15,) * 3; z.en(x, y, .16 * abs(math.sin(f / 2)) * k, 10 * o(1) * k); g = 48 * w * en(u, 0, .3); z.pose(p0=g, p1=g, p2=-g, p3=-g, tor=(9 * math.sin(f + .8) * k - 14 * c * (1 - k), 0), cab=(m(4 - 20 * c, -16), 12 * o(0) * k))
    h = Vector((x - .78, y - .05 * o(1) * k, z.raiz.location.z + .84)); v.en(h.x - m(.9, 1.8), y, m(0, .6), 7 * o(1.2) * k); v.pose(cuerpo=m(0, 98 + 6 * o(1)), braI=(m(44, 120), 2), antI=m(10, 4), braD=(m(-16, -64), m(52, 4)), antD=m(10, 4), tor=(m(8, -16), 8 * o(1) * k), cab=(m(-4, -60), m(-14, -6)), musI=(m(0, 16 + 22 * o(1.5)), 10 * k), musD=(m(0, -4 - 22 * o(1.5)), 10 * k), panI=-26 * k, panD=-40 * k); v.cara(susto=.9 * c, pena=.6 * c, boca=m(.4, .7 + .3 * math.sin(T * 17)))
    b = v.raiz.location.z; prende(v, h, E.mano(v, 'I')); v.raiz.location.z = m(b, v.raiz.location.z); h = E.mano(v, 'D')
    s.en(h.x - m(.5, 1.8), h.y, m(0, .9), -9 * o(2.) * k); s.pose(cuerpo=m(0, 98 + 8 * o(2)), braI=(m(40, 112), m(10, 2)), antI=m(10, 4), braD=(m(150, -62), m(14, 30)), antD=10, tor=(m(0, -16), 10 * o(2) * k), cab=(m(-4, -50), m(10, -6)), musI=(m(0, 18 - 24 * o(2.4)), 12 * k), musD=(m(0, -2 + 24 * o(2.4)), 12 * k), panI=-30 * k, panD=-44 * k); s.cara(susto=c, pena=.4 * c, boca=m(.4, .7 + .3 * math.sin(T * 15 + 1)))
    b = s.raiz.location.z; prende(s, h, E.mano(s, 'I')); s.raiz.location.z = m(b, s.raiz.location.z); E.gallina(E.mano(s, 'D'), 8 + 12 * math.sin(T * 7), **(E.aletea(T) if c > .5 else dict(gira=20 * c, ala=8)))
    for a, X, Y, G_, q in ((E.b, -3.4, 1.7, -50, 0), (E.c, -5.0, -2.3, 40, 2)): a.en(X, Y - (Y < 0) * (1 - en(t, G, d)), 0, G_); a.pose(braI=(me(10, 150 + 14 * math.sin(T * 15 + q), c), me(8, 24, c)), braD=(me(10, 150 - 14 * math.sin(T * 15 + q), c), me(8, 24, c)), tor=(-14 * c, 0), cab=(6, 0), musI=10 * c, musD=-16 * c); a.cara(susto=c, boca=.9 * c)
    E.nube_de(t - G, (x - .7, y, .05), .34); luz3(E, (-3.2, 0), 1.35, 1.5); E.mira(Vector((2.7, -.85, 1.15)) + temblor(t, .004 + .016 * k), (-3.45, -.42, 1.34), 22.5, 5)


PLANOS = {'p%02d' % k: (globals()['p%02d' % k], globals()['m%02d' % k]) for k in range(1, 22)}
