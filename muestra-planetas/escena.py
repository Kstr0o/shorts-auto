# Escenario: cielo, aire, materiales, plantas, terreno, animales y mar.
import bpy, math, os, numpy as np
from mathutils import Vector, Matrix
from nodos import G, S, grupo
from animal import *
AQ = os.path.dirname(os.path.abspath(__file__)); DAT = os.path.join(AQ, 'datos'); R = np.random.default_rng(5)

# colores del cielo: Hw/Hc horizonte (lado del sol / contrario), Mw/Mc media altura, Z cenit, G halo del sol, N nubes (sol / sombra), est estrellas
TARDE = dict(Hw=(1.0, .56, .17), Hc=(.80, .42, .38), Mw=(.93, .36, .27), Mc=(.47, .25, .44), Z=(.17, .14, .42), G=(.55, .34, .06), Nw=(1., .74, .42), Nc=(.66, .30, .42), sol=1., est=0., sl=4.6)
BAJO = dict(Hw=(1.0, .36, .10), Hc=(.46, .20, .36), Mw=(.74, .20, .24), Mc=(.25, .13, .36), Z=(.085, .065, .26), G=(.5, .20, .03), Nw=(1., .50, .24), Nc=(.40, .15, .34), sol=1., est=.12, sl=3.6)
OCASO = dict(Hw=(.62, .15, .16), Hc=(.10, .07, .21), Mw=(.23, .08, .24), Mc=(.05, .045, .16), Z=(.018, .022, .10), G=(.25, .06, .03), Nw=(.42, .11, .18), Nc=(.07, .05, .17), sol=0., est=.6, sl=0.)
NOCHE = dict(Hw=(.045, .075, .22), Hc=(.035, .060, .18), Mw=(.022, .036, .125), Mc=(.020, .032, .115), Z=(.008, .012, .055), G=(0, 0, 0), Nw=(.035, .05, .14), Nc=(.028, .042, .13), sol=0., est=1., sl=0.)
def entre(a, b, k): return {q: (tuple(x + (y - x) * k for x, y in zip(a[q], b[q])) if isinstance(a[q], tuple) else a[q] + (b[q] - a[q]) * k) for q in a}


def suelta(v, f):
    """Separa las caras (en triangulos) y da el centro de cada una: sombreado plano y un color por cara."""
    if f.shape[1] == 4: f = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    p = v[f]; return p.reshape(-1, 3), np.arange(len(f) * 3).reshape(-1, 3), np.repeat(p.mean(1), 3, 0)
def icosfera(n):
    import bmesh
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=n, radius=1.); v = np.array([q.co[:] for q in b.verts]); f = np.array([[q.index for q in c.verts] for c in b.faces]); b.free(); return v, f
ICO = icosfera(2)


