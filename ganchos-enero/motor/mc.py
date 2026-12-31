# Lee los bloques, modelos, casas de aldea y criaturas de la copia de Minecraft del usuario (el .jar) y los pasa a Blender.
# Ningun archivo del juego se guarda en este repo: solo se leen del .jar indicado en MC_JAR.
import bpy, zipfile, json, gzip, struct, io, os, math, random, numpy as np
from mathutils import Matrix, Vector

JAR = os.environ.get('MC_JAR', os.path.expandvars(r'%APPDATA%\.minecraft\versions\1.21.7\1.21.7.jar'))
Z = zipfile.ZipFile(JAR)
PI = math.pi
VERDE, FOLLAJE, ABEDUL, ABETO, AGUA = (0x91, 0xBD, 0x59), (0x77, 0xAB, 0x2F), (0x80, 0xA7, 0x55), (0x61, 0x99, 0x61), (0x3F, 0x76, 0xE4)


def lin(c): return tuple(((v / 255 + .055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in c)


# ---------- texturas ----------
_px, _img = {}, {}
def pixeles(nom):
    """Textura del jar como matriz RGBA de 0 a 255, primera fila arriba. Las animadas dan su primer fotograma."""
    if nom not in _px:
        ruta = 'assets/minecraft/textures/%s.png' % nom; tmp = os.path.join(bpy.app.tempdir or '/tmp', 'mc_%s.png' % nom.replace('/', '_'))
        with open(tmp, 'wb') as f: f.write(Z.read(ruta))
        im = bpy.data.images.load(tmp); im.colorspace_settings.name = 'Non-Color'
        w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(tmp)
        a = np.round(a.reshape(h, w, 4)[::-1] * 255)
        if ruta + '.mcmeta' in Z.namelist() and h > w and 'animation' in json.loads(Z.read(ruta + '.mcmeta')): a = a[:w]
        _px[nom] = a
    return _px[nom]


def imagen(nombre, a):
    h, w = a.shape[:2]; im = bpy.data.images.new(nombre, w, h, alpha=True); im.pixels.foreach_set((a[::-1] / 255).astype(np.float32).ravel()); im.update(); im.pack(); return im


class N:
    def __init__(s, arbol): s.a = arbol; s.n = arbol.nodes; s.n.clear()
    def __call__(s, tipo, ent=None, **k):
        nd = s.n.new(tipo)
        for a, b in k.items(): setattr(nd, a, b)
        for a, b in (ent or {}).items():
            if isinstance(b, bpy.types.NodeSocket): s.a.links.new(b, nd.inputs[a])
            else: nd.inputs[a].default_value = b
        return nd


NIEBLA = None
def niebla():
    """Grupo que mezcla la niebla segun la distancia a la camara; color y densidad se cambian por plano."""
    global NIEBLA
    g = NIEBLA = bpy.data.node_groups.new('niebla', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    n = N(g); e, s = n('NodeGroupInput'), n('NodeGroupOutput'); lp = n('ShaderNodeLightPath')
    c = n('ShaderNodeRGB', name='color'); d = n('ShaderNodeValue', name='densidad'); ini = n('ShaderNodeValue', name='inicio')
    m = n('ShaderNodeMath', {0: lp.outputs['Ray Length'], 1: ini.outputs[0]}, operation='SUBTRACT', use_clamp=False)
    m = n('ShaderNodeMath', {0: m.outputs[0], 1: 0.}, operation='MAXIMUM')
    m = n('ShaderNodeMath', {0: m.outputs[0], 1: d.outputs[0]}, operation='MULTIPLY'); m = n('ShaderNodeMath', {0: m.outputs[0], 1: -1.}, operation='MULTIPLY')
    m = n('ShaderNodeMath', {0: m.outputs[0]}, operation='EXPONENT'); m = n('ShaderNodeMath', {0: 1., 1: m.outputs[0]}, operation='SUBTRACT')
    m = n('ShaderNodeMath', {0: m.outputs[0], 1: lp.outputs['Is Camera Ray']}, operation='MULTIPLY')
    x = n('ShaderNodeMixShader', {0: m.outputs[0], 1: e.outputs[0], 2: n('ShaderNodeEmission', {'Color': c.outputs[0]}).outputs[0]}); g.links.new(x.outputs[0], s.inputs[0]); return g


_mat = {}; RELIEVE = os.environ.get('RELIEVE') == '1'
LUCES = {'lantern': 6, 'torch': 5, 'campfire_fire': 9, 'campfire_log_lit': 1.2, 'fire_0': 9, 'lava_still': 5, 'glowstone': 5, 'redstone_lamp_on': 4, 'soul_lantern': 5}
def material(tex, tinte=None, rug=.85, emis=None, metal=0., nombre=None, px=None, espec=.25):
    """Material de una textura del juego: pixeles nitidos; con RELIEVE=1, cada pixel a su altura."""
    k = nombre or (tex, tinte)
    if k in _mat: return _mat[k]
    a = pixeles(tex) if px is None else px
    m = bpy.data.materials.new(str(k)[:60]); m.use_nodes = True; n = N(m.node_tree)
    t = n('ShaderNodeTexImage', image=imagen(str(k)[:60], a), interpolation='Closest', name='tex'); c = t.outputs[0]
    if tinte: c = n('ShaderNodeVectorMath', {0: c, 1: lin(tinte)}, operation='MULTIPLY').outputs[0]
    e = LUCES.get(tex.split('/')[-1], 0) if emis is None else emis
    v = n('ShaderNodeValue', name='luz'); v.outputs[0].default_value = e
    if e and emis is None:      # en faroles y antorchas solo brillan los pixeles claros
        b = n('ShaderNodeMapRange', {0: n('ShaderNodeRGBToBW', {0: c}).outputs[0], 1: .25, 2: .7}); luz = n('ShaderNodeMath', {0: b.outputs[0], 1: v.outputs[0]}, operation='MULTIPLY').outputs[0]
    else: luz = v.outputs[0]
    p = n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': rug, 'Metallic': metal, 'Specular IOR Level': espec, 'Emission Color': c, 'Emission Strength': luz}, name='P')
    if a[..., 3].min() < 250: m.node_tree.links.new(t.outputs[1], p.inputs['Alpha'])
    if RELIEVE and not e:       # cada pixel, a su altura: los claros sobresalen y brillan un poco, los oscuros se hunden, y las aristas salen matadas
        M = lambda op, x, y=0.: n('ShaderNodeMath', {0: x, 1: y}, operation=op).outputs[0]; suave = n('ShaderNodeTexImage', image=t.image, interpolation='Linear'); alto = n('ShaderNodeRGBToBW', {0: suave.outputs[0]}).outputs[0]; b = n('ShaderNodeRGBToBW', {0: t.outputs[0]}).outputs[0]
        q = n('ShaderNodeSeparateXYZ', {0: n('ShaderNodeVectorMath', {0: n('ShaderNodeVectorMath', {0: n('ShaderNodeUVMap').outputs[0], 1: (a.shape[1], a.shape[0], 1)}, operation='MULTIPLY').outputs[0]}, operation='FRACTION').outputs[0]})
        junta = M('MINIMUM', *[M('MINIMUM', q.outputs[z], M('SUBTRACT', 1., q.outputs[z])) for z in (0, 1)]); junta = n('ShaderNodeMapRange', {0: junta, 1: 0., 2: .16}, interpolation_type='SMOOTHSTEP').outputs[0]
        u = n('ShaderNodeBump', {'Strength': .8, 'Distance': .03, 'Height': M('ADD', M('MULTIPLY', alto, .7 if tex.startswith('entity') else 1.6), M('MULTIPLY', junta, 0. if tex.startswith('entity') else .10))}); a[..., 3].min() >= 250 and m.node_tree.links.new(n('ShaderNodeBevel', {'Radius': .014}, samples=3).outputs[0], u.inputs['Normal']); m.node_tree.links.new(u.outputs[0], p.inputs['Normal'])
        r = n('ShaderNodeMapRange', {0: b, 1: .10, 2: .75, 3: min(1., rug + .08), 4: max(.2, rug - .30)}); m.node_tree.links.new(r.outputs[0], p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value = max(espec, .38)
    g = n('ShaderNodeGroup', {0: p.outputs[0]}, node_tree=NIEBLA); n('ShaderNodeOutputMaterial', {0: g.outputs[0]}); _mat[k] = m; return m


def liso(nombre, rgb, rug=.7, emis=0., alfa=1., conniebla=True):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; n = N(m.node_tree); c = (*lin(rgb), 1)
    p = n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': rug, 'Emission Color': c, 'Emission Strength': emis, 'Alpha': alfa}, name='P'); s = p.outputs[0]
    if conniebla: s = n('ShaderNodeGroup', {0: s}, node_tree=NIEBLA).outputs[0]
    n('ShaderNodeOutputMaterial', {0: s}); return m


# ---------- modelos de bloque ----------
_mod = {}
def modelo(nom):
    nom = nom.split(':')[-1]
    if nom in _mod: return _mod[nom]
    j = json.loads(Z.read('assets/minecraft/models/%s.json' % nom)); tx, el = {}, None
    if 'parent' in j and not j['parent'].startswith('builtin'):
        p = modelo(j['parent']); tx = dict(p[0]); el = p[1]
    tx.update(j.get('textures', {})); el = j.get('elements', el); _mod[nom] = (tx, el); return _mod[nom]


def _tex(tx, r):
    while r.startswith('#'): r = tx.get(r[1:], 'block/debug')
    return r.split(':')[-1]


ESQ = {'north': ((1, 1, 0), (1, 0, 0), (0, 0, 0), (0, 1, 0)), 'south': ((0, 1, 1), (0, 0, 1), (1, 0, 1), (1, 1, 1)), 'west': ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)),
       'east': ((1, 1, 1), (1, 0, 1), (1, 0, 0), (1, 1, 0)), 'up': ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)), 'down': ((0, 0, 1), (0, 0, 0), (1, 0, 0), (1, 0, 1))}
