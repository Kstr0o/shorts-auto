# Bloques que saltan, polvo, chispas, salpicaduras, cadenas y agua por debajo, con las particulas del propio juego.
import bpy, math, numpy as np
from mathutils import Vector, Matrix
import mc
from mc import N, lin, vacio, objeto

ESQC = np.array([[(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)], [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)],
                 [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)]], float) - .5
UVC = np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float)
TEX = {'grass_block': ('block/dirt', 'block/grass_block_top', 'block/dirt', mc.VERDE), 'oak_log': ('block/oak_log', 'block/oak_log_top', 'block/oak_log_top', None), 'birch_log': ('block/birch_log', 'block/birch_log_top', 'block/birch_log_top', None),
       'oak_leaves': ('block/oak_leaves',) * 3 + (mc.FOLLAJE,), 'cobblestone': ('block/cobblestone',) * 3 + (None,), 'dirt': ('block/dirt',) * 3 + (None,), 'stone': ('block/stone',) * 3 + (None,), 'oak_planks': ('block/oak_planks',) * 3 + (None,),
       'hierro': ('block/iron_block',) * 3 + (None,), 'dirt_path': ('block/dirt_path_side', 'block/dirt_path_top', 'block/dirt', None), 'sand': ('block/sand',) * 3 + (None,)}


class Cubos:
    """Bloques sueltos. Cada fotograma se dan posicion, tamano y giro; la textura es la del bloque real (los pequenos usan un trozo, como al romperlo)."""
    def __init__(s, nombre, tipos, trozo=False, seed=1):
        r = np.random.default_rng(seed); n = len(tipos); s.n = n; mats, idx, Mi, U = [], {}, [], []
        for t in tipos:
            l, a, b, ti = TEX[t]; o = r.integers(0, 13, 2) / 16
            for k in range(6):
                x = a if k == 4 else b if k == 5 else l; q = (x, ti if (k == 4 or t == 'oak_leaves') else None)
                if q not in idx: idx[q] = len(mats); mats.append(mc.material(*q))
                Mi.append(idx[q]); U.append(UVC * (3 / 16) + o if trozo else UVC)
        s.o = objeto(nombre, np.zeros((n * 24, 3)), np.concatenate(U), Mi, mats); s.r = r
    def pon(s, P, tam, giro):
        """P (n,3), tam (n,), giro (n,3) en radianes. tam 0 = no se ve."""
        a, b, c = giro[:, 0], giro[:, 1], giro[:, 2]; ca, sa, cb, sb, cc, sc = np.cos(a), np.sin(a), np.cos(b), np.sin(b), np.cos(c), np.sin(c)
        R = np.stack([np.stack([cb * cc, sa * sb * cc - ca * sc, ca * sb * cc + sa * sc], -1), np.stack([cb * sc, sa * sb * sc + ca * cc, ca * sb * sc - sa * cc], -1), np.stack([-sb, sa * cb, ca * cb], -1)], 1)
        V = np.einsum('nij,klj->nkli', R, ESQC) * np.asarray(tam)[:, None, None, None] + np.asarray(P)[:, None, None, :]
        s.o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.o.data.update()
    def nada(s): s.pon(np.zeros((s.n, 3)) - 500, np.zeros(s.n), np.zeros((s.n, 3)))


class Estallido:
    """Cubos que salen de unos puntos con velocidad propia y caen con gravedad, rebotando en el suelo si lo hay."""
    def __init__(s, nombre, tipos, P0, V0, tam, seed=1, g=14., trozo=False, suelo=None, giro=5., vida=None):
        s.c = Cubos(nombre, tipos, trozo, seed); s.ojo = None; r = np.random.default_rng(seed); n = len(tipos); s.P, s.V = np.asarray(P0, float), np.asarray(V0, float); s.t = np.broadcast_to(np.asarray(tam, float), n).copy(); s.w = r.uniform(-giro, giro, (n, 3)); s.g = g; s.su = suelo; s.vida = vida; s.d = r.uniform(0, 1, n)
    def en(s, t):
        if t < 0: s.c.nada(); return
        P = s.P + s.V * t; P[:, 2] -= s.g * t * t / 2; w = s.w * t
        if s.su is not None:
            m = s.su + s.t / 2; ab = P[:, 2] < m
            tc = (s.V[:, 2] + np.sqrt(np.maximum(0, s.V[:, 2] ** 2 + 2 * s.g * np.maximum(0, s.P[:, 2] - m)))) / s.g; q = np.maximum(0, t - tc)
            for e in (0, 1): P[ab, e] = (s.P[:, e] + s.V[:, e] * (tc + .25 * (1 - np.exp(-q * 4))))[ab]
            vz = .3 * (s.g * tc - s.V[:, 2]); P[ab, 2] = (m + np.maximum(0, vz * q - s.g * q * q / 2))[ab]; w = np.where(ab[:, None], np.round(s.w * tc[:, None] / (math.pi / 2)) * (math.pi / 2), w)
        if s.ojo is not None:       # los que vienen de frente (+X) se apartan antes de tapar la camara
            y = P[:, 1] - s.ojo[1]; P[:, 1] = s.ojo[1] + np.where(y + s.V[:, 1] * .01 < 0, -1, 1) * np.maximum(abs(y), (.35 + 1.15 * s.t) * np.clip((P[:, 0] - s.ojo[0] + 3.6) / 2.4, 0, 1))
        tam = s.t.copy()
        if s.vida: tam *= np.clip((s.vida * (.6 + .4 * s.d) - t) / .3, 0, 1)
        s.c.pon(P, tam, w)


