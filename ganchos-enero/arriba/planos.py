# En esta aldea, si miras arriba, te caes hacia arriba. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
# La aldea de arriba se rueda en el suelo de siempre (es la misma malla) con la luz 'arriba'; un giro de camara de 180 la cuelga del techo.
import bpy, math, random, numpy as np
from mathutils import Vector
import cielo
from cielo import ALTO
from comun import *
import comun

FRASES = ["In this village, if you look up, you fall up.", "And a little boy just asked you to look.", "His mother fell last night.", "So you tie a rope to your waist. And you look up.", "The ground lets go of you.", "You pass the birds. You pass the clouds. And then, you land.",
          "There's another village up here. Upside down.", "Everyone who ever fell is still alive.", "But they have a rule too. Never look down.", "So nobody ever went home.", "And your rope only holds one.", "So you send her home.", "And her son looks up, to thank you."]
PAUSA = [.2, .25, .3, .25, .2, .35, .25, .3, .3, .3, .3, .35, 0]
BLOQUES = [(0, 2), (3, 5), (6, 9), (10, 12)]
ENTRA = [0, (0, 1.20, 0), 1, 2, 3, (3, 1.25, 0), 4, 5, (5, 1.0, 0), (5, 2.42, 0), 6, 7, 8, (8, 1.08, 0), 9, 10, 11, 12, (12, 1.05, 0)]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .6)
construir = cielo.Cielo
CAL, FRI, ROS, NAR = (255, 226, 190), (190, 214, 255), (255, 200, 236), (255, 184, 120)
SUEL = .75                                                                        # segundo en que se le va el pie a la madre


def gacha(s, x, y, g, t, f=0., k=1., **p):
    """Un vecino que no levanta la vista del suelo: hombros encogidos y una mano de visera."""
    s.en(x, y, 0, g); r = math.sin(t * 2.2 + f); d = dict(braI=(16 + 3 * r, 8), braD=(me(16, 128, k), me(8, -20, k)), antD=me(6, 34, k), antI=10, tor=(9 + 1.5 * r, 0), cab=(34 + 2 * r, 5 * math.sin(t * 1.3 + f)), musI=2, musD=-2); d.update(p); s.pose(**d); s.cara(pena=.8, parp=.35 + .65 * parpadeo(t, .4 + f % 1, 1.5 + f % 1))
def cae(s, x, y, z, g, t, k=1., inc=0., lado=0., **p):
    """Alguien que se cae al cielo: patalea y manotea."""
    s.en(x, y, z, g); s.raiz.rotation_euler = (rad(lado), rad(inc), rad(g)); a, b = math.sin(t * 13), math.sin(t * 11 + 1)
    d = dict(braI=(70 + 34 * a, 40), braD=(70 - 34 * b, 40), antI=20, antD=20, musI=30 * b * k, musD=-30 * b * k, tor=(4, 6 * a), cab=(-10, 0)); d.update(p); s.pose(**d)
def corre(s, f, k=1., **p): s_ = math.sin(f) * k; d = dict(musI=46 * s_, musD=-46 * s_, braI=(-50 * s_ + 14, 6), braD=(50 * s_ + 14, 6), tor=(14, 6 * s_), cab=(14, -6 * s_)); d.update(p); s.pose(**d)
def luz3(E, c, k=1., a=CAL, b=FRI, z=2.4):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y = c; foco(E.k1, (x + 3.0, y + 2.4, z + 1.2), (x, y, 1.2), 190 * k, a, 1.6); foco(E.k2, (x + 2.6, y - 2.8, z), (x, y, 1.1), 90 * k, b, 2.); foco(E.k3, (x - 3.0, y + .8, z + 1.8), (x, y, 1.6), 170 * k, b, 1.2)


