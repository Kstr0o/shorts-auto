# La puerta que solo se abre con ruido. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import sala
from sala import SX, SY, CIAN
from comun import *
import comun

FRASES = ["This door only opens if you make a sound.", "And the thing behind you kills whatever makes a sound.", "It's blind. So it listens.", "The door is wired to that sensor.", "One noise, and it opens for a second and a half.", "You have half a heart, and two snowballs.",
          "So you throw one at the door.", "Click. It opens.", "And the Warden gets there before you do.", "Great. One left.", "But that sensor only hears eight blocks away.", "So you sneak. Right past it.", "Sneaking makes no sound.", "And you throw the last one seven blocks back.",
          "It hits. The Warden runs.", "The door opens.", "And you walk out.", "Half a heart left. So you eat.", "Eating makes a sound."]
PAUSA = [.25, .45, .45, .2, .6, .3, .35, .35, .5, .5, .35, .35, .75, .45, .4, .5, .75, .7, 0]
BLOQUES = [(0, 2), (3, 5), (6, 9), (10, 13), (14, 16), (17, 18)]
ENTRA = list(range(19))
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, 1.9)
construir = sala.Sala
FRIO, CAL, HIE = (150, 220, 240), (255, 212, 168), (190, 214, 235); CORTE = .96; TIB = (255, 234, 210); CB = tuple('cable0 puer0 sens0'.split()); SEN = (SX, SY, .55)


def de(E, n, k, fin=False): return E.T[k][1 if fin else 0] - E.ini[n]        # segundo del plano n en que empieza (o acaba) la frase k
def tapa(k, tb=0.):
    """Las dos manos en la boca."""
    return dict(braI=(me(4, 64, k), me(3, -34, k)), antI=(me(4, 100, k), -24 * k), braD=(me(4, 64, k) + tb, me(3, -34, k)), antD=(me(4, 100, k), -24 * k))
def quieto(E, t, x, y, g, **k): w = E.w; w.en(x, y, 0, g); r = math.sin(t * 1.9); d = dict(braI=(6 + 3 * r, 6), braD=(6 + 3 * r, 6), antI=8, antD=8, tor=(4 + 2 * r, 0), cab=(6 * math.sin(t * .9), 10 * math.sin(t * 1.3), 5 * math.sin(t * 1.7))); d.update(k); w.pose(**d); w.antenas(10 * math.sin(t * 21) * max(0, math.sin(t * 3.1)))
def corre(w, f, k=1.): s = math.sin(f) * k; w.pose(musI=46 * s, musD=-46 * s, braI=(-52 * s + 20 * k, 6), braD=(52 * s + 20 * k, 6), antI=24 * k, antD=24 * k, tor=(20 * k, 7 * s), cab=(-12 * k, -7 * s), cuerpo=4 * k)


