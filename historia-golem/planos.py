# Historia del golem que empuja las casas. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, mundo, efectos as fx
from mundo import MAR, CASAS, luz
from mc import vacio, lin, material, Mundo

FPS = 30
FRASES = ["Your own golem is pushing your house off a cliff.", "Every house. One block. Every single night.", "This morning, your bed went first.", "So the village builds a wall.", "He walks right through it.",
          "Three blocks left.", "They chain him to the bell.", "He takes the bell with him.", "Two blocks left.", "And every night, he cracks a little more.", "One block left.", "So tonight, you stand in his way.",
          "He lifts his fist.", "And he points behind him.", "The forest is gone.", "Something is eating the world. One block. Every single night.", "He wasn't pushing you off the cliff.", "He was pushing you away from that.",
          "But tonight, there's no land left.", "Golems can't swim.", "But they can walk.", "So he carries you.", "Every house. One block. Every single night."]
PAUSA = [.25, .3, .5, .35, .9, .25, .35, .7, .25, .7, .2, .5, .75, .6, .7, .5, .25, .7, 2.6, .9, 1.2, .5, 0]
FRASE_PLANO = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22]       # frase con la que entra cada plano


def tiempos(voz=None):
    if voz: return voz
    t, l = .12, []
    for f, p in zip(FRASES, PAUSA): d = len(f.split()) / 2.95 + .2; l.append((t, t + d)); t += d + p
    return l


def cortes(T):
    """[(plano, primer fotograma, ultimo)]"""
    ini = [0.] + [T[k][0] - .1 for k in FRASE_PLANO[1:]]; fin = ini[1:] + [T[-1][1] + 1.3]; return [('p%02d' % (k + 1), round(a * FPS), round(b * FPS)) for k, (a, b) in enumerate(zip(ini, fin))]