def p01(E): E.base('ocaso', ('mundo', 'capa', 'nubes', 'zap0', 'zap1', 'solp'), 'mnabc'); E.calza(1, E.m, 'I')
def m01(E, t, d):
    """Al atardecer una mujer se cae hacia el cielo y su hijo la sujeta de un pie, con los ojos cerrados. Se le va: solo le queda el zapato."""
    m, n = E.m, E.n; T = max(0., t - SUEL); f = min(t, SUEL); tir = f / SUEL; up = .16 + .20 * tir + .04 * math.sin(t * 17);
    if T == 0:                                                                 # el nino cuelga del pie: ella tira de el hacia arriba
        n.en(0, 0, up, 0); E.estira(n, 1.35, 'braI', 'braD'); E.estira(m, 1.45 + .2 * tir, 'musD'); n.raiz.rotation_euler = (rad(-12 + 5 * math.sin(t * 11)), rad(-4), 0); n.pose(braI=(178, -8), braD=(178, -8), antI=4, antD=4, musI=(18 * math.sin(t * 16), 6), musD=(-18 * math.sin(t * 16), 6), tor=(-4, 0), cab=(20, 6 * math.sin(t * 14))); n.cara(parp=1, pena=1, boca=1)
        zm = up + 1.62 + .15 * tir
    else:                                                                      # cae sentado con el zapato
        c = min(1, T / .22); E.estira(n, 1, 'braI', 'braD'); E.estira(m, 1, 'musD'); n.en(-.10 * c, 0, (up * (1 - c * c)) if c < 1 else 0, 0); q = en(T, .1, .3); n.pose(musI=me(8, 84, q), musD=me(8, 80, q), alto=-10.5 * q, braI=me(150, 62, sal(T / .3)), braD=me(150, 62, sal(T / .3)), antI=26, antD=26, tor=(me(-10, 12, q), 0), cab=(me(14, 26, q), 0)); n.cara(parp=1 - en(T, .3, .4), susto=en(T, .3, .5), pena=1, boca=.7)
        zm = .36 + 1.77 + 1.2 * T + 9.5 * T * T
    cae(m, .0, .22, zm, 0, t, 0, 6, -16 + 6 * math.sin(t * 7), musD=(4 + 6 * math.sin(t * 15), 0), musI=(34 + 26 * math.sin(t * 13), 8), braI=(30 + 26 * math.sin(t * 14), 34), braD=(36 + 24 * math.sin(t * 12 + 1), 30), cab=(34, 8 * math.sin(t * 6)), tor=(16, 0)); m.cara(susto=1, pena=1, boca=1)
    if T == 0: E.calza(0, m, 'D')
    else: bpy.context.view_layer.update(); c = (n.manoI.matrix_world.translation + n.manoD.matrix_world.translation) / 2; E.suelta(0, c + Vector((.04, 0, -.10)), (0, -10, 0), 1.)
    gacha(E.a, -2.3, 1.55, -20, t, 0, 1); gacha(E.b, -3.0, -1.25, 25, t, 2, 1); gacha(E.c, -5.2, .7, 5, t, 4, 1)
    E.sube(t + .55, (.1, 0, 0), 1.5, 3.4); E.astro(E.solp, 168, 9); luz3(E, (0, 0), 1.25, NAR, FRI); foco(E.k4, (1.8, -.6, .3), (.1, 0, 2.6), 60, CAL, 1.)
    q = en(t, SUEL, d); E.mira(Vector((me(4.9, 4.6, q), me(-1.5, -1.3, q), me(.72, .62, q))) + temblor(t, .02 + .05 * golpe(t, SUEL)), (0, .18, me(1.85, 2.35, q)), me(25, 24, q), me(-3, 2, q))


def p02(E): E.base('ocaso', ('mundo', 'zap1'), 'mnabc'); E.calza(1, E.m, 'I')
def m02(E, t, d):
    """Desde el cielo: ella sube hacia la camara y la aldea se hace pequena. Ha mirado arriba."""
    q = t / d; z = 5 + 11 * q * q + 5 * q; cae(E.m, 0, .1, z, -90 + 40 * q, t, 1.2, 10, 8, braI=(150 + 24 * math.sin(t * 12), 24), braD=(146 + 24 * math.sin(t * 13), 24), cab=(-62, 6 * math.sin(t * 8)), tor=(-8, 0)); E.m.cara(susto=1, pena=1, boca=1)
    E.n.en(0, 0, 0, 0); E.n.pose(musI=84, musD=80, alto=-10.5, braI=62, braD=62, tor=(12, 0), cab=(30, 0)); gacha(E.a, -2.3, 1.55, -20, t); gacha(E.b, -3, -1.25, 25, t, 2); gacha(E.c, -5.2, .7, 5, t, 4)
    foco(E.k1, (2.5, 2.5, z + 6), (0, 0, z + 1.6), 420, NAR, 2.); foco(E.k2, (-2.5, -2.5, z + 5), (0, 0, z + 1), 200, FRI, 2.); foco(E.k3, (4, -4, 8), (0, 0, 0), 900, CAL, 5.); foco(E.k4, (-6, 4, 7), (-3, 0, 0), 600, CAL, 5.)
    zc = 9.6 + 13.5 * q * q + 5 * q; E.mira(Vector((-.9, -1.3, zc)) + temblor(t, .03), (.15, .3, z), 21, 30 * q - 10)


def _tira(E, t):
    """Steve y el nino que le tira de la manga sin levantar la cabeza."""
    s, n = E.s, E.n; tir = abs(math.sin(t * 9)) * en(t, .05, .2); n.en(.16, -.92, 0, 48); n.pose(braI=(62 + 10 * tir, 16), antI=12 + 16 * tir, braD=(me(20, 172, sal((t - .35) / .3)), 26), antD=4, tor=(4 - 8 * tir, 0), cab=(24, -14)); n.cara(pena=1, parp=.25 + .75 * parpadeo(t, .6, 1.7))
    s.en(0, 0, 0, 0); s.pose(braD=(10 + 14 * tir, 26 + 8 * tir), antD=18, braI=(4, 6), antI=8, tor=(8, -10 - 6 * tir), cab=(22, -48)); s.cara(pena=.6, mira=-.4, parp=parpadeo(t, .9))
def p03(E): E.base('dia', ('mundo',), 'snabc')
def m03(E, t, d):
    """El nino le tira de la manga y senala al cielo sin mirarlo."""
    _tira(E, t); gacha(E.a, -3.4, 1.3, 10, t); gacha(E.b, -4.6, -1.0, -15, t, 2); gacha(E.c, -6.4, .4, 5, t, 4); luz3(E, (0, -.3), 1.); q = su(t / d); c = d * .54
    if t < c: E.mira(Vector((me(3.9, 3.5, q), me(-1.9, -1.7, q), me(1.05, 1.1, q))) + temblor(t, .006), (0, -.36, 1.12), 30, -2)
    else: q = (t - c) / (d - c); E.mira((me(2.35, 2.1, q), me(-.75, -.8, q), me(.80, .72, q)), (.1, -.78, me(1.10, 1.16, q)), 30, 4)


