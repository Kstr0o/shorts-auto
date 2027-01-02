# En esta aldea cada uno lleva en la cabeza todo lo que tiene. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import cabeza, comun
from comun import *
from cabeza import Q, rad, IG

FRASES = ["In this village, you carry everything you own on your head.", "So your dad has never looked down. Not even at you.", "If one block falls, it's not yours anymore.", "And he's got three hundred.", "He knows your voice. But he's never seen your face.", "So you get a box. Too short. You get a cow. The cow leaves.", "So you climb the church. All the way up. And you wave.", "And he sees you. And you slip.", "And your dad has two hands. And three hundred blocks.", "Three hundred blocks hit the ground.", "You don't.", "He looks at you for a long time. And he says, you got my nose.", "So now, he still carries everything he owns on his head."]
PAUSA = [.12, .30, .12, .35, .25, .25, .25, .35, .35, .30, .75, .45, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 10), (11, 12)]
ENTRA, PLANOS, NP = [], {}, 0
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .75)
construir = cabeza.Cabeza
CAL, FRI = (255, 232, 200), (196, 220, 255)
X1, H = IG; CASA = ('aldea', 'iglesia')


def plano(entra, amb, ver, gente):
    def h(m):
        global NP; NP += 1; ENTRA.append(entra)
        def f(E, t, d): m(E, t, d); m(E, t, d)                                   # dos pasadas: lo que mira a la camara usa la de este fotograma
        PLANOS['p%02d' % NP] = (lambda E: E.base(amb, ver, gente), f); return m
    return h
def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    x, y, z = c; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def sujeta(s, f=0., k=0., **p): w = math.sin(f) * k; d = dict(musI=(30 * w, 6), musD=(-30 * w, 6), braI=(164, 18), antI=8, braD=(164, 18), antD=8, cab=(-6, 0)); d.update(p); s.pose(**d)
def torre(E, t, lado=0., frente=0., div=5.5): E.TP.en(E.coco(E.d), lado, frente, t, div)
def vecino(E, n, x, y, g, t, f=0., k=0., lado=None, **p): q = E.gente[n]; q.en(x, y, .04 * abs(math.sin(f)) * k, g); sujeta(q, f, k, **p); E.V[n].en(E.coco(q), 5 * math.sin(t * 2.4 + x) if lado is None else lado, 0, t, 4.); return q


# ==================== la regla ====================
@plano(0, 'vivo', ('aldea',) + ('tp', 'tvf', 'tvv'), 'dhgfv')
def m(E, t, d):
    """Tu padre corre de lado debajo de una torre que se le vence; tu, pequeno, con tu gallina en la cabeza, saltas delante y no te mira."""
    B = 17 * math.sin(t * 3.1 + 1.1); y = .15 - .55 * math.sin(t * 3.1 + .4); f = t * 15; w = math.sin(f); s = E.d; s.en(-.5, y, .05 * abs(w), 0); sujeta(s, f, 1., cab=(-6, 0, B * .25)); s.cara(susto=1, boca=.7, pena=.6); torre(E, t, B)
    h = E.h; j = abs(math.sin(t * 8.5)); h.en(.80, -.72, .34 * j, 128); h.pose(braI=(150, 24 + 20 * j), braD=(150, 24 + 20 * j), antI=6, antD=6, cab=(-20, -14), musI=(-20 * j, 6), musD=(16 * j, 6)); h.cara(boca=.8, susto=.2); E.gallina(t, 30 + 40 * j)
    for n, x, y_, g in (('f', -4.0, 2.2, -20), ('v', -5.0, -2.3, 20)): vecino(E, n, x, y_, g, t).cara(susto=.8, boca=.5)
    luz3(E, (0, 0, 0), 1.1, 1.3, h=2.); foco(E.k4, (4, 3, 6), (0, 0, 5), 900, CAL, 3); q = su(t / d); E.mira((me(3.9, 3.5, q), me(.5, .1, q), me(.50, .55, q)), (-.5, -.08, me(2.25, 2.35, q)), 14.5, me(-3, 3, q))
