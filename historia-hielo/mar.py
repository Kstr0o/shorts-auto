# Escenario del que camina sobre el mar: agua, hielo que se forma y se deshace celda a celda, la orilla, el fondo, y el zombi que se convierte en ahogado.
import sys, os; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'historia-golem'))
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, mundo, bichos, efectos as fx
from mc import vacio, lin, pieza, Mundo, N
from seres import Q, rad
from comun import *

A['oro'] = (((255, 176, 96), (232, 132, 118), (74, 88, 172)), (5., (255, 178, 100)), (180, 10), 1.05, (240, 160, 120), .004, 30, (255, 190, 150), .0)          # se pone el sol
A['luna'] = (((40, 66, 128), (20, 36, 92), (5, 10, 36)), (3.4, (170, 198, 255)), (120, 50), 1.4, (18, 32, 72), .006, 26, (54, 72, 124), 1.7)          # la noche en el mar
A['sale'] = (((255, 146, 66), (255, 158, 128), (92, 124, 214)), (6., (255, 190, 120)), (170, 9), 1.1, (255, 168, 112), .004, 26, (255, 178, 140), .0)          # sale el sol
A['hondo'] = (((14, 84, 118), (10, 66, 104), (20, 120, 160)), (1.2, (150, 220, 255)), (90, 74), .8, (8, 58, 92), .085, 3.2, (30, 90, 120), 0)          # bajo el agua, de dia
A['abismo'] = (((4, 22, 44), (3, 16, 36), (5, 30, 56)), (.5, (120, 170, 255)), (90, 74), .6, (2, 14, 32), .11, 2.6, (10, 26, 50), 0)          # bajo el agua, de noche
X0, NX, Y0, NY, CORTE, SUELO = -46, 74, -4, 9, -2.0, -9                          # rejilla del hielo; donde se corta el mar para verlo de lado; fondo


class Hielo:
    """El hielo del encantamiento: una rejilla de bloques con su grado de grieta (0 a 3; -1 = no hay). Solo pinta las caras de fuera."""
    def __init__(s):
        x, y = np.meshgrid(np.arange(X0, X0 + NX), np.arange(Y0, Y0 + NY), indexing='ij'); s.c = np.stack([x.ravel(), y.ravel()], 1) + .5; n = len(s.c); s.V0 = (fx.ESQC[None] + .5) * (1, 1, 1) + np.stack([s.c[:, 0] - .5, s.c[:, 1] - .5, np.full(n, -1.)], 1)[:, None, None]; s.r = np.random.default_rng(4).uniform(0, 1, n)
        s.o = mc.objeto('hielo', np.zeros((n * 24, 3)), np.tile(fx.UVC, (n * 6, 1)), [0] * (n * 6), [mc.material('block/frosted_ice_%d' % k, rug=.18, espec=.5) for k in range(4)])
    def pon(s, G, dz=None):
        """G: grado de cada celda; dz: cuanto sube o baja cada una."""
        g = G.reshape(NX, NY) >= 0; p = np.pad(g, 1); v = g.ravel(); lado = lambda a, b: v & ~p[1 + a:NX + 1 + a, 1 + b:NY + 1 + b].ravel(); F = np.stack([lado(1, 0), lado(-1, 0), lado(0, 1), lado(0, -1), v, v], 1)
        V = s.V0.copy()
        if dz is not None: V[..., 2] += dz[:, None, None]
        V[~F] = -500; s.o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.o.data.polygons.foreach_set('material_index', np.repeat(np.clip(G, 0, 3), 6).astype(np.int32)); s.o.data.update()
    def nada(s): s.pon(np.full(len(s.c), -1))