DIR = {'north': (0, 0, -1), 'south': (0, 0, 1), 'west': (-1, 0, 0), 'east': (1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}


def _uvpos(d, p):
    """UV por defecto de un punto (0 a 16) en la cara d."""
    x, y, z = p; return {'north': (16 - x, 16 - y), 'south': (x, 16 - y), 'west': (z, 16 - y), 'east': (16 - z, 16 - y), 'up': (x, z), 'down': (x, 16 - z)}[d]


def _rot(ax, g):
    g = math.radians(g); c, s = math.cos(g), math.sin(g)
    return np.array({'x': ((1, 0, 0), (0, c, -s), (0, s, c)), 'y': ((c, 0, s), (0, 1, 0), (-s, 0, c)), 'z': ((c, -s, 0), (s, c, 0), (0, 0, 1))}[ax])


TINTE = {'birch_leaves': ABEDUL, 'spruce_leaves': ABETO, 'water': AGUA}
_car = {}
def caras(modnom, rx=0, ry=0, uvlock=False, bloque=''):
    """Caras de un modelo ya girado: lista de (4 puntos 0-1 en ejes del juego, 4 uv 0-1, textura, tinte, direccion de tapado)."""
    k = (modnom, rx, ry, uvlock, bloque)
    if k in _car: return _car[k]
    tx, el = modelo(modnom); R = _rot('y', -ry) @ _rot('x', -rx); out = []
    for e in el or []:
        a, b = np.array(e['from'], float), np.array(e['to'], float)
        for d, f in e['faces'].items():
            esq = np.array(ESQ[d]); P = a + (b - a) * esq
            if 'uv' in f: u0, v0, u1, v1 = f['uv']
            else:
                q = [_uvpos(d, p) for p in P]; u0, v0 = q[0]; u1, v1 = q[2]
            r = f.get('rotation', 0) // 90; uv = []
            for i in range(4): j = (i + r) % 4; uv.append((u0 if j in (0, 1) else u1, v0 if j in (0, 3) else v1))
            if 'rotation' in e:
                o = np.array(e['rotation']['origin'], float); ax = e['rotation']['axis']; g = e['rotation']['angle']; M = _rot(ax, g); P = P - o
                if e['rotation'].get('rescale'):
                    esc = np.full(3, 1 / math.cos(math.radians(abs(g)))); esc['xyz'.index(ax)] = 1; P = P * esc
                P = P @ M.T + o
            t = _tex(tx, f['texture'])
            if 'overlay' in t: P = P + np.array(DIR[d]) * .03
            P = (P - 8) @ R.T + 8; dn = R @ np.array(DIR[d]); nd = min(DIR, key=lambda q: np.abs(np.array(DIR[q]) - dn).sum())
            if uvlock: uv = [_uvpos(nd, p) for p in P]
            c = f.get('cullface'); cd = None
            if c: cn = R @ np.array(DIR['down' if c == 'bottom' else c]); cd = min(DIR, key=lambda q: np.abs(np.array(DIR[q]) - cn).sum())
            ti = None
            if 'tintindex' in f: ti = TINTE.get(bloque, FOLLAJE if ('leaves' in bloque or bloque == 'vine') else VERDE)
            out.append((P / 16, np.array(uv) / 16, t, ti, cd))
    _car[k] = out; return out


_est = {}
def estado(nom):
    if nom not in _est: _est[nom] = json.loads(Z.read('assets/minecraft/blockstates/%s.json' % nom))
    return _est[nom]


def _cumple(w, pr):
    if 'OR' in w: return any(_cumple(q, pr) for q in w['OR'])
    if 'AND' in w: return all(_cumple(q, pr) for q in w['AND'])
    return all(str(pr.get(k, 'false')) in str(v).lower().split('|') for k, v in w.items())


def partes(nom, pr, semilla):
    """Modelos que forman un bloque con sus propiedades. El juego elige al azar entre variantes; aqui segun la posicion."""
    j = estado(nom); sel = []
    if 'variants' in j:
        for k, v in j['variants'].items():
            if all(str(pr.get(c.split('=')[0], c.split('=')[1])) == c.split('=')[1] for c in k.split(',') if c): sel.append(v); break
    else: sel = [p['apply'] for p in j['multipart'] if 'when' not in p or _cumple(p['when'], pr)]
    return [v[semilla % len(v)] if isinstance(v, list) else v for v in sel]


_opa = {}
def opaco(nom):
    if nom not in _opa:
        if nom in ('air', 'water', 'lava', 'cave_air', 'chest', 'bell', 'structure_void') or nom.endswith('_bed'): _opa[nom] = False
        else:
            ok = False
            try:
                for p in partes(nom, {}, 0):
                    tx, el = modelo(p['model'])
                    for e in el or []:
                        if e['from'] == [0, 0, 0] and e['to'] == [16, 16, 16] and all(pixeles(_tex(tx, f['texture']))[..., 3].min() > 250 for f in e['faces'].values() if 'overlay' not in _tex(tx, f['texture'])): ok = True
            except KeyError: pass
            _opa[nom] = ok
    return _opa[nom]


class Mundo:
    """Bloques del juego en un diccionario. Ejes de Blender: x igual, y = -z del juego, z = altura."""
    def __init__(s): s.b = {}
    def pon(s, x, y, z, nom, **pr): s.b[(x, y, z)] = (nom, pr)
    def quita(s, x, y, z): s.b.pop((x, y, z), None)
    def caja(s, x0, y0, z0, x1, y1, z1, nom, **pr):
        for x in range(x0, x1):
            for y in range(y0, y1):
                for z in range(z0, z1):
                    if nom: s.b[(x, y, z)] = (nom, pr)
                    else: s.b.pop((x, y, z), None)

    def malla(s, nombre, filtro=None, vecinos=None, padre=None):
        """Objeto con las caras visibles. vecinos: otro diccionario que tambien tapa caras."""
        V, U, Mi, mats, idx = [], [], [], [], {}
        def es(p):
            q = s.b.get(p) or (vecinos.get(p) if vecinos else None); return q[0] if q else 'air'
        for (x, y, z), (nom, pr) in s.b.items():
            if filtro and not filtro(x, y, z): continue
            if nom in ESPECIAL or nom in ('air', 'water'): continue
            sem = (x * 3129871 ^ y * 116129781 ^ z * 7919) & 0xffff; sem = (sem * sem * 42317 + sem * 11) >> 8
            tap = {}
            for d, (a, b, c) in DIR.items():
                v = es((x + a, y - c, z + b)); tap[d] = opaco(v) or (v == nom and ('glass' in nom or 'ice' in nom))
            if all(tap.values()): continue
            if 'leaves' in nom and all(tap[d] or 'leaves' in es((x + DIR[d][0], y - DIR[d][2], z + DIR[d][1])) for d in DIR): continue
            for p in partes(nom, pr, sem):
                for P, uv, t, ti, cd in caras(p['model'], p.get('x', 0), p.get('y', 0), p.get('uvlock', False), nom):
                    if cd and tap[cd]: continue
                    k = (t, ti)
                    if k not in idx: idx[k] = len(mats); mats.append(material(t, ti, rug=.12 if 'glass' in t else .85))
                    V.append(np.stack([x + P[:, 0], y + 1 - P[:, 2], z + P[:, 1]], 1)); U.append(uv); Mi.append(idx[k])
        o = objeto(nombre, np.concatenate(V) if V else np.zeros((0, 3)), np.concatenate(U) if U else np.zeros((0, 2)), Mi, mats, padre)
        for (x, y, z), (nom, pr) in s.b.items():
            if nom in ESPECIAL and not (filtro and not filtro(x, y, z)): ESPECIAL[nom](x, y, z, pr, o, nom)
        return o


def objeto(nombre, V, U, Mi, mats, padre=None):
    me = bpy.data.meshes.new(nombre); nq = len(V) // 4
    me.vertices.add(nq * 4); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(nq * 4); me.loops.foreach_set('vertex_index', np.arange(nq * 4, dtype=np.int32))
    me.polygons.add(nq); me.polygons.foreach_set('loop_start', np.arange(0, nq * 4, 4, dtype=np.int32)); me.update(calc_edges=True)
    uv = me.uv_layers.new(name='uv'); q = U.copy(); q[:, 1] = 1 - q[:, 1]; uv.data.foreach_set('uv', q.astype(np.float32).ravel())
    for m in mats: me.materials.append(m)
    if len(Mi): me.polygons.foreach_set('material_index', np.array(Mi, np.int32))
    me.shade_flat(); me.update(); o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); o.parent = padre; return o


