# El enderman: no dejes de mirarlo. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, os, json, numpy as np
from mathutils import Vector
import tierra
from comun import *
import comun

FRASES = ["Don't blink.", "Every time you do, he's closer.", "And your door is ten blocks behind you.", "So you walk backwards.", "And something hisses.", "You can't turn around.", "A creeper takes a second and a half to blow.",
          "So you let it.", "The blast throws you through your own door.", "You shut it.", "Endermen can't open doors.", "But they can pick up dirt.", "And your house is made of dirt.", "So whatever you do,"]
PAUSA = [.18, .22, .22, .22, .25, .22, .20, .30, .35, .22, .55, .30, .35, 0]
BLOQUES = [(0, 2), (3, 5), (6, 8), (9, 10), (11, 13)]
ENTRA = [0, 1, 2, 3, 4, 5, 6, 7, (7, .10), (8, 1.05, 0), 9, 10, 11, 12, 13]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
_v = lambda n: os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voz', n)
cortes = lambda T: json.load(open(_v('guion.json')))['planos'] if os.path.exists(_v('gancho.json')) else comun.cortes(T, ENTRA, .05)      # los planos de siempre conservan su duracion exacta
construir = tierra.Prado

SOL, FRIO, CALIDO, MORADO = (255, 196, 130), (150, 176, 255), (255, 226, 196), (196, 90, 255); OCASO = 'ocaso'
de = lambda E, p, k, fin=False: E.T[k][1 if fin else 0] - E.ini[p]
def abalanza(e, k, w=0., boca=1.):
    """Se te echa encima: k = 0 corriendo encorvado, 1 agachado con la cara a la altura de la tuya. Los brazos pasan por los lados de la camara."""
    z = 30 * math.sin(w); e.pose(alto=me(-5, -11, k), tor=(me(34, 44, k), 0), cab=(me(-24, -36, k), 0), braI=(me(108, 122, k) - z * .2, me(12, 7, k)), braD=(me(108, 122, k) + z * .2, me(12, 7, k)), antI=(me(26, 10, k), 0), antD=(me(26, 10, k), 0), musI=(me(30, 58, k) + z, 6), musD=(me(30, 34, k) - z, 6), panI=me(-46, -96, k), panD=me(-46, -80, k)); e.cara(boca=boca, luz=5)
def quieto(e, k=1.): e.pose(tor=(14 * k, 0), cab=(6 * k, 0), braI=(24 * k, 5), braD=(24 * k, 5), antI=(20 * k, 0), antD=(20 * k, 0)); e.cara(boca=1, luz=5)
def lleva(E, k, *p, boca=0.): e = E.e[k]; E.lleva[k].hide_render = not p; e.pose(tor=(3, 0), braI=(46, -2), braD=(46, -2), antI=(16, 0), antD=(16, 0), cab=(p[0] if p else (0, 0))); e.cara(boca=boca, luz=6)
def contraluz(E, x, y, f=1.):
    """El borde dorado del sol en algo negro y un poco de luz fria por delante para que se le vea la cara."""
    foco(E.k1, (x - 2.6, y - 1.8, 3.4), (x, y, 2.2), 60 * f, (226, 214, 255), 1.4); foco(E.k2, (x + 1.8, y + 2.4, 3.8), (x, y, 2.), 420 * f, SOL, 1.2); foco(E.k3, (x + 1.8, y - 2.4, 3.6), (x, y, 2.), 420 * f, SOL, 1.2)


XS = 10.; YS = .5                                                                 # donde estas tu; la puerta queda en x = 0
def _uno(E, t):
    """El arranque, que comparten el primer plano y el ultimo: viene corriendo y se clava a un palmo."""
    e = E.e[0]; k = sal(t / .42); x = XS + me(2.75, 1.42, k); E.tiembla(e, t, x, YS, 180, .012 + .03 * golpe(t, .42, .3) if t > .42 else 0); abalanza(e, k, (1 - k) * 4); return e, x


PARP = ((.30, .74), (.34, .96))                                                # parpadeos de cada uno de los dos primeros planos; estilo.py cierra los parpados a la vez
LEJOS = ((8.2, 5.4, 3.4), (3.4, 2.3, 1.62))                                     # a cuanto esta el, antes y despues de cada parpadeo