class Sprites:
    """Particulas planas del juego que miran a la camara. noms: fotogramas de la textura."""
    def __init__(s, nombre, noms, n, rgb=(255, 255, 255), emis=0., alfa=1.):
        s.n = n; s.k = len(noms); mats = []
        for t in noms:
            m = bpy.data.materials.new(nombre + t); m.use_nodes = True; q = N(m.node_tree); a = mc.pixeles('particle/' + t); im = q('ShaderNodeTexImage', image=mc.imagen('p_' + nombre + t, a), interpolation='Closest')
            c = q('ShaderNodeVectorMath', {0: im.outputs[0], 1: lin(rgb)}, operation='MULTIPLY'); al = q('ShaderNodeMath', {0: im.outputs[1], 1: alfa}, operation='MULTIPLY')
            p = q('ShaderNodeBsdfPrincipled', {'Base Color': c.outputs[0], 'Roughness': 1., 'Specular IOR Level': 0., 'Emission Color': c.outputs[0], 'Emission Strength': emis})
            q('ShaderNodeOutputMaterial', {0: q('ShaderNodeMixShader', {0: al.outputs[0], 1: q('ShaderNodeBsdfTransparent').outputs[0], 2: q('ShaderNodeGroup', {0: p.outputs[0]}, node_tree=mc.NIEBLA).outputs[0]}).outputs[0]}); mats.append(m)
        s.o = objeto(nombre, np.zeros((n * 4, 3)), np.tile(np.array([(0, 0), (0, 1), (1, 1), (1, 0)], float), (n, 1)), [0] * n, mats); s.o.visible_shadow = False
    def pon(s, cam, P, tam, fot, giro=None):
        M = cam.matrix_basis.to_3x3(); d, u = np.array(M.col[0]), np.array(M.col[1]); tam = np.asarray(tam); g = np.zeros(s.n) if giro is None else giro; c, e = np.cos(g)[:, None], np.sin(g)[:, None]
        D = (d * c + u * e) * tam[:, None] / 2; U = (u * c - d * e) * tam[:, None] / 2; P = np.asarray(P); V = np.stack([P - D + U, P - D - U, P + D - U, P + D + U], 1)
        s.o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.o.data.polygons.foreach_set('material_index', np.clip(fot, 0, s.k - 1).astype(np.int32)); s.o.data.update()
    def nada(s): s.o.data.vertices.foreach_set('co', np.full(s.n * 12, -900, np.float32)); s.o.data.update()


class Polvo:
    """Nube de humo de hoguera del juego que nace en unos puntos y se abre."""
    def __init__(s, nombre, n, P0, V0, tam=1.2, vida=1.2, rgb=(170, 140, 110), seed=3, alfa=.75, emis=0., noms=None, sube=.4, freno=2.5):
        s.s = Sprites(nombre, noms or ['big_smoke_%d' % k for k in range(12)], n, rgb, emis, alfa); r = np.random.default_rng(seed); s.P, s.V = np.asarray(P0, float), np.asarray(V0, float); s.d = r.uniform(0, .25, n) * vida; s.v = r.uniform(.6, 1., n) * vida; s.t = tam * r.uniform(.6, 1.3, n); s.sube, s.f = sube, freno; s.g = r.integers(0, 4, n) * math.pi / 2
    def en(s, cam, t):
        q = t - s.d; k = np.clip(q / s.v, 0, 1); viv = (q > 0) & (k < 1); P = s.P + s.V * ((1 - np.exp(-s.f * np.maximum(q, 0))) / s.f)[:, None]; P[:, 2] += s.sube * np.maximum(q, 0)
        s.s.pon(cam, P, np.where(viv, s.t * (.5 + .9 * k), 0), (k * s.s.k).astype(int), s.g)


