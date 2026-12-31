# La aldea donde llueve encima de quien miente: una calle con tu casa al fondo (entera, ardiendo o quemada) y la de tu mejor amigo con porche.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem',)]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx, aldea
from mc import Mundo, vacio, objeto
from seres import Q, rad, placa
from comun import *

aldea.CASAS = [('houses/plains_library_1', -34, 5, 1), ('houses/plains_small_house_1', 11, 4, 1), ('houses/plains_small_house_7', -5, -12, 3), ('houses/plains_medium_house_1', -21, -18, 3), ('houses/plains_small_house_3', 6, -12, 3)]
aldea.FAROLAS = [(-4, 3), (9, -4), (-17, 5), (14, 2)]
A['nublado'] = (((176, 190, 206), (128, 146, 172), (84, 104, 136)), (1.6, (214, 226, 240)), (-140, 62), 1.0, (150, 166, 188), .005, 18, (120, 130, 148), 0)      # la sombra de la nube encima


class Motas:
    """Cajitas sueltas sin girar: gotas, salpicaduras, charco."""
    def __init__(s, nombre, n, mat): s.n = n; s.o = objeto(nombre, np.zeros((n * 24, 3)), np.zeros((n * 24, 2)), [0] * (n * 6), [mat])
    def pon(s, P, T): V = fx.ESQC[None] * np.asarray(T)[:, None, None, :] + np.asarray(P)[:, None, None, :]; s.o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.o.data.update()
    def nada(s): s.pon(np.full((s.n, 3), -700.), np.zeros((s.n, 3)))


class Lluvia:
    """Chaparron de una sola nube. k: cuanta cae (0 a 1). cab: altura de la cabeza que tapa el centro."""
    def __init__(s, nombre, mat, n=170, m=110, seed=3): r = np.random.default_rng(seed); s.u = r.uniform(0, 1, (n, 5)); s.w = r.uniform(0, 1, (m, 4)); s.tab = r.uniform(0, 1, (997, 4)); s.h = Motas(nombre, n, mat); s.g = Motas(nombre + 'g', m, mat); s.h.o.visible_shadow = False
    def nada(s): s.h.nada(); s.g.nada()
    def sitio(s, a, b, c, R, caja):
        if caja: return c[0] + (a - .5) * caja[0], c[1] + (b - .5) * caja[1]
        r = R * np.sqrt(a); return c[0] + r * np.cos(6.2832 * b), c[1] + r * np.sin(6.2832 * b)
    def en(s, t, c, R=.95, z1=3.3, k=1., z0=0., cab=None, caja=None, v=10.):
        u = s.u; x, y = s.sitio(u[:, 0], u[:, 1], c, R, caja); su_ = np.full(len(u), z0, float)
        if cab: su_[np.hypot(x - c[0], y - c[1]) < .30] = cab
        z = z1 - (t * v * (.9 + .2 * u[:, 3]) + u[:, 2] * 40) % (z1 - su_ + .5); s.h.pon(np.stack([x, y, z], 1), np.where(((z > su_ + .16) & (u[:, 4] < k))[:, None], (.018, .018, .34), 0.))
        w = s.w; q = (t + 9 * w[:, 0]) / .30; c_ = q.astype(int); f = q - c_; b = s.tab[(np.arange(len(w)) * 37 + c_ * 61) % 997]; x, y = s.sitio(b[:, 0], b[:, 1], c, R, caja); h = np.full(len(w), z0, float)
        if cab: h[np.hypot(x - c[0], y - c[1]) < .30] = cab
        a = b[:, 2] * 6.2832; d = .22 * f; s.g.pon(np.stack([x + d * np.cos(a), y + d * np.sin(a), h + .03 + (1.5 + b[:, 3]) * .30 * f - 5 * (.30 * f) ** 2 * 1.4], 1), np.where((w[:, 1] < k)[:, None], (.040 * (1 - .6 * f))[:, None] * np.ones(3), 0.))


