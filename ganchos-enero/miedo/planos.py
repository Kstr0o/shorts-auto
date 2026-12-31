# En esta aldea, cuanto mas miedo tienes, mas pequeno te haces. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import miedo
from comun import *
import comun
from miedo import G

FRASES = ["In this village, the more scared you are, the smaller you get.", "And a spider just saw you.", "You shrink. Now it's as big as a horse.", "And that's scary. So you shrink again.", "A chicken tries to eat you. You hide under a flower.",
          "Somebody's already there. A kid. Smaller than you.", "And the chicken finds him first.", "So you step in front of him. And you shout.", "And you're not scared anymore.", "So you grow. Past the chicken. Past the spider. Past the roof.",
          "And the whole village looks up at you.", "And they all start to shrink."]
PAUSA = [.2, .3, .3, .3, .35, .3, .35, .35, .3, .35, .3, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11)]
ENTRA = [0, (0, 1.55, 0), 1, 2, (2, .58, 0), 3, (3, .86, 0), 4, (4, 1.10, 0), 5, (5, 1.0, 0), 6, 7, (7, .90, 0), 8, 9, (9, 1.60, 0), (9, 2.46, 0), 10, 11]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .35)
construir = miedo.Miedo
CAL, FRI, NAR = (255, 226, 190), (190, 214, 255), (255, 170, 100)
gx, gy = G


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra. e: tamano de lo que se ilumina."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def quieto(s, x, y, g, t, f=0., **p): r = math.sin(t * 2.2 + f); s.en(x, y, 0, g); d = dict(braI=(8 + 3 * r, 7), braD=(8 - 3 * r, 7), antI=16, antD=16, tor=(2 + 1.5 * r, 0), cab=(3 * r, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def corre(s, f, k=1., **p): s_ = math.sin(f) * k; d = dict(musI=50 * s_, musD=-50 * s_, braI=(-54 * s_ + 14, 8), braD=(54 * s_ + 14, 8), antI=30, antD=30, tor=(16, 6 * s_), cab=(-6, -6 * s_)); d.update(p); s.pose(**d)
def tiembla(s, x, y, g, t, **p):
    """De pie, encogido y temblando."""
    w = math.sin(t * 47); s.en(x + .006 * w * s.raiz.scale[0], y, 0, g); d = dict(musI=(3 * w, 4), musD=(-3 * w, 4), braI=(56 + 4 * w, -12), braD=(56 - 4 * w, -12), antI=70, antD=70, tor=(8, 0), cab=(-10 + 2 * w, 3 * w)); d.update(p); s.pose(**d)
def baja(t, a, b, e0, e1, n=3):
    """Mengua a tirones suaves, como si cada susto le quitara un trozo."""
    u = max(0., min(1., (t - a) / (b - a))); k = u * n; i = min(n - 1, int(k)); return e0 * (e1 / e0) ** ((i + su((k - i) * 1.25)) / n)
def arana(E, x, y, g, e=1.6, z=0, **p): a = E.a; E.tam(a, e); a.en(x, y, z, g); a.pose(**p); return a
def gallina(E, x, y, g, e=1., **p): q = E.ga; E.tam(q, e); q.en(x, y, 0, g); q.pose(**p); q.cara(enfado=1); return q
def microcam(E, p, h, f, g=0., foc=None, ap=5.6): p, h = Vector(p), Vector(h); E.mira(p, h, f, g); E.cam.data.dof.use_dof = True; E.cam.data.dof.focus_distance = foc or (p - h).length; E.cam.data.dof.aperture_fstop = ap


def p01(E): E.base('dia', ('mundo', 'pan', 'nubes'), 'pabcd')
def m01(E, t, d):
    """El panadero mengua delante de la camara y al bajar deja ver la arana enorme que tiene detras. Otros dos, ya diminutos, huyen."""
    p = E.p; e = baja(t, -.80, 1.30, 1.12, .24, 4); E.tam(p, e); w = math.sin(t * 44); p.en(.012 * w, -.12, 0, 0); p.pose(braI=(96 + 8 * w, 34), braD=(96 - 8 * w, 34), antI=50, antD=50, musI=(4 * w, 7), musD=(-4 * w, 7), tor=(-6, 5 * w), cab=(-4, 7 * w)); p.cara(susto=1, pena=1, boca=1)
    h = en(t, -.5, 1.2); arana(E, me(-2.5, -1.75, h), me(.62, .10, h), me(-6, 0, h), 1.75, f=t * 9, k=.35, alza=.55 + .45 * h + .05 * math.sin(t * 13), cuerpo=me(12, 26, h), cab=(me(4, 34, h), 4 * math.sin(t * 5)))
    f = min(t, .5); E.pan.location = (.42, -.62 - .2 * f, max(.10, 1.05 + .6 * f - 6 * f * f) + .10 * abs(math.sin(max(0, t - .48) * 11)) * math.exp(-max(0, t - .48) * 5) * (t > .48)); E.pan.rotation_euler = (rad(72 * en(t, .1, .5)), rad(200 * f), .5)
    for s, x, y, v, z, k in ((E.b, .5, .62, .5, .34, 0), (E.c, .3, -.60, .7, .20, 2), (E.d, -.7, 1.05, .4, .50, 4)): E.tam(s, z); s.en(x + v * t, y + .1 * v * t, .03 * abs(math.sin(t * 15 + k)), 8); corre(s, t * 26 + k, 1., braI=(150, 30), braD=(150, 30)); s.cara(susto=1, pena=.8, boca=.9)
    luz3(E, (0, 0), .9); foco(E.k4, (.8, -1.6, 1.4), (-1.6, 0, 1.0), 120, FRI, 1.4); q = en(t, 0, 1.45); E.mira(Vector((me(4.2, 3.0, q), me(-1.0, -.75, q), me(1.35, .42, q))) + temblor(t, .012), (-.2, 0, me(1.42, .74, q)), me(27, 30, q), me(-3, 2, q))


