# Pueblo, gigante, personajes y luces de la muestra.
import bpy, numpy as np, math, random
from mathutils import Vector
from bloques import *

SC = bpy.context.scene
PI = math.pi


def vacio(nombre, padre=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(nombre, None); SC.collection.objects.link(o); o.parent = padre; o.location = loc; return o


def mundo():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global SC; SC = bpy.context.scene
    W = {}
    W['nieb'] = niebla_grupo(); W['col'], W['aux'] = atlas(); W['mat'] = mat_bloques(W['nieb'], W['col'], W['aux'])
    return W


# ---------- casas y pueblo ----------
def casa(R, x, y, z, w, d, h, pared='yeso', techo='teja_roja', puerta='-x', chimenea=True, encendida=True):
    R.caja(x, y, z, x + w, y + d, z + 1, 'adoquin')
    R.caja(x, y, z + 1, x + w, y + d, z + h, pared)
    R.caja(x + 1, y + 1, z + .5, x + w - 1, y + d - 1, z + h, None)
    for a in (x, x + w - 1):
        for b in (y, y + d - 1): R.caja(a, b, z, a + 1, b + 1, z + h, 'tronco')
    R.caja(x, y, z + h - .5, x + w, y + d, z + h, 'viga')
    R.caja(x + 1, y + 1, z + h - .5, x + w - 1, y + d - 1, z + h, 'tablon')
    v = 'ventana'
    for b in (y + 2, y + d - 3):
        R.bloque(x, b, z + 2 if h > 4 else z + 1, v); R.bloque(x + w - 1, b, z + 2 if h > 4 else z + 1, v)
    for a in (x + 2, x + w - 3):
        R.bloque(a, y, z + 2 if h > 4 else z + 1, v); R.bloque(a, y + d - 1, z + 2 if h > 4 else z + 1, v)
    cy = y + d // 2
    if puerta == '-x':
        R.bloque(x, cy, z, 'puerta_a'); R.bloque(x, cy, z + 1, 'puerta_b'); R.caja(x - 1, cy - .5, z, x, cy + 1.5, z + .5, 'adoquin')
    elif puerta == '-y':
        cx = x + w // 2; R.bloque(cx, y, z, 'puerta_a'); R.bloque(cx, y, z + 1, 'puerta_b'); R.caja(cx - .5, y - 1, z, cx + 1.5, y, z + .5, 'adoquin')
    elif puerta == '+y':
        cx = x + w // 2; R.bloque(cx, y + d - 1, z, 'puerta_a'); R.bloque(cx, y + d - 1, z + 1, 'puerta_b')
    # tejado a dos aguas, cumbrera a lo largo de x
    k = 0
    while True:
        a, b = y - 1 + k * .5, y + d + 1 - k * .5
        if b - a <= 0: break
        zt = z + h - .5 + k * .5
        R.caja(x - .5, a, zt, x + w + .5, min(a + 1, b), zt + .5, techo); R.caja(x - .5, max(b - 1, a), zt, x + w + .5, b, zt + .5, techo)
        if b - a > 2:
            for xx in (x, x + w - 1): R.caja(xx + .0, a + 1, zt, xx + 1, b - 1, zt + .5, 'tablon_osc')
        k += 1
    zt = z + h - .5 + k * .5
    R.caja(x - .5, y + d / 2 - .5, zt - .5, x + w + .5, y + d / 2 + .5, zt, 'viga')
    for xx in (x, x + w - 1): R.bloque(xx, y + d // 2 - (0 if d % 2 else .5), z + h + .5, v)
    if chimenea: R.caja(x + w - 3, y + 1, z + h, x + w - 2, y + 2, zt + 1.5, 'ladrillo')


def arbol(R, x, y, z, alto, r, hoja='hojas', rnd=random):
    R.caja(x, y, z, x + 1, y + 1, z + alto, 'tronco')
    c = z + alto
    for k in range(-3, 3):
        rr = r - (0 if k < 0 else k * .9) - (1 if k == -3 else 0)
        for a in range(-int(r) - 1, int(r) + 2):
            for b in range(-int(r) - 1, int(r) + 2):
                if a * a + b * b <= rr * rr + rnd.uniform(-1.2, 1.2):
                    i = [R._i(x + a, 0), R._i(y + b, 1), R._i(c + k, 2)]
                    if min(i) < 0 or i[0] >= R.G.shape[0] or i[1] >= R.G.shape[1] or i[2] >= R.G.shape[2]: continue
                    if R.G[tuple(i)] == 0: R.bloque(x + a, y + b, c + k, hoja)


def pueblo(W, PL):
    random.seed(4)
    R = Rejilla(-44, -22, 18, 2, 22, 44)
    R.caja(-44, -22, 20, 0, 22, 21, 'piedra'); R.caja(-44, -22, 21, 0, 22, 23, 'tierra'); R.caja(-44, -22, 23, 0, 22, 24, 'cesped')
    # camino y plaza
    R.caja(-44, -1, 23, -9, 2, 24, 'camino'); R.caja(-22, -5, 23, -12, 6, 24, 'camino')
    for (a, b) in ((-22, -5), (-13, 5), (-17, 2), (-14, -4)): R.bloque(a, b, 23, 'adoquin')
    R.caja(-30, 1, 23, -28, 8, 24, 'camino'); R.caja(-31, -8, 23, -29, 0, 24, 'camino')
    # tu casa, en el borde (la cocina da al mar)
    casa(R, -8, -4, 24, 8, 8, 5, 'yeso', 'teja_roja', '-x')
    # ventana grande de la cocina, abierta, en el lado sur
    R.caja(-3, -4, 25.5, -1, -3, 27.5, None); R.caja(-3.5, -4.5, 25, -.5, -4, 25.5, 'tablon')
    casa(R, -22, 9, 24, 8, 8, 5, 'yeso', 'teja_azul', '-y')
    casa(R, -34, 8, 24, 8, 7, 4, 'tablon', 'teja_roja', '-y')
    casa(R, -35, -16, 24, 9, 8, 6, 'yeso', 'teja_azul', '+y')
    casa(R, -43, 9, 24, 7, 7, 4, 'yeso', 'teja_roja', '-y')
    # pozo
    R.caja(-19, -1, 24, -15, 3, 25, 'adoquin'); R.caja(-18, 0, 24, -16, 2, 25, None)
    for a in (-19, -15.5):
        for b in (-1, 2.5): R.caja(a, b, 25, a + .5, b + .5, 27, 'viga')
    R.caja(-19.5, -1.5, 27, -14.5, 3.5, 27.5, 'teja_roja'); R.caja(-18.5, -.5, 27.5, -15.5, 2.5, 28, 'teja_roja'); R.caja(-17.5, .5, 28, -16.5, 1.5, 28.5, 'teja_roja')
    # huerto y pacas
    R.caja(-29, -20, 23, -23, -14, 24, 'tierra')
    for a in range(-29, -23):
        for b in range(-20, -14, 2): R.caja(a + .0, b, 24, a + .5, b + .5, 24.5 + .5 * (random.random() > .5), 'hojas')
    R.bloque(-24, 6, 24, 'paja'); R.bloque(-24, 7, 24, 'paja'); R.bloque(-24, 6, 25, 'paja')
    for (a, b, h, r, t) in ((-40, -8, 5, 3, 'hojas'), (-10, 17, 5, 3, 'hojas'), (-41, -18, 6, 3, 'hojas2'), (-24, 19, 5, 3, 'hojas2')): arbol(R, a, b, 24, h, r, t)
    # regla de tablones de la antorcha al borde
    for k in range(-15, 0): R.caja(k, -10, 23, k + 1, -9, 24, 'tablon' if k % 2 else 'tablon_osc')
    # matas, lejos de la antorcha
    for _ in range(34):
        a, b = random.randint(-43, -2), random.randint(-21, 20)
        i, j, k = R._i(a, 0), R._i(b, 1), R._i(24, 2)
        if a > -20 and b < -3: continue
        if R.G[i, j, k] == 0 and R.G[i, j, k - 1] == ID['cesped']: R.caja(a, b, 24, a + .5, b + .5, 24.5, 'hojas')
    libres = []
    while len(libres) < 170:
        a, b = random.uniform(-43, -6), random.uniform(-21, 21); i, j, k = R._i(math.floor(a * 2) / 2, 0), R._i(math.floor(b * 2) / 2, 1), R._i(24, 2)
        if R.G[i, j, k] == 0 and R.G[i, j, k - 1] == ID['cesped']: libres.append((a, b))
    # la franja del borde se separa en tiras para poder desmoronarse (fuera de tu casa)
    base = R.G.copy(); tiras = []
    z24 = R._i(24, 2); saliente = slice(R._i(-6, 1), R._i(6, 1))
    for k in range(10):
        a = slice(R._i(-k - 1, 0), R._i(-k, 0))
        g = np.zeros_like(base); g[a, :, :] = base[a, :, :]; g[a, saliente, :] = 0
        tiras.append(objeto(f'tira{k}', g, W['mat'], R.o, R.c, 1, PL))
        q = base[a, saliente, :].copy(); base[a, :, :] = 0; base[a, saliente, :] = q
    # el saliente bajo tu casa queda mordido por abajo
    r = np.random.default_rng(9)
    for k in range(9):
        for b in range(-6, 6):
            alto = max(0, int(r.integers(0, 3)) + (1 if k < 3 else 0) - (1 if abs(b) < 3 else 0))
            if alto: base[R._i(-k - 1, 0):R._i(-k, 0), R._i(b, 1):R._i(b + 1, 1), R._i(20, 2):R._i(20 + min(alto, 3), 2)] = 0
    for b in (-6, 5): base[R._i(-3, 0):, R._i(b, 1):R._i(b + 1, 1), :z24] = 0
    objeto('pueblo', base, W['mat'], R.o, R.c, 1, PL)
    return R, tiras, libres


def cajas(nombre, lista, mats, padre=None, bisel=0., loc=(0, 0, 0)):
    """lista: (x0,x1,y0,y1,z0,z1,material)"""
    me = bpy.data.meshes.new(nombre); V, F, M = [], [], []; usados = []
    for (x0, x1, y0, y1, z0, z1, mt) in lista:
        i = len(V); V += [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        F += [(i + a, i + b, i + c, i + d) for a, b, c, d in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
        if mt not in usados: usados.append(mt)
        M += [usados.index(mt)] * 6
    me.from_pydata(V, [], F); me.polygons.foreach_set('material_index', M)
    for u in usados: me.materials.append(mats[u])
    me.update(); o = bpy.data.objects.new(nombre, me); SC.collection.objects.link(o); o.parent = padre; o.location = loc
    if bisel: b = o.modifiers.new('b', 'BEVEL'); b.width = bisel; b.segments = 2; b.limit_method = 'ANGLE'
    return o


def tela(nieb, nombre, rgb, rug=.8, var=.12):
    """Color liso con grano de pixel, para la ropa y la piel."""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; n = N(m.node_tree)
    tc = n('ShaderNodeTexCoord'); e = n('ShaderNodeVectorMath', {0: tc.outputs['Object'], 1: (16, 16, 16)}, operation='MULTIPLY')
    e = n('ShaderNodeVectorMath', {0: e.outputs[0], 1: (.013, .013, .013)}, operation='ADD')
    f = n('ShaderNodeVectorMath', {0: e.outputs[0]}, operation='FLOOR'); w = n('ShaderNodeTexWhiteNoise', {0: f.outputs[0]})
    r = n('ShaderNodeMapRange', {0: w.outputs[0], 3: 1 - var, 4: 1 + var})
    c = n('ShaderNodeVectorMath', {0: tuple(rgb), 1: r.outputs[0]}, operation='MULTIPLY')
    p = n('ShaderNodeBsdfPrincipled', {'Base Color': c.outputs[0], 'Roughness': rug})
    g = n('ShaderNodeGroup', node_tree=nieb); o = n('ShaderNodeOutputMaterial')
    m.node_tree.links.new(p.outputs[0], g.inputs[0]); m.node_tree.links.new(g.outputs[0], o.inputs[0]); return m


def srgb(r, g, b): return tuple(((v / 255 + .055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in (r, g, b))


def paleta(W):
    nb = W['nieb']; P = {}
    for k, c in dict(piel=(236, 184, 146), piel2=(214, 160, 124), amarillo=(238, 176, 34), amarillo2=(206, 144, 22), pelo=(104, 62, 36), bota=(62, 48, 44),
                     pantalon=(58, 74, 104), rojo=(176, 50, 48), rojo2=(140, 36, 40), gris=(206, 204, 200), verde=(62, 98, 70), verde2=(46, 74, 54),
                     crema=(232, 222, 200), marron=(120, 84, 56), azul=(70, 104, 150), madera=(142, 98, 60), hierro=(70, 74, 80), pan=(206, 142, 74),
                     cuerda=(190, 160, 112)).items(): P[k] = tela(nb, k, srgb(*c))
    P['blanco'] = mat_liso(nb, 'blanco', (.9, .9, .9), .35); P['pupila'] = mat_liso(nb, 'pupila', (.02, .018, .02), .15)
    P['boca'] = mat_liso(nb, 'boca', srgb(120, 44, 44), .6); P['rubor'] = mat_liso(nb, 'rubor', srgb(236, 150, 124), .8)
    P['llama'] = mat_liso(nb, 'llama', srgb(255, 190, 90), .5, 18.); P['brillo'] = mat_liso(nb, 'brillo', (1, 1, 1), .5, 1.)
    P['tinta'] = mat_liso(nb, 'tinta', srgb(48, 34, 28), .7)
    return P


class Persona:
    """Figura de bloques propia, mira hacia +x. Medidas en pixeles (1/16 de bloque)."""
    def __init__(s, nombre, P, esc=1., abrigo='amarillo', abrigo2='amarillo2', piel='piel', pelo='pelo', capucha=False, mono=False, barba=False, chal=None, delantal=False, gorro=None, ancho=4.5, patas=9, padre=None):
        q = 1 / 16; s.raiz = vacio(nombre, padre); s.raiz.scale = (esc,) * 3; s.j = {}
        def c(n, l, padre, loc): return cajas(nombre + n, [tuple(v * q for v in b[:6]) + (b[6],) for b in l], P, padre, .02, tuple(v * q for v in loc))
        s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, patas * q))
        a = ancho; h = patas / 2
        for sg, l in ((1, 'I'), (-1, 'D')):
            m = c('mus' + l, [(-2, 2, -2, 2, -h, 0, 'pantalon')], s.cad, (0, sg * a * .5, 0))
            r = c('pan' + l, [(-1.9, 1.9, -1.9, 1.9, -h + 2.5, 0, 'pantalon'), (-2.3, 3, -2.3, 2.3, -h, -h + 2.8, 'bota')], m, (0, 0, -h))
            s.j['mus' + l] = m; s.j['pan' + l] = r
        cu = [(-2.6, 2.6, -a, a, 0, 9, abrigo), (-3, 3, -a - .4, a + .4, -1.8, 1.2, abrigo2)]
        if delantal: cu += [(2.6, 3.1, -a + 1, a - 1, -1.5, 7, 'crema')]
        else: cu += [(2.6, 3, -.5, .5, 2, 3, 'bota'), (2.6, 3, -.5, .5, 5, 6, 'bota')]
        if chal: cu += [(-3.1, 3.1, -a - .6, a + .6, 5.5, 9.3, chal), (2.6, 3.4, -1.2, 1.2, 3.8, 6, chal)]
        s.tor = c('torso', cu, s.cad, (0, 0, 0))
        ca = [(-4, 4, -4, 4, 0, 8, piel), (4, 4.35, -3.9, -2.7, 2, 2.9, 'rubor'), (4, 4.35, 2.7, 3.9, 2, 2.9, 'rubor')]
        if capucha:
            ca += [(-5.2, -4, -5.2, 5.2, -.6, 9.4, abrigo), (-5.2, 3.6, 4, 5.2, -.6, 9.4, abrigo), (-5.2, 3.6, -5.2, -4, -.6, 9.4, abrigo), (-5.2, 3.6, -5.2, 5.2, 8, 9.4, abrigo),
                   (3.6, 4.6, -5.4, -4.2, -.6, 9.6, abrigo2), (3.6, 4.6, 4.2, 5.4, -.6, 9.6, abrigo2), (3.6, 4.6, -5.4, 5.4, 8.2, 9.6, abrigo2), (-7, -5.2, -2, 2, 5, 8, abrigo2)]
            ca += [(4, 4.7, -4.2, 4.2, 7, 8.2, pelo), (4, 4.7, -4.2, -1.2, 6, 7, pelo), (4, 4.7, 1.8, 4.2, 6, 7, pelo)]
        else:
            ca += [(-4.6, 4.3, -4.6, 4.6, 7, 8.8, pelo), (-4.8, -3.6, -4.6, 4.6, 0, 8.6, pelo), (-4.6, 1, 4, 4.7, 2.5, 8, pelo), (-4.6, 1, -4.7, -4, 2.5, 8, pelo), (4, 4.6, -4.2, 4.2, 6.6, 8, pelo)]
        if mono: ca += [(-7.4, -4, -2.4, 2.4, 6, 10.4, pelo)]
        if barba: ca += [(3.4, 5.2, -4.2, 4.2, -3, 1.6, pelo), (4, 5.4, -2.4, 2.4, 1.6, 2.6, pelo)]
        if gorro: ca += [(-4.9, 4.9, -4.9, 4.9, 7.4, 9.4, gorro), (-3.6, 3.6, -3.6, 3.6, 9.4, 12, gorro), (-5, -1, -2, 2, 12, 14, gorro), (-6.4, -4.4, -1.4, 1.4, 10.6, 13, 'crema')]
        s.cab = c('cabeza', ca, s.tor, (0, 0, 9))
        s.ojos = []; s.par = []; s.cej = []
        for sg in (1, -1):
            c('ojo%d' % sg, [(4, 4.2, -1.3, 1.3, -1.6, 1.6, 'blanco')], s.cab, (0.02, sg * 2.1, 4.3))
            p = c('pup%d' % sg, [(4.2, 4.34, -.75, .75, -1.1, 1.1, 'pupila'), (4.34, 4.4, .1, .6, .3, .9, 'brillo')], s.cab, (0.02, sg * 2.1, 4.3)); s.ojos.append((p, sg * 2.1 * q, 4.3 * q))
            l = c('par%d' % sg, [(4, 4.5, -1.4, 1.4, -3.3, 0, piel)], s.cab, (0.02, sg * 2.1, 6)); s.par.append(l)
            e = c('cej%d' % sg, [(4, 4.6, -1.5, 1.5, 0, .7, pelo if pelo != 'gris' else 'marron')], s.cab, (0.02, sg * 2.1, 6.1)); s.cej.append((e, 6.1 * q, sg))
        s.boca = c('boca', [(4, 4.3, -1.1, 1.1, -.5, .5, 'boca')], s.cab, (0, 0, 1.3))
        for sg, l in ((1, 'I'), (-1, 'D')):
            b = c('bra' + l, [(-1.8, 1.8, -1.7, 1.7, -5, 1, chal or abrigo)], s.tor, (0, sg * (a + 1.8), 7.6))
            f = c('ant' + l, [(-1.7, 1.7, -1.6, 1.6, -4, 0, abrigo), (-2, 2, -1.9, 1.9, -4.4, -3.2, abrigo2), (-1.5, 1.5, -1.4, 1.4, -5.8, -4, piel)], b, (0, 0, -5))
            s.j['bra' + l] = b; s.j['ant' + l] = f
        s.mano = vacio(nombre + 'mano', s.j['antD'], (0, 0, -5.8 * q)); s.manoI = vacio(nombre + 'manoI', s.j['antI'], (0, 0, -5.8 * q))
        s.q = q; s.patas = patas; s.cara()

    def pose(s, **k):
        """Angulos en grados; positivo = hacia delante. bra=(delante, abrir)"""
        for n in ('musI', 'musD', 'panI', 'panD', 'braI', 'braD', 'antI', 'antD'):
            v = k.get(n, 0); v = v if isinstance(v, tuple) else (v, 0)
            sg = 1 if n.endswith('I') else -1
            s.j[n].rotation_euler = (math.radians(v[1]) * sg, -math.radians(v[0]), 0)
        g = k.get('tor', (0, 0)); s.tor.rotation_euler = (math.radians(k.get('lado', 0)), math.radians(g[0]), math.radians(g[1]))
        g = k.get('cab', (0, 0)); s.cab.rotation_euler = (math.radians(k.get('cablado', 0)), math.radians(g[0]), math.radians(g[1]))
        s.cad.location.z = (s.patas + k.get('alto', 0)) * s.q

    def cara(s, mira=(0, 0), parp=0., susto=0., boca=.35, ceja=0.):
        for p, y, z in s.ojos: p.location = (0.02, y + mira[0] * .5 * s.q, z + mira[1] * .5 * s.q); p.scale = (1, 1 - .3 * susto, 1 - .3 * susto)
        for l in s.par: l.scale.z = max(.02, parp); l.hide_render = parp < .03
        for e, z, sg in s.cej: e.location.z = z + (susto * .9 + ceja) * s.q; e.rotation_euler.x = sg * (susto * .28)
        s.boca.scale = (1, 1.15 - .3 * susto, max(.4, boca * 1.6 + susto * 1.1))

    def en(s, x, y, z, giro=0): s.raiz.location = (x, y, z); s.raiz.rotation_euler = (0, 0, math.radians(giro))

    def ver(s, si):
        for o in [s.raiz] + list(s.raiz.children_recursive): o.hide_render = not si


def farol(P, padre, nombre='farol', energia=60, esc=1.):
    q = 1 / 16 * esc; v = vacio(nombre, padre)
    l = [(-2, 2, -2, 2, -7, -6.2, 'hierro'), (-2, 2, -2, 2, -2, -1.2, 'hierro'), (-1, 1, -1, 1, -1.2, -.4, 'hierro'), (-.4, .4, -.4, .4, -.4, 1, 'hierro'), (-1.2, 1.2, -1.2, 1.2, -5.6, -2.6, 'llama')]
    for a in (-1.9, 1.5):
        for b in (-1.9, 1.5): l.append((a, a + .4, b, b + .4, -6.2, -2, 'hierro'))
    cajas(nombre + 'c', [tuple(k * q for k in b[:6]) + (b[6],) for b in l], P, v)
    lz = luz(nombre + 'l', 'POINT', energia, srgb(255, 176, 92), .09 * esc, v, (0, 0, -4 * q)); return v, lz


def luz(nombre, tipo, energia, color, tam=.1, padre=None, loc=(0, 0, 0)):
    d = bpy.data.lights.new(nombre, tipo); d.energy = energia; d.color = color
    if tipo == 'SUN': d.angle = tam
    elif tipo == 'AREA': d.size = tam
    else: d.shadow_soft_size = tam
    o = bpy.data.objects.new(nombre, d); SC.collection.objects.link(o); o.parent = padre; o.location = loc; return o


def tierra_firme(W, hueco, t_vacio=None, seed=5):
    """Continente con acantilado. hueco=True deja el sitio del gigante. Devuelve rejilla y origen."""
    x0, x1, y0, y1, z0, z1 = -128, 0, -88, 88, -6, 52
    nx, ny, nz = x1 - x0, y1 - y0, z1 - z0
    X = np.arange(x0, x1)[:, None]; Y = np.arange(y0, y1)[None]
    lejos = np.clip((-X - 52) / 70, 0, 1); lado = np.clip((abs(Y) - 26) / 50, 0, 1)
    h = 24 + (ruido2(nx, ny, 17, seed) * 9 * np.maximum(lejos, lado * .8) + ruido2(nx, ny, 7, seed + 1) * 3 * np.maximum(lejos, lado)).astype(int)
    h = np.maximum(h, 24)
    G = np.zeros((nx, ny, nz), np.uint8); Z = np.arange(z0, z1)[None, None]
    H = h[..., None]
    G[np.broadcast_to(Z < H, G.shape)] = ID['tierra']; G[np.broadcast_to(Z < H - 3 - (ruido2(nx, ny, 5, 8) * 3).astype(int)[..., None], G.shape)] = ID['piedra']
    cap = (ruido2(ny, nz, 6, 31)[None] > .62) & (G == ID['piedra']); G[cap] = ID['adoquin']
    G[np.broadcast_to(Z == H - 1, G.shape)] = ID['cesped']
    # borde roto del acantilado, sin tocar el frente del pueblo
    r = ruido2(ny, nz, 5, 21) * 5 + ruido2(ny, nz, 11, 22) * 9 * np.clip((abs(Y[0]) - 24) / 20, 0, 1)[:, None]
    r = np.where((abs(Y[0]) < 23)[:, None], np.maximum(0, r * .55 * np.clip((18 - Z[0, 0]) / 10, 0, 1)[None]), r)
    G[X[..., None] >= -r[None]] = 0
    # el pueblo va encajado
    a = lambda v: v - x0; b = lambda v: v - y0; c = lambda v: v - z0
    G[a(-44):, b(-22):b(22), c(20):] = 0
    R = Rejilla.__new__(Rejilla); R.o = (x0, y0, z0); R.c = 1.; R.k = 1; R.G = G
    rnd = random.Random(12)
    for _ in range(520):
        x, y = rnd.randint(-126, -4), rnd.randint(-86, 85)
        if x > -50 and abs(y) < 27: continue
        dens = .85 if x < -52 else .3
        if rnd.random() > dens or G[a(x), b(y), c(h[a(x), b(y)] - 1)] != ID['cesped']: continue
        if G[max(0, a(x) - 1):a(x) + 2, max(0, b(y) - 1):b(y) + 2, c(h[a(x), b(y)])].any(): continue
        arbol(R, x, y, int(h[a(x), b(y)]), rnd.randint(5, 8), rnd.choice((2.4, 3, 3.4)), rnd.choice(('hojas', 'hojas', 'hojas2')), rnd)
    if hueco:
        G[a(-20):, b(-31):b(31), c(-6):c(24)] = 0
        for yy in range(-36, 36):
            for zz in range(0, 24):
                if 29 < abs(yy) < 36 and rnd.random() < .5: G[a(-20 + rnd.randint(-2, 8)):, b(yy), c(zz)] = 0
    return R


def devora(R, seed=3):
    """Momento (en metros de avance) en que el vacio se lleva cada bloque."""
    nx, ny, nz = R.G.shape; X = np.arange(nx) + R.o[0]
    r = np.random.default_rng(seed)
    b = ruido2(ny, nz, 9, seed) * 16 + ruido2(ny, nz, 3.5, seed + 1) * 7
    return X[:, None, None] - b[None] + r.random((nx, ny, nz)) * 5


def gigante(W, GZ):
    """Coloso de piedra propio: cabeza cuadrada, frente con arboles, manos bajo el pueblo."""
    r = np.random.default_rng(2)
    def bloque(nombre, x0, y0, z0, x1, y1, z1, redondeo=1, padre=GZ, piv=(0, 0, 0), extra=None, seed=0):
        G = np.zeros((x1 - x0, y1 - y0, z1 - z0), np.uint8)
        v = r.random(G.shape); n = ruido2(G.shape[0] + G.shape[1], G.shape[2], 4, 60 + seed)
        ix, iy, iz = np.indices(G.shape); nn = n[ix + iy, iz]
        G[:] = ID['gigante']; G[nn > .62] = ID['gigante_musgo']; G[(nn < .3) & (v < .5)] = ID['piedra_osc']; G[v < .012] = ID['gigante_grieta']
        if redondeo:
            d = [np.minimum(ix, G.shape[0] - 1 - ix), np.minimum(iy, G.shape[1] - 1 - iy), np.minimum(iz, G.shape[2] - 1 - iz)]
            bordes = sum((q < redondeo).astype(int) for q in d); G[bordes >= 2] = 0
        G[(v > .985) & (np.minimum(np.minimum(ix, iy), np.minimum(G.shape[0] - 1 - ix, G.shape[1] - 1 - iy)) == 0)] = 0
        if extra: extra(G)
        o = objeto(nombre, G, W['mat'], (x0 - piv[0], y0 - piv[1], z0 - piv[2]), 1., seed, padre); o.location = piv; return o
    Gt = {}
    # cabeza: x -9..5, y -9..9, z 1..16; el pivote es el cuello
    piv = (-3, 0, 1); cab = vacio('cabG', GZ, piv); Gt['cab'] = cab
    def cara(G):
        # ojos hundidos, nariz y boca
        for y in (2, 12): G[13:, y:y + 4, 8:11] = 0
        G[13:, 1:17, 11:13] = ID['gigante']; G[13, 8:10, 5:10] = ID['gigante_musgo']
        G[13:, 5:13, 3:4] = 0
    c = bloque('cabezaG', -9, -9, 1, 5, 9, 16, 1, cab, (0, 0, 0), cara, 1); c.location = tuple(-v for v in piv)
    ceja = bloque('cejaG', 4, -8, 12, 7, 8, 14, 0, cab, (0, 0, 0), None, 2); ceja.location = tuple(-v for v in piv)
    nar = bloque('narizG', 5, -1, 6, 7, 1, 12, 0, cab, (0, 0, 0), None, 3); nar.location = tuple(-v for v in piv)
    # pelo de hojas y lianas
    H = np.zeros((16, 20, 14), np.uint8)
    for k in range(16):
        for j in range(20):
            borde = k in (0, 15) or j in (0, 19)
            if borde and r.random() < .55: H[k, j, 14 - r.integers(3, 9):13] = ID['hojas']
            if not borde and r.random() < .5: H[k, j, 13] = ID['hojas']
    H[15, 5:15, :11] = 0; H[15, 1:7, :10] = 0; H[15, 13:19, :10] = 0; H[7:, 0, :] = 0; H[7:, 19, :] = 0
    p = objeto('peloG', H, W['mat'], (-10, -10, 4), 1., 4, cab); p.location = tuple(-v for v in piv)
    m_ojo = mat_liso(W['nieb'], 'ojoG', srgb(70, 226, 212), .4, 0.); m_iris = mat_liso(W['nieb'], 'irisG', srgb(8, 34, 40), .3, 0.); Gt['mo'], Gt['mi'] = m_ojo, m_iris
    ms = {'o': m_ojo, 'i': m_iris}; Gt['iris'] = []; Gt['parp'] = []; Gt['luz'] = []
    ms['b'] = W['mat']
    for y in (-7, 3):
        cajas('ojoG%d' % y, [(4.0, 4.15, y, y + 4, 9, 12, 'o')], ms, cab, 0, tuple(-v for v in piv))
        Gt['iris'].append(cajas('irisG%d' % y, [(4.15, 4.3, y + 1.0, y + 3.0, 9.3, 11.7, 'i'), (4.3, 4.36, y + 2.1, y + 2.7, 10.7, 11.3, 'o')], ms, cab, 0, tuple(-v for v in piv)))
        g = np.zeros((1, 4, 3), np.uint8) + ID['gigante_musgo']; g[0, :, 1:] = ID['gigante']; g[0, :, 0] = ID['piedra_osc']
        Gt['parp'].append(objeto('parpG%d' % y, g, W['mat'], (0, 0, -3), 1., y + 20, cab)); Gt['parp'][-1].location = (4.32 - piv[0] - .75, y - piv[1], 12 - piv[2])
        Gt['luz'].append(luz('luzG%d' % y, 'AREA', 0, srgb(110, 240, 225), 3.5, cab, (4.9 - piv[0], y + 2, 10.5 - piv[2]))); Gt['luz'][-1].rotation_euler = (0, -PI / 2, 0)
    # torso y brazos
    bloque('torsoG', -13, -20, -44, 5, 20, 1, 2, seed=5)
    bloque('hombroI', -11, 19, -14, 5, 30, 3, 2, seed=6); bloque('hombroD', -11, -30, -14, 5, -19, 3, 2, seed=7)
    # mano izquierda (y>0): palma bajo tu casa, dedos hacia -y que agarran el saliente
    bloque('anteI', 0, 14, -10, 9, 23, 20, 1, seed=8); bloque('palmaI', 0, 6, 16, 9, 17, 20, 1, seed=9)
    Gt['dedos'] = []
    for i, x in enumerate((-.1, 2.3, 4.7, 7.1)):
        f = vacio('dedo%d' % i, GZ, (x + 1, 7, 18.5)); larg = (9, 11, 11, 9)[i]
        g = np.zeros((2, larg, 2), np.uint8) + ID['gigante']; g[:, larg // 2, :] = ID['piedra_osc']; g[:, ::4, 0] = ID['gigante_musgo']
        objeto('fal%d' % i, g, W['mat'], (-.95, -larg, -1.5), 1., 30 + i, f).scale = (.84, 1, 1)
        punta = vacio('pun%d' % i, f, (0, -larg, -.5)); g = np.zeros((2, 2, 5), np.uint8) + ID['gigante']; g[:, :, 2] = ID['gigante_musgo']; g[:, 0, 4] = ID['gigante_musgo']
        objeto('unn%d' % i, g, W['mat'], (-.95, -2, -1), 1., 40 + i, punta).scale = (.84, 1, 1); Gt['dedos'].append((f, punta))
    # mano derecha (y<0): palma bajo la plaza, dedos hacia +x por encima del borde
    bloque('anteD', -8, -30, -10, 1, -21, 20, 1, seed=10); bloque('palmaD', -10, -27, 16, 1, -10, 20, 1, seed=11)
    for i, y in enumerate((-25, -21, -17, -13)):
        g = np.zeros((4, 3, 2), np.uint8) + ID['gigante']; objeto('fd%d' % i, g, W['mat'], (0, y, 17), 1., 50 + i, GZ)
        g = np.zeros((2, 3, 7), np.uint8) + ID['gigante']; g[:, :, 3] = ID['gigante_musgo']; objeto('fp%d' % i, g, W['mat'], (2, y, 18), 1., 60 + i, GZ)
    return Gt


def mar(W):
    me = bpy.data.meshes.new('mar'); s = 6000   # grande para que el horizonte salga recto
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new('mar', me); SC.collection.objects.link(o)
    m = bpy.data.materials.new('mar'); m.use_nodes = True; n = N(m.node_tree)
    tc = n('ShaderNodeTexCoord'); t = n('ShaderNodeValue', name='t')
    a = n('ShaderNodeTexNoise', {'Vector': tc.outputs['Object'], 'W': t.outputs[0], 'Scale': .16, 'Detail': 5., 'Roughness': .62}, noise_dimensions='4D')
    b = n('ShaderNodeBump', {'Strength': .55, 'Distance': 1.6, 'Height': a.outputs[0]})
    c = n('ShaderNodeRGB', name='agua'); c.outputs[0].default_value = (.012, .05, .065, 1)
    p = n('ShaderNodeBsdfPrincipled', {'Base Color': c.outputs[0], 'Roughness': .12, 'IOR': 1.33, 'Normal': b.outputs[0]})
    g = n('ShaderNodeGroup', node_tree=W['nieb']); q = n('ShaderNodeOutputMaterial')
    m.node_tree.links.new(p.outputs[0], g.inputs[0]); m.node_tree.links.new(g.outputs[0], q.inputs[0]); me.materials.append(m); return m


def cielo(W):
    w = bpy.data.worlds.new('cielo'); SC.world = w; w.use_nodes = True; n = N(w.node_tree)
    tc = n('ShaderNodeTexCoord'); s = n('ShaderNodeSeparateXYZ', {0: tc.outputs['Generated']})
    m = n('ShaderNodeMapRange', {0: s.outputs[2], 1: -.05, 2: .75})
    r = n('ShaderNodeValToRGB', {0: m.outputs[0]}, name='rampa')
    b = n('ShaderNodeBackground', {0: r.outputs[0], 1: 1.}, name='fondo'); o = n('ShaderNodeOutputWorld')
    w.node_tree.links.new(b.outputs[0], o.inputs[0])
    # estrellas y luna cuadradas
    rnd = random.Random(8); l = []
    st = mat_liso(W['nieb'], 'estrella', (.8, .88, 1), .5, 2.2, conniebla=False)
    V, F = [], []
    for _ in range(900):
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0, .8)) + .06)).normalized(); c = d * 1500
        u = d.cross(Vector((0, 0, 1))).normalized(); v = d.cross(u); t = rnd.choice((1.1, 1.1, 1.6, 2.4)); i = len(V)
        V += [c + u * t + v * t, c - u * t + v * t, c - u * t - v * t, c + u * t - v * t]; F.append((i, i + 1, i + 2, i + 3))
    me = bpy.data.meshes.new('estrellas'); me.from_pydata(V, [], F); me.materials.append(st); es = bpy.data.objects.new('estrellas', me); SC.collection.objects.link(es)
    ml = mat_liso(W['nieb'], 'luna', srgb(236, 240, 255), .5, 3.2, conniebla=False); ml2 = mat_liso(W['nieb'], 'luna2', srgb(196, 206, 232), .5, 2.4, conniebla=False)
    k = 11; lu = cajas('luna', [(-1, 1, -4 * k, 4 * k, -4 * k, 4 * k, 'a')] + [(1, 1.5, a * k, b * k, c * k, d * k, 'b') for a, b, c, d in ((-3, -1, 1, 3), (1, 2, -2, 0), (-2, 0, -3, -2), (2, 3, 2, 3), (-1, 0, 0, 1))], {'a': ml, 'b': ml2})
    nub = mat_liso(W['nieb'], 'nube', srgb(250, 250, 252), 1., 0.); l = []
    G = ruido2(80, 80, 6, 77) > .63
    for i, j in np.argwhere(G): l.append((i * 14 - 700, i * 14 - 686, j * 14 - 560, j * 14 - 546, 0, 6, 'n'))
    nu = cajas('nubes', l, {'n': nub}); nu.location.z = 118
    for o in (nu, es, lu): o.visible_shadow = False
    sol = luz('sol', 'SUN', 3, (1, 1, 1), .02)
    return dict(rampa=r, fondo=b, estrellas=es, luna=lu, nubes=nu, sol=sol, mundo=w)


def muro_vacio(W):
    r = np.random.default_rng(6); nx, ny, nz = 6, 90, 46
    G = np.zeros((nx, ny, nz), np.uint8); alt = (ruido2(nx, ny, 5, 6) * 14 + 24 + r.integers(0, 4, (nx, ny))).astype(int)
    G[np.arange(nz)[None, None] < alt[..., None]] = ID['borde_vacio']
    m = bpy.data.materials.new('vacio'); m.use_nodes = True; n = N(m.node_tree)
    tc = n('ShaderNodeTexCoord'); t = n('ShaderNodeValue', name='t')
    a = n('ShaderNodeTexNoise', {'Vector': tc.outputs['Object'], 'W': t.outputs[0], 'Scale': .035, 'Detail': 4., 'Distortion': 1.2}, noise_dimensions='4D')
    c = n('ShaderNodeValToRGB', {0: a.outputs[0]}); e = c.color_ramp.elements
    e[0].position = .52; e[0].color = (.0012, .0006, .003, 1); e[1].position = .9; e[1].color = (.10, .02, .30, 1)
    em = n('ShaderNodeEmission', {0: c.outputs[0], 1: 1.}); o = n('ShaderNodeOutputMaterial'); m.node_tree.links.new(em.outputs[0], o.inputs[0])
    o = objeto('vacio', G, m, (0, -45 * 9, -30), 9., 1); W['mvacio'] = m; return o
