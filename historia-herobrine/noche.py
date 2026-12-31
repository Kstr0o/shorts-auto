# Escenario de la leyenda de los ojos blancos: la casa con la ventana grande, las cuatro antorchas de dentro, el mundo que se deshace en bloques y la fila de borrados.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-zombi')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, mundo, casa, efectos as fx
from mc import vacio, lin
from seres import Q, rad
from bichos import Jugador
from comun import *

ANT = ((-5.35, .10), (-4.40, .98), (-3.45, .06), (-2.55, 1.02))          # antorchas del suelo de la casa, de la camara hacia el fondo
A['nada'] = (((44, 50, 96), (22, 26, 62), (7, 8, 26)), (.5, (150, 176, 255)), (160, 58), 1.3, (18, 20, 48), .012, 7, (30, 34, 70), 1.4)          # el mundo borrado
A['dentro'] = (((40, 62, 120), (22, 36, 88), (8, 12, 40)), (1.6, (150, 180, 255)), (160, 58), 1.7, (12, 18, 40), .004, 20, (40, 54, 100), 1.2)          # la casa a oscuras
VERS = ('Beta 1.6.6', 'Beta 1.7', 'Beta 1.8', '1.0.0', '1.2.1', '1.3.1', '1.4.2', '1.5', '1.6.1', '1.7.2', '1.8', '1.9', '1.10', '1.11', '1.12', '1.13', '1.14', '1.15.1', '1.16.2', '1.20', '1.20.2', '1.20.5', '1.21', '1.21.4', '1.21.5', '1.21.6')
fx.TEX.update({'dark_oak_stairs': ('block/dark_oak_planks',) * 3 + (None,), 'spruce_planks': ('block/spruce_planks',) * 3 + (None,), 'bookshelf': ('block/bookshelf', 'block/oak_planks', 'block/oak_planks', None)})


class Bloques(mc.Mundo):
    """El mundo de la casa con un ventanal a cada lado de la puerta y sin el farol."""
    def malla(s, nombre, *a, **k):
        if nombre == 'mundo':
            [s.quita(-1, y, z) for y in (-2, -1, 1, 2) for z in (1, 2)]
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


class Blanco(Jugador):
    """Steve tal cual, con otra mirada. mal va de 0 (Steve) a 1 (el de los ojos blancos): ojos blancos enteros y sin pupila, cejas rectas, gordas y bajas hasta tapar el ojo por arriba, boca cerrada y cabeza algo gacha."""
    def __init__(s, nombre): s.mal = 0.; s.ult = {}; super().__init__(nombre); s.ojo[1].data.materials[0] = s.ojo[0].data.materials[0]; s.cara()
    def maldad(s, k): s.mal = k; s.cara(**s.ult)
    def cara(s, **k):
        s.ult = k; m = s.mal; f = {q: k.get(q, 0.) for q in ('susto', 'pena', 'enfado', 'parp', 'boca', 'mira')}; super().cara(**{q: me(v, .15 if q == 'susto' else 0, m) for q, v in f.items()})
        for q, c in enumerate((2, 6)): sg = (-1, 1)[q]; o = s.cej[q]; o.location = o.location.lerp(Vector((4 * Q, (c - 4 - sg * .1) * Q, 4.36 * Q)), m); o.rotation_euler.x = me(o.rotation_euler.x, sg * .20, m); o.scale = (1 + .7 * m, 1 + .1 * m, 1 + .25 * m)
        for o in s.iris or (): o.scale = (.001,) * 3 if m > .9 else (1, 1, o.scale.z)
    def pose(s, **k): c = k.get('cab', 0); c = c if isinstance(c, tuple) else (c,); k['cab'] = (c[0] + 6 * s.mal,) + tuple(c[1:]); super().pose(**k)


