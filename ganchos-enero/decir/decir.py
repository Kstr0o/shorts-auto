# La aldea donde todo lo que dices se cumple: una calle, una mesa puesta, gatos que caen del cielo, un caballo y un dragon.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-mentira', 'mentira', 'historia-miedo', 'miedo', 'historia-sillas', 'sillas')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx, aldea
from mc import vacio
from seres import Q, rad, placa
from comun import *
from mentira import Motas, Humo
from miedo import cajas, camino
from sillas import tabla
from fieras import Gato, Caballo, Dragon

aldea.CASAS = [('houses/plains_library_1', -30, 5, 1), ('houses/plains_small_house_1', 11, 5, 1), ('houses/plains_small_house_8', -16, 5, 1), ('houses/plains_small_house_7', -4, -13, 3), ('houses/plains_medium_house_1', -22, -20, 3), ('houses/plains_small_house_3', 7, -13, 3)]
aldea.FAROLAS = [(-4, 3), (8, -4), (-15, -4), (13, 3)]
PIELES = ('red', 'tabby', 'white', 'siamese', 'calico', 'all_black', 'red', 'tabby', 'siamese', 'white', 'calico', 'red', 'all_black', 'tabby')
IRIS = ((96, 190, 70), (236, 190, 50), (80, 170, 230), (80, 170, 230), (96, 190, 70), (236, 190, 50)) * 3
LINEAS = ("LET'S", 'START', 'OVER')


