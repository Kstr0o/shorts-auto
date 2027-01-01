# La aldea donde nadie pisa el suelo: la calle de olvido con todos en zancos, y debajo una gata de lana tan grande que la aldea entera es su espalda.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-olvido', 'olvido', 'historia-reloj', 'reloj')]
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import mc, seres, bichos, olvido, comun, mundo
from mc import vacio
from seres import Q, rad
from comun import *
from miedo import cajas, Gallina
from reloj import Vaca
from sillas import tabla
from mentira import Motas
from bichos import tenir, tinte
from olvido import luce, camino

Z = 1.25                                                                        # alto de los zancos
H = Vector((300, 240, 40))                                                      # el trozo de suelo que se levanta
LAN = dict(f='light_blue_wool', p='white_wool', b='yellow_wool', w='pink_wool', g='red_wool')
comun.A['lomo'] = (((186, 214, 255), (118, 168, 250), (66, 116, 220)), (5., (255, 240, 210)), (150, 48), 1.5, (186, 212, 250), .0016, 60, (255, 255, 255), 0)


def redonda(M, c, r, n, que, filtro=None):
    """Caja de esquinas redondas de bloques. c, r: centro y semiejes; que(x, y, z) da el bloque."""
    for x in range(int(c[0] - r[0]), int(c[0] + r[0]) + 1):
        for y in range(int(c[1] - r[1]), int(c[1] + r[1]) + 1):
            for z in range(int(c[2] - r[2]), int(c[2] + r[2]) + 1):
                if abs((x + .5 - c[0]) / r[0]) ** n + abs((y + .5 - c[1]) / r[1]) ** n + abs((z + .5 - c[2]) / r[2]) ** n <= 1 and not (filtro and filtro(x, y, z)): M.pon(x, y, z, *que(x, y, z))
