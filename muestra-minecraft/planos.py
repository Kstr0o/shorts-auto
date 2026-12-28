# Los 13 planos. Cada uno: preparar(E) una vez y mover(E, t, d) por fotograma (t = segundos del plano, d = duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
from bloques import *
from escena import *
import escena

FRASES = [
    "Every night, your village moves one block closer to the edge.",
    "Nobody feels it. But this morning, your kitchen is hanging over the sea.",
    "You put down a torch and count the blocks.", "Ten left.", "Then nine.", "Then eight.",
    "So the village builds a wall to stop it.", "By morning, the wall has moved too.",
    "On the last night, you tie a rope around your waist, and you climb down to look.",
    "There are fingers under your house.",
    "Something the size of a mountain has been pushing your village, one block every night.",
    "Then it opens its eyes.", "And it isn't looking at you.",
    "It's looking back, at the forest.", "Or where the forest used to be.",
    "Something is eating the world, block by block.",
    "It was never pushing you off the edge.", "It was carrying you away."]
PAUSA = [.5, .5, .35, .45, .45, .9, .35, .7, .6, 1.0, .5, .7, .6, .35, .6, .7, .5, 0]


def tiempos(voz=None):
    """Inicio y fin de cada frase. Con la voz real se leen de tiempos.json: [[ini, fin], ...]"""
    if voz: return voz
    t, l = .55, []
    for f, p in zip(FRASES, PAUSA):
        d = len(f.split()) / 2.75 + .15; l.append((t, t + d)); t += d + p
    return l


def cortes(T):
    i = lambda k: T[k][0]
    c = [('p01', 0, i(1) - .15), ('p02', None, i(2) - .15), ('p03', None, i(6) - .2), ('p04', None, i(7) - .1), ('p05', None, i(8) - .25),
         ('p06', None, i(9) - .3), ('p07', None, i(10) - .15), ('p08', None, i(11) - .35), ('p09', None, i(13) - .1), ('p10', None, i(14) - .15),
         ('p11', None, i(15) - .1), ('p12', None, i(16) - .25), ('p13', None, T[17][1] + 4.2)]
    r, a = [], 0.
    for n, _, f in c: r.append((n, round(a * 24), round(f * 24))); a = f
    return r