def p02(E): E.base('dia', ('mundo', 'pan'), 'pa')
def m02(E, t, d):
    """Ya cabe detras de su propia hogaza; la pata de la arana se clava al lado y el se encoge otro poco."""
    p = E.p; c = d * .42; e = me(.24, .13, en(t, c, c + .35)); E.tam(p, e); k = en(t, 0, c * .8); w = math.sin(t * 50); p.en(me(-.32, .02, k) + .004 * w, me(.30, .02, k), .03 * abs(math.sin(t * 22)) * (k < 1), me(-40, 0, k)); corre(p, t * 30, 1 - k, braI=(me(40, 84, k), -10), braD=(me(40, 84, k), -10), cab=(-14 * en(t, c, c + .1), 10 * en(t, c, c + .12)), tor=(me(14, 4, k), 0)); p.cara(susto=1, pena=1, boca=.8)
    E.pan.location = (.30 + .012 * golpe(t, c, .3) * math.sin(t * 60), -.16, .13); E.pan.rotation_euler = (0, rad(-6), 1.35); b = 1 - en(t, c - .16, c); arana(E, -1.28, .10, 0, 1.75, alza=.62 * b, cuerpo=14 * b, cab=(30, 8), f=.6, k=.4 * b); E.salta(t - c, (.62, -.98, -.05))
    foco(E.k1, (2.0, 1.4, 1.7), (0, 0, .2), 70, CAL, .9); foco(E.k2, (1.4, -1.6, .8), (0, 0, .2), 30, FRI, 1.); foco(E.k3, (-1.4, -.4, 2.4), (0, 0, .3), 70, FRI, .8); q = su(t / d); E.mira(Vector((me(1.75, 1.45, q), me(-.62, -.50, q), me(.36, .24, q))) + temblor(t, .006 + .05 * golpe(t, c, .3)), (0, 0, me(.30, .25, q)), me(26, 25, q), me(3, -2, q))


def p03(E): E.base('dia', ('mundo',), 'sa')
def m03(E, t, d):
    """Por encima de tu hombro: la arana suelta lo que hacia, se gira hacia ti y arranca."""
    s = E.s; k = en(t, d * .22, d * .50); v = en(t, d * .60, d); e = me(1., .72, en(t, d * .45, d * .95)); E.tam(s, e); w = math.sin(t * 45) * k; s.en(2.4, -.30, 0, 178); s.pose(braI=(me(10, 40, k) + 3 * w, -6), braD=(me(10, 40, k) - 3 * w, -6), antI=me(16, 60, k), antD=me(16, 60, k), tor=(me(4, -7, k), 0), cab=(0, 4 * w)); s.cara(susto=1)
    arana(E, me(-1.7, .3, v ** 1.6), .15, me(105, -6, k), 1.5, f=t * 24, k=.25 + .75 * max(math.sin(math.pi * k), v), cab=(0, me(-30, 0, k)), alza=.25 * k * (1 - v)); E.tam(E.a, 1.5)
    foco(E.k1, (1.6, 2.2, 3.), (-1.2, .1, .7), 170, CAL, 1.5); foco(E.k2, (4.2, 1.8, 2.8), (2.5, -.4, 1.5), 90, FRI, 1.2); foco(E.k3, (-3.4, -1.2, 2.6), (-1.2, .1, .8), 150, FRI, 1.2); q = su(t / d); E.mira(Vector((me(4.9, 4.4, q), me(.62, .48, q), me(1.75, 1.25, q))) + temblor(t, .01 + .02 * v), (-.4, me(-.02, .02, q), me(1.0, .85, q)), me(26, 25, q), me(3, -2, q))


