# Escenario y personajes del caso del aldeano: la calle, los tres sospechosos, el detective, el cerdo, la casa sin cama y la explosion.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); sys.path += [os.path.join(A_, '..', 'historia-golem'), os.path.join(A_, '..', 'historia-esqueleto')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx
from mc import vacio, lin, material, Mundo
from comun import *
from aldea import aldea, FAROLAS
from pozo import Esqueleto

LETRAS = None
def letras(nombre, texto, px, rgb, padre):
    """Texto con la letra del juego hecho de pixeles, centrado, mirando a +x."""
    global LETRAS
    if LETRAS is None: LETRAS = mc.pixeles('font/ascii')[..., 3] > 100
    C, x = [], 0
    for c in texto:
        k = ord(c); g = LETRAS[k // 16 * 8:k // 16 * 8 + 8, k % 16 * 8:k % 16 * 8 + 8]; w = 3 if c == ' ' else np.where(g.any(0))[0][-1] + 1; C += [(x + i, j) for j in range(8) for i in range(w) if g[j, i]]; x += w + 1
    V, F = [], []
    for i, j in C: k = len(V); a, b = (i - x / 2) * px, (4 - j) * px; V += [(0, a, b), (0, a, b - px), (0, a + px, b - px), (0, a + px, b)]; F.append((k, k + 1, k + 2, k + 3))
    me = bpy.data.meshes.new(nombre); me.from_pydata(V, [], F); me.materials.append(mc.liso(nombre, rgb, .9)); o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); o.parent = padre; return o


def zona(x, y, z):
    """Que explosion se lleva cada bloque: 0 el camino, 1 las casas de al lado, 2 el resto; None se queda."""
    x += .5; y += .5; r0, r1, r2 = math.hypot(x, y), math.hypot(x + .5, y * .62), math.hypot((x + 9) * .52, y * .72); n = .6 * math.sin(x * 1.7 + y) + .5 * math.sin(y * 2.3 - x)
    if x > 9.5: return None
    if z < 0: h = max(4.6 - r0 * .95, 3.6 - r1 * .52, 3.2 - r2 * .30) + n * .5; return None if -z > h else 0 if r0 < 4.4 else 1 if r1 < 7.6 else 2
    return 0 if r0 < 3.2 else 1 if r1 < 8.2 else 2 if r2 < 13.6 else None


