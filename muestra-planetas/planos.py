# La historia y los 16 planos. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos, d duracion).
import bpy, math, os, numpy as np
from mathutils import Vector
from escena import *

FRASES = [
    "Every animal on this planet is staring at the sun.",
    "And I'm about to take it away.",
    "I simulated a world that doesn't spin. One half burns. The other half has been dark for a billion years.",
    "So life only fits on the line between them, where the sun never moves.",
    "This is Moth. The sail on her back eats light, so she never turns away from it.",
    "Not to eat. Not to sleep.",
    "Then I pressed the button, and the planet started to turn.",
    "The sun touched the ground, and nobody moved. They thought it would stop.",
    "It didn't.",
    "So they did the only thing they could. They ran after it.",
    "And it worked. For eleven days, they kept up with the sun.",
    "Then they ran out of land.",
    "But something else had been walking for eleven days.",
    "It came from the half that never had a sun.",
    "So it grew its own.",
    "The herd only ever had one rule. Face the light.",
    "And in the dark, Moth did what no animal here had ever done. She turned around."]
PAUSA = [.35, .5, .45, .45, .3, .55, .8, .45, .7, .35, .5, 2.2, .45, .35, .8, .6, 0]
FINAL = 4.2


def tiempos(voz=None):
    """Inicio y fin de cada frase. Con la voz real se leen de tiempos.json: [[ini, fin], ...]"""
    if voz: return voz
    t, l = .35, []
    for f, p in zip(FRASES, PAUSA): d = len(f.split()) / 2.6 + .2; l.append((t, t + d)); t += d + p
    return l
def cortes(T):
    i = lambda k: T[k][0]
    c = [('p01', i(1) - .15), ('p02', i(2) - .3), ('p03', i(3) - .2), ('p04', i(4) - .2), ('p05', i(5) - .15), ('p06', i(6) - .3), ('p07', i(7) - .3), ('p08', i(9) - .3), ('p09', i(10) - .25), ('p10', i(11) - .3), ('p11', i(12) - .35), ('p12', i(13) - .2), ('p13', i(14) - .15), ('p14', i(15) - .3), ('p15', i(16) - .25), ('p16', T[16][1] + FINAL)]
    r, a = [], 0.
    for n, f in c: r.append((n, round(a * 24), round(f * 24))); a = f
    return r