@plano((0, 1.9, 0), 'vivo', ('aldea',) + ('tvf', 'tvv', 'tvp', 'tvb', 'tve'), 'hgfvpbe')
def m(E, t, d):
    """Toda la calle con su torre. Lo tuyo: una gallina, que se te sienta en la cabeza."""
    for n, x, y, g, k in (('f', -1.2, -2.0, 60, 0), ('v', -2.4 + .8 * t, 1.5, 10, 1), ('p', -4.0 - .5 * t, -.7, 190, 1), ('b', -3.4, 2.9, -30, 0), ('e', -6.2 + 1.0 * t, .6, 0, 1)): vecino(E, n, x, y, g, t, t * 9 + x, k).cara(parp=.2, boca=.2)
    h = E.h; a = en(t, .5, .8); h.en(.9, -.25, 0, 0); h.pose(braI=(me(6, 20, a), 10), antI=me(10, 70, a), braD=(me(6, 20, a), 10), antD=me(10, 70, a), cab=(-26 * a, 0)); h.cara(boca=.3, mira=0, parp=.1); E.gallina(t, 50 * golpe(t, .5, .4), gira=30 * math.sin(t * 2)); luz3(E, (.2, 0, 0), 1.15, 1.3, h=1.3); foco(E.k4, (4, 3, 7), (-3, 0, 3), 1100, CAL, 3); q = su(t / d); E.mira((me(4.6, 4.0, q), me(-.9, .2, q), me(.9, .85, q)), (-.6, me(.1, .0, q), me(1.9, 1.75, q)), 18, me(3, -2, q))
@plano(1, 'vivo', ('aldea',) + ('tp',), 'dhg')
def m(E, t, d):
    """Desde abajo, como lo ves tu: la barbilla, la nariz y la torre que sube. Pasa por encima sin bajar los ojos."""
    f = t * 7; x = me(-1.6, .2, t / d); s = E.d; s.en(x, .1, .04 * abs(math.sin(f)), 0); sujeta(s, f, .8, cab=(-14, 6 * math.sin(t * 2))); s.cara(parp=.1, pena=.4, boca=.2, susto=.25, mira=(0, 1)); torre(E, t, 5 * math.sin(t * 2.5), 3 * math.sin(t * 2)); h = E.h; h.en(.72, -.58, 0, 130); h.pose(cab=(-34, 0), braI=(8, 8), braD=(8, 8)); h.cara(pena=.5); E.gallina(t); luz3(E, (x, 0, 0), 1.1, 1.2, h=1.8); q = su(t / d); E.mira((me(2.9, 2.7, q), me(.75, .5, q), me(.40, .45, q)), (x, -.12, 2.05), 15, me(-5, -1, q))
@plano((1, 1.45, 0), 'vivo', ('aldea',) + ('tp', 'dibujo'), 'dhg')
def m(E, t, d):
    """Le ensenas un dibujo de el con su torre. Te pasa al lado, y lo pisa."""
    k = en(t, .75, .95); f = t * 8; s = E.d; s.en(me(-2.0, 1.1, t / d), .62, .04 * abs(math.sin(f)), 0); sujeta(s, f, .9, cab=(-10, 0)); s.cara(susto=.2, boca=.2); torre(E, t, 4 * math.sin(t * 3)); h = E.h; h.en(.1, -.30, 0, me(70, 24, en(t, .7, 1.))); a = 1 - k; h.pose(braI=(me(10, 120, a), -10), antI=10, braD=(me(10, 120, a), -10), antD=10, cab=(me(10, -30, a), 0)); h.cara(boca=.5 * a, pena=k, parp=.35 * k); E.gallina(t, 30 * golpe(t, .8, .3)); D = E.grupos['dibujo']; p = (E.mano(h) + E.mano(h, 'I')) / 2 + Vector((.05, 0, .28)); D.location = p.lerp(Vector((.8, .35, .05)), k); D.rotation_euler = (rad(70 * k), rad(-80 * k), rad(me(30, 20, k))); D.scale = (.85,) * 3; luz3(E, (.3, 0, 0), 1.2, .9, h=1.); q = su(t / d); E.mira((me(3.5, 3.1, q), me(-.8, -.3, q), me(1.15, .95, q)), (.0, .12, me(1.08, .86, q)), 23, me(3, -2, q))

