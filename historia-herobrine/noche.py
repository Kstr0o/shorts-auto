# Escenario de la leyenda de los ojos blancos: la casa con la ventana grande, las cuatro antorchas de dentro, el mundo que se deshace en bloques y la fila de borrados.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-zombi')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, mundo, casa, efectos as fx
from mc import vacio, lin
from seres import Q, rad
from bichos import Jugador
from comun import *

ANT = ((-2, 3, 'south'), (-2, -3, 'north'), (-6, 3, 'south'), (-6, -3, 'north'))          # antorchas de dentro, de la mas lejana a la mas cercana a la camara
VERS = ('Beta 1.6.6', 'Beta 1.7', 'Beta 1.8', '1.0.0', '1.2.1', '1.3.1', '1.4.2', '1.5', '1.6.1', '1.7.2', '1.8', '1.9', '1.10', '1.11', '1.12', '1.13', '1.14', '1.15.1', '1.16.2', '1.20', '1.20.2', '1.20.5', '1.21', '1.21.4', '1.21.5', '1.21.6')
fx.TEX.update({'dark_oak_stairs': ('block/dark_oak_planks',) * 3 + (None,), 'spruce_planks': ('block/spruce_planks',) * 3 + (None,), 'bookshelf': ('block/bookshelf', 'block/oak_planks', 'block/oak_planks', None)})


class Bloques(mc.Mundo):
    """El mundo de la casa con un ventanal de cuatro cristales a cada lado de la puerta y sin el farol."""
    def malla(s, nombre, *a, **k):
        if nombre == 'mundo':
            p = dict(north='true', south='true', east='false', west='false', waterlogged='false')
            for y in (-2, -1, 1, 2):
                for z in (1, 2): s.pon(-1, y, z, 'glass_pane', **p)
            for q in ((0, -2, 2), (0, 2, 2), (-4, 0, 3), (-2, 3, 0)): s.quita(*q)
            s.pon(0, 3, 2, 'wall_torch', facing='east'); s.pon(0, -3, 2, 'wall_torch', facing='east'); Bloques.b_ = dict(s.b)
        return super().malla(nombre, *a, **k)
casa.Mundo = Bloques


def copia(s, nombre):
    """Copia ligera de una criatura en la postura que tenga: comparte mallas."""
    m = {}
    for o in [s.raiz] + list(s.raiz.children_recursive): c = o.copy(); c.name = nombre + o.name; bpy.context.scene.collection.objects.link(c); m[o] = c
    for o, c in m.items():
        if o.parent in m: c.parent = m[o.parent]; c.matrix_parent_inverse = o.matrix_parent_inverse
    return m[s.raiz]


