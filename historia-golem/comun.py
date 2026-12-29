# Lo que comparten las historias: tiempos, curvas, luces, ambientes, escenario base, objetos en la mano y texturas animadas.
import bpy, math, random, os, numpy as np
from mathutils import Vector
import mc, seres, mundo
from mundo import luz
from mc import lin, vacio, material
from seres import Q, rad, placa

FPS = 30


# ---------- tiempos ----------
def tiempos(frases, pausa, voz=None):
    if voz: return voz
    t, l = .12, []
    for f, p in zip(frases, pausa): d = len(f.split()) / 2.95 + .2; l.append((t, t + d)); t += d + p
    return l
def cortes(T, entra, cola=1.6):
    """[(plano, primer fotograma, ultimo)]. entra: con que empieza cada plano: k = al empezar la frase k; (k, s) = s segundos despues de que acabe la frase k; (k, s, 0) = s segundos despues de que empiece."""
    ini = [0.] + [T[e][0] - .1 if isinstance(e, int) else T[e[0]][1] + e[1] if len(e) == 2 else T[e[0]][0] + e[1] for e in entra[1:]]; fin = ini[1:] + [T[-1][1] + cola]
    return [('p%02d' % (k + 1), round(a * FPS), round(b * FPS)) for k, (a, b) in enumerate(zip(ini, fin))]


