# En esta aldea solo tienes una palabra al dia. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import palabra, bichos
from comun import *
import comun
from palabra import Q, rad, W

FRASES = ["In this village, you only get one word a day.", "And you just said, hi.", "And there's a creeper behind the baker.", "So you point. You jump. You do the creeper.", "He claps.", "Boom.", "And in the morning, the whole village lines up. One word each.", "You. Should. Have. Said. Something.", "So you stay up all night, picking the perfect word.", "And at sunrise, there he is. The baker.", "And you open your mouth."]
PAUSA = [.15, .35, .85, .2, .35, .75, .25, .45, .35, .6, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 8), (9, 10)]
ENTRA, PLANOS, NP = [], {}, 0
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .55)
construir = palabra.Palabra
CAL, FRI, ALB = (255, 226, 190), (190, 214, 255), (255, 190, 130)
CALLE = ('mundo', 'casas', 'puertas', 'hoja', 'nubes'); UNO = tuple('uno%d' % k for k in range(8)); CERO = ('cero0', 'cero1', 'cero2'); B = lambda *t: tuple('b_' + q for q in t); PARED = ('pared', 'palabras', 'circulo', 'vela')


def plano(entra, amb, ver, gente, herido=False):
    def h(m):
        global NP; NP += 1; ENTRA.append(entra)
        def f(E, t, d): m(E, t, d); m(E, t, d)                                   # dos pasadas: lo que mira a la camara usa la de este fotograma
        PLANOS['p%02d' % NP] = (lambda E: E.base(amb, ver, gente, herido), f); return m
    return h
def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def vivo(s, t, k=0, **p): w = math.sin(t * 2.3 + k); d = dict(braI=(6 + 3 * w, 5), antI=14, braD=(6 - 3 * w, 5), antD=14, tor=(0, 2 * w), cab=(2 * w, 0)); d.update(p); s.pose(**d)
def tapada(k=1., **p): d = dict(braI=(92 * k, -34 * k), antI=14 + 96 * k, braD=(92 * k, -34 * k), antD=14 + 96 * k); d.update(p); return d


# ==================== la regla ====================
@plano(0, 'dia', CALLE + UNO + CERO + B('HI'), 'sfp')
def m(E, t, d):
    """Saludas con la mano: HI, en un bocadillo enorme. Tu 1 se vuelve 0 y te tapas la boca."""
    t0 = .34; k = en(t, t0, t0 + .24); w = math.sin(t * 22); s = E.s; s.en(-.1, -.38, 0, 0); s.pose(braI=(me(168, 92, k), me(14 + 16 * w, -34, k)), antI=me(20, 110, k), braD=(92 * k, -34 * k), antD=14 + 96 * k, tor=(-6 * k, 0), cab=(-4 * k, 0)); s.cara(boca=.9 * (1 - k), susto=k, pena=.3 * k); E.dice('HI', s, sal((t + .2) / .2), .0, .88, -.04, 1.05)
    E.cuenta(0, s, 1 if t < t0 else 0, 1.1, .36, golpe(t, t0, .3))
    for n, y, q in (('f', -1.35, 1), ('p', 1.45, 2)): v = E.gente[n]; v.en(-1.9 - .5 * (y > 0), y, 0, -12 * (1 if y > 0 else -1)); vivo(v, t, q, cab=(0, 18 * k * (-1 if y > 0 else 1))); v.cara(susto=.7 * k, mira=(-.6 * k * (1 if y > 0 else -1), 0)); E.cuenta(q, v, 1, .7)
    luz3(E, (-.1, 0), 1.25, 1.1, h=1.5); q = su(t / d); E.mira((me(4.5, 4.1, q), me(.5, .2, q), me(1.55, 1.5, q)), (-.1, .10, me(1.62, 1.60, q)), 24, me(-3, 2, q))