def p01(E): E.sala(('s', 'w'), CB)
def m01(E, t, d):
    """De frente: el Warden sale de lo oscuro justo detras de Steve, que se tapa la boca. Corte: por encima del Warden, la puerta encendida."""
    s = E.s; g = golpe(t, .12, .3); k = sal((t + .14) / .34); b = en(t, .14, .30); E.lampa(t, 1.2); E.ambienta(t); E.corazon(t + .5, 80)
    if t < CORTE:
        quieto(E, t, me(3.0, 3.95, k), 1.38, -6, musI=26 * (1 - k), musD=-26 * (1 - k), tor=(me(24, 10, k), 0), cab=(me(-10, 2, k), 0, 6 * math.sin(t * 5)), braI=(me(-20, 22, k), 12), braD=(me(24, 22, k), 12), antI=20, antD=20); E.w.antenas(14 * math.sin(t * 44) * g)
        s.en(5.45, .30, .16 * max(0, math.sin(min(1, max(0, t - .10) / .26) * math.pi)), 0); s.pose(**tapa(b, 2 * math.sin(t * 34)), tor=(5 * b, 0), cab=(0, 0)); s.cara(susto=1, pena=1, mira=.9 * en(t, .30, .40)); foco(E.k1, (7.4, -1.2, 1.6), (5.4, .4, 1.4), 60, HIE, .8); foco(E.k2, (6.4, 3.6, 4.4), (4., 1.2, 2.4), 900, FRIO, 1.4); foco(E.k3, (2.0, 3.2, 4.4), (3.9, 1.2, 2.4), 520, CIAN, 1.2)
        E.mira(Vector((me(8.1, 7.75, t), .15, .9)) + temblor(t, .12 * g), (5.2, .78, 1.68), 18, me(4, 1, t)); return
    q = su((t - CORTE) / (d - CORTE)); quieto(E, t, 2.7, -.05, 6, cab=(2, 22 * math.sin(t * 2.2), 6 * math.sin(t * 2)), braI=(14, 8), braD=(14, 8)); s.en(6.5, 1.25, 0, 176); s.pose(**tapa(1), cab=(0, 0, 0), musI=8, musD=-8); s.cara(susto=1, pena=1)
    foco(E.k1, (4.4, 3.4, 4.2), (6.5, 1.2, 1.2), 170, HIE, 1.); foco(E.k2, (.3, -2.4, 4.8), (2.6, 0, 2.4), 240, FRIO, 1.2); foco(E.k3, (8.4, .5, 4.4), (10, .5, 1.), 220, CAL, 1.); E.mira((me(.0, .75, q), me(.35, .5, q), me(4.45, 4.2, q)), (me(6.9, 7.4, q), .55, me(.95, 1.05, q)), me(25, 28, q), me(-4, 0, q))


def p02(E): E.sala(('s', 'w'), CB)
def m02(E, t, d):
    """De frente: Steve se tapa la boca y el Warden se inclina sobre el."""
    E.lampa(t); k = en(t, .1, .9); b = en(t, d * .52, d * .8); quieto(E, t, me(3.2, 4.25, k), 1.35, -6, musI=20 * math.sin(k * 6) * (1 - k), musD=-20 * math.sin(k * 6) * (1 - k), tor=(me(4, 30, b), 0), cab=(me(-2, 6, b), 12 * math.sin(t * 2.2) - 14 * b, 7 * math.sin(t * 3)), braI=(me(8, 40, b), 16), braD=(me(8, 40, b), 16), antI=26, antD=26); E.corazon(t, 84)
    s = E.s; s.en(5.45 + .01 * math.sin(t * 40), .35, 0, 0); s.pose(**tapa(1, 2 * math.sin(t * 34)), tor=(6, 0), cab=(me(0, 8, b), 0)); s.cara(susto=1, pena=1, mira=me(math.sin(t * 5) * (t < d * .5), .9, b)); foco(E.k1, (7.4, -1.2, 1.6), (5.4, .4, 1.4), 60, HIE, .8); foco(E.k2, (6.4, 3.6, 4.4), (4.4, 1.3, 2.4), 480, FRIO, 1.4); foco(E.k3, (2.4, 3.2, 4.4), (4.2, 1.2, 2.4), 260, CIAN, 1.2)
    q = t / d; E.mira(Vector((me(7.9, 7.5, q), me(.2, .4, q), me(.85, .95, q))) + temblor(t, .012), (me(5.2, 5., q), .82, me(1.62, 1.78, q)), 19, me(4, -3, q))


def p03(E): E.sala(('w',), CB)
def m03(E, t, d):
    """La cabeza: no tiene ojos. Las antenas vibran."""
    E.lampa(t); b = de(E, 'p03', 2) + .75; k = en(t, b, b + .25); quieto(E, t, 3., .5, 0, tor=(8, 0), cab=(me(4, -2, k), me(-24, 16, en(t, .1, b)), me(6, -13, k)), braI=(10, 8), braD=(10, 8)); E.w.antenas((16 * math.sin(t * 46)) * k * math.exp(-max(0, t - b - .2) * .9) + 6 * math.sin(t * 5)); E.corazon(t, 76)
    foco(E.k1, (5.6, -1.9, 3.4), (3.2, .5, 2.6), 190, HIE, .9); foco(E.k2, (1.2, 2.8, 4.4), (3., .5, 2.6), 230, FRIO, 1.2); q = t / d; E.mira((me(6.7, 5.9, su(q)), me(-.4, .15, q), me(2.3, 2.6, q)), (3.2, .5, me(2.5, 2.7, q)), 23, me(-5, 3, q))


