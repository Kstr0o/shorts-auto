# La aldea donde una puerta nunca da dos veces al mismo sitio: la calle de olvido y, detras de tu puerta, lo que toque (mar, desierto, la banera del panadero, el dragon de decir).
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-olvido', 'olvido', 'historia-decir', 'decir', 'historia-reloj', 'reloj')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, olvido, comun
from mc import vacio
from seres import Q, rad
from comun import *
from miedo import cajas, Gallina
from reloj import Vaca
from fieras import Dragon
from olvido import luce, camino

V = Vector((300, 120, 40))                                                      # al otro lado: un marco de puerta de pie, que mira a +x en x = 0
comun.A['mar'] = (((30, 110, 190), (16, 70, 150), (6, 30, 90)), (2.6, (150, 220, 255)), (-150, 62), 1.5, (18, 84, 150), .055, 1, (40, 120, 190), 0)
comun.A['desierto'] = (((190, 214, 240), (120, 176, 244), (60, 120, 226)), (6.4, (255, 226, 176)), (-40, 50), 1.1, (226, 200, 150), .002, 60, (255, 255, 255), 0)
TEJ = (250, 138, 60)
def _otra_camisa():
    """Tu hermano: tu misma cara con la camisa naranja."""
    a = mc.pixeles('entity/player/wide/steve').copy(); r, g, b = a[..., 0], a[..., 1], a[..., 2]; k = (g > r * 1.5) & (b > r * 1.5) & (g > .72 * b); l = g / 170.; a[k, 0], a[k, 1], a[k, 2] = [np.clip(c * l, 0, 255)[k] for c in TEJ]; mc._px['entity/player/wide/hermano'] = a


def rayas(n, sitios, mat, padre):
    """Palotes de cinco en cinco. sitios: (y, z, escala); miran a +x."""
    r, L = random.Random(4), []
    for y, z, e in sitios: L += [(0, y + (k - 1.5) * .075 * e + r.uniform(-.008, .008), z + r.uniform(-.015, .015), .02, .026 * e, .24 * e) for k in range(4)] + [(.004, y + k * .046 * e, z + (k - 0) * .022 * e, .02, .05 * e, .03 * e) for k in range(-4, 5)]
    o = cajas(n, L, [mat]); o.parent = padre; return o


