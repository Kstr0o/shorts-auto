# La aldea donde alguien tiene que sujetar la luna: la torre al final de la calle, la luna de bloques, la familia (padre, hijo y madre), la fila de vecinos y el golem.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-olvido', 'olvido')]
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix, Euler
import mc, seres, bichos, olvido, comun
from mc import vacio
from seres import Q, rad, placa
from comun import *
from miedo import cajas
from sillas import tabla
from mentira import Motas, Humo
from olvido import luce, camino

HT, TX = 15., -10.5                                                             # altura del suelo de arriba de la torre y su centro en x
LU = 4.6                                                                        # lado de la luna
PX = -8.35                                                                      # donde se pone quien sujeta
MX = PX - LU / 2 + .55                                                          # y el centro de la luna cuando la sujeta
R3 = Vector((300, 130, 40))                                                     # la escalera por dentro
comun.A['plata'] = (((92, 126, 200), (48, 74, 156), (16, 28, 82)), (3.4, (190, 208, 255)), (-40, 40), 1.7, (52, 72, 130), .002, 34, (98, 120, 176), 1.5)


def pintado(nombre, f, tex):
    """Un jugador con la piel retocada por f."""
    v = mc.pixeles; mc.pixeles = lambda t, *a: f(v(t, *a).copy()) if t == tex else v(t, *a)
    try: return bichos.Jugador(nombre, tex)
    finally: mc.pixeles = v
def _hijo(a):
    """Steve de pequeno: pelo naranja como su madre, sin barba, jersey amarillo."""
    c = a[..., :3].astype(float); lu = c.mean(-1); piel = a[11, 11, :3].copy(); a[13:16, 8:16, :3] = piel
    H = np.zeros(lu.shape, bool); H[:16, :32] = True; H[13:16, 8:16] = False; p = H & (lu < 78) & (a[..., 3] > 0); k = (lu / 52.)[..., None]; a[..., :3][p] = np.clip(np.array((214, 112, 40)) * (.72 + .30 * k), 0, 255)[p]
    t = np.zeros(lu.shape, bool); t[16:] = True; p = t & (c[..., 1] > c[..., 0] + 30) & (c[..., 2] > c[..., 0] + 30); k = (lu / 105.)[..., None]; a[..., :3][p] = np.clip(np.array((240, 184, 56)) * (.35 + .65 * k), 0, 255)[p]; return a
def _mama(a): piel = a[11, 11, :3].copy(); a[12, 9:15, :3] = piel; a[13, 9:11, :3] = piel; a[13, 13:15, :3] = piel; return a


def astro(nombre, L, pal, emis, semilla=3, n=14, crater=7):
    """Cubo de n x n pixeles por cara con crateres hundidos. Su origen, en el centro de la cara de abajo."""
    M = [mc.liso('%s%d' % (nombre, k), c, .85, emis) for k, c in enumerate(pal)]; r = np.random.default_rng(semilla); q = L / n; C, I = [], []; U = np.arange(n) + .5
    for eje in range(3):
        for sg in (-1, 1):
            h = np.zeros((n, n)); m = r.integers(0, 2, (n, n))
            for _ in range(crater):
                a, b, R = r.uniform(1.5, n - 1.5), r.uniform(1.5, n - 1.5), r.choice((1.1, 1.6, 2.3, 2.9)); d = np.hypot(U[:, None] - a, U[None] - b); h[d < R] = 1; m[d < R] = 2 + (r.random((n, n))[d < R] < .35); m[(d >= R) & (d < R + .8) & (h == 0)] = 0
            for i in range(n):
                for j in range(n): p = [0, 0, 0]; t = [q * (1.002 + .003 * eje)] * 3; p[eje] = sg * (L / 2 - q / 2 - .16 * h[i, j]); o = [e for e in range(3) if e != eje]; p[o[0]], p[o[1]] = (i + .5) * q - L / 2, (j + .5) * q - L / 2; C.append((p[0], p[1], p[2] + L / 2, *t)); I.append(int(m[i, j]))
    return cajas(nombre, C, M, I)


