# La aldea donde se paga con corazones. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, json, os, numpy as np
from mathutils import Vector
import puesto
from puesto import OX, TEJADOS
from bichos import tinte, muere
from comun import *
import comun

FRASES = ["Here, a house costs nine hearts.", "Bread costs one heart.", "A house costs nine.", "And you only have ten.", "So most people buy a house.", "And die in the doorway.", "But you notice something.", "Bread costs one heart. And bread heals two.", "Buy one. Eat it. You're up one heart.", "Buy one. Eat it. Buy one. Eat it.",
          "By noon, you own a house.", "By sunset, you own every house in the village.", "There's just one problem.", "You also ate all the bread.", "The last loaf costs eleven hearts.", "And you can only hold ten.", "So the baker makes you a deal.", "One loaf. For every house you own.", "You're starving. So you sign.", "And the baker goes home.", "He never ran out of bread."]
PAUSA = [.30, .25, .25, .55, .20, .60, .45, .35, .30, .30, .40, .50, .35, .55, .40, .55, .40, .75, .55, .45, 0]
BLOQUES = [(0, 3), (4, 7), (8, 11), (12, 15), (16, 18), (19, 20)]
ENTRA = list(range(21))
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
_v = lambda n: os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voz', n)
cortes = lambda T: json.load(open(_v('guion.json')))['planos'] if os.path.exists(_v('gancho.json')) else comun.cortes(T, ENTRA, 2.0)      # los planos de siempre conservan su duracion exacta
construir = puesto.Puesto
SOL, CIE, ORO = (255, 236, 206), (176, 206, 255), (255, 206, 140); PECHO = Vector((15.5, 3.78, 1.12))
CORTES10 = (0, .25, .5, .62, .74, .83, .92, 1.01)                              # compra, come, compra, come... cada vez mas deprisa


def de(E, n, k, fin=False): return E.T[k][1 if fin else 0] - E.ini[n]        # segundo del plano n en que empieza (o acaba) la frase k
def casa(E, precio=True, abierta=False): E.guarda(E.pcasa[0], not abierta); E.guarda(E.pcasa[1], abierta); E.guarda(E.pbak[0], True); E.guarda(E.pbak[1]); E.palo.location = (.5, 2, 0); E.pon(E.p9, (1.0, 2.33, 1.35), -90, 1.45 if precio else 0)
def vende(E, u):
    """El cartel de vendido cae encima del precio."""
    k = sal(u / .12); E.pon(E.vend, (1.0, 2.33 - me(.9, .20, k), 1.36), -90, me(2.2, 1., k) if u > 0 else 0, -10)
def tend(E, t, **k):
    """El panadero en su puesto."""
    b = E.b; b.en(15.5, 5.30, 0, -90); d = dict(tor=(6 + 1.5 * math.sin(t * 2), 0), cab=(4, 4 * math.sin(t * 1.3)), braI=(10, 6), braD=(10, 6)); d.update(k); b.pose(**d)
def puesto_(E, n=0, precio=1):
    """Mostrador: n panes y el precio."""
    E.pon(E.pan, (15.95, 4.45, 1.07), 20, 1. if n else 0, 90); E.pon(E.p1, (14.75, 4.10, 1.30), -90, precio == 1); E.pon(E.p11, (14.75, 4.10, 1.30), -90, precio == 11)
def luzdia(E, a=(15.5, 4.4, 1.3), k=1.): foco(E.k1, Vector(a) + Vector((3.2, -2.6, 1.6)), a, 230 * k, SOL, 2.); foco(E.k2, Vector(a) + Vector((-2.6, 2., 1.6)), a, 120 * k, CIE, 2.)
VER = ('p1', 'p11', 'pan'); CASA = ('palo', 'p9', 'vend', 'pcasa0', 'pcasa1', 'pbak0')


def compra(E, t, d, cam=True):
    """De perfil: la mano se abre, el corazon sale del pecho y el pan cruza el mostrador."""
    s, b = E.s, E.b; k = sal(t / (d * .45)); s.en(15.5, 3.42, 0, 90); r = math.sin(min(1, t / d * 1.6) * math.pi); s.pose(tor=(-12 * r, 0), cab=(12 * r, 0), braI=(-26 * r, 16), braD=(me(20, 84, k), 0), antD=(8, 0)); s.cara(susto=.2, parp=.1); tend(E, t, braD=(86, 0), braI=(me(20, 74, k), -4), tor=(16, 0)); bpy.context.view_layer.update(); P = PECHO.lerp(b.manoD.matrix_world.translation + Vector((0, 0, .24)), k) + Vector((0, 0, .28 * math.sin(k * math.pi))); E.corazon(0, P, (.42 + .1 * math.sin(k * math.pi)) * (1 - en(t, d * .45 + .06, d * .45 + .2)), 0)
    E.pon(E.pan, Vector((15.7, me(5.0, 4.0, k), 1.08)), 90 + 40 * k, .85, 90); E.pon(E.p1, (14.75, 4.10, 1.30), -90, 1); E.ps.hide_render = True; luzdia(E); q = t / d; E.mira((me(19.6, 19.1, q), 4.30, 1.55), (15.5, 4.38, 1.36), 20, me(3, 0, q))
