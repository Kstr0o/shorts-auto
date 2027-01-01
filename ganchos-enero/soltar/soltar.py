# La aldea donde no puedes soltar lo que agarras: la calle, una puerta y un yunque pegados a sus duenos, un cohete, un gallinero y el campo visto desde las nubes.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-mentira', 'mentira', 'historia-miedo', 'miedo')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx, aldea
from mc import vacio
from seres import Q, rad
from comun import *
from mentira import Motas, Humo
from miedo import Gallina, cajas, camino

aldea.CASAS = [('houses/plains_library_1', -26, 5, 1), ('houses/plains_small_house_1', 12, 4, 1), ('houses/plains_small_house_8', -9, 4, 1), ('houses/plains_small_house_7', -26, -11, 3), ('houses/plains_medium_house_1', -18, -22, 3), ('houses/plains_small_house_3', 6, -12, 3)]
aldea.FAROLAS = [(-3, 3), (9, -4), (-12, -4)]
GA = Vector((300, 0, 40))                                                         # el gallinero por dentro, en su propio rincon
CIMA = 84                                                                        # altura a la que se apaga el cohete (nubes: 62 a 66)


class Soltar(Escenario):
    def construye(E):
        M = aldea.aldea(arboles=170)
        for x in range(-9, 12): [M.quita(x, y, z) for y in range(-8, 8) for z in (0, 1) if M.b.get((x, y, z), ('',))[0] in ('short_grass', 'poppy', 'dandelion', 'cornflower', 'oxeye_daisy')]       # nada delante de la camara
        E.mundo = M.malla('mundo'); E.grupos.update(mundo=E.mundo); r = random.Random(5); a = np.random.default_rng(6)
        ve = [mc.liso('pr%d' % k, c, .95, .0) for k, c in enumerate(((96, 148, 62), (108, 162, 68), (84, 132, 56), (60, 104, 46), (150, 146, 84)))]; L, I = [], []
        for i in range(-22, 22):                                                 # el campo de alrededor, para verlo desde arriba
            for j in range(-22, 22):
                if -3 <= i < 3 and -3 <= j < 3: continue
                L.append((i * 15 + 7.5, j * 15 + 7.5, -1.5, 15, 15, 1)); k = r.random(); I.append(3 if k < .22 else 4 if k < .27 else r.randrange(3)); L += [(i * 15 + r.uniform(1, 14), j * 15 + r.uniform(1, 14), 2, 4, 4, 5)] * (I[-1] == 3); I += [3] * (I[-1] == 3)
        for i in range(-34, 34):                                                 # y mas lejos, hasta el horizonte, a parcelas grandes
            for j in range(-34, 34):
                if not (-7 <= i < 7 and -7 <= j < 7): L.append((i * 44 + 22, j * 44 + 22, -2., 44, 44, 1)); k = r.random(); I.append(3 if k < .25 else 4 if k < .33 else r.randrange(3))
        E.grupos['campo'] = cajas('campo', L, ve, I); L = []
        for k in range(70):                                                      # nubes sueltas de bloques, con el cielo y el campo a la vista entre ellas
            w, R = r.uniform(0, 6.283), r.uniform(46, 420); x, y, z = R * math.cos(w), R * math.sin(w), CIMA + r.choice((-34, -26, -20, -14, 16, 26)); L += [(x + 9 * r.randint(-2, 2), y + 9 * r.randint(-2, 2), z + 1.5 * r.randint(0, 1), 9 * r.randint(1, 3), 9 * r.randint(1, 3), 3) for _ in range(4)]
        E.grupos['nubis'] = cajas('nubis', L, [mc.liso('nubi', (250, 252, 255), .95, .0)], [0] * len(L))
        p = dict(facing='north', hinge='left', open='false', powered='false'); E.puerta = vacio('puerta'); bloque('puertam', {(0, 0, z): ('oak_door', dict(half=h, **p)) for z, h in enumerate(('lower', 'upper'))}, E.puerta, (0, -.094, 0)); E.grupos['puerta'] = E.puerta
        E.yunque = vacio('yunque'); bloque('yunquem', {(0, 0, 0): ('anvil', dict(facing='north'))}, E.yunque, (-.5, -.5, 0)); E.grupos['yunque'] = E.yunque
        E.tarta = vacio('tarta'); bloque('tartam', {(0, 0, 0): ('barrel', dict(facing='up', open='false')), (0, 0, 1): ('cake', dict(bites='0'))}, E.tarta, (-.5, -.5, 0)); E.grupos['tarta'] = E.tarta
        # cohetes: el origen es el punto del palo por donde se agarra
        ro, bl, pa, cr = mc.liso('coro', (206, 34, 36), .55, .06), mc.liso('cobl', (244, 238, 226), .6, .06), mc.liso('copa', (150, 108, 62), .85), mc.liso('come', (60, 54, 50), .9)
        def cohete(n, m2=ro, s=1.):
            B = [(0, 0, .0, .055, .055, 1.5)]; I = [2]
            for k in range(6): B.append((0, 0, .78 + .13 * k, .30, .30, .13)); I.append(k % 2)
            for k in range(4): B.append((0, 0, 1.51 + .08 * k, .36 - .09 * k, .36 - .09 * k, .08)); I.append(0)
            B += [(.10, 0, .64, .03, .03, .16)]; I += [3]; v = vacio(n); o = cajas(n + 'm', [tuple(s * q for q in b) for b in B], [m2, bl, pa, cr], I); o.parent = v; E.grupos[n] = v; return v
        E.coh = cohete('cohete'); E.otros = vacio('otros'); E.grupos['otros'] = E.otros
        for k, (x, y, c) in enumerate(((-.62, .55, (44, 96, 200)), (-.70, -.62, (238, 176, 40)), (-1.25, .15, (60, 160, 70)), (-1.35, -.85, (206, 34, 36)))): o = cohete('co%d' % k, mc.liso('cok%d' % k, c, .55, .06), .9); o.parent = E.otros; o.location = (x, y, .66); o.rotation_euler = (rad(5 * (-1) ** k), rad(4), k)
        # gallinero por dentro: tablas, paja y nidos; el suelo tiene un hueco de 2x2 que tapan cuatro tablones
        G = mc.Mundo()
        for x in range(-4, 3):
            for y in range(-3, 4):
                if not (x in (-1, 0) and y in (-1, 0)): G.pon(x, y, -1, 'oak_planks')
                for z in range(4):
                    if x == -4 or abs(y) == 3: G.pon(x, y, z, 'oak_log' if (x == -4 and abs(y) == 3) else 'glass_pane' if z == 1 and (y in (-1, 1) and x == -4) else 'spruce_planks', **(dict(axis='y') if x == -4 and abs(y) == 3 else dict(east='false', west='false', north='true', south='true', waterlogged='false') if z == 1 and y in (-1, 1) and x == -4 else {}))
        for x, y in ((-3, -2), (-3, -1), (-3, 1), (-3, 2), (-2, 2), (-2, -2), (-1, 2), (0, 2)): G.pon(x, y, 0, 'hay_block', axis='y' if (x + y) % 2 else 'x')
        o = G.malla('gallinero'); o.location = GA; E.grupos['gallinero'] = o
        E.tapa = vacio('tapa'); bloque('tapam', {(x, y, -1): ('oak_planks', {}) for x in (-1, 0) for y in (-1, 0)}, E.tapa); E.tapa.location = GA; E.grupos['tapa'] = E.tapa
        n = 46; w = a.uniform(0, 6.283, n); E.tablas = fx.Estallido('tablas', ['oak_planks'] * n, np.stack([a.uniform(-.8, .8, n), a.uniform(-.8, .8, n), a.uniform(-.3, .2, n)], 1), np.stack([np.cos(w) * a.uniform(.5, 4, n), np.sin(w) * a.uniform(.5, 4, n), a.uniform(4, 11, n)], 1), a.uniform(.10, .34, n), 3, 14., True, None); E.tablas.P = E.tablas.P + np.array(GA)
        w = a.uniform(0, 6.283, 50); E.pol = fx.Polvo('pol', 50, np.stack([np.cos(w) * .2, np.sin(w) * .2, a.uniform(0, .1, 50)], 1), np.stack([np.cos(w) * a.uniform(1, 5, 50), np.sin(w) * a.uniform(1, 5, 50), a.uniform(.1, 1., 50)], 1), 1.0, 1.1, (236, 230, 222)); E.pP, E.pt = E.pol.P.copy(), E.pol.t.copy()
        n = 90; E.cen = Motas('ceniza', n, mc.liso('ceniza', (72, 68, 66), .95, .02)); E.cr = a.uniform(-1, 1, (n, 5))
        E.chi = Motas('chispas', 40, mc.liso('chispa', (255, 214, 110), .5, 14.)); E.fue = fx.Sprites('fuego', ['flame'], 26, (255, 214, 150), 6.); E.hu = Humo('hu', 70, (236, 234, 230), .9, 1.1, 5); E.plu = Motas('plumas', 40, mc.liso('pluma', (246, 246, 244), .9, .1)); E.pr = a.uniform(-1, 1, (40, 5)); E.mig = Motas('migas', 26, mc.liso('miga', (244, 236, 226), .9))
        # gente
        al = lambda n, of, **k: seres.Aldeano(n, of, **k); E.s = bichos.Jugador(); E.v = al('vecino', 'farmer'); E.p = al('panadero', 'butcher'); E.h = al('herrero', 'mason', sombrero=False); E.n = al('nino', None, esc=.60, cabeza=1.18); E.b, E.c = al('vb', 'fisherman'), al('vc', 'librarian')
        E.ga = Gallina(); E.z = bichos.Cerdo('cerdo'); E.gente = dict(s=E.s, v=E.v, p=E.p, h=E.h, n=E.n, b=E.b, c=E.c, q=E.ga, z=E.z)
        for q in E.gente.values(): q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + (camino(x, y) if z < 2 else 0), giro)
        E.sueltos += [E.tablas.c, E.pol.s, E.cen, E.chi, E.fue, E.hu, E.plu, E.mig]

    # ---------- ayudas ----------
    def mano(E, s, n='D'): bpy.context.view_layer.update(); return (s.manoD if n == 'D' else s.manoI).matrix_world.translation.copy()
    def une(E, s, v, a='I', b='D'):
        """Acerca a v para que su mano b caiga en la mano a de s. Devuelve el punto donde se juntan."""
        p, q = E.mano(s, a), E.mano(v, b); v.raiz.location.x += p.x - q.x; v.raiz.location.y += p.y - q.y; return (p + q) / 2
    def gallina(E, p, g=0., **k):
        """Cogida por las patas: p es la mano."""
        q = E.ga; q.raiz.location = (p[0], p[1], p[2] - .10); q.raiz.rotation_euler = (0, 0, rad(g)); q.pose(**k); q.cara(enfado=k.get('enfado', 1)); return q
    def aletea(E, t, v=1., **k): d = dict(ala=62 + 58 * math.sin(t * 46 * v), tor=6 * math.sin(t * 23), cab=8 * math.sin(t * 31), gira=14 * math.sin(t * 9)); d.update(k); return d
    def cohete(E, p, r=(0, 0, 0)): E.coh.location = p; E.coh.rotation_euler = tuple(rad(q) for q in r)
    def mecha(E, t, p, k=1., e=1.):
        """Chispas que saltan de la mecha y caen."""
        r = E.pr; f = (t * 2.6 + (r[:, 0] + 1) / 2) % 1; P = np.array(p) + np.stack([r[:, 1] * .55 * f, r[:, 2] * .55 * f, (.5 + .5 * r[:, 3]) * f - 1.1 * f * f], 1) * e; E.chi.pon(P, np.where(((r[:, 4] + 1) / 2 < k)[:, None], .026 * e * (1 - f)[:, None], 0.) * np.ones(3))
    def chorro(E, t, p, k=1., largo=1.1, tam=.42):
        """Fuego del cohete, hacia abajo desde p."""
        r = E.pr[:26]; f = (t * 5 + (r[:, 0] + 1) / 2) % 1; E.fue.pon(E.cam, np.array(p) + np.stack([r[:, 1] * .10 * (1 + f), r[:, 2] * .10 * (1 + f), -largo * f * (1.1 + .3 * r[:, 3])], 1), k * tam * (1 - .75 * f), np.zeros(26, int), r[:, 4] * 3)
    def plumas(E, t, c, v=(0, 0, 0), e=1.):
        """Plumas que salen de c. v: viento."""
        if t < 0: E.plu.nada(); return
        r = E.pr; u = (1 - math.exp(-3. * t)) / 3.; P = np.array(c) + np.stack([r[:, 0] * .12 + 2.2 * r[:, 1] * u + v[0] * t, r[:, 1] * .12 + 2.2 * r[:, 2] * u + v[1] * t, r[:, 2] * .12 + (1.4 * r[:, 4] + .7) * u - .25 * t * t + v[2] * t + .03 * np.sin(t * 8 + 6 * r[:, 3])], 1) * 1.; E.plu.pon(P, np.stack([.055 + .03 * r[:, 3], .028 + .01 * r[:, 4], np.full(40, .010)], 1) * e * max(0, 1 - t / 2.4))
    def ceniza(E, t, p, eje=(0, 0, 1), v=(0, 0, 0)):
        """El cohete se deshace: motas grises a lo largo del palo que se van con el viento."""
        if t < 0: E.cen.nada(); return
        r = E.cr; l = (r[:, 0] + 1) * .95 - .5; q = np.maximum(0, t - (1 - (r[:, 0] + 1) / 2) * .30); P = np.array(p) + l[:, None] * np.array(eje) + r[:, 1:4] * np.where(l > .5, .15, .03)[:, None] + (np.array(v) + r[:, [2, 3, 4]] * .8) * q[:, None]; E.cen.pon(P, (.07 + .035 * r[:, 4])[:, None] * np.maximum(0, 1 - q / 1.1)[:, None] * np.ones(3))
    def nube_de(E, t, c, e=1.): E.pol.P = E.pP + np.array(c); E.pol.t = E.pt * e; E.pol.en(E.cam, t)