class Luna(olvido.Olvido):
    def construye(E):
        super().construye(); G = E.grupos; r = random.Random(4); la = lambda n: mc.material('block/' + n)
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        [setattr(o, 'parent', grupo('tucasa')) for o in [o for o in E.casa.children if abs(o.location.y) < 1]]   # la casa del centro deja su sitio a la torre
        # ---------- la torre ----------
        C = mc.Mundo(); pi = lambda: r.choice(('stone_bricks',) * 6 + ('cracked_stone_bricks', 'mossy_stone_bricks', 'cobblestone')); H = int(HT)
        for x in range(-14, -7):
            for y in range(-4, 4):
                C.pon(x, y, -1, 'stone_bricks')
                bx, by = min(x + 14, -8 - x), min(y + 4, 3 - y); borde = min(bx, by)
                for z in range(0, H):
                    hueco = 0 if z < 3 or z >= H - 2 else 1                     # base y remate mas anchos que el cuerpo
                    if borde == hueco or z >= H - 2 and borde >= 0 and z == H - 1: C.pon(x, y, z, 'spruce_planks' if z == H - 1 and borde > 0 else pi())
        for y in (-1, 0):
            for z in (0, 1, 2): C.quita(-8, y, z)
            for z in (5, 6, 10, 11): C.quita(-9, y, z)
        for y in (-3, 2):
            for z in range(3, H - 2): C.pon(-9, y, z, 'spruce_log', axis='y')
        for y in (-2, 1): C.pon(-8, y, 3, 'lantern', hanging='false', waterlogged='false')
        v = grupo('torre'); C.malla('torrem', padre=v); ti = [luce('torrel%d' % k, c, e) for k, (c, e) in enumerate((((255, 176, 74), 1.5), ((250, 156, 56), 1.25), ((255, 196, 100), 1.7)))]
        L = [(-8.45, (j + .5) / 4, z - 1 + (k + .5) / 4, .1, .25, .25) for z in (6, 11) for j in range(-4, 4) for k in range(8)] + [(-7.6, (j + .5) / 4, (k + .5) / 4, .1, .25, .25) for j in range(-4, 4) for k in range(12)]; cajas('torrev', L, ti, [r.choice((0, 0, 1, 2)) for _ in L]).parent = v   # luz calida a pixeles
        L = [(-8.34, 0, z + d, .14, 2., w, 0) for z in (6, 11) for d, w in ((-.93, .14), (0, .10), (.93, .14))] + [(-8.34, d, z, .13, w, 2., 0) for z in (6, 11) for d, w in ((-.93, .14), (0, .10), (.93, .14))] + [(-7.22, 0, z, .16, 2., .16, 0) for z in (2.08, 2.92)] + [(-7.22, y, 2.5, .15, .12, .9, 0) for y in (-.94, 0, .94)] + [(-7.94, 0, z - 1.06, .30, 2.3, .14, 1) for z in (6, 11)]; tabla('torrem2', L, [la('spruce_planks'), la('stone_bricks')]).parent = v   # marcos, cruceta y alfeizar
        bloque('torrepu', {(-8, y, z): ('oak_door', dict(facing='west', hinge=b, open='false', powered='false', half=m)) for y, b in ((-1, 'left'), (0, 'right')) for z, m in enumerate(('lower', 'upper'))}, v)
        # almenas: pretil bajo delante, que tapa los pies, y altas a los lados
        L = []
        for y in range(-4, 4): L.append((-7.3, y + .5, HT + .28, .6, 1., .56, y % 2))
        for y in (-4, -3, 2, 3): L.append((-7.3, y + .5, HT + .80, .6, 1., .50, 0))
        for s in (-1, 1): L += [(x + .5, s * 3.7, HT + .5, 1., .6, 1., (x + s) % 2) for x in range(-14, -7)] + [(x + .5, s * 3.7, HT + 1.25, 1., .6, .5, 0) for x in (-14, -12, -10, -8)]
        L += [(-13.7, y + .5, HT + .5, .6, 1., 1., y % 2) for y in range(-4, 4)] + [(-13.7, y + .5, HT + 1.25, .6, 1., .5, 0) for y in (-4, -2, 1, 3)]
        tabla('almenas', L, [la('stone_bricks'), la('cobblestone')]).parent = v
        # ---------- la luna y el sol ----------
        E.mo = grupo('moon'); astro('moonm', LU, ((178, 190, 220), (160, 174, 210), (108, 124, 172), (84, 100, 150)), .40).parent = E.mo
        E.so = grupo('sun'); astro('sunm', LU, ((255, 196, 40), (255, 176, 26), (240, 128, 14), (222, 100, 8)), .75, 8, crater=4).parent = E.so
        # ---------- la gente ----------
        t = 'entity/player/wide/'; E.h = pintado('hijo', _hijo, t + 'steve'); E.m = pintado('mama', _mama, t + 'alex'); na = [mc.liso('nar%d' % k, c, .9) for k, c in enumerate(((222, 122, 46), (204, 104, 36), (238, 146, 66)))]; pe = []
        for y in np.arange(-3.5, 4): pe += [(-4.3, y, z, .7, 1.04, 1.04) for z in np.arange(7.5, -5 - 1.5 * abs(math.sin(y * 2)), -1)]
        for s in (-1, 1): pe += [(x, s * 4.25, z, 1.04, .6, 1.04) for x in np.arange(-3.5, 3) for z in np.arange(7.5, 2 if x > 0 else -3, -1)]
        E.mel = cajas('melena', [tuple(q * Q for q in l) for l in pe], na, [r.randrange(3) for _ in pe]); E.mel.parent = E.m.j['cab']
        for o in E.m.iris: o.data.materials[0] = mc.liso('irism', (60, 130, 60), .5, .1)
        for o in E.h.iris: o.data.materials[0] = mc.liso('irish', (74, 54, 138), .5, .1)
        for q, c in ((E.m, (196, 98, 34)), (E.h, (170, 84, 30))): m = mc.liso('cejn%d' % c[0], c, .9); [o.data.materials.__setitem__(0, m) for o in q.cej]
        E.co = {}; co = mc.liso('chapeta', (232, 132, 112), .9)
        E.chh = cajas('chapetas', [(4.08 * Q, s * 3. * Q, 2.3 * Q, .12 * Q, 1. * Q, .9 * Q) for s in (-1, 1)], [co]); E.chh.parent = E.h.j['cab']
        E.gente.update(h=E.h, m=E.m)
        for k, of in zip('12345', ('librarian', 'cleric', 'mason', 'leatherworker', 'shepherd')): E.gente[k] = seres.Aldeano('ve' + k, of)
        E.go = seres.Golem('gol'); E.gente['g'] = E.go
        for n in 'hm12345g': q = E.gente[n]; q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + (camino(x, y) if z < .5 and x < 100 else 0), giro)
        # el bebe: un fardo de lana con su cabecita
        v = grupo('bebe'); tabla('fardo', [(0, 0, 0, .30, .62, .30, 0), (.10, -.06, .03, .16, .40, .30, 1)], [la('white_wool'), la('yellow_wool')]).parent = v; cajas('bebec', [(.06, .34, .05, .30, .26, .28), (.0, .36, .17, .32, .30, .10), (.215, .30, .05, .02, .05, .04), (.215, .40, .05, .02, .05, .04)], [mc.liso('pielb', (224, 164, 128), .8), na[0], mc.liso('ojob', (40, 30, 60), .6)], [0, 1, 2, 2]).parent = v; E.beb = v
        # ---------- cosas ----------
        ma = [la('oak_planks'), la('spruce_planks')]; v = E.sil = grupo('silla'); tabla('sillam', [(.02, 0, .47, .86, .84, .10, 0), (-.40, 0, .92, .08, .66, .18, 0), (-.40, 0, 1.20, .08, .66, .18, 0)] + [(-.40, .38 * k, .68, .12, .12, 1.36, 1) for k in (-1, 1)] + [(.38, .38 * k, .22, .12, .12, .44, 1) for k in (-1, 1)], ma).parent = v
        v = E.sog = grupo('soga'); cajas('sogam', [(.014 * math.sin(k * 1.7), .014 * math.cos(k * 1.7), (k + .5) / 60, .055, .055, 1.1 / 60) for k in range(60)], [mc.liso('so0', (214, 176, 112), .95), mc.liso('so1', (176, 138, 84), .95)], [k % 2 for k in range(60)]).parent = v
        v = E.nud = grupo('nudo'); cajas('nudom', [(0, 0, .0, .31, .56, .07), (0, 0, .08, .30, .55, .06)], [mc.liso('so0b', (214, 176, 112), .95), mc.liso('so1b', (176, 138, 84), .95)], [0, 1]).parent = v
        v = E.flo = grupo('flor'); item('florm', 'block/poppy', v, .8, (8, 2), 0)
        v = E.ray = grupo('rayas'); E.ryl = []; cr = mc.liso('tiza', (236, 238, 244), .95, .25)
        for k in range(11): g, j = divmod(k, 5); o = cajas('raya%d' % k, [(0, 0, 0, .03, .055, .46)] if j < 4 else [(0, 0, 0, .03, .055, .74)], [cr]); o.parent = v; o.location = (0, g * .72 - .86 + (j * .13 if j < 4 else .195), (.0, .02, -.01, .015, .0)[j]); o.rotation_euler.x = rad((3, -4, 2, -2, 62)[j]); E.ryl.append(o)
        v = E.tiz = grupo('tiza'); cajas('tizam', [(0, 0, 0, .05, .05, .20)], [cr]).parent = v
        v = E.mur = grupo('murete', (300, 200, 40)); tabla('muretem', [(-.5, y, z, 1., 1., 1., (int(y * 2) + int(z)) % 3 == 0) for y in np.arange(-3.5, 4) for z in np.arange(-.5, 4)] + [(1.5, y, -1.5, 5., 1., 1., 2) for y in np.arange(-3.5, 4)], [la('stone_bricks'), la('mossy_stone_bricks'), la('spruce_planks')]).parent = v
        E.cap = cajas('nievep', [(x * Q, y * Q, 8.35 * Q, 1.5 * Q, 1.5 * Q, (.6 + .7 * r.random()) * Q) for x in (-3, -1, 1, 3) for y in (-3, -1, 1, 3) if r.random() < .85] + [(3.6 * Q, y * Q, 7.7 * Q, 1. * Q, 1.3 * Q, .8 * Q) for y in (-3, 1)], [mc.liso('nievem', (238, 244, 255), .9, .15)]); E.cap.parent = E.s.j['cab']
        la = mc.liso('lagr', (150, 214, 255), .08, .3); E.lag = [placa('lagr%d' % i, .7, 1.1, la, E.s.j['cab'], (4 * Q, 0, 0), .45) for i in (0, 1)]
        # notas de la cancion
        E.nos = []; am, ne = luce('notac', (255, 206, 92), 2.4), mc.liso('notan', (20, 24, 48), .9)
        for k in range(9):
            v = vacio('nt%d' % k); L = [(0, 0, 0, .05, .16, .12), (0, .07, .17, .05, .035, .36), (0, .13, .32, .05, .13, .07)] if k % 2 else [(0, -.10, 0, .05, .14, .11), (0, .16, 0, .05, .14, .11), (0, -.04, .17, .05, .035, .34), (0, .22, .17, .05, .035, .34), (0, .09, .33, .05, .29, .075)]
            cajas('ntc%d' % k, L, [am]).parent = v; o = cajas('ntn%d' % k, [(a - .03, b + .02, c - .025, d, e + .03, f + .03) for a, b, c, d, e, f in L], [ne]); o.parent = v; G['nota%d' % k] = v; E.nos.append(v)
        # ---------- la escalera por dentro: sube hacia la derecha de la imagen ----------
        C = mc.Mundo(); v = grupo('escalera', R3)
        for k in range(-9, 12):                                                 # un escalon por bloque; k crece al subir
            for x in range(-1, 2): C.pon(x, k, k, 'stone_brick_stairs', facing='north', half='bottom', shape='straight', waterlogged='false'); [C.pon(x, k, k - j, 'stone_bricks') for j in (1, 2)]
            for z in range(-4, 9): C.pon(-2, k, k + z, pi())
            [C.pon(-3, k, k + z, pi()) for z in (2, 3)]
        for k in (-7, -2, 3, 8): C.pon(-1, k, k + 4, 'lantern', hanging='false', waterlogged='false'); C.pon(-1, k, k + 3, 'oak_fence', **valla())
        C.malla('escaleram', padre=v).location = (-.5, -.5, 0)
        # nieve fina y vaho
        a = np.random.default_rng(5); E.nr = a.uniform(0, 1, (150, 4)); E.nie = Motas('nieve', 150, mc.liso('copo', (240, 246, 255), .9, .5)); E.vah = Humo('vaho', 12, (226, 236, 255), .32, 1.1, 8); E.sueltos += [E.nie, E.vah]; E.fue = {n: q.raiz.scale.copy() for n, q in E.gente.items()}
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); E.luna.location = (0, 0, -2000)
        for n, q in E.gente.items():
            q.raiz.scale = E.fue[n]
            if 'cab' in q.j and n != 'h': q.j['cab'].scale = (1, 1, 1)
        E.h.raiz.scale = (.66,) * 3; E.h.j['cab'].scale = (1.28,) * 3
        for o in (E.mo, E.so, E.sil, E.beb, E.flo, E.pan, E.nud): o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); o.location = (0, 0, -900)
        for o in E.nos: o.scale = (.001,) * 3
        E.ens(E.cap, False); [E.ens(o, False) for o in E.lag]
        if 'g' not in gente: E.go.ver(False)                                      # su cara() vuelve a encender los ojos
        for o in E.ryl: o.scale = (1, 1, 1)

    # ---------- ayudas ----------
    def nieve(E, t, c, R=(5, 5, 4), k=1., v=.7):
        """Copos que caen de lado alrededor de c."""
        r = E.nr; P = np.stack([c[0] + R[0] * (2 * ((r[:, 0] + .03 * t) % 1) - 1), c[1] + R[1] * (2 * ((r[:, 1] + .09 * t) % 1) - 1), c[2] + R[2] * (1 - 2 * ((r[:, 2] + v * t / (2 * R[2])) % 1))], 1); E.nie.pon(P, np.where(r[:, 3:] < k, .030 + .018 * r[:, :1], 0.) * np.ones(3))
    def vaho(E, t, q, k=1.):
        """Aliento que sale por un lado de la boca de q, sin taparle los ojos."""
        bpy.context.view_layer.update(); p = q.j['cab'].matrix_world @ Vector((7 * Q, 7.5 * Q, -1.5 * Q)); E.vah.en(E.cam, t, p, (.03, .04), .10, .20, k * (.5 + .5 * math.sin(t * 5)))
    def canta(E, t, p, e=1., n=7, sube=1.1, ancho=.9, vel=.42):
        """Notas que salen de p y suben balanceandose, de cara a la camara."""
        c = E.cam.location
        for k, o in enumerate(E.nos[:n]): f = (t * vel + k / n) % 1; x, y, z = p[0], p[1] + ancho * ((k * .37) % 1 - .5) + .14 * math.sin(f * 8 + k), p[2] + sube * f; o.location = (x, y, z); o.rotation_euler = (rad(12 * math.sin(f * 7 + k)), 0, math.atan2(c[1] - y, c[0] - x)); o.scale = (max(.001, e * math.sin(math.pi * f) ** .6),) * 3
    def ata(E, a, b, g=1.):
        """La soga, tensa, de a a b."""
        a, b = Vector(a), Vector(b); o = E.sog; o.location = a; o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); o.scale = (g, g, max(.01, (b - a).length))
    def alza(E, n, x, y, z, g, t, f=1., i=0, **p):
        """Brazos arriba, sujetando. (x, y, z): los pies. f: cuanto tiembla."""
        s = E.gente[n]; w = f * math.sin(t * 31 + i); u = f * math.sin(t * 23 + i); al = n in 'sfpb12345'; s.en(x, y, z, g); d = dict(braI=(180 + 2.5 * w, 5), antI=(3 + 3 * u), braD=(180 - 2.5 * w, 5), antD=(3 - 3 * u), tor=(1.5 * u, 0), cab=(-6 + 2 * w, 2 * u), musI=(5 + 3 * w, 5), panI=-8 - 4 * u, musD=(-5 - 3 * w, 5), panD=-8 + 4 * u); d.update(p); s.pose(**d); return s
    def largo(E, n): return 0. if n == '_' else {'h': 1.36, 'g': 2.4}.get(n, 2.0 if n in 'sm' else 2.06) - .17
    def fila(E, t, top, L, am=5., w=2.2, des=.55, dx=0., brazo=True):
        """Gente colgada una de los pies de otra, desde top hacia abajo. L: letras; '_' es la silla. Devuelve los pies de cada uno."""
        p = Vector(top); R = {}
        for i, n in enumerate(L):
            a = am * math.sin(t * w - des * i) + am * .35 * math.sin(t * w * 1.9 - des * 1.3 * i); b = dx * math.cos(t * w * .8 - des * i); q = Euler((rad(a), rad(b), 0)).to_matrix(); f = p - q @ Vector((0, 0, E.largo(n)))
            if n == '_':                                                        # la silla, con el pescador dormido encima
                f = p - q @ Vector((-.40, 0, 1.34)); E.sil.location = f; E.sil.rotation_euler = (rad(a), rad(b), 0); s = E.b; s.raiz.location = f + q @ Vector((.02, 0, -.22)); s.raiz.rotation_euler = (rad(a), rad(b), 0); s.pose(musI=(84, 6), musD=(80, 6), braI=(20, -4), antI=50, braD=(20, -4), antD=50, tor=(-4, 0), cab=(12 + 4 * math.sin(t * 2), 0, 16)); s.cara(parp=1, boca=.35 + .2 * math.sin(t * 4))
            else:
                s = E.gente[n]; s.raiz.location = f; s.raiz.rotation_euler = (rad(a), rad(b), 0); k = math.sin(t * 9 + i * 2)
                s.pose(braI=(180, 3), antI=2, braD=(180, 3), antD=2, musI=(4 + 3 * k, 2), panI=-5, musD=(-3 - 3 * k, 2), panD=-5, cab=(-4 + 3 * k, 6 * math.sin(t * 3 + i)))
            R[n] = f; p = f + q @ Vector((0, 0, .02))
        return R
    def sujeta(E, t, f=1., n='s', z=.32, ast=None, dz=0., cab=None, **p):
        """Alguien en lo alto con el astro en las manos y una soga de la cintura al suelo. dz: cuanto tira hacia arriba."""
        z += dz; s = E.alza(n, PX, 0, HT + z, 0, t, f, **p); a = ast or E.mo; h = HT + z + E.largo(n) + .17 + (.02 if n in 'sm' else 0); w = math.sin(t * 29) * f; a.location = (MX, .012 * w, h + .012 * f * math.sin(t * 37)); a.rotation_euler = (rad(.35 * w), rad(.3 * f * math.sin(t * 21)), 0)
        if n == 's': E.ens(E.cap, True); E.ojeras(1, 's'); E.ata((PX - .25, 0, HT + .02), (PX - .05, 0, HT + z + .78)); E.nud.location = (PX, 0, HT + z + .76)
        return s
    def tumbada(E, t, x=None, y=0., z=LU, **p):
        """La madre, boca abajo en lo alto de la luna, con las manos agarradas al borde de delante. x: el borde."""
        s = E.m; x = E.mo.location.x + LU / 2 if x is None else x; s.en(x - 1.24, y, E.mo.location.z + z + .16 - .75, 0); d = dict(cuerpo=90, braI=(172, 14), antI=(-14, 0), braD=(172, 14), antD=(-14, 0), cab=(-72, 0, 6), musI=(4, 6), musD=(-2, 6)); d.update(p); s.pose(**d); s.cara(parp=1); return s