def p04(E): E.base('dia', ('mundo', 'zap0'), 'snabc')
def m04(E, t, d):
    """El zapato en sus manos; Steve se agacha y lo coge."""
    s, n = E.s, E.n; q = su(t / d); e = en(t, d * .35, d * .7); n.en(0, -.55, 0, 0); n.pose(braI=(50 + 6 * e, 0), braD=(50 + 6 * e, 0), antI=30, antD=30, tor=(6, 0), cab=(26 + 3 * math.sin(t * 9), 0)); n.cara(pena=1, parp=.3 + .7 * parpadeo(t, .5))
    s.en(-.15, .42, 0, -28); s.pose(alto=-5.5, musI=76, panI=-92, musD=-10, panD=-78, tor=(16, -14), cab=(20, -20), braD=(me(20, 66, e), me(6, -22, e)), antD=me(10, 26, e), braI=30, antI=30); s.cara(pena=1, mira=-.5)
    bpy.context.view_layer.update(); c = (n.manoI.matrix_world.translation + n.manoD.matrix_world.translation) / 2; E.suelta(0, c + Vector((.16, -.02, me(-.14, -.10, e))), (0, -10, -40), 1.05); gacha(E.a, -3.4, 1.7, 10, t); gacha(E.b, -4.6, -1.6, -15, t, 2); gacha(E.c, -6.4, .4, 5, t, 4)
    luz3(E, (0, -.4), .9); E.mira((me(2.5, 2.2, q), me(-1.25, -1.1, q), me(1.02, .98, q)), (.16, -.34, me(.84, .82, q)), 32, me(-3, 2, q))


POSTE = (3.5, 2.5)
def p05(E): E.base('dia', ('mundo',), 'sn')
def m05(E, t, d):
    """Se ata: tira del nudo del poste con todo el cuerpo y se aprieta la vuelta de la cintura."""
    s = E.s; c = d * .5; E.n.en(1.0, .2, 0, 40); E.n.pose(cab=(32, 0), braI=(60, -14), braD=(60, -14), antI=40, antD=40, tor=(6, 0)); E.n.cara(pena=1, parp=.3)
    if t < c:
        k = abs(math.sin(t * 7.5)); s.en(2.35, 1.55, 0, 40); s.pose(braI=(62 - 12 * k, -10), braD=(56 - 20 * k, -10), antI=20 + 30 * k, antD=24 + 40 * k, tor=(6 - 20 * k, 0), cab=(20, 0), musI=28, panI=-14, musD=-22, panD=-10); s.cara(enfado=.6, pena=.2); bpy.context.view_layer.update(); h = (s.manoI.matrix_world.translation + s.manoD.matrix_world.translation) / 2
        E.cinto(s); N = 10; P = [(POSTE[0] + .16 * math.cos(a), POSTE[1] + .16 * math.sin(a), 1.12 + .03 * k_) for k_, a in enumerate(np.linspace(0, 5.6, 12))]; E.cu.por(P + [tuple(Vector(P[-1]).lerp(h, u)) for u in np.linspace(.09, 1, 11)])
        luz3(E, (2.9, 2.), 1.); q = t / c; E.mira(Vector((me(5.3, 5.0, q), me(.05, .3, q), me(1.35, 1.25, q))) + temblor(t, .012 * k), (2.78, 1.85, 1.12), 24, me(4, 0, q)); return
    t -= c; d -= c; q = t / d; k = en(t, .1, .26) - .4 * en(t, .3, .5) + .4 * en(t, .5, .62); s.en(1.9, 1.0, 0, 0); s.pose(braI=(me(46, 34, k), me(-24, 16, k)), braD=(me(46, 34, k), me(-24, 16, k)), antI=me(62, 74, k), antD=me(62, 74, k), tor=(4 + 4 * k, 0), cab=(26, 0)); s.cara(enfado=.5, pena=.3); E.cinto(s, (POSTE[0], POSTE[1], 1.1), .5)
    luz3(E, (1.9, 1.0), 1.); E.mira(Vector((me(4.3, 3.9, q), me(.2, .4, q), me(1.0, 1.1, q))) + temblor(t, .02 * golpe(t, .26)), (1.9, .95, me(1.02, 1.25, q)), 31, me(-5, 0, q))