class Noche(casa.Casa):
    def construye(E):
        super().construye(); [s.ver(False) for s in E.gente.values()]
        E.s = Jugador('steve'); E.h = Jugador('blanco'); E.gente = dict(s=E.s, h=E.h)
        for x in (E.s, E.h): x.mo = x.ojo[0].data.materials[0]; x.mi = x.iris[0].data.materials[0]; x.pi = tuple(x.mi.node_tree.nodes['P'].inputs['Base Color'].default_value)
        # antorchas de dentro, encendidas y apagadas, con su luz
        E.ant, E.apa, E.lan = [], [], []
        for k, (x, y, f) in enumerate(ANT):
            for l, n, p in ((E.ant, 'wall_torch', dict(facing=f)), (E.apa, 'redstone_wall_torch', dict(facing=f, lit='false'))): o = bloque('%s%d' % (n, k), {(x, y, 2): (n, p)}); l.append(o); E.grupos['%s%d' % ('ant' if l is E.ant else 'apa', k)] = o
            E.lan.append(mundo.luz('lan%d' % k, 'POINT', 0, (1, 1, 1), .10)); E.lan[k].location = (x + .5, y + .5 + (.18 if f == 'south' else -.18) * -1, 2.75)
        E.puntos += E.lan
        E.hu = [fx.Polvo('hu%d' % k, 9, np.zeros((9, 3)), np.random.default_rng(k).normal(0, .10, (9, 3)) + (0, 0, .35), .24, 1.1, (150, 150, 158), 6 + k, .6, 0, None, .35) for k in range(4)]
        # el mundo en bloques sueltos, para deshacerlo: la casa y su trozo de prado
        nom = {'grass_block', 'dirt_path', 'oak_planks', 'oak_log', 'cobblestone', 'dark_oak_stairs', 'spruce_planks', 'bookshelf', 'dirt'}; B = [(p, v[0]) for p, v in Bloques.b_.items() if v[0] in nom and -13 <= p[0] <= 9 and -11 <= p[1] <= 11 and (p[2] >= 0 or p[2] == -1)]
        E.cu = fx.Cubos('cubos', [n for _, n in B]); E.cp = np.array([p for p, _ in B], float) + .5; r = np.random.default_rng(9); n = len(B); E.cr = r.uniform(-1, 1, (n, 3)); E.cd = r.uniform(0, 1, n)
        E.isla = bloque('isla', {(0, 0, -1): ('grass_block', dict(snowy='false'))}, None, (-.5, -.5, 0)); E.grupos['isla'] = E.isla
        # la lista de cambios, con las versiones de verdad
        E.lista = vacio('lista'); E.grupos['lista'] = E.lista; E.ren = []
        for k, v in enumerate(VERS): o = vacio('ren%d' % k, E.lista); letras('ver%d' % k, v, .034, (255, 214, 64), o, .7).location = (0, 0, .30); letras('rem%d' % k, '- Removed Herobrine', .030, (255, 255, 255), o, .55); E.ren.append(o)
        # los borrados: filas de ojos blancos, cada uno con su version
        E.h.pose(braI=(4, 4), braD=(4, 4), cab=(6, 0)); E.ojosb(E.h, 1); E.filas = vacio('filas'); E.grupos['filas'] = E.filas; r = random.Random(3); E.nomb = []; k = 0
        for fi in range(6):
            for co in range(-4 - fi, 5 + fi):
                if fi == 0 and co == 0: continue
                c = copia(E.h, 'f%d_%d' % (fi, co)); c.parent = E.filas; c.location = (-1.7 * fi - r.uniform(0, .25), 1.15 * co + (.55 if fi % 2 else 0) + r.uniform(-.08, .08), r.uniform(-.05, .05)); c.rotation_euler.z = rad(r.uniform(-7, 7))
                if fi < 3: v = VERS[(k * 7) % len(VERS)]; k += 1; o = E.placa(v, 'n%d' % k, .026); o.parent = E.filas; o.location = Vector(c.location) + Vector((0, 0, 2.22))
        E.tu = E.placa('You', 'tu', .034, (255, 255, 85)); E.grupos['tu'] = E.tu
        E.sueltos += [E.cu] + [h.s for h in E.hu]

    def placa(E, texto, nombre, px, rgb=(255, 255, 255)):
        """El nombre que flota encima de un jugador, con su recuadro oscuro."""
        o = vacio('pl' + nombre); t = letras('lt' + nombre, texto, px, rgb, o, .8); w = max(v.co.y for v in t.data.vertices) - min(v.co.y for v in t.data.vertices); a = w / 2 + 2 * px
        me = bpy.data.meshes.new('fo' + nombre); me.from_pydata([(-.01, -a, -5 * px), (-.01, a, -5 * px), (-.01, a, 5 * px), (-.01, -a, 5 * px)], [], [(0, 1, 2, 3)]); me.materials.append(mc.liso('fo' + nombre, (6, 6, 10), .9, 0, .55)); q = bpy.data.objects.new('fo' + nombre, me); bpy.context.scene.collection.objects.link(q); q.parent = o; return o
    def ojosb(E, s, k=1., luz=5.):
        """k de 0 (ojos normales) a 1 (blancos que brillan)."""
        p = s.mo.node_tree.nodes['P'].inputs; p['Emission Strength'].default_value = luz * k; i = s.mi.node_tree.nodes['P'].inputs; i['Emission Strength'].default_value = .1 + (luz - .1) * k
        for q in ('Base Color', 'Emission Color'): i[q].default_value = tuple(me(a, b, k) for a, b in zip(s.pi, (.96, .96, .96, 1)))
    def base(E, *a, **k):
        super().base(*a, **k); E.ojosb(E.s, 0); E.ojosb(E.h, 1); E.abre(0)
    def antorchas(E, t, on=(1, 1, 1, 1), k=1.):
        """Las cuatro de dentro; on: 1 encendida, 0 apagada."""
        for j in range(4):
            E.ant[j].hide_render = not on[j]; E.apa[j].hide_render = bool(on[j]); E.lan[j].data.energy = 46 * k * on[j] * llama(t, j); E.lan[j].data.color = lin((255, 176, 96))
    def fuera(E, k=1.): bombilla(E.b3, (.35, -2.5, 2.6), 36 * k); bombilla(E.b4, (.35, 3.5, 2.6), 36 * k)
    def deshace(E, u, centro=(-4, 0), v=9.):
        """El mundo se va por el aire bloque a bloque, desde fuera hacia el centro. u en segundos."""
        P = E.cp; d = np.hypot(P[:, 0] - centro[0], P[:, 1] - centro[1]); t0 = (1 - np.clip(d / 14, 0, 1)) * .75 + E.cd * .22 + (P[:, 2] < 0) * .12; q = np.maximum(0, u - t0); g = q[:, None]
        R = P.copy(); e = (P[:, :2] - np.array(centro)) / (d[:, None] + .5); R[:, :2] += e * (2.2 * g + 1.5 * g * g) + E.cr[:, :2] * 1.2 * g; R[:, 2] += v * q * q + 1.2 * q * (1 + E.cr[:, 2]); E.cu.pon(R, np.clip(1 - .62 * q, 0, 1), E.cr * 5 * g)