Z0 = .46                                                                     # altura del suelo en el origen
def su1(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def en(t, a, b): return su1((t - a) / (b - a))
def me(a, b, k): return a + (b - a) * k
def zl(x, y): return .55 * np.sin(x / 41 + 1) * np.cos(y / 47) + .30 * np.sin(x / 19 + y / 27) + .10 * np.sin(x / 7.3 - y / 9.1)
def dispersa(n, x0, x1, y0, y1, sep, sem=1, ocupado=()):
    """Puntos al azar sin que se pisen."""
    r = np.random.default_rng(sem); P = list(map(np.array, ocupado)); k = len(P)
    for _ in range(n * 14):
        p = np.array([r.uniform(x0, x1), r.uniform(y0, y1)])
        if len(P) == 0 or np.min(np.linalg.norm(np.array(P) - p, axis=1)) > sep: P.append(p)
        if len(P) - k >= n: break
    return np.array(P[k:])


def construir():
    E = Escena(); E.W, E.Q = Modelo(E, 'solero'), Modelo(E, 'farol'); E.hecho = set(); return E
def una(E, nom, f):
    """Construye un decorado solo la primera vez que hace falta."""
    if nom not in E.hecho: E.en(nom); f(E); E.hecho.add(nom)


# ---------------- decorados ----------------
def d_llano(E):
    x = np.unique(np.r_[np.linspace(-120, 260, 170), np.geomspace(263, 5200, 40), -np.geomspace(123, 3000, 26)]); y = np.unique(np.r_[np.linspace(-160, 160, 145), np.geomspace(163, 4200, 36), -np.geomspace(163, 4200, 36)]); X, Y = np.meshgrid(x, y, indexing='ij'); v = np.stack([X, Y, zl(X, Y)], -1).reshape(-1, 3); m = len(y); i = np.arange(len(x) - 1)[:, None] * m; a = i + np.arange(m - 1)[None]
    v[:, 2] += R.normal(0, .035, len(v)); E.obj(E.facetas('llano', v, np.stack([a, a + m, a + m + 1, a + 1], -1).reshape(-1, 4), ['suelo']), 'llano')
def d_montes(E):
    h = np.load(os.path.join(DAT, 'valle.npz'))['h'] / 65535.; n = h.shape[0]; p = 15.; eje = np.argmin(np.array([np.convolve(f, np.ones(61) / 61, 'same')[60:-60] for f in h]), 1) + 60; eje = np.convolve(np.pad(eje, 60, 'edge'), np.ones(121) / 121, 'valid'); sue = np.percentile(np.take_along_axis(h, np.clip(eje[:, None] + np.arange(-25, 26), 0, n - 1).astype(int), 1), 70, axis=1); sue = np.convolve(np.pad(sue, 60, 'edge'), np.ones(121) / 121, 'valid'); jj = np.arange(n)[None] + (eje - n / 2)[:, None]; j0 = np.clip(jj.astype(int), 0, n - 2); fr = np.clip(jj - j0, 0, 1); h = np.take_along_axis(h, j0, 1) * (1 - fr) + np.take_along_axis(h, j0 + 1, 1) * fr
    c = (np.abs(np.arange(n) - n / 2) * p)[None]; z = np.maximum((h - sue[:, None]) * 1700. - 10., -30.); z = np.minimum(z, np.clip((c - 420.) * .9, -14, 5000)); E.relieve('montes', z, -2600., -n * p / 2, p, 'monte', 5)
    s = np.load(os.path.join(DAT, 'sierra.npz'))['h'][::2, ::2] / 65535.; E.relieve('sierra', (s - np.percentile(s, 40)) * 2000., -19000., -7000., 30., 'monte', 6)
def plantas(nom, cx, cy, radio, dens, lejos=420., flores=500, arb=70, sem=2, vacio=0.):
    def f(E):
        r = np.random.default_rng(sem); n = int(radio * radio * 4 * dens); q = r.random((n, 2)) * 2 - 1; q = q * np.abs(q) ** .55 * radio; P = np.c_[cx + q[:, 0], cy + q[:, 1]]; z = zl(P[:, 0], P[:, 1]); ma = [E.mata(46, a, b, i) for i, (a, b) in enumerate(((.62, .30), (.85, .34), (.42, .30), (1.05, .26)))]
        mancha = .6 + .5 * np.sin(P[:, 0] * .13 + 2 * np.sin(P[:, 1] * .07)) * np.sin(P[:, 1] * .11); E.reparte(nom + 'h', ma, np.c_[P, z - .02], (.55 + .75 * r.random(n)) * np.clip(mancha, .35, 1.1), r.uniform(0, 6.28, n), r)
        n = 30000; P = np.c_[cx + lejos * (r.random(n) * 1.25 - .25) * 1.6, cy + lejos * (r.random(n) * 2 - 1)]; E.reparte(nom + 'l', [E.mata(80, 1., 1.1, 7), E.mata(70, .8, 1.3, 8)], np.c_[P, zl(P[:, 0], P[:, 1]) - .03], r.uniform(.6, 1.3, n), r.uniform(0, 6.28, n), r)
        n = flores; c = r.integers(0, 40, n); C = np.c_[r.uniform(-30, 260, 40), r.uniform(-90, 90, 40)]; P = C[c] + r.normal(0, 4.5, (n, 2)) + [cx, cy]; E.reparte(nom + 'g', [E.girasol(1.5, i) for i in range(5)], np.c_[P, zl(P[:, 0], P[:, 1])], r.uniform(.6, 1.25, n), r.normal(0, .08, n), r)
        n = arb; P = np.c_[cx + r.uniform(90, 1500, n), cy + r.normal(0, 1, n) * 520]; P = P[np.abs(P[:, 1] - cy) > 30 + .05 * (P[:, 0] - cx)]; n = len(P); E.reparte(nom + 'a', [E.arbol(i) for i in range(4)], np.c_[P, zl(P[:, 0], P[:, 1]) - .1], r.uniform(.7, 1.35, n), r.uniform(0, 6.28, n), r)
    return f


class Manada:
    """Animales repartidos por el llano. Los 'vivos' se mueven de verdad cada fotograma; el resto comparte posturas."""
    def __init__(s, E, P, giro=.07, vivos=8, lod=1, sem=3, tam=(.85, 1.12), plie=0., modelo=None, z=zl, sentido=0.):
        s.E, s.W, s.z, s.lod = E, modelo or E.W, z, lod; r = np.random.default_rng(sem); n = len(P); s.P = np.asarray(P, float); s.g = sentido + r.normal(0, giro, n); s.t = r.uniform(*tam, n); s.f = r.random(n); s.v = min(vivos, n); s.cab = r.normal(0, 1, n); s.o = []; s.r = r
        k = [s.W.malla(s.W.A.postura(giro=g, cuello=c, cabeza=h, cola=q), lod, plie=plie, t=i * 2.3) for i, (g, c, h, q) in enumerate(((0, 0, 0, 0), (.12, .1, 0, .5), (-.1, -.12, .05, -.4), (.05, .22, -.05, .2), (-.18, .05, .1, .7)))] if n > s.v else []
        for i in range(n): m = s.W.malla(s.W.A.postura(), lod) if i < s.v else k[i % len(k)]; s.o.append(E.obj(m, 'a%d' % i)); s.pon(i)
    def sigue(s, i, t, r=1.9): e = s.t[i]; s.E.moth = (s.o[i], 5.2); s.aro = getattr(s, 'aro', None) or Aro(s.E, s.z); o = s.o[i]; s.aro.pon(o.location.x, o.location.y, r * e, t, .75 if s.z is zl else .07)
    def pon(s, i, x=None, y=None, g=None): o = s.o[i]; x = s.P[i, 0] if x is None else x; y = s.P[i, 1] if y is None else y; e = s.t[i]; o.location = (x, y, float(s.z(x, y))); o.rotation_euler = (0, 0, s.g[i] if g is None else g); o.scale = (e, e, e)
    def quietos(s, t, plie=0., viento=.5, giro=None, cuello=None, extra=None):
        """Respiran, mueven las orejas del abanico y la cabeza muy despacio."""
        for i in range(s.v):
            a = s.f[i] * 6.28; g = .10 * math.sin(t * .5 + a) + .05 * math.sin(t * 1.3 + 2 * a); c = .10 * math.sin(t * .37 + a * 3) + s.cab[i] * .06; k = dict(giro=g, cuello=c, cabeza=.06 * math.sin(t * .8 + a), cola=.6 * math.sin(t * 1.1 + a), resp=t * 1.6 + a, z=.012 * math.sin(t * 1.6 + a))
            if extra: k.update(extra(i, t, k) or {})
            pl = plie(i, t) if callable(plie) else plie; s.W.mueve(s.o[i].data, s.W.A.postura(**k), s.lod, plie=pl, t=t + a, viento=viento)


class Polvo:
    """Nubes de polvo: bolitas de pocas caras que crecen y se encogen hasta desaparecer."""
    def __init__(s, E): s.E = E; s.m = bpy.data.meshes.new('polvo'); s.m.materials.append(E.mats['polvo']); s.o = E.obj(s.m, 'polvo'); s.ico = icosfera(1); s.o.visible_shadow = False
    def pon(s, p, tam, op, k):
        """p centros (n,3), tam medio lado, op fuerza 0-1 (aqui cambia el tamano), k semilla."""
        q = op > .02; p, tam, op, k = p[q], tam[q], op[q], k[q]; n = len(p); s.m.clear_geometry()
        if n == 0: return
        v, f = s.ico; g = k * 6.28; c, d = np.cos(g)[:, None], np.sin(g)[:, None]; w = np.stack([v[None, :, 0] * c - v[None, :, 1] * d, v[None, :, 0] * d + v[None, :, 1] * c, np.broadcast_to(v[None, :, 2] * .8, (n, len(v)))], -1) * (tam * .52 * np.minimum(1, op * 2.4))[:, None, None] + p[:, None]; F = (f[None] + np.arange(n)[:, None, None] * len(v)).reshape(-1, 3)
        s.m.vertices.add(n * len(v)); s.m.vertices.foreach_set('co', w.astype(np.float32).ravel()); s.m.loops.add(F.size); s.m.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); s.m.polygons.add(len(F)); s.m.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * 3); s.m.polygons.foreach_set('use_smooth', np.zeros(len(F), bool)); s.m.update(calc_edges=True)


# ---------------- p01: la manada entera mira al sol ----------------
def p01_pre(E):
    una(E, 'llano', d_llano); una(E, 'montes', d_montes); una(E, 'pl1', plantas('p', 0, 0, 34, 5.5))
    def m(E):
        f = [(0, -2.7), (10.5, 5.2), (17, -8.5), (24, 1.), (33, 10.5), (31, -15), (42, -4.5), (47, 18)]; E.m1 = Manada(E, np.r_[f, dispersa(230, 40, 520, -120, 125, 8.5, 1, f)], vivos=9)
    una(E, 'man1', m); E.ver('llano', 'montes', 'pl1', 'man1')