def p04(E): E.sala((), CB)
def m04(E, t, d):
    """De la puerta, por el cable, hasta el sensor."""
    E.lampa(t); q = su(t / (d * .85)); foco(E.k1, (6.4, 1.6, 3.2), (9., -.8, .4), 260, HIE, 1.2); foco(E.k3, (7.0, -2.8, 2.0), (8.5, -1.5, .4), 110, CIAN, .6); E.mira((me(6.2, 6.75, q), me(.9, -.35, q), me(1.55, .95, q)), (me(10, 8.7, q), me(.5, -1.45, q), me(1.0, .30, q)), me(23, 26, q), me(0, -4, q))


def p05(E): E.sala((), CB + ('bola',))
def m05(E, t, d):
    """Una gota cae: el sensor despierta, el cable se enciende y la puerta se abre segundo y medio."""
    a = d - 2.75; o = a + .38; on = o <= t < o + 1.5; E.activa(on); E.lampa(t, 1., 1.7 if on else 1.); u = t - a; G = Vector((6.9, .3, 0)); E.bola.scale = (.35 * en(t, 0, .5),) * 3; E.bola.location = G + Vector((0, 0, 2.35 - 2.35 * max(0, (t - a + .42) / .42) ** 2)) if t < a else (0, 0, -50); E.ondas(G, u, 3, 2.2); E.viaja(tuple(G + Vector((0, 0, .15))), SEN, u / .36 if u > 0 else 0); E.nieve.s.o.location = G + Vector((0, 0, .05)); E.nieve.en(E.cam, u)
    foco(E.k1, (6.0, 2.6, 3.4), (9.2, 0, .8), 170, HIE, 1.3); foco(E.k3, (12.2, .5, 1.7), (8, .4, .6), 260 * on, CAL, .8); q = t / d; g = golpe(t, o, .2) + golpe(t, o + 1.5, .25); E.mira(Vector((me(4.9, 5.4, su(q)), me(-.5, -.35, q), me(1.45, 1.3, q))) + temblor(t, .025 * g), (9.2, me(-.42, -.15, en(t, o, o + .3)), me(.95, .98, q)), 19, me(-3, 2, q))


def p06(E): E.sala(('s', 'w'), CB, 2)
def m06(E, t, d):
    """Dos bolas de nieve en la mano; de la mano a la cara."""
    E.lampa(t); s = E.s; k = en(t, d * .45, d * .7); quieto(E, t, 1.0, 1.6, 0); E.corazon(t, 76); s.en(5.2, .5, 0, 0); s.pose(braD=(62, -18, 0), antD=(48, 0), braI=(8, 4), tor=(5, 0), cab=(me(26, -2, k), -8 * (1 - k))); s.cara(susto=.25 * k, pena=.9 * k, parp=.35 * (1 - k)); foco(E.k1, (6.9, -.9, 2.2), (5.4, .4, 1.4), 42, HIE, .7); foco(E.k2, (3.2, 2.6, 3.8), (5, .5, 1.4), 170, FRIO, 1.2)
    q = su(t / d); E.mira((me(6.65, 7.0, q), me(.0, .25, q), me(1.55, 1.5, q)), (5.3, me(.42, .5, k), me(1.22, 1.52, k)), 23, me(6, 0, q))