def su(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def en(t, a, b): return su((t - a) / (b - a)) if b > a else float(t >= a)
def me(a, b, k): return a + (b - a) * k
def sal(x): x = max(0., min(1., x)); return 1 - (1 - x) ** 3


class Trozos:
    """Bloques sueltos (los que caen al mar o los que se lleva el vacio)."""
    def __init__(s, nombre, mat, cel=1.): s.m = bpy.data.meshes.new(nombre); s.m.materials.append(mat); s.o = bpy.data.objects.new(nombre, s.m); escena.SC.collection.objects.link(s.o)
    def pon(s, pos, tam, giro, tipos):
        n = len(pos)
        if not n: s.m.clear_geometry(); return
        esq = np.array([e for _, _, e in DIRS], float) - .5                       # 6x4x3
        c, d = np.cos(giro), np.sin(giro)
        P = np.broadcast_to(esq[None], (n, 6, 4, 3)) * tam[:, None, None, None]
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; c, d = c[:, None, None], d[:, None, None]
        y, z = y * c - z * d, y * d + z * c; x, y = x * c - y * d, x * d + y * c
        V = np.stack([x, y, z], -1) + pos[:, None, None, :]
        ca = np.array([k for _, k, _ in DIRS]); tl = CARAS[tipos][:, ca]
        uv = np.array([[.002, .002], [.998, .002], [.998, .998], [.002, .998]])
        U = np.stack([((tl % GRID)[..., None] + uv[:, 0]) / GRID, ((tl // GRID)[..., None] + uv[:, 1]) / GRID], -1)
        a_malla(s.m, V.reshape(-1, 3), U.reshape(-1, 2), np.random.default_rng(3).uniform(.86, 1.1, n).repeat(6))


class Escena: pass


def construir():
    W = mundo(); E = Escena(); E.W = W; sc = escena.SC = bpy.context.scene; E.sc = sc
    E.P = paleta(W); E.GZ = vacio('GZ'); E.PL = vacio('PL', E.GZ)
    E.R, E.tiras, fl = pueblo(W, E.PL)
    E.tierraA = tierra_firme(W, False); E.oA = objeto('tierraA', E.tierraA.G, W['mat'], E.tierraA.o, 1., 2)
    E.tierraB = tierra_firme(W, True); E.TB = devora(E.tierraB); E.oB = objeto('tierraB', E.tierraB.G, W['mat'], E.tierraB.o, 1., 2)
    E.G = gigante(W, E.GZ); E.mmar = mar(W); E.C = cielo(W); E.vac = muro_vacio(W)
    E.tro = Trozos('trozos', W['mat']); E.tro2 = Trozos('trozos2', W['mat'])
    P = E.P
    E.nin = Persona('nin', P, .92, capucha=True, ancho=4.2, patas=8)
    E.abu = Persona('abu', P, 1., 'rojo2', 'rojo2', 'piel2', 'gris', mono=True, chal='rojo', delantal=True, ancho=4.8, patas=9)
    E.vie = Persona('vie', P, 1.08, 'verde', 'verde2', 'piel', 'gris', barba=True, ancho=4.6, patas=10)
    E.pan = Persona('pan', P, 1.04, 'crema', 'crema', 'piel2', 'marron', delantal=True, gorro='azul', ancho=5.4, patas=9)
    E.lena = Persona('lena', P, 1., 'azul', 'azul', 'piel', 'marron', mono=True, ancho=4.2, patas=9)
    E.gente = [E.nin, E.abu, E.vie, E.pan, E.lena]
    E.far, E.farl = farol(P, E.nin.mano, energia=70)
    # las flores de cada tira del borde van aparte, para que desaparezcan con su suelo
    lf = {}; rf = random.Random(3)
    for a, b in fl:
        l = lf.setdefault(99 if abs(b) < 6 else math.floor(-a), [])
        h = rf.uniform(.22, .5); c = rf.choice(('rojo', 'amarillo', 'blanco', 'blanco', 'azul')); l.append((a - .025, a + .025, b - .025, b + .025, 24, 24 + h, 'verde')); l.append((a - .08, a + .08, b - .08, b + .08, 24 + h, 24 + h + .12, c))
        l.append((a - .1, a + .02, b - .03, b + .03, 24 + h * .4, 24 + h * .4 + .04, 'verde'))
    E.flo = {k: cajas('flores%d' % k, l, P, E.PL) for k, l in lf.items()}
    # faroles del pueblo
    E.lf = []
    for i, (x, y, z) in enumerate(((-11, 4.5, 24), (-12, -5.5, 24), (-23, 6.5, 24), (-26, -3, 24), (-36, 4, 24), (-9, 6.5, 24), (-22, -12, 24))):
        cajas('poste%d' % i, [(-.09, .09, -.09, .09, 0, 2.6, 'madera'), (-.07, .55, -.07, .07, 2.45, 2.6, 'madera')], P, E.PL, .01, (x, y, z))
        v, l = farol(P, E.PL, 'lamp%d' % i, 55, 1.15); v.location = (x + .48, y, z + 2.42); E.lf.append(l)
    # luz que sale por las ventanas y por la cocina
    E.lv = [luz('lv%d' % i, 'POINT', 45, srgb(255, 180, 100), .4, E.PL, p) for i, p in enumerate(((-4, 0, 26.5), (-18, 8.2, 26.4), (-31, -7, 26.5), (-30, 7.2, 26.4), (-8.8, .5, 26.6)))]
    # cocina: encimera, olla, estante
    cajas('cocina', [(-3.6, -.4, -3.4, -2.5, 24.5, 25.4, 'madera'), (-6, -5.6, -2, 2, 26, 28, 'marron'), (-6, -5.2, -2, 2, 26.6, 26.7, 'madera')], P, E.PL)
    E.olla = cajas('olla', [(-.22, .22, -.22, .22, 0, .32, 'hierro'), (-.3, .3, -.05, .05, .2, .26, 'hierro'), (-.17, .17, -.17, .17, .28, .33, 'rojo2')], P, None, .01)
    # antorcha y cartel con cifras
    E.ant = cajas('antorcha', [(-.07, .07, -.07, .07, 0, .62, 'madera'), (-.075, .075, -.075, .075, .6, .78, 'llama')], P, E.PL, 0); E.ant.location = (-15.5, -9.5, 24)
    E.antl = luz('antl', 'POINT', 30, srgb(255, 170, 80), .06, E.ant, (0, 0, .85))
    E.cart = vacio('cartel', E.PL, (-15.5, -7.4, 24)); E.cart.rotation_euler.z = PI / 2
    cajas('cartelm', [(-.09, .09, -.09, .09, 0, 1.2, 'madera'), (-.1, .06, -1.0, 1.0, .85, 2.15, 'madera'), (-.13, .09, -1.07, 1.07, 2.1, 2.22, 'marron'), (-.13, .09, -1.07, 1.07, .78, .9, 'marron')], P, E.cart, .015)
    CIF = {'0': '111101101101111', '1': '010110010010111', '8': '111101111101111', '9': '111101111001111'}
    E.cif = {}
    for txt in ('10', '9', '8'):
        l = []; px = .17; an = len(txt) * 4 - 1
        for k, ch in enumerate(txt):
            for i, b in enumerate(CIF[ch]):
                if b == '1': y = (an / 2 - (k * 4 + i % 3) - 1) * px; z = 1.93 - (i // 3) * px; l.append((-.14, -.1, y, y + px, z - px, z, 'tinta'))
        E.cif[txt] = cajas('cif' + txt, l, P, E.cart)
    # muro que levanta el pueblo
    g = Rejilla(-2, -17, 24, 0, -5, 28); rr = random.Random(5)
    for y in range(-17, -5):
        g.bloque(-1, y, 24, rr.choice(('adoquin', 'adoquin', 'musgo', 'piedra')))
        if y % 3 == 0: g.bloque(-1, y, 25, rr.choice(('adoquin', 'musgo'))); g.caja(-1, y, 26, 0, y + 1, 26.5, 'piedra')
    E.muro = objeto('muro', g.G, W['mat'], g.o, g.c, 6, E.PL)
    E.cubo = cajas('cubo', [(-.25, .25, -.25, .25, 0, .4, 'madera'), (-.2, .2, -.2, .2, .36, .42, 'gris')], P, E.PL, .01)
    # cuerda
    E.cue = cajas('cuerda', [(-.03, .03, -.03, .03, 0, 1, 'cuerda')], P)
    E.cin = cajas('cinta', [(-.21, .21, -.3, .3, -.03, .08, 'cuerda')], P, E.nin.tor)
    # luces de relleno
    E.rel = luz('relleno', 'AREA', 0, (1, 1, 1), 6); E.bor = luz('contra', 'AREA', 0, (1, 1, 1), 6)
    # camara
    cd = bpy.data.cameras.new('cam'); cd.clip_end = 4000; cd.clip_start = .05; E.cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(E.cam); sc.camera = E.cam
    return E


# ---------- ayudas de plano ----------
def camara(E, p, m, lente=35, f=None, foco=None, temb=0., t=0., giro=0.):
    c = E.cam; p = Vector(p); m = Vector(m)
    # respiracion suave de camara en mano y temblores
    s = lambda a, b: math.sin(t * a + b)
    m = m + Vector((s(.7, 1) + s(1.7, 2) * .4, s(.9, 3) + s(2.1, .5) * .4, s(.8, 5) * .8)) * .006 * (p - m).length * .5
    if temb: m = m + Vector((s(61, 0) + s(37, 2), s(53, 1) + s(41, 4), s(67, 3) + s(47, 5))) * temb * (p - m).length * .012
    c.location = p; q = (m - p).to_track_quat('-Z', 'Y'); c.rotation_euler = q.to_euler()
    if giro: c.rotation_euler.rotate_axis('Z', math.radians(giro))
    c.data.lens = lente
    c.data.dof.use_dof = f is not None
    if f: c.data.dof.aperture_fstop = f; c.data.dof.focus_distance = (Vector(foco if foco is not None else m) - p).length


def mira(l, desde, a): l.location = desde; l.rotation_euler = (Vector(a) - Vector(desde)).to_track_quat('-Z', 'Y').to_euler()


def ambiente(E, modo):
    C = E.C; e = C['rampa'].color_ramp.elements
    while len(e) > 2: e.remove(e[-1])
    e.new(.35) if len(e) < 3 else None
    cfg = {  # horizonte, medio, cenit, fuerza, sol(color,energia,dir), niebla(color,densidad), luz ventanas
        'noche': ((52, 82, 126), (24, 44, 86), (9, 16, 40), 1.15, ((.56, .72, 1.), 2.6, (-.62, .56, -.55)), ((30, 50, 82), .0030), 5.),
        'azul': ((92, 112, 150), (44, 66, 112), (16, 28, 62), .9, ((.6, .74, 1.), 1.3, (-.5, .6, -.6)), ((60, 78, 112), .0034), 7.),
        'manana': ((255, 196, 150), (150, 186, 220), (70, 122, 186), 1., ((1., .74, .48), 5., (-.80, .34, -.36)), ((232, 190, 160), .0030), 1.2),
        'dia': ((206, 226, 240), (126, 178, 226), (54, 112, 184), 1., ((1., .95, .86), 4.6, (-.42, .52, -.72)), ((190, 212, 232), .0026), .6),
        'tarde': ((255, 178, 112), (206, 156, 146), (84, 100, 150), 1., ((1., .66, .40), 4.6, (-.66, .56, -.40)), ((236, 172, 128), .0032), 2.)}[modo]
    for k, (pos, c) in enumerate(((0, cfg[0]), (.35, cfg[1]), (1, cfg[2]))): e[k].position = pos; e[k].color = (*srgb(*c), 1)
    C['fondo'].inputs[1].default_value = cfg[3]
    s = C['sol']; s.data.color, s.data.energy = cfg[4][0], cfg[4][1]; s.rotation_euler = Vector(cfg[4][2]).to_track_quat('-Z', 'Y').to_euler(); s.data.angle = .012
    g = E.W['nieb'].nodes; g['color'].outputs[0].default_value = (*srgb(*cfg[5][0]), 1); g['densidad'].outputs[0].default_value = cfg[5][1]
    E.W['mat'].node_tree.nodes['luz'].outputs[0].default_value = cfg[6]
    noc = modo in ('noche', 'azul'); E.sc.view_settings.exposure = .55 if noc else .1
    for o in (C['estrellas'], C['luna']): o.hide_render = not noc
    C['nubes'].hide_render = False; nb = bpy.data.materials['nube'].node_tree.nodes['P']
    nb.inputs['Emission Strength'].default_value = .02 if noc else .25; nb.inputs['Base Color'].default_value = (*(srgb(70, 84, 116) if noc else srgb(250, 250, 252)), 1)
    for l in E.lf: l.data.energy = 60 if noc else 0
    for l in E.lv: l.data.energy = 60 if noc else (18 if l is E.lv[0] else 0)
    E.mmar.node_tree.nodes['agua'].outputs[0].default_value = (.008, .032, .045, 1) if noc else (.02, .11, .14, 1)
    d = Vector((.62, -.62, .34)).normalized() * 1400 if noc else Vector((0, 0, 1)); E.C['luna'].location = d; E.C['luna'].rotation_euler = (-d).to_track_quat('X', 'Z').to_euler()


def luna(E, d): E.C['sol'].rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()


def _tira(E, k, oculta):
    E.tiras[k].hide_render = oculta
    if k in E.flo: E.flo[k].hide_render = oculta


def base(E, modo, off=5, tierra='A', personas=(), gig=False, vacio_=False, muro=False, cartel=None, ant=False, farol_=False, cuerda=False):
    ambiente(E, modo); E.off = off; E.PL.location = (off, 0, 0); E.GZ.location = (0, 0, 0); E.GZ.rotation_euler = (0, 0, 0)
    E.oA.hide_render = tierra != 'A'; E.oB.hide_render = tierra != 'B'; E.vac.hide_render = not vacio_
    for o in E.GZ.children_recursive:
        if o.name.endswith(('G', 'I', 'D')) or o.name.startswith(('dedo', 'fal', 'pun', 'unn', 'fd', 'fp', 'ojoG', 'irisG', 'parpG', 'luzG', 'cabG')): o.hide_render = not gig
    for l in E.G['luz']: l.data.energy = 0
    for k in range(len(E.tiras)): _tira(E, k, k < off)
    for p in E.gente: p.ver(p in personas); p.raiz.parent = None; p.pose(); p.cara()
    for o in [E.far] + list(E.far.children_recursive): o.hide_render = not farol_
    E.muro.hide_render = E.cubo.hide_render = not muro; E.muro.location = (0, 0, 0)
    for o in [E.cart] + list(E.cart.children_recursive): o.hide_render = cartel is None
    for k, o in E.cif.items(): o.hide_render = k != cartel
    E.ant.hide_render = E.antl.hide_render = not ant
    E.cue.hide_render = E.cin.hide_render = not cuerda; E.olla.hide_render = True
    E.tro.pon(np.zeros((0, 3)), 0, 0, 0); E.tro2.pon(np.zeros((0, 3)), 0, 0, 0)
    E.rel.data.energy = E.bor.data.energy = 0; E.mar_t = 0


def agua(E, t): E.mmar.node_tree.nodes['t'].outputs[0].default_value = t * .32


def caen(E, semilla, n, x, y, z, t, t0, disp=1.6, tr=None, tipos=('tierra', 'tierra', 'piedra', 'cesped'), tam=(.35, 1.), vx=1.2):
    """n bloques que se sueltan alrededor de (x, y, z) desde t0 y caen al mar."""
    r = np.random.default_rng(semilla); p0 = np.stack([r.uniform(*x, n), r.uniform(*y, n), r.uniform(*z, n)], 1); ti = t - t0 - r.random(n) ** 1.6 * disp
    v = np.stack([r.uniform(.2, vx, n), r.uniform(-.5, .5, n), r.uniform(-.4, .4, n)], 1); s = r.uniform(*tam, n); g = r.uniform(-4, 4, n); tp = np.array([ID[k] for k in tipos])[r.integers(0, len(tipos), n)]
    vis = ti > 0; a = np.maximum(ti, 0)[:, None]; pos = p0 + v * a; pos[:, 2] -= 4.9 * a[:, 0] ** 2; vis &= pos[:, 2] > -1.5
    (tr or E.tro).pon(pos[vis], s[vis], (g * a[:, 0])[vis], tp[vis])


def salto(t, t0, d=.22):
    """Un bloque de golpe, con rebote corto."""
    k = (t - t0) / d
    return 0. if k <= 0 else (sal(k) if k < 1 else 1 + .035 * math.sin((k - 1) * 5) * math.exp(-(k - 1) * 1.8))


# ---------- planos ----------
def p01(E):
    base(E, 'noche', 4, personas=(E.nin,)); _tira(E, 4, False)
    E.C['luna'].location = Vector((-.80, .30, .50)).normalized() * 1400; E.C['luna'].rotation_euler = (-E.C['luna'].location).to_track_quat('X', 'Z').to_euler()
    mira(E.bor, (6, 16, 40), (0, 0, 27)); E.bor.data.energy = 900; E.bor.data.color = srgb(150, 180, 255); E.bor.data.size = 10
def m01(E, t, d):
    t0 = 1.35; k = salto(t, t0); E.PL.location.x = 4 + k; _tira(E, 4, t > t0 + .1); tb = math.exp(-max(0, t - t0) * 2.6) * (t > t0)
    caen(E, 1, 260, (3.2, 5.5), (-6, 6), (19.5, 23), t, t0 - .02, 2.2); caen(E, 2, 200, (.0, 1.2), (-21, 21), (20, 24), t, t0, 1.2, E.tro2)
    if t < t0: caen(E, 3, 26, (2.4, 4), (-5, 4), (19.8, 21), t + .7, 0, 2., tam=(.2, .5))
    E.nin.en(E.PL.location.x - 1.6, 0, 26.0, 0)
    for l in E.lf: l.data.energy = 60 * (1 - .5 * tb * abs(math.sin(t * 40)))
    u = su(t / d); camara(E, (me(18, 16, u), me(-25, -21.5, u), me(20.5, 22, u)), (me(1.6, 2.6, u), 0, me(23.8, 24.4, u)), me(29, 30, u), None, None, .9 * tb, t); agua(E, t)


def p02(E):
    base(E, 'manana', 5, personas=(E.nin, E.abu)); E.olla.hide_render = False
    E.lv[0].data.energy = 70; mira(E.rel, (9, -17, 29), (1, -6, 26)); E.rel.data.energy = 260; E.rel.data.color = srgb(255, 214, 180); E.rel.data.size = 5
def m02(E, t, d):
    # la abuela se asoma por la ventana de la cocina, mira abajo y se le cae la olla
    b, n = E.abu, E.nin; a = en(t, .5, 1.5); mi = en(t, 1.7, 2.2); su_ = en(t, 2.5, 2.8)
    b.en(3.0, -2.75 - .28 * a, 25.0, -90); b.pose(tor=(me(4, 26, a), 0), cab=(me(-6, 30, mi) - 34 * su_, 18 * su_), braI=(me(20, 62, a), 14), braD=(me(20, 62, a), 14), antI=30, antD=30, alto=.4 * math.sin(t * 2))
    b.cara((0, -.9 * mi + .5 * su_), 0 if abs(t - 1.1) > .07 else 1, .9 * su_, .3)
    o = 2.45; f = max(0, t - o); E.olla.location = (2.25, -4.28 - .35 * min(f, 1) - .1 * en(t, 2.2, 2.45), 25.5 - 4.9 * f * f); E.olla.rotation_euler = (f * 5, 0, f * 2)
    n.en(-1.35, -8.7, 24, 38); g = en(t, .9, 1.4); n.pose(cab=(me(2, -10, g) + 22 * en(t, 2.55, 3.0), me(-10, 16, g)), braI=12, braD=(12 + 60 * en(t, 3.1, 3.5), 10), antD=70 * en(t, 3.1, 3.5), tor=(6 * en(t, 2.6, 3.1), 0), alto=.3 * math.sin(t * 2.3)); n.cara((-.3, .5 * g - 1.1 * en(t, 2.55, 3.)), 1 if .55 < t < .68 or 3.35 < t < 3.46 else 0, .8 * en(t, 1.0, 1.3), .3)
    caen(E, 5, 40, (0, 5), (-6, -4), (20, 21.5), t, .3, 4.5, tam=(.15, .4))
    u = su(t / d); camara(E, (me(8.2, 8.8, u), me(-17.5, -16.2, u), me(27.4, 27.8, u)), (me(1.2, 2.0, u), -5.0, me(24.3, 23.9, u)), me(29, 31, u), 4., (1.8, -5, 26), 0, t); agua(E, t)


def p03(E):
    base(E, 'dia', 5, personas=(E.nin,), cartel='10', ant=True)
def m03(E, t, d):
    T = E.T; b = T[3][0] - T[2][0] + .15; c1, c2 = T[4][0] - T[2][0] + .1, T[5][0] - T[2][0] + .1
    k1, k2 = salto(t, c1), salto(t, c2); of = 5 + k1 + k2; E.PL.location.x = of
    ex = 1 if t > c1 - .02 else 0; ex += 1 if t > c2 - .02 else 0
    for k in range(len(E.tiras)): _tira(E, k, k < 5 + ex)
    for n, o in E.cif.items(): o.hide_render = n != ('10', '9', '8')[ex]
    # cada salto es otra noche: baja la luz y vuelve
    osc = max(math.exp(-((t - c1) / .16) ** 2), math.exp(-((t - c2) / .16) ** 2)); s = E.C['sol']; s.data.energy = 4.6 * (1 - .93 * osc); E.C['fondo'].inputs[1].default_value = 1 - .86 * osc; E.antl.data.energy = 14 + 60 * osc
    g = E.W['nieb'].nodes; a, b2 = np.array(srgb(190, 212, 232)), np.array(srgb(22, 34, 58)); g['color'].outputs[0].default_value = (*(a * (1 - osc) + b2 * osc), 1)
    tb = max(math.exp(-(t - c1) * 5) * (t > c1), math.exp(-(t - c2) * 5) * (t > c2))
    caen(E, 11, 170, (-.6, .6), (-20, -6), (20, 24), t, c1, .5); caen(E, 12, 170, (-.6, .6), (-20, -6), (20, 24), t, c2, .5, E.tro2)
    n = E.nin; h = en(t, .0, .7); q = en(t, 1.0, 1.7); x = E.PL.location.x - 15.9
    n.en(x - .55 - .25 * q, -10.1, 24, me(28, -12, q)); sus = min(1, en(t, c1, c1 + .2)); 
    n.pose(cab=(me(24, 2, q) + 6 * sus, 0), tor=(me(30, 4, q), 0), braD=(me(62, 14, q) + 66 * en(t, b - .5, b - .1) * (1 - sus) + 30 * sus, 12), antD=me(20, 12, q) + 60 * sus, braI=(16 + 40 * sus, 8), antI=80 * sus, musI=me(40, 0, q), panI=me(-60, 0, q), musD=me(20, 0, q), panD=me(-50, 0, q), alto=me(-2.4, 0, q))
    n.cara((.2, 0), 1 if 1.3 < t < 1.42 else 0, sus, .3)
    u = su(t / d); camara(E, (me(-5.2, -4.4, u), me(-22.5, -21.6, u), me(30.2, 29.6, u)), (me(-4.8, -4.2, u), -8.6, me(24.0, 23.9, u)), me(27, 28.5, u), 8, (-5, -9.5, 24), .7 * tb, t); agua(E, t)


def _muro(E): 
    E.muro.location = (-7, 0, 0)
def p04(E):
    base(E, 'tarde', 7, personas=(E.nin, E.vie, E.pan, E.lena), muro=True); _muro(E); E.PL.location.x = 7
def _gente(E, t, x):
    E.nin.en(x - 1.6, -12.6, 24, -8); E.lena.en(x - 1.75, -8.9, 24, -8); E.vie.en(x - 1.75, -5.35, 24, -12); E.pan.en(x - 1.8, -15.8, 24, 0)
def m04(E, t, d):
    _gente(E, t, 0); s = math.sin(t * 9); a = en(t, d - 1.1, d - .6)
    E.vie.pose(braD=(me(70 + 16 * s, 20, a), 8), antD=me(30, 60, a), braI=(18, 10), antI=60, cab=(0, me(0, -30, a))); E.pan.pose(braD=(me(84 - 12 * s, 14, a), 6), braI=(me(84 - 12 * s, 14, a), 6), antD=20, antI=20, alto=-.4 + .3 * s * (1 - a), cab=(0, me(0, 28, a)))
    E.lena.pose(braI=(8, 30), braD=(8, 30), antI=70, antD=70, cab=(-6, 0)); E.nin.pose(braD=(me(10, 150, a), 14), braI=(me(10, 150, a), 14), alto=1.6 * a * abs(math.sin(t * 8)), cab=(-8, 0))
    for p in E.gente: p.cara((0, 0), 0, 0, .5)
    E.cubo.location = (-8.7, -11.6, 24)
    u = su(t / d); camara(E, (me(10.4, 10.0, u), me(-17.4, -17.0, u), me(28.6, 28.4, u)), (-1.2, me(-10.6, -10.5, u), 24.1), 33, 8, (-1.6, -11, 25.2), 0, t); agua(E, t)
def p05(E):
    base(E, 'manana', 8, personas=(E.nin, E.vie, E.pan, E.lena), muro=True); _muro(E); _tira(E, 8, True)
def m05(E, t, d):
    _gente(E, t, 0); E.cubo.location = (-9.7, -11.6, 24); g = en(t, .7, 1.1); h = en(t, 1.35, 1.75)
    E.vie.pose(cab=(12, me(0, 26, h)), braI=(10, 6), braD=(me(10, 118, h), 4), antD=me(0, 60, h)); E.pan.pose(cab=(14, me(0, -24, g)), braI=(12, 26), braD=(12, 26), antI=me(0, 40, g), antD=me(0, 40, g))
    E.lena.pose(cab=(6, me(0, 30, g)), braI=(6, 6), braD=(6, 6)); E.nin.pose(cab=(10, me(0, 34, h)), braI=(8, 4), braD=(8, 4))
    for i, p in enumerate((E.vie, E.pan, E.lena, E.nin)): p.cara((0, -.3), 1 if abs(t - .95 - i * .17) < .06 else 0, .75, .15)
    # el muro ya cuelga: se sueltan bloques
    caen(E, 21, 22, (.2, .8), (-17, -5), (23.4, 24.2), t, .8, 2.2, tipos=('adoquin', 'musgo', 'piedra'), tam=(.3, .7), vx=.5)
    u = su(t / d); camara(E, (me(10.4, 11.0, u), me(-17.4, -16.8, u), me(28.6, 27.6, u)), (-1.2, -10.6, me(24.1, 23.6, u)), 33, 8, (-1.6, -11, 25.2), 0, t); agua(E, t)


def cuelga(E, x, y, z, giro, t, amarre=24):
    n = E.nin; b = .05 * math.sin(t * 1.5); n.en(x + b * .6, y + b, z, giro)
    g = math.radians(giro); cx, cy = .16, .44; E.cue.location = (x + b * .6 + cx * math.cos(g) - cy * math.sin(g), y + b + cx * math.sin(g) + cy * math.cos(g), z + .75); E.cue.scale = (1, 1, max(.1, amarre - z - .75))


def p06(E):
    base(E, 'noche', 9, 'A', (E.nin,), farol_=True, cuerda=True); E.farl.data.energy = 130; E.farl.data.shadow_soft_size = .05
    mira(E.bor, (28, 14, 34), (9, 0, 18)); E.bor.data.energy = 1500; E.bor.data.color = srgb(140, 176, 255); E.bor.data.size = 9
def m06(E, t, d):
    u = en(t, .1, d); z = me(23.4, 18.2, su(t / d) * .9 + .1 * t / d); paso = math.sin(t * 5.2)
    cuelga(E, 10.1, -8.6, z, 176, t); E.nin.pose(tor=(-10, 0), cab=(24, 14), braI=(128 + 10 * paso, 4), antI=40, braD=(40, 20), antD=34, musI=44 + 18 * paso, panI=-40, musD=44 - 18 * paso, panD=-40)
    E.nin.cara((0, -.6), 1 if 2.0 < t < 2.1 else 0, .3, .2)
    caen(E, 31, 16, (8.6, 9.4), (-8.6, -7), (22, 23.5), t, .6, 3.4, tam=(.1, .3))
    camara(E, (me(17.5, 16, u), me(-20, -17.4, u), me(25.6, 18.2, u)), (me(9.6, 9.4, u), me(-7.6, -7.2, u), me(23.2, 18.8, u)), 32, 3.2, (10, -8.6, z + 1), 0, t); agua(E, t)


def p07(E):
    base(E, 'noche', 9, 'B', (E.nin,), gig=True, farol_=True, cuerda=True); E.farl.data.energy = 210
    mira(E.bor, (24, -22, 30), (6, -4, 20)); E.bor.data.energy = 1100; E.bor.data.color = srgb(140, 176, 255); E.bor.data.size = 8
def m07(E, t, d):
    k = en(t, .15, .8); cuelga(E, 10.9, -9.4, 18.0, 150, t)
    E.nin.pose(tor=(-6, 0), cab=(-8 - 12 * k, 0), braD=(me(50, 128, k), 6), antD=me(30, 12, k), braI=(150, 4), antI=20, musI=30, panI=-40, musD=18, panD=-30); E.nin.cara((0, .5), 0, k, .2)
    # un dedo se cierra un poco: es algo vivo
    g = en(t, 1.35, 1.75); f, p = E.G['dedos'][2]; p.rotation_euler = (math.radians(-9 * g), 0, 0); f.rotation_euler = (math.radians(2.5 * g), 0, 0)
    caen(E, 41, 60, (4.5, 7.5), (-6.5, -4), (18, 23), t, 1.4, .7, tam=(.08, .3), tipos=('tierra', 'piedra_osc', 'gigante'))
    u = su(t / d); camara(E, (me(14.6, 14.2, u), me(-19.4, -20.4, u), me(18.4, 18.0, u)), (me(6.4, 6.1, u), -6.8, me(20.4, 20.7, u)), me(27, 26, u), 5.6, (6.5, -8, 20), .25 * math.exp(-max(0, t - 1.35) * 3) * (t > 1.35), t); agua(E, t)
    for f2, p2 in E.G['dedos'][:0]: pass


def _cara(E, ab, br=1.): 
    # ab = 0 cerrado, 1 abierto
    for p in E.G['parp']: p.scale.z = max(.02, 1 - ab); p.hide_render = ab > .97
    for l in E.G['luz']: l.data.energy = 2200 * ab * br
    E.G['mo'].node_tree.nodes['P'].inputs['Emission Strength'].default_value = .75 * ab * br; E.G['mi'].node_tree.nodes['P'].inputs['Emission Strength'].default_value = 0
def _iris(E, y, z=0):
    piv = (-3, 0, 1)
    for i in E.G['iris']: i.location = (-piv[0], -piv[1] + y, -piv[2] + z)


def p08(E):
    base(E, 'noche', 9, 'B', (E.nin,), gig=True, farol_=True, cuerda=True); _cara(E, 0); _iris(E, 0); E.farl.data.energy = 260
    mira(E.bor, (70, -46, 60), (4, 0, 14)); E.bor.data.energy = 30000; E.bor.data.color = srgb(150, 184, 255); E.bor.data.size = 26
    mira(E.rel, (40, 60, 6), (0, 0, 10)); E.rel.data.energy = 9000; E.rel.data.color = srgb(90, 130, 200); E.rel.data.size = 30
def m08(E, t, d):
    cuelga(E, 10.3, -3.4, 13.2, 170, t); E.nin.pose(cab=(-16, 0), braD=(96, 10), antD=20, braI=(150, 4), antI=20, musI=24, panI=-36, musD=12, panD=-26); E.nin.cara((0, .4), 0, 1, .2)
    # respira: sube y baja apenas
    E.GZ.location.z = .18 * math.sin(t * 1.3)
    u = su(t / d); w = u ** 1.2; camara(E, (me(17, 76, w), me(-7, -40, w), me(13.5, 25, w)), (me(6, -2, w), me(-1.5, 0, w), me(12.5, 16, w)), me(30, 29, w), None, None, 0, t); agua(E, t)


def p09(E):
    base(E, 'noche', 9, 'B', (E.nin,), gig=True, farol_=True, cuerda=True); E.farl.data.energy = 90; _cara(E, 0); _iris(E, 0)
    mira(E.bor, (36, -30, 40), (4, 0, 12)); E.bor.data.energy = 5200; E.bor.data.color = srgb(150, 184, 255); E.bor.data.size = 16
def m09(E, t, d):
    t2 = E.T[12][0] - E.T[11][0] + .35; ab = en(t, .55, 1.25); _cara(E, ab, 1 + .06 * math.sin(t * 7)); ir = en(t, t2, t2 + .55); _iris(E, .95 * ir, .35 * ir)
    ca = E.G['cab']; gi = en(t, t2 + .5, d + .9); ca.rotation_euler = (0, 0, math.radians(62 * gi)); tb = .35 * ab * math.exp(-max(0, t - 1.2) * 2) + .3 * (gi > 0) * (gi < 1)
    cuelga(E, 13.0, -1.2, 9.4, 176, t); k = en(t, .5, 1.2); E.nin.pose(cab=(-4 - 14 * k, 0), tor=(-12 * k, 0), braD=(me(80, 40, k), 24), antD=30, braI=(150, 4), antI=20, musI=24, panI=-36, musD=12, panD=-26); E.nin.cara((0, .3), 0, k, .2)
    caen(E, 51, 160, (4, 7.5), (-9, 9), (8, 17), t, .6, 1.6, tam=(.1, .45), tipos=('gigante', 'tierra', 'musgo')); caen(E, 52, 160, (2, 7), (-9, 9), (12, 17), t, t2 + .5, 1.6, E.tro2, tam=(.1, .5), tipos=('gigante', 'hojas', 'musgo'))
    u = su(t / d); camara(E, (me(30, 27, u), me(-5.4, -4.6, u), me(8.4, 8.8, u)), (4, me(.4, .8, u), me(9.8, 10, u)), me(30, 31, u), 5.6, (8, 0, 10.5), tb, t); agua(E, t)


def p10(E):
    base(E, 'noche', 9, 'B', (E.nin,), gig=False, farol_=True, cuerda=True); E.farl.data.energy = 25
    mira(E.rel, (4.5, 3.5, 13), (10.4, 0, 10.6)); E.rel.data.energy = 300; E.rel.data.color = srgb(176, 240, 232); E.rel.data.size = 3
    mira(E.bor, (15, -5, 14), (10.4, 0, 10.6)); E.bor.data.energy = 130; E.bor.data.color = srgb(150, 180, 255); E.bor.data.size = 2
    E.oB.hide_render = True
def m10(E, t, d):
    k = en(t, .35, 1.0); cuelga(E, 10.4, 0, 9.4, 176, t); E.nin.pose(cab=(me(-6, -18, k), me(0, -30, k)), braI=(150, 4), antI=20, braD=(40, 12), antD=60, musI=20, panI=-30); E.nin.cara((-.7 * k, .8 * k), 1 if .16 < t < .27 else 0, .9, .3)
    E.rel.data.energy = 300 * (1 - .45 * en(t, .8, d)); u = su(t / d); z = 9.4 + 1.5
    camara(E, (me(7.9, 8.05, u), me(-1.15, -1.0, u), z + .1), (10.4, me(.06, 0, u), z + .02), 40, 2.0, (10.1, 0, z), 0, t); agua(E, t)


def _come(E, f, t, lleva=5.):
    """Dibuja el continente ya comido hasta x = f y los bloques que van subiendo hacia el vacio."""
    R, TB = E.tierraB, E.TB; G = np.where(TB < f, 0, R.G).astype(np.uint8)
    borde = (TB >= f) & (TB < f + 1.4) & (G > 0); G[borde & (np.random.default_rng(1).random(G.shape) < .28)] = ID['borde_vacio']
    a_malla(E.oB.data, *malla(G, R.o, 1., 2))
    s = (TB < f) & (TB > f - lleva) & (R.G > 0)
    exp = np.zeros_like(s); 
    P = np.pad(R.G > 0, 1)
    for (dx, dy, dz), _, _ in DIRS: exp |= ~P[1 + dx:P.shape[0] - 1 + dx, 1 + dy:P.shape[1] - 1 + dy, 1 + dz:P.shape[2] - 1 + dz]
    i = np.argwhere(s & exp); r = np.random.default_rng(4).random(R.G.shape + (2,))[i[:, 0], i[:, 1], i[:, 2]]
    a = (f - TB[i[:, 0], i[:, 1], i[:, 2]]) / lleva; p = i + np.array(R.o) + .5
    p[:, 2] += (a ** 1.7) * (10 + 16 * r[:, 0]); p[:, 0] -= (a ** 2.2) * (10 + 14 * r[:, 1]); p[:, 1] += np.sin(a * 4 + r[:, 0] * 9) * a * 2.4
    E.tro.pon(p, (1 - a) ** .7 * .98, a * (r[:, 1] - .5) * 9, R.G[i[:, 0], i[:, 1], i[:, 2]])


def _vacio(E, x, luzv=1.):
    E.vac.location = (x, 0, 0); E.vac.rotation_euler = (0, 0, 0); E.W['mvacio'].node_tree.nodes['t'].outputs[0].default_value = E.tv * .12
def p11(E):
    base(E, 'noche', 9, 'B', (), gig=False, vacio_=True)
    mira(E.rel, (-66, 0, 56), (-48, 0, 24)); E.rel.data.energy = 60000; E.rel.data.color = srgb(150, 80, 255); E.rel.data.size = 40
def m11(E, t, d):
    f = me(-75, -64, t / d); E.tv = t; _come(E, f, t, 6.); _vacio(E, f - 78)
    u = su(t / d); camara(E, (me(17, 11, u), me(-7.5, -5.5, u), me(39.5, 42.5, u)), (me(-40, -46, u), me(2, 0, u), me(28, 30, u)), me(27, 29, u), None, None, .12, t); agua(E, t)


def p12(E):
    base(E, 'noche', 9, 'B', (), gig=False, vacio_=True)
    mira(E.rel, (-84, 6, 58), (-60, 0, 26)); E.rel.data.energy = 90000; E.rel.data.color = srgb(150, 80, 255); E.rel.data.size = 34; mira(E.bor, (-36, -30, 50), (-62, 0, 26)); E.bor.data.energy = 26000; E.bor.data.color = srgb(150, 184, 255); E.bor.data.size = 14
def m12(E, t, d):
    f = me(-79, -62, (t / d) ** 1.15); E.tv = 5 + t; _come(E, f, t, 6.5); _vacio(E, f - 56)
    u = t / d; camara(E, (me(-43, -38.5, u), me(-15.5, -13, u), me(27.4, 28.6, u)), (me(-70, -64, u), me(-2, 0, u), me(30, 31.5, u)), 26, None, None, .3, t); agua(E, t)


def p13(E):
    base(E, 'noche', 9, 'B', (E.nin,), gig=True, vacio_=True, farol_=True, cuerda=True); _cara(E, 1); _iris(E, 0); E.farl.data.energy = 260
    E.C['luna'].location = Vector((-.50, .60, .62)).normalized() * 1400; E.C['luna'].rotation_euler = (-E.C['luna'].location).to_track_quat('X', 'Z').to_euler()
    mira(E.bor, (110, -70, 100), (6, 0, 30)); E.bor.data.energy = 90000; E.bor.data.color = srgb(150, 184, 255); E.bor.data.size = 40
    mira(E.rel, (-60, 30, 90), (0, 0, 40)); E.rel.data.energy = 120000; E.rel.data.color = srgb(160, 90, 255); E.rel.data.size = 50
    _come(E, -52, 0, 8.)
def m13(E, t, d):
    a = en(t, .5, 3.6); b = en(t, 3.9, 6.2); c = en(t, 6.3, d + .4); E.tv = 9 + t
    gx = 15 * b + 13 * c; bal = 2.6 * math.sin(PI * b) - 2.2 * math.sin(PI * min(1, c)); E.GZ.location = (gx, 1.6 * math.sin(PI * b) - 1.4 * math.sin(PI * c), 25 * a - 2.2 * math.sin(PI * b) - 2. * math.sin(PI * c)); E.GZ.rotation_euler = (math.radians(bal), math.radians(1.6 * math.sin(PI * b) + 2 * a * (1 - b)), 0)
    E.G['cab'].rotation_euler = (0, math.radians(-6 * a), math.radians(62 * (1 - en(t, .9, 2.8))))
    n = E.nin; g = E.GZ.matrix_world if False else E.GZ; n.raiz.parent = E.GZ; E.cue.parent = E.GZ; cuelga(E, 10.1, -3.4, 22.2, 0, t); n.pose(cab=(-6, 0), braI=(150, 4), antI=20, braD=(120, 8), antD=10, musI=24, panI=-36, musD=12, panD=-26)
    n.en(9.2, -6.5, 24.02, 0); E.cue.hide_render = True; n.pose(cab=(-4, 0), braD=(142, 6), antD=8, braI=(8, 6))
    f = me(-52, -24, t / d); _come(E, f, t, 7.); _vacio(E, 0)
    # aqui el vacio va de frente a la camara: en diagonal su base sobre el agua parecia un horizonte torcido
    v = Vector((-.8, .6, 0)); E.vac.location = v * (99 - .8 * f); E.vac.rotation_euler = (0, 0, -math.atan2(.6, .8))
    # chorros de tierra y agua que caen del pueblo al levantarse
    z = 25 * a; caen(E, 61, 1500, (-34, 9), (-22, 22), (18 + z, 21 + z), t, .5, 5.5, E.tro2, tam=(.3, 1.1), vx=.6)
    tb = .5 * (1 - abs(2 * a - 1)) * (0 < a < 1) + .8 * math.exp(-max(0, t - 6.1) * 3) * (t > 6.1)
    u = su(t / d); camara(E, (me(80, 108, u), me(-58, -66, u), me(24, 48, u)), (me(0, 18, u), me(-1, -2, u), me(18, 34, u)), me(29, 27, u), None, None, tb * .5, t); agua(E, t)


PLANOS = {k: (globals()[k], globals()['m' + k[1:]]) for k in ['p%02d' % i for i in range(1, 14)]}
