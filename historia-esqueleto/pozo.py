# Escenario y personajes de la historia del esqueleto: el pozo, el arco, las flechas clavadas, la lava, el fuego y el casco.
import sys, os; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'historia-golem'))
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, mundo, efectos as fx
from mundo import luz
from mc import vacio, lin, material, Mundo, N, pieza
from seres import Q, rad, placa

HO = 13; R = 4                      # hondo del pozo y medio ancho: suelo de fuera a z = 0, fondo a z = -13
NF = 26; PX = .072                  # escalones (el ultimo es el hueso) y tamano del pixel de la flecha
SUBE, LADO = .485, .89


def camino(k):
    """Punto de la pared donde se clava el escalon k y su normal hacia dentro."""
    s = 1.4 + LADO * k; c = [((-R, -R + s), (1, 0)), ((-R + s - 8, R), (0, -1)), ((R, R - s + 16), (-1, 0)), ((R - s + 24, -R), (0, 1))][min(3, int(s // 8))]
    (x, y), n = c
    return Vector((max(-R, min(R, x)), max(-R, min(R, y)), -HO + .55 + SUBE * k)), Vector((*n, 0))


class Esqueleto(seres.Ser):
    miembros = ('braI', 'braD', 'antI', 'antD', 'musI', 'musD', 'panI', 'panD')
    def __init__(s, nombre='esq'):
        t = 'entity/skeleton/skeleton'; a = mc.pixeles(t).copy(); a[12, 8:16] = a[11, 8:16]; m = mc.material(t, nombre='esq', px=a, rug=.7, espec=.3); M = [m]; W = dict(tw=64, th=32)
        s.raiz = vacio(nombre); s.alto = 12 * Q; s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, s.alto)); s.j = {}
        def pz(n, cj, piv, padre): o = pieza(nombre + n, cj, M, piv, padre, **W); s.j[n] = o; return o
        tor = pz('tor', [(16, 16, -4, -12, -2, 8, 12, 4)], (0, 0, 0), s.cad); cab = pz('cab', [(0, 0, -4, -8, -4, 8, 8, 8)], (0, -12, 0), tor)
        for n, sg in (('D', -1), ('I', 1)):
            b = pz('bra' + n, [(40, 16, -1, -2, -1, 2, 12, 2, {'espejo': sg > 0, 'corte': (0, 6)})], (5 * sg, -10, 0), tor); pz('ant' + n, [(40, 16, -1, -6, -1, 2, 12, 2, {'espejo': sg > 0, 'corte': (6, 12)})], (0, 4, 0), b)
            b = pz('mus' + n, [(0, 16, -1, 0, -1, 2, 12, 2, {'espejo': sg > 0, 'corte': (0, 6)})], (2 * sg, 0, 0), s.cad); pz('pan' + n, [(0, 16, -1, -6, -1, 2, 12, 2, {'espejo': sg > 0, 'corte': (6, 12)})], (0, 6, 0), b)
        s.manoI = vacio(nombre + 'manoI', s.j['antI'], (0, 0, -6 * Q)); s.manoD = vacio(nombre + 'manoD', s.j['antD'], (0, 0, -6 * Q))
        osc = mc.liso(nombre + 'ojo', (22, 20, 24), .9); hu = mc.liso(nombre + 'ceja', (120, 118, 122), .8); X = 4 * Q
        s.ojo = [placa(nombre + 'ojo%d' % k, 2, 1, osc, cab, (X, (c - 4) * Q, 3.5 * Q), .1) for k, c in ((0, 2), (1, 6))]; s.cej = [placa(nombre + 'cej%d' % k, 2.8, .8, hu, cab, (X, 0, 0), .4) for k in (0, 1)]
        s.arco = item('arco', 'item/bow', s.manoI); s.tenso = item('tenso', 'item/bow_pulling_2', s.manoI); s.costilla = item('costilla', 'item/bone', s.manoD, 1.05, centro=(8, 8), ang=-45); s.casco = casco('cascoe', cab, -8); s.cara()
    def arreglar(s): s.lleva()
    def lleva(s, que='arco', casco=False, hueso=False):
        """arco, tenso o nada en la mano izquierda; el casco y el hueso."""
        s.arco.hide_render = que != 'arco'; s.tenso.hide_render = que != 'tenso'; s.casco.hide_render = not casco; s.costilla.hide_render = not hueso
    def cara(s, susto=0., pena=0., enfado=0., parp=0.):
        for k, c in ((0, 2), (1, 6)):
            sg = -1 if k == 0 else 1; al = (1 + .9 * susto) * max(.08, 1 - parp); s.ojo[k].scale = (1, 1, al); s.ojo[k].location.z = (3.5 + .2 * susto) * Q
            s.cej[k].location = (4 * Q, (c - 4) * Q, (4.6 + .9 * susto + .25 * pena - .2 * enfado) * Q); s.cej[k].rotation_euler.x = sg * (.36 * enfado - .40 * pena)


def item(nombre, tex, padre, esc=1.3, centro=(4.5, 5.), ang=45):
    """Objeto del inventario con grosor, como en la mano del juego: la punta (arriba a la izquierda del dibujo) mira hacia -Z y su alto hacia +X."""
    a = mc.pixeles(tex); al = a[..., 3] > 128; V, U = [], []; g = .5; c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def cara(P, i, j): V.extend(P); U.extend([((j + .5) / 16, (i + .5) / 16)] * 4)
    for i in range(16):
        for j in range(16):
            if not al[i, j]: continue
            x0, x1, y0, y1 = j - centro[0], j + 1 - centro[0], centro[1] - i - 1, centro[1] - i; q = lambda i, j: 0 <= i < 16 and 0 <= j < 16 and al[i, j]
            cara([(x0, y1, g), (x0, y0, g), (x1, y0, g), (x1, y1, g)], i, j); cara([(x1, y1, -g), (x1, y0, -g), (x0, y0, -g), (x0, y1, -g)], i, j)
            for d, P in (((0, -1), [(x0, y1, -g), (x0, y0, -g), (x0, y0, g), (x0, y1, g)]), ((0, 1), [(x1, y1, g), (x1, y0, g), (x1, y0, -g), (x1, y1, -g)]), ((-1, 0), [(x0, y1, -g), (x0, y1, g), (x1, y1, g), (x1, y1, -g)]), ((1, 0), [(x0, y0, g), (x0, y0, -g), (x1, y0, -g), (x1, y0, g)])):
                if not q(i + d[0], j + d[1]): cara(P, i, j)
    P = np.array(V, float) * esc / 16; pa = -P[:, 0] * s + P[:, 1] * c; pb = P[:, 0] * c + P[:, 1] * s
    return mc.objeto(nombre, np.stack([pb, P[:, 2], -pa], 1), np.array(U, float), [0] * (len(V) // 4), [material(tex, nombre='item_' + tex, rug=.7)], padre)


def casco(nombre, padre, y): return pieza(nombre, [(0, 0, -4, y, -4, 8, 8, 8, {'inf': 1.})], [mc.material('entity/equipment/humanoid/diamond', nombre='casco', rug=.35, metal=.15, espec=.5)], (0, 0, 0), padre, tw=64, th=32)


def malla_flecha():
    """La flecha del juego: dos laminas cruzadas y la cruz de plumas. La punta esta en el origen y mira a +X. Brilla segun el color del objeto."""
    p = PX; V, U = [], []; L = 16 * p; h = 2.5 * p
    for a in (math.pi / 4, -math.pi / 4):
        y, z = math.cos(a) * h, math.sin(a) * h; V += [(-L, y, z), (-L, -y, -z), (0, -y, -z), (0, y, z)]; U += [(0, 0), (0, 5 / 32), (.5, 5 / 32), (.5, 0)]
    x = -L + 1.2 * p; V += [(x, -h, h), (x, -h, -h), (x, h, -h), (x, h, h)]; U += [(0, 5 / 32), (0, 10 / 32), (5 / 32, 10 / 32), (5 / 32, 5 / 32)]
    m = material('entity/projectiles/arrow', nombre='flecha', rug=.7); n = m.node_tree; i = n.nodes.new('ShaderNodeObjectInfo'); s = n.nodes.new('ShaderNodeSeparateColor'); n.links.new(i.outputs['Color'], s.inputs[0]); n.links.new(s.outputs[0], n.nodes['P'].inputs['Emission Strength'])
    o = mc.objeto('flecha', np.array(V, float), np.array(U, float), [0, 0, 0], [m]); o.hide_render = True; return o


class Anim:
    """Textura animada del juego (lava, fuego): se cambia la imagen en cada fotograma."""
    def __init__(s, tex, seg=.1, emis=1.):
        ruta = 'assets/minecraft/textures/%s.png' % tex; tmp = os.path.join(bpy.app.tempdir or '/tmp', 'anim.png')
        with open(tmp, 'wb') as f: f.write(mc.Z.read(ruta))
        im = bpy.data.images.load(tmp); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(tmp); a = a.reshape(h, w, 4)[::-1]
        s.f = [a[k * w:(k + 1) * w] for k in range(h // w)]; s.seg = seg; s.m = material(tex, nombre='anim_' + tex, px=s.f[0] * 255, emis=emis); s.im = s.m.node_tree.nodes['tex'].image
        p = s.m.node_tree; q = p.nodes['P'].inputs; p.links.remove(q['Base Color'].links[0]); q['Base Color'].default_value = (0, 0, 0, 1); q['Specular IOR Level'].default_value = 0       # solo luz propia: asi no se quema a rosa
    def en(s, t):
        q = t / s.seg; k = int(q) % len(s.f); u = q % 1; a = s.f[k] * (1 - u) + s.f[(k + 1) % len(s.f)] * u if s.f[0][..., 3].min() > .9 else s.f[k]; s.im.pixels.foreach_set(a[::-1].astype(np.float32).ravel()); s.im.update()


class Pozo(mundo.Escena):
    def __init__(E):
        bpy.ops.wm.read_factory_settings(use_empty=True); E.sc = bpy.context.scene; mc.niebla(); E.nb = mc.NIEBLA.nodes; E.luces = []
        c = bpy.data.cameras.new('cam'); E.cam = bpy.data.objects.new('cam', c); E.sc.collection.objects.link(E.cam); E.sc.camera = E.cam; c.clip_end = 3000; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.clip_start = .04
        E.cielo(); E.pozo(); E.cosas()

    def pozo(E):
        rnd = random.Random(11); M = E.M = Mundo(); r1, r2, r3 = (np.random.default_rng(k) for k in (3, 4, 5)); G = [np.random.default_rng(20 + k).random((14, 14, 12)) for k in range(4)]
        def ru(k, x, y, z, e):        # ruido suave por celdas
            p = [(v + 40) / e for v in (x, y, z)]; i = [int(v) for v in p]; u = [a - b for a, b in zip(p, i)]; u = [a * a * (3 - 2 * a) for a in u]; o = 0.
            for a in (0, 1):
                for b in (0, 1):
                    for c in (0, 1): o += G[k][(i[0] + a) % 14, (i[1] + b) % 14, (i[2] + c) % 12] * (u[0] if a else 1 - u[0]) * (u[1] if b else 1 - u[1]) * (u[2] if c else 1 - u[2])
            return o
        paso = [camino(k)[0] for k in range(NF)]; cerca = lambda x, y, z: any((Vector((x + .5, y + .5, z + .5)) - p).length < 1.75 for p in paso)
        def hueco(x, y, z):
            """Dentro del pozo. Las paredes tienen salientes y nichos, menos por donde suben las flechas."""
            d = max(abs(x + .5), abs(y + .5))
            if d < R - 1: return True
            if d < R: return cerca(x, y, z) or not (ru(0, x, y, z, 2.6) > .70 and -HO + 3 < z < -2) or not (abs(x + .5) > R - 1 and abs(y + .5) > R - 1 or ru(0, x, y, z, 2.6) > .74)
            return d < R + 1 and ru(1, x, y, z, 2.8) > .66 and not cerca(x, y, z) and -HO + 1 < z < -3
        E.hueco = hueco; n = 15
        for x in range(-n, n):
            for y in range(-n, n):
                for z in range(-HO - 3, 0):
                    if z >= -HO and hueco(x, y, z): continue
                    p = -1 - z; h = ru(2, x, y, z, 3.2); q = rnd.random()
                    if p == 0: nom = 'grass_block'
                    elif p < 3 + (x * 7 + y * 3) % 2: nom = 'dirt'
                    else:
                        prof = z < -HO + 4 + (h - .5) * 5; nom = ('cobbled_deepslate' if h > .66 else 'deepslate') if prof else 'andesite' if h > .68 else 'tuff' if h < .30 else 'stone'; v = ru(3, x, y, z, 1.7)
                        if v > .79 and max(abs(x + .5), abs(y + .5)) < R + 3: nom = ('deepslate_' if prof else '') + ('coal_ore', 'iron_ore', 'copper_ore', 'gold_ore')[int(h * 97) % 4]
                    M.pon(x, y, z, nom, **({'snowy': 'false'} if nom == 'grass_block' else {'axis': 'y'} if nom == 'deepslate' else {}))
        for x, y in ((3, 2), (-2, 3), (2, -3)): M.pon(x, y, -HO, 'cobbled_deepslate' if x > 0 else 'gravel')
        # alrededores: prado, arboles y una casa a lo lejos
        for x in range(-46, 46):
            for y in range(-46, 46):
                if max(abs(x + .5), abs(y + .5)) < n: continue
                M.pon(x, y, -1, 'grass_block', snowy='false'); M.pon(x, y, -2, 'dirt')
        ar = []
        for _ in range(260):
            x, y = rnd.randint(-44, 43), rnd.randint(-44, 43); d = math.hypot(x, y)
            if d < 10 or (x > 0 and abs(y) < x * .55 + 3) or any(math.hypot(x - a, y - b) < 4.5 for a, b in ar): continue
            ar.append((x, y)); ab = rnd.random() < .3; mundo.roble(M, x, y, 0, rnd.randint(5, 7), rnd, 'birch_leaves' if ab else 'oak_leaves', 'birch_log' if ab else 'oak_log')
        for _ in range(1100):
            x, y = rnd.randint(-30, 30), rnd.randint(-30, 30)
            if max(abs(x + .5), abs(y + .5)) < R + 1.2 or (4 < x < 10 and abs(y) < 4) or (x, y, 0) in M.b or M.b.get((x, y, -1), ('',))[0] != 'grass_block': continue
            M.pon(x, y, 0, rnd.choice(('short_grass',) * 9 + ('poppy', 'dandelion', 'cornflower', 'oxeye_daisy')))
        e, (sx, sy, sz) = mc.estructura('village/plains/houses/plains_small_house_3')
        for (x, y, z), v in e.items(): M.b[(x + 26, y - 9, z)] = v
        E.suelo = M.malla('suelo')
        # corte: el pozo sin la pared de delante, para verlo entero de lado
        C = Mundo(); C.b = {p: v for p, v in M.b.items() if p[1] >= -R and abs(p[0]) < 20 and p[1] < 26}; E.corte = C.malla('corte')

    def cosas(E):
        E.s = Esqueleto(); E.n = seres.Aldeano('nino', 'nitwit', esc=.62, cabeza=1.25); E.cn = casco('cascon', E.n.j['cab'], -10.2); E.cl = vacio('cascol'); E.clm = casco('casco_suelto', E.cl, -4)
        b = malla_flecha(); E.fl = []; rnd = random.Random(2)
        for k in range(NF - 1):
            o = b.copy(); o.name = 'fl%02d' % k; E.sc.collection.objects.link(o); E.fl.append(o)
        E.dfl = [Vector((rnd.uniform(-.16, .16), rnd.uniform(-.16, .16), rnd.uniform(-.26, -.12))) for _ in range(NF)]; E.suelta = b.copy(); E.sc.collection.objects.link(E.suelta)
        E.hue = vacio('hueso'); E.huem = item('huesom', 'item/bone', E.hue, 1.35, centro=(13, 3), ang=-45); E.huem.rotation_euler = (0, -math.pi / 2, 0)          # la punta del hueso tambien mira a +X
        # lava: cuadricula de bloques con la textura animada
        E.lavat = Anim('block/lava_still', .1, 1.05); V, U = [], []
        for x in range(-6, 6):
            for y in range(-6, 6): V += [(x, y + 1, 0), (x, y, 0), (x + 1, y, 0), (x + 1, y + 1, 0)]; U += [(0, 0), (0, 1), (1, 1), (1, 0)]
        E.lava = mc.objeto('lava', np.array(V, float), np.array(U, float), [0] * 144, [E.lavat.m]); E.llama = Anim('block/fire_0', .05, 1.25)
        E.fuego = vacio('fuego'); V, U = [], []
        for a in (0, 1, 2, 3):
            g = a * math.pi / 2; c, s = math.cos(g), math.sin(g); V += [(.30 * c - w * s, .30 * s + w * c, h) for w, h in ((-.5, 1.45), (-.5, 0), (.5, 0), (.5, 1.45))]; U += [(0, 0), (0, 1), (1, 1), (1, 0)]
        E.fuegom = mc.objeto('fuegom', np.array(V, float), np.array(U, float), [0] * 4, [E.llama.m], E.fuego); E.fuegom.visible_shadow = False
        a = lambda sd, n, lo, hi: np.random.default_rng(sd).uniform(lo, hi, (n, len(lo)) if np.ndim(lo) else n)
        E.gotas = fx.Sprites('gotas', ['lava'], 46, (255, 200, 130), 3.); E.gP = a(1, 46, (-3.6, -3.6), (3.6, 3.6)); E.gV = a(2, 46, 2.4, 6.); E.gF = a(3, 46, 0, 1); E.gL = a(4, 46, (-.7, -.7), (.7, .7))
        E.brasas = fx.Sprites('brasas', ['flame'], 60, (255, 210, 150), 3.5); E.bP = a(5, 60, (-3.7, -3.7, 0), (3.7, 3.7, 9)); E.bV = a(6, 60, .8, 2.2)
        E.halo = fx.Sprites('halo', ['flash'], NF, (255, 196, 96), 1.7, .42)      # resplandor de cada flecha encendida
        E.humo = fx.Polvo('humo', 40, a(7, 40, (-.35, -.35, .2), (.35, .35, 1.7)), a(8, 40, (-.4, -.4, .5), (.4, .4, 1.8)), .7, 1.1, (225, 225, 230), alfa=.7, emis=.12); E.hunde = fx.Polvo('hunde', 40, a(9, 40, (-3.6, -3.6, 0), (3.6, 3.6, .2)), a(10, 40, (-.4, -.4, .6), (.4, .4, 2.2)), 1.5, 1.6, (90, 80, 80), alfa=.6)
        # trozos de piedra que saltan en cada flechazo: velocidad hacia +X, se gira con la pared
        E.lasca = [fx.Estallido('lasca%d' % j, ['stone', 'cobblestone'] * 9, a(11 + j, 18, (0, -.12, -.12), (.05, .12, .12)), a(14 + j, 18, (.8, -1.7, -.4), (3., 1.7, 2.6)), a(17 + j, 18, .04, .12), 21 + j, 11., True) for j in range(3)]
        E.crit = [fx.Sprites('crit%d' % j, ['critical_hit'], 12, (255, 244, 214), 1.6) for j in range(3)]; E.cD = a(31, 12, (-.09, -.09, -.09), (.09, .09, .09))       # estela de las flechas muy tensadas, la del juego
        E.estela = .16; E.terron = fx.Estallido('terron', ['dirt', 'grass_block', 'dirt'] * 8, a(24, 24, (-1.6, -1.6, -.6), (1.6, 1.6, .4)), a(25, 24, (-.8, -.8, -2), (.8, .8, .5)), a(26, 24, .25, .8), 27, 11.)
        E.grieta = fx.Estallido('grieta', ['cobblestone', 'stone'] * 14, a(28, 28, (-3, -3, 0), (3, 3, .1)), a(29, 28, (-1.6, -1.6, 2.5), (1.6, 1.6, 6.5)), a(30, 28, .12, .42), 31, 13.)
        f = Mundo(); f.pon(0, 0, 0, 'torch'); E.ant = f.malla('antorcha'); E.ant.location = (-3.1, .55, -HO); E.lant = luz('lant', 'POINT', 0, lin((255, 164, 84)), .12); f = Mundo(); f.pon(0, 0, 0, 'cobbled_deepslate'); E.isla = f.malla('isla')
        E.k1 = luz('k1', 'AREA', 0, (1, 1, 1), 2); E.k2 = luz('k2', 'AREA', 0, (1, 1, 1), 4); E.contra2 = luz('contra2', 'AREA', 0, (1, 1, 1), 1); E.k3 = luz('k3', 'AREA', 0, (1, 1, 1), 5); E.punto = luz('punto', 'POINT', 0, (1, 1, 1), .3)

    # ---------- flechas ----------
    def orienta(E, o, punta, d): o.location = punta; o.rotation_euler = Vector(d).to_track_quat('X', 'Z').to_euler()
    def clava(E, k, vib=0., o=None):
        """Escalon k clavado en su pared; vib es lo que aun tiembla."""
        p, n = camino(k); d = -n + E.dfl[k] + Vector((-n.y, n.x, 0)) * vib * .10 + Vector((0, 0, vib * .16)); hu = k == NF - 1; o = o or (E.hue if hu else E.fl[k]); E.orienta(o, p - n * (.10 if hu else .20), d)
    def puestas(E, ks):
        ks = set(ks)
        for k, o in enumerate(E.fl): o.hide_render = k not in ks; o.color = (0, 0, 0, 1); E.clava(k)
        E.huem.hide_render = NF - 1 not in ks; E.clava(NF - 1)
    def enciende(E, w):
        """Brillo dorado de cada escalon, de 0 a 1 (puede pasarse al encenderse)."""
        P = np.array([camino(k)[0] + camino(k)[1] * .35 for k in range(NF)]); w = np.asarray(w, float); E.halo.pon(E.cam, P, 1.05 * np.minimum(w, 1.5), np.zeros(NF, int))
        for k, o in enumerate(E.fl): o.color = (1.3 * w[k], 0, 0, 1)
    def tiro(E, k, t, t0, desde, dur=.26, j=0, o=None):
        """Flecha k: sale de 'desde', llega a la pared en t0 y suelta lascas."""
        hu = k == NF - 1; ob = o or (E.hue if hu else E.fl[k]); m = E.huem if hu and o is None else ob; p, n = camino(k); fin = p - n * .2; a = Vector(desde); u = (t - (t0 - dur)) / dur; m.hide_render = u < 0; q = t - t0
        if 0 <= u < 1:
            pos = a.lerp(fin, u) + Vector((0, 0, 1.1 * u * (1 - u) * .6)); E.orienta(ob, pos, (fin - a) + Vector((0, 0, (1 - 2 * u) * .8)))
            if hu: ob.rotation_euler.rotate_axis('Y', u * 14)
        elif u >= 1: E.clava(k, math.sin(q * 95) * math.exp(-q * 9), ob)
        e = u - np.arange(12) * .05 - .06; v = np.clip(1 - np.maximum(0, t - (t0 - dur) - np.maximum(e, 0) * dur * 0 - dur * (1 - np.arange(12) * .05)) / .3, 0, 1) if u >= 1 else np.ones(12); ee = np.clip(e if u < 1 else 1 - np.arange(12) * .05 - .06, 0, 1)[:, None]; P = np.array(a) * (1 - ee) + np.array(fin) * ee + E.cD * (1 + 2 * (1 - v))[:, None]; P[:, 2] += (.66 * ee * (1 - ee))[:, 0]; E.crit[j].pon(E.cam, P, np.where((e > 0) & (0 <= u), E.estela * v, 0), np.zeros(12, int))
        L = E.lasca[j]; L.c.o.location = p + n * .03; L.c.o.rotation_euler = (0, 0, math.atan2(n.y, n.x)); L.en(q)

    # ---------- lava ----------
    def lava_en(E, z, t, gotas=1., brasas=1.):
        """Superficie de la lava a la altura z sobre el fondo, con gotas que saltan y chispas que suben."""
        E.lava.hide_render = z is None
        if z is None: return
        lejos = lambda P: np.clip((np.linalg.norm(P - np.array(E.cam.location), axis=1) - 1.3) / 1.2, 0, 1)       # las de delante de la camara no se pintan
        zz = -HO + z; E.lava.location.z = zz; E.lavat.en(t); c = 1.5; q = ((t / c + E.gF) % 1) * c; al = E.gV * q - 7. * q * q; P = np.concatenate([E.gP + E.gL * q[:, None], (zz + al)[:, None]], 1); viv = (al > 0) & (E.gF < gotas); E.gotas.pon(E.cam, P, np.where(viv, .26 * (1 - q / c * .6), 0) * lejos(P), np.zeros(46, int))
        h = (E.bP[:, 2] + E.bV * t) % 9; P = np.stack([E.bP[:, 0] + .25 * np.sin(t * 2 + E.bP[:, 2] * 5), E.bP[:, 1] + .25 * np.cos(t * 1.7 + E.bP[:, 2] * 3), zz + h], 1); E.brasas.pon(E.cam, P, np.where(np.arange(60) < 60 * brasas, .13 * np.clip(1 - h / 9, 0, 1), 0) * lejos(P), np.zeros(60, int))