def su(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def en(t, a, b): return su((t - a) / (b - a)) if b > a else float(t >= a)
def me(a, b, k): return a + (b - a) * k
def sal(x): x = max(0., min(1., x)); return 1 - (1 - x) ** 3
def rebote(x): x = max(0., min(1., x)); return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2
def temblor(t, k, s=0): return Vector((math.sin(t * 41 + s) + math.sin(t * 67 + s * 2), math.sin(t * 53 + 1 + s) + math.sin(t * 29 + s), math.sin(t * 47 + 2 + s) + math.sin(t * 71 + s))) * k * .5
def golpe(t, t0, v=.35): return math.exp(-(t - t0) / v * 2.2) if t >= t0 else 0.
def aleat(seed, n, a, b): return np.random.default_rng(seed).uniform(a, b, (n, len(a)) if np.ndim(a) else n)

# ---------- ambientes: (cielo, sol, direccion, fuerza, niebla, densidad, inicio, nube, estrellas, faroles) ----------
A = dict(
    noche=(((60, 98, 168), (30, 52, 118), (8, 14, 48)), (4.2, (176, 200, 255)), (-75, 35), 1.7, (34, 54, 104), .0035, 18, (74, 94, 146), 1.6, 1.6),
    alba=(((255, 176, 110), (190, 150, 190), (70, 104, 190)), (3.6, (255, 224, 190)), (8, 16), 1.0, (240, 180, 150), .004, 22, (255, 214, 196), 0, .7),
    dia=(((186, 214, 255), (118, 168, 250), (66, 116, 220)), (4.3, (255, 242, 216)), (-48, 46), 1., (176, 206, 250), .0022, 30, (255, 255, 255), 0, .2),
    tarde=(((255, 176, 104), (206, 128, 130), (60, 66, 140)), (4., (255, 226, 196)), (-60, 20), 1.05, (220, 150, 120), .005, 16, (255, 168, 130), .4, 1.2),
    lluvia=(((40, 52, 74), (26, 34, 54), (12, 16, 30)), (1.4, (150, 175, 220)), (-60, 50), 1.6, (26, 34, 52), .012, 8, (40, 48, 64), 0, 1.8),
    vacio=(((26, 50, 92), (18, 30, 72), (6, 8, 30)), (3.4, (160, 196, 255)), (-30, 34), 1.7, (20, 40, 72), .004, 16, (40, 56, 96), 1.6, 1.4),
    hondo=(((4, 34, 74), (8, 60, 112), (30, 130, 190)), (1.6, (120, 200, 255)), (-20, 80), .75, (4, 38, 80), .055, 1, (60, 90, 130), 0, .8),
    somero=(((16, 92, 140), (40, 150, 190), (150, 226, 236)), (1.9, (190, 236, 255)), (-20, 74), .5, (16, 96, 146), .034, 1, (90, 120, 160), 0, .4),
    sol=(((255, 206, 130), (255, 168, 140), (92, 136, 214)), (3.2, (255, 236, 212)), (-20, 20), .9, (255, 200, 150), .0028, 26, (255, 230, 210), 0, .5))


def ambiente(E, a, b=None, k=0.):
    a = A[a]; b = A[b] if b else a; m = lambda x, y: tuple(p + (q - p) * k for p, q in zip(x, y)); c = [m(p, q) for p, q in zip(a[0], b[0])]
    E.ambiente([(0, c[0]), (.26, c[1]), (1, c[2])], (me(a[1][0], b[1][0], k), m(a[1][1], b[1][1])), m(a[2], b[2]), me(a[3], b[3], k), m(a[4], b[4]), me(a[5], b[5], k), me(a[6], b[6], k), m(a[7], b[7]), me(a[8], b[8], k), me(a[9], b[9], k))


# ---------- construir ----------
def construir():
    E = mundo.Escena(); M = E.M; E.g = seres.Golem(); E.g.raiz.scale = (GE,) * 3
    E.n = seres.Aldeano('nino', 'nitwit', esc=.62, cabeza=1.25); E.v = [seres.Aldeano('herrero', 'weaponsmith'), seres.Aldeano('granjero', 'farmer'), seres.Aldeano('biblio', 'librarian', sombrero=False), seres.Aldeano('pastor', 'shepherd')]
    # casas sin escalon de entrada; la tuya, abierta por el lado del mar
    for k in CASAS:
        c = E.casa[k]; [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.children_recursive) if o.type != 'LIGHT']; e, (sx, sy, sz) = E.bloques_casa[k]; m = Mundo()
        for p, v in e.items():
            if v[0].endswith('_bed') and k == 'tu': continue
            if p[0] == 0 and p[2] == 0 and 'stairs' in v[0]: continue
            if k == 'tu' and p[0] == 5 and 2 <= p[1] <= 4 and p[2] in (1, 2, 3): continue
            m.b[p] = v
        o = m.malla('casa_' + k, padre=c); o.location = (-sx / 2, -sy / 2, 0)
    mr = material('entity/bed/red'); E.cama = vacio('cama'); fx_a = mc.media_cama(E.cama, mr, True); fx_a.location.x = .5; fx_b = mc.media_cama(E.cama, mr, False); fx_b.location.x = -.5
    # variantes del terreno segun lo que ya se ha comido el vacio
    r = mundo.ruido2(200, 60, 4, 31) * 5; borde = lambda x, y, z: r[(y + 90) % 200, (z + 24) % 60]
    E.comido = lambda x0: (lambda x, y, z: x >= x0 - borde(x, y, z)); E.suelo28 = M.malla('suelo28', E.comido(-24)); E.suelo9 = M.malla('suelo9', E.comido(-7))
    # tira final: tres capas de suelo con las casas encima
    T = Mundo()
    for (x, y, z), v in M.b.items():
        if -7 <= x < 0 and abs(y) < 17 and -3 <= z < 6 and (z > -3 or (x * 7 + y * 5) % 3): T.b[(x, y, z)] = v
    E.tira = vacio('tira'); T.malla('tiram', padre=E.tira)
    # bloques que se lleva el vacio en p15
    ar = Mundo(); ra = random.Random(12); [mundo.roble(ar, a, b, 0, 5 + ra.randint(0, 2), ra) for a, b in ((-19, -6), (-23, 3), (-20, 9), (-26, -2), (-17, -12), (-24, 11), (-27, 6), (-22, -13), (-28, -9))]
    arb = [(p, v) for p, v in ar.b.items() if v[0] in fx.TEX and ra.random() < .8]; q = [(p, v) for p, v in M.b.items() if -30 <= p[0] < -14 and abs(p[1]) < 17 and p[2] >= -2 and v[0] in fx.TEX]; random.Random(3).shuffle(q); q = q[:420] + arb; q.sort(key=lambda a: a[0][0])
    E.vuelan = fx.Cubos('vuelan', [v[0] for _, v in q]); E.vP = np.array([p for p, _ in q], float) + .5
    qi = set(p for p, _ in q); qi &= set(M.b); E.suelo_v = M.malla('suelo_v', lambda x, y, z: x >= -14 - borde(x, y, z) or (E.comido(-24)(x, y, z) and (x, y, z) not in qi))
    # fondo del mar profundo y somero
    F = Mundo(); h = mundo.ruido2(90, 90, 9, 41) * 3 + mundo.ruido2(90, 90, 3, 42); rnd = random.Random(6)
    for i in range(90):
        for j in range(90):
            ll = min(1., max(0., (math.hypot(i - 45, (j - 45) * .8) - 9) / 9)); z = int(h[i, j] * ll); h[i, j] = z; [F.pon(i - 45, j - 45, k, 'gravel' if rnd.random() < .16 else 'sand') for k in (z - 1, z)]
            if (j - 45 > 7 or j - 45 < -15) and rnd.random() < .07:
                if rnd.random() < .45:
                    n = rnd.randint(3, 8); [F.pon(i - 45, j - 45, z + 1 + k, 'kelp_plant') for k in range(n)]; F.pon(i - 45, j - 45, z + 1 + n, 'kelp', age='1')
                else: F.pon(i - 45, j - 45, z + 1, 'seagrass')
    E.fondo_mar = F.malla('fondo_mar'); E.hf = lambda x, y: int(h[int(x) + 45, int(y) + 45]) + 1
    sm = E.superf = bpy.data.objects.new('superf', E.mar.data.copy()); E.sc.collection.objects.link(sm); sm.data.materials.clear(); sm.data.materials.append(mc.liso('superf', (150, 226, 240), .2, 1.6)); sm.scale = (.1, .1, 1)
    # muro
    W = [(y, z) for z in range(3) for y in range(-2, 3)]; E.mW = W; E.muro = fx.Cubos('muro', ['cobblestone'] * 15); V = aleat(5, 15, (5, -3, 1.5), (10, 3, 7)); P = np.array([(-6.5, y + .0, z + .5) for y, z in W]); E.mP = P
    V[:, 1] = P[:, 1] * 1.6 + np.where(np.arange(15) % 2, 1, -1) * np.where(abs(P[:, 1]) < 1.5, 3.2, .5); E.muroB = fx.Estallido('muroB', ['cobblestone'] * 15, P, V, 1., 5, 13., suelo=0.); E.muroB.ojo = (-1.2, -.5); c = np.repeat(P, 9, 0) + aleat(6, 135, (-.5,) * 3, (.5,) * 3)
    E.cascotes = fx.Estallido('cascotes', ['cobblestone'] * 135, c, aleat(7, 135, (2, -5, 0), (13, 5, 8)), aleat(8, 135, .1, .3), 6, 13., True, 0.); E.cascotes.ojo = (-1.2, -.5); E.pmuro = fx.Polvo('pmuro', 46, c[:46], aleat(9, 46, (0, -4, 0), (6, 4, 3)), 1.7, 1.5, (150, 150, 150))
    # tierra que cae del borde al deslizarse la casa, polvo del empujon
    b = np.stack([aleat(10, 60, -.6, .4), aleat(11, 60, -3, 3), aleat(12, 60, -1.4, -.1)], 1); E.tierra = fx.Estallido('tierra', (['dirt'] * 3 + ['grass_block']) * 15, b, aleat(13, 60, (.6, -1, -.5), (3.6, 1, 2.4)), aleat(14, 60, .14, .62) * 1., 9, 12.)
    a = np.stack([np.full(40, 0.), aleat(15, 40, -2.8, 2.8), np.full(40, .1)], 1); E.pcasa = fx.Polvo('pcasa', 40, a, aleat(16, 40, (-2, -2.4, 0), (.6, 2.4, 1.)), 1.1, 1.1, (150, 112, 82))
    E.tablas = fx.Estallido('tablas', ['oak_planks', 'cobblestone'] * 9, np.stack([np.full(18, 2.6), aleat(17, 18, -1.4, 1.4), aleat(18, 18, .6, 3.4)], 1), aleat(19, 18, (1.5, -1.2, 0), (4.5, 1.2, 3.4)), aleat(20, 18, .18, .5), 10, 12.)
    # campana con su poste y cadenas
    E.poste = vacio('poste'); m = Mundo(); m.pon(-1, -1, 0, 'cobblestone'); m.pon(0, -1, 0, 'mossy_cobblestone'); m.pon(-1, 0, 0, 'cobblestone'); m.pon(0, 0, 0, 'cobblestone')
    for y in (-1, 1): [m.pon(0, y, k, 'oak_fence', east='false', north='false', south='false', west='false', waterlogged='false') for k in range(1, 3)]
    for y in (-1, 0, 1): m.pon(0, y, 3, 'oak_planks')
    m.malla('postem', padre=E.poste); E.campana = mc.campana(E.poste, (.5, .5, 2.8)); E.campana.scale = (1.7,) * 3; E.cad = [fx.Cadena('cad%d' % k) for k in range(6)]
    E.esq = fx.Estallido('esquirlas', ['hierro'] * 70, np.zeros((70, 3)), aleat(21, 70, (.4, -3.4, -.5), (2.6, 3.4, 4)), aleat(22, 70, .05, .2), 11, 11., True); E.chis = fx.Sprites('chispas', ['spark_%d' % k for k in range(8)], 30, (255, 226, 170), 6.)
    # lluvia, espuma, burbujas, haces, flor
    R = aleat(23, 420, (-9, -9, 0), (9, 9, 12)); E.llP = R; mm = mc.liso('gota', (170, 200, 255), .3, .55, .5); E.llu = mc.objeto('lluvia', np.zeros((420 * 4, 3)), np.zeros((420 * 4, 2)), [0] * 420, [mm]); E.llu.visible_shadow = False
    E.salp = fx.Estallido('salp', ['sand'] * 0 or ['hierro'] * 260, np.stack([aleat(24, 260, -8, 5), aleat(25, 260, -18, 18), np.full(260, MAR)], 1), aleat(26, 260, (-3, -2, 6), (8, 2, 19)), aleat(27, 260, .1, .34), 12, 15., True)
    E.chap = fx.Estallido('chap', ['hierro'] * 110, aleat(34, 110, (-.7, -.5, 0), (.7, .5, .2)), aleat(35, 110, (-3.2, -3.2, 3), (3.2, 3.2, 11)), aleat(36, 110, .12, .42), 13, 15., True)
    ag = mc.liso('espuma', (225, 242, 255), .3, .35); [e.c.o.data.materials.__setitem__(k, ag) for e in (E.salp, E.chap) for k in range(len(e.c.o.data.materials))]
    E.espuma = fx.Polvo('espuma', 90, np.stack([aleat(28, 90, -8, 4), aleat(29, 90, -18, 18), np.full(90, MAR + .3)], 1), aleat(30, 90, (-1, -3, 1), (9, 3, 7)), 3.4, 2.2, (235, 246, 255), alfa=.85, emis=.2)
    E.burb = fx.Sprites('burbujas', ['bubble'], 150, (210, 240, 255), .7); E.buP = aleat(31, 150, (-6, -9, 0), (6, 9, 11)); E.rayos = fx.Rayos('rayos', 16, (150, 220, 255), .5); E.arena = fx.Polvo('arena', 50, np.zeros((50, 3)), aleat(32, 50, (-6, -6, .2), (6, 6, 1.6)), 1.0, 1.7, (226, 216, 176), alfa=.55, emis=.12)
    f = Mundo(); f.pon(0, 0, 0, 'poppy'); E.flor = vacio('flor'); o = f.malla('florm', padre=E.flor); o.location = (-.5, -.5, 0)
    E.k1 = luz('k1', 'AREA', 0, (1, 1, 1), 2); E.k2 = luz('k2', 'AREA', 0, (1, 1, 1), 4); E.ojos = luz('ojosl', 'POINT', 0, lin((255, 30, 40)), .2)
    # estela del mar
    E.estela = fx.Polvo('estela', 70, np.stack([aleat(33, 70, -2, 2), aleat(34, 70, -17, 17), np.full(70, MAR + .1)], 1), aleat(35, 70, (-3, -.6, 0), (-.5, .6, .3)), 1.5, 2., (240, 248, 255), alfa=.8, emis=.15, sube=.0)
    return E


OPC = 'cama suelo suelo28 suelo9 suelo_v tira fondo_mar superf mar poste flor llu cortina estrellas luna solp nubes'.split()