def p06(E): E.base('dia', ('mundo', 'nubes', 'capa'), 's')
def m06(E, t, d):
    """Levanta la vista: la cara entera sube y la luz del cielo le entra en los ojos."""
    s = E.s; k = en(t, d * .18, d * .62); s.en(1.9, 1.0, 0, 0); s.pose(cab=(me(34, -40, k), 0), tor=(me(8, -5, k), 0), braI=(16, 10), braD=(16, 10), antI=30, antD=30); s.cara(susto=en(t, d * .5, d * .75), pena=1 - .5 * k, parp=(1 - en(t, d * .12, d * .3)) * .9); E.cinto(s)
    foco(E.k1, (3.4, 1.8, 3.4), (1.9, 1, 1.7), me(20, 150, k), FRI, 1.); foco(E.k2, (3.4, -.4, 1.2), (1.9, 1, 1.6), 40, CAL, 1.4); foco(E.k3, (.4, 2.2, 3.), (1.9, 1, 1.7), 120, FRI, 1.)
    q = su(t / d); E.mira(Vector((me(3.65, 3.25, q), me(.82, .92, q), me(1.62, 1.95, k))) + temblor(t, .01 * k), (1.9, 1.0, me(1.62, 1.74, k)), 34, me(3, -3, q))


def p07(E): E.base('dia', ('mundo',), 'snab')
def m07(E, t, d):
    """Los pies se despegan; la cuerda se levanta con el y el nino se tapa los ojos."""
    s, n = E.s, E.n; u = max(0, t - .18); z = .42 * u + .42 * u * u; tip = en(t, 0, .18); cae(s, 1.9, 1.0, z + .0, 0, t, en(t, .2, .5) * 1.1, me(0, 12, en(t, .2, .8)), 4 * math.sin(t * 6), braI=(me(20, 92, tip) + 24 * math.sin(t * 13), 44), braD=(me(20, 88, tip) - 24 * math.sin(t * 12), 44), cab=(-34, 0)); s.cara(susto=1, pena=1, boca=.8)
    E.cinto(s, (POSTE[0], POSTE[1], 1.1), max(.04, .55 - z * .5)); n.en(.7, -.35, 0, 30); n.pose(braI=(112, -26), braD=(112, -26), antI=44, antD=44, tor=(14, 0), cab=(24, 0)); n.cara(parp=1, pena=1); gacha(E.a, -2.3, 1.55, -20, t); gacha(E.b, -3, -1.25, 25, t, 2)
    E.sube(t + .35, (1.9, 1.0, 0), 1.3, 3.2); luz3(E, (1.8, .8), 1.); q = t / d; E.mira(Vector((me(4.5, 4.3, q), me(-.1, .1, q), .16)) + temblor(t, .02 * golpe(t, .2)), (1.7, .85, me(.72, 1.0 + z, q)), 23, me(-6, 3, q))


def p08(E): E.base('dia', ('mundo', 'capa', 'gal0', 'gal1', 'gal2'), 's')
def m08(E, t, d):
    """Sube dando vueltas entre gallinas; se agarra a una y las dos siguen subiendo."""
    s = E.s; q = t / d; z = 10 + 9 * q; cae(s, 1.9, 1.0, z, 20 + 40 * q, t, 1.2, 14, 14 * math.sin(t * 5), cab=(-20, 14 * math.sin(t * 7)), braD=(me(70, 104, en(t, .35, .6)), -4), antD=10); s.cara(susto=1, pena=1, boca=.9); E.cinto(s, (POSTE[0], POSTE[1], 1.1), 0)
    bpy.context.view_layer.update(); h = s.manoD.matrix_world.translation; k = en(t, .25, .55); p = Vector((3.2, -1.2, z - 1.6 + 5 * t)); E.gal[0].en(p.lerp(h + Vector((.1, -.05, .12)), k), 120 + 90 * k + 20 * math.sin(t * 16), t, 44)
    E.gal[1].en((2.9, 2.5, 15.6 - 1.2 * t), 200, t, 38); E.gal[2].en((.3, 1.9, 13.6 + .8 * t), -40, t + .4, 41)
    foco(E.k1, (5, 3, z + 4), (1.9, 1, z + 1), 420, CAL, 2.); foco(E.k2, (4, -2.5, z + 1), (1.9, 1, z + 1), 200, FRI, 2.); E.mira(Vector((me(5.1, 4.9, q), me(-.9, -.5, q), z + me(3.3, 2.5, q))) + temblor(t, .03), (1.95, .95, z + .95), 25, me(-10, 8, q))


def p09(E): E.base('dia', ('mundo', 'otro', 'capa', 'bocado'), 's')
def m09(E, t, d):
    """Atraviesa la nube y la camara se da la vuelta con el: lo que era arriba pasa a ser abajo."""
    s = E.s; q = t / d; k = en(t, d * .36, d * .72); ambiente(E, 'dia', 'arriba', k); z = me(22, 40, su(q)); s.en(0, 0, z, 0); s.raiz.rotation_euler = (rad(8 * math.sin(t * 5)), rad(me(10, 176, k)), rad(0)); a, b = math.sin(t * 13), math.sin(t * 11)
    s.pose(braI=(80 + 30 * a, 44), braD=(80 - 30 * b, 44), antI=20, antD=20, musI=26 * b, musD=-26 * b, cab=(-20, 10 * a)); s.cara(susto=1, pena=1, boca=.9); E.bocado.location = (.2, -.2, 31.2); E.cu.en((-.2, 0, z + .8), (0, 0, z - 14), 0); E.cinto(s)
    foco(E.k1, (4, 2, z + 4), (0, 0, z + .8), 300, CAL, 2.); foco(E.k2, (4, -2.5, z - 2), (0, 0, z + .8), 200, ROS, 2.); E.mira(Vector((me(4.4, 4.0, q), -.7, z + me(-1.2, 2.4, q))) + temblor(t, .03), (0, 0, z + .9), 25, me(0, 172, k))