def _acecha(E, t, d, n):
    """Tus ojos y el: quieto mientras lo miras; con cada parpadeo, mas cerca y con la boca mas abierta."""
    e = E.e[0]; k = sum(t >= b for b in PARP[n]); L = LEJOS[n][k]; x = XS + L; u = min([t - b for b in PARP[n] if t >= b] or [t + .2]); g = golpe(u, 0, .25); E.tiembla(e, t, x, YS, 180, .012 + .02 * g); c = en(3.6 - L, 0, 2.2)
    if c > 0: abalanza(e, 1, 0, .4 + .6 * c)
    else: e.pose(tor=(8 + 4 * k, 0), cab=(4, 0, (10, -12, 8)[k]), braI=(20 + 26 * k, 8), braD=(14 + 34 * k, 8), antI=(24, 0), antD=(24, 0)); e.cara(boca=.5 * k, luz=6)
    E.lumbre(t); E.motas(t, (XS + 2.5, YS, 0)); contraluz(E, x, YS); q = t / d; E.mira(Vector((XS, YS, 1.62)) + temblor(t, .014 + .05 * g), (x, YS, me(1.45, 1.90, c) + .10 * (1 - c)), me(30, 20, en(LEJOS[0][0] - L, 0, 6.5)) + 3 * q, me(-4, 4, q) * (1 if n == 0 else -1))


def p01(E): E.plano(OCASO, ('e0',))
def m01(E, t, d): _acecha(E, t, d, 0)


def p02(E): E.plano(OCASO, ('e0',))
def m02(E, t, d): _acecha(E, t, d, 1)


def p03(E): E.plano(OCASO, ('e0', 's'))
def m03(E, t, d):
    """Por encima del hombro del enderman: tu cara y, muy lejos detras, la puerta con luz."""
    s, e = E.s, E.e[0]; s.en(XS, YS, 0, 0); s.pose(cab=(-16, 0), braI=(16, 8), braD=(16, 8), tor=(-6, 0)); s.cara(susto=1, boca=.5); E.tiembla(e, t, XS + 1.35, YS, 180, .02); abalanza(e, 1); E.lumbre(t, 1.6); E.motas(t, (XS + 1.35, YS, 0))
    foco(E.k1, (XS + 2.6, YS - 2.0, 2.6), (XS, YS, 1.5), 60, SOL, 1.); foco(E.k2, (XS + .2, YS + 2.4, 3.6), (XS + 1.4, YS, 2.3), 160, (255, 214, 170), .8); q = su(t / d); E.mira(Vector((me(XS + 3.2, XS + 2.7, q), me(YS - 1.75, YS - .75, q), me(1.75, 2.75, q))), (me(XS, 0, q * .9), YS, me(1.72, 1.05, q)), me(24, 34, q), me(-3, 2, q))


def p04(E): E.plano(OCASO, ('e0', 's'))
def m04(E, t, d):
    """Desde detras de ti: andas de espaldas sin soltarle la mirada, y el se queda clavado y cada vez mas lejos."""
    s, e = E.s, E.e[0]; x = XS - .4 - 2.7 * t; s.en(x, YS, .03 * abs(math.sin(t * 8.5)), 0); w = math.sin(t * 8.5); s.pose(musI=32 * w, musD=-32 * w, panI=-18 * max(0, -w), panD=-18 * max(0, w), braI=(26 - 12 * w, 14), braD=(26 + 12 * w, 14), tor=(-6, 0), cab=(-6, 0)); s.cara(susto=.8, boca=.2); E.tiembla(e, t, XS + 1.35, YS, 180, .02); quieto(e, me(1.8, 1, t / d)); E.lumbre(t); E.motas(t, (XS + 1.35, YS, 0))
    foco(E.k1, (x - 2.2, YS - 2.0, 3.0), (x, YS, 1.3), 90, CALIDO, 1.2); foco(E.k2, (XS + 2.8, YS + 2.4, 3.8), (XS + 1.35, YS, 2.), 380, SOL, 1.2); foco(E.k3, (XS - .6, YS - 3., 3.4), (XS + 1.35, YS, 2.2), 140, (200, 196, 255), 1.4); q = t / d; E.mira(Vector((x - me(2.5, 2.9, q), YS + me(-1.0, -.7, q), me(1.25, 1.45, q))) + temblor(t, .015), (XS + 1.35, YS + me(-.1, .1, q), me(1.95, 1.75, q)), me(24, 30, q), me(-3, 3, q))


