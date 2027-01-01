# En esta aldea todos llevan un reloj sobre la cabeza. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import reloj
from comun import *
import comun
from reloj import Q, rad

FRASES = ["In this village, there's a clock over your head.", "And yours just hit fifteen seconds.", "So you run from everything. Cows. Stairs. Bread.", "You lock yourself in a box, where nothing can hurt you.", "And then the box goes...", "It's a creeper. And his clock says the same as yours.",
          "He's shaking. So you hold on to him.", "Three. Two. One.", "And nobody blows up.", "Because it was never how long you had left to live.", "It was how long you had left alone."]
PAUSA = [.25, .3, .35, .35, .95, .35, .4, .9, .4, .4, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 8), (9, 10)]
ENTRA = [0, (0, .95, 0), 1, 2, (2, .93, 0), (2, 1.40, 0), (2, 1.85, 0), 3, (3, 1.35, 0), 4, (4, -.04), 5, (5, .75, 0), 6, (6, .60, 0), 7, (7, .76, 0), (7, 1.56, 0), 8, 9, (9, 1.0, 0), 10, (10, .98, 0)]
QUINCE, TRES, DOS, UNO = .80, .03, .82, 1.62          # cuando se dice cada numero, desde el principio de su frase
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .9)
construir = reloj.Relojes
CAL, FRI, NAR, RO = (255, 226, 190), (190, 214, 255), (255, 150, 70), (255, 60, 40)


def quedan(E, n, t):
    """Segundos que marca tu reloj en el segundo t del plano n: va con la voz (quince, tres, dos, uno) y entre medias corre solo."""
    g = E.ini[n] + t; a, b = E.T[1][0] + QUINCE, E.T[7][0]; X = [(a, 15), (b + TRES, 3), (b + DOS, 2), (b + UNO, 1), (b + UNO + .85, 0)]
    if g <= a: return 15 + (a - g) * 1.02
    for (p, m), (q, o) in zip(X, X[1:]):
        if g <= q: return me(m, o, (g - p) / (q - p))
    return X[-1][0] - g