# ---------- casas de aldea del juego (.nbt) ----------
def nbt(datos):
    f = io.BytesIO(gzip.decompress(datos)); r = lambda k: struct.unpack('>' + k, f.read(struct.calcsize(k)))[0]
    def s(): return f.read(r('H')).decode('utf8', 'replace')
    def v(t):
        if t in (1, 2, 3, 4, 5, 6): return r('bhiqfd'[t - 1])
        if t == 7: return f.read(r('i'))
        if t == 8: return s()
        if t == 9: q = r('b'); return [v(q) for _ in range(r('i'))]
        if t == 10:
            d = {}
            while True:
                q = r('b')
                if q == 0: return d
                n = s(); d[n] = v(q)
        if t in (11, 12): return [r('i' if t == 11 else 'q') for _ in range(r('i'))]
    r('b'); s(); return v(10)


def _parse(t):
    n, _, p = t.replace('minecraft:', '').partition('['); return n, dict(q.split('=') for q in p.rstrip(']').split(',') if q)


def estructura(nom):
    """{(x, y, z) en ejes de Blender: (bloque, propiedades)} de una casa del juego y su tamano."""
    d = nbt(Z.read('data/minecraft/structure/%s.nbt' % nom)); pal = [(p['Name'].split(':')[-1], p.get('Properties', {})) for p in d['palette']]; out = {}; sx, sy, sz = d['size']
    for b in d['blocks']:
        n, pr = pal[b['state']]
        if n == 'jigsaw': n, pr = _parse(b['nbt'].get('final_state', 'air'))
        if n in ('air', 'structure_void', 'cave_air'): continue
        x, y, z = b['pos']; out[(x, sz - 1 - z, y)] = (n, pr)
    return out, (sx, sz, sy)