def recorta(o, dentro):
    """Copia de una malla de cuadrados con los que caen dentro(x, y) (centros, en numpy)."""
    me = o.data; n = len(me.polygons); V = np.empty(n * 12, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(n, 4, 3); U = np.empty(n * 8, np.float32); me.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(n, 4, 2).copy(); U[..., 1] = 1 - U[..., 1]; mi = np.empty(n, np.int32); me.polygons.foreach_get('material_index', mi)
    c = V.mean(1); k = dentro(c[:, 0], c[:, 1]); return mc.objeto(o.name + 'r', V[k].reshape(-1, 3), U[k].reshape(-1, 2), mi[k], list(me.materials))


class Suelo(olvido.Olvido):
    def construye(E):
        super().construye(); G = E.grupos; r = random.Random(12); la = lambda n: mc.material('block/' + n)
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        E.w, E.g = Vaca(), Gallina(); E.gente.update(w=E.w, g=E.g); [tenir(E.gente[n]) for n in 'fpbwg']
        # zancos con calcetin de lana en cada pata
        E.zan = {}
        for n in 'fpbwg':
            s = E.gente[n]; L = []; lar, fin, pa = (.75, .10, ('musI', 'musD')) if n in 'fpb' else (.75, .10, ('p0', 'p1', 'p2', 'p3')) if n == 'w' else (.31, .05, ('pI', 'pD')); esc = .62 if n == 'g' else 1.
            for p in pa: o = tabla('zan%s%s' % (n, p), [(0, 0, -lar - Z / 2 + .05, fin, fin, Z + .1, 0), (.02, 0, -lar - .03, .34 * esc, .30 * esc, .07, 1), (0, 0, -lar - Z + .17, .25 * esc, .25 * esc, .24, 2), (0, 0, -lar - Z + .31, .28 * esc, .28 * esc, .07, 3)], [la('birch_planks'), la('spruce_planks'), la(LAN[n]), la('white_wool')]); o.parent = s.j[p]; L.append(o)
            E.zan[n] = L
        E.alza = {n: 0. for n in E.gente}; E.zs = lambda x, y: 0.
        for n, q in E.gente.items(): q.en = lambda x, y, z=0, giro=0, en=q.en, n=n: en(x, y, z + E.zs(x, y) + E.alza[n] + (camino(x, y) if x < 100 and z < .5 and (n in 'wg' or E.alza[n]) else 0), giro)
        # tu cama, subida a cuatro postes
        v = grupo('postes'); tabla('postesm', [(a * .36, b * .86, .98, .14, .14, 1.96, 0) for a in (-1, 1) for b in (-1, 1)] + [(0, 0, 2.0, 1.04, 2.06, .12, 1), (0, -.86, .9, .80, .08, .08, 1), (0, .86, .9, .80, .08, .08, 1)] + [(.44, -.30 + .6 * k, 1.0, .07, .07, 2., 0) for k in (0, 1)] + [(.46, 0, .3 + .36 * k, .06, .62, .07, 1) for k in range(5)], [la('birch_planks'), la('spruce_planks')]).parent = v
        # el pozo
        C = mc.Mundo()
        for x in (-1, 0, 1):
            for y in (-1, 0, 1): C.pon(x, y, 0, 'cobblestone') if x or y else None
        for y in (-1, 1): [C.pon(0, y, z, 'oak_fence', **valla()) for z in (1, 2)]
        for x in (-1, 0, 1):
            for y in (-1, 0, 1): C.pon(x, y, 3, 'spruce_slab', type='bottom', waterlogged='false')
        v = grupo('pozo'); C.malla('pozom', padre=v).location = (-.5, -.5, 0); E.agu = mc.liso('aguap', (70, 150, 250), .1, .4); cajas('pozoa', [(0, 0, .72, .98, .98, .1)], [E.agu]).parent = v; a = np.random.default_rng(2); E.ch = a.uniform(0, 1, (70, 4)); E.cho = Motas('chorro', 70, E.agu); E.sueltos.append(E.cho)
        # el suelo por dentro: un bloque que se levanta y debajo hay pelo
        C = mc.Mundo(); [C.pon(x, y, -1, 'dirt_path' if abs(y + .4 * x) < 3 else 'grass_block', **({} if abs(y + .4 * x) < 3 else dict(snowy='false'))) for x in range(-6, 7) for y in range(-6, 7) if x or y]
        for x, y, f in ((-3, 2, 'dandelion'), (3, 3, 'poppy'), (-2, -3, 'short_grass'), (-1, 3, 'short_grass'), (3, -3, 'oxeye_daisy'), (-4, -1, 'short_grass')): C.pon(x, y, 0, f) if C.b[(x, y, -1)][0] == 'grass_block' else None
        v = grupo('trozo', H); C.malla('trozom', padre=v).location = (-.5, -.5, 0); pe = [mc.liso('pelo%d' % k, c, .95, .04) for k, c in enumerate(((236, 128, 36), (250, 158, 62), (196, 92, 24), (255, 214, 158)))]
        E.pel = grupo('pelo', H); cajas('pelob', [(0, 0, -.62, 1., 1., .5)], [pe[2]]).parent = E.pel; L = []
        for _ in range(420): x, y = r.uniform(-.47, .47), r.uniform(-.47, .47); L.append((x, y, -.36 + r.uniform(-.05, .09), .055, .055, .34))
        cajas('pelom', L, pe).parent = E.pel; E.tap = vacio('tapa'); bloque('tapam', {(0, 0, 0): ('dirt_path', {})}, E.tap, (-.5, -.5, -.5)); G['tapa'] = E.tap
        # la gata: cabeza suelta (mira a +x, su cara en x = 0)
        raya = lambda x, y, z: (z > 12 and min(abs(y + .5 - c) for c in (-4.5, 0, 4.5)) < (1.1 if z > 15 else .6)) or (abs(y + .5) > 9.5 and z in (6, 7, 10, 11) and x > -13) or (z > 18 and x % 6 < 2)
        M = mc.Mundo(); E.cab = grupo('cabeza'); oj = lambda x, y, z: x > -2 and 3 <= abs(y + .5) + .5 <= 9 and 8 <= z < 14
        redonda(M, (-9, 0, 10), (9.4, 13.4, 10.4), 4.5, lambda x, y, z: ('white_wool',) if z < 5 and x > -10 else ('orange_terracotta',) if raya(x, y, z) else ('orange_wool',), oj)
        redonda(M, (1, 0, 5), (3.2, 5.4, 3.), 3.5, lambda x, y, z: ('white_wool',))
        for sg in (-1, 1):
            for h in range(8):
                for y in range(-6, 6):
                    for x in range(-10, -5):
                        if abs(y + .5) <= 5.4 - .62 * h: M.pon(x, y + sg * 8, 18 + h, 'pink_wool' if x == -6 and abs(y + .5) < 3.6 - .6 * h and h < 6 else 'orange_terracotta' if h > 5 else 'orange_wool')
        for x, y, f in ((-12, -2, 'poppy'), (-11, 1, 'short_grass'), (-13, 3, 'dandelion'), (-10, -4, 'short_grass'), (-9, 2, 'oxeye_daisy')):
            M.pon(x, y, 20, 'grass_block', snowy='false'); M.pon(x, y, 21, f); [M.b.setdefault((x + a, y + b, 20), ('grass_block', dict(snowy='false'))) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        M.malla('cabezam', padre=E.cab); E.ojo = []; am, am2, neg, bri, tin, ros = luce('ambar', (226, 150, 10), 1.3), luce('ambar2', (255, 214, 40), 1.5), mc.liso('pupila', (10, 8, 12), .25), luce('brillo', (255, 255, 255), 2.4), mc.liso('linea', (44, 24, 18), .9), mc.liso('naricita', (240, 120, 140), .5, .1)
        for sg in (-1, 1):
            v = vacio('ojo%d' % sg, E.cab, (-1.1, 6 * sg, 11)); cajas('iris%d' % sg, [(0, 0, 0, .2, 6., 6.), (.06, 0, 0, .2, 4.4, 4.8)], [am, am2], [0, 1]).parent = v
            pu = vacio('pup%d' % sg, v); cajas('pupm%d' % sg, [(.2, 0, 0, .2, 1.6, 5.2), (.2, 0, 0, .2, 2.4, 3.2)], [neg], [0, 0]).parent = pu; cajas('bri%d' % sg, [(.45, -1.1, 1.5, .15, 1.1, 1.1), (.45, .9, -1.4, .15, .5, .5)], [bri], [0, 0]).parent = v
            pa = vacio('parp%d' % sg, E.cab, (0, 6 * sg, 14.02)); tabla('parpm%d' % sg, [(-.45, 0, -3.02, 1., 6.04, 6.06, 0)], [la('orange_wool')]).parent = pa; pb = vacio('parb%d' % sg, E.cab, (0, 6 * sg, 7.98)); tabla('parbm%d' % sg, [(-.45, 0, 1.0, 1., 6.04, 2., 0)], [la('orange_wool')]).parent = pb
            pe_ = vacio('pest%d' % sg, E.cab, (.12, 6 * sg, 8)); cajas('pestm%d' % sg, [(0, (k - 3) * .92, .10 * (k - 3) ** 2, .2, 1.0, .5) for k in range(7)], [tin], [0] * 7).parent = pe_; E.ojo.append((v, pu, pa, pb, pe_, sg))
        cajas('boca', [(4.25, 0, 7.2, .5, 2.6, 1.2), (4.25, 0, 6.4, .5, 1.3, .8)] + [(4.22, 0, 5.4, .2, .4, 1.6)] + [(4.22, k * .8 * sg, 4.5 + .28 * max(0, k - 1) ** 1.5, .2, .9, .42) for sg in (-1, 1) for k in range(4)], [ros, tin], [0, 0] + [1] * 9).parent = E.cab
        for sg in (-1, 1):
            for k in range(3): o = cajas('big%d%d' % (sg, k), [(0, 4.6, 0, .16, 9.2, .16)], [mc.liso('bigote', (255, 255, 255), .6, .3)], [0]); o.parent = E.cab; o.location = (2.6, 4.6 * sg, 4 + 1.1 * k); o.rotation_euler = (rad((-12 + 11 * k) * sg + (0 if sg > 0 else 180)), 0, rad(-14 * sg))
        # el cuerpo, con la aldea encima
        borde = lambda x, y: (abs(x / 18.6) ** 4 + abs(y / 15.6) ** 4) + .16 * math.sin(x * .9 + y * .4) * math.sin(y * .7 - x * .3); B = {(x, y) for x in range(-22, 23) for y in range(-19, 20) if borde(x + .5, y + .5) < 1}; fuera = {(x, y) for x, y in B if any((x + a, y + b) not in B for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}; den = B - fuera
        pos = np.zeros((60, 60), bool); [pos.__setitem__((x + 30, y + 30), True) for x, y in den]; o = recorta(E.mundo, lambda x, y: pos[np.clip(np.floor(x).astype(int) + 30, 0, 59), np.clip(np.floor(y).astype(int) + 30, 0, 59)]); v = grupo('lomo'); o.parent = v; M = mc.Mundo()
        redonda(M, (1, 0, -16), (25.4, 20.4, 14.4), 4.5, lambda x, y, z: ('white_wool',) if z < -25 else ('orange_terracotta',) if x % 7 < 2 and z > -21 else ('orange_wool',), lambda x, y, z: z > -2)
        for x, y in B: [M.pon(x, y, z, 'dirt') for z in range(-4 - (x * 7 + y * 3) % 3 // 2, -1) if (x, y) in fuera or z < -2]; M.pon(x, y, -2, 'dirt')
        for x, y in fuera:
            M.pon(x, y, -1, 'grass_block', snowy='false'); f = r.random(); M.pon(x, y, 0, 'short_grass' if f < .5 else 'poppy' if f < .6 else 'dandelion' if f < .7 else 'air') if f < .7 else None
        for x, y in ((-16, -5), (-15, -10), (16, 8), (3, 13), (-3, -14), (17, -4)): mundo.roble(M, x, y, 0, 5, r, 'oak_leaves', 'oak_log')
        for sg in (-1, 1): redonda(M, (-34, 7 * sg, -27), (7.4, 4.4, 3.4), 3.5, lambda x, y, z: ('white_wool',))
        for k in range(46): a = k / 45; x, y = me(24, -12, a), 19 + 5.5 * math.sin(math.pi * min(1, a * 1.5) * .5) - 2 * a; redonda(M, (x, y, -26.5), (3.4, 3.4, 3.4), 3., lambda *_: ('white_wool',) if k > 37 else ('orange_terracotta',) if k % 8 < 3 else ('orange_wool',))
        M.malla('lomom', padre=v); C = mc.Mundo(); prado(C, r, lambda x, y: None if abs(x + 6) < 26 and abs(y) < 17 else False if -46 < x < 32 and abs(y) < 32 else True, 72, 330, 0, 0); va = C.malla('vallem', padre=v); va.location.z = -29
        L = [(0, 0, -30.2, 1600, 1600, .4)]; mi = [0]
        for _ in range(700): a, q = r.uniform(0, 6.283), r.uniform(74, 420); h = r.uniform(3, 6); L.append((q * math.cos(a), q * math.sin(a), -30 + h, r.uniform(4, 9), r.uniform(4, 9), 2 * h)); mi.append(1 + r.randrange(3))
        cajas('lejos', L, [mc.liso('hierbal', (112, 164, 72), .95)] + [mc.liso('copa%d' % k, c, .95) for k, c in enumerate(((58, 108, 40), (70, 124, 46), (48, 94, 38)))], mi).parent = v
        # notas de musica
        E.no = []; no = ['..111111', '..111111', '..1....1', '..1....1', '.11...11', '111..111', '11...11.']
        for k, c in enumerate(((90, 230, 110), (255, 220, 70), (255, 130, 190), (110, 190, 255), (255, 160, 60), (190, 140, 255))): o = cajas('nota%d' % k, [(0, (j - 3.5) * .05, (3 - i) * .05, .05, .05, .05) for i, f in enumerate(no) for j, q in enumerate(f) if q == '1'], [luce('notam%d' % k, c, 1.6)]); G['nota%d' % k] = o; E.no.append(o)
        # lo que se hincha: el terreno y las casas
        me_ = E.mundo.data; E.co0 = np.empty(len(me_.vertices) * 3, np.float32); me_.vertices.foreach_get('co', E.co0); E.co0 = E.co0.reshape(-1, 3); E.hin = 0.; bpy.context.view_layer.update(); E.cas = [(o, c, o.matrix_local.copy()) for o, c in [(q, q.location.y) for q in E.casa.children] + [(E.hoja, 0.)] + [(q, (10., -10.)[k]) for k, q in enumerate(E.pue.children)]]
        E.got = Motas('sudor', 8, mc.liso('sudorm', (130, 200, 255), .1, .5)); E.sueltos.append(E.got)
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); E.hincha(0); [tinte(E.gente[n]) for n in 'fpbwg']; [setattr(E.gente[n].j['cab'], 'scale', (1, 1, 1)) for n in 'fpbwg']
        for n, L in E.zan.items():
            si = 'zancos' in ver and n in gente; E.alza[n] = Z if si else 0.
            for o in L: o.hide_render = not si
        for o in (E.cab, E.tap, E.pel, G_(E, 'pozo'), G_(E, 'postes')): o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
        E.gata((0, 0, 0), 0)

    # ---------- ayudas ----------
    def hincha(E, k, c=(-3., 0.), R=17., H=3.6):
        """El suelo respira: una loma redonda de alto k * H alrededor de c. Las casas suben y se inclinan enteras."""
        h = k * H
        if h == 0 and E.hin == 0: return
        E.hin = h; f = lambda x, y: h * np.maximum(0, 1 - ((x - c[0]) ** 2 + (y - c[1]) ** 2) / R ** 2) ** 2; P = E.co0.copy(); P[:, 2] += f(P[:, 0], P[:, 1]); E.mundo.data.vertices.foreach_set('co', P.ravel()); E.mundo.data.update(); E.zs = (lambda x, y: float(f(x, y)) if x < 100 else 0.) if h else (lambda x, y: 0.)
        for o, y, B in E.cas: x = -11.; e = .5; gx, gy = float(f(x + e, y) - f(x - e, y)), float(f(x, y + e) - f(x, y - e)); T = Vector((x, y, 0)); o.matrix_local = Matrix.Translation(T + Vector((0, 0, float(f(x, y)) + .0))) @ Matrix.Rotation(math.atan(gy), 4, 'X') @ Matrix.Rotation(-math.atan(gx), 4, 'Y') @ Matrix.Translation(-T) @ B
    def gata(E, p, g, abre=0., pup=1., cabeceo=0., lado=0.):
        """La cabeza en p (centro de la barbilla por delante), girada g. abre: parpados de 0 a 1; pup: ancho de la pupila."""
        E.cab.location = p; E.cab.rotation_euler = (rad(lado), rad(cabeceo), rad(g))
        for v, pu, pa, pb, pe, sg in E.ojo: k = 1 - abre; pa.scale.z = max(.04, .05 + .95 * k); pb.scale.z = .5 * k + .02; pu.scale.y = pup; pe.location.z = 14 - 6.06 * max(.04, .05 + .95 * k) + .2
    def nota(E, k, p, t, e=1.):
        o = E.no[k]; c = E.cam.location; o.location = p; o.rotation_euler = (rad(12 * math.sin(t * 5 + k)), 0, math.atan2(c[1] - p[1], c[0] - p[0])); o.scale = (max(.001, e),) * 3
    def notas(E, t, bocas, v=.55, sube=1.6, e=1., hacia=(0, 0), n=6):
        """Notas que salen de las bocas, suben y se apagan."""
        for k in range(6):
            if k >= n: E.nota(k, (0, 0, -900), t, 0); continue
            f = (t * v + k / n + .2) % 1; b = bocas[k % len(bocas)]; E.nota(k, (b[0] + hacia[0] * f + .1, b[1] + hacia[1] * f + .22 * math.sin(f * 7 + k * 2), b[2] + sube * f), t, e * min(1, f * 6, (1 - f) * 4))
    def chorrea(E, t, c, k=1.):
        r = E.ch; f = (t * 1.5 + r[:, 0]) % 1; a = r[:, 1] * 6.283; E.cho.pon(np.array(c) + np.stack([np.cos(a) * f * (.5 + 1.1 * r[:, 2]), np.sin(a) * f * (.5 + 1.1 * r[:, 2]), (3.4 + 1.4 * r[:, 3]) * f - 4.4 * f * f], 1), ((.07 + .09 * r[:, 2]) * k)[:, None] * np.ones(3))
    def suda(E, t, s, k=1.):
        """Gotas que resbalan por la frente."""
        bpy.context.view_layer.update(); M = s.j['cab'].matrix_world; P = []; T = []
        for i in range(8): f = (t * .8 + i * .37) % 1; P.append(M @ Vector(((4.3 if i % 2 else 3.0) * Q, (4.2, -4.2, 3.4, -3.4)[i % 4] * Q, (7.5 - 7 * f) * Q))); T.append((.05 * k,) * 3)
        E.got.pon(np.array(P), np.array(T))
    def muros(E, si): [setattr(o, 'hide_render', not si) for o in E.casa.children]
def G_(E, n): return E.grupos[n]