# ==================== la ley ====================
@plano(2, 'vivo', ('aldea', 'tp', 'tvp'), 'dp')
def m(E, t, d):
    """Se le cae el bloque de diamante. El panadero lo caza al vuelo, se lo pone encima y se va tan contento; tu padre ni puede mirar."""
    s = E.d; B = 8 * math.sin(t * 3); s.en(-.9, -.55, 0, 0); sujeta(s, t * 12, .5, cab=(-8, 0)); s.cara(susto=1, boca=.8, pena=.6, mira=(.9 * en(t, .4, .6), .3)); torre(E, t, B); v = E.TP.p[5]; u = max(0., t - .10); t1 = .62; A, C = Vector((-.4, .10, 4.6)), Vector((.75, .50, 1.30)); k, r = en(t, .1, .55), en(t, .78, 1.05); f = t * 13
    p = vecino(E, 'p', me(.55, .1, en(t, 1.05, d)), me(2.3, .62, k) + 1.5 * en(t, 1.05, d + .5), me(me(-90, -20, k), 60, en(t, 1.0, 1.25)), t, f, 1 - k * (1 - en(t, 1.0, 1.15)), lado=6 * math.sin(t * 9) * k, braI=(me(me(164, 92, k), 164, r), -6), braD=(me(me(164, 92, k), 164, r), -6)); p.cara(susto=.5 * (1 - r), boca=.7, parp=.4 * r); hh = (E.mano(p) + E.mano(p, 'I')) / 2; c_ = E.coco(p) + Vector((0, 0, .66 * 4 + .4))
    v.location = A.lerp(Vector((hh.x + .2, hh.y, me(4.6, hh.z + .2, min(1, u / t1) ** 2))), min(1, u / t1)) if u < t1 else (hh + Vector((.2, 0, .2))).lerp(c_, r); v.rotation_euler = (4 * (1 - min(1, u / t1)), 3 * (1 - min(1, u / t1)), 0); luz3(E, (0, 0, 0), 1.15, 1.3, h=1.5); q = su(t / d); E.mira((me(5.2, 4.7, q), me(-.5, .5, q), me(1.3, 1.4, q)), (-.2, .18, me(2.4, 2.0, q)), 19, me(-3, 3, q))
@plano(3, 'vivo', ('aldea',) + ('alta',), 'd')
def m(E, t, d):
    """La camara sube de un tiron por la torre hasta perderse entre las nubes."""
    s = E.d; s.en(-.4, 0, 0, 0); sujeta(s, t * 9, .2, cab=(-8, 0)); s.cara(susto=.6, pena=.5, boca=.3); A = E.grupos['alta']; A.location = E.coco(s); A.scale = (.80,) * 3; A.rotation_euler = (rad(1.2 * math.sin(t * 3)), 0, 0); k = en(t, .18, .95); z = me(1.9, 44, k); E.nubes.location.z = 34; foco(E.k1, (3, 2.5, z + 2), (-.4, 0, z), 420, CAL, 2); foco(E.k2, (3, -3, z + 1), (-.4, 0, z), 200, FRI, 2); E.mira((me(4.2, 5.2, k), me(.5, 1.6, k), z - me(.2, 1.4, k)), (-.4, 0, z + me(.5, 3.2, k)), 19, me(-2, 6, k))

# ==================== no te conoce ====================
@plano(4, 'vivo', ('aldea',) + ('tp', 'mesa'), 'dhgq')
def m(E, t, d):
    """En la mesa: le hablas y el, sin bajar la cabeza, le acaricia el pelo... a la vaca."""
    s = E.d; w = math.sin(t * 9); s.en(-.95, .30, 0, 0); s.pose(braI=(164, 18), antI=8, braD=(96 + 7 * w, 30), antD=10, cab=(-10, 0)); s.cara(parp=.15, boca=.35, mira=(0, 1)); torre(E, t, 3 * math.sin(t * 2)); c = E.q; c.en(-1.30, -.98, 0, 24); c.pose(); c.mastica(t); c.j['cab'].rotation_euler = (0, rad(-8 + 3 * w), 0); h = E.h; h.en(-.60, 1.16, 0, -24); k = abs(math.sin(t * 7)); h.pose(braI=(150, 20 + 14 * k), antI=10, braD=(30, 20), antD=60, cab=(-16, -10)); h.cara(boca=.3 + .5 * abs(math.sin(t * 11)), pena=.5); E.gallina(t); E.grupos['mesa'].location = (.0, .30, 0)
    luz3(E, (-.3, 0, 0), 1.25, 1.1, h=1.3); q = su(t / d); E.mira((me(4.7, 4.2, q), me(.7, .0, q), me(1.9, 1.75, q)), (-.6, .05, me(1.40, 1.42, q)), 22, me(-3, 2, q))