def p01(E, t, d):
    E.pon_cielo(TARDE, 2.5, L=1100, tn=.002 * t); E.m1.quietos(t); k = t / d; E.camara((me(-13.5, -11.2, k), me(3.6, 3.0, k), me(2.75, 3.05, k)), (30, -.8, 4.1), 42, foco=16, f=2.0)
# ---------------- p02: la cara, con el sol en el ojo ----------------
def p02_pre(E):
    una(E, 'llano', d_llano); una(E, 'montes', d_montes); una(E, 'pl1', plantas('p', 0, 0, 34, 5.5))
    def m(E): E.h2 = E.obj(E.W.malla(E.W.A.postura(), 0), 'cara'); E.m2 = Manada(E, [(-9, -6), (-14, 3), (-20, -13), (-26, -2), (-31, 9), (-38, -20), (-45, 2), (-52, -10)], vivos=0)
    una(E, 'man2', m); E.ver('llano', 'montes', 'pl1', 'man2')
def p02(E, t, d):
    E.pon_cielo(TARDE, 4.5, az=27, L=1100, luz=1.25); E.v['parp'].default_value = max(0., 1 - abs(t - 1.75) / .13); E.W.mueve(E.h2.data, E.W.A.postura(giro=.03 * math.sin(t * .9), cuello=.03 * math.sin(t * .7), cabeza=.02 * math.sin(t * 1.4), resp=t * 1.6), 0, t=t); E.h2.location = (0, 0, float(zl(0, 0))); k = t / d; E.camara((me(3.95, 3.80, k), me(2.75, 2.45, k), 4.86 + Z0), (me(3.32, 3.26, k), .15, 4.70 + Z0), 82, foco=me(2.66, 2.37, k), f=2.0)


# ---------------- espacio ----------------
def d_planeta(E):
    """Planeta de caras planas: mitad quemada (+X), franja viva y mitad helada. El color de cada cara va calculado."""
    from mathutils import noise
    v, f = icosfera(6); no = lambda e, o, d=0.: np.array([noise.fractal(Vector((q[0] * e + d, q[1] * e, q[2] * e)), 1., 2., o) for q in v]); h, n1, n2 = no(1.5, 6), no(2.3, 3, 9.), no(3.6, 4, 31.); tierra_ = h > -.10; P = v * (100. + np.where(tierra_, 1.1 + 5.5 * np.clip(h, 0, 1), 0.))[:, None]
    m = lambda w: w[f].mean(1); X, H, N1, N2 = m(v[:, 0]), m(h), m(n1), m(n2); a = R.random(len(f)); q = X + N1 * .16 + (a - .5) * .05; C = np.zeros((len(f), 3)); hum = H > -.09
    def pinta(k, *c): C[k] = c
    pinta(q > -9, .62, .80, 1.); pinta(hum & (N2 > .15), .86, .94, 1.); pinta(~hum, .36, .58, .92); k = q > -.32; pinta(k & hum, .42, .30, .58); pinta(k & ~hum, .10, .34, .66); k = q > -.17; pinta(k & ~hum, .02, .42, .60); pinta(k & hum, .84, .17, .32); pinta(k & hum & (N2 > .12), .08, .62, .48); pinta(k & hum & (H > .42), .98, .88, .80); k = q > .14; pinta(k & hum, .96, .52, .20); pinta(k & ~hum, .90, .70, .42); k = q > .34; pinta(k, .58, .17, .10); pinta(k & (H > .25), .78, .30, .13); pinta(k & (N2 < -.25), .34, .08, .09)
    la = (q > .42) & (np.abs(N1 - .02) < .045); C *= (.88 + .22 * a)[:, None]; o = np.argsort(la, kind='stable'); f, C = f[o], C[o]; na = int((~la).sum()); w, _, _ = suelta(P, f); t = np.arange(len(w)).reshape(-1, 3)
    E.material('tierra', lambda g: g.dif(g.atr('rep')), aire=False); E.material('lava', lambda g: g.emi((1., .36, .05), 1.4), aire=False); E.material('nubes', lambda g: g.mezcla(.25, g.dif((1., .98, 1.)), g.emi((.70, .74, 1.), .35)), aire=False); E.pla = E.obj(E.malla('planeta', w, [t[:na], t[na:]], ['tierra', 'lava'], [0, 1], np.repeat(C, 3, 0)), 'planeta')
    r = np.random.default_rng(12); V, F, n = [], [], 0
    for i in range(110):                                                       # nubes: grupos de piedras blancas aplastadas
        x = r.normal(0, .22) if i < 80 else r.uniform(-.9, .5); g = r.uniform(0, 6.28); s_ = math.sqrt(max(0, 1 - x * x)); d = np.array([x, s_ * math.cos(g), s_ * math.sin(g)]); e1 = np.cross(d, [.2, .9, .3]); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
        for j in range(r.integers(4, 9)): u, z = r.normal(0, 5.), r.normal(0, 1.3); c = d * 100 + e1 * u + e2 * z; c = c / np.linalg.norm(c) * 105.5; e = r.uniform(1.0, 2.8); b = ICO[0] * (1 + r.normal(0, .10, (len(ICO[0]), 1))); V.append(c + e * (b[:, :1] * e1 * 1.3 + b[:, 1:2] * e2 + b[:, 2:] * d * .30)); F.append(ICO[1] + n); n += len(b)
    E.nub = E.obj(E.malla('nubes', np.concatenate(V), [np.concatenate(F)], ['nubes']), 'nubes')
    def aire(g):
        N = g.geo('Position').norm(); I = g.geo('Incoming'); sx = g.n('ShaderNodeCombineXYZ'); E.v['desp'] = sx; L = S(g, sx.outputs[0], True); mu = N.dot(I).abs(); luz = N.dot(L).su(-.25, .35); k = mu.su(.0, .10) * mu.su(.52, .12); k = (k * 4.).f('CEIL') / 4.; c = g.mz((.95, .30, .30), (.45, .72, 1.), N.dot(L).su(-.15, .25)); return g.mezcla(k * luz * .55, g.transp(), g.emi(c, 1.))
    vv, ff = icosfera(7); E.atm = E.obj(E.malla('atm', vv * 109., [ff], [E.material('atm', aire, aire=False)], suave=True), 'atm'); E.atm.visible_shadow = False; l = bpy.data.lights.new('noche', 'SUN'); l.energy = .75; l.color = (.62, .70, 1.); l.angle = 1.; o = E.obj(l, 'noche'); o.rotation_euler = Vector((-1, -.7, .5)).to_track_quat('Z', 'Y').to_euler(); E.lnoche = l
    # puntitos de luz en la cara a oscuras: nadie los explica hasta que salen los animales de los faroles
    r = np.random.default_rng(5); n = 26; g, e = -2.62 + r.normal(0, .16, n), .10 + r.normal(0, .10, n); d = np.stack([np.cos(e) * np.cos(g), np.cos(e) * np.sin(g), np.sin(e)], 1); V = np.concatenate([p * 103.4 + ICO[0] * s_ for p, s_ in zip(d, r.uniform(.40, .85, n))])
    E.brasas = E.obj(E.malla('brasas', V, [np.concatenate([ICO[1] + len(ICO[0]) * i for i in range(n)])], [E.material('brasa', lambda g: g.emi((1., .52, .12), 2.2), aire=False)]), 'brasas')
