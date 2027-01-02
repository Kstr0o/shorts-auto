# La aldea donde la lava solo se mueve si nadie la mira: la ola con ojos, la valla, la iglesia que se comio y el creeper gigante de detras.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-ganchos', 'ganchos')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx, comun, ganchos
from mc import vacio
from seres import Q, rad, placa
from comun import *
from ganchos import cajas, tabla, OFF


class Lava(ganchos.Banco):
    SIT = ('lava',)
    def construye(E):
        super().construye(); G = E.grupos; la = lambda n, **k: mc.material('block/' + n, **k); li = mc.liso; r = random.Random(3); O = OFF['lava']
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        al = seres.Aldeano; E.d = al('papa', 'farmer'); E.k = bichos.Creeper('gigante'); E.gente.update(d=E.d, k=E.k); E.esc0.update(d=E.d.raiz.scale.copy(), k=E.k.raiz.scale.copy())
        az = li('azuld', (30, 110, 226), .9); cajas('camisad', [(0, 0, 4.4 * Q, 7.4 * Q, 9.4 * Q, 15.4 * Q)], [az]).parent = E.d.j['tor']; [cajas('mangad' + n, [(0, 0, -2 * Q, 4.7 * Q, 4.7 * Q, 8.6 * Q)], [az]).__setattr__('parent', E.d.j['bra' + n]) for n in 'ID']
        mo = li('morado', (150, 50, 200), .9); cajas('camisap', [(0, 0, 4.4 * Q, 7.4 * Q, 9.4 * Q, 15.4 * Q)], [mo]).parent = E.p.j['tor']; [cajas('mangap' + n, [(0, 0, -2 * Q, 4.7 * Q, 4.7 * Q, 8.6 * Q)], [mo]).__setattr__('parent', E.p.j['bra' + n]) for n in 'ID']
        # la cara de la lava: ojos, parpados y cejas de obsidiana
        v = E.cl_ = vacio('carao', G['ola'], (-1.35, 0, 3.0)); bl, ne, ob, lv = li('blancoo', (255, 255, 255), .4, .5), li('negroo', (20, 10, 16), .3), li('obso', (46, 26, 74), .5), li('parpo', (214, 74, 16), .8, .5); mk = lambda n, c, m: cajas(n, [c], [m])
        E.ob = [mk('lob%d' % k, (0, 0, 0, .3, 1.2, 1.3), bl) for k in (0, 1)]; E.on = [mk('lon%d' % k, (0, 0, 0, .2, .46, .52), ne) for k in (0, 1)]; E.oc = [mk('loc%d' % k, (0, 0, 0, .3, 1.4, .30), ob) for k in (0, 1)]; E.op = [mk('lop%d' % k, (0, 0, 0, .36, 1.3, 1.), lv) for k in (0, 1)]; E.bl_ = mk('lbo', (0, 0, 0, .25, 1.1, .5), ne); E.got = mk('lgo', (0, 0, 0, .2, .24, .34), li('gotao', (70, 190, 255), .2, .3))
        for o in E.ob + E.on + E.oc + E.op + [E.bl_, E.got]: o.parent = v
        # valla, silla, iglesia
        v = grupo('valla'); tabla('vallam', [(0, y, .55, .22, .22, 1.1, 0) for y in np.arange(-7.5, 7.6, 1.5)] + [(0, 0, z, .12, 15, .16, 0) for z in (.42, .84)], [la('oak_planks')]).parent = v
        v = grupo('silla'); tabla('sillam', [(0, 0, .52, .62, .62, .10, 0), (-.28, 0, 1.0, .10, .62, .9, 0)] + [(a, b, .25, .10, .10, .5, 0) for a in (-.25, .25) for b in (-.25, .25)], [la('oak_planks')]).parent = v
        M = mc.Mundo()
        for x in range(-6, 0):
            for y in range(-3, 3):
                for z in range(5):
                    if x in (-6, -1) or y in (-3, 2): M.pon(x, y, z, 'cherry_log' if x in (-6, -1) and y in (-3, 2) else 'white_concrete', **(dict(axis='y') if x in (-6, -1) and y in (-3, 2) else {}))
        for k in range(4):
            for x in range(-7, 1):
                for y in (-4 + k, 3 - k): M.pon(x, y, 5 + k, 'bricks')
        for z in range(5, 12):
            for x in (-3, -2, -1):
                for y in (-2, -1, 0, 1): M.pon(x, y, z, 'white_concrete' if z % 4 else 'light_blue_concrete')
        for x in (-3, -2, -1):
            for y in (-2, -1, 0, 1): M.pon(x, y, 12, 'bricks')
        v = grupo('iglesia'); M.malla('iglesiam', padre=v); cajas('cruzi', [(-1.5, 0, 14.4, .3, .3, 2.8), (-1.5, 0, 14.9, .3, 1.5, .3)], [li('orov', (255, 206, 40), .3, .2)]).parent = v; M = mc.Mundo(); M.pon(-1, -1, 0, 'oak_door', facing='west', half='lower', hinge='left', open='false', powered='false'); M.pon(-1, -1, 1, 'oak_door', facing='west', half='upper', hinge='left', open='false', powered='false')
        # charco: la lava que sigue por detras de la ola
        v = grupo('charco'); g = random.Random(6); tabla('charcom', [(-4.5 - 4 * k, g.uniform(-.3, .3), 1.5 - .1 * k, 4.1, 9.5 + 2.4 * k, 3.2 - .2 * k, 0) for k in range(8)], [E.lav.m]).parent = v
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente)
        for n in ('ola', 'valla', 'silla', 'iglesia', 'charco'): o = E.grupos[n]; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); o.location = (0, 0, -60)
        for o in E.ob + E.on + E.oc + E.op + [E.bl_, E.got]: o.hide_render = True
    def ola(E, x, t=0., y=0., charco=True, esc=(1, 1, 1), giro=0.):
        E.lav.en(t); o = E.grupos['ola']; o.location = (x, OFF['lava'] + y, 0); o.scale = esc; o.rotation_euler = (0, 0, rad(giro))
        if charco: E.grupos['charco'].location = (x, OFF['lava'] + y, 0)
    def cara(E, susto=0., mira=(0, 0), pena=0., parp=0., boca=0., gota=None, z=0.):
        """La lava tiene ojos. Solo se ven si se llama."""
        u = (3.9 + z) / 6.4; E.cl_.location = (-1.7 * math.sin(u * 2.9) + 3.7 * u ** 2.6 - .95 * u + .28 + 1.1 * max(0., z - 1.5), 0, 3.0 + z); E.cl_.scale = (1, 1.35, 1.35)
        for k, s in ((0, -1), (1, 1)):
            al = 1 + .25 * susto; E.ob[k].hide_render = E.on[k].hide_render = E.oc[k].hide_render = False; E.ob[k].location = (0, s * .85, 0); E.ob[k].scale.z = al; E.on[k].location = (.15, s * .85 + .30 * mira[0], .30 * mira[1]); E.oc[k].location = (.12, s * .9, .95 + .22 * susto + .1 * pena); E.oc[k].rotation_euler.x = -s * .42 * pena
            E.op[k].hide_render = parp < .04; E.op[k].scale.z = max(.02, 1.36 * al * parp); E.op[k].location = (.06, s * .85, .68 * al * (1 - parp))
        E.bl_.hide_render = boca < .05; E.bl_.scale = (1, 1, max(.1, boca)); E.bl_.location = (.1, 0, -1.25)
        E.got.hide_render = gota is None
        if gota is not None: E.got.location = (.2, 1.7, .9 - 1.9 * gota * gota)