class Escena:
    def __init__(s):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = bpy.context.scene; s.sc.name = 'planeta'; s.col = {}; s.mats = {}; s.act = None
        c = bpy.data.cameras.new('cam'); s.cam = bpy.data.objects.new('cam', c); s.sc.collection.objects.link(s.cam); s.sc.camera = s.cam; c.sensor_width = 36; c.clip_end = 90000; c.clip_start = .05
        l = bpy.data.lights.new('sol', 'SUN'); s.sol = bpy.data.objects.new('sol', l); s.sc.collection.objects.link(s.sol); l.angle = math.radians(3.4)
        l = bpy.data.lights.new('luna', 'SUN'); l.color = (.42, .58, 1.); l.angle = .05; s.luna = bpy.data.objects.new('luna', l); s.sc.collection.objects.link(s.luna); s.luna.rotation_euler = Vector((.55, -.60, .75)).to_track_quat('Z', 'Y').to_euler()
        s._cielo(); s._mundo(); s._mats(); s.pon_cielo(TARDE, 2.2)

    # ---------- colecciones: cada plano ensena las suyas ----------
    def en(s, nom):
        if nom not in s.col: c = bpy.data.collections.new(nom); s.sc.collection.children.link(c); s.col[nom] = c
        s.act = s.col[nom]; return s.act
    def ver(s, *noms):
        for k, c in s.col.items(): c.hide_render = k not in noms; c.hide_viewport = k not in noms
    def obj(s, m, nom='o', **k):
        o = bpy.data.objects.new(nom, m); (s.act or s.sc.collection).objects.link(o)
        for q, v in k.items(): setattr(o, q, v)
        return o
    def camara(s, p, a, lente=35., foco=None, f=2.8, giro=0.):
        p, a = Vector(p), Vector(a); q = (a - p).to_track_quat('-Z', 'Y'); s.cam.rotation_mode = 'QUATERNION'; s.cam.location = p; s.cam.rotation_quaternion = q @ Matrix.Rotation(giro, 3, 'Z').to_quaternion(); c = s.cam.data; c.lens = lente
        c.dof.use_dof = foco is not None
        if foco is not None: c.dof.focus_distance = foco; c.dof.aperture_fstop = f * 1.8

    # ---------- cielo ----------
    def _cielo(s):
        """Cielo de videojuego: franjas de color lisas alrededor del sol. Lo usan el fondo y la bruma, asi que siempre casan."""
        t, g, (d,), fin = grupo('CIELO', [('Dir', 'v')], [('Color', 'c'), ('Halo', 'f')]); s.v = {}
        def par(n): r = g.n('ShaderNodeRGB'); s.v[n] = r.outputs[0]; return S(g, r.outputs[0], True)
        sx = g.n('ShaderNodeCombineXYZ'); s.v['dir'] = sx; sd = S(g, sx.outputs[0], True)
        z = d.xyz[2]; hz = g.vec('MULTIPLY', d, (1, 1, 0)).norm(); on = (g.ruido(g.vec('MULTIPLY', d, (1., 1., 5.)), 2.6, 2) - .5) * .05
        k = 1. - ((z.max(0.) + on * z.su(0., .15)) / -.30).exp(); k = (k * 11.).f('FLOOR') / 11. + .02; w = (hz.dot(g.vec('MULTIPLY', sd, (1, 1, 0)).norm()) * .5 + .5) ** 2.6; ga = d.dot(sd).min(1.).f('ARCCOSINE')
        H, M = g.mz(par('Hc'), par('Hw'), w), g.mz(par('Mc'), par('Mw'), w); c = g.mz(H, M, k.su(.02, .45)); c = g.mz(c, par('Z'), k.su(.35, 1.))
        gq = ((ga + on) * 9.).f('FLOOR') / 9.; c = c + par('G') * (gq / -.20).exp(); fin(c, ga); s.tc = t
        t, g, (d,), fin = grupo('AIRE', [('Shader', 's')], [('Shader', 's')])
        v = g.n('ShaderNodeValue'); s.v['L'] = v.outputs[0]; h = g.n('ShaderNodeValue'); s.v['Hz'] = h.outputs[0]; fz = g.n('ShaderNodeValue'); s.v['Fz'] = fz.outputs[0]
        di = S(g, g.n('ShaderNodeCameraData').outputs['View Distance']); z = g.geo('Position').xyz[2].max(0.); k = 1. - ((di / S(g, v.outputs[0])) * -1.).exp(); k = k * ((z / S(g, h.outputs[0])) * -1.).exp().su(0, 1, .3, 1.)
        D = -g.geo('Incoming'); x, y, zz = D.xyz; q = g.xyz(x, y, .02).norm(); col = S(g, g.grupo(s.tc, q).outputs[0], True); fin(g.mezcla(k * S(g, fz.outputs[0]) * g.rayo('Is Camera Ray'), S(g, d.k), g.emi(col))); s.ta = t

    def _mundo(s):
        w = bpy.data.worlds.new('w'); s.sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); g = G(w.node_tree); d = S(g, g.n('ShaderNodeTexCoord').outputs['Generated'], True).norm(); q = g.grupo(s.tc, d); c, ga = S(g, q.outputs[0], True), S(g, q.outputs[1]); x, y, z = d.xyz
        def val(n): v = g.n('ShaderNodeValue'); s.v[n] = v.outputs[0]; return S(g, v.outputs[0])
        def par(n): r = g.n('ShaderNodeRGB'); s.v[n] = r.outputs[0]; return S(g, r.outputs[0], True)
        cam = g.rayo('Is Camera Ray')
        # estrellas: puntos lisos de tres tamanos
        def est(e, a, b, m): return g.voro(d, e, az=.9).su(a, a * .8) * g.voro(d, e, sal=1, az=.9).xyz[0].su(b, b + .01) * m
        es = est(60., .085, .78, 1.).max(est(130., .10, .74, .75)).max(est(26., .055, .84, 1.)); ba = z.su(.0, .12).max(val('esp')); via = ((d.dot(tuple(Vector((.35, .62, .70)).normalized())).abs() + g.ruido(d, 3., 3) * .3) * -1. + .26).su(0., .01) * .35 + ((d.dot(tuple(Vector((.35, .62, .70)).normalized())).abs() + g.ruido(d, 4., 3) * .3) * -1. + .20).su(0., .01) * .4
        c = c + (g.mz((1., .86, .62), (.75, .9, 1.), g.voro(d, 60., sal=1, az=.9).xyz[1]) * es) * (val('est') * ba * cam); c = c + g.mz((0., 0., 0.), (.030, .030, .085), via) * S(g, s.v['est']) * ba
        # nubes planas en dos tonos
        t = val('tn'); zz = z.max(0.) + .16; p = g.xyz(x / zz + t, (y / zz) * .42, 3.7); n = lambda p: g.ruido(p, .85, 4, .5, .2); a = n(p); a2 = n(p + g.xyz(.22, 0., 0.)); den = a.su(.575, .580) * z.su(.03, .05) * val('nub'); cn = g.mz(par('Nc'), par('Nw'), (a - a2).su(.0, .006)); c = g.mz(c, cn, den * .92)
        # disco del sol: circulo liso con dos aros
        rs = val('rs'); k = ga / rs; disco = k.su(1.015, 1.) * z.su(-.001, .001); aro = k.su(1.42, 1.40) * .30 + k.su(1.95, 1.93) * .22; ds = val('disco'); c = c + g.mz((1., .45, .12), (1., .80, .35), z.su(.0, .10)) * (aro * cam * ds.min(1.) * .5); c = g.mz(c, g.mz((1., .26, .10), (1., .90, .55), z.su(-.02, .08)), disco * cam * ds.min(1.))
        o = g.n('ShaderNodeOutputWorld'); bg = g.n('ShaderNodeBackground', {0: c, 1: cam * -.45 + 1.45}); w.node_tree.links.new(bg.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 256

    def pon_cielo(s, c, elev=2.2, az=0., L=1400., Hz=260., nub=1., rs=2.0, disco=5.5, esp=0., tn=0., fz=1., luz=1.):
        """elev en grados (centro del sol), az azimut del sol (0 = +X)."""
        for k in ('Hw', 'Hc', 'Mw', 'Mc', 'Z', 'G', 'Nw', 'Nc'): s.v[k].default_value = (*c[k], 1)
        e, a = math.radians(elev), math.radians(az); d = (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)); [setattr(s.v['dir'].inputs[i], 'default_value', d[i]) for i in range(3)]
        for k, x in (('L', L), ('Hz', Hz), ('Fz', fz), ('est', c['est']), ('noc', c['est']), ('nub', nub), ('rs', math.radians(rs)), ('disco', disco * c['sol']), ('esp', esp), ('tn', tn)): s.v[k].default_value = x
        s.luna.data.energy = max(0., c['est'] - .55) / .45 * .85 * (1. - esp); s.sol.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); l = s.sol.data; l.energy = c['sl'] * luz; l.color = (1., .74, .46); l.angle = math.radians(1.2); s.dsol = np.array(d)

    # ---------- materiales ----------
    def material(s, nom, f, aire=True, doble=True):
        m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = G(t); sh = f(g); disp = None
        if isinstance(sh, tuple): sh, disp = sh
        if aire: sh = S(g, g.grupo(s.ta, sh).outputs[0])
        o = g.n('ShaderNodeOutputMaterial'); t.links.new(sh.k, o.inputs[0]); m.cycles.emission_sampling = 'NONE'; s.mats[nom] = m; return m

    def _mats(s):
        """Colores lisos por cara: 'rep' vale lo mismo en toda la cara, asi que cada poligono sale de un solo color."""
        def azarc(g, p): return S(g, g.n('ShaderNodeTexWhiteNoise', {'Vector': g.vec('FLOOR', p * 211. + (.5, .5, .5))}, noise_dimensions='3D').outputs['Value'])
        def pa(x, a): return x.su(a - .002, a + .002)                               # escalon
        def piel(g):
            x, y, z = g.atr('pos').xyz; a = azarc(g, g.atr('rep')); r = g.azar(); q = lambda v, k=.1: v
            c = g.mz((.030, .34, .36), (.016, .17, .27), pa(q(z - x * .10, .22), 2.86)); c = g.mz(c, (.93, .74, .44), pa(q(-z - x * .06, .12), -2.42))
            ra = pa(((x * .9 + z * .55) * 2.3).frac(), .52) * pa(-x, .62); c = g.mz(c, (.012, .055, .12), ra * pa(z, 1.9)); ban = pa((z * 2.6).frac(), .5); c = g.mz(c, g.mz((.93, .74, .44), (.012, .055, .12), ban), pa(-z, -1.78)); c = g.mz(c, (.020, .022, .05), pa(-z, -.17))
            cab = pa(x, 2.62) * pa(z, 4.05); c = g.mz(c, (.030, .34, .36), cab); c = g.mz(c, (.93, .74, .44), cab * pa(-(z + x * .22), -5.33)); c = g.mz(c, (.98, .34, .06), pa(x + (z - 4.4) * -.25, 3.38) * pa(z, 3.9)); c = g.mz(c, (.020, .022, .05), pa(x + (z - 4.4) * -.25, 3.62) * pa(z, 3.9)); c = g.mz(c, (.98, .34, .06), pa(-x, -2.68) * pa(y.abs(), .22) * pa(z, 4.55)); c = g.mz(c, (.98, .34, .06), pa(-x, 2.1) * pa(-z, -1.75))
            return g.dif(c * (.86 + a * .26 + r * .10))
        s.material('piel', piel)
        def piel2(g):
            x, y, z = g.atr('pos').xyz; a = azarc(g, g.atr('rep')); q = z; c = g.mz((.50, .46, .78), (.74, .70, .95), pa(q, 2.75)); c = g.mz(c, (.23, .20, .50), pa(-q, -1.75)); c = g.mz(c, (.07, .07, .24), pa(-q, -.95)); c = g.mz(c, (.95, .45, .62), pa(x, 3.55)); lu = pa(a, .90) * pa(z, 1.2) * pa(-x, -2.9)
            return g.mezcla(lu, g.dif(c * (.86 + a * .26)), g.emi((.12, .95, 1.), 1.1))
        s.material('piel2', piel2)
        def tela(g):
            u, r, _ = g.atr('rep').xyz; a = azarc(g, g.atr('rep')); par_ = pa((u * 6.).frac(), .5); c = g.mz((1., .86, .22), (1., .60, .06), pa(r, .36)); c = g.mz(c, (.98, .30, .05), pa(r, .60)); c = g.mz(c, (.62, .05, .16), pa(r, .82)); c = c * (.80 + par_ * .20) * (.90 + a * .14)
            return g.mezcla(.22, g.mezcla(.5, g.dif(c), g.tras(c)), g.emi(c, .8))
        s.material('tela', tela); s.material('varilla', lambda g: g.dif((.95, .80, .52)))
        def ojo(g, claro=False):
            x, y, z = g.atr('rep').xyz; r = (x * x + z * z) ** .5; c = g.mz((.96, .94, .86), (1., .58, .06), pa(-r, -.90)); c = g.mz(c, (.006, .006, .02), pa(-r, -.70)); c = g.mz(c, (1., 1., 1.), pa(-(((x - .22).sq() + (z - .26).sq()) ** .5), -.17)); val = g.n('ShaderNodeValue'); s.v['parp'] = val.outputs[0] if not claro else s.v['parp']; c = g.mz(c, (.016, .17, .27), pa(z + S(g, val.outputs[0]) * 1.8, .66)); c = g.mz(c, (.030, .34, .36), pa(-x, .50).max(pa(-y, -.10)))
            return g.mezcla(.35, g.prin(c, .25, Specular_IOR_Level=.4), g.emi(c, .7)) if not claro else g.emi(g.mz((.10, .9, 1.), (.01, .02, .08), pa(-r, -.45)), 1.2)
        s.material('ojo', ojo); s.material('ojo2', lambda g: ojo(g, True))
        def farol(g):
            u, v, _ = g.atr('rep').xyz; a = azarc(g, g.atr('rep')); c = g.mz((.62, .40, .085), (.62, .20, .020), (v - .42).abs().su(.12, .40)); c = c * (.80 + a * .30); val = g.n('ShaderNodeValue'); s.v['farol'] = val.outputs[0]
            return g.mezcla(g.rayo('Is Shadow Ray'), g.emi(c, S(g, val.outputs[0])), g.transp())
        s.material('farol', farol)
        def hierba(g):
            h = g.atr('rep').xyz; P = g.geo('Position'); m = g.ruido(P, .05, 2); m2 = g.ruido(P + (50., 0., 0.), .028, 2); a = g.mz((.80, .16, .30), (.95, .38, .20), pa(m, .52)); a = g.mz(a, (.98, .66, .20), pa(m2, .57)); val = g.n('ShaderNodeValue'); s.v['noc'] = val.outputs[0]; a = g.mz(a, g.mz((.34, .24, .74), (.12, .46, .66), pa(m2, .57)), S(g, val.outputs[0])); c = a * (.42 + h[0] * .62); c = g.mz(c, (.22, .03, .20), (1. - h[0]) * .30); c = c * (.82 + h[1] * .34); u = (0., 0., 1.); return g.mezcla(.30, g.dif(c, u), g.tras(c, u))
        s.material('hierba', hierba)
        def hoja(g): x, y, a = g.atr('rep').xyz; r = (x * x + y * y) ** .5; c = g.mz((.10, .82, .60), (.03, .50, .48), pa(r, .55)); c = c * (.85 + a * .25); return g.mezcla(.35, g.dif(c), g.tras(c))
        s.material('hoja', hoja); s.material('tallo', lambda g: g.dif((.20, .055, .10)))
        def copa(g): p = g.atr('rep'); a = azarc(g, p); r = g.azar(); return g.dif(g.mz((.36, .085, .42), (.60, .13, .42), r) * (.80 + a * .35))
        s.material('copa', copa)
        def suelo(g):
            P = g.vec('MULTIPLY', g.geo('Position'), (1., 1., 0.)); k = lambda e_: S(g, g.n('ShaderNodeTexVoronoi', {'Vector': P, 'Scale': e_}).outputs['Position'], True); di = S(g, g.n('ShaderNodeCameraData').outputs['View Distance']); c = 0.
            def pinta(p): a = azarc(g, p); c = g.mz((.62, .25, .16), (.80, .40, .19), pa(g.ruido(p, .045, 3), .50)); c = g.mz(c, (.66, .16, .24), pa(g.ruido(p + (90., 0., 0.), .018, 3), .55)); return c * (.88 + a * .20)
            return g.dif(g.mz(pinta(k(.55)), pinta(k(.075)), di.su(45., 95.)))
        s.material('suelo', suelo)
        def monte(g): p = g.atr('rep'); a = azarc(g, p); h = p.xyz[2] + (a - .5) * 60.; n = g.geo('True Normal').xyz[2]; c = g.mz((.46, .15, .20), (.66, .27, .21), pa(h, 90.)); c = g.mz(c, (.84, .47, .27), pa(h, 330.)); c = g.mz(c, (.98, .88, .72), pa(h, 640.) * pa(n, .55)); return g.dif(c * (.88 + a * .2))
        s.material('monte', monte)
        def arena(g): p = g.atr('rep'); a = azarc(g, p); x, y, z = p.xyz; c = g.mz((.95, .70, .42), (.86, .55, .33), pa(g.ruido(p, .12, 3) + (a - .5) * .05, .52)); c = g.mz(c, (.52, .30, .30), pa(-(z + (a - .5) * .10), -.22)); return g.dif(c * (.92 + a * .14))
        s.material('arena', arena)
        def agua(g): es = g.atr('esp').xyz[0]; P = g.geo('Position'); e = pa(es + (g.ruido(P, 1.1, 3) - .5) * .5 * pa(es, .04), .40); return g.mezcla(e, g.prin((.02, .30, .42), .16, Specular_IOR_Level=.7), g.dif((.96, .96, 1.)))
        s.material('agua', agua); s.material('polvo', lambda g: g.mezcla(.50, g.mezcla(.22, g.dif((.98, .66, .42)), g.emi((.98, .50, .34), .5)), g.transp())); s.material('rio', lambda g: g.prin((.03, .42, .55), .14, Specular_IOR_Level=.7)); s.material('anillo', lambda g: g.emi((1., 1., .92), 1.5), aire=False)

    # ---------- mallas ----------
    def malla(s, nom, v, caras, mats, mi=None, rep=None, suave=False):
        """caras: lista de matrices de triangulos o cuadrados; mi: material de cada lista; suave: si o no, o una lista (una por grupo)."""
        m = bpy.data.meshes.new(nom); li = np.concatenate([c.ravel() for c in caras]).astype(np.int32); tot = np.concatenate([np.full(len(c), c.shape[1], np.int32) for c in caras]); ini = np.r_[0, np.cumsum(tot)[:-1]].astype(np.int32)
        m.vertices.add(len(v)); m.vertices.foreach_set('co', v.astype(np.float32).ravel()); m.loops.add(len(li)); m.loops.foreach_set('vertex_index', li); m.polygons.add(len(tot)); m.polygons.foreach_set('loop_start', ini)
        su_ = suave if isinstance(suave, (list, tuple)) else [suave] * len(caras); m.polygons.foreach_set('use_smooth', np.concatenate([np.full(len(c), q) for c, q in zip(caras, su_)])); [m.materials.append(s.mats[q] if isinstance(q, str) else q) for q in mats]
        if mi is not None: m.polygons.foreach_set('material_index', np.concatenate([np.full(len(c), k, np.int32) for c, k in zip(caras, mi)]))
        if rep is not None: m.attributes.new('rep', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', rep.astype(np.float32).ravel())
        m.update(calc_edges=True); return m
    def facetas(s, nom, v, f, mats): v, f, c = suelta(v, f); return s.malla(nom, v, [f], mats, rep=c)

    def reparte(s, nom, variantes, pos, esc, giro, rng=R):
        """Copias ligeras de plantas: una carita por copia."""
        k = rng.integers(0, len(variantes), len(pos)); c, d = np.cos(giro), np.sin(giro)
        for i, var in enumerate(variantes):
            q = k == i; p, e, cc, dd = pos[q], esc[q] / 2, c[q], d[q]
            if not q.any(): continue
            v = np.stack([p + np.stack([(cc * a - dd * b) * e, (dd * a + cc * b) * e, 0 * e], 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3); o = s.obj(s.malla(nom + str(i), v, [np.arange(len(v)).reshape(-1, 4)], []), nom + str(i)); o.instance_type = 'FACES'; o.use_instance_faces_scale = True; o.show_instancer_for_render = False
            h = s.obj(var, nom + '_v%d' % i); h.parent = o

    def mata(s, n=46, alto=.8, abre=.32, sem=0):
        """Mata de hierba: hojas anchas de dos tramos."""
        r = np.random.default_rng(sem); n = max(7, int(n * .34)); a = r.uniform(0, 6.283, n); d = r.random(n) ** .6 * abre * .8; h = alto * r.uniform(.5, 1.15, n); cu = r.uniform(.10, .55, n) * h; an = r.uniform(.020, .036, n) * (.6 + alto * .5); az = a + r.normal(0, .7, n); V, F, C = [], [], []
        for i in range(n):
            b = np.array([math.cos(a[i]) * d[i], math.sin(a[i]) * d[i], 0]); di = np.array([math.cos(az[i]), math.sin(az[i]), 0]); la = np.array([-di[1], di[0], 0]) * an[i]; m = b + di * cu[i] * .25 + [0, 0, h[i] * .55]; p = b + di * cu[i] + [0, 0, h[i]]; k = i * 5; V += [b - la, b + la, m - la * .8, m + la * .8, p]; F += [[k, k + 1, k + 3], [k, k + 3, k + 2], [k + 2, k + 3, k + 4]]; q = r.random(); C += [[0, q, 0]] * 2 + [[.55, q, 0]] * 2 + [[1, q, 0]]
        return s.malla('mata', np.array(V), [np.array(F)], ['hierba'], rep=np.array(C))

    def girasol(s, alto=1.6, sem=0, elev=.10):
        """Planta de discos de ocho lados que miran al sol (+X)."""
        r = np.random.default_rng(sem); V, F, C, M, n = [], [], [], [], 0
        def mete(v, f, c, k): nonlocal n; V.append(v); F.append(f + n); C.append(c); M.append(k); n += len(v)
        for q in range(r.integers(3, 6)):
            b = np.array([r.normal(0, .14), r.normal(0, .18), 0]); h = alto * r.uniform(.5, 1.05); p = b + np.array([r.uniform(-.1, .2), r.normal(0, .3), h]); t = np.linspace(0, 1, 3)[:, None]; ej = b * (1 - t) + p * t + np.array([.10, 0, 0]) * np.sin(t * 3.14); ra = .035 * (1 - .5 * t); th = np.arange(4) * np.pi / 2
            v = (ej[:, None] + np.stack([ra * np.cos(th), ra * np.sin(th), 0 * ra * th], -1)).reshape(-1, 3); i = np.arange(2)[:, None] * 4; j = np.arange(4)[None]; mete(v, np.stack([i + j, i + (j + 1) % 4, i + 4 + (j + 1) % 4, i + 4 + j], -1).reshape(-1, 4), np.zeros((len(v), 3)), 1)
            rr = r.uniform(.24, .46); w = np.arange(8) * np.pi / 4; an = np.stack([np.cos(w), np.sin(w)], 1); l = np.concatenate([[[0, 0, 0]], np.c_[an * .5 * rr, np.full(8, .05 * rr)], np.c_[an * rr, np.full(8, .30 * rr)]]); in_ = r.normal(0, .16); e1 = np.array([-math.sin(elev + in_), 0, math.cos(elev + in_)]); e3 = np.array([math.cos(elev + in_), r.normal(0, .15), math.sin(elev + in_)]); e3 /= np.linalg.norm(e3); e2 = np.cross(e3, e1); e2 /= np.linalg.norm(e2); e1 = np.cross(e2, e3)
            v = p + l[:, :1] * e1 + l[:, 1:2] * e2 + l[:, 2:] * e3; k = np.arange(8); k2 = (k + 1) % 8; f = np.concatenate([np.stack([0 * k, 1 + k, 1 + k2], 1), np.stack([1 + k, 9 + k, 9 + k2], 1), np.stack([1 + k, 9 + k2, 1 + k2], 1)]); u = l[:, :2] / rr; c = np.repeat(np.c_[u[f].mean(1), r.random(len(f))], 3, 0); mete(v[f].reshape(-1, 3), np.arange(len(f) * 3).reshape(-1, 3), c, 0)
        T = [f if f.shape[1] == 3 else np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) for f in F]; return s.malla('girasol', np.concatenate(V), T, ['hoja', 'tallo'], M, np.concatenate(C))

    def arbol(s, sem=0, alto=9., n=1500):
        """Copa de bloques planos de pocas caras sobre un tronco que se abre."""
        r = np.random.default_rng(sem); V, F, M, k = [], [], [], 0
        def rama(a, b, ra, rb):
            nonlocal k
            d = (b - a) / np.linalg.norm(b - a); e1 = np.cross(d, [.3, .9, .1]); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); th = np.arange(5) * np.pi * .4; v = np.concatenate([p + q * (np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2) for p, q in ((a, ra), (b, rb))]); j = np.arange(5); j2 = (j + 1) % 5; V.append(v); F.append(np.concatenate([np.stack([j, j2, 5 + j2], 1), np.stack([j, 5 + j2, 5 + j], 1)]) + k); M.append(1); k += 10
        def bola(c, e):
            nonlocal k
            v, f = ICO; w = v * (1 + r.normal(0, .07, (len(v), 1))) * e; w[:, 2] = np.maximum(w[:, 2], -.45 * e[2]); V.append(w + c); F.append(f + k); M.append(0); k += len(v)
        t0 = np.array([0, 0, alto * .45]) + r.normal(0, .3, 3) * [1, 1, .3]; rama(np.zeros(3), t0, .34, .22)
        for q in range(5): a = q * 1.26 + r.normal(0, .3); p = t0 + np.array([math.cos(a), math.sin(a), 0]) * r.uniform(1.5, 2.7) + [0, 0, alto * r.uniform(.20, .36)]; rama(t0, p, .16, .08); bola(p + [0, 0, .3], np.array([r.uniform(1.6, 2.4), r.uniform(1.6, 2.4), r.uniform(.65, 1.)]))
        bola(t0 + [0, 0, alto * .40], np.array([2.6, 2.6, 1.05])); V = np.concatenate(V); f = np.concatenate(F); mi = np.concatenate([np.full(len(q), m) for q, m in zip(F, M)]); o = np.argsort(mi, kind='stable'); f = f[o]; na = int((mi == 0).sum()); v, _, c = suelta(V, f); t = np.arange(len(v)).reshape(-1, 3); return s.malla('arbol', v, [t[:na], t[na:]], ['copa', 'tallo'], [0, 1], c)

    def relieve(s, nom, z, x0, y0, paso, mat, salto=1): z = z[::salto, ::salto]; paso *= salto; n, m = z.shape; X, Y = np.meshgrid(x0 + np.arange(n) * paso, y0 + np.arange(m) * paso, indexing='ij'); v = np.stack([X, Y, z], -1).reshape(-1, 3); i = np.arange(n - 1)[:, None] * m; j = np.arange(m - 1)[None]; a = i + j; return s.obj(s.facetas(nom, v, np.stack([a, a + m, a + m + 1, a + 1], -1).reshape(-1, 4), [mat]), nom)


# ---------- animales en la escena ----------
def esfera(nu=20, nv=12): u = np.linspace(0, 2 * np.pi, nu, endpoint=False)[:, None]; v = np.linspace(0, np.pi, nv)[None]; P = np.stack([np.sin(v) * np.cos(u), np.cos(v) + 0 * u, np.sin(v) * np.sin(u)], -1).reshape(-1, 3); i = np.arange(nu)[:, None] * nv; j = np.arange(nv - 1)[None]; k = (np.arange(nu)[:, None] + 1) % nu * nv; return P, np.stack([i + j, i + j + 1, k + j + 1, k + j], -1).reshape(-1, 4)
OJO = esfera()
class Modelo:
    """Junta piel, ojos y abanico (o farol) en una sola malla de caras sueltas."""
    def __init__(s, E, nombre): s.E, s.A = E, Animal(nombre); s.raro = s.A.raro
    def partes(s, post, lod=0, t=0., plie=0., viento=.4, tam=1.):
        A = s.A; M = A.huesos(post); v, f, c, n = [], [], [], 0; T = M[5]
        def mete(P, F, R=None, junto=False):
            nonlocal n
            if junto: v.append(P); f.append(F + n); c.append(R); n += len(P); return
            if F.shape[1] == 4: F = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
            v.append(P[F].reshape(-1, 3)); c.append(np.repeat(R[F].mean(1), 3, 0)); f.append(n + np.arange(len(F) * 3).reshape(-1, 3)); n += len(F) * 3
        mete(A.piel(M, lod), A.L[lod][1], A.L[lod][0]); w, g = [], []
        for q, o in enumerate(A.ojo): sg = 1 - 2 * q; r = .165 if not s.raro else .085; P = OJO[0] * [1, sg, 1]; R = rz(-.50 * sg) @ ry(.12); mete(((P * r) @ R.T + o + V(0, .012 * sg, 0)) @ T[:, :3].T + T[:, 3], OJO[1], P, True)
        if s.raro: P, F, uv, s.luz = A.farol(M, t, tam); mete(P, F, np.c_[uv, 0 * uv[:, 0]])
        else: P, F, uv, tv, tf = A.abanico(M, plie, t, viento, tam); mete(P, F, np.c_[uv, 0 * uv[:, 0]]); mete(tv, tf, tv * 0)
        return np.concatenate(v), f, np.concatenate(c), [0, 1, 1, 2, 3][:len(f)]
    def malla(s, post, lod=0, **k):
        v, f, c, m = s.partes(post, lod, **k); o = s.E.malla(s.A.n, v, f, ['piel2', 'ojo2', 'farol'] if s.raro else ['piel', 'ojo', 'tela', 'varilla'], m, c, [q == 1 for q in m]); d = c.copy(); w = s.A.L[lod][0][s.A.L[lod][1]].reshape(-1, 3); d[:len(w)] = w
        o.attributes.new('pos', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', d.astype(np.float32).ravel()); return o
    def mueve(s, m, post, lod=0, **k): m.vertices.foreach_set('co', s.partes(post, lod, **k)[0].astype(np.float32).ravel()); m.update()


class Aro:
    """Anillo de rayas en el suelo: marca al animal que se sigue."""
    def __init__(s, E, z):
        s.z = z; n = 20; a = (np.arange(n)[:, None] + np.linspace(0, .62, 4)[None]) * 2 * np.pi / n; s.a = a; i = np.arange(n)[:, None] * 8 + np.arange(3)[None] * 2; s.m = E.malla('aro', np.zeros((n * 8, 3)), [np.stack([i, i + 1, i + 3, i + 2], -1).reshape(-1, 4)], ['anillo']); s.o = E.obj(s.m, 'aro'); s.o.visible_shadow = s.o.visible_diffuse = s.o.visible_glossy = False
    def pon(s, x, y, r, t=0., alto=.75):
        a = s.a + t * .35; q = np.stack([np.stack([np.cos(a) * k, np.sin(a) * k], -1) for k in (r, r * 1.09 + .05)], 2).reshape(-1, 2) + [x, y]; s.m.vertices.foreach_set('co', np.c_[q, s.z(q[:, 0], q[:, 1]) + alto].astype(np.float32).ravel()); s.m.update()