# ---------- curvas ----------
def su(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def en(t, a, b): return su((t - a) / (b - a)) if b > a else float(t >= a)
def me(a, b, k): return a + (b - a) * k
def mv(a, b, k): return Vector(a).lerp(Vector(b), k)
def sal(x): x = max(0., min(1., x)); return 1 - (1 - x) ** 3
def temblor(t, k, s=0): return Vector((math.sin(t * 41 + s) + math.sin(t * 67 + s * 2), math.sin(t * 53 + 1 + s) + math.sin(t * 29 + s), math.sin(t * 47 + 2 + s) + math.sin(t * 71 + s))) * k * .5
def golpe(t, t0, v=.35): return math.exp(-(t - t0) / v * 2.2) if t >= t0 else 0.
def parpadeo(t, *ts): return float(any(abs(t - q) < .07 for q in ts))
def anda(s, f, k=1., **p):
    """Paso a paso: f es la fase en radianes y k la zancada."""
    w = math.sin(f) * k; d = dict(musI=34 * w, musD=-34 * w, braI=(-24 * w, 5), braD=(24 * w, 5), tor=(4, 3 * w), cab=(0, -3 * w)); d.update(p); s.pose(**d)


# ---------- luz y cielo: (cielo, sol, direccion, fuerza, niebla, densidad, inicio, nube, estrellas) ----------
A = dict(
    noche=(((52, 84, 150), (26, 44, 104), (7, 12, 42)), (3.2, (176, 200, 255)), (160, 58), 1.5, (26, 40, 84), .004, 20, (66, 86, 138), 1.6),
    dia=(((186, 214, 255), (118, 168, 250), (66, 116, 220)), (5., (255, 242, 216)), (-140, 62), 1.3, (176, 206, 250), .003, 26, (255, 255, 255), 0),
    ocaso=(((255, 196, 130), (226, 150, 150), (92, 112, 190)), (4.6, (255, 196, 130)), (-60, 14), 1.1, (236, 176, 146), .004, 24, (255, 206, 176), .0),
    alba=(((255, 184, 112), (220, 160, 180), (80, 116, 200)), (4.4, (255, 214, 164)), (0, 12), 1.05, (244, 186, 150), .004, 22, (255, 216, 196), .0),
    oscuro=(((10, 12, 24), (6, 8, 18), (2, 3, 10)), (0., (255, 255, 255)), (160, 58), .5, (6, 8, 16), .02, 8, (10, 12, 20), 0))


def ambiente(E, a, b=None, k=0., sol=None):
    a = A[a]; b = A[b] if b else a; m = lambda x, y: tuple(p + (q - p) * k for p, q in zip(x, y)); c = [m(p, q) for p, q in zip(a[0], b[0])]
    E.ambiente([(0, c[0]), (.26, c[1]), (1, c[2])], (me(a[1][0], b[1][0], k), m(a[1][1], b[1][1])), sol or m(a[2], b[2]), me(a[3], b[3], k), m(a[4], b[4]), me(a[5], b[5], k), me(a[6], b[6], k), m(a[7], b[7]), me(a[8], b[8], k))
def foco(l, pos, hacia, energia, rgb=(255, 255, 255), tam=2.):
    l.location = pos; l.rotation_euler = (Vector(hacia) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); l.data.energy = energia; l.data.color = lin(rgb); l.data.size = tam
def bombilla(l, pos, energia, rgb=(255, 164, 84)): l.location = pos; l.data.energy = energia; l.data.color = lin(rgb)
def llama(t, s=0): return 1 + .10 * math.sin(t * 17 + s) + .07 * math.sin(t * 31 + 1 + s)


class Escenario(mundo.Escena):
    """Camara, cielo y luces de mano. Cada historia rellena E.grupos (nombre: objeto) y E.gente (nombre: criatura) en construye()."""
    def __init__(E):
        bpy.ops.wm.read_factory_settings(use_empty=True); E.sc = bpy.context.scene; mc.niebla(); E.nb = mc.NIEBLA.nodes; E.luces = []
        c = bpy.data.cameras.new('cam'); E.cam = bpy.data.objects.new('cam', c); E.sc.collection.objects.link(E.cam); E.sc.camera = E.cam; c.clip_end = 3000; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.clip_start = .04
        E.cielo(); E.areas = [luz('area%d' % k, 'AREA', 0, (1, 1, 1), 2) for k in range(4)]; E.k1, E.k2, E.k3, E.k4 = E.areas; E.puntos = [luz('punto%d' % k, 'POINT', 0, (1, 1, 1), .12) for k in range(4)]; E.b1, E.b2, E.b3, E.b4 = E.puntos
        E.grupos = dict(estrellas=E.estrellas, luna=E.luna, solp=E.solp, nubes=E.nubes); E.gente = {}; E.sueltos = []; E.construye()
    def base(E, amb, ver=(), gente=()):
        """Deja solo lo que pide el plano. E.sueltos: particulas y objetos con nada() que se esconden siempre al empezar."""
        def v(o, si):
            for q in [o] + list(o.children_recursive): q.hide_render = not si
        for n, o in E.grupos.items(): v(o, n in ver)
        for o in E.sueltos: o.nada()
        E.luna.location = E.solp.location = (0, 0, -2000); E.luna.scale = E.solp.scale = (1, 1, 1)
        for n, s in E.gente.items(): s.ver(n in gente); s.raiz.rotation_euler = (0, 0, 0); s.cad.rotation_euler = (0, 0, 0); s.pose(); s.cara()
        for l in E.areas + E.puntos: l.data.energy = 0; l.data.color = (1, 1, 1)
        ambiente(E, amb); E.cam.data.dof.use_dof = False


def prado(M, rnd, libre, radio=44, arboles=240, hierba=1100, cerca=30, hoja=None):
    """Hierba, arboles y flores alrededor. libre(x, y): False donde no puede haber arbol ni hierba; None donde no se pone ni suelo."""
    for x in range(-radio, radio):
        for y in range(-radio, radio):
            if libre(x, y) is None or (x, y, -1) in M.b: continue
            M.pon(x, y, -1, 'grass_block', snowy='false'); M.pon(x, y, -2, 'dirt')
    ar = []
    for _ in range(arboles):
        x, y = rnd.randint(2 - radio, radio - 3), rnd.randint(2 - radio, radio - 3)
        if not libre(x, y) or (x, y, 0) in M.b or any(math.hypot(x - a, y - b) < 4.5 for a, b in ar): continue
        ar.append((x, y)); ab = rnd.random() < .3; h = hoja or ('birch' if ab else 'oak'); mundo.roble(M, x, y, 0, rnd.randint(5, 7), rnd, h + '_leaves', h + '_log')
    for _ in range(hierba):
        x, y = rnd.randint(-cerca, cerca), rnd.randint(-cerca, cerca)
        if libre(x, y) is None or (x, y, 0) in M.b or M.b.get((x, y, -1), ('',))[0] != 'grass_block': continue
        M.pon(x, y, 0, rnd.choice(('short_grass',) * 9 + ('poppy', 'dandelion', 'cornflower', 'oxeye_daisy')))
def casa_de(M, nom, x0, y0, z0=0):
    """Copia una casa de aldea del juego con su esquina en x0, y0."""
    for (x, y, z), v in mc.estructura('village/plains/houses/' + nom)[0].items(): M.b[(x + x0, y + y0, z + z0)] = v
def valla(**k): d = dict(east='false', north='false', south='false', west='false', waterlogged='false'); d.update(k); return d


# ---------- objetos ----------
def item(nombre, tex, padre, esc=1.3, centro=(4.5, 5.), ang=45, emis=None, px=None):
    """Objeto del inventario con grosor, como en la mano del juego: la punta (arriba a la izquierda del dibujo) mira hacia -Z y su alto hacia +X."""
    a = mc.pixeles(tex) if px is None else px; al = a[..., 3] > 128; V, U = [], []; g = .5; c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def cara(P, i, j): V.extend(P); U.extend([((j + .5) / 16, (i + .5) / 16)] * 4)
    for i in range(16):
        for j in range(16):
            if not al[i, j]: continue
            x0, x1, y0, y1 = j - centro[0], j + 1 - centro[0], centro[1] - i - 1, centro[1] - i; q = lambda i, j: 0 <= i < 16 and 0 <= j < 16 and al[i, j]
            cara([(x0, y1, g), (x0, y0, g), (x1, y0, g), (x1, y1, g)], i, j); cara([(x1, y1, -g), (x1, y0, -g), (x0, y0, -g), (x0, y1, -g)], i, j)
            for d, P in (((0, -1), [(x0, y1, -g), (x0, y0, -g), (x0, y0, g), (x0, y1, g)]), ((0, 1), [(x1, y1, g), (x1, y0, g), (x1, y0, -g), (x1, y1, -g)]), ((-1, 0), [(x0, y1, -g), (x0, y1, g), (x1, y1, g), (x1, y1, -g)]), ((1, 0), [(x0, y0, g), (x0, y0, -g), (x1, y0, -g), (x1, y0, g)])):
                if not q(i + d[0], j + d[1]): cara(P, i, j)
    P = np.array(V, float) * esc / 16; pa = -P[:, 0] * s + P[:, 1] * c; pb = P[:, 0] * c + P[:, 1] * s
    return mc.objeto(nombre, np.stack([pb, P[:, 2], -pa], 1), np.array(U, float), [0] * (len(V) // 4), [material(tex, nombre='item_' + tex, rug=.7, emis=emis, px=px)], padre)
def bloque(nombre, noms, padre=None, loc=(0, 0, 0)):
    """Objeto suelto hecho de bloques: {(x, y, z): (nombre, propiedades)}."""
    m = mc.Mundo(); m.b = dict(noms); o = m.malla(nombre, padre=padre); o.location = loc; return o
LETRAS = None
def letras(nombre, texto, px, rgb, padre, emis=0.):
    """Texto con la letra del juego hecho de pixeles, centrado, mirando a +x."""
    global LETRAS
    if LETRAS is None: LETRAS = mc.pixeles('font/ascii')[..., 3] > 100
    C, x = [], 0
    for c in texto:
        k = ord(c); g = LETRAS[k // 16 * 8:k // 16 * 8 + 8, k % 16 * 8:k % 16 * 8 + 8]; w = 3 if c == ' ' else np.where(g.any(0))[0][-1] + 1; C += [(x + i, j) for j in range(8) for i in range(w) if g[j, i]]; x += w + 1
    V, F = [], []
    for i, j in C: k = len(V); a, b = (i - x / 2) * px, (4 - j) * px; V += [(0, a, b), (0, a, b - px), (0, a + px, b - px), (0, a + px, b)]; F.append((k, k + 1, k + 2, k + 3))
    me = bpy.data.meshes.new(nombre); me.from_pydata(V, [], F); me.materials.append(mc.liso(nombre, rgb, .9, emis)); o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); o.parent = padre; return o
def brilla(m):
    """El material brilla segun el color (rojo) del objeto, para encender y apagar cada pieza."""
    n = m.node_tree; i = n.nodes.new('ShaderNodeObjectInfo'); s = n.nodes.new('ShaderNodeSeparateColor'); n.links.new(i.outputs['Color'], s.inputs[0]); n.links.new(s.outputs[0], n.nodes['P'].inputs['Emission Strength']); return m


class Anim:
    """Textura animada del juego (lava, fuego): se cambia la imagen en cada fotograma. Solo luz propia: asi el naranja no se quema a rosa."""
    def __init__(s, tex, seg=.1, emis=1.):
        ruta = 'assets/minecraft/textures/%s.png' % tex; tmp = os.path.join(bpy.app.tempdir or '/tmp', 'anim.png')
        with open(tmp, 'wb') as f: f.write(mc.Z.read(ruta))
        im = bpy.data.images.load(tmp); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(tmp); a = a.reshape(h, w, 4)[::-1]
        s.f = [a[k * w:(k + 1) * w] for k in range(h // w)]; s.seg = seg; s.m = material(tex, nombre='anim_' + tex, px=s.f[0] * 255, emis=emis); s.im = s.m.node_tree.nodes['tex'].image
        p = s.m.node_tree; q = p.nodes['P'].inputs; p.links.remove(q['Base Color'].links[0]); q['Base Color'].default_value = (0, 0, 0, 1); q['Specular IOR Level'].default_value = 0
    def en(s, t):
        q = t / s.seg; k = int(q) % len(s.f); u = q % 1; a = s.f[k] * (1 - u) + s.f[(k + 1) % len(s.f)] * u if s.f[0][..., 3].min() > .9 else s.f[k]; s.im.pixels.foreach_set(a[::-1].astype(np.float32).ravel()); s.im.update()