def come(E, t, d):
    """De frente: bocado y dos corazones que entran."""
    s = E.s; s.en(15.5, 3.0, 0, -90); f = abs(math.sin(t * 14)); k = sal(t / (d * .3)); s.pose(braD=(me(40, 48, k) + 4 * f, -30), antD=(72, 0), braI=(12, 8), tor=(4, 0), cab=(2 + 6 * f, 0)); s.cara(boca=.9 * f, parp=.35, pena=0); E.ps.hide_render = False; E.ps.scale = (me(1, .6, t / d),) * 3; E.migas.s.o.location = (15.45, 2.55, 1.55); E.migas.en(E.cam, t % .6)
    for j in (0, 1): u = (t - d * (.22 + .22 * j)) / .30; E.corazon(j, Vector((15.5 + (.62 if j else -.62) * (1 - su(u) * .8), 2.45, 2.35 - .9 * su(u))), .42 * (1 - .7 * en(u, .8, 1.2)) if 0 < u < 1.3 else 0, -90)
    E.guarda(E.pan); foco(E.k1, (14.2, .8, 2.4), (15.5, 3, 1.6), 90, SOL, 1.4); foco(E.k2, (17.6, 3.6, 2.8), (15.5, 3, 1.6), 120, CIE, 1.6); q = t / d; E.mira((15.35, me(.75, .95, q), 1.62), (15.5, 3., 1.62), 25, me(-3, 2, q))


SALE = [.135 * j - .10 for j in range(9)]                                      # cuando sale cada uno de los nueve


def p01(E): E.plano('dia', ('p9', 'pcasa0', 'pbak0'), ('s', 'w'))
def m01(E, t, d):
    """Steve delante de la casa: el vendedor le saca nueve corazones del pecho, uno detras de otro, y se queda temblando."""
    s, w = E.s, E.w; E.guarda(E.pcasa[0], True); E.guarda(E.pbak[0], True); c = max([k for k, a in enumerate(SALE) if t >= a] or [0]); u = t - SALE[c]; tira = golpe(u, 0, .16) if t < SALE[8] + .5 else 0.; fin = en(t, SALE[8] + .25, SALE[8] + .7); q = t / d; debil = c / 8
    s.en(-.30, 1.15, 0, -58); s.pose(tor=(-16 * tira + 22 * fin, 6 * tira * (1 if c % 2 else -1)), cab=(22 * tira - 6 * debil + 14 * fin, 0, 8 * debil), braI=(-34 * tira + 10, 26), braD=(-34 * tira + 10, 26), antI=20, antD=20, musI=10 * fin, musD=-6 * fin, panI=-26 * fin, panD=-18 * fin, alto=-1.6 * fin); s.cara(susto=1 - .5 * fin, pena=.5 + .5 * debil, parp=.45 * fin, boca=.9 * tira)
    w.en(1.02, 1.30, 0, 196); w.pose(tor=(12 - 16 * tira, 0), cab=(4, 6 * math.sin(t * 3)), braD=(me(84 + 34 * tira, 60, fin), -8), antD=(me(6, 40, fin) + 20 * tira, 0), braI=(me(84 - 10 * tira, 60, fin), -8), antI=(me(20, 40, fin), 0)); w.cara(enfado=.5, boca=.5 * fin)
    E.pon(E.p9, (.42, 2.86, 2.62), -90, 1.75 * (1 + .10 * tira)); A = Vector((-.12, .92, 1.10)); B = Vector((.86, .98, 1.38))
    for k, a in enumerate(SALE): v = (t - a) / .46; e = su(v); E.corazon(k, A.lerp(B, e) + Vector((0, -.30 * math.sin(e * math.pi), .52 * math.sin(e * math.pi))), .52 * min(1, .5 + v * 3) * (1 - .8 * en(v, .84, 1.02)) if 0 <= v < 1.02 else 0, -90 + 14 * math.sin(k * 2 + v * 4))
    x = .46 + .06 * golpe((t * 1.6) % 1, 0, .4); E.corazon(9, (-.30, 1.1, 2.42), .40 * en(t, SALE[8] + .3, SALE[8] + .45) * (x / .46), -90)
    E.trozos.s.o.location = A; E.trozos.en(E.cam, u + .02); foco(E.k1, (-1.4, -2.0, 2.8), (.2, 1.4, 1.3), 190, SOL, 1.6); foco(E.k2, (2.6, -.6, 2.4), (.4, 1.4, 1.3), 120, CIE, 1.6)
    E.mira(Vector((me(.30, .16, q), me(-2.55, -2.05, q), me(1.35, 1.45, q))) + temblor(t, .06 * tira), (me(.30, .20, q), 1.9, me(1.52, 1.50, q)), 21, me(-4, 3, q))


