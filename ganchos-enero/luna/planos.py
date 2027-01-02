# En esta aldea alguien tiene que sujetar la luna (historia larga). Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import luna, comun
from comun import *
from luna import Q, rad, HT, LU, PX, MX, TX, R3

FRASES = ["In this village, somebody has to hold up the moon.", "One night each. And my dad's on night eleven.", "If you let go, it lands on all of us. That's the rule. Nobody's ever tested it.", "The baker does it with one hand. The farmer brings a chair.", "But my dad shakes. All night. And he won't come down.", "Everybody says, \"What a hero.\" And I say, \"He hasn't eaten since Tuesday.\"", "So I grab some bread, and I climb the tower. A hundred and twelve steps. Twice, because I dropped the bread.", "And up there, it's freezing. And the moon is humming. Like somebody singing with their mouth closed.", "\"Dad. Eat.\" \"I can't.\" \"Then let me hold it.\" \"No!\"", "He's never yelled at me before.", "And that's when I see his boots. They're not touching the floor.", "He's not holding it up. He's holding it down.", "\"Dad. What happened to mom?\"", "And he goes quiet. \"It was her night. You were one day old.\"", "\"Everybody said she fell.\" \"She didn't fall. It went up. And she didn't let go.\"", "And that song? He's hummed it by my bed my whole life.", "It's hers. She's still up there.", "So I drop the bread. Again. And I grab the moon.", "And it pulls. My feet leave the floor. Dad grabs my ankles. His feet leave the tower.", "So I scream. And the baker wakes up. And he doesn't even ask. He grabs my dad's boots.", "Then the farmer. Then the chair. Then the fisherman, who was asleep in the chair.", "One long line of people, from the moon to the street. And it's still going up.", "And then, it stops.", "The golem's got us.", "And he pulls. Down past the tower. Down past the roofs. And it lands in the square. Softly. Like a boat.", "And on top of it, there's a woman. Eyes shut. Still holding on.", "She thinks it's still that night.", "And she says, \"Who's watching the baby?\"", "And I say, \"He's okay. He dropped the bread.\"", "So now, nobody holds the moon. And it's never fallen. Not once.", "We just tied it to the golem.", "Anyway. Has anybody checked on the sun?"]
PAUSA = [0.15, 0.15, 0.2, 0.2, 0.2, 0.25, 0.45, 0.2, 0.35, 0.35, 0.3, 0.5, 0.35, 0.25, 0.5, 0.3, 0.5, 0.15, 0.15, 0.15, 0.2, 0.3, 0.35, 0.5, 0.3, 0.3, 0.35, 0.6, 1.3, 0.2, 0.55, 0]
BLOQUES = [(0, 1), (2, 2), (3, 3), (4, 5), (6, 6), (7, 7), (8, 9), (10, 11), (12, 13), (14, 14), (15, 16), (17, 18), (19, 20), (21, 23), (24, 25), (26, 27), (28, 29), (30, 31)]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
construir = luna.Luna
ENTRA, PLANOS = [], {}
LUN, FAR, AZU, DOR = (222, 232, 255), (255, 190, 120), (150, 184, 255), (255, 206, 130)
ALD = ('mundo', 'casas', 'puertas', 'nubes', 'torre', 'ventanas'); TOP = ALD + ('moon', 'soga', 'nudo'); NOT = tuple('nota%d' % k for k in range(9)); TODOS = 'hspf12345'


def plano(entra, amb, ver, gente='', aire=False):
    """Apunta el plano que sigue: con que empieza, ambiente, que se ve y quien sale."""
    def f(m): ENTRA.append(entra); PLANOS['p%02d' % len(ENTRA)] = (lambda E: (setattr(E, 'aire', aire), E.base(amb, ver, gente)), m); return m
    return f
def lz(E, c, k=1., e=1., h=1.2, a=LUN, b=FAR, r=AZU):
    """Principal de luna por la derecha de camara, relleno calido de farol por la izquierda y contra azul."""
    x, y, z = c; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.2, 2.2, 2.8), P(0, 0, h), 170 * q, a, 1.5 * e); foco(E.k2, P(2.8, -2.8, 1.4), P(0, 0, h), 75 * q, b, 2. * e); foco(E.k3, P(-2.6, .9, 3.6), P(0, 0, h + .4), 190 * q, r, 1.2 * e)
