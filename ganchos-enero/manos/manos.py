# La aldea donde las manos hacen lo que quieren: la calle de olvido, tu cuarto, el monte con la boca de la mina y la galeria donde alguien tapio al panadero.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-olvido', 'olvido')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, olvido, comun, mundo, efectos as fx
from mc import vacio
from seres import Q, rad, placa
from comun import *
from miedo import cajas
from sillas import tabla
from mentira import Motas
from bichos import tenir, tinte
from olvido import luce, camino

K = Vector((300, 300, 40)); N = Vector((300, 380, 40))                           # K: la galeria; su pared del fondo mira a +x en x = -2. N: el monte, con la boca de la mina en x = -6, z = 5
comun.A['mina'] = (((18, 20, 30), (12, 13, 22), (6, 6, 12)), (0., (255, 255, 255)), (160, 58), .7, (10, 11, 18), .004, 14, (10, 12, 20), 0)


class Manos(olvido.Olvido):
    def construye(E):
        super().construye(); G = E.grupos; r = random.Random(6); la = lambda n: mc.material('block/' + n)
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        E.h = seres.Aldeano('herrero', 'weaponsmith'); E.gente['h'] = E.h; E.h.en = lambda x, y, z=0, giro=0, en=E.h.en: en(x, y, z + (camino(x, y) if z < .5 and x < 100 else 0), giro)
        [tenir(E.gente[n]) for n in 'hp']
        # la marca de tu mano en su mejilla (la derecha)
        mr = mc.liso('marca', (214, 40, 36), .9, .25); E.mar = cajas('marcam', [(x * .78 * Q, -4.56 * Q, z * .78 * Q, .74 * Q, .10 * Q, .74 * Q) for x, z in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2), (-1, 0), (-2, 1), (0, 3), (1, 3), (2, 3), (0, 4), (2, 4), (1, 4), (1, 5))], [mr]); E.mar.parent = E.h.j['cab']; E.mar.location = (-.6 * Q, 0, 1.2 * Q)
        # sogas en las munecas
        cu = [mc.liso('soga%d' % k, c, .95) for k, c in enumerate(((206, 168, 104), (176, 138, 80)))]; E.sog = []
        for m in (E.s.manoI, E.s.manoD):
            v = vacio('soga' + m.name, m); cajas(v.name + 'm', [(0, 0, (1.0 + .62 * k) * Q, 4.9 * Q, 4.9 * Q, .58 * Q) for k in range(4)], cu, [0, 1, 0, 1]).parent = v; E.sog.append(v)
        E.nud = vacio('nudo'); cajas('nudom', [(0, 0, 0, .16, .42, .10), (0, 0, .05, .13, .14, .14), (.05, .10, -.10, .05, .05, .24), (.05, -.08, -.12, .05, .05, .28)], cu, [0, 1, 0, 1]).parent = E.nud; G['nudo'] = E.nud
        # cartel de desaparecido: la cara del panadero
        v = grupo('falta'); tabla('faltam', [(0, 0, 0, .06, 1.1, 1.4, 0), (-.04, 0, 0, .05, 1.2, 1.5, 1)], [mc.liso('papel', (236, 222, 184), .95), la('spruce_planks')]).parent = v; o = letras('faltal', 'MISSING', .024, (150, 24, 22), v, 0); o.location = (.045, 0, .52); P = mc.pixeles('entity/villager/villager')[8:18, 8:16]; L, mi, mt = [], [], {}
        for i in range(10):
            for j in range(8):
                c = (52, 36, 22) if i == 4 and 0 < j < 7 else ((250, 250, 250) if j in (1, 6) else (0, 150, 24)) if i == 5 and j in (1, 2, 5, 6) else (146, 92, 72) if 5 <= i <= 8 and j in (3, 4) else tuple(int(q) // 14 * 14 for q in P[i, j][:3]); mt.setdefault(c, len(mt)); L.append((.05, (j - 3.5) * .095, .22 - i * .095, .04, .095, .095)); mi.append(mt[c])
        cajas('faltac', L, [mc.liso('ft%d' % k, c, .9) for c, k in mt.items()], mi).parent = v
        # la galeria
        C = mc.Mundo(); pi = lambda: r.choice(('stone',) * 7 + ('cobblestone', 'andesite', 'coal_ore', 'iron_ore'))
        for x in range(-6, 9):
            for y in range(-5, 5):
                for z in range(-2, 6):
                    tun = x >= -2 and -2 <= y < 2 and 0 <= z < 3; cue = -5 <= x < -2 and -1 <= y < 1 and 0 <= z < 2
                    if not tun and not cue and not (x == -3 and False): C.pon(x, y, z, 'gravel' if z == -1 and r.random() < .3 else pi())
        for x in (3, 7):
            for z in range(3): [C.pon(x, y, z, 'oak_log', axis='y') for y in (-2, 1)]
            [C.pon(x, y, 2, 'oak_planks') for y in (-1, 0)]
        G['galeria'] = vacio('galeria', None, K); C.malla('galeriam', padre=G['galeria'])
        # el tabique que lo tapia: entero y roto
        D_ = {(-3, y, z): (('cobblestone', 'mossy_cobblestone', 'cobblestone', 'stone')[(y + 2 * z + 9) % 4], {}) for y in (-1, 0) for z in (0, 1)}; C.b = D_; G['tabique'] = vacio('tabique', None, K); C.malla('tabiquem', padre=G['tabique']); L = []; rg = random.Random(9)
        for k in range(60):
            y, z = rg.uniform(-.98, .98), rg.uniform(0, 1.95); e = rg.uniform(.16, .34)
            if abs(y) > .60 or z > 1.52 or z < .18: L.append((-2.5 + rg.uniform(-.3, .3), y, z, e, e, e * .9, rg.randrange(3)))
        L += [(-2.0 + rg.uniform(-.2, .9), rg.uniform(-1.2, 1.2), .1, .26 * rg.uniform(.6, 1.2), .26, .2, rg.randrange(3)) for _ in range(22)]; G['roto'] = vacio('roto', None, K); tabla('rotom', L, [la('cobblestone'), la('stone'), la('mossy_cobblestone')]).parent = G['roto']
        E.fal = vacio('faltaun'); bloque('faltaunm', {(0, 0, 0): ('cobblestone', {})}, E.fal, (-.5, -.5, 0)); G['faltaun'] = E.fal; G['tresde'] = vacio('tresde', None, K); C.b = {k: v for k, v in D_.items() if k != (-3, 0, 1)}; C.malla('tresdem', padre=G['tresde'])
        G['negro'] = cajas('negro', [(-2.78, 0, 1, .04, 2, 2)], [luce('negrom', (3, 3, 5), .2)]); G['negro'].location = K
        bl = mc.liso('tizab', (246, 244, 236), .95, .3); G['palotes'] = cajas('palotes', [(0, (k - 1) * .16, 0, .02, .035, .36) for k in range(3)], [bl]); G['palotes'].location = K + Vector((-4.97, .48, 1.2))
        E.far = vacio('farol'); bloque('farolm', {(0, 0, 0): ('lantern', dict(hanging='false', waterlogged='false'))}, E.far, (-.5, -.5, 0)); G['farol'] = E.far
        # el monte y la boca de la mina
        C = mc.Mundo(); al = lambda x: 0 if x > 3 else min(5, int((3 - x) * .75) + 1)
        for x in range(-16, 16):
            for y in range(-15, 15):
                h = al(x) if x > -6 else 5 + min(7, int((-6 - x) * 1.0) + 3); h += 0 if abs(y + .5) < 2 else min(3, int((abs(y + .5) - 2) * .35)) if x < 3 else 0
                boca = x <= -6 and abs(y + .5) < 2 and x > -12
                for z in range(-2, h):
                    if boca and 5 <= z < 8: continue
                    t = z == h - 1; C.pon(x, y, z, ('dirt_path' if abs(y + .5) < 1.2 and x > -6 else 'grass_block') if t else 'dirt' if z > h - 4 and not boca else 'stone', **(dict(snowy='false') if t and not (abs(y + .5) < 1.2 and x > -6) else {}))
        for z in (5, 6, 7): [C.pon(-6, y, z, 'oak_log', axis='y') for y in (-3, 2)]
        for y in range(-3, 3): C.pon(-6, y, 8, 'spruce_planks')
        for x, y, h in ((-11, -8, 5), (-10, 9, 6), (-2, -9, 5), (1, 10, 5), (8, -10, 6), (9, 9, 5), (-14, 0, 5)):
            z = max([q for (a, b, q) in C.b if a == x and b == y] + [-1]) + 1; mundo.roble(C, x, y, z, h, r, 'oak_leaves', 'oak_log')
        G['monte'] = vacio('monte', None, N); C.malla('montem', padre=G['monte'])
        # tierra que salta, polvo y golpes
        a = np.random.default_rng(8); E.tr = a.uniform(0, 1, (46, 5)); E.esq = Motas('esquirla', 46, mc.liso('piedrita', (128, 126, 124), .95)); E.pl = a.uniform(0, 1, (40, 4)); E.cae = Motas('polvillo', 40, mc.liso('polvillom', (170, 160, 146), .95)); E.sueltos += [E.esq, E.cae]
        L = [(0, math.cos(w) * 1., math.sin(w) * 1., .02, .10, .10) for w in np.linspace(0, 6.283, 40)[:-1]]; E.aro = []; lu = luce('aro', (255, 240, 200), 2.2)
        for k in range(3): o = cajas('aro%d' % k, L, [lu]); G['aro%d' % k] = o; E.aro.append(o)
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); [tinte(E.gente[n]) for n in 'hp']; E.mar.hide_render = not ('marca' in ver and 'h' in gente)
        for v in E.sog: E.ens(v, 'sogas' in ver and 's' in gente)
        for o in (E.fal, E.far, E.nud, E.grupos['falta'], *E.aro): o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
        for n in 'hpfb': E.gente[n].j['cab'].scale = (1, 1, 1)

    # ---------- ayudas ----------
    def astilla(E, t, c, k=1., d=(1., 0.)):
        """Piedras que saltan de la pared hacia d."""
        r = E.tr; f = (t * 1.7 + r[:, 1]) % 1; E.esq.pon(np.array(c) + np.stack([d[0] * f * (.5 + 1.3 * r[:, 2]) + .2 * (r[:, 0] - .5), d[1] * f + (r[:, 3] - .5) * (.5 + 1.8 * f), (r[:, 0] - .3) * .7 + 1.9 * f - 3.6 * f * f], 1), np.where((r[:, 4] < k)[:, None], ((.05 + .11 * r[:, 2]) * (1 - .4 * f))[:, None] * np.ones(3), 0.))
    def polvillo(E, t, c, a=(1., 2., 2.4), k=1.):
        """Polvo que cae del techo."""
        r = E.pl; f = (t * .8 + r[:, 1]) % 1; E.cae.pon(np.stack([c[0] + a[0] * (r[:, 0] - .5), c[1] + a[1] * (r[:, 2] - .5), c[2] - a[2] * f * f], 1), np.where((r[:, 3] < k)[:, None], .03 + .03 * r[:, 0:1], 0.) * np.ones(3))
    def golpea(E, t, c, e=1.):
        """Tres aros que salen de la pared, uno por golpe."""
        for k, o in enumerate(E.aro): u = (t - .17 * k) / .42; o.location = c; s = e * (.15 + .75 * sal(u)) if 0 < u < 1 else .001; o.scale = (1, s, s)