def base(E, amb, ver=(), casas=('tu', 'norte', 'sur'), gente=(), astro=None):
    """Deja solo lo que pide el plano."""
    def v(o, si):
        for q in [o] + list(o.children_recursive): q.hide_render = not si
    for n in OPC: v(getattr(E, n), n in ver)
    for c in (E.vuelan, E.muro, E.muroB.c, E.cascotes.c, E.tierra.c, E.tablas.c, E.esq.c, E.salp.c, E.chap.c): c.nada(); c.o.location = (0, 0, 0); c.o.scale = (1, 1, 1)
    for p in (E.pmuro, E.pcasa, E.espuma, E.arena, E.estela): p.s.nada(); p.s.o.location = (0, 0, 0); p.s.o.scale = (1, 1, 1)
    E.chis.nada(); E.burb.nada(); E.rayos.o.hide_render = True
    for c in E.cad: c.o.hide_render = True
    for k, c in E.casa.items():
        v(c, k in casas); c.parent = None; c.rotation_euler = (0, 0, 0); c.location = (-2.5, CASAS[k][1], 0)
    for s in [E.g, E.n] + E.v: s.ver(s in gente or (s is E.g and 'g' in gente) or (s is E.n and 'n' in gente)); s.raiz.parent = None; s.raiz.rotation_euler = (0, 0, 0); s.cad.rotation_euler = (0, 0, 0)
    E.g.grietas(0); E.g.cara(enfado=1); E.g.pose(); E.n.cara(); E.n.pose(); E.cama.parent = E.poste.parent = E.flor.parent = E.tira.parent = None; E.tira.location = (0, 0, 0); E.tira.rotation_euler = (0, 0, 0); E.poste.rotation_euler = (0, 0, 0); E.campana.rotation_euler = (0, 0, 0)
    for l in (E.k1, E.k2, E.ojos): l.data.energy = 0; l.data.color = (1, 1, 1)
    E.ojos.data.color = lin((255, 30, 40)); E.sc.world.node_tree.nodes; ambiente(E, amb); E.cam.data.dof.use_dof = False; E.astro_ = astro; E.fondo_mar.location = (0, 0, 0)


def foco(l, pos, hacia, energia, rgb=(255, 255, 255), tam=2.):
    l.location = pos; l.rotation_euler = (Vector(hacia) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); l.data.energy = energia; l.data.color = lin(rgb); l.data.size = tam


def empuja(g, k=0., cab=(-8, -40), cans=0.):
    """Postura de empujar; k = esfuerzo del tiron."""
    g.pose(braI=(82 - 6 * k, 4), antI=10 - 8 * k, braD=(78 - 6 * k, 4), antD=10 - 8 * k, musI=40 + 10 * k, panI=-(34 + 6 * k), musD=-(26 + 16 * k), panD=-(10 - 6 * k), tor=(16 + 14 * k + 6 * cans, 0), cab=cab, alto=-(1.4 + 1.4 * k + cans))


def anda(g, f, a=1., **k):
    s = math.sin(f); c = math.cos(f); d = dict(musI=26 * s * a, musD=-26 * s * a, panI=-max(0, -c) * 30 * a, panD=-max(0, c) * 30 * a, braI=(-22 * s * a + 4, 3), braD=(22 * s * a + 4, 3), antI=8, antD=8, tor=(5, 5 * s * a), alto=abs(c) * .9 * a - .6); d.update(k); g.pose(**d)


def corre(v, f, a=1., **k):
    s = math.sin(f); d = dict(musI=38 * s * a, musD=-38 * s * a, braI=(-34 * s * a, 6), braD=(34 * s * a, 6), antI=25, antD=25, tor=(6, 0), alto=abs(math.cos(f)) * a); d.update(k); v.pose(**d)


GE = 1.6      # tamano del golem
GX = -5.45     # separacion entre el golem y el centro de la casa que empuja


def desliza(t, t0, dur=.42):
    """Avance de un bloque: arranque seco y frenazo."""
    x = (t - t0) / dur; return 0. if x < 0 else sal(x) if x < 1 else 1.


# ---------- planos ----------
def p01(E): base(E, 'noche', ('suelo', 'mar', 'estrellas', 'luna', 'nubes'), casas=('tu', 'norte'), gente=('g', 'n'))
def m01(E, t, d):
    k = desliza(t, .28, .5); x = -.6 + 1.0 * k; esf = 1 - .5 * en(t, .3, 1.) if t > .28 else .4 + 2 * t; g = E.g; c = E.casa['tu']; im = golpe(t, .28, .5)
    c.location = (x, 0, .05 * im); c.rotation_euler = (.012 * math.sin(t * 60) * im, .035 * im + .02 * en(t, .8, 2.5), 0); g.en(x + GX, -.55); empuja(g, esf, (-8, -52 - 20 * en(t, 1.3, 1.7))); g.cara(enfado=1, mira=(-.7, 0), luz=9)
    n = E.n; n.en(x + .0, -1.75, 1.02, -90); n.pose(braI=(150 + 10 * math.sin(t * 24), 14), braD=(150 + 10 * math.cos(t * 22), 14), cab=(0, 14 * math.sin(t * 9))); n.cara(susto=1, boca=.6 + .4 * math.sin(t * 20), pena=.5)
    E.tierra.en(t - .3); E.pcasa.s.o.location.x = x - 2.6; E.pcasa.en(E.cam, t - .28); E.tablas.c.o.location = (x + .1, 0, 0); E.tablas.en(t - .34)
    foco(E.k1, (x - 7.5, -6.5, 3.2), (x - 3.5, 0, 1.8), 420, (255, 220, 196), 1.6); foco(E.k2, (8, -11, 5), (1, 0, 0), 1500, (160, 196, 255), 5); E.ojos.location = (x + GX + 1.7, -1.9, 3.6); E.ojos.data.energy = 14
    s = temblor(t, .16 * im); q = t / 1.7; k2 = desliza(t, 1.98, .35); i2 = golpe(t, 1.98, .5)
    if t < 1.7: E.mira(Vector((.2 - .5 * q, -9.7 + 1.1 * q, 2.0 + .5 * q)) + s, Vector((-1.9, 0, .75)) + s, 12.5, 34 + 7 * en(t, .2, 1.4))
    else:
        x += .5 * k2; c.location.x = x; c.rotation_euler = (.012 * math.sin(t * 60) * i2, .055 + .05 * i2, 0); g.en(x + GX, -.55); q = (t - 1.7) / (d - 1.7); s = temblor(t, .16 * i2); n.en(x + 1.95 + .1 * math.sin(t * 14), -.35, 1.0 + .3 * i2, -20); n.pose(braI=(150 + 20 * math.sin(t * 22), 24), braD=(150 + 20 * math.cos(t * 21), 24), tor=(10 + 6 * math.sin(t * 11), 0), cab=(-14, 0)); E.tierra.en(t - 2.0); E.pcasa.s.nada()
        foco(E.k1, (x + 7, -3, 1.2), (x + 1.5, 0, 1.8), 520, (255, 232, 210), 2); E.mira(Vector((x + 6.0 - .7 * q, -2.5, 2.9 + .5 * q)) + s, Vector((x + .9, -.2, .35 - .5 * q)) + s, 12.5, 12 + 6 * q)
    E.astro(E.luna, 74, 30)


def p02(E): base(E, 'noche', ('suelo', 'mar', 'estrellas', 'luna', 'solp', 'nubes'), gente=('g',))
def m02(E, t, d):
    """Tres noches, tres casas, el mismo empujon: cada corte cae en una frase."""
    b = [0., d * .31, d * .60]; i = 0 if t < b[1] else 1 if t < b[2] else 2; u = t - b[i]; cs = ['norte', 'tu', 'sur']; y0 = CASAS[cs[i]][1]; k = desliza(u, .16, .3); im = golpe(u, .16, .4); g = E.g
    for j, n in enumerate(cs): E.casa[n].location.x = -2.6 + (1 if j < i else k if j == i else 0); E.casa[n].location.z = .05 * im * (j == i); E.casa[n].rotation_euler.y = .03 * im * (j == i)
    x = -2.6 + k; g.en(x + GX, y0 - .3); empuja(g, .3 + .7 * golpe(u, .12, .7), (-8, (-30, 34, -30)[i])); g.cara(enfado=1, luz=9); E.ojos.location = (x + GX + 1.7, y0 + (-1.9, 1.9, -1.9)[i], 3.4); E.ojos.data.energy = 12
    E.pcasa.s.o.location = (x - 2.6, y0, 0); E.pcasa.en(E.cam, u - .16); E.tierra.c.o.location = (0, y0, 0); E.tierra.en(u - .18); ambiente(E, 'noche', 'alba', math.exp(-u / .10) * (i > 0) + (0, .12, 0)[i]); sg = (-1, 1, -1)[i]; s = temblor(t, .14 * im)
    foco(E.k1, (x - 9, y0 + sg * 6, 4.5), (x - 4, y0, 2), 800, (255, 226, 204), 2.5); q = u / (d * .35); p = [(-9.6, -5.6, 1.5), (-7.4, 7.2, 3.6), (-11.4, -3.4, 2.2)][i]; h = [(-3.2, .2, 2.5), (-3.0, -.4, 1.5), (-2.4, .5, 2.4)][i]
    E.mira(Vector((x + p[0] + .7 * q, y0 + p[1], p[2])) + s, Vector((x + h[0], y0 + h[1], h[2])) + s, 13.5, (-5, 6, -4)[i]); E.astro(E.luna, (22, -20, 34)[i], (30, 24, 36)[i]); E.solp.hide_render = True; E.nubes.location.x = 40 * i + 14 * t


