# La aldea donde nadie abre su cofre: la calle de olvido, tu cofre con luz dentro, la misma calle en pequeno y tu, gigante, mirando desde el cielo.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-olvido', 'olvido', 'historia-reloj', 'reloj')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, olvido, comun, miedo
from mc import vacio
from seres import Q, rad, placa
from comun import *
from miedo import cajas
from reloj import Vaca
from sillas import tabla
from mentira import Motas
from olvido import luce, camino

EC = 1.22                                                                       # tamano de tu cofre
GI = 16.                                                                        # cuantas veces mas grande es el de fuera


def brillo():
    """La luz de dentro: un resplandor que va del naranja de los bordes al amarillo del centro."""
    m = luce('oro', (255, 214, 120), 1.); nt = m.node_tree; N = nt.nodes.new; co, ma, gr, ra = N('ShaderNodeTexCoord'), N('ShaderNodeMapping'), N('ShaderNodeTexGradient'), N('ShaderNodeValToRGB'); gr.gradient_type = 'SPHERICAL'; e = 1 / (8.6 * Q); ma.inputs['Scale'].default_value = (e, e, 0); c = ra.color_ramp; c.elements[0].position, c.elements[0].color = .05, (.30, .07, .006, 1); c.elements[1].position, c.elements[1].color = .95, (1., .70, .24, 1); k = c.elements.new(.5); k.color = (.95, .33, .04, 1)
    for a, b in ((co.outputs['Object'], ma.inputs['Vector']), (ma.outputs[0], gr.inputs[0]), (gr.outputs['Fac'], ra.inputs[0]), (ra.outputs[0], nt.nodes['P'].inputs['Emission Color'])): nt.links.new(a, b)
    nt.nodes['P'].inputs['Emission Strength'].default_value = 1.7; return m