def _sube_cuerda(E, s, lejos=30.): c = s if isinstance(s, Vector) else E.cinto(s); E.cu.en(c, (c.x + .3, c.y + .2, c.z + lejos), 0)
def p10(E): E.base('arriba', ('mundo', 'otro', 'capa'), 's')
def m10(E, t, d):
    """Cae de bruces contra el suelo de la otra aldea."""
    s = E.s; G = .30; T = max(0, t - G); g = golpe(t, G, .4)
    if T == 0: cae(s, 0, 0, 7.5 * (1 - (t / G) ** 1.4) + .1, 0, t, 1.2, 40, 0, cab=(-10, 0)); s.cara(susto=1, pena=1, boca=1)
    else: r = en(T, .20, .46); b = abs(math.sin(min(1, T / .22) * math.pi)) * .10; s.en(0, 0, b, 0); s.pose(cuerpo=0, alto=me(-8.6, -5.6, r), musI=(me(64, 78, r), 8), musD=(me(40, -8, r), 8), panI=-96, panD=me(-104, -84, r), tor=(me(74, 30, r), 0), cab=(me(-10, -34, r), me(0, -26, r) + 5 * math.sin(T * 12) * r), braI=(me(82, 60, r), 20), braD=(me(82, 30, r), 20), antI=8, antD=14); s.cara(susto=.5 + .5 * g, pena=1, parp=1 - en(T, .22, .34), boca=.6)
    _sube_cuerda(E, s); E.polvo.t[:] = np.minimum(E.polvo.t, .40); E.polvo.P = E.pie * (2.4, 2.4, 1); E.polvo.en(E.cam, T); r = E.br; u = T; P = np.stack([(r[:, 0] - .5) * (1.2 + 7 * u), (r[:, 1] - .5) * (1.2 + 7 * u), .05 + np.maximum(0, (2 + 3.4 * r[:, 2]) * u - 7 * u * u)], 1); E.brizna.pon(P, np.where((u > 0) & (r[:, 6] < .5), .05 + .08 * r[:, 3], 0), (r[:, 3:6] - .5) * 14 * u)
    luz3(E, (0, 0), 1.1, CAL, ROS); q = su(T / (d - G)); E.mira(Vector((me(3.9, 3.3, q), me(-1.5, -1.2, q), me(.55, .8, q))) + temblor(t, .015 + .22 * g), (0, 0, me(1.35, .72, en(t, 0, G + .1))), 26, me(-8, 0, q))


def _vecino(s, x, y, g, t, f=0., **p): r = math.sin(t * 2.4 + f); s.en(x, y, 0, g); d = dict(braI=(10 + 4 * r, 7), braD=(10 - 4 * r, 7), antI=16, antD=16, tor=(3 + 2 * r, 0), cab=(16 + 4 * r, 10 * math.sin(t * 1.7 + f))); d.update(p); s.pose(**d); s.cara(parp=parpadeo(t, .5 + f % 1))
def p11(E): E.base('arriba', ('mundo', 'otro', 'capa'), 'sabce')
def m11(E, t, d):
    """Se pone de pie y la camara se aleja y gira: la aldea esta colgada del cielo y la suya queda debajo."""
    s = E.s; k = en(t, d * .30, d * 1.0); s.en(0, 0, 0, 0); s.pose(cab=(10, 44 * math.sin(t * 2.6)), tor=(6, 12 * math.sin(t * 2.6)), braI=(14, 14), braD=(14, 14), antI=20, antD=20); s.cara(susto=.8, mira=math.sin(t * 2.6)); _sube_cuerda(E, s, ALTO - 1); _vecino(E.a, -3.2, 1.3, 0, t); _vecino(E.b, -4.4, -1.2, 10, t, 2); _vecino(E.c, -6.5, .9, 0, t, 4); _vecino(E.e, -8.5, -.8, 0, t, 5)
    luz3(E, (0, 0), 1., CAL, ROS); a, b = Vector((3.6, -1.0, 1.5)), Vector((13.0, -.9, 7.4)); E.mira(a.lerp(b, k) + temblor(t, .01), Vector((0, 0, 1.2)).lerp(Vector((-5, 0, 4)), en(t, d * .45, d * 1.0)), me(26, 18, k), 180 * su((t - d * .22) / (d * .62)))


