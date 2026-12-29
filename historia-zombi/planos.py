# Historia del zombi que viene en cada cumpleanos. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import casa
from casa import alto, escala
from comun import *
import comun

FRASES = ["Every birthday, this zombie comes to your door.", "He scratches it once.", "And then he leaves.", "When you turned four, you hid inside the chest.", "At five, you held the door shut.", "At six, you almost opened it.",
          "He never growls. He never breaks in.", "Tonight, you turn seven.", "And this time, you go outside and look.", "Four scratches. Each one higher than the last.", "And then you remember the other side of the door.",
          "One. Two. Three. Your dad made those.", "Every birthday. Until the night he didn't come home.", "So the scratches outside are four. Five. Six. Seven.", "They're not scratches. They're how tall you are.",
          "He never stopped measuring you.", "So this year, you don't hide. You run.", "And you give him a present.", "Next birthday, he comes to your door again.", "But this time, he marks it on the inside."]
PAUSA = [.3, .3, .55, .35, .35, .5, .5, .9, .4, .5, .45, .35, .6, .7, .7, .7, .5, 2.7, .4, 0]
BLOQUES = [(0, 2), (3, 6), (7, 8), (9, 10), (11, 12), (13, 15), (16, 17), (18, 19)]       # frases que se graban juntas
ENTRA = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, (17, .45), 18, 19]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, 2.)
construir = casa.Casa

CASA = ('mundo', 'puerta'); CIELO = ('estrellas', 'luna', 'nubes')


def rasca(z, u):
    """El zombi levanta la mano derecha y la arrastra por la madera. u de 0 a 1."""
    sube = en(u, 0, .35); baja = en(u, .4, .85); z.pose(braD=(me(20, 112, sube) - 6 * baja, me(2, 14, sube) - 40 * baja), antD=(8 * sube, 0), braI=(18, 4), tor=(8 * sube, me(0, 12, sube) - 26 * baja), cab=(6, me(0, -8, sube) + 18 * baja, 5 * baja))


def p01(E): E.base('noche', CASA + CIELO + ('mesa',), ('z', 'n'))
def m01(E, t, d):
    """Tu tarta de cumpleanos y, en la ventana de la puerta, un zombi que te mira."""
    E.abre(0); E.luce(hasta=7); z = E.z; n = E.n; E.edad(7); E.mesa_en(-3.0, .5, t, fuerza=30); E.dentro(t, .55); E.fuera(.8); co = d * .62; b1, b2 = .30, 1.15; g = golpe(t, b1, .3) + golpe(t, b2, .3)
    z.en(.50 - .16 * g, .52, 0, 180); z.pose(braI=(150 - 34 * g, 8), braD=(150 - 34 * golpe(t, b1 + .1, .3), 8), tor=(6 + 6 * g, 0), cab=(8 + 4 * math.sin(t * 3), 5 * math.sin(t * 1.7), 9 * math.sin(t * 1.1))); z.cara(susto=.35, enfado=.3, mira=(0, -.6), boca=.3)
    E.puerta.rotation_euler.z = -rad(.9 * g * math.sin(t * 60)); foco(E.k1, (-1.9, .5, 2.6), (.5, .5, 1.7), 34, (255, 196, 130), .5); foco(E.k2, (2.5, -1.4, 3.4), (.5, .5, 1.6), 160, (150, 180, 255), 1.4); s = temblor(t, .05 * g)
    if t < co: n.ver(False); q = t / co; E.mira(Vector((me(-4.25, -3.98, q), me(.30, .42, q), me(1.68, 1.74, q))) + s, Vector((0, .5, me(1.36, 1.46, q))) + s, me(21, 25, su(q)), me(-3, 1, q)); E.astro(E.luna, 14, 22)
    else:
        n.ver(True); q = (t - co) / (d - co); n.en(-3.85, .5, 0, 0); n.pose(braI=(24, 10), braD=(24, 10), cab=(2, 0)); n.cara(susto=.9, pena=.5, boca=.25, parp=parpadeo(t, co + .55)); n.raiz.location.z = .42; foco(E.k3, (-2.2, -1.2, 2.2), (-3.8, .5, 1.3), 30, (255, 190, 120), .8); E.mira((me(-1.35, -1.6, q), me(-.1, 0, q), 1.72), (-3.6, .5, 1.36), 25, me(3, 0, q))


