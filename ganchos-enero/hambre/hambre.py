# La aldea donde hay que dar de comer a tu casa: una calle con tu casa al fondo, viva (ojos en las ventanas, dientes en el cimiento, alfombra por lengua), que crece piso a piso, y la casita de tu vecino.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-mentira', 'mentira', 'historia-miedo', 'miedo')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx, aldea
from mc import vacio
from seres import Q, rad
from comun import *
from mentira import Motas, Humo
from miedo import cajas

aldea.CASAS = [('houses/plains_library_1', -36, 5, 1), ('houses/plains_small_house_1', 13, 4, 1), ('houses/plains_small_house_7', 3, -13, 3), ('houses/plains_medium_house_1', -34, -18, 3), ('houses/plains_small_house_3', 14, -12, 3)]
aldea.FAROLAS = [(3, 3), (9, -4), (0, -4)]
CX, VX, VY = -8.5, -7.2, 7.4                                                     # centro de tu casa (en y = 0) y de la casita del vecino
fx.TEX.update({k: ('block/' + k,) * 3 + (None,) for k in ('birch_planks', 'stone_bricks', 'dark_oak_planks', 'hay_block_side')})
def camino(x, y): return -.0625 if x > -6 and -2 <= y < 2 else 0.                 # el camino de tierra es un dieciseisavo mas bajo