def p12(E): E.base('arriba', ('mundo', 'otro', 'capa', 'zap1'), 'mabce'); E.calza(1, E.m, 'I')
def m12(E, t, d):
    """Los que se cayeron siguen vivos, de pie en el techo. La madre llega cojeando, con un pie descalzo."""
    k = su(t / (d * .42)); sa = lambda f: (128 + 24 * math.sin(t * 11 + f), 18); _vecino(E.a, -1.2, 1.35, -14, t, 0, braI=sa(0)); _vecino(E.b, -1.5, -1.45, 14, t, 2, braD=sa(1)); _vecino(E.c, -2.7, .75, -6, t, 4, braD=sa(2)); _vecino(E.e, -2.9, -.65, 8, t, 5, braI=sa(3))
    x = me(-1.6, .35, su(t / (d * .8))); f = t * 9; m = E.m; m.en(x, 0, .05 * abs(math.sin(f / 2)), 0); anda(m, f, .8 * (1 - en(t, d * .7, d * .85)), braI=(46, -8), braD=(46, -8), antI=30, antD=30, cab=(8, 0)); m.cara(susto=.4, pena=.7, boca=.5 * abs(math.sin(t * 8)))
    luz3(E, (-.4, 0), 1.1, CAL, ROS); c = d * .56
    if t < c: E.mira(Vector((me(4.6, 3.9, k), me(-.9, -.5, k), 1.25)) + temblor(t, .008), (-.8, 0, 1.12), 27, 180 * (1 - k))
    else: q = (t - c) / (d - c); E.mira(Vector((x + me(2.5, 2.2, q), -1.35, me(.50, .62, q))) + temblor(t, .008), (x, 0, me(.98, 1.08, q)), 26, me(6, 0, q))


def p13(E): E.base('arriba', ('mundo', 'otro', 'capa'), 'smab')
def m13(E, t, d):
    """Colgados del techo: Steve va a mirar hacia la tierra y ella le tapa los ojos con las dos manos."""
    s, m = E.s, E.m; k = en(t, d * .10, d * .42); h = en(t, d * .14, d * .14 + .44); g = golpe(t, d * .36 + .14, .25); s.en(0, 0, 0, 0); s.pose(cab=(me(20, -14, k) - 8 * g, 0), tor=(-4 * k - 6 * g, 0), braI=(me(8, 60, h), 20), braD=(me(8, 60, h), 20), antI=30, antD=30); s.cara(susto=.4 + .6 * h, pena=.6, parp=h, boca=.7 * h)
    m.en(.95 + .5 * (1 - h), 0, 0, 180); m.pose(braI=(me(40, 104, h), -14), braD=(me(40, 104, h), -14), antI=me(30, 4, h), antD=me(30, 4, h), tor=(8 * h, 0), cab=(12, 32), musI=20 * h, musD=-20 * h); m.cara(susto=.8, pena=.6, boca=.8); _sube_cuerda(E, s); _vecino(E.a, -2.6, 1.3, -10, t); _vecino(E.b, -3.4, -1.1, 10, t, 3)
    luz3(E, (.2, 0), 1., CAL, ROS); foco(E.k4, (.8, -2.6, 1.8), (.3, 0, 1.6), 120, CAL, 1.2); q = su(t / d); E.mira(Vector((me(1.5, 1.3, q), me(-2.6, -2.35, q), me(1.5, 1.55, q))) + temblor(t, .01 + .05 * g), (.40, 0, me(1.35, 1.45, q)), 25, 180 + me(-6, 2, q))


def p14(E): E.base('arriba', ('mundo', 'otro', 'capa'), 'mabce')
def m14(E, t, d):
    """Uno mira hacia abajo y se suelta del techo; tres vecinos lo agarran de los pies."""
    e = E.e; G = .42; u = min(t, G); z = me(0, 1.05, en(t, .02, G)) + .06 * math.sin(t * 17) * en(t, G, G + .1) - .10 * golpe(t, G, .3); cae(e, 0, 0, z, 0, t, .3, 5, 6 * math.sin(t * 7), braI=(140 + 28 * math.sin(t * 13), 30), braD=(140 + 28 * math.sin(t * 12), 30), cab=(-46, 0), musI=(4, 2), musD=(4, 2)); e.cara(susto=1, pena=1, boca=1)
    h = sal((t - G + .16) / .16)
    for s, x, y, g in ((E.a, -.12, .74, -88), (E.b, -.12, -.74, 88), (E.c, -.86, 0, 0)): s.en(x, y, .0, g); tr = math.sin(t * 15 + x); s.pose(braI=(me(30, 112, h) + 3 * tr, -10), braD=(me(30, 112, h) - 3 * tr, -10), antI=me(20, 10, h), antD=me(20, 10, h), tor=(me(4, -14, h) + 2 * tr, 0), cab=(26, 0), musI=(20 * h, 4), musD=(-20 * h, 4)); s.cara(parp=1, pena=1, enfado=.3)
    gacha(E.m, -2.6, .7, -10, t); E.sube(t + .5, (0, 0, 0), 1.0, 3.2); luz3(E, (0, 0), 1.1, CAL, ROS); q = su(t / d); E.mira(Vector((me(5.0, 4.6, q), me(-1.5, -1.1, q), me(1.5, 1.7, q))) + temblor(t, .015 + .06 * golpe(t, G)), (0, 0, me(1.6, 1.95, q)), 25, 180 + me(5, -3, q))