def p02(E): E.base('noche', CASA + CIELO, ('z',))
def m02(E, t, d):
    """Una sola marca, despacio, con la una."""
    E.abre(0); a, b = .25, min(d - .35, 1.15); u = max(0, min(1, (t - a + .45) / (b - a + .75))); E.luce(hasta=7); m = E.marcas[7]; k = en(t, a + .12, b); m.scale = (1, max(.001, k), 1); m.location = (0, .24 * (1 - k), 0); m.color = (.25 * golpe(t, b, .5), 0, 0, 1)
    z = E.z; z.en(.92, .10, 0, 172); z.pose(braD=(me(86, 78, k), me(-26, 30, k)), antD=(6, 0), braI=(12, 6), tor=(8, me(16, -10, k)), cab=(16, me(-14, 10, k))); z.cara(susto=.15, pena=.6, mira=(0, -.4)); E.fuera(1.); E.astillas.c.o.location = (.02, me(.3, .8, k), alto(7)); E.astillas.en(t - a - .15)
    foco(E.k1, (1.6, 2.4, 2.2), (.1, .5, 1.2), 60, (255, 190, 120), .8); foco(E.k2, (2.6, -2.2, 3), (.8, .1, 1.6), 150, (150, 180, 255), 1.2); s = temblor(t, .012 * (a < t < b)); q = t / d; E.mira(Vector((me(1.35, 1.2, q), me(1.75, 1.55, q), me(1.32, 1.24, q))) + s, Vector((.12, .42, 1.22)) + s, 21, me(-5, -2, q))


def p03(E): E.base('noche', CASA + CIELO, ('z', 'n'))
def m03(E, t, d):
    """Se va por el camino con la cabeza baja; el nino mira por la ventana."""
    E.abre(0); E.luce(hasta=7); E.fuera(1.); E.dentro(t, 1.4); z = E.z; x = 3.0 + 1.25 * t; z.en(x, .3, 0, 4); anda(z, t * 5.2, .75, cab=(26, 0, 3 * math.sin(t * 5.2)), braI=(20, 4), braD=(26, 4), tor=(10, 3 * math.sin(t * 5.2))); z.cara(pena=.9, parp=.25, mira=(0, -.8)); E.edad(7); E.n.en(-1.55, 2.5, .55, 0); E.n.cara(susto=.5, pena=.4)
    foco(E.k1, (x + 3, -2.2, 2.6), (x, .3, 1.4), 120, (150, 180, 255), 1.3); q = t / d; E.mira((me(7.6, 8.1, q), me(-1.15, -.9, q), me(.62, .8, q)), (1.0, .45, me(2.3, 2.1, q)), 19, me(2, -1, q)); E.astro(E.luna, 196, 27); E.luna.scale = (1.3,) * 3


def p04(E): E.base('noche', CASA + ('cofre',), ('z', 'n'))
def m04(E, t, d):
    """Cuatro anos: escondido en el cofre."""
    E.abre(0); E.luce(hasta=3); E.dentro(t, .8); E.edad(4); E.cofre.location = (-4.5, 1.2, .07); E.cofre.rotation_euler.z = rad(-14); ab = me(6, 46, en(t, .1, .45)) - 40 * en(t, d - .32, d - .16) + 1.5 * math.sin(t * 21); E.tapa.rotation_euler = (0, -rad(ab), 0)
    n = E.n; h = en(t, .12, .5) - en(t, d - .36, d - .2); n.en(-4.5, 1.2, me(-.35, .13, h), -14); n.pose(braI=(120 * h, 4), braD=(120 * h, 4), cab=(-4, 16 * math.sin(t * 2.6))); n.cara(susto=1, pena=.7, mira=(math.sin(t * 2.6), 0), parp=parpadeo(t, d * .55)); z = E.z; z.en(.45, .5, 0, 180); z.cara(susto=.2)
    foco(E.k1, (-2.6, -.6, 1.7), (-4.4, 1.2, .8), 26, (255, 196, 130), .7); q = t / d; E.mira((me(-2.75, -3.0, q), me(.15, .45, q), me(.92, .86, q)), (-4.5, 1.2, .82), 24, me(4, 0, q))


def p05(E): E.base('noche', CASA + ('mesa',), ('z', 'n'))
def m05(E, t, d):
    """Cinco: aguantando la puerta con la espalda."""
    E.abre(0); E.luce(hasta=4); E.dentro(t, .8); E.edad(5); E.mesa_en(-3.0, 2.6, t); n = E.n; per = .62; u = (t % per) / per; g = math.exp(-u * 5); n.en(-.42 - .10 * g, .5, 0, 184); w = math.sin(t * 30); n.pose(braI=(-30, 34), braD=(-30, 34), tor=(-10 + 9 * g, 0), cab=(6 + 10 * g, 3 * w * .4), musI=(26, 4), musD=(12, 8), alto=-.9); n.cara(susto=.5 + .4 * g, pena=.6, enfado=.2, parp=.75 * (g > .55), boca=.5)
    E.puerta.rotation_euler.z = -rad(1.6 * g); z = E.z; z.en(.46, .5, 0, 180); z.pose(cab=(10, 0, 6 * math.sin(t * 2))); z.cara(susto=.3, mira=(0, -.8)); E.fuera(.6); foco(E.k1, (-2.3, -.9, 1.7), (-.5, .5, .8), 26, (255, 196, 130), .7); foco(E.k2, (1.8, -.8, 3), (.4, .5, 1.7), 90, (150, 180, 255), 1.); s = temblor(t, .035 * g); q = t / d; E.mira(Vector((me(-2.65, -2.3, q), me(-.35, 0, q), me(.62, .7, q))) + s, Vector((-.2, .5, me(1.02, 1.0, q))) + s, 21, me(-5, 3, q))


