# La aldea donde todos llevan un reloj sobre la cabeza: una calle, una caja de tablones que se cierra y se abre, una vaca, un escalon y relojes de siete segmentos.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-mentira', 'mentira', 'historia-miedo', 'miedo', 'historia-sillas', 'sillas')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx, aldea
from mc import vacio, pieza
from seres import Q, rad, Ser
from comun import *
import comun
from mentira import Motas, Humo
from miedo import cajas, camino, Gallina
from sillas import tabla

aldea.CASAS = [('houses/plains_library_1', -32, 5, 1), ('houses/plains_small_house_1', 11, 5, 1), ('houses/plains_small_house_8', -18, 5, 1), ('houses/plains_small_house_7', -9, -13, 3), ('houses/plains_medium_house_1', -27, -20, 3), ('houses/plains_small_house_3', 7, -13, 3)]
aldea.FAROLAS = [(-6, 3), (8, -4), (-15, -4), (13, 3)]
comun.A['caja'] = (((34, 30, 44), (22, 20, 32), (12, 10, 20)), (0., (255, 255, 255)), (160, 58), .9, (16, 12, 18), .001, 30, (10, 12, 20), 0)
ROJO, VERDE, BLANCO = (255, 30, 16), (70, 255, 120), (255, 236, 200)


def luce(nombre, rgb, e):
    """Color que solo brilla por si mismo: el sol encima lo volveria rosa."""
    m = mc.liso(nombre, rgb, .6, e); m.node_tree.nodes['P'].inputs['Base Color'].default_value = (0, 0, 0, 1); return m


class Vaca(Ser):
    miembros = ('p0', 'p1', 'p2', 'p3')
    def __init__(s, nombre='vaca'):
        M = [mc.material('entity/cow/temperate_cow', nombre=nombre, rug=.85)]; s.raiz = vacio(nombre); s.alto = 12 * Q; s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, s.alto)); s.j = {}
        def pz(n, cj, piv, padre): o = pieza(nombre + n, cj, M, piv, padre); s.j[n] = o; return o
        s.j['tor'] = vacio(nombre + 'tor', s.cad); pieza(nombre + 'cu', [(18, 4, -6, -10, -7, 12, 18, 10), (52, 0, -2, 2, -8, 4, 6, 1)], M, (0, -7, 2), s.j['tor']).rotation_euler.y = math.pi / 2
        cab = pz('cab', [(0, 0, -4, -4, -6, 8, 8, 6), (1, 33, -3, 1, -7, 6, 3, 1), (22, 0, -5, -5, -5, 1, 3, 1), (22, 0, 4, -5, -5, 1, 3, 1)], (0, -8, -8), s.j['tor'])
        for k, (x, z) in enumerate(((-4, 7), (4, 7), (-4, -5), (4, -5))): pz('p%d' % k, [(0, 16, -2, 0, -2, 4, 12, 4)], (x, 0, z), s.cad)
        bl, ne, ro = mc.liso(nombre + 'bl', (250, 250, 250), .3, .2), mc.liso(nombre + 'ne', (14, 12, 12), .3), mc.liso(nombre + 'ro', (226, 150, 150), .7)
        for k in (-1, 1): seres.placa(nombre + 'ob%d' % k, 2., 1.9, bl, cab, (6 * Q, 2.9 * k * Q, 1.0 * Q), .15); seres.placa(nombre + 'on%d' % k, 1.0, 1.5, ne, cab, (6 * Q, 2.5 * k * Q, .9 * Q), .3)
        s.j['jaw'] = vacio(nombre + 'jaw', cab, (7 * Q, 0, -4.2 * Q)); seres.placa(nombre + 'le', 4., 1., ro, s.j['jaw'], (0, 0, 0), .6)
    def cara(s, **k): pass
    def mastica(s, t): s.j['jaw'].location.y = .9 * Q * math.sin(t * 9); s.j['jaw'].location.z = (-4.2 - .3 * abs(math.cos(t * 9))) * Q