class Cofre:
    """Cofre del juego, hueco, mirando a +x, con su tapa y un fondo que brilla."""
    def __init__(s, n, padre=None, luz=None):
        m = mc.material('entity/chest/normal'); s.r = vacio(n, padre); s.t = vacio(n + 'tapa', s.r, (-7 * Q, 0, 9 * Q)); ins = mc.liso('cofreint', (92, 60, 30), .9)
        for u, v, w, h, d, px, py, pz, q in ((0, 19, 14, 10, 14, -7, 0, -7, 0), (0, 0, 14, 5, 14, -7, 9, -7, 1), (0, 0, 2, 4, 1, -1, 7, -8, 1)):
            a, b = mc.caja_mob(u, v, px, -py - h, pz, w, h, d, 64, 64)
            if q: a = a - np.array((-7 * Q, 0, 9 * Q))
            else: f = a.reshape(-1, 4, 3); si = f[:, :, 2].min(1) < a[:, 2].max() - 1e-4; a, b = f[si].reshape(-1, 3), b.reshape(-1, 4, 2)[si].reshape(-1, 2)       # sin la cara de arriba
            mc.objeto(n + 'p', a, b, [0] * (len(a) // 4), [m], s.t if q else s.r)
        cajas(n + 'in', [(x, 0, 5 * Q, .5 * Q, 13 * Q, 9.6 * Q) for x in (-6.5 * Q, 6.5 * Q)] + [(0, y, 5 * Q, 13 * Q, .5 * Q, 9.6 * Q) for y in (-6.5 * Q, 6.5 * Q)], [ins]).parent = s.r; cajas(n + 'ta', [(7 * Q, 0, .2 * Q, 12.6 * Q, 12.6 * Q, .3 * Q)], [ins]).parent = s.t
        s.f = cajas(n + 'luz', [(0, 0, 6.5 * Q, 12.4 * Q, 12.4 * Q, .2 * Q)], [luz]) if luz else None
        if s.f: s.f.parent = s.r
    def en(s, x, y, z=0., g=0., k=0., e=1.): s.r.location = (x, y, z); s.r.rotation_euler = (0, 0, rad(g)); s.r.scale = (e,) * 3; s.t.rotation_euler = (0, rad(-100 * k), 0)


class Aldea(olvido.Olvido):
    def construye(E):
        super().construye(); G = E.grupos; r = random.Random(12); la = lambda n: mc.material('block/' + n)
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        E.w, E.g, E.i = Vaca(), miedo.Gallina('galc'), bichos.Jugador('gigante'); E.gente.update(w=E.w, g=E.g, i=E.i)
        for n in 'wg': q = E.gente[n]; q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + (camino(x, y) if z < .5 and x < 100 else 0), giro)
        or_ = brillo(); E.cof = Cofre('mio', None, or_); G['cofre'] = E.cof.r; E.otr = [Cofre('otro%d' % k) for k in range(3)]; [G.__setitem__('otro%d' % k, c.r) for k, c in enumerate(E.otr)]
        # la calle en pequeno, dentro del cofre: tu casa, un trozo de camino, dos arboles, un cofrecito y tu
        v = E.min = grupo('mini'); C = mc.Mundo()
        for x in range(-17, 8):
            for y in range(-12, 12):
                if not (-15 < x < -7 and -4 < y < 4): C.pon(x, y, -1, 'dirt_path' if -2 <= y < 2 and x > -8 else 'grass_block', **({} if -2 <= y < 2 and x > -8 else dict(snowy='false')))
        for x, y, f in ((-3, 4, 'poppy'), (1, -4, 'dandelion'), (2, 5, 'oxeye_daisy'), (-5, -5, 'short_grass'), (0, 6, 'short_grass'), (4, -6, 'poppy')): C.pon(x, y, 0, f)
        import mundo
        for x, y, h in ((4, -9, 3), (4, 10, 3)): mundo.roble(C, x, y, 0, h, r, 'oak_leaves', 'oak_log')
        C.malla('minis', padre=v); C = mc.Mundo()
        for x in range(-13, -9):
            C.pon(x, 0, 6, 'spruce_slab', type='bottom', waterlogged='false')
            for i in (2, 3): [C.pon(x, y, 2 + i, 'spruce_stairs', facing=f, half='bottom', shape='straight', waterlogged='false') for y, f in ((-4 + i, 'north'), (4 - i, 'south'))]
        te = C.malla('tejado', padre=E.casa)                                    # tapa el agujero que dejo la casa de otro video
        for y in (10, -10): q = te.copy(); bpy.context.scene.collection.objects.link(q); q.parent = E.casa; q.location = (0, y, 0)
        for o in [o for o in list(E.casa.children) if o.name.startswith('casa0') and abs(o.location.y) < 1][:1]: 
            for k, (x, y, g, e) in enumerate(((-11, 0, 0, 1), (-5.4, -8.8, 66, .74), (-6.0, 8.8, -68, .74))):
                p = vacio('minic%d' % k, v, (x, y, 0)); p.rotation_euler.z = rad(g); p.scale = (e,) * 3; c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = p; c.location = (11, 0, 0); c = te.copy(); bpy.context.scene.collection.objects.link(c); c.parent = p; c.location = (11, 0, 0)
                for u in (-2, 2): cajas('minluz%d%d' % (k, u), [(3.48, u + .5, 1.5, .10, .96, .96)], [luce('luzvm', (255, 190, 96), 3.)]).parent = p
        E.mic = Cofre('micro', v, or_); E.mim = bichos.Jugador('mini'); E.mim.raiz.parent = v; E.mif = seres.Aldeano('minif', 'farmer'); E.mif.raiz.parent = v
        for o in (E.mim, E.mif): o.pose(); o.cara()
        # el cofre de fuera: paredes de tabla y tapa, gigantes
        ma = [la('oak_planks'), la('dark_oak_planks')]; v = E.par = grupo('paredes'); v.scale = (GI,) * 3; tabla('paredesm', [(-1.55, 0, .35, .10, 3.3, 1.3, 0), (0, -1.60, .35, 3.2, .10, 1.3, 0), (0, 1.60, .35, 3.2, .10, 1.3, 0), (-1.55, 0, 1.02, .16, 3.4, .10, 1), (0, -1.60, 1.02, 3.2, .16, .10, 1), (0, 1.60, 1.02, 3.2, .16, .10, 1)], ma).parent = v
        v = E.tap = grupo('tapag', (0, -1.66 * GI, 1.06 * GI)); v.scale = (GI,) * 3; tabla('tapagm', [(0, 1.66, .06, 3.3, 3.4, .12, 0), (0, 3.34, -.02, 3.3, .10, .24, 1), (0, .02, -.02, 3.3, .10, .24, 1)], ma).parent = v
        # el palo: el tuyo y el que baja del cielo
        E.pag = vacio('palog'); cajas('palogm', [(.10 * math.sin(k * 1.9), .10 * math.cos(k * 2.3), k * .5, .74, .74, .54) for k in range(44)], [mc.liso('palo%d' % k, c, .9) for k, c in enumerate(((137, 103, 39), (104, 78, 30), (73, 54, 21)))], [(k * 5) % 3 for k in range(44)]).parent = E.pag; G['palog'] = E.pag
        E.pap = vacio('palop'); cajas('palopm', [(0, 0, k * .06, .05, .05, .064) for k in range(18)], [mc.liso('palo%d' % k, c, .9) for k, c in enumerate(((137, 103, 39), (104, 78, 30), (73, 54, 21)))], [(k * 5) % 3 for k in range(18)]).parent = E.pap; G['palop'] = E.pap
        # motas de luz que salen del cofre, y zetas
        a = np.random.default_rng(5); E.mr = a.uniform(0, 1, (40, 4)); E.mot = Motas('motas', 40, luce('motasm', (255, 206, 96), 5.)); E.sueltos += [E.mot]; E.zz = []; am, ne = luce('zeta', (210, 226, 255), 1.6), mc.liso('zetan', (24, 22, 40), .9)
        for k in range(9): v = vacio('z%d' % k); o = letras('zl%d' % k, 'Z', .055, (210, 226, 255), v); o.data.materials[0] = am; w = letras('zs%d' % k, 'Z', .055, (24, 22, 40), v); w.data.materials[0] = ne; w.location = (-.012, .026, -.03); G['zz%d' % k] = v; E.zz.append(v)
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); E.tap.rotation_euler = (0, 0, 0); E.pag.rotation_euler = E.pap.rotation_euler = (0, 0, 0); E.i.raiz.scale = (GI * .92,) * 3
        if 'mini' in ver: [q.cara() for q in (E.mim, E.mif)]; E.ens(E.mim.boca, False) if hasattr(E.mim, 'boca') else None

    # ---------- ayudas ----------
    def abre_cofre(E, t, x, y, k, g=90., z=-.0625, motas=1., fuerza=1.):
        """Tu cofre en (x, y) abierto k (0 a 1); con g=90 la tapa cae hacia la izquierda de la imagen. Saca luz por lo que hay abierto."""
        E.cof.en(x, y, z, g, k, EC); h = z + .78 * EC; a = min(1, k * 2.2); foco(E.k4, (x, y, h - .25), (x - .25, y, h + 3), 130 * a * fuerza, (255, 206, 120), .55); bombilla(E.b2, (x - .1, y, h + .28 + .3 * k), 34 * a * fuerza, (255, 206, 120))
        r = E.mr; f = (t * .55 + r[:, 0]) % 1; P = np.stack([x + (r[:, 1] - .5) * (.7 + .5 * f), y + (r[:, 2] - .5) * (.7 + .5 * f), h - .1 + 1.6 * f], 1); E.mot.pon(P, np.where((r[:, 3] < a * motas)[:, None], .015 * np.sin(math.pi * f)[:, None], 0.) * np.ones(3))
    def duerme(E, t, L, e=1.):
        """Zetas que suben de cada cabeza de L."""
        c = E.cam.location
        for i, o in enumerate(E.zz): p = L[i % len(L)]; f = (t * .5 + (i // len(L)) / 3 + (i % len(L)) * .21) % 1; o.location = (p[0] + .1, p[1] + .18 * math.sin(f * 7 + i), p[2] + .7 * f); o.scale = (max(.001, e * math.sin(math.pi * f) * (.6 + .5 * f)),) * 3; o.rotation_euler = (rad(14 * math.sin(f * 9 + i)), 0, math.atan2(c[1] - p[1], c[0] - p[0]))
    def gigante(E, t, x=-26., y=0., z=2., **p):
        """Tu, el de fuera: asomado por encima del tejado, mirando hacia abajo."""
        s = E.i; s.en(x, y, z, 0); s.pose(**{**dict(tor=(20, 0), cab=(26 + 2 * math.sin(t * 2), 0), braI=(64, 20), antI=50, braD=(64, 20), antD=50), **p})
    def replica(E, t, x, y, z, g, e=.052, ab=.9):
        """La calle en pequeno dentro del cofre de (x, y, z)."""
        v = E.min; v.location = (x, y, z); v.rotation_euler = (0, 0, rad(g)); v.scale = (e,) * 3; E.mic.en(.9, 0, -.06, 90, ab, EC); s = E.mim; s.raiz.location = (-.45, 0, -.06); s.pose(tor=(30, 0), cab=(20 + 4 * math.sin(t * 5), 0), braI=(60, 20), antI=30, braD=(60, 20), antD=30); f = E.mif; w = math.sin(t * 9); f.raiz.location = (-2.5, 3.4 - .6 * t, 0); f.raiz.rotation_euler.z = rad(-90); f.pose(musI=30 * w, musD=-30 * w, braI=(40, -14), antI=70, braD=(40, -14), antD=70)
