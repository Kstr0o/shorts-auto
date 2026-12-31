# El perro que espera: se queda sentado donde moriste. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import cuesta
from cuesta import CASA, PRADO, FONDO
from comun import *
import comun

FRASES = ["You told your dog to stay.", "Then you died.", "And you woke up two thousand blocks away.", "He can't follow you. You told him to stay.", "So every night, you check the chat.", "Because if your dog dies, the game tells you.", "Forty nights. No message.",
          "You remember one thing. The sun was setting behind him.", "So you walk west.", "And there he is. Still looking down the hole you fell in.", "Because when you're gone, that place freezes.", "For you, it was forty nights.", "For him, it's still the moment"]
PAUSA = [.15, .35, .30, .35, .25, .45, .40, .30, .35, .40, .40, .30, 0]
BLOQUES = [(0, 2), (3, 4), (5, 6), (7, 8), (9, 10), (11, 12)]
ENTRA = [0, 1, 2, 3, (3, 1.35, 0), 4, 5, 6, 7, (7, 1.45, 0), 8, 9, (9, 1.15, 0), 10, 11, 12]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .05)
construir = cuesta.Cuesta

SOL, FRIO, CALIDO, CIELO = (255, 178, 96), (150, 178, 255), (255, 228, 200), (196, 206, 255); NOCHE = ('estrellas', 'luna', 'nubes')
XP, YP = -.42, 1.0                                                                # donde se sienta el perro, mirando al pozo
CAE = Vector((1.72, 1.0, -.62))                                                   # tus ojos en el instante en que empiezas a caer


def sentado(E, t=0., mira=38, lado=0., tuerce=0., cola=0., oreja=0.):
    """El perro en su sitio. mira: cuanto agacha la cabeza hacia el pozo."""
    p = E.p; p.en(XP, YP, 0, 0); p.pose(sienta=1, cab=(mira, lado, tuerce), cola=(0, cola), oreja=oreja); return p
def contraluz(E, f=1.):
    """El sol por detras del perro y algo de cielo por delante, para que se le vea la cara."""
    foco(E.k2, (XP - 2.6, YP + 1.3, 2.0), (XP, YP, .6), 170 * f, SOL, .8); foco(E.k3, (XP - 2.4, YP - 1.6, 1.8), (XP, YP, .6), 120 * f, SOL, .8); foco(E.k1, (2.6, YP - 1.2, 1.7), (XP, YP, .7), 34 * f, CIELO, 1.4)
TAPA = tuple('tapa%d' % k for k in range(4)); OJOS = Vector((1.62, 1.0, 1.60)); CEDE = .42       # tus ojos, de pie sobre la grava, y cuando cede
def _quieto(E, t, cam, mano, abre=0., w=0.):
    """Lo que comparten el primer plano y el ultimo: tus ojos, tu mano abierta delante y el, sentado, mirandote."""
    p = sentado(E, t, -16 + 58 * abre, 0, 10 * (1 - abre)); contraluz(E, .9); E.astro(E.solp, 180, 27); s = E.s; s.en(cam.x - .34, cam.y - .15 + .10 * abre, cam.z - 1.70, 180); s.pose(braD=(me(10, 58, mano) + 80 * w, me(4, -4, mano)), antD=(me(0, 62, mano) * (1 - w) + 12 * w, 0), braI=(me(8, 14, mano) + 128 * w, 6), antI=(14 * w, 0), cab=(0, 0))
    for o in s.raiz.children_recursive: o.hide_render = True                 # solo tus brazos
    for b in ('braD', 'braI')[:2 if w > .05 else 1]: [setattr(o, 'hide_render', False) for o in s.j[b].children_recursive]
    foco(E.k4, cam + Vector((-.1, .8, .7)), cam + Vector((-.8, .2, -.2)), 22, CALIDO, .7)


def p01(E): E.base('oro', PRADO + TAPA + ('nubes', 'solp'), ('s', 'p'))
def m01(E, t, d):
    """Desde tus ojos: le mandas quieto con la mano; la grava cede bajo tus pies, caes de espaldas y el se asoma."""
    u = max(0, t - CEDE); g = golpe(t, CEDE, .3); h = 5.5 * u * u + 3.5 * u ** 3; a = en(t, CEDE, CEDE + .35); cam = OJOS + Vector((-.10 * a, 0, -h)); _quieto(E, t, cam, 1, a, a); E.grava(-h - .22 * en(t, CEDE, CEDE + .08)); E.terrones(-h * .5 - .2 if u else -40, t * 1.5); E.motas(t, (0, 1, .6), 3); q = t / d
    E.mira(cam + temblor(t, .010 + .10 * g + .03 * a), (me(-.42, .10, a), 1.0, me(.72, .40, a)), me(21, 19, a), me(-3, 9, a))


