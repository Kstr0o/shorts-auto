# La aldea del abuelo que cae: el pozo sin fondo, el pozo visto por dentro con el cielo debajo, las camas de todos, las llamas y las plumas.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-ganchos', 'ganchos')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx, comun, ganchos
from mc import vacio
from seres import Q, rad
from comun import *
from ganchos import cajas, tabla

PO = 3000.                                                                       # el pozo por dentro, en y
COLORES = ('red', 'yellow', 'light_blue', 'lime', 'magenta', 'orange', 'white', 'cyan')


class Abuelo(ganchos.Banco):
    SIT = ('aldea',)
    def construye(E):
        super().construye(); G = E.grupos; la = lambda n, **k: mc.material('block/' + n, **k); li = mc.liso; r = random.Random(4)
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        ve = li('verdeab', (40, 170, 80), .9); cajas('chaleco', [(0, 0, -.35 * Q, 7.4 * Q, 9.4 * Q, 24.4 * Q)], [ve]).parent = E.a.j['tor']; [cajas('mangaa' + n, [(0, 0, -2 * Q, 4.7 * Q, 4.7 * Q, 8.6 * Q)], [ve]).__setattr__('parent', E.a.j['bra' + n]) for n in 'ID']
        az = li('moradob', (196, 60, 200), .9); cajas('vestidob', [(0, 0, -.35 * Q, 7.4 * Q, 9.4 * Q, 24.4 * Q)], [az]).parent = E.b.j['tor']; [cajas('mangab' + n, [(0, 0, -2 * Q, 4.7 * Q, 4.7 * Q, 8.6 * Q)], [az]).__setattr__('parent', E.b.j['bra' + n]) for n in 'ID']
        # el pozo por dentro: brocal, cuatro metros de piedra y, debajo, el cielo con un pueblo diminuto
        M = mc.Mundo()
        for x in range(-7, 8):
            for y in range(-7, 8):
                if max(abs(x), abs(y)) > 1: M.pon(x, y, -1, 'grass_block', snowy='false')
                if max(abs(x), abs(y)) == 2:
                    for z in range(-5, 1): M.pon(x, y, z, r.choice(('cobblestone', 'mossy_cobblestone', 'stone_bricks')))
        v = grupo('dentro', (0, PO, 0)); M.malla('dentrom', padre=v).location = (-.5, -.5, 0); bn = li('nubed', (255, 255, 255), .9, .5); cajas('cielod', [(0, 0, -90, 260, 260, .1)], [li('cielodm', (60, 150, 255), .9, .8, conniebla=False)]).parent = v
        cajas('nubesd', [(r.uniform(-16, 16), r.uniform(-20, 20), -30 - 12 * r.random(), r.uniform(4, 9), r.uniform(4, 9), 1.5) for _ in range(16)], [bn]).parent = v
        g = [(0, 0, -62, 26, 26, .6, 0)] + [(a, b, -61, 3, 3, 2, 1) for a, b in ((-6, -5), (5, -7), (-5, 6), (6, 5))] + [(a, b, -59.4, 3.6, 3.6, 1.2, 2) for a, b in ((-6, -5), (5, -7), (-5, 6), (6, 5))] + [(0, 0, -61.2, 1.6, 1.6, 1, 3)]; cajas('mini', [q[:6] for q in g], [li('minig', (90, 190, 60), .9, .3), li('minib', (250, 246, 236), .9, .3), li('minir', (30, 150, 140), .9, .3), li('minip', (130, 130, 136), .9, .3)], [q[6] for q in g]).parent = v
        # camas de todos los colores; las del monton, copias
        E.cam_ = []; ma = {c: mc.material('entity/bed/' + c) for c in COLORES}
        for k in range(8):
            v = grupo('cama%d' % k); w = vacio('camag%d' % k, v, (0, 0, -.28)); mc.media_cama(w, ma[COLORES[k]], True).location.x = .5; mc.media_cama(w, ma[COLORES[k]], False).location.x = -.5; E.cam_.append(v)
        v = grupo('monton'); E.mon = []
        for k in range(46):
            o = vacio('mon%d' % k, v); h = .3 + 2.5 * (k / 46) ** 1.1; R_ = 2.1 * (1 - k / 46) ** .6 + .1; a = k * 2.4; o.location = (R_ * math.cos(a), R_ * math.sin(a), h); o.rotation_euler = (r.uniform(-.35, .35), r.uniform(-.35, .35), r.uniform(0, 6.283)); E.mon.append((o, o.location.copy(), o.rotation_euler.copy()))
            for q in E.cam_[k % 8].children[0].children: n = q.copy(); n.parent = o; n.location = q.location + Vector((0, 0, -.28)); E.sc.collection.objects.link(n)
        # llamas: lenguas de caja que bailan, y la estela
        am, na, ro = li('llamaa', (255, 206, 40), .5, 1.6), li('llaman', (255, 120, 10), .5, 1.5), li('llamar', (236, 40, 10), .5, 1.3); v = grupo('llamas'); E.lla = []
        for k in range(46): o = cajas('ll%d' % k, [(0, 0, 0, 1, 1, 1)], [(am, na, ro)[k % 3]]); o.parent = v; o.visible_shadow = False; E.lla.append((o, r.uniform(0, 6.283), r.uniform(0, 1), r.uniform(0, 6.283)))
        # plumas
        n = 150; g = np.random.default_rng(5); w = g.uniform(0, 6.283, n); E.plu = fx.Cubos('plumas', ['snow'] * n); E.pl = (np.stack([np.cos(w), np.sin(w)], 1) * g.uniform(.3, 3.4, n)[:, None], g.uniform(1.5, 6.5, n), g.uniform(0, 6.283, (n, 3)), g.uniform(.07, .17, n)); E.sueltos.append(E.plu)
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); E.grupos['pozo'].scale = (.74, .74, .70)
        for n in ['llamas', 'monton'] + ['cama%d' % k for k in range(8)]: o = E.grupos[n]; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); o.location = (0, 0, -60)
    def arde(E, t, c, k=1., cola=3.2, hacia=(0, 0, 1)):
        """Llamas alrededor de c y una estela en la direccion hacia."""
        E.grupos['llamas'].location = (0, 0, 0); H = Vector(hacia).normalized()
        for o, a, b, f in E.lla: u = (b + t * 1.9 + f) % 1.; R_ = (.52 - .34 * u) * k; o.location = Vector(c) + H * (cola * k * u - .25) + Vector((R_ * math.cos(a + 5 * t), R_ * math.sin(a + 5 * t), 0)); e = max(.02, (.42 * (1 - u) ** .8) * k); o.scale = (e, e, e * 1.5); o.rotation_euler = (f + 6 * t, f, a)
    def plumas(E, t, c=(0, 0, 1.)):
        """Estallan en t = 0 y bajan planeando."""
        A, V, F, T = E.pl; n = len(V); k = 1 - np.exp(-2.6 * t); z = c[2] + V * k * .8 - .95 * np.maximum(0, t - .35) + .12 * np.sin(3 * t + F[:, 0]); E.plu.pon(np.stack([c[0] + A[:, 0] * k + .18 * np.sin(2.2 * t + F[:, 1]), c[1] + A[:, 1] * k + .18 * np.cos(1.9 * t + F[:, 2]), np.maximum(z, .06)], 1), T, F + 1.6 * t * np.sign(np.sin(F)))
    def monta(E, t=9., v=0.): 
        """El monton de camas; con v > 0 saltan al recibir el golpe en t = 0."""
        E.grupos['monton'].location = (0, 0, 0)
        for k, (o, p, g) in enumerate(E.mon): a = k * 2.4; u = max(0., t) if v else 0.; h = max(0., v * (1 + .5 * math.sin(k * 1.7)) * u - 9 * u * u); w = min(u, .5) * v * .16; o.location = p + Vector((w * math.cos(a), w * math.sin(a), h)); o.rotation_euler = (g.x + 1.3 * h * math.sin(k), g.y + 1.3 * h * math.cos(k), g.z)
