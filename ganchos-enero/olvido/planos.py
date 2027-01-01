# En esta aldea todos te olvidan cuando duermen. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import olvido
from comun import *
import comun
from olvido import Q, rad, R, W

FRASES = ["In this village, everyone forgets you when they sleep.", "And your best friend just threw you out of your own house.", "So every morning, you win him back.", "By sunset, you're best friends again.", "And then he yawns.", "So tonight, nobody sleeps.",
          "One night. Two nights. Three.", "And that's when the phantoms come.", "So you let them sleep.", "And you write your name on the wall, so they'll know.", "But it's already there. A hundred times. In your handwriting.", "Because you sleep, too."]
PAUSA = [.25, .35, .25, .3, .7, .35, .35, .75, .45, .55, .45, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11)]
ENTRA = [0, (0, .95, 0), 1, (1, 1.01, 0), 2, (2, .68, 0), 3, 4, (4, .80, 0), 5, (5, .62, 0), 6, (6, .62, 0), (6, 1.44, 0), 7, (7, .78, 0), 8, 9, (9, 1.20, 0), 10, (10, 1.05, 0), (10, 1.80, 0), 11, (11, .80, 0)]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .9)
construir = olvido.Olvido
CAL, FRI, LUN, VEL = (255, 226, 190), (190, 214, 255), (186, 208, 255), (255, 186, 110)
CALLE = ('mundo', 'casas', 'puertas', 'hoja', 'nubes'); NOCHE = ('mundo', 'casas', 'puertas', 'hoja', 'ventanas', 'estrellas')


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def quieto(s, x, y, g, t, f=0., z=0, **p): r = math.sin(t * 2.2 + f); s.en(x, y, z, g); d = dict(braI=(8 + 3 * r, 7), braD=(8 - 3 * r, 7), antI=16, antD=16, tor=(2 + 1.5 * r, 0), cab=(3 * r, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def corre(s, f, k=1., **p): s_ = math.sin(f) * k; d = dict(musI=50 * s_, musD=-50 * s_, panI=-30 - 24 * s_, panD=-30 + 24 * s_, braI=(-54 * s_ + 14, 8), braD=(54 * s_ + 14, 8), antI=50, antD=50, tor=(14, 6 * s_), cab=(-6, -6 * s_)); d.update(p); s.pose(**d)
def sienta(s, x, y, g, **p): s.en(x, y, 0, g); d = dict(musI=(88, 3), musD=(88, 3), panI=-80, panD=-80, alto=-4.4, braI=(18, 5), braD=(18, 5), antI=40, antD=40); d.update(p); s.pose(**d)
def w(*p): return (W.x + p[0], W.y + p[1], W.z + p[2])
def r(*p): return (R.x + p[0], R.y + p[1], R.z + p[2])
def dentro_casa(E, k=1.): bombilla(E.b3, (-9., .5, 1.9), 60 * k, VEL)


def p01(E): E.base('dia', CALLE, 'sf'); E.abre(1)
def m01(E, t, d):
    """Sales volando por la puerta de tu propia casa. En el umbral, tu mejor amigo, furioso, con los brazos todavia estirados."""
    s, f = E.s, E.f; k = t / d; a = t * 17; s.en(me(-4.5, -3.3, sal(k)), 1.02, 0, -6); s.raiz.location.z = .18 + .34 * math.sin(math.pi * (.25 + .6 * k)); s.pose(cuerpo=me(52, 84, k), braI=(150 + 18 * math.sin(a), 30), antI=20, braD=(-8 - 12 * math.sin(a), 9), antD=26, musI=(26 * math.sin(a), 14), musD=(-26 * math.sin(a), 14), panI=-30, panD=-20, cab=(-62, 6 * math.sin(t * 9))); s.cara(susto=1, boca=1, pena=.4)
    f.en(-6.75, .42, 0, 2); u = su(t / .5); f.pose(braI=(me(96, 74, u), -4), antI=6, braD=(me(96, 74, u), -4), antD=6, tor=(me(26, 14, u), 0), cab=(-10, 0), musI=28, musD=-22); f.cara(enfado=1, boca=.8 - .4 * k); luz3(E, (-4.6, .6), 1.2); dentro_casa(E); foco(E.k4, (-4.6, -1.2, 2.6), (-6.8, .4, 1.5), 60, CAL, 1.)
    E.mira(Vector((me(-.45, -.35, k), me(.25, .40, k), me(1.05, .95, k))) + temblor(t, .016), (-5.0, .80, me(1.34, 1.38, k)), 25, me(5, -2, k))


def p02(E): E.base('dia', CALLE + ('int0', 'int1'), 'spb')
def m02(E, t, d):
    """Saludas a los demas. Nadie sabe quien eres."""
    s, p, b = E.s, E.p, E.b; h = math.sin(t * 15); k = en(t, .15, .55); s.en(.75, .96, 0, 186); s.pose(braD=(168, 14 + 20 * h), antD=12, braI=(12, 8), antI=14, tor=(0, 0), cab=(0, 10)); quieto(p, -.25 - .35 * k, -.82, 14, t, 0, braI=(me(8, 84, k), 10), antI=me(16, 70, k), tor=(-6 * k, 0), cab=(0, 0, 14 * k)); quieto(b, -.6 - .35 * k, .16, 6, t, 1, braD=(me(8, 150, k), me(7, 10, k)), antD=me(16, 90, k), cab=(0, 0, -13 * k)); p.cara(susto=.5, enfado=.3 * k); b.cara(susto=.3, pena=.5 * k)
    luz3(E, (0, 0), 1.2); q = su(t / d); E.mira((me(5.2, 4.6, q), me(-.25, -.1, q), 1.45), (0, .04, me(1.78, 1.84, q)), 24, me(-3, 2, q)); [E.interroga(i, t, x.raiz.location + Vector((0, 0, 2.62)), 1.15 * sal((t - .12 - .12 * i) / .2)) for i, x in enumerate((p, b))]


def p03(E): E.base('dia', CALLE + ('lecho',), 'sf'); E.abre(1)
def m03(E, t, d):
    """Aterrizas de morros. Y detras sale tu cama."""
    s, f = E.s, E.f; G = .42; k = sal(t / .3); b = golpe(t, .0, .2) + golpe(t, G, .22); s.en(me(-3.2, -2.45, k), .5, 0, 0); s.raiz.location.z = -.54; s.pose(cuerpo=90, braI=(168, 30), antI=14, braD=(150, 44), antD=30, musI=(6, 12), musD=(-4, 14), panI=-24 * golpe(t, G, .4), panD=-34 * golpe(t, G, .4), cab=(me(-10, -58, en(t, .12, .45)), 8 * math.sin(t * 3))); s.cara(susto=.3 + .6 * golpe(t, G, .5), pena=1, boca=.4 * golpe(t, G, .5), parp=.9 * golpe(t, 0, .12))
    u = min(1, t / G); z = me(1.25, .30, u * u) + .5 * math.sin(math.pi * u) * (1 - u) + .12 * abs(math.sin((t - G) * 16)) * golpe(t, G, .2) * (t > G); E.lec.location = (me(-7., -3.35, u), .5, z); E.lec.rotation_euler = (rad(me(50, 5, u)), rad(me(-40, -9, u)), rad(me(30, 12, u)))
    v = en(t, G + .1, G + .4); h = math.sin(t * 20) * v; f.en(-6.75, .42, 0, 2); f.pose(braI=(me(100, 62 + 14 * h, v), me(0, -16, v)), antI=me(4, 50, v), braD=(me(100, 62 - 14 * h, v), me(0, -16, v)), antD=me(4, 50, v), tor=(me(20, 2, v), 0), cab=(-4, 0)); f.cara(enfado=1, boca=.3 * (1 - v)); E.nube_de(t if t < G else t - G, (-3.3 if t < G else -3.9, .5, 0), .7, 1.5); luz3(E, (-2.6, .5), 1.2, h=.6); dentro_casa(E); foco(E.k4, (-4.6, -1.2, 2.6), (-6.8, .4, 1.5), 60, CAL, 1.); q = su(t / d)
    E.mira(Vector((me(.75, .35, q), me(.05, .2, q), me(.72, .62, q))) + temblor(t, .004 + .05 * b), (-3.4, .5, me(.82, .88, q)), 24, me(-5, 2, q))


def p04(E): E.base('dia', CALLE, 'f'); E.abre(1)
def m04(E, t, d):
    """Portazo en tu cara."""
    f = E.f; G = d * .52; k = en(t, G - .16, G); f.en(me(-7.15, -7.75, en(t, G - .3, G)), .5, 0, 0); f.pose(braD=(me(86, 60, k), me(4, 20, k)), antD=4, braI=(20, 10), antI=30, tor=(me(12, 0, k), 0), cab=(-4, 5 * math.sin(t * 22) * (t < G))); f.cara(enfado=1, boca=(.5 + .5 * abs(math.sin(t * 19))) * (t < G)); E.abre(1 - k + .05 * golpe(t, G, .15) * abs(math.sin((t - G) * 40)) * (t > G)); b = golpe(t, G, .22) * (t > G); luz3(E, (-6.4, .5), .9); dentro_casa(E)
    E.mira(Vector((me(-4.1, -4.4, t / d), me(.85, .75, t / d), 1.5)) + temblor(t, .004 + .06 * b), (-7.1, .5, 1.55), 26, me(3, 0, t / d)); E.nube_de(t - G, (-6.9, .5, 0), .8, .7) if t > G else None


def p05(E): E.base('alba', CALLE + ('pan',), 'sf'); E.abre(1)
def m05(E, t, d):
    """Amanece. Le ofreces pan; te mira de arriba abajo."""
    s, f = E.s, E.f; k = en(t, .1, .5); v = en(t, d * .5, d * .85); s.en(-5.05, .5, 0, 180); s.pose(musI=(86, 4), panI=-86, musD=(-4, 4), panD=-84, alto=-5.6, braD=(me(40, 88, k), -8), antD=me(50, 6, k), braI=(me(40, 88, k), -8), antI=me(50, 6, k), tor=(8, 0), cab=(-20, 0)); s.cara(pena=.9, susto=.3); E.pan.location = (E.mano(s) + E.mano(s, 'I')) / 2 + Vector((me(-.08, .02, v), 0, me(.30, .10, v))); E.pan.scale = (me(1.4, 1.15, v),) * 3; E.pan.rotation_euler = (0, rad(8 * math.sin(t * 5)), rad(-31))
    f.en(-6.55, .5, 0, 0); f.pose(braD=(me(14, 70, v), me(8, -8, v)), antD=me(20, 14, v), braI=(14, 10), antI=24, tor=(me(-8, 8, v), 0), cab=(me(0, 8, v), 8 * math.sin(t * 4), me(10, 0, v))); f.cara(enfado=me(.8, .0, v), parp=me(.45, 0, v), susto=.4 * v); luz3(E, (-5.6, .5), 1.1, 1., (255, 206, 160)); dentro_casa(E, .6); q = su(t / d); E.mira((me(-3.5, -3.8, q), me(3.9, 3.3, q), me(.8, .9, q)), (-5.85, .50, 1.40), me(25, 26, q), me(-3, 1, q))


def _cabeza(E):
    """Calabaza en la cabeza."""
    bpy.context.view_layer.update(); m = E.s.j['cab'].matrix_world; E.cal.location = m @ Vector((0, 0, -.06)); E.cal.rotation_euler = m.to_euler()
def p06(E): E.base('dia', CALLE + ('calabaza',), 'sf'); E.abre(1)
def m06(E, t, d):
    """Con una calabaza en la cabeza, bailando. Se parte de risa."""
    s, f = E.s, E.f; a = t * 13; z = abs(math.sin(a)); s.en(-3.6, 1.02, 0, 0); s.pose(braI=(150 + 30 * math.sin(a), 40), antI=40, braD=(150 - 30 * math.sin(a), 40), antD=40, musI=(40 * max(0, math.sin(a)), 10), musD=(40 * max(0, -math.sin(a)), 10), panI=-50 * max(0, math.sin(a)), panD=-50 * max(0, -math.sin(a)), alto=2.2 * z, tor=(0, 18 * math.sin(a)), cab=(0, 10 * math.sin(a), 16 * math.cos(a))); s.cara(); _cabeza(E)
    h = math.sin(t * 24); f.en(-3.8, -.22, 0, 14); f.pose(braI=(26, -22), antI=76, braD=(26, -22), antD=76, tor=(-12 + 5 * h, 0), cab=(-10 + 5 * h, 16)); f.cara(boca=.85 + .25 * h, parp=.85); luz3(E, (-3.6, .4), 1.2); q = su(t / d); E.mira((me(.3, -.2, q), me(-.1, .2, q), me(1.05, 1.15, q)), (-3.7, .42, me(1.42, 1.48, q)), 25, me(4, -2, q))


def _banco(E, t, **p):
    s, f = E.s, E.f; E.ban.location = (-2.6, .4, -.0625); sienta(s, -2.6, .86, 4, **p); return s, f
def p07(E): E.base('ocaso', CALLE + ('banco',), 'sf')
def m07(E, t, d):
    """Al atardecer, en el banco, chocais los cinco."""
    G = d * .42; k = en(t, G - .35, G); v = en(t, G + .2, G + .6); s, f = _banco(E, t, braD=(me(me(20, 120, k), 84, v), me(me(6, -8, k), 50, v)), antD=me(me(40, 20, k), 10, v), cab=(-6 * k, me(-28 * k, 8, v))); sienta(f, -2.6, -.10, -4, braI=(me(me(20, 120, k), 60, v), me(me(6, -6, k), 6, v)), antI=me(20, 50, v), cab=(-6 * k, me(26 * k, -6, v), 10 * v)); s.cara(boca=.5, susto=.2, pena=.55); f.cara(boca=.7, susto=.2, parp=parpadeo(t, .2)); luz3(E, (-2.6, .4), 1.25, 1., (255, 200, 150), (200, 190, 255)); q = su(t / d)
    E.mira(Vector((me(1.5, 1.0, q), me(-.1, .55, q), me(1.35, 1.45, q))) + temblor(t, .03 * golpe(t, G, .2)), (-2.6, .38, me(1.38, 1.42, q)), 25, me(-4, 2, q))


def p08(E): E.base('ocaso', CALLE + ('banco',), 'sf')
def m08(E, t, d):
    """Y entonces abre la boca."""
    k = en(t, .05, .5); h = math.sin(t * 26) * k; s, f = _banco(E, t, cab=(0, me(6, -52, en(t, .3, .6)))); sienta(f, -2.6, -.10, 4, braI=(me(30, 170, k), me(6, 40, k)), antI=me(40, 60, k), braD=(me(30, 166, k), me(6, 44, k)), antD=me(40, 70, k), tor=(-12 * k, 0), cab=(me(0, -20, k) + h, 4)); f.cara(boca=.1 + 1.15 * k, parp=me(.2, .96, k), pena=.5 * k); f.boca.scale = (1.6, .8 + .35 * k, .3 + 4. * k); f.boca.location.z = (1.2 - 1.9 * k) * Q; s.cara(susto=en(t, .35, .6), mira=-.9 * k); luz3(E, (-2.6, .1), 1.2, 1., (255, 200, 150), (200, 190, 255), 1.5); q = su(t / d); E.mira((me(-.1, -.65, q), me(-.35, -.18, q), me(1.55, 1.58, q)), (-2.6, me(.06, -.04, q), me(1.55, 1.68, q)), 26, me(3, -3, q))


def p09(E): E.base('ocaso', CALLE + ('banco',), 'sf')
def m09(E, t, d):
    """Tu cara."""
    k = en(t, .1, .3); s, f = _banco(E, t, cab=(4, me(-40, 0, k)), braI=(me(18, 152, k), 20), antI=60, braD=(me(18, 152, k), 20), antD=60, tor=(-6 * k, 0)); sienta(f, -2.6, -.10, 14, tor=(18, 0), cab=(28, 20, 16)); f.cara(parp=1); s.cara(susto=me(.5, 1, k), boca=.8 * k, pena=.7); luz3(E, (-2.6, .8), 1.2, 1., (255, 200, 150), (200, 190, 255), 1.5); q = sal(t / d); E.mira(Vector((me(-.35, -1.15, q), me(.5, .78, q), me(1.5, 1.52, q))) + temblor(t, .012), (-2.6, me(.66, .84, q), 1.58), 26, me(-3, 3, q))


def p10(E): E.base('luna', NOCHE + ('lecho',), 'sf'); E.abre(1)
def m10(E, t, d):
    """De noche, sales corriendo con su cama encima de la cabeza."""
    s, f = E.s, E.f; x = me(-5.3, -2.6, t / d); a = t * 19; s.en(x, .50, 0, 0); corre(s, a, 1, braI=(172, 12), antI=6, braD=(172, 12), antD=6, tor=(8, 4 * math.sin(a)), alto=abs(math.sin(a))); s.cara(susto=.6, enfado=.6, boca=.5); E.lec.location = (x + .05, .47, 2.18 + .07 * abs(math.sin(a - .5))); E.lec.rotation_euler = (rad(5 * math.sin(a)), rad(-5), rad(90 + 4 * math.sin(a * .5)))
    f.en(x - me(1.5, 1.75, t / d), -.42, 0, 12); corre(f, a + 1, .8, braI=(100, 4), braD=(100, 4), antI=10, antD=10); f.cara(boca=.9, pena=.8, parp=.35); luz3(E, (x, .4), .9, 1., LUN, LUN); dentro_casa(E); foco(E.k4, (x + 2.4, -.8, 1.4), (x, .5, 1.5), 50, VEL, 1.); E.mira(Vector((x + me(3.9, 3.4, t / d), me(-.3, .1, t / d), .95)) + temblor(t, .03), (x - .2, .40, 1.62), 23, me(4, -4, t / d))


def p11(E): E.base('luna', NOCHE + ('cubo', 'palo'), 'sfp')
def m11(E, t, d):
    """Se duermen de pie. Cubo y palo. Despiertos."""
    s, f, p = E.s, E.f, E.p; G = [.30, .58, .86]; l = max([g for g in G if g <= t], default=None); g = golpe(t, l, .2) if l else 0; n = next((1 - su((q - t) / .13) for q in G if 0 <= q - t < .13), 0.) if l is None or t - l > .1 else 0; z = 1 - en(t, G[0], G[0] + .08)
    s.en(.55, 1.05, 0, 212); s.pose(braI=(104, -6), antI=20, braD=(me(64, 96, max(n, g)), me(34, -18, max(n, g))), antD=30, tor=(8, 0), cab=(0, 0)); s.cara(enfado=.6, boca=.5); E.cub.location = E.mano(s, 'I') + Vector((0, 0, -.14)); E.cub.rotation_euler = (rad(12 * g * math.sin(t * 50)), 0, rad(30)); E.pal.location = E.mano(s); E.pal.rotation_euler = (rad(40), rad(-60), rad(200))
    g *= min(1, (t - l) / .12) if l else 0
    for q, y, i in ((f, -.84, 0), (p, .02, 1)): quieto(q, -.55, y, 8 - 10 * i, t, i, z=.10 * math.sin(min(1, (t - l) / .24) * math.pi) if l else 0, tor=(16 * z, 0), cab=(40 * z - 6 * g, 0, (12 - 24 * i) * z), braI=(me(6, 40, g), 10 + 30 * g), braD=(me(6, 40, g), 10 + 30 * g)); q.cara(parp=.97 * z, susto=(.5 + .5 * g) * (1 - z), boca=.7 * g)
    luz3(E, (0, 0), .95, 1., CAL, LUN); E.mira(Vector((me(4.8, 4.3, t / d), me(-.35, -.15, t / d), 1.3)) + temblor(t, .006 + .05 * g), (-.1, .12, 1.52), 24, me(-3, 3, t / d))


def _fila(E, t, d, n):
    """Los cuatro en fila: n = 0 despiertos, 1 a medio caer, 2 apoyados unos en otros con ojeras."""
    E.ojeras((0, .7, 1.25)[n]); c = math.sin(t * 2.6 + n)
    for i, (q, y, sg) in enumerate(((E.b, -1.32, 1), (E.f, -.46, 1), (E.s, .42, -1), (E.p, 1.28, -1))):
        v = math.sin(t * (9, 3, 2)[n] + i * 1.3); L = (0, 5, 15)[n] * sg; quieto(q, -.1 * (i % 2), y - .10 * n * (y > 0) + .10 * n * (y < 0), 0, t, i, braI=((8, 6, 2)[n], 6), braD=((8, 6, 2)[n], 6), tor=((0, 6, 8)[n], 0, L + .8 * v), cab=((-4, 8 + 7 * v, 6 + 3 * v)[n], 0, (0, 6, 16)[n] * sg)); q.cara(susto=(1, .2, .0)[n], parp=(0, .55 + .2 * v, .72 + .1 * v)[n], pena=(0, .7, 1)[n], boca=(.3, .1, .45)[n])
    if n == 2: E.f.pose(braI=(-18, 3), braD=(-18, 3), tor=(8, 0, 15 + .8 * math.sin(t * 2 + 1.3)), cab=(6 + 3 * math.sin(t * 2 + 1.3), 0, 16))     # sin meter la mano en Steve
    if n == 0: E.s.pose(braI=(165, 20 + 10 * math.sin(t * 16)), braD=(165, 20 - 10 * math.sin(t * 16)), antI=10, antD=10, alto=1.5 * abs(math.sin(t * 9))); E.s.cara(susto=.6, boca=.8)
    luz3(E, (0, 0), 1., 1.3, CAL, LUN); E.astro(E.luna, (194, 186, 178)[n], (21, 24, 27)[n]); E.mira(Vector(((7.4, 4.9, 3.5)[n] - .3 * t / d, (.5, -1.1, .55)[n], (1.2, 1.25, 1.35)[n])), (0, (-.02, -.05, .0)[n], (1.75, 1.72, 1.70)[n]), 24, (-3, 3, -6)[n])
def p12(E): E.base('luna', NOCHE + ('luna',), 'sfpb')
def m12(E, t, d): _fila(E, t, d, 0)
def p13(E): E.base('luna', NOCHE + ('luna',), 'sfpb')
def m13(E, t, d): _fila(E, t, d, 1)
def p14(E): E.base('luna', NOCHE + ('luna',), 'sfpb')
def m14(E, t, d): _fila(E, t, d, 2)


def p15(E): E.base('luna', NOCHE + ('luna',), 'xyz')
def m15(E, t, d):
    """Del cielo, tres pares de ojos verdes. Bajan en picado."""
    for i, (q, y0, y1, z0, r0) in enumerate(((E.x, -2.2, .25, 12.5, 0), (E.y, 3.2, 1.9, 13.6, .22), (E.z, .4, -2.0, 15., .34))): k = su(min(1, max(0, (t - r0 * .4) / (d * 1.02)))) ** 1.5; q.en(me(-17 - 2 * i, .9 - 2.4 * i, k), me(y0, y1, k), me(z0, 2.75 + .5 * i, k), me(0, -3 + 8 * i, k)); q.pose(f=t * (11 + 2 * i) + i * 2, k=me(1, .35, k), pica=me(8, 24, en(t, .2, .8)), alabeo=(16, -18, 10)[i] * math.sin(t * 2.4 + i)); foco((E.k1, E.k2, E.k3)[i], q.raiz.location + Vector((3.4, 1.2, 1.5)), q.raiz.location, 150, LUN, 1.2)
    E.astro(E.luna, 181, 36); E.mira(Vector((3.3, 0, .9)) + temblor(t, .004 + .02 * t / d), (-4.2, 0, me(6.2, 4.3, su(t / d))), 22, me(-5, 4, t / d))


def p16(E): E.base('luna', NOCHE + ('luna',), 'sfxpb')
def m16(E, t, d):
    """Uno se lleva a tu amigo. Tu le agarras de los pies."""
    s, f, x = E.s, E.f, E.x; a = math.sin(t * 15); z = 1.86 + .16 * en(t, 0, .5) + .08 * a; s.en(.16, .04, 0, 20); s.pose(braI=(168, 4), antI=8, braD=(168, 4), antD=8, tor=(-4, 0, 3 * a), cab=(-34, 0), musI=(14, 10), musD=(-14, 10), alto=.4 * a); s.cara(susto=1, boca=.9, enfado=.4); f.en(-.03, .02 + .04 * a, 0, 20); f.raiz.location.z = z; f.pose(braI=(172, 26), antI=6, braD=(172, 26), antD=6, tor=(0, 0, 7 * math.sin(t * 9)), musI=(6 * a, 3), musD=(-6 * a, 3), cab=(-8, 14 * math.sin(t * 8))); f.cara(susto=1, boca=1, pena=.6)
    x.en(-.12, .02, z + 2.42, 24); x.pose(f=t * 22, k=1.15, pica=-12, alabeo=7 * math.sin(t * 9), cab=34); [(q.en(px, py, 0, g), corre(q, t * 18 + i, 1, braI=(160, 24), braD=(160, 24)), q.cara(susto=1, boca=.8)) for i, (q, px, py, g) in enumerate(((E.p, -3.4 - 1.6 * t, 1.5 + t, 140), (E.b, -3. - 1.6 * t, -1.9 - t, 215)))]; foco(E.k1, (3.2, 2.0, 3.6), (0, 0, 2.2), 260, CAL, 1.4); foco(E.k2, (2.6, -2.8, 2.4), (0, 0, 2.), 130, LUN, 2.); foco(E.k3, (-3., .8, 5.4), (0, 0, 3.), 240, LUN, 1.2); E.astro(E.luna, 196, 30); E.mira(Vector((me(6.1, 5.5, t / d), me(-1.4, -1.0, t / d), .8)) + temblor(t, .02), (0, .02, me(2.66, 2.80, t / d)), 22.5, me(5, -3, t / d))


def p17(E): E.base('luna', NOCHE + ('luna',), 'sfpbxy')
def m17(E, t, d):
    """Los dejas dormir: caen los tres a la vez, y los phantoms pierden el interes."""
    E.ojeras(1.2); G = .18
    for i, (q, y) in enumerate(((E.b, -1.25), (E.f, -.35), (E.p, 1.30))): k = min(1, max(0, (t - G - .05 * i) / .34)) ** 2; b = .05 * abs(math.sin((t - G - .05 * i - .34) * 15)) * golpe(t, G + .05 * i + .34, .18); q.en(-.2 - .75 * k, y, 0, 0); q.raiz.location.z = -.0625 + b - .55 * k; q.pose(cuerpo=-90 * k, braI=(me(6, 2, k), me(8, 24, k)), braD=(me(6, 2, k), me(8, 24, k)), cab=(18 * (1 - k), 0), tor=(8 * (1 - k), 0)); q.cara(parp=1, boca=.35 * (.5 + .5 * math.sin(t * 5 + i)) * k)
    s = E.s; v = en(t, .45, .85); s.en(-.1, .46, 0, 0); s.pose(braI=(6, 7), braD=(6, 7), antI=14, antD=14, tor=(me(2, 8, v), 0), cab=(me(-6, 26, v), me(0, -38, v))); s.cara(pena=1, susto=.3 * (1 - v), parp=me(0, .3, v))
    for i, (q, y) in enumerate(((E.x, -.9), (E.y, 1.5))): q.en(-1.5 - 6 * t, y + (.6 - 1.2 * (i == 0)) * t, 3.5 + .5 * i + 2.2 * t, 180 + 14 * (1 - 2 * i)); q.pose(f=t * 12 + i, k=1, pica=-14)
    b = golpe(t, G + .36, .22) if t > G + .3 else 0; E.nube_de(t - G - .36, (-1.9, 0, 0), .8, 1.3) if t > G + .36 else None; luz3(E, (0, 0), 1., 1.3, CAL, LUN); E.astro(E.luna, 188, 27); q = su(t / d); E.mira(Vector((me(6.3, 5.1, q), me(-.2, .15, q), me(2.0, 2.3, q))) + temblor(t, .003 + .05 * b), (-.3, .05, me(1.66, 1.22, q)), 24, me(-3, 1, q))


def _letras(E, n, t=9.):
    """Las n primeras letras de tu nombre nuevo, puestas en la pared."""
    E.nue.location = w(-2.985, 0, 1.62)
    for k, o in enumerate(E.let): o.hide_render = k >= n
def _vela(E, t, s, fuerza=60, n='D'): E.enciende(t, 1, E.mano(s, n) + Vector((.05 * math.cos(s.raiz.rotation_euler.z), .05 * math.sin(s.raiz.rotation_euler.z), .05)), fuerza)
def p18(E): E.base('cuarto', ('pared', 'vela', 'nuevo', 'carbo'), 's')
def m18(E, t, d):
    """Escribes tu nombre en la pared con un carbon, letra a letra. La segunda E te sale al reves."""
    s = E.s; a, p = .10, (d - .30) / 5; k = min(4.999, max(0, (t - a) / p)); i = int(k); u = k - i; h = .17 * math.cos(u * math.pi * 4); _letras(E, i + (u > .55)); yy = (k - 2.45) * .375 + .05 * math.sin(u * math.pi * 4)
    s.en(W.x - 2.15, W.y + yy + .46, W.z, 186); s.pose(braI=(98 + 40 * h, -2), antI=8, braD=(54, 12), antD=54, tor=(6, 0), cab=(4, 16)); E.toca(s, w(-2.80, yy, 1.6), 'I'); s.cara(enfado=.3, pena=.3, parp=parpadeo(t, .7)); E.car.location = E.mano(s, 'I') + Vector((-.10, 0, .02)); _vela(E, t, s, 46); foco(E.k1, w(.6, -1.6, 3.0), w(-2.9, 0, 1.6), 70, CAL, 1.2); foco(E.k3, w(-1.6, 2.6, 2.8), w(-2.2, .6, 1.5), 60, LUN, 1.); q = su(t / d); E.mira(w(me(.55, 1.05, q), me(-2.0, -1.7, q), me(1.78, 1.70, q)), w(-2.9, me(-.35, .22, q), 1.60), 25, me(-5, 1, q))
def p19(E): E.base('cuarto', ('pared', 'vela', 'nuevo'), 's')
def m19(E, t, d):
    """Listo. Orgulloso."""
    s = E.s; k = en(t, .05, .4); s.en(W.x - 1.75, W.y + 1.52, W.z, me(150, 0, k) - 14 * k); s.pose(braI=(66, 4), antI=34, braD=(me(20, 34, k), me(8, 52, k)), antD=me(20, 104, k), tor=(-7 * k, 0), cab=(-6, me(0, 8, k))); s.cara(susto=.1, boca=.35 * k, parp=parpadeo(t, .7)); _letras(E, 5); _vela(E, t, s, 50, 'I'); foco(E.k1, w(1.2, .4, 3.2), w(-2.9, .2, 1.6), 95, CAL, 1.2); q = su(t / d); E.mira(w(me(2.7, 3.1, q), me(.3, .36, q), 1.6), w(-2.4, .58, 1.60), 23, me(3, 0, q))


def p20(E): E.base('cuarto', ('pared', 'vela', 'nuevo', 'viejos'), 's')
def m20(E, t, d):
    """Mueves la vela hacia la derecha: tu nombre ya estaba."""
    s = E.s; k = en(t, .05, d * .62); s.en(W.x - 1.75, W.y + me(-1.10, .34, k), W.z, me(176, 156, k)); s.pose(braD=(me(56, 74, k), me(6, 16, k)), antD=20, braI=(8, 8), antI=14, tor=(2, 0), cab=(0, me(4, -14, k))); s.cara(susto=k); _letras(E, 5); _vela(E, t, s, 46); bombilla(E.b1, w(-2.42, me(-.35, 1.75, k), 1.5), 17 * llama(t), VEL); foco(E.k1, w(.6, me(-1.2, .5, k), 2.6), w(-1.75, me(-1.05, .52, k), 1.3), 8, CAL, .4); q = su(t / d); E.mira(w(me(1.5, 1.45, q), me(-.1, 1.6, k), 1.66), w(-2.95, me(.10, 1.98, k), 1.66), 25, me(-3, 2, q))
def p21(E): E.base('cuarto', ('pared', 'vela', 'nuevo', 'viejos'), 's')
def m21(E, t, d):
    """La luz se abre: toda la pared, hasta el techo."""
    s = E.s; k = en(t, .0, d * .75); s.en(W.x - 1.25, W.y + me(.6, .05, k), W.z, 180); s.pose(braD=(me(92, 120, k), 14), antD=16, braI=(me(8, 26, k), me(8, 30, k)), antI=14, tor=(-6 * k, 0), cab=(-26 * k, 14 * math.sin(t * 3))); s.cara(); _letras(E, 5); _vela(E, t, s, 60); foco(E.k1, w(2.2, -2.5, 5.0), w(-3, 0, 2.6), 440 * k, CAL, 2.); foco(E.k2, w(2.2, 2.5, 5.0), w(-3, 0, 2.2), 440 * k, CAL, 2.); q = su(t / (d * .9)); E.mira(w(me(.4, 5.4, q), me(1.2, .0, q), me(1.7, 2.5, q)), w(-3, me(1.4, 0, q), me(1.65, 2.75, q)), 24, me(2, -2, q))
def p22(E): E.base('cuarto', ('pared', 'vela', 'nuevo', 'viejos'), 's')
def m22(E, t, d):
    """Te giras: la misma letra, la misma E al reves, detras de ti."""
    s = E.s; k = en(t, .0, .32); s.en(W.x - 1.9, W.y + 1.02, W.z, me(100, 2, k)); s.pose(braD=(44, 30), antD=46, braI=(me(20, 150, en(t, .3, .7)), 20), antI=me(20, 70, en(t, .3, .7)), tor=(-4, 0), cab=(0, 0)); s.cara(susto=1, pena=.9, boca=.5 * en(t, .3, .6), mira=.9 * math.sin(t * 9) * (t < .7)); _letras(E, 5); _vela(E, t, s, 46); foco(E.k1, w(1.6, .2, 3.4), w(-3, .8, 1.8), 150, CAL, 1.4); foco(E.k2, w(1., 1.8, 1.4), w(-1.9, 1.0, 1.6), 24, VEL, .8); q = sal(t / d); E.mira(Vector(w(me(1.35, .25, q), me(.9, 1.0, q), me(1.62, 1.66, q))) + temblor(t, .006), w(-2.2, 1.02, me(1.72, 1.74, q)), 25, me(-4, 3, q))


def p23(E): E.base('cuarto', ('cuarto',), 's')
def m23(E, t, d):
    """En la cama. Se te cierran los ojos."""
    s = E.s; k = en(t, .1, d * .8); s.en(R.x - 1.95, R.y - 2.5, R.z + .56 + .14 - .75, 0); s.pose(cuerpo=-90, braI=(6, -2), braD=(6, 6), antI=24, antD=24, cab=(me(30, 18, k), me(24, 4, k))); E.ojeras(1.1); s.cara(pena=.9, susto=.25 * (1 - k), parp=min(1, .35 + .75 * k - .4 * golpe(t, d * .38, .2) * (t > d * .38))); foco(E.k3, r(-.5, 3.6, 3.2), r(-1.6, -1.2, .6), 150, LUN, .9); foco(E.k4, r(-1.2, -1.2, 2.6), r(-2.6, -2.5, .8), 46, LUN, .7); q = su(t / d); E.mira(r(me(-.75, -.95, q), me(-1.55, -1.75, q), me(1.95, 1.75, q)), r(-2.45, -2.45, .84), me(27, 29, q), me(-6, 0, q))
def p24(E): E.base('cuartodia', ('cuarto', 'int0', 'int1'), 'sf')
def m24(E, t, d):
    """De dia. Os mirais. Ninguno sabe quien es el otro."""
    s, f = E.s, E.f; k = en(t, .12, .45); G = d * .62; v = en(t, G, G + .3); s.en(R.x - 1.75, R.y - 2.45, R.z + .56 + .14 - .75, 24); s.pose(musI=(88, 4), musD=(88, 4), panI=-20, panD=-20, braI=(me(14, 60, v), 14), antI=40, braD=(me(14, 60, v), 14), antD=40, tor=(me(-20, 4, k), 0), cab=(0, me(-6, 42, k), 8 * k)); s.cara(susto=me(.3, 1, v), pena=.9, parp=.8 * (1 - en(t, 0, .2)), boca=.5 * v); f.en(R.x - 1.55, R.y - .98, R.z, me(-60, -66, k)); f.pose(braI=(me(10, 92, v), me(8, 4, v)), antI=me(16, 8, v), braD=(me(10, 92, v), me(8, 4, v)), antD=me(16, 8, v), tor=(me(4, 16, v), 0), cab=(me(0, 10, k), me(0, -4, k), me(0, -10, k) * (1 - v))); f.cara(susto=.6 * k * (1 - v), enfado=v, boca=.8 * v)
    foco(E.k1, r(1.6, 2.2, 3.4), r(-1.6, -1.6, 1.2), 210, CAL, 1.6); foco(E.k2, r(1.8, -2.4, 2.4), r(-1.7, -1.6, 1.2), 90, FRI, 1.6); foco(E.k3, r(-.5, 3.4, 3.2), r(-1.6, -1.6, 1), 110, (255, 236, 200), 1.); q = su(t / d); E.mira(Vector(r(me(2.75, 2.35, q), me(-1.0, -1.2, q), me(1.55, 1.5, q))) + temblor(t, .02 * v), r(-1.7, me(-1.86, -1.80, q), me(1.40, 1.40, q)), 25, me(-3, 3, q)); [E.interroga(i, t, x, .8 * sal((t - .2 - .08 * i) / .2) * (1 - v)) for i, x in enumerate((Vector(r(-1.75, -2.35, 2.08)), Vector(r(-1.55, -1.0, 2.62))))]


def _dos(m):
    """Dos pasadas: lo que mira a la camara usa la del fotograma y no la del plano anterior."""
    def f(E, t, d): m(E, t, d); m(E, t, d)
    return f
PLANOS = {'p%02d' % k: (globals()['p%02d' % k], _dos(globals()['m%02d' % k])) for k in range(1, 25)}