class Mar(Escenario):
    def construye(E):
        rnd = random.Random(9); M = Mundo(); P = lambda *a, **k: M.pon(*a, **k); h = mundo.ruido2(110, 60, 9, 3) * 2.2
        # el fondo, y la orilla de donde sales
        for i in range(110):
            for j in range(60):
                x, y = -70 + i, -30 + j; alto = SUELO - 1 + int(h[i, j]); o = -44 + 3 * math.sin(y * .31) - .05 * y * y * .4
                if x < o + 9: alto = max(alto, min(0, int(-(x - o) * 1.0)) if x > o else (0 if x > o - 5 else 1))
                if y < CORTE - 1 and x > o + 9: continue
                for z in range(alto - 2, alto): P(x, y, z, 'sand' if x > o - 5 or z < alto - 1 else 'grass_block', **({} if x > o - 5 or z < alto - 1 else dict(snowy='false')))
                if alto < -4 and rnd.random() < .16:
                    if rnd.random() < .35: [P(x, y, alto + k, 'kelp_plant') for k in range(rnd.randint(2, 5))]
                    else: P(x, y, alto, 'seagrass')

        for x, y in ((-56, 5), (-58, -6), (-62, 1), (-55, 13), (-60, -14)): mundo.roble(M, x, y, 1, 6, rnd)
        E.suelo = h; E.grupos['fondo'] = M.malla('fondo')
        # la superficie: por arriba oscura y con reflejos; por debajo, luz
        m = bpy.data.materials.new('mar'); m.use_nodes = True; n = N(m.node_tree); tc = n('ShaderNodeTexCoord'); t = n('ShaderNodeValue', name='t'); ge = n('ShaderNodeNewGeometry')
        pix = n('ShaderNodeVectorMath', {0: n('ShaderNodeVectorMath', {0: n('ShaderNodeVectorMath', {0: tc.outputs['Object'], 1: (4, 4, 4)}, operation='MULTIPLY').outputs[0]}, operation='FLOOR').outputs[0], 1: (.25, .25, .25)}, operation='MULTIPLY')
        a = n('ShaderNodeTexNoise', {'Vector': tc.outputs['Object'], 'W': t.outputs[0], 'Scale': .5, 'Detail': 4., 'Roughness': .6}, noise_dimensions='4D'); f = n('ShaderNodeTexNoise', {'Vector': pix.outputs[0], 'W': t.outputs[0], 'Scale': .55, 'Detail': 2.}, noise_dimensions='4D')
        b = n('ShaderNodeBump', {'Strength': .45, 'Distance': .45, 'Height': a.outputs[0]}); r = n('ShaderNodeMapRange', {0: f.outputs[0], 1: .38, 2: .68, 3: .7, 4: 2.0}); q = n('ShaderNodeVectorMath', {0: (.016, .095, .21), 1: r.outputs[0]}, operation='MULTIPLY')
        p = n('ShaderNodeBsdfPrincipled', {'Base Color': q.outputs[0], 'Roughness': .09, 'IOR': 1.33, 'Specular IOR Level': .6, 'Normal': b.outputs[0]}); arr = n('ShaderNodeMixShader', {0: n('ShaderNodeValue', name='tapa').outputs[0], 1: n('ShaderNodeBsdfTransparent', {0: (.5, .8, .9, 1)}).outputs[0], 2: n('ShaderNodeGroup', {0: p.outputs[0]}, node_tree=mc.NIEBLA).outputs[0]})
        c = n('ShaderNodeVectorMath', {0: n('ShaderNodeRGB', name='bajo').outputs[0], 1: r.outputs[0]}, operation='MULTIPLY'); ab = n('ShaderNodeMixShader', {0: .62, 1: n('ShaderNodeBsdfTransparent').outputs[0], 2: n('ShaderNodeGroup', {0: n('ShaderNodeEmission', {'Color': c.outputs[0]}).outputs[0]}, node_tree=mc.NIEBLA).outputs[0]})
        n('ShaderNodeOutputMaterial', {0: n('ShaderNodeMixShader', {0: ge.outputs['Backfacing'], 1: arr.outputs[0], 2: ab.outputs[0]}).outputs[0]}); E.mm = m.node_tree.nodes; S = 1400
        for nom, y in (('mar', -S), ('marc', CORTE)):
            me = bpy.data.meshes.new(nom); me.from_pydata([(-S, y, 0), (S, y, 0), (S, S, 0), (-S, S, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = bpy.data.objects.new(nom, me); E.sc.collection.objects.link(o); o.location.z = -.12; o.visible_shadow = False; o.visible_diffuse = False; E.grupos[nom] = o
        # la cara cortada del mar, como un acuario: mas oscura cuanto mas hondo
        g = bpy.data.materials.new('frente'); g.use_nodes = True; n = N(g.node_tree); z = n('ShaderNodeSeparateXYZ', {0: n('ShaderNodeNewGeometry').outputs['Position']}); k = n('ShaderNodeMapRange', {0: z.outputs[2], 1: -.1, 2: SUELO, 3: n('ShaderNodeValue', name='f0').outputs[0], 4: n('ShaderNodeValue', name='f1').outputs[0]})
        n('ShaderNodeOutputMaterial', {0: n('ShaderNodeMixShader', {0: k.outputs[0], 1: n('ShaderNodeBsdfTransparent').outputs[0], 2: n('ShaderNodeEmission', {'Color': n('ShaderNodeRGB', name='agua').outputs[0]}).outputs[0]}).outputs[0]}); E.mf = g.node_tree.nodes
        me = bpy.data.meshes.new('frente'); me.from_pydata([(-300, CORTE, -.12), (300, CORTE, -.12), (300, CORTE, SUELO - 6), (-300, CORTE, SUELO - 6)], [], [(0, 1, 2, 3)]); me.materials.append(g); o = bpy.data.objects.new('frente', me); E.sc.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; E.grupos['frente'] = o
        # el azul de alta mar que se ve al fondo del corte
        h2 = bpy.data.materials.new('telon'); h2.use_nodes = True; n = N(h2.node_tree); z = n('ShaderNodeSeparateXYZ', {0: n('ShaderNodeNewGeometry').outputs['Position']}); k = n('ShaderNodeMapRange', {0: z.outputs[2], 1: -.1, 2: -7., 3: 0., 4: 1.}); c = n('ShaderNodeMix', {0: k.outputs[0], 6: (*lin((70, 190, 230)), 1), 7: (*lin((4, 38, 92)), 1)}, data_type='RGBA'); n('ShaderNodeOutputMaterial', {0: n('ShaderNodeEmission', {'Color': c.outputs[2]}).outputs[0]})
        me = bpy.data.meshes.new('telon'); me.from_pydata([(-300, 6, -.12), (300, 6, -.12), (300, 6, -40), (-300, 6, -40)], [], [(0, 1, 2, 3)]); me.materials.append(h2); o = bpy.data.objects.new('telon', me); E.sc.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; E.grupos['telon'] = o
        E.hi = Hielo(); T = fx.TEX; T['hielo'] = ('block/frosted_ice_3',) * 3 + (None,); E.tro = fx.Cubos('trozos', ['hielo'] * 420, True, 6); g = np.random.default_rng(8); E.tr = g.uniform(-1, 1, (420, 6)); E.chi = fx.Cubos('chispas', ['hielo'] * 90, True, 7)
        # gente: tu, con las botas de diamante encantadas; el zombi y el ahogado, que son el mismo
        E.s = bichos.Jugador(); bo = mc.material('entity/equipment/humanoid/diamond', nombre='botas', rug=.25, espec=.6); E.bo = bo.node_tree.nodes['P'].inputs
        for l, nom in (('panD', 'bD'), ('panI', 'bI')): pieza(nom, [(0, 16, -2, -6, -2, 4, 12, 4, {'corte': (6, 12), 'inf': .7 if l == 'panD' else .66, 'espejo': l == 'panI'})], [bo], (0, 0, 0), E.s.j[l], tw=64, th=32)
        E.z = bichos.Humano('zombi', 'entity/zombie/zombie'); E.a = bichos.Humano('ahogado', 'entity/zombie/drowned', ojo=(120, 250, 240), ceja=(26, 70, 66)); E.gente = dict(s=E.s, z=E.z, a=E.a); E.oa = E.a.ojo[0].data.materials[0]; E.a.ojo[1].data.materials[0] = E.oa
        E.ant = bloque('antorcha', {(0, 0, 0): ('torch', {})}, None, (-.5, -.5, 0)); E.grupos['antorcha'] = E.ant
        E.bur = fx.Sprites('burbuja', ['bubble'], 90, (210, 240, 255), .5, .8); E.br = g.uniform(0, 1, (90, 5)); E.gota = fx.Sprites('gota', ['splash_%d' % k for k in range(4)], 90, (220, 240, 255), .4); E.ray = fx.Rayos('rayos', 14, (150, 225, 255), .10, (.4, 1.3), 12)
        E.sueltos = [E.hi, E.tro, E.chi, E.bur, E.gota]; E.grupos['rayos'] = E.ray.o; E.v = 5.6

    def base(E, amb, ver=(), gente=(), agua=(10, 84, 150), bajo=(60, 170, 215), tapa=.84, velo=(.42, 1.35)):
        super().base(amb, ver, gente); E.mf['agua'].outputs[0].default_value = (*lin(agua), 1); E.mm['bajo'].outputs[0].default_value = (*lin(bajo), 1); E.brillo(0); E.mm['tapa'].outputs[0].default_value = tapa; E.mf['f0'].outputs[0].default_value, E.mf['f1'].outputs[0].default_value = velo
        for o in (E.ray.o,): o.hide_render = 'rayos' not in ver
    def brillo(E, k):
        """Los ojos del ahogado; k: cuanto brillan."""
        E.oa.node_tree.nodes['P'].inputs['Emission Strength'].default_value = 3.6 * k
    def botas(E, t, k=1.): E.bo['Emission Color'].default_value = (*lin((150, 60, 255)), 1); E.bo['Emission Strength'].default_value = k * (.35 + .22 * math.sin(t * 5))
    def camino(E, xs, t, funde=1., R=2.75, desde=-1e9, corte=0, cola=.55, extra=None):
        """El hielo que dejas al correr hacia +x. funde: 1 se derrite por detras, 0 se queda. desde: donde empieza el camino. cola: segundos que aguanta."""
        c = E.hi.c; ry = np.sqrt(np.maximum(0, R * R - c[:, 1] ** 2)); pas = xs - (c[:, 0] - ry); d = pas / E.v; hay = (pas > 0) & (abs(c[:, 1]) < R) & (c[:, 0] > desde); G = np.where(hay, 0, -1); q = np.zeros(len(c))
        if funde: q = (d - cola - .30 * E.hi.r - 2 * R / E.v * .5) / .10 * funde; G = np.where(hay, np.where(q < 4, np.clip(np.floor(q), 0, 3), -1), -1)
        if extra is not None: G = extra(G, c)
        if corte: G = np.where(c[:, 1] < corte, -1, G)
        dz = np.where(G >= 0, -.18 * np.exp(-np.maximum(d, 0) * 16), 0) - np.where((G >= 2) & (q > 0), .04 * np.clip(q - 2, 0, 2), 0) - np.where(G == 3, .02 + .13 * E.hi.r, 0) * (extra is not None); E.hi.pon(G.astype(int), dz)
        if funde:                                                                 # los pedazos de las celdas que acaban de romperse
            g = np.where(hay & (q >= 4) & (q < 4 + 8) & (c[:, 1] > (corte or -99)))[0]; E.pedazos(c[g], (q[g] - 4) / 8 * .8)
        return G
    def pedazos(E, c, u):
        """c: celdas rotas; u: segundos que lleva rota cada una."""
        n = 420; k = min(len(c), n // 6); P = np.zeros((n, 3)) - 500; tam = np.zeros(n); g = np.zeros((n, 3))
        if k:
            j = np.repeat(np.arange(k), 6); r = E.tr[:k * 6]; w = np.asarray(u)[j]; P[:k * 6] = np.stack([c[j, 0] + .42 * r[:, 0] + .5 * r[:, 3] * w, c[j, 1] + .42 * r[:, 1] + .5 * r[:, 4] * w, -.25 + .3 * r[:, 2] - 1.3 * w - .8 * w * w + .5 * np.maximum(0, .12 - w)], 1); tam[:k * 6] = (.20 + .16 * abs(r[:, 5])) * np.clip(1 - w / .8, 0, 1); g[:k * 6] = r[:, 3:6] * 5 * w[:, None]
        E.tro.pon(P, tam, g)
    def salpica(E, t, donde, k=1.):
        """Agua que salta."""
        r = np.random.default_rng(3).uniform(0, 1, (90, 4)); a = 6.283 * r[:, 0]; v = (1.2 + 2.6 * r[:, 1]) * k; w = 2.5 + 4.5 * r[:, 2]; P = np.array(donde) + np.stack([np.cos(a) * v * t, np.sin(a) * v * t, w * k * t - 7 * t * t], 1); E.gota.pon(E.cam, P, np.where((t > 0) & (P[:, 2] > donde[2] - .1), .10 + .10 * r[:, 3], 0), (np.maximum(t, 0) * 8 % 4).astype(int) * np.ones(90, int))
    def burbujas(E, t, donde, alto=5., ancho=.5, tam=.09, arriba=-.2):
        r = E.br; q = (r[:, 0] + t * (.35 + .4 * r[:, 1])) % 1; P = np.array(donde, float) + np.stack([(r[:, 2] - .5) * 2 * ancho + .08 * np.sin(9 * q + 6 * r[:, 3]), (r[:, 3] - .5) * 2 * ancho, q * alto], 1); E.bur.pon(E.cam, P, np.where(P[:, 2] < arriba, tam * (.4 + r[:, 4]) * np.clip(q * 6, 0, 1), 0), np.zeros(90, int))
