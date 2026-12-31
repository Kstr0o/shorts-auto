# La aldea donde, si miras arriba, te caes hacia arriba: la misma aldea dos veces, una en el suelo y otra colgada del reves encima de las nubes.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem',)]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx
from mc import vacio, objeto, material
from seres import Q, rad, placa
from comun import *
from aldea import aldea

ALTO = 62.                                                                         # altura a la que cuelga la otra aldea
A['arriba'] = (((255, 206, 226), (206, 160, 236), (112, 112, 214)), (4.6, (255, 226, 226)), (-140, 58), 1.3, (222, 184, 236), .0014, 30, (255, 236, 250), .0)     # la luz de alli arriba, rosa


def cajas(nombre, L, mat):
    """Una malla con cajas sueltas: (x, y, z, ancho x, ancho y, alto)."""
    P = np.array(L, float); V = np.einsum('klj,nj->nklj', np.asarray(fx.ESQC), P[:, 3:]) + P[:, None, None, :3]; return objeto(nombre, V.reshape(-1, 3), np.zeros((len(P) * 24, 2)), [0] * (len(P) * 6), [mat])


class Cuerda(fx.Cadena):
    """La correa del juego: una cinta marron cruzada."""
    def __init__(s, nombre, n=22, px=.036): s.n, s.px = n, px; s.m = mc.liso(nombre, (150, 100, 58), .9, .06); s.o = objeto(nombre, np.zeros((n * 8, 3)), np.zeros((n * 8, 2)), [0] * (n * 2), [s.m])
    def nada(s): s.por(np.stack([np.linspace(0, .1, s.n + 1), np.zeros(s.n + 1), np.full(s.n + 1, -900.)], 1))


class Gallina:
    """Una gallina hecha de cajas, con las alas sueltas para aletear."""
    def __init__(s, n):
        bl, na, ro, ne = mc.liso(n + 'b', (240, 238, 232), .9), mc.liso(n + 'n', (236, 160, 40), .7), mc.liso(n + 'r', (206, 34, 30), .7), mc.liso(n + 'o', (20, 18, 18), .4)
        s.raiz = vacio(n); s.cab = vacio(n + 'c', s.raiz, (4 * Q, 0, 4 * Q)); P = lambda k, w, h, m, pa, loc, g: placa(n + k, w, h, m, pa, tuple(q * Q for q in loc), g)
        P('cu', 6, 6, bl, s.raiz, (-4, 0, 0), 8); P('ca', 4, 6, bl, s.cab, (-1, 0, 2), 3); P('pi', 4, 2, na, s.cab, (2, 0, 2), 2); P('mo', 2, 2, ro, s.cab, (2, 0, 0), 1.6); [P('oj%d' % k, .4, 1, ne, s.cab, (.6, 2.05 * k, 3.6), 1) for k in (-1, 1)]
        s.ala = []
        for k in (-1, 1): v = vacio(n + 'al%d' % k, s.raiz, (0, 3 * Q * k, 2.5 * Q)); P('a%d' % k, 1, 4, bl, v, (-3, .5 * k, -2), 6); P('p%d' % k, 1, 5, na, s.raiz, (-.5, 1.5 * k, -5), 1); s.ala.append(v)
    def en(s, p, giro, t, f=30.):
        s.raiz.location = p; s.raiz.rotation_euler = (.25 * math.sin(t * 9), .15, rad(giro)); w = 1.1 + .8 * math.sin(t * f); s.ala[0].rotation_euler.x = -w; s.ala[1].rotation_euler.x = w