@plano((0, .92, 0), 'dia', CALLE + UNO, 'fvhe')
def m(E, t, d):
    """Nadie gasta la suya: hablan por senas. Uno hace de pez y los otros no lo adivinan."""
    w = math.sin(t * 9); f = E.f; f.en(-.2, -.55, 0, 24); f.pose(braI=(60, 6), antI=70, braD=(60, 6), antD=70, tor=(6, 10 * w), cab=(-4, -14 * w)); f.cara(boca=.5 + .5 * math.sin(t * 16), susto=.9)
    v = E.v; k = en(t, .2, .45); v.en(-.35, .62, 0, -34); v.pose(braD=(me(10, 62, k), -14), antD=me(14, 118, k), braI=(20, 0), antI=70, cab=(6, 0, 14 * k)); v.cara(enfado=.6, parp=.3); h = E.h; h.en(-1.5, -.15, 0, 0); u = abs(math.sin(t * 6)); h.pose(braI=(20 + 40 * u, 40), antI=80, braD=(20 + 40 * u, 40), antD=80, cab=(0, 8 * math.sin(t * 4))); h.cara(susto=.3, pena=.5); e = E.e; e.en(-2.4, 1.35, 0, -20); vivo(e, t, 3, cab=(-10, 0)); e.cara(parp=.5)
    bpy.context.view_layer.update(); [E.cuenta(i, E.gente[n], 1, .7, .34, act=False) for i, n in enumerate('fvhe')]
    luz3(E, (-.4, 0), 1.25, 1.2, h=1.5); q = su(t / d); E.mira((me(4.8, 4.4, q), me(-.7, -.2, q), me(1.8, 1.7, q)), (-.5, .05, me(1.50, 1.52, q)), 24, me(3, -2, q))
@plano(1, 'dia', CALLE + CERO + B('HI'), 's')
def m(E, t, d):
    """Tu cara, con las manos en la boca, el 0 rojo encima y el HI que se va flotando como un globo."""
    k = en(t, .1, d * .9); w = math.sin(t * 24); s = E.s; s.en(0, 0, 0, 0); s.pose(**tapada(1, cab=(-22 * k + .8 * w, 16 * k, 0))); s.cara(susto=1, pena=.6 * k, mira=.5 * k); E.cuenta(0, s, 0, .8, .30, .25 * abs(math.sin(t * 7))); p = E.sobre(s, .1); E.encara(E.bo['HI'], p + Vector((-.3, .48 + .25 * k, .0 + 1.1 * k * k)), .55); E.bo['HI'].rotation_euler.x = rad(10 * math.sin(t * 5)); luz3(E, (0, 0), 1.15, .9, h=1.6); q = su(t / d); E.mira((me(2.9, 2.3, q), me(-.35, -.05, q), 1.62), (0, .06, me(1.84, 1.90, q)), 24, me(3, -2, q))

# ==================== el creeper ====================
@plano(2, 'dia', CALLE + UNO + ('hogaza',), 'pc')
def m(E, t, d):
    """El panadero te saluda con una hogaza, encantado. Detras de el asoma un creeper."""
    w = math.sin(t * 10); p = E.p; p.en(-.1, -.22, 0, 0); p.pose(braD=(150, 10 + 12 * w), antD=10, braI=(20, 8), antI=40, tor=(0, 3 * w), cab=(0, 4 * w)); p.cara(boca=.5, parp=.25); E.pan_en(p, 'D'); E.cuenta(0, p, 1, .8, .62); k = en(t, .35, 1.0); c = E.c; c.en(-1.0 - .4 * (1 - k), me(.10, .66, k), 0, me(0, -6, k)); c.anda(t * 14 * (t < 1.), .8 * (1 - en(t, .8, 1.))); c.j['cab'].rotation_euler = (rad(9 * k), 0, rad(-8 * k)); c.cara(enfado=.8); luz3(E, (-.3, 0), 1.25, 1., h=1.4); q = su(t / d); E.mira((me(3.9, 3.3, q), me(-.5, .25, q), 1.5), (-.25, me(.0, .18, q), me(1.52, 1.50, q)), 24, me(-3, 2, q))
