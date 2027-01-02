# En esta aldea la lava solo se mueve cuando nadie la mira. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import lava, comun
from comun import *
from lava import Q, rad, OFF

FRASES = ["In this village, the lava only moves when nobody's looking at it.", "Your dad sneezed once. It ate the church.", "So somebody always looks. And today, it's you. Alone.", "You blink. It's at the fence. You blink. It's at your feet.", "So you don't blink. You look right at it.", "And you see it. The lava is shaking.", "It was never chasing you. It was running away.", "From the thing behind it.", "And that one only moves when nobody's looking, too.", "And you really, really need to blink."]
PAUSA = [.12, .30, .30, .25, .35, .30, .30, .70, .30, 0]
BLOQUES = [(0, 1), (2, 2), (3, 4), (5, 6), (7, 8), (9, 9)]
ENTRA, PLANOS, NP = [], {}, 0
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .55)
construir = lava.Lava
CAL, FRI, NAR = (255, 232, 200), (196, 220, 255), (255, 130, 40)
O = OFF['lava']; SITIO = ('lava', 'ola', 'charco')


def plano(entra, amb, ver, gente):
    def h(m):
        global NP; NP += 1; ENTRA.append(entra)
        def f(E, t, d): m(E, t, d); m(E, t, d)                                   # dos pasadas: lo que mira a la camara usa la de este fotograma
        PLANOS['p%02d' % NP] = (lambda E: E.base(amb, ver, gente), f); return m
    return h
def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    x, y, z = c; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def brillo(E, x, k=1.): foco(E.k4, (x + 1.5, O, 5.), (x + 5, O, 1), 500 * k, NAR, 3)
def fijo(s, t, **p): w = math.sin(t * 27); d = dict(braI=(112, -18), antI=70, braD=(112, -18), antD=70, cab=(0, 1.2 * w, 0)); d.update(p); s.pose(**d)
def iglesia(E, x=-9., y=6.5, z=0., rot=(0, 0, 0)): v = E.grupos['iglesia']; v.location = (x, O + y, z); v.rotation_euler = tuple(rad(q) for q in rot)


# ==================== la regla ====================
@plano(0, 'vivo', SITIO + ('iglesia',), 's')
def m(E, t, d):
    """La ola de lava, quieta mientras la miras; cada vez que te giras hacia camara, esta un metro mas cerca."""
    s = E.s; w = math.sin(t * 26); x = [a for q, a in ((.0, -3.6), (.62, -2.5), (1.28, -1.5)) if t >= q][-1]; E.ola(x); iglesia(E)
    g = 120 * (en(t, .18, .30) - en(t, .52, .62) + en(t, .86, .96) - en(t, 1.18, 1.28)); s.en(.5, O, 0, 0); s.pose(braI=(18, 26), antI=40, braD=(18, 26), antD=40, tor=(-6, g * .25), cab=(-4 + w, g * .62)); s.cara(susto=1, boca=.5, pena=.4); luz3(E, (.5, O, 0), 1.1, 1., h=1.5); brillo(E, x); q = su(t / d); E.mira((me(4.9, 4.4, q), O + me(3.9, 3.4, q), me(1.1, 1.2, q)), (-.35, O + .1, me(2.15, 2.05, q)), 21, me(-2, 1, q))
@plano((0, 2.0, 0), 'vivo', SITIO + ('valla', 'iglesia'), 'sfpvbe')
def m(E, t, d):
    """Todo el pueblo en fila delante de la lava, con los ojos como platos. A uno se le escapa un parpado y el de al lado se lo sujeta."""
    E.ola(-6.4); iglesia(E, -12.); E.grupos['valla'].location = (-2.9, O, 0); w = math.sin(t * 27); k = en(t, .5, .75) * (1 - en(t, .85, .95))
    for i, (n, x, y) in enumerate((('s', .2, -.2), ('f', .3, -1.5), ('p', .25, 1.1), ('v', .2, 2.4), ('b', .3, 3.7), ('e', .3, 4.9))): q = E.gente[n]; q.en(x, O + y, 0, 178 + 3 * math.sin(i * 5)); fijo(q, t + i); q.cara(susto=1, parp=k if n == 'p' else 0)
    j = en(t, .7, .9); E.s.pose(braI=(112, -18), antI=70, braD=(me(112, 96, j), me(-18, 52, j)), antD=me(70, 10, j)); luz3(E, (-.8, O + .6, 0), 1.2, 1.3, a=(255, 220, 180), h=1.5); brillo(E, -5.4, 1.5); q = su(t / d); E.mira((me(-3.9, -3.3, q), O + me(-2.2, -1.2, q), me(1.75, 1.65, q)), (.2, O + me(.25, .4, q), me(1.50, 1.48, q)), 21, me(3, -2, q))