# ---------- cajas de criatura (mismo reparto de textura que el juego) ----------
def caja_mob(u, v, x, y, z, w, h, d, tw, th, inf=0., espejo=False, corte=None):
    """Caras de una caja de modelo. corte=(a, b): solo el tramo de alto entre a y b (para codos y rodillas)."""
    a, b = corte or (0, h); x0, x1, z0, z1 = x - inf, x + w + inf, z - inf, z + d + inf; y0 = y + a - (inf if a == 0 else 0); y1 = y + b + (inf if b == h else 0)
    if espejo: x0, x1 = x1, x0
    q = lambda X, Y, W: (X, Y, W); us = (u, u + d, u + d + w, u + d + 2 * w, u + 2 * d + w, u + 2 * d + 2 * w); v0, v1 = v, v + d; va, vb = v1 + a, v1 + b
    F = [((q(x1, y0, z1), q(x0, y0, z1), q(x0, y0, z0), q(x1, y0, z0)), (us[1], v0, us[2], v1)), ((q(x1, y1, z0), q(x0, y1, z0), q(x0, y1, z1), q(x1, y1, z1)), (us[2], v1, us[3], v0)),
         ((q(x0, y0, z0), q(x0, y0, z1), q(x0, y1, z1), q(x0, y1, z0)), (us[0], va, us[1], vb)), ((q(x1, y0, z0), q(x0, y0, z0), q(x0, y1, z0), q(x1, y1, z0)), (us[1], va, us[2], vb)),
         ((q(x1, y0, z1), q(x1, y0, z0), q(x1, y1, z0), q(x1, y1, z1)), (us[2], va, us[4], vb)), ((q(x0, y0, z1), q(x1, y0, z1), q(x1, y1, z1), q(x0, y1, z1)), (us[4], va, us[5], vb))]
    V, U = [], []
    for P, (ul, vt, ur, vb_) in F:
        P = np.array(P, float); uv = np.array([(ur, vt), (ul, vt), (ul, vb_), (ur, vb_)], float) / (tw, th)
        if espejo: P, uv = P[::-1], uv[::-1]
        V.append(np.stack([-P[:, 2], P[:, 0], -P[:, 1]], 1) / 16); U.append(uv)      # mira hacia +x, izquierda = +y
    return np.concatenate(V), np.concatenate(U)