VACIO = dict(Hw=(0, 0, 0), Hc=(0, 0, 0), Mw=(0, 0, 0), Mc=(0, 0, 0), Z=(0, 0, 0), G=(0, 0, 0), Nw=(0, 0, 0), Nc=(0, 0, 0), sol=0., est=.55, sl=6.0)
def espacio(E, giro):
    E.pon_cielo(VACIO, 0., az=0., nub=0., esp=1., rs=.4); E.sol.data.color = (1., .93, .82); E.sol.data.energy = 3.4; [setattr(E.v['desp'].inputs[i], 'default_value', float(E.dsol[i])) for i in range(3)]; E.pla.rotation_euler = (0, 0, giro); E.nub.rotation_euler = (0, 0, giro * 1.0)
def p03_pre(E): una(E, 'planeta', d_planeta); E.ver('planeta')
CORTES3 = (.37, .55)                                             # "One half burns" y "The other half..."
def p03(E, t, d):
    """Tres cortes con la frase: el planeta entero, la cara quemada y la cara a oscuras."""
    espacio(E, 0.); f = t / d; u, v = CORTES3; n = (f >= u) + (f >= v); k = (f / u, (f - u) / (v - u), (f - v) / (1 - v))[n]; E.lnoche.energy = .75 if n < 2 else .22; E.brasas.hide_render = n < 2
    a, D, z, l = ((me(-1.66, -1.46, k), me(470, 425, k), 90, 50), (me(-.78, -.62, k), me(265, 235, k), me(60, 48, k), 44), (me(-2.50, -2.78, k), me(330, 372, k), me(75, 95, k), 46))[n]; E.camara((D * math.cos(a), D * math.sin(a), z), (0, 0, 0), l)
def p07(E, t, d): E.lnoche.energy = .75; E.brasas.hide_render = True; k = max(0., t - 1.15); espacio(E, -.17 * k * min(1., k / 1.4)); a = -1.42 + .02 * t; E.camara((400 * math.cos(a), 400 * math.sin(a), 90), (0, 0, -6), 50)


# ---------------- p04: vuelo sobre la franja viva ----------------
def d_rio(E):
    n = 700; x = np.linspace(-2400, 11000, n); y = 330 + 150 * np.sin(x / 520 + .6) + 85 * np.sin(x / 233 + 1.); w = 24 + 9 * np.sin(x / 311); dx, dy = np.gradient(x), np.gradient(y); l = np.hypot(dx, dy); nx, ny = -dy / l, dx / l; v = np.stack([np.c_[x + nx * w * q, y + ny * w * q, np.full(n, 1.35)] for q in (-1, 1)], 1).reshape(-1, 3); i = np.arange(n - 1) * 2; E.obj(E.malla('rio', v, [np.stack([i, i + 2, i + 3, i + 1], 1)], ['rio']), 'rio')
    r = np.random.default_rng(4); m = 9000; X = r.uniform(-300, 5200, m); Y = np.where(r.random(m) < .55, np.interp(X, x, y) + r.choice([-1, 1], m) * (34 + np.abs(r.normal(0, 60, m))), r.uniform(-900, 1500, m)); q = np.abs(Y - np.interp(X, x, y)) > 32; X, Y = X[q], Y[q]; E.reparte('bosque', [E.arbol(10 + i, 9., 420) for i in range(3)], np.c_[X, Y, zl(X, Y) - .2], r.uniform(.6, 1.5, len(X)), r.uniform(0, 6.28, len(X)), r)
    P = np.c_[r.normal(620, 230, 420), r.normal(130, 70, 420)]; E.m4 = Manada(E, P, vivos=0, lod=1)
def p04_pre(E): una(E, 'llano', d_llano); una(E, 'montes', d_montes); una(E, 'rio', d_rio); E.ver('llano', 'montes', 'rio')
def p04(E, t, d): E.pon_cielo(TARDE, 3.4, L=9500, Hz=420, tn=.002 * t); k = t / d; E.camara((me(120, 400, k), me(20, 70, k), me(44, 21, k)), (me(760, 1040, k), me(150, 170, k), me(4, 10, k)), 30, giro=me(.05, -.03, k))


# ---------------- p05: el abanico se abre ----------------
def p05_pre(E):
    una(E, 'llano', d_llano); una(E, 'montes', d_montes); una(E, 'pl1', plantas('p', 0, 0, 34, 5.5))
    def m(E): E.h5 = E.obj(E.W.malla(E.W.A.postura(), 0), 'madre'); E.c5 = E.obj(E.W.malla(E.W.A.postura(), 0), 'cria'); E.a5 = Aro(E, zl); f = [(0, 0), (3.2, 3.4)]; E.m5 = Manada(E, np.r_[[(-13, -9), (-17, 7), (-24, -3)], dispersa(60, -170, -20, -75, 60, 8.5, 5, f)], vivos=3)
    una(E, 'man5', m); E.ver('llano', 'montes', 'pl1', 'man5')
def p05(E, t, d):
    E.pon_cielo(TARDE, 5.0, L=1100, luz=1.1, tn=.3); ab = 1 - en(t, .5, 2.3); ab2 = 1 - en(t, 1.6, 3.2); A = E.W.A; E.W.mueve(E.h5.data, A.postura(cuello=me(.22, -.05, en(t, .4, 2.2)), giro=.12 * math.sin(t * .6), cabeza=.03, resp=t * 1.6, cola=.5 * math.sin(t)), 0, plie=.82 * ab, t=t, viento=.4 + ab * .6); E.h5.location = (0, 0, float(zl(0, 0)))
    E.W.mueve(E.c5.data, A.postura(cuello=.12 - .1 * en(t, 1.5, 3), giro=-.25 * math.sin(t * .8), resp=t * 2), 0, plie=.85 * ab2, t=t + 3, tam=.9); E.a5.pon(3.0, 3.3, 1.25 * en(t, .2, .7) + .01, t); E.moth = (E.c5, 5.2); E.c5.location = (3.0, 3.3, float(zl(3., 3.3))); E.c5.scale = (.52,) * 3; E.m5.quietos(t); k = t / d; E.camara((me(13.6, 12.6, k), me(-6.2, -5.0, k), me(1.6, 2.1, k) + Z0), (.6, .9, 3.05 + Z0), 38, foco=14, f=2.4)