def p03(E): base(E, 'alba', ('suelo', 'mar', 'nubes', 'cama'), gente=('n',))
def m03(E, t, d):
    x = -.2; c = E.casa['tu']; s0 = .42; q = t - s0; ag = min(s0 + 1.72, d - .5); cae = (13.9 - .2 * (ag - s0)) / (ag - s0) ** 2; in_ = .05 * en(t, 0, s0); c.location = (x, 0, 0); c.rotation_euler = (0, in_, 0)
    if q < 0: E.cama.location = (x + 1.0 + 1.5 * (t / s0) ** 2, -.55, 1.02); E.cama.rotation_euler = (0, .16 * (t / s0) ** 3, .06 * t / s0)
    else: E.cama.location = (x + 2.5 + 3.8 * q / (ag - s0), -.55 - .25 * q, max(MAR - 2., 1.02 - .2 * q - cae * q * q)); E.cama.rotation_euler = (.5 * q, .16 + 1.9 * q, .06 + .9 * q)
    n = E.n; a = en(t, s0 - .1, s0 + .3); n.en(x + me(.9, 1.95, a), .85, 1.02, 0); n.pose(braI=(me(70, 24, a), me(10, 75, a)), braD=(me(95, 70, a), me(6, 16, a) + 5 * math.sin(t * 18)), tor=(me(16, 26 + 4 * math.sin(t * 9), a), 0), cab=(me(0, 30, a), -10), musI=10, musD=-10); n.cara(susto=1, boca=.9)
    E.chap.c.o.location = (x + 6.4, -1., MAR); E.chap.en(t - ag); E.espuma.s.o.scale = (.42, .13, .42); E.espuma.s.o.location = (x + 7.2, -1., MAR * .58); E.espuma.en(E.cam, t - ag); E.mmar['t'].outputs[0].default_value = t * .4
    foco(E.k1, (x - .6, -1.2, 3.2), (x + 2, 0, 1), 50, (255, 224, 190), 1); s = temblor(t, .02 + .05 * golpe(t, s0, .3) + .05 * golpe(t, ag, .3)); k = en(t, s0 - .1, s0 + 1.); E.mira(Vector((x + me(-1.5, 3.0, k), me(-.1, .3, k), me(2.9, 3.5, k))) + s, Vector((x + me(3.2, 4.9, k), me(-.35, -.6, k), me(.3, -9, k))) + s, 11.5, me(-4, 10, k))


def p04(E): base(E, 'tarde', ('suelo', 'nubes', 'estrellas'), casas=('norte', 'sur'), gente=('g', 'n') + tuple(E.v[:3])); E.g.grietas(0)
def m04(E, t, d):
    E.casa['tu'].location.x = -.5; orden = [2, 1, 3, 0, 4, 7, 6, 8, 5, 9, 11, 10, 13, 14, 12]; T0 = np.zeros(15)
    for i, k in enumerate(orden): T0[k] = .05 + (d - .55) * i / 14
    e = np.array([rebote((t - a) / .16) if t > a else 0 for a in T0]); P = E.mP.copy(); P[:, 2] += np.array([max(0, 1 - (t - a) / .12) * .8 if t > a else 0 for a in T0]); E.muro.pon(P, e, np.zeros((15, 3)))
    f = t * 6.2; gx = -20 + 2.6 * t; E.g.en(gx, .1); anda(E.g, f, 1, cab=(0, 0)); E.g.cara(enfado=1, luz=16); E.ojos.location = (gx + 1.8, 0, 3.8); E.ojos.data.energy = 12
    for j, v in enumerate(E.v[:3]):
        y = (-1.9, .9, 2.6)[j]; a = math.sin(t * 13 + j * 2); v.en(-5.2, y + .15 * math.sin(t * 5 + j), 0, 180 + (12, -6, -16)[j]); v.pose(braI=(105 + 34 * a, 4), antI=30, braD=(105 - 34 * a, 4), antD=30, tor=(8 + 4 * a, 0), musI=8 * a, musD=-8 * a); v.cara(susto=.6)
    n = E.n; n.en(-3.9, -.6, 0, 180 + 4 * math.sin(t * 3)); n.pose(braI=(20, 5), braD=(20, 5), cab=(-6, 0)); foco(E.k1, (-2, -5, 4), (-6, 0, 1), 330, (255, 226, 200), 2); foco(E.k2, (-12, 5, 6), (-6, 0, 2), 700, (255, 190, 150), 3)
    E.mira((-2.0, .5 - .5 * t / d, 1.75), (-8, .1, 1.45), 14.5, 0)


def p05(E): base(E, 'tarde', ('suelo', 'nubes', 'estrellas'), casas=('norte', 'sur'), gente=('g',) + tuple(E.v[:2])); E.g.grietas(1)
def m05(E, t, d):
    t0 = .62; q = t - t0; lento = q if q < .16 else .16 + (q - .16) * .55; E.casa['tu'].location.x = -.5
    if q < 0:
        w = .06 * golpe(t, .22, .3) * math.sin(t * 90); P = E.mP.copy(); P[:, 0] += w + .10 * en(t, .2, .3) * np.array([abs(y) < 2 and z > 0 for y, z in E.mW]); E.muro.pon(P, np.ones(15), np.zeros((15, 3))); E.pmuro.en(E.cam, -1)
    else: E.muro.nada(); E.muroB.en(lento); E.cascotes.en(lento); E.pmuro.en(E.cam, lento)
    gx = -9.2 + (1.1 * en(t, .3, t0)) + max(0, lento) * 2.7; E.g.en(gx, .1); k = en(t, t0 - .2, t0); a = en(t, t0 + .25, t0 + .7); anda(E.g, 1.2 + lento * 5, .9, braI=(me(88, 6, a), 6), braD=(me(88, 6, a), 6), tor=(me(22, 6, a), 0), cab=(me(-12, 0, a), 0)); E.g.cara(enfado=1, luz=14); E.ojos.location = (gx + 1.8, 0, 3.9); E.ojos.data.energy = 16
    for j, v in enumerate(E.v[:2]):
        y = (-2.7, 2.6)[j]; r = max(0, lento); v.en(-4.6 + 3.2 * sal(r * 1.2), y * (1 + .5 * sal(r)), .9 * math.sin(math.pi * min(1, r / .7)), 180 if r == 0 else 0 + (30, -30)[j]); v.pose(braI=(150, 30), braD=(150, 30), tor=(me(-8, 40, sal(r * 2)), 0), musI=30, musD=-20) if r > 0 else v.pose(braI=(80, 10), braD=(80, 10)); v.cara(susto=1, boca=1)
    foco(E.k1, (-3, -5, 3.5), (-6.5, 0, 1.5), 430, (255, 226, 200), 2); foco(E.k2, (-13, 3, 5), (-6, 0, 2), 1100, (255, 180, 140), 3); im = golpe(t, t0, .5); s = temblor(t, .22 * im + .03 * golpe(t, .22, .3)); E.mira(Vector((-1.7 + .9 * sal(max(0, q)), -.5, 1.0)) + s, Vector((-8, .1, 2.0)) + s, 13.5, 4 * im)


