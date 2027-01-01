# La aldea donde te despiertas en el cuerpo de otro: la calle de olvido, una gallina con tu pelo y tus ojos, y tu cuerpo con el hacha.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-olvido', 'olvido', 'historia-reloj', 'reloj', 'historia-pensar', 'pensar')]
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import mc, seres, bichos, olvido, comun
from mc import vacio
from seres import Q, rad, placa
from comun import *
from miedo import cajas
import miedo
from reloj import Vaca
from sillas import tabla
from mentira import Motas
from olvido import luce, camino

S = Vector((300, 240, 40))                                                      # el trozo de tierra donde escribes


class Gallina(miedo.Gallina):
    """La gallina del juego; con tuya=True lleva tu pelo, tus cejas y tus ojos."""
    def __init__(s, nombre='gallina', tuya=False):
        s.tu = None; super().__init__(nombre); cab = s.j['cab']
        if not tuya: return
        [setattr(o, 'hide_render', True) for o in s.oj + s.br + s.cej]; s.fuera = s.oj + s.br + s.cej
        pe = [mc.liso('pelog%d' % k, c, .95) for k, c in enumerate(((58, 38, 20), (46, 30, 16), (72, 48, 26)))]; r = random.Random(2)
        L = [(x, y, 6.25, 1.05, 1.05, .9 + .5 * r.random()) for x in (-1.1, -.1, .9, 1.7) for y in (-2, -1, 0, 1, 2)] + [(x, sg * 2.35, z, 1.05, .6, 1.05) for sg in (-1, 1) for x, z in ((-1.1, 5.4), (-.1, 5.4), (.9, 5.4), (-1.1, 4.4), (-.1, 4.5))] + [(-1.75, y, z, .6, 1.05, 1.05) for y in (-2, -1, 0, 1, 2) for z in (5.4, 4.4, 3.4)] + [(2.15, y, 5.5, .5, 1.05, .9) for y in (-2, 2)]
        o = cajas(nombre + 'pelo', [tuple(q * Q for q in l) for l in L], pe); o.parent = cab; bl, iv, ce = mc.liso(nombre + 'bla', (250, 250, 250), .3, .25), mc.liso(nombre + 'iri', (74, 54, 138), .4, .15), mc.liso(nombre + 'cej', (40, 26, 12), .9); s.tu = []
        for k in (-1, 1): b = placa(nombre + 'b%d' % k, 1.5, 1.4, bl, cab, (2.02 * Q, 1.25 * k * Q, 4.3 * Q), .25); i = placa(nombre + 'i%d' % k, .8, 1.4, iv, cab, (2.02 * Q, 1. * k * Q, 4.3 * Q), .4); c = placa(nombre + 'c%d' % k, 1.9, .5, ce, cab, (2.02 * Q, 1.25 * k * Q, 5.35 * Q), .7); p = placa(nombre + 'pa%d' % k, 1.6, 1.5, mc.liso(nombre + 'pp', (232, 226, 214), .9), cab, (2.02 * Q, 1.25 * k * Q, 4.3 * Q), .5); s.tu.append((b, i, c, p, k))
        s.cara()
    def arreglar(s):
        if s.tu: [setattr(o, 'hide_render', True) for o in s.fuera]
    def cara(s, susto=0., pena=0., parp=0., mira=0., enfado=0., **_):
        if not s.tu: return super().cara(enfado=0.)
        for b, i, c, p, k in s.tu: a = 1 + .7 * susto; b.scale.z = a; i.scale.z = min(1.15, a); i.location.y = (1. * k + .35 * mira) * Q; z = (4.3 + .2 * susto) * Q; b.location.z = i.location.z = z; c.location.z = (5.3 + .75 * susto + .2 * pena - .15 * enfado) * Q; c.rotation_euler.x = k * rad(-26 * pena + 24 * enfado); p.hide_render = parp < .05; p.scale.z = max(.05, parp * a); p.location.z = z + (1 - parp) * .7 * a * Q