@plano(1, 'vivo', SITIO + ('iglesia',), 'd')
def m(E, t, d):
    """Tu padre vigila. Le pica la nariz, se aguanta y estornuda con los ojos cerrados."""
    a, b = en(t, .30, .78), golpe(t, .80, .3) if t > .8 else 0; w = math.sin(t * 40); E.ola(-15.); iglesia(E, -7.5, 2.6); s = E.d; s.en(.2, O - .2, 0, 0); s.pose(braI=(10, 12), antI=40, braD=(me(20, 128, a) * (t < .8) + 30 * (t >= .8), me(10, -24, a)), antD=me(30, 80, a), tor=(-14 * a * (t < .8) + 36 * b, 0), cab=(-22 * a * (t < .8) + 24 * b, 0, 2 * w * a)); s.cara(susto=.9 * (1 - a), parp=me(0, .7, a) if t < .8 else 1, boca=.7 * a if t < .8 else 1., pena=a * .8); E.nube_de(max(.01, t - .8), (1.0, O - .2, 1.35), .25, .5) if t > .8 else None; luz3(E, (.2, O, 0), 1.2, 1., h=1.5); q = su(t / d); E.mira((me(3.8, 3.1, q), O + me(-.9, -.3, q), me(1.7, 1.6, q)), (-.1, O + me(.35, .1, q), me(1.75, 1.60, q)), 23, me(-3, 2, q))
@plano((1, 1.25, 0), 'vivo', SITIO + ('iglesia',), 'dg')
def m(E, t, d):
    """Abre los ojos: de la iglesia queda la punta, torcida, con una gallina en la cruz."""
    k = sal(t / .18); E.ola(-3.6, t * .3, 1.); iglesia(E, -3.6, 1.1, me(-4, -7.8 - .5 * t, k), (-8, 10, 0)); s = E.d; w = math.sin(t * 30); s.en(1.0, O - .95, 0, 130); s.pose(braI=(150, -14), antI=60, braD=(150, -14), antD=60, cab=(-14 + w, 8)); s.cara(susto=1, boca=.9); g = E.g; bpy.context.view_layer.update(); g.raiz.location = E.grupos['iglesia'].matrix_world @ Vector((-1.5, .55, 15.05)); g.raiz.rotation_euler = (0, 0, rad(-20)); g.raiz.scale = (1.5,) * 3; g.pose(ala=70 * abs(math.sin(t * 20))); luz3(E, (.5, O - .5, 0), 1.1, 1.3, h=1.6); brillo(E, -3., 1.4); q = su(t / d); E.mira((me(6.4, 5.8, q), O + me(-.4, .2, q), me(1.5, 1.6, q)), (-2.2, O + .7, me(3.7, 3.9, q)), 17, me(-3, 3, q))