# ---------------- p06: ni para comer, ni para dormir ----------------
def p06_pre(E):
    una(E, 'llano', d_llano); una(E, 'montes', d_montes); una(E, 'pl6', plantas('q', -6, 0, 34, 5.5, sem=9, flores=700, arb=25))
    def m(E): f = [(-2.5, 0), (-17.5, 4.), (9.5, 8.5), (-24, -1), (-6, 15)]; E.m6 = Manada(E, np.r_[f, dispersa(120, -160, 90, 14, 200, 8.5, 6, f)], vivos=6)
    una(E, 'man6', m); E.ver('llano', 'montes', 'pl6', 'man6')
def p06(E, t, d):
    E.pon_cielo(TARDE, 2.4, L=900, tn=.5); com = {0: 1.55, 3: 1.35}
    def x(i, t, k):
        if i in com: return dict(cuello=com[i] + .05 * math.sin(t * 2.2), cabeza=.25 + .1 * math.sin(t * 3.4), giro=.10 * math.sin(t * .9))
        if i == 2: return dict(cuello=.55, cabeza=.25, giro=0)
    E.m6.quietos(t, extra=x); k = t / d; E.camara((me(-18, -17, k), -11.5, 1.5 + Z0), (me(4, 5, k), .2, 3.3 + Z0), 35, foco=18, f=2.4)


# ---------------- p08: la sombra sube y nadie se mueve ----------------
def p08_pre(E):
    una(E, 'llano', d_llano); una(E, 'montes', d_montes); una(E, 'pl1', plantas('p', 0, 0, 34, 5.5))
    def m(E):
        f = [(0, 0), (-5.5, -7), (-7.5, 6.8), (-14.5, -1.5), (-15, -14), (-17.5, 12.5), (3.6, 3.6)]; E.m8 = Manada(E, np.r_[f, dispersa(150, -230, -18, -100, 100, 8.5, 8, f)], vivos=7); E.m8.t[6] = .5; E.m8.pon(6)
        o = E.obj(E.malla('tapa', np.array([[70, -4000, -60], [70, 4000, -60], [70, 4000, 16], [70, -4000, 16.]], float), [np.array([[0, 1, 2, 3]])], ['tallo']), 'tapa'); o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False; E.tapa = o
    una(E, 'man8', m); E.ver('llano', 'montes', 'pl1', 'man8')
def p08(E, t, d):
    fin = E.T[8][0] - (E.T[7][0] - .3) + .35; k = max(0, min(1, t / fin)); c = entre(TARDE, BAJO, su1(k)) if k < 1 else entre(BAJO, OCASO, .45 * en(t, fin, fin + .9)); h = me(1.0, 8.2, k ** .9); E.pon_cielo(c, 3.0, L=1000, rs=1.1, luz=1.35 * (1 - .92 * en(t, fin - .2, fin + .2))); e = math.radians(3.0); E.tapa.location.z = 70 * math.tan(e) + h - 16 - .8 + Z0
    E.m8.quietos(t, extra=lambda i, t, q: dict(giro=.9 * en(t, fin * .45, fin * .75) - .5 * en(t, fin * .9, fin + .5)) if i == 6 else None); E.m8.sigue(6, t); a = t / d; E.camara((me(14.8, 13.4, a), me(-1.6, -1.2, a), me(1.75, 1.95, a) + Z0), (-1, 1.5, 3.2 + Z0), 40, foco=14.5, f=2.4)


# ---------------- p09 y p10: corren detras del sol ----------------
N_F = 36
def correr(E, W):
    if not hasattr(E, 'ciclo'): E.ciclo = [W.malla(W.A.postura(CARRERA, k / N_F, cuello=.30), 1, plie=.80, t=k * .3, viento=1.) for k in range(N_F)]
    return E.ciclo
class Estampida:
    def __init__(s, E, P, sem=1, vel=None): r = np.random.default_rng(sem); s.E, s.P = E, np.asarray(P, float); n = len(P); C = correr(E, E.W); s.f = r.random(n); s.e = r.uniform(.84, 1.1, n); s.dv = r.normal(0, .35, n); s.o = [E.obj(C[0], 'c%d' % i) for i in range(n)]; s.g = r.normal(0, .02, n); s.pol = Polvo(E); s.v = velocidad(CARRERA)
    def x(s, i, t): return s.P[i, 0] + (s.v + s.dv[i]) * t
    def pon(s, t, dens=5, op=.5, tam=1.):
        E = s.E; f = E.sc.frame_current; T = CARRERA['T']
        for i, o in enumerate(s.o):
            vv = (s.v + s.dv[i]) / s.v; o.data = E.ciclo[int(((s.f[i] + t * vv / T / s.e[i]) % 1) * N_F)]; y = s.P[i, 1]; o.scale = (s.e[i],) * 3; o.rotation_euler = (0, 0, s.g[i]); o.animation_data_clear()
            for q in (-1, 0, 1): x = s.x(i, t + q / 24); o.location = (x, y, float(zl(x, y))); o.keyframe_insert('location', frame=f + q)
        paso = 1 / dens; p, ta, om, ks = [], [], [], []
        for i in range(len(s.o)):                                              # cada pisada levanta una nube que se queda atras
            lej = s.x(i, t) - E.cam.location.x; salto = 1 if lej < 110 else 2 if lej < 200 else 4
            for j in range(int(math.floor((t - 2.6) / paso)), int(math.floor(t / paso)) + 1):
                if (j + i) % salto: continue
                ed = t - j * paso - ((i * .618) % 1) * paso
                if not 0 < ed < 2.6: continue
                h = (math.sin(i * 127.1 + j * 311.7) * 43758.5453) % 1; h2 = (h * 97.3) % 1; x = s.x(i, t - ed) - .4 + h * 1.2; p.append((x, s.P[i, 1] + (h2 - .5) * 1.8, zl(x, s.P[i, 1]) + .25 + .75 * ed ** .7 + h * .3)); ta.append((.45 + 1.35 * ed ** .65) * (.8 + .5 * h2) * tam * salto ** .3); om.append(op * min(1, ed / .12) * (1 - ed / 2.6) ** 1.4); ks.append(h)
        s.pol.pon(np.array(p).reshape(-1, 3), np.array(ta), np.array(om), np.array(ks))
