# Mundo de bloques propio: texturas dibujadas por codigo (ninguna es del juego) y mallas de voxeles.
import bpy, numpy as np, math

R = np.random.default_rng(7)
TP = 16                      # pixeles por bloque
GRID = 8                     # baldosas por lado del atlas
NOMBRES = ['cesped', 'cesped_lado', 'tierra', 'piedra', 'adoquin', 'musgo', 'tablon', 'tronco', 'tronco_top',
           'hojas', 'hojas2', 'camino', 'yeso', 'yeso_viga', 'teja_roja', 'teja_azul', 'ventana', 'puerta_a',
           'puerta_b', 'arena', 'gigante', 'gigante_musgo', 'gigante_grieta', 'paja', 'ladrillo', 'toldo',
           'borde_vacio', 'nieve', 'viga', 'pan', 'tablon_osc', 'piedra_osc']
T = {n: i for i, n in enumerate(NOMBRES)}


def _ruido(n, pal, seed, suave=0, p=None):
    r = np.random.default_rng(seed)
    v = r.random((n, n))
    for _ in range(suave):
        v = (v + np.roll(v, 1, 0) + np.roll(v, 1, 1) + np.roll(v, -1, 0) + np.roll(v, -1, 1)) / 5
    v = v.argsort(axis=None).argsort().reshape(n, n) / (n * n)
    c = np.cumsum(p if p is not None else np.ones(len(pal)) / len(pal))
    k = np.minimum(np.searchsorted(c, v), len(pal) - 1)
    return np.array(pal, float)[k] / 255, k / max(1, len(pal) - 1)


