# Escenario: acantilado con tres casas de aldea del juego, bosque, mar, cielo y el vacio que se come el mundo.
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres
from mc import vacio, liso, lin, N, PI

MAR = -13      # altura del agua; el suelo del pueblo esta a 0 y el borde del acantilado en x = 0
rad = math.radians


def ruido2(nx, ny, esc, seed):
    r = np.random.default_rng(seed); g = r.random((int(nx / esc) + 3, int(ny / esc) + 3)); x = np.arange(nx) / esc; y = np.arange(ny) / esc; xi, yi = x.astype(int), y.astype(int)
    fx = x - xi; fy = y - yi; fx = (fx * fx * (3 - 2 * fx))[:, None]; fy = (fy * fy * (3 - 2 * fy))[None]
    return (g[np.ix_(xi, yi)] * (1 - fx) + g[np.ix_(xi + 1, yi)] * fx) * (1 - fy) + (g[np.ix_(xi, yi + 1)] * (1 - fx) + g[np.ix_(xi + 1, yi + 1)] * fx) * fy


def roble(M, x, y, z, h, rnd, hoja='oak_leaves', tronco='oak_log'):
    for k in range(4):
        zz = z + h - 3 + k; r = 2 if k < 2 else 1
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                if abs(a) == r and abs(b) == r and (k == 3 or rnd.random() < .5): continue
                if (x + a, y + b, zz) not in M.b: M.pon(x + a, y + b, zz, hoja, distance='1', persistent='true', waterlogged='false')
    for k in range(h): M.pon(x, y, z + k, tronco, axis='y')


def luz(nombre, tipo, energia, color, tam=.1, padre=None, loc=(0, 0, 0)):
    d = bpy.data.lights.new(nombre, tipo); d.energy = energia; d.color = color
    if tipo == 'SUN': d.angle = tam
    elif tipo == 'AREA': d.size = tam
    else: d.shadow_soft_size = tam
    o = bpy.data.objects.new(nombre, d); bpy.context.scene.collection.objects.link(o); o.parent = padre; o.location = loc; return o


CASAS = {'tu': ('plains_small_house_4', 0), 'norte': ('plains_small_house_3', 11), 'sur': ('plains_small_house_1', -11)}