def mueve_cam(E, fn, t):
    """Camara con desenfoque de movimiento."""
    f = E.sc.frame_current; E.cam.animation_data_clear()
    for q in (-1, 0, 1):
        fn(t + q / 24)
        for c in ('location', 'rotation_quaternion'): E.cam.keyframe_insert(c, frame=f + q)
    E.sc.render.use_motion_blur = True; E.sc.render.motion_blur_shutter = .5; E.sc.frame_set(f)
def p09_pre(E):
    una(E, 'llano', d_llano); una(E, 'montes', d_montes); una(E, 'pl9', plantas('r', 40, -4, 52, 3.4, sem=12, flores=300, arb=50))
    def m(E): f = [(0, 0), (-7.5, 3.4), (5.5, 7.5), (-14, 9), (5.6, -2.4)]; E.e9 = Estampida(E, np.r_[f, dispersa(46, -55, 45, 11, 75, 7.5, 9, f)], 2); E.e9.e[4] = .5; E.e9.dv[4] = .1; E.a9 = Aro(E, zl)
    una(E, 'est9', m); E.ver('llano', 'montes', 'pl9', 'est9')
def p09(E, t, d):
    E.pon_cielo(BAJO, 1.2, L=700, luz=1.3, disco=7.); v = E.e9.v
    def c(t): E.camara((v * t - 9.5 + .5 * t, -14.5, 3.0 + .05 * math.sin(t * 9)), (v * t + 2.0 + .5 * t, 1.5, 2.75), 32, foco=16.5, f=4.)
    mueve_cam(E, c, t); E.e9.pon(t, 7, .42); E.moth = (E.e9.o[4], 4.6); E.a9.pon(E.e9.x(4, t), E.e9.P[4, 1], .95, t)
def p10_pre(E):
    una(E, 'llano', d_llano); una(E, 'montes', d_montes); una(E, 'pl10', plantas('t', 60, 0, 70, 2.2, sem=15, flores=200, arb=40))
    una(E, 'est10', lambda E: setattr(E, 'e10', Estampida(E, dispersa(340, -20, 520, -95, 95, 7.6, 10), 3))); E.ver('llano', 'montes', 'pl10', 'est10')
def p10(E, t, d):
    E.pon_cielo(BAJO, 1.5, L=850, luz=1.3, disco=7., tn=.8); v = E.e10.v
    def c(t): k = t / d; E.camara((v * t - 38, me(16, 9, k), me(8.5, 13, k)), (v * t + 90, 0, 2.), 38)
    mueve_cam(E, c, t); E.e10.pon(t, 4, .30, .95)


# ---------------- costa ----------------
def zc(x, y): return np.clip(-.055 * np.asarray(x, float), -9, 1.6) + .10 * np.sin(np.asarray(x) / 6.1 + np.asarray(y) / 15) * np.clip(-np.asarray(x, float) / 20, 0, 1) + np.clip((-np.asarray(x, float) - 60) / 60, 0, 1) * (zl(x, y) + .6)
class Mar:
    """Oleaje por suma de ondas (FFT) mas olas que rompen en la orilla."""
    def __init__(s, E, N=256, lado=90., viento=8.5, sem=4):
        r = np.random.default_rng(sem); k = np.fft.fftfreq(N, lado / N) * 2 * np.pi; s.kx, s.ky = np.meshgrid(k, k, indexing='ij'); q = np.hypot(s.kx, s.ky); q[0, 0] = 1e-6; Lv = viento ** 2 / 9.81; P = np.exp(-1 / (q * Lv) ** 2) / q ** 4 * ((s.kx * -.93 + s.ky * .36) / q) ** 2 * np.exp(-(q * .12) ** 2); P[0, 0] = 0; s.h0 = np.sqrt(P / 2) * (r.standard_normal((N, N)) + 1j * r.standard_normal((N, N))); s.w = np.sqrt(9.81 * q); s.q = q; s.N, s.lado = N, lado; h = np.fft.ifft2(s.h0).real; s.h0 *= .17 / h.std()
        x = np.r_[np.linspace(-26, 90, 125), np.geomspace(91., 9000, 90)]; y = np.r_[-np.geomspace(9000, 71., 60), np.linspace(-70, 70, 150), np.geomspace(71., 9000, 60)]; s.X, s.Y = np.meshgrid(x, y, indexing='ij'); m = len(y); a = np.arange(len(x) - 1)[:, None] * m + np.arange(m - 1)[None]
        s.m = E.malla('mar', np.stack([s.X, s.Y, 0 * s.X], -1).reshape(-1, 3), [np.stack([a, a + m, a + m + 1, a + 1], -1).reshape(-1, 4)], ['agua']); s.m.attributes.new('esp', 'FLOAT_VECTOR', 'POINT'); E.obj(s.m, 'mar')
    def pon(s, t):
        e = np.exp(1j * s.w * t); H = s.h0 * e + np.conj(np.roll(s.h0[::-1, ::-1], 1, (0, 1))) * np.conj(e); z = np.fft.ifft2(H).real; dx, dy = np.fft.ifft2(-1j * s.kx / s.q * H).real, np.fft.ifft2(-1j * s.ky / s.q * H).real; N = s.N; u, v = (s.X / s.lado * N) % N, (s.Y / s.lado * N) % N; i, j = u.astype(int) % N, v.astype(int) % N; p, q = u - np.floor(u), v - np.floor(v); i1, j1 = (i + 1) % N, (j + 1) % N; b = lambda A: A[i, j] * (1 - p) * (1 - q) + A[i1, j] * p * (1 - q) + A[i, j1] * (1 - p) * q + A[i1, j1] * p * q
        le = np.clip((s.X - 2) / 45, .04, 1); D = np.hypot(s.X, s.Y); le = le * np.clip(1.6 - D / 2500, .15, 1); Z = b(z) * le; X = s.X - 1.1 * b(dx) * le; Y = s.Y - 1.1 * b(dy) * le; esp = np.zeros_like(Z)
        for n in range(3):                                                     # olas que llegan a la arena
            f = (t / 7.5 + n / 3 + .06 * np.sin(s.Y / 23 + n * 2)) % 1; c = 34 * (1 - f) ** 1.25 - 9 * f ** 3 + 1.2 * np.sin(s.Y / 9 + n) + .5 * np.sin(s.Y / 3.1 + 2 * n); al = .55 * np.sin(np.pi * min(1, 1)) + .55 * np.clip(np.sin(np.pi * np.clip(f * 1.15, 0, 1)), 0, 1); g = s.X - c; Z += al * np.where(g < 0, np.exp(-(g / .8) ** 2), np.exp(-(g / 3.2) ** 2)) * np.clip((s.X + 12) / 14, .12, 1); ro = np.clip((f - .42) / .15, 0, 1) * np.clip((1 - f) / .12, 0, 1); esp = np.maximum(esp, ro * np.where(g < 0, np.exp(-(g / .7) ** 2), np.exp(-g / 4.5)))
        Z = np.maximum(Z + .02, np.where(s.X < 1, zc(s.X, s.Y) - .06, -99)) if False else Z + .02; s.m.vertices.foreach_set('co', np.stack([X, Y, Z], -1).astype(np.float32).ravel()); s.m.attributes['esp'].data.foreach_set('vector', np.stack([esp] * 3, -1).astype(np.float32).ravel()); s.m.update()
