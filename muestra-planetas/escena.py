# Escenario: cielo, aire, materiales, plantas, terreno, animales y mar.
import bpy, math, os, numpy as np
from mathutils import Vector, Matrix
from nodos import G, S, grupo
from animal import *
AQ = os.path.dirname(os.path.abspath(__file__)); DAT = os.path.join(AQ, 'datos'); R = np.random.default_rng(5)

# colores del cielo: Hw/Hc horizonte (lado del sol / contrario), Mw/Mc media altura, Z cenit, G halo del sol, N nubes (sol / sombra), est estrellas
TARDE = dict(Hw=(1.10, .47, .13), Hc=(.40, .29, .33), Mw=(.62, .36, .26), Mc=(.20, .22, .33), Z=(.055, .085, .17), G=(1.7, .62, .14), Nw=(1.35, .55, .2), Nc=(.24, .19, .25), sol=1., est=0., sl=5.0)
BAJO = dict(Hw=(1.0, .33, .07), Hc=(.20, .17, .25), Mw=(.42, .22, .20), Mc=(.09, .11, .20), Z=(.022, .036, .085), G=(1.4, .42, .08), Nw=(1.1, .33, .12), Nc=(.10, .08, .13), sol=.8, est=.02, sl=3.2)
OCASO = dict(Hw=(.40, .11, .035), Hc=(.030, .036, .07), Mw=(.10, .055, .075), Mc=(.014, .020, .045), Z=(.0045, .008, .021), G=(.25, .06, .02), Nw=(.16, .04, .03), Nc=(.012, .012, .022), sol=0., est=.35, sl=0.)
NOCHE = dict(Hw=(.015, .019, .034), Hc=(.010, .014, .028), Mw=(.0065, .0105, .023), Mc=(.0055, .0095, .021), Z=(.002, .0036, .0095), G=(0, 0, 0), Nw=(.004, .004, .006), Nc=(.0014, .0018, .003), sol=0., est=1., sl=0.)
def entre(a, b, k): return {q: (tuple(x + (y - x) * k for x, y in zip(a[q], b[q])) if isinstance(a[q], tuple) else a[q] + (b[q] - a[q]) * k) for q in a}