def _cuenta(E, n, t, d, amb):
    """Vista de lado: la casa se desliza y queda un bloque menos debajo."""
    x0 = -.5 + (3 - n) - 1; k = desliza(t, .12, .34); x = x0 + k; im = golpe(t, .12, .4); c = E.casa['tu']; c.location = (x, 0, .04 * im); c.rotation_euler = (0, .03 * im + .012 * (3 - n), 0); E.g.en(x + GX, -.45); empuja(E.g, .4 + .6 * im, (-6, -30)); E.g.cara(enfado=1 - .3 * (3 - n), luz=9)
    E.tierra.en(t - .14); E.pcasa.s.o.location = (x - 2.6, 0, 0); E.pcasa.en(E.cam, t - .12); nn = E.n; nn.en(x + 1.9, -.6, 1.02, -30); nn.pose(braI=(20, 60), braD=(20, 60), cab=(24, 0)); nn.cara(susto=.9, mira=(0, -1), boca=.4)
    foco(E.k1, (x - 7.5, -5.5, 1.2), (x - 3.5, 0, 1.8), 150, (255, 130, 100), 1.6); foco(E.k2, (9, -10, 2), (1, 0, 0), 800, (150, 185, 255), 5); s = temblor(t, .13 * im); E.mira(Vector((4.6 - .5 * t, -8.3, -3.2)) + s, Vector((.3, 0, .6)) + s, 13, -10)
def p06(E): base(E, 'noche', ('suelo', 'mar', 'estrellas', 'luna', 'nubes'), casas=('tu', 'norte'), gente=('g', 'n')); E.g.grietas(1)
def m06(E, t, d): _cuenta(E, 3, t, d, 'noche'); E.astro(E.luna, 150, 34)


def p07(E): base(E, 'noche', ('suelo', 'poste', 'estrellas', 'luna', 'nubes'), casas=('norte', 'sur'), gente=('g',) + tuple(E.v[:3])); E.g.grietas(1); [setattr(c.o, 'hide_render', False) for c in E.cad]
def _vuelta(g, z, inc, a=.47, b=.68):
    """Vuelta de cadena alrededor del cuerpo del golem."""
    u = np.linspace(0, 2 * math.pi, 17); c, k = np.cos(u), np.sin(u); r = 1 / (np.abs(c) ** 5 + np.abs(k) ** 5) ** .2; M = np.array(g.j['tor'].matrix_world); P = np.stack([a * c * r + .03, b * k * r, z + inc * k, np.ones(17)], 1); return (P @ M.T)[:, :3]
def m07(E, t, d):
    E.poste.location = (-11.9, -2.75, 0); g = E.g; w = math.sin(t * 8); f = en(t, d - .65, d - .35); g.en(-9.6 + .3 * max(0, w), .75); g.pose(braI=(6 + 8 * w, 26), antI=22, braD=(6 - 8 * w, 26), antD=22, tor=(16 + 7 * w, 5 * w), cab=(me(14, -14, f), 0), musI=26, panI=-24, musD=-24, panD=-12, alto=-2); g.cara(enfado=1, luz=5 + 14 * f, mira=(0, .2)); E.ojos.location = (-7.9, 0, 3.6); E.ojos.data.energy = 8 + 34 * f
    for j, v in enumerate(E.v[:3]):
        p = [(-7.4, -2.2, 128), (-7.4, 3.5, -124), (-11.6, 4.2, -62)][j]; ti = math.sin(t * 16 + j); v.en(p[0], p[1] + .07 * ti, 0, p[2]); v.pose(braI=(84, -4), antI=8, braD=(84, -4), antD=8, tor=(-22 + 5 * ti, 0), musI=30, musD=-10, cab=(6, 0)); v.cara(enfado=.9, boca=.5)
    bpy.context.view_layer.update(); w1, w2 = g.manoI.matrix_world.translation, g.manoD.matrix_world.translation; cm = lambda v: (v.manoI.matrix_world.translation + v.manoD.matrix_world.translation) / 2; im = max(0, math.sin(t * 16)) * .07; v1, v2 = _vuelta(g, .92, .16), _vuelta(g, .62, -.14)
    E.cad[0].por(v1); E.cad[1].por(v2); E.cad[2].en(v1[8], E.poste.location + Vector((.5, .5, 2.95)), .1 + im); E.cad[3].en(v2[12], cm(E.v[0]), .05 + im); E.cad[4].en(v2[4], cm(E.v[1]), .05 + im); E.cad[5].en(v1[4], cm(E.v[2]), .1 + im); E.campana.rotation_euler.y = .5 * math.sin(t * 9)
    foco(E.k1, (-3.5, -4, 3.4), (-9, 0, 2), 620, (255, 214, 176), 2.5); foco(E.k2, (-15, -5, 6), (-9, 0, 2), 1100, (140, 180, 255), 4); q = t / d; E.mira((me(-1.5, -2.5, q), .5, 1.15), (-9.6, .05, 2.75), 15.5, me(6, -3, q)); E.astro(E.luna, 168, 34)


def p08(E): base(E, 'noche', ('suelo', 'poste', 'estrellas', 'luna', 'nubes'), casas=('norte', 'sur'), gente=('g',) + tuple(E.v[:3])); E.g.grietas(2); [setattr(c.o, 'hide_render', k > 3) for k, c in enumerate(E.cad)]
def m08(E, t, d):
    v = 2.3; x = -13.0 + v * t; g = E.g; f = t * 7.2; g.en(x, 0); anda(g, f, 1.15, braI=(8 - 30 * math.sin(f), 14), braD=(8 + 30 * math.sin(f), 14), tor=(24, 5 * math.sin(f)), cab=(-14, 0)); g.cara(enfado=1, luz=12); E.ojos.location = (x + 1.6, 0, 3.2); E.ojos.data.energy = 14
    bx = x - 5.9; h = abs(math.sin(t * 9)) * .3; E.poste.location = (bx, .1, .9 + h); E.poste.rotation_euler = (.16 * math.sin(t * 9), 1.25 + .14 * math.sin(t * 13), .1); E.campana.rotation_euler.y = .9 * math.sin(t * 15)
    a = E.v[1]; a.en(bx + 1.3, .1, 1.75 + h + .1 * abs(math.sin(t * 11)), 0); a.pose(braI=(150 + 14 * math.sin(t * 15), 40), braD=(150 - 14 * math.sin(t * 13), 40), antI=20, antD=20, musI=84, musD=84, panI=-40, panD=-40, tor=(-6 + 8 * math.sin(t * 9), 0), cab=(-6, 0)); a.cara(susto=1, boca=1)
    for j, w in ((0, E.v[0]), (2, E.v[2])): w.en(x - 7.4 - j * .5, (-1.7, 1.9)[j > 0], 0, 0); corre(w, t * 14 + j, 1, braI=(130, 20), braD=(130, 20)); w.cara(susto=1, boca=.8)
    bpy.context.view_layer.update(); v1, v2 = _vuelta(g, .92, .16), _vuelta(g, .62, -.14); E.cad[0].por(v1); E.cad[1].por(v2); E.cad[2].en(v1[8], E.poste.matrix_world @ Vector((.5, 1.2, 3.1)), .1); E.cad[3].en(v2[8], E.poste.matrix_world @ Vector((.5, -.2, 3.1)), .1)
    E.pcasa.s.o.location = (bx, 0, 0); E.pcasa.en(E.cam, (t * 1.0) % 1.05); foco(E.k1, (x + 5, -4.5, 3), (x - 1, 0, 1.4), 420, (255, 214, 176), 2.5); foco(E.k2, (x - 7, 5, 6), (x - 2, 0, 1), 1100, (140, 180, 255), 4); im = golpe((f / math.pi) % 1, 0, .5) * .05; s = temblor(t, im); q = t / d; E.mira(Vector((x + 2.0, me(-7.0, -6.0, q), 1.5)) + s, Vector((x - 2.0, .25, 2.7)) + s, 12.2, -5); E.astro(E.luna, 150, 32)


def p09(E): base(E, 'noche', ('suelo', 'mar', 'estrellas', 'luna', 'nubes'), casas=('tu', 'norte'), gente=('g', 'n')); E.g.grietas(2)
def m09(E, t, d): _cuenta(E, 2, t, d, 'noche'); E.astro(E.luna, 150, 34)


def _lluvia(E, t):
    P = E.llP.copy(); c = np.array(E.cam.location); P[:, 2] = (P[:, 2] - 19 * t) % 12; P += c * (1, 1, 0) + (0, 0, c[2] - 5); P[np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) < 1.6, 2] = -90; d = np.array(E.cam.matrix_basis.to_3x3().col[0]) * .011; u = np.array((.02, .03, .42)); E.llu.data.vertices.foreach_set('co', np.stack([P - d + u, P - d, P + d, P + d + u], 1).astype(np.float32).ravel()); E.llu.data.update()


