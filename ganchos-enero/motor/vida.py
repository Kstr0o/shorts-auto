# Capa de acabado comun a todas las historias (VIDA=1 en render.py): caras con boca y risa de verdad, parpadeos, rebote y polvo al caer, pulso de camara, estela de movimiento y grano fino en los materiales.
# No toca los planos: mueve() llama al mover() de cada plano y anade lo demas encima.
import bpy, math, zlib, numpy as np
from mathutils import Vector, Euler
import mc, seres, efectos as fx
from mc import N
from seres import Q, rad, placa

FPS = 30
def mezcla(e, r, k=.5):
    """e movido k hacia r girando por el camino corto; los angulos sueltos no valen cerca de 90 grados."""
    p, q = e.to_quaternion(), r.to_quaternion(); a = p.rotation_difference(q).angle; a = min(a, 2 * math.pi - a)
    return p.slerp(q, k).to_euler('XYZ', e) if a < 1. else e.copy()
def cerca(a, c):
    """El mismo giro a, escrito con los angulos mas parecidos a los de c."""
    return a if max(abs(x - y) for x, y in zip(a, c)) < .25 else tuple(Euler(a).to_quaternion().to_euler('XYZ', Euler(c)))
semilla = lambda s: zlib.crc32(s.encode()) / 2 ** 32


# ---------- materiales ----------
TIPOS = (('hoja', ('leaves', 'short_grass', 'tall_grass', 'poppy', 'dandelion', 'daisy', 'cornflower', 'bluet', 'wheat', 'vine', 'fern', 'carrots', 'potatoes', 'sugar_cane')), ('tronco', ('_log', 'bark')), ('madera', ('planks', 'door', 'barrel', 'bookshelf', 'chest', 'crafting', 'composter', 'loom', 'cartography', 'ladder', 'sign')),
         ('metal', ('iron', 'anvil', 'bell', 'lantern', 'chain', 'gold', 'copper', 'bucket', 'sword', 'shears')), ('tela', ('wool', 'bed', 'carpet', 'banner')), ('ser', ('entity', 'villager', 'steve', 'aldeano', 'player')),
         ('piedra', ('stone', 'cobble', 'andesite', 'diorite', 'granite', 'ore', 'brick', 'furnace', 'deepslate', 'calcite', 'smoker')), ('tierra', ('dirt', 'grass_block', 'gravel', 'sand', 'path', 'farmland', 'clay', 'mud', 'hay')))
def tipo(k):
    if k.startswith('item_'): return 'metal' if any(q in k for q in ('iron', 'bucket', 'sword')) else None
    return next((t for t, L in TIPOS if any(q in k for q in L)), None)