def p02(E): E.plano('dia', VER, ('b',))
def m02(E, t, d):
    """El pan cruza el mostrador."""
    k = sal((t - .1) / .45); puesto_(E, 1); E.pon(E.p1, (14.98, 4.12, 1.26), -90, .78); E.pon(E.pan, (15.55, me(5.0, 4.32, k), 1.07), 60 + 50 * k, 1.05, 90); tend(E, t, tor=(me(8, 26, k), 0), braD=(me(30, 72, k), -4), cab=(me(0, -16, k), 0), braI=(20, 10)); E.b.cara(parp=.1); luzdia(E); foco(E.k3, (14.6, 2.6, 2.6), (15.4, 4.4, 1.1), 90, SOL, 1.); q = su(t / d); E.mira((15.22, me(1.95, 2.1, q), me(1.95, 1.85, q)), (me(15.3, 15.27, q), 4.7, me(1.18, 1.22, q)), 22, me(4, -2, q))


def p03(E): E.plano('dia', CASA)
def m03(E, t, d):
    """El precio de la casa: nueve."""
    casa(E); vende(E, -1); g = golpe(t, .12, .3); E.pon(E.p9, (1.0, 2.33, 1.35 + .10 * g), -90, 1.45 * (1 + .25 * g)); q = su(t / d); foco(E.k1, (-.6, -1.6, 2.4), (1.4, 2.3, 1.3), 150, SOL, 1.6); E.mira((me(1.0, .5, q), me(-.9, -2.8, q), me(1.0, .9, q)), (me(1.0, .1, q), 3.4, me(1.55, 2.6, q)), 20, me(-5, 0, q))