class Fuego:
    """Llamas del juego en una lista de sitios (x, y, z, tamano), cada una con su fuerza."""
    def __init__(s, nombre, L, llama):
        s.L = np.array(L, float); s.ll = llama; U = [(0, 0), (0, 1), (1, 1), (1, 0)] * 4; s.o = objeto(nombre, np.zeros((len(L) * 16, 3)), np.tile(np.array(U, float), (len(L), 1)), [0] * (len(L) * 4), [llama.m]); s.o.visible_shadow = False
        B = []
        for a in range(4): g = a * math.pi / 2; c, e = math.cos(g), math.sin(g); B += [(.28 * c - w * e, .28 * e + w * c, h) for w, h in ((-.5, 1.4), (-.5, 0), (.5, 0), (.5, 1.4))]
        s.B = np.array(B)
    def en(s, t, k=1.):
        k = np.broadcast_to(k, len(s.L)); f = k * (1 + .12 * np.sin(t * 9 + np.arange(len(s.L)) * 1.7)); V = s.B[None] * np.stack([np.minimum(1, .4 + f) * (f > .03), np.minimum(1, .4 + f) * (f > .03), f], 1)[:, None] * s.L[:, 3][:, None, None] + s.L[:, None, :3]; s.o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.o.data.update(); s.ll.en(t)
    def nada(s): s.o.data.vertices.foreach_set('co', np.full(len(s.L) * 48, -700, np.float32)); s.o.data.update()


class Humo:
    """Columna que no para: cada bocanada nace, sube y se abre."""
    def __init__(s, nombre, n, rgb, alfa=.8, vida=2.6, seed=6): s.s = fx.Sprites(nombre, ['big_smoke_%d' % k for k in range(12)], n, rgb, .0, alfa); s.r = np.random.default_rng(seed).uniform(0, 1, (n, 6)); s.v = vida
    def nada(s): s.s.nada()
    def en(s, cam, t, c, R=(2., 2.), sube=1.6, tam=1.6, k=1.):
        r = s.r; f = (t / s.v + r[:, 0]) % 1; P = np.stack([c[0] + (r[:, 1] - .5) * 2 * R[0] + .5 * f, c[1] + (r[:, 2] - .5) * 2 * R[1] + .4 * f * (r[:, 3] - .5), c[2] + sube * s.v * f], 1); s.s.pon(cam, P, np.where(r[:, 4] < k, tam * (.45 + .9 * f) * np.minimum(1, (1 - f) * 4), 0), (f * 12).astype(int), np.floor(r[:, 5] * 4) * math.pi / 2)


def camino(x, y): return -.0625 if x > -5 and -2 <= y < 2 else 0.                 # el camino de tierra es un dieciseisavo mas bajo


def tu_casa(quemada=False):
    """x de -14 a -8, y de -3 a 3; la puerta mira a la calle (cara en x = -7)."""
    M = Mundo(); r = random.Random(9); H = set()                                # H: lo que queda en pie (lo quemado no flota)
    def P(x, y, z, b, **k):
        if quemada:
            if z >= 2 and ((x, y, z - 1) not in H or r.random() < .22): return
            H.add((x, y, z))
            b, k = (r.choice(('coal_block', 'coal_block', 'dark_oak_planks')), {}) if b != 'cobblestone' else (r.choice(('cobblestone', 'blackstone')), {})
        M.pon(x, y, z, b, **k)
    for x in range(-14, -7):
        for y in range(-3, 4):
            M.pon(x, y, -1, 'coal_block' if quemada and r.random() < .5 else 'oak_planks')
            if x not in (-14, -8) and y not in (-3, 3): continue
            for z in range(3):
                if x == -8 and y == 0 and z < 2: continue
                if x in (-14, -8) and y in (-3, 3): P(x, y, z, 'oak_log', axis='y')
                elif z == 1 and ((x == -8 and abs(y) == 2) or (x == -11)):
                    if not quemada: P(x, y, z, 'glass')
                else: P(x, y, z, 'cobblestone' if z == 0 else 'oak_planks')
    for i in range(5):
        for x in range(-15, -6):
            for y, f in ((-4 + i, 'north'), (4 - i, 'south')):
                if -13 <= x <= -10 and i >= 2: continue                        # el agujero por donde entra la lluvia
                if i == 4: P(x, 0, 6, 'spruce_slab', type='bottom', waterlogged='false')
                else: P(x, y, 2 + i, 'spruce_stairs', facing=f, half='bottom', shape='straight', waterlogged='false')
        for x in (-14, -8): [P(x, y, 2 + i, 'oak_planks') for y in range(-3 + i, 4 - i) if i]
    return M