def p07(E): E.sala(('s',), CB + ('bola',), 2)
def m07(E, t, d):
    """Por encima del hombro: la lanza."""
    E.lampa(t); s = E.s; b = d - .52; c = en(t, .25, b - .12); h = en(t, b - .10, b + .05); s.en(4.6, .75, 0, 2); s.pose(braD=(me(me(30, -60, c), 120, h), 12), antD=(me(40, 10, h), 0), braI=(me(10, 50, c), 14), tor=(me(-6 * c, 18, h), me(-22 * c, 20, h)), cab=(0, me(18 * c, -14, h)), musI=(14, 2), musD=(-12, 2)); s.cara(enfado=1)
    for j, o in enumerate(E.mano): o.hide_render = j == 1 and t >= b
    k = max(0, t - b) / .55; E.bola.location = Vector((me(5.3, 9.95, k), me(.35, -.55, k), me(1.85, 1.45, k) + .9 * k * (1 - k))) if t >= b else (0, 0, -50); E.bola.rotation_euler = (0, t * 14, math.radians(95)); E.bola.scale = (1, 1, 1)
    foco(E.k1, (2.6, 2.6, 3.6), (4.8, .7, 1.4), 210, HIE, 1.); foco(E.k3, (8.2, .5, 4.2), (10, .5, 1.), 130, CAL, 1.); q = t / d; E.mira((me(1.6, 2.0, q), me(-.40, -.35, q), 2.15), (me(8, 9.0, q), me(.62, .50, q), 1.30), 20, me(-3, 2, q))


def p08(E): E.sala((), CB + ('bola',))
def m08(E, t, d):
    """Impacto, la vibracion va al sensor, el cable se enciende y la puerta se abre."""
    a = .10; o = a + .34; on = t >= o; P = Vector((9.93, -.55, 1.45)); E.activa(on); E.lampa(t, 1., 1.8 if on else 1.); E.bola.location = P + Vector((-9, 1.4, .3)) * (a - t) if t < a else (0, 0, -50); E.nieve.s.o.location = P + Vector((-.12, 0, 0)); E.nieve.en(E.cam, t - a); E.viaja(tuple(P), SEN, (t - a) / .32 if t > a else 0)
    foco(E.k1, (6.0, 2.4, 3.2), (9.4, -.2, .9), 120, HIE, 1.2); foco(E.k3, (12.4, .5, 1.7), (8, .4, .8), 300 * on, CAL, .8); q = t / d; E.mira(Vector((me(6.1, 6.7, q), me(.9, .55, q), me(1.25, 1.2, q))) + temblor(t, .05 * golpe(t, a, .2) + .05 * golpe(t, o, .25)), (9.6, me(-.45, .15, en(t, o, o + .3)), me(.85, 1.0, q)), 22, me(4, 0, q))


def p09(E): E.sala(('s', 'w'), CB, 1)
def m09(E, t, d):
    """Steve va hacia la puerta y el Warden le pasa por encima; la puerta se cierra."""
    a, b = .30, 1.05; on = t < b - .02; E.activa(on); E.lampa(t, 1.1, 1.8 if on else 1.); k = max(0, min(1, (t - a) / (b - a))); x = me(-1.5, 8.35, k); w = E.w; w.en(x, .40, 0, 0); f = t * 17; c = 1 - en(t, b, b + .15); corre(w, f, c); r = en(t, b + .1, b + .3)
    if t > b: w.pose(braI=(me(20, 150, r * (1 - en(t, b + .3, b + .42))), 10), braD=(me(20, 150, r * (1 - en(t, b + .3, b + .42))), 10), antI=20, antD=20, tor=(me(20, -6, r) + 26 * en(t, b + .3, b + .42), 0), cab=(6, 10 * math.sin(t * 5)))
    s = E.s; h = en(t, a + .34, a + .56); f2 = t * 11; s.en(me(me(5.2, 5.9, en(t, 0, .6)), 4.5, h), me(.6, 3.5, h), .35 * math.sin(h * math.pi), me(0, -70, h)); q2 = 1 - h; s.pose(musI=26 * math.sin(f2) * q2, musD=-26 * math.sin(f2) * q2, braI=(me(20, 120, math.sin(h * math.pi)), 30 * h), braD=(me(20, 110, math.sin(h * math.pi)), 30 * h), tor=(me(10, -12, h), 0)); s.cara(susto=h, enfado=1 - h, boca=.8 * math.sin(h * math.pi)); E.corazon(t, 130)
    sh = sum(golpe(t, a + (j + .5) * math.pi / 17, .1) for j in range(5)) * .06 + .16 * golpe(t, b + .40, .3) + .08 * golpe(t, b, .2); foco(E.k1, (8.8, 3.6, 4.), (6, .8, 1.2), 190, HIE, 1.6); foco(E.k2, (.5, -2.8, 4.2), (5, .4, 1.8), 260, FRIO, 1.6); foco(E.k3, (12.2, .5, 1.7), (8, .4, .8), 260 * on, CAL, .8)
    q = su((t - a - .2) / .7); E.mira(Vector((me(9.3, 6.0, q), me(3.6, 3.7, q), me(1.7, 2.1, q))) + temblor(t, sh), (me(4.8, 8.5, q), me(.5, .4, q), me(1.1, 1.55, q)), 20, me(-5, 3, q))