def _pinta():
    n = TP
    t = {}

    def pon(nom, rgb, h=None, a=None, e=None):
        t[nom] = (rgb, h if h is not None else np.full((n, n), .5), a if a is not None else np.ones((n, n)),
                  e if e is not None else np.zeros((n, n)))
    verde = [(58, 104, 44), (74, 126, 50), (92, 146, 58), (112, 164, 70)]
    c, h = _ruido(n, verde, 1, 1, [.2, .35, .3, .15]); pon('cesped', c, h)
    tierra = [(82, 56, 40), (102, 72, 50), (120, 86, 60), (136, 102, 74)]
    ct, ht = _ruido(n, tierra, 2, 1, [.2, .35, .3, .15]); pon('tierra', ct, ht)
    cl, hl = ct.copy(), ht.copy() * .6
    prof = np.random.default_rng(3).integers(3, 7, n)
    for x in range(n):
        cl[n - prof[x]:, x] = c[n - prof[x]:, x]; hl[n - prof[x]:, x] = .9
    pon('cesped_lado', cl, hl)
    gris = [(104, 108, 114), (122, 126, 131), (138, 141, 145), (152, 154, 157)]
    c, h = _ruido(n, gris, 4, 2, [.15, .35, .35, .15]); pon('piedra', c, h)
    c2 = c * .62; pon('piedra_osc', c2 * np.array([.92, .98, 1.1]), h)

    def losas(base, junta, filas, seed, amp=.12):
        r = np.random.default_rng(seed)
        im = np.zeros((n, n, 3)); hh = np.zeros((n, n))
        y = 0
        for alto, cortes in filas:
            xs = cortes
            for i in range(len(xs)):
                x0, x1 = xs[i], xs[(i + 1) % len(xs)]
                rango = [(x0 + k) % n for k in range((x1 - x0) % n or n)]
                tono = 1 + r.uniform(-amp, amp)
                for x in rango:
                    for yy in range(y, y + alto):
                        jt = (x == rango[-1]) or yy == y
                        im[yy, x] = (np.array(junta) if jt else np.array(base) * tono * (1 + r.uniform(-.05, .05))) / 255
                        hh[yy, x] = 0 if jt else .8 + r.uniform(-.1, .1)
            y += alto
        return np.clip(im, 0, 1), hh
    c, h = losas((128, 126, 122), (70, 70, 72), [(5, [0, 6, 11]), (5, [3, 9, 14]), (6, [1, 8, 12])], 5); pon('adoquin', c, h)
    cm = c.copy(); m = _ruido(n, [(0, 0, 0), (255, 255, 255)], 6, 2)[1] > .5
    cm[m] = cm[m] * .35 + np.array([70, 112, 52]) / 255 * .65; pon('musgo', cm, h)
    c, h = losas((150, 74, 58), (92, 70, 62), [(4, [0, 8]), (4, [4, 12]), (4, [0, 8]), (4, [4, 12])], 8, .1); pon('ladrillo', c, h)

    def tabla(base, seed, junta=.6):
        r = np.random.default_rng(seed)
        im = np.zeros((n, n, 3)); hh = np.ones((n, n)) * .7
        for k in range(4):
            tono = 1 + r.uniform(-.09, .09)
            for x in range(n):
                v = 1 + r.uniform(-.05, .05)
                im[k * 4:k * 4 + 4, x] = np.array(base) / 255 * tono * v
            im[k * 4] *= junta; hh[k * 4] = 0
            im[k * 4:k * 4 + 4, r.integers(0, n)] *= .72
        return np.clip(im, 0, 1), hh
    c, h = tabla((176, 130, 82), 9); pon('tablon', c, h)
    c, h = tabla((104, 70, 46), 10); pon('tablon_osc', c, h)
    r = np.random.default_rng(11)
    tr = np.stack([np.full(n, 1.) * r.uniform(.72, 1.1) for _ in range(n)], 1)[..., None] * np.array([98, 72, 50]) / 255
    tr = tr * (1 + r.uniform(-.06, .06, (n, n, 1))); pon('tronco', np.clip(tr, 0, 1), tr.mean(2) * 2)
    yy, xx = np.mgrid[:n, :n]; d = np.maximum(abs(xx - 7.5), abs(yy - 7.5))
    an = np.where((d.astype(int) % 2) == 0, 1., .82)[..., None] * np.array([178, 140, 92]) / 255
    an[d > 7] = np.array([90, 66, 46]) / 255; pon('tronco_top', an, 1 - d / 10)
    pon('viga', np.clip(tr * .78, 0, 1), tr.mean(2) * 2)
    for nom, pal, s in (('hojas', [(30, 66, 34), (42, 88, 40), (60, 110, 48), (84, 134, 58)], 12),
                        ('hojas2', [(24, 60, 50), (32, 78, 60), (46, 98, 70), (66, 120, 82)], 13)):
        c, h = _ruido(n, pal, s, 0); a = (np.random.default_rng(s + 50).random((n, n)) > .2).astype(float)
        pon(nom, c, h, a)
    c, h = _ruido(n, [(132, 112, 80), (150, 130, 94), (166, 146, 108)], 14, 1); pon('camino', c, h)
    c, h = _ruido(n, [(218, 204, 178), (228, 216, 192), (236, 226, 204)], 15, 1); pon('yeso', c, h * .3 + .3)
    cv = c.copy(); hv = h * .3 + .3
    for i in range(n):
        for k in (-1, 0, 1):
            if 0 <= i + k < n: cv[i, i + k] = np.array([92, 64, 44]) / 255 * (1 + .1 * k); hv[i, i + k] = 1
    pon('yeso_viga', cv, hv)

    def teja(base, s):
        r = np.random.default_rng(s); im = np.zeros((n, n, 3)); hh = np.zeros((n, n))
        for f in range(4):
            for x in range(n):
                k = (x + (2 if f % 2 else 0)) // 4
                tono = .86 + .28 * ((k * 7 + f * 5) % 4) / 3
                for y in range(4):
                    im[f * 4 + y, x] = np.array(base) / 255 * tono * (1.05 if y else .55) * (1 + r.uniform(-.04, .04))
                    hh[f * 4 + y, x] = .2 + .2 * (3 - y) if y else 0
        return np.clip(im, 0, 1), hh
    c, h = teja((158, 66, 48), 16); pon('teja_roja', c, h)
    c, h = teja((62, 92, 122), 17); pon('teja_azul', c, h)
    v = np.zeros((n, n, 3)) + np.array([255, 196, 104]) / 255; e = np.ones((n, n))
    v *= (.82 + .25 * (yy / n))[..., None]
    marco = (xx < 2) | (xx > 13) | (yy < 2) | (yy > 13) | (abs(xx - 7.5) < 1) | (abs(yy - 7.5) < 1)
    v[marco] = np.array([84, 58, 40]) / 255; e[marco] = 0; pon('ventana', np.clip(v, 0, 1), marco * 1., None, e)
    c, h = tabla((122, 78, 48), 18)
    c = np.rot90(c).copy(); h = np.rot90(h).copy(); c[:, :1] *= .5; c[:, -1:] *= .5
    ca = c.copy(); ca[8:10, 12:14] = np.array([214, 178, 92]) / 255; pon('puerta_a', ca, h)
    cb = c.copy(); eb = np.zeros((n, n)); cb[5:12, 4:12] = np.array([255, 190, 100]) / 255; eb[5:12, 4:12] = .8
    cb[5:12, 7:9] = np.array([84, 58, 40]) / 255; eb[5:12, 7:9] = 0; pon('puerta_b', cb, h, None, eb)
    c, h = _ruido(n, [(206, 186, 140), (218, 200, 154), (230, 212, 168)], 19, 1); pon('arena', c, h)
    c, h = losas((116, 122, 120), (58, 64, 68), [(8, [0, 9]), (8, [5, 13])], 20, .1); pon('gigante', c, h)
    cg = c.copy(); cg[m] = cg[m] * .3 + np.array([58, 104, 66]) / 255 * .7; pon('gigante_musgo', cg, h)
    ck = c.copy(); ek = np.zeros((n, n)); xk = 8
    for y in range(n):
        xk = int(np.clip(xk + np.random.default_rng(100 + y).integers(-1, 2), 2, 13)); ck[y, xk] = np.array([90, 236, 220]) / 255; ek[y, xk] = .5
    pon('gigante_grieta', ck, h, None, ek)
    c, h = _ruido(n, [(196, 160, 70), (214, 180, 86), (228, 198, 108)], 21, 0); pon('paja', c, h)
    to = np.where(((xx // 4) % 2 == 0)[..., None], np.array([232, 226, 214]) / 255, np.array([190, 60, 54]) / 255); pon('toldo', to)
    c, h = _ruido(n, [(16, 8, 28), (28, 12, 46), (60, 24, 96)], 22, 1); eb = (h > .9) * .22
    c[h > .9] = np.array([140, 40, 255]) / 255; pon('borde_vacio', c, h, None, eb)
    c, h = _ruido(n, [(232, 238, 246), (242, 246, 250), (250, 252, 255)], 23, 1); pon('nieve', c, h)
    c, h = _ruido(n, [(176, 112, 52), (196, 132, 66), (214, 154, 84)], 24, 1); pon('pan', c, h)
    return t


def _imagen(nombre, arr, datos=False):
    alto, ancho = arr.shape[:2]
    im = bpy.data.images.new(nombre, ancho, alto, alpha=True, is_data=datos)
    im.pixels.foreach_set(arr.astype(np.float32).ravel()); im.update(); im.pack()
    return im


def atlas():
    t = _pinta(); L = GRID * TP
    col = np.ones((L, L, 4)); aux = np.ones((L, L, 4))
    for nom, i in T.items():
        rgb, h, a, e = t[nom]; y, x = (i // GRID) * TP, (i % GRID) * TP
        col[y:y + TP, x:x + TP, :3] = rgb; col[y:y + TP, x:x + TP, 3] = a
        aux[y:y + TP, x:x + TP, 0] = h; aux[y:y + TP, x:x + TP, 1] = e; aux[y:y + TP, x:x + TP, 2] = a
    return _imagen('atlas', col), _imagen('atlas_aux', aux, True)


# --- nodos ---
class N:
    def __init__(s, arbol): s.a = arbol; s.n = arbol.nodes; s.n.clear()
    def __call__(s, tipo, ent=None, **k):
        nd = s.n.new(tipo)
        for a, b in k.items(): setattr(nd, a, b)
        for a, b in (ent or {}).items():
            q = nd.inputs[a]
            if hasattr(b, 'links') or isinstance(b, bpy.types.NodeSocket): s.a.links.new(b, q)
            else: q.default_value = b
        return nd


def niebla_grupo():
    """Mezcla el color de la niebla segun la distancia a la camara. Se cambia por plano."""
    g = bpy.data.node_groups.new('niebla', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    n = N(g)
    ent, sal = n('NodeGroupInput'), n('NodeGroupOutput')
    lp = n('ShaderNodeLightPath')
    col = n('ShaderNodeRGB', name='color'); den = n('ShaderNodeValue', name='densidad')
    m = n('ShaderNodeMath', {0: lp.outputs['Ray Length'], 1: den.outputs[0]}, operation='MULTIPLY')
    m = n('ShaderNodeMath', {0: m.outputs[0], 1: 1.5}, operation='POWER')
    m = n('ShaderNodeMath', {0: m.outputs[0], 1: -1.}, operation='MULTIPLY')
    m = n('ShaderNodeMath', {0: m.outputs[0]}, operation='EXPONENT')
    m = n('ShaderNodeMath', {0: 1., 1: m.outputs[0]}, operation='SUBTRACT')
    m = n('ShaderNodeMath', {0: m.outputs[0], 1: lp.outputs['Is Camera Ray']}, operation='MULTIPLY')
    em = n('ShaderNodeEmission', {'Color': col.outputs[0]})
    mx = n('ShaderNodeMixShader', {0: m.outputs[0], 1: ent.outputs[0], 2: em.outputs[0]})
    g.links.new(mx.outputs[0], sal.inputs[0])
    return g


def mat_bloques(nieb, col, aux, luz=6.):
    m = bpy.data.materials.new('bloques'); m.use_nodes = True; n = N(m.node_tree)
    c = n('ShaderNodeTexImage', image=col, interpolation='Closest'); a = n('ShaderNodeTexImage', image=aux, interpolation='Closest')
    s = n('ShaderNodeSeparateColor', {0: a.outputs[0]})
    v = n('ShaderNodeAttribute', attribute_name='tono')
    mul = n('ShaderNodeVectorMath', {0: c.outputs[0], 1: v.outputs['Fac']}, operation='MULTIPLY')
    b = n('ShaderNodeBump', {'Strength': .35, 'Distance': .05, 'Height': s.outputs[0]})
    lz = n('ShaderNodeValue', name='luz'); lz.outputs[0].default_value = luz
    e = n('ShaderNodeMath', {0: s.outputs[1], 1: lz.outputs[0]}, operation='MULTIPLY')
    p = n('ShaderNodeBsdfPrincipled', {'Base Color': mul.outputs[0], 'Roughness': .82, 'Specular IOR Level': .3,
                                       'Normal': b.outputs[0], 'Alpha': s.outputs[2], 'Emission Color': c.outputs[0], 'Emission Strength': e.outputs[0]})
    g = n('ShaderNodeGroup', node_tree=nieb); m.node_tree.links.new(p.outputs[0], g.inputs[0])
    o = n('ShaderNodeOutputMaterial'); m.node_tree.links.new(g.outputs[0], o.inputs[0])
    return m


def mat_liso(nieb, nombre, rgb, rug=.7, emis=0., metal=0., conniebla=True):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; n = N(m.node_tree)
    c = (*rgb, 1)
    p = n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': rug, 'Metallic': metal, 'Emission Color': c, 'Emission Strength': emis}, name='P')
    o = n('ShaderNodeOutputMaterial'); s = p.outputs[0]
    if conniebla:
        g = n('ShaderNodeGroup', node_tree=nieb); m.node_tree.links.new(s, g.inputs[0]); s = g.outputs[0]
    m.node_tree.links.new(s, o.inputs[0]); return m


# --- voxeles ---
# tipo de bloque -> (arriba, lado, abajo)
B = {}
def _b(nom, *caras):
    a, l, d = (caras * 3)[:3] if len(caras) == 1 else caras
    B[nom] = (len(B) + 1, T[a], T[l], T[d])
for nm in ('tierra piedra adoquin musgo tablon hojas hojas2 camino yeso yeso_viga teja_roja teja_azul ventana puerta_a puerta_b '
           'arena gigante gigante_musgo gigante_grieta paja ladrillo toldo borde_vacio nieve viga pan tablon_osc piedra_osc').split():
    _b(nm, nm)
_b('cesped', 'cesped', 'cesped_lado', 'tierra'); _b('tronco', 'tronco_top', 'tronco', 'tronco_top')
ID = {k: v[0] for k, v in B.items()}
CARAS = np.zeros((len(B) + 1, 3), int)
for v in B.values(): CARAS[v[0]] = v[1:]
CALADO = np.zeros(len(B) + 1, bool); CALADO[[ID['hojas'], ID['hojas2']]] = True

DIRS = [((1, 0, 0), 1, [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]), ((-1, 0, 0), 1, [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)]),
        ((0, 1, 0), 1, [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)]), ((0, -1, 0), 1, [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
        ((0, 0, 1), 0, [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]), ((0, 0, -1), 2, [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)])]


def malla(G, origen=(0, 0, 0), celda=1., semilla=0):
    """Devuelve vertices, uv y tono de las caras visibles de una rejilla de tipos."""
    P = np.pad(G, 1); Vs, Us, Ts = [], [], []
    sol = P > 0; opaco = sol & ~CALADO[P]
    tono = np.random.default_rng(semilla).uniform(.86, 1.1, G.shape)
    k = int(round(1 / celda))
    if k > 1:
        g = np.random.default_rng(semilla).uniform(.86, 1.1, tuple(math.ceil(s / k) for s in G.shape))
        tono = g.repeat(k, 0).repeat(k, 1).repeat(k, 2)[:G.shape[0], :G.shape[1], :G.shape[2]]
    c = slice(1, -1)
    for (dx, dy, dz), cara, esq in DIRS:
        vec = opaco[1 + dx:P.shape[0] - 1 + dx, 1 + dy:P.shape[1] - 1 + dy, 1 + dz:P.shape[2] - 1 + dz]
        mism = P[1 + dx:P.shape[0] - 1 + dx, 1 + dy:P.shape[1] - 1 + dy, 1 + dz:P.shape[2] - 1 + dz] == G
        vis = sol[c, c, c] & ~vec & ~(mism & ~CALADO[G])
        idx = np.argwhere(vis)
        if not len(idx): continue
        q = idx[:, None, :] + np.array(esq)[None]
        Vs.append(q.reshape(-1, 3) * celda + np.array(origen))
        tl = CARAS[G[vis], cara]
        pos = q * celda; base = np.floor((idx[:, None, :] + .001) * celda)
        fr = pos - base
        if dz: u, v = fr[..., 0], fr[..., 1]
        elif dx: u, v = (fr[..., 1] if dx > 0 else 1 - fr[..., 1]), fr[..., 2]
        else: u, v = (1 - fr[..., 0] if dy > 0 else fr[..., 0]), fr[..., 2]
        u = np.clip(u, .002, .998); v = np.clip(v, .002, .998)
        U = np.stack([((tl % GRID)[:, None] + u) / GRID, ((tl // GRID)[:, None] + v) / GRID], -1)
        Us.append(U.reshape(-1, 2)); Ts.append(tono[vis])
    if not Vs: return np.zeros((0, 3)), np.zeros((0, 2)), np.zeros(0)
    return np.concatenate(Vs), np.concatenate(Us), np.concatenate(Ts)


def a_malla(me, V, U, To):
    nq = len(V) // 4
    me.clear_geometry()
    me.vertices.add(nq * 4); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    me.loops.add(nq * 4); me.loops.foreach_set('vertex_index', np.arange(nq * 4, dtype=np.int32))
    me.polygons.add(nq); me.polygons.foreach_set('loop_start', np.arange(0, nq * 4, 4, dtype=np.int32))
    me.update(calc_edges=True)
    uv = me.uv_layers.new(name='uv'); uv.data.foreach_set('uv', U.astype(np.float32).ravel())
    at = me.attributes.new('tono', 'FLOAT', 'FACE'); at.data.foreach_set('value', To.astype(np.float32))
    me.shade_flat()


def objeto(nombre, G, mat, origen=(0, 0, 0), celda=1., semilla=0, padre=None):
    me = bpy.data.meshes.new(nombre); a_malla(me, *malla(G, origen, celda, semilla)); me.materials.append(mat)
    o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); o.parent = padre
    return o


class Rejilla:
    """Rejilla en metros con celdas de medio bloque: un bloque normal son 2x2x2 celdas."""
    def __init__(s, x0, y0, z0, x1, y1, z1, celda=.5):
        s.o = (x0, y0, z0); s.c = celda; s.k = int(round(1 / celda))
        s.G = np.zeros(((x1 - x0) * s.k, (y1 - y0) * s.k, (z1 - z0) * s.k), np.uint8)
    def _i(s, v, e): return int(round((v - s.o[e]) * s.k))
    def caja(s, x0, y0, z0, x1, y1, z1, tipo):
        a = [max(0, s._i(v, i)) for i, v in enumerate((x0, y0, z0))]; b = [max(0, s._i(v, i)) for i, v in enumerate((x1, y1, z1))]
        s.G[a[0]:b[0], a[1]:b[1], a[2]:b[2]] = ID[tipo] if tipo else 0
    def bloque(s, x, y, z, tipo): s.caja(x, y, z, x + 1, y + 1, z + 1, tipo)


def ruido2(nx, ny, esc, seed):
    r = np.random.default_rng(seed); g = r.random((int(nx / esc) + 3, int(ny / esc) + 3))
    x = np.arange(nx) / esc; y = np.arange(ny) / esc; xi, yi = x.astype(int), y.astype(int)
    fx = (x - xi); fy = (y - yi); fx = (fx * fx * (3 - 2 * fx))[:, None]; fy = (fy * fy * (3 - 2 * fy))[None]
    a = g[np.ix_(xi, yi)]; b = g[np.ix_(xi + 1, yi)]; c = g[np.ix_(xi, yi + 1)]; d = g[np.ix_(xi + 1, yi + 1)]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