class Cielo(Escenario):
    def construye(E):
        M = aldea(arboles=170); E.mundo = M.malla('mundo'); E.mundo.location.z = .0625; E.otro = E.mundo.copy(); E.otro.name = 'otro'; E.sc.collection.objects.link(E.otro); E.otro.rotation_euler = (math.pi, 0, 0); E.otro.location = (0, 0, ALTO - .0625)      # el camino es un dieciseisavo mas bajo: asi los pies lo tocan
        r = random.Random(4); nu = lambda n, m: [(r.uniform(-46, 46), r.uniform(-40, 40), r.uniform(-2.2, 2.2), r.uniform(5, 13), r.uniform(5, 13), r.uniform(1.4, 2.6)) for _ in range(n)]
        E.blanco = mc.liso('nubeb', (250, 248, 252), .95, .22, conniebla=True); E.capa = cajas('capa', nu(46, 0), E.blanco); E.capa.location = (0, 0, ALTO / 2)
        E.bocado = cajas('bocado', [(r.gauss(0, 1.6), r.gauss(0, 1.6), r.gauss(0, 1.3), *(r.uniform(.9, 2.2) for _ in range(3))) for _ in range(34)], E.blanco)       # la nube que atraviesas
        E.grupos.update(mundo=E.mundo, otro=E.otro, capa=E.capa, bocado=E.bocado)
        al = lambda n, of, **k: seres.Aldeano(n, of, **k)
        E.s = bichos.Jugador(); E.m = al('madre', 'cleric', sombrero=False); E.n = al('nino', None, esc=.60, cabeza=1.18); E.a, E.b, E.c, E.e = al('va', 'farmer'), al('vb', 'butcher'), al('vc', 'fisherman'), al('ve', 'mason', sombrero=False)
        E.gente = dict(s=E.s, m=E.m, n=E.n, a=E.a, b=E.b, c=E.c, e=E.e)
        # el zapato: el que se queda en la mano del nino y el que lleva ella
        cu, su_ = mc.liso('cuero', (124, 66, 38), .6), mc.liso('suela', (54, 34, 24), .8); E.zap = []
        for k in range(2): v = vacio('zap%d' % k); placa('z%da' % k, 4.4, 1.2, su_, v, (-2 * Q, 0, .6 * Q), 7.4); placa('z%db' % k, 4, 2, cu, v, (-2 * Q, 0, 2.2 * Q), 7); placa('z%dc' % k, 4, 2.6, cu, v, (-2 * Q, 0, 4.4 * Q), 3.4); E.zap.append(v); E.grupos['zap%d' % k] = v
        E.cu, E.cin = Cuerda('cuerda'), Cuerda('cinto', 16); E.gal = [Gallina('gal%d' % k) for k in range(3)]; E.grupos.update({'gal%d' % k: g.raiz for k, g in enumerate(E.gal)})
        g = np.random.default_rng(5); n = 60; E.br = g.uniform(0, 1, (n, 7)); E.brizna = fx.Cubos('brizna', list(g.choice(['dirt', 'grass_block', 'oak_leaves'], n, p=(.5, .3, .2))), True); E.hebra = objeto_hebras(E)
        a = g.uniform(0, 6.283, 40); E.pie = np.stack([np.cos(a) * .3, np.sin(a) * .3, np.full(40, .1)], 1); E.polvo = fx.Polvo('polvo', 40, E.pie, np.stack([np.cos(a) * g.uniform(1.5, 4.5, 40), np.sin(a) * g.uniform(1.5, 4.5, 40), g.uniform(.3, 1.6, 40)], 1), .9, 1.1)
        E.sueltos += [E.brizna, E.cu, E.cin, E.polvo.s]

    def base(E, *a, **k):
        super().base(*a, **k)
        for s in E.gente.values(): [setattr(s.j[n], 'scale', (1, 1, 1)) for n in s.j if n[:3] in ('bra', 'mus')]
    def estira(E, s, k, *n):
        for q in n: s.j[q].scale = (1, 1, k)
    def sube(E, t, centro, R=1.4, v=2.6):
        """Briznas y tierra que se despegan del suelo y suben, como si alli la gravedad fuese al reves."""
        r = E.br; u = np.maximum(0, t - .5 * r[:, 6]); P = np.array(centro, float) + np.stack([(r[:, 0] - .5) * 2 * R, (r[:, 1] - .5) * 2 * R, .04 + v * u * u * (.5 + r[:, 2])], 1); E.brizna.pon(P, np.where(u > 0, .05 + .10 * r[:, 3], 0), (r[:, 3:6] - .5) * 9 * u[:, None])
    def calza(E, k, s, lado='D'):
        """El zapato k en el pie de s."""
        E.zap[k].parent = s.j['mus' + lado]; E.zap[k].location = (3 * Q, 0, -12.2 * Q); E.zap[k].rotation_euler = (0, 0, 0); E.zap[k].scale = (1.04,) * 3
    def cinto(E, s, hasta=None, comba=0., z=.86, tenso=None):
        """La vuelta de cuerda en la cintura de s y el cabo que sale de su espalda hasta un punto."""
        bpy.context.view_layer.update(); M = s.cad.matrix_world; f = [(.155 * a, .27 * b) for a, b in ((-1, 0), (-1, -.5), (-1, -1), (0, -1), (1, -1), (1, -.5), (1, 0), (1, .5), (1, 1), (0, 1), (-1, 1), (-1, .5))]; f = f + f[:5]
        E.cin.por([M @ Vector((x, y, z - .75 + .012 * math.sin(k * 2.1))) for k, (x, y) in enumerate(f)]); c = M @ Vector((-.17, 0, z - .75))
        if hasta is not None: E.cu.en(c, hasta, comba)
        return c
    def nube(E, t, c, tam=.9): E.polvo.P = E.pie + np.array(c, float); E.polvo.en(E.cam, t)
    def suelta(E, k, p, r=(0, 0, 0), e=1.): z = E.zap[k]; z.parent = None; z.location = p; z.rotation_euler = tuple(rad(q) for q in r); z.scale = (e,) * 3


def objeto_hebras(E):
    """Hilos que saltan de la cuerda cuando no puede mas."""
    r = np.random.default_rng(8); E.hr = r.uniform(-1, 1, (18, 6)); o = cajas('hebra', [(0, 0, 0, .012, .012, .13)] * 18, mc.liso('hebra', (188, 132, 82), .9, .1)); E.grupos['hebra'] = o; E.h0 = np.array([v.co for v in o.data.vertices]).reshape(18, 24, 3)
    def en(t, c):
        u = max(0., t); P = E.h0 + (np.array(c) + E.hr[:, :3] * np.array([1.6, 1.6, 1.4]) * u + np.array([0, 0, .8 * u - 3 * u * u]))[:, None]; o.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); o.data.update()
    E.hilos = en; return o