def p04(E): E.base('dia', ('mundo',), 's')
def m04(E, t, d):
    """De frente: la cara se te hunde por debajo del encuadre; la camara baja a buscarte."""
    s = E.s; e = baja(t, .05, d * .85, .95, .38, 3); E.tam(s, e); w = math.sin(t * 46); s.en(.01 * w * e, 0, 0, 0); s.pose(braI=(66 + 6 * w, 20), braD=(66 - 6 * w, 20), antI=80, antD=80, tor=(-5, 3 * w), cab=(-10, 5 * w), musI=(3 * w, 5), musD=(-3 * w, 5)); s.cara(susto=1, pena=1, boca=.9, mira=0); E.suda(s, t)
    luz3(E, (0, 0), 1.); q = en(t, .12, d); E.mira(Vector((2.1, -.35, me(1.72, .72, q))) + temblor(t, .008), (0, 0, me(1.60, .62, q)), 27, me(0, -5, q))


def p05(E): E.base('dia', ('mundo',), 'sa'); E.cam.data.clip_start = 1.22
def m05(E, t, d):
    """De lado: corres con todo lo que dan tus piernas y ella, alta como un caballo, te sigue sin esfuerzo."""
    s = E.s; X = 4.2 * t - 3.2; e = .36; E.tam(s, e); s.en(X, .45, .05 * abs(math.sin(t * 17)), 2); corre(s, t * 34, 1.1, cab=(-4, 22 * math.sin(t * 7) - 24)); s.cara(susto=1, pena=.8, boca=.8); j = abs(math.sin(t * 8)); arana(E, X - me(1.75, 1.35, t / d), .1, -4, 1.7, z=.06 * j, f=t * 21, k=1.15, cab=(18, 0), alza=.35 * max(0, math.sin(t * 8)), cuerpo=6 * j); E.pol.en(E.cam, t - .05)
    foco(E.k1, (X + 1.5, 2.8, 2.6), (X - .5, 0, .7), 190, CAL, 1.6); foco(E.k3, (X - 2.2, -1.6, 2.6), (X - .5, 0, .8), 170, FRI, 1.4); q = t / d; E.mira(Vector((X + me(2.7, 2.1, q), 3.6, me(.42, .55, q))) + temblor(t, .02), (X - .62, 0, .78), 31, me(5, 2, q))


def p06(E): E.base('dia', ('mundo', 'briznas'), 'sa')
def m06(E, t, d):
    """Te paras contra el borde del cesped; una pata se clava a cada lado y su cabeza baja hasta la tuya."""
    s = E.s; e = .30; E.tam(s, e); k = en(t, 0, .22); w = math.sin(t * 48); x, y = .5, 1.55; s.en(x, y, 0, -90); s.pose(braI=(me(20, 74, k) + 4 * w, 24), braD=(me(20, 74, k) - 4 * w, 24), antI=60, antD=60, tor=(-14 * k, 0), cab=(-16 * k, 5 * w), musI=(4 * w, 8), musD=(-4 * w, 8)); s.cara(susto=1, pena=1, boca=1); E.suda(s, t)
    b = en(t, .05, .55); arana(E, x, me(-.95, -.35, b), 90, 1.8, z=.05, f=t * 12, k=.4 * (1 - b), cab=(me(0, 26, b), 3 * math.sin(t * 9)), cuerpo=me(8, -4, b), alza=.28 * (1 - b)); E.salta(t - .5, (x + 1.0, y - .1, -.05))
    foco(E.k1, (2.2, 2.6, 2.0), (x, y, .3), 90, CAL, 1.); foco(E.k2, (-1.6, 2.2, 1.0), (x, .9, .5), 60, FRI, 1.); foco(E.k3, (x, -2.6, 3.), (x, .4, .8), 160, FRI, 1.2); q = su(t / d); E.mira(Vector((x + me(1.9, 1.6, q), y + me(.85, .65, q), me(.40, .34, q))) + temblor(t, .008), (x - .02, y - .52, me(.56, .52, q)), 32, me(4, -3, q))


def p07(E): E.base('dia', ('mundo', 'briznas', 'chinas', 'flores'), 's')
def m07(E, t, d):
    """Menguas a zancadas y la hierba te crece alrededor hasta ser un bosque."""
    s = E.s; q = su(t / d); e = baja(t, .05, d * .9, .34, .13, 3); E.tam(s, e); X = gx - 1.05 + 1.0 * t / d; s.en(X, gy, .02 * abs(math.sin(t * 18)), 0); corre(s, t * 32, 1., cab=(-14, 26 * math.sin(t * 6)), tor=(8, 0)); s.cara(susto=1, pena=.9, boca=.8)
    luz3(E, (X, gy), 1.1, .34, h=.5); microcam(E, (X + me(1.10, .74, q), gy - .06, me(.46, .16, q)), (X, gy, me(.36, .20, q)), me(38, 42, q), me(-4, 3, q))