def p06(E): E.base('noche', CASA + CIELO, ('z', 'n'))
def m06(E, t, d):
    """Seis: la mano en la puerta. Casi."""
    E.abre(0); E.luce(hasta=5); E.dentro(t, .7); E.fuera(.6); E.edad(6); n = E.n; k = en(t, .1, d * .55); vu = en(t, d * .72, d * .86); w = math.sin(t * 38) * k * (1 - vu); n.en(-.95, .30, 0, 6); n.pose(braD=(me(10, 92, k) - 60 * vu + 1.6 * w, -8), antD=(4, 0), braI=(10, 6), cab=(-16, 6 * w * .3), tor=(5 * k, 0)); n.cara(susto=.55, pena=.6, mira=(.2, .8), parp=parpadeo(t, d * .4))
    z = E.z; g = en(t, d * .55, d * .95); z.en(.45 + 1.5 * g, .55, 0, 180 - 170 * en(t, d * .45, d * .7)); z.pose(cab=(14, 0)); z.cara(pena=.7, mira=(0, -.8)); foco(E.k1, (-2.4, -1.4, 1.9), (-.9, .4, .9), 24, (255, 196, 130), .7); foco(E.k2, (1.9, -.6, 3), (.5, .5, 1.7), 90, (150, 180, 255), 1.); q = t / d; E.mira((me(-2.15, -1.9, q), me(-1.15, -1.0, q), me(1.02, 1.08, q)), (-.3, .55, 1.18), 22, me(-3, 2, q))


def p07(E): E.base('noche', CASA + CIELO, ('z',))
def m07(E, t, d):
    """Fuera, quieto, con la mano apoyada en la puerta."""
    E.abre(0); E.luce(hasta=6); E.fuera(1.1); E.dentro(t, 1.); z = E.z; w = math.sin(t * 1.9); z.en(.74, .42, 0, 176); z.pose(braD=(92, 6), antD=(0, 0), braI=(6, 4), tor=(5 + 1.2 * w, 0), cab=(14 + 1.5 * w - 8 * en(t, d * .45, d * .7), 30 * en(t, d * .4, d * .65), 5)); z.cara(pena=1., susto=.15, mira=(.5 * en(t, d * .4, d * .6), -.4), parp=max(.22, parpadeo(t, d * .3, d * .8)))
    foco(E.k1, (2.4, 2.6, 2.6), (.7, .4, 1.8), 95, (255, 190, 120), .9); foco(E.k2, (3.2, -2.4, 3.4), (.7, .4, 1.6), 170, (150, 180, 255), 1.3); q = t / d; E.mira((me(2.3, 1.75, q), me(2.0, 1.6, q), me(1.25, 1.5, q)), (.55, .42, me(1.58, 1.72, q)), me(21, 25, q), me(4, 0, q)); E.astro(E.luna, 205, 25)


def p08(E): E.base('noche', CASA + CIELO + ('mesa',), ('n',))
def m08(E, t, d):
    """Siete: sopla la vela y se queda a oscuras."""
    E.abre(0); a = d * .56; on = t < a; E.luce(hasta=7); E.edad(7); E.dentro(t, .05); E.mesa_en(-4.0, .5, t, on, 46); n = E.n; n.en(-5.05, .5, .42, 0); s = en(t, a - .35, a - .1) * (1 - en(t, a, a + .12)); m = en(t, a + .3, a + .48); n.pose(tor=(-6 + 24 * s, 0), cab=(-4 + 4 * s, 30 * m), braI=(20, 10), braD=(20, 10)); n.cara(boca=.5 * s + .2 * m, susto=.15 + .8 * m, pena=.2 + .3 * m, parp=.7 * s, mira=(m, 0))
    E.humo.s.o.location = (-4.0, .5, 1.92); E.humo.en(E.cam, t - a); foco(E.k1, (-1.4, 2.6, 2.6), (-5, .5, 1.2), 60 * (1 - on) + 5, (150, 180, 255), .8); foco(E.k2, (-6.8, -2.2, 2.4), (-5, .5, 1.3), 24, (150, 180, 255), .7); q = t / d; E.mira((me(-2.55, -2.85, q), me(.2, .4, q), me(1.86, 1.78, q)), (-4.8, .5, 1.42), 22, me(-3, 1, q))


