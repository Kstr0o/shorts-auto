# La aldea donde, si uno se hace dano, lo sienten todos: la calle de olvido, forrada de lana, y la ultima casa, con un viejo y dos sillas.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-olvido', 'olvido')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, olvido
from mc import vacio
from seres import Q, rad, placa
from comun import *
from miedo import cajas
from sillas import tabla
from mentira import Motas
from bichos import tenir, tinte
from olvido import luce, camino

D = Vector((300, 180, 40))                                                      # la ultima casa, por dentro
LANAS = ('white_wool', 'pink_wool', 'light_blue_wool', 'yellow_wool', 'white_wool')


class Dolor(olvido.Olvido):
    def construye(E):
        super().construye(); G = E.grupos; r = random.Random(7); la = lambda n: mc.material('block/' + n)
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        # la lana: fachadas, suelo, puerta y el panadero
        C = mc.Mundo()
        for c in (0, 10, -10):
            for y in range(-3, 4):
                for z in range(4):
                    if (y == 0 and z < 2) or (z == 3 and abs(y) > 2): continue
                    C.pon(-7, c + y, z, LANAS[(y + 2 * z + c) % 5])
        g = grupo('lanacasa'); C.malla('lanacasam', padre=g); g.location = (-.55, 0, 0); C = mc.Mundo()
        for x in range(-6, 13): [C.pon(x, y, -1, LANAS[(x * 2 + y * 3) % 5]) for y in range(-2, 2)]
        C.malla('lanasuelom', padre=grupo('lanasuelo', (0, 0, .05))); E.lp = grupo('lanapuerta'); tabla('lanapuertam', [(-6.88, .5, 1., .34, 1.06, 2.04, 0), (-6.70, .5, .55, .05, 1.10, .16, 1), (-6.70, .5, 1.45, .05, 1.10, .16, 1)], [la('white_wool'), la('pink_wool')]).parent = E.lp
        E.ov = vacio('ovillo', E.p.cad); G['ovillo'] = E.ov; tabla('ovillom', [(0, 0, .02, 1.16, 1.16, 1.20, 0), (-.26, 0, 1.06, .62, .96, .84, 0), (-.06, 0, 1.45, .70, 1.0, .18, 0), (.22, 0, .64, .36, .98, .16, 0), (.06, .42, 1.06, .36, .14, .84, 0), (.06, -.42, 1.06, .36, .14, .84, 0), (0, 0, .34, 1.20, 1.20, .14, 1), (0, 0, -.18, 1.20, 1.20, .14, 2), (-.26, 0, 1.18, .68, 1.02, .12, 1)], [la('white_wool'), la('pink_wool'), la('light_blue_wool')]).parent = E.ov
        E.coj = []; E.rol = []
        for k, (q, c) in enumerate(((E.s, 'light_blue_wool'), (E.b, 'yellow_wool'), (E.f, 'pink_wool'), (E.p, 'white_wool'))): o = vacio('coj%d' % k, q.cad); tabla('cojm%d' % k, [(0, 0, .28, .80, .96, .52, 0), (0, 0, .60, .50, .70, .12, 0)], [la(c)]).parent = o; G['coj%d' % k] = o
        for k, c in enumerate(('pink_wool', 'light_blue_wool', 'yellow_wool')): o = grupo('rollo%d' % k); tabla('rollom%d' % k, [(0, 0, 0, .62, .62, .62, 0)], [la(c)]).parent = o; E.rol.append(o)
        # cactus
        C = mc.Mundo(); C.pon(0, 0, 0, 'cactus', age='0'); E.cac = grupo('cactus'); C.malla('cactusm', padre=E.cac).location = (-.5, -.5, 0)
        E.tie = grupo('tiesto'); C.malla('tiestom', padre=E.tie).location = (-.5, -.5, .5); cajas('tiestob', [(0, 0, .25, .84, .84, .5), (0, 0, .46, 1., 1., .14)], [mc.liso('barro', (178, 92, 58), .8)]).parent = E.tie
        # la ultima casa
        C = mc.Mundo()
        for x in range(-4, 5):
            for y in range(-4, 4):
                C.pon(x, y, -1, 'spruce_planks'); C.pon(x, y, 4, 'dark_oak_planks')
                for z in range(4):
                    if x == -4 or y in (-4, 3): C.pon(x, y, z, *(('spruce_log',) if (x == -4 and y in (-4, 3)) else ('cobblestone',) if z == 0 else ('oak_planks',)), **(dict(axis='y') if x == -4 and y in (-4, 3) else {}))
        for y in (-1, 0): C.quita(-4, y, 2); C.quita(-4, y, 1)
        g = grupo('ultima', D); C.malla('ultimam', padre=g); ma = [mc.material('block/oak_planks'), mc.material('block/spruce_planks')]; tabla('mesa', [(0, 0, .80, 1.0, 1.5, .12, 0)] + [(a * .38, b * .60, .37, .13, .13, .74, 1) for a in (-1, 1) for b in (-1, 1)], ma).parent = (v := grupo('mesa', D + Vector((-1., 0, 0))))
        cajas('tazas', [(.12, sg * .44, .94, .17, .17, .16) for sg in (-1, 1)] + [(.12, sg * .44 + .11, .94, .05, .05, .10) for sg in (-1, 1)], [mc.liso('taza', (226, 232, 240), .3, .05)]).parent = v
        L = [(.02, 0, .25, .82, .80, .42, 0), (.02, 0, .49, .92, .90, .08, 1), (-.40, 0, .92, .07, .66, .16, 0), (-.40, 0, 1.18, .07, .66, .16, 0)] + [(-.40, .39 * k, .66, .12, .12, 1.32, 1) for k in (-1, 1)]; E.sil = []
        for k in range(8): v = grupo('silla%d' % k); tabla('sillam%d' % k, L, [mc.material('block/birch_planks'), ma[1]]).parent = v; E.sil.append(v)
        g = grupo('cuadro', D); pm = [mc.liso('marcoc', (120, 78, 40), .7), mc.liso('lienzo', (206, 190, 158), .9)]; cajas('cuadrom', [(-2.97, 1.55, 2.25, .06, .98, 1.18), (-2.93, 1.55, 2.25, .04, .80, 1.0)], pm, [0, 1]).parent = g; E.ret = vacio('retrato', g, (-2.90, 1.55, 2.30))
        K = dict(p=(183, 126, 102), c=(238, 238, 234), o=(20, 20, 24), v=(0, 130, 30), r=(200, 90, 120), n=(160, 104, 84)); px = ['.cccccc.', 'cccccccc', 'cppppppc', 'cpoppopc', 'cppnnppc', '.ppnnpp.', '..rnnr..', 'rrrrrrrr', 'rrrrrrrr']; mt = {k: mc.liso('ret' + k, c, .9) for k, c in K.items()}; ks = list(mt)
        q = [(j, i, c) for i, f in enumerate(px) for j, c in enumerate(f) if c != '.']; cajas('retratom', [(0, (j - 3.5) * .09, (4 - i) * .09, .03, .09, .09) for j, i, c in q], [mt[k] for k in ks], [ks.index(c) for *_, c in q]).parent = E.ret
        # el viejo
        E.v = seres.Aldeano('viejo', None, esc=.94); E.gente['v'] = E.v; bl = mc.liso('cana', (238, 238, 234), .95, .05); cv = E.v.j['cab']; P = lambda n, w, h, l, g: placa(n, w, h, bl, cv, tuple(q * Q for q in l), g)
        P('ba1', 8.2, 5.2, (3.2, 0, -1.6), 1.6); P('ba2', 5, 3, (3.0, 0, -5), 1.4); P('big', 6, 1.2, (4., 0, 1.5), 1.2); [P('la%d' % k, 1., 4, (-3.6, 4.3 * k, 4.4), 6) for k in (-1, 1)]; P('nuca', 8.6, 4, (-5., 0, 4.4), 1.4)
        for q in E.v.cej: q.data.materials[0] = bl
        # lagrimas: dos chorros por cara y gotas que caen de la barbilla
        ag = mc.liso('lagri', (96, 176, 255), .12, .55); E.lag = {}; E.gota = {}; a = np.random.default_rng(3); E.gr = a.uniform(0, 1, (22, 4))
        for n in 'spbfv': s = E.gente[n]; E.lag[n] = [placa('lag%s%d' % (n, k), 1.15, 4.6, ag, s.j['cab'], (4.25 * Q, 2 * k * Q, .9 * Q), .5) for k in (-1, 1)]; E.gota[n] = Motas('gota' + n, 22, ag); E.sueltos.append(E.gota[n])
        E.que_llora = [o for L in E.lag.values() for o in L]; [tenir(E.gente[n]) for n in 'spbfv']
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); [setattr(o, 'hide_render', True) for o in E.que_llora]; [tinte(E.gente[n]) for n in 'spbfv']
        for o in (E.cac, E.tie, E.lp, *E.rol, *E.sil): o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
        for k, n in enumerate('sbfp'):
            E.ens(E.grupos['coj%d' % k], 'coj' in ver and n in gente)
        E.ens(E.ov, 'ovillo' in ver and 'p' in gente)
    # ---------- ayudas ----------
    def llora(E, n, k, t):
        """Chorros de n, de 0 a 1, y las gotas que saltan."""
        s = E.gente[n]
        for o in E.lag[n]: o.hide_render = k < .04; o.scale = (1, 1, max(.03, min(1, k) * (1 + .05 * math.sin(t * 21)))); o.location.z = (3.1 - 2.3 * min(1, k)) * Q
        if k < .3: E.gota[n].nada(); return
        bpy.context.view_layer.update(); M = s.j['cab'].matrix_world; r = E.gr; f = (t * (1.5 + .5 * r[:, 0]) + r[:, 1]) % 1; sg = np.where(r[:, 2] < .5, -1, 1); B = np.array([M @ Vector((4.6 * Q, 2 * g * Q, -1.4 * Q)) for g in (-1, 1)]); b = B[(sg > 0).astype(int)]; dr = np.array((M.to_3x3() @ Vector((1, 0, 0))).normalized()); la = np.array((M.to_3x3() @ Vector((0, 1, 0))).normalized())
        u = f * .55; E.gota[n].pon(b + dr * (.5 * u)[:, None] * (.6 + r[:, 3:4]) + la * (sg * .35 * u * r[:, 3])[:, None] - np.array((0, 0, 1)) * (.5 * 9 * u ** 2)[:, None], np.where((r[:, 1] < k)[:, None], (.055 + .03 * r[:, 3])[:, None] * np.ones(3), 0.))
    def duele(E, n, t, t0=0.): tinte(E.gente[n], (255, 36, 36), .24 * (1 - en(t, t0 + .28, t0 + .42)) if t >= t0 else 0.)
    def silla(E, k, x, y, g, z=0.): v = E.sil[k]; v.location = (x, y, z); v.rotation_euler = (0, 0, rad(g))
    def sienta(E, s, k, t=0., f=0., **p):
        """Sienta a s en la silla k."""
        v = E.sil[k]; g = v.rotation_euler.z; s.en(v.location.x + .06 * math.cos(g), v.location.y + .06 * math.sin(g), v.location.z + (.0625 if v.location.x < 100 and camino(v.location.x, v.location.y) else 0), math.degrees(g)); w = math.sin(t * 2.3 + f)
        d = dict(alto=-1.3, musI=(86, 5), musD=(86, 5), braI=(4, 10), braD=(4, 10), antI=6, antD=6, tor=(2 + w, 0), cab=(2 * w, 6 * math.sin(t * 1.3 + f)))
        if s is E.s: d.update(panI=-84, panD=-84)
        d.update(p); s.pose(**d)