def detalle(m, k):
    """Grano propio de cada material dentro de cada pixel: veta, poro, trama, piel. El dibujo del juego no cambia."""
    t = tipo(k); a = m.node_tree; P = a.nodes.get('P')
    if not t or not P or P.inputs['Base Color'].links == () or not P.inputs['Base Color'].links: return
    def n(tp, ent=None, **kw):
        nd = a.nodes.new(tp); [setattr(nd, x, y) for x, y in kw.items()]
        for x, y in (ent or {}).items(): a.links.new(y, nd.inputs[x]) if isinstance(y, bpy.types.NodeSocket) else setattr(nd.inputs[x], 'default_value', y)
        return nd
    M = lambda op, x, y=0.: n('ShaderNodeMath', {0: x, 1: y}, operation=op).outputs[0]
    V = lambda op, x, y: n('ShaderNodeVectorMath', {0: x, 1: y}, operation=op).outputs[0]
    rui = lambda v, e, d=3., r=.6: n('ShaderNodeTexNoise', {'Vector': v, 'Scale': e, 'Detail': d, 'Roughness': r}).outputs[0]
    def rango(x, lo, hi, a0=.25, a1=.75): return n('ShaderNodeMapRange', {0: x, 1: a0, 2: a1, 3: lo, 4: hi}).outputs[0]
    c = P.inputs['Base Color'].links[0].from_socket; obj = n('ShaderNodeTexCoord').outputs['Object']; uv = n('ShaderNodeUVMap').outputs[0]; geo = n('ShaderNodeNewGeometry')
    grande = rango(rui(obj, .45, 2.), .90, 1.09)                                # manchas anchas: rompen la repeticion del bloque
    if t in ('madera', 'tronco'):
        b = n('ShaderNodeTexWhiteNoise', {0: V('FLOOR', V('ADD', obj, V('MULTIPLY', geo.outputs['True Normal'], (-.02, -.02, -.02))), (0, 0, 0))}, noise_dimensions='3D').outputs[0]
        s = n('ShaderNodeSeparateXYZ', {0: uv}); x, y = (s.outputs[0], s.outputs[1]) if t == 'madera' else (s.outputs[1], s.outputs[0])
        v = n('ShaderNodeCombineXYZ', {0: M('MULTIPLY', x, 2.2), 1: M('MULTIPLY', y, 46.), 2: M('MULTIPLY', b, 37.)}).outputs[0]; h = rui(v, 1., 4., .65); col = rango(h, .80, 1.13, .30, .70); fb, dist = .55, .012
        col = M('MULTIPLY', col, rango(b, .93, 1.07, 0., 1.))
    elif t == 'piedra': h = M('ADD', rui(obj, 30., 6., .68), M('MULTIPLY', rui(obj, 110., 2.), .35)); col = rango(h, .86, 1.12, .45, .90); fb, dist = .60, .016
    elif t == 'tierra':
        g = n('ShaderNodeTexVoronoi', {'Vector': obj, 'Scale': 26.}).outputs['Distance']; h = M('ADD', rui(obj, 38., 5., .7), M('MULTIPLY', M('SUBTRACT', 1., g), .45)); col = rango(h, .86, 1.12, .62, 1.05); fb, dist = .65, .018
    elif t == 'hoja': h = rui(obj, 24., 3.); col = rango(rui(obj, 1.1, 2.), .84, 1.16); fb, dist = .35, .010
    elif t == 'metal': s = V('MULTIPLY', obj, (6., 6., 130.)); h = rui(s, 1., 3.); col = rango(h, .94, 1.06); fb, dist = .15, .004
    else:                                                                      # tela y criaturas: trama fina en la ropa, piel lisa con algo de luz dentro
        h = M('MULTIPLY', M('ADD', rui(V('MULTIPLY', obj, (30., 30., 150.)), 1., 2.), rui(V('MULTIPLY', obj, (150., 150., 30.)), 1., 2.)), .5); col = rango(M('ADD', h, M('MULTIPLY', rui(obj, 9., 3.), .6)), .88, 1.10, .62, 1.0); fb, dist = .45, .006
        im = a.nodes['tex'].image; z = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(z); z = z.reshape(im.size[1], im.size[0], 4); r, g, b = z[..., 0], z[..., 1], z[..., 2]
        pi = ((r > .58) & (r - g > .10) & (r - g < .32) & (g - b > .02) & (g - b < .17)).astype(np.float32); q = np.repeat(pi[..., None], 4, 2); q[..., 3] = 1; jm = bpy.data.images.new('piel_' + k[:40], *im.size); jm.colorspace_settings.name = 'Non-Color'; jm.pixels.foreach_set(q.ravel()); jm.update(); jm.pack()
        piel = n('ShaderNodeTexImage', image=jm, interpolation='Closest').outputs[0]; no = M('SUBTRACT', 1., piel)
        col = n('ShaderNodeMix', {0: piel, 2: col, 3: rango(rui(obj, 5., 3.), .96, 1.05)}).outputs[0]; h = M('MULTIPLY', h, M('ADD', M('MULTIPLY', no, .9), .1))
        if t == 'ser': P.inputs['Subsurface Radius'].default_value = (1., .35, .18); P.inputs['Subsurface Scale'].default_value = .035; a.links.new(M('MULTIPLY', piel, .30), P.inputs['Subsurface Weight'])
        a.links.new(M('MULTIPLY', no, .35), P.inputs['Sheen Weight']); P.inputs['Sheen Roughness'].default_value = .4
    c2 = V('SCALE', c, (0, 0, 0)).node; a.links.new(M('MULTIPLY', col, grande), c2.inputs['Scale']); a.links.new(c2.outputs[0], P.inputs['Base Color'])
    u = n('ShaderNodeBump', {'Strength': fb, 'Distance': dist, 'Height': h})
    if P.inputs['Normal'].links: a.links.new(P.inputs['Normal'].links[0].from_socket, u.inputs['Normal'])
    a.links.new(u.outputs[0], P.inputs['Normal'])
    if t == 'hoja':                                                             # la luz atraviesa la hoja
        s = P.outputs[0].links[0].to_socket; tr = n('ShaderNodeBsdfTranslucent', {'Color': n('ShaderNodeVectorMath', {0: c2.outputs[0], 1: (1.5, 1.6, .7)}, operation='MULTIPLY').outputs[0]}); mx = n('ShaderNodeMixShader', {0: .38, 1: P.outputs[0], 2: tr.outputs[0]})
        al = P.inputs['Alpha'].links; x = n('ShaderNodeMixShader', {0: al[0].from_socket if al else 1., 1: n('ShaderNodeBsdfTransparent').outputs[0], 2: mx.outputs[0]})
        if al: a.links.remove(al[0]); P.inputs['Alpha'].default_value = 1.
        a.links.new(x.outputs[0], s)


