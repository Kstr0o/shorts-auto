# En esta aldea tu madre crece cada vez que se enfada. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import madres, comun
from comun import *
from madres import Q, rad, OFF, LA, CI

FRASES = ["In this village, your mom grows every time she gets mad.", "You broke one vase. She's taller than the house.", "Your dad forgot her birthday once.", "That's why there's a lake.", "And then, the monsters come. Hundreds of them.", "So you run to your mom, and you say the worst thing you can think of.", "Mom. Your soup is bad.", "There are no more monsters.", "But now she's up in the clouds, and she can't hear you say sorry.", "So you climb. All night. Right up to her ear.", "Sorry, Mom.", "She shrinks. She hugs you.", "And then, she sees the other vase."]
PAUSA = [.12, .25, .10, .55, .25, .15, .45, .35, .20, .25, .45, .25, 0]
BLOQUES = [(0, 1), (2, 3), (4, 6), (7, 8), (9, 10), (11, 12)]
ENTRA, PLANOS, NP = [], {}, 0
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .75)
construir = madres.Madres
CAL, FRI, ROJ = (255, 232, 200), (196, 220, 255), (255, 170, 90)
O = OFF['pueblo']; HOR = tuple('z%d' % k for k in range(10)); CRE = ('k0', 'k1', 'k2')


def plano(entra, amb, ver, gente):
    def h(m):
        global NP; NP += 1; ENTRA.append(entra)
        def f(E, t, d): m(E, t, d); m(E, t, d)                                   # dos pasadas: lo que mira a la camara usa la de este fotograma
        PLANOS['p%02d' % NP] = (lambda E: E.base(amb, ver, gente), f); return m
    return h
def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    x, y, z = c; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def vivo(s, t, k=0, **p): w = math.sin(t * 2.3 + k); d = dict(braI=(6 + 3 * w, 5), antI=14, braD=(6 - 3 * w, 5), antD=14, tor=(0, 2 * w), cab=(2 * w, 0)); d.update(p); s.pose(**d)
def mitades(E, s, g=24):
    """Los dos trozos del jarron, uno en cada mano."""
    J = E.grupos['jarron']; J.location = (0, 0, 0); hi, hd = E.mano(s, 'I'), E.mano(s, 'D')
    for a, p, q in zip(E.jr, (hd, hi), (g, -g)): a.location = p + Vector((.02, 0, -.08)); a.rotation_euler = (rad(q), 0, 0); a.scale = (.85,) * 3
def rina(E, t, k, x, y=.1, mano=None, boca=None):
    """Tu madre, de altura k, echandote la bronca."""
    v = E.m; w = math.sin(t * 24); v.raiz.scale = (k,) * 3; v.en(x - .62 * k, O + y, 0, 0); m = en(t, .0, .25) if mano is None else mano; v.pose(braI=(8, 50), antI=86, braD=(me(60, 112, m), 6), antD=10 + 6 * w, tor=(12, 0), cab=(26, 0, 3 * w)); v.cara(enfado=1, boca=.55 + .4 * abs(math.sin(t * 12)) if boca is None else boca)
def rinen(s, t): w = math.sin(t * 24); s.pose(braI=(52, 34), antI=40, braD=(52, 34), antD=40, tor=(-4, 0), cab=(-4 + 2 * w, 0), musI=(0, 4), musD=(0, 4)); s.cara(susto=1, pena=.8, boca=.35)
CAM1 = (4.9, O + .7, .95), (-1, O, 2.5), 19, -3


# ==================== la regla ====================
@plano(0, 'vivo', ('pueblo', 'jarron'), 'msf')
def m(E, t, d):
    """Tu madre, enorme, te echa la bronca; a cada grito crece otro tramo. Tu, con los dos trozos del jarron."""
    k = 3.9 + 1.4 * sal((t - .22) / .16) + 2.0 * sal((t - .85) / .16) + 1.6 * sal((t - 1.5) / .16); rina(E, t, k, -5.2); s = E.s; s.en(1.0, O - .1, .04 * abs(math.sin(t * 24)), 0); rinen(s, t); mitades(E, s)
    f = E.f; w = math.sin(t * 24); f.en(-3.4, O + 2.7, 0, 150); f.pose(braI=(150, 20 + 10 * w), braD=(150, 20 - 10 * w), cab=(-40, 0)); luz3(E, (1, O, 0), 1., 1., h=1.4); foco(E.k4, (4, O + 3, 8), (-6, O, 7), 3600, CAL, 4); q = su(t / d); E.mira((4.9, O + me(.7, .2, q), me(.95, .75, q)), (-1, O, me(2.5, 3.7, q)), 19, me(-3, 2, q))