def pieza(nombre, cajas, mats, piv, padre, tw=64, th=64):
    """cajas: (u, v, x, y, z, w, h, d, extra). piv: pivote en pixeles del modelo respecto al del padre."""
    VV, UU, Mi = [], [], []
    for c in cajas:
        k = c[8] if len(c) > 8 else {}; mi = k.get('mat', 0); V, U = caja_mob(*c[:8], tw, th, **{a: b for a, b in k.items() if a != 'mat'}); VV.append(V); UU.append(U); Mi += [mi] * (len(V) // 4)
    o = objeto(nombre, np.concatenate(VV) if VV else np.zeros((0, 3)), np.concatenate(UU) if UU else np.zeros((0, 2)), Mi, mats, padre); o.location = (-piv[2] / 16, piv[0] / 16, -piv[1] / 16); return o


def vacio(nombre, padre=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(nombre, None); bpy.context.scene.collection.objects.link(o); o.parent = padre; o.location = loc; return o


def capas(*noms):
    """Superpone texturas del mismo tamano (piel, ropa de bioma, oficio)."""
    a = pixeles(noms[0]).copy()
    for n in noms[1:]:
        b = pixeles(n); al = b[..., 3:] / 255; a[..., :3] = a[..., :3] * (1 - al) + b[..., :3] * al; a[..., 3] = np.maximum(a[..., 3], b[..., 3])
    return a


def _cama(x, y, z, pr, padre, nom):
    g = {'north': 180, 'south': 0, 'west': 90, 'east': 270}[pr['facing']]; cab = pr.get('part') == 'head'
    m = material('entity/bed/' + nom.replace('_bed', '')); r = vacio('cama', padre, (x + .5, y + .5, z)); r.rotation_euler.z = math.radians({'north': 90, 'south': -90, 'west': 180, 'east': 0}[pr['facing']])
    media_cama(r, m, cab)


def media_cama(padre, m, cab):
    """Mitad de cama mirando a +x (cabecera hacia +x), centrada en el bloque."""
    V, U = caja_mob(0, 0 if cab else 22, 0, 0, 0, 16, 16, 6, 64, 64)   # caja tumbada: x ancho, y largo, z alto
    P = np.stack([-V[:, 0] * 16, V[:, 1] * 16, -V[:, 2] * 16], 1)      # vuelve a ejes del modelo
    B = np.stack([.5 - P[:, 1] / 16, P[:, 0] / 16 - .5, (9 - P[:, 2]) / 16], 1); B[:, 1] *= -1
    B = B.reshape(-1, 4, 3)[:, ::1].reshape(-1, 3); VV, UU = [B], [U]
    for sy, (uu, vv) in ((-1, (50, 6 if cab else 0)), (1, (50, 18 if cab else 12))):
        a, b = caja_mob(uu, vv, 0, 0, 0, 3, 3, 3, 64, 64); a = a - a.min(0); a[:, 0] += (.5 - 3 / 16) if cab else -.5; a[:, 1] += (.5 - 3 / 16) if sy > 0 else -.5; VV.append(a); UU.append(b)
    V = np.concatenate(VV); return objeto('mediacama', V, np.concatenate(UU), [0] * (len(V) // 4), [m], padre)


def _cofre(x, y, z, pr, padre, nom):
    m = material('entity/chest/normal'); r = vacio('cofre', padre, (x + .5, y + .5, z)); r.rotation_euler.z = math.radians({'north': 90, 'south': -90, 'west': 180, 'east': 0}[pr.get('facing', 'north')])
    for u, v, w, h, d, px, py, pz in ((0, 19, 14, 10, 14, -7, 0, -7), (0, 0, 14, 5, 14, -7, 9, -7), (0, 0, 2, 4, 1, -1, 7, -8)):
        a, b = caja_mob(u, v, px, -py - h, pz, w, h, d, 64, 64); objeto('cofre', a, b, [0] * 6, [m], r)


def campana(padre, loc=(0, 0, 0)):
    """Cuerpo de la campana con el pivote arriba, para que pueda balancearse."""
    m = material('entity/bell/bell_body', rug=.35, metal=.6); r = vacio('campana', padre, loc)
    for u, v, w, h, d, px, py, pz in ((0, 0, 6, 7, 6, -3, 0, -3), (0, 13, 8, 2, 8, -4, 7, -4)):
        a, b = caja_mob(u, v, px, py, pz, w, h, d, 32, 32); objeto('campanac', a, b, [0] * 6, [m], r)
    return r


def _campana(x, y, z, pr, padre, nom):
    campana(padre, (x + .5, y + .5, z + 13 / 16))
    for p in partes('bell', pr, 0):
        V, U, T = [], [], []
        for P, uv, t, ti, cd in caras(p['model'], p.get('x', 0), p.get('y', 0)): V.append(np.stack([x + P[:, 0], y + 1 - P[:, 2], z + P[:, 1]], 1)); U.append(uv); T.append(t)
        us = sorted(set(T)); objeto('soporte', np.concatenate(V), np.concatenate(U), [us.index(t) for t in T], [material(t) for t in us], padre)


ESPECIAL = {'chest': _cofre, 'bell': _campana}
for _c in 'white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black'.split(): ESPECIAL[_c + '_bed'] = _cama