# ---------- caras ----------
class Cara:
    """Boca con hueco, dientes y lengua, ojos de risa, lagrimas, colores y parpadeo para quien ya tiene boca y cejas."""
    def __init__(s, V, k, q):
        s.V, s.q, s.k = V, q, k; cab = q.j['cab']; X = 4 * Q; s.al = isinstance(q, seres.Aldeano); s.vieja = q.cara; s.w = 5.8 if s.al else 3.6; s.z = 1.15 if s.al else 1.35; s.f = semilla(k) * 2.7
        L = lambda n, rgb, rug=.6, e=0.: bpy.data.materials.get('v_' + n) or mc.liso('v_' + n, rgb, rug, e)
        o = lambda n, w, h, m, g: placa('v%s_%s' % (k, n), w, h, m, cab, (X, 0, 0), g)
        s.hu, s.di, s.le = o('hu', s.w, 1, L('hueco', (52, 14, 18), .9), .18), o('di', s.w - .9, 1, L('diente', (246, 242, 230), .35), .30), o('le', s.w * .55, 1, L('lengua', (214, 74, 82), .45), .26)
        osc = L('arco', (38, 24, 18), .7); s.ar = []
        for c in (2, 6):
            me = bpy.data.meshes.new('arco'); VV, F = [], []
            for y, z in ((-.95, -.35), (-.32, .30), (.32, .30), (.95, -.35)):
                b = len(VV); VV += [(x, (y + a) * Q, (z + d) * Q) for x in (0, .42 * Q) for a in (-.34, .34) for d in (-.34, .34)]; F += [tuple(b + i for i in f) for f in ((4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
            me.from_pydata(VV, [], F); me.materials.append(osc); a = bpy.data.objects.new('varco', me); bpy.context.scene.collection.objects.link(a); a.parent = cab; a.location = (X, (c - 4) * Q, 3.5 * Q); s.ar.append(a)
        la = L('lagrima', (150, 214, 255), .08, .25); s.la = [o('la%d' % i, .62, .95, la, .5) for i in (0, 1)]; ro = L('rubor', (232, 116, 104), .8); s.ro = [o('ro%d' % i, 1.5, .8, ro, .10) for i in (0, 1)]
        q.boca.scale = (.001,) * 3; q.cara = s.cara; s.cara()
    def cara(s, **p):
        t = s.V.t; bo, pa, su = p.get('boca', 0.), p.get('parp', 0.), p.get('susto', 0.)
        if pa < .05 and su < .75: u = (t + s.f) % (2.3 + s.f * .5); pa = max(0., 1 - abs(u - .07) / .07) if u < .14 else 0.; p['parp'] = pa
        s.vieja(**p); vis = s.V.ve(s.q); s.q.boca.hide_render = True; [setattr(o, 'hide_render', True) for o in getattr(s.q, 'par', ()) if not vis]; r = min(1., max(0., (bo - .35) / .3)) if p.get('parp', 0.) > .9 else 0.; X = 4 * Q
        al = max(.01, bo * (2.1 + .7 * r)); w = (.62 + .38 * r + .10 * bo * (1 - r)) if s.al else (.70 + .30 * r); z = s.z * Q - (.35 * bo) * Q; ve = vis and bo > .05
        for o in (s.hu, s.di, s.le): o.hide_render = not ve
        s.hu.scale = (1, w, al); s.hu.location = (X, 0, z); d = min(.62, al * .34); s.di.scale = (1, w, d); s.di.location = (X, 0, z + (al / 2 - d / 2 - .06) * Q); l = al * .42; s.le.scale = (1, w, l); s.le.location = (X, 0, z - (al / 2 - l / 2 - .05) * Q); s.le.hide_render |= bo < .35; s.di.hide_render |= bo < .22
        for i, o in enumerate(s.ar): o.hide_render = not (vis and r > .3); o.location.z = 3.45 * Q
        for i, o in enumerate(s.la): sg = -1 if i == 0 else 1; c = (t * 1.5 + .5 * i + s.f) % 1; o.hide_render = not (vis and r > .6 and c < .8); o.location = (X, sg * 3.35 * Q, (3.1 - 2.6 * c) * Q); o.scale = (1, .6 + .4 * math.sin(math.pi * c / .8), .6 + .5 * math.sin(math.pi * c / .8))
        for i, o in enumerate(s.ro): o.hide_render = not (vis and r > .3); o.location = (X, (-1 if i == 0 else 1) * 3.1 * Q, 2.1 * Q)
        if r > 0:
            for c in s.q.cej: c.location.z += .75 * r * Q


# ---------- movimiento ----------
class Vida:
    """V = Vida(E); V.plano(n, pre, mov, d) una vez por plano y V.mueve(t) por fotograma, justo antes de renderizar."""
    def __init__(V, E, estela=True, grano=True):
        V.E = E; V.t = 0.; V.estela = estela; V.texto = {q for v in E.grupos.values() if v.type == 'EMPTY' and any(len(o.data.materials) and o.name[:2] in ('cf', 'ja') or o.name[:3] in ('cie', 'nov', 'num', 'int') for o in v.children_recursive if o.type == 'MESH') for q in [v, *v.children_recursive]}      # cifras y letras siempre nitidas
        V.caidas = []; V.anim = []
        V.caras = {k: Cara(V, k, q) for k, q in E.gente.items() if hasattr(q, 'boca') and hasattr(q, 'cej') and q.cej and 'cab' in q.j}
        if grano: [detalle(m, k if isinstance(k, str) else k[0]) for k, m in list(mc._mat.items())]
        if hasattr(E, 'mano'):
            de = {id(q): k for k, q in E.gente.items()}; ma = E.mano; V.manos = set()
            def mano(q, *a): V.manos.add(de.get(id(q))); return ma(q, *a)
            E.mano = mano
        r = np.random.default_rng(4); n = 22; w = np.linspace(0, 6.283, n, False) + r.uniform(-.15, .15, n); u = r.uniform(.8, 1.3, n); V.pv = np.stack([np.cos(w) * 2.1 * u, np.sin(w) * 2.1 * u, r.uniform(.1, .5, n)], 1); V.pp = np.stack([np.cos(w) * .22, np.sin(w) * .22, np.full(n, .05)], 1)
        V.po = [fx.Polvo('vpol%d' % i, n, V.pp, V.pv, .42, .75, (214, 192, 156), 7 + i, .55, sube=.25, freno=5.) for i in range(3)]; E.sueltos += [p.s for p in V.po]
    def ve(V, q): return not q.j['cab'].hide_render
    def plano(V, pre, mov, d):
        """Repasa el plano sin renderizar para saber cuando cae alguien y con que fuerza."""
        V.pre, V.mov, V.d = pre, mov, d; pre(V.E); n = max(2, round(d * FPS)); H = {k: [] for k in V.caras}
        for f in range(n):
            V.t = f / FPS; mov(V.E, V.t, d); bpy.context.view_layer.update()
            for k in H: q = V.E.gente[k]; p = q.cad.matrix_world.translation; H[k].append((p.x, p.y, p.z, q.raiz.location.z))
        V.caidas = []
        for k, L in H.items():
            if not V.ve(V.E.gente[k]): continue
            A = np.array(L); v = np.diff(A[:, 2], prepend=A[0, 2]) * FPS; i = 2
            while i < n - 1:                                                    # un minimo de velocidad hacia abajo que se frena en menos de 6 fotogramas es un golpe contra el suelo
                if v[i] < -1.7 and v[i] <= v[i - 1] and v[i] <= v[i + 1]:
                    j = next((j for j in range(i + 1, min(n, i + 6)) if v[j] > .3 * v[i]), None)
                    if j: V.caidas.append((k, (j - .5) / FPS, min(1., -v[i] / 4.5), (A[j, 0], A[j, 1], A[j, 3]))); i = j + 5
                i += 1
        V.caidas.sort(key=lambda c: -c[2]); V.caidas = [] if getattr(V.E, 'aire', False) else V.caidas[:3]; pre(V.E); return V.caidas      # E.aire: plano de gente colgada, sin suelo que golpear
    def pon(V, t, tc=None):
        """Un instante del plano con todo lo de encima. tc: segundo del temblor de camara (fijo dentro de un fotograma: la sacudida mueve, no emborrona)."""
        E = V.E; V.t = t; tc = t if tc is None else tc; [setattr(o.raiz, 'scale', V.esc[k]) for k, o in E.gente.items()] if hasattr(V, 'esc') else None
        if not hasattr(V, 'esc'): V.esc = {k: tuple(o.raiz.scale) for k, o in E.gente.items()}
        R = ('cab', 'antI', 'antD'); vj = {}; V.manos = set()                    # inercia: cabeza y antebrazos llegan un poco despues que el cuerpo; el que sujeta algo no, para no despegar la mano
        if t > 0: V.mov(E, max(0., t - .066), V.d); vj = {k: {j: o.j[j].rotation_euler.copy() for j in R if j in o.j} for k, o in E.gente.items() if k in V.caras and V.ve(o)}; V.manos = set(); V.t = t
        V.mov(E, t, V.d)
        for k, L in vj.items():
            for j, r in L.items():
                e = E.gente[k].j[j].rotation_euler
                if j == 'cab' or k not in V.manos:
                    E.gente[k].j[j].rotation_euler = mezcla(e, r)
        for k, t0, f, _ in V.caidas:
            u = t - t0
            if u >= 0: s = 1 - .15 * f * math.exp(-u / .10) * math.cos(u / .26 * 6.283)
            else: s = 1 + .07 * f * max(0., 1 + u / .16)
            o = E.gente[k].raiz; o.scale = (o.scale[0] / math.sqrt(s), o.scale[1] / math.sqrt(s), o.scale[2] * s)
        te = sum(f * math.exp(-(tc - t0) / .11) for _, t0, f, _ in V.caidas if tc >= t0); c = E.cam; c.location += Vector((math.sin(tc * 61), math.sin(tc * 53 + 1), math.sin(tc * 71 + 2))) * .028 * te; w = lambda a, b, s: math.sin(t * a + s) + .6 * math.sin(t * b + 2 * s); c.rotation_euler.x += rad(.10 * w(1.9, 4.3, 1) + .55 * te * math.sin(tc * 67)); c.rotation_euler.z += rad(.10 * w(1.5, 3.7, 4) + .4 * te * math.sin(tc * 59 + 1))
    def polvo(V, t):
        for i, p in enumerate(V.po):
            if i < len(V.caidas): k, t0, f, c = V.caidas[i]; p.P = V.pp * (1 + f) + np.array(c); p.V = V.pv * (.5 + .7 * f); p.t = np.full(len(p.t), .42 * (.5 + .6 * f)); p.en(V.E.cam, t - t0)
            else: p.s.nada()
    def mueve(V, t):
        """Deja la escena lista para renderizar en t. Con estela, guarda donde estaba y donde estara cada cosa medio obturador antes y despues."""
        for o in V.anim: o.animation_data_clear()
        V.anim = []; E = V.E; h = .13 / FPS; g = lambda o: (tuple(o.location), tuple(o.rotation_euler), tuple(o.scale))
        if V.estela and t > h:
            L = [o for o in bpy.data.objects if o.type in ('MESH', 'EMPTY', 'CAMERA') and o not in V.texto]; V.pon(t - h, t); A = [g(o) for o in L]; V.pon(t + h, t); B = [g(o) for o in L]
        V.pon(t); V.polvo(t); E.sc.frame_set(1)
        if not (V.estela and t > h): E.sc.render.use_motion_blur = False; return
        E.sc.render.use_motion_blur = True; E.sc.render.motion_blur_shutter = 1.; E.sc.render.motion_blur_position = 'CENTER'
        for o, a, b in zip(L, A, B):
            if a == b: continue
            c = g(o); a, b = [(q[0], cerca(q[1], c[1]), q[2]) for q in (a, b)]
            if max(abs(x - y) for x, y in zip(a[1], b[1])) > 1.2 or (Vector(a[0]) - Vector(b[0])).length > 1.5: continue
            for fr, q in ((.5, a), (1.5, b)):
                for na, v, w in zip(('location', 'rotation_euler', 'scale'), q, zip(a, b)):
                    if w[0] != w[1]: setattr(o, na, v); o.keyframe_insert(na, frame=fr)
            o.location, o.rotation_euler, o.scale = c; V.anim.append(o)
            ac = o.animation_data.action; cu = [f for l in ac.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves] if hasattr(ac, 'layers') else ac.fcurves
            for f in cu:
                for k in f.keyframe_points: k.interpolation = 'LINEAR'