def p02(E): E.base('oro', PRADO + ('nubes', 'solp'), ('p',))
def m02(E, t, d):
    """El fondo: la boca del pozo es un cuadrado de luz con su silueta. Encima, la pantalla de muerte (la pone el montaje)."""
    sentado(E, t, 58); contraluz(E, .9); E.astro(E.solp, 180, 27); g = golpe(t, 0, .25); cam = Vector((1.25, 1.0, FONDO + 1.35)); foco(E.k4, (1.0, 1.0, -7), (1.0, 1.0, -19), 60, SOL, 1.6); E.terrones(-15.5 - 2 * sal(t / .4), 1); E.mira(cam + temblor(t, .12 * g), (.92, 1.0, 0), me(38, 46, t / d), me(14, 24, sal(t / .5)))


CAMA = (-5.15, 3.5, .62)
def acostado(E, k):
    """En la cama con la cabeza hacia la pared; k: 0 tumbado, 1 sentado de golpe."""
    s = E.s; s.en(*CAMA); s.raiz.rotation_euler = (0, rad(-90), 0); s.pose(tor=(84 * k, 0), cab=(6 * k, 0), braI=(20 + 30 * k, 12), braD=(20 + 30 * k, 12), antI=(20 * k, 0), antD=(20 * k, 0)); return s


def p03(E): E.base('ocaso', CASA + ('nubes',), ('s',))
def m03(E, t, d):
    """Despiertas de un salto en la cama, muy lejos: la camara sale despedida hacia atras por la habitacion."""
    ambiente(E, 'ocaso', sol=(180, 13)); k = sal((t - .06) / .22); s = acostado(E, k); s.cara(susto=1 * k, boca=.5 * k, parp=1 - k); s.j['cab'].rotation_euler.z = rad(24 * math.sin(max(0, t - .5) * 4) * en(t, .5, .8)); E.dentro(t, .8); foco(E.k1, (-4.2, 1.6, 2.6), (-6.2, 3.5, 1.2), 46, CALIDO, .8); foco(E.k2, (-7.6, 1.2, 2.4), (-6.4, 3.4, 1.2), 40, SOL, .5)
    q = sal(t / d); E.mira((me(-4.7, -2.9, q), me(2.7, .7, q), me(1.45, 1.75, q)), (me(-6.3, -6.2, q), me(3.5, 3.35, q), me(1.15, 1.10, q)), me(26, 21, q), me(6, -2, q))


def p04(E): E.base('oro', PRADO + ('nubes', 'solp'), ('p',))
def m04(E, t, d):
    """El, solo, sentado al borde. La camara pasa sobre el pozo hacia su cara."""
    p = sentado(E, t, 34, 0, 0, 6 * math.sin(t * 5)); contraluz(E); E.astro(E.solp, 180, 10); E.motas(t, (0, 1, .4), 4); q = t / d; E.mira((me(6.2, 4.4, su(q)), me(.55, .9, q), me(1.5, 1.05, q)), (0, 1, me(.55, .60, q)), me(30, 33, q), me(-3, 0, q))


def p05(E): E.base('oro', PRADO + ('nubes', 'solp'), ('p',))
def m05(E, t, d):
    """Muy cerca: levanta la cabeza, te busca, la ladea y vuelve a mirar abajo."""
    a = en(t, .10, .40) - en(t, d - .45, d - .10); p = sentado(E, t, me(34, -4, a), 16 * a * math.sin(t * 2.2 + .6), 20 * en(t, .45, .70) * a, 10 * math.sin(t * 7), 0); E.cierra(parpadeo(t, .42, d * .72)); contraluz(E, .9); E.astro(E.solp, 180, 14); E.motas(t, (0, 1, .4), 3); q = t / d; E.mira((me(1.55, 1.30, q), me(.72, .92, q), me(.78, .86, q)), (0, 1.0, me(.76, .80, q)), me(24, 27, q), me(4, -3, q))


