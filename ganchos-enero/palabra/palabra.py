# La aldea donde solo tienes una palabra al dia: la calle de olvido, bocadillos, el contador encima de cada cabeza, el creeper y tu cuarto lleno de palabras tachadas.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-olvido', 'olvido')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, olvido, comun, miedo, efectos as fx
from mc import vacio
from seres import Q, rad, placa
from comun import *
from miedo import cajas
from sillas import tabla
from olvido import luce, camino, W

MUCHAS = ('SORRY', 'MOVE', 'BREAD', 'RUN', 'CAREFUL', 'DUCK', 'OOPS', 'BEHIND', 'JUMP', 'HEY', 'BANG', 'GREEN', 'LOOK', 'HISS', 'NO', 'HELP', 'WAIT', 'PLEASE', 'HIDE', 'UH')


class Palabra(olvido.Olvido):
    def construye(E):
        super().construye(); G = E.grupos; la = lambda n, **k: mc.material('block/' + n, **k); li = mc.liso
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        al = seres.Aldeano; E.v, E.h, E.e = al('sabia', 'librarian'), al('pastora', 'shepherd'), al('herrero', 'armorer'); E.g, E.c, E.o = miedo.Gallina('gal'), bichos.Creeper('crp'), seres.Golem('gol'); E.cc = bichos.Creeper('crp2'); E.gente.update(v=E.v, h=E.h, e=E.e, g=E.g, c=E.c, o=E.o, d=E.cc); bichos.tenir(E.c)
        for n in 'vhegcod': q = E.gente[n]; q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + (camino(x, y) if z < .5 and x < 100 else 0), giro)
        T = lambda n, L, m, p: tabla(n, [tuple(v * Q for v in l[:6]) + (l[6],) for l in L], m).__setattr__('parent', p)
        # bocadillos: papel blanco con borde negro de pixeles y un pico
        bl, ne = li('papel', (250, 250, 246), .9, .35), li('borde', (22, 20, 26), .9); E.bo = {}
        for t in ('HI', 'YOU.', 'SHOULD.', 'HAVE.', 'SAID.', 'SOMETHING.', '...'):
            n = 'b_' + t; v = grupo(n); px = .075; l = letras(n + 'l', t, px, (22, 20, 26), v); l.location = (.05, 0, .47); w = max(c.co.y for c in l.data.vertices) - min(c.co.y for c in l.data.vertices); w, h = w + .30, .80; L = [(0, 0, .45, .05, w, h - .12), (0, 0, .45, .05, w + .12, h - .24), (0, -.06, -.02, .05, .20, .14), (0, -.12, -.12, .05, .10, .10)]
            cajas(n + 'p', L, [bl]).parent = v; B = [(-.02, 0, .45, .04, w + .14, h + .02), (-.02, 0, .45, .04, w + .26, h - .12), (-.02, -.06, -.04, .04, .34, .18), (-.02, -.12, -.14, .04, .24, .18)]; cajas(n + 'b', B, [ne]).parent = v; E.bo[t] = v
        # contadores de palabras: 1 o 0
        def num(n, t, rgb, px=.085): v = grupo(n); letras(n + 'l', t, px, rgb, v, 1.5); w = letras(n + 's', t, px, (20, 14, 16), v); w.location = (-.014, .04, -.045); return v
        E.uno = [num('uno%d' % k, '1', (120, 255, 90)) for k in range(8)]; E.cero = [num('cero%d' % k, 'O', (255, 74, 52)) for k in range(3)]
        # explosion del creeper
        g = np.random.default_rng(5); n = 90; an = g.uniform(0, 2 * math.pi, n); ra = 1.3 * np.sqrt(g.uniform(0, 1, n)); E.sal = fx.Estallido('salta', ['dirt' for i in range(n)], np.stack([ra * np.cos(an), ra * np.sin(an), g.uniform(0, .8, n)], 1), np.stack([np.cos(an) * g.uniform(1, 6, n), np.sin(an) * g.uniform(1, 6, n), g.uniform(2, 9, n)], 1), g.choice((.55, .34, .2), n, p=(.08, .32, .60)), 5, 15., suelo=0., giro=6.); E.sP = E.sal.P.copy()
        m = 11; an = g.uniform(0, 2 * math.pi, m); E.bola = fx.Polvo('bola', m, np.stack([1.1 * np.cos(an), 1.1 * np.sin(an), g.uniform(.3, 2, m)], 1), np.zeros((m, 3)), 3.3, .55, (255, 214, 160), 9, 1., 5., ['explosion_%d' % q for q in range(16)], 0); E.bP = E.bola.P.copy(); E.sueltos += [E.sal.c, E.bola.s]
        # panadero: gorro, hollin, vendas y muleta
        bn, ho = la('white_wool'), li('hollin', (24, 22, 24), .95); E.gor = vacio('gorrop', E.p.j['cab']); T('gorpm', [(0, 0, 8.6, 9.4, 9.4, 2.2, 0), (0, 0, 11.6, 11, 11, 4.4, 0)], [bn], E.gor); E.ven = vacio('vendas', E.p.j['cab']); T('venm', [(0, 0, 7.2, 9.4, 9.4, 1.8, 0), (.2, 1.6, 5., 9.5, 3.4, 1.2, 0), (-1, 0, 9.4, 7, 9.3, 1.2, 0)], [bn], E.ven); T('venb', [(0, 0, -2.4, 4.8, 4.8, 3.2, 0)], [bn], vacio('venbr', E.p.j['braI'])); E.vbr = bpy.data.objects['venbr']
        r = random.Random(3); E.hol = [placa('hol%d' % k, 1.1, 1.1, ho, E.p.j['cab'], (4 * Q, a * Q, b * Q), .18) for k, (a, b) in enumerate(((-3.5, 1.5), (-2.5, .5), (3.4, 5.5), (2.4, 6.5), (3.5, .5), (-3.5, 5.5)))] + [placa('holt%d' % k, 1.6, 1.6, ho, E.p.j['tor'], (3.6 * Q, r.uniform(-3, 3) * Q, r.uniform(-4, 10) * Q), .2) for k in range(7)]
        E.mul = grupo('muleta'); T('mulm', [(0, 0, 9, 1.3, 1.3, 18, 0), (0, 0, 18.6, 1.6, 5.4, 1.6, 0), (0, 0, 12, 1.5, 3.4, 1.2, 1)], [la('spruce_planks'), la('oak_planks')], E.mul)
        E.baz = vacio('hogaza', None); G['hogaza'] = E.baz; item('hogazam', 'item/bread', E.baz, .74, (8, 8), 0)
        # la pared de las palabras: muchas tachadas
        ca, ro = bpy.data.materials['carbon'], li('tacha', (196, 40, 34), .9); E.pal_ = grupo('palabras'); r = random.Random(8); k = 0; E.tac = []
        for i in range(7):
            for j in range(4):
                y, z = (j - 1.5) * 1.45 + .6 * (i % 2) - .2 + r.uniform(-.1, .1), .55 + i * .62 + r.uniform(-.05, .05)
                if abs(y - .2) < .95 and 1.5 < z < 2.6: continue
                t = MUCHAS[k % len(MUCHAS)]; o = letras('pa%d' % k, t, .034, (22, 20, 24), E.pal_); o.data.materials[0] = ca; o.location = (W.x - 2.985, W.y + y, W.z + z); gi = rad(r.uniform(-8, 8)); o.rotation_euler = (gi, 0, 0); w = max(c.co.y for c in o.data.vertices) * 2 + .1; q = cajas('ta%d' % k, [(0, 0, 0, .012, w, .034)], [ro]); q.parent = E.pal_; q.location = o.location + Vector((.006, 0, .0)); q.rotation_euler = (gi + rad(r.uniform(-6, 6)), 0, 0); E.tac.append(q); k += 1
        E.cir = grupo('circulo'); an = [i * math.pi / 12 for i in range(24)]; cajas('cirm', [(0, .62 * math.cos(a), .36 * math.sin(a), .014, .10, .07) for a in an], [ro]).parent = E.cir; E.cir.location = (W.x - 2.97, W.y + .2, W.z + 2.05)
        v = grupo('mesa'); T('mesm', [(0, 0, 13, 15, 34, 2, 0)] + [(a, b, 6, 2, 2, 12, 1) for a in (-6, 6) for b in (-15, 15)], [la('oak_planks'), la('spruce_planks')], v); r = random.Random(4); E.hojas = [cajas('hoj%d' % k, [(0, 0, 0, .30, .24, .012), (.0, .0, .007, .20, .02, .004), (.06, .02, .007, .02, .12, .004)], [li('hojb%d' % k, (246, 242, 226), .9, .05), ca], [0, 1, 1]) for k in range(16)]; E.grh = grupo('hojas'); [setattr(o, 'parent', E.grh) for o in E.hojas]
        for k, o in enumerate(E.hojas): o.location = (r.uniform(-1.5, 1.9), r.uniform(-1.6, 1.6), .012 + .004 * k); o.rotation_euler = (0, 0, r.uniform(0, 6.2))
        E.plu = grupo('pluma'); item('plumam', 'item/feather', E.plu, .52, (3, 13), 45)
    def base(E, amb, ver=(), gente=(), herido=False):
        super().base(amb, ver, gente); bichos.tinte(E.c); E.o.ver('o' in gente)
        for o in [E.ven, E.vbr]: E.ens(o, herido and 'p' in gente)
        for o in E.hol: o.hide_render = not (herido and 'p' in gente)
        E.ens(E.gor, 'p' in gente and not herido); [setattr(v, 'location', (0, 0, -60)) for v in [*E.bo.values(), *E.uno, *E.cero, E.mul, E.baz, E.plu]]; [setattr(v, 'rotation_euler', (0, 0, 0)) for v in (E.mul, E.baz, E.plu)]; E.baz.parent = None; E.gente['c'].raiz.scale = (1, 1, 1)

    # ---------- ayudas ----------
    def encara(E, o, p, e=1.): c = E.cam.location; o.location = p; o.rotation_euler = (0, 0, math.atan2(c[1] - p[1], c[0] - p[0])); o.scale = (max(.001, e),) * 3
    def sobre(E, s, dz=.3, act=True):
        if act: bpy.context.view_layer.update()
        h = s.j['cab'].matrix_world @ Vector((0, 0, 8 * Q)); return Vector((h.x, h.y, h.z + dz))
    def cuenta(E, k, s, n=1, e=.9, dz=.38, pop=0., act=True):
        """El 1 (o el 0) encima de la cabeza de s; el otro se esconde."""
        for v in (E.cero if n else E.uno)[k:k + 1]: v.location = (0, 0, -60)
        E.encara((E.uno if n else E.cero)[k], E.sobre(s, dz, act), e * (1 + .35 * pop))
    def dice(E, t, s, k=1., dx=.0, dy=.55, dz=.42, e=1.):
        """El bocadillo con la palabra t, al lado de la cabeza de s. k: cuanto ha salido."""
        p = E.sobre(s, dz); E.encara(E.bo[t], p + Vector((dx, dy, 0)), e * max(.001, k))
    def pan_en(E, s, n='D'): E.baz.parent = None; E.baz.location = E.mano(s, n) + Vector((.05, 0, .10)); g = s.raiz.rotation_euler.z; E.baz.rotation_euler = (rad(80), 0, g + rad(90))
    def boom(E, t, c, e=1.): P = np.array(c); E.sal.P = E.sP * e + P; E.sal.en(t); E.bola.P = E.bP * e + P; E.bola.en(E.cam, t)