def d_costa(E):
    x = np.unique(np.r_[np.linspace(-130, 40, 150), np.geomspace(40.5, 400, 20), -np.geomspace(131, 2500, 40)]); y = np.unique(np.r_[np.linspace(-110, 110, 170), np.geomspace(111, 5000, 40), -np.geomspace(111, 5000, 40)]); X, Y = np.meshgrid(x, y, indexing='ij'); m = len(y); a = np.arange(len(x) - 1)[:, None] * m + np.arange(m - 1)[None]; E.obj(E.facetas('playa', np.stack([X, Y, zc(X, Y) + R.normal(0, .02, X.shape)], -1).reshape(-1, 3), np.stack([a, a + m, a + m + 1, a + 1], -1).reshape(-1, 4), ['arena']), 'playa'); E.mar = Mar(E)
    r = np.random.default_rng(3); n = 9000; P = np.c_[-r.uniform(48, 190, n), r.uniform(-120, 120, n)]; E.reparte('dun', [E.mata(40, .8, .4, 30 + i) for i in range(3)], np.c_[P, zc(P[:, 0], P[:, 1]) - .02], r.uniform(.5, 1.1, n), r.uniform(0, 6.28, n), r)
FILA = [(-11.5, -5.2), (-10, 8.2), (-7.5, -12.5), (-13.5, 14.5), (-15.5, -19), (-8.5, 22), (-9.2, -1.2)]
def m_costa(E):
    P = dispersa(75, -46, -6, -95, 95, 7.4, 12, FILA); P = np.r_[FILA, [(-5.5, -10.5), (-4.6, 4.6), (-6.4, 13.2), (-5.2, -17), (-4.8, 18.5)], P[~((P[:, 0] < -15) & (np.abs(P[:, 1]) < 15))]]; E.mc = Manada(E, P, vivos=7, z=zc, tam=(.88, 1.1), plie=.55); E.mc.t[6] = .5; E.mc.pon(6)
def p11_pre(E): una(E, 'costa', d_costa); una(E, 'mcosta', m_costa); E.ver('costa', 'mcosta')
def p11(E, t, d):
    fin = E.T[12][0] - .35 - (E.T[11][0] - .3); k = min(1, t / (fin - .9)); c = entre(BAJO, OCASO, su1(max(0, k * 1.5 - .5))); e = me(1.5, -1.9, k); E.pon_cielo(c, e, L=2600, disco=7., rs=1.9, luz=(1 - su1(k)) * .9); E.mar.pon(t + 10); E.mc.quietos(t, plie=lambda i, t: .25 + .5 * en(t, fin * .55 + .15 * (i % 4), fin * .8 + .15 * (i % 4))); E.mc.sigue(6, t)
    a = t / d; E.camara((me(-31, -29.5, a), me(3.2, 2.6, a), me(3.4, 3.7, a)), (10, 1.6, 3.6), 36, foco=19, f=2.8)


# ---------------- los que vienen de la oscuridad ----------------
class Faroles:
    def __init__(s, E, P, sem=1, vivos=5, luces=12, z=zc, lod=1, sentido=0.):
        s.E, s.P, s.z, s.lod, s.v, s.g = E, np.asarray(P, float), z, lod, min(vivos, len(P)), sentido; r = np.random.default_rng(sem); n = len(P); W = E.Q; s.f = r.random(n); s.e = r.uniform(.85, 1.1, n); s.o, s.l = [], []; NF = 24
        if not hasattr(E, 'cic2'): E.cic2 = [W.malla(W.A.postura(PASO, k / NF, cuello=.05), 1, t=k * .2) for k in range(NF)]
        for i in range(n): s.o.append(E.obj(W.malla(W.A.postura(), lod) if i < s.v else E.cic2[0], 'f%d' % i))
        for i in range(min(luces, n)): l = bpy.data.lights.new('l', 'POINT'); l.color = (1., .50, .17); l.shadow_soft_size = .55; s.l.append(E.obj(l, 'l%d' % i))
    def pon(s, t, fuerza=900., brillo=5., vel=None, enc=None):
        E = s.E; W = E.Q; v = velocidad(PASO); E.v['farol'].default_value = brillo
        for i, o in enumerate(s.o):
            e = s.e[i]; di = np.array([math.cos(s.g), math.sin(s.g)]); q = s.P[i] + di * (vel(t) if vel else v * t) * e; z = float(s.z(*q)); fa = (s.f[i] + (vel(t) if vel else v * t) / v / PASO['T']) % 1; b = enc(i, t) if enc else 1.; o.location = (*q, z); o.rotation_euler = (0, 0, s.g); o.scale = (e, e, e); luz = None
            if i < s.v: a = s.f[i] * 6.28; W.mueve(o.data, W.A.postura(PASO, fa, cuello=.05 + .06 * math.sin(t * .7 + a), giro=.15 * math.sin(t * .5 + a), resp=t), s.lod, t=t + a); luz = W.luz
            else: o.data = E.cic2[int(fa * 24)]; luz = np.array([.05, 0, 3.9])
            if i < len(s.l): c, n = math.cos(s.g), math.sin(s.g); s.l[i].location = (q[0] + (luz[0] * c - luz[1] * n) * e, q[1] + (luz[0] * n + luz[1] * c) * e, z + luz[2] * e); s.l[i].data.energy = fuerza * b; s.l[i].hide_render = b < .01
def sinluz(E, n): E.ver(*n)
def p12_pre(E):
    una(E, 'llano', d_llano); una(E, 'pl1', plantas('p', 0, 0, 34, 5.5))
    def m(E): r = np.random.default_rng(6); P = np.r_[[(62, 3.)], dispersa(170, 74, 420, -130, 130, 9, 14)]; P = P[np.argsort(P[:, 0])]; E.f12 = Faroles(E, P, 2, vivos=2, luces=16, z=zl, sentido=math.pi)
    una(E, 'far12', m); E.ver('llano', 'pl1', 'far12')