def p06(E): E.base('dentro', CASA + NOCHE, ('s',))
def m06(E, t, d):
    """De noche, en la cama, sin dormir. La luz del chat en la cara."""
    s = acostado(E, .92); s.pose(tor=(78, 0), cab=(6, 0), braI=(10, 8), braD=(10, 8), antI=(16, 0), antD=(16, 0)); r = math.sin(t * 1.4); s.j['cab'].rotation_euler.z = rad(5 * r); s.cara(susto=.25, pena=.7, parp=parpadeo(t, .5, 1.5)); foco(E.k1, (-5.35, 2.9, 1.0), (-6.2, 3.5, 1.45), 9 + .8 * math.sin(t * 9), (176, 214, 255), .5); foco(E.k2, (-3.6, 1.2, 3.0), (-6.3, 3.4, 1.0), 26, FRIO, .8); foco(E.k3, (-7.3, 2.0, 2.6), (-6.3, 3.5, 1.3), 24, FRIO, .5); q = t / d; E.mira((me(-4.55, -4.9, q), me(2.55, 2.85, q), me(1.35, 1.40, q)), (-6.2, me(3.48, 3.66, q), me(1.22, 1.36, q)), me(24, 26, q), me(3, -1, q)); E.astro(E.luna, 180, 30)


def p07(E): E.base('noche', PRADO + NOCHE, ('p',))
def m07(E, t, d):
    """De noche, el borde se desmorona bajo sus patas y casi se cae. (Es lo que te imaginas; el mensaje lo pone el montaje.)"""
    a = .30; k = en(t, a, a + .62); v = en(t, a + .85, a + 1.35); r = math.sin(t * 9); p = sentado(E, t, me(38, 56, k) - 14 * v + 3 * r * (1 - k), 5 * r * (1 - k), (3 + 11 * k * (1 - v)) * math.sin(t * 10), 14 * r + 30 * k); p.raiz.location.x += .15 * k - .07 * v + .012 * math.sin(t * 38) * k * (1 - v); p.raiz.rotation_euler.y = rad(16 * k * (1 - .6 * v)); u = max(0, t - .16); E.terrones(-.62 - 2.6 * u * u, u * 1.6)
    foco(E.k1, (3.0, -1.4, 2.6), (0, 1, .5), 90, CIELO, 1.); foco(E.k2, (-2.6, 2.8, 2.6), (0, 1, .5), 210, FRIO, .8); foco(E.k3, (-2.0, -1.8, 2.2), (0, 1, .5), 120, FRIO, .8); q = t / d; g = k * (1 - v); E.mira(Vector((me(3.3, 2.5, q), me(-1.2, -.6, q), me(1.35, 1.2, q))) + temblor(t, .014 * g), (me(.3, .2, q), 1, me(.35, .32, q)), me(25, 28, q), me(-5, 3, q)); E.astro(E.luna, 160, 26)


def p08(E): E.base('noche', CASA + NOCHE + ('solp',), ('s',))
def m08(E, t, d):
    """Cuarenta noches en segundo y medio: el sol y la luna pasan por encima de la casa y tu no te mueves del escalon."""
    n = 7; u = sal(t / d * 1.02) * n if d else 0; f = u % 1; dia = f < .5; s = E.s; s.en(1.05, .5, -.42, 0); s.pose(musI=(86, 8), musD=(86, 8), panI=-70, panD=-70, braI=(44, 8), braD=(44, 8), antI=(50, 0), antD=(50, 0), tor=(10, 0), cab=(12, 14 * math.sin(int(u) * 2.1))); s.cara(pena=.8, susto=.1)
    k = math.sin(math.pi * (f * 2 % 1)); ambiente(E, 'noche' if not dia else 'oro', 'noche' if not dia else 'dia', k if dia else 0, sol=(180 if dia else 160, 12 + 50 * k)); alt = -14 + 78 * (1 - (f * 2 % 1)); E.astro(E.solp if dia else E.luna, 168, alt); E.fuera(1 if not dia else .2)
    foco(E.k1, (4.0, -1.6, 2.6), (1, .5, 1), 330, CALIDO if dia else CIELO, 1.2); q = t / d; E.mira((me(7.4, 5.4, su(q)), me(-2.2, -1.2, q), me(1.7, 1.3, q)), (0, me(.3, .5, q), me(2.7, 1.7, q)), me(17, 20, q), me(-3, 1, q))