class Reloj:
    """Marcador que flota y mira siempre a la camara. De siete segmentos (cuenta) o, con letrero=(numero, palabra), fijo."""
    DIG = ('abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc', 'abc', 'abcdefg', 'abcdfg'); W, H, G = .215, .40, .058
    SEG = dict(a=(0, 1, 1), b=(1, .5, 0), c=(1, -.5, 0), d=(0, -1, 1), e=(-1, -.5, 0), f=(-1, .5, 0), g=(0, 0, 1))
    def __init__(s, n, on, off, fondo, marco, letrero=None):
        s.o = vacio(n); w, h = (1.12, .64) if not letrero else (1.06, .86); s.h = h
        cajas(n + 'f', [(-.03, 0, 0, .05, w, h), (-.045, 0, 0, .07, w + .10, h + .10)], [fondo, marco], [0, 1]).parent = s.o; s.seg = {}
        if letrero: a = letras(n + 'n', letrero[0], .066, (0, 0, 0), s.o); a.location = (.004, 0, .16); b = letras(n + 'p', letrero[1], .031, (0, 0, 0), s.o); b.location = (.004, 0, -.28); [o.data.materials.__setitem__(0, on) for o in (a, b)]; return
        caja = lambda q, y: (.008, y + q[0] * s.W / 2, q[1] * s.H / 2, .02, s.W - .01 if q[2] else s.G, s.G if q[2] else s.H / 2 - .01)
        for k, y in enumerate((-.37, .06, .37)):
            cajas('%so%d' % (n, k), [caja(q, y) for q in s.SEG.values()], [off]).parent = s.o
            for l, q in s.SEG.items(): x = caja(q, y); o = cajas('%s%d%s' % (n, k, l), [(x[0] + .012, *x[1:])], [on]); o.parent = s.o; s.seg[k, l] = o
        cajas(n + 'd', [(.016, -.155, z, .03, .06, .06) for z in (-.1, .1)], [on]).parent = s.o
    def en(s, cam, pos, n=None, esc=1., giro=0.):
        """pos: centro del marcador. n: segundos que marca."""
        c = cam.location; s.o.location = pos; s.o.rotation_euler = (rad(giro), 0, math.atan2(c[1] - pos[1], c[0] - pos[0])); s.o.scale = (esc,) * 3
        if n is not None:
            for k, v in enumerate((n // 60, n % 60 // 10, n % 10)):
                for l in s.SEG: s.seg[k, l].hide_render = l not in s.DIG[v]


class Relojes(Escenario):
    def construye(E):
        M = aldea.aldea(arboles=170)
        for x in range(-14, 13):
            for y in range(-9, 9):
                if M.b.get((x, y, 0), ('',))[0] in ('short_grass', 'poppy', 'dandelion', 'cornflower', 'oxeye_daisy'): M.quita(x, y, 0)
        E.mundo = M.malla('mundo'); E.grupos['mundo'] = E.mundo; a = np.random.default_rng(8); N = []; rn = random.Random(5)
        for k in range(70): w, R = rn.uniform(0, 6.283), rn.uniform(46, 420); x, y, z = R * math.cos(w), R * math.sin(w), rn.uniform(50, 105); N += [(x + 9 * rn.randint(-2, 2), y + 9 * rn.randint(-2, 2), z + 1.5 * rn.randint(0, 1), 9 * rn.randint(1, 3), 9 * rn.randint(1, 3), 3) for _ in range(4)]
        E.nubes.hide_render = True; E.grupos['nubes'] = cajas('nubis', N, [mc.liso('nubi', (250, 252, 255), .95, .0)], [0] * len(N)); E.grupos['nubes'].visible_shadow = E.grupos['nubes'].visible_diffuse = False
        # la caja: cuatro paredes con la bisagra abajo y por fuera, y el techo
        t = lambda n, L: bloque(n, {c: ('spruce_planks' if (c[0] + c[1] + c[2]) % 5 == 0 else 'oak_planks', {}) for c in L}); E.par = []; E.caj = vacio('caja'); E.caj.location.z = -.0625
        for n, piv, L in (('frente', (2, 0, 0), [(-1, y, z) for y in range(-2, 2) for z in (0, 1)]), ('fondo', (-2, 0, 0), [(0, y, z) for y in range(-2, 2) for z in (0, 1)]), ('izq', (0, -2, 0), [(x, 0, z) for x in (-1, 0) for z in (0, 1)]), ('der', (0, 2, 0), [(x, -1, z) for x in (-1, 0) for z in (0, 1)])):
            v = vacio('p' + n, E.caj, piv); t('c' + n, L).parent = v; E.par.append(v)
        E.tec = vacio('ptecho', E.caj, (0, 0, 2)); t('ctecho', [(x, y, 0) for x in range(-2, 2) for y in range(-2, 2)]).parent = E.tec; E.grupos['caja'] = E.caj
        E.esc = vacio('escalon'); bloque('esc', {(0, 0, 0): ('oak_stairs', dict(facing='west', half='bottom', shape='straight', waterlogged='false'))}, E.esc, (-.5, -.5, 0)); E.grupos['escalon'] = E.esc
        E.pan = vacio('pan'); item('panm', 'item/bread', E.pan, .62, (8, 8), 0); E.grupos['pan'] = E.pan
        ma = [mc.material('block/oak_planks'), mc.material('block/spruce_planks')]; E.ban = tabla('banco', [(0, 0, .50, .55, 5.4, .12, 0)] + [(0, y, .22, .42, .16, .44, 1) for y in (-2.3, 0, 2.3)], ma); E.grupos['banco'] = E.ban
        E.mos = tabla('mostrador', [(0, 0, .96, .8, 2.3, .12, 0), (.28, 0, .45, .12, 2.1, .9, 1)], ma); E.grupos['mostrador'] = E.mos
        # relojes
        on, ve, bl, off, fo, mar = luce('ron', ROJO, 2.2), luce('rve', VERDE, 1.3), luce('rbl', BLANCO, 1.3), mc.liso('roff', (58, 14, 14), .6), mc.liso('rfo', (14, 14, 18), .5), mc.liso('rmar', (74, 78, 92), .4); R = lambda n, c=on, l=None: Reloj(n, c, off, fo, mar, l)
        E.r = dict(s=R('rs'), c=R('rc'), v=R('rv', ve), h=R('rh', ve), p=R('rp', bl, ('41', 'YEARS')), n=R('rn', bl, ('9', 'YEARS')), b=R('rb', bl, ('3', 'DAYS')), q=R('rq')); E.grupos.update({'r' + k: o.o for k, o in E.r.items()})
        al = lambda n, of, **k: seres.Aldeano(n, of, **k); E.s = bichos.Jugador(); E.c = bichos.Creeper(); E.p = al('panadero', 'butcher'); E.v, E.h = al('abuelo', 'librarian'), al('abuela', 'cleric'); E.b = al('vb', 'fisherman'); E.n = al('nino', None, esc=.60, cabeza=1.18); E.w = Vaca(); E.g = Gallina()
        E.gente = dict(s=E.s, c=E.c, p=E.p, v=E.v, h=E.h, b=E.b, n=E.n, w=E.w, g=E.g); E.altos = dict(s=2.0, c=1.63, p=2.16, v=2.16, h=2.16, b=2.16, n=1.38)
        w = a.uniform(0, 6.283, 60); E.pol = fx.Polvo('pol', 60, np.stack([np.cos(w) * .3, np.sin(w) * .3, a.uniform(0, .3, 60)], 1), np.stack([np.cos(w) * a.uniform(1, 5, 60), np.sin(w) * a.uniform(1, 5, 60), a.uniform(.2, 2., 60)], 1), 1.1, 1.0, (226, 206, 176)); E.pP, E.pt, E.pV = E.pol.P.copy(), E.pol.t.copy(), E.pol.V.copy()
        E.hu = Humo('hu', 26, (232, 232, 236), .6, .9, 5); E.chi = Motas('chispa', 40, luce('chis', (255, 210, 120), 4.)); E.cr = a.uniform(0, 1, (40, 5)); E.sueltos += [E.pol.s, E.hu, E.chi]
        for q in E.gente.values(): q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + (camino(x, y) if z < .5 else 0), giro)
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); E.c.cad.scale = (1, 1, 1); E.abre(0); E.tec.location = (0, 0, 2); E.tec.rotation_euler = (0, 0, 0); E.caj.rotation_euler = (0, 0, 0); E.caj.location = (0, 0, -.0625)
        for s in E.gente.values(): s.cad.rotation_euler = (0, 0, 0)

    # ---------- ayudas ----------
    def ens(E, o, si):
        for q in [o] + list(o.children_recursive): q.hide_render = not si
    def mano(E, s, n='D'): bpy.context.view_layer.update(); return (s.manoD if n == 'D' else s.manoI).matrix_world.translation.copy()
    def abre(E, k):
        """k: cuanto ha caido cada pared hacia fuera, de 0 (de pie) a 1 (en el suelo). Uno o cuatro valores: frente, fondo, izquierda, derecha."""
        k = (k,) * 4 if np.isscalar(k) else k
        for v, (e, sg), q in zip(E.par, ((1, 1), (1, -1), (0, 1), (0, -1)), k): r = [0, 0, 0]; r[e] = rad(90 * q) * sg; v.rotation_euler = r
    def sobre(E, k, t, n=None, dz=0., pos=None, esc=1., late=True, **q):
        """El reloj k encima de su dueno (o en pos). n: segundos, con decimales: da un latido en cada cambio."""
        s = E.gente.get(k); p = Vector(pos) if pos is not None else s.raiz.location + Vector((0, 0, E.altos[k] + .52)); p.z += dz + .025 * math.sin(t * 3 + len(k)); m = None
        if n is not None: m = max(0, math.ceil(n - 1e-4)); u = m - n if n > 0 else -n; esc *= 1 + (.13 * math.exp(-u * 9) if late else 0)
        E.r[k].en(E.cam, p, m, esc, **q); return p
    def nube_de(E, t, c, e=1., v=1.): E.pol.P = E.pP * e + np.array(c); E.pol.t = E.pt * e; E.pol.V = E.pV * v; E.pol.en(E.cam, t)
    def mecha(E, t, c, k=1.):
        """Chispas que saltan de la mecha."""
        r = E.cr; f = (t * (1.6 + r[:, 0]) + r[:, 1]) % 1; w = r[:, 2] * 6.283; E.chi.pon(np.array(c) + np.stack([np.cos(w) * f * .5, np.sin(w) * f * .5, f * (.7 + .5 * r[:, 3]) - .9 * f * f], 1), np.where((r[:, 4] < k)[:, None], .035 * (1 - f)[:, None] * np.ones(3), 0.))