XC = 5.0                                                                        # donde te paras
def p05(E): E.plano(OCASO, ('s', 'c'))
def m05(E, t, d):
    """Tu cara; por el borde entra algo verde. Solo mueves los ojos."""
    s, c = E.s, E.c; k = en(t, .12, .55); s.en(XC, YS, 0, 0); s.pose(cab=(-6, 0), tor=(-4, 0), braI=(18, 10), braD=(18, 10)); s.cara(susto=.8 + .2 * k, boca=.25 * k, mira=.95 * en(t, .45, .62)); c.en(XC - .12, YS + me(1.9, .92, k), 0, me(-90, -76, k)); c.anda(t * 9, 1 - k); c.cara(enfado=1)
    E.lumbre(t); foco(E.k1, (XC + 2.4, YS - 1.8, 2.4), (XC, YS, 1.6), 62, CALIDO, .9); foco(E.k2, (XC - 1.4, YS + 1.8, 2.8), (XC, YS, 1.7), 90, SOL, .8); foco(E.k3, (XC + 1.6, YS + 2.6, 2.6), (XC + .9, YS + 1., 1.3), 60, (214, 255, 200), .8); q = t / d; E.mira((XC + me(2.5, 2.3, q), YS + me(-.10, .05, q), 1.66), (XC, YS + me(.06, .40, su(q * 1.6)), me(1.54, 1.50, q)), me(23, 24, q), me(4, -1, q))


def p06(E): E.plano(OCASO, ('s', 'c'))
def m06(E, t, d):
    """Muy cerca de tus ojos: tiemblan, y detras del hombro parpadea el creeper."""
    s, c = E.s, E.c; s.en(XC, YS, 0, 0); r = math.sin(t * 34) * .10; s.pose(cab=(-3, 2 * math.sin(t * 5)), tor=(-4, 0)); s.cara(susto=1, boca=.3, mira=.0 + r + .9 * en(t, d * .35, d * .45) - .9 * en(t, d * .62, d * .72), pena=.4); c.en(XC - 1.0, YS + .80, 0, -34); c.pose(cab=(0, 0)); c.cara(enfado=1); f = math.sin(t * 22) > 0; tierra.tinte(c, (255, 255, 255), .55 if f else 0)
    E.lumbre(t); foco(E.k1, (XC + 1.6, YS - 1.3, 2.2), (XC, YS, 1.7), 30, CALIDO, .7); foco(E.k2, (XC - 1.2, YS - 1.6, 2.6), (XC, YS, 1.7), 60, SOL, .7); foco(E.k3, (XC + .6, YS + 2.2, 2.4), (XC - 1., YS + .8, 1.3), 60, (214, 255, 200), .8); q = t / d; E.mira(Vector((XC + me(1.55, 1.3, q), YS + .12, 1.70)) + temblor(t, .008), (XC, YS + me(.24, .20, q), 1.64), me(24, 28, q), me(-3, 0, q))


def p07(E): E.plano(OCASO, ('e0', 'c'))
def m07(E, t, d):
    """Lo que ves tu: el creeper se hincha entre los dos y, detras, el otro no se mueve."""
    c, e = E.c, E.e[0]; k = sal(t / .35); u = t / d; c.en(XC + 1.9, YS + me(1.0, -.02, k), 0, 180); f = math.sin(t * 24 * (1 + .5 * u)) > 0 and t > .35; tierra.tinte(c, (255, 255, 255), .72 if f else 0); z = 1 + .24 * u ** 2 + .02 * math.sin(t * 60); c.raiz.scale = (z * (1 + .1 * u), z * (1 + .1 * u), z); c.anda(t * 11, 1 - k); c.cara(enfado=1); E.tiembla(e, t, XC + 5.2, YS, 180, .02); quieto(e); E.lumbre(t); E.motas(t, (XC + 5.2, YS, 0))
    contraluz(E, XC + 5.2, YS, .9); foco(E.k4, (XC - .6, YS - 1.8, 2.6), (XC + 1.9, YS, 1.), 90, CALIDO, 1.); E.b4.location = (XC + 1., YS, 1.4); E.b4.data.energy = 90 * f * u; E.mira(Vector((XC + me(-.6, -.25, su(u)), YS, me(1.46, 1.40, u))) + temblor(t, .035 * u), (XC + 1.9, YS, me(1.52, 1.66, u)), me(24, 22, u), me(3, -3, u))