def p15(E): E.base('arriba', ('mundo', 'zap0', 'zap1'), 'smab'); E.calza(1, E.m, 'I')
def m15(E, t, d):
    """Steve de rodillas saca el zapato y se lo calza en el pie descalzo."""
    s, m = E.s, E.m; k = su((t - .12) / (d * .45)); m.en(.95, 0, 0, 180); lev = 26 * en(t, .1, .4); m.pose(musD=(lev, 0), braI=(6, 10), braD=(6, 10), antI=10, antD=10, tor=(6, 0), cab=(26, 34)); m.cara(pena=1, susto=en(t, d * .4, d * .6), boca=.3)
    s.en(-.12, -.10, 0, 0); s.pose(alto=-5.8, musI=80, panI=-94, musD=-8, panD=-80, tor=(16, 0), cab=(24, -34), braI=(me(50, 40, k), 4), braD=(me(56, 44, k), 0), antI=me(30, 14, k), antD=me(30, 10, k)); s.cara(pena=.7, mira=.2); bpy.context.view_layer.update()
    p = m.j['musD'].matrix_world; dst = p @ Vector((3 * .0625, 0, -12.2 * .0625)); ma = s.manoD.matrix_world.translation; c = me(1, 0, k); E.suelta(0, Vector(ma + Vector((.12, .04, -.02))).lerp(dst, k), (0, -lev * k - 12 * c, 180), 1.04); _vecino(E.a, 2.6, 1.3, 190, t); _vecino(E.b, 3.2, -1.2, 170, t, 2)
    luz3(E, (.4, 0), .9, CAL, ROS); foco(E.k4, (.5, -2.4, 1.0), (.5, 0, .4), 90, CAL, 1.2); q = su(t / d); E.mira((me(.60, .70, q), me(-2.6, -2.35, q), me(1.10, .70, q)), (.45, 0, me(1.00, .84, q)), me(21, 23, q), me(5, -2, q))


def p16(E): E.base('arriba', ('mundo', 'hebra'), 'sma')
def m16(E, t, d):
    """Los dos tiran de la cuerda: se deshilacha y saltan los hilos."""
    s, m = E.s, E.m; k = abs(math.sin(t * 8)); G = d * .42; s.en(-.42, 0, 0, 0); m.en(.62, .06, 0, 180); P = Vector((.10, .02, 1.62 - .05 * k)); s.pose(braI=(106 - 8 * k, -16), braD=(88 - 8 * k, -16), antI=10, antD=16, tor=(4 - 8 * k, 0), cab=(12, 0)); m.pose(braI=(98 - 6 * k, -14), braD=(82 - 6 * k, -14), antI=10, antD=16, tor=(4 - 6 * k, 0), cab=(14, 36)); s.cara(susto=en(t, G, G + .15), pena=.7, enfado=.3 * (1 - en(t, G, G + .1)), boca=.3); m.cara(susto=en(t, G, G + .15), pena=1, boca=.4)
    E.cu.en(P + Vector((0, 0, -1.0)), P + Vector((.05, .02, 12)), 0); E.cinto(s); E.hilos(t - G, P + Vector((0, 0, .25))); E.grupos['hebra'].hide_render = t < G; _vecino(E.a, -3., 1.5, 0, t)
    luz3(E, (.1, 0), 1., CAL, ROS); foco(E.k4, (.4, -2.6, 2.4), (.1, 0, 1.9), 120, CAL, 1.); q = su(t / d); E.mira(Vector((me(.45, .35, q), me(-2.7, -2.3, q), me(1.55, 1.75, q))) + temblor(t, .01 + .05 * golpe(t, G)), (.10, 0, me(1.55, 1.78, q)), 25, me(-5, 3, q))


def p17(E): E.base('arriba', ('mundo', 'otro', 'capa', 'zap0', 'zap1'), 'smab'); E.calza(0, E.m, 'D'); E.calza(1, E.m, 'I')
def m17(E, t, d):
    """Se la ata a ella y la deja caer hacia la tierra; la cuerda le corre entre las manos."""
    s, m = E.s, E.m; G = d * .30; u = max(0, t - G); z = 1.3 * u + 2.6 * u * u; k = en(u, 0, .3); s.en(-.55, 0, 0, 0); h = math.sin(t * 22) * en(u, 0, .1); s.pose(braI=(me(70, 126, en(u, 0, .3)) + 8 * h, -12), braD=(me(70, 112, en(u, 0, .3)) - 8 * h, -12), antI=12, antD=16, tor=(me(8, -8, en(u, 0, .3)), 0), cab=(14, 0), musI=22, musD=-18, panD=-8); s.cara(pena=1, enfado=.2)
    cae(m, .32, 0, z, 0, t, .5 * k, 0, 0, braI=(me(60, 26 + 10 * math.sin(t * 9), k), me(-10, 16, k)), braD=(me(60, 26, k), me(-10, 16, k)), tor=(4 * k, 6 * math.sin(t * 13) * k), cab=(me(20, 26, k), 7 * math.sin(t * 8) * (1 - k))); m.cara(pena=1, susto=me(.4, .7, k), boca=.6 * k)
    c = E.cinto(m); bpy.context.view_layer.update(); ma = (s.manoI.matrix_world.translation + s.manoD.matrix_world.translation) / 2; ot = Vector((-.45, .32, .02)); E.cu.por([tuple(ot + Vector((.22 * math.cos(a) , .22 * math.sin(a), .02 * i_))) for i_, a in enumerate(np.linspace(0, 6, 8))] + [tuple(ot.lerp(ma, v)) for v in np.linspace(.2, 1, 6)] + [tuple(ma.lerp(c, v)) for v in np.linspace(.12, 1, 9)])
    gacha(E.a, -2.6, 1.3, -10, t); gacha(E.b, -3.4, -1.1, 10, t, 2); luz3(E, (0, 0), 1., CAL, ROS); foco(E.k4, (3, -1, 4 + z), (.3, 0, 1 + z), 200, CAL, 1.4); q = en(u, 0, d - G); E.mira(Vector((me(4.4, 5.0, q), me(-1.9, -2.2, q), me(1.5, 2.6, q))) + temblor(t, .012), (0, 0, me(1.35, 2.5, q)), me(27, 22, q), 180 + me(-4, 4, q))


