# La aldea donde muere el ultimo en sentarse: una plaza con campana, doce sillas en corro y una nube negra que espera.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-mentira', 'mentira')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx, aldea
from mc import vacio, objeto
from seres import Q, rad, placa
from comun import *
from mentira import Motas, Humo

aldea.CASAS = [('houses/plains_library_1', -26, 7, 1), ('houses/plains_small_house_1', 12, 5, 1), ('houses/plains_small_house_8', -8, 9, 1), ('houses/plains_small_house_7', -9, -15, 3), ('houses/plains_medium_house_1', -24, -19, 3), ('houses/plains_small_house_3', 8, -14, 3)]
aldea.FAROLAS = [(-7, 4), (-7, -5), (7, -6), (9, 4)]
A['tormenta'] = (((132, 146, 178), (92, 108, 146), (46, 58, 92)), (1.1, (196, 206, 236)), (-140, 62), .8, (112, 126, 158), .006, 16, (84, 92, 116), 0)
fx.TEX['birch_planks'] = ('block/birch_planks',) * 3 + (None,)
R = 3.6                                                                          # radio del corro


def cajas(n, L, m):
    """Muchas cajas en una sola malla: (x, y, z, ancho, fondo, alto)."""
    P = np.array(L, float); V = np.einsum('klj,nj->nklj', np.asarray(fx.ESQC), P[:, 3:]) + P[:, None, None, :3]; g = random.Random(4); return objeto(n, V.reshape(-1, 3), np.zeros((len(P) * 24, 2)), [g.randrange(len(m)) for _ in range(len(P) * 6)], m)


def tabla(nombre, L, mats):
    """Mueble de cajas con la textura del bloque a su escala: (x, y, z del centro, ancho, fondo, alto, material)."""
    C = np.asarray(fx.ESQC); V, U, M = [], [], []
    for *c, w, f, h, m in L:
        P = C * (w, f, h) + np.array(c); V.append(P.reshape(-1, 3))
        for q in P: e = int(np.argmin(np.ptp(q, 0))); a, b = [i for i in range(3) if i != e]; U += [(z[a], z[b]) for z in q]
        M += [m] * 6
    return objeto(nombre, np.concatenate(V), np.array(U) + .5, M, mats)


class Rayo:
    """Rayo del juego: tramos rectos quebrados con dos ramas. en(desde arriba, hasta el suelo, forma, grosor)."""
    def __init__(s, n=8): s.n = n; s.m = mc.liso('rayo', (206, 224, 255), .5, 26., conniebla=False); N_ = n + 6; s.o = objeto('rayo', np.zeros((N_ * 24, 3)), np.zeros((N_ * 24, 2)), [0] * (N_ * 6), [s.m]); s.o.visible_shadow = False
    def nada(s): s.o.data.vertices.foreach_set('co', np.full(len(s.o.data.vertices) * 3, -800, np.float32)); s.o.data.update()
    def en(s, a, b, forma=0, w=.11):
        r = np.random.default_rng(forma); a, b = np.array(a, float), np.array(b, float); u = np.linspace(0, 1, s.n + 1)[:, None]; P = a + (b - a) * u; j = np.cumsum(r.uniform(-.30, .30, (s.n + 1, 2)), 0); j -= j[-1] * u; j[0] = j[-1] = 0; P[:, :2] += j; T = [(P[k], P[k + 1], w) for k in range(s.n)]
        for q in (2, 4):
            p = P[q]; d = r.uniform(-.5, .5, 2)
            for k in range(3): z = p + np.array([d[0] + r.uniform(-.2, .2), d[1] + r.uniform(-.2, .2), (b - a)[2] / s.n * .8]); T.append((p, z, w * (.6 - .15 * k))); p = z
        C = np.asarray(fx.ESQC); C = C / np.abs(C).max(); V = [p + (q - p) * ((C[..., 2:] + 1) / 2) + np.concatenate([C[..., :2] * e / 2, np.zeros(C.shape[:-1] + (1,))], -1) for p, q, e in T]; s.o.data.vertices.foreach_set('co', np.array(V, np.float32).ravel()); s.o.data.update()