def p08(E): E.base('dia', ('mundo', 'briznas', 'chinas', 'flores'), 'sq')
def m08(E, t, d):
    """El pico cae del cielo y revienta la tierra a un palmo; te tiras hacia la camara."""
    s = E.s; c = d * .36; e = .135; E.tam(s, e); k = en(t, c - .24, c + .04); r = en(t, c + .45, d); X = gx - .30 + .30 * k + .24 * r; h = .10 * math.sin(math.pi * k); s.en(X, gy + .03, h, 0); f = t * 30
    if t < c - .24: tiembla(s, X, gy + .03, 0, t, cab=(-34 * en(t, 0, .25), 0), braI=(30, 20), braD=(30, 20))
    else: corre(s, f, r, braI=(me(120, 50, r), 30), braD=(me(120, 50, r), 30), tor=(me(38, 14, r), 0), cab=(-20, 0))
    s.cara(susto=1, pena=.8, boca=1); a = en(t, c - .20, c) * (1 - .72 * en(t, c + .22, c + .60)); w = math.sin(t * 11); gallina(E, gx - 1.10, gy + .02, 0, 1.15, tor=me(6, 74, a), cab=me(8, 26, a) + 4 * w, gira=8 * w * (1 - a), ala=26 * a + 6 * w, pI=6, pD=-8); E.salta(t - c, (gx - .48, gy + .02, .01))
    luz3(E, (gx - .3, gy), 1.1, .36, h=.6); q = su(t / d); microcam(E, Vector((gx + me(.95, .80, q), gy - .20, me(.09, .12, q))) + temblor(t, .002 + .03 * golpe(t, c, .3)), (gx - .34, gy + .02, me(.38, .22, en(t, c - .22, c + .12))), 44, me(-3, 3, q), .95)


def p09(E): E.base('dia', ('mundo', 'briznas', 'chinas', 'flores', 'flor'), 'sq')
def m09(E, t, d):
    """Corres entre las patas y te metes de cabeza debajo de la amapola; la gallina pasa de largo buscandote."""
    s = E.s; e = .13; E.tam(s, e); k = min(1, t / (d * .55)); r = en(t, d * .50, d * .66); X = gx - .62 + .56 * k; s.en(X, gy - .15, .015 * abs(math.sin(t * 20)) * (1 - r), 0)
    if r < 1: corre(s, t * 34, 1 - r, tor=(18, 0))
    if r > 0: s.pose(alto=-7 * r, musI=84 * r, musD=84 * r, panI=-100 * r, panD=-100 * r, braI=(50 * r, -10), braD=(50 * r, -10), antI=70 * r, antD=70 * r, tor=(16, 0), cab=(-26 * r, 30 * math.sin(max(0, t - d * .66) * 6)))
    s.cara(susto=1, pena=.6, boca=.6 * (1 - r)); f = t * 9; w = math.sin(f); gallina(E, gx - 1.35 + .80 * t / d, gy + .26, me(-14, 4, t / d), 1.15, tor=me(16, 46, en(t, d * .6, d * .9)), cab=20 + 8 * w, gira=30 * math.sin(t * 7), pI=26 * w, pD=-26 * w, ala=8); E.flor.rotation_euler = (rad(4 * golpe(t, d * .52, .5) * math.sin(t * 24)), rad(5 * golpe(t, d * .52, .5) * math.sin(t * 21)), .4)
    luz3(E, (gx - .1, gy), 1.1, .36, h=.6); q = su(t / d); microcam(E, (gx + me(1.08, .92, q), gy - me(.34, .22, q), me(.14, .17, q)), (gx - .14, gy - .02, me(.28, .30, q)), 40, me(4, -2, q), .95, 8)


def _refugio(E, t, s_=True):
    """Tu, en cuclillas debajo de la flor, y el nino hecho una bola contra el tallo."""
    n = E.n; w = math.sin(t * 40) * .6 + math.sin(t * 5); E.tam(n, .092); n.en(gx + .06, gy + .135, 0, -52); n.pose(alto=-9.6, musI=(100, 4), musD=(100, 4), braI=(74 + 2 * w, -16), braD=(74 - 2 * w, -16), antI=52, antD=52, tor=(16 + 1.5 * w, 0), cab=(14 + 2 * w, 0)); n.cara(pena=1, susto=.25, parp=.45 + .3 * abs(math.sin(t * 3)), boca=.3 * abs(math.sin(t * 8)))
    s = E.s; E.tam(s, .13)
    if s_: s.en(gx - .06, gy - .135, 0, 12); s.pose(alto=-7, musI=84, musD=84, panI=-100, panD=-100, braI=(50, -6), braD=(50, -6), antI=60, antD=60, tor=(12, 0))