# ==================== tu turno ====================
@plano(2, 'vivo', SITIO + ('valla', 'silla', 'iglesia'), 'sp')
def m(E, t, d):
    """Cambio de turno: el panadero, con los ojos en carne viva, te deja la silla y se va a tientas."""
    E.ola(-9.5); iglesia(E, 12., 5.5, 0, (0, 0, 180)); E.grupos['valla'].location = (-4.9, O, 0); E.grupos['silla'].location = (-.2, O - .45, 0); E.grupos['silla'].rotation_euler.z = rad(180); k = en(t, .1, .5); s = E.s; s.en(-.28, O - .45, .0, 172); s.pose(musI=(86 * k, 6), musD=(86 * k, 6), panI=-84 * k, panD=-84 * k, alto=me(0, -2.6, k), braI=(20, 8), antI=40, braD=(20, 8), antD=40, cab=(0, 0)); s.cara(susto=.8)
    p = E.p; f = t * 9; p.en(.3 + .5 * t, O + .95 + .25 * t, 0, me(182, 60, en(t, .3, .9))); anda(p, f, .7, braI=(84, 10), braD=(84, 10), antI=10, antD=10, cab=(6, 10 * math.sin(t * 5))); p.cara(parp=.85, boca=.5, pena=.8); luz3(E, (.2, O, 0), 1.2, 1.1, h=1.3); brillo(E, -7); q = su(t / d); E.mira((me(-3.9, -3.5, q), O + me(1.9, 1.3, q), me(1.55, 1.45, q)), (.3, O + me(-.05, -.15, q), me(1.25, 1.25, q)), 20, me(3, -2, q))
@plano((2, 1.45, 0), 'vivo', SITIO + ('valla', 'silla'), 's')
def m(E, t, d):
    """Tu solo en la silla. Delante, la pared de lava, que tapa medio cielo."""
    E.ola(-8.2 - .0 * t, esc=(1.5, 1.7, 1.8)); E.grupos['valla'].location = (-3.2, O, 0); E.grupos['silla'].location = (.1, O, 0); E.grupos['silla'].rotation_euler.z = rad(180); s = E.s; s.en(.02, O, 0, 180); s.pose(musI=(86, 6), musD=(86, 6), panI=-84, panD=-84, alto=-2.6, braI=(20, 8), antI=40, braD=(20, 8), antD=40, cab=(-10, 0)); s.cara(susto=1); foco(E.k1, (3.5, O + 3, 5), (0, O, 1.2), 420, CAL, 2); foco(E.k2, (3, O - 3, 3), (0, O, 1.2), 240, FRI, 2); brillo(E, -6.5, 2.5); q = su(t / d); E.mira((me(3.6, 5.4, q), O + me(1.5, .5, q), me(1.2, 1.5, q)), (-3.4, O - .1, me(2.3, 3.2, q)), 19, me(4, -2, q))

# ==================== parpadeas ====================
def ojos(E, t, t0, x, dur=.16, rojo=0.):
    """Tus ojos llenan la pantalla. En t0 se cierran y se abren."""
    s = E.s; p = en(t, t0, t0 + .07) * (1 - en(t, t0 + dur, t0 + dur + .07)); w = math.sin(t * 33); s.en(0, O, 0, 0); s.pose(cab=(0, .8 * w, 0), braI=(4, 8), braD=(4, 8)); s.cara(susto=.9 * (1 - p), parp=p, pena=.35); luz3(E, (0, O, 0), 1.2, .8, a=(255, 210, 160), h=1.6); foco(E.k4, (1.6, O, .9), (.2, O, 1.6), 30, NAR, .8); q = t / .6; E.mira((me(1.30, 1.15, q), O + .05, 1.66), (.2, O, 1.655), 30, me(2, -1, q))
@plano(3, 'vivo', ('lava', 'valla'), 's')
def m(E, t, d):
    """You blink."""
    ojos(E, t, .22, -6)
@plano((3, .66, 0), 'vivo', SITIO + ('valla', 'iglesia'), 's')
def m(E, t, d):
    """La ola esta encima de la valla, parada en seco; la madera arde. Tu, delante, no respiras."""
    E.ola(-5.6); iglesia(E, -14, 7); V = E.grupos['valla']; V.location = (-2.7, O, 0); V.rotation_euler.y = rad(16); s = E.s; w = math.sin(t * 28); s.en(.4, O - .7, 0, 150); s.pose(braI=(60, 20), antI=70, braD=(60, 20), antD=70, tor=(-10, 0), cab=(-10 + w, 0)); s.cara(susto=1); E.nube_de(t + .05, (-2.7, O, .5), .8, .5); g = golpe(t, 0, .2); luz3(E, (-.6, O, 0), 1.1, 1.3, h=1.3); brillo(E, -4.6, 1.6); z = temblor(t, .10 * g); q = su(t / d); E.mira(Vector((me(4.5, 4.2, q), O + me(2.0, 1.5, q), 1.1)) + z, Vector((-2.0, O - .1, me(2.3, 2.2, q))) + z, 19, me(-3, 2, q))