@plano((0, 1.95, 0), 'vivo', ('pueblo', 'jarron'), 'msp')
def m(E, t, d):
    """Desde detras de ti: asoma por encima de las casas y se agacha hacia ti. Otro tiron."""
    k = 6.6 + 1.3 * sal((t - .55) / .16); v = E.m; v.raiz.scale = (k,) * 3; w = math.sin(t * 20); q = en(t, 0, 1.0); v.en(-15.5, O, 0, 0); v.pose(tor=(me(4, 34, q), 0), braI=(me(20, 70, q), 30), antI=60, braD=(me(20, 70, q), 30), antD=60, cab=(me(10, -6, q), 0, 2 * w)); v.cara(enfado=1, boca=.3 + .5 * (math.sin(t * 9) > 0))
    s = E.s; s.en(.6, O - .1, 0, 180); s.pose(braI=(30, 34), antI=40, braD=(30, 34), antD=40, cab=(-34, 0), musI=(2 * w, 2), musD=(-2 * w, 2)); mitades(E, s); p = E.p; p.en(-3.0, O + 2.6, 0, 200); p.pose(braI=(150, 16), braD=(150, 16), cab=(-36, 0)); foco(E.k4, (8, O + 8, 14), (-10, O, 10), 5200, CAL, 5); luz3(E, (.6, O, 0), .8, 1., h=1.4); u = su(t / d); E.mira((me(5.2, 4.4, u), O + me(.9, .3, u), .7), (-5, O, me(4.9, 4.6, u)), 20, me(-3, 2, u))
@plano(1, 'vivo', ('pueblo', 'jarron'), 's')
def m(E, t, d):
    """Juntas los dos trozos, sonries y se vuelven a separar. Encima te crece la sombra."""
    k = en(t, .10, .34) * (1 - en(t, .72, .86)); w = math.sin(t * 26); s = E.s; s.en(0, O, 0, 0); s.pose(braI=(me(64, 72, k), me(18, -16, k)), antI=30, braD=(me(64, 72, k), me(18, -16, k)), antD=30, cab=(me(4, -14, en(t, .9, 1.15)), 0, 2 * w)); s.cara(susto=.3 + .7 * en(t, .8, .95), pena=.9, boca=.5, mira=.0); mitades(E, s, me(26, 4, k)); l = 1 - .55 * en(t, .7, 1.2); luz3(E, (0, O, 0), 1.1 * l, .9, h=1.4); q = su(t / d); E.mira((me(3.0, 2.5, q), O + me(-.5, .1, q), me(1.15, 1.2, q)), (0, O + .0, me(1.18, 1.26, q)), 24, me(3, -2, q))
@plano((1, 1.35, 0), 'vivo', ('pueblo',), 'msf')
def m(E, t, d):
    """Apoya el codo en el tejado, como en un mostrador, y tamborilea con los dedos."""
    k = 6.1; v = E.m; v.raiz.scale = (k,) * 3; w = math.sin(t * 15); b = .06 * max(0, w); v.en(-5.6, O + 1.3, 0, -14); v.pose(braI=(34, 62), antI=(10 + 12 * max(0, w)), braD=(20, 40), antD=100, tor=(6, 0, -5), cab=(24, -16, -4)); v.cara(enfado=1, parp=.35); s = E.s; s.en(1.5, O - 1.2, 0, 160); s.pose(cab=(-40, 0), braI=(10, 8), braD=(10, 8)); f = E.f; f.en(1.0, O + .9, 0, 185); f.pose(cab=(-40, 0), braI=(120, 30), braD=(20, 8))
    foco(E.k4, (9, O - 4, 13), (-5, O + 2, 8), 5200, CAL, 5); luz3(E, (1.3, O, 0), .7, 1.2, h=1.2); q = su(t / d); E.mira((me(14.5, 13.4, q), O + me(-2.4, -1.2, q), me(2.2, 2.8, q)), (-3, O + 2.0, me(5.6, 6.0, q)), 24, me(-3, 2, q))