@plano((2, .02), 'dia', CALLE + CERO + B('...'), 's')
def m(E, t, d):
    """Abres la boca para avisar. No sale nada."""
    k = en(t, .0, .2); w = math.sin(t * 27); s = E.s; s.en(0, 0, 0, 0); s.pose(braI=(40 * k, 30 * k), antI=70 * k, braD=(40 * k, 30 * k), antD=70 * k, tor=(10 * k, 0), cab=(-6 * k + 1.5 * w, 0)); s.cara(susto=1, boca=k * (.8 + .2 * w), pena=.5); E.cuenta(0, s, 0, .8, .32, golpe(t, .25, .3)); E.dice('...', s, .5 * sal((t - .2) / .2), 0, .50, -.20); luz3(E, (0, 0), 1.2, .9, h=1.6); q = su(t / d); E.mira((me(2.9, 2.4, q), me(.3, .05, q), 1.5), (0, .1, me(1.74, 1.78, q)), 24, me(-3, 2, q))

# ==================== las senas ====================
def _ellos(E, t, aplaude=0.):
    """El panadero y el creeper, de espaldas a la camara, mirandote."""
    p, c = E.p, E.c; p.en(1.15, .62, 0, 196); w = abs(math.sin(t * 15)); p.pose(braI=(70 * aplaude, 4 - 20 * w), antI=40, braD=(70 * aplaude, 4 - 20 * w), antD=40, cab=(0, 0, 10 * math.sin(t * 3))); c.en(1.75, 1.05, 0, 200); c.j['cab'].rotation_euler = (0, 0, rad(6 * math.sin(t * 2)))
@plano(3, 'dia', CALLE + CERO, 'sp')
def m(E, t, d):
    """Senalas detras de el con los dos brazos."""
    w = math.sin(t * 26); k = en(t, 0, .14); s = E.s; s.en(-.4, -.25, 0, 0); s.pose(braI=(88 * k, 4 + 3 * w), antI=3, braD=(88 * k, 12 + 3 * w), antD=3, tor=(12 * k, 0), cab=(-8, 0)); s.raiz.location.z += .05 * abs(w); s.cara(susto=1, boca=.9, enfado=.2); E.cuenta(0, s, 0, .8); E.p.en(1.35, .78, 0, 190); E.p.pose(cab=(0, 0, 8)); luz3(E, (-.3, 0), 1.25, 1., h=1.5); q = t / d; E.mira((me(4.0, 3.6, q), me(.0, -.1, q), 1.6), (-.3, .05, 1.52), 24, me(4, 1, q))
@plano((3, .52, 0), 'dia', CALLE + CERO, 'sp')
def m(E, t, d):
    """Saltas agitando los brazos."""
    f = t / .34; z = .62 * 4 * (f % 1) * (1 - f % 1); w = math.sin(t * 24); s = E.s; s.en(-.4, -.2, z, 0); s.pose(braI=(165, 20 + 26 * w), antI=10, braD=(165, 20 - 26 * w), antD=10, musI=(30 * min(1, z * 3), 14), panI=-60 * min(1, z * 3), musD=(10 * min(1, z * 3), 14), panD=-40 * min(1, z * 3), cab=(-8, 0)); s.cara(susto=1, boca=1); E.cuenta(0, s, 0, .8, .34); E.p.en(1.35, .80, 0, 190); E.p.pose(cab=(-8 * min(1, z * 3), 0, -10)); luz3(E, (-.3, 0), 1.25, 1., h=1.6); q = t / d; E.mira((me(4.4, 4.1, q), me(-.5, -.3, q), 1.4), (-.3, .05, 1.62), 24, me(-4, -1, q))