@plano((3, 1.62, 0), 'vivo', ('lava', 'valla'), 's')
def m(E, t, d):
    """You blink, otra vez; ahora te tiembla el ojo."""
    ojos(E, t, .20, -4)
@plano((3, 2.22, 0), 'vivo', SITIO, 's')
def m(E, t, d):
    """A ras de suelo: la lava te roza la punta de los zapatos. Encoges los dedos y te pones de puntillas."""
    E.ola(-.95); s = E.s; k = en(t, .25, .5); w = math.sin(t * 30); s.en(.95, O - .1, .10 * k, 180); s.pose(braI=(30, 60 + 6 * w), antI=20, braD=(30, 60 - 6 * w), antD=20, tor=(-12 * k, 0), cab=(20, 0), musI=(-6, 2), musD=(-6, 2)); s.cara(susto=1, boca=1); E.nube_de((t * 1.3) % .6 + .05, (.55, O - .1, .05), .5, .4); luz3(E, (1, O, 0), 1.1, 1.2, h=.8); foco(E.k4, (.4, O + 1.5, 1.2), (1, O, .8), 120, NAR, 1.5); q = su(t / d); E.mira((me(2.7, 2.6, q), O + me(-3.4, -2.9, q), me(.42, .5, q)), (.45, O - .05, me(.85, 1.25, q)), 20, me(3, -3, q))

# ==================== no parpadeas ====================
@plano(4, 'vivo', SITIO, 'sg')
def m(E, t, d):
    """Te sujetas los parpados con los dedos. Se te posa una gallina en la cabeza y ni asi."""
    E.ola(-9); s = E.s; w = math.sin(t * 31); s.en(0, O, 0, 0); s.pose(braI=(128, -20), antI=66, braD=(128, -20), antD=66, cab=(0, 1.2 * w, 0)); s.cara(susto=1.15, pena=.8, boca=.3 + .2 * w); g = E.g; k = en(t, .35, .6); g.raiz.scale = (.9,) * 3; bpy.context.view_layer.update(); g.raiz.location = s.j['cab'].matrix_world @ Vector((0, 0, 8.2 * Q + .9 * (1 - k))); g.pose(ala=80 * abs(math.sin(t * 24)) * (1 - en(t, .55, .7)), gira=40 * math.sin(t * 6) * k, pI=70 * k, pD=70 * k); luz3(E, (0, O, 0), 1.2, .9, a=(255, 210, 160), h=1.6); q = su(t / d); E.mira((me(2.7, 2.0, q), O + me(.4, .05, q), 1.65), (0, O, me(1.72, 1.74, q)), 24, me(-3, 2, q))
@plano((4, 1.25, 0), 'vivo', SITIO, 's')
def m(E, t, d):
    """Por encima de tu hombro: te acercas a la pared de lava y la miras fijamente."""
    E.ola(-3.9); k = su(t / d); s = E.s; s.en(me(1.1, .2, k), O - .02, 0, 180); anda(s, t * 7, .35, cab=(-10, 0), braI=(6, 8), braD=(6, 8)); luz3(E, (.5, O, 0), .9, 1.1, h=1.4); brillo(E, -3.2, 1.4); E.mira((me(3.6, 2.2, k), O + me(.9, .75, k), me(2.0, 2.3, k)), (-4, O - .1, me(2.6, 2.9, k)), 22, me(3, 0, k))