# ==================== el lago ====================
@plano(2, 'vivo', ('pueblo', 'mesa'), 'mf')
def m(E, t, d):
    """Gorro de fiesta, tarta y una vela. Tu padre llega silbando con la azada y se queda helado."""
    k = en(t, .0, .7); a = en(t, .85, 1.0); g = 1 + .35 * sal((t - 1.25) / .16); E.fiesta(); v = E.m; v.raiz.scale = (g,) * 3; v.en(-.85, O - .35, 0, 0); v.pose(braI=(50, -30), antI=80, braD=(50, -30), antD=80, tor=(2, 0), cab=(4, 22 * en(t, .3, .6), 0)); v.cara(enfado=.5 + .5 * a, parp=.25, mira=(.9 * en(t, .2, .5), 0))
    f = E.f; f.en(-1.5 + .7 * k, O + me(3.4, 1.15, k), 0, me(-78, -24, en(t, .6, .85))); anda(f, t * 12 * (t < .72), 1 - en(t, .55, .75), braI=(me(30, 150, a), 16), braD=(me(30, 150, a), 16), cab=(me(-8, 16, a), 0)); f.cara(susto=a, boca=.5, pena=.8 * a); E.grupos['mesa'].location = (.15, O - .35, -.28); E.llv.scale = (1, 1, 1 + .25 * math.sin(t * 19)); luz3(E, (-.4, O, 0), 1.2, 1.1, h=1.4); bombilla(E.b1, (.35, O - .35, 1.65), 9, (255, 180, 90)); q = su(t / d); E.mira((me(4.4, 3.9, q), O + me(-.5, .5, q), me(1.9, 1.75, q)), (-.5, O + me(.15, .25, q), me(1.42, 1.50, q)), 24, me(-3, 2, q))
@plano(3, 'vivo', ('lagopie', 'barca'), 'f')
def m(E, t, d):
    """Tu padre pesca en el lago. La camara sube: el lago es un pie."""
    k = en(t, .28, 1.05); f = E.f; E.grupos['barca'].location = (3.0, LA, -.16 + .03 * math.sin(t * 3)); f.en(3.2, LA, .0, 180); f.pose(musI=(86, 6), musD=(86, 6), alto=-8, braI=(50, -8), antI=30, braD=(50, -8), antD=30, cab=(6, 0)); f.cara(pena=1, parp=.3); foco(E.k1, (0, LA + 4, 6), (2.8, LA, 1), 420 * (1 - k), CAL, 2); E.mira((me(-1.6, -13., k), LA + me(1.6, .1, k), me(3.4, 50., k)), (me(3.1, 3.4, k), LA, .4), me(26, 26, k), me(4, 0, k))