def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def quieto(s, x, y, g, t, f=0., **p): r = math.sin(t * 2.2 + f); s.en(x, y, 0, g); d = dict(braI=(8 + 3 * r, 7), braD=(8 - 3 * r, 7), antI=16, antD=16, tor=(2 + 1.5 * r, 0), cab=(3 * r, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def corre(s, f, k=1., **p): s_ = math.sin(f) * k; d = dict(musI=50 * s_, musD=-50 * s_, panI=-30 - 24 * s_, panD=-30 + 24 * s_, braI=(-54 * s_ + 14, 8), braD=(54 * s_ + 14, 8), antI=50, antD=50, tor=(14, 6 * s_), cab=(-6, -6 * s_)); d.update(p); s.pose(**d)
SUSTO = dict(braI=(150, 22), antI=40, braD=(150, 22), antD=40)                 # manos a la cabeza


def p01(E): E.base('dia', ('mundo', 'nubes', 'rs', 'rp', 'rb', 'rn'), 'spbn')
def m01(E, t, d):
    """Tu reloj dice 0:19 y el de los demas, anos. Te llevas las manos a la cabeza; ellos se apartan."""
    s = E.s; w = math.sin(t * 15); s.en(0, 0, 0, 0); s.pose(**SUSTO, tor=(-3, 2 * w), cab=(-16 + 2 * w, 5 * w)); s.cara(susto=.9, pena=.6, boca=.55, parp=parpadeo(t, .6)); k = su(t / d)
    for q, x, y, g, f in ((E.p, -3.3, 1.85, -14, 0), (E.b, -3.5, -.74, 8, 1), (E.n, -6.5, -1.3, 8, 2)): quieto(q, x - .7 * k, y * (1 + .18 * k), g, t, f, braI=(70, 10), antI=60, braD=(70, 10), antD=60, tor=(-8, 0)); q.cara(susto=.8, pena=.4)
    luz3(E, (0, 0), 1.2); E.mira(Vector((me(3.9, 3.3, k), me(-.7, -.45, k), me(1.25, 1.35, k))) + temblor(t, .010), (0, 0, me(2.0, 2.05, k)), 27, me(-4, 1, k)); E.sobre('s', t, quedan(E, 'p01', t)); E.sobre('p', t, esc=.9); E.sobre('b', t, esc=.9); E.sobre('n', t, esc=.8)


def p02(E): E.base('dia', ('mundo', 'nubes', 'rp', 'rv', 'rh', 'banco'), 'pvh'); E.ban.location = (-.1, 1.45, -.0625)
def _sienta(s, x, y, g, **p): s.en(x, y, 0, g); d = dict(musI=(88, 3), musD=(88, 3), alto=-4.4, braI=(18, 5), braD=(18, 5), antI=40, antD=40); d.update(p); s.pose(**d)
def m02(E, t, d):
    """De paso: el panadero, 41 anos; y dos abuelos en un banco, cogidos de la mano, a cero y tan contentos."""
    quieto(E.p, -.1, -1.35, 12, t, 0, braD=(120 + 20 * math.sin(t * 9), 20), antD=30); E.p.cara(boca=.3);
    for s, y, g, o in ((E.v, .95, 8, 1), (E.h, 1.95, -8, -1)): _sienta(s, -.1, y, g, **({'braI': (30, 12), 'antI': 30} if o > 0 else {'braD': (30, 12), 'antD': 30}), cab=(4, 14 * o + 3 * math.sin(t * 3), 9 * o)); s.cara(boca=.35, parp=parpadeo(t, .9))
    k = en(t, d * .28, d * .72); y = me(-1.40, 1.45, k) + .06 * (t / d - .5); luz3(E, (0, y), 1.2); E.mira((4.2, y - .2, 1.55), (0, y + .1 * (1 - k), 1.75), 27, me(-4, 3, k)); E.sobre('p', t); E.sobre('v', t, 0, dz=-.28, esc=.72, late=False); E.sobre('h', t, 0, dz=-.28, esc=.72, late=False)


def p03(E): E.base('dia', ('mundo', 'nubes', 'rs'), 's')
def m03(E, t, d):
    """Cerca: 0:16, 0:15. Y de golpe, tus ojos."""
    s = E.s; G = E.T[1][0] + QUINCE - E.ini['p03']; k = en(t, G + .28, G + .55); w = math.sin(t * 30) * (.4 + k); quieto(s, 0, 0, 0, t, 0, **SUSTO, cab=(me(-22, 2, k), 2 * w), tor=(-2, 0)); s.cara(susto=1, pena=.7, boca=me(.3, .8, k))
    E.mira(Vector((me(2.5, 2.3, k), me(.5, .15, k), me(1.9, 1.75, k))) + temblor(t, .006 + .05 * golpe(t, G, .2)), (0, 0, me(2.34, 1.72, k)), me(30, 27, k), me(6, -3, k)); luz3(E, (0, 0), 1.2, h=1.9); z = E.sobre('s', t, quedan(E, 'p03', t)); bombilla(E.b1, (.5, 0, 2.2), 14 + 40 * golpe(t, G, .3), RO)


def p04(E): E.base('dia', ('mundo', 'nubes', 'rs'), 'sgw')
def m04(E, t, d):
    """Corres hacia la camara con el reloj dando botes encima."""
    s = E.s; x = -6 + 4.6 * t; f = t * 19; s.en(x, .15 * math.sin(t * 5), 0, 0); corre(s, f, 1., braI=(158 + 14 * math.sin(f), 24), braD=(158 - 14 * math.sin(f), 24), antI=20, antD=20, alto=1.1 * abs(math.sin(f))); s.cara(susto=1, boca=.9)
    E.g.en(-1.6 + 1.5 * t, -1.1 - .9 * t, 0, -40); E.g.pose(ala=60 * abs(math.sin(t * 24)), pI=40 * math.sin(t * 24), pD=-40 * math.sin(t * 24), tor=-10); quieto(E.w, -3.0, 2.6, -60, t); E.w.mastica(t)
    luz3(E, (x, 0), 1.2); E.mira(Vector((x + me(4.6, 3.3, t / d), -.9, .85)) + temblor(t, .035), (x, 0, 1.75), 25, me(5, -4, t / d)); E.sobre('s', t, quedan(E, 'p04', t), dz=.10 * abs(math.sin(f - .6)), giro=5 * math.sin(f))


def p05(E): E.base('dia', ('mundo', 'nubes', 'rs'), 'sw')
def m05(E, t, d):
    """Una vaca que mastica. Frenazo."""
    w = E.w; w.en(.95, -.50, 0, 62); w.pose(cab=(6, -38 + 4 * math.sin(t * 4))); w.mastica(t); s = E.s; k = sal(t / .28); s.en(-1.9 - .35 * k, .75, 0, -22); s.pose(braI=(95, 40), antI=10, braD=(95, 40), antD=10, tor=(-16 * k, 0), cab=(6, 0), musI=(30, 6), musD=(-14, 6), panD=-20); s.cara(susto=1, boca=1)
    luz3(E, (0, 0), 1.2); E.mira(Vector((me(3.5, 3.2, t / d), .55, 1.35)) + temblor(t, .012), (-.6, .15, 1.62), 25, 3); E.sobre('s', t, quedan(E, 'p05', t), esc=.9)


def p06(E): E.base('dia', ('mundo', 'nubes', 'escalon', 'rs'), 's'); E.esc.location = (.35, .05, -.0625); E.esc.rotation_euler = (0, 0, rad(-20))
def m06(E, t, d):
    """Un solo escalon en mitad de la calle. Lo rodeas de puntillas, pegado al aire."""
    s = E.s; f = t * 12; s.en(-.95, -.95 + .8 * t, 0, 18); s.pose(musI=24 * math.sin(f), musD=-24 * math.sin(f), braI=(64, 50), antI=40, braD=(64, 50), antD=40, tor=(-14, 0), cab=(20, -6), alto=.7 * abs(math.sin(f))); s.cara(susto=.9, pena=.9, mira=.3)
    luz3(E, (0, 0), 1.2); E.mira(Vector((me(4.3, 3.9, t / d), 1.0, .80)) + temblor(t, .008), (-.3, -.1, 1.45), 23, -5); E.sobre('s', t, quedan(E, 'p06', t), esc=.9)


def p07(E): E.base('dia', ('mundo', 'nubes', 'pan', 'rs', 'rp'), 'sp')
def m07(E, t, d):
    """El panadero te ofrece una barra. Manotazo."""
    s, p = E.s, E.p; G = .30; k = en(t, G - .14, G); p.en(-.1, 1.0, 0, -105); p.pose(braD=(82, -4), antD=8, braI=(20, 8), antI=30, tor=(8, 0), cab=(2, 10)); p.cara(boca=.6 * (t < G), susto=en(t, G, G + .15)); s.en(-.15, -.72, 0, 80)
    s.pose(braD=(me(150, 64, k), me(40, -30, k)), antD=me(60, 4, k), braI=(120, 30), antI=70, tor=(-4, me(-26, 26, k)), cab=(4, -24)); s.cara(susto=.9, boca=1, enfado=.5)
    if t < G: E.pan.location = E.mano(p) + Vector((.06, -.16, .08)); E.pan.rotation_euler = (0, rad(90), rad(20))
    else: u = t - G; E.pan.location = Vector((.05 + 4.6 * u, .1 + .7 * u, 1.45 + 2.6 * u - 5 * u * u)); E.pan.rotation_euler = (16 * u, rad(90) + 21 * u, 12 * u)
    luz3(E, (0, 0), 1.2); E.mira(Vector((5.3, .25, 1.45)) + temblor(t, .008 + .05 * golpe(t, G, .2)), (0, .06, 1.74), 24, -3); E.sobre('s', t, quedan(E, 'p07', t), esc=.9); E.sobre('p', t, esc=.85)


def p08(E): E.base('dia', ('mundo', 'nubes', 'caja', 'rs'), 's')
def m08(E, t, d):
    """Desde arriba: cuatro paredes se levantan de golpe a tu alrededor y cae el techo."""
    s = E.s; s.en(-.2, 0, 0, 0); h = [1 - sal((t - a) / .22) for a in (.66, .10, .28, .47)]; E.abre(h); k = (t - .92) / .22; E.tec.location.z = 2 + 5 * (1 - min(1, max(0, k)) ** 2); E.tec.rotation_euler = (0, 0, rad(40 * (1 - min(1, max(0, k))))); E.ens(E.tec, k > 0); w = math.sin(t * 20)
    s.pose(**SUSTO, tor=(0, 40 * math.sin(t * 9)), cab=(-34, 20 * w)); s.cara(susto=.8, boca=.4); G = [.32, .50, .69, .88, 1.14]; l = max([g for g in G if g <= t], default=None)
    if l is not None: E.nube_de(t - l, (0, 0, 0), 1.3, 1.3)
    q = su(t / d); luz3(E, (0, 0), 1.3); E.mira(Vector((me(3.4, 7.2, q), me(-1.5, -2.9, q), me(5.6, 5.0, q))) + temblor(t, .01 + .07 * (golpe(t, l, .15) if l else 0)), (0, 0, me(1.0, 1.95, q)), 24, me(-8, 2, q)); E.sobre('s', t, quedan(E, 'p08', t), dz=me(0, .75, en(t, .85, 1.1)))


def p09(E): E.base('dia', ('mundo', 'nubes', 'caja', 'rs'), 'gw')
def m09(E, t, d):
    """Una caja cerrada en mitad de la calle, con el reloj encima. No pasa nada. Una gallina la mira."""
    E.g.en(2.7, -1.25 + .25 * t, 0, 150); E.g.pose(cab=22 * max(0, math.sin(t * 9)), gira=-20 + 30 * math.sin(t * 3), pI=14 * math.sin(t * 12), pD=-14 * math.sin(t * 12)); E.w.en(-3.2, 2.9, 0, -50); E.w.pose(cab=(0, -10)); E.w.mastica(t)
    q = su(t / d); luz3(E, (0, 0), 1.5, 1.4); E.mira((me(11.2, 9.8, q), me(-2.4, -1.9, q), 2.1), (0, 0, me(2.0, 2.15, q)), 25, me(2, -1, q)); E.sobre('s', t, quedan(E, 'p09', t), pos=(.9, 0, 3.65), esc=1.6)


def _dentro(E): E.base('caja', ('caja',), 'sc'); E.ens(E.par[0], False)
def _luces(E, t, n, k=1., blanco=0.):
    """Dentro: el reloj late en rojo por las rendijas de arriba y se os ve la cara con una luz suave de frente."""
    r = quedan(E, n, t); u = math.ceil(max(r, 0)) - r; p = .35 + .9 * math.exp(-max(0, u) * 5) if r > 0 else .2; bombilla(E.b1, (.35, 0, 1.93), 26 * p * k, RO); foco(E.k1, (2.3, 1.1, 1.9), (-.1, 0, 1.4), 26, CAL, .8); foco(E.k2, (2.0, -1.3, 1.2), (-.1, 0, 1.4), 15, FRI, 1.); foco(E.k3, (-.85, .1, 1.95), (0, 0, 1.3), 12, RO, .8); bombilla(E.b2, (.5, .55, 1.0), 60 * blanco, (255, 250, 236))
def _creeper(E, t, x, y, g, tiembla=.5, **p): c = E.c; w = math.sin(t * 47) * tiembla; c.en(x + .010 * w, y + .012 * math.sin(t * 39) * tiembla, 0, g); d = dict(tor=(0, 2 * w), cab=(0, 3 * w, 2 * w)); d.update(p); c.pose(**d)
def _hincha(E, k): E.c.cad.scale = (1 + .16 * k, 1 + .16 * k, 1 + .05 * k)
def p10(E): _dentro(E); E.c.ver(False)
def m10(E, t, d):
    """Dentro, a oscuras: respiras. Te has librado."""
    s = E.s; k = en(t, .1, .7); s.en(-.35, -.45, 0, 6); r = math.sin(t * 3); s.pose(braI=(52, -24), antI=74, braD=(52, -24), antD=74, tor=(-4 + 2 * r, 0), cab=(-6 + 8 * k, 6, 4)); s.cara(susto=.3 * (1 - k), parp=en(t, .25, .5) * (1 - en(t, .85, .95)), boca=.22 * k)
    _luces(E, t, 'p10'); E.mira((me(2.4, 1.95, su(t / d)), me(-.35, -.42, su(t / d)), 1.62), (-.35, -.45, 1.55), 27, -2)
def p11(E): _dentro(E)
def m11(E, t, d):
    """Tsss. Algo se enciende a tu lado: la camara se aparta y hay una cara verde."""
    s = E.s; k = en(t, .12, .55); z = .5 + .5 * math.sin(t * 40); s.en(-.35, -.45, 0, 6); s.pose(braI=(52, -24), antI=74, braD=(52, -24), antD=74, tor=(-3, 0), cab=(2, me(4, 34, en(t, .35, .7)))); s.cara(susto=me(.3, 1, k), mira=me(0, 1, en(t, .1, .25)), boca=.5 * en(t, .5, .7))
    _creeper(E, t, -.30, .52, -8, .8); E.c.cara(); _hincha(E, .25 * z); _luces(E, t, 'p11', 1, .35 + .5 * z * en(t, .05, .3)); E.mecha(t, (.05, .5, 1.0), .9); y = me(-.42, .05, k); E.mira((me(1.95, 2.35, k), y, 1.5), (-.35, y, me(1.52, 1.42, k)), me(27, 24, k), me(-2, 3, k))
def p12(E): _dentro(E)
def m12(E, t, d):
    """Os mirais. Gritais los dos."""
    s = E.s; k = en(t, .25, .42); w = math.sin(t * 34) * k; s.en(-.35, -.50 - .06 * k, 0, me(14, 58, en(t, 0, .25))); s.pose(braI=(me(40, 152, k), 20), antI=40, braD=(me(40, 152, k), 20), antD=40, tor=(-10 * k, 2 * w), cab=(-4, 3 * w)); s.cara(susto=1, boca=me(.2, 1, k))
    _creeper(E, t, -.35, .56 + .06 * k, me(-14, -58, en(t, 0, .25)), .5 + k, cab=(-14 * k, 4 * w, 3 * w)); E.c.cara(pena=k); _luces(E, t, 'p12', 1.2, .25); E.mira(Vector((3.25, .05, 1.35)) + temblor(t, .004 + .035 * k), (-.35, .03, 1.40), 25, me(3, -4, k))


def p13(E): E.base('dia', ('mundo', 'nubes', 'caja', 'rs', 'rc'), 'g')
def m13(E, t, d):
    """Fuera: la caja pega un bote y sale otro reloj al lado del tuyo. La camara se va al suyo y luego al tuyo: marcan lo mismo."""
    G = .16; k = max(0, t - G); e = 1.25 * (1 - math.exp(-k * 14) * math.cos(k * 26)) if t > G else .001; n = quedan(E, 'p13', t); b = golpe(t, G, .25); E.caj.rotation_euler = (rad(3 * b * math.sin(t * 40)), 0, 0); E.caj.location.z = -.0625 + .12 * b * abs(math.sin(t * 22))
    E.g.en(2.3, -1.3 - 2.2 * max(0, t - .2), 0, -90); E.g.pose(ala=60 * abs(math.sin(t * 24)) * (t > .2), pI=40 * math.sin(t * 24) * (t > .2), pD=-40 * math.sin(t * 24) * (t > .2))
    q = su(t / d); a, c = en(t, .50, .95), en(t, 1.40, 1.80); luz3(E, (0, 0), 1.5, 1.4); y = me(0, me(1.0, -1.0, c), a); E.mira(Vector((me(10.2, 6.6 - .5 * q, a), me(-1.4, y * .8, a), me(2.1, 3.3, a))) + temblor(t, .004 + .05 * b), (me(0, .9, a), y, me(2.5, 3.75, a)), 27, me(-3, me(3, -3, c), a)); E.sobre('s', t, n, pos=(.9, me(0, -.96, en(t, G - .1, G + .15)), 3.65), esc=1.4); E.sobre('c', t, n, pos=(.9, .96, 3.65), esc=1.12 * e)


def p14(E): _dentro(E); E.s.ver(False)
def m14(E, t, d):
    """Tiembla. Tiene mas miedo que tu."""
    q = su(t / d); _creeper(E, t, -.35, .2, -6, 1.6, cab=(10 + 2 * math.sin(t * 50), 7 * math.sin(t * 43), 4 * math.sin(t * 37))); E.c.cara(pena=1, parp=parpadeo(t, .45)); _hincha(E, .15 + .15 * math.sin(t * 18)); _luces(E, t, 'p14', 1, .2); E.mira((me(1.7, 1.35, q), me(.1, .18, q), me(1.25, 1.36, q)), (-.35, .2, me(1.25, 1.34, q)), 25, me(4, -2, q))
def _abrazo(E, t, k, p=1.):
    """Lo rodeas con los dos brazos y apoyas la cabeza."""
    s = E.s; w = math.sin(t * 44) * .6 * p; s.en(-.35, me(-.62, -.28, k), 0, me(50, 78, k)); s.pose(braI=(me(40, 56, k), me(30, -6, k)), antI=me(20, 26, k), braD=(me(40, 50, k), me(30, -16, k)), antD=me(20, 40, k), tor=(me(0, 10, k), 0), cab=(me(0, 14, k), me(-20, -38, k), me(0, 10, k))); _creeper(E, t, -.35, .42, me(-40, -64, k), 1.2 * p, cab=(4, me(10, 34, k) + 2 * w, -8 * k))
def p15(E): _dentro(E)
def m15(E, t, d):
    """Y te abrazas a el."""
    k = en(t, .12, .55); _abrazo(E, t, k); E.s.cara(susto=.4 * (1 - k), pena=.9, parp=en(t, .6, .8)); E.c.cara(pena=1, parp=.9 * en(t, .75, .95)); _luces(E, t, 'p15', 1.1, .15); q = su(t / d); E.mira((me(2.5, 2.1, q), me(.3, .15, q), 1.45), (-.35, .06, me(1.3, 1.42, q)), 24, me(-3, 1, q))


def p16(E): E.base('dia', ('mundo', 'nubes', 'caja', 'rs', 'rc'), 'pb')
def m16(E, t, d):
    """Tres: los dos relojes, desde abajo."""
    n = quedan(E, 'p16', t); luz3(E, (0, 0), 1.5, 1.4); E.mira(Vector((me(7.4, 6.8, t / d), -.6, 2.2)) + temblor(t, .012), (.5, 0, 3.05), 25, -5); [E.sobre(k, t, n, pos=(.9, y, 3.65), esc=1.18) for k, y in (('s', -.82), ('c', .82))]
    for q, x, y, g in ((E.p, -3.4 - 3 * t, 1.9, 180), (E.b, -3.0 - 3 * t, -2.4, 190)): q.en(x, y, 0, g); corre(q, t * 18, braI=(160, 20), braD=(160, 20))
def p17(E): _dentro(E)
def m17(E, t, d):
    """Dos: dos caras con los ojos cerrados."""
    _abrazo(E, t, 1, 1.3); E.s.cara(pena=1, parp=.96, boca=.2); E.c.cara(pena=1, parp=.95); z = .5 + .5 * math.sin(t * 16); _hincha(E, .3 + .3 * z); _luces(E, t, 'p17', 1.3, .2 + .5 * z); E.mira(Vector((1.35, .10, 1.52)) + temblor(t, .010), (-.35, .07, 1.50), 27, 4)
def p18(E): E.base('dia', ('mundo', 'nubes', 'caja', 'rs', 'rc'), 'pbwn')
def m18(E, t, d):
    """Uno... cero. La caja tiembla, todos al suelo detras de la vaca. Y silencio."""
    n = quedan(E, 'p18', t); v = max(0, min(1, n)) if n > 0 else 0; z = t if n > 0 else 0; E.caj.rotation_euler = (rad(1.6 * math.sin(z * 46)) * (n > 0), rad(1.2 * math.sin(z * 39)) * (n > 0), 0); E.caj.location.z = -.0625 + .05 * abs(math.sin(z * 31)) * (n > 0)
    E.w.en(3.0, 1.75, 0, 175); E.w.pose(cab=(0, 12)); E.w.mastica(t); q = su(t / d)
    for s, x, y, g in ((E.p, 4.1, 1.35, 180), (E.n, 4.0, 2.2, 175)): s.en(x, y, 0, g); s.pose(braI=(125, 24), antI=95, braD=(125, 24), antD=95, tor=(30, 0), alto=-5, musI=(70, 6), musD=(70, 6), cab=(14, 0))
    E.b.en(3.6, -1.9, 0, 165); E.b.pose(braI=(125, 24), antI=95, braD=(125, 24), antD=95, tor=(30, 0), alto=-5, musI=(70, 6), musD=(70, 6))
    luz3(E, (0, 0), 1.5, 1.4); E.mira(Vector((me(11.4, 10.6, q), -1.1, 2.0)) + temblor(t, .012 * (n > 0)), (0, .1, 2.05), 25, 2); [E.sobre(k, t, n, pos=(.9, y, 3.65), esc=1.4) for k, y in (('s', -.96), ('c', .96))]


def p19(E): _dentro(E)
def m19(E, t, d):
    """Nadie explota. Abres un ojo; el, otro. Se desinfla."""
    k = en(t, .35, .55); _abrazo(E, t, 1, .5 * (1 - k)); s, c = E.s, E.c; s.cara(pena=.7 * (1 - k), susto=.5 * k, parp=.96 * (1 - k)); c.cara(pena=1 - .6 * k, parp=.95 * (1 - en(t, .6, .78))); _hincha(E, .35 * (1 - en(t, .1, .5))); E.hu.en(E.cam, t * 1.1, (-.1, .55, 1.62), (.10, .10), .5, .28, .5 * (t > .05)); _luces(E, t, 'p19', .5, .25); E.b1.data.energy = 4; q = su(t / d); E.mira((me(1.5, 1.95, q), .10, 1.5), (-.35, .07, me(1.48, 1.42, q)), 26, me(3, -1, q))


def p20(E): E.base('dia', ('mundo', 'nubes', 'caja', 'rs', 'rc'), 'scpbnw')
def m20(E, t, d):
    """Las cuatro paredes caen hacia fuera y os da el sol: seguis abrazados."""
    h = [en(t, a, a + c) ** 1.6 for a, c in ((.0, .32), (.20, .5), (.14, .5), (.10, .5))]; E.abre(h); k = su(t / .5); E.tec.location = (-5 * k, 0, 2 + 2.2 * math.sin(math.pi * .8 * k) - .2 * k); E.tec.rotation_euler = (0, rad(-150 * k), 0); E.ens(E.tec, t < .5); _abrazo(E, t, 1, 0); g = en(t, .7, 1.1)
    E.s.cara(susto=.5, pena=.8, parp=parpadeo(t, .9), boca=.3 * g); E.c.cara(pena=.4 * (1 - g))
    if t > .3: E.nube_de(t - .3, (2.6, 0, -.1), .7, 1.5)
    for s, x, y, a in ((E.p, -3.2, 2.4, -40), (E.b, -3.3, -2.5, 40), (E.n, -4.0, -.9, 15)): quieto(s, x, y, a, t, x, braI=(150, 20), braD=(150, 20)); s.cara(susto=.8, boca=.5)
    E.w.en(-4.6, 1.3, 0, -20); E.w.pose(); E.w.mastica(t); q = su(t / d); luz3(E, (0, 0), 1.3); E.mira(Vector((me(8.2, 4.8, q), me(-1.2, -.5, q), me(3.1, 1.6, q))) + temblor(t, .004 + .05 * golpe(t, .32, .25)), (-.2, 0, me(1.9, 1.8, q)), 26, me(4, -1, q)); [E.sobre(a, t, 0, pos=(me(.9, -.3, v), me(1.6, 1, v) * y, me(3.65, 2.72, v)), esc=me(1.4, .88, v), late=False) for a, y in (('s', -.58), ('c', .58)) for v in (en(t, .05, .6),)]
def p21(E): E.base('dia', ('mundo', 'nubes', 'caja', 'rs', 'rc'), 'sc'); E.abre(1); E.ens(E.tec, False)
def m21(E, t, d):
    """Mirais los dos ceros. Os mirais."""
    s, c = E.s, E.c; k = en(t, .45, .75); s.en(-.3, -.46, 0, 10); s.pose(braI=(40, 26), antI=40, braD=(10, 6), antD=14, cab=(me(-26, -2, k), me(6, 32, k))); s.cara(susto=.5 * (1 - k) + .15, pena=.8, boca=.35 * k); c.en(-.3, .48, 0, -10); c.pose(cab=(me(-28, -4, k), me(-4, -16, k)), tor=(0, 0)); c.cara(parp=parpadeo(t, 1.25)); q = su(t / d); luz3(E, (0, 0), 1.3); E.mira((me(4.1, 3.7, q), me(.6, .1, q), 1.5), (-.3, .02, 1.90), 25, me(-3, 1, q)); [E.sobre(a, t, 0, pos=(-.3, y, 2.62), esc=.76, late=False) for a, y in (('s', -.50), ('c', .50))]


def p22(E): E.base('ocaso', ('mundo', 'nubes', 'banco', 'rs', 'rc', 'rv', 'rh'), 'scvh'); E.ban.location = (0, 0, -.0625); E.ban.scale = (1, .86, 1)
def m22(E, t, d):
    """Al atardecer, los cuatro en el mismo banco, a cero. Le pasas el brazo por encima."""
    k = en(t, .1, .6); _sienta(E.v, 0, -1.62, 4, braI=(30, 12), antI=30, cab=(0, 12 + 3 * math.sin(t * 3), 8)); _sienta(E.h, 0, -.74, -4, braD=(30, 12), antD=30, cab=(0, -12, -8)); [q.cara(boca=.35, parp=parpadeo(t, .5 + .3 * i)) for i, q in enumerate((E.v, E.h))]
    s, c = E.s, E.c; _sienta(s, 0, .20, 6, panI=-80, panD=-80, braI=(me(30, 62, k), me(8, 62, k)), antI=20, cab=(0, me(0, 30, k), 6 * k)); s.cara(boca=.3, pena=.6, susto=.1, parp=parpadeo(t, 1.0)); c.en(.02, 1.14, .50, -6); c.pose(cab=(-4, -22 * k, -8 * k), p0=60, p1=60, p2=20, p3=20, alto=-2); c.cara(parp=parpadeo(t, .8))
    q = su(t / d); luz3(E, (0, 0), 1.3, 1.1, (255, 200, 150), (200, 190, 255)); E.mira((me(7.6, 7.0, q), me(-1.1, .3, q), 1.6), (0, me(-.3, -.22, q), 1.70), 26, me(2, -1, q)); [E.sobre(a, t, 0, pos=(0, y, z), esc=.72, late=False) for a, y, z in (('v', -1.62, 2.34), ('h', -.74, 2.34), ('s', .20, 2.20), ('c', 1.14, 2.52))]


def p23(E): E.base('ocaso', ('mundo', 'nubes', 'mostrador', 'rp', 'rq', 'pan'), 'psc'); E.mos.location = (.75, 0, -.0625); E.ens(E.r['q'].o, False)
def m23(E, t, d):
    """El panadero, solo detras de su mostrador: 41 anos. Os ve llegar y su reloj salta a 0:19."""
    G = d * .50; p = E.p; k = en(t, G - .05, G + .25); p.en(-.1, 0, 0, 0); r = math.sin(t * 2.5); p.pose(braI=(me(40, 150, k), me(-10, 20, k)), antI=me(60, 30, k), braD=(me(40, 150, k), me(-10, 20, k)), antD=me(60, 30, k), tor=(me(7, -3, k), 0), cab=(me(4, -14, k), 4 * r)); p.cara(pena=1 - k, susto=.9 * k, boca=.5 * k, parp=parpadeo(t, .3)); E.pan.location = (.75, .62, 1.06); E.pan.rotation_euler = (0, 0, .4); si = t >= G
    E.ens(E.r['p'].o, not si); E.ens(E.r['q'].o, si); s, c = E.s, E.c; x = me(3.2, 1.85, su(t / d)); s.en(x, -1.12, 0, 168); s.pose(braD=(14, 6), antD=10, braI=(150, 16 + 14 * math.sin(t * 13)), antI=12, musI=18 * math.sin(t * 8), musD=-18 * math.sin(t * 8)); c.en(x, 1.20, 0, 190); c.anda(t * 9, .6)
    q = su(t / d); luz3(E, (0, 0), 1.25, 1., (255, 206, 160), (200, 190, 255)); E.mira((me(5.0, 3.9, q), me(.15, -.5, q), me(1.55, 1.3, q)), (0, 0, me(1.85, 2.0, q)), 27, me(2, -3, q)); 
    if si: E.sobre('q', t, 19, pos=p.raiz.location + Vector((0, 0, 2.68)), esc=1 + .5 * golpe(t, G, .15))
    else: E.sobre('p', t)


def _dos(m):
    """Dos pasadas: lo que mira a la camara (relojes, humo) usa la del fotograma y no la del plano anterior."""
    def f(E, t, d): m(E, t, d); m(E, t, d)
    return f
PLANOS = {'p%02d' % k: (globals()['p%02d' % k], _dos(globals()['m%02d' % k])) for k in range(1, 24)}