@plano((3, 1.0, 0), 'dia', CALLE + CERO, 'spc')
def m(E, t, d):
    """Haces el creeper: brazos pegados, patitas y cara de creeper. El de verdad te mira, ofendido."""
    w = math.sin(t * 30); k = en(t, 0, .15); s = E.s; s.en(-.5 + .25 * t, -.02, 0, 6); s.pose(braI=(0, -2), braD=(0, -2), antI=0, antD=0, musI=(14 * w, 0), musD=(-14 * w, 0), tor=(0, 0, 3 * w), cab=(8 * k, 0, 5 * w)); s.cara(enfado=1, boca=1); s.boca.scale = (1, .8, 2.6); E.cuenta(0, s, 0, .8); p = E.p; p.en(1.0, .98, 0, 196); p.pose(cab=(0, 0, 14 * en(t, .2, .5)), braI=(50, 0), antI=100); c = E.c; u = en(t, .35, .65); c.en(-1.15, -1.02, 0, me(4, 58, u)); c.cara(enfado=me(.3, 1, u), pena=0); c.j['cab'].rotation_euler = (0, 0, rad(10 * u)); luz3(E, (-.3, .1), 1.25, 1.05, h=1.5); q = su(t / d); E.mira((me(4.4, 3.9, q), me(-.5, -.2, q), 1.55), (-.35, -.02, me(1.45, 1.42, q)), 24, me(3, -2, q))
@plano(4, 'dia', CALLE + UNO, 'pc')
def m(E, t, d):
    """Aplaude, entusiasmado. Detras, el creeper empieza a hincharse y a parpadear en blanco."""
    w = abs(math.sin(t * 15)); p = E.p; p.en(0, -.28, 0, 0); p.pose(braI=(72, 6 - 22 * w), antI=44, braD=(72, 6 - 22 * w), antD=44, cab=(-6, 5 * math.sin(t * 8)), tor=(-3, 0)); p.cara(boca=.8, parp=.5); E.cuenta(0, p, 1, .8, .62); c = E.c; k = en(t, .05, d); c.en(-.85, .72, 0, -8); c.raiz.scale = (1 + .16 * k,) * 3; bichos.tinte(c, (255, 255, 255), .55 * k * (math.sin(t * 20) > 0)); c.cara(enfado=1); luz3(E, (-.3, 0), 1.25, 1., h=1.4); q = su(t / d); E.mira((me(3.5, 3.1, q), me(.4, .15, q), 1.5), (-.2, .15, me(1.50, 1.48, q)), 24, me(2, -1, q))
@plano(5, 'dia', CALLE + ('hogaza',), 'sp')
def m(E, t, d):
    """Boom. El panadero sale volando hacia la camara, aun aplaudiendo; tu te agachas."""
    u = max(0., t - .03); E.sal.ojo = (5.0, .1, 1.5); E.boom(u, (-1.9, .55, 0), .8); p = E.p; f = 1 - math.exp(-u * 2.6); p.en(-1.0 + 2.1 * f, .35, 0, 0); p.raiz.location.z = .35 + 2.9 * u - 2.4 * u * u; p.raiz.rotation_euler = (rad(-70 * f), rad(26 * f), rad(10 * f)); w = abs(math.sin(t * 15)); p.pose(braI=(72, 6 - 22 * w), antI=44, braD=(72, 6 - 22 * w), antD=44, musI=(40, 20), musD=(-20, 20)); p.cara(susto=1, boca=.8); E.baz.location = (-.9 + 2.4 * f, -.6 - .3 * f, 1. + 3.6 * u - 3.4 * u * u); E.baz.rotation_euler = (rad(500 * u), rad(300 * u), 0); k = en(t, .03, .2); s = E.s; s.en(.2, -1.05, 0, 160); s.pose(alto=-5 * k, musI=(70 * k, 8), panI=-110 * k, musD=(50 * k, 8), panD=-110 * k, tor=(40 * k, 0), braI=(110 * k, -20), antI=110 * k, braD=(110 * k, -20), antD=110 * k, cab=(20 * k, 0)); s.cara(susto=1, parp=.8 * k)
    l = math.exp(-u / .16); luz3(E, (-.2, 0), 1.2, 1.2, h=1.3); foco(E.k4, (-1.7, .35, 1.0), (1.5, 0, 1.2), 1500 * l, (255, 190, 110), 1.5); j = math.exp(-u / .22); q = su(t / d); E.mira((me(5.0, 5.4, q), .1 + .10 * j * math.sin(t * 61), 1.5 + .10 * j * math.sin(t * 73)), (-.6, .1, 1.62), 24, 3 * j * math.sin(t * 50))

