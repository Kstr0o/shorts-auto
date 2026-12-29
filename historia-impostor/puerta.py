# Escenario y personajes del saqueador disfrazado: la aldea con su valla y su puerta, la campana, los cinco aldeanos, los cinco saqueadores, el zombi y el golem.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); sys.path += [os.path.join(A_, '..', 'historia-golem')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx
from mc import vacio, material
from comun import *
from aldea import aldea, farola, FAROLAS

X = 18                                                          # la valla cruza la calle aqui; el bosque queda en +x
YS = (1.72, .86, 0, -.86, -1.72)                                # del 1 al 5, de izquierda a derecha segun los ve quien guarda la puerta
OFICIOS = ('farmer', 'butcher', 'weaponsmith', 'fletcher', 'cleric')


def solo_sombra(o):
    """No se ve, pero hace sombra."""
    o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
def contorno(s, g=.03):
    """El contorno blanco de los que brillan: cada pieza, un poco mas gorda y vista del reves."""
    m = bpy.data.materials.new('contorno'); m.use_nodes = True; n = mc.N(m.node_tree); e = n('ShaderNodeEmission', {'Color': (1, 1, 1, 1), 'Strength': 1.6}); x = n('ShaderNodeMixShader', {0: n('ShaderNodeNewGeometry').outputs['Backfacing'], 1: e.outputs[0], 2: n('ShaderNodeBsdfTransparent').outputs[0]}); n('ShaderNodeOutputMaterial', {0: x.outputs[0]}); s.borde = []
    for o in [q for q in s.raiz.children_recursive if q.type == 'MESH' and q.name.split('.')[0] not in ('secreto', 'panm', 'ballesta') and len(q.data.vertices) >= 24 and len(q.data.vertices) % 24 == 0]:
        V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 24, 3); c = (V.max(1, keepdims=True) + V.min(1, keepdims=True)) / 2; V = (V + np.sign(V - c) * g).reshape(-1, 4, 3)[:, ::-1].reshape(-1, 3)
        b = mc.objeto('borde', V, np.zeros((len(V), 2)), [0] * (len(V) // 4), [m], o); b.visible_shadow = b.visible_diffuse = False; s.borde.append(b)
def brillan(s, si):
    for b in s.borde: b.hide_render = not si


class Impostor(Escenario):
    def construye(E):
        M = aldea(); r = random.Random(4); M.quita(-1, 4, 0); M.quita(-1, 4, 1); E.gate = []
        for y in range(-17, 18):
            for z in (0, 1): M.quita(X, y, z)
            if y not in (-1, 0): M.pon(X, y, 0, 'oak_fence', **valla(north='true', south='true'))
        for y in (-3, 2): farola(M, X, y); M.pon(X, y, 0, 'oak_fence', **valla(north='true', south='true'))
        for k, y in enumerate((0, -1)): E.gate.append([bloque('verja%d%s' % (k, o), {(X, y, 0): ('oak_fence_gate', dict(facing='west', in_wall='false', open=o, powered='false'))}) for o in ('false', 'true')])
        E.mundo = M.malla('mundo'); E.grupos['mundo'] = E.mundo; E.puntos += [luz('punto%d' % k, 'POINT', 0, (1, 1, 1), .12) for k in range(4, 10)]
        E.port = [bloque('port' + o, {(-1, 4, z): ('oak_door', dict(facing='north', half=h, hinge='right', open=o, powered='false')) for z, h in enumerate(('lower', 'upper'))}) for o in ('false', 'true')]
        for n, o in (('verja', E.gate[0] + E.gate[1]), ('port', E.port)):
            for k, q in enumerate(o): E.grupos['%s%d' % (n, k)] = q
        E.camp = bloque('camp', {(0, 0, 0): ('bell', dict(attachment='floor', facing='east', powered='false'))}, None, (6, -.5, 0)); E.grupos['camp'] = E.camp; E.badajo = [o for o in E.camp.children_recursive if o.name.startswith('campana') and o.type == 'EMPTY'][0]
        # gente: cinco aldeanos con una ballesta que solo se ve en su sombra, y los cinco saqueadores que hay debajo
        E.a = [seres.Aldeano('ald%d' % k, o) for k, o in enumerate(OFICIOS)]; E.q = [bichos.Humano('saq%d' % k, 'entity/illager/pillager', illager=True) for k in range(5)]; E.z = bichos.tenir(bichos.Humano('zombi', 'entity/zombie/zombie')); E.r = seres.Golem(); E.v = seres.Aldeano('vecino', 'shepherd'); E.pan = []; E.secreto = []
        for s in E.a:
            b = item('secreto', 'item/crossbow_standby', s.raiz, 1.05, (8, 8), 45); b.location = (0, 0, 2.60); b.rotation_euler = (math.pi, 0, math.pi / 2); solo_sombra(b); E.secreto.append(b); p = item('panm', 'item/bread', s.manoD, .62, (8, 8), 0, .1); p.rotation_euler = (0, -math.pi / 2, 0); p.location = (.12, 0, .02); E.pan.append(p); contorno(s)
        # el arranque: el tercero, de espaldas, con la mano gris y la ballesta escondida detras
        s = E.a[2]; E.oculta = [seres.pieza('guante', [(40, 46, -2, -4, -2, 4, 12, 4, {'corte': (4, 12), 'inf': .12})], [mc.material('entity/illager/pillager', nombre='guante', px=mc.pixeles('entity/illager/pillager').copy(), rug=.85)], (0, 0, 0), s.j['antD'])]
        b = item('oculta', 'item/crossbow_arrow', s.manoD, 1.0, (8, 8), 45); b.rotation_euler = (0, 0, math.pi / 2); b.location = (-.10, 0, -.16); E.oculta.append(b)
        E.arma = []
        for s in E.q: b = item('ballesta', 'item/crossbow_arrow', s.manoD, .95, (8, 8), 45); b.rotation_euler = (0, 0, math.radians(68)); b.location = (.06, .02, -.12); E.arma.append(b); contorno(s)
        E.gente = dict(z=E.z, r=E.r, v=E.v, **{'a%d' % k: s for k, s in enumerate(E.a)}, **{'q%d' % k: s for k, s in enumerate(E.q)})
        # la luz de las caras no toca el suelo: asi se leen las sombras
        c = bpy.data.collections.new('caras'); [c.objects.link(o) for s in E.gente.values() for o in s.raiz.children_recursive if o.type == 'MESH']; [c.objects.link(o) for k in E.gate for v in k for o in [v] + list(v.children_recursive) if o.type == 'MESH']; E.k1.light_linking.receiver_collection = c
        E.pant = vacio('pant'); item('pantm', 'item/bread', E.pant, .62, (8, 8), 0, .2); E.grupos['pant'] = E.pant
        E.num = []                                                             # los nombres del juego: del 1 al 5
        for k in range(5):
            v = vacio('num%d' % k); f = bpy.data.meshes.new('fondo'); f.from_pydata([(-.01, -.17, -.02), (-.01, .17, -.02), (-.01, .17, .36), (-.01, -.17, .36)], [], [(0, 1, 2, 3)]); f.materials.append(mc.liso('fondo', (0, 0, 0), 1., 0., .35, False)); o = bpy.data.objects.new('fondo', f); bpy.context.scene.collection.objects.link(o); o.parent = v; o.visible_shadow = False
            l = letras('cifra%d' % k, str(k + 1), .042, (255, 255, 255), v, 1.6); l.location = (0, .02, .155); l.visible_shadow = False; E.num.append(v); E.grupos['num%d' % k] = v
        # el fuego de los tejados: solo en la vision del segundo plano
        E.llama = Anim('block/fire_0', .05, 1.3); V, U = [], []; alto = {}
        for (x, y, z), (b, _) in M.b.items():
            if -26 < x < 14 and 2 < abs(y + .5) < 12 and any(s in b for s in ('oak', 'cobble')) and 'fence' not in b: alto[(x, y)] = max(alto.get((x, y), -9), z)
        for (x, y), z in alto.items():
            if z < 2 or r.random() > .42: continue
            e = r.uniform(.8, 1.7)
            for a in range(4): g = a * math.pi / 2; c, s = math.cos(g), math.sin(g); V += [(x + .5 + .3 * c - w * s, y + .5 + .3 * s + w * c, z + 1 + h * e) for w, h in ((-.5, 1.45), (-.5, 0), (.5, 0), (.5, 1.45))]; U += [(0, 0), (0, 1), (1, 1), (1, 0)]
        E.fuego = mc.objeto('fuego', np.array(V, float), np.array(U, float), [0] * (len(V) // 4), [E.llama.m]); E.fuego.visible_shadow = False; E.grupos['fuego'] = E.fuego
        g = np.random.default_rng(5); u = lambda n, lo, hi: g.uniform(lo, hi, (n, len(lo))); E.brasas = fx.Sprites('brasas', ['flame'], 90, (255, 210, 150), 3.5); E.bP = u(90, (-14, -3.5, 0), (4, 3.5, 7)); E.bV = g.uniform(.8, 2.4, 90)
        E.humo = fx.Polvo('humo', 60, u(60, (-20, -9, 3), (6, 9, 7)), u(60, (-.3, -.3, 1), (.3, .3, 3)), 4.5, 5., (120, 90, 80), alfa=.5, emis=.03)
        E.migas = [fx.Polvo('migas%d' % k, 16, g.normal(0, .05, (16, 3)), g.normal(0, .7, (16, 3)) + (0, 0, .4), .07, .5, (222, 170, 90), 5 + k, 1., .3, ['generic_0'], -1.8) for k in range(5)]
        E.puf = [fx.Polvo('puf%d' % k, 30, np.stack([g.normal(0, .28, 30), g.normal(0, .28, 30), g.uniform(.1, 2., 30)], 1), g.normal(0, 1.2, (30, 3)) + (0, 0, .5), .42, .65, (250, 250, 250), 12 + k, 1., .5, ['generic_%d' % q for q in range(7, -1, -1)], .5) for k in range(5)]
        E.golpes = fx.Polvo('golpes', 14, g.normal(0, .3, (14, 3)), g.normal(0, 2., (14, 3)), .34, .35, (255, 240, 200), 21, 1., 2., ['critical_hit'], 0); E.estela = fx.Sprites('estela', ['big_smoke_%d' % k for k in range(12)], 26, (235, 235, 240), .7, .8); E.lucero = fx.Sprites('lucero', ['flash'], 1, (255, 255, 255), 6.)
        E.sueltos = [E.brasas, E.estela, E.lucero] + [q.s for q in E.migas + E.puf + [E.humo, E.golpes]]

    def calle(E, gente=(), ver=(), sol=(2, 35), amb='noche', abre=(0, 0)):
        """Noche con la luna detras de los de fuera: sus sombras vienen hacia la puerta."""
        E.base(amb, ('mundo', 'estrellas', 'luna', 'nubes', 'camp', 'port0', 'verja%d' % abre[0], 'verja%d' % (2 + abre[1])) + tuple(ver), gente); ambiente(E, amb, sol=sol); tinte(E.z)
        for s in E.a + E.q: brillan(s, False)
        for s, p in zip(E.a, E.pan): p.hide_render = True
        for o in E.oculta: o.hide_render = True
        for k, s in enumerate(E.a): E.secreto[k].hide_render = 'a%d' % k not in gente
        if 'r' not in gente: E.r.ver(False)                                     # cara() le ensena los ojos
    def verja(E, a, b):
        for k, v in enumerate((a, b)):
            for j, o in enumerate(E.gate[k]):
                for q in [o] + list(o.children_recursive): q.hide_render = j != int(v)
    def rayo(E, k): E.sol.data.energy = 5 + 9 * k; E.fondo.inputs[1].default_value = 1.5 + 5 * k
    def faroles(E, t, k=1.):
        for l, (x, y) in zip(E.puntos, FAROLAS[:6] + [(X, 2), (X, -3)]): bombilla(l, (x + .5, y + .5, 3.35), 95 * k * llama(t, x))
    def fila(E, x=20.0, t=0., dy=1.):
        """Los cinco en fila delante de la puerta, mirando hacia dentro."""
        for k, s in enumerate(E.a): s.en(x + .10 * (k % 2), YS[k] * dy, 0, 180); s.pose(cab=(1.5 * math.sin(t * 1.7 + k * 2), 2 * math.sin(t * 1.1 + k), 0), braI=(4, 3), braD=(4, 3)); s.cara(parp=parpadeo(t, .9 + k * .37, 2.3 + k * .21))
    def numeros(E, op=1.):
        for k, s in enumerate(E.a): p = s.raiz.location; q = E.num[k]; q.location = (p.x, p.y, p.z + 2.22); d = E.cam.location - q.location; q.rotation_euler = (0, 0, math.atan2(d.y, d.x)); q.scale = (max(.001, op),) * 3
tinte = bichos.tinte
