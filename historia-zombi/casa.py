# Escenario de la historia del zombi del cumpleanos: la casa, la puerta con las marcas, la tarta, el cofre y el bosque.
import sys, os; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'historia-golem'))
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, mundo, efectos as fx
from mc import vacio, lin, material, Mundo
from seres import Q, rad
from comun import *

alto = lambda a: .42 + .125 * (a - 1)          # lo que mide el nino a cada edad, en bloques
escala = lambda a: alto(a) / 2.28


def marca(nombre, px, rgb, padre, x):
    """Marca en la madera hecha de pixeles sueltos (y, z) con un poco de relieve; brilla segun el color del objeto."""
    if nombre[0] not in MM: MM[nombre[0]] = brilla(mc.liso('marca' + nombre[0], rgb, .8))
    V, F = [], []; g = .012 if x > 0 else -.012
    for y, z in px:
        k = len(V); V += [(x + a, (y + b) * Q, (z + c) * Q) for a in (0, g) for b in (0, 1) for c in (0, 1)]; F += [(k + 4, k + 6, k + 7, k + 5), (k, k + 1, k + 3, k + 2), (k, k + 4, k + 5, k + 1), (k + 2, k + 3, k + 7, k + 6), (k, k + 2, k + 6, k + 4), (k + 1, k + 5, k + 7, k + 3)]
    me = bpy.data.meshes.new(nombre); me.from_pydata(V, [], F); me.materials.append(MM[nombre[0]]); o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); o.parent = padre; o.color = (0, 0, 0, 1); return o
MM = {}


