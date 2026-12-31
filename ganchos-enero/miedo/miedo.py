# La aldea donde, cuanto mas miedo tienes, mas pequeno te haces: la calle, una arana, una gallina y un trozo de cesped visto a ras de suelo.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-mentira', 'mentira')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx, aldea
from mc import vacio, objeto, pieza
from seres import Q, rad, placa, Ser
from comun import *
from mentira import Motas

aldea.CASAS = [('houses/plains_library_1', -26, 5, 1), ('houses/plains_small_house_1', 12, 4, 1), ('houses/plains_small_house_8', -9, 4, 1), ('houses/plains_small_house_7', -26, -11, 3), ('houses/plains_medium_house_1', -18, -22, 3), ('houses/plains_small_house_3', 6, -12, 3)]
aldea.FAROLAS = [(-3, 3), (9, -4), (-12, -4)]
G = (3.5, 4.5)                                                                   # centro del trozo de cesped visto de cerca


def camino(x, y): return -.0625 if -2 <= y < 2 else 0.                            # el camino de tierra es un dieciseisavo mas bajo


def cajas(n, L, m, mi=None):
    """Muchas cajas en una sola malla: (x, y, z, ancho, fondo, alto). mi: material de cada una."""
    P = np.array(L, float); V = np.einsum('klj,nj->nklj', np.asarray(fx.ESQC), P[:, 3:]) + P[:, None, None, :3]; g = random.Random(4); return objeto(n, V.reshape(-1, 3), np.zeros((len(P) * 24, 2)), [k for q in range(len(P)) for k in [mi[q] if mi else g.randrange(len(m))] * 6], m)


class Arana(Ser):
    """Arana del juego, con las ocho patas sueltas y los ojos encendidos."""
    def __init__(s, nombre='arana'):
        t = 'entity/spider/spider'; M = [mc.material(t, nombre=nombre, rug=.8)]; W = dict(tw=64, th=32); s.raiz = vacio(nombre); s.alto = 9 * Q; s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, s.alto)); s.j = {}
        def pz(n, cj, piv): o = pieza(nombre + n, cj, M, piv, s.cad, **W); s.j[n] = o; return o
        cab = pz('cab', [(32, 4, -4, -4, -8, 8, 8, 8)], (0, 0, -3)); pz('tor', [(0, 0, -3, -3, -3, 6, 6, 6)], (0, 0, 0)); pz('cul', [(0, 12, -5, -4, -6, 10, 8, 12)], (0, 0, 9))
        for k in range(4): pz('i%d' % k, [(18, 0, -1, -1, -1, 16, 2, 2, {'espejo': True})], (4, 0, 2 - k)); pz('d%d' % k, [(18, 0, -15, -1, -1, 16, 2, 2)], (-4, 0, 2 - k))
        ro = mc.liso(nombre + 'ojo', (214, 12, 20), .3, 2.2); s.ojo = [placa(nombre + 'oj%d' % k, w, w, ro, cab, (8 * Q, y * Q, z * Q), .25) for k, (y, z, w) in enumerate(((1.35, .3, 1.7), (-1.35, .3, 1.7), (2.9, 1.0, .9), (-2.9, 1.0, .9), (.75, 2.0, .9), (-.75, 2.0, .9), (2.1, 2.3, .7), (-2.1, 2.3, .7)))]; s.pose()
    def cara(s, **k): pass
    def pose(s, f=0., k=0., cab=(0, 0), alza=0., cuerpo=0., **_):
        """f: fase del paso; k: zancada; alza: cuanto levanta las patas de delante; cuerpo: grados que se encabrita."""
        for n in range(4):
            Y = (45, 22, -22, -45)[n]; D = (45, 33, 33, 45)[n]; w = math.sin(f + n * 1.6); h = max(0, math.cos(f + n * 1.6)); a = alza * (n > 1) * (1.2 if n == 3 else .8)
            s.j['i%d' % n].rotation_euler = (rad(-D + 22 * k * h + 78 * a), 0, rad(Y + 20 * k * w - 34 * a)); s.j['d%d' % n].rotation_euler = (rad(D - 22 * k * h - 78 * a), 0, rad(-Y + 20 * k * w + 34 * a))
        s.cad.rotation_euler = (0, rad(-cuerpo), 0); s.cad.location.z = s.alto + .16 * cuerpo / 25; s.j['cab'].rotation_euler = (0, rad(cab[0]), rad(cab[1]))