def p08(E): E.plano(OCASO, ('s', 'c'))
def m08(E, t, d):
    """Sonries. La puerta esta justo detras."""
    s, c = E.s, E.c; s.en(XC, YS, 0, 0); k = en(t, .12, .30); s.pose(cab=(-4, 0), tor=(-5 * k, 0), braI=(10 + 14 * k, 8 + 56 * k), braD=(10 + 14 * k, 8 + 56 * k)); s.cara(enfado=.7 * k, susto=.3 * (1 - k)); E.sonrie(t > .16); c.en(XC + 1.9, YS, 0, 180); f = math.sin(t * 40) > 0; tierra.tinte(c, (255, 255, 255), .75 if f else 0); c.raiz.scale = (1.35, 1.35, 1.24); c.cara(enfado=1)
    E.lumbre(t, 1.7); foco(E.k1, (XC + 1.8, YS - 2.0, 2.7), (XC, YS, 1.6), 70, CALIDO, .9); foco(E.k2, (XC - 1.6, YS + 2., 3.), (XC, YS, 1.6), 100, SOL, .9); E.b4.location = (XC + 1.1, YS, 1.3); E.b4.data.energy = 60 * f; q = t / d; E.mira(Vector((XC + me(3.3, 3.0, q), YS + me(-.35, -.1, q), me(2.72, 2.70, q))) + temblor(t, .02 * q), (XC, YS, me(1.72, 1.70, q)), me(23, 25, su(q)), me(3, 0, q))


def p09(E): E.plano(OCASO, ('s', 'c', 'e0'))
def m09(E, t, d):
    """La explosion, de lado: sales disparado hacia la puerta. A camara lenta."""
    s = E.s; b = .05; u = max(0, t - b); E.c.ver(t < b); E.c.en(XC + 1.9, YS, 0, 180); E.c.raiz.scale = (1.4, 1.4, 1.3); tierra.tinte(E.c, (255, 255, 255), .9); g = E.estalla(u if t >= b else -1, (XC + 1.7, YS, 0)); x = XC - 4.6 * (1 - math.exp(-u * 1.05)); z = 1.9 * u - 1.3 * u * u; s.en(x, YS, max(0, z), 0); s.raiz.rotation_euler = (0, rad(-62 * sal(u / .5)), 0); w = math.sin(t * 7)
    s.pose(braI=(70 + 14 * w, 40), braD=(70 - 14 * w, 40), musI=(40 + 10 * w, 8), musD=(24 - 10 * w, 8), panI=-20, panD=-30, cab=(20, 0)); s.cara(susto=.6, boca=.7); e = E.e[0]; E.tiembla(e, t, XC + 5.2, YS, 180, .02); quieto(e); E.lumbre(t); E.abre(0); foco(E.k1, (x + .8, YS - 3.6, 3.0), (x, YS, 1.4), 150, CALIDO, 1.4); foco(E.k3, (XC + 4., YS - 3., 3.4), (XC + 5.2, YS, 2.2), 120, (200, 196, 255), 1.4)
    q = t / d; r = su(q * 2); E.salta.ojo = None; E.mira(Vector((me(XC + .9, x + 1.0, r), YS - me(6.2, 5.6, q), me(1.3, 1.5, q))) + temblor(t, .35 * g), (me(XC + .8, x + .35, r), YS, me(1.6, 1.5, q)), me(20, 22, q), me(-4, 3, q))


def p10(E): E.plano(OCASO, ('s',))
def m10(E, t, d):
    """Desde dentro: la puerta revienta hacia ti y entras volando entre el humo."""
    s = E.s; b = .06; u = max(0, t - b); k = sal(u / .22); E.abre(118 * k + 6 * math.sin(u * 18) * math.exp(-u * 5) if t > b else 0); x = me(1.5, -2.9, sal(t / .80)); z = .55 * max(0, 1 - (t / .5) ** 2) + .16 * abs(math.sin(max(0, t - .5) * 9)) * math.exp(-max(0, t - .5) * 6); f = en(t, .5, .9); s.en(x, YS, z + .10 * f, 0); s.raiz.rotation_euler = (0, rad(me(-58, -84, f)), 0); w = math.sin(t * 12) * (1 - f)
    s.pose(braI=(60 + 90 * f, 30 + 14 * w), braD=(50 + 110 * f, 34 - 14 * w), musI=(40 - 30 * f, 10), musD=(26 - 10 * f, 12), panI=-24, panD=-30, cab=(30, 0)); s.cara(susto=.8, boca=.7); E.nube.s.o.location = (3.4, YS, 0); E.nube.en(E.cam, t + .25); E.lumbre(t, 1.5); E.tierra[1].c.o.location = (-.3, YS, 1.2); E.tierra[1].en(t - b)
    foco(E.k1, (-4.6, YS - 1.8, 2.8), (-2.2, YS, .5), 90, CALIDO, .8); foco(E.k2, (3.4, YS, 3.0), (-2.4, YS, .5), 900, (255, 186, 120), 1.); g = golpe(t, b, .3); q = t / d; E.mira(Vector((me(-5.8, -5.6, q), me(1.35, 1.1, q), me(1.55, 1.75, q))) + temblor(t, .10 * g), (me(-.4, -2.2, su(q)), YS, me(1.05, .55, su(q))), me(19, 20, q), me(5, -2, q))