@plano((4, 1.25, 0), 'vivo', ('aldea',), 'hg')
def m(E, t, d):
    """Tu cara, con esa nariz, mirando hacia arriba."""
    h = E.h; h.en(0, 0, 0, 0); k = en(t, .2, .6); h.pose(braI=(6, 6), braD=(6, 6), cab=(me(-4, -22, k), 8 * math.sin(t * 2), 0)); h.cara(pena=.9, susto=.35, boca=.15, parp=parpadeo(t, .5)); E.gallina(t, gira=20 * math.sin(t * 4)); luz3(E, (0, 0, 0), 1.1, .8, h=1.1); q = su(t / d); E.mira((me(2.0, 1.55, q), me(.35, -.05, q), me(1.35, 1.38, q)), (0, 0, me(1.12, 1.18, q)), 24, me(-3, 2, q))
@plano(5, 'vivo', CASA + ('tp', 'cajon'), 'dhg')
def m(E, t, d):
    """Encima de un cajon, de puntillas, con los brazos abiertos. Te pasa de largo: le llegas al bolsillo."""
    E.grupos['cajon'].location = (.3, -.45, 0); E.grupos['cajon'].scale = (.62,) * 3; f = t * 8; s = E.d; s.en(me(-1.9, 1.0, t / d), .42, .04 * abs(math.sin(f)), 0); sujeta(s, f, .9, cab=(-12, 0)); s.cara(susto=.25, boca=.25); torre(E, t, 5 * math.sin(t * 3)); h = E.h; j = abs(math.sin(t * 9)); k = en(t, .8, 1.1); h.en(.3, -.45, .62 + .10 * j * (1 - k), me(115, 40, en(t, .5, .95))); h.pose(braI=(me(160, 20, k), 30), braD=(me(160, 20, k), 30), antI=10, antD=10, cab=(me(-36, 4, k), 0)); h.cara(boca=.7 * (1 - k), pena=.3 + .7 * k); E.gallina(t, 40 * j * (1 - k)); luz3(E, (.1, 0, 0), 1.2, 1.1, h=1.4); q = su(t / d); E.mira((me(4.5, 4.0, q), me(-.8, -.2, q), me(1.2, 1.3, q)), (-.1, .05, me(1.55, 1.5, q)), 21, me(3, -2, q))
@plano((5, 1.55, 0), 'vivo', CASA + ('tp',), 'dhgq')
def m(E, t, d):
    """Encima de la vaca ya casi estais cara a cara. La vaca se va."""
    k = en(t, .75, 1.5) if d > 1.2 else en(t, .5, 1.2); s = E.d; s.en(-1.3, .25, 0, 0); sujeta(s, t * 8, .15, cab=(-8, 0)); s.cara(susto=.2, boca=.3, mira=(-.3 * k, 0)); torre(E, t, 4 * math.sin(t * 3)); c = E.q; x, y = .10 + .5 * k, .25 - 2.9 * k * k; c.en(x, y, 0, me(180, 262, en(t, .5, .8))); w = 30 * math.sin(t * 13) * (k > .02); c.pose(p0=w, p1=-w, p2=-w, p3=w); c.mastica(t); h = E.h; h.en(x + .05, y, 1.36 + .04 * abs(math.sin(t * 13)) * (k > .02), 180); h.pose(braI=(me(150, 60, k), 40), braD=(me(150, 60, k), 40), antI=10, antD=10, cab=(0, -70 * k), musI=(0, 8), musD=(0, 8)); h.cara(boca=.8, susto=.6 * k); E.gallina(t, 50 * k); luz3(E, (-.4, 0, 0), 1.2, 1.2, h=1.6); q = su(t / d); E.mira((me(3.6, 3.9, q), me(2.8, 2.2, q), me(1.9, 1.8, q)), (-.5, me(.25, -.25, q), me(1.85, 1.7, q)), 20, me(-3, 2, q))