def p10(E): base(E, 'lluvia', ('suelo', 'llu', 'nubes'), casas=(), gente=('g',))
def m10(E, t, d):
    x = 1.2; g = E.g; t0 = d * .42; q = t - t0; k = .5 + .5 * math.sin(t * 5); im = golpe(t, t0, .6); g.grietas(1 if q < 0 else 3); g.en(x + GX, 0); cae = en(t, t0, t0 + .22) * (1 - .6 * en(t, t0 + .6, t0 + 1.1)); empuja(g, .5 * k, (me(6, 26, cae), 0), 1.4 * cae); g.cara(enfado=1 - en(t, t0 + .2, t0 + .9), pena=en(t, t0 + .2, t0 + .9), parp=max(0, 1 - abs(q - .32) / .3) if q > 0 else 0, luz=me(9, 3, en(t, t0, t0 + .5)) + 4 * math.sin(t * 37) * im, mira=(0, .4 * en(t, t0 + .8, t0 + 1.2)))
    bpy.context.view_layer.update(); p = g.j['tor'].matrix_world @ Vector((.45, 0, .9)); E.esq.c.o.location = p; E.esq.en(q)
    r = np.random.default_rng(int(t * 15)); E.chis.pon(E.cam, np.array(p) + r.uniform(-.9, .9, (30, 3)), np.where(r.random(30) < im, .3, 0), r.integers(0, 8, 30)); cx = x + GX
    foco(E.k1, (cx + 3.2, -2.4, 3.4), (cx, 0, 2.3), 170 + 160 * im, (255, 222, 190), 1); foco(E.k2, (cx - 3.6, 3, 6), (cx, 0, 2), 900 + 3000 * golpe(t, t0 - .06, .18), (150, 190, 255), 3); s = temblor(t, .10 * im); e = t / d; E.mira(Vector((cx + me(4.7, 3.8, e), me(-.7, -.4, e), 2.1)) + s, Vector((cx + .5, .02, 2.75)) + s, 14, me(-3, 3, e)); _lluvia(E, t)


def p11(E): base(E, 'noche', ('suelo', 'mar', 'estrellas', 'luna', 'nubes'), casas=('tu', 'norte'), gente=('g', 'n')); E.g.grietas(3)
def m11(E, t, d): _cuenta(E, 1, t, d, 'noche'); E.astro(E.luna, 150, 34)


def _frente(E, t):
    """El nino delante de su casa, el golem encima."""
    E.casa['tu'].location.x = 1.5; n = E.n; n.en(-2.6, 0, 0, 180); return n
def p12(E): base(E, 'noche', ('suelo', 'estrellas', 'luna', 'nubes'), casas=('norte', 'sur'), gente=('g', 'n')); E.g.grietas(3)
def m12(E, t, d):
    n = _frente(E, t); a = en(t, .05, .35); n.pose(braI=(0, 88 * a), braD=(0, 88 * a), antI=0, antD=0, cab=(-26, 0), tor=(2 * math.sin(t * 30) * .3, 0), musI=0, musD=0); n.cara(pena=.4, enfado=.4); g = E.g; k = min(1, t / (d - .5)); gx = me(-10.6, -5.6, k); f = 1.1 + k * 2.4 * math.pi; ar = en(t, d - .55, d - .4); g.en(gx, 0); anda(g, f, 1 - ar, cab=(me(4, 26, k), 0), tor=(me(5, 10, k), 0)); g.cara(enfado=1, luz=12, mira=(0, -.5)); E.ojos.location = (gx + 1.4, 0, 3.2); E.ojos.data.energy = 18
    foco(E.k1, (-1.5, -4, 1.6), (-4.5, 0, 1.6), 260, (255, 210, 176), 1.6); foco(E.k2, (-12, 4, 6), (-5, 0, 2), 1100, (140, 180, 255), 3); im = max(golpe(t, (d - .5) * q, .2) for q in (.2, .6, 1.)); s = temblor(t, .07 * im); E.mira(Vector((-.55, -1.0, .55)) + s, Vector((-5.2, .3, 2.15)) + s, 13, -3); E.astro(E.luna, 176, 34)


def p13(E): base(E, 'noche', ('suelo', 'estrellas', 'luna', 'nubes'), casas=('norte', 'sur'), gente=('g', 'n')); E.g.grietas(3)
def m13(E, t, d):
    n = _frente(E, t); k = en(t, .0, .55); tem = math.sin(t * 34) * 2; n.pose(braI=(me(0, 120, en(t, .3, .6)), me(88, -14, en(t, .3, .6))), braD=(me(0, 120, en(t, .3, .6)), me(88, -14, en(t, .3, .6))), antI=50 * en(t, .3, .6), antD=50 * en(t, .3, .6), cab=(me(-28, 14, en(t, .5, .8)), tem), tor=(4, 0)); n.cara(susto=.7, parp=en(t, .55, .75))
    g = E.g; g.en(-5.5, 0); g.pose(braI=(me(10, 158, k), 12), antI=(me(8, 14, k)), braD=(-14, 12), antD=14, tor=(me(8, -4, k), 8 * k), cab=(me(20, 22, k), -6 * k), musI=10, musD=-12, panI=-8, panD=-6); g.cara(enfado=1, luz=16, mira=(0, -.6)); E.ojos.location = (-3.7, 0, 3.2); E.ojos.data.energy = 22
    foco(E.k1, (-1.2, -4, 1.8), (-4.5, 0, 2.2), 260, (255, 210, 176), 1.6); foco(E.k2, (-11, -2, 7), (-5, 0, 3), 1500, (140, 180, 255), 3); s = temblor(t, .025); q = t / d; E.mira(Vector((me(-1.0, -1.75, q), .95, me(.5, .42, q))) + s, Vector((-5.0, .25, me(3.0, 3.3, q))) + s, 12, me(4, 9, q)); E.astro(E.luna, 190, 40)


def p14(E): base(E, 'vacio', ('suelo28', 'estrellas', 'nubes', 'cortina'), casas=('norte',), gente=('g', 'n')); E.g.grietas(3)
def m14(E, t, d):
    n = E.n; n.en(-2.9, 0, 0, 180); k = en(t, .1, .6); n.pose(braI=(me(120, 10, k), 0), braD=(me(120, 10, k), 0), antI=me(50, 10, k), antD=me(50, 10, k), cab=(me(10, -8, k), 0), tor=(me(-6, 4, k), 0)); n.cara(susto=me(.3, 1, en(t, .7, 1.1)), parp=1 - en(t, .35, .6), boca=.4 * en(t, .9, 1.2))
    g = E.g; b = en(t, .22, .62); g.en(-5.3, 0); g.pose(braD=(me(158, -92 - 4 * math.sin(math.pi * min(1, max(0, (t - .62) / .25))), b), 6), antD=me(30, 0, b), braI=(-6, 6), antI=14, tor=(me(-12, 6, b), me(-8, -22, b)), cab=(me(26, 4, b), me(6, 20, b) - 40 * en(t, .9, 1.4)), musI=16, panI=-10, musD=-14, panD=-10); g.cara(enfado=1 - en(t, .4, .9), pena=en(t, .4, .9), luz=me(14, 5, b), mira=(.2, 0)); _cortina(E, t, -34)
    foco(E.k1, (-3.5, -6.5, 3.5), (-4.6, 0, 1.8), 420, (255, 220, 190), 2.5); foco(E.k2, (-13, 1, 5), (-5, 0, 2), 1700, (90, 220, 240), 5); q = en(t, .75, d); E.mira((me(-4.7, -6.2, q), me(-6.6, -5.4, q), me(1.25, 1.5, q)), (me(-4.9, -12.5, q), me(0, .8, q), me(2.4, 3.2, q)), 12.5, me(-4, 2, q))