class Puertas(olvido.Olvido):
    def construye(E):
        _otra_camisa(); super().construye(); G = E.grupos
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        # lo que hay detras de tu puerta (el hueco: y de 0 a 1, z de 0 a 2, cara en x = -7)
        ag = mc.material('block/water_still', mc.AGUA, .15, 1.5, nombre='aguap', px=np.concatenate([mc.pixeles('block/water_still')[:16, :, :3], np.full((16, 16, 1), 255.)], 2)); E.agu = ag
        g = grupo('mar'); cajas('marp', [(-7.7, .5, 1, .04, 1., 2.)], [luce('azul', (24, 120, 220), 1.5)]).parent = g; E.pez = []
        for k, tx in enumerate(('tropical_fish', 'cod', 'pufferfish', 'salmon')): o = vacio('pez%d' % k); item('pezm%d' % k, 'item/' + tx, o, .62, (8, 8), 0); E.pez.append(o); G['pez%d' % k] = o
        g = grupo('morado'); cajas('morp', [(-9.9, .5, 1.5, .04, 3.6, 3.)], [luce('mora', (120, 40, 190), 1.1)]).parent = g
        g = grupo('claro'); cajas('clap', [(-8.6, .5, 1.3, .04, 3.4, 3.)], [luce('clar', (255, 232, 180), 4.)]).parent = g
        # el marco: tres de ancho, con su hoja y un pasillo detras
        C = mc.Mundo()
        for y in (-1, 1):
            for z in range(3): C.pon(-1, y, z, 'oak_log', axis='y')
        C.pon(-1, 0, 2, 'oak_planks'); [C.pon(-1, y, 3, 'spruce_slab', type='bottom', waterlogged='false') for y in (-1, 0, 1)]
        for x in (-2, -3, -4):
            for z in range(3): [C.pon(x, y, z, 'oak_planks') for y in (-1, 1)]
            C.pon(x, 0, 2, 'oak_planks'); C.pon(x, 0, -1, 'oak_planks')
        for z in range(3): C.pon(-5, 0, z, 'oak_planks')
        C.pon(-1, 0, -1, 'oak_planks'); m = grupo('marco', V + Vector((.05, -.5, 0))); C.malla('marcom', padre=m); p = dict(facing='west', hinge='left', open='false', powered='false')
        E.hoj2 = vacio('hoja2', m, (-.1, 0, 0)); bloque('tuya2', {(0, 0, z): ('oak_door', dict(half=h, **p)) for z, h in enumerate(('lower', 'upper'))}, E.hoj2).location = (-.9, 0, 0)
        # el fondo del mar y el desierto
        C = mc.Mundo(); r = random.Random(8)
        for x in range(-16, 8):
            for y in range(-14, 14):
                h = 0 if -5 < x and abs(y) < 4 else r.choice((0, 0, 0, 1)) + (1 if x < -9 else 0) + (1 if x < -13 else 0); [C.pon(x, y, z - 1, 'sand') for z in range(h + 1)]
        g = grupo('arena', V); C.malla('arenam', padre=g); C = mc.Mundo()
        for x, y, h in ((-3, 3, 3), (-5, -4, 2), (-8, 6, 3), (-2, -3, 1)): [C.pon(x, y, z, 'cactus', age='0') for z in range(h)]
        g = grupo('cactus', V); C.malla('cactusm', padre=g); al = []
        for k in range(26): x, y, h = r.uniform(-8, 1), r.choice((-1, 1)) * r.uniform(1.7, 6), r.uniform(.8, 3.4); al += [(x + .08 * math.sin(z * 2 + k), y, z * .3 + .15, .06, .26, .3) for z in range(int(h / .3))]
        g = grupo('algas', V); cajas('algasm', al, [mc.liso('alga', (52, 132, 60), .8, .1)]).parent = g
        # el bano del panadero
        C = mc.Mundo()
        for x in range(-4, 4):
            for y in range(-4, 4):
                C.pon(x, y, -1, 'white_concrete' if (x + y) % 2 else 'light_blue_concrete')
                if x == -4 or y in (-4, 3): [C.pon(x, y, z, 'light_blue_concrete' if z == 0 else 'birch_planks') for z in range(4)]
        g = E.ban_ = grupo('bano', V); C.malla('banom', padre=g); bl, es_, aq = mc.liso('loza', (246, 246, 250), .2, .05), mc.liso('espuma', (255, 255, 255), .9, .25), mc.liso('aguab', (110, 190, 240), .1, .15); E.tina = vacio('tina'); G['tina'] = E.tina
        cajas('tinam', [(0, 0, .12, 1.0, 2.0, .24), (.5, 0, .40, .12, 2.0, .60), (-.5, 0, .40, .12, 2.0, .60), (0, .95, .40, 1., .12, .60), (0, -.95, .40, 1., .12, .60)], [bl]).parent = E.tina; cajas('tinaa', [(0, 0, .56, .9, 1.8, .04)], [aq]).parent = E.tina
        cajas('tinae', [(r.uniform(-.40, .42), r.uniform(-.82, .82), .62 + r.uniform(0, .10), *(r.uniform(.14, .30),) * 3) for _ in range(46)], [es_]).parent = E.tina
        # la pared de los palotes de tu hermano y los tuyos
        C = mc.Mundo()
        for y in range(-7, 7):
            for x in range(-2, 9): C.pon(x, y, -1, 'oak_planks')
            for z in range(6):
                if y not in (-2, -1, 0, 1) or z > 2: C.pon(-1, y, z, 'calcite')
        for z in range(3): [C.pon(-1, y, z, 'calcite') for y in (-2, 1)]
        g = grupo('sala', V); C.malla('salam', padre=g); mr = mc.liso('palote', (40, 34, 40), .95); r = random.Random(3)
        S = [(y * .52 + r.uniform(-.04, .04), .30 + z * .42 + r.uniform(-.03, .03), r.uniform(.9, 1.1)) for y in range(-12, 13) for z in range(13)]; M_ = lambda q: abs(q[0]) < 1.38 and q[1] < 3.4; rayas('rayb', [q for q in S if abs(q[0]) > 1.62 or q[1] > 3.7], mr, g).location = (.012, 0, 0); rayas('rayc', [q for q in S if M_(q) and (abs(q[0]) > .68 or q[1] > 2.2)], mr, g).location = (.062, 0, 0)
        S = [(y, .22 + z * .36, .9) for y in (-3.3, -2.75, -2.2, -1.65, -1.1, -.55, 1.5, 2.05, 2.6, 3.15, 3.7) for z in range(8)]; S = [q for q in S if not (-2.15 < q[0] < -.8 or 1.8 < q[0] < 3.2) or not .8 < q[1] < 2.2]; r.shuffle(S); E.ray = []
        for k in range(4): g = grupo('ray%d' % k); rayas('raym%d' % k, S[k::4], mc.liso('tiza%d' % k, (250, 246, 236), .9, .3), g).location = (-6.985, 0, 0)
        # gente y barbas
        E.h = bichos.Jugador('hermano', 'entity/player/wide/hermano'); E.d = Dragon(esc=.80); E.w, E.g = Vaca(), Gallina(); E.gente.update(h=E.h, d=E.d, w=E.w, g=E.g); E.bar = {}
        mb = [mc.liso('barba%d' % k, c, .95) for k, c in enumerate(((74, 48, 28), (92, 62, 38), (60, 38, 22)))]
        for n, s in (('s', E.s), ('h', E.h)):
            b = vacio('barba' + n, s.j['cab'], (4 * Q, 0, 1.9 * Q)); L, mi = [], []
            for i in range(9):
                an = 8 if i < 4 else 6 if i < 6 else 4 if i < 8 else 2
                for j in range(an): L.append((.055 + .012 * ((i * 3 + j) % 3), (j + .5 - an / 2) * Q, -(i + .5) * Q, .11, Q, Q)); mi.append((i * 2 + j * 3 + i * j) % 3)
            L += [(-.02 - .125 * k, sg * 4.2 * Q, (-.9 + (k % 2) * .4) * Q, .13, .05, 2.6 * Q) for k in range(2) for sg in (-1, 1)]; mi += [0, 1, 0, 1]
            L = [(q[0], q[1], q[2], *q[3:]) for q in L if not (abs(q[1]) < 1.6 * Q and q[2] > -1. * Q)]; mi = mi[:len(L)]; cajas('barbam' + n, L, mb, mi).parent = b; E.bar[n] = b
        a = np.random.default_rng(4); E.hj = a.uniform(0, 1, (40, 5)); from mentira import Motas; E.hojas = Motas('hojas', 40, mc.liso('hojita', (112, 168, 60), .9)); E.bur = Motas('burbujas', 40, luce('burb', (170, 230, 255), 1.2)); E.sueltos += [E.hojas, E.bur]
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); E.hoj2.rotation_euler = (0, 0, 0); E.barba('s', 0); E.barba('h', 0)
        for n, o in E.d.j.items():
            if n[0] in 'fghqrstap' and n not in ('tor',): o.hide_render = True
        E.d.j['tor'].hide_render = True
    def barba(E, n, k):
        """Barba de s (tu) o h (tu hermano), de 0 a 1."""
        b = E.bar[n]; b.scale = (1, 1, max(.05, k)); [setattr(o, 'hide_render', k < .05 or E.gente[n].j['cab'].hide_render) for o in b.children_recursive]
    def abre2(E, k): E.hoj2.rotation_euler = (0, 0, rad(-96 * k))
    def viento(E, t, v=1.):
        """Hojas que cruzan la calle hacia +y."""
        r = E.hj; f = (t * (.5 + .5 * r[:, 0]) * v + r[:, 1]) % 1; E.hojas.pon(np.stack([-6.8 + 4.6 * r[:, 2], -3.2 + 6.4 * f, .2 + 2.6 * r[:, 3] + .25 * np.sin(f * 9 + r[:, 4] * 6)], 1), np.stack([.05 + .03 * r[:, 4], .10 + .04 * r[:, 0], .05 + .02 * r[:, 2]], 1))
    def burbujea(E, t, c, a=(1.6, 1.6, 3.)): r = E.hj; f = (t * (.35 + .3 * r[:, 0]) + r[:, 1]) % 1; E.bur.pon(np.stack([c[0] + a[0] * (r[:, 2] - .5), c[1] + a[1] * (r[:, 3] - .5) + .05 * np.sin(f * 20), c[2] + a[2] * f], 1), (.03 + .05 * r[:, 4])[:, None] * np.ones(3))
    def dragon(E, x, t, jaw=30., gira=0., z=-1.15, cab=0.):
        """Solo cuello y cabeza, saliendo por el hueco. x: punta del morro."""
        E.d.en(x - 4.55, .5, z, 0); E.d.pose(cue=(-4 + 3 * math.sin(t * 5), 3, -2, 2, 1), gira=gira, cab=cab, jaw=jaw); E.d.cara(1.)