def p09(E): E.base('noche', CASA + CIELO, ('n',))
def m09(E, t, d):
    """Abre y sale."""
    g = 100 * sal((t - .15) / .8); E.abre(g); E.luce(hasta=7); E.edad(7); E.fuera(.9); E.dentro(t, 2.2); n = E.n; k = en(t, .5, d - .1); x = me(-1.3, .75, k); n.en(x, .5, 0, 20 * math.sin(t * 2.4) * k); f = t * 9; anda(n, f, .7 * (.05 < k < .98), cab=(-6, 26 * math.sin(t * 2.6), 0), braI=(30, 8), braD=(30, 8)); n.cara(susto=.7, pena=.4, mira=(math.sin(t * 2.6), 0))
    foco(E.k1, (-2.5, .5, 2.2), (1.5, .5, 0), 190, (255, 190, 110), .8); foco(E.k2, (4, -2.6, 3.2), (.6, .5, .9), 170, (150, 180, 255), 1.4); q = t / d; E.mira((me(4.3, 3.5, q), me(1.9, 1.5, q), me(.75, .85, q)), (-.2, .45, me(1.25, 1.05, q)), 20, me(-3, 1, q)); E.astro(E.luna, 200, 30)


def p10(E): E.base('noche', CASA + CIELO, ('n',))
def m10(E, t, d):
    """Cuatro aranazos, cada uno un poco mas arriba."""
    E.abre(0); b = [d * q for q in (.10, .28, .46, .62)]; E.luce({a: .15 + .75 * golpe(t, b[a - 4], .7) + .35 * en(t, b[a - 4], b[a - 4] + .1) for a in (4, 5, 6, 7) if t > b[a - 4]}, 7); E.edad(7); E.fuera(.75); n = E.n; k = en(t, b[0], b[3]); n.en(.95, -.12, 0, 150); n.pose(braI=(me(62, 112, k), -6), antI=(4, 0), braD=(8, 6), cab=(me(12, -14, k), 20)); n.cara(susto=.6, mira=(0, me(-1, 1, k)))
    foco(E.k1, (1.7, 1.9, 1.9), (0, .5, 1), 62, (255, 196, 130), .6); foco(E.k2, (2.4, -2.4, 2.8), (.6, 0, 1), 120, (150, 180, 255), 1.2); z = me(.86, 1.1, k); E.mira((1.62, me(1.25, 1.0, k), z + .16), (.0, .42, z), me(24, 27, k), me(4, -2, k))


def p11(E): E.base('noche', CASA + CIELO, ('n',))
def m11(E, t, d):
    """Se acuerda. Agarra la puerta y la abre de golpe."""
    a = d * .58; g = 88 * sal((t - a) / .6); E.abre(g); E.luce({k: .22 for k in (4, 5, 6, 7)}, 7); E.edad(7); E.fuera(.8); E.dentro(t, 1.8); n = E.n; s = en(t, .15, .5); w = en(t, a - .2, a); n.en(me(1.05, 1.35, w), me(.95, 1.35, w), 0, me(190, 215, w)); n.pose(braI=(16 + 74 * w, 8), braD=(16, 8), cab=(-6, me(0, -18, w))); n.cara(susto=me(.4, 1., s), boca=.35 * s, mira=(0, .3), parp=parpadeo(t, .1))
    foco(E.k1, (.2, -.6, 1.9), (1.1, .9, 1.1), 40, (255, 196, 130), .6); foco(E.k2, (3.4, 2.4, 2.8), (1.1, .9, .9), 130, (150, 180, 255), 1.2); foco(E.k3, (-2.5, .5, 2.2), (1.5, .5, .4), 120 * (g > 2), (255, 190, 110), .8); q = t / d; E.mira((me(.16, .30, w), me(-.55, -1.15, w), me(1.12, 1.3, w)), (me(1.05, .9, w), me(.95, .9, w), me(1.0, .95, w)), me(27, 19, w), me(-5, 3, q))