class Caso(Escenario):
    def construye(E):
        M = aldea(sin=('_bed',)); E.M = M
        for y in (6, 7): M.pon(-2, y, -1, 'pale_oak_planks')                 # el hueco de la cama, mas claro
        M.pon(-1, 4, 0, 'oak_door', facing='south', half='lower', hinge='left', open='true', powered='false'); M.pon(-1, 4, 1, 'oak_door', facing='south', half='upper', hinge='left', open='true', powered='false'); M.quita(0, 7, 0)
        E.mundo = M.malla('mundo'); E.grupos['mundo'] = E.mundo
        E.puntos += [luz('punto%d' % k, 'POINT', 0, (1, 1, 1), .12) for k in range(4, 8)]
        # el cartel de la casa
        E.cartel = vacio('cartel', None, (-1.48, 7.92, 1.12)); E.cartel.rotation_euler.z = -math.pi / 2; E.cartel.scale = (1.25,) * 3; a, b = mc.caja_mob(0, 0, -12, -6, -1, 24, 12, 2, 64, 32); o = mc.objeto('cartelm', a * .6, b, [0] * 6, [material('entity/signs/oak')], E.cartel)
        for q, z in (("GARY'S", .11), ('BED', -.06)): letras('l' + q[:3], q, .0165, (30, 20, 12), E.cartel).location = (.042, 0, z)
        E.grupos['cartel'] = E.cartel
        # gente
        E.s = bichos.tenir(Esqueleto()); E.c = bichos.tenir(bichos.Creeper()); E.z = bichos.tenir(bichos.Humano('zombi', 'entity/zombie/zombie')); E.g = seres.Aldeano('gary'); E.h = seres.Aldeano('hrm', 'librarian'); E.p = bichos.tenir(bichos.Cerdo())
        E.v = bichos.tenir(seres.Aldeano('vecino', 'farmer')); E.w = seres.Aldeano('verde', 'farmer', zombi=True); E.gente = dict(s=E.s, c=E.c, z=E.z, g=E.g, h=E.h, p=E.p, v=E.v, w=E.w)
        V, U = [], []                                                          # el catalejo del juego: en la mano y en el ojo; su largo mira a +X
        for P, uv, *_ in mc.caras('item/spyglass_in_hand'): P = (P - .5) * .95; V.append(np.stack([P[:, 1], P[:, 0], P[:, 2]], 1)); U.append(uv)
        E.cata, E.cato = [mc.objeto('cata%d' % k, np.concatenate(V), np.concatenate(U), [0] * len(V), [material('item/spyglass_model', rug=.4, espec=.5)], pa) for k, pa in enumerate((E.h.manoD, E.h.j['cab']))]; E.cata.rotation_euler.y = math.pi / 2; E.cato.location = (.50, -2 * Q, 3.4 * Q)
        E.chuleta = vacio('chuleta'); item('chuletam', 'item/porkchop', E.chuleta, .55, (8, 8), 0, .15); E.grupos['chuleta'] = E.chuleta
        # la explosion: el suelo que queda debajo y los tres trozos que se van
        H = Mundo(); T = [Mundo() for _ in range(3)]; B = dict(M.b); r = random.Random(3)
        for x in range(-30, 12):
            for y in range(-21, 21):
                for z in range(-9, -1): B[(x, y, z)] = ('dirt' if z > -4 else 'stone' if r.random() < .8 else 'andesite', {})
        for p, v in B.items():
            k = zona(*p); (H if k is None else T[k]).b[p] = v
        for (x, y, z), v in list(H.b.items()):                                 # fuego y tierra quemada en el fondo del crater
            if zona(x, y, z + 1) is not None and z < 0:
                if v[0] == 'dirt' and r.random() < .35: H.b[(x, y, z)] = ('coarse_dirt', {})
        E.hoyo = H.malla('hoyo'); E.grupos['hoyo'] = E.hoyo; E.trozo = [T[k].malla('trozo%d' % k, vecinos={**H.b, **{p: v for j in range(3) if j != k for p, v in T[j].b.items()}}) for k in range(3)]
        for k in range(3): E.grupos['trozo%d' % k] = E.trozo[k]
        E.puerta = vacio('puerta'); p = dict(facing='west', hinge='left', open='false', powered='false'); bloque('puertam', {(-1, 0, 0): ('oak_door', dict(half='lower', **p)), (-1, 0, 1): ('oak_door', dict(half='upper', **p))}, E.puerta, (0, -.5, 0)); E.grupos['puerta'] = E.puerta
        g = np.random.default_rng(5); E.saltan = []; E.nube = []; E.bola = []
        for k, (c, rad_, tipos, n) in enumerate((((0, 0, 0), 2.6, ['dirt_path', 'dirt', 'dirt', 'cobblestone'], 150), ((-1, 0, 1.6), 7.5, ['cobblestone', 'oak_planks', 'oak_log', 'oak_planks', 'dirt'], 260), ((-10, 0, 2), 11., ['cobblestone', 'oak_planks', 'oak_log', 'dirt', 'oak_leaves'], 320))):
            an = g.uniform(0, 2 * math.pi, n); ra = rad_ * np.sqrt(g.uniform(.03, 1, n)); P = np.stack([c[0] + ra * np.cos(an), c[1] + ra * np.sin(an), g.uniform(0, 1. + 2.6 * (k > 0), n)], 1); f = 5.5 + 1.5 * k; V = np.stack([np.minimum(np.cos(an) * g.uniform(1, f, n), 4 - k), np.sin(an) * g.uniform(1, f, n), g.uniform(3, 10, n)], 1)
            E.saltan.append(fx.Estallido('salta%d' % k, [tipos[i % len(tipos)] for i in range(n)], P, V, g.choice((.9, .5, .3), n, p=(.35, .35, .3)), 5 + k, 16., suelo=-1.6, giro=6.)); m = 46 + 14 * k; an = g.uniform(0, 2 * math.pi, m); ra = rad_ * np.sqrt(g.uniform(0, 1, m)); P = np.stack([c[0] + ra * np.cos(an), c[1] + ra * np.sin(an), g.uniform(-.5, 1.5 + k, m)], 1)
            E.nube.append(fx.Polvo('nube%d' % k, m, P, np.stack([np.cos(an) * g.uniform(.5, 5, m), np.sin(an) * g.uniform(.5, 5, m), g.uniform(1, 7, m)], 1), 3.2 + k, 1.7, (176, 164, 154), 7 + k, .7, .10, None, .9))
            m = 9 + 7 * k; an = g.uniform(0, 2 * math.pi, m); ra = rad_ * .75 * np.sqrt(g.uniform(0, 1, m)); E.bola.append(fx.Polvo('bola%d' % k, m, np.stack([c[0] + ra * np.cos(an), c[1] + ra * np.sin(an), g.uniform(.3, 2 + k, m)], 1), np.zeros((m, 3)), 4.4 + k, .55, (255, 214, 160), 9 + k, 1., 5., ['explosion_%d' % q for q in range(16)], 0))
        n = 26; E.puf = [fx.Polvo('puf%d' % k, n, np.stack([g.normal(0, .30, n), g.normal(0, .25, n), g.uniform(.05, .7, n)], 1), g.normal(0, 1.1, (n, 3)) + (0, 0, .5), .36, .62, (250, 250, 250), 12 + k, 1., .5, ['generic_%d' % q for q in range(7, -1, -1)], .5) for k in range(2)]
        E.cura = fx.Polvo('cura', 60, np.stack([g.normal(0, .3, 60), g.normal(0, .3, 60), g.uniform(0, 1.8, 60)], 1), np.stack([g.normal(0, .5, 60), g.normal(0, .5, 60), g.uniform(.4, 1.6, 60)], 1), .20, 1.1, (110, 220, 60), 15, 1., 1.2, ['effect_%d' % q for q in range(8)], .6)
        E.sueltos = [q.c for q in E.saltan] + [q.s for q in E.nube + E.bola + E.puf + [E.cura]]

    def calle(E, amb='noche', gente=(), ver=()): E.base(amb, ('mundo', 'estrellas', 'luna', 'nubes') + tuple(ver), gente); [tinte(s) for s in (E.s, E.c, E.z, E.p, E.v)]; E.relampago = 0.
    def rayo(E, k):
        """Relampago: k de 0 a 1."""
        E.sol.data.energy = 3.2 + 9 * k; E.fondo.inputs[1].default_value = 1.5 + 5 * k
    def tumbado(E, x, y, giro, t=0., res=1., parp=1.):
        """Gary boca arriba en el camino; res: cuanto se nota que respira."""
        g = E.g; g.raiz.location = (x, y, .19); g.raiz.rotation_euler = (0, -math.pi / 2, math.radians(giro)); b = .5 + .5 * math.sin(t * 2.6); g.pose(braI=(18 + 3 * res * b, 5), braD=(18 + 3 * res * b, 5), antI=(30, 0), antD=(30, 0)); g.j['tor'].scale = (1 + .05 * res * b, 1, 1); g.cara(parp=parp)
    def cuerpo(E, l, z=.25):
        """Punto del cuerpo tumbado a l bloques de los pies (la cara esta hacia 1.95)."""
        g = E.g.raiz; a = g.rotation_euler.z; return Vector((g.location.x - l * math.cos(a), g.location.y - l * math.sin(a), z))
    def farolas(E, t, k=1.):
        for l, (x, y) in zip(E.puntos, FAROLAS): bombilla(l, (x + .5, y + .5, 3.35), 95 * k * llama(t, x))
    def filas(E, y=1.12):
        E.s.en(0, -y, 0, 0); E.c.en(-.1, 0, 0, 0); E.z.en(0, y, 0, 0); E.s.lleva('arco')
tinte = bichos.tinte