def p10(E): E.sala(('s',), CB, 1)
def m10(E, t, d):
    """Mira la unica bola que queda. Nos mira."""
    E.lampa(t); s = E.s; k = en(t, d * .48, d * .62); s.en(5.6, 2.0, 0, 0); s.pose(braD=(62, -18, 0), antD=(48, 0), braI=(4, 3), cab=(me(28, 0, k), -10 * (1 - k))); s.cara(parp=me(.5, .38, k), pena=.3); foco(E.k1, (7.4, .8, 2.3), (5.8, 1.9, 1.4), 46, HIE, .7); foco(E.k2, (3.6, 3.9, 3.8), (5.4, 2., 1.4), 170, FRIO, 1.2); E.mira((7.3, 1.75, 1.56), (5.6, 1.93, 1.42), 23, 0)


def p11(E): E.sala(('s', 'w'), CB + ('ocho',), 1); E.techo.hide_render = True
def m11(E, t, d):
    """Desde arriba: el circulo de ocho bloques."""
    E.lampa(t, 1.6); a = de(E, 'p11', 10) + .55; k = sal((t - a) / .7); E.ocho.location = (SX, SY, .06); E.ocho.scale = (max(.01, 8 * k),) * 2 + (1,); quieto(E, t, 7.6, -.2, 0); E.corazon(t, 70); E.s.en(5.6, 2.0, 0, 0); E.s.pose(cab=(-30, 0)); E.s.cara(susto=.3); E.ondas((SX, SY), (t - a) if t < a + .9 else 9, 1, 8., .08); foco(E.k1, (3, .5, 13), (3, .5, 0), 1500, HIE, 5.); foco(E.k2, (9, 3, 10), (8, 0, 0), 500, FRIO, 2.); q = su(t / d); E.mira((me(4.2, 3.4, q), .45, me(12.5, 15.5, q)), (me(4.6, 3.6, q), .45, 0), 24, me(8, 0, q))


def p12(E): E.sala(('s', 'w'), CB, 1)
def m12(E, t, d):
    """Agachado, en silencio, por detras del Warden."""
    E.lampa(t); q = t / d; quieto(E, t, 5.9, -.1, 14 * math.sin(t * .8)); E.corazon(t, 72); s = E.s; f = t * 6.5; s.en(me(4.3, 7.1, q), 1.95, 0, 0); s.agachado(1, musI=(14 + 22 * math.sin(f), 2), musD=(14 - 22 * math.sin(f), 2), braI=(30, 20), braD=(40, 6), antD=(40, 0), antI=(30, 0), cab=(-22, -26 * en(t, .3, .7))); s.cara(susto=.6, pena=.7, mira=-1)
    foco(E.k1, (8.4, 3.8, 2.6), (6., 1.9, 1.), 110, HIE, 1.); foco(E.k2, (3.6, -3., 4.4), (6.2, -.4, 2.), 260, FRIO, 1.4); E.mira((me(9.0, 9.4, q), me(2.9, 3.1, q), me(.7, .85, q)), (me(5.8, 6.5, q), me(1.45, 1.1, q), me(1.35, 1.3, q)), 20, me(4, -3, q))