class Noche(casa.Casa):
    def construye(E):
        super().construye(); [s.ver(False) for s in E.gente.values()]
        E.s = Blanco('steve'); E.h = Blanco('blanco'); E.gente = dict(s=E.s, h=E.h)
        for x in (E.s, E.h): x.mo = x.ojo[0].data.materials[0]; x.mi = x.iris[0].data.materials[0]; x.pi = tuple(x.mi.node_tree.nodes['P'].inputs['Base Color'].default_value)
        # antorchas del suelo, encendidas y apagadas, con su luz
        E.ant, E.apa, E.lan = [], [], []
        for k, (x, y) in enumerate(ANT):
            for l, n, p in ((E.ant, 'torch', {}), (E.apa, 'redstone_torch', dict(lit='false'))): o = bloque('%s%d' % (n, k), {(0, 0, 0): (n, p)}, None, (x - .5, y - .5, .07)); l.append(o); E.grupos['%s%d' % ('ant' if l is E.ant else 'apa', k)] = o
            E.lan.append(mundo.luz('lan%d' % k, 'POINT', 0, (1, 1, 1), .08)); E.lan[k].location = (x, y, .84)
        E.techo = [mundo.luz('techo%d' % k, 'POINT', 0, (1, 1, 1), .25) for k in (0, 1)]; E.techo[0].location = (-3.2, 1.6, 3.4); E.techo[1].location = (-5.8, -.6, 3.4); E.puntos += E.lan + E.techo
        E.hu = [fx.Polvo('hu%d' % k, 9, np.zeros((9, 3)), np.random.default_rng(k).normal(0, .10, (9, 3)) + (0, 0, .35), .24, 1.1, (170, 170, 180), 6 + k, .6, .35, None, .35) for k in range(4)]
        # los dos ventanales: marco claro, brillos en las esquinas y el cristal, que solo refleja
        ma = mc.liso('marco', (206, 230, 236), .35); cr = bpy.data.materials.new('cristal'); cr.use_nodes = True; n = mc.N(cr.node_tree); n('ShaderNodeOutputMaterial', {0: n('ShaderNodeMixShader', {0: .07, 1: n('ShaderNodeBsdfTransparent').outputs[0], 2: n('ShaderNodeBsdfGlossy', {'Roughness': .06}).outputs[0]}).outputs[0]})
        def cajas(nombre, L, mat):
            V, F = [], []
            for x0, y0, z0, x1, y1, z1 in L: k = len(V); V += [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; F += [tuple(k + j for j in f) for f in ((4, 6, 7, 5), (0, 1, 3, 2), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
            me = bpy.data.meshes.new(nombre); me.from_pydata(V, [], F); me.materials.append(mat); o = bpy.data.objects.new(nombre, me); E.sc.collection.objects.link(o); E.grupos[nombre] = o; return o
        g, b = .04, 1.5 * Q; px = lambda y, z: (-.5 - g / 2, y, z, -.5 + g / 2, y + Q, z + Q)
        for nom, a in (('d', 1.), ('i', -2.)):
            c = a + 2; cajas('marco' + nom, [(-.5 - g, a, 1, -.5 + g, c, 1 + b), (-.5 - g, a, 3 - b, -.5 + g, c, 3), (-.5 - g, c - b, 1 + b, -.5 + g, c, 3 - b)] + [px(a + (4 + i) * Q, 3 - (5 + i) * Q) for i in range(4)] + [px(a + (6 + i) * Q, 3 - (4 + i) * Q) for i in range(2)] + [px(c - (8 - i) * Q, 1 + (7 - i) * Q) for i in range(3)], ma)
            cajas('canto' + nom, [(-.5 - g, a, 1 + b, -.5 + g, a + b, 3 - b)], ma); v = cajas('vidrio' + nom, [(-.5, a, 1, -.499, c, 3)], cr); v.visible_shadow = False
        # el mundo en bloques sueltos, para deshacerlo: la casa y su trozo de prado
        nom = {'grass_block', 'dirt_path', 'oak_planks', 'oak_log', 'cobblestone', 'dark_oak_stairs', 'spruce_planks', 'bookshelf', 'dirt'}; B = [(p, v[0]) for p, v in Bloques.b_.items() if v[0] in nom and -13 <= p[0] <= 9 and -11 <= p[1] <= 11 and (p[2] >= 0 or p[2] == -1)]
        E.cu = fx.Cubos('cubos', [n for _, n in B]); E.cp = np.array([p for p, _ in B], float) + .5; r = np.random.default_rng(9); n = len(B); E.cr = r.uniform(-1, 1, (n, 3)); E.cd = r.uniform(0, 1, n)
        E.isla = bloque('isla', {(0, 0, -1): ('grass_block', dict(snowy='false'))}, None, (-.5, -.5, 0)); E.grupos['isla'] = E.isla
        # la lista de cambios, con las versiones de verdad
        E.lista = vacio('lista'); E.grupos['lista'] = E.lista; E.ren = []
        for k, v in enumerate(VERS): o = vacio('ren%d' % k, E.lista); letras('ver%d' % k, v, .0165, (255, 214, 64), o, .7).location = (0, 0, .155); letras('rem%d' % k, '- Removed Herobrine', .0118, (255, 255, 255), o, .7); E.ren.append(o)
        # los borrados: filas de ojos blancos, cada uno con su version
        E.ojosb(E.h, 1); E.h.pose(braI=(4, 4), braD=(4, 4), cab=(-24, 0)); E.filas = vacio('filas'); E.grupos['filas'] = E.filas; r = random.Random(3); E.nomb = []; k = 0
        for fi in range(9):
            for co in range(-3 - fi // 2, 4 + fi // 2):
                if fi == 0 and co == 0: continue
                c = copia(E.h, 'f%d_%d' % (fi, co)); c.parent = E.filas; c.location = (-1.7 * fi - r.uniform(0, .25), 1.15 * co + (.55 if fi % 2 else 0) + r.uniform(-.08, .08), r.uniform(-.05, .05)); c.rotation_euler.z = rad(r.uniform(-7, 7))
                if fi < 3: v = VERS[(k * 7) % len(VERS)]; k += 1; o = E.placa(v, 'n%d' % k, .026); o.parent = E.filas; o.location = Vector(c.location) + Vector((0, 0, 2.22)); E.nomb.append(o)
        E.tu = E.placa('You', 'tu', .034, (255, 255, 85)); E.grupos['tu'] = E.tu
        for l in E.areas + E.puntos: l.visible_glossy = False          # que no se vean las lamparas reflejadas en el cristal
        E.sueltos += [E.cu] + [h.s for h in E.hu]

    def placa(E, texto, nombre, px, rgb=(255, 255, 255)):
        """El nombre que flota encima de un jugador, con su recuadro oscuro."""
        o = vacio('pl' + nombre); t = letras('lt' + nombre, texto, px, rgb, o, .8); w = max(v.co.y for v in t.data.vertices) - min(v.co.y for v in t.data.vertices); a = w / 2 + 2 * px
        me = bpy.data.meshes.new('fo' + nombre); me.from_pydata([(-.01, -a, -5 * px), (-.01, a, -5 * px), (-.01, a, 5 * px), (-.01, -a, 5 * px)], [], [(0, 1, 2, 3)]); me.materials.append(mc.liso('fo' + nombre, (6, 6, 10), .9, 0, .55)); q = bpy.data.objects.new('fo' + nombre, me); bpy.context.scene.collection.objects.link(q); q.parent = o; return o
    def ojosb(E, s, k=1., luz=8.):
        """k de 0 (Steve) a 1 (ojos blancos que brillan y la mirada mala)."""
        s.maldad(k); p = s.mo.node_tree.nodes['P'].inputs; p['Emission Strength'].default_value = luz * k; i = s.mi.node_tree.nodes['P'].inputs; i['Emission Strength'].default_value = .1 + (luz - .1) * k
        for q in ('Base Color', 'Emission Color'): i[q].default_value = tuple(me(a, b, k) for a, b in zip(s.pi, (.96, .96, .96, 1)))
    def base(E, *a, **k):
        super().base(*a, **k); E.s.ult = {}; E.h.ult = {}; E.ojosb(E.s, 0); E.ojosb(E.h, 1); E.abre(0)
    def antorchas(E, t, on=(1, 1, 1, 1), k=1.):
        """Las cuatro de dentro; on: 1 encendida, 0 apagada."""
        for j in range(4):
            E.ant[j].hide_render = not on[j]; E.apa[j].hide_render = bool(on[j]); E.lan[j].data.energy = 34 * k * on[j] * llama(t, j); E.lan[j].data.color = lin((255, 190, 116))
    def lampara(E, k=1.):
        for l in E.techo: l.data.energy = 60 * k; l.data.color = lin((255, 222, 184))
    def fuera(E, k=1.): bombilla(E.b3, (.35, -2.5, 2.6), 36 * k); bombilla(E.b4, (.35, 3.5, 2.6), 36 * k)
    def deshace(E, u, centro=(-4, 0), v=6.):
        """El mundo se va por el aire bloque a bloque, desde fuera hacia el centro. u en segundos."""
        P = E.cp; d = np.hypot(P[:, 0] - centro[0], P[:, 1] - centro[1]); t0 = (1 - np.clip(d / 14, 0, 1)) * .75 + E.cd * .22 + (P[:, 2] < 0) * .12; q = np.maximum(0, u - t0); g = q[:, None]
        R = P.copy(); e = (P[:, :2] - np.array(centro)) / (d[:, None] + .5); R[:, :2] += e * (2.2 * g + 1.5 * g * g) + E.cr[:, :2] * 1.2 * g; R[:, 2] += v * q * q + 1.2 * q * (1 + E.cr[:, 2]); a = np.array(E.cam.location); h = np.array(E.cam.matrix_basis.to_3x3().col[2]) * -1; w = R - a; l = w @ h; lado = np.linalg.norm(w - l[:, None] * h, axis=1)          # los que saldrian entre la camara y tu se encogen antes
        E.cu.pon(R, np.clip(1 - .5 * q, 0, 1) * np.where((l < 6.4) & (lado < .75 * l), np.clip(1 - q / .16, 0, 1), 1), E.cr * 5 * g)