# ==================== los monstruos ====================
@plano(4, 'ocaso', ('pueblo', 'horda'), HOR + CRE)
def m(E, t, d):
    """Salen por el fondo de la calle, todos a la vez."""
    E.avanza(t, -1.0)
    for i, n in enumerate(HOR + CRE):
        q = E.gente[n]; x = -5.4 + 1.5 * t - 1.1 * (i // 5) + .3 * math.sin(i * 2.1); q.en(x, O + (i % 5 - 2) * 1.15 + .2 * math.sin(i * 3.7), .05 * abs(math.sin(t * 9 + i)), 5 * math.sin(i)); f = t * 9 + i
        if n[0] == 'k': q.anda(f, .8); q.cara(enfado=1)
        else: w = math.sin(f); q.zombi(t + i, musI=(28 * w, 3), musD=(-28 * w, 3), cab=(0, 0, 9 * math.sin(f * .5))); q.cara(enfado=1, boca=.4 + .4 * abs(math.sin(t * 5 + i)))
    foco(E.k1, (1.5, O + 3, 4), (-4, O, 1.5), 620, ROJ, 2.5); foco(E.k2, (1.5, O - 3, 2.5), (-4, O, 1.5), 420, FRI, 2.5); q = su(t / d); E.mira((me(3.2, 2.6, q), O + me(-.7, .5, q), me(.7, .95, q)), (-5, O, me(1.9, 1.7, q)), 23, me(4, -3, q))
@plano((4, 1.85, 0), 'ocaso', ('pueblo', 'horda'), ('s', 'f', 'p', 'v'))
def m(E, t, d):
    """Desde arriba: la calle entera llena, y cuatro vecinos corriendo delante."""
    E.avanza(t, .5, v=2.)
    for i, (n, x, y) in enumerate((('s', .6, .3), ('f', -.8, -1.4), ('p', -.5, 1.9), ('v', -2.2, .2))): q = E.gente[n]; q.en(x + 2.6 * t, O + y, 0, 4 * math.sin(i)); w = 1.5; anda(q, t * 16 + i, w, braI=(150, 24), braD=(150, 24), tor=(14, 0)); q.cara(susto=1, boca=1)
    foco(E.k1, (6, O + 4, 9), (-3, O, 1), 2600, ROJ, 4); foco(E.k2, (4, O - 6, 7), (-3, O, 1), 1300, FRI, 4); q = su(t / d); E.mira((me(7.4, 8.6, q), O + me(-1.4, -.2, q), me(6.6, 9.0, q)), (me(-3.6, -5.2, q), O + .0, 0), 22, me(-4, 2, q))
def horda_lejos(E, t, x=-9.): E.avanza(t, x, v=.8)
@plano(5, 'ocaso', ('pueblo', 'horda', 'olla', 'cuchara'), 'ms')
def m(E, t, d):
    """Tu madre remueve la sopa tan tranquila. Entras corriendo; detras viene la horda."""
    horda_lejos(E, t); v = E.m; a = t * 5; v.en(-.15, O + .78, 0, -50); v.pose(braD=(64 + 7 * math.sin(a), 6 + 9 * math.cos(a)), antD=8, braI=(20, 30), antI=70, cab=(16, 4 * math.sin(t * 4))); v.cara(boca=.2, parp=.3); c = E.grupos['cuchara']; c.location = E.mano(v) + Vector((.0, 0, .12)); c.rotation_euler = (rad(10 * math.cos(a)), rad(10 * math.sin(a)), 0); E.grupos['olla'].location = (.62, O + .12, 0)
    k = min(1., t / .95); s = E.s; s.en(me(-7.0, -.45, k), O - .78 + .5 * (1 - k), 0, me(-4, 38, en(t, .85, 1.1))); u = 1 - en(t, .9, 1.1); anda(s, t * 17 * (t < 1.0), 1.5 * u, braI=(me(20, 120, u), 20), braD=(me(20, 120, u), 20), tor=(16 * u, 0), cab=(me(-16, -4, u), 0)); s.cara(susto=1, boca=.9); luz3(E, (0, O, 0), 1.2, 1.2, a=ROJ, h=1.4); q = su(t / d); E.mira((me(5.0, 4.3, q), O + me(-1.0, .0, q), me(1.7, 1.55, q)), (-.5, O + .05, me(1.35, 1.38, q)), 24, me(-3, 2, q))
@plano((5, 1.45, 0), 'ocaso', ('pueblo', 'horda'), 's')
def m(E, t, d):
    """Miras atras, miras a tu madre, tragas saliva y coges aire."""
    horda_lejos(E, t + 1, -7.5); s = E.s; a = en(t, .0, .18) * (1 - en(t, .55, .8)); b = en(t, 1.0, 1.5); w = math.sin(t * 20); s.en(0, O, 0, 14); s.pose(braI=(me(20, 40, b), 20 + 10 * b), antI=60 + 30 * b, braD=(me(20, 40, b), 20 + 10 * b), antD=60 + 30 * b, tor=(-9 * b, 34 * a), cab=(me(0, -16, b), 62 * a, 0), alto=.5 * b); s.cara(susto=me(.9, .2, b), pena=.9, boca=.25 + .5 * b, parp=.75 * b); luz3(E, (0, O, 0), 1.15, .9, a=ROJ, h=1.3); q = su(t / d); E.mira((me(3.0, 2.3, q), O + me(.5, -.1, q), 1.3), (-.1, O + .05, me(1.28, 1.38, q)), 24, me(3, -2, q))

# ==================== la sopa ====================
@plano(6, 'ocaso', ('pueblo', 'olla', 'cuchara'), 'ms')
def m(E, t, d):
    """Mom. Ella se vuelve sonriendo y te ofrece la cuchara."""
    k = en(t, .1, .4); v = E.m; v.en(-.1, O + .72, 0, me(-50, -78, k)); v.pose(braD=(me(60, 82, k), 2), antD=me(10, 24, k), braI=(20, 30), antI=70, cab=(14 * k + 4, 0)); v.cara(boca=.35, parp=.25); c = E.grupos['cuchara']; c.location = E.mano(v) + Vector((0, -.10, .05)); c.rotation_euler = (rad(-me(10, 76, k)), 0, 0); E.grupos['olla'].location = (.66, O + .2, 0); s = E.s; s.en(-.02, O - .80, 0, 82); s.pose(braI=(8, 8), braD=(8, 8), cab=(-20, 0)); s.cara(boca=.5, pena=.6, susto=.4)
    luz3(E, (0, O, 0), 1.2, 1., a=ROJ, h=1.4); q = su(t / d); E.mira((me(4.0, 3.6, q), O + me(-.9, -.6, q), 1.5), (0, O + .0, 1.35), 24, me(-2, 1, q))
@plano((6, .62, 0), 'ocaso', ('pueblo', 'cuchara'), 'm')
def m(E, t, d):
    """Your soup is bad. La sonrisa se le queda; tiembla un ojo, bajan las cejas, parte la cuchara."""
    a, b, c_ = en(t, .75, .95), en(t, 1.1, 1.35), golpe(t, 1.42, .25); g = 1 + .22 * sal((t - 1.42) / .12); v = E.m; v.raiz.scale = (g,) * 3; x = a * (1 - b) * abs(math.sin(t * 34)); v.en(-.2, O, 0, -6); v.pose(braD=(92, -8), antD=40, braI=(20, 20), antI=60, tor=(0, 0), cab=(6 + 6 * b, 0, 5 * a * (1 - b) + 2 * c_)); v.cara(boca=.35 * (1 - a) + .0, parp=max(.25 * (1 - a), .35 * x), enfado=b, susto=.35 * a * (1 - b)); q_ = E.grupos['cuchara']; q_.location = E.mano(v) + Vector((.05, 0, .25)); q_.rotation_euler = (rad(-70), 0, rad(20)); luz3(E, (-.2, O, 0), 1.2, .9, a=ROJ, h=1.6); q = su(t / d); E.mira((me(3.1, 1.95, q), O + me(.35, .05, q), me(1.55, 1.55, q)), (-.1, O, me(1.55, 1.70, q)), 24, me(2, -2, q))
@plano(7, 'ocaso', ('pueblo', 'horda', 'pata'), HOR + CRE + ('s',))
def m(E, t, d):
    """El pie, del tamano de una casa, cae encima de la horda. Salen zombis volando."""
    t0 = .30; z = 26 * (1 - min(1, t / t0)) ** 1.0 if t < t0 else 0.; u = max(0, t - t0); E.avanza(min(t, t0), -2.5); P = E.grupos['pata']; P.location = (-6.5, O, z); P.rotation_euler = (0, 0, 0); g = golpe(t, t0, .3)
    for o, a, b, f, gg in E.ho:
        if u > 0 and a - 2.5 > -13: o.location.z = -50
    for i, n in enumerate(HOR + CRE):
        q = E.gente[n]; a = 6.283 * i / 13 + .3; r0 = 3.0; x, y = -6.0 + r0 * math.cos(a), r0 * .8 * math.sin(a); vz = 9 + 3 * math.sin(i * 2.2)
        if u <= 0: q.en(x, O + y, 0, 0); q.pose() if n[0] == 'k' else q.zombi(t + i)
        else: q.raiz.location = (x + 5 * math.cos(a) * u, O + y + 4.5 * math.sin(a) * u, max(.1, vz * u - 11 * u * u)); q.raiz.rotation_euler = (rad(300 * u * math.sin(i)), rad(360 * u), rad(200 * u)); q.cara() if n[0] == 'k' else q.cara(susto=1, boca=1)
    s = E.s; s.en(1.2, O - .9, .35 * abs(math.sin(min(u * 9, 3.14))) * (u > 0), 172); s.pose(braI=(150, -20), antI=70, braD=(150, -20), antD=70, cab=(-16, 0)); E.nube_de(u + .05, (-5.5, O, .0), 4.5, 3.2) if u > 0 else None; foco(E.k1, (2, O + 6, 10), (-5, O, 2), 4200, ROJ, 4); foco(E.k2, (3, O - 5, 5), (-5, O, 2), 1500, FRI, 4); w = temblor(t, .22 * g); q = su(t / d); E.mira(Vector((me(6.2, 5.8, q), O + .6, 1.1)) + w, Vector((-5, O, me(3.2, 2.9, q))) + w, 21, me(-3, 2, q) + 3 * g * math.sin(t * 50))
@plano((7, 1.05, 0), 'ocaso', ('pueblo', 'huella', 'pata'), HOR[:6] + ('k0',))
def m(E, t, d):
    """El pie se levanta: una huella con sus cinco dedos y los zombis planos. El ultimo se lo piensa y se va."""
    P = E.grupos['pata']; P.location = (-1.0, O, 1.2 + 16 * en(t, .0, .55)); E.grupos['huella'].location = (-.6, O, 0)
    for i, n in enumerate(HOR[:5]): q = E.gente[n]; x, y = ((-2.9, .1), (-1.2, .9), (-.9, -.9), (.9, .55), (.7, -.9))[i]; q.raiz.location = (x - .6, O + y, .07); q.raiz.rotation_euler = (0, 0, rad(70 * i)); q.raiz.scale = (1, 1, .09); q.pose(cuerpo=-90, alto=-10, braI=(20, 70), braD=(20, 70), musI=(0, 20), musD=(0, 20)); q.cara(susto=1)
    z = E.z5 if hasattr(E, 'z5') else E.zo[5]; a = en(t, .55, .75) * (1 - en(t, 1.0, 1.15)); k = en(t, 1.1, 1.3); z.en(1.9 + 1.5 * max(0, t - 1.2), O + 2.3 + 2.2 * max(0, t - 1.2), 0, me(-110, 40, k)); z.pose(braI=(me(88, 10, en(t, .5, .8)), 4), braD=(me(88, 10, en(t, .5, .8)), 4), musI=(28 * math.sin(t * 15) * (t > 1.2), 2), musD=(-28 * math.sin(t * 15) * (t > 1.2), 2), cab=(18 * a, 0)); z.cara(susto=.9, pena=.5); c = E.cr[0]; c.en(-5.4, O - 2.6, 0, 20); c.pose(); c.cara(pena=1); foco(E.k1, (4, O + 5, 9), (-1, O, 0), 2300, ROJ, 3); foco(E.k2, (3, O - 5, 6), (-1, O, 0), 1100, FRI, 3); q = su(t / d); E.mira((me(8.0, 7.4, q), O + me(.4, 1.0, q), me(7.2, 6.6, q)), (.1, O + .2, 0), 23, me(-3, 2, q))

# ==================== las nubes ====================
@plano(8, 'vivo', ('pueblo', 'anillo'), 'ms')
def m(E, t, d):
    """Desde el suelo: el vestido rojo se pierde en las nubes. Tu gritas desde abajo, del tamano de su una."""
    k = 24.; v = E.m; v.raiz.scale = (k,) * 3; v.en(-24, O + 1, 0, 0); v.pose(braI=(4, 6), braD=(4, 6), tor=(0, 0)); E.grupos['anillo'].location = (-21, O, 27 + .4 * t); s = E.s; j = abs(math.sin(t * 8)); s.en(.4, O - .35, .30 * j, 186); s.pose(braI=(150, 14 + 24 * j), antI=10, braD=(150, 14 + 24 * j), antD=10, cab=(-46, 0)); s.cara(boca=1); foco(E.k4, (10, O + 10, 20), (-18, O, 20), 14000, CAL, 8); luz3(E, (.4, O, 0), 1., 1.1, h=1.3); q = su(t / d); E.mira((me(4.0, 4.6, q), O + me(.5, .1, q), .40), (-6, O + .1, me(5.6, 8.0, q)), 17, me(-3, 2, q))
@plano((8, 1.75, 0), 'vivo', ('mar',), 'mg')
def m(E, t, d):
    """Arriba, la cabeza asoma del mar de nubes: brazos cruzados, morros, y una gallina posada en una nube."""
    k = 8.; v = E.m; v.raiz.scale = (k,) * 3; u = en(t, .5, .8); v.en(-3.2, CI, -12.2 + .15 * math.sin(t * 1.6), 0); v.pose(braI=(74, -30), antI=84, braD=(74, -30), antD=84, cab=(-6, 26 * u, 0)); v.cara(enfado=.9, parp=.55, mira=(.9 * u, 0)); g = E.g; g.en(5.0, CI - 2.0, -.35, 150); g.raiz.scale = (2.2,) * 3; g.pose(gira=14 * math.sin(t * 5)); foco(E.k4, (12, CI + 8, 9), (-2, CI, 2), 7200, CAL, 5); foco(E.k2, (10, CI - 9, 4), (-2, CI, 2), 3200, FRI, 6); q = su(t / d); E.mira((me(15.5, 14., q), CI + me(-1.6, .6, q), me(3.4, 3.0, q)), (-1, CI + .1, me(1.4, 1.6, q)), 25, me(3, -2, q))
@plano(9, 'vivo', ('pueblo', 'tela'), 's')
def m(E, t, d):
    """Trepas por los botones del vestido. Debajo, muy lejos, el pueblo."""
    f = t * 7.5; w = math.sin(f); E.grupos['tela'].location = (-.5, O, 0); s = E.s; z = 33.0 + .55 * t + .10 * abs(w); s.en(.28, O + .05 * w, z, 180); s.pose(braI=(150 + 24 * w, 12), antI=24, braD=(150 - 24 * w, 12), antD=24, musI=(42 + 30 * w, 8), musD=(42 - 30 * w, 8), panI=-50, panD=-50, tor=(0, 0), cab=(-34, 24 * math.sin(t * 2), 0)); s.cara(boca=.5, pena=.5); foco(E.k1, (4, O + 3, z + 4), (0, O, z + 1), 420, CAL, 2); foco(E.k2, (3, O - 3, z + 1), (0, O, z + 1), 200, FRI, 2); q = su(t / d); E.mira((me(3.9, 3.3, q), O + me(1.5, .9, q), z + 5.0), (.0, O + .1, z - .5), 20, me(-6, 4, q))
@plano((9, .95, 0), 'noche', ('pueblo', 'tela', 'luna', 'estrellas'), 's')
def m(E, t, d):
    """De noche, colgado de un boton de una sola mano, con la luna detras, y te quedas dormido un momento."""
    a = 14 * math.sin(t * 3.4); E.grupos['tela'].location = (-.5, O, 0); z = 43.2; s = E.s; s.en(.62, O, z - .28, 0); s.raiz.rotation_euler = (rad(a * .5), 0, rad(-52)); p = en(t, .25, .55) * (1 - en(t, .78, .86)); s.pose(braD=(8, 12), antD=10, braI=(176, 4), antI=0, musI=(6 + a * .5, 6), musD=(-4 - a * .5, 6), cab=(16 * p, 0, -10 * p)); s.cara(parp=p, boca=.45 * p + .9 * (t > .82), susto=.9 * (t > .82)); foco(E.k1, (2.6, O - 3.0, z + 2.4), (.5, O, z + 1), 300, (224, 232, 255), 1.6); foco(E.k2, (3.0, O - 1, z + .2), (.5, O, z + 1), 130, (160, 186, 255), 2); foco(E.k3, (3, O + 3, z + 3), (.5, O, z + 1), 200, (170, 196, 255), 1.5)
    q = su(t / d); E.mira((me(2.9, 2.6, q), O + me(-4.3, -3.9, q), z + me(.5, .7, q)), (.75, O + .1, z + 1.0), 24, me(3, -2, q)); E.astro(E.luna, 96, 12); E.luna.scale = (.95,) * 3
def en_hombro(E, k, x0, y0, z0, **p): v = E.m; v.raiz.scale = (k,) * 3; v.en(x0, y0, z0, 0); v.pose(**p); return v
@plano((9, 1.75, 0), 'alba', ('mar',), 'ms')
def m(E, t, d):
    """Amanece. Llegas al hombro y te asomas a una oreja mas grande que tu."""
    k = 12.; v = en_hombro(E, k, -3., CI, -17.6, braI=(4, 4), braD=(4, 4), cab=(0, 0)); v.cara(enfado=.6, parp=.75); u = en(t, .1, .8); f = t * 11; s = E.s; s.en(-1.5, CI + me(-6.2, -4.9, u), .45, 90); anda(s, f * (u < 1), 1.1 * (1 - en(t, .65, .8)), cab=(-12, 0), braI=(20, 20), braD=(20, 20)); s.cara(boca=.5, pena=.6); foco(E.k4, (14, CI - 8, 10), (-2, CI - 1, 3), 5000, (255, 214, 164), 5); foco(E.k2, (6, CI - 14, 3), (-2, CI - 4, 2), 3000, (255, 190, 200), 5); q = su(t / d); E.mira((me(15., 13., q), CI + me(-11.5, -10.5, q), me(4.6, 4.0, q)), (-.8, CI - 2.6, me(3.0, 2.8, q)), 27, me(-2, 2, q))

# ==================== perdon ====================
@plano(10, 'alba', ('mar',), 'ms')
def m(E, t, d):
    """Sorry, Mom. Con las manos en la boca, a la oreja. El ojo gigante se abre, te mira y se le caen las cejas."""
    k = 12.; a = en(t, .55, .8); v = en_hombro(E, k, -3., CI, -17.6, braI=(4, 4), braD=(4, 4), cab=(0, 0)); v.cara(enfado=.6 * (1 - a), pena=a, susto=.35 * a, parp=.75 * (1 - a), mira=(-.95 * a, 0), boca=.25 * a); s = E.s; s.en(-.9, CI - 4.75, .45, 60); s.pose(braI=(96, -12), antI=64, braD=(96, -12), antD=64, tor=(10, 0), cab=(-10, 0), alto=0); s.cara(boca=.7 * (t < .7), pena=1, parp=.5 * (t < .55)); foco(E.k4, (12, CI - 7, 9), (0, CI - 2, 3), 3800, (255, 220, 180), 4); foco(E.k2, (5, CI - 12, 3), (-1, CI - 4, 2), 2200, (255, 200, 206), 4); q = su(t / d); E.mira((me(9.6, 8.2, q), CI + me(-9.0, -8.2, q), me(3.0, 2.9, q)), (-.2, CI - 2.7, me(2.5, 2.7, q)), 27, me(2, -1, q))
@plano(11, 'vivo', ('pueblo',), 'ms')
def m(E, t, d):
    """Baja a tirones, contigo agarrado al hombro, hasta su tamano."""
    T = ((.06, 9.), (.30, 5.5), (.54, 3.), (.78, 1.)); k = 14.
    for a, b in T: k = me(k, b, sal((t - a) / .14))
    v = E.m; v.raiz.scale = (k,) * 3; v.en(-.8 - .55 * (k - 1), O + .2, 0, 0); v.pose(braI=(10, 30), antI=30, braD=(10, 30), antD=30, cab=(0, -20)); v.cara(pena=.7, boca=.3, susto=.3); s = E.s; c = en(t, .78, .95); p = Vector((-.8 - .55 * (k - 1) + .0, O + .2 - .37 * k, 1.43 * k - .2)); s.raiz.location = p.lerp(Vector((.1, O - .55, 0)), c); s.raiz.rotation_euler = (0, 0, rad(20)); w = math.sin(t * 24); s.pose(braI=(me(150, 30, c), 30 + 10 * w), braD=(me(150, 30, c), 30 - 10 * w), musI=(20 * w * (1 - c), 10), musD=(-20 * w * (1 - c), 10)); s.cara(susto=1 - .6 * c, boca=.9)
    foco(E.k4, (9, O + 6, 14), (-5, O, 8), 5200, CAL, 5); luz3(E, (-.4, O, 0), 1., 1.2, h=1.4); q = en(t, .05, .9); E.mira((me(11.5, 4.6, q), O + me(1.2, .3, q), me(3.2, 1.5, q)), (-1, O + .0, me(9.5, 1.30, q)), me(20, 24, q), me(-4, 1, q))
def abrazo(E, t): w = math.sin(t * 2.6); v = E.m; v.en(-.36, O, 0, 0); v.pose(braI=(74, -30), antI=36, braD=(74, -30), antD=36, tor=(10 + w, 0), cab=(12, 0, 8 + 2 * w)); s = E.s; s.en(.30, O + .04, 0, 180); s.pose(braI=(76, -22), antI=30, braD=(76, -22), antD=30, tor=(6, 0), cab=(-4, 0, -6)); return v, s
@plano((11, .95, 0), 'vivo', ('pueblo',), 'msf')
def m(E, t, d):
    """Te abraza. Tu padre, detras, llora con el gorro de fiesta que llega un ano tarde."""
    v, s = abrazo(E, t); v.cara(parp=1, boca=.15); s.cara(parp=1); f = E.f; w = math.sin(t * 9); f.en(-2.3, O + 1.05, 0, -14); f.pose(braI=(112, -22), antI=70, braD=(112, -22), antD=70, cab=(10 + 4 * w, 0)); f.cara(pena=1, parp=.7, boca=.4); luz3(E, (0, O, 0), 1.2, 1., h=1.4); a = rad(me(-62, -40, su(t / d))); E.mira((3.3 * math.cos(a), O + 3.3 * math.sin(a), 1.55), (-.15, O + .05, 1.30), 24, me(-2, 2, su(t / d)))
@plano(12, 'vivo', ('pueblo', 'jarron2'), 'ms')
def m(E, t, d):
    """Por encima de tu hombro abre un ojo. Delante, en la hierba, los trozos del otro jarron, y tu pie que los tapa."""
    v, s = abrazo(E, t); a = en(t, .35, .5); b = en(t, .8, 1.0); v.cara(parp=1 - a, susto=.55 * a * (1 - b), enfado=b, mira=(.0, -.6)); v.gira('tor', y=0); v.gira('cab', x=8 * (1 - a), y=8 + 16 * b); k = en(t, .9, 1.2); s.cara(parp=1); s.gira('musD', y=34 * k, x=-6); J = E.grupos['jarron2']; J.location = (1.15, O + .30, 0); luz3(E, (.4, O, 0), 1.2, 1., h=1.1); foco(E.k4, (2.6, O + 1.2, 1.6), (1.25, O + .28, .1), 60, CAL, .6); q = su(t / d); E.mira((me(3.6, 3.2, q), O + me(1.5, 1.2, q), me(2.15, 2.05, q)), (.35, O + .12, me(.92, .96, q)), 24, me(3, -1, q))
@plano((12, 1.55, 0), 'vivo', ('pueblo', 'jarron'), 'msf')
def m(E, t, d):
    """Como al principio: tu de cara con dos trozos en las manos y ella, detras, que vuelve a crecer a tirones."""
    k = 1.0 + 1.2 * sal((t - .05) / .16) + 1.7 * sal((t - .5) / .16); rina(E, t, k, -5.2 * min(1, (k - .6) / 3.3), mano=0, boca=.3); s = E.s; s.en(1.0, O - .1, 0, 0); rinen(s, t); mitades(E, s); f = E.f; w = math.sin(t * 24); f.en(-3.4, O + 2.7, 0, 150); f.pose(braI=(150, 20 + 10 * w), braD=(150, 20 - 10 * w), cab=(-40, 0)); luz3(E, (1, O, 0), 1., 1., h=1.4); foco(E.k4, (4, O + 3, 8), (-6, O, 7), 3600, CAL, 4); E.mira(CAM1[0], (-1, O, me(1.9, 2.5, su(t / d))), 19, -3)