def p12(E, t, d):
    E.pon_cielo(NOCHE, -8, L=170, Hz=60, nub=.0); n = len(E.f12.o); en_ = lambda i: 1.
    for i, o in enumerate(E.f12.o): o.hide_render = i > 0 and t < .75 + 2.1 * (i / n) ** .55
    E.f12.pon(t, 1500., 2.4); [setattr(l, 'hide_render', E.f12.o[i].hide_render) for i, l in enumerate(E.f12.l)]; k = t / d; E.camara((me(0, 3.0, k), 0, 1.75), (60, me(4.2, 3.0, k), 6.6), 74, foco=55, f=2.8)
def p13_pre(E):
    una(E, 'llano', d_llano); una(E, 'pl1', plantas('p', 0, 0, 34, 5.5))
    def m(E): E.f13 = Faroles(E, np.r_[[(-3.6, 0), (-13, 4.6), (-20, -5)], dispersa(40, -140, -28, -10, 90, 9, 15)], 3, vivos=3, luces=10, z=zl, lod=0)
    una(E, 'far13', m); E.ver('llano', 'pl1', 'far13')
def p13(E, t, d): E.pon_cielo(NOCHE, -8, L=150, Hz=60, nub=.0); E.f13.pon(t, 520., 1.7); k = t / d; E.camara((me(6.2, 6.6, k), me(-7.6, -7.0, k), me(2.1, 2.2, k)), (me(-.4, 1.7, k), .3, me(2.45, 2.6, k)), 36, foco=8.6, f=1.8)
def p14(E, t, d): E.pon_cielo(NOCHE, -8, L=150, Hz=60, nub=.0); E.f13.pon(t + 2.6, 420., 1.5); v = velocidad(PASO) * E.f13.e[0]; x = -3.6 + v * (t + 2.6); k = su1(t / d); E.camara((x + me(3.9, 2.6, k), me(-5.0, -4.6, k), me(3.0, 4.3, k)), (x + me(2.0, .2, k), 0, me(3.0, 4.45, k)), 40, foco=me(5.2, 5.0, k), f=1.6)


# ---------------- p15 y p16: se dan la vuelta ----------------
def m_vuelta(E):
    una(E, 'costa', d_costa); una(E, 'mcosta', m_costa)
    def m(E): E.f16 = Faroles(E, np.r_[[(-52, 3), (-58, -13), (-60, 17), (-68, -30), (-66, 34), (-73, 4)], dispersa(130, -300, -72, -120, 120, 8.5, 16)], 4, vivos=6, luces=22, z=zc)
    una(E, 'far16', m)
    def x(E): r = np.random.default_rng(21); P = dispersa(17, -27, -14.5, -30, 30, 6.8, 22, FILA); E.mx = Manada(E, P, vivos=5, z=zc, tam=(.88, 1.1), plie=.75); E.mx.quietos(0, plie=.75)
    una(E, 'mextra', x); E.ver('costa', 'mcosta', 'mextra', 'far16')
def p15(E, t, d):
    E.pon_cielo(NOCHE, -8, L=260, Hz=70, nub=.0); E.mar.pon(t + 30); E.f16.pon(t, 6200., 1.7, vel=lambda q: velocidad(PASO) * (8 + q)); E.mx.quietos(t, plie=.75); E.mc.quietos(t, plie=.75, extra=lambda i, t, k: dict(giro=2.0 * en(t, d * .52, d * .85), cuello=-.05) if i == 6 else None); E.mc.sigue(6, t)
    k = t / d; E.camara((me(-1.9, -2.7, k), me(1.6, 1.2, k), me(1.25, 1.4, k)), (-9.4, -.9, me(2.25, 2.35, k)), 40, foco=me(7.9, 7.1, k), f=2.)
def p16(E, t, d):
    E.pon_cielo(NOCHE, -8, L=300, Hz=70, nub=.0); E.mar.pon(t + 40); v = velocidad(PASO); E.f16.pon(t, 6200., 1.7, vel=lambda q: v * (13.5 + q * .7)); A = E.W.A
    if not hasattr(E, 'vuel'):
        r = np.random.default_rng(8); NG = 30; E.vuel = [E.W.malla(A.postura(PASO, k / 10. % 1, mezcla=.75 * math.sin(math.pi * min(1, k / 20.)), giro=1.1 * math.sin(math.pi * min(1, k / 20.))), 1, plie=.75 * (1 - su1((k - 14) / 15.)), t=k * .2) for k in range(NG)]
        for M in (E.mc, E.mx): M.gi = r.uniform(.5, 1.9, len(M.o)); M.sg = np.where(r.random(len(M.o)) < .5, 1, -1)
        E.mc.gi[6] = 0.
    for M in (E.mc, E.mx):
        for i in range(len(M.o)):
            a, b = M.gi[i], M.gi[i] + 2.1; s_ = M.sg[i]; M.pon(i, g=M.g[i] + s_ * math.pi * en(t, a, b))
            if i < M.v: x = t - a; mz = math.sin(math.pi * max(0, min(1, x / 2.1))); c = .1 * math.sin(t * .5 + i); E.W.mueve(M.o[i].data, A.postura(PASO, (x / 1.5) % 1, mezcla=.8 * mz, giro=s_ * (1.3 * mz) + c, cuello=c, resp=t + i), M.lod, plie=.75 * (1 - en(t, b - .5, b + 1.5)), t=t + i, viento=.5)
            else: M.o[i].data = E.vuel[int(29 * max(0, min(1, (t - a) / 3.6)))]
    E.mc.sigue(6, t); k = su1(t / d); E.camara((me(-1., 4.5, k), me(.5, 0, k), me(2.2, 5.4, k)), (-40, 0, me(3.4, 3.6, k)), me(32, 30, k), foco=me(12, 20, k), f=2.8)


PLANOS = {'p01': (p01_pre, p01), 'p02': (p02_pre, p02), 'p03': (p03_pre, p03), 'p04': (p04_pre, p04), 'p05': (p05_pre, p05), 'p06': (p06_pre, p06), 'p07': (p03_pre, p07), 'p08': (p08_pre, p08), 'p09': (p09_pre, p09), 'p10': (p10_pre, p10), 'p11': (p11_pre, p11), 'p12': (p12_pre, p12), 'p13': (p13_pre, p13), 'p14': (p13_pre, p14), 'p15': (m_vuelta, p15), 'p16': (m_vuelta, p16)}
