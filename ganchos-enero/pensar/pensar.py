# La aldea donde todos oyen lo que piensas: la de olvido, mas nubes de pensamiento con dibujo, tu cuarto sin suelo y una vaca.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-olvido', 'olvido', 'historia-reloj', 'reloj')]
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import mc, seres, bichos, olvido
from mc import vacio
from seres import Q, rad
from comun import *
from miedo import cajas, Gallina
from reloj import Vaca
from olvido import R, W, luce, camino

H = Vector((300, -60, 40))                                                       # tu cuarto sin suelo


def pixelada(n, px, esc, padre, dx=.02):
    """Dibujo de pixeles con grosor que mira a +x, centrado. px: filas de colores (r, g, b) o None."""
    h, w_ = len(px), len(px[0]); mats, L, mi = {}, [], []
    for i in range(h):
        for j in range(w_):
            c = px[i][j]
            if c is None: continue
            c = tuple(int(v) // 12 * 12 for v in c[:3])
            if c not in mats: mats[c] = (len(mats), mc.liso('px%02x%02x%02x' % c, c, .8, .35))
            L.append((dx, (j + .5 - w_ / 2) * esc, (h / 2 - i - .5) * esc, .05, esc, esc)); mi.append(mats[c][0])
    o = cajas(n, L, [m for _, m in sorted(mats.values(), key=lambda q: q[0])], mi); o.parent = padre; return o
def de_textura(t, y0, y1, x0, x1):
    a = mc.pixeles(t)[y0:y1, x0:x1]; return [[tuple(p[:3]) if p[3] > 100 else None for p in f] for f in a]


class Nube:
    """Pensamiento: nube blanca (o negra) de pixeles que mira a la camara, con un dibujo dentro."""
    def __init__(s, n, E):
        s.o = vacio(n); cu = [(-.02, 0, 0, .06, 1.16, .96), (-.02, 0, 0, .06, 1.40, .68), (-.02, 0, .04, .058, .84, 1.12)]; co = [(-.02, .30, -.66, .06, .22, .18), (-.02, .16, -.84, .06, .13, .11)]; s.v = {}
        s.v['b'] = cajas(n + 'b', cu + co, [E.mb], [0] * 5); s.v['n'] = cajas(n + 'n', [(-.06, y, z, .05, a + .09, h + .09) for _, y, z, _, a, h in cu + co] + cu + co, [E.mr, E.mn], [0] * 5 + [1] * 5)
        for o in s.v.values(): o.parent = s.o
        P = lambda k, px, e: s.v.__setitem__(k, pixelada(n + k, px, e, s.o)); ca = de_textura('entity/villager/villager', 8, 18, 8, 16); S_, V_, C_, B_ = (189, 139, 114), (0, 150, 24), (52, 36, 22), (250, 250, 250)
        for j in range(8): ca[4][j] = C_ if 0 < j < 7 else S_; ca[5][j] = (B_, V_)[j in (2, 5)] if j in (1, 2, 5, 6) else S_
        for i in range(5, 10):
            for j in range(2 if i > 6 else 3, 6 if i > 6 else 5): ca[i][j] = (168, 112, 90) if i < 9 else (140, 88, 70)
        P('nariz', ca, .088); s.na = cajas(n + 'z', [(.13, 0, -.16, .22, .24, .46)], [mc.liso('narizota', (150, 88, 66), .9)], [0]); s.na.parent = s.v['nariz']; P('tu', de_textura('entity/player/wide/steve', 8, 16, 8, 16), .105); P('diamante', de_textura('item/diamond', 0, 16, 0, 16), .062)
        N_ = (60, 60, 200); no = ['..111111', '..111111', '..1....1', '..1....1', '.11...11', '111..111', '11...11.']; P('nota', [[N_ if c == '1' else None for c in f] for f in no], .10)
        P('puntos', [[(60, 60, 70), None, None, (60, 60, 70), None, None, (60, 60, 70)]], .12); s.nada()
    def nada(s): [setattr(o, 'hide_render', True) for o in (*s.v.values(), s.na)]
    def en(s, cam, pos, que, t=0., esc=1., negra=False, giro=0.):
        c = cam.location; s.o.location = (pos[0], pos[1], pos[2] + .03 * math.sin(t * 2.6 + pos[1])); s.o.rotation_euler = (rad(giro), 0, math.atan2(c[1] - pos[1], c[0] - pos[0])); s.o.scale = (max(.001, esc),) * 3
        for k, o in s.v.items(): o.hide_render = k not in (que, 'n' if negra else 'b') or esc < .02
        s.na.hide_render = s.v['nariz'].hide_render


class Pensar(olvido.Olvido):
    def construye(E):
        super().construye(); E.mb, E.mn = mc.liso('nubeb', (250, 250, 252), .9, .45), mc.liso('nuben', (16, 14, 24), .9, .05); E.mr = mc.liso('nuber', (176, 150, 232), .9, .8); E.nb_ = [Nube('pen%d' % k, E) for k in range(7)]; E.sueltos += E.nb_
        # tu cuarto sin suelo: un pozo de tierra y piedra con tu cama encima de una columna
        C = mc.Mundo()
        for x in range(-4, 4):
            for y in range(-4, 4):
                C.pon(x, y, 4, 'spruce_planks'); pa = x == -4 or y in (-4, 3)
                for z in range(4):
                    if pa: C.pon(x, y, z, *(('oak_log',) if (x == -4 and y in (-4, 3)) else ('birch_planks',)), **(dict(axis='y') if x == -4 and y in (-4, 3) else {}))
                if pa: C.pon(x, y, -1, 'oak_planks')
                col = y == 0 and x in (-2, -1)
                for z in range(-7, -1):
                    if pa or col: C.pon(x, y, z, 'dirt' if z > -4 else 'stone')
                if col: C.pon(x, y, -1, 'oak_planks')
                C.pon(x, y, -8, 'stone')
        for z in (1, 2): C.quita(0, 3, z); C.quita(-1, 3, z)
        C.pon(-2, 0, 0, 'red_bed', facing='west', part='head', occupied='false'); C.pon(-1, 0, 0, 'red_bed', facing='west', part='foot', occupied='false')
        E.pozo = vacio('pozo'); C.malla('pozom', padre=E.pozo); E.pozo.location = H; E.grupos['pozo'] = E.pozo
        E.pico = vacio('picos'); E.grupos['picos'] = E.pico; E.pi = []
        for q, tx in ((E.b, 'iron_pickaxe'), (E.p, 'iron_shovel'), (E.f, 'iron_pickaxe')): o = vacio('pico' + tx[5] + str(len(E.pi)), q.manoD); item(o.name + 'm', 'item/' + tx, o, 1.15); E.pi.append(o)
        E.w, E.g = Vaca(), Gallina(); E.gente.update(w=E.w, g=E.g)
        a = np.random.default_rng(5); E.tr = a.uniform(0, 1, (30, 5)); from mentira import Motas; E.tie = Motas('tierra', 30, mc.liso('tierrita', (120, 84, 58), .95)); E.sueltos.append(E.tie)
    def base(E, amb, ver=(), gente=()): super().base(amb, ver, gente); [q.nada() for q in E.nb_]; [setattr(o, 'hide_render', 'picos' not in ver) for p in E.pi for o in p.children_recursive]
    def piensa(E, k, t, s, que, esc=1., dz=0., alto=2.95, **q):
        """La nube k sobre la cabeza de s (o en un punto)."""
        p = Vector(s) if isinstance(s, (tuple, Vector)) else s.raiz.location + Vector((0, 0, alto * s.raiz.scale.z)); p.z += dz; E.nb_[k].en(E.cam, p, que, t, esc, **q)
    def cava(E, t, c, k=1.):
        """Tierra que salta al cavar."""
        r = E.tr; f = (t * 1.9 + r[:, 1]) % 1; g = r[:, 2] * 6.283; E.tie.pon(np.array(c) + np.stack([np.cos(g) * f * 1.1, np.sin(g) * f * 1.1, 2.4 * f - 2.6 * f * f + .2], 1), np.where((r[:, 4] < k)[:, None], .09 * (1 - .5 * f)[:, None] * np.ones(3), 0.))
