# La aldea donde todos te olvidan al dormir: tu casa a la entrada de la calle, tu cuarto por dentro, la pared con tu nombre cien veces y los phantoms del juego.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-mentira', 'mentira', 'historia-miedo', 'miedo', 'historia-sillas', 'sillas')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx, aldea
from mc import vacio, pieza, objeto
from seres import Q, rad, Ser, placa
from comun import *
import comun
from mentira import Motas, Humo, tu_casa
from miedo import cajas
from sillas import tabla

aldea.CASAS = [('houses/plains_library_1', -38, 5, 1), ('houses/plains_small_house_1', 12, 4, 1), ('houses/plains_small_house_7', 5, -13, 3), ('houses/plains_medium_house_1', -36, -18, 3), ('houses/plains_small_house_3', 15, -12, 3)]
aldea.FAROLAS = [(-3, 3), (8, -4)]
R = Vector((300, 0, 40)); W = Vector((300, 60, 40))                              # R: tu cuarto. W: la pared de los nombres, que mira a +x en x = -3
comun.A['luna'] = (((74, 112, 186), (40, 66, 140), (14, 24, 70)), (4.6, (186, 208, 255)), (-150, 48), 1.9, (44, 64, 118), .003, 24, (92, 116, 170), 1.4)
comun.A['cuarto'] = (((20, 26, 50), (14, 18, 38), (8, 10, 24)), (0., (255, 255, 255)), (160, 58), .8, (10, 12, 26), .001, 30, (10, 12, 20), 0)
comun.A['cuartodia'] = (((186, 214, 255), (118, 168, 250), (66, 116, 220)), (0., (255, 255, 255)), (160, 58), 1.3, (176, 206, 250), .001, 30, (255, 255, 255), 0)
def camino(x, y): return -.0625 if x > -6 and -2 <= y < 2 else 0.


def luce(nombre, rgb, e):
    """Color que solo brilla por si mismo."""
    m = mc.liso(nombre, rgb, .6, e); m.node_tree.nodes['P'].inputs['Base Color'].default_value = (0, 0, 0, 1); return m


class Fantasma(Ser):
    """El phantom del juego con sus medidas, y los ojos verdes encendidos."""
    def __init__(s, nombre, esc=2.):
        t = 'entity/phantom'
        try: mc.pixeles(t)
        except KeyError: t = 'entity/phantom/phantom'
        M = [mc.material(t, nombre='phantom', rug=.8)]; s.raiz = vacio(nombre); s.raiz.scale = (esc,) * 3; s.alto = 0.; s.cad = vacio(nombre + 'cad', s.raiz); s.j = {}
        def pz(n, cj, piv, padre): o = pieza(nombre + n, cj, M, piv, padre); s.j[n] = o; return o
        cu = pz('cu', [(0, 8, -3, -2, -8, 5, 3, 9)], (.5, 0, 0), s.cad); c1 = pz('c1', [(3, 20, -2, 0, 0, 3, 2, 6)], (0, -2, 1), cu); pz('c2', [(4, 29, -1, 0, 0, 1, 1, 6)], (0, .5, 6), c1); cab = pz('cab', [(0, 0, -4, -2, -5, 7, 3, 5)], (0, 1, -7), cu)
        a = pz('aI', [(23, 12, 0, 0, 0, 6, 2, 9)], (2, -2, -8), cu); pz('bI', [(16, 24, 0, 0, 0, 13, 1, 9)], (6, 0, 0), a); a = pz('aD', [(23, 12, -6, 0, 0, 6, 2, 9, {'espejo': True})], (-3, -2, -8), cu); pz('bD', [(16, 24, -13, 0, 0, 13, 1, 9, {'espejo': True})], (-6, 0, 0), a)
        v = bpy.data.materials.get('phojo') or luce('phojo', (120, 255, 60), 7.); [placa(nombre + 'o%d' % k, 1.7, 1.1, v, cab, (5 * Q, (-.5 + 2.1 * k) * Q, .9 * Q), .25) for k in (-1, 1)]; s.pose()
    def cara(s, **k): pass
    def pose(s, f=0., k=1., cab=0., pica=0., alabeo=0., **_):
        """f: fase del aleteo; k: cuanto bate; pica: grados que baja el morro; alabeo: se ladea."""
        w = math.sin(f) * k; s.cad.rotation_euler = (rad(alabeo), rad(pica), 0); s.j['cab'].rotation_euler = (0, rad(10 + cab), 0)
        for n, sg in (('I', 1), ('D', -1)): s.j['a' + n].rotation_euler = (rad((8 + 24 * w) * sg), 0, 0); s.j['b' + n].rotation_euler = (rad((4 + 28 * math.sin(f - .9) * k) * sg), 0, 0)
        s.j['c1'].rotation_euler = (0, rad(6 * math.sin(f - 1.4)), 0); s.j['c2'].rotation_euler = (0, rad(9 * math.sin(f - 2.)), 0)