def p10(E): E.base('dia', ('mundo', 'briznas', 'chinas', 'flores', 'flor'), 'snq')
def m10(E, t, d):
    """Suspiras, oyes un sollozo y giras la cabeza."""
    _refugio(E, t); s = E.s; k = en(t, d * .34, d * .58); s.pose(alto=-7, musI=84, musD=84, panI=-100, panD=-100, braI=(50, -6), braD=(50, -6), antI=60, antD=60, tor=(me(4, 14, k), 14 * k), cab=(me(-22, 12, k), 44 * k)); s.cara(susto=me(.3, .9, k), pena=.6, parp=1 - en(t, .05, .18) if t < .18 else parpadeo(t, d * .30), boca=.5 * k, mira=k); w = math.sin(t * 9); gallina(E, gx - 1.5, gy - .5, 60, 1.15, tor=40, cab=20, gira=20 * w, pI=20 * w, pD=-20 * w)
    luz3(E, (gx, gy), 1., .30, h=.5); foco(E.k4, (gx + .5, gy - .35, .12), (gx, gy, .12), 1.6, CAL, .3); q = su(t / d); microcam(E, (gx + me(1.08, .98, q), gy - me(.10, .02, q), .15), (gx - .03, gy + me(-.04, .01, q), .15), 39, me(-2, 2, q), .8, 9)


def p11(E): E.base('dia', ('mundo', 'briznas', 'chinas', 'flores', 'flor'), 'sn')
def m11(E, t, d):
    """El nino, diminuto, abrazado a sus rodillas. Tu mano, enorme a su lado, le toca la cabeza y el levanta la cara."""
    _refugio(E, t, False); n = E.n; k = en(t, d * .42, d * .66); n.j['cab'].rotation_euler.y = rad(me(16, -20, k)); n.cara(pena=1, susto=.5 * k, parp=.5 * (1 - k), boca=.35 * k); s = E.s; h = en(t, 0, d * .42); s.en(gx - .13, gy + .06, 0, 16); s.pose(alto=-7, musI=84, musD=84, panI=-100, panD=-100, braI=(me(30, 66, h) + 3 * math.sin(t * 6), -4), antI=me(50, 10, h), braD=(20, 4), antD=40, tor=(22, 0), cab=(16, 0)); s.cara(pena=.8, susto=.3, parp=parpadeo(t, d * .7))
    luz3(E, (gx, gy), 1., .30, h=.4); foco(E.k4, (gx + .45, gy - .20, .16), (gx + .08, gy + .13, .06), 1.6, CAL, .25); q = su(t / d); microcam(E, (gx + me(.56, .46, q), gy + me(-.12, -.06, q), me(.10, .085, q)), (gx + .02, gy + .105, me(.092, .085, q)), 29, me(2, -2, q), .48, 11)


def p12(E): E.base('dia', ('mundo', 'briznas', 'chinas', 'flores', 'flor'), 'nq')
def m12(E, t, d):
    """La flor sale arrancada hacia arriba, entra el sol y la gallina baja la cabeza hasta el nino."""
    _refugio(E, t, False); n = E.n; c = d * .24; k = en(t, c, c + .42); b = en(t, d * .52, d * .92); n.j['cab'].rotation_euler.y = rad(me(14, -36, en(t, c, c + .3))); n.cara(susto=1, pena=1, boca=en(t, c, c + .2)); E.tam(n, me(.092, .070, en(t, d * .5, d * .8)))
    w = math.sin(t * 8); gallina(E, gx - me(.74, 1.12, b), gy + .18, -10, 1.2, tor=me(me(58, -4, k), 40, b), cab=me(me(30, 0, k), 10, b) + 2 * w, gira=me(0, 12 * w, b), ala=30 * math.sin(math.pi * k), pI=5, pD=-5); bpy.context.view_layer.update(); H = E.ga.j['cab'].matrix_world @ Vector((5 * miedo.Q, 0, 2 * miedo.Q)); z = max(0, t - d * .40); E.flor.location = Vector((gx, gy, 0)).lerp(H - Vector((0, 0, .47)), k) + Vector((-.4 * z, -2.4 * z, .5 * z - 2.4 * z * z)); E.flor.rotation_euler = (rad(26 * k + 300 * z), rad(-34 * k), .4); E.salta(t - c, (gx, gy, .01), .42)
    luz3(E, (gx, gy), me(.75, 1.25, k), .36, h=.6); q = su(t / d); microcam(E, Vector((gx + me(1.0, .66, q), gy - me(.05, .16, q), me(.10, .075, q))) + temblor(t, .012 * golpe(t, c, .25)), (gx - .06, gy + me(.13, .06, b), me(.24, me(.52, .20, b), k)), me(42, me(21, 29, b), k), me(-4, 4, q), me(.95, .62, q), 11)


def _cara(E, t, tor=52, cab=18, x=-.95, **p): w = math.sin(t * 8); return gallina(E, gx + x, gy + .10, 0, 1.2, tor=tor, cab=cab + 2 * w, gira=5 * w, **{**dict(ala=8, pI=5, pD=-5), **p})
def _nino(E, t, x, y): n = E.n; E.tam(n, .080); quieto(n, x, y, 180, t, braI=(60, -8), braD=(60, -8), antI=60, antD=60, tor=(10, 0), cab=(-20, 0)); n.cara(susto=1, pena=1, boca=.4); return n


