# En esta aldea hay que dar de comer a tu casa. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import hambre
from comun import *
import comun
from hambre import CX, VX, VY, Q, rad

FRASES = ["In this village, you have to feed your house.", "And yours hasn't eaten in three days.", "So you throw it some bread. It throws it back.", "So you bring it a pig.", "It burps. And it grows a second floor.", "So you feed it everything you have.",
          "Now it's the biggest house in the village.", "And you're out of food.", "So it eats the neighbor's house.", "And then it looks at you.", "So you sell it. Cheap.", "And the new guy asks, what's the catch?"]
PAUSA = [.25, .35, .3, .6, .3, .3, .35, .5, .6, .65, .5, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11)]
ENTRA = [0, (0, .90, 0), 1, (1, .65, 0), 2, (2, .80, 0), 3, 4, (4, .65, 0), 5, (5, .56, 0), 6, 7, (8, -.2, 0), (8, .48, 0), 9, (10, -.4, 0), (10, .55, 0), 11, (11, .84, 0)]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .7)
construir = hambre.Hambre
CAL, FRI, NAR = (255, 226, 190), (190, 214, 255), (255, 170, 100)
FX = CX + 2.5                                                                    # la fachada de tu casa
TODO = (1, 1, 1, 1)


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def quieto(s, x, y, g, t, f=0., **p): r = math.sin(t * 2.2 + f); s.en(x, y, 0, g); d = dict(braI=(8 + 3 * r, 7), braD=(8 - 3 * r, 7), antI=16, antD=16, tor=(2 + 1.5 * r, 0), cab=(3 * r, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def corre(s, f, k=1., **p): s_ = math.sin(f) * k; d = dict(musI=50 * s_, musD=-50 * s_, braI=(-54 * s_ + 14, 8), braD=(54 * s_ + 14, 8), antI=30, antD=30, tor=(16, 6 * s_), cab=(-6, -6 * s_)); d.update(p); s.pose(**d)
def respira(t, k=1.): return 1 + .018 * k * math.sin(t * 3.4)
def casita(E, t, x=VX, y=VY, z=0, g=0, e=.80, **k): c = {q: k.pop(q) for q in ('mira', 'parp', 'enfado', 'susto', 'feliz') if q in k}; k.setdefault('q', respira(t + 1)); E.ve.pon(x, y, z, g, e, **k); E.ve.cara(**c); E.ve.lengua()
def arco(a, b, k, h): p = Vector(a).lerp(Vector(b), k); p.z += h * 4 * k * (1 - k); return p


def _media(n, t, x, w, k=1.):
    """Medio cuerpo fuera de la boca: braceando y gritando hacia la camara."""
    n.en(x, 0, .42 + .05 * w, 0); n.pose(cuerpo=80 - 6 * w, cab=(-62 + 5 * w, 14 * math.sin(t * 9)), braI=(120 + 50 * math.sin(t * 15), 46), braD=(120 - 50 * math.sin(t * 15), 46), antI=20, antD=20); n.cara(susto=1, pena=1, boca=.7 + .3 * math.sin(t * 15))
def p01(E): E.base('dia', ('mundo', 'nubes', 'casa', 'casita'), 'sn')
def m01(E, t, d):
    """Tu casa mastica a alguien: solo asoma medio cuerpo, gritando y braceando. Tu, al lado, le das palmaditas."""
    c, n, s = E.ca, E.n, E.s; w = math.sin(t * 12.5); a = 17 + 9 * w; c.pon(CX, 0, 0, 0, 1, a, 1 - .035 * w, 2 * math.sin(t * 6.2), 1.5 * math.sin(t * 6.2)); c.cara((0, -.9), .28 + .10 * w, 0, 0, 1); c.lengua(); casita(E, t, mira=(-1, -.3), susto=.8)
    _media(n, t, me(FX - .02, FX - .30, t / d), w)
    s.en(FX + .60, -1.80, 0, 48); k = math.sin(t * 13); s.pose(braI=(74 + 13 * k, 34), antI=12, braD=(4, 34), antD=(70, -30), tor=(3, -6), cab=(4 + 2 * k, me(-34, -10, en(t, d * .45, d * .8))), musI=(0, 5), musD=(0, 5)); s.cara(parp=parpadeo(t, .5, 1.2), pena=.25, mira=.3)
    luz3(E, (FX + .6, 0), 2.2, 1.7, h=1.3); q = su(t / d); E.mira(Vector((me(.5, .0, q), me(1.2, .8, q), me(1.15, 1.2, q))) + temblor(t, .012), (FX, -.16, me(1.95, 2.0, q)), me(20.5, 21, q), me(3, -2, q))


def p02(E): E.base('dia', ('mundo', 'casita', 'zanahoria', 'casa'), 'vb')
def m02(E, t, d):
    """Tu vecino le da una zanahoria a su casita, como a un caballo, y ella la coge y se relame."""
    v = E.v; G = d * .46; k = en(t, G - .16, G + .04); a = me(26 * en(t, 0, .22), 5 + 7 * abs(math.sin(t * 13)), k); casita(E, t, abre=a, cae=me(3, 0, k), mira=(-.3, -.8), feliz=1, parp=.55 * k, q=1 - .03 * k * math.sin(t * 13)); fx_ = VX + 1.5 * .8
    v.en(fx_ + .78, VY - .12, 0, 180); v.pose(braD=(me(74, 58, k), -6), antD=8, braI=(me(20, 96, en(t, G, G + .3)) + 9 * math.sin(t * 12) * k, 8), antI=10, tor=(8, 0), cab=(-14, 58 * en(t, G + .05, G + .45))); v.cara(parp=.5 * k, boca=.3); p = E.mano(v, 'D'); z = E.zan; q = arco(p + Vector((-.10, 0, .06)), (fx_ - .55, VY, .95), en(t, G - .10, G + .10), .12); z.location = q; z.rotation_euler = (rad(180), rad(-45), 0); z.scale = (1.2 * (1 - en(t, G + .02, G + .12)) + .001,) * 3
    c = E.ca; c.pon(CX, 0, 0, 0, 1, 0, .97); c.cara((1, -.2), .45, .5); c.lengua(); quieto(E.b, 2.6, 5.2, 150, t)
    luz3(E, (fx_ + .3, VY), 1.6, 1.3); q = su(t / d); E.mira(Vector((me(-3.2, -3.6, q), me(3.3, 3.5, q), me(1.15, 1.25, q))) + temblor(t, .008), (fx_ + .05, VY, me(1.62, 1.58, q)), 21, me(-4, 1, q))


def p03(E): E.base('dia', ('mundo', 'casa', 'nubes'), 's')
def m03(E, t, d):
    """Vuelves a casa y te quedas clavado: las ventanas se abren. Son ojos. Le rugen las tripas."""
    s, c = E.s, E.ca; o = en(t, d * .30, d * .52); r = golpe(t, d * .55, .7) * math.sin(t * 46); c.pon(CX, 0, 0, 0, 1, 3 * o + 2 * abs(r), 1 - .06 * abs(r) + .02 * math.sin(t * 3), 3 * o, 1.2 * r); c.cara((-.35 * o, -.95 * o), me(1, .30, o), .75 * o); c.lengua(); u = min(1, t / (d * .42)); s.en(me(1.0, -1.2, sal(u)), -2.15, .0, 170); k = 1 - en(t, d * .28, d * .44); corre(s, t * 13, .7 * k, cab=(me(-22, -6, k), 0), tor=(me(-6, 8, k), 0), braI=(me(-14, 10, k), me(24, 8, k)), braD=(me(-14, 10, k), me(24, 8, k)), antI=14, antD=14)
    E.babea(t + 1, [c.punto((-.15, y, 1.05), 'cu') for y in (-.9, 1.1, -1.6)] if o > .5 else [(0, 0, -50)]); luz3(E, (FX + 1, 0), 2.4, 1.7, h=1.6); q = su(t / d); E.mira(Vector((me(3.4, 2.6, q), me(-2.3, -2.2, q), me(2.1, 1.7, q))) + temblor(t, .008 + .05 * abs(r)), (FX, .15, me(2.3, 2.5, q)), me(22, 24, q), me(-3, 3, q))


def p04(E): E.base('dia', ('mundo', 'casa'), 's')
def m04(E, t, d):
    """Desde dentro de la boca: los dientes arriba y abajo, y tu en medio, tragando saliva."""
    s, c = E.s, E.ca; a = me(5, 20, en(t, 0, d * .55)); c.pon(CX, 0, 0, 0, 1, a, 1, 0, .6 * math.sin(t * 5)); c.cara(); c.lengua(); quieto(s, FX + 2.3 + .25 * en(t, d * .4, d * .75), .0, 180, t, braI=(14, 16), braD=(14, 16), tor=(me(4, -12, en(t, d * .35, d * .7)), 0), cab=(-6, 4 * math.sin(t * 21) * en(t, d * .3, d * .5))); s.cara(susto=.9, pena=.9, boca=.5 * en(t, d * .4, d * .6))
    E.babea(t + .4, [c.punto((-.32, y, 1 + .30 + 4.6 * math.tan(rad(a))), 'cu') for y in (-.98, 1.0)]); luz3(E, (FX + 2.6, 0), 1.2); foco(E.k4, (FX - 3.2, 0, 1.7), (FX - .3, 0, 1.4), 70, (255, 214, 196), .8); q = su(t / d); E.mira(Vector((me(FX - 2.7, FX - 2.3, q), .04, 1.12)) + temblor(t, .008), (FX + 2.7, 0, me(1.38, 1.44, q)), me(18, 20, q), me(3, -2, q))


def p05(E): E.base('dia', ('mundo', 'casa', 'pan', 'nubes'), 's')
def m05(E, t, d):
    """Le tiras un pan y lo caza al vuelo."""
    s, c = E.s, E.ca; L = d * .34; G = d * .62; m = en(t, .05, L - .08); z = en(t, L - .10, L + .10); s.en(FX + 3.3, 0, 0, 180); s.pose(braD=(me(40, 170, m) - 100 * z, 8), antD=me(30, 40, m) - 34 * z, braI=(me(20, 50, m) - 60 * z, 14), antI=20, tor=(-14 * m + 32 * z, 14 * m - 26 * z), cab=(-4, 0), musI=(16 * z, 4), musD=(-18 * z, 4)); s.cara(enfado=.3, susto=.5 * en(t, G, d), boca=.5 * z)
    a = me(30 * en(t, L * .6, G - .10), 1, en(t, G - .06, G + .07)); g = golpe(t, G + .05, .25); mas = en(t, G + .16, G + .3); c.pon(CX, 0, 0, 0, 1, a + mas * 5 * (1 + math.sin(t * 17)), 1 - .07 * g, 4 * z * (1 - g)); c.cara((0, me(-.6, .3, en(t, L, G))), .1 + .3 * mas, .2, .4 * (1 - mas), 0); c.lengua(); h = E.mano(s); u = min(1, max(0, (t - L) / (G - L))); p = arco(h, (FX - .9, 0, 1.35), u, .75) if t >= L else h + Vector((-.05, 0, .08)); E.pan.location = p; E.pan.rotation_euler = (rad(180), rad(-420 * u), rad(90)); E.pan.scale = (1. if t < G + .04 else .001,) * 3; E.mig.P[:] = E.mig.P * 0 + np.array((FX, 0, 1.2)); E.mig.en(t - G - .05)
    luz3(E, (FX + 1.4, 0), 2.0, 1.6); q = su(t / d); E.mira(Vector((FX + me(7.4, 6.8, q), me(-2.3, -2.0, q), me(1.7, 1.8, q))) + temblor(t, .008 + .05 * g), (FX + .3, me(.1, .0, q), me(1.95, 2.05, q)), 23, me(-3, 1, q))


def p06(E): E.base('dia', ('mundo', 'casa', 'pan', 'nubes'), 's')
def m06(E, t, d):
    """Pone cara de asco y te lo escupe a la cara."""
    s, c = E.s, E.ca; L = d * .36; G = L + .20; k = en(t, 0, L * .7); f = en(t, L - .05, L + .06); c.pon(CX, 0, 0, 0, 1, me(3 + 3 * math.sin(t * 20) * (1 - k), 27, f) * (1 - en(t, L + .3, L + .6)), me(1, .90, k) + .15 * f * (1 - en(t, L + .1, L + .5)), -5 * k * (1 - f) + 7 * f * (1 - en(t, L + .2, L + .6))); c.cara((-.0, -.2), .5 * k * (1 - f) + .35 * en(t, L + .3, L + .6), .9, 0, 0); c.lengua()
    u = min(1, max(0, (t - L) / (G - L))); w = max(0, t - G); b = golpe(t, G, .45); s.en(FX + 3.3 + .35 * en(w, 0, .35), 0, 0, 180); s.pose(braI=(20 + 60 * b, 14 + 40 * b), braD=(20 + 60 * b, 14 + 40 * b), antI=20, antD=20, tor=(-26 * b, 0), cab=(-34 * b, 0), musI=(-14 * b, 4), musD=(16 * b, 4)); s.cara(susto=.8 * (1 - (w > 0)), parp=float(0 < w < .35), pena=1. * (w > 0), boca=.6 * b)
    p = arco((FX - .5, 0, 1.4), (FX + 3.02, 0, 1.66), u, .10) if w == 0 else Vector((FX + 3.02 - 1.0 * w, .25 * w, max(.10, 1.66 + 1.1 * w - 5.5 * w * w))); E.pan.location = p; E.pan.rotation_euler = (rad(180), rad(700 * (u + w * .5 if p.z > .11 else 1.2)), rad(90)); E.pan.scale = (1. if t >= L else .001,) * 3; E.mig.P[:] = E.mig.P * 0 + np.array((FX + 3.0, 0, 1.66)); E.mig.en(w if w > 0 else -1)
    luz3(E, (FX + 1.4, 0), 2.0, 1.6); q = su(t / d); s.ver(t >= L + .10)
    if t < L + .10: E.mira(Vector((FX + me(6.9, 6.4, q), .25, 1.5)) + temblor(t, .008), (FX, .05, 2.15), 25, me(2, 0, q))
    else: E.mira(Vector((FX + me(.95, 1.25, q), me(-1.0, -.8, q), 1.45)) + temblor(t, .008 + .08 * b), (FX + 3.3, 0, me(1.55, 1.40, q)), 24, me(4, -3, q))


def p07(E): E.base('dia', ('mundo', 'casa', 'nubes'), 'sc')
def m07(E, t, d):
    """Empujas al cerdo; sale la alfombra, lo envuelve y adentro. Tu te quedas empujando el aire."""
    s, c, p = E.s, E.ca, E.c; L = d * .36; A = d * .50; G = d * .74; x = FX + me(2.75, 2.2, min(1, t / A)); k = en(t, L, A); v = en(t, A, G) ** 1.4; px = me(x, FX - 1.2, v); pz = .55 * math.sin(math.pi * min(1, v * 1.1)) * (v > 0) + .5 * v; w = math.sin(t * 13)
    p.en(px, 0, pz, 180); p.raiz.scale = (me(1.25, .9, v),) * 3; p.pose(p0=16 * w, p1=-16 * w, p2=-16 * w, p3=16 * w, cab=(-14 + 20 * v, 46 * (1 - v) + 10 * w * v), tor=(-20 * math.sin(math.pi * v), 0)); g = golpe(t, G, .3); a = me(34 * en(t, L * .5, L + .1), 0, en(t, G - .07, G + .06)); c.pon(CX, 0, 0, 0, 1, a, 1 - .10 * g + .02 * math.sin(t * 3), me(5 * k, 0, v)); c.cara((0, -.8), .55 * en(t, G, G + .1), 0, .9 * k * (1 - v), 1. * (t > G))
    if L < t < G + .05: c.lengua((me(x + .05, px + .05, v) - FX, 0, me(.70, .95, v) + pz * .6), k, me(1.3, .5, k))
    else: c.lengua()
    f = en(t, A + .04, A + .34); s.en(x + .88 - .15 * f, 0, 0, 180); s.pose(cuerpo=me(16, 84, f), alto=me(-1, -8.5, f), braI=(me(76, 120, f), -4), braD=(me(76, 120, f), -4), antI=8, antD=8, musI=(me(26 + 20 * w, 0, f), 4), musD=(me(-26 - 20 * w, 0, f), 4), panI=-14, panD=-14, tor=(me(12, 0, f), 0), cab=(me(-12, -50, f), 0)); s.cara(enfado=.6 * (1 - f), susto=f, parp=.3 * (1 - f), boca=.4 + .4 * f)
    E.nube_de(t - A - .28, (x + .5, 0, .05), .35); luz3(E, (FX + 1.4, 0), 2.0, 1.6); q = su(t / d); E.mira(Vector((FX + me(5.0, 4.6, q), me(-5.4, -4.9, q), me(1.1, 1.0, q))) + temblor(t, .01 + .10 * g), (FX + me(1.7, 1.1, q), .1, me(1.55, 1.75, q)), me(24, 23, q), me(-3, 2, q))


def p08(E): E.base('dia', ('mundo', 'casa', 'nubes'), 's')
def m08(E, t, d):
    """Se hincha y te suelta un eructo que te despeina."""
    s, c = E.s, E.ca; G = d * .42; k = en(t, 0, G - .05); f = en(t, G - .05, G + .07); c.pon(CX, 0, 0, 0, 1, 30 * f + 3 * math.sin(t * 40) * f, me(1, 1.10, k) - .16 * f, me(-7 * k, 6, f)); c.cara((0, -.5), me(.35, .75, f), 0, 0, 1); c.lengua(); u = max(0, t - G); z = en(u, 0, .16); w = math.sin(t * 38) * z
    s.en(FX + 2.6 + .9 * sal(u / .6), .35, 0, 180); s.pose(tor=(-24 * z, 0), cab=(-16 * z + 3 * w, 6 * w), braI=(me(20, -50, z) + 8 * w, me(12, 60, z)), braD=(me(20, -50, z) - 8 * w, me(12, 60, z)), antI=20, antD=20, musI=(-20 * z, 6), musD=(24 * z, 6)); s.cara(parp=z, pena=1, boca=.5 * z, susto=.4 * k * (1 - z)); E.eructa(u - .02 if u > .02 else -1, (FX, 0, 1.7))
    luz3(E, (FX + 1.6, 0), 2.0, 1.6); q = su(t / d); E.mira(Vector((FX + me(6.6, 6.2, q), me(3.4, 3.1, q), me(1.0, .9, q))) + temblor(t, .01 + .10 * z), (FX + 1.0, .1, me(1.9, 1.95, q)), 21, me(3, -3, q))


def p09(E): E.base('dia', ('mundo', 'casa', 'nubes', 'casita'), 's')
def _brota(u): return 0. if u <= 0 else min(1., u / .16) if u < .16 else 1 + .22 * math.exp(-(u - .16) * 9) * math.sin((u - .16) * 26)
def m09(E, t, d):
    """El tejado sale disparado hacia arriba y debajo aparece otro piso."""
    s, c = E.s, E.ca; G = d * .36; g = golpe(t, G, .35); tr = en(t, 0, G * .8) * (t < G); c.pon(CX, 0, 0, 0, 1, 2, 1 - .10 * tr + .02 * math.sin(t * 60) * tr, 0, 1.5 * math.sin(t * 50) * tr, (_brota(t - G),)); c.cara((0, .9 * en(t, G - .1, G)), .8 * tr, .5 * tr, .8 * (t > G), .8 * (t > G)); c.lengua(); casita(E, t, mira=(-1, .5), susto=1.); s.en(FX + 2.6, .9, 0, 180 - 8); k = en(t, G, G + .3); s.pose(cab=(me(0, -44, k), 0), tor=(-8 * k, 0), braI=(12 + 30 * k, 20), braD=(12 + 30 * k, 20), antI=20, antD=20); s.cara(susto=k, boca=k)
    E.nube_de(t - G, (FX + .3, 0, 4.3), .8); q = en(t, G - .1, d); luz3(E, (FX + 1.4, 0), 3.0, 2.2, h=3.); E.mira(Vector((me(2.0, 2.8, q), me(-2.6, -2.9, q), me(.7, .6, q))) + temblor(t, .01 + .14 * g + .03 * tr), (FX + .3, .3, me(3.0, 4.1, q)), me(21, 18, q), me(-4, 3, q))


def p10(E): E.base('dia', ('mundo', 'casa', 'comida', 'barril', 'nubes'), 's')
def _chorro(E, t, a, b, v=1.5, h=1.6, n=14):
    """Toda la comida, en fila, de a a b por el aire."""
    for i, o in enumerate(E.com):
        f = (t * v + i / n) % 1; j = math.sin(i * 7.3); o.location = arco(a, (b[0], b[1] + .5 * j, b[2]), f, h + .3 * j); o.rotation_euler = (rad(180 + 30 * j), rad(t * 400 * (1 if i % 2 else -1) + i * 50), rad(90 + 25 * j)); o.scale = (min(1, (1 - f) * 9, f * 9) + .001,) * 3
def m10(E, t, d):
    """Le echas toda la despensa a paladas."""
    s, c = E.s, E.ca; w = t * 15; a = 30 + 6 * math.sin(t * 16); c.pon(CX, 0, 0, 0, 1, a, 1 + .025 * math.sin(t * 16), 5, 0, (1,)); c.cara((0, -.7), .12, 0, .5, 1); c.lengua((.9, 0, .5), 1, .3); s.en(FX + 3.9, 0, 0, 180); s.pose(braI=(70 + 62 * math.sin(w), 6), braD=(70 + 62 * math.sin(w + 3.14), 6), antI=16, antD=16, tor=(14, 16 * math.sin(w)), cab=(-10, -10 * math.sin(w)), musI=14, musD=-16); s.cara(enfado=.6, boca=.6, pena=.2); E.bar.location = (FX + 4.5, -.75, .46); E.bar.rotation_euler = (0, 0, rad(12)); E.bar.scale = (1, 1, 1)
    _chorro(E, t, (FX + 3.7, 0, 1.5), (FX - .7, 0, 1.6), 1.7, .8); luz3(E, (FX + 1.4, 0), 2.2, 1.7); q = su(t / d); E.mira(Vector((FX + me(8.0, 7.2, q), me(3.6, 3.1, q), me(1.3, 1.6, q))) + temblor(t, .014), (FX + 1.6, .0, me(1.90, 2.0, q)), 22, me(4, -3, q))


def p11(E): E.base('dia', ('mundo', 'casa', 'comida', 'nubes', 'casita'), 's')
def m11(E, t, d):
    """Un piso, otro y otro: la casa sube a golpes."""
    s, c = E.s, E.ca; G = [d * .12, d * .38, d * .64]; K = (1,) + tuple(_brota(t - g) for g in G); g = max(golpe(t, x, .25) for x in G); w = t * 15; a = 24 + 9 * math.sin(t * 16); c.pon(CX, 0, 0, 0, 1, a, 1 - .05 * g, 0, 1.2 * math.sin(t * 8), K); c.cara((0, -.7), .2, 0, .4, 1); c.lengua(); casita(E, t, mira=(-1, .9), susto=1.); s.en(FX + 3.9, 0, 0, 180); s.pose(braI=(70 + 62 * math.sin(w), 6), braD=(70 + 62 * math.sin(w + 3.14), 6), antI=16, antD=16, tor=(14, 16 * math.sin(w)), cab=(-20, 0), musI=14, musD=-16); s.cara(enfado=.6, boca=.6)
    _chorro(E, t, (FX + 3.7, 0, 1.5), (FX - .7, 0, 1.6), 1.7, .8); i = max(0, sum(t > x for x in G) - 1); E.nube_de(t - G[i], (FX + .3, 0, 6.5 + 2.3 * i), .9); luz3(E, (FX + 1.4, 0), 4.5, 3.0, h=5.); q = en(t, 0, d); E.mira(Vector((me(3.4, 5.6, q), me(-2.4, -3.6, q), me(.8, 1.4, q))) + temblor(t, .012 + .12 * g), (FX, .2, me(4.3, 7.4, q)), me(20, 18, q), me(-3, 4, q))


def p12(E): E.base('dia', ('mundo', 'casa', 'casita', 'nubes'), 'svb')
def m12(E, t, d):
    """De tu cara a la aldea entera: tu casa tapa el sol y las demas parecen de juguete."""
    s, c = E.s, E.ca; c.pon(CX, 0, 0, 0, 1, 0, respira(t, .7), 0, .5 * math.sin(t * 2), TODO); c.cara((.5 * math.sin(t * 2.4), -.3), .30, 0, 0, 1); c.lengua(); casita(E, t, mira=(-1, .9), susto=.6); k = en(t, .05, .4); s.en(FX + 2.6, -.1, 0, 0); s.pose(braI=(me(20, 8, k), me(10, 62, k)), braD=(me(20, 8, k), me(10, 62, k)), antI=(80 * k, -84 * k), antD=(80 * k, -84 * k), tor=(-7 * k, 0), cab=(-10 * k, 7 * math.sin(t * 3))); s.cara(parp=.35, enfado=.1, boca=.3); quieto(E.v, VX + 2.5, VY - .6, -100, t, cab=(-34, 0), tor=(-8, 0)); E.v.cara(susto=.6, boca=.4); quieto(E.b, 1.4, 4.4, 200, t, 1, cab=(-34, 0)); E.b.cara(susto=.6)
    luz3(E, (FX + 2.6, 0), 3.0, 2.0); foco(E.k4, (6, 6, 14), (FX, 0, 8), 2600, CAL, 4.); q = en(t, d * .10, d * .85); E.mira(Vector((FX + 2.6, -.1, 1.5)) + Vector((me(2.3, 15.5, q), me(-.5, 5.0, q), me(-.05, 4.2, q))) + temblor(t, .008), Vector((FX + 2.6, -.1, 1.55)).lerp(Vector((FX, 1.6, 7.0)), q), me(24, 22, q), me(0, -2, q))


def p13(E): E.base('dia', ('mundo', 'casa', 'barril', 'comida'), 's')
def m13(E, t, d):
    """Sacudes el barril boca abajo: cae una galleta. Detras de ti, un ojo."""
    s, c = E.s, E.ca; k = math.sin(t * 17) * (1 - en(t, d * .50, d * .58)); x = FX + 2.3; e = en(t, d * .45, d * .85); c.pon(CX + 1.0 * e, 0, 0, 0, 1, 6 * e, 1, 9 * e, 0, TODO); c.cara((-.25, -1), me(.55, .05, e), .5 * e, 0, 0); c.lengua(); s.en(x, -.15, 0, 0); s.pose(braI=(50 + 9 * k, -8), braD=(50 + 9 * k, -8), antI=(38, -14), antD=(38, -14), tor=(-5, 0), cab=(me(-6, 26, en(t, d * .5, d * .75)), 0)); s.cara(pena=1, susto=.3 + .5 * e, boca=.3)
    h = (E.mano(s, 'I') + E.mano(s, 'D')) / 2; E.bar.location = h + Vector((.26, 0, .02 + .05 * k)); E.bar.rotation_euler = (0, rad(180 + 6 * k), 0); E.bar.scale = (.66,) * 3; [setattr(o, 'location', (0, 0, -90)) for o in E.com]; u = max(0, t - d * .30); g = E.com[7]; g.scale = (.62,) * 3; g.location = (h.x + .30, 0, max(.0, h.z - .35 - 4.5 * u * u)) if u > 0 else (0, 0, -90); g.rotation_euler = (rad(me(180, 90, min(1, u / .5))), rad(200 * min(.5, u)), rad(50))
    luz3(E, (x, 0), 1.5, 1.2); foco(E.k4, (FX + 3, 2.6, 3.6), (FX, 1.1, 2.6), 160 * e, CAL, 1.); q = su(t / d); E.mira(Vector((x + me(3.1, 2.8, q), me(-2.7, -2.4, q), me(1.35, 1.45, q))) + temblor(t, .008), (x - .1, .25, me(1.35, 1.65, q)), me(27, 24, q), me(-3, 2, q))


def p14(E): E.base('dia', ('mundo', 'casa', 'casita', 'nubes'), 'v')
def m14(E, t, d):
    """La casita ve venir la sombra: tiembla, y mira hacia arriba."""
    v = E.v; k = en(t, d * .15, d * .5); w = math.sin(t * 52) * k; casita(E, t, g=2 * w, abre=7 * k + 2 * abs(w), q=1 - .06 * k, lado=1.2 * w, mira=(me(0, -1, k), me(-.6, 1, k)), susto=k); c = E.ca; c.pon(CX + .6, .6 + .8 * k, .5 * abs(math.sin(t * 9)) * (1 - k), 62 * k, 1, 12 * k, 1, 6 * k, 0, TODO); c.cara((0, -1), .1, 1); c.lengua()
    v.en(VX + 1.9, VY + 1.75, 0, me(200, 250, k)); v.pose(braI=(me(60, 150, k) + 6 * w, me(0, 26, k)), braD=(me(60, 150, k) - 6 * w, me(0, 26, k)), antI=20, antD=20, tor=(-10 * k, 0), cab=(-24 * k, 0)); v.cara(susto=k, boca=k, pena=k); luz3(E, (VX + 1.5, VY), me(1.8, .9, k), 1.4); q = su(t / d); E.mira(Vector((VX + me(7.0, 6.4, q), VY + me(1.5, 1.8, q), me(1.2, 1.0, q))) + temblor(t, .01 + .02 * k), (VX + .9, VY - .5, me(1.9, 2.5, q)), me(24, 20, q), me(3, -4, q))


def p15(E): E.base('dia', ('mundo', 'casa', 'casita', 'nubes'), '')
def m15(E, t, d):
    """Se le echa encima con la boca abierta y se la traga entera, vistas las dos de cara."""
    c = E.ca; G = d * .55; k = en(t, .0, G - .05); u = en(t, G - .06, G + .07); g = golpe(t, G + .04, .4); a = rad(42); H = Vector((CX - .8, me(-.6, 1.3, k), .6 * math.sin(math.pi * min(1, t / G)))); c.pon(*H, 42, 1, me(24, 60, en(t, 0, G * .6)) * (1 - u) + 5 * (1 + math.sin(t * 15)) * en(t, G + .2, G + .3), 1 - .12 * g, me(0, 9, k) * (1 - u), 0, TODO); c.cara((.5, -.8), .5 * u, .9 * (1 - u), 0, u); c.lengua()
    B = Vector((CX - .8, 1.3, 0)) + Vector((math.cos(a), math.sin(a), 0)) * 3.1; z = en(t, G * .55, G); P = Vector((CX + 2.0, 5.5, 0)).lerp(B + Vector((0, 0, .5)), z); casita(E, t, P.x, P.y, P.z, me(-52, -60, z), me(.80, .58, z), q=1.05 - .1 * z, abre=me(8, 26, k), cae=me(-4, -12, k) * (1 - z), lado=3 * math.sin(t * 44) * (1 - z), mira=(-.8, .5), susto=1.); [setattr(o, 'hide_render', t > G + .02) for o in E.ve.raiz.children_recursive if t > G]
    w = max(0, t - G); E.ast.c.nada() if w == 0 else _ast(E, w, (B.x, B.y, 0)); E.nube_de(w - .02 if w > .02 else -1, (B.x, B.y, .1), 1.2)
    luz3(E, (CX + 2.5, 3.5), 4.0, 2.4, h=2.); q = su(t / d); E.mira(Vector((CX + me(10.8, 10.2, q), me(3.3, 2.6, q), me(1.2, 1.5, q))) + temblor(t, .01 + .26 * g), (CX + 1.0, me(2.9, 2.3, q), me(3.3, 3.2, q)), 14.5, me(-3, 3, q))
def _ast(E, u, c): P = E.ast.P.copy(); E.ast.P = P + np.array(c); E.ast.en(u); E.ast.P = P


def p16(E): E.base('dia', ('mundo', 'casa', 'trozo', 'nubes'), 's')
def m16(E, t, d):
    """Se vuelve hacia ti, masticando, con un trozo de tejado entre los dientes. Traga. Y te mira."""
    c, s = E.ca, E.s; r = en(t, 0, d * .34); m = 1 - en(t, d * .36, d * .46); T = d * .52; k = en(t, T, T + .22); g = math.sin(math.pi * max(0, min(1, (t - d * .38) / .3))); a = m * (13 + 7 * math.sin(t * 16)); c.pon(CX + .4 * r, me(1.6, 0, r), .16 * abs(math.sin(t * 9)) * (1 - r), me(70, 0, r), 1, a, 1 + .07 * g, 5 * k, 0, TODO); c.cara((me(.9, 0, k), me(.2, -.85, k)), .45 * (1 - k) + .5 * g * (1 - k), .55 * k, 0, 1 - k); c.lengua(); o = c.punto((.15 - 1.2 * en(t, d * .30, d * .44), .55, 1.05), 'cu'); E.tro.location = o; E.tro.rotation_euler = (rad(18), rad(-70 + 8 * math.sin(t * 16)), rad(me(70, 0, r))); e = .80 * (1 - en(t, d * .36, d * .46)) + .001; E.tro.scale = (e, e, e)
    s.en(FX + 3.4, -1.45, 0, 176); z = en(t, T + .1, T + .35); s.pose(braI=(10, me(8, 24, z)), braD=(10, me(8, 24, z)), antI=20, antD=20, tor=(-8 * z, 0), cab=(-12 - 6 * z, 5 * math.sin(t * 24) * z)); luz3(E, (FX + 1.2, 0), 2.4, 1.8, h=1.7); q = en(t, d * .2, d); E.mira(Vector((FX + me(8.6, 7.0, q), me(-.9, -.8, q), me(2.1, 1.9, q))) + temblor(t, .008), (FX, me(.3, .05, q), me(2.6, 2.55, q)), me(22, 23, q), me(4, 0, q))


def p17(E): E.base('dia', ('mundo', 'casa', 'cartel', 'nubes'), 's')
def m17(E, t, d):
    """Clavas el cartel de SE VENDE de un golpe; la casa pone cara de no haber roto un plato."""
    s, c = E.s, E.ca; G = d * .40; k = en(t, .05, G - .10); f = en(t, G - .10, G + .02); g = golpe(t, G, .3); c.pon(CX, 0, 0, 0, 1, 0, respira(t, .7) - .02 * g, 0, 0, TODO); c.cara((.9 * math.sin(t * 2.2 + 1), .9), .12, 0, .2, 1); c.lengua(); x = FX + 3.0; E.car.location = (x, .45, me(.30 + .55 * k, -.10, f)); E.car.rotation_euler = (rad(3 * math.sin(t * 40) * g), 0, rad(-6)); s.en(x - .05, -1.24, 0, me(60, 20, en(t, G + .1, G + .4))); z = en(t, G + .1, G + .35); s.pose(braI=(me(me(70, 150, k), 84, f) + 30 * z, me(-8, 12, z)), antI=me(30, 10, f), braD=(me(me(70, 150, k), 60, f) * (1 - z) + 30 * z, me(-20, 40, z)), antD=(me(20, 96, z), -40 * z), tor=(me(-8 * k, 20, f) * (1 - z), 0), cab=(me(0, -6, z), 0)); s.cara(enfado=.4 * (1 - z), parp=.3 * z, boca=.35 * z)
    E.nube_de(t - G, (x, .45, .05), .35); luz3(E, (x, 0), 1.7, 1.4); foco(E.k4, (FX + 5, -3, 5), (FX, 0, 2.6), 420, CAL, 2.); q = su(t / d); E.mira(Vector((x + me(4.6, 4.2, q), me(1.0, .6, q), me(1.75, 1.85, q))) + temblor(t, .008 + .08 * g), (x - .3, .10, me(1.60, 1.65, q)), 17.5, me(-3, 2, q))


def p18(E): E.base('dia', ('mundo', 'casa', 'esmeralda'), 'sn')
def m18(E, t, d):
    """Una sola esmeralda cambia de mano."""
    s, n = E.s, E.n; G = d * .45; k = en(t, 0, G); z = en(t, G + .02, d * .9); x = FX + 4.2; s.en(x, -.62, 0, 90); n.en(x + .02, .68, 0, -90); n.pose(braD=(me(50, 78, k) - 34 * z, -4), antD=8, braI=(14, 8), tor=(6 * k, 0), cab=(4, 34)); n.cara(boca=.5, parp=.2); s.pose(braD=(me(40, 74, k), -10), antD=me(20, 12, k) + 26 * z, braI=(12, 8), tor=(6 * k - 6 * z, 0), cab=(me(10, 14, z), -34)); s.cara(susto=.3 * z, boca=.3 + .3 * z)
    a, b = E.mano(n), E.mano(s); E.esm.location = (a + Vector((.10, -.10, .20))).lerp(b + Vector((.10, .04, .22)), en(t, G - .06, G + .06)); E.esm.rotation_euler = (rad(180), 0, rad(90 + 22 * math.sin(t * 4))); c = E.ca; c.pon(CX, 0, 0, 0, 1, 0, respira(t), 0, 0, TODO); c.cara((1, -.6), .2, 0, 0, .5); c.lengua(); luz3(E, (x, 0), 1.3); q = su(t / d); E.mira(Vector((x + me(3.0, 2.5, q), me(-.35, -.1, q), me(1.45, 1.40, q))) + temblor(t, .006), (x, .03, me(1.42, 1.34, q)), 24, me(4, 0, q))


def p19(E): E.base('dia', ('mundo', 'casa', 'nubes', 'cartel'), 'sn')
def m19(E, t, d):
    """El nuevo admira la casa con los brazos en jarras; tu ya te vas de puntillas."""
    s, n, c = E.s, E.n, E.ca; c.pon(CX, 0, 0, 0, 1, 0, respira(t, .7), 0, 0, TODO); c.cara((.3, -.9), .25, 0, 0, 1); c.lengua(); x = FX + 1.9; n.en(x, .15, 0, me(180, 150, en(t, d * .5, d))); n.pose(braI=(14, 46), braD=(14, 46), antI=(60, -60), antD=(60, -60), tor=(-6, 0), cab=(-26 + 5 * math.sin(t * 7), 8 * math.sin(t * 3))); n.cara(boca=.4 * abs(math.sin(t * 10)), parp=.1); w = math.sin(t * 8); s.en(FX + 3.3 + .55 * t, -1.35, .02 * abs(w), 0); s.pose(musI=(26 * w, 5), musD=(-26 * w, 5), panI=-24, panD=-24, braI=(50, -10), braD=(50, -10), antI=70, antD=70, tor=(12, 0), cab=(-6, 14)); s.cara(susto=.35, mira=.8, boca=.2, pena=.4)
    E.car.location = (FX + 1.0, 2.35, -.10); E.car.rotation_euler = (rad(4), 0, rad(8)); luz3(E, (x + .6, 0), 2.0, 1.6); q = su(t / d); E.mira(Vector((FX + me(8.0, 7.4, q), me(1.4, .9, q), me(.9, 1.0, q))) + temblor(t, .008), (FX + .6, me(-.1, .0, q), me(2.3, 2.35, q)), me(23, 24, q), me(2, -2, q))


def p20(E): E.base('dia', ('mundo', 'casa', 'nubes', 'casita'), 'sn')
def m20(E, t, d):
    """Se vuelve hacia ti para preguntar. Detras de el, la puerta sube, salen los dientes... y se lo zampa: vuelve a empezar."""
    s, n, c = E.s, E.n, E.ca; G = d * .74; k = en(t, d * .12, G - .08); f = en(t, G - .06, G + .10); w = en(t, G, d); c.pon(CX, 0, 0, 0, 1, me(46 * k, 17 + 9 * math.sin((t - d) * 12.5), en(t, G + .06, G + .18)), 1 - .06 * golpe(t, G + .1, .25), 6 * k * (1 - f), 0, tuple(1 - en(t, G + .1, d) for _ in range(4))); c.cara((0, -.9), .28 * w, .5 * k * (1 - f), .3 * k * (1 - f), w); casita(E, t, mira=(-1, -.3), susto=.8); x = FX + 1.15
    if t > G - .04 and f < .98: c.lengua((x - FX + .1 - 1.2 * f, 0, 1.0), 1, .6)
    else: c.lengua()
    
    if t < G - .06: n.en(x, 0, 0, 0); n.pose(braI=(22, 30), braD=(22, 30), antI=74, antD=74, cab=(0, 7 * math.sin(t * 5))); n.cara(boca=.5 * abs(math.sin(t * 11)), parp=.1)
    else: y = math.sin((t - d) * 12.5); n.en(me(x, FX - .02, f), 0, me(0, .42 + .05 * y, f), 0); n.pose(cuerpo=(80 - 6 * y) * f, cab=((-62 + 5 * y) * f, 14 * math.sin((t - d) * 9) * f), braI=(me(22, 120 + 50 * math.sin((t - d) * 15), f), me(30, 46, f)), braD=(me(22, 120 - 50 * math.sin((t - d) * 15), f), me(30, 46, f)), antI=me(74, 20, f), antD=me(74, 20, f)); n.cara(susto=f, pena=f, boca=.7)
    k2 = en(t, G + .02, d); s.en(FX + me(1.35, .60, k2), -1.80, 0, me(80, 48, k2)); s.pose(braI=(me(10, 74, k2), me(8, 34, k2)), antI=12, braD=(me(8, 4, k2), me(8, 34, k2)), antD=(me(16, 70, k2), -30 * k2), cab=(4, me(-10, -34, k2)), tor=(3, 0), musI=(0, 5), musD=(0, 5)); s.cara(mira=.6 * (1 - k2), pena=.3, susto=.3 * k * (1 - k2), parp=parpadeo(t, d * .3))
    luz3(E, (FX + .6, 0), 2.2, 1.7, h=1.3); q = en(t, 0, d); E.mira(Vector((me(.2, .5, q), me(1.0, 1.2, q), me(1.25, 1.15, q))) + temblor(t, .010 + .10 * golpe(t, G + .06, .3)), (FX, me(-.1, -.16, q), me(1.9, 1.95, q)), me(24, 20.5, q), me(-2, 3, q))


PLANOS = {'p%02d' % k: (globals()['p%02d' % k], globals()['m%02d' % k]) for k in range(1, 21)}