def p11(E): E.plano(OCASO, ('s', 'e0'), k=.12)
def m11(E, t, d):
    """El viene corriendo; cierras de un portazo en su cara."""
    s, e = E.s, E.e[0]; b = d * .60; k = en(t, b - .16, b); s.en(-1.45, me(-.30, .10, k), 0, me(30, 10, k)); s.pose(braI=(me(60, 94, k), me(4, 2, k)), braD=(me(70, 94, k), me(4, 6, k)), tor=(me(6, 18, k), 0), cab=(me(-8, -16, k), me(10, 0, k)), musI=(20, 4), musD=(-24, 4)); s.cara(susto=.9, boca=.6 * (1 - k)); E.abre(me(100, 0, k * k)); x = me(4.0, .95, t / b); e.en(x, YS + .1, 0, 180); e.ver(t < b + .02); E.lleva[0].hide_render = True; abalanza(e, .2, t * 16); E.lumbre(t, 1.5)
    contraluz(E, x, YS, .8); foco(E.k4, (-3.6, 2.0, 2.7), (-1.4, .2, 1.3), 90, CALIDO, .8); g = golpe(t, b, .3); q = t / d; E.mira(Vector((me(-5.3, -4.8, q), me(1.0, .95, q), me(1.62, 1.66, q))) + temblor(t, .09 * g), (-.5, me(.22, .20, q), me(1.40, 1.34, q)), me(24, 25, q), me(-4, 2, q))


def p12(E): E.plano(OCASO, ('e0',), k=.25)
def m12(E, t, d):
    """Por fuera, pegados a la pared: empuja la puerta con la mano y nada. Gira la cabeza muy despacio y mira la pared."""
    e = E.e[0]; a = d * .42; k = en(t, a, a + .55); g = golpe(t, .12, .25) + golpe(t, .50, .25); e.en(1.35, .5, 0, 176); e.pose(tor=(10 + 3 * g, me(0, 8, k)), cab=(me(16, 6, k), me(6, 62, k), me(0, 14, k)), braD=(me(64, 40, k) + 8 * g, 2), antD=(8, 0), braI=(8, 4), antI=(6, 0)); e.cara(luz=6); E.lumbre(t, 1.4); E.motas(t, (1.35, .5, 0))
    foco(E.k1, (.9, -2.4, 3.6), (1.3, .5, 2.4), 70, (214, 206, 255), .8); foco(E.k2, (3.6, 2.4, 3.6), (1.3, .5, 2.2), 420, SOL, 1.); foco(E.k3, (4., -1., 2.4), (0, .5, 1.2), 50, CALIDO, 1.4); q = t / d; E.mira((me(.95, .80, q), me(-3.1, -2.45, q), me(1.45, 1.95, q)), (me(1.0, 1.05, q), .5, me(1.85, 2.25, q)), me(22, 26, q), me(-3, 3, q))


def p13(E): E.plano(OCASO, ('e1',), k=.32)
def m13(E, t, d):
    """Desde dentro: un bloque de la pared se va hacia fuera, y en el hueco estan sus ojos."""
    a = d * .34; u = max(0, t - a); k = su(u / .30); o = E.quita[3]; o.location = Vector((-.5, -.5, 2.5)) + Vector((1.15 * k, -.05 * k, -.5 * en(u, .25, .55))); o.scale = (1 - .28 * k,) * 3; o.rotation_euler = (0, .25 * k, .3 * k); e = E.e[1]; z = en(u, .34, .60); e.en(me(1.9, .62, z), -.5, 0, 180); e.pose(tor=(6, 0), cab=(me(0, 4, z), 0, 12 * en(u, .62, .95)), braI=(60, -2), braD=(60, -2)); e.cara(luz=7); E.tierra[0].c.o.location = (-.95, -.5, 2.4); E.tierra[0].en(t - a)
    E.lumbre(t, 1.2); foco(E.k1, (3.4, -.7, 3.6), (-2.6, -.4, 1.), 420 * k, SOL, .8); foco(E.k2, (-.3, -.5, 3.0), (.7, -.5, 2.5), 6 * z, (220, 210, 255), .4); foco(E.k3, (-3.4, 1.4, 2.6), (-1, -.5, 2.2), 45, CALIDO, .8); g = golpe(t, a, .3); q = t / d; E.mira(Vector((me(-4.1, -3.2, su(q)), me(.45, -.05, q), me(1.45, 1.75, q))) + temblor(t, .03 * g), (-1, me(-.35, -.5, q), me(2.05, 2.42, q)), me(24, 30, su(q)), me(5, -2, q))