def p13(E): E.base('dia', ('mundo', 'briznas', 'chinas', 'flores'), 'snq')
def m13(E, t, d):
    """Te cruzas de un salto entre el pico y el nino, con los brazos abiertos."""
    s = E.s; E.tam(s, .13); k = en(t, .08, d * .34); h = math.sin(math.pi * k); s.en(gx + .02, gy + me(-.42, .06, k), .05 * h, me(120, 180, en(t, d * .2, d * .45))); g = en(t, d * .24, d * .42); w = math.sin(t * 44); s.pose(braI=(me(40, 8, g) + 2 * w, me(20, 84, g)), braD=(me(40, 8, g) - 2 * w, me(20, 84, g)), antI=4, antD=4, musI=(20 * h, 8 + 6 * g), musD=(-20 * h, 8 + 6 * g), tor=(-4, 0), cab=(-18, 0)); s.cara(susto=.6, enfado=.6 * g, boca=.3); _nino(E, t, gx + .17, gy + .10); a = golpe(t, d * .3, .5); _cara(E, t, me(56, 46, a), me(20, 4, a), -1.0)
    E.salta(t - d * .34, (gx + .02, gy + .06, .005), .5); luz3(E, (gx, gy), 1.15, .34, h=.5); q = su(t / d); microcam(E, (gx + me(.80, .66, q), gy + me(-.30, -.20, q), me(.13, .155, q)), (gx - .10, gy + .08, me(.20, .22, q)), 34, me(4, -3, q), .72, 9)


def p14(E): E.base('dia', ('mundo', 'briznas', 'chinas', 'flores'), 'snq')
def m14(E, t, d):
    """Tu grito, de frente: el aire te peina la hierba y a la gallina se le vuelan las plumas."""
    s = E.s; g = en(t, .04, .20); w = math.sin(t * 58) * g; E.tam(s, me(.13, .15, en(t, .25, d))); s.en(gx + .02, gy + .06, 0, 180); s.pose(braI=(me(8, -26, g), me(84, 40, g)), braD=(me(8, -26, g), me(84, 40, g)), antI=30 * g, antD=30 * g, musI=(16 * g, 10), musD=(-14 * g, 10), tor=(me(-8, 20, g) + w, 0), cab=(me(-10, -16, g) + 1.5 * w, 0)); s.cara(enfado=1, susto=.2, boca=1.25 * g); _nino(E, t, gx + .20, gy + .15); b = en(t, .10, .34); _cara(E, t, me(48, -6, b), me(8, -20, b), me(-.95, -1.12, b), ala=me(8, 74, b) + 14 * math.sin(t * 40) * b); E.plumas(t - .12, (gx - .72, gy + .10, .42), (-1, .1), .5)
    luz3(E, (gx - .1, gy), 1.2, .34, h=.5); q = su(t / d); microcam(E, Vector((gx - me(.46, .36, q), gy - me(.36, .28, q), me(.11, .12, q))) + temblor(t, .012 * g), (gx + .02, gy + .065, me(.185, .20, q)), me(34, 36, q), me(-5, 5, q), .52, 9)


def p15(E): E.base('dia', ('mundo', 'briznas', 'chinas', 'flores'), 'sq')
def m15(E, t, d):
    """A la altura de los ojos de la gallina: tu cabeza asoma por abajo, sube y sigue subiendo hasta mirarla desde arriba."""
    s = E.s; e = me(.15, .62, en(t, .1, d * .95) ** 1.15); E.tam(s, e); s.en(gx - .20 + .20 * e, gy + .10, 0, 180); k = en(t, d * .5, d * .8); s.pose(braI=(6, 9), braD=(6, 9), antI=16, antD=16, tor=(-3, 0), cab=(me(-24, 26, en(t, d * .25, d * .9)), 0)); s.cara(susto=.35 * (1 - k), enfado=.35 * k, parp=parpadeo(t, d * .42), pena=.3 * (1 - k)); v = en(t, d * .3, d * .9); _cara(E, t, me(0, -14, v), me(0, -34, v), me(-.80, -.86, v), ala=10 + 10 * v)
    luz3(E, (gx - .1, gy, .2), 1.2, .5, h=.6); q = su(t / d); microcam(E, (gx - me(.95, 1.10, q), gy - me(1.30, 1.45, q), me(.40, .62, q)), (gx - .34, gy + .1, me(.56, .84, q)), me(26, 34, q), me(0, 3, q), 1.7, 8)