# ==================== la cola ====================
@plano(6, 'dia', CALLE + UNO + ('muleta',), 'sp', True)
def m(E, t, d):
    """Abres la puerta por la manana: el panadero, vendado y lleno de hollin, te mira con una ceja levantada."""
    w = math.sin(t * 3); p = E.p; p.en(0, .12, 0, 0); p.pose(braI=(14, 30), antI=60, braD=(66, -12), antD=96, tor=(2, 0, -5), cab=(4, 2 * w, 6)); p.cara(enfado=.9, parp=.45); E.mul.location = (.02, .62, -.06); E.mul.rotation_euler = (rad(8), 0, 0); E.mul.scale = (1.1,) * 3; E.cuenta(0, p, 1, .8, .40, golpe(t, .5, .3)); s = E.s; s.en(1.7, -.95, 0, 165); s.pose(cab=(6, 0)); E.nube_de(.3 + t * .4, (-.1, .1, 1.5), .35, .5); luz3(E, (0, 0), 1.2, 1., h=1.5); q = su(t / d); E.mira((me(3.6, 3.1, q), me(.4, .15, q), 1.5), (0, .05, me(1.58, 1.62, q)), 24, me(-2, 1, q))
@plano((6, 1.12, 0), 'dia', CALLE + UNO, 'fbvpheog', True)
def m(E, t, d):
    """Detras de el, la aldea entera en fila, cada uno con su 1. Hasta la gallina."""
    L = (('f', 0), ('b', .95), ('g', 1.7), ('v', 2.4), ('o', 3.7), ('h', 5.0), ('e', 5.9), ('p', 6.8))
    for i, (n, x) in enumerate(L):
        s = E.gente[n]; y = .55 - .12 * x + .12 * (i % 2); s.en(.3 - x, y - .35, 0, -2); u = math.sin(t * 3 + i)
        if n == 'g': s.pose(cab=8 * u, pI=0, pD=0, ala=8); s.cara(enfado=1)
        elif n == 'o': s.pose(braI=(4, 6), braD=(4, 6), cab=(0, 3 * u)); s.cara(enfado=1.)
        else: s.pose(braI=(66, -14), antI=96, braD=(66, -14), antD=96, cab=(0, 4 * u, 7 * (i % 2)), musD=(18 * max(0, math.sin(t * 12 + i)), 2)); s.cara(enfado=.9, parp=.35)
    bpy.context.view_layer.update()
    for i, (n, x) in enumerate(L):
        if n == 'g': E.encara(E.uno[i], E.gente[n].raiz.location + Vector((0, 0, 1.12)), .5)
        else: E.cuenta(i, E.gente[n], 1, .7, .34, act=False)
    luz3(E, (-1.2, .1), 1.35, 1.4, h=1.6); q = su(t / d); E.mira((me(3.6, 3.2, q), me(-3.3, -2.9, q), me(3.3, 3.0, q)), (-1.5, .10, me(1.22, 1.24, q)), 24, me(4, -2, q))
def _uno(E, t, n, palabra, x=0., y=-.12, dy=.5, dz=.1, e=1., h=1.55, cam=3.3, **p):
    """Uno de la fila, de cerca, suelta su palabra a la cara y su 1 pasa a 0."""
    s = E.gente[n]; k = golpe(t, .06, .3); s.en(x, y, 0, 0); return s, sal((t - .02) / .14) * (1 + .12 * k)