# ==================== tiembla ====================
@plano(5, 'vivo', SITIO, 's')
def m(E, t, d):
    """Se abren dos ojos en la lava. Te esta mirando. Y tiene mas miedo que tu."""
    k = en(t, .12, .30); w = math.sin(t * 46); E.ola(-3.9 + .03 * w, 0, .03 * math.sin(t * 39)); E.cara(susto=1, pena=1, parp=1 - k, mira=(-.2, -.9), boca=0); s = E.s; s.en(.2, O - 1.05, 0, 168); s.pose(cab=(-26, 0), braI=(6, 10), braD=(6, 10), tor=(-4, 0)); luz3(E, (.2, O, 0), .9, 1.1, h=1.5); foco(E.k4, (1.5, O + 1, 4.5), (-5, O, 3), 900, CAL, 2); q = su(t / d); E.mira((me(2.9, 2.5, q), O + me(.9, .6, q), me(1.8, 1.9, q)), (-4.2, O + .0, me(2.75, 2.85, q)), 20, me(-2, 1, q))
@plano((5, .95, 0), 'vivo', SITIO, 's')
def m(E, t, d):
    """Cerca: le tiembla todo, suda y mira hacia atras de reojo."""
    w = math.sin(t * 46); a = en(t, .55, .75); E.ola(-3.9 + .05 * w, 0, .05 * math.sin(t * 39)); E.cara(susto=.9, pena=1, mira=(me(0, .95, a), me(-.5, .5, a)), boca=.5 + .15 * w, gota=min(1, t / .8) if t < .8 else None); s = E.s; s.en(-.9, O - 1.6, 0, 150); s.pose(cab=(-30, 0)); foco(E.k4, (1.5, O + 1, 4.5), (-5, O, 3), 900, CAL, 2); luz3(E, (-.9, O - 1, 0), .8, 1., h=1.5); q = su(t / d); E.mira((me(.6, .1, q), O + me(-.5, .1, q), me(2.5, 2.7, q)), (-5.2, O, me(2.85, 2.95, q)), 21, me(2, -2, q))
@plano(6, 'vivo', SITIO, 's')
def m(E, t, d):
    """Te senalas a ti mismo. La lava dice que no con todo el cuerpo."""
    k = en(t, .1, .3); g = 16 * math.sin(max(0, t - .45) * 13) * (t > .45); E.ola(-3.6, 0, 0, True, (1, 1, 1), g); E.cara(susto=.3, pena=1, mira=(0, -.8), parp=.25); s = E.s; s.en(.9, O - 1.15, 0, 130); s.pose(braD=(me(10, 84, k), -40), antD=me(10, 104, k), braI=(10, 20), antI=20, cab=(-20, 0)); s.cara(susto=.6, boca=.5); luz3(E, (.6, O - .5, 0), 1.1, 1.1, h=1.5); foco(E.k4, (1.5, O + 1, 4.5), (-5, O, 3), 900, CAL, 2); q = su(t / d); E.mira((me(4.2, 3.9, q), O + me(1.3, .9, q), me(1.6, 1.7, q)), (-2.6, O - .15, me(2.5, 2.5, q)), 19, me(-3, 2, q))
@plano((6, 1.3, 0), 'vivo', ('lava', 'ola'), 's')
def m(E, t, d):
    """De un salto se esconde detras de ti: agachada, enorme, asomando los ojos por encima de tu cabeza."""
    k = en(t, .0, .28); w = math.sin(t * 44); E.ola(-1.9 + .04 * w, 0, .04 * math.sin(t * 37), False, (.62, .72, me(.9, .48, k))); E.cara(susto=1, pena=1, mira=(.2 * math.sin(t * 9), .3), z=2.1); s = E.s; s.en(.7, O, 0, 0); s.pose(cab=(0, 30 * en(t, .3, .5) * (1 - en(t, .9, 1.1)), 0), braI=(10, 20), antI=30, braD=(10, 20), antD=30); s.cara(susto=.7, boca=.2, mira=.8 * en(t, .3, .5)); luz3(E, (.5, O, 0), 1.15, 1.1, h=1.6); q = su(t / d); E.mira((me(4.3, 3.7, q), O + me(-.7, .1, q), me(1.5, 1.55, q)), (-.2, O, me(1.55, 1.6, q)), 22, me(3, -2, q))