# ==================== la iglesia ====================
@plano(6, 'vivo', CASA, 'hg')
def m(E, t, d):
    """Trepas por la escalera de la iglesia, con la gallina agarrada a la cabeza."""
    f = t * 11; w = math.sin(f); z = 4.2 + 2.0 * t; h = E.h; h.en(X1 + .42, .5 + .03 * w, z, 180); h.pose(braI=(140 + 26 * w, 6), antI=20, braD=(140 - 26 * w, 6), antD=20, musI=(40 + 30 * w, 6), musD=(40 - 30 * w, 6), panI=-50, panD=-50, cab=(-24, 20 * math.sin(t * 3))); h.cara(boca=.4); E.gallina(t, 30 + 30 * abs(w)); foco(E.k1, (X1 + 4, 3, z + 2), (X1, .5, z), 420, CAL, 2); foco(E.k2, (X1 + 3, -3, z), (X1, .5, z), 200, FRI, 2); q = su(t / d); E.mira((X1 + me(3.0, 2.6, q), me(-1.6, -1.2, q), z - .9), (X1, .55, z + .95), 20, me(4, -3, q))
@plano((6, 1.15, 0), 'vivo', CASA + ('tp',), 'dhg')
def m(E, t, d):
    """Desde arriba: te asomas al borde y, abajo en la calle, chiquitita, la torre de tu padre."""
    s = E.d; s.en(2.0, .8, 0, 180); sujeta(s, t * 7, .3); torre(E, t, 5 * math.sin(t * 2.5), div=6.5); k = en(t, .05, .4); h = E.h; h.en(X1 - .5 + .0 * k, .5, H - me(1.2, 0, k), 0); h.pose(braI=(me(150, 20, k), 24), braD=(me(150, 20, k), 24), antI=20, antD=20, cab=(14, 0), tor=(6, 0)); h.cara(susto=.5, boca=.5); E.gallina(t, 30); foco(E.k1, (X1 + 2, 3, H + 4), (X1 - .5, .5, H + 1), 420, CAL, 2); foco(E.k4, (6, 4, 9), (2, .8, 3), 1500, CAL, 3); q = su(t / d); E.mira((X1 - me(2.9, 2.5, q), me(-.9, -.3, q), H + me(3.1, 2.8, q)), (X1 + 2.4, me(.8, .7, q), H - 1.9), 18, me(-4, 3, q))
@plano((6, 2.15, 0), 'vivo', CASA, 'hg')
def m(E, t, d):
    """En lo mas alto saludas con los dos brazos; la gallina aletea."""
    j = abs(math.sin(t * 9)); h = E.h; h.en(X1 - .35, .5, H + .22 * j, 0); h.pose(braI=(160, 10 + 44 * j), braD=(160, 10 + 44 * j), antI=6, antD=6, cab=(-4, 0), musI=(0, 8), musD=(0, 8)); h.cara(boca=1); E.gallina(t, 70 * j); foco(E.k1, (X1 + 4, 3, H + 4), (X1, .5, H + 1), 520, CAL, 2); foco(E.k2, (X1 + 3, -3, H), (X1, .5, H + 1), 260, FRI, 2); q = su(t / d); E.mira((X1 + me(3.7, 3.1, q), me(1.4, .8, q), H - me(.5, .3, q)), (X1 - .3, .45, H + .72), 23, me(4, -3, q))
@plano(7, 'vivo', CASA + ('tp',), 'd')
def m(E, t, d):
    """Se queda clavado. Se le abren los ojos, se le caen las cejas y sonrie."""
    k = en(t, .12, .3); b = en(t, .4, .7); s = E.d; s.en(0, 0, 0, 0); sujeta(s, t * 8 * (t < .12), .4, cab=(me(-4, -9, k), 0)); s.cara(susto=.9 * k * (1 - .4 * b), pena=b, boca=.25 + .3 * b, mira=(0, .8 * k)); torre(E, t, 3 * math.sin(t * 2)); luz3(E, (0, 0, 0), 1.2, .9, h=1.8); q = su(t / d); E.mira((me(2.9, 2.0, q), me(-.45, -.05, q), me(1.7, 1.75, q)), (0, 0, me(1.88, 1.80, q)), 24, me(3, -2, q))
