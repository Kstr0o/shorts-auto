# En esta aldea se cumple todo lo que dices. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import decir
from comun import *
import comun
from decir import Q, rad

FRASES = ["In this village, whatever you say comes true.", "Somebody said it's raining cats and dogs.", "So now nobody talks.", "But you just got here. And you're so hungry, you could eat a horse.", "And now there's a horse. On your plate.",
          "So you say, great. What's next, a dragon?", "And next is a dragon.", "So you promise. My lips are sealed.", "And now you can't open your mouth.", "And the dragon can.", "So you grab a sign. And you write,", "let's start over."]
PAUSA = [.25, .3, .35, .35, .4, .35, .4, .3, .35, .4, .6, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11)]
ENTRA = [0, (0, 1.03, 0), 1, (1, 1.10, 0), 2, 3, (3, .73, 0), (3, 1.90, 0), 4, (4, .72, 0), 5, (5, .71, 0), 6, 7, (7, .66, 0), 8, 9, 10, (10, .70, 0), 11]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .8)
construir = decir.Decir
CAL, FRI, NAR, MOR = (255, 226, 190), (190, 214, 255), (255, 150, 70), (206, 150, 255)
TAPA = dict(braI=(69, 0, -38), antI=91, braD=(69, 0, -38), antD=91)              # las dos manos en la boca
TAPAS = dict(braI=(63, 3, -42), antI=87, braD=(63, 3, -42), antD=87)            # lo mismo, en ti


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def quieto(s, x, y, g, t, f=0., **p): r = math.sin(t * 2.2 + f); s.en(x, y, 0, g); d = dict(braI=(8 + 3 * r, 7), braD=(8 - 3 * r, 7), antI=16, antD=16, tor=(2 + 1.5 * r, 0), cab=(3 * r, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def corre(s, f, k=1., **p): s_ = math.sin(f) * k; d = dict(musI=50 * s_, musD=-50 * s_, braI=(-54 * s_ + 14, 8), braD=(54 * s_ + 14, 8), antI=30, antD=30, tor=(16, 6 * s_), cab=(-6, -6 * s_)); d.update(p); s.pose(**d)
def mez(A, B, k): return {n: tuple(me(p, q, k) for p, q in zip(*(((*v,) if isinstance(v, tuple) else (v,)) + (0,) * (3 - (len(v) if isinstance(v, tuple) else 1)) for v in (A.get(n, 0), B.get(n, 0))))) for n in {*A, *B}}
def habla(t, f=17.): return .25 + .75 * abs(math.sin(t * f) * math.sin(t * f * .37 + 1))
GATOS = lambda *n: ['g%d' % k for k in n]


def p01(E): E.base('dia', ('mundo', 'nubes'), ['p', 'b', 'n', 'c', *GATOS(*range(14))])
def m01(E, t, d):
    """Llueven gatos. Al panadero ya le ha caido uno en el sombrero: se tapa la boca con las dos manos y te mira."""
    p, b, n, c = E.p, E.b, E.n, E.c; w = math.sin(t * 17); quieto(p, 0, 0, -8, t, 0, **TAPA, tor=(-3 + 2 * w, 2 * w), cab=(-5, 5 * math.sin(t * 9))); p.cara(susto=.9, pena=.8, parp=parpadeo(t, .55))
    q = E.ga[0]; q.en(.02, 0, 2.03 + .02 * abs(w), 0); q.pose(aplasta=.35 + .1 * w, abre=.55, f=t * 9, cab=(12, 26 * math.sin(t * 5)), cola=(-30, -30))
    b.en(-2.1 + .4 * t, 1.5 - 1.5 * t, 0, -62); corre(b, t * 17, .8, braI=(158, 16), braD=(158, 16), antI=40, antD=40); b.cara(susto=1, boca=.6); quieto(n, -1.0, -1.35, 20, t, 2, braI=(150 + 14 * w, 24), braD=(150 - 14 * w, 24), cab=(-26, 0)); n.cara(boca=1, susto=.4)
    quieto(c, -2.7, -.9, 14, t, 3, **TAPA, cab=(-14, 0)); c.cara(susto=.9)
    for i, (x, y, tl, g, va) in enumerate(((.95, 1.05, .22, 40, 1.), (1.25, -1.36, .46, 150, 0), (-.6, 1.25, .34, 100, 0), (-1.4, -.45, .10, 10, 0), (.4, -1.35, .70, 200, 0), (-1.9, .75, .52, 20, 0), (-3.2, 1.6, .3, 0, .8), (-3.8, -1.7, .62, 40, 0), (.55, .95, .95, 150, 0), (-.9, .55, .86, 0, 0), (-4.6, .3, .18, 0, 1.), (-2.6, -1.9, .95, 60, 0), (1.5, .45, 1.2, 20, 0)), 1): E.cae(i, t, x, y, tl, g, va=va, v=5.2)
    luz3(E, (0, 0), 1.3); q = su(t / d); E.mira(Vector((me(4.7, 4.2, q), me(-1.0, -.8, q), me(1.05, 1.15, q))) + temblor(t, .012), (0, .02, me(1.82, 1.78, q)), 25, me(-4, 1, q))


def p02(E): E.base('dia', ('mundo', 'nubes'), ['v', 'h', 'c', *GATOS(*range(9))])
def m02(E, t, d):
    """Cayendo con los gatos: abajo, tres vecinos con la boca tapada te miran y se hacen cada vez mas grandes."""
    for i, (s, x, y, g) in enumerate(((E.v, .15, -.72, 8), (E.h, .10, .74, -8), (E.c, -1.25, .02, 0))): quieto(s, x, y, g, t, i, **TAPA, cab=(-46 + 3 * math.sin(t * 9 + i), 0), tor=(-10, 0)); s.cara(susto=.9, parp=parpadeo(t, .3 + .1 * i))
    z = me(8.6, 4.5, (t / d) ** 1.3)
    for i, (x, y, b, g) in enumerate(((.75, 1.25, 2.9, -28), (.35, -1.45, 3.1, 14), (1.75, -.55, 3.9, 6), (-1.3, 1.5, 4.4, 10), (-1.6, -1.35, 4.8, -14), (-2.9, .45, 5.4, 0), (1.5, 1.9, 4.6, -40), (1.3, -2.2, 5.2, 30), (-3.5, -1.9, 6.0, 20))): q = E.ga[i]; h = z - b; q.en(x, y, max(0, h), g + 24 * t); q.pose(abre=1. if h > 0 else .1, f=t * 15 + 2 * i, giro=(12 * math.sin(t * 6 + i), 10 * math.sin(t * 5 + i), 0) if h > 0 else (0, 0, 0), cab=(-44, 16 * math.sin(t * 4 + i)))
    luz3(E, (0, 0), 1.3, h=1.7); foco(E.k4, (3, 1, z + 2), (.5, 0, z - 2), 160, CAL, 1.5); E.mira(Vector((2.35, .05, z)) + temblor(t, .02), (me(-.15, -.05, t / d), 0, me(.9, 1.35, t / d)), 23, me(-12, 7, su(t / d)))


def _bocazas(E, t, k):
    """El que lo dijo: dedo en alto, tan contento, con gatos hasta en los hombros. k: cuanto lo aplasta el perro."""
    v = E.v; v.en(0, 0, 0, 0); v.raiz.scale = (1 + .25 * k, 1 + .25 * k, 1 - .52 * k); v.pose(braD=(me(150 + 8 * math.sin(t * 11), 30, k), 8), antD=me(6, 40, k), braI=(20, me(14, 60, k)), antI=50 * (1 - k), tor=(-4 + 14 * k, 0), cab=(-6 + 14 * k, 8 * math.sin(t * 5) * (1 - k)), musI=(0, 4 + 20 * k), musD=(0, 4 + 20 * k)); v.cara(boca=me(habla(t), .7, k), susto=k, parp=.9 * (k > .5), pena=k)
    for i, (x, y, z, g) in enumerate(((.62, .72, 0, -30), (.7, -.66, 0, 24), (-.55, 1.05, 0, -10), (-.6, -1.1, 0, 10), (1.15, .1, 0, 0))): q = E.ga[i]; q.en(x, y, z, g); q.pose(cab=(-24 + 50 * k * (i % 2), 18 * math.sin(t * 2.4 + i)), cola=(-30 + 20 * math.sin(t * 5 + i), -40))
def p03(E): E.base('dia', ('mundo', 'nubes'), ['v', 'b', 'c', 'w', *GATOS(*range(9))])
def m03(E, t, d):
    """Dedo en alto, lo dice; los gatos le caen alrededor."""
    _bocazas(E, t, 0); E.w.ver(False); [E.cae(i, t, x, y, tl, g, v=6.) for i, x, y, tl, g in ((5, -1.6, .5, .25, 0), (6, -1.2, -.6, .7, 40), (7, -.1, 1.15, 1.0, -30), (8, .2, -1.2, 1.25, 30))]; quieto(E.b, -2.6, 1.3, -20, t, 1, **TAPA); E.b.cara(susto=.9); quieto(E.c, -2.7, -1.2, 20, t, 2, **TAPA); E.c.cara(susto=.9)
    luz3(E, (0, 0), 1.2); q = su(t / d); E.mira(Vector((me(3.9, 3.3, q), me(.9, .6, q), me(1.25, 1.45, q))) + temblor(t, .008), (0, 0, me(1.55, 1.65, q)), 27, me(3, -1, q))


def p04(E): E.base('dia', ('mundo', 'nubes'), ['v', 'b', 'c', 'w', *GATOS(*range(5))])
def m04(E, t, d):
    """Y el perro le cae encima."""
    G = d * .30; u = t - G; k = en(t, G - .01, G + .06) * (1 - .25 * sal(u / .4) * (u > .06)); _bocazas(E, t + 1.3, k); w = E.w; z = 2.02 - .98 * k; w.en(-.05, 0, z + max(0, -u) * 9 + max(0, 1.3 * u - 5 * u * u), 90); r = math.sin(t * 24)
    w.pose(sienta=en(u, 0, .1), p0=40 * (u < 0) * r, p1=-40 * (u < 0) * r, p2=40 * (u < 0) * r, p3=-40 * (u < 0) * r, cab=(-6, -60 * en(u, .12, .34), 14 * en(u, .3, .5)), cola=(30, 30 * math.sin(t * 26)), oreja=30 * (u < 0)); quieto(E.b, -2.6, 1.3, -20, t, 1, **TAPA); E.b.cara(susto=1); quieto(E.c, -2.7, -1.2, 20, t, 2, **TAPA); E.c.cara(susto=1)
    E.nube_de(u, (0, 0, .1), .7, .7); luz3(E, (0, 0), 1.2); q = su(t / d); E.mira(Vector((me(4.0, 3.5, q), me(-1.5, -1.2, q), .95)) + temblor(t, .008 + .10 * golpe(t, G, .3)), (0, 0, me(1.35, 1.10, q)), 27, me(-5, -2, q))


def p05(E): E.base('dia', ('mundo', 'nubes'), ['p', 'b', 'c', 'h', 'n', *GATOS(0, 1, 2)])
def m05(E, t, d):
    """Uno tras otro, se tapan la boca de golpe; luego, los ojos a un lado y a otro."""
    for i, (s, y, x) in enumerate(((E.h, .40, -1.0), (E.c, .80, 0), (E.p, .02, .05), (E.b, -.78, 0), (E.n, -.42, .75))): a = .08 + .11 * i; k = en(t, a, a + .13); quieto(s, x, y, -y * 6, t, i, **mez(dict(braI=(8, 7), braD=(8, 7), antI=16, antD=16), TAPA, k), tor=(-5 * math.sin(math.pi * k), 0), cab=(-6 * math.sin(math.pi * k), 0)); s.cara(susto=.3 + .6 * k, boca=.7 * (1 - k), mira=(1.1 * math.sin(max(0, t - .7) * 7), 0), parp=parpadeo(t, 1.05))
    for i, (x, y, g) in enumerate(((.95, .5, 170), (1.0, -.55, 190), (.75, 1.3, 180))): E.ga[i].en(x, y, 0, g); E.ga[i].pose(cola=(-20 + 20 * math.sin(t * 4 + i), -40), cab=(-30, 10 * math.sin(t * 2 + i)))
    luz3(E, (0, 0), 1.2); q = su(t / d); E.mira((me(4.8, 4.4, q), me(.5, .1, q), me(1.5, 1.45, q)), (0, 0, me(1.35, 1.42, q)), 23, me(2, 0, q))


def p06(E): E.base('dia', ('mundo', 'nubes'), ['s', 'b', 'c', 'p', *GATOS(0, 1, 2, 3)])
def m06(E, t, d):
    """Llegas saludando a todo el mundo; a los lados te hacen que no con los brazos."""
    s = E.s; f = t * 11; x = -2.2 + 1.7 * t; w = math.sin(t * 15); s.en(x, 0, .03 * abs(math.sin(f)), 0); anda(s, f, 1.1, braD=(158 + 0 * w, 16 + 22 * w), antD=14, tor=(2, 0), cab=(-6, 14 * math.sin(t * 4))); s.cara(boca=.8, parp=.0)
    for i, (q, a, y, g) in enumerate(((E.b, .5, 1.15, -60), (E.c, -.6, -1.25, 50), (E.p, -1.7, 1.5, -40))): v = math.sin(t * 17 + i); quieto(q, a, y, g, t, i, braI=(92, 20 * v - 6), braD=(92, -20 * v - 6), antI=50, antD=50, cab=(0, 24 * math.sin(t * 13 + i)), tor=(6, 0)); q.cara(susto=.9, pena=1)
    for i, (a, y, g) in enumerate(((.9, -.75, 160), (1.2, .7, 200), (-1.2, .9, 0), (-3.4, -.6, 20))): E.ga[i].en(a, y, 0, g); E.ga[i].pose(cola=(-20 + 20 * math.sin(t * 4 + i), -40), cab=(-20, 14 * math.sin(t * 2 + i)))
    luz3(E, (x, 0), 1.2); q = su(t / d); E.mira(Vector((x + me(3.7, 3.2, q), me(-.75, -.5, q), me(1.2, 1.35, q))) + temblor(t, .01), (x, .02, me(1.42, 1.50, q)), 25, me(-3, 1, q))


def _mesa(E, t, x=1.35, **p):
    """Tu, de pie a la mesa, mirando hacia -x."""
    s = E.s; s.en(x, 0, 0, 180); s.pose(**p); E.plato.location = (.42, 0, 1.0 - .0625)
    E.mesa.location = (0, 0, -.0625)
def p07(E): E.base('dia', ('mundo', 'nubes', 'mesa', 'plato'), 'sbcp')
def m07(E, t, d):
    """A la mesa, con el plato vacio: te frotas la tripa y lo dices. Detras, ellos echan a correr hacia ti."""
    w = math.sin(t * 13); _mesa(E, t, braI=(-14 + 4 * w, -22, -37), antI=83, braD=(-14 - 4 * w, -22, -37), antD=83, tor=(4, 4 * w), cab=(me(14, -14, en(t, .3, .6)), 6 * math.sin(t * 6))); E.s.cara(boca=habla(t), pena=.9, parp=parpadeo(t, .25))
    for i, (q, a, y) in enumerate(((E.b, 5.6, 1.25), (E.c, 6.4, -1.1), (E.p, 7.6, .5))): k = en(t, d * .35, d * .6); q.en(a - 2.2 * max(0, t - d * .4), y, 0, 180); (corre(q, t * 17 + i, k, braI=(me(20, 96, k), 10), braD=(me(20, 96, k), 10)) if k > .01 else quieto(q, a, y, 180, t, i)); q.cara(susto=k, boca=.0)
    luz3(E, (1.2, 0), 1.15, 1., FRI, CAL); foco(E.k1, (-1.6, -1.8, 3.0), (1.3, 0, 1.5), 210, CAL, 1.4); q = su(t / d); E.mira(Vector((me(-2.0, -1.5, q), me(.55, .35, q), me(1.75, 1.7, q))) + temblor(t, .006), (1.2, 0, me(1.36, 1.42, q)), 27, me(-3, 0, q))


def p08(E): E.base('dia', ('mundo', 'nubes', 'mesa', 'plato'), 'sbcp')
def m08(E, t, d):
    """Se te tiran encima para callarte. Llegan tarde."""
    k = en(t, d * .34, d * .5); _mesa(E, t, braI=(20, 10), braD=(me(30, 74, k), 0, -20 * k), antI=30, antD=me(60, 40, k), tor=(me(4, 12, k), 0), cab=(me(-8, 6, k), 6 * math.sin(t * 5))); E.s.cara(boca=habla(t) * (t < d * .7), parp=.0)
    for i, (q, a, y, h) in enumerate(((E.b, 4.4, .75, 1.), (E.c, 4.9, -.8, .85), (E.p, 5.8, .1, 1.1))):
        u = max(0, t - .04 * i); X = a - 2.7 * u; z = max(0, h * math.sin(math.pi * min(1, u / (d * 1.25)))) * .55; q.en(X, y * (1 - .5 * u), z, 180); q.pose(cuerpo=58 * en(u, 0, .35), braI=(168, 12), braD=(168, 12), antI=6, antD=6, musI=(-16, 8), musD=(-30, 8), cab=(-46, 0)); q.cara(susto=1, boca=.9, pena=.6)
    luz3(E, (1.8, 0), 1.2); q = su(t / d); E.mira(Vector((me(.2, .4, q), me(-4.3, -3.9, q), me(1.2, 1.3, q))) + temblor(t, .01), (me(2.0, 1.65, q), 0, me(1.42, 1.48, q)), 23, me(4, -2, q))


def _jaco(E, t, z=0., **p):
    """El caballo, de pie en la mesa, cara a ti."""
    k = E.k; k.en(-.35, 0, 1.0 - .0625 + z, 0); d = dict(cue=40, cab=24, mastica=.5 + .5 * math.sin(t * 15), cola=(24, 30 * math.sin(t * 3)), orejas=8 * math.sin(t * 7)); d.update(p); k.pose(**d); k.cara(sueno=.75)
def muerde(E, p):
    """Corre el caballo lo justo para que su boca caiga encima de p."""
    bpy.context.view_layer.update(); b = E.k.j['jaw'].matrix_world @ Vector((3.5 * Q, 0, 0)); E.k.raiz.location.x += p[0] - b.x; E.k.raiz.location.y += p[1] - b.y
def p09(E): E.base('dia', ('mundo', 'nubes', 'mesa', 'plato'), 'skc')
def m09(E, t, d):
    """Puf: un caballo de pie en la mesa, nariz con nariz contigo."""
    G = .10; u = t - G; E.k.ver(u >= 0); z = max(0, .9 * u - 5 * u * u) if u >= 0 else 0; m = .06 * golpe(t, G, .3) * math.cos(u * 40) if u > 0 else 0; k = en(t, G, G + .16); _mesa(E, t, x=1.62 + .16 * k, braI=(me(20, 70, k), me(10, 50, k)), braD=(me(30, 70, k), me(0, 50, k)), antI=me(30, 60, k), antD=me(40, 60, k), tor=(me(10, -12, k), 0), cab=(me(0, -6, k), 0), musD=(-16 * k, 4)); E.s.cara(susto=k, boca=.6 * k, parp=parpadeo(t, .7))
    if u >= 0: _jaco(E, t, z, cue=me(20, 44, en(u, .25, .55)), cab=me(10, 26, en(u, .25, .55)), mastica=0. if u < .5 else .5 + .5 * math.sin(t * 15))
    E.mesa.scale = (1 + m, 1 + m, 1 - m); quieto(E.c, 3.6, 1.7, 200, t, 0, **TAPA); E.c.cara(susto=1); E.nube_de(u, (-.3, .9, 1.0), .55, .6); luz3(E, (.6, -.8), 1.3); foco(E.k1, (1.6, -3.2, 3.4), (.4, 0, 1.6), 230, CAL, 1.6); q = su(t / d); E.mira(Vector((me(.85, 1.0, q), me(-5.0, -4.5, q), me(1.45, 1.6, q))) + temblor(t, .008 + .06 * golpe(t, G, .3)), (me(.75, .88, q), 0, me(1.45, 1.6, q)), 23, me(3, -2, q))


def p10(E): E.base('dia', ('mundo', 'nubes', 'mesa', 'plato'), 'sk')
def m10(E, t, d):
    """El casco aparta el aire, baja y te parte el plato."""
    G = d * .40; a = en(t, .0, G * .6) * (1 - en(t, G - .07, G)); _jaco(E, t, 0, p0=52 * a, p1=0, cue=me(36, 30, a), cab=20, mastica=.2); E.k.raiz.location.x = -.24; _mesa(E, t, x=1.75, braI=(70, 50), braD=(70, 50), antI=60, antD=60, tor=(-6 - 10 * golpe(t, G, .4), 0), cab=(14, 0)); E.s.cara(susto=1, boca=.5, pena=.8 * (t > G)); E.plato.location = (.42, -.20, .9375); E.rompe(t - G, (.42, -.20, .95)); m = .05 * golpe(t, G, .25); E.mesa.scale = (1, 1, 1 - m)
    foco(E.k1, (2.0, -2.2, 2.6), (.3, .1, 1.1), 170, CAL, 1.); foco(E.k2, (-.6, -2.4, 1.8), (.4, .1, 1.1), 80, FRI, 1.2); foco(E.k3, (1.2, 2.4, 3.), (.4, 0, 1.3), 120, FRI, 1.); q = su(t / d); E.mira(Vector((me(1.0, .85, q), me(-1.9, -1.65, q), me(1.42, 1.34, q))) + temblor(t, .004 + .05 * golpe(t, G, .25)), (.50, .1, me(1.22, 1.20, q)), 24, me(-5, -2, q))


def p11(E): E.base('dia', ('mundo', 'nubes', 'mesa'), 'skc')
def m11(E, t, d):
    """Tu, harto; el caballo te mastica el pelo."""
    _mesa(E, t, x=1.28, braI=(66, -8, -52), antI=72, braD=(60, -8, -52), antD=76, tor=(-2, 0), cab=(me(0, -8, en(t, .5, .75)), 10 * math.sin(t * 3))); E.s.cara(boca=habla(t), parp=.55, enfado=.5, mira=.9 * en(t, .45, .6)); w = math.sin(t * 15); _jaco(E, t, 0, cue=92 + 3 * w, cab=-34 + 7 * w, gira=-14, mastica=.5 + .5 * w); muerde(E, (1.18, .04, 0)); quieto(E.c, 4.2, -1.3, 170, t, 0, **TAPA); E.c.cara(susto=1)
    foco(E.k1, (-1.4, -2.2, 3.0), (1.2, 0, 1.6), 200, CAL, 1.2); foco(E.k2, (-1.2, 2.2, 2.0), (1.2, 0, 1.6), 90, FRI, 1.4); foco(E.k3, (3.2, 1.2, 3.4), (1.2, 0, 1.7), 150, FRI, 1.); q = su(t / d); E.mira(Vector((me(-1.3, -1.0, q), me(-1.75, -1.5, q), me(1.65, 1.72, q))) + temblor(t, .004), (me(1.0, 1.05, q), .06, me(1.62, 1.68, q)), 30, me(-3, 1, q))


def p12(E): E.base('dia', ('mundo', 'nubes'), 'nbpd')
def m12(E, t, d):
    """El nino, el panadero y el pescador miran al cielo: algo enorme baja hacia ellos y les tapa el sol."""
    k = en(t, d * .10, d * .34)
    for i, (s, x, y, g) in enumerate(((E.n, 0, -.10, 180), (E.p, -.55, .72, 184), (E.b, -.65, -.85, 176))): quieto(s, x, y, g, t, i, **mez(TAPA, dict(braI=(162, 30), braD=(162, 30), antI=66, antD=66), k if i else 0), tor=(-10 * k, 0), cab=(-30 * k, 0)); s.cara(susto=1)
    u = t / d; D = E.d; D.en(me(-20, -5.6, u ** .8), me(3, .7, u), me(13, 5.0, u), me(-12, -6, u)); a = math.sin(t * 9); D.pose(cue=(6, 4, 0, -4, -6), cab=8, jaw=10 + 26 * en(t, d * .5, d), ala=18 + 34 * a, punta=14 - 40 * a, plie=6, pata=40); D.cara()
    luz3(E, (0, 0), me(1.2, .55, en(t, d * .4, d))); q = su(u); E.mira(Vector((me(3.4, 3.1, q), me(-.5, -.3, q), me(.75, .7, q))) + temblor(t, .01 + .02 * u), (-1.2, .05, me(1.85, 2.25, q)), 22, me(-4, 3, q))


def _posa(E, t, g=0., x=-6.4, y=.0, **p): D = E.d; w = math.sin(t * 3); d = dict(cue=(-40, -32, 8, 36, 36), cab=4, jaw=6 + 4 * w, ala=44 + 4 * w, punta=40, plie=16, cola=9); d.update(p); D.en(x, y, 0, g); D.pose(**d); D.cara()
def p13(E): E.base('dia', ('mundo', 'nubes', 'mesa'), 'skd')
def m13(E, t, d):
    """Aterriza detras de la mesa: temblor, polvo, alas abiertas."""
    G = d * .22; u = t - G; k = en(t, G - .16, G + .02); r = golpe(t, G, .3); _posa(E, t, 6, -4.9, -1.25, cue=(me(-20, -42, en(u, 0, .4)), me(-16, -32, en(u, 0, .4)), 8, me(20, 38, en(u, .05, .45)), me(20, 32, en(u, .05, .45))), jaw=me(4, 40, en(u, .25, .45)) * (1 - .5 * en(u, .9, 1.1)), ala=me(84, 46, en(u, -.1, .35)) + 4 * math.sin(t * 4), punta=me(10, 40, en(u, 0, .4)), alto=-14 * r); E.d.raiz.location.z += (1 - k) * 5.5 * max(0, -u) * 3
    h = .22 * abs(math.sin(min(1, max(0, u) / .3) * math.pi)) * (u > 0); _mesa(E, t, x=1.5, **mez(dict(braI=(66, -8, -52), antI=72, braD=(60, -8, -52), antD=76), dict(braI=(150, 30), braD=(150, 30), antI=30, antD=30, tor=(-6, 0), cab=(-14, 0)), en(u, -.06, .26)), musI=(10 * r, 6), musD=(-10 * r, 6)); E.s.raiz.location.z += h; E.s.cara(susto=1, boca=.6); _jaco(E, t, h * .9, cue=me(30, -8, en(u, 0, .2)), cab=-10, gira=30 * math.sin(t * 9) * (u > .3), mastica=0, orejas=-20); E.k.raiz.rotation_euler.z = rad(180 * en(u, .10, .34)); E.mesa.location.z = -.0625 + h * .8
    E.nube_de(u, (-5.2, -1.2, .0), 2.2, 1.9); luz3(E, (.6, 0), 1.); foco(E.k4, (-.6, -4.6, 5.0), (-4.4, -1.2, 2.8), 700, CAL, 2.4); foco(E.k3, (-10, 3, 6), (-6, 0, 3), 600, MOR, 2.); q = su(t / d); E.mira(Vector((me(5.4, 4.8, q), me(-.5, -.3, q), me(1.0, 1.15, q))) + temblor(t, .01 + .20 * r), (-3.0, -.52, me(2.15, 2.3, q)), 21, me(4, -1, q))


def p14(E): E.base('dia', ('mundo', 'nubes'), 'sbcphd')
def m14(E, t, d):
    """Todos encima de ti haciendote callar; tu, la mano en alto, lo juras."""
    s = E.s; k = en(t, .10, .32); s.en(0, 0, 0, 0); s.pose(braD=(me(30, 112, k), me(8, 26, k)), antD=me(20, 66, k), braI=(48, -14, -40), antI=70, tor=(-4, 0), cab=(-3, 6 * math.sin(t * 7))); s.cara(boca=habla(t) * (t > .2), pena=1, susto=.5); E.suda(s, t, .8)
    for i, (q, x, y, g) in enumerate(((E.b, -.35, .92, -52), (E.c, -.40, -.95, 54), (E.p, .42, 1.30, -112), (E.h, .40, -1.34, 114))): w = math.sin(t * 15 + i); quieto(q, x, y, g, t, i, braD=(66 + 5 * w, 4, -34), antD=88, braI=(80 + 10 * w, 4), antI=16, tor=(10, 0), cab=(2, 0)); q.cara(enfado=1, susto=.3)
    _posa(E, t, 0, -8.6, 1.4, cue=(-46, -34, 6, 34, 34)); luz3(E, (0, 0), 1.2); foco(E.k4, (-4, -4, 6), (-8, 1, 4), 600, MOR, 2.); q = su(t / d); E.mira(Vector((me(3.7, 3.2, q), me(-.35, -.2, q), me(1.55, 1.6, q))) + temblor(t, .008), (0, 0, me(1.60, 1.68, q)), 22.5, me(-2, 1, q))


def p15(E): E.base('dia', ('mundo', 'nubes', 'cremallera'), 'sbd')
def m15(E, t, d):
    """Y la boca se te cierra con cremallera."""
    s = E.s; a, b = d * .30, d * .74; k = en(t, a, b); s.en(0, 0, 0, 0); s.pose(braD=(me(112, 40, en(t, d * .5, d * .8)), 26), antD=me(66, 40, en(t, d * .5, d * .8)), braI=(20, 10), antI=30, tor=(-2, 0), cab=(-2 - 6 * en(t, b, b + .1), me(-6, 6, k))); s.cara(boca=habla(t) * (1 - k) * (t < a + .1), susto=en(t, a, a + .15), pena=.5, mira=0, parp=parpadeo(t, .12)); E.cremallera(k, 50 * math.sin(t * 30) * (0 < k < 1)); quieto(E.b, -1.3, .8, -30, t, 0, **TAPA); E.b.cara(susto=1); _posa(E, t, 0, -9., -1.6)
    foco(E.k1, (2.2, 1.6, 2.7), (0, 0, 1.65), 120, CAL, .9); foco(E.k2, (2.0, -1.8, 1.8), (0, 0, 1.6), 50, FRI, 1.2); foco(E.k3, (-1.8, .8, 2.8), (0, 0, 1.7), 90, FRI, .8); q = su(t / d); E.mira(Vector((me(1.75, 1.45, q), me(-.42, -.22, q), me(1.62, 1.60, q))) + temblor(t, .003 + .02 * golpe(t, b, .2)), (.1, 0, me(1.60, 1.61, q)), 30, me(4, -1, q))


def p16(E): E.base('dia', ('mundo', 'nubes', 'cremallera'), 'spd')
def m16(E, t, d):
    """Tiras del tirador con las dos manos, con el pie contra nada. No se abre."""
    s = E.s; w = math.sin(t * 21); l = .5 + .5 * math.sin(t * 6.5); s.en(0, 0, 0, 0); s.pose(braI=(66 + 4 * w, 3, -40), antI=80 - 6 * w, braD=(66 - 4 * w, 3, -40), antD=80 + 6 * w, tor=(-8 - 12 * l, 6 * w), cab=(-4 + 14 * l, 7 * w), musI=(22, 14), musD=(-14, 14), panI=-10, panD=-16); s.cara(susto=.9, enfado=.4 * l, pena=.6 * (1 - l)); E.cremallera(1, 74); E.suda(s, t, 1.)
    p = E.p; quieto(p, -.95, .85, -40, t, 0, braI=(150, 24), braD=(150, 24), antI=60, antD=60, cab=(-6, 16 * math.sin(t * 9))); p.cara(susto=1, boca=.7, pena=1); _posa(E, t, 0, -6.4, -.6, cue=(-40, -26, 14, 38, me(26, 40, en(t, d * .4, d))), jaw=4)
    luz3(E, (0, 0), 1.2); foco(E.k4, (-2, -4, 5), (-6, 0, 3.4), 520, MOR, 2.); q = su(t / d); E.mira(Vector((me(2.7, 2.5, q), me(-1.15, -.8, q), me(1.35, 1.4, q))) + temblor(t, .012), (-.1, 0, me(1.55, 1.60, q)), 25, me(-6, 2, q))


def p17(E): E.base('dia', ('mundo', 'nubes'), 'd')
def m17(E, t, d):
    """El dragon abre la boca hasta que no cabe nada mas, y dentro se enciende."""
    k = en(t, d * .10, d * .62); D = E.d; _posa(E, t, 0, -6.4, 0, cue=(-30, -22, 20, 34, 20), cab=me(6, -16, k), jaw=me(4, 58, k) + 2 * math.sin(t * 31) * k, ala=50 + 6 * k); bpy.context.view_layer.update(); b = D.boca.matrix_world.translation; h = D.j['cab'].matrix_world.to_3x3() @ Vector((1, 0, -.25)); f = en(t, d * .24, d * .6)
    E.fuego(t, b - h * .5, h, .75 + .3 * f, f, .42, .30, 2.6); bombilla(E.b1, b - h * .15, 160 * f * llama(t), NAR); bombilla(E.b2, b + h * 1.0, 120 * f * llama(t, 2), NAR); foco(E.k1, b + Vector((3.4, 2.6, 2.2)), b, 260, CAL, 1.4); foco(E.k2, b + Vector((3., -2.8, .6)), b, 150, MOR, 1.6); foco(E.k3, b + Vector((-2.5, 1., 3.)), b, 300, FRI, 1.2)
    q = su(t / d); E.mira(Vector((b.x + me(3.5, 1.9, q), b.y + me(-.8, -.28, q), b.z + me(-.75, -.22, q))) + temblor(t, .006 + .03 * k), (b.x, b.y, b.z + me(.25, .10, q)), 26, me(-6, 2, q))


def _lleva(E, s, h=.0):
    """El cartel, cogido con las dos manos por el palo."""
    p = (E.mano(s, 'I') + E.mano(s, 'D')) / 2; E.car.location = p + Vector((0, 0, h)); return p
def p18(E): E.base('dia', ('mundo', 'nubes', 'cartel', 'cremallera'), 'sbd')
def m18(E, t, d):
    """Arrancas un cartel del suelo, corriendo, con el fuego detras."""
    s = E.s; G = d * .46; k = en(t, G, G + .16); E.cremallera(1, 20); E.escribe(0); a = en(t, 0, G * .7); x = me(-1.5, -.42, a); s.en(x, 0, 0, 0); f = t * 18; w = 1 - a
    s.pose(braI=(me(48, 118, k), -6), braD=(me(48, 118, k), -6), antI=me(10, 30, k), antD=me(10, 30, k), tor=(me(16, -14, k), 0), cab=(me(-20, 0, k), 0), musI=(50 * math.sin(f) * w + 16 * a, 6), musD=(-50 * math.sin(f) * w - 16 * a, 6), panI=-20 * a, alto=me(-1.5, 0, k)); s.cara(susto=.8, enfado=.6 * (1 - k)); h = _lleva(E, s); E.car.location.x += .34 * math.sin(math.pi * k) + .10 * (1 - k)
    if t < G: E.car.location = (.24, 0, .44)
    E.car.rotation_euler = (0, rad(4 * math.sin(t * 40) * (a > .9) * (1 - k)), 0); E.tie.P[:] = E.tie.P * 0 + np.array((.10, 0, .02)); E.tie.en(t - G); quieto(E.b, -1.7, 1.3, -20, t, 0, braI=(150, 24), braD=(150, 24), cab=(0, 20 * math.sin(t * 9))); E.b.cara(susto=1, pena=1)
    _posa(E, t, 0, -7.2, -.8, jaw=46, cab=-6); bpy.context.view_layer.update(); b = E.d.boca.matrix_world.translation; E.fuego(t, b, (1, 0, -.35), 1.6, 1, .6, .5); bombilla(E.b1, b + Vector((.6, 0, 0)), 300 * llama(t), NAR)
    luz3(E, (0, 0), 1.2); q = su(t / d); E.mira(Vector((me(3.7, 3.4, q), me(-1.4, -1.0, q), me(.95, 1.05, q))) + temblor(t, .012 + .05 * golpe(t, G, .25)), (-.2, 0, me(1.25, 1.55, q)), 24, me(5, -2, q))


def _brazo(b, p, g=180., n='D'):
    """Angulos del brazo recto de alguien plantado en b (sin inclinarse) para tocar p."""
    c, e = math.cos(rad(g)), math.sin(rad(g)); dx, dy = p[0] - b[0], p[1] - b[1]; sg = -1 if n == 'D' else 1; F, L, U = dx * c + dy * e, -dx * e + dy * c - 5.5 * Q * sg, p[2] - b[2] - 22 * Q
    return (90 + math.degrees(math.atan2(U, math.hypot(F, L))), 0, sg * math.degrees(math.atan2(L, F)))
def p19(E): E.base('dia', ('mundo', 'nubes', 'cartel', 'pluma', 'cremallera'), 'sd')
def m19(E, t, d):
    """Por encima de tu hombro: escribes a toda prisa y, al otro lado de la tabla, la boca del dragon se llena de fuego."""
    s = E.s; n = 2.6 * t / d + .1; E.cremallera(1, 10); E.escribe(n); w = math.sin(t * 36); l = min(int(n), 2); u = min(1, (n - l) / .78); r = su((n - l - .78) / .22) * (l < 2); E.car.location = (0, 0, .74); E.car.rotation_euler = (0, 0, rad(4)); p = Vector((.10, me(me(-.36, .36, u), -.36, r), 1.51 - .245 * (l + r) + .035 * w)); b = (.80, -.40, -.0625)
    s.en(b[0], b[1], 0, 180); s.pose(braD=_brazo(b, p), antD=2, braI=_brazo(b, (.05, -.44, 1.02), n='I'), antI=2, tor=(0, 0), cab=(6, -14 + 5 * math.sin(t * 9))); s.cara(susto=.8); h = E.mano(s); E.plu.location = h + Vector((-.02, .0, .06)); E.plu.rotation_euler = (rad(-24 + 8 * w), rad(-150), 0)
    _posa(E, t, 0, -5.2, -.15, cue=(-34, -22, 14, 32, 26), jaw=50, cab=-6); bpy.context.view_layer.update(); b = E.d.boca.matrix_world.translation; f = en(t, 0, d); E.fuego(t, b, (1, -.1, -.35), me(1.1, 1.7, f), 1, .7, .5); bombilla(E.b1, b + Vector((.8, 0, -.2)), me(220, 480, f) * llama(t), NAR)
    foco(E.k1, (2.8, 1.8, 3.0), (0, 0, 1.3), 150, CAL, 1.2); foco(E.k2, (2.4, -2.2, 2.0), (.4, 0, 1.3), 60, FRI, 1.2); foco(E.k3, (-2.6, 1.2, 3.4), (.6, -.4, 1.7), 170, NAR, 1.); q = su(t / d); E.mira(Vector((me(2.7, 2.4, q), me(1.35, 1.25, q), me(1.95, 1.88, q))) + temblor(t, .006), (-.1, me(.02, .06, q), me(1.55, 1.60, q)), 25, me(4, 1, q))


def p20(E): E.base('dia', ('mundo', 'nubes', 'cartel', 'cremallera'), ['s', 'd', 'b', 'c', *GATOS(*range(8))])
def m20(E, t, d):
    """Levantas el cartel. El fuego se queda a un palmo; del cielo cae un gato, y otro, y vuelta a empezar."""
    s = E.s; k = en(t, 0, .22); E.cremallera(1, 10); E.escribe(3); G = d * .58; v = en(t, G - .1, G + .15); s.en(-.10, 0, 0, 0); r = golpe(t, G, .25); s.pose(braI=(me(70, 148, k) - 10 * r, -8), braD=(me(70, 148, k) - 10 * r, -8), antI=8, antD=8, tor=(-3, 0), cab=(me(6, -4, k), 0)); s.cara(susto=.9, pena=me(1, .2, v), parp=parpadeo(t, G + .3)); p = _lleva(E, s, .36); E.car.rotation_euler = (0, 0, rad(2 * math.sin(t * 11) * (1 - v))); z = E.car.location.z + .92
    _posa(E, t, -4, -4.7, 1.0, cue=(-34, -22, 16, 30, 24), jaw=me(56, 12, v), cab=-8 + 14 * v); bpy.context.view_layer.update(); b = E.d.boca.matrix_world.translation; f = 1 - v; E.fuego(t, b, (1, .30, -.35), 1.8, f, .7, .5); bombilla(E.b1, b + Vector((.7, 0, 0)), 340 * f * llama(t), NAR)
    E.cae(0, t, p.x, 0, G, 0, h=z, v=6.); [E.cae(i, t, x, y, G + tl, g, v=6.) for i, (x, y, tl, g) in enumerate(((.4, 1.30, .18, 30), (.4, -1.35, .34, -40), (-1.0, 1.2, .26, 0), (-1.2, -1.1, .12, 20), (-2.4, .8, .4, 0), (-2.6, -.9, .3, 0), (1.4, -.85, .62, 0)), 1)]
    quieto(E.b, -1.5, 1.45, -30, t, 0, **TAPA); E.b.cara(susto=1); quieto(E.c, -1.6, -1.5, 30, t, 1, **TAPA); E.c.cara(susto=1)
    luz3(E, (0, 0), 1.25); foco(E.k4, (2.6, -.6, 2.6), (0, 0, 2.2), 90, CAL, 1.); q = su(t / d); E.mira(Vector((me(3.9, 4.4, q), me(-.5, -.8, q), me(1.35, 1.15, q))) + temblor(t, .01), (0, .10, me(1.95, 2.05, q)), 23, me(2, -3, q))


def _dos(m):
    """Dos pasadas: las llamas miran a la camara del fotograma y en el primero del plano aun era la del plano anterior (salian rayadas)."""
    def f(E, t, d): m(E, t, d); m(E, t, d)
    return f
PLANOS = {'p%02d' % k: (globals()['p%02d' % k], _dos(globals()['m%02d' % k])) for k in range(1, 21)}