class Aldea(Escenario):
    def construye(E):
        M = aldea.aldea(arboles=170); rnd = random.Random(3)
        for x in range(-16, -5):
            for y in range(-5, 6):
                for z in range(0, 9): M.quita(x, y, z)
                M.pon(x, y, -1, 'grass_block', snowy='false')
        for x in range(-1, 10):
            for y in range(2, 14):
                for z in range(0, 9): M.quita(x, y, z)
                M.pon(x, y, -1, 'grass_block', snowy='false')
        for x in range(-7, -5): [M.pon(x, y, -1, 'dirt_path') for y in range(-2, 2)]
        for x in range(-14, -7): [M.quita(x, y, -1) for y in range(-3, 4)]
        for x in range(-9, 11): [M.quita(x, y, z) for y in range(-7, 6) for z in (0, 1) if M.b.get((x, y, z), ('',))[0] in ('short_grass', 'poppy', 'dandelion', 'cornflower', 'oxeye_daisy')]       # nada delante de la camara
        # la casa del amigo: x de 1 a 7, pared en y = 6 y porche hasta y = 2
        for x in range(1, 8):
            for y in range(3, 12):
                M.pon(x, y, -1, 'spruce_planks')
                if y < 6 or (x not in (1, 7) and y not in (6, 11)): continue
                for z in range(4):
                    if y == 6 and x == 4 and z < 2: continue
                    M.pon(x, y, z, *(('spruce_log',) if x in (1, 7) and y in (6, 11) else ('glass',) if z == 1 and y == 6 and x in (2, 6) else ('cobblestone',) if z == 0 else ('birch_planks',)))
        for x in (1, 7): [M.pon(x, 3, z, 'spruce_fence', **valla()) for z in range(3)]
        for x in range(0, 9):
            for y in range(2, 6): M.pon(x, y, 3, 'spruce_slab', type='bottom', waterlogged='false')
            for i in range(4): M.pon(x, 5 + i, 4 + i, 'spruce_stairs', facing='north', half='bottom', shape='straight', waterlogged='false'); M.pon(x, 12 - i, 4 + i, 'spruce_stairs', facing='south', half='bottom', shape='straight', waterlogged='false')
        for x in (1, 7):
            for i in range(4): [M.pon(x, y, 4 + i, 'birch_planks') for y in range(6 + i, 12 - i)]
        M.pon(6, 5, 0, 'potted_poppy'); M.pon(2, 5, 0, 'barrel', facing='up', open='false')
        E.mundo = M.malla('mundo'); E.casa = tu_casa().malla('casa'); E.ruina = tu_casa(True).malla('ruina'); E.grupos.update(mundo=E.mundo, casa=E.casa, ruina=E.ruina)
        # agua, nube y charco
        ag = mc.liso('agua', (132, 184, 250), .12, .42); E.l1, E.l2, E.l3 = Lluvia('l1', ag), Lluvia('l2', ag, 260, 160, 5), Lluvia('l3', ag, 200, 90, 8); E.gota = Motas('gota', 26, ag); r = random.Random(4); E.gr = np.random.default_rng(3).uniform(0, 1, (26, 4))
        neg = mc.liso('negra', (52, 58, 74), .95, .03); clara = mc.liso('negra2', (86, 94, 114), .95, .04)
        def cajas(n, L, m): P = np.array(L, float); V = np.einsum('klj,nj->nklj', np.asarray(fx.ESQC), P[:, 3:]) + P[:, None, None, :3]; return objeto(n, V.reshape(-1, 3), np.zeros((len(P) * 24, 2)), [r.randrange(2) for _ in range(len(P) * 6)] if len(m) > 1 else [0] * (len(P) * 6), m)
        for n in ('nub1', 'nub2'): E.grupos[n] = cajas(n, [(r.gauss(0, .52), r.gauss(0, .52), r.uniform(0, .5), r.uniform(.5, .95), r.uniform(.5, .95), r.uniform(.28, .5)) for _ in range(22)], [neg, clara])
        E.charco = cajas('charco', [(q * math.cos(a), q * math.sin(a), 0, r.uniform(.3, .6), r.uniform(.3, .6), .012 + .002 * k) for k, (q, a) in enumerate((r.uniform(0, .85), r.uniform(0, 6.28)) for _ in range(20))], [mc.liso('charco', (58, 72, 96), .04, 0.)]); E.grupos['charco'] = E.charco
        # fuego y humo de tu casa
        g = np.random.default_rng(2); L = [(x + .5, y + .5, z, g.uniform(.9, 1.6)) for x, y, z in [(-8 + .4, -2, 1), (-8 + .4, 2, 1), (-8 + .3, 1, 2.1), (-8 + .3, -1, 2.1)] + [(x, y, 7 - abs(y) - .3) for x in range(-14, -6) for y in (-3, -2, -1, 0, 1, 2, 3) if g.random() < .55]]; E.fl = Anim('block/fire_0', .05, 1.3); E.f1 = Fuego('f1', L, E.fl)
        L = [(-12.5, -1.6, 0, 1.3), (-12.4, .3, 0, 1.5), (-12.6, 1.9, 0, 1.4), (-11.2, 2.2, 0, 1.2), (-10., 2.3, 0, 1.0), (-11.4, -2.1, 0, 1.3), (-10.2, -2.2, 0, 1.1), (-8.9, 2.1, 0, .9), (-8.9, -2.0, 0, 1.0), (-13.2, -.6, 1.5, 1.4), (-13.2, 1.2, 1.8, 1.2), (-12.6, -2.4, 1.6, 1.2), (-11, 2.5, 1.9, 1.2)]; E.f2 = Fuego('f2', L, E.fl)
        E.hu = Humo('hu', 60, (70, 66, 70)); E.va = Humo('va', 46, (214, 220, 228), .55, 1.5, 9); E.as_ = fx.Sprites('ascuas', ['flame'], 40, (255, 200, 130), 3.); E.ar = g.uniform(0, 1, (40, 5))
        # gente
        al = lambda n, of, **k: seres.Aldeano(n, of, **k)
        E.s = bichos.Jugador(); E.a = al('amigo', 'farmer'); E.p = al('panadero', 'butcher'); E.b, E.c, E.d = al('vb', 'fisherman'), al('vc', 'mason', sombrero=False), al('vd', 'librarian'); E.n = al('nino', None, esc=.60, cabeza=1.18)
        E.gente = dict(s=E.s, a=E.a, p=E.p, b=E.b, c=E.c, d=E.d, n=E.n)
        for q in E.gente.values(): q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + camino(x, y), giro)
        E.pan = vacio('pan', E.p.manoD); item('panm', 'item/bread', E.pan, .72, (8, 8), 0); E.grupos['pan'] = E.pan
        E.mec = vacio('mechero'); item('mecm', 'item/flint_and_steel', E.mec, .5, (8, 8), 0); E.grupos['mechero'] = E.mec
        E.sueltos += [E.l1, E.l2, E.l3, E.gota, E.f1, E.f2, E.hu, E.va, E.as_]

    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente)
        for n in ('pan', 'mechero'):                                          # cuelgan de una mano: ver() de su dueno los volveria a ensenar
            for q in E.grupos[n].children_recursive: q.hide_render = n not in ver

    # ---------- ayudas ----------
    def nube(E, n, c, z=3.35, e=1.): o = E.grupos[n]; o.hide_render = e < .03; o.location = (c[0], c[1], z); o.scale = (max(.02, e),) * 3
    def moja(E, c, k=1.): E.charco.hide_render = k < .03; E.charco.location = (c[0], c[1], .006 + camino(*c[:2])); E.charco.scale = (max(.02, k), max(.02, k), 1)
    def chorrea(E, s, t, k=1.):
        """Gotas que resbalan por la cara y se quedan colgando de la barbilla."""
        bpy.context.view_layer.update(); M = s.j['cab'].matrix_world; r = E.gr; f = (t * (.5 + r[:, 0]) + r[:, 1]) % 1; P = np.array([M @ Vector((4.35 * Q, (a - .5) * 7.4 * Q, (9.5 - 9.5 * b) * Q)) for a, b in zip(r[:, 2], f)]); E.gota.pon(P, np.where((r[:, 3] < k)[:, None], (.018, .020, .040), 0.))
    def da(E, s, mano='D', r=(0, 0, 0), p=(0, 0, 0)): E.mec.parent = s.j['ant' + mano]; E.mec.location = Vector((0, 0, -6.6 * Q)) + Vector(p); E.mec.rotation_euler = tuple(rad(q) for q in r); E.mec.scale = (1,) * 3
    def deja(E, p, r=(0, 0, 0)): E.mec.parent = None; E.mec.location = p; E.mec.rotation_euler = tuple(rad(q) for q in r)
    def ascuas(E, t, c, R, alto=4., k=1.): r = E.ar; f = (t * (.35 + .4 * r[:, 0]) + r[:, 1]) % 1; E.as_.pon(E.cam, np.stack([c[0] + (r[:, 2] - .5) * 2 * R + .3 * np.sin(6 * f + r[:, 4] * 6), c[1] + (r[:, 3] - .5) * 2 * R, c[2] + alto * f], 1), np.where(r[:, 4] < k, .13 * (1 - f), 0), np.zeros(40, int))