@plano((7, .85, 0), 'vivo', CASA, 'hg')
def m(E, t, d):
    """Te resbala un pie del borde: brazos de molino, la gallina sale volando y caes."""
    k = en(t, .0, .32); u = max(0., t - .42); w = t * 22; h = E.h; h.en(X1 - .15 + .5 * k + .9 * u, .5, H - 4.6 * u * u, 0); h.raiz.rotation_euler = (0, rad(28 * k + 90 * u), 0); h.pose(braI=(90 + 80 * math.sin(w), 40), braD=(90 - 80 * math.sin(w), 40), musI=(50 * k, 6), musD=(-20, 6), cab=(-20, 0)); h.cara(susto=1, boca=1); E.gallina(t, 70); g = E.g; g.raiz.location += Vector((.1, .3, 1.)) * (u * 2.2); g.pose(ala=90 * abs(math.sin(t * 26))); foco(E.k1, (X1 + 4, 3, H + 3), (X1, .5, H), 520, CAL, 2); foco(E.k2, (X1 + 3, -3, H), (X1, .5, H), 260, FRI, 2); q = su(t / d); E.mira((X1 + me(3.3, 3.7, q), me(-1.5, -1.9, q), H + me(.7, .2, q)), (X1 + .1, .5, H + me(.6, -.1, q)), 22, me(-4, 8, q))

# ==================== dos manos ====================
@plano(8, 'vivo', CASA + ('tp',), 'd')
def m(E, t, d):
    """Sus dos manos, ocupadas. Se las mira: una, la otra."""
    a = en(t, .15, .35) - 2 * en(t, .55, .75) + en(t, 1.1, 1.3); s = E.d; w = math.sin(t * 30); s.en(0, 0, 0, 0); sujeta(s, t * 10, .1, cab=(-4, 24 * a, 0), antI=(8 + w), antD=(8 - w)); s.cara(susto=1, pena=.6, boca=.6, mira=(a, .5)); torre(E, t, 4 * math.sin(t * 4)); luz3(E, (0, 0, 0), 1.2, .9, h=2.); q = su(t / d); E.mira((me(2.9, 2.5, q), me(.4, 0, q), me(1.35, 1.45, q)), (0, 0, me(2.08, 2.12, q)), 22, me(-3, 2, q))
@plano((8, 1.25, 0), 'vivo', CASA + ('tp',), 'dhg')
def m(E, t, d):
    """Camara lenta: tu cayendo de la iglesia y el, debajo, con la torre."""
    h = E.h; z = 8.0 - 1.5 * t; h.en(X1 + 3.4, .1, z, 0); h.raiz.rotation_euler = (rad(20 * math.sin(t * 2)), rad(80), rad(20)); w = math.sin(t * 9); h.pose(braI=(120 + 30 * w, 40), braD=(120 - 30 * w, 40), musI=(30 * w, 16), musD=(-30 * w, 16), cab=(-30, 0)); h.cara(susto=1, boca=1); E.gallina(t); E.g.raiz.location = (X1 + 3.0, 1.0, z + 1.5); E.g.pose(ala=80 * abs(math.sin(t * 14))); s = E.d; s.en(X1 + 4.6, 2.5, 0, 200); sujeta(s, t * 6, .2, cab=(-20, 0)); s.cara(susto=1, boca=1); torre(E, t * .4, 4, -5 - 4 * t, 6.5); foco(E.k1, (X1 + 7, 6, 10), (X1 + 3.5, .4, 6), 2200, CAL, 3); foco(E.k2, (X1 + 9, -6, 5), (X1 + 3, .4, 5), 1400, FRI, 3); q = su(t / d); E.mira((X1 + me(8.6, 8.0, q), me(-3.6, -3.0, q), me(2.6, 2.3, q)), (X1 + 3.7, 1.3, me(4.6, 4.0, q)), 15, me(-3, 3, q))
@plano(9, 'vivo', CASA + ('tp',), 'd')
def m(E, t, d):
    """Suelta la torre y corre hacia camara con los brazos abiertos. Detras, el estruendo."""
    b = Vector((-1.6, 0, 2.1)); x = -1.6 + 3.4 * en(t, .0, .8); f = t * 17; s = E.d; s.en(x, .1, .06 * abs(math.sin(f)), 0); k = en(t, 0, .2); anda(s, f, 1.5, braI=(me(164, 104, k), 14), braD=(me(164, 104, k), 14), antI=10, antD=10, tor=(18 * k, 0), cab=(-30 * k, 0)); s.cara(susto=.7, enfado=.3, boca=1); E.TP.cae(t, b, (-.5, 0), 0., .018); u = t - .62; E.nube_de(u + .05, (-2.6, 0, .1), 2., 1.6) if u > 0 else None; g = .05 * sum(golpe(t, a, .15) for a in (.55, .75, .95, 1.15, 1.35)); luz3(E, (x, 0, 0), 1.2, 1.3, h=1.4); foco(E.k4, (3, 4, 7), (-1.6, 0, 3), 1100, CAL, 3); w_ = temblor(t, g); q = su(t / d); E.mira(Vector((me(5.6, 5.9, q), me(-.9, -.3, q), .8)) + w_, Vector((-.9, .05, me(2.6, 1.7, q))) + w_, 19, me(3, -3, q))