class Olvido(Escenario):
    def construye(E):
        M = aldea.aldea(arboles=170)
        for x in range(-18, -5):
            for y in range(-17, 19):
                for z in range(0, 10): M.quita(x, y, z)
                M.pon(x, y, -1, 'grass_block', snowy='false')
        for x in range(-7, -5): [M.pon(x, y, -1, 'dirt_path') for y in range(-2, 2)]
        for c in (0, 10, -10):
            for x in range(-14, -7): [M.quita(x, y + c, -1) for y in range(-3, 4)]
        for x in range(-9, 13): [M.quita(x, y, z) for y in range(-8, 8) for z in (0, 1) if M.b.get((x, y, z), ('',))[0] in ('short_grass', 'poppy', 'dandelion', 'cornflower', 'oxeye_daisy')]
        E.mundo = M.malla('mundo'); E.casa = vacio('casas'); o = tu_casa().malla('casa0', padre=E.casa)
        for y in (10, -10): q = o.copy(); bpy.context.scene.collection.objects.link(q); q.parent = E.casa; q.location = (0, y, 0)
        N = []; rn = random.Random(5)
        for k in range(70): w, r_ = rn.uniform(0, 6.283), rn.uniform(46, 420); x, y, z = r_ * math.cos(w), r_ * math.sin(w), rn.uniform(50, 105); N += [(x + 9 * rn.randint(-2, 2), y + 9 * rn.randint(-2, 2), z + 1.5 * rn.randint(0, 1), 9 * rn.randint(1, 3), 9 * rn.randint(1, 3), 3) for _ in range(4)]
        E.nubes.hide_render = True; E.grupos['nubes'] = cajas('nubis', N, [mc.liso('nubi', (250, 252, 255), .95, .0)], [0] * len(N)); E.grupos['nubes'].visible_shadow = E.grupos['nubes'].visible_diffuse = False
        E.grupos.update(mundo=E.mundo, casas=E.casa); p = dict(facing='west', hinge='left', open='false', powered='false'); hoja = lambda n, pa, x, y: bloque(n, {(x, y, z): ('oak_door', dict(half=h, **p)) for z, h in enumerate(('lower', 'upper'))}, pa)
        E.pue = vacio('puertas'); [hoja('pu%d' % c, E.pue, -8, c) for c in (10, -10)]; E.grupos['puertas'] = E.pue; E.hoja = vacio('hoja', None, (-7.1, 0, 0)); hoja('tuya', E.hoja, 0, 0).location = (-.9, 0, 0); E.grupos['hoja'] = E.hoja        # tu puerta gira en su bisagra
        E.lu = vacio('ventanas'); lv = luce('luzv', (255, 190, 96), 2.6); [cajas('luz%d%d' % (c, y), [(-7.52, c + y + .5, 1.5, .10, .96, .96)], [lv]) .__setattr__('parent', E.lu) for c in (0, 10, -10) for y in (-2, 2)]; E.grupos['ventanas'] = E.lu
        # tu cuarto
        C = mc.Mundo()
        for x in range(-4, 4):
            for y in range(-4, 4):
                C.pon(x, y, -1, 'oak_planks'); C.pon(x, y, 4, 'spruce_planks')
                for z in range(4):
                    if x == -4 or y in (-4, 3): C.pon(x, y, z, *(('oak_log',) if (x == -4 and y in (-4, 3)) else ('birch_planks',)), **(dict(axis='y') if x == -4 and y in (-4, 3) else {}))
        for z in (1, 2): C.quita(0, 3, z); C.quita(-1, 3, z)
        C.pon(-3, -3, 0, 'red_bed', facing='west', part='head', occupied='false'); C.pon(-2, -3, 0, 'red_bed', facing='west', part='foot', occupied='false'); C.pon(-3, -2, 0, 'barrel', facing='up', open='false'); C.pon(-3, 2, 0, 'bookshelf'); C.pon(-3, 2, 1, 'bookshelf')
        E.cuarto = vacio('cuarto'); C.malla('cuartom', padre=E.cuarto); E.cuarto.location = R; E.grupos['cuarto'] = E.cuarto
        # la pared de los nombres
        C = mc.Mundo()
        for y in range(-8, 8):
            for x in range(-4, 4): C.pon(x, y, -1, 'oak_planks'); C.pon(x, y, 6, 'spruce_planks')
            for z in range(6): C.pon(-4, y, z, *(('oak_log',) if y in (-8, 7) else ('calcite',)), **(dict(axis='y') if y in (-8, 7) else {}))
        E.pared = vacio('pared'); C.malla('paredm', padre=E.pared); E.pared.location = W; E.grupos['pared'] = E.pared
        # tu nombre, con la segunda E al reves: tu letra. El nuevo va letra a letra; los viejos son copias
        ne = mc.liso('carbon', (22, 20, 24), .95); E.nue = vacio('nuevo'); E.let = []; V, F = [], []
        for k, c in enumerate('STEVE'):
            o = letras('let%d' % k, c, .062, (22, 20, 24), E.nue); o.data.materials[0] = ne; y, z, g = (k - 2) * .375, (.02, -.03, .01, -.02, .03)[k], (4, -5, 2, -3, 6)[k]; o.location = (0, y, z); o.rotation_euler = (rad(g), 0, 0); o.scale = (1, -1 if k == 4 else 1, 1); E.let.append(o); bpy.context.view_layer.update(); b = len(V); V += [tuple(o.matrix_basis @ v.co) for v in o.data.vertices]; F += [tuple(b + i for i in f.vertices) for f in o.data.polygons]
        E.grupos['nuevo'] = E.nue; E.vie = vacio('viejos'); m_ = bpy.data.meshes.new('nombre'); m_.from_pydata(V, [], F); m_.materials.append(ne); r = random.Random(11); E.sit = []
        for i in range(9):
            for j in range(13):
                y, z = (j - 6) * 1.06 + r.uniform(-.10, .10) + .5 * (i % 2), .42 + i * .60 + r.uniform(-.06, .06); e = r.uniform(.42, .50)
                if abs(y) < 1.55 and abs(z - 1.62) < .46 or abs(y) > 6.5: continue
                E.sit.append((y, z, e, r.uniform(-9, 9)))
        E.sit.sort(key=lambda q: math.hypot(q[0] - 2.0, q[1] - 1.62)); E.sit.insert(0, (2.05, 1.60, 1., 3.)); E.sit = [q for k, q in enumerate(E.sit) if k == 0 or abs(q[0] - 2.05) > 1.5 or abs(q[1] - 1.60) > .46]
        for k, (y, z, e, g) in enumerate(E.sit): o = bpy.data.objects.new('vie%d' % k, m_); bpy.context.scene.collection.objects.link(o); o.parent = E.vie; o.location = (W.x - 2.985, W.y + y, W.z + z); o.rotation_euler = (rad(g), 0, 0); o.scale = (1, e, e)
        E.grupos['viejos'] = E.vie
        # cosas
        E.lec = vacio('lecho'); bloque('lechom', {(-1, 0, 0): ('red_bed', dict(facing='west', part='head', occupied='false')), (0, 0, 0): ('red_bed', dict(facing='west', part='foot', occupied='false'))}, E.lec, (0, -.5, 0)); E.grupos['lecho'] = E.lec
        E.cal = vacio('calabaza'); bloque('cala', {(0, 0, 0): ('carved_pumpkin', dict(facing='east'))}, E.cal, (-.5, -.5, 0)); E.cal.scale = (.62,) * 3; E.grupos['calabaza'] = E.cal
        def cosa(n, tex, esc, cen=(8, 8), ang=0): o = vacio(n); item(n + 'm', tex, o, esc, cen, ang); E.grupos[n] = o; return o
        E.pan, E.cub, E.pal, E.car = cosa('pan', 'item/bread', .62), cosa('cubo', 'item/bucket', .66), cosa('palo', 'item/stick', .8, (3, 13), 45), cosa('carbo', 'item/charcoal', .30)
        ma = [mc.material('block/oak_planks'), mc.material('block/spruce_planks')]; E.ban = tabla('banco', [(0, 0, .50, .55, 3.2, .12, 0)] + [(0, y, .22, .42, .16, .44, 1) for y in (-1.3, 1.3)], ma); E.grupos['banco'] = E.ban
        E.vela = vacio('vela'); cajas('velam', [(0, 0, .16, .15, .15, .32), (0, 0, .345, .03, .03, .06), (0, 0, -.01, .28, .28, .04), (.085, .03, .25, .03, .05, .14)], [mc.liso('cera', (244, 232, 206), .5, .25), mc.liso('mecha', (30, 24, 20), .9), mc.liso('laton', (190, 140, 60), .35, .05)], [0, 1, 2, 0]).parent = E.vela
        E.lla = cajas('llama', [(0, 0, .045, .075, .075, .09), (0, 0, .11, .045, .045, .07)], [luce('lla1', (255, 120, 30), 6.), luce('lla2', (255, 190, 90), 8.)], [0, 1]); E.lla.parent = E.vela; E.lla.location = (0, 0, .36); E.grupos['vela'] = E.vela
        E.int = []; am = luce('inter', (255, 214, 70), 2.)
        for k in range(3): o = letras('int%d' % k, '?', .10, (255, 214, 70), None); o.data.materials[0] = am; E.grupos['int%d' % k] = o; E.int.append(o)
        # gente
        al = lambda n, of, **k: seres.Aldeano(n, of, **k); E.s = bichos.Jugador(); E.f = al('amigo', 'farmer'); E.p, E.b = al('panadero', 'butcher'), al('vb', 'fisherman'); E.x, E.y, E.z = Fantasma('ph1', 2.1), Fantasma('ph2', 1.9), Fantasma('ph3', 1.7)
        E.gente = dict(s=E.s, f=E.f, p=E.p, b=E.b, x=E.x, y=E.y, z=E.z); E.f.boca.data.materials[0] = mc.liso('bocaf', (46, 14, 20), .9); mo = mc.liso('ojera', (92, 52, 104), .9); E.oje = {}
        for k in 'sfpb': E.oje[k] = [placa('oj%s%d' % (k, i), 2.3, 1., mo, E.gente[k].j['cab'], (4 * Q, (c - 4) * Q, 2.45 * Q), .18) for i, c in enumerate((2, 6))]
        a = np.random.default_rng(6); w = a.uniform(0, 6.283, 50); E.pol = fx.Polvo('pol', 50, np.stack([np.cos(w) * .3, np.sin(w) * .3, a.uniform(0, .25, 50)], 1), np.stack([np.cos(w) * a.uniform(1, 4, 50), np.sin(w) * a.uniform(1, 4, 50), a.uniform(.2, 1.6, 50)], 1), .9, 1., (226, 206, 176)); E.pP, E.pt, E.pV = E.pol.P.copy(), E.pol.t.copy(), E.pol.V.copy()
        E.sueltos += [E.pol.s]
        for k in 'sfpb': q = E.gente[k]; q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + (camino(x, y) if z < .5 and x < 100 else 0), giro)
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); E.hoja.rotation_euler = (0, 0, 0); E.ojeras()
        for o in (E.lec, E.cal, E.pan, E.cub, E.pal, E.ban): o.rotation_euler = (0, 0, 0)
        for s in E.gente.values(): s.cad.scale = (1, 1, 1)

    # ---------- ayudas ----------
    def ens(E, o, si):
        for q in [o] + list(o.children_recursive): q.hide_render = not si
    def mano(E, s, n='D'): bpy.context.view_layer.update(); return (s.manoD if n == 'D' else s.manoI).matrix_world.translation.copy()
    def toca(E, s, p, n='D'):
        """Mueve a s (ya en postura) lo justo para que su mano caiga en el punto p."""
        h = E.mano(s, n); s.raiz.location += Vector((p[0] - h.x, p[1] - h.y, 0))
    def abre(E, k): E.hoja.rotation_euler = (0, 0, rad(-96 * k))
    def ojeras(E, k=0., quien='sfpb'):
        for q in 'sfpb':
            for o in E.oje[q]: o.scale = (1, 1, max(.01, k)); o.hide_render = k < .05 or q not in quien
    def nube_de(E, t, c, e=1., v=1.): E.pol.P = E.pP * e + np.array(c); E.pol.t = E.pt * e; E.pol.V = E.pV * v; E.pol.en(E.cam, t)
    def enciende(E, t, k=1., pos=None, fuerza=60):
        """La vela: k de 0 a 1. Pone su luz en b1."""
        if pos is not None: E.vela.location = pos
        E.lla.scale = (max(.001, k) * (1 + .08 * math.sin(t * 23)), max(.001, k), max(.001, k) * (1 + .16 * math.sin(t * 17) + .08 * math.sin(t * 31))); p = E.vela.location; bombilla(E.b1, (p[0] + .12, p[1], p[2] + .55), fuerza * k * llama(t), (255, 176, 92))
    def interroga(E, k, t, p, e=1.):
        """Un signo de interrogacion que sale de una cabeza y mira a la camara."""
        o = E.int[k]; c = E.cam.location; o.location = (p[0], p[1], p[2] + .05 * math.sin(t * 5 + k)); o.rotation_euler = (rad(8 * math.sin(t * 7 + k)), 0, math.atan2(c[1] - p[1], c[0] - p[0])); o.scale = (max(.001, e),) * 3