class Escena:
    def __init__(E):
        bpy.ops.wm.read_factory_settings(use_empty=True); E.sc = bpy.context.scene; mc.niebla(); E.nb = mc.NIEBLA.nodes
        c = bpy.data.cameras.new('cam'); E.cam = bpy.data.objects.new('cam', c); E.sc.collection.objects.link(E.cam); E.sc.camera = E.cam; c.clip_end = 3000; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24
        E.terreno(); E.casas(); E.agua(); E.cielo(); E.vacio()

    # ---------- terreno ----------
    def terreno(E):
        rnd = random.Random(5); X0, Y0, NX, NY = -78, -46, 78, 92; M = E.M = mc.Mundo()
        h = ruido2(NX, NY, 13, 3) * 7 + ruido2(NX, NY, 5, 4) * 2; X = np.arange(X0, X0 + NX)[:, None]; Y = np.arange(Y0, Y0 + NY)[None]
        lejos = np.clip((-X - 26) / 22, 0, 1) + np.clip((abs(Y) - 20) / 16, 0, 1); h = np.floor(h * np.clip(lejos, 0, 1)).astype(int); E.h = lambda x, y: int(h[x - X0, y - Y0])
        n = ruido2(NY, 40, 5, 9) * 5 + ruido2(NY, 40, 2.2, 10) * 2; hueco = lambda y, z: max(0, int(n[y - Y0, min(39, z + 24)] * min(1., max(0., (-z - 2) / 7)) * .9))
        cap = ruido2(NY, 60, 6, 12); mad = np.random.default_rng(2)
        for i in range(NX):
            for j in range(NY):
                x, y = X0 + i, Y0 + j; t = h[i, j]
                for z in range(t - 5 if x < -10 else -22, t):
                    if x >= -hueco(y, z) and z < -2: continue
                    p = t - 1 - z; q = cap[j, (z + 30) % 60]
                    nom = 'grass_block' if p == 0 else 'dirt' if p < 3 + (j * 7 + i) % 2 else ('andesite' if q > .66 else 'cobblestone' if q < .2 and mad.random() < .5 else 'stone')
                    M.b[(x, y, z)] = (nom, {'snowy': 'false'} if nom == 'grass_block' else {'axis': 'y'} if nom == 'x' else {})
        # playa y fondo del mar
        for x in range(-6, 46):
            for y in range(Y0, Y0 + NY):
                z = -19 + (2 if x < 1 else 1 if x < 4 else 0) + (1 if ruido2_c(x, y) > .72 else 0)
                for k in (z - 1, z): M.b.setdefault((x, y, k), ('gravel' if (x * 5 + y * 3) % 7 < 2 else 'sand', {}))
        # rastro de tierra que deja cada casa al ser empujada
        for _, y0 in CASAS.values():
            for x in range(-24, 0):
                for y in range(y0 - 3, y0 + 3):
                    if (x, y, -1) in M.b and (abs(y - y0 + .5) < 2.6 or rnd.random() < .4): M.pon(x, y, -1, 'coarse_dirt' if rnd.random() < .45 else 'dirt')
        # plaza con caminos
        for x in range(-22, -11):
            for y in range(-20, 20):
                if abs(x + 16.5) < 2 and M.b.get((x, y, -1), ('',))[0] == 'grass_block': M.pon(x, y, -1, 'dirt_path')
        E.arboles = []
        for _ in range(420):
            x, y = rnd.randint(-75, -5), rnd.randint(-43, 42); z = E.h(x, y)
            if (x > -29 and abs(y) < 21) or any(abs(x - a) < 4 and abs(y - b) < 4 for a, b in E.arboles): continue
            E.arboles.append((x, y)); ab = rnd.random() < .25; roble(M, x, y, z, rnd.randint(5, 7), rnd, 'birch_leaves' if ab else 'oak_leaves', 'birch_log' if ab else 'oak_log')
        for _ in range(900):
            x, y = rnd.randint(-77, -2), rnd.randint(-45, 44); z = E.h(x, y)
            if M.b.get((x, y, z - 1), ('',))[0] != 'grass_block' or (x, y, z) in M.b: continue
            if any(abs(y - y0) < 5 and x > -12 for _, y0 in CASAS.values()): continue
            M.pon(x, y, z, rnd.choice(('short_grass',) * 9 + ('poppy', 'dandelion', 'cornflower', 'azure_bluet')))
        for (x, y) in ((-13, -5), (-13, 5), (-20, -14), (-20, 14)):
            for k in range(3): M.pon(x, y, k, 'oak_fence', east='false', north='false', south='false', west='false', waterlogged='false')
            M.pon(x, y, 3, 'lantern', hanging='false', waterlogged='false')
        E.suelo = M.malla('suelo'); E.luces = [luz('farol%d' % k, 'POINT', 90, lin((255, 178, 96)), .25, None, (x + .5, y + .5, 3.4)) for k, (x, y) in enumerate(((-13, -5), (-13, 5), (-20, -14), (-20, 14)))]

    # ---------- casas ----------
    def casas(E):
        E.casa = {}
        for k, (nom, y0) in CASAS.items():
            e, (sx, sy, sz) = mc.estructura('village/plains/houses/' + nom); m = mc.Mundo(); r = vacio('casa_' + k)
            for p, v in e.items():
                if k == 'tu' and (v[0].endswith('_bed')): continue
                m.b[p] = v
            o = m.malla('casam_' + k, padre=r); o.location = (-sx / 2, -sy / 2, 0); r.location = (-4, y0, 0); E.casa[k] = r; r['datos'] = str((sx, sy, sz)); E.bloques_casa = getattr(E, 'bloques_casa', {}); E.bloques_casa[k] = (e, (sx, sy, sz))
            l = luz('int_' + k, 'POINT', 70, lin((255, 170, 84)), .3, r, (0, 0, 2.6)); E.luces.append(l)

    # ---------- agua ----------
    def agua(E):
        me = bpy.data.meshes.new('mar'); s = 1400; me.from_pydata([(-6, -s, 0), (s, -s, 0), (s, s, 0), (-6, s, 0)], [], [(0, 1, 2, 3)]); o = E.mar = bpy.data.objects.new('mar', me); E.sc.collection.objects.link(o); o.location.z = MAR - .12
        m = bpy.data.materials.new('mar'); m.use_nodes = True; n = N(m.node_tree); tc = n('ShaderNodeTexCoord'); t = n('ShaderNodeValue', name='t')
        pix = n('ShaderNodeVectorMath', {0: n('ShaderNodeVectorMath', {0: tc.outputs['Object'], 1: (4, 4, 4)}, operation='MULTIPLY').outputs[0]}, operation='FLOOR')
        pix = n('ShaderNodeVectorMath', {0: pix.outputs[0], 1: (.25, .25, .25)}, operation='MULTIPLY')
        a = n('ShaderNodeTexNoise', {'Vector': tc.outputs['Object'], 'W': t.outputs[0], 'Scale': .35, 'Detail': 4., 'Roughness': .6}, noise_dimensions='4D')
        f = n('ShaderNodeTexNoise', {'Vector': pix.outputs[0], 'W': t.outputs[0], 'Scale': .5, 'Detail': 2.}, noise_dimensions='4D')
        b = n('ShaderNodeBump', {'Strength': .5, 'Distance': .55, 'Height': a.outputs[0]}); r = n('ShaderNodeMapRange', {0: f.outputs[0], 1: .4, 2: .68, 3: .75, 4: 1.8})
        c = n('ShaderNodeRGB', name='agua'); c.outputs[0].default_value = (.018, .09, .2, 1); q = n('ShaderNodeVectorMath', {0: c.outputs[0], 1: r.outputs[0]}, operation='MULTIPLY')
        p = n('ShaderNodeBsdfPrincipled', {'Base Color': q.outputs[0], 'Roughness': .1, 'IOR': 1.33, 'Specular IOR Level': .6, 'Normal': b.outputs[0], 'Alpha': 1.}, name='P'); g = n('ShaderNodeGroup', {0: p.outputs[0]}, node_tree=mc.NIEBLA); n('ShaderNodeOutputMaterial', {0: g.outputs[0]}); me.materials.append(m); E.mmar = m.node_tree.nodes

    # ---------- cielo ----------
    def cielo(E):
        w = bpy.data.worlds.new('cielo'); E.sc.world = w; w.use_nodes = True; n = N(w.node_tree); tc = n('ShaderNodeTexCoord'); s = n('ShaderNodeSeparateXYZ', {0: tc.outputs['Generated']})
        E.rampa = n('ShaderNodeValToRGB', {0: n('ShaderNodeMapRange', {0: s.outputs[2], 1: -.08, 2: .8}).outputs[0]}); E.fondo = n('ShaderNodeBackground', {0: E.rampa.outputs[0], 1: 1.}); n('ShaderNodeOutputWorld', {0: E.fondo.outputs[0]})
        rnd = random.Random(8); V, F = [], []; E.mest = E._luzpura('estrella', None, (225, 235, 255), 1.6)
        for _ in range(700):
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0, .8)) + .05)).normalized(); c = d * 1500; u = d.cross(Vector((0, 0, 1))).normalized(); v = d.cross(u); t = rnd.choice((1.6, 1.6, 2.4, 3.4)); i = len(V)
            V += [c + u * t + v * t, c - u * t + v * t, c - u * t - v * t, c + u * t - v * t]; F.append((i, i + 1, i + 2, i + 3))
        me = bpy.data.meshes.new('estrellas'); me.from_pydata(V, [], F); me.materials.append(E.mest); E.estrellas = bpy.data.objects.new('estrellas', me); E.sc.collection.objects.link(E.estrellas)
        lu = mc.pixeles('environment/moon_phases')[:32, :32].copy(); so = mc.pixeles('environment/sun').copy()
        E.luna = E._astro('luna', lu, 230, 3.2); E.solp = E._astro('solp', so, 330, 9.)
        # nubes del juego: cada pixel son 12 bloques
        a = mc.pixeles('environment/clouds')[..., 3] > 128; V, F = [], []; mn = E.mnube = bpy.data.materials.new('nube'); mn.use_nodes = True; n = N(mn.node_tree)
        E.nubec = n('ShaderNodeEmission', {'Color': (1, 1, 1, 1), 'Strength': 1.}); n('ShaderNodeOutputMaterial', {0: n('ShaderNodeMixShader', {0: .78, 1: n('ShaderNodeBsdfTransparent').outputs[0], 2: E.nubec.outputs[0]}).outputs[0]})
        for i in range(70):
            for j in range(70):
                if not a[(i + 40) % 256, (j + 90) % 256]: continue
                x, y = i * 12 - 420, j * 12 - 420; k = len(V); V += [(x + p * 12, y + q * 12, r * 4) for p in (0, 1) for q in (0, 1) for r in (0, 1)]
                viv = lambda di, dj: a[(i + di + 40) % 256, (j + dj + 90) % 256]
                F += [(k, k + 4, k + 6, k + 2), (k + 1, k + 3, k + 7, k + 5)] + ([] if viv(-1, 0) else [(k, k + 2, k + 3, k + 1)]) + ([] if viv(1, 0) else [(k + 4, k + 5, k + 7, k + 6)]) + ([] if viv(0, -1) else [(k, k + 1, k + 5, k + 4)]) + ([] if viv(0, 1) else [(k + 2, k + 6, k + 7, k + 3)])
        me = bpy.data.meshes.new('nubes'); me.from_pydata(V, [], F); me.materials.append(mn); E.nubes = bpy.data.objects.new('nubes', me); E.sc.collection.objects.link(E.nubes); E.nubes.location.z = 62
        for o in (E.nubes, E.estrellas, E.luna, E.solp): o.visible_shadow = False; o.visible_diffuse = False
        E.sol = luz('sol', 'SUN', 3, (1, 1, 1), .012); E.contra = luz('contra', 'SUN', 0, (1, 1, 1), .05); E.relleno = luz('relleno', 'AREA', 0, (1, 1, 1), 6)

    def _luzpura(E, nombre, px, rgb, fuerza):
        """Luz que se suma a lo de detras, como el sol y la luna del juego."""
        m = bpy.data.materials.new(nombre); m.use_nodes = True; n = N(m.node_tree); c = (*lin(rgb), 1)
        e = n('ShaderNodeEmission', {'Color': c, 'Strength': fuerza}, name='E')
        if px is not None: m.node_tree.links.new(n('ShaderNodeTexImage', image=mc.imagen(nombre, px), interpolation='Closest').outputs[0], e.inputs[0])
        n('ShaderNodeOutputMaterial', {0: n('ShaderNodeAddShader', {0: e.outputs[0], 1: n('ShaderNodeBsdfTransparent').outputs[0]}).outputs[0]}); return m

    def _astro(E, nombre, px, tam, fuerza):
        px = px.copy(); px[..., 3] = 255; t = tam / 2; o = mc.objeto(nombre, np.array([(0, -t, t), (0, -t, -t), (0, t, -t), (0, t, t)], float), np.array([(0, 0), (0, 1), (1, 1), (1, 0)], float), [0], [E._luzpura(nombre, px, (255, 255, 255), fuerza)]); return o

    def astro(E, o, azimut, altura, dist=900):
        """Coloca el sol o la luna del cielo. azimut 0 = hacia el mar (+x), 90 = +y."""
        d = Vector((math.cos(rad(altura)) * math.cos(rad(azimut)), math.cos(rad(altura)) * math.sin(rad(azimut)), math.sin(rad(altura)))); o.location = E.cam.location + d * dist; o.rotation_euler = (-d).to_track_quat('X', 'Z').to_euler(); return d

    # ---------- el vacio ----------
    def vacio(E):
        """Oscuridad con el dibujo del portal del End, hecha de cubos que avanzan."""
        m = bpy.data.materials.new('vacio'); m.use_nodes = True; n = N(m.node_tree); tc = n('ShaderNodeTexCoord'); t = n('ShaderNodeValue', name='t'); s = None
        # como en el juego: un fondo turbio y capas de estrellas en coordenadas de pantalla, las mas claras con el pixel mas gordo (en pixeles de un video de 1920 de alto)
        capas = [('cielo_end', 'environment/end_sky', 128, 12, (.004, .021, .019))] + [('portal', 'entity/end_portal', 256, px, c) for px, c in ((4, (.04, .20, .26)), (5.5, (.04, .26, .30)), (7, (.14, .09, .36)), (9, (.05, .34, .44)), (12, (.24, .16, .60)), (16, (.10, .50, .56)))]
        for k, (nom, tex, lado, px, c) in enumerate(capas):
            esc = 1920 / (lado * px); mp = n('ShaderNodeMapping', {0: tc.outputs['Window']}); mp.inputs['Scale'].default_value = (esc * .5625, esc, 1); mp.inputs['Rotation'].default_value = (0, 0, k * 1.1 + .3)
            mv = n('ShaderNodeCombineXYZ', {0: k * .37, 1: n('ShaderNodeMath', {0: t.outputs[0], 1: .010 * (k + 1)}, operation='MULTIPLY').outputs[0]}); p = n('ShaderNodeVectorMath', {0: mp.outputs[0], 1: mv.outputs[0]}, operation='ADD')
            q = n('ShaderNodeVectorMath', {0: n('ShaderNodeTexImage', {0: p.outputs[0]}, image=mc.imagen(nom, mc.pixeles(tex)), interpolation='Closest').outputs[0], 1: c}, operation='MULTIPLY'); s = q if s is None else n('ShaderNodeVectorMath', {0: s.outputs[0], 1: q.outputs[0]}, operation='ADD')
        e = n('ShaderNodeEmission', {'Color': s.outputs[0], 'Strength': 1.5}, name='E'); n('ShaderNodeOutputMaterial', {0: e.outputs[0]}); E.mvacio = m
        r = np.random.default_rng(4); L = 3.; V, F = [], []; E.cor = []
        for j in range(-34, 34):
            for k in range(-9, 26):
                x = r.uniform(-7, 0) - max(0, k - 14) * .8; i = len(V); y, z = j * L, k * L - 2; V += [(x - (30 if a == 0 else 0), y + b * L, z + c * L) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
                F += [(i + 4, i + 6, i + 7, i + 5), (i, i + 1, i + 5, i + 4), (i + 2, i + 6, i + 7, i + 3), (i, i + 4, i + 6, i + 2), (i + 1, i + 3, i + 7, i + 5)]
        me = bpy.data.meshes.new('cortina'); me.from_pydata(V, [], F); me.materials.append(m); E.cortina = bpy.data.objects.new('cortina', me); E.sc.collection.objects.link(E.cortina); E.cortina.visible_shadow = False
        E.base_cortina = np.array(V); E.cortina.hide_render = True

    # ---------- ambiente ----------
    def ambiente(E, cielo, sol, dir_sol, fuerza_cielo=1., niebla=(.5, .6, .8), dens=.004, ini=20, nube=(1, 1, 1), estrellas=0., faroles=1., relleno=0.):
        """cielo: [(pos, rgb 0-255)]; sol=(energia, rgb); dir_sol=(azimut, altura) de donde viene."""
        r = E.rampa.color_ramp.elements
        while len(r) > 1: r.remove(r[-1])
        r[0].position = cielo[0][0]; r[0].color = (*lin(cielo[0][1]), 1)
        for p, c in cielo[1:]: e = r.new(p); e.color = (*lin(c), 1)
        E.fondo.inputs[1].default_value = fuerza_cielo; E.sol.data.energy = sol[0]; E.sol.data.color = lin(sol[1])
        a, h = dir_sol; d = Vector((math.cos(rad(h)) * math.cos(rad(a)), math.cos(rad(h)) * math.sin(rad(a)), math.sin(rad(h)))); E.sol.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        E.nb['color'].outputs[0].default_value = (*lin(niebla), 1); E.nb['densidad'].outputs[0].default_value = dens; E.nb['inicio'].outputs[0].default_value = ini
        E.nubec.inputs[0].default_value = (*lin(nube), 1); E.estrellas.hide_render = estrellas <= 0; E.mest.node_tree.nodes['E'].inputs[1].default_value = estrellas
        for l in E.luces: l.data.energy = (70 if l.name.startswith('int') else 90) * faroles

    def mira(E, pos, hacia, lente=35, giro=0., foco=None, f=2.8):
        c = E.cam; c.location = pos; c.rotation_euler = (Vector(hacia) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', rad(giro)); c.data.lens = lente
        c.data.dof.use_dof = foco is not None
        if foco is not None: c.data.dof.focus_distance = foco; c.data.dof.aperture_fstop = f


_rc = ruido2(80, 120, 6, 77)
def ruido2_c(x, y): return _rc[(x + 10) % 80, (y + 50) % 120]