def p04(E): E.plano('dia', (), ('s',)); E.k = 0
def m04(E, t, d):
    """Diez corazones, uno a uno, encima de su cabeza."""
    s = E.s; s.en(10.6, -.1, 0, 0); n = min(10, int(max(0, t - .1) / .075) + 1); s.pose(cab=(-26 + 6 * golpe(t, .1 + .075 * (n - 1), .1), -22 + 4.4 * n), braI=(8, 5), braD=(70, 10), antD=(44, 0)); s.cara(susto=.25)
    for j in range(10): u = (t - .1 - .075 * j) / .16; E.corazon(j, (10.75, -.1 + .66 - .33 * (j % 5), 2.80 - .37 * (j // 5) + .03 * math.sin(t * 5 + j)), .42 * (1 + .5 * golpe(u, 0, 1.)) * sal(u) if u > 0 else 0, 0)
    foco(E.k1, (13.2, -1.8, 2.6), (10.6, 0, 1.6), 140, SOL, 1.6); q = t / d; E.mira((me(14.0, 13.5, q), -.1, 1.55), (10.6, -.1, me(1.9, 1.95, q)), 23, me(3, -2, q))


def p05(E): E.plano('dia', CASA, ('v',)); tinte(E.v)
def m05(E, t, d):
    """Nueve corazones vuelan al cartel. Vendida. Le queda uno."""
    v = E.v; casa(E); z = de(E, 'p05', 4, True) - .30; vende(E, t - z); k = abs(math.sin(max(0, t - z) * 9)) * (t > z); v.en(-.65, 2.0, .28 * k, -64); v.pose(braI=(20 + 130 * en(t, z, z + .12), 14), braD=(20 + 130 * en(t, z, z + .12), 14), cab=(-6, 0)); v.cara(parp=0, boca=.7 * (t > z))
    for j in range(9): u = (t - .1 - .045 * j) / .42; k2 = su(u); a = Vector((-.65 + .30 * math.cos(j * .7), 2., 2.35 + .2 * math.sin(j * .7))); E.corazon(j, a.lerp(Vector((1.0, 2.25, 1.35)), k2) + Vector((0, -.3, .5 * math.sin(k2 * math.pi))), .34 * (1 - .8 * en(u, .85, 1.05)) if u < 1.05 else 0, -90)
    E.corazon(9, (-.65, 1.98, 2.36 + .28 * k), .38, -90); foco(E.k1, (-.8, -1.6, 2.6), (.5, 2.2, 1.4), 170, SOL, 1.6); q = t / d; E.mira(Vector((me(.55, .4, q), me(-3.1, -2.7, q), 1.45)) + temblor(t, .05 * golpe(t, z + .1, .25)), (.2, 2.4, 1.6), 20, me(3, -2, q))


def p06(E): E.plano('dia', CASA, ('v',)); tinte(E.v)
def m06(E, t, d):
    """Abre su casa, la puerta le da en la nariz y se muere. Otra vez en venta."""
    v = E.v; b = de(E, 'p06', 5) + .62; casa(E, True, t >= b); vende(E, 9 if t < b + .62 else -1); k = min(1, t / (b - .05)); v.en(-.5, me(2.2, 3.42, k), 0, 90)
    if t < b: anda(v, t * 13, 1., cab=(-6, 6 * math.sin(t * 6))); v.cara()
    else: u = t - b; v.raiz.location.y = 3.42 - .35 * sal(u / .2); v.pose(braI=(-30, 30), braD=(-30, 30), cab=(-20, 0)); muere(v, u, 90.); v.cara(boca=1.); v.ver(u < .62); [E.guarda(o) for o in E.cor]
    E.corazon(9, Vector((-.5, me(2.2, 3.42, k), 2.36)), .38 if t < b else 0, -90); E.trozos.s.o.location = (-.5, 3.3, 2.36); E.trozos.en(E.cam, t - b); E.puf.s.o.location = (-.1, 3.1, 0); E.puf.en(E.cam, t - b - .60)
    foco(E.k1, (-.8, -1.6, 2.8), (0, 3.2, 1.2), 190, SOL, 1.6); q = t / d; E.mira(Vector((me(.6, .45, q), me(-1.9, -1.5, q), me(1.7, 1.6, q))) + temblor(t, .07 * golpe(t, b, .25)), (me(.42, .37, q), 3.4, me(1.2, 1.05, q)), 18.5, me(-3, 2, q))


def p07(E): E.plano('dia', VER, ('s', 'b'))
def m07(E, t, d):
    """Steve mira el pan de reojo. Se le ocurre algo."""
    puesto_(E, 1); s = E.s; s.en(15.5, 2.5, 0, -90); k = en(t, .35, .6); r = en(t, d * .55, d * .72); s.pose(cab=(me(0, 4, r), 0), braI=(6, 4), braD=(me(6, 66, r), me(4, -26, r)), antD=(me(4, 84, r), 0)); s.cara(mira=-1. * k * (1 - .0 * r), parp=me(.0, .42, k), enfado=.55 * r); tend(E, t); foco(E.k1, (14.4, .5, 2.3), (15.5, 2.5, 1.6), 80, SOL, 1.4); foco(E.k2, (17.4, 3.2, 2.8), (15.5, 2.5, 1.6), 120, CIE, 1.6); q = su(t / d); E.mira((15.45, me(-.1, .75, q), 1.66), (15.5, 2.5, me(1.60, 1.68, q)), 25, me(4, -3, q))


def p08(E): E.plano('dia', (), ('s',))
def m08(E, t, d):
    """Un corazon que sale; un bocado; dos que entran."""
    s = E.s; c = t - (de(E, 'p08', 7, True) - 1.35); s.en(15.5, 3.0, 0, -90); f = abs(math.sin(t * 13)) * (c > 0) * (c < .8); k = en(c, -.15, .05); s.pose(braD=(me(56, 48, k) + 4 * f, me(-6, -30, k)), antD=(me(40, 72, k), 0), braI=(10, 6), cab=(me(14, 2, k) + 6 * f, me(-10, 0, k)), tor=(4, 0)); s.cara(boca=.9 * f, parp=.3 * (1 - k), susto=.35 * (c > .5)); E.ps.hide_render = False; E.ps.scale = (me(1.15, .8, en(c, 0, .8)),) * 3; E.migas.s.o.location = (15.45, 2.55, 1.55); E.migas.en(E.cam, c)
    u = (t - .35) / .8; E.corazon(2, Vector((15.72, 2.15, 1.42)).lerp(Vector((16.55, 1.9, 2.5)), su(u)), .46 * (1 - en(u, .85, 1.1)) if u < 1.1 else 0, -90)
    for j in (0, 1): u = (c - .30 - .22 * j) / .45; E.corazon(j, Vector((15.5 + (.72 if j else -.72), 2.3, 2.45)).lerp(Vector((15.5 + (.12 if j else -.12), 2.6, 1.2)), su(u)), .52 * sal(u * 3) * (1 - en(u, 1.5, 1.8)) if u > 0 else 0, -90)
    E.verde.s.o.location = (15.5, 2.6, 1.3); E.verde.en(E.cam, c - .5); foco(E.k1, (14.2, .8, 2.4), (15.5, 3, 1.6), 90, SOL, 1.4); foco(E.k2, (17.6, 3.6, 2.8), (15.5, 3, 1.6), 120, CIE, 1.6); q = su(t / d); E.mira((me(15.1, 15.4, q), me(.2, .7, q), 1.6), (15.5, 3., me(1.55, 1.65, q)), 23, me(-4, 2, q))


def p09(E): E.plano('dia', VER, ('s', 'b'))
def m09(E, t, d):
    """Compra. Come. Uno mas."""
    a, b = de(E, 'p09', 8) + .80, de(E, 'p09', 8) + 1.55; [E.guarda(o) for o in E.cor]; E.migas.en(E.cam, -1)
    if t < a: compra(E, t, a); return
    come(E, min(t - a, .74) if t < b else .74, .75)
    if t >= b: u = t - b; s = E.s; k = en(u, 0, .2); [E.guarda(o) for o in E.cor]; s.pose(braI=(150 * k, 16), braD=(150 * k, 16), cab=(-14 * k, 0)); s.raiz.location.z = .3 * abs(math.sin(u * 7)); s.cara(boca=.8, susto=.2); E.verde.s.o.location = (15.5, 2.7, 1.); E.verde.en(E.cam, u); E.corazon(3, (15.5, 2.8, 2.35 + .3 * abs(math.sin(u * 7))), .55 * (1 + .6 * golpe(u, 0, .3)), -90); E.mira((15.35, me(.3, .0, u), 1.6), (15.5, 3., 1.8), 21, 3)


def p10(E): E.plano('dia', VER, ('s', 'b'))
def m10(E, t, d):
    """Compra, come, compra, come, cada vez mas deprisa."""
    q = t / d; j = max(k for k, c in enumerate(CORTES10[:-1]) if q >= c); a, b = CORTES10[j] * d, CORTES10[j + 1] * d; [E.guarda(o) for o in E.cor]; E.migas.en(E.cam, -1)
    (come if j % 2 else compra)(E, t - a, b - a)
    if j >= 3 and j % 2: E.cam.location += Vector((.16 * (-1) ** (j // 2), .2, -.15))


def p11(E): E.plano('dia', CASA, ('s',))
def m11(E, t, d):
    """Mediodia: vendida, a Steve."""
    z = de(E, 'p11', 10, True) - .30; casa(E); vende(E, t - z); s = E.s; k = en(t, z, z + .2); s.en(-.45, 1.7, 0, -86); s.pose(braI=(me(8, 24, k), me(5, 52, k)), antI=(me(4, 70, k), -60 * k), braD=(me(8, 24, k), me(5, 52, k)), antD=(me(4, 70, k), -60 * k), cab=(-8 * k, 0)); s.cara(parp=.35 * k, boca=.4 * k); foco(E.k1, (-1.4, -1.9, 2.6), (.4, 2., 1.5), 150, SOL, 1.6); q = t / d; E.mira(Vector((me(.9, .55, su(q)), me(-2.2, -3.2, su(q)), me(1.3, .95, q))) + temblor(t, .06 * golpe(t, z + .1, .25)), (.2, 2.6, me(1.6, 2.2, su(q))), 20, me(4, 0, q))


def aereo(E, t, d, baker=None):
    a = -1.02 + .20 * t / d; R = me(25, 23, su(t / d)); C = Vector((.1, -.4, 2.4)); E.mira(C + Vector((R * math.cos(a), R * math.sin(a), me(17, 15, t / d))), C, 20, 0); return math.degrees(a)
def p12(E): E.plano('ocaso', ('pcasa0', 'pbak0'))
def m12(E, t, d):
    """Atardecer desde el aire: vendida, vendida, vendida."""
    g = aereo(E, t, d)
    for k, P in enumerate(TEJADOS): u = t - (.0 if k == 0 else .35 + .30 * k); E.pon(E.tej[0][k], Vector(P) + Vector((0, 0, 3 * (1 - sal(u / .16)))), g, 2.9 * (1 + .35 * golpe(u, .14, .2)) if u > 0 or k == 0 else 0)


def p13(E): E.plano('ocaso', VER, ('s', 'b'))
def m13(E, t, d):
    """Steve ofrece otro corazon. El mostrador esta vacio; el panadero se encoge de hombros."""
    s = E.s; puesto_(E, 0); k = en(t, .1, .35); r = en(t, d * .45, d * .6); s.en(15.5, 3.42, 0, 90); s.pose(braD=(me(20, 84, k) - 40 * r, 0), antD=(10, 0), braI=(8, 5), cab=(18 * r, 0)); s.cara(parp=.1, pena=r); E.corazon(0, Vector((15.42, 4.22, me(1.1, 1.52, k) - .28 * r)), .42, 0); tend(E, t, braI=(34 * en(t, .3, .5), 8 + 46 * en(t, .3, .5), 0), braD=(34 * en(t, .3, .5), 8 + 46 * en(t, .3, .5), 0), cab=(0, 0, 12 * en(t, .3, .5)), tor=(4, 0)); E.b.cara(parp=.25); luzdia(E, k=.8); q = t / d; E.mira((me(19.5, 19.0, q), 4.30, 1.6), (15.5, 4.36, 1.36), 20, me(-3, 0, q))


def p14(E): E.plano('ocaso', (), ('s',))
def m14(E, t, d):
    """Con el ultimo trozo en la boca, cae en la cuenta."""
    s = E.s; z = de(E, 'p14', 13, True) - .15; s.en(15.5, 3.0, 0, -90); m = t < z; f = abs(math.sin(t * 12)) * m; r = en(t, z, z + .15); s.pose(braD=(46 + 4 * f, -30), antD=(72, 0), braI=(46 - 3 * f, -30), antI=(72, 0), cab=(4 + 6 * f - 6 * r, 0), tor=(4, 0)); s.cara(boca=.9 * f + .3 * r, parp=.4 * (1 - r), susto=r, pena=r, mira=math.sin(t * 9) * r * .9 if t > z + .3 else 0); E.ps.hide_render = False; E.ps.scale = (me(.9, .35, t / z) if m else .35,) * 3; E.migas.s.o.location = (15.45, 2.55, 1.55); E.migas.en(E.cam, t % .55 if m else t - z); foco(E.k1, (14.2, .8, 2.4), (15.5, 3, 1.6), 80, ORO, 1.4); foco(E.k2, (17.6, 3.6, 2.8), (15.5, 3, 1.6), 110, CIE, 1.6); q = su(t / d); E.mira((15.35, me(.3, 1.0, q), 1.62), (15.5, 3., 1.64), 25, me(-3, 2, q))


def p15(E): E.plano('ocaso', VER, ('b',))
def m15(E, t, d):
    """El ultimo pan sale de debajo del mostrador. El precio se da la vuelta: once."""
    z = de(E, 'p15', 14) + .95; k = sal((t - .1) / .4); f = en(t, z, z + .22); g = golpe(t, z + .2, .3); n = 11 if f > .5 else 1; puesto_(E, 0); E.pon(E.pan, (15.55, 4.45, me(.7, 1.07, k) + .25 * math.sin(k * math.pi)), 110, 1.1, 90); P = (14.92, 4.10, 1.29 + .06 * g); a = -90 + 180 * f - (180 if n == 11 else 0); E.pon(E.p1, P, a, .9 * (n == 1)); E.pon(E.p11, P, a, .95 * (1 + .25 * g) * (n == 11))
    tend(E, t, tor=(20, 0), braD=(me(40, 78, k), -6), braI=(me(20, 80, en(t, z - .25, z)), 6), cab=(-12, 0)); E.b.cara(parp=.3, enfado=.4); foco(E.k1, (14.4, 2.2, 2.7), (15.4, 4.4, 1.2), 150, ORO, 1.); foco(E.k2, (17.2, 6., 2.7), (15.5, 5, 1.5), 90, CIE, 1.4); q = su(t / d); E.mira(Vector((me(15.25, 15.1, q), me(1.7, 2.0, q), me(1.8, 1.7, q))) + temblor(t, .03 * g), (me(15.25, 15.15, q), 4.7, 1.30), 21, me(-3, 2, q))


def p16(E): E.plano('ocaso', (), ('s',))
def m16(E, t, d):
    """Diez corazones encima; el once no cabe: cae y se rompe."""
    z = de(E, 'p16', 15, True) - .55; s = E.s; s.en(10.6, -.1, 0, 0); b = z + .38; c = b + .42; k = en(t, z - .3, z); s.pose(braI=(me(10, 150, k) - 80 * en(t, b, b + .2), 14), braD=(me(10, 150, k) - 80 * en(t, b, b + .2), 14), cab=(me(-24, 34, en(t, b, c)), 0)); s.cara(susto=.7 * k, pena=en(t, b, c), boca=.6 * (b < t < c + .4))
    for j in range(10): E.corazon(j, (10.75, -.1 + .72 - .36 * (j % 5), 2.80 - .37 * (j // 5) + .03 * math.sin(t * 5 + j) - .06 * golpe(t, b, .15) * (j < 5)), .44, 0)
    if t < b: P = Vector((10.95, .0, 3.3 + 1.6 * (1 - ((t - z) / (b - z)) ** 2 if t > z else 1))); e = .5 * (t > z - .05)
    else: u = (t - b) / (c - b); P = Vector((11.0 + .9 * u, -.25 * u, 3.3 + .5 * u * 4 * (1 - u) * .5 - 3.2 * u ** 2)); e = .5 * (t < c)
    E.pon(E.cor[10], P, 90, e, 0); E.cor[10].rotation_euler.y = 5 * max(0, t - b); E.trozos.t[:], E.trozos.d[:] = .4, 0; E.trozos.s.o.scale = (1, 1.3, 1.8); E.trozos.s.o.location = (11.9, -.25, .3); E.trozos.en(E.cam, t - c); foco(E.k1, (13.2, -1.8, 2.6), (10.6, 0, 1.6), 140, ORO, 1.6); q = t / d; E.mira((14.4, -.1, me(1.6, 1.5, q)), (10.6, 0, me(2.05, 1.6, en(t, b, c))), 21, me(-3, 2, q))


def p17(E): E.plano('ocaso', ('papel', 'pan'), ('b',))
def m17(E, t, d):
    """El panadero se inclina hacia nosotros y desliza un papel."""
    k = su(t / .7); r = en(t, d * .62, d * .75); b = E.b; E.guarda(E.pan); tend(E, t, tor=(me(10, 40, k), 0), cab=(me(-6, -36, k), 0, 9 * r), braD=(me(20, 62, k), -10), braI=(me(20, 30, k), 8)); b.raiz.location.y = 5.05; b.cara(parp=.32, enfado=.45); E.pon(E.papel, (15.3, me(4.9, 4.2, en(t, .5, .95)), 1.04), 8, 1. if t > .5 else 0, 90); foco(E.k1, (14.2, 2.4, 1.5), (15.5, 4.4, 1.7), 70, ORO, .8); foco(E.k2, (17.4, 5.4, 2.7), (15.5, 4.6, 1.8), 130, CIE, 1.4); q = su(t / d); E.mira((me(15.3, 15.4, q), me(2.6, 2.9, q), me(1.45, 1.5, q)), (15.5, 4.6, me(1.7, 1.62, q)), 23, me(5, -2, q))


def p18(E): E.plano('ocaso', ('pan', 'papel', 'pcasa0', 'pbak0'))
def m18(E, t, d):
    """Un pan... y los seis carteles cambian de dueno."""
    c = de(E, 'p18', 17) + .72
    if t < c: g = golpe(t, .1, .3); E.pon(E.pan, (15.5, 4.3, 1.10 + .03 * g), 20 + 25 * t, 1.25 * (1 + .1 * g), 90); E.pon(E.papel, (15.1, 4.5, 1.03), 8, .9, 90); foco(E.k1, (14.4, 2.4, 2.6), (15.4, 4.4, 1.1), 170, ORO, .8); E.mira((15.5, me(2.7, 2.95, t / c), 1.95), (15.45, 4.45, 1.12), 23, 3); return
    [setattr(l.data, 'energy', 0) for l in E.areas]; u = t - c; g = aereo(E, u, d - c); E.guarda(E.pan); E.guarda(E.papel)
    for k, P in enumerate(TEJADOS):
        v = en(u, .10 + .10 * k, .26 + .10 * k); n = 1 if v > .5 else 0; e = 2.4 * (1 + .30 * golpe(u, .22 + .10 * k, .2))
        for q in (0, 1): E.pon(E.tej[q][k], P, g + 180 * v - 180 * n, e if q == n else 0)


def p19(E):
    E.plano('ocaso', ('papel',), ('s',)); E.pluma.parent = None; E.tinta = []
    for j in range(16):
        q = .024; V = [(x, y, z) for x in (-q, q) for y in (-q, q) for z in (-.008, .008)]; m = bpy.data.meshes.new('tinta'); m.from_pydata(V, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); m.materials.append(mc.material('block/black_concrete')); o = bpy.data.objects.new('tinta', m); o.location = trazo(j); bpy.context.scene.collection.objects.link(o); E.tinta.append(o)
def trazo(j): return Vector((15.44 + .026 * j, 4.46 + .075 * math.sin(j * 1.9) * (1 - j / 24), 1.072))
def m19(E, t, d):
    """Le tiemblan las tripas. Firma."""
    z = de(E, 'p19', 18) + 1.15; s = E.s; k = en(t, z - .3, z); tr = math.sin(t * 38) * .8 * (1 - k); w = max(0, t - z); j = min(15, w / .036); s.en(15.5, 3.40, 0, 90); s.pose(tor=(me(20, 30, k) + tr, 0), cab=(me(14, 6, k), tr), braI=(me(14, 20, k), me(-22, 6, k)), antI=(me(84, 20, k), 0), braD=(me(14, 98, k), me(-22, -17, k) + 1.2 * (j - 9) * k), antD=(me(84, 6, k), 0)); s.cara(pena=1, parp=me(.35, .2, k), boca=.35 * (1 - k)); E.pon(E.papel, (15.62, 4.46, 1.04), 8, 1.1, 90)
    for n, o in enumerate(E.tinta): o.hide_render = not (w > 0 and n <= j)
    P = trazo(j); E.pluma.hide_render = t < z - .08; E.pluma.scale = (.66,) * 3; E.pluma.rotation_euler = (0, rad(-46), rad(-20)); E.pluma.location = P + E.pluma.rotation_euler.to_matrix() @ Vector((.09, 0, 0)) + Vector((.18, 0, .5 * (1 - k))); foco(E.k1, (14.2, 5.8, 2.5), (15.5, 3.6, 1.4), 110, ORO, 1.2); foco(E.k2, (17.2, 2.2, 2.7), (15.5, 3.4, 1.5), 110, CIE, 1.4); q = su(t / d); E.mira((me(15.9, 15.7, q), me(6.1, 5.75, q), me(1.75, 1.95, q)), (15.5, me(3.5, 3.8, q), me(1.45, 1.25, q)), 22, me(4, -3, q))


def p20(E): E.plano('noche', ('pcasa0', 'pbak0', 'pbak1'), ('b',)); E.farol.hide_render = False
def m20(E, t, d):
    """De noche, el panadero abre su casa y sale luz de oro."""
    a = d * .52; o = t >= a; E.guarda(E.pbak[0], not o); E.guarda(E.pbak[1], o); E.noche(t); b = E.b; k = min(1, t / (a - .1)); b.en(me(8.5, 8.0, k), me(-.2, -2.95, k), 0, -90); w = math.sin(t * 9.5) * (k < 1); anda(b, t * 9.5, float(k < 1), braI=(46, 6), braD=(-16 * w, 5)); b.cara(); bombilla(E.puntos[7], (me(8.95, 8.45, k), me(-.7, -3.45, k), 1.05), 26 * llama(t), ORO); foco(E.k3, (8.5, -6.2, 1.7), (8.5, -2, .6), 700 * en(t, a, a + .1), ORO, 1.2); bombilla(E.puntos[6], (8.6, -5.2, 1.5), 4000 * en(t, a, a + .1), ORO); foco(E.k2, (10.8, 1.6, 3.6), (8.5, -2.5, 1.2), 120, (150, 184, 255), 1.6); q = su(t / d); E.mira((me(9.5, 10.0, q), me(3.4, 1.4, q), me(2.0, 1.75, q)), (8.5, me(-2.5, -4.2, q), me(1.3, 1.2, q)), 22, me(-3, 1, q))


def p21(E): E.plano('noche', ('p1',), ('b',), True)
def m21(E, t, d):
    """La luz en su cara. Y detras de la camara, pan hasta el techo."""
    c = de(E, 'p21', 20) + .85; b = E.b
    for j, x in enumerate((2.5, 5.5)): bombilla(E.puntos[j], (OX + x, .5, 3.7), 260 * llama(t, j), ORO)
    if t < c:
        b.en(OX + .9, 0, 0, 0); b.pose(cab=(me(0, -14, en(t, .2, .7)), 0), braI=(6, 4), braD=(6, 4)); b.cara(parp=me(.35, 0, en(t, .2, .5)), boca=.4 * en(t, .4, .7)); foco(E.k1, (OX + 4.4, -.6, 2.6), (OX + .9, 0, 1.7), 150 * en(t, 0, .5), ORO, 1.2); E.pon(E.p1, (OX, 0, -9), 0, 0); E.mira((OX + me(3.9, 3.5, t / c), .1, 1.6), (OX + .9, .05, 1.66), 25, 2); return
    u = t - c; r = en(u, .75, 1.15); b.en(OX + 3.4, .0, 0, -180 * r); b.pose(braI=(me(30, 58, r), me(70, 4, r)), braD=(me(30, 58, r), me(70, 4, r)), cab=(me(-22, 0, r), 0)); b.cara(parp=.34 * r, boca=.5 * r, enfado=.3 * r); E.pon(E.p1, (OX + 2.82, 0, 1.0), 180, .95 * (r > .55)); foco(E.k1, (OX + 1.2, -1.6, 3.4), (OX + 4.5, 0, 1.5), 260, ORO, 1.6); foco(E.k2, (OX + 4.6, 0, 4.6), (OX + 7, 0, 1.5), 300, ORO, 2.); q = su(u / (d - c)); E.mira(Vector((OX + me(1.6, .25, sal(u / .9)), 0, me(1.7, 1.75, q))) + temblor(t, .05 * golpe(u, 0, .2)), (OX + 5, 0, me(1.9, 1.75, q)), me(17, 19, q), me(3, -2, q))


PLANOS = {'p%02d' % (k + 1): (globals()['p%02d' % (k + 1)], globals()['m%02d' % (k + 1)]) for k in range(len(ENTRA))}