def p09(E): E.base('oro', CASA + ('nubes',), ('s',))
def m09(E, t, d):
    """La luz de la tarde te cruza la cara y caes en la cuenta."""
    s = E.s; k = en(t, .25, .75); s.en(-5.35, .45, 0, 180); s.pose(cab=(me(16, -4, k), me(-24, 0, k)), tor=(4, 0), braI=(6, 5), braD=(6, 5)); s.cara(susto=.7 * k, pena=.6 * (1 - k), boca=.25 * k, parp=parpadeo(t, .28)); E.dentro(t, .25); foco(E.k1, (-6.7, -.55, 2.3), (-5.35, .45, 1.6), 6 + 40 * k, SOL, .4); foco(E.k2, (-3.9, 1.9, 2.7), (-5.3, .45, 1.6), 30, FRIO, .8); q = t / d; E.mira((me(-6.8, -6.72, q), me(.12, .36, q), me(1.52, 1.60, q)), (-5.35, me(.44, .45, q), me(1.56, 1.62, q)), me(20, 23, q), me(-4, 2, q))


def p10(E): E.base('oro', PRADO + ('nubes', 'solp'), ('p',))
def m10(E, t, d):
    """El recuerdo: el perro, a contraluz, dentro del sol."""
    sentado(E, t, -2, 0, 16 * math.sin(t * 2.4), 14 * math.sin(t * 6)); ambiente(E, 'oro', sol=(180, 6)); foco(E.k2, (XP - 2.6, YP + 1.3, 1.6), (XP, YP, .6), 260, SOL, .8); foco(E.k3, (XP - 2.4, YP - 1.6, 1.6), (XP, YP, .6), 200, SOL, .8); foco(E.k1, (3.5, 1, 1.3), (XP, YP, .6), 12, CALIDO, 1.); E.motas(t, (0, 1, .1), 4); q = t / d; E.mira((me(6.4, 5.4, q), 1.05, .34), (0, 1.0, me(.70, .66, q)), me(52, 54, q), me(-2, 1, q)); E.astro(E.solp, 180, 6.6)


def camina(E, x, y, f, k=1., **p): E.s.en(x, y, .03 * abs(math.sin(f)), 180); anda(E.s, f, k, **p)


def p11(E): E.base('oro', PRADO + ('nubes', 'solp'), ('s',))
def m11(E, t, d):
    """Andas hacia el sol."""
    x = 30 - 4.6 * t; camina(E, x, 1.0, t * 11, 1.); ambiente(E, 'oro', sol=(180, 9)); foco(E.k2, (x - 2.6, 2.6, 2.8), (x, 1, 1.2), 260, SOL, 1.); foco(E.k3, (x - 2.6, -.8, 2.8), (x, 1, 1.2), 200, SOL, 1.); foco(E.k1, (x + 3.5, -.6, 2.4), (x, 1, 1.1), 50, CIELO, 1.4); E.motas(t, (x - 1, 1, .2), 4); q = t / d; E.mira(Vector((x + me(3.2, 4.4, q), me(1.75, 1.85, q), me(.55, .95, q))) + temblor(t, .015), (x, me(1.62, 1.75, q), me(1.35, 1.45, q)), me(22, 25, q), me(-3, 1, q)); E.astro(E.solp, 180, 11)


def p12(E): E.base('oro', PRADO + ('nubes', 'solp'), ('s', 'p'))
def m12(E, t, d):
    """Te paras en seco: al fondo, contra el sol, hay algo sentado."""
    k = sal(t / .45); x = me(10.2, 9.0, k); camina(E, x, 1.75, 11 * .45 * k, 1 - k, cab=(-2 * k, 0)); sentado(E, 0, 38); ambiente(E, 'oro', sol=(180, 9)); foco(E.k2, (XP - 2.2, YP + .9, 1.8), (XP, YP, .5), 240, SOL, .8); foco(E.k1, (x + 2.4, 3.6, 2.8), (x, 1.75, 1.4), 70, CIELO, 1.2); foco(E.k3, (x - 2.2, 3.2, 2.8), (x, 1.75, 1.4), 170, SOL, 1.); E.motas(t, (5, 1, .2), 5); q = su(t / d); E.mira((me(12.2, 7.6, q), me(1.0, .9, q), me(1.55, 1.15, q)), (0, 1.0, me(.95, .60, q)), me(38, 60, q), me(-2, 1, q)); E.astro(E.solp, 180, 9)