class Casa:
    """Casa viva que mira a +x, con el origen en el centro de su suelo. low: cimiento y dientes de abajo; up: paredes, ojos y tejado, que giran por la bisagra del fondo para abrir la boca."""
    def __init__(s, n, w=2, prof=5, pared='oak_planks', poste='oak_log', base='cobblestone', tejado='spruce_stairs', pico='spruce_slab', ojo=1.16, oy=1.22, oz=2.45, alto=3, pisos=(), rgb=(162, 130, 78)):
        s.raiz = vacio(n); s.cu = vacio(n + 'cu', s.raiz, (prof / 2, 0, 0)); s.up = vacio(n + 'up', s.cu, (-prof, 0, 1)); s.alto, s.prof, s.ojo = alto, prof, ojo; R = (prof, -.5, -1)
        borde = lambda x, y: x in (-prof, -1) or abs(y) == w
        bloque(n + 'low', {(x, y, 0): (base, {}) for x in range(-prof, 0) for y in range(-w, w + 1) if borde(x, y) and (x, y) != (-1, 0)}, s.cu, (0, -.5, 0))
        P = {}
        for x in range(-prof, 0):
            for y in range(-w, w + 1):
                for z in range(1, alto + 1):
                    if not borde(x, y) or (x == -1 and y == 0 and z == 1): continue
                    P[(x, y, z)] = (poste, dict(axis='y')) if x in (-prof, -1) and abs(y) == w else ('glass', {}) if x == -(prof + 1) // 2 and z == 2 else (pared, {})
        for x in range(-prof + 1, -1):
            for y in range(-w + 1, w): P[(x, y, alto)] = (pared, {})                # techo de la boca
        P[(-1, 0, 0)] = ('oak_door', dict(facing='west', hinge='left', open='false', powered='false', half='lower')); P[(-1, 0, 1)] = ('oak_door', dict(facing='west', hinge='left', open='false', powered='false', half='upper')); bloque(n + 'par', P, s.up, R)
        ro, bl, ne, ma, te = mc.liso(n + 'ro', (176, 34, 44), .6, .04), mc.liso(n + 'di', (246, 242, 228), .4, .12), mc.liso(n + 'ne', (12, 10, 12), .3), mc.liso(n + 'ma', (62, 42, 24), .8), mc.liso(n + 'te', rgb, .85)
        cajas(n + 'gar', [(-prof / 2, 0, .30, prof - 2, 2 * w - 1, .6), (-.5, 0, .05, 1, 1, .1)], [ro]).parent = s.cu
        yy = [.72 + .52 * k for k in range(int((w - .3) / .52) + 1)]; L = [(-.32, k * y, 1.17, .22, .30, .42) for y in yy for k in (-1, 1)]; L += [(-1.2 - .9 * i, k * (w + .18), 1.13, .30, .22, .34) for i in range(prof - 2) for k in (-1, 1)]; cajas(n + 'dl', L, [bl]).parent = s.cu
        L = [(prof - .32, k * (y + .24), -.17, .22, .28, .42) for y in yy[:-1] for k in (-1, 1)] + [(prof - 1.65 - .9 * i, k * (w + .18), -.13, .28, .22, .34) for i in range(prof - 2) for k in (-1, 1)]; cajas(n + 'du', L, [bl]).parent = s.up
        # ojos
        s.o = []
        for k in (-1, 1):
            e = vacio(n + 'e%d' % k, s.up, (prof, k * oy, oz - 1)); cajas(n + 'm%d' % k, [(.05, 0, 0, .14, ojo + .20, ojo + .20)], [ma]).parent = e; b = cajas(n + 'b%d' % k, [(.11, 0, 0, .08, ojo, ojo)], [mc.liso(n + 'bla', (250, 250, 246), .4, .45)]); b.parent = e
            p = vacio(n + 'p%d' % k, e); cajas(n + 'pn%d' % k, [(.17, 0, 0, .06, .46 * ojo, .54 * ojo)], [ne]).parent = p; cajas(n + 'pb%d' % k, [(.21, .10 * ojo, .13 * ojo, .04, .15 * ojo, .15 * ojo)], [bl]).parent = p
            l = cajas(n + 'l%d' % k, [(0, 0, 0, 1, 1, 1)], [te]); l.parent = e; c = cajas(n + 'c%d' % k, [(.24, 0, 0, .22, ojo * 1.22, .24 * ojo)], [ma]); c.parent = e; s.o.append((k, b, p, l, c))
        # tejado a dos aguas, con el pinon mirando a la calle
        s.tej = vacio(n + 'tej', s.up); T = {}
        for i in range(w + 2):
            for x in range(-prof - 1, 0):
                if i == w + 1: T[(x, 0, i)] = (pico, dict(type='bottom', waterlogged='false')); continue
                T[(x, -(w + 1) + i, i)] = (tejado, dict(facing='north', half='bottom', shape='straight', waterlogged='false')); T[(x, w + 1 - i, i)] = (tejado, dict(facing='south', half='bottom', shape='straight', waterlogged='false'))
            for x in (-prof, -1): T.update({(x, y, i): (pared, {}) for y in range(-w + i, w - i + 1)})
        T.update({(-prof + 1, w - 1, z): ('bricks', {}) for z in range(2, w + 2)}); bloque(n + 'teja', T, s.tej, (prof, -.5, 0)); s.chi = (-prof + 1.5 + prof, w - 1, w + 2.2)
        # pisos que crecen: (alto, medio ancho, pared, poste, desvio en y, giro)
        s.ps = []; lu = mc.liso(n + 'lu', (255, 206, 120), .5, 2.2)
        for i, (h, a, pa, po, dy, gi) in enumerate(pisos):
            v = vacio(n + 'ps%d' % i, s.up); D = {(x, y, z): (po, dict(axis='y')) if x in (-prof, -1) and abs(y) == a else (pa, {}) for x in range(-prof, 0) for y in range(-a, a + 1) for z in range(h) if x in (-prof, -1) or abs(y) == a}; bloque(n + 'pi%d' % i, D, v, (prof / 2, -.5, 0))
            cajas(n + 'pv%d' % i, [(prof / 2 + .03, q, h / 2 + .1, .10, .62, .86) for q in ((-1, 1) if a > 1 else (0,))], [lu]).parent = v; cajas(n + 'pm%d' % i, [(prof / 2 + .02, q, h / 2 + .1, .08, .84, 1.08) for q in ((-1, 1) if a > 1 else (0,))] + [(0, 0, .06, prof + .3, 2 * a + 1.3, .14)], [ma]).parent = v; s.ps.append((v, h, dy, gi))
        s.len = [cajas(n + 'len%d' % k, [(0, 0, 0, .34, .92, .10), (0, .42, .012, .34, .10, .10), (0, -.42, .012, .34, .10, .10)], [ro, mc.liso(n + 'fl', (236, 186, 70), .6, .05)], [0, 1, 1]) for k in range(16)]; [setattr(o, 'parent', s.cu) for o in s.len]; s.pon()
    def pon(s, x=0, y=0, z=0, g=0, e=1., abre=0, q=1., cae=0, lado=0, K=()):
        """abre: grados de boca; q: estirada o aplastada; cae: grados que se echa hacia delante; K: cuanto ha crecido cada piso."""
        s.raiz.location = (x, y, z - e * (max(0, -math.sin(rad(cae))) * (s.prof / 2 + .1) + abs(math.sin(rad(lado))) * 2.6)); s.raiz.rotation_euler = (rad(lado), rad(cae), rad(g)); s.raiz.scale = (e,) * 3; s.cu.scale = (1 + (1 - q) * .45, 1 + (1 - q) * .45, q); s.up.rotation_euler = (0, -rad(abre), 0); zz = s.alto
        for i, (v, h, dy, gi) in enumerate(s.ps):
            k = K[i] if i < len(K) else 0; v.location = (s.prof / 2, dy, zz); a = .55 + .45 * min(1, k); v.scale = (a, a, max(.001, k)); v.rotation_euler = (0, 0, rad(gi)); zz += h * k
        s.tej.location = (0, s.ps[min(len(K), len(s.ps)) - 1][2] * .6 * min(1, K[-1]) if K and s.ps else 0, zz)
    def cara(s, mira=(0, 0), parp=0., enfado=0., susto=0., feliz=0.):
        j = s.ojo
        for k, b, p, l, c in s.o:
            m = 1 + .20 * susto; b.scale = (1, m, m); p.location = (0, mira[0] * .24 * j, mira[1] * .20 * j); p.scale = (1, 1 - .45 * susto, 1 - .45 * susto); h = max(.02, parp) * j * m; l.scale = (.12, j * m + .02, h); l.location = (.20, 0, j * m / 2 - h / 2 + .01); l.hide_render = parp < .03 or b.hide_render
            c.location = (0, 0, j * (.5 * m + .16 + .10 * feliz - .10 * enfado) - parp * .16 * j); c.rotation_euler = (k * rad(24 * enfado - 20 * max(susto, feliz * .5)), 0, 0)
    def lengua(s, punta=None, k=1., curva=.6):
        """De la garganta a la punta (en coordenadas de la casa, desde la fachada). None: guardada."""
        if punta is None: [setattr(o, 'location', (0, 0, -300)) for o in s.len]; return
        a = Vector((-1.7, 0, .72)); c = a.lerp(Vector(punta), k); m = (a + c) / 2 + Vector((0, 0, curva * k)); B = lambda u: a * (1 - u) ** 2 + m * 2 * u * (1 - u) + c * u * u; n = len(s.len)
        for i, o in enumerate(s.len): u = (i + .5) / n; d = B(min(1, u + .03)) - B(max(0, u - .03)); o.location = B(u); o.rotation_euler = d.to_track_quat('X', 'Z').to_euler(); L = (c - a).length / n; o.scale = (max(.2, L * 1.5 / .34), 1 - .35 * u ** 3, 1)
    def punto(s, p, de='cu'): bpy.context.view_layer.update(); return (s.cu if de == 'cu' else s.up if de == 'up' else s.tej).matrix_world @ Vector(p)