def p18(E): E.base('ocaso', ('mundo', 'zap0', 'zap1', 'solp', 'nubes'), 'mnabc'); E.calza(0, E.m, 'D'); E.calza(1, E.m, 'I')
def m18(E, t, d):
    """Ella aterriza, el nino corre a sus brazos y entonces levanta la cara para dar las gracias."""
    m, n = E.m, E.n; r = su(t / .42); a = en(t, .34, .52); k = en(t, d * .50, d * .80); m.en(-.10, -.40, 0, 72); m.pose(alto=-5.2 * a, musI=(66 * a, 4), musD=(-14 * a, 4), braI=(me(60, 62, a), -22 * a), braD=(me(60, 44, a), -4 * a), antI=24, antD=30, tor=(16 * a, 0), cab=(20, -10 * a)); m.cara(parp=a * (1 - en(t, d * .7, d * .85)), pena=.4, susto=en(t, d * .72, d * .9), boca=.3)
    n.en(me(.60, .24, r), me(1.9, .16, r), 0, me(-100, -62, r)); q_ = 1 - a; corre(n, t * 18, q_, braI=(me(60, 84, a), 16 * q_ - 8), braD=(me(60, 84, a), 16 * q_ - 8), cab=(me(14, -40, k), me(0, 34, k), 0), tor=(6 * a, 0)); n.cara(parp=a * (1 - en(t, d * .46, d * .56)) * .95, susto=.35 * k, boca=.5 * k)
    gacha(E.a, -2.9, 1.7, -20, t); gacha(E.b, -3.4, -1.45, 25, t, 2); gacha(E.c, -5.2, .7, 5, t, 4); E.astro(E.solp, 168, 9); luz3(E, (0, 0), 1.2, NAR, FRI); foco(E.k4, (1.4, .9, 2.8), (0, .1, 1.1), 90 * k, FRI, .8)
    q = su(t / d); E.mira(Vector((me(3.6, 2.5, q), me(.55, .75, q), me(.85, 1.35, q))) + temblor(t, .008), (0, me(.05, 0, q), me(.95, 1.02, q)), 28, me(4, -2, q))


def p19(E): E.base('ocaso', ('mundo', 'capa', 'nubes', 'zap0', 'zap1', 'solp'), 'mnabc'); E.calza(0, E.m, 'D'); E.calza(1, E.m, 'I')
def m19(E, t, d):
    """La misma imagen del principio con los papeles cambiados: el nino se cae al cielo y su madre lo agarra de un pie."""
    m, n = E.m, E.n; G = .40; u = en(t, 0, G); z = me(.05, 2.06, u) + .05 * math.sin(t * 15) * en(t, G, G + .1) + .10 * en(t, G, d); E.estira(n, 1 + .5 * en(t, G - .05, G + .1), 'musD'); cae(n, .5 * (1 - en(t, .0, G)), .22, z + .22 * en(t, G - .05, G + .1), 0, t, .4, 6, -14 + 6 * math.sin(t * 7), braI=(150 * (1 - u) + 40 + 26 * math.sin(t * 14), 30), braD=(140 * (1 - u) + 44 + 24 * math.sin(t * 12), 30), cab=(me(-44, 26, en(t, .15, .5)), 0), musD=(4, 0), musI=(30 + 26 * math.sin(t * 13), 8)); n.cara(susto=1, pena=1, boca=1)
    h = sal((t - G + .20) / .18); m.en(0, 0, .10 * en(t, G + .1, d), 0); E.estira(m, me(1, 1.15, h), 'braI', 'braD'); m.pose(braI=(me(60, 178, h), 10 * h), braD=(me(60, 178, h), 10 * h), antI=me(30, 2, h), antD=me(30, 2, h), tor=(me(12, -4, h), 0), cab=(22, 6 * math.sin(t * 12) * h), musI=(8 * math.sin(t * 14) * h, 4), musD=(-8 * math.sin(t * 14) * h, 4)); m.cara(parp=en(t, G - .1, G), pena=1, susto=.6, boca=.9 * h)
    gacha(E.a, -2.3, 1.55, -20, t); gacha(E.b, -3.0, -1.25, 25, t, 2); gacha(E.c, -5.2, .7, 5, t, 4); E.sube(t + .4, (.1, 0, 0), 1.5, 3.4); E.astro(E.solp, 168, 9); luz3(E, (0, 0), 1.25, NAR, FRI); foco(E.k4, (1.8, -.6, .3), (.1, 0, 2.6), 60, CAL, 1.)
    q = en(t, 0, d); E.mira(Vector((4.9, -1.5, .72)) + temblor(t, .02 + .05 * golpe(t, G)), (0, .18, 1.85), 25, -3)


PLANOS = {'p%02d' % k: (globals()['p%02d' % k], globals()['m%02d' % k]) for k in range(1, 20)}