def p13(E): E.base('oro', PRADO + ('nubes', 'solp'), ('p',))
def m13(E, t, d):
    """Por encima de su cabeza: el pozo, negro, y tus cosas todavia en el fondo."""
    sentado(E, 0, 44); contraluz(E, .8); foco(E.k4, (1.0, 1.0, -9), (1.0, 1.0, FONDO), 80, CALIDO, 1.); bombilla(E.b1, (1.0, 1.0, -6.), 20, SOL); bombilla(E.b2, (1.0, 1.0, FONDO + 3.2), 15, (255, 214, 160)); q = su(t / d); E.mira((me(-.75, .62, su(q * 1.5)), me(2.0, 1.3, q), me(1.85, 1.7, q)), (me(.75, 1.0, q), me(.85, 1.0, q), me(-.6, FONDO, q ** .6)), me(22, 62, q ** 2), me(10, -4, q)); E.astro(E.solp, 180, 10)


def p14(E): E.base('oro', PRADO + ('nubes', 'solp'), ('p',))
def m14(E, t, d):
    """Todo parado: los terrones siguen colgados en el aire, como cuando te caiste. La camara da la vuelta despacio."""
    sentado(E, 0, 44, 0, 12); E.terrones(.42); contraluz(E, .9); E.motas(0, (.4, 1, -.1), 3); q = su(t / d); a = rad(me(-68, 24, q)); r = me(3.3, 2.7, q); E.mira((.55 + r * math.cos(a), 1 + r * math.sin(a), me(.55, .95, q)), (me(.35, .2, q), 1.0, .62), me(24, 26, q), me(5, -3, q)); E.astro(E.solp, 180, 10)


def p15(E): E.base('oro', PRADO + ('nubes', 'solp'), ('s', 'p'))
def m15(E, t, d):
    """Te agachas a su lado y alargas la mano. El sigue sin moverse."""
    s = E.s; k = en(t, .05, .55); b = en(t, .45, d * .85); s.en(-.55, me(-.75, -.50, k), me(0, -.46, k), 90); s.pose(musI=(86 * k, 6), musD=(16 * k, 6), panI=-86 * k, panD=-86 * k, tor=(16 * k, 0), cab=(me(8, 2, k), 0), braD=(me(6, 66, b), 4), antD=(12 * b, 0), braI=(14, 6)); s.cara(pena=.9, susto=.2, parp=parpadeo(t, .7)); sentado(E, 0, 44, 0, 12); E.terrones(.42); E.motas(0, (.4, 1, -.1), 3); contraluz(E, .9); foco(E.k4, (2.2, -1.6, 1.8), (-.5, -.5, 1.0), 40, CALIDO, .8); q = t / d; E.mira((me(3.5, 2.9, q), me(-.1, .15, q), me(1.0, .92, q)), (-.45, me(.28, .36, q), me(.80, .74, q)), me(20, 21.5, q), me(-2, 1, q)); E.astro(E.solp, 178, 9)


def p16(E): E.base('oro', PRADO + TAPA + ('nubes', 'solp'), ('s', 'p'))
def m16(E, t, d):
    """El instante vuelve atras: la grava sube a su sitio, te levantas y tu mano le dice quieto. Acaba justo como empieza el video."""
    q = su(t / d); f = en(t, d * .30, d - .10); cam = Vector((3.0, 1.05, .95)).lerp(OJOS, f); _quieto(E, 0, cam, en(t, d * .45, d - .08), 1 - f); E.grava(-9 * (1 - f) ** 2); E.terrones(-.2 - 2.2 * (1 - f) if f < .97 else -40, 0); E.motas(0, (0, 1, .6), 3)
    E.mira(cam + temblor(t, .010 * f), (me(.05, -.42, f), 1.0, me(.72, .72, f)), me(30, 21, q), me(2, -3, q))


PLANOS = {'p%02d' % (k + 1): (globals()['p%02d' % (k + 1)], globals()['m%02d' % (k + 1)]) for k in range(len(ENTRA))}