# ==================== lo de detras ====================
@plano(7, 'vivo', ('lava',), 'k')
def m(E, t, d):
    """La camara sube por encima de los arboles: un creeper del tamano de una montana, quieto, mirando."""
    k = E.k; k.raiz.scale = (15.,) * 3; k.en(-36, O + 1, 0, 0); k.pose(p0=24, p3=24, p1=-14, p2=-14); k.cara(enfado=.6); q = su(t / (d * .8)); foco(E.k4, (-8, O + 14, 26), (-36, O, 18), 42000, CAL, 9); foco(E.k2, (-8, O - 16, 12), (-36, O, 16), 16000, FRI, 9); E.mira((me(5, 3.0, q), O + me(1.5, .2, q), me(1.3, 2.4, q)), (-30, O + .8, me(3.5, 15.5, q)), me(21, 23, q), me(-5, 0, q))
@plano(8, 'vivo', ('lava', 'ola'), 's')
def m(E, t, d):
    """Tu y la lava, codo con codo, con la misma cara: ojos como platos, sin pestanear."""
    w = math.sin(t * 44); E.ola(-1.6 + .03 * w, 0, 1.05, False, (.55, .42, .50)); E.cara(susto=1, pena=.9, mira=(0, .7), z=.3); s = E.s; s.en(.1, O - .62, 0, 0); fijo(s, t); s.cara(susto=1.1, pena=.7, boca=.15); luz3(E, (0, O, 0), 1.2, 1.1, h=1.5); q = su(t / d); E.mira((me(3.9, 3.3, q), O + me(.5, .1, q), me(1.4, 1.5, q)), (-.3, O - .05, me(1.45, 1.55, q)), 19, me(-3, 2, q))
@plano((8, 1.55, 0), 'vivo', ('lava', 'iglesia'), 'ks')
def m(E, t, d):
    """Al reves: el creeper, parado a media zancada con una pata encima de la iglesia. Tu, diminuto."""
    k = E.k; k.raiz.scale = (11.,) * 3; k.en(-20, O + 1.5, 0, 0); k.pose(p0=-30, p3=-16, p1=20, p2=16); k.cara(enfado=1); iglesia(E, -10.5, 4.2, -5.4, (14, -12, 0)); s = E.s; s.en(1.4, O - .45, 0, 180); fijo(s, t, cab=(-30, 0)); foco(E.k4, (-2, O + 10, 18), (-20, O, 12), 22000, CAL, 7); foco(E.k2, (0, O - 10, 8), (-18, O, 9), 7000, FRI, 7); foco(E.k1, (4, O + 2, 4), (1.4, O - .8, 1), 260, CAL, 2); q = su(t / d); E.mira((me(5.0, 4.5, q), O + me(.9, .3, q), me(.7, .8, q)), (-9, O + .4, me(7.2, 8.0, q)), 17, me(3, -3, q))
@plano(9, 'vivo', ('lava', 'ola'), 's')
def m(E, t, d):
    """Tus ojos, rojos y llorosos, tiemblan. Detras, los de la lava. Los parpados bajan, suben, bajan, y se cierran."""
    u = t / d; s = E.s; w = math.sin(t * 38); p = .35 * en(u, .15, .3) * (1 - en(u, .34, .42)) + .6 * en(u, .5, .62) * (1 - en(u, .66, .72)) + en(u, .88, .97); E.ola(-2.2 + .03 * w, 0, 1.0, False, (.55, .42, .50)); E.cara(susto=1, pena=1, mira=(0, .7), parp=en(u, .90, .99), z=.3); s.en(0, O - .35, 0, 0); s.pose(braI=(8, 10), antI=20, braD=(8, 10), antD=20, cab=(0, 1.5 * w * (.4 + u), 0)); s.cara(susto=1.1 * (1 - p), pena=.9, parp=min(1, p), boca=.3 * abs(w)); luz3(E, (0, O, 0), 1.2, .85, a=(255, 214, 170), h=1.6); q = su(u); E.mira((me(2.5, 1.45, q), O + me(.25, -.18, q), 1.66), (-.1, O + me(.0, -.24, q), me(1.62, 1.66, q)), 26, me(-3, 2, q))