def _cortina(E, t, x, amp=2.2):
    V = E.base_cortina.copy(); f = np.repeat(np.arange(len(V) // 8), 8); V[:, 0] += x + amp * np.sin(t * 1.7 + f * 2.39); E.cortina.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); E.cortina.data.update(); E.mvacio.node_tree.nodes['t'].outputs[0].default_value = t; E.mvacio.node_tree.nodes['E'].inputs[1].default_value = 6.


def _vuela(E, t, frente, fuerza=1.):
    """Los bloques se sueltan cuando les llega el frente y se van girando hacia la oscuridad."""
    P0 = E.vP; r = np.random.default_rng(9); n = len(P0); q = np.maximum(0, t - (P0[:, 0] - frente(0)) / fuerza - r.uniform(0, .5, n)); w = r.uniform(-3, 3, (n, 3)); P = P0.copy(); P[:, 2] += 1.2 * q + 2.6 * q ** 2 * r.uniform(.4, 1.3, n); P[:, 0] -= 2.2 * q ** 2.2; P[:, 1] += r.uniform(-1, 1, n) * q; E.vuelan.pon(P, np.clip(1.0 - (q - 1.1) / 1.6, 0, 1) * np.where(q > 0, .98, 1.), w * q[:, None])


def p15(E): base(E, 'vacio', ('suelo_v', 'estrellas', 'nubes', 'cortina'), casas=(), gente=('g', 'n')); E.g.grietas(3)
def m15(E, t, d):
    _cortina(E, t, -30, 3); _vuela(E, t + 2.6, lambda u: -30, 5.); g = E.g; g.en(-6.6, 1.0, 0, 180); g.pose(braI=(4, 5), braD=(4, 5), tor=(4, 0), cab=(-6, 0)); n = E.n; n.en(-6.2, -.9, 0, 180); n.pose(braI=(10, 4), braD=(12, 14), cab=(-14, 0))
    foco(E.k2, (-22, 0, 7), (-8, 0, 1.5), 5200, (90, 226, 246), 7); foco(E.k1, (-1, -5, 5), (-6, 0, 1), 260, (255, 214, 180), 2); q = t / d; E.mira((me(-2.4, -3.2, q), -.5, me(.9, 1.1, q)), (-16, .1, me(4.2, 4.9, q)), 14.5, 0)


def p16(E): base(E, 'vacio', ('suelo_v', 'estrellas', 'cortina', 'nubes'), casas=(), gente=tuple(E.v[:2]))
def m16(E, t, d):
    be = [d * .10, d * .38, d * .68]; av = sum(1.6 * desliza(t, b, .3) for b in be) + .7 * t; im = max(golpe(t, b, .4) for b in be); _cortina(E, t, -31 + av * 1.3, 2.6); P0 = E.vP; r = np.random.default_rng(9); n = len(P0); fr = -31 + 2.55 * av * 1.25; tl = np.maximum(0, (fr - P0[:, 0] - r.uniform(0, 3, n))) / 3.2; w = r.uniform(-3, 3, (n, 3)); P = P0.copy(); P[:, 2] += 1. * tl + 1.8 * tl ** 2 * r.uniform(.4, 1.4, n); P[:, 0] -= 1.5 * tl ** 2; P[:, 1] += r.uniform(-1, 1, n) * tl
    E.vuelan.pon(P, np.clip(1 - (tl - 1.6) / 1.4, 0, 1), w * tl[:, None])
    for j, v in enumerate(E.v[:2]): x = -13.4 + 1.7 * t; v.en(x - j * 1.4, (-1.6, 1.0)[j], 0, 0); corre(v, t * 13 + j * 2, 1, braI=(140, 24), braD=(140, 24)); v.cara(susto=1, boca=1)
    foco(E.k2, (-24, 2, 9), (-13, 0, 2), 6500, (90, 226, 246), 7); foco(E.k1, (-3, 5, 5), (-12, -1, 2), 1300, (255, 220, 190), 3); s = temblor(t, .05 + .16 * im); q = t / d; E.mira(Vector((me(-6.6, -4.6, q), 3.2, 1.5)) + s, Vector((-17, -1.0, 4.0)) + s, 14, -4)


def p17(E): base(E, 'vacio', ('suelo9', 'estrellas', 'cortina', 'mar'), gente=('g', 'n')); E.g.grietas(3)
def m17(E, t, d):
    x = 1.5; E.casa['tu'].location.x = x; E.casa['norte'].location.x = E.casa['sur'].location.x = x; _cortina(E, t, me(-17, -13.2, t / d), 1.8); g = E.g; k = .5 + .5 * math.sin(t * 6); re = .5 * en(t, d * .55, d * .8); g.en(x + GX - .0, 0); empuja(g, .5 * k + .4, (me(-4, 10, en(t, .3, 1.)), -20 * en(t, 1.1, 1.6)), .6); g.cara(pena=1, luz=5, mira=(-.3, -.4), parp=max(0, 1 - abs(t - 1.7) / .12))
    n = E.n; n.en(x - 3.0, -1.45, 0, 150); n.pose(braI=(62, 20), braD=(30, 10), cab=(-26, 0)); n.cara(susto=.4, pena=1); r = np.random.default_rng(3); m = E.vuelan.n; f = (t * .55 + r.random(m)) % 1; P = np.stack([-5.5 - 9 * f ** 2 + r.uniform(-1.4, 1.4, m), r.uniform(-9, 9, m) * (1 - .3 * f), -1 + 8 * f + r.uniform(-1, 2.5, m)], 1); E.vuelan.pon(P, np.where(r.random(m) < .34, r.uniform(.2, .9, m) * np.minimum(1, f * 6) * (1 - f), 0), r.uniform(-3, 3, (m, 3)) * f[:, None] * 2)
    foco(E.k2, (-12, 1, 5), (-3, 0, 2), 1700, (80, 220, 240), 5); foco(E.k1, (-2.5, -9, 6), (-3.8, 0, 1.8), 900, (255, 226, 200), 3); s = temblor(t, .035); q = en(t, .1, d); E.mira(Vector((me(-2.6, -.6, q), me(-4.6, -8.4, q), me(1.5, 3.0, q))) + s, Vector((me(-3.7, -3.9, q), me(-.4, .4, q), me(1.9, 2.0, q))) + s, 13.5, me(0, -6, q))


def _tira(E, x, z, rx=0., ry=0., rz=0.):
    """Las tres casas y sus vecinos van pegados a la tira de tierra."""
    T = E.tira; T.location = (x, 0, z); T.rotation_euler = (rx, ry, rz)
    for k, c in E.casa.items(): c.parent = T; c.location = (-2.2, CASAS[k][1], 0); c.rotation_euler = (0, 0, 0)


def p18(E): base(E, 'vacio', ('tira', 'estrellas', 'cortina', 'mar'), gente=('g', 'n') + tuple(E.v[:3])); E.g.grietas(3)
def m18(E, t, d):
    t0 = 1.35; q = max(0, t - t0); ag = t0 + 1.18; z = -5.6 * q * q - .9 * en(t, .55, t0); z = max(z, MAR - 1.0 - 1.6 * en(t, ag, ag + 1.)) if t > ag else z; inc = .05 * en(t, .3, t0) + .22 * en(t, t0 - .2, t0 + .8) - .12 * en(t, ag, ag + .6); _tira(E, 0, z, .05 * math.sin(t * 2) * en(t, t0, t0 + .4), inc, 0); _cortina(E, t, me(-15, -9.5, en(t, 0, t0 + .6)), 1.8)
    T = E.tira; n = E.n; n.raiz.parent = T; n.en(1.5, -1.5, 1.0, -40); n.raiz.location = (.4, -.6, 1.0); n.pose(braI=(150, 30), braD=(150, 30), cab=(-10, 0), musI=20, musD=-20); n.cara(susto=1, boca=1); g = E.g; g.raiz.parent = T; g.raiz.location = (-6.2, -.4, 0); empuja(g, .3, (-10, -30)); g.cara(pena=1, luz=8)
    for j, v in enumerate(E.v[:3]): v.raiz.parent = T; v.raiz.location = ((-1.4, -1.2, -3.4)[j], (5.0, -5.4, 6.2)[j], 0); v.raiz.rotation_euler = (0, 0, j); v.pose(braI=(160, 20 + 12 * math.sin(t * 17 + j)), braD=(160, 20)); v.cara(susto=1, boca=1)
    r = np.random.default_rng(5); m = E.vuelan.n; u = np.maximum(0, t - .5 - r.random(m) * 1.4); P = np.stack([r.uniform(-9, .6, m), r.uniform(-17, 17, m), -3.4 - r.uniform(0, 7, m)], 1); P[:, 2] += -6 * u * u; P[:, 0] += r.uniform(-1, 2.5, m) * u; E.vuelan.pon(P, r.uniform(.3, 1., m) * (P[:, 2] > MAR - .5), r.uniform(-3, 3, (m, 3)) * u[:, None])
    E.salp.en(t - ag); E.espuma.en(E.cam, t - ag); foco(E.k2, (16, -14, 6), (-2, 0, -4), 9000, (170, 210, 255), 8); s = temblor(t, .05 * en(t, .2, t0) + .24 * golpe(t, ag, .7)); k = en(t, t0 - .1, ag + .1); E.mira(Vector((me(12.5, 14.5, k), me(-11, -9, k), me(1.5, -7.2, k))) + s, Vector((-2.4, .4, me(.0, -10.2, k))) + s, 13, me(-7, 3, k))


def _hondo(E, t, z0, rayos=.5, fz=14):
    P = E.buP.copy(); P[:, 2] = (P[:, 2] + 1.5 * t) % 11 + z0; P[:, 0] += .2 * np.sin(t * 3 + P[:, 1] * 5); s = np.random.default_rng(4).uniform(.05, .2, 150); E.burb.pon(E.cam, P, s, np.zeros(150)); E.rayos.o.hide_render = False; E.rayos.f.outputs[0].default_value = rayos; E.rayos.en(E.cam, (-2, 3, z0 + fz), 11, (.25, -.1, -1), t)


def p19(E): base(E, 'hondo', ('tira', 'fondo_mar'), gente=('g', 'n')); E.g.grietas(3)
def m19(E, t, d):
    k = t / d; _tira(E, 4.5, me(13.5, 10.8, k), .10 * math.sin(t * .8), .16, .05); E.n.raiz.parent = E.tira; E.n.raiz.location = (.7, -.8, 1.); E.n.raiz.rotation_euler = (0, 0, 0); E.n.pose(braI=(60, 60 + 10 * math.sin(t * 5)), braD=(60, 60), cab=(40, 0), tor=(20, 0), musI=20 * math.sin(t * 5), musD=-20 * math.sin(t * 5)); E.n.cara(pena=1, susto=.4, mira=(0, -1))
    g = E.g; g.raiz.location = (1.0, -.4, me(4.9, 1.7, k)); g.raiz.rotation_euler = (.10 * math.sin(t), me(.12, -.2, k), -.45 + .3 * k); w = math.sin(t * 1.4) * 6; g.pose(braI=(70 + w, 34), antI=20, braD=(60 - w, 40), antD=24, musI=26 + w, panI=-30, musD=4 - w, panD=-24, cab=(14, 14)); g.cara(pena=.7, parp=en(t, .5, 1.1), luz=me(12, .1, en(t, .5, 1.4)))
    _hondo(E, t, 0, .6); foco(E.k2, (-2, -4, 12), (1.0, -.4, 3), 2600, (130, 210, 255), 4); foco(E.k1, (6, -4, 3), (.8, -.4, 4.4), 1300, (110, 190, 255), 3); E.mira((me(6.6, 6.0, k), -4.6, me(3.4, 2.0, k)), (me(.8, .3, k), -.3, me(7.0, 3.9, k)), 13, me(6, -3, k))


def p20(E): base(E, 'hondo', ('tira', 'fondo_mar'), gente=('g',)); E.g.grietas(3)
def m20(E, t, d):
    zs = E.hf(0, 0); g = E.g; a = en(t, .5, .72); b = en(t, d * .5, d * .5 + .8); tc = d * .42; mano = zs + me(3.5, 5.72, b); _tira(E, 3.3, mano + 3 if t > tc else mano + 3 + 5.2 * (1 - (t / tc)), 0, .05 * (1 - b), 0)
    f = en(t, .15, .5); g.en(0, 0, zs, 0); g.pose(braI=(me(30, 176, a), 14), antI=me(30, 26 * (1 - b), a), braD=(me(30, 176, a), 14), antD=me(30, 26 * (1 - b), a), musI=me(58, 4, b), panI=me(-92, -4, b), musD=me(40, -4, b), panD=me(-84, -2, b), alto=me(-6.6, 0, b), tor=(me(20, -2, b), 0), cab=(me(26, -6, a), 0)); o = en(t, .3, .42); g.cara(enfado=.9 * o, parp=1 - o, luz=me(.1, 20, o), mira=(0, .2)); E.ojos.location = (1.9, 0, zs + 2.6 + 1.4 * b); E.ojos.data.energy = 40 * o
    E.arena.s.o.location = (0, 0, zs); E.arena.en(E.cam, t - .02 if t < d * .45 else t - d * .45); _hondo(E, t, 0, me(.5, .9, b)); foco(E.k2, (3, -3, 12), (0, 0, zs + 2), 1600, (120, 210, 255), 4); foco(E.k1, (6, -5, zs + 2), (0, 0, zs + 2.4), 900 + 500 * b, (140, 210, 255), 3); im = golpe(t, d * .45, .5); s = temblor(t, .10 * im); E.mira(Vector((me(5.0, 6.8, b), me(-2.4, -3.6, b), zs + me(1.0, .9, b))) + s, Vector((0, 0, zs + me(2.1, 3.7, b))) + s, 13, 0)


def p21(E): base(E, 'sol', ('tira', 'mar', 'nubes', 'solp'), gente=('n',) + tuple(E.v))
def _vecinos(E, t):
    T = E.tira
    for j, v in enumerate(E.v): v.raiz.parent = T; v.raiz.location = ((-.9, -.8, -3.6, -4.2)[j], (5.3, -5.6, 6.2, -5.0)[j], 0); v.raiz.rotation_euler = (0, 0, (.2, -.3, .5, 0)[j]); s = math.sin(t * 9 + j); v.pose(braI=(150 + 16 * s, 24), braD=(150 - 16 * s, 24) if j % 2 else (10, 4), alto=max(0, s) * 2.2, cab=(-6, 0)); v.cara(boca=.7)
def m21(E, t, d):
    x = -7 + 1.1 * t; _tira(E, x, MAR + 2.3 + .12 * math.sin(t * 2.6), .012 * math.sin(t * 2), .012 * math.sin(t * 2.6)); _vecinos(E, t); n = E.n; n.raiz.parent = E.tira; n.raiz.location = (-.7, -1.9, 0); n.raiz.rotation_euler = (0, 0, -.2); n.pose(braI=(10, 70), braD=(10, 70), cab=(-10, 0)); n.cara(boca=.5)
    E.estela.s.o.location = (x + .6, 0, 0); E.estela.en(E.cam, (t * .9) % 1.8); E.mmar['t'].outputs[0].default_value = t * .5; foco(E.k2, (12, -14, -4), (x, 0, -9), 1500, (255, 236, 214), 8); q = t / d; E.mira((x + me(11, 9.5, q), me(-10.5, -8.5, q), me(-7.0, -10.9, q)), (x - 2.0, .8, me(-9.6, -9.0, q)), 13.5, me(-3, 2, q)); E.astro(E.solp, 122, 8)


def p22(E): base(E, 'somero', ('tira', 'fondo_mar', 'superf', 'flor'), gente=('g', 'n')); E.g.grietas(3)
def m22(E, t, d):
    v = .9; x = -2.5 + v * t; m = d * .42; g = E.g; hz = 5.72; zs = 0; b = en(t, m - .25, m + .35); _tira(E, x + 3.3, hz + 3.0 + .05 * math.sin(t * 6.6), 0, 0); E.superf.location = (0, 0, hz + 1.6); f = t * 3.3; E.fondo_mar.location = (0, 0, -E.hf(0, 0))
    g.en(x, 0, 0); anda(g, f, .75, braI=(176, 10), braD=(me(176, 74, b), me(10, 18, b)), antI=4, antD=me(4, 14, b), tor=(0, 0), cab=(me(-4, 10, b), me(0, -14, b))); g.cara(parp=.95 * max(0, 1 - abs(t - m - .9) / .16), pena=.3 * b, luz=5, mira=(-.3 * b, -.3 * b))
    n = E.n; q = en(t, m - .8, m + .3); n.en(x + me(5.0, 4.0, q), me(-1.2, -1.15, q), me(3.4, 2.3, q) + .07 * math.sin(t * 2.4), 180); kc = math.sin(t * 7); n.pose(braI=(me(40, 72, q) + 6 * kc, me(50, 6, q)), braD=(me(40, 72, q) - 6 * kc, me(50, 6, q)), musI=24 * kc, musD=-24 * kc, tor=(me(24, 8, q), 0), cab=(-14, 0)); n.cara(boca=.5 * q)
    bpy.context.view_layer.update(); E.flor.location = g.manoD.matrix_world.translation + Vector((.12, 0, .05)); E.flor.scale = (1.15,) * 3
    E.arena.s.o.location = (x - .4, 0, .1); E.arena.en(E.cam, (t * .95) % 1.7); _hondo(E, t, -1, .5, 8); foco(E.k2, (x + 4, -3, 5.0), (x, 0, 2), 700, (200, 240, 255), 4); foco(E.k1, (x + 4, -8, 4), (x + 1.5, -.5, 2.6), 760, (255, 246, 230), 3); c = en(t, m - .5, d); E.mira((x + me(5.4, 2.9, c), me(-6.0, -6.6, c), me(1.7, 2.5, c)), (x + me(1.9, 2.0, c), me(0, -.6, c), me(3.6, 3.1, c)), 13.5, 0)


PLANOS = {'p%02d' % k: (globals()['p%02d' % k], globals()['m%02d' % k]) for k in range(1, 23)}