def p12(E): E.base('ocaso', CASA + ('nubes',), ('n', 'p'))
def m12(E, t, d):
    """Por dentro hay tres marcas; las hizo papa."""
    E.abre(0); co = d * .52; b = [d * q for q in (.02, .19, .34)]; n, p = E.n, E.p; E.dentro(t, 1.); foco(E.k1, (-3.2, -1.4, 2.6), (-.3, .6, .7), 80, (255, 206, 150), 1.); foco(E.k2, (-2.6, 2.6, 1.8), (-.5, .7, .8), 36, (255, 180, 110), .8)
    if t < co: n.ver(False); p.ver(False); E.luce({a: 0 if t < b[a - 1] else 1.6 * golpe(t, b[a - 1], .5) + .5 for a in (1, 2, 3)}, 3); q = t / co; E.mira((-1.35, me(.35, .5, q), me(.50, .80, q)), (0, .56, me(.46, .66, q)), 24, me(4, -2, q)); return
    n.ver(True); p.ver(True); u = (t - co) / (d - co); E.luce({1: .3, 2: .3, 3: 1.4 * en(u, .3, .5)}, 3 if u > .3 else 2); E.edad(3); n.en(-.38, .20, 0, 180); n.pose(braI=(4, 3), braD=(4, 3), cab=(-10 * en(u, .5, .75), 18 * en(u, .5, .7)), alto=.5); n.cara(susto=.2, boca=.35, mira=(en(u, .5, .7), .6))
    p.en(-.85, 1.18, 0, -50); w = math.sin(t * 13) * (u < .45); p.pose(musI=(78, 4), musD=(10, 4), alto=-6.5, tor=(16, 0), braD=(66 + 3 * w, 14 + 4 * w), antD=(18, 0), braI=(24, 6), cab=(14, 4)); p.cara(boca=.25, mira=(0, -.5), parp=parpadeo(t, co + .5)); q = u; E.mira((me(-3.0, -2.7, q), me(-.35, -.15, q), me(1.0, .92, q)), (-.35, .62, me(.80, .76, q)), 22, me(-3, 1, q))


def p13(E): E.base('ocaso', CASA + CIELO + ('ojos0', 'ojos1', 'ojos2', 'ojos3'), ('n', 'p'))
def m13(E, t, d):
    """Una noche se fue por el camino y no volvio."""
    k = en(t, d * .30, d * .85); ambiente(E, 'ocaso', 'noche', k); E.abre(94); E.luce(hasta=3); E.dentro(t, 1. - .4 * k); n, p = E.n, E.p; E.edad(3); n.en(-.55, .35, 0, 0); w = math.sin(t * 9) * (1 - en(t, d * .38, d * .5)); n.pose(braD=(150 * (1 - en(t, d * .42, d * .6)) + 10, 10 + 16 * w), cab=(-8, 0)); n.cara()
    x = 3.2 + 2.2 * t; sa = en(t, .1, .35) * (1 - en(t, d * .30, d * .42)); y = .4 - .16 * t; p.en(x, y, 0, -4 + 168 * sa); anda(p, t * 8.4, .85 * (1 - .3 * sa), braD=(150 * sa, 12 + 16 * math.sin(t * 13) * sa)); p.cara(boca=.2)
    for i, o in enumerate(E.ojos): o.scale = (1, 1, en(t, d * (.62 + .07 * i), d * (.66 + .07 * i))); o.hide_render = t < d * (.62 + .07 * i)
    foco(E.k1, (-2.6, .5, 2.4), (3, .4, 0), 150, (255, 190, 110), .8); foco(E.k2, (x - 1.5, -2.5, 3.4), (x, y, 1.4), 90, (170, 190, 255), 1.2); q = t / d; E.mira((me(-2.7, -2.2, q), me(.75, .62, q), me(1.05, 1.0, q)), (6, .25, me(1.35, 1.5, q)), me(22, 26, q), 0); E.astro(E.luna, 12, 20)


def p14(E): E.base('noche', CASA + CIELO, ())
def m14(E, t, d):
    """La camara rodea la puerta abierta: por dentro uno, dos, tres; por fuera cuatro, cinco, seis, siete."""
    E.abre(90); T = E.T; i0 = E.ini['p14']; f0, f1 = T[13][0] - i0, T[13][1] - i0; v = lambda q: f0 + (f1 - f0) * q; b = {1: .12, 2: .32, 3: .52, 4: v(.50), 5: v(.67), 6: v(.80), 7: v(.91)}
    E.luce({a: (.45 + 1.5 * golpe(t, b[a], .45)) if t > b[a] else 0. for a in range(1, 8)}, 7); E.fuera(.5); E.dentro(t, .9); g = en(t, v(.08), v(.46)); an = rad(me(62, -60, g)); r = me(1.75, 1.95, en(t, v(.5), d)); c = Vector((.52, .0, .84)); q = t / d
    foco(E.k1, (1.6, 2.2, 1.9), (.5, 0, .8), 46, (255, 196, 130), .6); foco(E.k3, (1.8, -2.2, 2.), (.5, 0, .8), 60, (255, 206, 150), .7); foco(E.k2, (3.4, 0, 3.2), (.5, 0, .8), 90, (150, 180, 255), 1.2); E.mira(c + Vector((r * math.cos(an) * .9 + .1, r * math.sin(an), .12 + .10 * g)), c + Vector((0, 0, .02 + .06 * g)), 24, me(3, -3, q)); E.astro(E.luna, 180, 28)