def p13(E): E.sala(('s', 'w'), CB, 1); E.mano[0].rotation_euler = (0, 0, math.pi / 2)
def m13(E, t, d):
    """Cara con cara: la cabeza del Warden baja hasta un palmo de Steve."""
    E.lampa(t); k = en(t, .15, d * .6); s = E.s; s.en(7.25 + .006 * math.sin(t * 43), 1.7, 0, 0); s.agachado(1, braI=(64, -34), antI=(100, -24), braD=(30, 6), antD=(30, 0), cab=(-20, me(0, -12, k))); s.cara(susto=1, pena=1, mira=-1, parp=parpadeo(t, d * .8)); quieto(E, t, 6.35, .05, me(20, 48, k), tor=(me(6, 46, k), 0), cab=(me(0, 20, k), 0, 5 * math.sin(t * 5)), braI=(me(8, 52, k), 26), braD=(me(8, 52, k), 10), antI=30, antD=30); E.w.antenas(12 * math.sin(t * 40) * k); E.corazon(t, 88)
    foco(E.k1, (9.2, 3.2, 2.6), (7.2, 1.4, 1.4), 70, HIE, .7); foco(E.k2, (4.6, -1.8, 4.), (6.6, .5, 2.), 240, FRIO, 1.2); q = t / d; E.mira((me(9.6, 9.2, q), me(1.9, 1.7, q), me(1.3, 1.4, q)), (7.0, me(1.12, 1.26, q), me(1.65, 1.5, q)), 20, me(-6, -2, q))


def p14(E): E.sala(('s', 'w'), CB + ('bola',), 1)
def m14(E, t, d):
    """De espaldas a la puerta, la lanza por encima de la cabeza del Warden."""
    E.lampa(t); s = E.s; b = d * .62; c = en(t, b - .9, b - .14); h = en(t, b - .10, b + .06); s.en(9.45, .95, 0, 180); s.agachado(1 - h, braD=(me(me(30, -70, c), 150, h), 10), antD=(me(40, 6, h), 0), braI=(me(20, 60, c), 14), cab=(me(-22, -26, c), 0)); s.cara(susto=.4, enfado=.6 * c); E.mano[0].hide_render = t >= b; quieto(E, t, 7.7, -.55, 30 + 10 * math.sin(t), cab=(me(6, -20, en(t, b + .35, b + .6)), me(0, 60, en(t, b + .45, b + .8)), 0)); E.corazon(t, 80)
    u = max(0, t - b); k = u / max(.4, d - b + .12); E.bola.location = Vector((me(8.9, 2.0, k), me(1.2, .4, k), me(2.0, .1, k) + 7.6 * k * (1 - k))) if u > 0 else (0, 0, -50); E.bola.rotation_euler = (0, -t * 11, t * 7); E.bola.scale = (1, 1, 1); q = en(t, b, b + .7); foco(E.k1, (9.6, 2.9, 3.6), (8.6, .6, 1.8), 110, HIE, 1.); foco(E.k3, (4.6, 3.2, 4.6), (1.4, .2, 0), 420, HIE, 1.5); foco(E.k2, (4., -2.8, 4.4), (7.2, -.4, 2.2), 260, FRIO, 1.6)
    E.mira((me(9.75, 9.65, q), me(2.6, 2.2, q), me(1.35, 1.7, q)), (me(8.4, 5.5, q), me(.5, -.35, q), me(1.75, 1.8, q)), me(21, 19, q), me(3, -3, q))