class Gallina(Ser):
    """Gallina del juego: cuerpo que se inclina sobre las patas, cuello y alas."""
    def __init__(s, nombre='gallina'):
        t = 'entity/chicken/temperate_chicken'; M = [mc.material(t, nombre=nombre, rug=.85)]; W = dict(tw=64, th=32); s.raiz = vacio(nombre); s.alto = 5 * Q; s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, s.alto)); s.j = {}; s.j['tor'] = vacio(nombre + 'tor', s.cad)
        def pz(n, cj, piv, padre): o = pieza(nombre + n, cj, M, piv, padre, **W); s.j[n] = o; return o
        pz('cue', [(0, 9, -3, -4, -3, 6, 8, 6)], (0, -3, 0), s.j['tor']).rotation_euler.y = math.pi / 2; cab = pz('cab', [(0, 0, -2, -6, -2, 4, 6, 3), (14, 0, -2, -4, -4, 4, 2, 2), (14, 4, -1, -2, -3, 2, 2, 2)], (0, -4, -4), s.j['tor'])
        for n, x, a in (('D', -4, 0), ('I', 4, -1)): pz('al' + n, [(24, 13, a, 0, -3, 1, 4, 6)], (x, -6, 0), s.j['tor'])
        for n, x in (('D', -2), ('I', 1)): pz('p' + n, [(26, 0, -1, 0, -3, 3, 5, 3)], (x, 0, 1), s.cad)
        ne, bl = mc.liso(nombre + 'ne', (18, 16, 16), .25), mc.liso(nombre + 'bl', (250, 250, 250), .3, .2); s.oj = [placa(nombre + 'oj%d' % k, 1.1, 1.3, ne, cab, (.4 * Q, 2.05 * k * Q, 3.9 * Q), .9) for k in (-1, 1)]; s.br = [placa(nombre + 'br%d' % k, .45, .45, bl, cab, (.95 * Q, 2.4 * k * Q, 4.25 * Q), .4) for k in (-1, 1)]; ce = mc.liso(nombre + 'ce', (150, 140, 128), .9); s.cej = [placa(nombre + 'ce%d' % k, 1.2, .5, ce, cab, (.2 * Q, 2.1 * k * Q, 4.9 * Q), 1.8) for k in (-1, 1)]; s.pose()
    def cara(s, enfado=1., **k):
        for k, o in zip((-1, 1), s.cej): o.rotation_euler.y = rad(26 * enfado)
    def pose(s, tor=0., cab=0., gira=0., ala=0., pI=0., pD=0., **_):
        s.cad.location.z = s.alto; s.j['tor'].rotation_euler = (0, rad(tor), 0); s.j['cab'].rotation_euler = (0, rad(cab), rad(gira)); s.j['alI'].rotation_euler.x = rad(ala); s.j['alD'].rotation_euler.x = -rad(ala); s.j['pI'].rotation_euler.y = -rad(pI); s.j['pD'].rotation_euler.y = -rad(pD)


