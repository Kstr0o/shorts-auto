# Banco de aperturas: solo los dos primeros segundos de cada historia nueva, para elegir gancho antes de escribir nada mas.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-mentira', 'mentira', 'historia-miedo', 'miedo', 'historia-sillas', 'sillas')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, mundo, seres, bichos, efectos as fx, comun
from mc import vacio, pieza
from seres import Q, rad, Ser, placa
from comun import *
from miedo import cajas, Gallina
from sillas import tabla
fx.TEX.update(grass2=('block/grass_block_top',) * 3 + (mc.VERDE,), snow=('block/snow',) * 3 + (None,))

comun.A['vivo'] = (((150, 206, 255), (74, 156, 255), (30, 96, 232)), (5.2, (255, 244, 214)), (-38, 50), 1.15, (150, 200, 255), .0015, 40, (255, 255, 255), 0)
comun.A['nieve'] = (((168, 198, 240), (110, 154, 226), (60, 104, 200)), (4.2, (232, 240, 255)), (-38, 44), 1.1, (160, 190, 236), .012, 14, (230, 240, 255), 0)
OFF = dict(aldea=0, pueblo=400, lago=800, nieve=1200, lava=1600)                  # cada sitio, muy lejos de los demas en y


def casa(M, x1, y0, w, f, h, pared, poste, tejado, suelo='stone_bricks'):
    """Casa de color: fachada en x1 mirando a +x, ancho w en y, fondo f; el tejado cae hacia la camara."""
    x0 = x1 - f
    for x in range(x0, x1):
        for y in range(y0, y0 + w):
            b = x in (x0, x1 - 1) or y in (y0, y0 + w - 1); e = x in (x0, x1 - 1) and y in (y0, y0 + w - 1); M.pon(x, y, -1, suelo)
            for z in range(h):
                if b: M.pon(x, y, z, *((poste,) if e else (suelo if z == 0 else pared,)), **(dict(axis='y') if e and 'log' in poste else {}))
    my = y0 + w // 2; M.pon(x1 - 1, my, 0, 'oak_door', facing='west', half='lower', hinge='left', open='false', powered='false'); M.pon(x1 - 1, my, 1, 'oak_door', facing='west', half='upper', hinge='left', open='false', powered='false')
    for y in (y0 + 1, y0 + w - 2): M.pon(x1 - 1, y, 1, 'glass')
    n = (f + 2) // 2
    for i in range(n + 1):
        for y in range(y0 - 1, y0 + w + 1):
            a, b = x1 - i, x0 - 1 + i
            if a <= b: M.pon(a, y, h + i - 1 if a < b else h + i - 1, tejado, ) if a == b else None; continue
            M.pon(a, y, h + i - 1, tejado + '_stairs', facing='west', half='bottom', shape='straight', waterlogged='false'); M.pon(b, y, h + i - 1, tejado + '_stairs', facing='east', half='bottom', shape='straight', waterlogged='false')
        for y in (y0, y0 + w - 1):
            for x in range(x0 + i, x1 - i): M.pon(x, y, h + i - 1, pared) if i else None


class Puf(Ser):
    """El pez globo hinchado del juego, con aletas que se mueven y dos patitas de cana."""
    def __init__(s, nombre='puf', esc=3.):
        M = [mc.material('entity/fish/pufferfish', nombre='puf', rug=.6)]; s.raiz = vacio(nombre); s.raiz.scale = (esc,) * 3; s.alto = 4 * Q; s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, s.alto)); s.j = {}; W = dict(tw=32, th=32)
        def pz(n, cj, piv, pa): o = pieza(nombre + n, cj, M, piv, pa, **W); s.j[n] = o; return o
        c = pz('cab', [(0, 0, -4, -4, -4, 8, 8, 8)], (0, 0, 0), s.cad); pz('aD', [(24, 0, -2, 0, -1, 2, 1, 2)], (-4, -1, -1), c); pz('aI', [(24, 3, 0, 0, -1, 2, 1, 2)], (4, -1, -1), c)
        for k, (u, v, y, z, w) in enumerate(((15, 17, -4, -4, 8), (14, 16, -4, 0, 8), (23, 18, -4, 4, 8), (15, 20, 4, -4, 8), (15, 20, 4, 0, 8), (15, 20, 4, 4, 8))): pz('p%d' % k, [(u, v, -4, -1 if y < 0 else 0, z, w, 1, 0)], (0, y, 0), c)
    def cara(s, **k): pass
    def pose(s, ala=0., cab=(0, 0, 0), **_): s.j['aI'].rotation_euler = (rad(-ala), 0, 0); s.j['aD'].rotation_euler = (rad(ala), 0, 0); s.cad.rotation_euler = tuple(rad(q) for q in cab)


