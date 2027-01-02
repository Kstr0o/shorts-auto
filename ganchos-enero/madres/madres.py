# La aldea donde las madres crecen al enfadarse: el pueblo de colores, el lago con forma de pie, la horda, el pie gigante y las nubes.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-ganchos', 'ganchos')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx, comun, ganchos
from mc import vacio
from seres import Q, rad
from comun import *
from ganchos import cajas, tabla, OFF, tiende

LA, CI = 2600., 3200.                                                            # el lago y las nubes, en y
DEDOS = ((1.02, .30, .125), (1.09, .075, .085), (1.06, -.115, .075), (1.00, -.285, .065), (.91, -.435, .058))   # x, y, radio; el pie mide 1,1 de largo


def pie(x, y):
    """Dentro de la huella de un pie derecho: talon en x = 0, dedos en x = 1."""
    a = ((x - .18) / .20) ** 2 + (y / .19) ** 2 < 1; b = ((x - .64) / .22) ** 2 + ((y + .03) / .36) ** 2 < 1; c = .15 < x < .65 and abs(y + .03) < .17 + .10 * (x - .15); return a or b or c or any(math.hypot(x - u, y - v) < r for u, v, r in DEDOS)


class Madres(ganchos.Banco):
    SIT = ('pueblo',)
    def construye(E):
        super().construye(); G = E.grupos; la = lambda n, **k: mc.material('block/' + n, **k); li = mc.liso; r = random.Random(3)
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        E.s.raiz.scale = (.80,) * 3; E.esc0['s'] = E.s.raiz.scale.copy()
        # orejas y gorro de cumpleanos de la madre
        cm = E.m.j['cab']; pi = li('orejam', (196, 138, 110), .85); cajas('orejas', [(1.3 * Q, s * 5.5 * Q, 2.6 * Q, 1.8 * Q, .8 * Q, 3. * Q) for s in (-1, 1)], [pi]).parent = cm
        E.gorro = vacio('gorro', cm, (0, 0, 10.4 * Q)); cajas('gorrom', [(0, 0, (k * 2 + 1) * Q, (6.4 - 1.5 * k) * Q, (6.4 - 1.5 * k) * Q, 2 * Q) for k in range(4)], [li('gorroa', (40, 200, 230), .8), li('gorrob', (255, 210, 40), .8)], [0, 1, 0, 1]).parent = E.gorro
        # el lago con forma de pie, a 30 bloques de largo
        M = mc.Mundo(); L = 34.; fo = lambda x, y: pie((x + 17) / L, y / L); ro = random.Random(5); libre = lambda x, y: None if fo(x + .5, y + .5) else not any(fo(x + a, y + b) for a in (-3, 0, 3) for b in (-3, 0, 3))
        prado(M, ro, libre, 40, 150, 0, hoja='oak')
        for _ in range(900):
            x, y = ro.randint(-28, 28), ro.randint(-20, 20)
            if M.b.get((x, y, -1), ('',))[0] == 'grass_block' and (x, y, 0) not in M.b: M.pon(x, y, 0, ro.choice(('short_grass',) * 3 + ('poppy', 'dandelion', 'orange_tulip')))
        v = grupo('lagopie', (0, LA, 0)); M.malla('lagopiem', padre=v); cajas('aguap', [(0, 0, -.34, 44, 30, .3)], [li('aguapm', (16, 128, 226), .08, .16)]).parent = v; cajas('fondop', [(0, 0, -2.1, 46, 32, .2)], [la('sand')]).parent = v
        v = grupo('barca'); tabla('barcam', [(0, 0, .10, 2.0, 1.1, .12, 0), (0, .52, .32, 2.1, .12, .42, 0), (0, -.52, .32, 2.1, .12, .42, 0), (1.02, 0, .32, .12, 1.1, .42, 0), (-1.02, 0, .32, .12, 1.1, .42, 0)], [la('oak_planks')]).parent = v
        # mesa con tarta y vela; olla con sopa; cuchara; el otro jarron
        v = grupo('mesa'); tabla('mesam', [(0, 0, .80, .9, 1.5, .10, 0)] + [(x, y, .38, .12, .12, .76, 0) for x in (-.36, .36) for y in (-.64, .64)], [la('oak_planks')]).parent = v; bloque('tarta', {(0, 0, 0): ('cake', dict(bites='0'))}, v, (-.5, -.5, .85)).scale = (1, 1, 1)
        cajas('vela', [(0, 0, 1.50, .07, .07, .32)], [li('velam', (250, 110, 170), .6)]).parent = v; E.llv = cajas('velal', [(0, 0, 0, .08, .08, .15)], [li('velaf', (255, 190, 60), .5, 9.)]); E.llv.parent = v; E.llv.location = (0, 0, 1.74)
        v = grupo('olla'); cajas('ollam', [(0, y, .42, .96 if abs(y) > .1 else .96, .12, .62) for y in (-.42, .42)] + [(x, 0, .42, .12, .84, .62) for x in (-.42, .42)] + [(0, 0, .14, .9, .9, .08)] + [(x, y, .06, .14, .14, .16) for x in (-.36, .36) for y in (-.36, .36)], [li('hierro', (70, 74, 86), .45)]).parent = v; cajas('ollas', [(0, 0, .62, .76, .76, .04)], [li('sopao', (255, 130, 20), .35, .5)]).parent = v
        v = grupo('cuchara'); cajas('cucharam', [(0, 0, -.30, .07, .07, .78), (0, 0, -.74, .20, .16, .14)], [li('maderac', (170, 108, 54), .8)]).parent = v
        az = li('jarro2', (250, 170, 30), .4); v = grupo('jarron2'); E.j2 = [cajas('jarb%d' % k, [q], [az]) for k, q in enumerate(((0, 0, .14, .30, .26, .28), (0, 0, .07, .18, .16, .14), (0, 0, .05, .14, .22, .10)))]; [setattr(o, 'parent', v) for o in E.j2]; E.j2[1].location = (.10, .34, 0); E.j2[1].rotation_euler = (.5, .9, .4); E.j2[2].location = (.22, -.28, 0); E.j2[2].rotation_euler = (.2, .1, 1.1); E.j2[0].rotation_euler = (1.35, 0, .3)
        # la horda: diez zombis y tres creepers que se mueven, y el resto copias en tres posturas
        E.zo = [bichos.Humano('zom%d' % k, 'entity/zombie/zombie') for k in range(10)]; E.cr = [bichos.Creeper('cre%d' % k) for k in range(3)]; [E.gente.__setitem__('z%d' % k, q) for k, q in enumerate(E.zo)]; [E.gente.__setitem__('k%d' % k, q) for k, q in enumerate(E.cr)]; E.esc0.update({k: q.raiz.scale.copy() for k, q in E.gente.items() if k not in E.esc0}); v = grupo('horda'); E.ho = []; C = []
        for k in range(4):
            col = bpy.data.collections.new('copia%d' % k); q = E.cr[0] if k == 3 else E.zo[0]; w = 32 * (k - 1) * (k < 3)
            q.anda(1., 1.) if k == 3 else q.zombi(k * 1.3, musI=(w, 2), musD=(-w, 2)); bpy.context.view_layer.update()
            for o in [q.raiz] + list(q.raiz.children_recursive):
                if o.type == 'MESH' and not o.hide_render: n = o.copy(); n.parent = None; n.matrix_world = o.matrix_world.copy(); col.objects.link(n)
            C.append(col)
        for k in range(190):
            o = bpy.data.objects.new('hor%d' % k, None); o.instance_type = 'COLLECTION'; o.instance_collection = C[k % 3 if k % 9 else 3]; E.sc.collection.objects.link(o); o.parent = v; E.ho.append((o, -6.5 - 1.15 * (k // 8) - r.uniform(0, .5), (k % 8 - 3.5) * 1.12 + r.uniform(-.25, .25), r.uniform(0, 6.283), r.uniform(-12, 12)))
        # el pie gigante: planta, dedos con las unas pintadas, tobillo y el bajo del vestido
        v = grupo('pata'); pg = li('pielg', (206, 148, 118), .8); ro_ = bpy.data.materials['rojov']; un = li('una', (255, 40, 120), .3)
        cajas('patam', [(-.6, 0, .75, 5.2, 3.3, 1.5)] + [(2.45, y, .50, 1.3, .78 if k else 1.0, 1.0) for k, y in enumerate((1.25, .36, -.42, -1.14))] + [(2.35, -1.78, .42, 1.0, .6, .84)] + [(-2.0, 0, 5., 2.4, 2.6, 8.)], [pg]).parent = v; cajas('unas', [(3.0, y, .92, .34, .44, .20) for y in (1.25, .36, -.42, -1.14)] + [(2.75, -1.78, .78, .3, .34, .18)], [un]).parent = v; cajas('bajo', [(-2.0, 0, 27, 9, 10, 36)], [ro_]).parent = v
        # la huella que deja, y los zombis planos
        v = grupo('huella'); tabla('huellam', [(7 * (a + .5) / 34 - 3.7, 7 * (b + .5) / 34, .03, 7 / 34, 7 / 34, .05, 0) for a in range(-1, 39) for b in range(-16, 17) if pie((a + .5) / 34, (b + .5) / 34)], [la('dirt')]).parent = v
        # el vestido como pared para trepar, con botones
        v = grupo('tela'); g = random.Random(8); tabla('telam', [(-1.0, y, z, 2. + .12 * ((y + 2 * z) % 3 == 0), 1., 1., 0) for y in range(-7, 8) for z in range(0, 64)], [la('red_wool')]).parent = v; cajas('botones', [(.25, 0, z, .34, 1.1, 1.1) for z in range(3, 64, 5)], [li('boton', (255, 214, 50), .4)]).parent = v
        # mar de nubes
        v = grupo('mar', (0, CI, 0)); g = random.Random(12); bn = li('nubeb', (255, 255, 255), .95, .12); C = []
        for _ in range(230):
            a, d = g.uniform(0, 6.283), 5.5 + 42 * g.random() ** .7; C.append((d * math.cos(a), d * math.sin(a), g.uniform(-3.4, -1.6) - .03 * d, g.uniform(4, 11), g.uniform(4, 11), g.uniform(1.4, 3.2)))
        cajas('marm', C, [bn]).parent = v
        v = grupo('anillo'); g = random.Random(4); cajas('anillom', [(d * math.cos(a), d * math.sin(a), g.uniform(-1.5, 1.5), g.uniform(3, 8), g.uniform(3, 8), g.uniform(1.2, 2.4)) for a, d in ((g.uniform(0, 6.283), g.uniform(5, 15)) for _ in range(60))], [bn]).parent = v
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); [setattr(o, 'hide_render', True) for o in [E.gorro] + list(E.gorro.children)]
        for n in ('mesa', 'olla', 'cuchara', 'jarron2', 'barca', 'pata', 'huella', 'tela', 'anillo'): o = E.grupos[n]; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); o.location = (0, 0, -60)
    def fiesta(E): [setattr(o, 'hide_render', False) for o in [E.gorro] + list(E.gorro.children)]
    def avanza(E, t, x=0., o=OFF['pueblo'], v=1.5):
        """La horda entera, a saltitos hacia +x."""
        for q, a, b, f, g in E.ho: w = math.sin(t * 9 + f); q.location = (a + x + v * t, o + b, .07 * abs(w)); q.rotation_euler = (rad(5 * w), rad(4), rad(g))