class Decir(Escenario):
    def construye(E):
        M = aldea.aldea(arboles=170)
        for x in range(-12, 13):
            for y in range(-9, 9):
                if M.b.get((x, y, 0), ('',))[0] in ('short_grass', 'poppy', 'dandelion', 'cornflower', 'oxeye_daisy'): M.quita(x, y, 0)
        E.mundo = M.malla('mundo'); E.grupos['mundo'] = E.mundo; a = np.random.default_rng(8); ma = [mc.material('block/oak_planks'), mc.material('block/spruce_planks')]
        E.mesa = vacio('mesa'); o = tabla('mesam', [(0, 0, .94, 1.7, 2.1, .12, 0)] + [(x, y, .44, .16, .16, .88, 1) for x in (-.7, .7) for y in (-.88, .88)], ma); o.parent = E.mesa; E.grupos['mesa'] = E.mesa
        bl, gr = mc.liso('loza', (244, 244, 240), .3, .06), mc.liso('loza2', (120, 170, 214), .4, .04); L = [(0, 0, .012, .52, .52, .024), (0, 0, .030, .38, .38, .02)] + [(.28 * c, .28 * e, .035, .10 if c else .46, .10 if e else .46, .05) for c, e in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        N = []; rn = random.Random(5)                                            # nubes sueltas de bloques en vez de la capa del juego, que tapa el azul
        for k in range(70): w, R = rn.uniform(0, 6.283), rn.uniform(46, 420); x, y, z = R * math.cos(w), R * math.sin(w), rn.uniform(50, 105); N += [(x + 9 * rn.randint(-2, 2), y + 9 * rn.randint(-2, 2), z + 1.5 * rn.randint(0, 1), 9 * rn.randint(1, 3), 9 * rn.randint(1, 3), 3) for _ in range(4)]
        E.nubes.hide_render = True; E.grupos['nubes'] = cajas('nubis', N, [mc.liso('nubi', (250, 252, 255), .95, .0)], [0] * len(N)); E.grupos['nubes'].visible_shadow = E.grupos['nubes'].visible_diffuse = False
        E.plato = cajas('plato', L, [bl, gr], [0, 1, 0, 0, 0, 0]); E.grupos['plato'] = E.plato; E.troz = Motas('trozos', 26, bl); E.tr = a.uniform(-1, 1, (26, 6))
        # cartel: tabla con marco y palo; el origen es la mano que coge el palo
        E.car = vacio('cartel'); o = tabla('cartelm', [(0, 0, .52, .10, 1.04, .80, 0), (0, 0, -.18, .10, .11, .66, 1)], ma); o.parent = E.car; ti = mc.liso('fondo', (232, 214, 170), .9, .10); placa('cartelf', 15.4, 11.4, ti, E.car, (.05, 0, .52), .12); E.grupos['cartel'] = E.car
        E.let = [letras('linea%d' % k, l, .030, (34, 22, 16), E.car) for k, l in enumerate(LINEAS)]
        for k, o in enumerate(E.let): o.location = (.062, 0, .77 - .245 * k)
        E.plu = vacio('pluma'); item('plumam', 'item/feather', E.plu, .5, (3, 3), 45); E.grupos['pluma'] = E.plu
        E.s = bichos.Jugador(); al = lambda n, of, **k: seres.Aldeano(n, of, **k); E.p = al('panadero', 'butcher'); E.v = al('bocazas', 'farmer'); E.b, E.c, E.h = al('vb', 'fisherman'), al('vc', 'librarian'), al('vh', 'mason', sombrero=False); E.n = al('nino', None, esc=.60, cabeza=1.18)
        E.k = Caballo(esc=.92); E.d = Dragon(esc=.80); E.w = bichos.Perro(); E.ga = [Gato('gato%d' % k, p, IRIS[k]) for k, p in enumerate(PIELES)]
        E.gente = dict(s=E.s, p=E.p, v=E.v, b=E.b, c=E.c, h=E.h, n=E.n, k=E.k, d=E.d, w=E.w, **{'g%d' % k: g for k, g in enumerate(E.ga)})
        # cremallera: tira, dientes que encajan y el tirador, pegados a la boca
        cab = E.s.j['cab']; E.cre = vacio('cremallera', cab, (4 * Q, 0, 1.45 * Q)); me_, os_, do = mc.liso('metal', (206, 210, 218), .25, .12), mc.liso('tira', (34, 36, 48), .8), mc.liso('tirador', (250, 196, 60), .3, .35)
        E.tir = placa('tira', 7.4, 2.5, os_, E.cre, (0, 0, 0), .35); E.dien = [placa('diente%d' % k, .42, .85, me_, E.cre, (.3 * Q, 0, 0), .45) for k in range(15)]; E.cor = vacio('corredera', E.cre); placa('cor1', 1.3, 1.9, do, E.cor, (.4 * Q, 0, 0), .8); E.col = vacio('colgante', E.cor, (1.1 * Q, 0, -.5 * Q)); placa('cor2', .8, 2.6, do, E.col, (0, 0, -1.2 * Q), .4); E.grupos['cremallera'] = E.cre
        # polvo, humo, fuego, tierra
        w = a.uniform(0, 6.283, 60); E.pol = fx.Polvo('pol', 60, np.stack([np.cos(w) * .3, np.sin(w) * .3, a.uniform(0, .3, 60)], 1), np.stack([np.cos(w) * a.uniform(1, 5, 60), np.sin(w) * a.uniform(1, 5, 60), a.uniform(.2, 2., 60)], 1), 1.1, 1.0, (238, 234, 228)); E.pP, E.pt, E.pV = E.pol.P.copy(), E.pol.t.copy(), E.pol.V.copy()
        E.fue = fx.Sprites('fuego', ['flame'] * 3, 90); E.fr = a.uniform(-1, 1, (90, 5)); E.hu = Humo('hu', 40, (70, 62, 76), .8, 1.2, 5)
        for m, c, e in zip(E.fue.o.data.materials, ((255, 118, 8), (255, 180, 20), (255, 228, 90)), (1.0, 1.6, 3.0)):     # rojo fuera, naranja, amarillo en la boca
            for n in m.node_tree.nodes:
                if n.type == 'VECT_MATH': n.inputs[1].default_value = lin(c)
                if n.type == 'BSDF_PRINCIPLED':      # solo luz propia: con el sol y la bombilla encima salia salmon
                    n.inputs['Emission Strength'].default_value = e; [m.node_tree.links.remove(l) for l in list(n.inputs['Base Color'].links)]; n.inputs['Base Color'].default_value = (0, 0, 0, 1)
        E.tie = fx.Estallido('tierra', ['dirt'] * 26, a.uniform(-.2, .2, (26, 3)), np.stack([a.uniform(-1.8, 1.8, 26), a.uniform(-1.8, 1.8, 26), a.uniform(1.5, 4.5, 26)], 1), a.uniform(.06, .17, 26), 4, 12., True, -.02)
        E.gota = Motas('gota', 22, mc.liso('sudor', (150, 200, 250), .1, .4)); E.gr = a.uniform(0, 1, (22, 4)); E.sueltos += [E.troz, E.pol.s, E.fue, E.hu, E.tie.c, E.gota]
        for q in E.gente.values(): q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + (camino(x, y) if z < .5 else 0), giro)

    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); E.mesa.scale = (1, 1, 1)
        if 'cremallera' not in ver: E.ens(E.cre, False)

    # ---------- ayudas ----------
    def ens(E, o, si):
        for q in [o] + list(o.children_recursive): q.hide_render = not si
    def mano(E, s, n='D'): bpy.context.view_layer.update(); return (s.manoD if n == 'D' else s.manoI).matrix_world.translation.copy()
    def cae(E, i, t, x, y, tl, g, h=0., va=0., v=7.5):
        """El gato i cae sobre (x, y, h) en el segundo tl, se aplasta, rebota y, si va > 0, se marcha andando."""
        q = E.ga[i]; u = t - tl
        if u < 0: q.en(x, y, h - u * v, g); q.pose(abre=1, f=t * 15 + i * 2, k=0, giro=(34 * math.sin(t * 5 + i), 26 * math.sin(t * 4 + 2 * i), 0), cab=(-10, 20 * math.sin(t * 6 + i))); return
        w = max(0, u - .45); r = 1.5 * u - 5.2 * u * u; q.en(x + va * w * math.cos(rad(g)), y + va * w * math.sin(rad(g)), h + max(0, r), g); q.pose(aplasta=.85 * math.exp(-u * 13), abre=.35 * math.exp(-u * 9), f=w * 13, k=min(1., w * 5) * (va > 0), cab=(6 * math.sin(t * 3 + i), 24 * math.sin(t * 2.2 + i)), cola=(-20 + 14 * math.sin(t * 4 + i), -40))
    def nube_de(E, t, c, e=1., v=1., rgb=None): E.pol.P = E.pP * e + np.array(c); E.pol.t = E.pt * e; E.pol.V = E.pV * v; E.pol.en(E.cam, t)
    def cremallera(E, k, tira=0.):
        """k: cuanto se ha cerrado, de 0 a 1. tira: grados que se levanta el colgante."""
        E.ens(E.cre, k > .001); y = me(3.5, -3.5, k) * Q; E.tir.scale = (1, max(.02, k), 1); E.tir.location.y = (3.7 * Q + y - .2 * Q) / 2; E.cor.location = (0, y, 0); E.col.rotation_euler = (0, -rad(12 + tira), 0)
        for i, o in enumerate(E.dien): z = (3.3 - 6.6 * i / 14) * Q; o.location = (.3 * Q, z, (.22 if i % 2 else -.22) * Q); o.hide_render = z < y + .3 * Q or k <= .001
    def escribe(E, n):
        """n: lineas escritas (con decimales, la que va a medias se ve entera desde .5)."""
        for k, o in enumerate(E.let): o.hide_render = n < k + .5
    def rompe(E, t, c):
        r = E.tr; T = max(0, t); P = np.array(c) + np.stack([r[:, 0] * .2 + 1.7 * r[:, 1] * T, r[:, 2] * .2 + 1.7 * r[:, 3] * T, .03 + np.maximum(0, (1.6 + r[:, 4]) * T - 5 * T * T)], 1); E.troz.pon(P, np.where(t >= 0, 1., 0.) * np.stack([.075 + .03 * r[:, 5], .06 + .02 * r[:, 1], np.full(26, .028)], 1)); E.ens(E.plato, t < 0)
    def fuego(E, t, p, hacia, largo, k=1., tam=.8, abre=.5, v=2.2):
        """Llamas que nacen en p y salen hacia 'hacia'."""
        r = E.fr; f = (t * v * (.8 + .2 * r[:, 1]) + (r[:, 0] + 1) / 2) % 1; h = Vector(hacia).normalized(); u = h.cross(Vector((0, 0, 1))).normalized(); w = u.cross(h); R = abre * (.15 + f)
        E.fue.pon(E.cam, np.array(p) + f[:, None] * largo * np.array(h) + (r[:, 2] * R)[:, None] * np.array(u) + (r[:, 3] * R)[:, None] * np.array(w), np.where((r[:, 4] + 1) / 2 < k, tam * np.sin(np.pi * np.clip(.18 + .82 * f, 0, 1)), 0.), (2.7 - 3 * f + .7 * r[:, 4]).clip(0, 2).astype(int), np.zeros(90))
    def suda(E, s, t, k=1.):
        bpy.context.view_layer.update(); M = s.j['cab'].matrix_world; r = E.gr; f = (t * (.5 + r[:, 0]) + r[:, 1]) % 1; E.gota.pon(np.array([M @ Vector((4.3 * Q, math.copysign(3.35 + 1.1 * abs(a - .5), a - .5) * Q, (7.4 - 6.2 * b) * Q)) for a, b in zip(r[:, 2], f)]), np.where((r[:, 3] < k)[:, None], (.02, .022, .044), 0.))