class Soga:
    """Cuerda marron en una sola tira de cajitas a lo largo de unos puntos."""
    def __init__(s, nombre, n): s.n = n; s.o = fx.Cadena.__new__(fx.Cadena); s.o.n, s.o.px = n, .034; s.o.m = mc.liso(nombre, (156, 106, 60), .9, .05); s.o.o = objeto(nombre, np.zeros((n * 8, 3)), np.zeros((n * 8, 2)), [0] * (n * 2), [s.o.m])
    def nada(s): s.o.por(np.stack([np.linspace(0, .1, s.n + 1), np.zeros(s.n + 1), np.full(s.n + 1, -900.)], 1))
    def ata(s, M):
        """Tres vueltas alrededor del cuerpo y del respaldo. M: matriz de la silla."""
        P = []; k = np.linspace(0, 1, s.n + 1)
        for u in k: a = u * 3 * 2 * math.pi; c, e = math.cos(a), math.sin(a); m = 1 / max(abs(c), abs(e)); P.append(M @ Vector((.06 + .42 * c * min(m, 1.25), .37 * e * min(m, 1.25), .80 + .30 * u)))
        s.o.por(P)


def tizna(s, mat):
    """Chamusca a alguien: todo negro menos los ojos, que se adelantan para que no los tape la ropa."""
    for o in s.raiz.children_recursive:
        if o.type == 'MESH' and o not in s.bl + s.vd: o.data = o.data.copy(); [o.data.materials.__setitem__(k, mat) for k in range(len(o.data.materials))]
    c = s.cara
    def cara(**k): c(**k); [setattr(o.location, 'x', x) for L, x in ((s.bl, 4.7 * Q), (s.vd, 4.85 * Q), (s.par, 5. * Q)) for o in L]
    s.cara = cara