@plano(7, 'dia', CALLE + CERO + B('YOU.'), 'fb')
def m(E, t, d):
    """«You.» El granjero, senalandote."""
    s, k = _uno(E, t, 'f', 'YOU.'); u = en(t, 0, .12); s.pose(braD=(96 * u, -6), antD=4, braI=(10, 30), antI=70, tor=(8 * u, 6 * u), cab=(-4, 0)); s.cara(enfado=1, boca=.8); E.dice('YOU.', s, k, 0, .22, .10, .72); E.b.en(-1.2, .7, 0, 0); vivo(E.b, t); E.b.cara(enfado=.7); luz3(E, (0, 0), 1.2, .95, h=1.6); E.mira((3.2 - .25 * t, .15, 1.55), (0, .14, 1.82), 24, 2)
@plano((7, .48, 0), 'dia', CALLE + CERO + B('SHOULD.'), 'vh')
def m(E, t, d):
    """«Should.» La bibliotecaria, con las manos en la cadera."""
    s, k = _uno(E, t, 'v', 'SHOULD.'); s.pose(braD=(6, 46), antD=84, braI=(6, 46), antI=84, tor=(6, 0), cab=(6, 0, -8 * en(t, 0, .2))); s.cara(enfado=.8, boca=.6, parp=.3); E.dice('SHOULD.', s, k, 0, .12, .10, .46); E.h.en(-1.2, -.8, 0, 0); vivo(E.h, t); E.h.cara(enfado=.7); luz3(E, (0, 0), 1.2, .95, h=1.6); E.mira((3.2 - .25 * t, -.15, 1.55), (0, .06, 1.86), 24, -2)
@plano((7, .92, 0), 'dia', CALLE + CERO + B('HAVE.'), 'ge')
def m(E, t, d):
    """«Have.» La gallina."""
    g = E.g; k = sal((t - .02) / .14) * (1 + .12 * golpe(t, .06, .3)); g.en(.1, -.05, 0, 0); a = math.sin(t * 26); g.pose(ala=30 + 30 * a, cab=-10 * math.exp(-t * 6), pI=0, pD=0); g.cara(enfado=1); E.encara(E.bo['HAVE.'], (.1, .16, .84), .36 * k); E.e.en(-1.1, .4, 0, 0); vivo(E.e, t); luz3(E, (.1, 0), 1.15, .6, h=.6); E.mira((1.95 - .2 * t, .12, .62), (.05, .10, .84), 24, 2)
@plano((7, 1.36, 0), 'dia', CALLE + CERO + B('SAID.'), 'oe')
def m(E, t, d):
    """«Said.» El golem de hierro, desde arriba."""
    o = E.o; k = sal((t - .02) / .14) * (1 + .12 * golpe(t, .06, .3)); o.en(-.5, -.1, 0, 0); u = en(t, 0, .12); o.pose(tor=(14 * u, 0), cab=(6, 0), braI=(6, 8), braD=(6, 8)); o.cara(enfado=1); bpy.context.view_layer.update(); h = o.j['cab'].matrix_world @ Vector((0, 0, 10 * Q)); E.encara(E.bo['SAID.'], (h.x + .3, h.y + .25, h.z + .05), .82 * k); E.e.en(-1.7, 1.2, 0, -12); vivo(E.e, t); luz3(E, (-.3, 0), 1.3, 1.2, h=2.2); E.mira((4.0 - .25 * t, .2, 1.55), (-.3, .18, 2.42), 24, -2)
@plano((7, 1.80, 0), 'dia', CALLE + CERO + ('muleta',) + B('SOMETHING.'), 'pf', True)
def m(E, t, d):
    """«Something.» El panadero. Y se le cae la venda de un ojo."""
    s, k = _uno(E, t, 'p', 'SOMETHING.'); w = math.sin(t * 20) * math.exp(-t * 2); s.pose(braI=(14, 30), antI=60, braD=(me(40, 20, en(t, .4, .7)), me(70, 20, en(t, .4, .7))), antD=60, tor=(4, 0, -5), cab=(2 + 3 * w, 0, 6)); s.cara(enfado=me(1, .3, en(t, .5, .8)), pena=.9 * en(t, .5, .8), boca=.9 * (1 - en(t, .45, .6)), parp=.2); E.mul.location = (.02, .50, -.06); E.mul.rotation_euler = (rad(8), 0, 0); E.mul.scale = (1.1,) * 3; E.dice('SOMETHING.', s, k, 0, .08, .18, .345); E.nube_de(.25 + t * .5, (-.1, -.1, 1.9), .25, .5); E.f.en(-1.4, -.9, 0, 0); vivo(E.f, t); E.f.cara(enfado=.5); luz3(E, (0, 0), 1.2, .95, h=1.6); q = su(t / d); E.mira((me(3.3, 2.8, q), me(.25, .05, q), 1.55), (0, .05, me(1.86, 1.84, q)), 24, me(2, -1, q))