class Miedo(Escenario):
    def construye(E):
        M = aldea.aldea(arboles=170); x0, y0 = int(G[0]), int(G[1])
        for x in range(x0 - 3, x0 + 4):
            for y in range(2, y0 + 4):
                for z in range(0, 4): M.quita(x, y, z)
                M.pon(x, y, -1, 'grass_block', snowy='false')
        E.mundo = M.malla('mundo'); E.grupos.update(mundo=E.mundo); r = random.Random(8)
        # briznas altas y terrones para los planos a ras de suelo
        ve = [mc.liso('br%d' % k, c, .85, .05) for k, c in enumerate(((88, 148, 58), (108, 170, 70), (70, 124, 48), (128, 184, 84)))]; L = []
        for _ in range(520):
            a, q = r.uniform(0, 6.283), 1.9 * math.sqrt(r.uniform(.02, 1)); x, y = G[0] + q * math.cos(a), G[1] + q * math.sin(a)
            if math.hypot(x - G[0], y - G[1]) < .30 or (abs(y - G[1]) < .26 and x > G[0] - .9): continue       # claro alrededor de la flor y pasillo hacia la camara
            h, w, dx, dy = r.uniform(.12, .42), r.uniform(.018, .034), r.uniform(-.05, .05), r.uniform(-.05, .05); L += [(x + dx * k * k / 9, y + dy * k * k / 9, h * (k + .5) / 4, w * (1 - .18 * k), w * (1 - .18 * k), h / 4 + .004) for k in range(4)]
        E.hier = cajas('briznas', L, ve); E.grupos['briznas'] = E.hier
        ti = [mc.liso('ti%d' % k, c, .95) for k, c in enumerate(((120, 86, 58), (96, 68, 46), (142, 140, 136)))]; E.grupos['chinas'] = cajas('chinas', [(G[0] + r.uniform(-1.6, 1.6), G[1] + r.uniform(-1.6, 1.6), .008, e, e * r.uniform(.7, 1.3), e * .8) for e in (r.uniform(.012, .04) for _ in range(150))], ti)
        # flores de bloquecitos: la del refugio se arranca entera
        def flor(n, petalo, centro, s=1.):
            m = [mc.liso(n + 'v', (74, 130, 50), .85, .05), mc.liso(n + 'p', petalo, .7, .12), mc.liso(n + 'p2', tuple(int(c * .78) for c in petalo), .7, .1), mc.liso(n + 'c', centro, .7, .1)]; B = [(0, 0, .055 + .09 * k, .032, .032, .10) for k in range(5)]; I = [0] * 5
            for k, (dx, dy) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))): B += [(.13 * dx, .13 * dy, .505, .17, .17, .035), (.23 * dx, .23 * dy, .485, .13, .13, .03), (.045 * dx, .045 * dy, .05 + .03 * k, .07 if dx else .035, .07 if dy else .035, .012)]; I += [1, 2, 0]
            for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)): B.append((.125 * dx, .125 * dy, .495, .11, .11, .03)); I.append(2)
            B += [(0, 0, .53, .11, .11, .05)]; I += [3]; v = vacio(n); o = cajas(n + 'm', [tuple(s * q for q in b) for b in B], m, I); o.parent = v; E.grupos[n] = v; return v
        E.flor = flor('flor', (226, 44, 40), (40, 26, 28)); E.flores = vacio('flores'); E.grupos['flores'] = E.flores
        for k, (dx, dy, c, s) in enumerate(((-.95, .55, (250, 214, 60), .9), (-1.25, -.6, (246, 246, 250), 1.05), (-.5, -1.05, (92, 128, 236), .8), (-1.6, .1, (240, 120, 190), 1.1), (-.7, 1.2, (246, 246, 250), .95))): f = flor('fl%d' % k, c, (250, 206, 70), s); f.location = (G[0] + dx, G[1] + dy, 0); f.parent = E.flores; f.rotation_euler = (rad(6 * (-1) ** k), rad(5), k)
        # particulas
        a = np.random.default_rng(6); n = 60; w = a.uniform(0, 6.283, n); E.tie = fx.Estallido('tie', ['dirt'] * n, np.stack([a.uniform(-.04, .04, n), a.uniform(-.04, .04, n), a.uniform(0, .02, n)], 1), np.stack([np.cos(w) * a.uniform(.2, 1.1, n), np.sin(w) * a.uniform(.2, 1.1, n), a.uniform(.5, 1.9, n)], 1), a.uniform(.012, .04, n), 3, 6., True, 0.); E.tP, E.tV, E.tt = E.tie.P.copy(), E.tie.V.copy(), E.tie.t.copy()
        w = a.uniform(0, 6.283, 40); E.pol = fx.Polvo('pol', 40, np.stack([np.cos(w) * .3, np.sin(w) * .3, a.uniform(0, .1, 40)], 1), np.stack([np.cos(w) * a.uniform(1, 3, 40), np.sin(w) * a.uniform(1, 3, 40), a.uniform(.1, .8, 40)], 1), .6, .8); E.gota = Motas('gota', 26, mc.liso('sudor', (150, 200, 250), .1, .4)); E.gr = a.uniform(0, 1, (26, 4)); E.plu = Motas('plumas', 40, mc.liso('pluma', (246, 246, 244), .9, .1)); E.pr = a.uniform(-1, 1, (40, 5))
        # gente
        al = lambda n, of, **k: seres.Aldeano(n, of, **k); E.s = bichos.Jugador(); E.n = al('nino', None, esc=.60, cabeza=1.18); E.p = al('panadero', 'butcher'); E.b, E.c, E.d, E.e, E.f = al('vb', 'fisherman'), al('vc', 'mason', sombrero=False), al('vd', 'librarian'), al('ve', 'farmer'), al('vf', 'shepherd'); E.g = al('vg', 'armorer', sombrero=False)
        E.a = Arana(); E.ga = Gallina(); E.gente = dict(s=E.s, n=E.n, p=E.p, b=E.b, c=E.c, d=E.d, e=E.e, f=E.f, g=E.g, a=E.a, q=E.ga)
        for q in E.gente.values(): q.e0 = q.raiz.scale[0]; q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + camino(x, y), giro)
        E.pan = vacio('pan'); item('panm', 'item/bread', E.pan, .8, (8, 8), 0); E.grupos['pan'] = E.pan; E.sueltos += [E.tie.c, E.pol.s, E.gota, E.plu]

    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente)
        for s in E.gente.values(): s.raiz.scale = (s.e0,) * 3
        E.flor.location = (*G, 0); E.flor.rotation_euler = (0, 0, .4)

    # ---------- ayudas ----------
    def tam(E, s, e): s.raiz.scale = (s.e0 * e,) * 3
    def salta(E, t, c, e=1.): E.tie.P = E.tP * e + np.array(c); E.tie.V = E.tV * e ** .5; E.tie.t = E.tt * e; E.tie.en(t)
    def suda(E, s, t, k=1.):
        bpy.context.view_layer.update(); M = s.j['cab'].matrix_world; e = s.raiz.scale[0]; r = E.gr; f = (t * (.4 + r[:, 0]) + r[:, 1]) % 1; E.gota.pon(np.array([M @ Vector((4.4 * Q, (a - .5) * 7.4 * Q, (9.5 - 6 * b) * Q)) for a, b in zip(r[:, 2], f)]), np.where((r[:, 3] < k)[:, None], np.array((.02, .022, .042)) * e, 0.))
    def plumas(E, t, c, haz=(1, 0), v=1.):
        """Plumas que salen volando desde c hacia haz."""
        if t < 0: E.plu.nada(); return
        r = E.pr; u = (1 - math.exp(-3.2 * t)) / 3.2 * v; P = np.array(c) + np.stack([r[:, 0] * .10 + (haz[0] * (1.6 + r[:, 3]) + r[:, 1]) * u, r[:, 1] * .12 + (haz[1] * (1.6 + r[:, 3]) + r[:, 0]) * u, r[:, 2] * .12 + (r[:, 4] + .7) * u - .22 * t * t + .02 * np.sin(t * 9 + 6 * r[:, 3])], 1); E.plu.pon(P, np.stack([.03 + .02 * r[:, 3], .015 + .006 * r[:, 4], np.full(len(r), .006)], 1) * max(0, 1 - t / 2.2))