class Cadena:
    """Cadena del juego: tendida entre dos puntos con comba, o siguiendo una lista de puntos."""
    def __init__(s, nombre, n=16, px=.1):
        a = mc.pixeles('block/chain').copy(); a[..., :3] = np.minimum(a[..., :3] * 2.1, 255); s.m = mc.material('block/chain', nombre='cadena', px=a, rug=.4, metal=.3, emis=.12); s.n = n; s.px = px
        s.o = objeto(nombre, np.zeros((n * 8, 3)), np.zeros((n * 8, 2)), [0] * (n * 2), [s.m])
    def en(s, a, b, comba=.5):
        a, b = np.array(a, float), np.array(b, float); u = np.linspace(0, 1, s.n + 1)[:, None]; P = a + (b - a) * u; P[:, 2] -= (comba * 4 * u * (1 - u))[:, 0]; s.por(P)
    def por(s, P):
        """P: n + 1 puntos. Los eslabones guardan su tamano sea cual sea el largo."""
        P = np.array(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / (16 * s.px); V = []; U = []; w = 1.5 * s.px
        for k in range(s.n):
            p, q = P[k], P[k + 1]; d = q - p; d /= np.linalg.norm(d) + 1e-9; x = np.cross(d, (0, 0, 1.)); x = np.cross(d, (0, 1., 0)) if np.linalg.norm(x) < .05 else x; x /= np.linalg.norm(x); y = np.cross(d, x)
            for e, c in ((x, 0), (y, 3 / 16)): V += [q - e * w, p - e * w, p + e * w, q + e * w]; U += [(c, L[k + 1]), (c, L[k]), (c + 3 / 16, L[k]), (c + 3 / 16, L[k + 1])]
        me = s.o.data; me.vertices.foreach_set('co', np.array(V, np.float32).ravel()); me.uv_layers[0].data.foreach_set('uv', np.array(U, np.float32).ravel()); me.update()


class Rayos:
    """Haces de luz: planos con degradado que se suman a la imagen."""
    def __init__(s, nombre, n, rgb, fuerza, ancho=(1.5, 4), largo=40, seed=5):
        m = bpy.data.materials.new(nombre); m.use_nodes = True; q = N(m.node_tree); tc = q('ShaderNodeTexCoord'); x = q('ShaderNodeSeparateXYZ', {0: tc.outputs['UV']})
        a = q('ShaderNodeMath', {0: q('ShaderNodeMath', {0: x.outputs[0], 1: math.pi}, operation='MULTIPLY').outputs[0]}, operation='SINE'); a = q('ShaderNodeMath', {0: a.outputs[0], 1: 2.}, operation='POWER')
        b = q('ShaderNodeMath', {0: x.outputs[1], 1: 1.6}, operation='POWER'); at = q('ShaderNodeAttribute', attribute_name='fz'); c = q('ShaderNodeMath', {0: a.outputs[0], 1: b.outputs[0]}, operation='MULTIPLY'); c = q('ShaderNodeMath', {0: c.outputs[0], 1: at.outputs['Fac']}, operation='MULTIPLY')
        s.f = q('ShaderNodeValue', name='f'); s.f.outputs[0].default_value = fuerza; e = q('ShaderNodeEmission', {'Color': (*lin(rgb), 1), 'Strength': q('ShaderNodeMath', {0: c.outputs[0], 1: s.f.outputs[0]}, operation='MULTIPLY').outputs[0]})
        q('ShaderNodeOutputMaterial', {0: q('ShaderNodeAddShader', {0: e.outputs[0], 1: q('ShaderNodeBsdfTransparent').outputs[0]}).outputs[0]})
        r = np.random.default_rng(seed); s.n = n; s.a = r.uniform(*ancho, n); s.l = largo; s.p = r.uniform(-1, 1, (n, 2)); s.i = r.uniform(.3, 1, n); s.fa = r.uniform(0, 6.28, n)
        s.o = objeto(nombre, np.zeros((n * 4, 3)), np.tile(np.array([(0, 0), (0, 1), (1, 1), (1, 0)], float), (n, 1)), [0] * n, [m]); s.o.visible_shadow = False; s.at = s.o.data.attributes.new('fz', 'FLOAT', 'FACE')
    def en(s, cam, centro, radio, direc, t=0.):
        """centro: donde entran; direc: hacia donde van."""
        d = np.array(Vector(direc).normalized()); cl = np.array(cam.location); e1 = np.cross(d, (0, 0, 1.)); e1 = np.array((1., 0, 0)) if np.linalg.norm(e1) < .01 else e1 / np.linalg.norm(e1); e2 = np.cross(d, e1); V = []
        for k in range(s.n):
            c = np.array(centro, float) + e1 * s.p[k, 0] * radio + e2 * s.p[k, 1] * radio; x = np.cross(d, c - cl); x /= np.linalg.norm(x) + 1e-9; c = c + x * math.sin(t * .5 + s.fa[k]) * .4; w = x * s.a[k] / 2; V += [c - w, c - w + d * s.l, c + w + d * s.l, c + w]
        s.o.data.vertices.foreach_set('co', np.array(V, np.float32).ravel()); s.at.data.foreach_set('value', (s.i * (.75 + .25 * np.sin(t * 1.3 + s.fa * 3))).astype(np.float32)); s.o.data.update()