def tubo(nombre, n, px, m):
    c = fx.Cadena.__new__(fx.Cadena); c.n, c.px = n, px; c.m = m; c.o = mc.objeto(nombre, np.zeros((n * 16, 3)), np.zeros((n * 16, 2)), [0] * (n * 4), [m]); return c
def tiende(c, P):
    """Coloca la cuerda por los puntos P (n+1)."""
    P = np.asarray(P, float); D = np.diff(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; u = np.cross(D, (0, 0, 1.)); u[np.linalg.norm(u, axis=1) < .02] = (0, 1., 0); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(D, u); h = c.px / 2; C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; V = []
    for k in range(c.n):
        for q in range(4):
            a, b = C[q], C[(q + 1) % 4]; V += [P[k] + h * (a[0] * u[k] + a[1] * v[k]), P[k] + h * (b[0] * u[k] + b[1] * v[k]), P[k + 1] + h * (b[0] * u[k] + b[1] * v[k]), P[k + 1] + h * (a[0] * u[k] + a[1] * v[k])]
    c.o.data.vertices.foreach_set('co', np.array(V, np.float32).ravel()); c.o.data.update()


class Banco(Escenario):
    SIT = None                                                                   # solo estos sitios; None: todos
    def construye(E):
        G = E.grupos; r = random.Random(7); la = lambda n, **k: mc.material('block/' + n, **k); li = mc.liso; E.L = {}
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        # ---------- cinco sitios con color propio ----------
        def sitio(n, hoja, casas, flores, libre=None, radio=30, arboles=70, hierba=500):
            if E.SIT and n not in E.SIT: grupo(n, (0, OFF[n], 0)); return
            M = mc.Mundo(); [casa(M, *c) for c in casas]; ocup = {(x, y) for x, y, z in M.b}
            li_ = lambda x, y: False if (x, y) in ocup or x > -5 and abs(y) < 9 or any((x + a, y + b) in ocup for a in (-3, 0, 3) for b in (-3, 0, 3)) else (libre(x, y) if libre else True)
            prado(M, r, li_, radio, arboles, 0, hoja=hoja)
            for _ in range(hierba):
                x, y = r.randint(-20, 8), r.randint(-14, 14)
                if (x, y, 0) in M.b or M.b.get((x, y, -1), ('',))[0] != 'grass_block' or x > -4 and abs(y) < 4: continue
                M.pon(x, y, 0, r.choice(('short_grass',) * 4 + flores))
            v = grupo(n, (0, OFF[n], 0)); M.malla(n + 'm', padre=v); return M
        sitio('aldea', 'cherry', [(-8, -10, 7, 6, 4, 'white_concrete', 'cherry_log', 'warped'), (-9, 4, 7, 6, 4, 'yellow_terracotta', 'dark_oak_log', 'warped'), (-16, -4, 7, 6, 5, 'white_concrete', 'cherry_log', 'brick')], ('pink_petals',) * 0 + ('poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'allium'))
        sitio('pueblo', 'oak', [(-7, -11, 7, 6, 4, 'white_concrete', 'oak_log', 'brick'), (-7, 5, 7, 6, 4, 'light_blue_concrete', 'oak_log', 'brick'), (-20, -11, 7, 6, 5, 'yellow_concrete', 'oak_log', 'brick'), (-20, 5, 7, 6, 5, 'white_concrete', 'oak_log', 'brick')], ('poppy', 'dandelion', 'orange_tulip'), arboles=40)
        lago = lambda x, y: None if x < -2 and math.hypot((x + 14) / 13., y / 17.) < 1 else True
        sitio('lago', 'birch', [], ('poppy', 'blue_orchid', 'dandelion'), lago, arboles=60)
        ag = li('agual', (20, 140, 214), .10, .10); v = vacio('agua', G['lago']); cajas('aguam', [(-14, 0, -.32, 28, 36, .30)], [ag]).parent = v; cajas('fondol', [(-14, 0, -3.2, 30, 38, .3)], [la('sand')]).parent = v
        M = mc.Mundo(); [casa(M, *c) for c in [(-9, -11, 7, 6, 4, 'spruce_planks', 'spruce_log', 'dark_oak'), (-9, 5, 7, 6, 4, 'spruce_planks', 'spruce_log', 'dark_oak')]]
        for x in range(-30, 14):
            for y in range(-24, 24): (x, y, -1) in M.b or M.pon(x, y, -1, 'snow_block')
        for _ in range(26):
            x, y = r.randint(-28, -4), r.randint(-22, 22)
            if any((x + a, y + b, -1) in M.b and M.b[(x + a, y + b, -1)][0] != 'snow_block' for a in (-3, 0, 3) for b in (-3, 0, 3)) or abs(y) < 5: continue
            mundo.roble(M, x, y, 0, r.randint(5, 8), r, 'spruce_leaves', 'spruce_log')
        for (x, y, z) in [p for p, q in M.b.items() if 'leaves' in q[0] or 'stairs' in q[0]]:
            if (x, y, z + 1) not in M.b: M.pon(x, y, z + 1, 'snow', layers='2')
        v = grupo('nieve', (0, OFF['nieve'], 0)); M.malla('nievem', padre=v)
        sitio('lava', 'oak', [(3 - 14, -12, 7, 6, 4, 'white_concrete', 'oak_log', 'brick')], ('poppy', 'dandelion'), lambda x, y: y > 9 or y < -9 or x < -14, arboles=30)
        # ---------- piezas ----------
        v = grupo('pozo'); tabla('pozom', [(x, y, z, 1. if not x else .5, 1. if not y else .5, .5, (x * 4 + y * 8 + z * 2) % 3 > 1.2) for x in (-.75, 0, .75) for y in (-.75, 0, .75) for z in (.25, .75) if x or y] + [(x, y, 1.06, 1.16 if not x else .58, 1.16 if not y else .58, .12, 2) for x in (-.80, 0, .80) for y in (-.80, 0, .80) if x or y], [la('cobblestone'), la('mossy_cobblestone'), la('stone_bricks')]).parent = v; E.hueco = cajas('pozoh', [(0, 0, .02, 1.02, 1.02, .05)], [li('negro', (6, 8, 20), .9)]); E.hueco.parent = v
        al = seres.Aldeano; E.s = bichos.Jugador(); E.a = al('abuelo', 'cleric'); E.b = al('abuela', 'shepherd', sombrero=False); E.m = al('madre'); E.f, E.p, E.v, E.e = al('fa', 'farmer'), al('pa', 'butcher'), al('li', 'librarian'), al('he', 'armorer'); E.z = Puf(); E.g = Gallina('gal')
        E.cl = [bichos.Jugador('clon%d' % k) for k in range(11)]; E.nina = bichos.Jugador('nina', 'entity/player/wide/alex'); E.h = bichos.Jugador('hijo'); cajas('narizh', [(4.9 * Q, 0, 2.1 * Q, 2. * Q, 2. * Q, 4.2 * Q)], [li('pielh', (176, 118, 88), .85)]).parent = E.h.j['cab']
        E.gente = dict(s=E.s, a=E.a, b=E.b, m=E.m, f=E.f, p=E.p, v=E.v, e=E.e, z=E.z, g=E.g, n=E.nina, h=E.h, **{'c%d' % k: q for k, q in enumerate(E.cl)})
        # barba blanca y cejas; mono y delantal de la madre
        bl = li('canas', (240, 240, 244), .95); cb = E.a.j['cab']; cajas('barba', [(4.3 * Q, y * Q, z * Q, 1.2 * Q, 1.5 * Q, 1.5 * Q) for y in (-3, -1.5, 0, 1.5, 3) for z in (.2, -1.2, -2.6, -4.)[:4 if abs(y) < 2 else 3]] + [(0, 0, 8.3 * Q, 0, 0, 0)], [bl]).parent = cb
        cajas('canasb', [(-4.2 * Q, 0, 5 * Q, 1.2 * Q, 8.6 * Q, 6 * Q)] + [(0, s * 4.3 * Q, 5.4 * Q, 7.6 * Q, 1. * Q, 5 * Q) for s in (-1, 1)], [bl]).parent = cb; cajas('canasc', [(-.6 * Q, 0, 8.6 * Q, 7.8 * Q, 8.6 * Q, 1.6 * Q), (-3.4 * Q, 0, 10.6 * Q, 4 * Q, 4 * Q, 3.6 * Q)], [bl]).parent = E.b.j['cab']
        pe = li('pelom', (150, 46, 24), .9); cm = E.m.j['cab']; cajas('melenam', [(-.1 * Q, 0, 9. * Q, 9. * Q, 9. * Q, 2.4 * Q), (-4.4 * Q, 0, 3 * Q, 1.6 * Q, 9. * Q, 11 * Q)] + [(-1.2 * Q, s * 4.6 * Q, 3.4 * Q, 6.6 * Q, 1.3 * Q, 10 * Q) for s in (-1, 1)] + [(0, 0, 11.6 * Q, 4.4 * Q, 4.4 * Q, 3. * Q)], [pe]).parent = cm
        E.del_ = cajas('vestido', [(0, 0, -.35 * Q, 7.4 * Q, 9.6 * Q, 24.5 * Q), (3.9 * Q, 0, -4 * Q, .5 * Q, 6.4 * Q, 15 * Q)], [li('rojov', (214, 30, 54), .9), li('blancov', (250, 246, 236), .9)], [0, 1]); E.del_.parent = E.m.j['tor']; E.del_.location.z = 0; rj = bpy.data.materials['rojov']; [cajas('manga' + n, [(0, 0, -2 * Q, 4.7 * Q, 4.7 * Q, 8.6 * Q)], [rj]).__setattr__('parent', E.m.j['bra' + n]) for n in 'ID']
        # jarron roto, tazon, diamante, hilo, cana, palillos
        az = li('jarro', (40, 110, 230), .4); v = grupo('jarron'); E.jr = [cajas('jar%d' % k, [(0, s * .13, .16, .30, .22, .32), (0, s * .10, .38, .18, .14, .14)], [az]) for k, s in enumerate((-1, 1))]; [setattr(o, 'parent', v) for o in E.jr]
        v = grupo('taza'); cajas('tazam', [(0, 0, 0, .34, .34, .16), (0, 0, .09, .26, .26, .03)], [li('madera', (150, 92, 44), .8), li('sopa', (240, 120, 30), .4, .4)], [0, 1]).parent = v
        E.dia = grupo('diamante'); item('diam', 'item/diamond', E.dia, .8, (8, 8), 0, .5).rotation_euler.z = rad(90); E.caña = grupo('cana'); cajas('canam', [(0, 0, .9 + .0, .09, .09, 2.2), (0, 0, 2.3, .06, .06, .9)], [li('canac', (120, 76, 36), .8)]).parent = E.caña
        cz = E.z.j['cab']; tabla('pufs', [(0, 0, 4.6 * Q, 12 * Q, 12 * Q, 1. * Q, 0), (0, 0, 6.2 * Q, 7 * Q, 7 * Q, 2.6 * Q, 0), (0, 0, 5.4 * Q, 7.3 * Q, 7.3 * Q, .9 * Q, 1)], [la('hay_block_side'), la('red_wool')]).parent = cz
        E.vara = tubo('vara', 10, .085, li('varac', (122, 78, 38), .8)); G['vara'] = E.vara.o; E.sur = grupo('surcos'); cajas('surm', [(.5, s_ * .46, .012, 1., .17, .02) for s_ in (-1, 1)], [la('dirt')]).parent = E.sur
        E.hilo = tubo('hilo', 14, .035, li('hiloc', (250, 250, 250), .6, .6)); G['hilo'] = E.hilo.o; E.soga = tubo('soga', 22, .17, li('sogac', (236, 24, 40), .8, .12)); G['soga'] = E.soga.o; E.soga2 = tubo('soga2', 10, .10, li('sogac2', (250, 200, 30), .8, .1)); G['soga2'] = E.soga2.o
        # la ola de lava: columnas de bloques con cresta que vuela hacia +x
        E.lav = Anim('block/lava_still', .1, 1.25); C = []
        for y in range(-5, 6):
            H = 6.4 - .09 * y * y + .5 * math.sin(y * 2.1)
            for k in range(int(H * 2)): u = (k + .5) / (H * 2); fr = -1.7 * math.sin(u * 2.9) + 3.7 * u ** 2.6; C.append((fr - 2.2, y * .8, k * .5 + .25, 4.4 - 1.9 * u, .8, .5, 0))
            C.append((fr + .25, y * .8, H - .62 - .25 * (y % 2), .5, .8, .8 + .5 * (y % 2), 0))
        v = grupo('ola'); tabla('olam', C, [E.lav.m]).parent = v
        # circulo de verano
        E.ver_ = fx.Cubos('verano', ['grass2'] * 90); E.cel = np.array([(x, y) for x in range(-6, 7) for y in range(-6, 7)], float); E.fl = []
        for k in range(26): v = bloque('flor%d' % k, {(0, 0, 0): (('poppy', 'dandelion', 'cornflower', 'allium', 'orange_tulip')[k % 5], {})}, None); v2 = vacio('flv%d' % k); v.parent = v2; v.location = (-.5, -.5, 0); G['flv%d' % k] = v2; E.fl.append((v2, r.uniform(0, 6.283), math.sqrt(r.random())))
        # la torre de cosas en la cabeza
        E.tor_ = grupo('torre'); E.pis = []; D = [('chest', dict(facing='east')), ('magenta_wool', {}), ('crafting_table', {}), ('yellow_wool', {}), ('furnace', dict(facing='east')), ('light_blue_wool', {}), ('barrel', dict(facing='up', open='false')), ('red_wool', {}), ('bookshelf', {}), ('lime_wool', {}), ('anvil', dict(facing='east'))]
        for k, (b, p) in enumerate(D): v = vacio('piso%d' % k, E.tor_); bloque('pisom%d' % k, {(0, 0, 0): (b, p)}, v, (-.5, -.5, 0)); v.location = (0, 0, k * .92); v.scale = (.92 - .0 * k,) * 3; E.pis.append(v)
        E.flr = grupo('florc'); bloque('florcm', {(0, 0, 0): ('poppy', {})}, E.flr, (-.5, -.5, 0))
        g = np.random.default_rng(6); n = 70; w = g.uniform(0, 6.283, n); E.gota = fx.Estallido('gota', ['snow'] * n, np.stack([.3 * np.cos(w), .3 * np.sin(w), np.zeros(n)], 1), np.stack([np.cos(w) * g.uniform(1, 4, n), np.sin(w) * g.uniform(1, 4, n), g.uniform(3, 8, n)], 1), g.uniform(.05, .16, n), 3, 15.); E.gP = E.gota.P.copy()
        w = g.uniform(0, 6.283, 40); E.pol = fx.Polvo('pol', 40, np.stack([np.cos(w) * .3, np.sin(w) * .3, g.uniform(0, .25, 40)], 1), np.stack([np.cos(w) * g.uniform(1, 4, 40), np.sin(w) * g.uniform(1, 4, 40), g.uniform(.2, 1.6, 40)], 1), .9, .8, (250, 244, 232)); E.pP, E.pt, E.pV = E.pol.P.copy(), E.pol.t.copy(), E.pol.V.copy()
        E.nr = g.uniform(0, 1, (160, 4)); E.nie = fx.Cubos('copos', ['snow'] * 160); E.sueltos += [E.gota.c, E.pol.s, E.ver_, E.nie]; E.esc0 = {k: q.raiz.scale.copy() for k, q in E.gente.items()}
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente)
        for k, q in E.gente.items(): q.raiz.scale = E.esc0[k]; q.cad.scale = (1, 1, 1)
        for n in ('diamante', 'cana', 'taza', 'jarron', 'florc', 'torre', 'surcos'): o = E.grupos[n]; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); o.location = (0, 0, -60)
    def mano(E, s, n='D'): bpy.context.view_layer.update(); return (s.manoD if n == 'D' else s.manoI).matrix_world.translation.copy()
    def nube_de(E, t, c, e=1., v=1.): E.pol.P = E.pP * e + np.array(c); E.pol.t = E.pt * e; E.pol.V = E.pV * v; E.pol.en(E.cam, t)
    def salpica(E, t, c, e=1.): E.gota.P = E.gP * e + np.array(c); E.gota.en(t)
    def nevada(E, t, c, R=(6, 6, 5), v=3.): r = E.nr; P = np.stack([c[0] + R[0] * (2 * r[:, 0] - 1), c[1] + R[1] * (2 * ((r[:, 1] + .5 * t) % 1) - 1), c[2] + R[2] * (1 - 2 * ((r[:, 2] + v * t / (2 * R[2])) % 1))], 1); E.nie.pon(P, .05 + .05 * r[:, 3], np.zeros((160, 3)))
    def verano(E, cx, cy, R):
        """Casillas de hierba dentro de R y flores; el centro puede moverse: cada casilla sale o se apaga sola."""
        C = E.cel + np.round([cx, cy]); d = np.hypot(C[:, 0] - cx, C[:, 1] - cy); o = np.argsort(d)[:90]; k = np.clip((R - d[o]) / .7, 0, 1); E.ver_.pon(np.stack([C[o, 0], C[o, 1], np.full(90, -.5 + .045)], 1), .998 * (k > .02) * (.55 + .45 * k), np.zeros((90, 3)))
        for v, a, q in E.fl: x, y = cx + R * .92 * q * math.cos(a), cy + R * .92 * q * math.sin(a); v.location = (round(x), round(y), .04); v.scale = (.8,) * 3