def p15(E): E.base('noche', CASA + CIELO, ('n',))
def m15(E, t, d):
    """Se pone de espaldas a la puerta: la ultima marca queda justo encima de su cabeza."""
    E.abre(0); a = d * .40; k = en(t, .1, a); E.edad(7); E.luce({7: 1.7 * golpe(t, a + .1, .8) + .6 * en(t, a, a + .1), **{q: .25 for q in (4, 5, 6)}}, 7); E.fuera(.8); n = E.n; n.en(me(1.05, .30, k), .34, 0, me(160, 0, en(t, .1, a * .8))); m = en(t, a + .15, a + .45); anda(n, t * 10, .5 * (k < 1), braD=(me(6, 176, m), 6), antD=(20 * m, 0), cab=(-20 * en(t, a + .4, a + .7), 0)); n.cara(susto=.4 + .5 * m, pena=.6 * m, boca=.3 * m, mira=(0, m))
    foco(E.k1, (1.9, 1.9, 2.1), (.2, .4, 1), 66, (255, 196, 130), .7); foco(E.k2, (2.8, -2.2, 2.8), (.3, .4, 1), 110, (150, 180, 255), 1.2); q = t / d; E.mira((me(2.6, 1.95, su(q)), me(.95, .75, q), me(1.05, 1.18, q)), (.1, .46, me(.92, 1.02, q)), 23, me(3, -1, q))


def p16(E): E.base('noche', CASA + CIELO, ('z', 'n'))
def m16(E, t, d):
    """Al final del camino, el zombi se ha parado y mira atras."""
    E.abre(94); E.luce(hasta=7); E.fuera(1.); E.dentro(t, 2.2); z = E.z; k = en(t, d * .12, d * .45); z.en(9.2, .35, 0, me(-14, 60, k)); z.pose(cab=(me(24, 6, k), me(0, 62, k)), braI=(10, 4), braD=(10, 4), tor=(8, 0), musI=8, musD=-8); z.cara(pena=1., susto=.25 * k, mira=(.7 * k, .2), parp=max(.12, parpadeo(t, d * .7))); E.edad(7); E.n.en(1.0, .5, 0, 0); E.n.pose(braD=(30, 6))
    foco(E.k1, (7.4, 2.6, 2.6), (9.2, .35, 1.7), 120, (255, 190, 120), 1.); foco(E.k2, (11.5, -2, 3.4), (9.2, .35, 1.6), 190, (150, 180, 255), 1.3); q = t / d; E.mira((me(11.1, 10.7, q), me(.95, 1.25, q), me(1.58, 1.66, q)), (8.6, .55, me(1.62, 1.68, q)), 24, me(-3, 0, q)); E.astro(E.luna, 200, 24)


def p17(E): E.base('noche', CASA + CIELO, ('n', 'z'))
def m17(E, t, d):
    """Corre hacia el."""
    E.abre(94); E.luce(hasta=7); E.fuera(1.); E.dentro(t, 2.2); E.edad(7); n = E.n; r = en(t, d * .42, d * .5); u = max(0, t - d * .44); x = .75 + 4.6 * u * min(1, u / .35 + .3); f = u * 15; w = math.sin(f) * r; n.en(x, .45, .12 * abs(w), 0); n.pose(musI=52 * w, musD=-52 * w, braI=(-50 * w + 30 * r, 12), braD=(50 * w + 30 * r, 12), tor=(14 * r, 5 * w), cab=(-10, 0)); n.cara(susto=.3 * (1 - r), enfado=.5 * (1 - r), boca=.6 * r); E.z.ver(False)
    foco(E.k2, (x + 3.5, -2, 2.8), (x, .4, 1), 150, (170, 196, 255), 1.3); foco(E.k1, (x + 2.2, 2, 1.6), (x, .4, 1), 60, (255, 200, 140), .8); foco(E.k3, (-2.6, .5, 2.4), (3, .4, 0), 170, (255, 190, 110), .8); xc = x + me(2.6, 2.05, r); E.mira(Vector((xc, me(-.35, -.15, t / d), me(.95, .62, r))) + temblor(t, .035 * r), (x - .4, .48, me(1.0, 1.02, r)), me(23, 19, r), 4 * math.sin(t * 3) * r); E.astro(E.luna, 186, 26)


def _dos(E, x=9.2):
    """El nino delante del zombi, al final del camino."""
    E.abre(94); E.luce(hasta=7); E.fuera(1.); E.dentro(0, 2.2); E.edad(7); E.n.en(x - 1.0, .35, 0, 0); return x