class Cuerpos(olvido.Olvido):
    def construye(E):
        super().construye(); G = E.grupos; r = random.Random(3); la = lambda n: mc.material('block/' + n)
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        E.w, E.g = Vaca(), Gallina('tug', True); E.h = [Gallina('ga%d' % k) for k in range(3)]; E.gente.update(w=E.w, g=E.g, h=E.h[0], i=E.h[1], j=E.h[2])
        for n in 'wghij': q = E.gente[n]; q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + (camino(x, y) if z < .5 and x < 100 else 0), giro)
        # sombrero de paja de la vaca y la hierba en la boca del granjero
        pj = [mc.liso('paja%d' % k, c, .95) for k, c in enumerate(((222, 186, 96), (202, 164, 78)))]; E.som = cajas('sombrero', [(-1 * Q, 0, 4.4 * Q, 15 * Q, 15 * Q, 1 * Q), (-1 * Q, 0, 6 * Q, 8.4 * Q, 8.4 * Q, 3 * Q), (-1 * Q, 0, 5.1 * Q, 8.8 * Q, 8.8 * Q, .8 * Q)], pj + [mc.liso('cinta', (170, 50, 40), .8)], [0, 1, 2]); E.som.parent = E.w.j['cab']
        ve = [mc.liso('hierb%d' % k, c, .9) for k, c in enumerate(((96, 156, 60), (120, 180, 74)))]; E.hib = cajas('hierbaboca', [(5.2 * Q, (k - 3) * .8 * Q, (1.0 + .5 * (k % 2)) * Q, 3.4 * Q, .5 * Q, .5 * Q) for k in range(7)], ve); E.hib.parent = E.f.j['cab']
        # el hacha en tu mano y la sonrisa de tu cara
        E.hac = vacio('hacha'); item('hacham', 'item/iron_axe', E.hac, 1.2, (4.5, 12.), 0); cb = E.s.j['cab']; ng, di = mc.liso('bocas', (40, 14, 16), .9), mc.liso('dientes', (246, 244, 236), .4, .1)
        E.son = vacio('sonrisa', cb, (4.06 * Q, 0, 1.45 * Q)); cajas('sonm', [(0, (k - 3) * .8 * Q, .16 * (abs(k - 3) ** 1.6) * Q, .3 * Q, .84 * Q, (1.5 - .22 * abs(k - 3)) * Q) for k in range(7)] + [(.1 * Q, (k - 2) * .8 * Q, (.35 + .14 * abs(k - 2) ** 1.6) * Q, .3 * Q, .72 * Q, .62 * Q) for k in range(5)], [ng, di], [0] * 7 + [1] * 5).parent = E.son
        # el cartel: SUNDAY y un pollo asado; y el mismo con un pan
        for n, tx in (('cartel', 'item/cooked_chicken'), ('cartelpan', 'item/bread')):
            v = grupo(n); tabla(n + 'm', [(0, 0, 0, .10, 1.9, 1.5, 0)] + [(0, y, 0, .14, .12, 1.62, 1) for y in (-.95, .95)] + [(0, 0, z, .14, 2.02, .12, 1) for z in (-.75, .75)] + [(-.02, y, -1.5, .12, .14, 1.6, 1) for y in (-.7, .7)], [la('birch_planks'), la('spruce_planks')]).parent = v
            o = letras(n + 'l', 'SUNDAY', .046, (52, 30, 18), v, 0); o.location = (.065, 0, .44); w = vacio(n + 'i', v, (.10, 0, -.20)); w.rotation_euler.z = rad(90); item(n + 'im', tx, w, .95, (8, 8), 0)
        # la tierra donde escribes
        C = mc.Mundo(); [C.pon(x, y, -1, 'dirt' if max(abs(x), abs(y)) < 3 else 'grass_block', **({} if max(abs(x), abs(y)) < 3 else dict(snowy='false'))) for x in range(-6, 7) for y in range(-6, 7)]
        for x, y, f in ((-4, 2, 'dandelion'), (4, 3, 'poppy'), (-3, -4, 'short_grass'), (-4, -2, 'short_grass'), (3, -4, 'oxeye_daisy'), (-5, 4, 'short_grass')): C.pon(x, y, 0, f)
        v = grupo('tierra', S); C.malla('tierram', padre=v).location = (-.5, -.5, 0); E.esc = grupo('escrito', S); E.let2 = []; ne = mc.liso('surco', (44, 26, 16), .98); x0 = 0.
        for k, c in enumerate("IT'SME"):
            o = letras('su%d' % k, c, .105, (44, 26, 16), E.esc); o.data.materials[0] = ne; o.rotation_euler = (0, rad(-90), 0); E.let2.append(o)
        for o, (x, y) in zip(E.let2, ((-.52, -.95), (-.52, -.36), (-.52, .06), (-.52, .52), (.50, -.36), (.50, .42))): o.location = (x, y, .012)
        # la sombra de gallina en la pared
        px = ['..........', '.......##.', '......####', '......####', '......###.', '#.....###.', '##...####.', '##########', '.########.', '..######..', '...####...', '....#.#...', '....#.#...', '...##.##..']; E.smb = grupo('sombrag'); cajas('sombragm', [(0, (j - 4.5) * .30, (13 - i) * .30 + .15, .012, .30, .30) for i, f in enumerate(px) for j, q in enumerate(f) if q == '#'], [mc.liso('sombran', (10, 8, 14), 1.)], ).parent = E.smb
        # mesa larga, bancos, panes y el asado
        ma = [la('oak_planks'), la('spruce_planks')]; v = grupo('mesa'); tabla('mesam', [(0, 0, .80, 1.0, 4.2, .12, 0)] + [(a * .36, b * 1.8, .37, .14, .14, .74, 1) for a in (-1, 1) for b in (-1, 1)], ma).parent = v; v = grupo('mesita'); tabla('mesitam', [(0, 0, .80, .9, 1.5, .12, 0)] + [(a * .34, b * .6, .37, .13, .13, .74, 1) for a in (-1, 1) for b in (-1, 1)], ma).parent = v
        v = grupo('percha'); tabla('percham', [(0, 0, 1.44, .16, 3.6, .14, 0), (0, 0, .80, .12, 3.6, .12, 0)] + [(0, y, .72, .18, .18, 1.5, 1) for y in (-1.7, 0, 1.7)], ma).parent = v; v = grupo('tabur'); tabla('taburm', [(0, 0, .50, .62, .62, .10, 0), (0, 0, .24, .46, .46, .44, 1)], ma).parent = v; E.pnes = []
        for k in range(6): o = vacio('pane%d' % k); item('panem%d' % k, 'item/bread', o, .62, (8, 8), 0); G['pane%d' % k] = o; E.pnes.append(o)
        v = E.asa = grupo('asado'); cajas('plato', [(0, 0, .02, .62, .62, .04), (0, 0, .045, .70, .70, .02)], [mc.liso('loza', (240, 240, 244), .2, .05)]).parent = v; w = vacio('pollo', v, (0, 0, .22)); w.scale = (.68,) * 3; w.rotation_euler.z = rad(90); item('pollom', 'item/cooked_chicken', w, .9, (8, 8), 0); E.pol_ = w
        E.bab = cajas('babero', [(2.15 * Q, 0, -1.6 * Q, .5 * Q, 5.4 * Q, 4.6 * Q), (2.2 * Q, 0, .6 * Q, .6 * Q, 7.6 * Q, .9 * Q)], [mc.liso('bab', (250, 250, 252), .9, .1)]); E.bab.parent = E.s.j['tor']; E.bab.location.z = 10 * Q; G['babero'] = E.bab
        a = np.random.default_rng(3); E.pr = a.uniform(0, 1, (26, 4)); E.plu = Motas('plumas', 26, mc.liso('pluma', (250, 250, 250), .9, .15)); E.lag = Motas('lagr', 10, mc.liso('lagrm', (120, 196, 255), .12, .5)); E.sueltos += [E.plu, E.lag]
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); E.arma('hacha' in ver and 's' in gente); E.sonrie(0); E.bab.hide_render = not ('babero' in ver and 's' in gente); E.ens(E.som, 'sombrero' in ver and 'w' in gente); E.hib.hide_render = not ('hierba' in ver and 'f' in gente); E.escribe(6 if 'escrito' in ver else 0)
        for n in ('cartel', 'cartelpan', 'mesa', 'mesita', 'tabur'): E.grupos[n].rotation_euler = (0, 0, 0)

    # ---------- ayudas ----------
    def arma(E, si): [setattr(o, 'hide_render', not si) for o in E.hac.children_recursive]
    def empuna(E, lado=0., fuera=(0, 0, 0), g=0.):
        """El hacha en tu mano derecha, de plano hacia la camara (que mira desde +x, girada g): mango vertical y filo hacia fuera. lado: cuanto se tumba, en grados, hacia la izquierda de la imagen."""
        c, s, a = math.cos(rad(g)), math.sin(rad(g)), rad(45 + lado); y = Vector((-s, c, 0)); z = Vector((0, 0, 1)); r = y * math.cos(a) + z * math.sin(a); u = z * math.cos(a) - y * math.sin(a); n = (-u).cross(r)
        E.hac.matrix_world = Matrix.Translation(E.mano(E.s, 'D') + Vector(fuera)) @ Matrix((r, n, -u)).transposed().to_4x4()
    def sonrie(E, k):
        """Sonrisa de dientes, de 0 a 1."""
        for o in E.son.children: o.hide_render = k < .03
        E.son.scale = (1, max(.05, .35 + .65 * k), max(.05, k))
    def escribe(E, k):
        """Las letras salen de una en una: k de 0 a 6."""
        for i, o in enumerate(E.let2): o.scale = (1, 1, 1); o.hide_render = k <= i
    def a_gatas(E, n, x, y, g, t, f=0., **p):
        """Un aldeano a cuatro patas, pastando."""
        q = E.gente[n]; w = math.sin(t * 5 + f); q.en(x, y, 0, g); q.pose(**{**dict(cuerpo=84, alto=-2.2, musI=(84 + 8 * w, 4), musD=(84 - 8 * w, 4), braI=(88 - 8 * w, 4), braD=(88 + 8 * w, 4), antI=4, antD=4, cab=(-52 + 5 * w, 0)), **p})
    def de_pie(E, x, y, g, t, **p):
        """La vaca sobre las patas de atras; las de delante son los brazos."""
        w = E.w; a = math.sin(t * 9); w.en(x, y, 0, g); w.pose(**{**dict(p0=(40 + 20 * a, 20), p1=(40 - 20 * a, 20), p2=(0, 0), p3=(0, 0)), **p}); w.cad.rotation_euler = (0, rad(-78), 0); w.cad.location.z = 1.18 + .02 * a
        for k in ('p2', 'p3'): w.j[k].rotation_euler.y += rad(78)
        w.j['cab'].rotation_euler.y = rad(70)
    def pica(E, n, x, y, g, t, f=0., **p):
        """Un aldeano que anda como una gallina: codos fuera y cabezazos."""
        q = E.gente[n]; c = (t * 2.2 + f) % 1; b = en(c, 0, .18) * (1 - en(c, .3, .55)); q.en(x, y, 0, g); q.pose(**{**dict(tor=(14 + 30 * b, 0), cab=(-16 + 14 * b, 0), braI=(-34, 40), antI=100, braD=(-34, 40), antD=100, musI=(14, 4), musD=(-10, 4)), **p})
    def gallo(E, n, x, y, g, t, v=0., z=0., **p): a = math.sin(t * 24); q = E.gente[n]; q.en(x, y, z, g); q.pose(**{**dict(pI=34 * a * v, pD=-34 * a * v, ala=6 + 50 * abs(a) * v, cab=4 * math.sin(t * 5)), **p})
    def plumas(E, t, c, k=1., e=1.):
        """Plumas que saltan alrededor de c y caen despacio."""
        r = E.pr; f = (t * .9 + r[:, 0]) % 1; a = r[:, 1] * 6.283 + f * 2; E.plu.pon(np.array(c) + e * np.stack([np.cos(a) * (.2 + .7 * f * r[:, 2]), np.sin(a) * (.2 + .7 * f * r[:, 2]), .7 * np.sin(f * 2.2) - .5 * f + .2 * r[:, 3]], 1), np.where((r[:, 3] < k)[:, None], np.array((.03, .075, .03)) * e, 0.))
    def llora(E, t, q, k=1.):
        bpy.context.view_layer.update(); M = q.j['cab'].matrix_world; P, T = [], []
        for i in range(10): f = (t * 1.1 + i * .31) % 1; P.append(M @ Vector((2.5 * Q, (1.5 if i % 2 else -1.5) * Q, (3.6 - 5. * f) * Q))); T.append((.035 * k * (1 - .3 * f),) * 3)
        E.lag.pon(np.array(P), np.array(T))