def en_brazos(E, t, x=0.): s = E.d; s.en(x, 0, 0, 0); s.pose(braI=(72, -12), antI=34, braD=(72, -12), antD=34, tor=(-4, 0), cab=(24, 0)); h = E.h; h.raiz.location = (x + .56, -.50, 1.02); h.raiz.rotation_euler = (rad(-72), 0, rad(0)); h.pose(braI=(30, 20), braD=(30, 20), antI=50, antD=50, musI=(36, 6), musD=(24, 6), panI=-40, panD=-40, cab=(-4, 0)); return s, h
@plano(10, 'vivo', CASA + ('tp',), 'dhg')
def m(E, t, d):
    """Estas en sus brazos. Alrededor, los bloques quietos y el polvo. La gallina aterriza en la cabeza de el."""
    s, h = en_brazos(E, t); s.cara(susto=.5, pena=.7, boca=.3); h.cara(susto=1 - .5 * en(t, .3, .8), boca=.4); E.TP.cae(9., (-1.9, .0, 2.1), (-.5, 0)); k = en(t, .25, .6); E.g.raiz.scale = (.72,) * 3; c = E.coco(s, 10.0); E.g.raiz.location = c + Vector((.0, 0, 1.3 * (1 - k))); E.g.pose(ala=80 * abs(math.sin(t * 20)) * (1 - en(t, .55, .7)), pI=70, pD=70); E.nube_de(.9 + .5 * t, (-1.9, 0, .1), 2., 1.); luz3(E, (.2, 0, 0), 1.2, 1., h=1.5); q = su(t / d); E.mira((me(4.0, 3.4, q), me(.7, .1, q), me(1.7, 1.65, q)), (.1, 0, me(1.45, 1.55, q)), 23, me(-3, 2, q))

# ==================== la nariz ====================
def frente_a(E, t, a=0.):
    """El te sostiene a la altura de su cara, los dos de perfil a camara."""
    s = E.d; s.en(0, -.62, 0, 90); s.pose(braI=(70, 6), antI=16, braD=(70, 6), antD=16, cab=(2, 0)); h = E.h; h.en(.0, .34, .80, -90); w = math.sin(t * 2.5); h.pose(braI=(4, 16), antI=20, braD=(4, 16), antD=20, musI=(8 * w, 4), musD=(-8 * w, 4), cab=(0, 0)); E.gallina(t); return s, h
@plano(11, 'vivo', CASA, 'dhg')
def m(E, t, d):
    """Su cara, por encima de tu hombro: te recorre con los ojos, sin pestanear. Le tiembla la boca."""
    s, h = frente_a(E, t); a = .8 * math.sin(t * 2.6); s.cara(susto=.55, pena=.7, mira=(a, .3 * math.sin(t * 1.7)), parp=parpadeo(t, 1.35), boca=.12 * abs(math.sin(t * 13)) * (t > .9)); s.gira('cab', y=2, x=5 * math.sin(t * 1.6)); h.cara(susto=.5); luz3(E, (.2, -.2, 0), 1.2, .9, h=1.7); foco(E.k4, (1.6, 1.6, 2.6), (0, -.6, 1.8), 110, CAL, 1.); q = su(t / d); E.mira((me(1.75, 1.25, q), me(1.45, 1.00, q), me(2.05, 1.98, q)), (.02, -.42, me(1.70, 1.76, q)), 24, me(-3, 2, q))