def p15(E): E.sala(('w',), CB + ('bola',))
def m15(E, t, d):
    """La bola revienta; el Warden se gira y viene a por ella."""
    a = .16; P = Vector((2., .4, 0)); E.bola.location = P + Vector((5, .4, 3.4)) * (a - t) if t < a else (0, 0, -50); E.nieve.s.o.location = P + Vector((0, 0, .06)); E.nieve.en(E.cam, t - a); u = t - a; E.ondas(P, u, 3, 2.6); on = t >= a + .45; E.activa(on); E.lampa(t, 1.1, 1.8 if on else 1.); E.viaja(tuple(P + Vector((0, 0, .2))), SEN, u / .42 if u > 0 else 0)
    g = en(t, a + .15, a + .42); r = a + .42; T = d - .42; k = max(0, min(1, (t - r) / (T - r))); w = E.w; w.en(me(7.7, 3.15, k), me(-.55, .4, min(1, k * 2)), 0, me(30, 180, g)); h = en(t, T - .22, T); z = en(t, T + .02, T + .14); corre(w, t * 17, float(t > r) * (1 - h))
    if h > 0: w.pose(braI=(me(20, 165, h) - 120 * z, 6), braD=(me(20, 165, h) - 120 * z, 6), antI=14, antD=14, tor=(me(10, -14, h) + 52 * z, 0), cab=(10 * z, 0), musI=(14, 4), musD=(-14, 4))
    elif t <= r: w.pose(cab=(-10 * g, 0), braI=(10, 10), braD=(10, 10))
    E.corazon(t, 130); sh = .05 * golpe(t, a, .2) + sum(golpe(t, r + (j + .5) * math.pi / 17, .1) for j in range(6)) * .05 * (t < T) + .22 * golpe(t, T + .10, .35); foco(E.k1, (.4, 2.6, 3.4), (3, .4, 1.), 130, HIE, 1.3); foco(E.k2, (6, -2.8, 4.4), (4, .2, 2.), 280, FRIO, 1.5); q = t / d; E.mira(Vector((me(-.1, -.5, q), me(1.3, 1.0, q), me(.45, .6, q))) + temblor(t, sh), (me(3.2, 3.2, q), .35, me(.75, 1.35, q)), 20, me(-6, 4, q))


def p16(E): E.sala(('s',), CB)
def m16(E, t, d):
    """La puerta se abre a su espalda y le baña la luz."""
    a = .16; on = t >= a; E.activa(on); E.lampa(t, .8, 2.2 if on else .8); s = E.s; k = en(t, a + .1, a + .4); b = en(t, d * .55, d + .3); s.en(me(9.35, 10.5, b), me(1.05, .5, en(t, d * .4, d * .8)), 0, 180); w = math.sin(t * 9) * (b > 0); s.pose(cab=(me(0, -4, k), 0), braI=(6, 4), braD=(6, 4), musI=16 * w, musD=-16 * w); s.cara(susto=me(1, .1, k), pena=1 - k, boca=0, parp=.2 * k); foco(E.k1, (7.2, 1.4, 2.), (9.4, .5, 1.4), 40, HIE, .8); foco(E.k3, (13., .5, 2.), (8.6, .5, 1.), 620 * on, CAL, 1.2)
    q = t / d; E.mira(Vector((me(6.4, 6.9, q), me(.1, .35, q), me(1.05, 1.2, q))) + temblor(t, .03 * golpe(t, a, .2)), (9.6, .5, 1.2), 22, me(3, 0, q))


def p17(E): E.sala(('s', 'w'), CB)
def m17(E, t, d):
    """Desde dentro: entra, la puerta se cierra y se deja caer contra ella."""
    c = d * .42; E.activa(t < c); E.lampa(t, 1., 1.3); s = E.s; k = su(t / c); w = math.sin(t * 10) * (1 - en(t, c - .15, c)); s.en(me(9.7, 11.35, k), .5, 0, 0); g = en(t, c + .1, c + .7); s.pose(musI=(me(26 * w, 82, g), 6), musD=(me(-26 * w, 82, g), 6), panI=-10 * g, panD=-10 * g, braI=(me(-20 * w, 14, g), 8), braD=(me(20 * w, 14, g), 8), tor=(me(4, -10, g), 0), cab=(me(0, -12, g), 0), alto=-9.4 * g); s.raiz.location.x -= .75 * g; s.cara(susto=.6 * (1 - g), parp=me(0, .9, en(t, c + .3, c + .7)), boca=.5 * g); quieto(E, t, 3.2, .4, 180); E.corazon(t, 70)
    foco(E.k1, (13.6, -1.2, 2.4), (11, .5, 1.), 60, TIB, 1.); q = t / d; E.mira(Vector((me(14.1, 13.5, q), me(.9, .7, q), me(1.45, 1.0, q))) + temblor(t, .06 * golpe(t, c, .25)), (10.6, .5, me(1.2, .72, su((t - c) / .7))), 22, me(-3, 0, q))