class Casa(Escenario):
    def construye(E):
        rnd = random.Random(7); M = Mundo(); P = lambda *a, **k: M.pon(*a, **k)
        # casa: por dentro x de -7 a -2, y de -3 a 3; la puerta esta en y = 0 y su cara de fuera en x = 0
        M.caja(-8, -4, -1, 0, 5, 0, 'oak_planks'); M.caja(-7, -3, 4, -1, 4, 5, 'spruce_planks')
        for x in range(-8, 0):
            for y in range(-4, 5):
                if x not in (-8, -1) and y not in (-4, 4): continue
                esq = x in (-8, -1) and y in (-4, 4)
                for z in range(4):
                    if x == -1 and y == 0 and z < 2: continue
                    if esq: P(x, y, z, 'oak_log', axis='y')
                    elif z in (1, 2) and ((x == -1 and y in (-2, 2)) or (x == -8 and y in (-1, 1)) or (y in (-4, 4) and x in (-5, -4))): P(x, y, z, 'glass')
                    else: P(x, y, z, 'cobblestone' if z == 0 else 'oak_planks')
        for i in range(5):
            for y in range(-5, 6):
                z = 3 + i; P(-i, y, z, 'dark_oak_stairs', facing='west', half='bottom', shape='straight', waterlogged='false'); P(-9 + i, y, z, 'dark_oak_stairs', facing='east', half='bottom', shape='straight', waterlogged='false')
                if y in (-4, 4) and i: [P(x, y, z, 'oak_planks') for x in range(-8 + i, 0 - i)]
        for x, y in ((0, -2), (0, 2)): P(x, y, 2, 'wall_torch', facing='east')
        # muebles
        P(-7, 3, 0, 'red_bed', facing='west', part='head', occupied='false'); P(-6, 3, 0, 'red_bed', facing='west', part='foot', occupied='false'); P(-7, -3, 0, 'bookshelf'); P(-7, -3, 1, 'bookshelf'); P(-6, -3, 0, 'bookshelf'); P(-6, -3, 1, 'potted_poppy'); P(-7, 1, 0, 'barrel', facing='up', open='false'); P(-7, 1, 1, 'potted_dandelion')
        P(-4, 0, 3, 'lantern', hanging='true', waterlogged='false'); P(-2, 3, 0, 'potted_azalea_bush')
        for x in range(-5, -2):
            for y in range(-1, 2): P(x, y, 0, 'red_carpet')
        # fuera: camino al bosque, vallas y vecinos
        cam = lambda x: round(2.2 * math.sin(x * .16) * min(1, x / 8))
        for x in range(0, 22):
            for y in (0, 1) if x < 3 else (-1, 0, 1): P(x, y + cam(x), -1, 'dirt_path'); P(x, y + cam(x), -2, 'dirt')
        for y in list(range(-7, -2)) + list(range(4, 9)): P(6, y, 0, 'oak_fence', **valla(north=str(y not in (-3, 8)).lower(), south=str(y not in (-7, 4)).lower()))
        for y in (-3, 4): P(6, y, 1, 'lantern', hanging='false', waterlogged='false')
        casa_de(M, 'plains_small_house_3', -6, 15); casa_de(M, 'plains_small_house_1', -5, -23)
        dentro = lambda x, y: -10 <= x <= 1 and -6 <= y <= 6
        prado(M, rnd, lambda x, y: None if -8 <= x < 0 and -4 <= y < 5 else False if dentro(x, y) or x < 12 and abs(y) < 11 or (0 <= x < 22 and abs(y - cam(x)) < 2) or -12 < x < 8 and abs(y) < 26 else True, 44, 330, 1500, 26)
        for x in range(0, 24):
            for y in range(-4, 5): 
                if M.b.get((x, y, -1), ('',))[0] == 'dirt_path': M.quita(x, y, 0)
        E.mundo = M.malla('mundo'); E.grupos['mundo'] = E.mundo
        # la puerta gira sobre su bisagra (0, 0); g grados hacia fuera
        E.puerta = vacio('puerta'); p = dict(facing='west', hinge='right', open='false', powered='false'); bloque('hoja', {(-1, 0, 0): ('oak_door', dict(half='lower', **p)), (-1, 0, 1): ('oak_door', dict(half='upper', **p))}, E.puerta); E.grupos['puerta'] = E.puerta
        r = random.Random(4); E.marcas = {}
        for a in (1, 2, 3, 8): z = alto(a) * 16; E.marcas[a] = marca('d%d' % a, [(7 + i, z) for i in range(6)] + [(13.4 - 1.5 * i, z + 1.15) for i in range(a if a < 4 else 0)], (34, 28, 26), E.puerta, -3 * Q)
        for a in (4, 5, 6, 7): z = alto(a) * 16; j = r.choice((3, 4)); E.marcas[a] = marca('f%d' % a, [(j + i, z + (.35 if i % 4 == 1 else -.3 if i % 5 == 3 else 0)) for i in range(9)] + [(j - .9, z + .6), (j + 8.8, z - .7)], (232, 196, 138), E.puerta, 0)
        # tarta con su vela, encendida y apagada, sobre una mesa
        E.mesa = vacio('mesa'); bloque('mesam', {(0, 0, 0): ('crafting_table', {})}, E.mesa, (-.5, -.5, 0)); E.tarta = vacio('tarta', E.mesa, (0, 0, 1)); E.vela = bloque('t1', {(0, 0, 0): ('candle_cake', dict(lit='true'))}, E.tarta, (-.5, -.5, 0)); E.apagada = bloque('t0', {(0, 0, 0): ('candle_cake', dict(lit='false'))}, E.tarta, (-.5, -.5, 0)); E.grupos['mesa'] = E.mesa
        ll = material('block/campfire_fire', nombre='llama', emis=6); E.fuego = mc.objeto('llamita', np.array([(0, -.09, .22), (0, -.09, 0), (0, .09, 0), (0, .09, .22), (-.09, 0, .22), (-.09, 0, 0), (.09, 0, 0), (.09, 0, .22)], float), np.array([(.2, .1), (.2, 1 / 1), (.8, 1 / 1), (.8, .1)] * 2, float) * (1, 1), [0, 0], [ll], E.tarta); E.fuego.location = (0, 0, .93)
        # cofre con tapa que se abre; mira hacia +x
        E.cofre = vacio('cofre'); m = material('entity/chest/normal'); E.tapa = vacio('tapa', E.cofre, (-7 * Q, 0, 9 * Q)); E.grupos['cofre'] = E.cofre
        for u, v, w, h, d, px, py, pz, q in ((0, 19, 14, 10, 14, -7, 0, -7, 0), (0, 0, 14, 5, 14, -7, 9, -7, 1), (0, 0, 2, 4, 1, -1, 7, -8, 1)):
            a, b = mc.caja_mob(u, v, px, -py - h, pz, w, h, d, 64, 64)
            if q: a = a - np.array((-7 * Q, 0, 9 * Q))
            else: a, b = np.delete(a.reshape(-1, 4, 3), 1, 0).reshape(-1, 3), np.delete(b.reshape(-1, 4, 2), 1, 0).reshape(-1, 2)       # sin la cara de arriba, para que quepa alguien dentro
            mc.objeto('cofrep', a, b, [0] * (len(a) // 4), [m], E.tapa if q else E.cofre)
        # gente
        E.z = seres.Aldeano('zombi', 'farmer', zombi=True); E.n = seres.Aldeano('nino', 'nitwit', cabeza=1.25); E.p = seres.Aldeano('papa', 'farmer'); E.gente = dict(z=E.z, n=E.n, p=E.p)
        E.manzana = vacio('manzana'); item('manzanam', 'item/golden_apple', E.manzana, .75, (8, 8), 0, .35); E.grupos['manzana'] = E.manzana
        # particulas: astillas al aranar, humo de la vela, remolino de la cura, ojos en el bosque, velo de luz
        g = np.random.default_rng(5); n = 34
        E.astillas = fx.Estallido('astillas', ['oak_planks'] * n, np.zeros((n, 3)), np.stack([g.uniform(.5, 2.2, n), g.uniform(-1.4, .6, n), g.uniform(-.4, 1.9, n)], 1), g.uniform(.03, .075, n), 5, 9., True, 0, 9., 1.1)
        E.humo = fx.Polvo('humo', 14, np.zeros((14, 3)), np.stack([g.normal(0, .12, 14), g.normal(0, .12, 14), g.uniform(.2, .6, 14)], 1), .22, 1.3, (190, 190, 196), 6, .55, 0, None, .35)
        E.cura = fx.Sprites('cura', ['effect_%d' % k for k in range(8)], 90, (255, 74, 54), 1.6); E.bien = fx.Sprites('bien', ['effect_%d' % k for k in range(8)], 70, (255, 214, 90), 2.2); E.curag = g.uniform(0, 1, (90, 4))
        E.ojos = [mc.objeto('ojos%d' % k, np.array([(0, a * s, b) for a in (-.16, .16) for s, b in ((1, .05), (1, -.05), (.45, -.05), (.45, .05))], float), np.zeros((8, 2)), [0, 0], [mc.liso('ojosm%d' % k, (255, 30, 24), .5, 5.)]) for k in range(4)]
        for k, (x, y, z) in enumerate(((19.5, 3.2, 1.65), (21, -4.4, 1.7), (17.6, 6.2, 1.6), (22.5, .6, 1.72))): E.ojos[k].location = (x, y, z); E.ojos[k].rotation_euler.z = math.pi; E.grupos['ojos%d' % k] = E.ojos[k]
        E.sueltos = [E.astillas.c, E.humo.s, E.cura, E.bien]

    # ---------- acciones ----------
    def abre(E, g): E.puerta.rotation_euler = (0, 0, -rad(g))
    def luce(E, d=None, hasta=9):
        """Enciende las marcas: {edad: brillo}. hasta: ultima edad que ya esta marcada."""
        for a, o in E.marcas.items(): o.hide_render = a > hasta; o.color = ((d or {}).get(a, 0), 0, 0, 1); o.scale = (1, 1, 1)
    def edad(E, a): E.n.raiz.scale = (escala(a),) * 3
    def mesa_en(E, x, y, t, lit=True, fuerza=24):
        E.mesa.location = (x, y, 0); E.vela.hide_render = not lit; E.apagada.hide_render = lit; E.fuego.hide_render = True
        if lit: E.b2.location = (x, y, 2.02); E.b2.data.energy = fuerza * llama(t); E.b2.data.color = lin((255, 176, 92))
    def dentro(E, t, k=1.): bombilla(E.b1, (-3.5, .5, 2.95), 95 * k, (255, 184, 110))
    def fuera(E, k=1.):
        """Antorchas a los lados de la puerta."""
        bombilla(E.b3, (.35, -1.5, 2.55), 42 * k); bombilla(E.b4, (.35, 2.5, 2.55), 42 * k)