COMIDA = ('bread', 'apple', 'carrot', 'cake', 'cooked_beef', 'melon_slice', 'pumpkin_pie', 'cookie', 'baked_potato', 'cooked_cod', 'beetroot', 'cooked_chicken', 'golden_carrot', 'honey_bottle')


class Hambre(Escenario):
    def construye(E):
        M = aldea.aldea(arboles=170)
        for x in range(-20, 2):
            for y in range(-13, 15):
                if x > -6 and -2 <= y < 2: continue
                for z in range(0, 12): M.quita(x, y, z)
                M.pon(x, y, -1, 'grass_block', snowy='false')
        for x in range(-6, 13): [M.quita(x, y, z) for y in range(-7, 7) for z in (0, 1) if M.b.get((x, y, z), ('',))[0] in ('short_grass', 'poppy', 'dandelion', 'cornflower', 'oxeye_daisy')]       # nada delante de la camara
        for x in range(-6, -2): [M.pon(x, y, -1, 'dirt_path') for y in range(6, 9)]
        r = random.Random(4)
        for _ in range(70):
            x, y = r.randint(-20, -4), r.randint(-13, 14)
            if x > -9 or abs(y) < 5 or 3 < y < 12: continue
            M.pon(x, y, 0, r.choice(('short_grass',) * 5 + ('poppy', 'dandelion', 'cornflower')))
        E.mundo = M.malla('mundo'); E.grupos.update(mundo=E.mundo)
        E.ca = Casa('ca', pisos=((2, 2, 'spruce_planks', 'spruce_log', .15, 3), (2, 2, 'bricks', 'oak_log', -.30, -4), (3, 1, 'birch_planks', 'birch_log', .35, 5), (2, 2, 'stone_bricks', 'dark_oak_log', -.10, -5))); E.ve = Casa('ve', 1, 3, 'birch_planks', 'birch_log', 'stone_bricks', 'dark_oak_stairs', 'dark_oak_slab', .80, .80, 2.75, 3, (), (196, 178, 122)); E.grupos.update(casa=E.ca.raiz, casita=E.ve.raiz)
        E.com = []
        for c in COMIDA: v = vacio('co_' + c); item('it_' + c, 'item/' + c, v, .85, (8, 8), 0); E.com.append(v)
        E.comida = vacio('comida'); [setattr(v, 'parent', E.comida) for v in E.com]; E.grupos['comida'] = E.comida; E.pan = vacio('pan'); item('itpan', 'item/bread', E.pan, .80, (8, 8), 0); E.grupos['pan'] = E.pan; E.zan = vacio('zan'); item('itzan', 'item/carrot', E.zan, .55, (8, 8), 0); E.grupos['zanahoria'] = E.zan; E.esm = vacio('esm'); item('itesm', 'item/emerald', E.esm, .50, (8, 8), 0, emis=.5); E.grupos['esmeralda'] = E.esm
        ma, cl = mc.liso('tabla', (178, 138, 84), .85), mc.liso('tabla2', (112, 78, 44), .9); E.car = vacio('cartel'); cajas('cartelm', [(0, 0, .55, .12, .14, 1.5), (.05, 0, 1.45, .10, 1.86, .74), (.05, 0, 1.83, .13, 1.94, .08), (.05, 0, 1.07, .13, 1.94, .08), (.05, .95, 1.45, .13, .08, .84), (.05, -.95, 1.45, .13, .08, .84)], [ma, cl], [1, 0, 1, 1, 1, 1]).parent = E.car; o = letras('venta', 'FOR SALE', .039, (44, 22, 12), E.car); o.location = (.11, 0, 1.45); E.grupos['cartel'] = E.car
        E.bar = vacio('barril'); bloque('barrilm', {(0, 0, 0): ('barrel', dict(facing='up', open='true'))}, E.bar, (-.5, -.5, -.5)); E.grupos['barril'] = E.bar; E.tro = vacio('trozo'); T = {(x, y, z): ('birch_planks', {}) for x in range(2) for y in range(2) for z in range(1)}; bloque('trozom', T, E.tro, (-1, -1, 0)); cajas('trozov', [(0, 0, 1.15, 2.3, 2.3, .34), (0, 0, 1.45, 1.6, 1.6, .34), (0, 0, 1.75, .9, .9, .34)], [mc.liso('tejv', (70, 46, 26), .9)]).parent = E.tro; E.grupos['trozo'] = E.tro
        a = np.random.default_rng(6); w = a.uniform(0, 6.283, 60); E.pP = np.stack([np.cos(w) * .3, np.sin(w) * .3, a.uniform(0, .1, 60)], 1); E.pol = fx.Polvo('pol', 60, E.pP, np.stack([np.cos(w) * a.uniform(1, 6, 60), np.sin(w) * a.uniform(1, 6, 60), a.uniform(.1, 1.1, 60)], 1), 1.0, 1.1, (226, 206, 176)); E.pt = E.pol.t.copy()
        E.eru = fx.Polvo('eructo', 60, np.stack([a.uniform(-.2, .2, 60), a.uniform(-.9, .9, 60), a.uniform(-.3, .3, 60)], 1), np.stack([a.uniform(5, 13, 60), a.uniform(-2.2, 2.2, 60), a.uniform(-.6, 1.8, 60)], 1), 1.0, 1.0, (172, 214, 122), 5); E.eP = E.eru.P.copy()
        n = 44; w = a.uniform(0, 6.283, n); E.ast = fx.Estallido('astillas', ['birch_planks'] * 26 + ['stone_bricks'] * 10 + ['dark_oak_planks'] * 8, np.stack([a.uniform(-1, 1, n), a.uniform(-1, 1, n), a.uniform(.4, 2.6, n)], 1), np.stack([np.cos(w) * a.uniform(1, 6, n), np.sin(w) * a.uniform(1, 6, n), a.uniform(2, 8, n)], 1), a.uniform(.12, .34, n), 4, suelo=0.)
        n = 24; w = a.uniform(0, 6.283, n); E.mig = fx.Estallido('migas', ['hay_block_side'] * n, np.stack([a.uniform(-.1, .1, n), a.uniform(-.1, .1, n), a.uniform(-.1, .1, n)], 1), np.stack([np.cos(w) * a.uniform(.5, 2.6, n), np.sin(w) * a.uniform(.5, 2.6, n), a.uniform(.5, 3, n)], 1), a.uniform(.05, .11, n), 5, suelo=None, vida=.9)
        E.bab = Motas('baba', 6, mc.liso('baba', (190, 226, 246), .15, .15)); E.hu = Humo('hu', 60, (236, 234, 230), .8, 2.2, 5)
        al = lambda n, of, **k: seres.Aldeano(n, of, **k); E.s = bichos.Jugador(); E.n = al('nuevo', 'farmer'); E.v = al('vecino', 'mason', sombrero=False); E.b = al('vb', 'fisherman'); E.c = bichos.Cerdo('cerdo'); E.gente = dict(s=E.s, n=E.n, v=E.v, b=E.b, c=E.c)
        for q in E.gente.values(): q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + (camino(x, y) if z < 2 else 0), giro)
        E.sueltos += [E.pol.s, E.eru.s, E.ast.c, E.mig.c, E.bab, E.hu]

    def mano(E, s, n='D'): bpy.context.view_layer.update(); return (s.manoD if n == 'D' else s.manoI).matrix_world.translation.copy()
    def nube_de(E, t, c, e=1.): E.pol.P = E.pP * (max(1, 4 * e), max(1, 4 * e), 1) + np.array(c); E.pol.t = E.pt * e; E.pol.en(E.cam, t)
    def eructa(E, t, c): E.eru.P = E.eP + np.array(c); E.eru.en(E.cam, t)
    def babea(E, t, L):
        """Gotas que se estiran y caen desde los puntos L."""
        P, T = [], []
        for k in range(6): p = L[k % len(L)]; f = (t * .9 + k * .37) % 1; z = p[2] - max(0, f - .5) ** 2 * 9; P.append((p[0], p[1], z)); T.append((.07, .07, .10 + .30 * min(f, .5) * 2) if z > .05 else (0, 0, 0))
        E.bab.pon(P, T)