def p16(E): E.base('dia', ('mundo', 'briznas', 'flores'), 'sqn')
def m16(E, t, d):
    """Desde el suelo: las botas aplastan la hierba, la gallina se aparta corriendo y tu no paras de subir."""
    s = E.s; q = su(t / d); e = me(.55, 1.7, en(t, 0, d)); E.tam(s, e); w = math.sin(t * 34) * .6; s.en(gx - .30, gy + .1, 0, 0); s.pose(braI=(10, 12 + 8 * q), braD=(10, 12 + 8 * q), antI=20, antD=20, tor=(-5, w), cab=(8, 0)); s.cara(susto=.5, boca=.3); n = E.n; E.tam(n, me(.09, .5, q)); quieto(n, gx + .05, gy - .42 - .25 * q, 60, t, braI=(150, 24), braD=(150, 24), cab=(-26, 0)); n.cara(boca=.9, susto=.5)
    f = t * 26; gallina(E, gx + .05 + .75 * t, gy + .42 + .08 * t, 10, 1.15, tor=10, cab=-10, ala=60 + 22 * math.sin(t * 36), pI=34 * math.sin(f), pD=-34 * math.sin(f)); E.plumas(t, (gx + .3, gy + .5, .5), (.6, .3), .5)
    luz3(E, (gx - .3, gy), 1.1, me(.8, 1.4, q), h=1.); E.mira(Vector((gx + me(2.6, 5.2, q), gy - me(.80, 1.7, q), me(.20, .30, q))) + temblor(t, .012), (gx - .25, gy + .1, me(.62, 1.70, q)), me(42, 46, q), me(-4, 3, q))


def p17(E): E.base('dia', ('mundo',), 'sa')
def m17(E, t, d):
    """La arana vuelve a la carga y se topa con la punta de tu bota."""
    s = E.s; q = su(t / d); E.tam(s, me(2.6, 3.4, q)); s.en(-1.55, .1, 0, 0); s.pose(musI=(0, 5), musD=(0, 5), braI=(4, 8), braD=(4, 8)); c = d * .42; b = golpe(t, c, .35) if t >= c else 0; x = me(2.6, -.10, min(1, t / c) ** 1.2) + .75 * sal((t - c) / .4) * (t >= c); arana(E, x, .32, 176, 1.5, z=.30 * math.sin(math.pi * max(0, min(1, (t - c) / .4))), f=t * 24, k=1.1 if t < c else .5, cuerpo=0 if t < c else 38 * en(t, c, c + .2) * (1 - .5 * en(t, c + .4, c + .7)), alza=.9 * en(t, c, c + .15), cab=(-10, 0)); E.pol.en(E.cam, t - c)
    foco(E.k1, (2.6, 2.2, 3.2), (0, .1, .5), 260, CAL, 1.8); foco(E.k2, (1.6, -2., 2.), (0, .1, .6), 120, FRI, 1.8); foco(E.k3, (-3.6, -1.8, 4.), (-.6, 0, 1.), 200, FRI, 1.4); E.mira(Vector((me(3.6, 3.9, q), me(5.9, 5.7, q), me(.60, .50, q))) + temblor(t, .008 + .06 * golpe(t, c, .3)), (-.30, .1, me(2.35, 2.85, q)), me(24, 23, q), me(-5, -1, q))


def p18(E): E.base('dia', ('mundo', 'nubes'), 'snbc')
def m18(E, t, d):
    """Desde la calle: tu cabeza sale por encima del tejado de una casa, con el nino de pie en la palma de tu mano."""
    s = E.s; k = en(t, -.1, d * .9); e = me(3.6, 9.5, k); E.tam(s, e); s.en(*ALTO, 0, -84); s.pose(braD=(68, -6), antD=44, braI=(6, 14), antI=16, tor=(-4, 0), cab=(20, -16)); s.cara(susto=.8, boca=.5, parp=parpadeo(t, d * .6)); _palma(E, 180); E.n.pose(braI=(156, 26), braD=(156, 26), cab=(-10, 0)); E.n.cara(boca=1, susto=.4)
    for i, (z, x, y) in enumerate(((E.b, .2, -1.1), (E.c, -1.0, .9))): quieto(z, x, y, 104 + 10 * i, t, x, cab=(-34, 0), tor=(-8, 0), braI=(40 + 90 * i, 20), braD=(40, 20))
    foco(E.k1, (ALTO[0] + 5, ALTO[1] - 8, 12.), (*ALTO, 11.), 3000, CAL, 4.); q = su(t / d); E.mira(Vector((me(2.2, 2.8, q), me(-5.6, -6.4, q), me(1.3, 1.1, q))) + temblor(t, .02), (ALTO[0], ALTO[1], me(6.4, 10.4, q)), me(46, 52, q), me(-3, 3, q))