def p18(E): E.base('noche', CASA + CIELO + ('manzana',), ('n', 'z'))
def m18(E, t, d):
    """Una manzana dorada."""
    x = _dos(E); n, z = E.n, E.z; k = en(t, .12, .5); z.en(x, .35, 0, 180); z.pose(tor=(8 + 16 * k, 0), cab=(12 + 14 * k, 0), braI=(10 + 40 * k, 6), braD=(10 + 40 * k, 6)); z.cara(pena=.8, susto=.5 * k, mira=(0, -1)); n.pose(braI=(me(10, 118, k), -14), braD=(me(10, 118, k), -14), cab=(-22, 0)); n.cara(pena=.4, boca=.25, mira=(0, 1))
    E.manzana.location = (x - .62, .35, me(.6, 1.22, k) + .02 * math.sin(t * 5)); E.manzana.rotation_euler = (0, 0, .5 + t * 1.2); E.manzana.scale = (.62,) * 3; bombilla(E.b2, E.manzana.location + Vector((-.1, -.35, .1)), 9 * k * (1 + .1 * math.sin(t * 9)), (255, 206, 90)); foco(E.k1, (x - 1.6, 2.6, 2.4), (x - .5, .35, 1.3), 80, (255, 196, 130), 1.); foco(E.k2, (x + 2.4, -2.2, 3.4), (x - .4, .35, 1.4), 170, (150, 180, 255), 1.3)
    q = t / d; E.mira((x - .55, me(-2.55, -2.2, q), me(1.18, 1.26, q)), (x - .55, .35, me(1.28, 1.34, q)), 22, me(-3, 1, q)); E.astro(E.luna, 62, 24)


def p19(E): E.base('noche', CASA + CIELO + ('manzana',), ('n', 'z', 'p'))
def m19(E, t, d):
    """Se la come, tiembla, y vuelve a ser papa."""
    x = _dos(E); a, b = .38, d * .56; n, z, p = E.n, E.z, E.p; fu = t >= b; z.ver(not fu); p.ver(fu); k = en(t, a, b); w = math.sin(t * 62) * k; l = en(t, 0, a); E.manzana.hide_render = t > a; E.manzana.location = Vector((x - .62, .35, 1.22)).lerp(Vector((x - .34, .35, 1.56)), l); E.manzana.scale = (.62 * (1 - .5 * l),) * 3; g = golpe(t, b, .5)
    s = z if not fu else p; s.en(x + .02 * w, .35 + .03 * w, 0, 180); s.pose(tor=(me(22, 4, k) + (0 if not fu else 14 * en(t, b + .3, b + .7)), 2 * w), cab=(me(20, -24, k) + 44 * en(t, b + .1, b + .5), 0, 5 * w), braI=(me(60, 30, k) + 40 * en(t, b + .35, b + .8), 14 + 6 * w), braD=(me(60, 30, k) + 40 * en(t, b + .35, b + .8), 14 - 6 * w)); s.cara(susto=.6 * k * (not fu) + .3 * fu, pena=.5, boca=.4 * k, mira=(0, -.8 if fu else 0), parp=.8 * golpe(t, b, .5) if fu else 0)
    n.pose(braI=(40 + 90 * en(t, b + .2, b + .6), 14), braD=(40 + 90 * en(t, b + .2, b + .6), 14), cab=(-24, 0)); n.cara(susto=.8 - .3 * fu, boca=.4 + .3 * fu, mira=(0, 1), pena=.4)
    G = E.curag; q = (t * (.5 + .5 * G[:, 0]) + G[:, 1]) % 1; an = 6.28 * G[:, 2] + 5 * t; r = .38 + .5 * G[:, 3]; P = np.stack([x + r * np.cos(an), .35 + r * np.sin(an), .1 + 2.3 * q], 1); E.cura.pon(E.cam, P, np.where(q < .95, .15 * k * (t < b), 0), (q * 8).astype(int))
    if fu: u = t - b; r2 = .3 + 2.2 * (1 - math.exp(-u * 3)) * G[:70, 0]; P = np.stack([x + r2 * np.cos(6.28 * G[:70, 2]), .35 + r2 * np.sin(6.28 * G[:70, 2]), 1.1 + 1.6 * (G[:70, 1] - .3) * (1 - math.exp(-u * 3)) - .3 * u], 1); E.bien.pon(E.cam, P, .17 * np.clip(1.3 - u - .3 * G[:70, 3], 0, 1), np.minimum(7, (u * 7)).astype(int) * np.ones(70, int))
    else: E.bien.nada()
    bombilla(E.b2, (x - .5, -.4, 1.5), 34 * k * (1 - fu) * llama(t * 2) + 150 * g + 10 * fu, (255, 96, 60) if not fu else (255, 214, 130)); foco(E.k1, (x - 1.6, 2.6, 2.4), (x - .5, .35, 1.3), 80 + 70 * fu, (255, 196, 130), 1.); foco(E.k2, (x + 2.4, -2.2, 3.4), (x - .4, .35, 1.4), 170, (150, 180, 255), 1.3); v = temblor(t, .02 * k * (1 - fu) + .06 * g); q = t / d; E.mira(Vector((x - .5, me(-2.5, -2.8, q), me(1.3, 1.24, q))) + v, Vector((x - .42, .35, 1.36)) + v, 21, me(2, -2, q)); E.astro(E.luna, 62, 24)


