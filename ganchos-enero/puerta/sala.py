# Escenario de la puerta que solo se abre con ruido: la sala de la ciudad antigua, el sensor, la redstone, la puerta de hierro, el refugio, Steve y el Warden.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); sys.path += [os.path.join(A_, '..', 'historia-golem')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx
from mc import vacio, material, Mundo
from comun import *

PX, SX, SY = 10, 8.5, -1.5                                      # la puerta esta en x = 10; el sensor, en el suelo a su lado
CIAN = (60, 226, 240)


class Sala(Escenario):
    def construye(E):
        r = random.Random(6); M = Mundo(); E.M = M; mur = lambda: r.choice(('deepslate_tiles',) * 5 + ('cracked_deepslate_tiles', 'deepslate_bricks', 'polished_deepslate')); sue = lambda: r.choice(('deepslate_tiles', 'deepslate_bricks', 'polished_deepslate', 'cracked_deepslate_tiles'))
        manchas = [(r.uniform(-9, 9), r.uniform(-3, 4), r.uniform(1.2, 2.4)) for _ in range(9)]; es = lambda x, y, z: x < 7 and any(math.hypot(x - a, y - b) + abs(z) * .7 + r.uniform(-.4, .4) < c for a, b, c in manchas)
        for x in range(-12, 11):
            for y in range(-5, 6):
                for z in range(-1, 7):
                    borde = y in (-5, 5) or z in (-1, 6) or x in (-12, 10)
                    if not borde or (x == 10 and y == 0 and z in (0, 1)): continue
                    M.pon(x, y, z, 'sculk' if es(x, y, z) else mur() if z >= 0 else sue())
        for y, z in [(-1, 0), (-1, 1), (-1, 2), (0, 2), (1, 0), (1, 1), (1, 2)]: M.pon(10, y, z, 'reinforced_deepslate')
        for x in (-8, -3, 2, 7):                                               # pilares y arcos en las paredes
            for y in (-4, 4):
                for z in range(6): M.pon(x, y, z, 'polished_basalt', axis='y')
            for y in range(-4, 5): M.pon(x, y, 5, 'polished_deepslate')
        for x, y, z in ((9, 3, 0), (9, -4, 0), (-5, 4, 0), (4, -4, 0)): M.pon(x, y, z, 'soul_lantern', hanging='false', waterlogged='false')
        for x, y in ((-5, -3), (0, 3), (5, 3)): M.pon(x, y, 0, 'sculk_catalyst', bloom='false') if y < 0 else M.pon(x, y, 0, 'deepslate_brick_slab', type='bottom', waterlogged='false')
        # el refugio al otro lado: madera, farol, cofre
        for x in range(11, 17):
            for y in range(-3, 4):
                for z in range(-1, 4):
                    if x == 16 or y in (-3, 3) or z in (-1, 3): M.pon(x, y, z, 'spruce_planks' if z != -1 else 'oak_planks')
        M.pon(14, 2, 0, 'chest', facing='west', type='single', waterlogged='false'); M.pon(15, -2, 0, 'barrel', facing='up', open='false'); M.pon(15, -2, 1, 'lantern', hanging='false', waterlogged='false'); M.pon(15, 0, 0, 'red_bed', facing='north', part='foot', occupied='false'); M.pon(15, 1, 0, 'red_bed', facing='north', part='head', occupied='false'); M.pon(13, 0, 2, 'lantern', hanging='true', waterlogged='false')
        E.mundo = M.malla('mundo', lambda x, y, z: z < 5 or x > 10); E.techo = M.malla('techo', lambda x, y, z: z > 4 and x < 11); E.grupos.update(mundo=E.mundo, techo=E.techo); E.puntos += [luz('punto%d' % k, 'POINT', 0, (1, 1, 1), .12) for k in range(4, 10)]
        # puerta, sensor y cable: apagados y encendidos
        E.puer = [bloque('puer' + o, {(10, 0, z): ('iron_door', dict(facing='east', half=h, hinge='left', open=o, powered=o)) for z, h in enumerate(('lower', 'upper'))}) for o in ('false', 'true')]
        E.sens = [bloque('sens' + f, {(8, -2, 0): ('sculk_sensor', dict(sculk_sensor_phase=f, power='0', waterlogged='false'))}) for f in ('inactive', 'active')]
        t = mc.pixeles('block/redstone_dust_line0'); d = mc.pixeles('block/redstone_dust_dot'); E.cable = []
        for k, (rgb, em) in enumerate((((96, 0, 0), .25), ((255, 40, 24), 3.5))):
            m = [material('block/redstone_dust_' + n, rgb, nombre='cable%s%d' % (n, k), emis=em) for n in ('line0', 'dot')]; V, U, I = [], [], []
            for x, y, mi, g in ((9, -2, 1, 0), (9, -2, 0, 1), (9, -1, 0, 0), (9, 0, 1, 0), (9, 0, 0, 0)):
                c = np.array([(0, 0), (0, 1), (1, 1), (1, 0)], float); P = np.array([(x, y + 1, .015), (x, y, .015), (x + 1, y, .015), (x + 1, y + 1, .015)], float); V.append(P); U.append(np.roll(c, g, 0)); I.append(mi)
            o = mc.objeto('cable%d' % k, np.concatenate(V), np.concatenate(U), I, m); o.visible_shadow = False; E.cable.append(o)
        for n, L in (('puer', E.puer), ('sens', E.sens), ('cable', E.cable)):
            for k, o in enumerate(L): E.grupos['%s%d' % (n, k)] = o
        E.s = bichos.Jugador(); E.w = bichos.Warden(); E.v = bichos.tenir(seres.Aldeano('v', None)); E.gente = dict(s=E.s, w=E.w, v=E.v)
        E.bola = vacio('bola'); item('bolam', 'item/snowball', E.bola, .42, (8, 8), 0, .25); E.grupos['bola'] = E.bola; E.mano = [item('manobola%d' % k, 'item/snowball', E.s.manoD, .31, (8, 8), 0, .2) for k in (0, 1)]; [setattr(o, 'rotation_euler', (math.pi / 2, 0, 0)) for o in E.mano]; E.mano[0].location = (0, .08, -.07); E.mano[1].location = (.03, -.12, -.09)
        E.pan = item('pan', 'item/bread', E.s.manoD, .52, (8, 8), 0, .1); E.pan.rotation_euler = (math.pi / 2, 0, 0); E.pan.location = (.04, .10, -.08)
        g = np.random.default_rng(5); E.nieve = fx.Polvo('nieve', 34, g.normal(0, .06, (34, 3)), g.normal(0, 1.8, (34, 3)) + (0, 0, 1.2), .13, .7, (240, 250, 255), 9, 1., .7, ['generic_%d' % q for q in (2, 1, 0)], -1.6); E.migas = fx.Polvo('migas', 20, g.normal(0, .05, (20, 3)), g.normal(0, .7, (20, 3)) + (0, 0, .3), .07, .5, (222, 170, 90), 5, 1., .3, ['generic_0'], -1.8)
        E.almas = fx.Sprites('almas', ['sculk_soul_%d' % q for q in range(11)], 26, (150, 250, 255), 1.8, .8); E.aP = g.uniform((-10, -4, 0), (8, 4, 4), (26, 3)); E.aF = g.uniform(0, 1, 26)
        E.vib = fx.Sprites('vib', ['generic_7'], 16, CIAN, 9.)                  # el ruido que viaja hasta el sensor
        # ondas de ruido en el suelo y el circulo de los ocho bloques: anillos de cuadritos
        def anillo(nom, n, an, em): 
            V, F = [], []
            for k in range(n):
                a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a); h = math.pi / n * .72; q = len(V); V += [((1 + e) * math.cos(a + b), (1 + e) * math.sin(a + b), 0) for e, b in ((0, -h), (an, -h), (an, h), (0, h))]; F.append((q, q + 1, q + 2, q + 3))
            m = bpy.data.meshes.new(nom); m.from_pydata(V, [], F); m.materials.append(mc.liso(nom, CIAN, 1., em, 1., False)); o = bpy.data.objects.new(nom, m); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; E.grupos[nom] = o; return o
        E.onda = [anillo('onda%d' % k, 44, .10, 5.) for k in range(3)]; E.ocho = anillo('ocho', 120, .02, 7.); E.sueltos = [E.almas, E.vib, E.nieve.s, E.migas.s]
        E.b7, E.b8, E.b9 = E.puntos[7], E.puntos[8], E.puntos[9]

    def sala(E, gente=(), ver=(), bolas=0):
        E.base('oscuro', ('mundo', 'techo') + tuple(ver), gente); E.activa(False)
        for k, o in enumerate(E.mano): o.hide_render = k >= bolas or 's' not in gente
        E.pan.hide_render = True; E.pan.scale = (1, 1, 1); E.w.costillas(0); E.w.antenas(0)
    def activa(E, si, puerta=None, cable=None):
        """Estado del mecanismo: sensor, cable y puerta."""
        for L, v in ((E.sens, si), (E.cable, si if cable is None else cable), (E.puer, si if puerta is None else puerta)):
            for k, o in enumerate(L):
                for q in [o] + list(o.children_recursive): q.hide_render = k != int(bool(v))
        bombilla(E.b9, (SX, SY, .75), 26 if si else 5, CIAN)
    def lampa(E, t, k=1., dentro=1.):
        for l, (x, y, z) in zip(E.puntos[:4], ((9.5, 3.5, .45), (9.5, -3.5, .45), (-4.5, 4.5, .45), (4.5, -3.5, .45))): bombilla(l, (x, y, z + .5), 70 * k * llama(t, x), (70, 210, 235))
        bombilla(E.puntos[4], (13.5, .5, 2.05), 210 * dentro * llama(t), (255, 206, 156)); bombilla(E.puntos[5], (15.4, -1.6, 1.7), 60 * dentro * llama(t, 3), (255, 196, 140))
    def ambienta(E, t):
        q = (t * .35 + E.aF) % 1; P = E.aP + np.stack([np.sin(q * 6 + E.aF * 9) * .2, np.cos(q * 5) * .2, q * 1.6], 1); E.almas.pon(E.cam, P, .22 * np.sin(q * math.pi), (q * 11).astype(int))
    def corazon(E, t, bpm=70, en=(0, 0, 2.6)):
        """Late: devuelve el pulso y enciende el pecho."""
        f = (t * bpm / 60) % 1; k = math.exp(-f * 7) + .6 * math.exp(-abs(f - .28) * 16); E.w.late(k); p = Vector((math.cos(E.w.raiz.rotation_euler.z), math.sin(E.w.raiz.rotation_euler.z), 0)) * .75; bombilla(E.b8, E.w.raiz.location + p + Vector((0, 0, 1.55)), 16 + 46 * k, CIAN); return k
    def ondas(E, c, u, n=3, r=3., z=.03):
        """Anillos de ruido que se abren desde c."""
        for k, o in enumerate(E.onda): v = (u - .13 * k) / .75; o.hide_render = not (0 < v < 1 and k < n); o.location = (c[0], c[1], z + .004 * k); o.scale = (max(.01, r * sal(v)),) * 2 + (1,)
    def viaja(E, a, b, k):
        """La vibracion va de a a b (k de 0 a 1) dejando estela."""
        n = E.vib.n; q = k - np.arange(n) * .022; P = np.array(a)[None] + (np.array(b) - np.array(a))[None] * np.clip(q, 0, 1)[:, None]; P[:, 2] += .25 * np.sin(np.clip(q, 0, 1) * math.pi); E.vib.pon(E.cam, P, np.where((q > 0) & (k < 1), .17 * (1 - np.arange(n) / n), 0), np.zeros(n))