ALTO = (-5.6, 13.6)      # donde estas cuando ya eres un gigante, detras de la casa
def _palma(E, g): bpy.context.view_layer.update(); H = E.s.manoD.matrix_world.translation; n = E.n; E.tam(n, 1.15); n.en(H.x, H.y - .1, H.z + .32 * E.s.raiz.scale[0] / 7.6 - camino(H.x, H.y), g)
def p19(E): E.base('dia', ('mundo', 'nubes'), 'snpbcdefg')
def m19(E, t, d):
    """Desde tus ojos: tu mano con el nino, un tejado y en la calle toda la aldea mirando hacia arriba."""
    s = E.s; q = su(t / d); E.tam(s, 9.5); s.en(*ALTO, 0, -84); s.pose(braD=(50 + 2 * math.sin(t * 2), 6), antD=50, braI=(18, 12), antI=30, tor=(10, 0), cab=(34, 0)); _palma(E, -84 + 30 * math.sin(t * 2)); [setattr(o, 'hide_render', True) for o in [s.j['cab']] + list(s.j['cab'].children_recursive)]; E.n.pose(cab=(30, 0), tor=(16, 0), braI=(20, 14), braD=(20, 14)); E.n.cara(susto=.6)
    for i, (z, x, y) in enumerate(((E.p, -4.4, .1), (E.b, -5.6, .9), (E.c, -3.2, -.9), (E.d, -6.7, -.5), (E.e, -2.4, .8), (E.f, -5.4, -1.3), (E.g, -7.6, .9))): quieto(z, x, y, 92, t, i, cab=(-46, 0), tor=(-14, 0), braI=(me(8, 130, en(t, .2 + .08 * i, .5 + .08 * i)), 24), braD=(8, 8)); z.cara(susto=en(t, .2 + .08 * i, .4 + .08 * i), boca=.7 * en(t, .3 + .08 * i, .5 + .08 * i))
    foco(E.k4, (ALTO[0] + 4, ALTO[1] - 2, 19.), (ALTO[0], ALTO[1] - 4, 11.), 1500, CAL, 3.); E.mira(Vector((-5.0, me(2.9, 2.4, q), me(15.5, 13.0, q))), (-5.0, me(-1.0, -.7, q), 0), me(34, 33, q), me(6, -3, q))



def p20(E): E.base('dia', ('mundo', 'nubes', 'pan'), 'spbcd')
def m20(E, t, d):
    """El mismo encuadre del principio: tu bota cae detras del panadero, todos menguan y el vuelve a empezar."""
    s = E.s; E.tam(s, 7.6); c = d * .30; b = 1 - en(t, c - .28, c); s.en(-4.9, 1.0, 0, 0); s.pose(musD=(26 * b, 3), musI=(-6 * b, 3), braI=(4, 8), braD=(4, 8)); p = E.p; e = baja(t, c + .1, d, 1.34, 1.13, 3); E.tam(p, e); w = math.sin(t * 44); k = en(t, c, c + .25); p.en(.012 * w * k + .10 * golpe(t, c, .3) * (t >= c), 0, .10 * math.sin(math.pi * max(0, min(1, (t - c) / .22))), me(150, 0, en(t, c * .2, c + .05))); p.pose(braI=(me(10, 96, k) + 8 * w * k, me(8, 34, k)), braD=(me(60, 96, k) - 8 * w * k, me(8, 34, k)), antI=me(16, 50, k), antD=50, musI=(4 * w * k, 7), musD=(-4 * w * k, 7), tor=(me(-12, -6, k), 5 * w * k), cab=(me(-34, -4, k), 7 * w * k)); p.cara(susto=1, pena=1, boca=me(.4, 1, k))
    bpy.context.view_layer.update(); H = p.manoD.matrix_world.translation; E.pan.location = (H.x + .10, H.y, H.z); E.pan.rotation_euler = (0, 0, .5)
    for z, x, y, f, a, x0, y0 in ((E.b, .5, .62, .34, 0, -.7, 1.7), (E.c, .3, -.60, .20, 2, -.9, -1.55), (E.d, -.7, 1.05, .50, 4, -1.9, 1.1)): E.tam(z, baja(t, c + .05, d, 1., f, 3)); r = en(t, c + .1, c + .5); u = en(t, c + .1, d); x, y = me(x0, x, u), me(y0, y, u); quieto(z, x, y, me(180, 8, r), t, a, cab=(me(-40, 0, r), 0), tor=(-6, 0)); r > 0 and corre(z, t * 26 + a, .5 * r, braI=(me(8, 150, r), me(7, 30, r)), braD=(me(8, 150, r), me(7, 30, r)), tor=(me(-6, 16, r), 0), cab=(me(-40, -6, r), 0)); z.cara(susto=1, pena=.8, boca=.9)
    E.pol.en(E.cam, t - c); luz3(E, (0, 0), .9); foco(E.k4, (.8, -1.6, 1.4), (-1.6, 0, 1.0), 120, FRI, 1.4); q = su(t / d); E.mira(Vector((me(5.6, 4.2, q), me(-1.3, -1.0, q), me(1.0, 1.35, q))) + temblor(t, .012 + .09 * golpe(t, c, .4)), (-.2, 0, me(1.75, 1.42, q)), me(34, 27, q), me(3, -3, q))


def camino(x, y): return miedo.camino(x, y)
PLANOS = {'p%02d' % k: (globals()['p%02d' % k], globals()['m%02d' % k]) for k in range(1, 21)}