def p20(E): E.base('noche', CASA + CIELO + ('mesa',), ('p', 'n'))
def m20(E, t, d):
    """El mismo plano del principio, pero ahora en la ventana esta papa. Y se abre la puerta."""
    a = d * .60; g = 96 * sal((t - a) / .6); E.abre(g); E.luce(hasta=7); E.mesa_en(-3.0, .5, t, fuerza=30); E.dentro(t, .8); E.fuera(1.); p = E.p; h = en(t, a - .1, a + .3); w = en(t, .25, .5) * (1 - en(t, a - .35, a - .15)); p.en(.50 + .25 * h, .52, 0, 180); p.pose(braD=(me(20, 148, w), 10 + 12 * math.sin(t * 14) * w), braI=(20 + 60 * h, 6 + 24 * h), cab=(8, 0, 6 * math.sin(t * 3))); p.raiz.location.z = 0; p.cara(boca=.5, susto=.1, mira=(0, -.5), parp=parpadeo(t, .9)); n = E.n; n.ver(t > a + .25); E.edad(8); u = t - a - .25; n.en(-2.1 + 2.6 * max(0, u), .35, .1 * abs(math.sin(u * 14)), 0); n.pose(musI=40 * math.sin(u * 14), musD=-40 * math.sin(u * 14), braI=(110, 20), braD=(110, 20)); n.cara(boca=.5)
    foco(E.k1, (-1.9, .5, 2.6), (.5, .5, 1.7), 44, (255, 196, 130), .5); foco(E.k2, (2.5, -1.4, 3.4), (.5, .5, 1.6), 150, (150, 180, 255), 1.4); q = t / d; E.mira((me(-4.25, -4.0, q), me(.30, .42, q), me(1.68, 1.72, q)), (0, .5, me(1.36, 1.3, q)), me(21, 23, q), me(-3, 1, q)); E.astro(E.luna, 14, 22)


def p21(E): E.base('ocaso', CASA + ('nubes', 'mesa'), ('n', 'p'))
def m21(E, t, d):
    """Papa marca el ocho por dentro, encima del uno, dos y tres."""
    E.abre(0); a = d * .30; E.edad(8); f = en(t, d * .52, d * .66); E.luce({8: 1.6 * golpe(t, a, .7) + .55 * en(t, a, a + .1), 1: .4 * f, 2: .4 * f, 3: .4 * f}, 8 if t > a else 3); E.mesa_en(-2.6, -1.9, t); E.dentro(t, 1.); n, p = E.n, E.p; m = en(t, a + .25, a + .6); n.en(me(-.36, -.95, f), me(.18, -.30, f), 0, me(180, 40, f)); n.pose(cab=(-14 * m * (1 - f) - 6 * f, 20 * m * (1 - f)), braI=(5 + 50 * f, 4 + 10 * f), braD=(5, 4), alto=.4); n.cara(boca=.45 * m, mira=(m * (1 - f), .7 * m), parp=parpadeo(t, d * .8))
    p.en(-.95, 1.22, 0, -48); w = math.sin(t * 13) * (t < a); p.pose(musI=(70, 4), musD=(4, 4), alto=-4.2, tor=(10, 0), braD=(me(84 + 3 * w, 24, en(t, a + .3, a + .6)), 16 + 4 * w), antD=(10, 0), braI=(24 + 46 * f, 6), cab=(6, 4 - 26 * f)); p.cara(boca=.35, mira=(0, 0), parp=max(parpadeo(t, a + .7), .35 * f)); foco(E.k1, (-3.2, -1.4, 2.6), (-.3, .6, .9), 86, (255, 206, 150), 1.); foco(E.k2, (-2.6, 2.6, 1.8), (-.5, .7, .9), 36, (255, 180, 110), .8); q = t / d; E.mira((me(-2.7, -3.5, su(q)), me(-.1, .2, q), me(1.12, 1.18, q)), (-.3, .56, me(1.05, 1.0, q)), 22, me(-2, 1, q))


PLANOS = {'p%02d' % k: (globals()['p%02d' % k], globals()['m%02d' % k]) for k in range(1, 22)}