def brillo(E, z, k=1., x=None, rgb=LUN): foco(E.k4, ((MX + 1.9) if x is None else x, 0, z - .03), ((MX + 2.2) if x is None else x + .3, 0, z - 3), 120 * k, rgb, 2.6)
def quieto(s, x, y, g, t, f=0., z=0, **p): r_ = math.sin(t * 2.2 + f); s.en(x, y, z, g); d = dict(braI=(8 + 3 * r_, 7), braD=(8 - 3 * r_, 7), antI=16, antD=16, tor=(2 + 1.5 * r_, 0), cab=(3 * r_, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d); return s
def dedo(E, s, p, n='D'): E.toca(s, p, n); h = E.mano(s, n); s.raiz.location.z += p[2] - h.z
def lleva(E, o, s, n='D', g=(0, 0, 90), d=(0, 0, 0)): o.location = E.mano(s, n) + Vector(d); o.rotation_euler = tuple(map(rad, g))
def sube(t, a, b, h): u = (t - a) / (b - a); return h * math.sin(math.pi * u) if 0 < u < 1 else 0.
T0 = lambda z=0: (PX, 0, HT + z)


# ==================== la norma ====================
@plano(0, 'plata', TOP, 's')
def m(E, t, d):
    """Lo alto de la torre: tu padre, con la luna entera encima, temblando."""
    s = E.sujeta(t, 1.3); s.cara(enfado=.5, pena=.5, boca=.55 + .1 * math.sin(t * 20), parp=.25 + .25 * (math.sin(t * 9) > .5)); E.nieve(t, T0(2), (3, 4, 4), .8); lz(E, T0(.3), 1.5); brillo(E, E.mo.location.z, 1.1); q = su(t / d); E.mira((me(-1.1, -1.7, q), me(1.4, .8, q), HT + .95), (PX, .0, HT + me(2.5, 2.4, q)), me(21, 22, q), me(-2, 2, q))
@plano((0, 1.23, 0), 'plata', TOP, 'sf12')
def m(E, t, d):
    """Desde la calle: la torre con la luna en la punta y tres vecinos que miran hacia arriba."""
    E.sujeta(t, 1.2); [quieto(E.gente[n], x, y, g, t, i * 2, cab=(-34, 4 * math.sin(t + i)), tor=(-5, 0)) for i, (n, x, y, g) in enumerate((('f', 1.9, -1.35, 186), ('1', 2.6, 1.5, 172), ('2', .6, .55, 180)))]; lz(E, (1.5, 0, 0), 1.1, 1.3); brillo(E, E.mo.location.z, 2.5); q = su(t / d); E.mira((me(8.2, 7.2, q), me(-.9, -.3, q), .75), (-7.5, .0, me(8.6, 9.6, q)), 15, me(2, -2, q))
@plano(1, 'plata', ('murete', 'rayas', 'tiza'), 'h')
def m(E, t, d):
    """El hijo apunta otra raya en la pared: once."""
    W = Vector((300, 200, 40)); E.ray.location = W + Vector((.02, 0, .42)); k = en(t, .25, .75); E.ryl[10].scale = (1, 1, max(.001, k)); s = E.h; z = .42 + .23 - .46 * k; p = W + Vector((.06, .58, z)); s.en(W.x + .62, W.y + 1.1, W.z - 1, 176); s.pose(braI=(112 - 10 * k, 6), antI=8, braD=(10, 8), antD=20, cab=(-10, me(-14, 44, en(t, .9, 1.2))), tor=(0, -6)); dedo(E, s, p, 'I'); s.raiz.location.z = W.z - 1; E.tiz.location = p; E.ryl[10].location.z = .0 + .23 * (1 - k); s.cara(pena=.4, boca=.2 * en(t, .9, 1.1))
    lz(E, W + Vector((.3, .1, -1)), .8, .8, 1.3, LUN, FAR); q = su(t / d); E.mira(W + Vector((me(4.3, 3.9, q), me(-.9, -.3, q), .45)), W + Vector((0, .30, me(.10, .14, q))), 24, me(3, -1, q))
@plano((1, 1.2, 0), 'plata', TOP, 's')
def m(E, t, d):
    """De cerca: las ojeras, los dientes apretados, la escarcha."""
    s = E.sujeta(t, 1.5); s.cara(pena=.7, boca=.45, parp=.35 + .3 * (math.sin(t * 7) > .2), mira=.3 * math.sin(t * 3)); E.vaho(t, s); E.nieve(t, T0(1.8), (1.6, 1.6, 1.4), .5); lz(E, T0(.9), .55, .7, 1.2); brillo(E, E.mo.location.z, .5); q = su(t / d); E.mira((PX + me(2.5, 2.1, q), me(.5, .2, q), HT + 1.75), (PX, 0, HT + 2.02), 26, me(-4, 2, q))

# ==================== si la sueltas ====================
@plano(2, 'plata', ALD + ('moon', 'pan'), 'pf1b')
def m(E, t, d):
    """Lo que cuentan: la luna le cae encima a media calle. Quedan cuatro pares de botas."""
    tc = min(1.25, d * .6); k = min(1, t / tc); z = me(11, 0, k ** 2.2); b = .25 * math.exp(-(t - tc) / .12) * abs(math.sin((t - tc) * 14)) if t > tc else 0; E.mo.location = (-2.2, 0, z + b - .06); xf = -2.2 + LU / 2
    for i, (n, y) in enumerate((('p', -1.55), ('f', -.5), ('1', .55), ('b', 1.6))):
        s = E.gente[n]; w = math.sin(t * 12 + i)
        if t < tc: s.en(-.9 + .25 * (i % 2), y, 0, 0); s.pose(cab=(-38, 6 * math.sin(t * 2 + i)), braI=(8 + 130 * en(t, tc * .55, tc), 20), antI=40, braD=(8 + 130 * en(t, tc * .55, tc), 20), antD=40, tor=(-8, 0)); s.cara(susto=en(t, tc * .3, tc * .7), boca=.8 * en(t, tc * .4, tc * .7))
        else: s.en(xf - .22, y, -.62, 0); s.pose(cuerpo=-90, musI=((8 + 7 * w) * (t > tc + .5), 8), musD=((8 - 7 * w) * (t > tc + .5), 8), braI=170, braD=170)
    if t > tc: E.nube_de((t - tc) * 1.5, (xf + .1, 0, .05), 1.3, 2.4)
    lz(E, (0, 0, 0), 1.2, 1.2); foco(E.k4, (-2.2, 0, z - .05), (-2.2, 0, -1), 200 * k, LUN, 4); j = math.exp(-(t - tc) / .12) if t > tc else 0; q = su(t / d); E.mira((me(7.4, 6.6, q), me(1.0, .5, q), 1.1 + .10 * j * math.sin(t * 60)), (-.6, 0, me(2.3, 2.0, k)), 22, me(-3, 2, q) + 1.5 * j * math.sin(t * 50))
@plano((2, 1.93, 0), 'plata', ALD, 'fb1')
def m(E, t, d):
    """Tres vecinos. El de en medio levanta un dedo para preguntar; los otros dos lo miran; lo baja."""
    k = en(t, .1, .45) * (1 - en(t, .95, 1.35)); m = en(t, .5, .85); quieto(E.f, -.15, -.95, 4, t, 0, cab=(0, 46 * m), braI=(46, -22), antI=84, braD=(46, -22), antD=84); E.f.cara(enfado=.9 * m, parp=.2); quieto(E.gente['1'], -.15, .95, -4, t, 2, cab=(0, -46 * m), braI=(46, -22), antI=84, braD=(46, -22), antD=84); E.gente['1'].cara(enfado=.9 * m, parp=.2)
    quieto(E.b, .05, 0, 0, t, 1, braD=(8 + 150 * k, 6), antD=16 + 20 * (1 - k), cab=(-6 * k + 14 * en(t, 1., 1.3), 0)); E.b.cara(boca=.5 * k, susto=.5 * m, pena=.6 * m, mira=(0, 0)); lz(E, (0, 0, 0), .9, .95, 1.5); q = su(t / d); E.mira((me(4.2, 3.8, q), me(-.3, .1, q), 1.45), (0, 0, 1.38), 22, me(2, -2, q))
@plano(3, 'plata', ALD + ('moon', 'pan'), 'p')
def m(E, t, d):
    """El panadero, con una mano, comiendose un pan."""
    w = math.sin(t * 7); s = E.sujeta(t, .1, 'p', .0, braI=(186, 4), antI=0, braD=(74 + 8 * w, -18), antD=92 + 6 * w, cab=(4, 10 * math.sin(t * 2)), musI=(0, 4), musD=(0, 4), tor=(0, 4)); s.cara(boca=.3 + .3 * max(0, w), parp=.45); lleva(E, E.pan, s, 'D', (0, 62, 60), (.16, .02, -.10)); E.pan.scale = (.85,) * 3; E.nieve(t, T0(2), (3, 4, 4), .4); lz(E, T0(.3), 1.1); brillo(E, E.mo.location.z, .9); q = su(t / d); E.mira((PX + me(5.0, 4.5, q), me(-1.0, -.5, q), HT + 1.2), (PX, .0, HT + 1.85), 22, me(-2, 2, q))
@plano((3, 1.27, 0), 'plata', ALD + ('moon', 'silla'), 'f')
def m(E, t, d):
    """El granjero, sentado en su silla, con la luna en las manos y los ojos cerrados."""
    u = math.sin(t * 2.4); E.sil.location = (PX, 0, HT); s = E.sujeta(t, .05, 'f', -.20, musI=(84, 8), musD=(84, 8), panI=-60, tor=(-6 + 2 * u, 0), cab=(20 + 5 * u, 0, 14)); s.raiz.location.x = PX + .05; s.cara(parp=1, boca=.25 + .25 * max(0, u)); lz(E, T0(.0), 1.1); brillo(E, E.mo.location.z, .8); q = su(t / d); E.mira((PX + me(4.9, 4.5, q), me(1.5, 1.0, q), HT + 2.15), (PX, .0, HT + 1.15), 22, me(3, -2, q))

# ==================== pero mi padre tiembla ====================
@plano(4, 'plata', TOP, 'sp')
def m(E, t, d):
    """El panadero le ofrece el relevo; el padre, temblando, dice que no con la cabeza."""
    k = en(t, .1, .45); n = math.sin(t * 13) * en(t, .5, .7); s = E.sujeta(t, 1.6, cab=(-4, 26 * n)); s.cara(pena=.7, enfado=.4, boca=.5, parp=.2); r = E.p; quieto(r, PX - .75, -1.15, 46, t, braI=(76 * k, -6), antI=20 * k, cab=(-4, 6)); r.raiz.location.z = HT; r.cara(pena=.5 * k, boca=.4 * k * (t < .8)); E.nieve(t, T0(1.8), (2.5, 2.5, 2.5), .6); lz(E, T0(.3), 1.1); brillo(E, E.mo.location.z, .9); q = su(t / d); E.mira((PX + me(4.0, 3.5, q), me(.9, .4, q), HT + 1.35), (PX - .1, -.25, HT + 1.72), 22, me(-3, 2, q))
@plano((4, 1.26, 0), 'plata', TOP, 'sh')
def m(E, t, d):
    """El hijo, solo en la calle, mira hacia lo alto de la torre."""
    E.sujeta(t, 1.3); s = E.h; quieto(s, 3.3, .35, 180, t, cab=(-30, 0), tor=(-4, 0)); lz(E, (3.3, .3, 0), .8, .9, .8); brillo(E, E.mo.location.z, 2.5); q = su(t / d); E.mira((me(6.2, 5.9, q), me(.9, .6, q), me(.55, .5, q)), (-3.0, .0, me(5.4, 5.9, q)), 15, me(-2, 1, q))
@plano(5, 'plata', ALD, 'fb123')
def m(E, t, d):
    """Desde arriba: los vecinos aplauden mirando a la torre."""
    for i, (n, x, y) in enumerate((('f', .1, -.95), ('b', -.25, .15), ('1', .2, 1.15), ('2', -1.2, -.5), ('3', -1.25, .85))): s = E.gente[n]; w = abs(math.sin(t * 11 + i * .9)); s.en(x, y, .05 * abs(math.sin(t * 7 + i)), 0); s.pose(braI=(92, -6 - 24 * (1 - w)), antI=34, braD=(92, -6 - 24 * (1 - w)), antD=34, cab=(-34, 5 * math.sin(t * 3 + i)), tor=(-4, 0)); s.cara(boca=.7, susto=.35)
    lz(E, (0, 0, 0), 1.1, 1.1, 1.5); q = su(t / d); E.mira((me(3.3, 2.9, q), me(.5, .2, q), me(4.5, 4.2, q)), (-.35, .1, 1.2), 23, me(4, -3, q))
@plano((5, 1.15, 0), 'plata', ALD + ('pan',), 'hfb12')
def m(E, t, d):
    """Entre las piernas de todos, el hijo no aplaude. Mira a camara."""
    for i, (n, x, y, g) in enumerate((('f', -.55, -.78, 6), ('b', -.6, .80, -6), ('1', -1.5, -.25, 0), ('2', -1.5, 1.3, 0))): s = E.gente[n]; w = abs(math.sin(t * 11 + i * .9)); s.en(x, y, 0, g); s.pose(braI=(92, -6 - 24 * (1 - w)), antI=34, braD=(92, -6 - 24 * (1 - w)), antD=34, cab=(-30, 0), tor=(-4, 0)); s.cara(boca=.6, susto=.3)
    h = E.h; quieto(h, .35, 0, 0, t, cab=(-4, 7 * math.sin(t * 1.6)), braI=(50, -24), antI=80, braD=(50, -24), antD=80); h.cara(parp=.35, pena=.3, boca=.35 * (.5 + .5 * math.sin(t * 13)) * (t > .45)); lz(E, (.3, 0, 0), .8, .85, .9); q = su(t / d); E.mira((me(3.3, 2.5, q), me(.35, .1, q), me(1.05, 1.0, q)), (0, 0, me(1.15, 1.02, q)), 24, me(-3, 1, q))

# ==================== el pan y la escalera ====================
@plano(6, 'plata', ALD + ('pan',), 'hp')
def m(E, t, d):
    """El panadero va a morder; el hijo le quita el pan de la mano y sale corriendo hacia la camara."""
    k = en(t, .28, .48); c = en(t, .46, d * .95); p = E.p; quieto(p, -.5, .5, -10, t, braD=(70 - 20 * k, -14), antD=88 - 30 * k, cab=(4, -24 * k)); p.cara(boca=.75 * (1 - .5 * k), susto=k); h = E.h; x = me(-1.5, -.25, en(t, 0, .3)) + 2.6 * c; y = me(-.75, -.28, en(t, 0, .3)) - .55 * c; anda(h, t * 22, 1.15) ; h.en(x, y, .06 * abs(math.sin(t * 22)), me(28, -8, c)); h.pose(musI=40 * math.sin(t * 22), musD=-40 * math.sin(t * 22), braD=(24 * math.sin(t * 22), 6), antD=40, braI=(me(20, 128, en(t, .05, .3)), -4), antI=14, tor=(14, 0), cab=(-10, 0)); h.cara(boca=.5, susto=.2)
    if t < .36: lleva(E, E.pan, p, 'D', (0, 20, 60), (.08, 0, .06))
    else: lleva(E, E.pan, h, 'I', (0, 24, 80), (.02, .10, .26))
    E.pan.scale = (1.15,) * 3; lz(E, (0, 0, 0), .95, 1., 1.1); q = su(t / d); E.mira((me(4.6, 4.4, q), me(.9, .3, q), 1.05), (0, me(.1, -.15, q), 1.05), 22, me(3, -3, q))
def _escala(E, t, k0, v, f=12.): k = k0 + v * t; return (R3.x + .8, R3.y + k, R3.z + k + .74 + .07 * abs(math.sin(t * f)))
@plano((6, 1.81, 0), 'cuarto', ('escalera', 'pan'), 'h')
def m(E, t, d):
    """La escalera de la torre: el hijo sube con el pan en alto."""
    s = E.h; x, y, z = _escala(E, t, -2.6, 2.1); w = math.sin(t * 12); s.en(x, y, z - .1, 90); s.pose(musI=(30 + 44 * w, 2), panI=-46 + 20 * w, musD=(30 - 44 * w, 2), panD=-46 - 20 * w, tor=(16, 0), cab=(-8, -34), braI=(134 + 6 * w, 4), antI=10, braD=(30 * w, 6), antD=40); s.cara(boca=.45, pena=.3); lleva(E, E.pan, s, 'I', (0, 20, 90), (.05, .08, .08)); E.pan.scale = (1.3,) * 3
    _luzesc(E, y, z); q = t / d; E.mira((R3.x + 4.7, me(y + .8, y + .1, q), z + 1.15), (R3.x + .6, y + .2, z + .80), 22, me(3, -2, q))
def _luzesc(E, y, z): foco(E.k1, (R3.x + 2.6, y + 1.8, z + 2.4), (R3.x, y, z + .7), 210, FAR, 1.); foco(E.k2, (R3.x + 2.8, y - 2.4, z + 1.), (R3.x, y, z + .6), 130, AZU, 1.6); foco(E.k3, (R3.x - .7, y + 1.8, z + 2.2), (R3.x, y, z + .8), 70, DOR, .6); [bombilla(l, (R3.x - .5, R3.y + k, R3.z + k + 4.6), 60 * llama(t_(E), k)) for l, k in zip((E.b1, E.b2, E.b3), (-2, 3, 8))]
def t_(E): return getattr(E, 'reloj', 0.)
@plano((6, 2.97, 0), 'cuarto', ('escalera', 'pan'), 'h')
def m(E, t, d):
    """Se le escapa el pan y baja rebotando por los escalones. El hijo lo ve irse."""
    s = E.h; x, y, z = _escala(E, 0, 3.0, 0); k = en(t, .12, .5); s.en(x, y, z, 90); s.pose(musI=(34, 2), panI=-40, musD=(-4, 2), braI=(150 - 90 * k, 8), antI=14, braD=(20 + 20 * k, 10), antD=20, tor=(8 - 14 * k, -34 * k), cab=(10 * k, -62 * k)); s.cara(susto=.9 * k, boca=.6 * k, pena=.5 * k)
    u = max(0, t - .12); n = u / .24; i = int(n); f = n - i; py = y + .3 - 1. * n; E.pan.location = (R3.x + .85, py, R3.y * 0 + R3.z + (py - R3.y) + .95 + .55 * 4 * f * (1 - f) + 1.0 * max(0, 1 - n)); E.pan.rotation_euler = (rad(520 * u), 0, rad(90)); E.pan.scale = (1.2,) * 3; _luzesc(E, y - .6, z - .3); q = su(t / d); E.mira((R3.x + 5.6, y - me(.2, .9, q), z + me(1.4, .7, q)), (R3.x + .5, y - me(.45, 1.3, q), z + me(.5, -.4, q)), 22, me(-3, 3, q))
@plano((6, 4.05, 0), 'cuarto', ('escalera', 'pan'), 'h')
def m(E, t, d):
    """Otra vez arriba, a cuatro patas, con el pan en la boca."""
    s = E.h; x, y, z = _escala(E, t, 1.2, 1.3, 9); w = math.sin(t * 9); s.en(x, y, z - .04, 90); s.pose(tor=(34, 0), cab=(-22, -38), musI=(50 + 34 * w, 4), panI=-60, musD=(50 - 34 * w, 4), panD=-60, braI=(70 - 30 * w, 4), antI=16, braD=(70 + 30 * w, 4), antD=16); s.cara(parp=.45, pena=.8, boca=.4); bpy.context.view_layer.update(); E.pan.location = s.j['cab'].matrix_world @ Vector((6.2 * Q, 0, 1.2 * Q)); E.pan.rotation_euler = (0, rad(10 * w), rad(150)); E.pan.scale = (1.15,) * 3
    _luzesc(E, y, z); q = t / d; E.mira((R3.x + 3.6, me(y + 2.2, y + 1.7, q), z + 1.9), (R3.x + .7, y + .25, z + .62), 24, me(-4, 3, q))

# ==================== arriba ====================
@plano(7, 'plata', TOP + ('pan',), 'sh')
def m(E, t, d):
    """El hijo asoma por el suelo de la torre, tiritando; el padre, de espaldas a el, tiembla."""
    k = en(t, 0, .55); E.sujeta(t, 1.3).cara(pena=.6, boca=.4, parp=.3); h = E.h; w = math.sin(t * 34); h.en(PX - .35, -1.35, HT - 1.15 * (1 - k), 10); h.pose(braI=(64 + 2 * w, -26), antI=70, braD=(64 - 2 * w, -26), antD=70, cab=(-6 + 2 * w, 2 * w), tor=(6, 1.5 * w)); h.cara(susto=.4, boca=.35 + .2 * (w > 0), pena=.5); bpy.context.view_layer.update(); E.pan.location = h.j['tor'].matrix_world @ Vector((5 * Q, 0, 7 * Q)); E.pan.rotation_euler = (0, 0, rad(100)); E.vaho(t, h, 1.2); E.nieve(t, T0(1.6), (2.5, 3, 2.5), 1., 1.2); lz(E, T0(.1), 1.05, 1., 1.); brillo(E, E.mo.location.z, .9); q = su(t / d); E.mira((PX + me(4.3, 3.9, q), me(-1.5, -1.0, q), HT + 1.25), (PX - .1, me(-.5, -.6, q), HT + 1.35), 22, me(3, -2, q))
def _canto(E, t): E.sujeta(t, .9).cara(pena=.5, parp=.5, boca=.3); h = E.h; quieto(h, PX + .15, -.95, 20, t, cab=(-40, 10 * math.sin(t * 1.5)), tor=(-6, 0)); h.raiz.location.z = HT; h.cara(susto=.6, boca=.35)
@plano((7, 1.11, 0), 'plata', TOP + NOT, 'sh')
def m(E, t, d):
    """La luna canta: notas que salen de su cara. El hijo la escucha con la boca abierta."""
    _canto(E, t); lz(E, T0(.2), .95, .95, 1.2); brillo(E, E.mo.location.z, .9); q = su(t / d); E.mira((PX + me(4.5, 4.1, q), me(-.9, -.4, q), HT + me(.95, .88, q)), (PX, -.25, HT + me(2.1, 2.3, q)), 20, me(-3, 1, q)); E.canta(t, (MX + LU / 2 + .35, -.1, HT + 2.5), 1.35, 9, 1.9, 2.6, .36)
@plano((7, 2.19, 0), 'plata', TOP + NOT, 'sh')
def m(E, t, d):
    """De cerca: el hijo, debajo de la luna, con las notas cayendole alrededor de la cara."""
    _canto(E, t + 1.08); h = E.h; k = en(t, .5, 1.); h.cara(susto=.6, boca=.35 - .1 * k, pena=.3 * k); lz(E, (PX + .15, -.95, HT), .6, .75, 1.); brillo(E, E.mo.location.z, .7); q = su(t / d); E.mira((PX + me(3.1, 2.6, q), me(-1.5, -1.2, q), HT + me(.75, .7, q)), (PX + .15, -.85, HT + me(1.25, 1.4, q)), 26, me(3, -2, q)); E.canta(t + 1.08, (PX - .1, -.9, HT + 1.3), .9, 8, 1.7, 1.2, .36)

@plano(8, 'plata', TOP + ('pan',), 'sh')
def m(E, t, d):
    """«Papa. Come.» El pan, en alto. El padre aparta la cara."""
    k = en(t, .05, .35); n = en(t, .6, .85); s = E.sujeta(t, 1.2, cab=(6, me(-34, 30, n))); s.cara(pena=.8, boca=.35 * n, parp=.2); h = E.h; quieto(h, PX + .42, -.72, 42, t, braI=(24 + 128 * k, -2), antI=8, cab=(-32, 0), tor=(-2, 0)); h.raiz.location.z = HT + .05 * k; h.cara(pena=.5, boca=.5 * (t < .55)); lleva(E, E.pan, h, 'I', (0, 0, 80), (0, .02, .10)); E.nieve(t, T0(1.5), (2, 2, 2), .6); lz(E, T0(.2), .9, .9, 1.3); brillo(E, E.mo.location.z, .7); q = su(t / d); E.mira((PX + me(3.5, 3.1, q), me(.7, .2, q), HT + 1.4), (PX + .1, -.28, HT + 1.45), 23, me(3, -2, q))
@plano((8, 1.17, 0), 'plata', TOP + ('pan',), 'sh')
def m(E, t, d):
    """«Pues dejame a mi.» Salta para llegar a la luna y se queda a un palmo."""
    f = (t / .46) % 1; z = .55 * 4 * f * (1 - f); s = E.sujeta(t, 1.2, cab=(8, -26)); s.cara(susto=.5, pena=.6, boca=.3); h = E.h; h.en(PX + .55, -.85, HT + z, 12); h.pose(braI=(176, 12), antI=4, braD=(176, 12), antD=4, musI=(30 * (z > .1), 6), panI=-50 * min(1, z * 4), musD=(8, 6), panD=-40 * min(1, z * 4), cab=(-28, 0)); h.cara(enfado=.5, boca=.55); E.pan.location = (PX + .6, .55, HT + .12); E.pan.rotation_euler = (rad(90), 0, 0); lz(E, T0(.2), .95, .95, 1.3); brillo(E, E.mo.location.z, .8); q = su(t / d); E.mira((PX + me(4.0, 3.7, q), me(-.9, -.4, q), HT + 1.1), (PX + .1, -.35, HT + 1.55), 22, me(-3, 2, q))
@plano((8, 2.1, 0), 'plata', TOP, 's')
def m(E, t, d):
    """«¡No!» La cara del padre, enorme."""
    k = en(t, .0, .16); s = E.sujeta(t, 2.2, cab=(10 * k, -14)); s.cara(enfado=1, susto=.3, boca=1.15 * k * (1 - .5 * en(t, d * .6, d))); E.vaho(t, s, 1.5); E.nieve(t, (PX - 1.1, 0, HT + 1.8), (.9, 1.6, 1.4), .5); lz(E, T0(.9), .6, .7, 1.2); brillo(E, E.mo.location.z, .5); q = sal(t / .3); E.mira((PX + me(2.6, 1.55, q), -.35, HT + me(1.6, 1.55, q)), (PX, -.02, HT + 1.96), 25, 5 + 2 * math.sin(t * 40) * (1 - q))
@plano(9, 'plata', ALD + ('moon',) + ('pan',), 'h')
def m(E, t, d):
    """El hijo, con el pan contra el pecho. Baja los ojos."""
    E.mo.location = (MX, 0, HT + 2.32); k = en(t, d * .35, d * .75); h = E.h; quieto(h, PX + .45, -.7, 0, t, braI=(60, -28), antI=76, braD=(60, -28), antD=76, cab=(me(-16, 16, k), 3), tor=(4, 0)); h.raiz.location.z = HT; h.cara(pena=1, susto=.35 * (1 - k), parp=.45 * k, boca=.15); bpy.context.view_layer.update(); E.pan.location = h.j['tor'].matrix_world @ Vector((5.4 * Q, 0, 6.5 * Q)); E.pan.rotation_euler = (0, 0, rad(95)); E.nieve(t, T0(1.1), (1.4, 1.6, 1.2), .5); lz(E, (PX + .4, -.7, HT), .55, .7, .9); q = su(t / d); E.mira((PX + me(2.7, 2.35, q), me(-.4, -.6, q), HT + 1.0), (PX + .45, -.7, HT + 1.02), 27, me(-2, 1, q))

# ==================== las botas ====================
@plano(10, 'plata', TOP + ('pan',), 'sh')
def m(E, t, d):
    """Sus ojos bajan... y se abren: mira a los pies del padre."""
    E.sujeta(t, 1.2); k = en(t, .35, .8); h = E.h; quieto(h, PX - .35, -1.15, 52, t, tor=(me(4, 26, k), 0), cab=(me(-6, 12, k), me(-10, 6, k)), braI=(56, -26), antI=76, braD=(56, -26), antD=76, alto=-2.5 * k, musI=(20 * k, 4), panI=-36 * k, musD=(14 * k, 4), panD=-36 * k); h.raiz.location.z = HT; h.cara(susto=k, pena=.6 * (1 - k), boca=.5 * k); E.pan.location = (PX - .1, -.95, HT + .55); E.pan.rotation_euler = (0, 0, rad(140)); lz(E, T0(.0), .85, .85, .8); brillo(E, E.mo.location.z, .7); q = su(t / d); E.mira((PX + me(3.0, 2.5, q), me(-1.6, -1.2, q), HT + me(1.5, 1.35, q)), (PX - .2, -.72, HT + me(.95, .8, q)), 24, me(3, -2, q))
@plano((10, 1.1, 0), 'plata', TOP, 'sh')
def m(E, t, d):
    """A ras de suelo: las botas del padre cuelgan a un palmo del suelo. Detras, los ojos del hijo."""
    s = E.sujeta(t, 1.1, z=.40, dz=.05 * math.sin(t * 3)); h = E.h; w = math.sin(t * 2); h.en(PX - 1.25, -1.35, HT, 74); h.pose(tor=(58, 0), cab=(-34, 0), alto=-5.5, musI=(70, 8), panI=-110, musD=(70, 8), panD=-110, braI=(70, 10), antI=6, braD=(70, 10), antD=6); h.cara(susto=1, boca=.6); foco(E.k1, (PX + 1.3, 1.0, HT + 1.5), (PX, 0, HT + .2), 26, LUN, .5); foco(E.k2, (PX - .9, .9, HT + 1.5), (PX - 1.2, -1.3, HT + .6), 34, FAR, .7); foco(E.k3, (PX - 2.4, .8, HT + 1.8), (PX, -.2, HT + .3), 60, AZU, .8); q = su(t / d); E.mira((PX + me(.45, .30, q), me(2.7, 2.45, q), HT + .34), (PX - .42, -.05, HT + .50), 24, me(-3, 2, q))
@plano(11, 'plata', TOP, 's')
def m(E, t, d):
    """Entero: la luna tira hacia arriba, el padre cuelga de ella y la soga lo ata al suelo."""
    k = .5 - .5 * math.cos(t * 4.2); s = E.sujeta(t, 1., dz=.10 + .34 * k, musI=(10 + 8 * k, 6), musD=(-14 * k, 6), panI=-20, panD=-24); s.cara(pena=.7, enfado=.3, boca=.5, parp=.2); E.nieve(t, T0(1.5), (2.5, 3, 2.5), .5); lz(E, T0(.3), 1.2, 1.05); brillo(E, E.mo.location.z, 1.); q = su(t / d); E.mira((me(-2.2, -2.9, q), me(2.6, 1.9, q), HT + 3.0), (PX, 0, HT + 1.45), 29, me(3, -2, q))
@plano((11, .95, 0), 'plata', TOP, 's')
def m(E, t, d):
    """De lejos: la torre entera retiene a la luna como a un globo."""
    k = .5 - .5 * math.cos(t * 4.6); E.sujeta(t, 1., dz=.10 + .55 * k); E.mo.rotation_euler.y = rad(5 * k); lz(E, T0(.0), 1.6, 1.5); brillo(E, E.mo.location.z, 1.8); q = su(t / d); E.mira((me(2.2, 3.4, q), me(-7.2, -6.2, q), HT + me(-2.4, -2.0, q)), (PX - .5, 0, HT + 2.6), 22, me(-4, 2, q))

# ==================== mama ====================
@plano(12, 'plata', ALD + ('moon',), 'h')
def m(E, t, d):
    """«Papa. ¿Que le paso a mama?»"""
    E.mo.location = (MX, 0, HT + 2.35); h = E.h; quieto(h, PX + .45, -.5, 6, t, cab=(-26, 8 + 4 * math.sin(t * 1.3)), tor=(-2, 0)); h.raiz.location.z = HT; h.cara(pena=.9, susto=.25, boca=.45 * abs(math.sin(t * 7)) * (t < d - .4)); E.nieve(t, T0(1.1), (1.4, 1.6, 1.2), .5); lz(E, (PX + .4, -.5, HT), .6, .75, .9); q = su(t / d); E.mira((PX + me(2.9, 2.3, q), me(-.1, -.35, q), HT + 1.15), (PX + .45, -.48, HT + 1.05), 26, me(2, -1, q))
@plano(13, 'plata', TOP, 's')
def m(E, t, d):
    """El padre deja de temblar. Mira hacia otro lado."""
    k = en(t, 0, .7); s = E.sujeta(t, 1.3 * (1 - k), cab=(me(-6, 14, k), me(-16, 30, k))); s.cara(pena=1, parp=.25 + .3 * k, mira=.5 * k, boca=0); E.nieve(t, T0(1.8), (1.6, 1.6, 1.4), .5); lz(E, T0(.9), .55, .7, 1.2); brillo(E, E.mo.location.z, .5); q = su(t / d); E.mira((PX + me(2.5, 2.1, q), me(-.5, -.2, q), HT + 1.72), (PX, 0, HT + 1.98), 26, me(-2, 2, q))
@plano((13, .85, 0), 'alba', ALD + ('moon', 'bebe'), 'ms')
def m(E, t, d):
    """Su noche: la madre sujeta la luna tan contenta; el padre, al lado, con el bebe en brazos."""
    u = math.sin(t * 3); m_ = E.sujeta(t, .1, 'm', .0, cab=(4, -24 + 4 * u), tor=(0, 3 * u)); E.mo.location.z = HT + 2.19; m_.cara(boca=.5, parp=.15); s = E.s; quieto(s, PX + .12, -1.02, 24, t, braI=(52, -20), antI=70, braD=(52, -14), antD=62, cab=(22, 8)); s.raiz.location.z = HT; s.cara(boca=.25, parp=.3); bpy.context.view_layer.update(); E.beb.location = s.j['tor'].matrix_world @ Vector((6.2 * Q, 0, 6.5 * Q)); E.beb.rotation_euler = (rad(6 + 5 * u), rad(-20), rad(24)); lz(E, T0(.2), .5, .95, 1.4, (255, 226, 190), DOR, (255, 190, 150)); brillo(E, E.mo.location.z, .3, rgb=(255, 236, 214)); q = su(t / d); E.mira((PX + me(3.9, 3.5, q), me(.6, .1, q), HT + 1.35), (PX, -.5, HT + 1.5), 23, me(3, -2, q))
@plano(14, 'luna', ALD + ('flor',), 'f12b')
def m(E, t, d):
    """Al pie de la torre, los vecinos con la cabeza baja alrededor de una amapola."""
    for i, (n, x, y, g) in enumerate((('f', -4.0, -1.35, 50), ('1', -5.1, -.55, 12), ('2', -5.1, .60, -14), ('b', -4.0, 1.4, -52))): quieto(E.gente[n], x, y, g, t, i, cab=(34, 0), tor=(10, 0), braI=(40, -24), antI=64, braD=(40, -24), antD=64); E.gente[n].cara(pena=1, parp=.7)
    E.flo.location = (-3.3, .0, -.02); E.flo.rotation_euler.z = rad(90); E.flo.scale = (1.3,) * 3; foco(E.k4, (-2.2, .5, 2.2), (-3.3, 0, .3), 40, (255, 232, 210), .5); lz(E, (-4, 0, 0), 1., 1.1, .9, LUN, FAR); q = su(t / d); E.mira((me(.9, .4, q), me(-.5, .2, q), me(1.9, 1.7, q)), (-4.1, .05, me(.95, 1.0, q)), 23, me(-2, 2, q))
@plano((14, .96, 0), 'alba', ALD + ('moon', 'bebe'), 'ms')
def m(E, t, d):
    """La luna sube y la madre no la suelta. El padre, con el bebe en brazos, estira una mano."""
    z = .1 + 5.2 * (t / 1.9) ** 1.7; m_ = E.sujeta(t, .1, 'm', z, musI=(24 * math.sin(t * 9), 6), musD=(-24 * math.sin(t * 9), 6), panI=-20, panD=-20, cab=(20, 0)); m_.cara(susto=.6, boca=.5); s = E.s; quieto(s, PX + .35, -.95, 12, t, braI=(me(60, 168, en(t, 0, .3)), 4), antI=6, braD=(52, -14), antD=66, cab=(-38, 10), tor=(-8, 0)); s.raiz.location.z = HT; s.cara(susto=1, boca=.8, pena=.6); bpy.context.view_layer.update(); E.beb.location = s.j['tor'].matrix_world @ Vector((6.0 * Q, -.08, 6.0 * Q)); E.beb.rotation_euler = (rad(8), rad(-20), rad(12)); lz(E, T0(.2), .55, 1., 1.4, (255, 226, 190), DOR, (255, 190, 150)); k = en(t, .1, d); E.mira((PX + me(4.6, 5.2, k), me(1.2, .7, k), HT + .75), (PX - .2, -.2, HT + me(1.9, 4.6, k)), me(21, 17, k), me(-2, 3, k))
@plano((14, 2.57, 0), 'alba', ALD + ('moon',), 'm')
def m(E, t, d):
    """De cerca, en el aire: aprieta los ojos y se agarra con las dos manos."""
    z = 9 + 1.2 * t; w = math.sin(t * 5); m_ = E.sujeta(t, .4, 'm', z, musI=(18 * w, 8), musD=(-18 * w, 8), panI=-24, panD=-24, cab=(-4, 6 * w)); m_.raiz.rotation_euler.x = rad(5 * w); m_.cara(parp=en(t, .25, .45), pena=.6, susto=.4 * (t < .3), boca=.2); lz(E, T0(z), .45, .9, 1.4, (255, 226, 190), DOR, (255, 190, 150)); brillo(E, E.mo.location.z, .25); q = su(t / d); E.mira((PX + me(3.5, 3.0, q), me(-.9, -.4, q), HT + z + .6), (PX, 0, HT + z + 1.55), 23, me(5, -3, q))
@plano(15, 'cuarto', ('cuarto', 'vela', 'banco') + NOT, 'sh')
def m(E, t, d):
    """El cuarto: el padre, sentado junto a la cama, tararea; el hijo duerme."""
    O = luna.olvido.R; r = lambda *p: (O.x + p[0], O.y + p[1], O.z + p[2]); h = E.h; h.en(O.x - 1.95, O.y - 2.5, O.z + .56 + .12 - .75 * .66, 0); h.pose(cuerpo=-90, cab=(8, 24), braI=(14, 6), antI=40, braD=(8, 6), antD=10); h.cara(parp=1, boca=.15); E.ban.location = r(-1.95, -.78, 0); E.ban.scale = (1, .30, 1); u = math.sin(t * 2.6); s = E.s; s.en(O.x - 1.95, O.y - .80, O.z + .56 - .75 + .0, -58); s.pose(musI=(86, 5), panI=-84, musD=(86, 5), panD=-84, tor=(10 + 2 * u, 0), cab=(12 + 2 * u, -6), braI=(46, -4), antI=20, braD=(40, 6), antD=30); s.cara(parp=.75, boca=.12); E.enciende(t, 1, r(-2.5, -1.62 - .4, 1.0) if 0 else r(-2.55, -1.5, 1.0), 46)
    foco(E.k1, r(1.6, .6, 2.6), r(-1.9, -1.8, .9), 130, FAR, 1.2); foco(E.k2, r(1.4, -2.9, 2.6), r(-1.9, -2.3, .6), 60, AZU, 1.2); q = su(t / d); E.mira(r(me(2.0, 1.7, q), me(-1.7, -1.5, q), me(2.35, 2.2, q)), r(-1.9, -1.80, .78), 21, me(3, -2, q)); E.canta(t, r(-2.3, -1.3, 1.35), .8, 6, .95, 1.0, .4)
@plano(16, 'plata', ALD + ('moon',) + NOT, 'h')
def m(E, t, d):
    """El hijo levanta la cabeza: la cancion viene de arriba."""
    E.mo.location = (MX, 0, HT + 2.35); k = en(t, .1, .6); h = E.h; quieto(h, PX + .5, -.35, 4, t, cab=(me(6, -42, k), 0), tor=(-6 * k, 0)); h.raiz.location.z = HT; h.cara(susto=.9 * k, boca=.5 * k, pena=.5); lz(E, (PX + .5, -.35, HT), .65, .75, .9); brillo(E, HT + 2.35, .6); q = su(t / d); E.mira((PX + me(2.9, 2.6, q), me(-.9, -.6, q), HT + me(.85, .8, q)), (PX + .4, -.35, HT + me(1.1, 1.25, q)), 24, me(3, -2, q)); E.canta(t + 1, (PX + .55, -.3, HT + 1.55), .9, 8, .9, 1.7, .4)
@plano((16, .55, 0), 'plata', ALD + ('moon',) + NOT, 'hm')
def m(E, t, d):
    """La camara trepa por la cara de la luna: arriba, dos manos agarradas al borde y un pelo naranja."""
    E.mo.location = (MX, 0, HT + 2.35); xf = MX + LU / 2; E.tumbada(t, xf, .0, cab=(-70 + 2 * math.sin(t * 2.6), 0, 8)); k = su(min(1, t / 1.15)); z = me(2.2, LU + 2.35 + .2, k); foco(E.k1, (xf + 3.4, 2.0, HT + LU + 4.4), (xf - .4, 0, HT + LU + 2.5), 150, LUN, 1.2); foco(E.k2, (xf + 2.6, -2.4, HT + LU + 2.), (xf - .4, 0, HT + LU + 2.5), 50, FAR, 1.4); foco(E.k3, (xf - 3., .6, HT + LU + 4.6), (xf - .5, 0, HT + LU + 2.6), 130, AZU, 1.); E.mira((xf + me(3.6, 3.3, k), me(-.5, .3, k), HT + z - .1), (xf, 0, HT + z + .05), 23, me(-3, 3, k)); E.canta(t + 2, (xf - 1.2, .0, HT + 2.35 + LU + .35), .9, 9, 1.1, 2.6, .36)

# ==================== me agarro ====================
@plano(17, 'plata', TOP + ('pan',), 's')
def m(E, t, d):
    """El pan cae, rebota y rueda hacia el borde."""
    E.sujeta(t, 1.1); u = max(0, t - .02); z = [(.0, .34, 1.1), (.34, .60, .30), (.60, .78, .12)]; h = next((1.05 * (1 - ((u - a) / (b - a)) ** 2) if k == 0 else H * 4 * ((u - a) / (b - a)) * (1 - (u - a) / (b - a)) for k, (a, b, H) in enumerate(z) if a <= u < b), 0.); E.pan.location = (PX + .15 + .5 * u, -.75 - .25 * u, HT + .14 + h); E.pan.rotation_euler = (rad(90 * en(u, 0, .34)), rad(260 * u), rad(70)); E.pan.scale = (1.25,) * 3; foco(E.k1, (PX + 1.2, .8, HT + 1.6), (PX + .2, -.7, HT + .2), 30, LUN, .5); foco(E.k2, (PX + .5, -2.6, HT + 1.1), (PX, -.8, HT + .2), 26, FAR, .8); foco(E.k3, (PX - 2.2, -.4, HT + 1.9), (PX, -.6, HT + .2), 55, AZU, .8); q = su(t / d); E.mira((PX + me(.50, .40, q), me(1.25, 1.05, q), HT + .55), (PX + .2, -.75, HT + me(.55, .36, q)), 24, me(4, -3, q))
@plano((17, 1.05, 0), 'plata', TOP, 'sh')
def m(E, t, d):
    """El hijo toma carrerilla, salta y se cuelga del borde de la luna."""
    zl = HT + 2.35; xs, zc = MX + LU / 2 - .12, zl - E.largo('h') - .1; k = min(1, t / .30) ** 1.3; j = min(1, max(0, (t - .30) / .34)); c = max(0, t - .64); s = E.sujeta(t, 1.2, cab=(0, 34 * en(t, .3, .6))); s.cara(susto=en(t, .3, .5), boca=.5); h = E.h; x = me(PX - 2.0, xs - .8, k) if t < .30 else me(xs - .8, xs, j); z = HT + (0 if t < .30 else me(0, zc - HT, sal(j))); w = math.sin(t * 24); h.en(x, -1.05, z, 0); sw = 26 * math.exp(-c / .5) * math.cos(c * 7) * (c > 0)
    h.pose(musI=(40 * w * (1 - j) + 20 * j, 6), musD=(-40 * w * (1 - j) - 10 * j, 6), panI=-20, panD=-20, braI=(me(30, 180, en(t, .24, .5)), 10), antI=4, braD=(me(30, 180, en(t, .24, .5)), 10), antD=4, tor=(10 * (1 - j), 0), cab=(-20, 0)); h.raiz.rotation_euler.y = rad(-sw * .7); h.raiz.location.x += math.sin(rad(sw * .7)) * 1.2; h.cara(enfado=.6, boca=.7); lz(E, T0(.3), 1.1, 1., 1.3); brillo(E, E.mo.location.z, .9); q = su(t / d); E.mira((PX + me(4.9, 4.5, q), me(.7, .1, q), HT + .95), (PX, -.5, HT + 1.75), 21, me(-3, 2, q))
def _sube(E, t, z, L='hs', y=-.35, am=6, dx=8):
    """La luna sube y de su borde cuelga la fila L. z: altura de la cara de abajo sobre la torre."""
    E.mo.location = (MX, 0, HT + z); E.mo.rotation_euler = (rad(1.5 * math.sin(t * 2)), rad(-2 + 1.5 * math.sin(t * 1.7)), 0); return E.fila(t, (MX + LU / 2 - .08, y, HT + z + .04), L, am, 2.6, .6, dx)
def _tira(E, T):
    """T: desde que empieza a tirar. A los .42 se parte la soga; a los 2.15 el padre le coge los tobillos."""
    k = en(T, 2.12, 2.42); z = 2.35 + .35 * en(T, 0, .3) + .27 * max(0, T - .5) + 1.2 * max(0, T - 2.5) ** 1.3; R = E.fila(T, (MX + LU / 2 - .08, -.8, HT + z + .04), 'h', 5, 3., .6, 6); E.mo.location = (MX, 0, HT + z); h = E.h; h.cara(susto=1, boca=.9); w = math.sin(T * 15) * (1 - k); h.pose(braI=(180, 3), antI=2, braD=(180, 3), antD=2, musI=(26 * w, 4), panI=-20, musD=(-26 * w, 4), panD=-20, cab=(16, 8 * w)); p = R['h']; s = E.s
    a = en(T, .5, .9); g = en(T, 1.5, 1.95) * (1 - en(T, 2.05, 2.25)); zs = max(0, p.z - HT - E.largo('s') - .02) * k; s.en(me(me(PX - .1, PX - .3, a), p.x, k), me(.35, p.y, k), HT + zs, -40 * a * (1 - k)); r = me(me(150, 96 + 14 * math.sin(T * 11), a), 180, k); s.pose(braI=(r, 5 + 16 * a * (1 - k)), antI=4, braD=(r, 5 + 16 * a * (1 - k)), antD=4, cab=(-30, 0), tor=(8 * g, 0), alto=-3 * g, musI=(4 + 34 * g, 5), panI=-62 * g, musD=(-4 + 38 * g, 5), panD=-62 * g); s.cara(susto=.9, boca=.7); E.ens(E.cap, True); E.ojeras(1, 's')
    c = en(T, .42, .5); E.ata((PX - .25, 0, HT + .02), mv((PX - .05, .3, HT + .8), (PX - .9, .6, HT + .15), c)); E.nud.location = s.raiz.location + Vector((0, 0, .76)); brillo(E, E.mo.location.z, .9); return p
@plano(18, 'plata', TOP, 'sh', True)
def m(E, t, d):
    """Tira: la soga se parte y el hijo se va para arriba, pataleando."""
    _tira(E, t); lz(E, T0(.3), 1.1, 1., 1.3); q = su(t / d); E.mira((PX + me(4.9, 4.7, q), me(.9, .4, q), HT + .95), (PX, -.2, HT + me(1.7, 2.1, q)), 20, me(3, -2, q))
@plano((18, 1.97, 0), 'plata', TOP, 'sh', True)
def m(E, t, d):
    """De cerca: el padre salta y le coge los tobillos. Y se va con el."""
    p = _tira(E, t + 2.07); lz(E, (PX, -.6, HT + .8), .9, .9, 1.3); E.mira((p.x + 3.4, me(.9, .5, su(t / d)), HT + 1.15), (p.x, me(-.3, p.y, en(t, 0, .4)), p.z - .1), 24, me(-4, 3, su(t / d)))
@plano((18, 3.14, 0), 'plata', TOP, 'sh', True)
def m(E, t, d):
    """Desde el suelo de la torre: las botas del padre pasan por encima del pretil y se van."""
    z = 2.35 + 2.5 + 1.7 * t; R = _sube(E, t, z, 'hs', -.35, 7, 12); E.h.cara(susto=1, boca=1); E.s.cara(susto=1, boca=.7); w = math.sin(t * 12); E.s.pose(braI=(180, 5), antI=3, braD=(180, 5), antD=3, musI=(30 * w, 8), panI=-30, musD=(-30 * w, 8), panD=-30, cab=(20, 0)); E.ens(E.cap, True); E.sog.location = (PX - .3, .3, HT + .05); E.sog.rotation_euler = (rad(84), 0, rad(40)); E.sog.scale = (1, 1, 1.2); E.nud.location = (0, 0, -900); lz(E, T0(2.), 1.2, 1.2, 1.2); brillo(E, HT + z, 1.3); q = su(t / d); E.mira((PX + me(3.6, 3.9, q), me(1.3, .9, q), HT + .75), (PX + .1, -.2, HT + me(2.4, 3.9, q)), 18, me(-4, 3, q))
@plano(19, 'plata', ALD + ('moon',), 'hs', True)
def m(E, t, d):
    """Un grito."""
    R = _sube(E, t, 9 + t, 'hs', -.2, 8, 10); h = E.h; h.cara(susto=1, boca=1.25, pena=.4); E.s.cara(susto=.8, boca=.5); p = h.raiz.location; lz(E, (p.x, p.y, p.z), .7, .75, .9); brillo(E, HT + 9 + t, .5); k = sal(t / .25); E.mira((p.x + me(3.2, 2.0, k), p.y - .3, p.z + .75), (p.x, p.y, p.z + .92), 25, 6 * math.sin(t * 5))
@plano((19, .78, 0), 'plata', ALD + ('soga',), 'p')
def m(E, t, d):
    """El panadero, dormido contra las almenas, abre un ojo. Y el otro."""
    k = en(t, .25, .42); s = E.p; s.en(PX - 1.6, .6, HT + .12 - .75 + .12, -14); s.pose(musI=(88, 9), musD=(88, 9), tor=(-10 + 8 * k, 0), cab=(me(30, -34, k), 0, 12 * (1 - k)), braI=(20, 4), antI=40, braD=(20, 4), antD=40); s.cara(parp=1 - k, susto=k, boca=me(.3, .6, k)); E.sog.location = (0, 0, -900); lz(E, (PX - 1.6, .6, HT - .3), .7, .8, 1.); q = su(t / d); E.mira((PX + me(1.5, 1.2, q), me(1.1, .8, q), HT + 1.2), (PX - 1.5, .55, HT + .95), 24, me(-3, 2, q))
@plano((19, 2.05, 0), 'plata', TOP, 'hsp', True)
def m(E, t, d):
    """Corre, salta desde el pretil y se agarra a las botas del padre."""
    zl = 2.35 + 3.9 + .35 * t; R = _sube(E, t, zl, 'hs', -.35, 5, 7); E.h.cara(susto=1, boca=.8); E.s.cara(susto=.8, boca=.5); E.ens(E.cap, True); E.sog.location = E.nud.location = (0, 0, -900); f = R['s']; k = min(1, t / .42) ** 1.3; j = min(1, max(0, (t - .42) / .34)); p = E.p; w = math.sin(t * 24); des = f - Vector((0, 0, E.largo('p'))); ori = Vector((me(PX - 3.2, PX - .2, k), me(.9, -.1, k), HT)); P = ori if t < .42 else ori.lerp(des, sal(j)); p.en(*P, -10 * (1 - j)); p.pose(musI=(38 * w * (1 - j) + 10 * j, 5), musD=(-38 * w * (1 - j) - 10 * j, 5), braI=(me(40, 180, en(t, .3, .6)), 4), antI=3, braD=(me(40, 180, en(t, .3, .6)), 4), antD=3, cab=(-24, 0), tor=(10 * (1 - j), 0)); p.cara(susto=.6, boca=.6, enfado=.3); lz(E, T0(.8), 1.2, 1.1, 1.4); brillo(E, HT + zl, 1.2); q = su(t / d); E.mira((PX + me(5.6, 5.2, q), me(1.1, .6, q), HT + 1.0), (PX, -.1, HT + me(2.2, 2.7, q)), 19, me(3, -2, q))

# ==================== la fila ====================
def _dz(L): return sum({'h': 1.19, '_': 1.30}.get(n, 1.83 if n in 'sm' else 1.89) for n in L)
def _caras(E, L, t, b=.6): [E.gente[n].cara(susto=.8, boca=b * (.6 + .4 * math.sin(t * 6 + i)), pena=.4) for i, n in enumerate(L) if n not in '_b']
@plano(20, 'plata', TOP, 'hspf', True)
def m(E, t, d):
    """El granjero, colgado de las botas del panadero; con los pies engancha la silla."""
    z = 8.1 + .5 * t; E.sog.location = E.nud.location = (0, 0, -900); R = _sube(E, t, z, 'hspf', -.35, 5, 6); _caras(E, 'hspf', t); p = R['f']; E.ens(E.cap, True); lz(E, (p.x, p.y, p.z), 1.1, 1.1, 1.6); brillo(E, HT + z, .9); q = su(t / d); E.mira((p.x + me(5.2, 4.8, q), p.y + me(-1.2, -.6, q), HT + me(1.5, 2.2, q)), (p.x, p.y, HT + me(2.3, 2.9, q)), 21, me(-3, 2, q))
@plano((20, .74, 0), 'plata', ALD + ('moon', 'silla'), 'hspfb', True)
def m(E, t, d):
    """La silla, colgada de los pies del granjero. En ella, el pescador, roncando."""
    z = 12.2 + .4 * t; R = _sube(E, t, z, 'hspf_', -.35, 4, 5); _caras(E, 'hspf', t); p = R['_']; lz(E, (p.x, p.y, p.z), .95, .95, 1.); q = su(t / d); E.mira((p.x + me(4.2, 3.7, q), p.y + me(1.2, .7, q), p.z + .7), (p.x, p.y, p.z + me(1.45, 1.2, q)), 22, me(3, -2, q))
FI = 'hspf_12345'; LAR = None
def _calle(E, t, zl, L=FI, x=-2.9, am=4., dx=3., w=1.7):
    """La luna, separada de la torre y sobre la calle, con la fila colgando de su borde. zl: altura de su cara de abajo."""
    E.mo.location = (x - LU / 2 + .1, 0, zl); E.mo.rotation_euler = (rad(1.5 * math.sin(t * 1.4)), rad(1.5 * math.sin(t * 1.1)), 0); return E.fila(t, (x, 0, zl + .04), L, am, w, .42, dx)
@plano(21, 'plata', ALD + ('moon', 'silla'), 'hspfb12345', True)
def m(E, t, d):
    """De lejos: una fila larguisima de gente, de la luna a la calle."""
    _calle(E, t, _dz(FI) + .2 + .5 * t); _caras(E, 'hspf12345', t); lz(E, (-2.9, 0, 6), 1.5, 2.6, 2.); foco(E.k4, (-3, 0, 20), (-3, 0, 5), 900, LUN, 4); q = su(t / d); E.mira((me(15.2, 13.5, q), me(-4.5, -3, q), me(3.2, 4.0, q)), (-4.4, 0, me(11.6, 12.2, q)), 17, me(-3, 2, q))
@plano((21, 2.13, 0), 'plata', ALD + ('moon', 'silla'), 'hspfb12345', True)
def m(E, t, d):
    """Desde la luna hacia abajo: la fila entera y la calle, diminuta."""
    zl = _dz(FI) + 1.2 + .9 * t; _calle(E, t, zl, am=5, dx=4); _caras(E, 'hspf12345', t); E.h.pose(braI=(180, 10), antI=4, braD=(180, 10), antD=4, cab=(14, 20 * math.sin(t * 2)), musI=(20 * math.sin(t * 9), 6), musD=(-20 * math.sin(t * 9), 6)); lz(E, (-2.9, 0, zl - 3), 1., 1.5, 1.5); q = su(t / d); E.mira((me(-.9, -1.1, q), me(1.0, .6, q), zl + .35), (-2.9, 0, zl - 5.5), 15, me(-14, 10, q))
def _tiron(t, t0): return math.exp(-(t - t0) / .22) * math.cos((t - t0) * 17) if t > t0 else 0.
@plano(22, 'plata', ALD + ('moon', 'silla'), 'hspfb', True)
def m(E, t, d):
    """Se para en seco. Todos botan. Se miran."""
    t0 = .22; zl = _dz(FI) + 2.2 + .9 * min(t, t0) - .30 * _tiron(t, t0); R = _calle(E, t, zl, 'hspf_', am=3, dx=2); k = en(t, t0, t0 + .2); E.h.cara(susto=1, boca=.5, mira=0); E.s.cara(susto=.9, boca=.4); E.p.cara(susto=.8, boca=.3); p = R['h']; lz(E, (p.x, p.y, p.z - 1), 1., 1.1, 1.5); brillo(E, zl, .6, x=-4); q = su(t / d); E.mira((p.x + 4.6, p.y + me(.9, .5, q), p.z + .1), (p.x, p.y, p.z - .1 + .12 * _tiron(t, t0)), 20, me(-3, 2, q) + 2 * _tiron(t, t0))
@plano(23, 'plata', ALD + ('moon', 'flor'), 'g45', True)
def m(E, t, d):
    """El golem, con una bota en la mano y una amapola en la otra. Tan tranquilo."""
    g = E.go; u = math.sin(t * 2); g.en(-2.55, .0, 0, 0); g.pose(braD=(186, 4), antD=4, braI=(70 + 6 * u, 4), antI=56, cab=(6 * u, me(-6, 8, en(t, .3, .9))), tor=(1.5 * u, 0)); g.cara(mira=(.4, .3), parp=parpadeo(t, .7)); bpy.context.view_layer.update(); h = g.manoD.matrix_world.translation; E.fila(t, h + Vector((.0, 0, 2 * 1.89 - .05)), '45', 1.2, 2., .4, 1); _caras(E, '45', t, .5); E.flo.location = g.manoI.matrix_world.translation + Vector((.06, 0, -.05)); E.flo.rotation_euler = (0, rad(12 * u), rad(90)); lz(E, (-2.5, 0, 0), 1.3, 1.3, 1.8); q = su(t / d); E.mira((me(3.4, 2.9, q), me(-1.0, -.4, q), 1.5), (-2.5, 0, me(2.35, 2.2, q)), 22, me(3, -2, q))

# ==================== abajo ====================
def _sentado(E, n, x, y, g, t, i=0): s = E.gente[n]; w = math.sin(t * 5 + i); s.en(x, y, .12 - .75 + .12, g); s.pose(musI=(88, 12), musD=(88, 12), tor=(-6 + 4 * w, 0, 6 * w), cab=(6 * w, 10 * w, 12 * w), braI=(-20, 24), antI=10, braD=(-20, 24), antD=10); s.cara(susto=.3, parp=.4, boca=.3); return s
def _salta(s, de, u, L=.36):
    """De la fila al suelo: u segundos desde que lo sueltan; sale de 'de', hace un arco y llega a donde ya estaba puesto."""
    if u >= L: return
    k = u / L; a = s.raiz.location.copy(); s.raiz.location = Vector(de).lerp(a, k) + Vector((0, 0, 1.6 * k * (1 - k))); s.pose(braI=(180 - 150 * k, 3 + 30 * k), antI=8, braD=(180 - 150 * k, 3 + 30 * k), antD=8, cab=(14 - 10 * k, 0)); s.cara(susto=.9, boca=.8)
    for m in ('musI', 'musD'): s.j[m].rotation_euler.x *= k ** 1.5
def _vuela(o, de, u, L=.36):
    if u < L: k = u / L; o.location = Vector(de).lerp(o.location, k) + Vector((0, 0, 1.6 * k * (1 - k))); o.rotation_euler.x = rad(-360 * (1 - k))
@plano((23, .05), 'plata', ALD + ('moon',), 'g12345', True)
def m(E, t, d):
    """Mano sobre mano, el golem recoge gente. Los que llegan se quedan sentados, mareados."""
    g = E.go; f = t / .46; a, b = math.sin(f * math.pi), math.cos(f * math.pi); g.en(-2.55, .0, 0, 0); g.pose(braD=(150 + 34 * a, 2), antD=14 - 10 * a, braI=(150 - 34 * a, 2), antI=14 + 10 * a, tor=(4 + 5 * abs(b), 4 * a), cab=(-8, 0), musI=(-6, 4), musD=(10, 4)); g.cara(enfado=.3); L = '12345'; base = .95 - 3.9 * t; z = base
    for i, n in enumerate(reversed(L)):                                          # de abajo arriba
        y = -1.5 + .2 * i if i % 2 == 0 else 1.45 - .2 * i
        if z < .15: _salta(_sentado(E, n, -1.3 + .35 * i, y, -20 if y > 0 else 20, t, i), (-2.0, 0, 1.65), (.15 - z) / 3.9)
        else: s = E.gente[n]; w = math.sin(t * 9 + i); s.en(-2.0 + .05 * w, .05 * w, z + 1.5, 0); s.pose(braI=(180, 3), antI=2, braD=(180, 3), antD=2, musI=(8 * w, 3), musD=(-8 * w, 3), cab=(12, 0)); s.cara(susto=.9, boca=.7)
        z += 1.89
    lz(E, (-2.2, 0, 0), 1.3, 1.3, 1.6); q = su(t / d); E.mira((me(4.2, 3.7, q), me(1.1, .5, q), 1.3), (-2.3, 0, me(2.1, 1.9, q)), 21, me(-3, 2, q))
@plano((24, .56, 0), 'plata', ALD + ('moon', 'silla'), 'hspfbg12345', True)
def m(E, t, d):
    """La luna baja junto a la torre y luego entre los tejados."""
    bz = lambda u: me(17.5, 4.4, su(min(1, max(0, u) / (d + .15)))); k = su(min(1, t / (d + .15))); zl = bz(t); g = E.go; f = t / .46; a = math.sin(f * math.pi); g.en(-2.2, .0, 0, 0); g.pose(braD=(150 + 30 * a, 2), antD=12, braI=(150 - 30 * a, 2), antI=12, cab=(-16, 0)); L = ''
    for n in FI:
        if _dz(L + n) > zl - 1.9: break
        L += n
    _calle(E, t, zl, L, x=-2.6, am=3); [E.gente[n].cara(susto=.6, boca=.5) for n in L if n != '_']; r = [n for n in '54321bfp' if n not in L and not (n == 'b' and '_' in L)]
    def suelto(n):                                                               # desde donde y hace cuanto lo solto la luna
        z = _dz(FI[:FI.index(n) + 1]); u = 0.
        while u < 2 and bz(t - u) - 1.9 < z: u += .01
        return (-2.6, 0, 1.9), u
    if '_' not in L: E.sil.location = (1.9, 1.9, 0); E.sil.rotation_euler.z = rad(-30); _vuela(E.sil, *suelto('_'))
    for i, n in enumerate(r): _sentado(E, n, (.3, .5, 1.5, 1.6, 2.6, 2.6, -.5, 3.4)[i], (-1.9, 1.7, -2.5, 2.6, -1.9, 2.1, 2.6, -2.7)[i], (30, -30)[i % 2], t, i); _salta(E.gente[n], *suelto('_' if n == 'b' else n))
    if 's' not in L and len(L) < 2: quieto(E.s, -1.1, -1.1, 190, t); _salta(E.s, *suelto('s'))
    lz(E, (-2, 0, 0), 1.5, 2.2, 2.5); foco(E.k4, (-4, 0, zl - .1), (-3, 0, 0), 500, LUN, 4); E.mira((me(13., 11.5, k), me(3.0, 1.2, k), me(2.2, 1.9, k)), (-4.5, 0, me(11.5, 5.6, k)), me(16, 18, k), me(3, -2, k))
CX = -2.6                                                                        # donde se posa la luna
def _posa(E, t, polvo=True):
    k = min(1, t / 1.15); zl = 2.3 * (1 - sal(k)); w = .03 * math.sin((t - 1.1) * 5) * math.exp(-(t - 1.1) * 1.5) if t > 1.1 else 0; E.mo.location = (CX, 0, max(-.05, zl + w - .05)); E.mo.rotation_euler = (rad(3 * (1 - k)), rad(-3 * (1 - k)), 0); xf = CX + LU / 2; g = E.go; g.en(xf + .6, -2.9, 0, 64); g.pose(braD=(96 - 20 * k, 6), antD=14, braI=(96 - 20 * k, -10), antI=14, cab=(-10 * (1 - k), 10)); g.cara()
    for i, (n, x, y, a) in enumerate((('h', 1.55, .40, 176), ('s', 1.35, -.55, 184), ('p', .9, 2.0, 222), ('f', 1.9, 2.45, 212), ('1', 2.4, -2.5, 140), ('2', 3.0, 2.7, 205))): quieto(E.gente[n], x, y, a, t, i, cab=(me(-20, -8, k), 0))
    if t > .8 and polvo: E.nube_de((t - .8) * .7, (xf - .2, 0, .02), 1.5, 1.5)
    lz(E, (1, 0, 0), 1.2, 1.3, 1.2); foco(E.k4, (xf + .15, 0, 2.4), (xf + 2.5, 0, .6), 110, LUN, 3)
@plano((24, 2.67, 0), 'plata', ALD + ('moon',), 'hspfg12')
def m(E, t, d):
    """Se posa en la plaza, despacio, sin ruido. Todos alrededor."""
    _posa(E, t); q = su(t / d); E.mira((me(7.6, 7.0, q), me(1.9, 1.3, q), me(2.4, 2.6, q)), (-.6, 0, me(2.1, 2.0, q)), 21, me(-2, 2, q))
@plano((24, 4.17, 0), 'plata', ALD + ('moon',), 'hspfg12')
def m(E, t, d):
    """De cerca, a ras de suelo: la esquina de la luna ya quieta en la plaza, el polvo y el hijo que la toca con un dedo."""
    _posa(E, t + 1.5, False); xf = CX + LU / 2; h = E.h; E.s.raiz.location.xy = (xf + 1.15, 1.75); E.p.raiz.location.xy = (xf + 1.6, 2.9); k = en(t, .35, .75); h.en(xf + .62, .55, 0, 180); h.pose(braI=(88 * k, 0), antI=6, braD=(10, 6), antD=16, tor=(8 * k, 0), cab=(-14, 0), musI=(6, 4), musD=(-8, 4)); h.cara(susto=.6, boca=.35); foco(E.k2, (xf + 2.6, -1.2, 1.4), (xf + .4, .4, .7), 70, FAR, 1.2); q = su(t / d); E.mira((xf + me(1.7, 1.3, q), me(-2.1, -1.8, q), me(.62, .75, q)), (xf + .28, .55, me(.72, .84, q)), 25, me(-3, 2, q))
def _posada(E): E.mo.location = (CX, 0, -.05); E.mo.rotation_euler = (0, 0, 0); return CX + LU / 2, LU - .05
@plano(25, 'plata', ALD + ('moon',), 'mhs')
def m(E, t, d):
    """La camara sube por la cara de la luna y encuentra a una mujer, boca abajo, agarrada al borde."""
    xf, zt = _posada(E); E.tumbada(t, xf); k = su(min(1, t / 1.25)); [quieto(E.gente[n], xf + .95, y, 180, t, i, cab=(-40, 0), tor=(-5, 0)) for i, (n, y) in enumerate((('h', .55), ('s', -.5)))]; z = me(2.0, zt + .75, k); foco(E.k1, (xf + 3.2, 2.2, zt + 2.6), (xf - .5, 0, zt + .2), 150, LUN, 1.2); foco(E.k2, (xf + 2.8, -2.4, zt + .8), (xf - .5, 0, zt + .2), 60, FAR, 1.5); foco(E.k3, (xf - 3.2, .8, zt + 2.6), (xf - .6, 0, zt + .2), 140, AZU, 1.1); E.mira((xf + me(5.0, 3.6, k), me(-.9, .3, k), z + .35), (xf - .3 * k, 0, me(2.2, zt + .15, k)), me(20, 23, k), me(-3, 2, k))
@plano((25, 1.33, 0), 'plata', ALD + ('moon',) + NOT, 'm')
def m(E, t, d):
    """Su cara: los ojos cerrados, y la cancion."""
    xf, zt = _posada(E); u = math.sin(t * 2.6); s = E.tumbada(t, xf, cab=(-82 + 2 * u, 0, 7)); s.cara(parp=1, boca=.12 + .06 * u, pena=.3); foco(E.k1, (xf + 2.4, 1.6, zt + 1.8), (xf - .1, 0, zt + .3), 62, LUN, .8); foco(E.k2, (xf + 2.2, -1.8, zt + .6), (xf - .1, 0, zt + .3), 26, FAR, 1.); foco(E.k3, (xf - 2.2, .6, zt + 2.0), (xf - .3, 0, zt + .3), 80, AZU, .8); q = su(t / d); E.mira((xf + me(2.5, 2.2, q), me(.5, .2, q), zt + .45), (xf - .05, 0, zt + .32), 27, me(3, -1, q)); E.canta(t + 1, (xf + .2, 0, zt + .55), .55, 6, .7, 1.5, .38)
@plano(26, 'plata', ALD + ('moon',), 'msf')
def m(E, t, d):
    """Desde encima de la luna: el padre asoma por el borde, llorando, y pone una mano sobre la de ella."""
    xf, zt = _posada(E); E.tumbada(t, xf, .30, cab=(-64, 0, 6)); k = en(t, .0, .55); s = E.s; s.en(xf + .46, -.42, zt - 1.95 + .62 * k, 176); s.pose(braI=(me(120, 128, k), 8), antI=me(40, 22, k), braD=(me(120, 126, en(t, .5, .8)), -12), antD=me(50, 24, en(t, .5, .8)), cab=(-4, 10 * en(t, .5, .9)), tor=(6, 0)); s.cara(pena=1, susto=.35 * (1 - en(t, .8, 1.2)), boca=.35, parp=.15 + .25 * en(t, .9, 1.3)); E.ojeras(1, 's'); quieto(E.f, 3.6, -1.9, 170, t, cab=(-16, 0))
    for i, o in enumerate(E.lag): c = (t * .9 + .5 * i) % 1; E.ens(o, True); o.location = (4.15 * Q, (-1 if i == 0 else 1) * 2.1 * Q, (2.8 - 2.6 * c) * Q); o.scale = (1, .8, .7 + .5 * math.sin(math.pi * c))
    foco(E.k1, (xf - 1.9, -2.0, zt + 2.0), (xf + .4, -.4, zt + .3), 80, LUN, .9); foco(E.k2, (xf - 1.2, 2.2, zt + .9), (xf + .3, -.3, zt + .2), 40, FAR, 1.2); foco(E.k3, (xf + 2.8, .6, zt + 2.0), (xf + .3, -.2, zt + .2), 120, AZU, .9); q = su(t / d); E.mira((xf - me(2.5, 2.1, q), me(-1.25, -.85, q), zt + me(.95, .8, q)), (xf + .4, me(-.22, -.28, q), zt + .18), 24, me(3, -2, q))
@plano(27, 'plata', ALD + ('moon',), 'm')
def m(E, t, d):
    """Sin abrir los ojos del todo, pregunta."""
    xf, zt = _posada(E); k = en(t, .1, .5); hb = abs(math.sin(t * 8)) * (.45 < t < d - .45); s = E.tumbada(t, xf, cab=(me(-74, -88, k), 8 * math.sin(t * 1.4), 5)); s.cara(parp=me(1, .55, k), pena=.5, boca=.10 + .45 * hb); foco(E.k1, (xf + 2.4, 1.6, zt + 1.8), (xf - .1, 0, zt + .3), 62, LUN, .8); foco(E.k2, (xf + 2.2, -1.8, zt + .6), (xf - .1, 0, zt + .3), 30, FAR, 1.); foco(E.k3, (xf - 2.2, .6, zt + 2.0), (xf - .3, 0, zt + .3), 80, AZU, .8); q = su(t / d); E.mira((xf + me(2.7, 2.2, q), me(-.5, -.1, q), zt + .5), (xf - .05, 0, zt + .30), 26, me(-2, 2, q))
@plano(28, 'plata', ALD + ('moon', 'pan'), 'hs')
def m(E, t, d):
    """El hijo, abajo, con el pan mordido y lleno de tierra. Se encoge de hombros."""
    xf, zt = _posada(E); k = en(t, .55, .9) * (1 - en(t, 1.6, 2.)); h = E.h; quieto(h, xf + 1.0, .25, 8, t, cab=(-34, -6, 8 * k), braI=(me(56, 40, k), me(-20, 34, k)), antI=me(70, 80, k), braD=(me(56, 40, k), me(-20, 34, k)), antD=me(70, 80, k)); h.cara(pena=.8 * (1 - k), boca=.15 + .4 * abs(math.sin(t * 8)) * (t < d - .3), susto=.25); lleva(E, E.pan, h, 'D', (0, 10, 60), (.06, 0, .08)); s = E.s; quieto(s, xf + .55, -.95, 30, t, cab=(-20, 24), tor=(0, 0)); s.cara(pena=.6, boca=.3, parp=.3); lz(E, (xf + 1, .2, 0), .9, .85, .9); q = su(t / d); E.mira((xf + me(4.3, 3.7, q), me(-.3, .1, q), me(1.45, 1.35, q)), (xf + .8, .0, me(1.15, 1.08, q)), 25, me(2, -2, q))
@plano((28, .15), 'plata', ALD + ('moon',), 'mhs')
def m(E, t, d):
    """Arriba de la luna, los tres abrazados."""
    xf, zt = _posada(E); k = en(t, 0, .35); u = math.sin(t * 3); x = xf - 1.3; m_, s, h = E.m, E.s, E.h; m_.en(x, .60 + .2 * (1 - k), zt, -52); m_.pose(braI=(66, -20 * k), antI=40 * k, braD=(70, -16 * k), antD=40 * k, tor=(6 * k, 3 * u), cab=(8 * k, -8, 4 * k)); m_.cara(parp=k, boca=.3); s.en(x, -.60 - .2 * (1 - k), zt, 52); s.pose(braI=(74, -14 * k), antI=44 * k, braD=(70, -16 * k), antD=40 * k, tor=(6 * k, 3 * u), cab=(8 * k, 8, -4 * k)); s.cara(parp=k, pena=.5, boca=.25); h.en(x + .44, .0, zt, 0); h.pose(braI=(24, 78), antI=14, braD=(24, 78), antD=14, cab=(-12, 4 * u)); h.cara(boca=.5, parp=.6 * k); foco(E.k1, (x + 3.4, 2.2, zt + 2.8), (x, 0, zt + 1.1), 150, LUN, 1.2); foco(E.k2, (x + 3., -2.4, zt + 1.6), (x, 0, zt + 1.), 80, FAR, 1.5); foco(E.k3, (x - 3., .5, zt + 3.2), (x, 0, zt + 1.4), 170, AZU, 1.1); q = su(t / d); E.mira((x + me(4.4, 3.6, q), me(.7, .1, q), zt + 1.35), (x, 0, zt + 1.08), 24, me(-3, 1, q))

# ==================== ahora ====================
def _tres(E, t):
    u = math.sin(t * 1.6); E.mo.location = (PX - 5.5, .6 * math.sin(t * .7), HT + 3.3 + .25 * u); E.mo.rotation_euler = (rad(4 * math.sin(t * .8)), rad(3 * u), rad(8 * math.sin(t * .5))); w = math.sin(t * 5)
    for i, (n, y) in enumerate((('s', -.92), ('h', .0), ('m', .92))): s = E.gente[n]; b = E.fue[n][0] if n != 'h' else .66; s.en(-7.15, y, HT + .56 - .75 * b + .1 * b, 0); s.pose(musI=(84, 4), panI=-70 - 16 * math.sin(t * 4 + i), musD=(84, 4), panD=-70 + 16 * math.sin(t * 4 + i), tor=(-3, 0), cab=(-2, (18, 24 * math.sin(t * 1.5), -18)[i]), braI=(40, 6), antI=40, braD=(40, 6), antD=40)
    E.h.pose(musI=(84, 4), panI=-70 + 14 * w, musD=(84, 4), panD=-70 - 14 * w, braI=(70, -22), antI=92, braD=(70, -22), antD=92, cab=(6, 0)); E.h.cara(boca=.25 + .35 * max(0, math.sin(t * 9))); E.s.cara(boca=.3, parp=.15); E.m.cara(boca=.35); bpy.context.view_layer.update(); E.pan.location = E.h.j['cab'].matrix_world @ Vector((6.2 * Q, 0, (-2.2 + 1.4 * max(0, w)) * Q)); E.pan.rotation_euler = (0, rad(66), rad(90)); E.pan.scale = (.8,) * 3
@plano(29, 'plata', ALD + ('moon', 'pan'), 'mhs')
def m(E, t, d):
    """Los tres, sentados en el pretil de la torre, comiendo pan. La luna flota sola detras."""
    _tres(E, t); lz(E, (-7.1, 0, HT + .1), 1., 1., .9); q = su(t / d); E.mira((me(-2.3, -1.6, q), me(-.8, .3, q), HT + 1.15), (-7.6, .0, HT + me(1.35, 1.75, q)), me(21, 20, q), me(2, -2, q))
@plano((29, 1.49, 0), 'plata', ALD + ('moon', 'pan'), 'mhs')
def m(E, t, d):
    """De lejos: la torre, los tres sentados arriba y la luna quieta en el cielo, sin nadie debajo."""
    _tres(E, t + 1.59); lz(E, (-7.1, 0, HT + .1), .9, 1.3, .9); q = su(t / d); E.mira((me(5.4, 6.2, q), me(3.6, 4.4, q), HT + me(.2, .5, q)), (-8.4, .0, HT + me(1.9, 2.1, q)), 17, me(-2, 1, q))
@plano(30, 'alba', ALD + ('moon', 'soga', 'flor'), 'gfb')
def m(E, t, d):
    """El golem pasea por la calle con la luna atada a la muneca, como un globo."""
    g = E.go; f = t * 6.5; w = math.sin(f); x = -2.6 + .85 * t; g.en(x, .1, .04 * abs(w), 0); g.pose(musI=26 * w, panI=-12, musD=-26 * w, panD=-12, braD=(128 + 4 * w, 6), antD=34, braI=(54 + 6 * w, 4), antI=60, tor=(2, 3 * w), cab=(4, 6 * math.sin(t * 2))); g.cara(mira=(0, 0), parp=parpadeo(t, .9)); bpy.context.view_layer.update(); h = g.manoD.matrix_world.translation.copy(); E.flo.location = g.manoI.matrix_world.translation + Vector((.06, 0, -.05)); E.flo.rotation_euler = (0, rad(10 * w), rad(90)); E.mo.location = (h.x - 1.6, h.y + .9 + .35 * math.sin(t * 1.7), h.z + 2.9 + .2 * math.sin(t * 3.25)); E.mo.rotation_euler = (rad(6 * math.sin(t * 1.7)), rad(-5), rad(10 * math.sin(t))); E.mo.scale = (.82,) * 3; E.ata(h, E.mo.location + Vector((0, 0, .05)), 1.3)
    for i, (n, y, a) in enumerate((('f', -2.3, 30), ('b', 2.5, -34))): quieto(E.gente[n], -1.9, y, a, t, i, cab=(-26, 6)); E.gente[n].cara(susto=.3, boca=.2)
    lz(E, (x, 0, 0), 1.5, 1.4, 1.6, (255, 226, 190), DOR, (255, 200, 170)); q = su(t / d); E.mira((me(8.6, 8.2, q), me(-1.9, -1.0, q), 1.15), (-2., .25, me(3.5, 3.7, q)), 18, me(-2, 2, q))
@plano((30, .15), 'dia', ALD, 'mhs')
def m(E, t, d):
    """De dia: los tres se tapan la luz con la mano y miran hacia arriba."""
    k = en(t, .05, .4)
    for i, (n, x, y, g) in enumerate((('s', -.3, -.85, 6), ('h', .25, .02, 0), ('m', -.3, .9, -6))): quieto(E.gente[n], x, y, g, t, i, braD=(150 * k, -22 * k), antD=48 * k, cab=(-14 * k, 0), tor=(-3, 0)); E.gente[n].cara(parp=.35, susto=.0, boca=.35 * en(t, .5, .7))
    lz(E, (0, 0, 0), 1.3, 1., 1.3, (255, 240, 200), (200, 220, 255), (255, 236, 200)); q = su(t / d); E.mira((me(4.4, 4.0, q), me(.6, .2, q), 1.35), (-.1, .02, 1.28), 23, me(3, -2, q))
@plano((31, .49, 0), 'dia', ALD + ('sun', 'pan'), 'p')
def m(E, t, d):
    """Lo alto de la torre, como al principio: el panadero cuelga del sol con una mano y se come un pan. Sus pies no tocan el suelo."""
    w = math.sin(t * 7); k = .5 - .5 * math.cos(t * 3.4); s = E.sujeta(t, .15, 'p', .42, E.so, .55 * k, braI=(186, 2), antI=0, braD=(74 + 8 * w, -18), antD=92 + 6 * w, cab=(4, 10 * math.sin(t * 2)), musI=(16 * math.sin(t * 4), 6), musD=(-16 * math.sin(t * 4), 6)); s.raiz.rotation_euler.x = rad(5 * math.sin(t * 3)); s.cara(boca=.3 + .3 * max(0, w), parp=.45); lleva(E, E.pan, s, 'D', (0, 62, 60), (.16, .02, -.10)); E.pan.scale = (.85,) * 3; lz(E, T0(.3), 1.3, 1., 1.3, (255, 236, 180), (200, 220, 255), (255, 230, 170)); foco(E.k4, (MX + 1.9, 0, E.so.location.z - .03), (MX + 2.2, 0, HT), 160, (255, 214, 120), 2.6); q = su(t / d); E.mira((me(-1.2, -.5, q), me(.7, 1.4, q), HT + me(1.9, 1.7, q)), (PX, .0, HT + me(2.75, 3.1, q)), me(20.5, 19, q), me(2, -2, q))


cortes = lambda T: comun.cortes(T, ENTRA, .5)