# ==================== toda la noche ====================
@plano(8, 'cuarto', ('pared', 'palabras', 'vela', 'mesa', 'hojas', 'pluma'), 's')
def m(E, t, d):
    """De noche, escribiendo a la luz de una vela, con ojeras, entre hojas tiradas."""
    w = math.sin(t * 22); x, y, z = W.x - .6, W.y, W.z; s = E.s; s.en(x, y, z, 0); s.pose(alto=-3, musI=(86, 8), panI=-84, musD=(86, 8), panD=-84, tor=(20, 0), cab=(14 + 1.5 * w, 4 * math.sin(t * 5)), braD=(58 + 2 * w, -12 + 4 * math.sin(t * 7)), antD=42, braI=(50, -40), antI=100); s.cara(parp=.45 + .5 * float(abs(t - .62) < .09), pena=.5); E.ojeras(1, 's'); E.grupos['mesa'].location = (x + .78, y, z - .02); E.grh.location = (x + .9, y, z); h = E.mano(s, 'D'); E.plu.location = h + Vector((.05, 0, .02)); E.plu.rotation_euler = (rad(20 + 10 * w), rad(150), rad(40)); E.enciende(t, 1, (x + .80, y + .55, z + .86), 120); foco(E.k1, (x + 2.8, y + 1.6, z + 2.6), (x, y, z + 1.3), 120, (196, 214, 255), 1.2); foco(E.k2, (x + 2.2, y - 2., z + 1.), (x, y, z + 1.2), 40, CAL, 1.5); q = su(t / d); E.mira((x + me(3.6, 3.1, q), y + me(-.7, -.2, q), z + me(1.9, 1.75, q)), (x + .2, y + .08, z + me(1.22, 1.28, q)), 24, me(3, -2, q))
@plano((8, .73, 0), 'cuarto', ('pared', 'palabras', 'circulo', 'vela'), 's')
def m(E, t, d):
    """La pared entera de palabras tachadas. Rodeas una con un circulo rojo, pero la tapas con la cabeza."""
    x, y, z = W.x - 2.05, W.y + .2, W.z; k = en(t, .1, d * .85); a = 6.283 * k; s = E.s; s.en(x, y, z, 180); s.pose(braD=(128 + 16 * math.sin(a), -10 + 24 * math.cos(a)), antD=12, braI=(10, 8), antI=20, cab=(-10, 0), tor=(-2, 0)); s.cara(); E.cir.scale = (1, max(.01, .9 * min(1, k * 1.5)), max(.01, min(1, k * 1.5))); E.cir.location = (W.x - 2.97, y, z + 1.98); E.enciende(t, 1, (x + .1, y + 1.5, z), 130); foco(E.k1, (x + 3., y - 1.8, z + 3.4), (x - .9, y, z + 1.8), 190, (255, 214, 160), 1.4); foco(E.k2, (x + 2.6, y + 2.4, z + 1.5), (x, y, z + 1.2), 60, (190, 210, 255), 1.5); q = su(t / d); E.mira((x + me(4.6, 4.0, q), y + me(.6, .1, q), z + me(1.7, 1.75, q)), (x - .6, y - .02, z + me(1.86, 1.90, q)), 24, me(-3, 2, q))