@plano((11, 1.85, 0), 'vivo', CASA, 'dhg')
def m(E, t, d):
    """Al reves: tu cara, por encima del suyo. Te toca la nariz con un dedo; tu te la tocas y te ries."""
    s, h = frente_a(E, t); k = en(t, .5, .75); s.pose(braI=(70, 6), antI=16, braD=(me(70, 104, k), me(6, -14, k)), antD=me(16, 20, k), cab=(4, 0, 6 * k)); s.cara(boca=.3); b = en(t, 1.15, 1.4); w = math.sin(t * 16); h.pose(braI=(me(20, 100, b), me(16, -16, b)), antI=me(40, 70, b), braD=(20, 16), antD=40, cab=(0, 0, -6 * b + 2 * w * b)); h.cara(susto=.45 * (1 - b), boca=.15 + .6 * b, parp=.5 * b); luz3(E, (.2, -.2, 0), 1.2, .9, h=1.7); foco(E.k4, (1.6, -1.8, 2.6), (0, .3, 1.7), 110, CAL, 1.); q = su(t / d); E.mira((me(1.95, 1.55, q), me(-1.05, -.70, q), me(1.85, 1.80, q)), (.0, .14, me(1.52, 1.58, q)), 24, me(3, -2, q))
@plano(12, 'vivo', ('aldea',) + ('tvf', 'tvv', 'tvp'), 'dhgfvp')
def m(E, t, d):
    """Los vecinos se llevan los bloques. A el le da igual: lleva la cabeza ocupada contigo."""
    f = t * 8; s = E.d; s.en(me(-1.4, -.5, t / d), .1, .05 * abs(math.sin(f)), 0); sujeta(s, f, .9, cab=(0, 0)); s.cara(boca=.5, parp=.35); c = E.coco(s, 10.2); h = E.h; w = math.sin(t * 6); h.raiz.location = c + Vector((-.02, 0, -.42)); h.raiz.rotation_euler = (rad(4 * w), 0, 0); h.pose(musI=(82, 16), musD=(82, 16), panI=-80, panD=-80, braI=(150, 30 + 14 * w), braD=(150, 30 - 14 * w), antI=10, antD=10); h.cara(boca=.9); E.gallina(t, 40 * abs(w))
    for n, x, y, g, k in (('f', -3.6 - .8 * t, -2.0, 200, 1), ('v', -4.4 - .6 * t, 2.0, 170, 1), ('p', -6.5 - .5 * t, .2, 180, 1)): vecino(E, n, x, y, g, t, t * 9 + x, k)
    luz3(E, (-.6, 0, 0), 1.2, 1.3, h=2.); foco(E.k4, (4, 3, 6), (0, 0, 3), 700, CAL, 3); q = su(t / d); E.mira((me(3.9, 3.4, q), me(-.8, .2, q), me(1.1, .9, q)), (-.8, .08, me(1.85, 2.0, q)), 21, me(3, -2, q))
@plano((12, 1.75, 0), 'vivo', ('aldea',) + ('tvf', 'tvv'), 'dhgfv')
def m(E, t, d):
    """Como al principio: la torre eres tu. Te vences, y el corre de lado para que no te caigas."""
    B = 14 * math.sin(t * 3.1 + .2); y = .15 - .5 * math.sin(t * 3.1 - .4); f = t * 15; s = E.d; s.en(-.5, y, .05 * abs(math.sin(f)), 0); sujeta(s, f, 1., cab=(-6, 0, B * .25)); s.cara(susto=.8, boca=.8); c = E.coco(s, 10.2); h = E.h; h.raiz.location = c + Vector((0, 0, -.05)); h.raiz.rotation_euler = (rad(B), 0, 0); w = math.sin(t * 20); h.pose(braI=(40, 80 + 20 * w), braD=(40, 80 - 20 * w), antI=10, antD=10, musI=(0, 8), musD=(0, 8), cab=(0, 0, -B * .4)); h.cara(boca=1, susto=.4); E.gallina(t, 60 * abs(w))
    for n, x, y_, g in (('f', -4.0, 2.2, -20), ('v', -5.0, -2.3, 20)): vecino(E, n, x, y_, g, t).cara(susto=.8, boca=.5)
    luz3(E, (0, 0, 0), 1.1, 1.3, h=2.); foco(E.k4, (4, 3, 6), (0, 0, 5), 900, CAL, 3); q = su(t / d); E.mira((me(3.6, 3.4, q), me(.1, .45, q), .60), (-.5, .02, me(1.95, 2.0, q)), 18, me(2, -3, q))