def p18(E): E.sala(('s',), CB); E.pan.hide_render = False
def m18(E, t, d):
    """Saca el pan y le da un bocado."""
    E.lampa(t, .8, 1.3); s = E.s; s.en(10.62, .5, 0, 0); a = de(E, 'p18', 17, True) - .55; k = en(t, a - .25, a); f = abs(math.sin((t - a) * 11)) * (t > a); s.pose(musI=(82, 6), musD=(82, 6), panI=-10, panD=-10, braI=(14, 8), braD=(me(50, 52, k) + 4 * f, me(-10, -30, k)), antD=(me(30, 72, k), 0), tor=(-8, 0), cab=(me(20, 2, k) + 6 * f, me(-10, 0, k)), alto=-9.4); s.cara(parp=me(.2, .55, k), boca=.8 * f + .5 * k * (t < a), pena=.2); E.pan.scale = (1 - .3 * en(t, a, d),) * 3; E.migas.s.o.location = (11.15, .45, 1.0); E.migas.en(E.cam, (t - a) % .55 if t > a else -1)
    foco(E.k1, (12.8, -.9, 1.9), (10.9, .5, .9), 40, TIB, .8); q = t / d; E.mira((me(12.9, 12.45, su(q)), me(.1, .35, q), me(.85, .95, q)), (10.8, .5, me(.72, .88, q)), 23, me(3, 0, q))


def p19(E): E.sala(('s', 'w'), CB); E.pan.hide_render = False; E.pan.scale = (.7,) * 3
def m19(E, t, d):
    """Mastica; el ruido llega al sensor; la puerta se abre detras y la cabeza del Warden asoma por encima de Steve."""
    a = de(E, 'p19', 18, True) - .12; on = t >= a; E.activa(on); E.lampa(t, 1., me(1.3, .7, en(t, a, a + .3))); s = E.s; s.en(10.66, .5, 0, 0); m = t < a - .2; f = abs(math.sin(t * 11)) * m; k = en(t, a + .30, a + .42); r = en(t, a, a + .16)
    s.pose(musI=(82, 6), musD=(82, 6), panI=-10, panD=-10, braI=(14, me(8, -9, r)), braD=(52 + 4 * f, -30), antD=(72 - 26 * k, 0), tor=(-8 - 9 * r * (1 - k), 0), cab=(2 + 6 * f + 4 * k, 0), alto=-9.4); s.cara(parp=.55 * (1 - r), boca=.8 * f, susto=r, pena=k, mira=0); E.migas.s.o.location = (11.15, .45, 1.0); E.migas.en(E.cam, t % .55 if m else -1); E.ondas((10.9, .5), t % .95 if m else 9, 3, 2.2, .05)
    b = en(t, a + .12, a + .70); quieto(E, t, me(5.2, 7.75, b), .5, 0, tor=(me(12, 74, b), 0), cab=(me(0, -62 + 5 * math.sin(t * 3), b), 0, 9 * math.sin(t * 2.6) * b), braI=(me(10, 78, b), 4), braD=(me(10, 78, b), 4), antI=10, antD=10); E.corazon(t, 90 + 60 * on); foco(E.k1, (12.6, -.8, 1.9), (10.9, .5, 1.), 40, TIB, .8); foco(E.k2, (11.6, 1.1, 2.7), (9.7, .5, 1.7), 90 * r, HIE, .5); foco(E.k4, (7.6, 2.2, 3.), (9., .5, 1.8), 200 * r, CIAN, .8)
    q = t / d; z = su((t - a - .15) / .8); E.mira(Vector((me(12.8, 12.9, z), me(.35, .5, z), me(.95, 1.62, z))) + temblor(t, .04 * golpe(t, a, .3) + .012 * on), (10.4, .5, me(.92, 1.30, z)), me(23, 22, z), me(3, -3, z))


PLANOS = {'p%02d' % (k + 1): (globals()['p%02d' % (k + 1)], globals()['m%02d' % (k + 1)]) for k in range(len(ENTRA))}