class Plaza(Escenario):
    def construye(E):
        M = aldea.aldea(arboles=170); rnd = random.Random(5)
        for x in range(-9, 11):
            for y in range(-8, 9):
                for z in range(0, 9): (abs(x) < 7 and abs(y) < 7) and M.quita(x, y, z)
                if M.b.get((x, y, 0), ('',))[0] in ('short_grass', 'poppy', 'dandelion', 'cornflower', 'oxeye_daisy'): M.quita(x, y, 0)
                if x * x + y * y < 34: M.pon(x, y, -1, 'packed_mud' if rnd.random() < .82 else 'gravel')
        for y in (-1, 1): [M.pon(-6, y, z, 'oak_fence', **valla()) for z in range(3)]
        for y in (-1, 0, 1): M.pon(-6, y, 3, 'oak_slab', type='bottom', waterlogged='false')
        E.mundo = M.malla('mundo'); E.cam_ = mc.campana(None, (-5.5, .5, 2.98)); E.cam_.scale = (1.7,) * 3; E.grupos.update(mundo=E.mundo, campana=E.cam_)
        # doce sillas de abedul con respaldo alto
        ma = [mc.material('block/birch_planks'), mc.material('block/spruce_planks')]; L = [(.02, 0, .25, .82, .80, .42, 0), (.02, 0, .49, .92, .90, .08, 1), (-.40, 0, .92, .07, .66, .16, 0), (-.40, 0, 1.18, .07, .66, .16, 0)] + [(-.40, .39 * k, .66, .12, .12, 1.32, 1) for k in (-1, 1)] + [(.40, .39 * k, .23, .12, .12, .46, 1) for k in (-1, 1)]
        E.grupos['sillas'] = vacio('sillas'); E.sil = []; o = tabla('silla', L, ma)
        for k in range(12): v = vacio('sil%d' % k, E.grupos['sillas']); c = o if k == 0 else o.copy(); k and E.sc.collection.objects.link(c); c.parent = v; E.sil.append(v)
        # nube, rayo, quemados
        neg, cla = mc.liso('negra', (44, 48, 64), .95, .03), mc.liso('negra2', (78, 84, 106), .95, .04); r = random.Random(4)
        E.nub = cajas('nub', [(r.gauss(0, .62), r.gauss(0, .62), r.uniform(0, .55), r.uniform(.5, 1.), r.uniform(.5, 1.), r.uniform(.28, .55)) for _ in range(30)], [neg, cla]); E.grupos['nub'] = E.nub; E.bri = mc.liso('dentro', (170, 196, 255), .5, 6.); E.nuc = cajas('nuc', [(0, 0, .1, .9, .9, .3), (.4, .3, .05, .6, .5, .3), (-.4, -.2, .05, .7, .5, .3)], [E.bri]); E.nuc.parent = E.nub; E.grupos['nuc'] = E.nuc
        E.ray = Rayo(); tiz = [mc.liso('tizne', (24, 22, 24), .95), mc.liso('tizne2', (46, 40, 38), .95)]
        E.que = [cajas('que%d' % k, [(q * math.cos(a), q * math.sin(a), 0, e, e, .012 + .002 * i) for i, (q, a, e) in enumerate((r.uniform(0, .5), r.uniform(0, 6.28), r.uniform(.18, .42)) for _ in range(16))], tiz) for k in range(11)]; E.grupos['quemados'] = vacio('quemados')
        for q in E.que: q.parent = E.grupos['quemados']
        E.hu = Humo('hu', 34, (60, 58, 62), .85, 1.3, 7); a = np.random.default_rng(6); w = a.uniform(0, 6.283, 40); E.pie = np.stack([np.cos(w) * .25, np.sin(w) * .25, a.uniform(.1, 1.7, 40)], 1); E.puf = fx.Polvo('puf', 40, E.pie, np.stack([np.cos(w) * a.uniform(.6, 2.6, 40), np.sin(w) * a.uniform(.6, 2.6, 40), a.uniform(.2, 1.2, 40)], 1), 1., 1.1, (74, 70, 76)); E.pol = fx.Polvo('pol', 40, E.pie * (1, 1, .05), np.stack([np.cos(w) * a.uniform(1, 3, 40), np.sin(w) * a.uniform(1, 3, 40), a.uniform(.1, .8, 40)], 1), .6, .8)
        n = 90; q = a.uniform(-.5, .5, (n, 3)); q[:, 2] = np.where(q[:, 0] < 0, a.uniform(0, 1, n), a.uniform(0, .5, n)); E.rom = fx.Estallido('rom', ['birch_planks'] * n, q, np.stack([q[:, 0] * 2.4, q[:, 1] * 2.4 + a.uniform(-.4, .4, n), a.uniform(-.2, 1.2, n)], 1), a.uniform(.07, .17, n), 3, 9., True, 0.); E.rP = E.rom.P.copy(); E.rV = E.rom.V.copy()
        E.so = [Soga('soga%d' % k, 54) for k in range(5)]; E.gota = Motas('gota', 26, mc.liso('sudor', (150, 200, 250), .1, .4)); E.gr = a.uniform(0, 1, (26, 4))
        # gente: doce vecinos, el que cae al principio y tu
        al = lambda n, of, **k: seres.Aldeano(n, of, **k); E.s = bichos.Jugador(); E.p = al('panadero', 'butcher'); E.m = al('ella', 'cleric', sombrero=False); E.v = al('viejo', None, esc=.95); E.n = al('nino', None, esc=.60, cabeza=1.18)
        E.b, E.c, E.d, E.e, E.f = al('vb', 'fisherman'), al('vc', 'mason', sombrero=False), al('vd', 'librarian'), al('ve', 'farmer'), al('vf', 'shepherd'); E.g, E.h, E.i, E.k = al('vg', 'armorer', sombrero=False), al('vh', 'fletcher'), al('vi', 'cartographer', sombrero=False), al('vk', 'toolsmith', sombrero=False)
        E.z = al('tiznado', 'butcher'); tizna(E.z, mc.liso('hollin', (30, 28, 30), .95))
        fx.TEX['coal_block'] = ('block/coal_block',) * 3 + (None,); q = a.uniform(-1, 1, (70, 3)); E.cen = fx.Estallido('cen', ['coal_block'] * 70, q * (.24, .24, .85) + (0, 0, .92), q[:, [1, 2, 0]] * (.5, .5, .4), a.uniform(.10, .21, 70), 5, 9., True, 0.)
        E.gente = dict(z=E.z, s=E.s, p=E.p, m=E.m, v=E.v, n=E.n, b=E.b, c=E.c, d=E.d, e=E.e, f=E.f, g=E.g, h=E.h, i=E.i, k=E.k)
        pe, fl = mc.liso('pelo', (112, 58, 26), .9), mc.liso('flor', (240, 86, 130), .7, .1); ca = E.m.j['cab']; P = lambda s, n, w, h, m, l, g: placa(n, w, h, m, s, tuple(q * Q for q in l), g)
        P(ca, 'pe1', 9, 11, pe, (-5.2, 0, 4.2), 3); P(ca, 'pe2', 9, 1.2, pe, (-5, 0, 10.3), 8.6); [P(ca, 'pe%d' % (4 + k), 1., 8, pe, (-4.6, 4.5 * k, 5.6), 6) for k in (-1, 1)]; P(ca, 'flo', 2.4, 2.4, fl, (2, 4.6, 8), 2.4)
        bl = mc.liso('cana', (238, 238, 234), .95, .05); cv = E.v.j['cab']; P(cv, 'ba1', 8.2, 5.2, bl, (3.2, 0, -1.6), 1.6); P(cv, 'ba2', 5, 3, bl, (3.0, 0, -5), 1.4); P(cv, 'big', 6, 1.2, bl, (4., 0, 1.5), 1.2); [P(cv, 'la%d' % k, 1., 4, bl, (-3.6, 4.3 * k, 4.4), 6) for k in (-1, 1)]; P(cv, 'nuca', 8.6, 4, bl, (-5., 0, 4.4), 1.4)
        for q in E.v.cej: q.data.materials[0] = bl
        pa, pb = mc.liso('paja', (222, 184, 92), .9), mc.liso('cinta', (150, 44, 36), .9); E.som = vacio('som'); P(E.som, 'so1', 15, 1, pa, (-7.5, 0, .5), 15); P(E.som, 'so2', 8.4, 4, pa, (-4.2, 0, 3), 8.4); P(E.som, 'so3', 8.8, 1.2, pb, (-4.4, 0, 1.6), 8.8); E.grupos['som'] = E.som
        E.bas = vacio('bas'); P(E.bas, 'ba', 1.3, 15, mc.liso('palo', (92, 60, 34), .9), (-.65, 0, 7.5), 1.3); E.grupos['bas'] = E.bas
        E.hac = vacio('hacha', E.v.manoD); item('hacm', 'item/iron_axe', E.hac, 1.15); E.grupos['hacha'] = E.hac; E.pan = vacio('pan'); item('panm', 'item/bread', E.pan, .8, (8, 8), 0); E.grupos['pan'] = E.pan
        E.sueltos += [E.cen.c, E.ray, E.hu.s, E.puf.s, E.pol.s, E.rom.c, E.gota, *E.so]

    def base(E, amb, ver=(), gente=(), sillas=None):
        super().base(amb, ver, gente)
        for q in E.hac.children_recursive: q.hide_render = 'hacha' not in ver
        if 'sillas' in ver: E.corro(12 if sillas is None else sillas)
        E.cam_.rotation_euler = (0, 0, 0)

    # ---------- ayudas ----------
    def ens(E, o, si):
        for q in [o] + list(o.children_recursive): q.hide_render = not si
    def silla(E, k, x, y, g, si=True): v = E.sil[k]; v.location = (x, y, 0); v.rotation_euler = (0, 0, rad(g)); E.ens(v, si)
    def corro(E, cuales, r=R):
        """cuales: cuantas sillas (seguidas) o la lista de las que quedan. La k esta en el angulo 30k, mirando al centro."""
        L = range(cuales) if isinstance(cuales, int) else cuales
        for k in range(12): a = rad(30 * k); E.silla(k, r * math.cos(a), r * math.sin(a), 30 * k + 180, k in L)
    def sienta(E, s, k, t=0., f=0., **p):
        """Sienta a s en la silla k, agarrado al asiento con las dos manos."""
        v = E.sil[k]; g = v.rotation_euler.z; s.en(v.location.x + .06 * math.cos(g), v.location.y + .06 * math.sin(g), v.location.z, math.degrees(g)); w = math.sin(t * 2.3 + f); ni = s is E.n
        d = dict(alto=5.6 if ni else -1.3, musI=(86, 5), musD=(86, 5), braI=(4, 10), braD=(4, 10), antI=6, antD=6, tor=(2 + w, 0), cab=(2 * w, 6 * math.sin(t * 1.3 + f)))
        if s is E.s: d.update(panI=-84, panD=-84)
        d.update(p); s.pose(**d)
    def quema(E, L):
        """Marcas negras en el suelo donde ha caido un rayo."""
        for k, q in enumerate(E.que): q.hide_render = k >= len(L); q.location = (*L[k], .006) if k < len(L) else (0, 0, -50)
    def nube(E, c, z=4.2, e=1., dentro=0.): E.nub.hide_render = e < .03; E.nub.location = (c[0], c[1], z); E.nub.scale = (max(.02, e),) * 3; E.nuc.hide_render = dentro < .03; E.nuc.scale = (.3 + .85 * dentro,) * 3
    def cae(E, t, c, z=4.2, forma=1, h=2.0):
        """El rayo: un fogonazo y un segundo mas flojo; luego, nada. Devuelve la fuerza de la luz."""
        k = 1. if 0 <= t < .13 else .55 if .19 <= t < .27 else 0.
        if k: E.ray.en((c[0], c[1], z), (c[0], c[1], h), forma + (t > .15), .10 * k + .03)
        else: E.ray.nada()
        bombilla(E.b1, (c[0] + .7, c[1] - .7, h + .5), 420 * k + 90 * golpe(t, .27, .4), (190, 212, 255)); return k
    def campanada(E, t, k=1.): E.cam_.rotation_euler = (0, rad(46 * k * math.sin(t * 11) * math.exp(-max(0, t) * .7)) if t > 0 else 0, 0)
    def rompe(E, t, k):
        """La silla k se deshace en trozos."""
        v = E.sil[k]; g = v.rotation_euler.z; c, e = math.cos(g), math.sin(g); G = np.array([[c, e, 0], [-e, c, 0], [0, 0, 1.]]); E.rom.P = E.rP @ G + np.array(v.location); E.rom.V = E.rV @ G; E.ens(v, t < 0); E.rom.en(t)
    def suda(E, s, t, k=1.):
        bpy.context.view_layer.update(); M = s.j['cab'].matrix_world; r = E.gr; f = (t * (.4 + r[:, 0]) + r[:, 1]) % 1; E.gota.pon(np.array([M @ Vector((4.4 * Q, (a - .5) * 7.4 * Q, (9.5 - 6 * b) * Q)) for a, b in zip(r[:, 2], f)]), np.where((r[:, 3] < k)[:, None], (.02, .022, .042), 0.))