# ==================== al amanecer ====================
@plano(9, 'alba', CALLE + UNO + ('hogaza', 'muleta'), 'sp', True)
def m(E, t, d):
    """Al amanecer, por el fondo de la calle, viene cojeando una silueta con una hogaza. Tu esperas, de espaldas."""
    f = t * 8; x = -3.6 + .9 * t; p = E.p; p.en(x, .35, .03 * abs(math.cos(f)), 0); p.pose(musI=(18 * math.sin(f), 2), musD=(-10 * math.sin(f), 2), braI=(14, 30), antI=60, braD=(120, 10 + 10 * math.sin(t * 9)), antD=16, tor=(4, 0, 5 * math.sin(f)), cab=(0, 0, -4 * math.sin(f))); p.cara(boca=.4, parp=.2); E.pan_en(p, 'D'); E.mul.location = (x + .02, .88, -.06); E.mul.rotation_euler = (rad(8), rad(14 * math.sin(f)), 0); E.mul.scale = (1.1,) * 3; E.cuenta(0, p, 1, .8, .40); s = E.s; s.en(1.1, -.62, 0, 176); w = math.sin(t * 13); s.pose(braI=(0, 10), antI=30 + 20 * w, braD=(0, 10), antD=30 - 20 * w, tor=(-2, 0), cab=(0, -14)); E.cuenta(1, s, 1, .7, .32); luz3(E, (-1., 0), 1.2, 1.3, CAL, ALB, 1.4); q = su(t / d); E.mira((me(4.9, 4.5, q), me(.7, .4, q), me(1.9, 1.8, q)), (-.8, .0, me(1.50, 1.52, q)), 24, me(-3, 2, q))
@plano((9, 1.45, 0), 'alba', CALLE + UNO + ('hogaza',), 'pd', True)
def m(E, t, d):
    """El panadero te saluda con la hogaza. Detras, otro creeper."""
    w = math.sin(t * 10); p = E.p; p.en(-.1, -.22, 0, 0); p.pose(braD=(150, 10 + 12 * w), antD=10, braI=(14, 30), antI=60, tor=(0, 3 * w), cab=(0, 4 * w, 4)); p.cara(boca=.5, parp=.25); E.pan_en(p, 'D'); E.cuenta(0, p, 1, .8, .42); k = en(t, .25, .75); c = E.cc; c.en(-1.0 - .4 * (1 - k), me(.10, .66, k), 0, me(0, -6, k)); c.anda(t * 14, .8 * (1 - k)); c.j['cab'].rotation_euler = (rad(9 * k), 0, rad(-8 * k)); c.cara(enfado=.8); luz3(E, (-.3, 0), 1.25, 1., CAL, ALB, 1.4); q = su(t / d); E.mira((me(3.8, 3.2, q), me(-.5, .25, q), 1.5), (-.25, me(.0, .18, q), me(1.52, 1.50, q)), 24, me(-3, 2, q))
@plano(10, 'alba', CALLE + UNO, 's')
def m(E, t, d):
    """Coges aire, levantas la mano y abres la boca."""
    k = en(t, .1, .6); u = en(t, .62, .95); s = E.s; s.en(-.1, -.15, 0, 0); s.pose(braI=(me(20, 168, u), 14), antI=me(50, 20, u), braD=(20 * (1 - u), 10), antD=14, tor=(-10 * k * (1 - u), 0), cab=(-12 * k * (1 - u), 0)); s.cad.scale = (1 + .10 * k * (1 - u),) * 2 + (1 + .03 * k * (1 - u),); s.cara(boca=.2 * k + .7 * u, susto=.35 * k * (1 - u), parp=.0); E.cuenta(0, s, 1, 1.1, .36, .2 * abs(math.sin(t * 6)) * k); luz3(E, (-.1, 0), 1.2, 1., CAL, ALB, 1.6); q = su(t / d); E.mira((me(3.4, 4.3, q), me(.15, .48, q), me(1.55, 1.55, q)), (-.1, .08, me(1.74, 1.62, q)), 24, me(2, -3, q))