CORRO = [(3.0, -4.3, 0, -10), (4.5, -1.6, 0, -55), (1.7, 1.5, 0, -30), (-.9, -4.0, 0, -45), (-2.0, -1.0, 4, -15), (-2.6, 2.2, 4, -45), (1.5, -1.4, 0, -20)]          # donde esta cada uno y hacia donde mira; uno, en el tejado
def p14(E): E.plano(OCASO, tuple('e%d' % k for k in range(7)) + ('s',), k=.40, sol=(38, 7))
def m14(E, t, d):
    """La camara sube: hay siete, cada uno con un trozo de tu casa, y siguen quitando."""
    n = 18; u = t / d; [E.roba(j, sal((t + .5 - (d * .92 + .3) * j / n) / .3)) for j in range(n)]
    for k, (x, y, z, g) in enumerate(CORRO): e = E.e[k]; r = temblor(t, .02, k); e.en(x + r.x, y + r.y, z, g); lleva(E, k, (12 + 6 * math.sin(t * 2 + k), 12 * math.sin(t * 1.7 + 2 * k), 6 * math.sin(t * 2.3 + k)))
    s = E.s; s.en(-3.6, .3, 0, 60 * math.sin(t * 5)); s.pose(cab=(-10, 20 * math.sin(t * 7)), braI=(30, 20), braD=(30, 20)); s.cara(susto=1, boca=.6); E.lumbre(t, 2.4); E.motas(t, [(x, y, z) for x, y, z, _ in CORRO], .8); foco(E.k1, (9, -6, 7), (0, 0, 1), 1300, (214, 200, 255), 3.); foco(E.k2, (6, 9, 6), (-1, 0, 1.4), 1900, SOL, 3.); foco(E.k3, (-9, -9, 7), (-2, -3, 1.4), 1500, SOL, 3.); bombilla(E.b2, (-3.5, 0, 2.2), 260, (255, 180, 100))
    q = sal(u); E.mira((me(6.8, 10.4, q), me(-3.4, -6.4, q), me(2.4, 6.0, q)), (me(-.6, -1.2, q), me(.2, -.3, q), me(1.9, 1.5, q)), me(23, 25, q), me(-6, 3, q))


def p15(E): E.plano(OCASO, ('e0', 'e1', 'e2', 'e3'), k=.12)
def m15(E, t, d):
    """Desde tus ojos, dentro: la fachada se va bloque a bloque y se te echa encima. Acaba justo como empieza el video."""
    e = E.e[0]; xs = -3.2; x = xs + 2.75 + 4.6 * (d - t); n = len(tierra.ROBA); [E.roba(j, 1 if j < 16 and j not in (0, 3, 8) else sal((t + .18 - .03 * (j % 9)) / .28)) for j in range(n)]; e.en(x, YS, 0, 180); abalanza(e, 0, 4 - (d - t) * 13); E.abre(112)
    for k, (a, b, g) in enumerate(((3.2, 2.9, 196), (2.6, -2.2, 160), (6.5, 3.9, 200)), 1): E.tiembla(E.e[k], t, a, b, g); lleva(E, k, (10, 0), boca=1)
    E.lumbre(t, .9); contraluz(E, x, YS); E.motas(t, (x, YS, 0)); foco(E.k4, (xs + .4, YS - 1.6, 2.6), (xs + 3, YS, 1.6), 40, CALIDO, 1.); q = t / d; E.mira(Vector((xs, YS, 1.62)) + temblor(t, .02 + .02 * q), (xs + 2.75, YS, me(1.70, 1.95, su(q))), me(22, 18, q), me(4, -5, su(q)))


PLANOS = {'p%02d' % (k + 1): (globals()['p%02d' % (k + 1)], globals()['m%02d' % (k + 1)]) for k in range(len(ENTRA))}