class Escena:
    def __init__(s):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = bpy.context.scene; s.sc.name = 'planeta'; s.col = {}; s.mats = {}; s.act = None
        c = bpy.data.cameras.new('cam'); s.cam = bpy.data.objects.new('cam', c); s.sc.collection.objects.link(s.cam); s.sc.camera = s.cam; c.sensor_width = 36; c.clip_end = 90000; c.clip_start = .05
        l = bpy.data.lights.new('sol', 'SUN'); s.sol = bpy.data.objects.new('sol', l); s.sc.collection.objects.link(s.sol); l.angle = math.radians(3.4)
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
        if foco is not None: c.dof.focus_distance = foco; c.dof.aperture_fstop = f

    # ---------- cielo ----------
    def _cielo(s):
        """Color del cielo segun la direccion. Lo usan el fondo y la bruma, asi que siempre casan."""
        t, g, (d,), fin = grupo('CIELO', [('Dir', 'v')], [('Color', 'c'), ('Halo', 'f')]); s.v = {}
        def par(n): r = g.n('ShaderNodeRGB'); s.v[n] = r.outputs[0]; return S(g, r.outputs[0], True)
        sx = g.n('ShaderNodeCombineXYZ'); s.v['dir'] = sx; sd = S(g, sx.outputs[0], True)
        z = d.xyz[2]; e = z.max(0.); hz = g.vec('MULTIPLY', d, (1, 1, 0)).norm(); w = (hz.dot(g.vec('MULTIPLY', sd, (1, 1, 0)).norm()) * .5 + .5) ** 3.2; ga = d.dot(sd).min(1.).f('ARCCOSINE')
        H, M = g.mz(par('Hc'), par('Hw'), w), g.mz(par('Mc'), par('Mw'), w); c = g.mz(par('Z'), M, (e / -.38).exp()); c = g.mz(c, H, (e / -.095).exp())
        halo = (ga / -.10).exp() * .55 + (ga / -.36).exp() * .22; c = c + par('G') * halo; fin(c, ga); s.tc = t
        t, g, (d,), fin = grupo('AIRE', [('Shader', 's')], [('Shader', 's')])
        v = g.n('ShaderNodeValue'); s.v['L'] = v.outputs[0]; h = g.n('ShaderNodeValue'); s.v['Hz'] = h.outputs[0]; fz = g.n('ShaderNodeValue'); s.v['Fz'] = fz.outputs[0]
        di = S(g, g.n('ShaderNodeCameraData').outputs['View Distance']); z = g.geo('Position').xyz[2].max(0.); k = 1. - ((di / S(g, v.outputs[0])) * -1.).exp(); k = k * ((z / S(g, h.outputs[0])) * -1.).exp().su(0, 1, .3, 1.)
        D = -g.geo('Incoming'); x, y, zz = D.xyz; q = g.xyz(x, y, zz.max(0.) * .6 + .012).norm(); col = S(g, g.grupo(s.tc, q).outputs[0], True); fin(g.mezcla(k * S(g, fz.outputs[0]), S(g, d.k), g.emi(col))); s.ta = t

    def _mundo(s):
        w = bpy.data.worlds.new('w'); s.sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); g = G(w.node_tree); d = S(g, g.n('ShaderNodeTexCoord').outputs['Generated'], True).norm(); q = g.grupo(s.tc, d); c, ga = S(g, q.outputs[0], True), S(g, q.outputs[1]); x, y, z = d.xyz
        def val(n): v = g.n('ShaderNodeValue'); s.v[n] = v.outputs[0]; return S(g, v.outputs[0])
        def par(n): r = g.n('ShaderNodeRGB'); s.v[n] = r.outputs[0]; return S(g, r.outputs[0], True)
        cam = g.rayo('Is Camera Ray').max(g.rayo('Is Glossy Ray') * .0)
        # estrellas y via lactea
        v = g.voro(d, 190.); r = g.voro(d, 190., sal=1).xyz; es = v.su(.10, .02) * (r[0].su(.72, 1.) ** 5) * 9. + g.voro(d, 420.).su(.13, .03) * g.voro(d, 420., sal=1).xyz[1].su(.6, 1.) * .35; tinte = g.mz((1., .75, .5), (.6, .78, 1.), r[2])
        b = d.dot(tuple(Vector((.35, .62, .70)).normalized())); vl = (b.sq() / -.035).exp() * g.ruido(d, 3.2, 8, .62, .4).su(.36, .74) * (1. - g.ruido(d, 5., 7, .6, .6).su(.52, .66) * (b.sq() / -.006).exp() * .85)
        ba = z.su(.0, .16).max(val('esp')); est = (tinte * es + g.mz((.55, .60, .85), (1., .78, .58), g.ruido(d, 2.)) * vl * .055) * val('est') * ba * (g.rayo('Is Camera Ray') + .10)
        # nubes altas en capas, con relieve hacia el sol
        t = val('tn'); zz = z.max(0.) + .10; p = g.xyz(x / zz + t, (y / zz) * .55, 3.7); n = lambda p: g.ruido(p, .95, 9, .60, .5) * .72 + g.ruido(p, .33, 3) * .45; a = n(p); a2 = n(p + g.xyz(.10, 0., 0.)); den = a.su(.55, .74) * z.su(.0, .10) * val('nub'); rel = ((a - a2) * 5. + .5).su(0, 1)
        lado = (ga / -.75).exp(); cn = g.mz(par('Nc'), par('Nw'), (lado * 1.25).min(1.) * (rel * .75 + .25)); c = g.mz(c + est, cn, den * .85)
        # disco del sol
        rs = val('rs'); k = ga / rs; disco = k.su(1.02, .97) * z.su(-.001, .001) * (1. - k.min(1.).sq() * .45); bajo = z.su(.0, .10); ds = g.mz((1., .16, .02), (1., .42, .10), bajo) * val('disco'); c = c + ds * (disco * cam * (1. - den * .6))
        o = g.n('ShaderNodeOutputWorld'); bg = g.n('ShaderNodeBackground', {0: c, 1: 1.}); w.node_tree.links.new(bg.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512

    def pon_cielo(s, c, elev=2.2, az=0., L=1400., Hz=260., nub=1., rs=2.0, disco=5.5, esp=0., tn=0., fz=1., luz=1.):
        """elev en grados (centro del sol), az azimut del sol (0 = +X)."""
        for k in ('Hw', 'Hc', 'Mw', 'Mc', 'Z', 'G', 'Nw', 'Nc'): s.v[k].default_value = (*c[k], 1)
        e, a = math.radians(elev), math.radians(az); d = (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)); [setattr(s.v['dir'].inputs[i], 'default_value', d[i]) for i in range(3)]
        for k, x in (('L', L), ('Hz', Hz), ('Fz', fz), ('est', c['est']), ('nub', nub), ('rs', math.radians(rs)), ('disco', disco * c['sol']), ('esp', esp), ('tn', tn)): s.v[k].default_value = x
        s.sol.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); l = s.sol.data; l.energy = c['sl'] * luz; l.color = (1., .50, .22); l.angle = math.radians(rs * 1.6); s.dsol = np.array(d)

    # ---------- materiales ----------
    def material(s, nom, f, aire=True, doble=True):
        m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = G(t); sh = f(g); disp = None
        if isinstance(sh, tuple): sh, disp = sh
        if aire: sh = S(g, g.grupo(s.ta, sh).outputs[0])
        o = g.n('ShaderNodeOutputMaterial'); t.links.new(sh.k, o.inputs[0]); m.cycles.emission_sampling = 'NONE'; s.mats[nom] = m; return m

    def _mats(s):
        def piel(g, claro=False):
            p = g.atr('rep'); x, y, z = p.xyz; r = g.azar(); n = g.ruido(p, 2.2, 6, .6); fino = g.ruido(p, 26., 5, .7)
            lomo = (z - x * .18).su(2.0, 3.15); c = g.mz((.30, .215, .145), (.105, .066, .045), lomo * .8 + n * .35 - .1); c = g.mz(c, (.050, .032, .026), (g.ruido(g.vec('MULTIPLY', p, (1.6, .5, .55)), 2.6, 3, .5, 1.6).su(.54, .60)) * (x.su(1.9, .9) * z.su(1.9, 2.5)) * .85)
            c = g.mz(c, (.055, .036, .028), z.su(1.05, .1) * .75); c = g.mz(c, (.045, .028, .024), x.su(3.42, 3.62) * z.su(4., 4.3) * .85); c = g.mz(c, (.36, .27, .19), ((x - 3.05).abs().su(.26, .1) * (z - 4.72).abs().su(.17, .06)) * .45); c = c * (.78 + r * .45)
            if claro: c = g.mz((.42, .40, .42), (.26, .24, .29), n) * (.8 + r * .3); c = g.mz(c, (.50, .36, .35), z.su(1.6, .2) * .4)
            c = c * (.62 + fino * .76); gr = g.voro(p + g.ruido(p, 8., 2, col=True) * .05, 52., 'DISTANCE_TO_EDGE').su(0, .11); ar = (g.ruido(g.vec('MULTIPLY', p, (1., .35, 1.)), 7.5, 5, .62, 1.4) - .5).abs().su(.0, .085)
            b = g.bump(ar, .55, .02); b = g.bump(gr, .20, .005, b); b = g.bump(fino, .25, .006, b)
            return g.prin(c, .58, b, Subsurface_Weight=.08 if not claro else .35, Subsurface_Radius=(.05, .02, .01), Subsurface_Scale=.5, Sheen_Weight=.30, Sheen_Roughness=.4, Sheen_Tint=(1., .8, .6), Specular_IOR_Level=.35)
        s.material('piel', piel); s.material('piel2', lambda g: piel(g, True))
        def tela(g):
            u, r, _ = g.atr('rep').xyz; o = g.azar(); k = (u * 16.); f = (k.frac() - .5).abs(); p = g.xyz(u * 5.2, r * 2.2, o * 7.); w = g.ruido(p, 3., 3, col=True) * .10
            v1 = (.5 - f) / (r * .9 + .12); ner = v1.su(.075, .015)                                                # nervio de cada varilla
            esp = ((r * 13. + f * 5.5 + g.ruido(p, 4., 2) * 1.2).frac() - .5).abs().su(.10, .02) * f.su(.02, .2) * .8; red = g.voro(p + w, 17., 'DISTANCE_TO_EDGE').su(.055, .008) * .55; red2 = g.voro(p + w, 46., 'DISTANCE_TO_EDGE').su(.07, .01) * .30
            ve = ner.max(esp).max(red).max(red2); man = g.ruido(p, 2.4, 5, .6)
            luz = g.mz((.98, .36, .035), (.62, .075, .015), (r * .9 + man * .7 - .45).su(0, 1)); luz = g.mz(luz, (.60, .52, .07), r.su(.42, .05) * .7); luz = g.mz(luz, (.16, .018, .008), ve * .80); luz = g.mz(luz, (.10, .012, .01), r.su(.93, 1.) * .75); luz = luz * (.85 + o * .3)
            fr = g.mz((.115, .055, .022), (.05, .055, .018), r.su(.6, .1)); fr = g.mz(fr, (.25, .13, .05), ve * .7); ojo = (f.sq() * 5. + (r - .80).sq() * 60.).su(.55, .25) * .8; fr = g.mz(fr, (.02, .03, .05), ojo); luz = g.mz(luz, (.10, .02, .05), ojo * .55)
            b = g.bump(ve, .5, .012); sh = g.mezcla(.60, g.prin(fr, .42, b, Specular_IOR_Level=.4), g.tras(luz, b)); rot = (r - (.955 - g.ruido(p, 9., 4, .7) * .16 + g.ruido(p, 2., 1) * .10)).su(0., .004) * 1.; return g.mezcla(rot, sh, g.transp())
        s.material('tela', tela)
        s.material('varilla', lambda g: g.prin(g.mz((.10, .055, .03), (.24, .15, .09), g.ruido(g.geo('Position'), 6.)), .5, Subsurface_Weight=.2, Subsurface_Radius=(.04, .015, .006), Subsurface_Scale=.4))
        def ojo(g, claro=False):
            x, y, z = g.atr('rep').xyz; r = (x * x + z * z) ** .5; ir = g.ruido(g.xyz(x / r.max(.01) * 3., z / r.max(.01) * 3., r * .8), 5., 5, .7); c = g.mz((.24, .085, .012), (.62, .30, .05), ir); c = g.mz(c, (.05, .018, .006), r.su(.40, .62)); c = g.mz(c, (.012, .008, .006), r.su(.62, .68)); pu = ((x / .40).sq() + (z / .13).sq()).su(1.15, .9); c = g.mz(c, (.001, .001, .001), pu)
            return g.prin(c if not claro else (.02, .02, .03), .28, Coat_Weight=1., Coat_Roughness=.015, Specular_IOR_Level=.3)
        s.material('ojo', ojo); s.material('ojo2', lambda g: ojo(g, True))
        def farol(g):
            u, v, _ = g.atr('rep').xyz; f = ((u * 10.).frac() - .5).abs(); p = g.xyz((u * 6.283).cos() * .5, (u * 6.283).sin() * .5, v * 1.2); ner = (.5 - f).su(.07, .02); red = g.voro(p + g.ruido(p, 4., 2, col=True) * .08, 7., 'DISTANCE_TO_EDGE').su(.05, .008) * .7; red2 = g.voro(p, 20., 'DISTANCE_TO_EDGE').su(.06, .01) * .35; ve = ner.max(red).max(red2)
            cen = g.n('ShaderNodeLayerWeight', {0: .4}); fa = S(g, cen.outputs[1]); c = g.mz((1., .50, .14), (1., .20, .025), fa * .9 + (v - .5).abs() * .5); fu = (1. - ve * .72) * (1.25 - fa * .85) * (1.1 - (v - .42).abs() * 1.3); val = g.n('ShaderNodeValue'); s.v['farol'] = val.outputs[0]
            return g.mezcla(g.rayo('Is Shadow Ray'), g.mezcla(.85, g.prin((.35, .2, .12), .35), g.emi(c, fu * S(g, val.outputs[0]))), g.transp())
        s.material('farol', farol)
        def hierba(g):
            h = g.atr('rep').xyz; r = g.azar(); P = g.geo('Position'); mu = g.ruido(P, .035, 3); c = g.mz((.030, .026, .010), (.30, .19, .065), h[0] * .9 + h[1] * .25); c = g.mz(c, (.17, .045, .035), mu.su(.50, .62) * .75); c = c * (.65 + h[1] * .7); return g.mezcla(.48, g.dif(c), g.tras(c * 1.5))
        s.material('hierba', hierba)
        def hoja(g):
            x, y, z = g.atr('rep').xyz; r = (x * x + y * y) ** .5; a = y.f('ARCTAN2', x); f = ((a * (11 / 6.2832)).frac() - .5).abs(); p = g.xyz(x, y, g.azar() * 5.); ve = f.su(.45, .49).max(g.voro(p, 6., 'DISTANCE_TO_EDGE').su(.05, .01) * .6).max(g.voro(p, 17., 'DISTANCE_TO_EDGE').su(.06, .01) * .3)
            tr = g.mz(g.mz((.75, .20, .03), (.45, .035, .03), r + g.ruido(p, 3.) * .5 - .4), (.09, .012, .012), ve * .75); fr = g.mz((.07, .02, .02), (.045, .045, .018), g.ruido(p, 2.)); return g.mezcla(.58, g.prin(fr, .4), g.tras(tr))
        s.material('hoja', hoja); s.material('tallo', lambda g: g.prin((.06, .035, .02), .7))
        s.material('copa', lambda g: g.mezcla(.45, g.dif(g.mz((.030, .034, .012), (.085, .035, .020), g.azar())), g.tras(g.mz((.20, .13, .02), (.28, .07, .02), g.azar()))))
        def suelo(g):
            P = g.geo('Position'); a, b, c_ = g.ruido(P, .02, 4), g.ruido(P, .35, 6, .6), g.ruido(P, 7., 5, .65); c = g.mz((.075, .046, .028), (.17, .112, .062), b); c = g.mz(c, (.11, .040, .030), a.su(.5, .62) * .6); di = S(g, g.n('ShaderNodeCameraData').outputs['View Distance']); c = g.mz(c, g.mz((.135, .088, .036), (.10, .035, .025), a.su(.5, .62) * .75), di.su(60., 320.) * .8); c = c * (.6 + c_ * .8)
            return g.prin(c, .95, g.bump(b * .6 + c_ * .15, .7, .16), Specular_IOR_Level=.15)
        s.material('suelo', suelo)
        def monte(g):
            P = g.geo('Position'); n = g.geo('Normal').xyz[2]; h = P.xyz[2]; a, b = g.ruido(P, .004, 6, .6), g.ruido(P, .035, 6, .65); ve = g.mz((.085, .068, .026), (.13, .055, .030), a.su(.4, .62)); roc = g.mz((.125, .095, .078), (.21, .165, .13), b + (h * .045 + a * 6.).sin() * .16); c = g.mz(roc, ve, (n + (b - .5) * .35).su(.74, .90)); c = g.mz(c, (.55, .55, .60), (h + (a - .5) * 500.).su(820., 1000.) * n.su(.62, .8)); c = c * (.7 + b * .6)
            return g.prin(c, .92, g.bump(b + g.ruido(P, .16, 5, .65) * .3, .9, 9.), Specular_IOR_Level=.15)
        s.material('monte', monte)
        def arena(g):
            P = g.geo('Position'); x, y, z = P.xyz; b = g.ruido(P, .5, 6, .6); f = g.ruido(P, 40., 4, .7); moj = z.su(.62, .10); c = g.mz((.25, .175, .115), (.17, .115, .075), b) * (.75 + f * .5); c = c * (1. - moj * .62); on = ((x * 2.2 + g.ruido(P, .7, 3) * 5.) * 3.).sin() * .3
            return g.prin(c, moj.su(0, 1, .92, .12), g.bump(b + on * (1. - moj) * .15 + f * .04, .5 * 1., .10), Specular_IOR_Level=.5)
        s.material('arena', arena)
        def agua(g):
            P = g.geo('Position'); es = g.atr('esp').xyz[0]; e = (es + (g.ruido(P, 1.6, 7, .7) - .52) * es.su(0, .4) * 1.6).su(.30, .75); return g.mezcla(e, g.prin((.008, .018, .022), .06, g.bump(g.ruido(g.vec('MULTIPLY', P, (1., .5, 1.)), 3.2, 5, .6), .32, .05), IOR=1.333, Specular_IOR_Level=.5), g.dif((.75, .75, .75)))
        s.material('agua', agua)
        def polvo(g):
            x, y, k = g.atr('rep').xyz; o = g.xyz(x, y, k * 31.); r = (x * x + y * y) ** .5; n = g.ruido(o, 1.7, 5, .6, .4); a = (1. - r + (n - .5) * 1.25).su(.12, .95) * g.atr('fue').xyz[0]; D = -g.geo('Incoming'); q = g.xyz(D.xyz[0], D.xyz[1], D.xyz[2].max(0.) * .5 + .04).norm(); c = S(g, g.grupo(s.tc, q).outputs[0], True); val = g.n('ShaderNodeValue'); s.v['polvo'] = val.outputs[0]
            return g.mezcla(a, g.transp(), g.mezcla(.55, g.emi(c * (.78 + n * .5), S(g, val.outputs[0])), g.tras((.55, .38, .24))))
        def rio(g): P = g.geo('Position'); return g.prin((.012, .016, .016), .05, g.bump(g.ruido(P, .5, 5, .6) + g.ruido(P, .05, 2) * 2., .10, .12), IOR=1.333)
        s.material('rio', rio); s.material('polvo', polvo, aire=False); s.v['polvo'].default_value = .9; s.v['farol'].default_value = 5.

    # ---------- mallas ----------
    def malla(s, nom, v, caras, mats, mi=None, rep=None, suave=True):
        """caras: lista de matrices de triangulos o cuadrados; mi: material de cada lista."""
        m = bpy.data.meshes.new(nom); li = np.concatenate([c.ravel() for c in caras]).astype(np.int32); tot = np.concatenate([np.full(len(c), c.shape[1], np.int32) for c in caras]); ini = np.r_[0, np.cumsum(tot)[:-1]].astype(np.int32)
        m.vertices.add(len(v)); m.vertices.foreach_set('co', v.astype(np.float32).ravel()); m.loops.add(len(li)); m.loops.foreach_set('vertex_index', li); m.polygons.add(len(tot)); m.polygons.foreach_set('loop_start', ini)
        m.polygons.foreach_set('use_smooth', np.full(len(tot), suave)); [m.materials.append(s.mats[q] if isinstance(q, str) else q) for q in mats]
        if mi is not None: m.polygons.foreach_set('material_index', np.concatenate([np.full(len(c), k, np.int32) for c, k in zip(caras, mi)]))
        if rep is not None: m.attributes.new('rep', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', rep.astype(np.float32).ravel())
        m.update(calc_edges=True); return m

    def reparte(s, nom, variantes, pos, esc, giro, rng=R):
        """Copias ligeras de plantas: una carita por copia."""
        k = rng.integers(0, len(variantes), len(pos)); c, d = np.cos(giro), np.sin(giro)
        for i, var in enumerate(variantes):
            q = k == i; p, e, cc, dd = pos[q], esc[q] / 2, c[q], d[q]
            if not q.any(): continue
            v = np.stack([p + np.stack([(cc * a - dd * b) * e, (dd * a + cc * b) * e, 0 * e], 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3); o = s.obj(s.malla(nom + str(i), v, [np.arange(len(v)).reshape(-1, 4)], []), nom + str(i)); o.instance_type = 'FACES'; o.use_instance_faces_scale = True; o.show_instancer_for_render = False
            h = s.obj(var, nom + '_v%d' % i); h.parent = o

    def mata(s, n=46, alto=.8, abre=.32, sem=0):
        """Mata de hierba: hojas curvas de cuatro tramos."""
        r = np.random.default_rng(sem); a = r.uniform(0, 6.283, n); d = r.random(n) ** .6 * abre * .6; h = alto * r.uniform(.45, 1.1, n); cu = r.uniform(.15, .75, n) * h; an = r.uniform(.006, .013, n); t = np.linspace(0, 1, 5); az = a + r.normal(0, .7, n); V, F, C = [], [], []
        for i in range(n):
            b = np.array([math.cos(a[i]) * d[i], math.sin(a[i]) * d[i], 0]); di = np.array([math.cos(az[i]), math.sin(az[i]), 0]); la = np.array([-di[1], di[0], 0]); e = b + di * (cu[i] * t ** 2)[:, None] + np.array([0, 0, 1]) * (h[i] * (t - .22 * t ** 2.5))[:, None]; w = (an[i] * (1 - t ** 1.6) + .0008)[:, None] * la; k = len(V) * 10; V.append(np.stack([e - w, e + w], 1).reshape(-1, 3)); C.append(np.stack([np.repeat(t, 2), np.full(10, r.random()), np.zeros(10)], 1)); j = np.arange(4) * 2 + k; F.append(np.stack([j, j + 1, j + 3, j + 2], 1))
        return s.malla('mata', np.concatenate(V), [np.concatenate(F)], ['hierba'], rep=np.concatenate(C))

    def girasol(s, alto=1.6, sem=0, elev=.10):
        """Planta de hojas redondas que miran al sol (+X)."""
        r = np.random.default_rng(sem); V, F, C, M, n = [], [], [], [], 0
        def mete(v, f, c, k): nonlocal n; V.append(v); F.append(f + n); C.append(c); M.append(k); n += len(v)
        for q in range(r.integers(3, 6)):
            b = np.array([r.normal(0, .12), r.normal(0, .16), 0]); h = alto * r.uniform(.5, 1.05); p = b + np.array([r.uniform(-.1, .2), r.normal(0, .3), h]); t = np.linspace(0, 1, 7)[:, None]; ej = b * (1 - t) + p * t + np.array([.10, 0, 0]) * np.sin(t * 3.14); ra = .022 * (1 - .5 * t); th = np.arange(5) * 2 * np.pi / 5
            v = (ej[:, None] + np.stack([ra * np.cos(th), ra * np.sin(th), 0 * ra * th], -1)).reshape(-1, 3); i = np.arange(6)[:, None] * 5; j = np.arange(5)[None]; mete(v, np.stack([i + j, i + (j + 1) % 5, i + 5 + (j + 1) % 5, i + 5 + j], -1).reshape(-1, 4), np.zeros((len(v), 3)), 1)
            rr = r.uniform(.20, .42); u = np.linspace(0, 1, 6)[:, None]; w = np.linspace(0, 2 * np.pi, 28, endpoint=False)[None]; R_ = rr * u * (1 + .07 * np.cos(w * 11) * u); x, y = R_ * np.cos(w), R_ * np.sin(w); z = .28 * rr * u ** 2 + .04 * rr * np.sin(w * 5) * u; l = np.stack([x, y, z + 0 * w], -1).reshape(-1, 3); in_ = r.normal(0, .16); e1 = np.array([-math.sin(elev + in_), 0, math.cos(elev + in_)]); e3 = np.array([math.cos(elev + in_), r.normal(0, .15), math.sin(elev + in_)]); e3 /= np.linalg.norm(e3); e2 = np.cross(e3, e1); e2 /= np.linalg.norm(e2); e1 = np.cross(e2, e3)
            v = p + l[:, :1] * e1 + l[:, 1:2] * e2 + l[:, 2:] * e3; i = np.arange(5)[:, None] * 28; j = np.arange(28)[None]; mete(v, np.stack([i + j, i + (j + 1) % 28, i + 28 + (j + 1) % 28, i + 28 + j], -1).reshape(-1, 4), np.stack([(u * np.cos(w)).ravel(), (u * np.sin(w)).ravel(), np.zeros(6 * 28)], 1), 0)
        return s.malla('girasol', np.concatenate(V), F, ['hoja', 'tallo'], M, np.concatenate(C))

    def arbol(s, sem=0, alto=9., n=1500):
        """Copa plana y ancha sobre un tronco que se abre."""
        r = np.random.default_rng(sem); V, F, C, M, k = [], [], [], [], 0; pun = []
        def rama(a, b, ra, rb):
            nonlocal k
            d = (b - a) / np.linalg.norm(b - a); e1 = np.cross(d, [.3, .9, .1]); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); t = np.linspace(0, 1, 5)[:, None]; th = np.arange(6) * np.pi / 3; ej = a + (b - a) * t + e1 * np.sin(t * 3.1) * r.normal(0, .06) * np.linalg.norm(b - a); q = ra + (rb - ra) * t
            v = (ej[:, None] + q[:, None] * (np.cos(th)[None, :, None] * e1 + np.sin(th)[None, :, None] * e2)).reshape(-1, 3); i = np.arange(4)[:, None] * 6; j = np.arange(6)[None]; V.append(v); F.append(np.stack([i + j, i + (j + 1) % 6, i + 6 + (j + 1) % 6, i + 6 + j], -1).reshape(-1, 4) + k); C.append(v * 0); M.append(1); k += len(v)
        t0 = np.array([0, 0, alto * .42]) + r.normal(0, .3, 3) * [1, 1, .3]; rama(np.zeros(3), t0, .26, .17)
        for q in range(6):
            a = q * 1.05 + r.normal(0, .3); p = t0 + np.array([math.cos(a), math.sin(a), 0]) * r.uniform(1.4, 2.6) + [0, 0, alto * r.uniform(.22, .38)]; rama(t0, p, .13, .06)
            for w in range(4): b = a + r.normal(0, .7); u = p + np.array([math.cos(b), math.sin(b), 0]) * r.uniform(.6, 2.2) + [0, 0, alto * r.uniform(.05, .17)]; rama(p, u, .05, .015); pun.append(u)
        pun = np.array(pun); c = pun[r.integers(0, len(pun), n)] + r.normal(0, 1, (n, 3)) * [.75, .75, .26]; e = r.normal(0, 1, (n, 3)); e /= np.linalg.norm(e, axis=1, keepdims=True); f = np.cross(e, r.normal(0, 1, (n, 3))); f /= np.linalg.norm(f, axis=1, keepdims=True); h = r.uniform(.12, .26, n)[:, None] * math.sqrt(1500 / n) * 1.15
        v = np.stack([c - e * h, c + f * h * .55, c + e * h, c - f * h * .55], 1).reshape(-1, 3); V.append(v); F.append(np.arange(len(v)).reshape(-1, 4) + k); C.append(np.tile([[-1, 0, 0], [0, .5, 0], [1, 0, 0], [0, -.5, 0]], (n, 1))); M.append(0)
        return s.malla('arbol', np.concatenate(V), F, ['copa', 'tallo'], M, np.concatenate(C))

    def relieve(s, nom, z, x0, y0, paso, mat): n, m = z.shape; X, Y = np.meshgrid(x0 + np.arange(n) * paso, y0 + np.arange(m) * paso, indexing='ij'); v = np.stack([X, Y, z], -1).reshape(-1, 3); i = np.arange(n - 1)[:, None] * m; j = np.arange(m - 1)[None]; a = i + j; return s.obj(s.malla(nom, v, [np.stack([a, a + m, a + m + 1, a + 1], -1).reshape(-1, 4)], [mat]), nom)


# ---------- animales en la escena ----------
def esfera(nu=20, nv=12): u = np.linspace(0, 2 * np.pi, nu, endpoint=False)[:, None]; v = np.linspace(0, np.pi, nv)[None]; P = np.stack([np.sin(v) * np.cos(u), np.cos(v) + 0 * u, np.sin(v) * np.sin(u)], -1).reshape(-1, 3); i = np.arange(nu)[:, None] * nv; j = np.arange(nv - 1)[None]; k = (np.arange(nu)[:, None] + 1) % nu * nv; return P, np.stack([i + j, i + j + 1, k + j + 1, k + j], -1).reshape(-1, 4)
OJO = esfera()
class Modelo:
    """Junta piel, ojos y abanico (o farol) en una sola malla."""
    def __init__(s, E, nombre): s.E, s.A = E, Animal(nombre); s.raro = s.A.raro
    def partes(s, post, lod=0, t=0., plie=0., viento=.4, tam=1.):
        A = s.A; M = A.huesos(post); v = [A.piel(M, lod)]; f = [A.L[lod][1]]; c = [A.L[lod][0]]; k = [0]; n = len(v[0]); T = M[5]
        for q, o in enumerate(A.ojo):
            sg = 1 - 2 * q; r = .112 if not s.raro else .05; P = OJO[0] * [1, sg, 1]; g = rz(.30 * sg) @ ry(.18); w = (P * r) @ g.T + o; v.append(w @ T[:, :3].T + T[:, 3]); f.append(OJO[1] + n); c.append(P * [1, 1, 1]); k.append(1); n += len(P)
        if s.raro: P, F, uv, s.luz = A.farol(M, t, tam); v.append(P); f.append(F + n); c.append(np.c_[uv, 0 * uv[:, 0]]); k.append(2)
        else: P, F, uv, tv, tf = A.abanico(M, plie, t, viento, tam); v += [P, tv]; f += [F + n, tf + n + len(P)]; c += [np.c_[uv, 0 * uv[:, 0]], tv * 0]; k += [2, 3]
        return np.concatenate(v), f, np.concatenate(c), k
    def malla(s, post, lod=0, **k): v, f, c, m = s.partes(post, lod, **k); return s.E.malla(s.A.n, v, f, ['piel2', 'ojo2', 'farol'] if s.raro else ['piel', 'ojo', 'tela', 'varilla'], m, c)
    def mueve(s, m, post, lod=0, **k): m.vertices.foreach_set('co', s.partes(post, lod, **k)[0].astype(np.float32).ravel()); m.update()
