# Escenario de la aldea donde se paga con corazones: el puesto del panadero, los corazones, los carteles de las casas y el almacen lleno de pan.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); sys.path += [os.path.join(A_, '..', 'historia-golem')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx
from mc import vacio, material, Mundo
from comun import *
from aldea import aldea, FAROLAS

PX, PY = 15.5, 4.5                                              # centro del mostrador; Steve compra en y = 3.5 y el panadero esta en y = 5.4
# tejados: donde sale el cartel de cada casa (la primera es la que compra al mediodia)
TEJADOS = [(-.5, 6.5, 7.2), (10.2, 7, 8.2), (-15, 8, 9.2), (-1., -6.5, 7.2), (8.5, -6.5, 7.2), (-13.5, -9.5, 8.2)]
OX = 70                                                         # el almacen esta aparte, en x = 70


def pinta(M, x0, x1, y0, y1, z0, z1, f):
    for x in range(x0, x1):
        for y in range(y0, y1):
            for z in range(z0, z1):
                v = f(x, y, z)
                if v: M.pon(x, y, z, *([v] if isinstance(v, str) else [v[0]]), **({} if isinstance(v, str) else v[1]))


class Puesto(Escenario):
    def construye(E):
        M = aldea(arboles=200); E.M = M
        pinta(M, 12, 19, 2, 8, -1, 0, lambda x, y, z: 'dirt_path')
        for x in range(12, 19):
            for y in range(2, 8):
                for z in range(5): M.quita(x, y, z)
        for x in (14, 16): M.pon(x, 4, 0, 'spruce_planks')
        M.pon(15, 4, 0, 'stripped_oak_log', axis='x')
        for x in (13, 17):
            for z in range(3): M.pon(x, 7, z, 'oak_fence', **valla())
        for x in range(13, 18):
            for y in range(4, 8): M.pon(x, y, 3, 'red_wool' if x % 2 else 'white_wool')
        M.pon(14, 7, 0, 'smoker', facing='north', lit='true'); M.pon(15, 7, 0, 'hay_block', axis='y'); M.pon(16, 7, 0, 'hay_block', axis='x'); M.pon(16, 7, 1, 'hay_block', axis='y')
        for z in (0, 1): M.quita(-1, 4, z); M.quita(8, -5, z)
        # el almacen del panadero
        for x in range(OX - 1, OX + 9):
            for y in range(-4, 5):
                for z in range(-1, 6):
                    if x in (OX - 1, OX + 8) or y in (-4, 4) or z in (-1, 5):
                        if x == OX - 1 and y == 0 and z in (0, 1): continue
                        M.pon(x, y, z, 'oak_planks' if z == -1 else 'stripped_spruce_log' if z == 5 or y in (-4, 4) and x % 4 == 1 else 'spruce_planks', **(dict(axis='y') if z == 5 else dict(axis='z') if y in (-4, 4) and x % 4 == 1 and z >= 0 else {}))
        for x in (OX + 2, OX + 5): M.pon(x, 0, 4, 'lantern', hanging='true', waterlogged='false')
        E.mundo = M.malla('mundo', lambda x, y, z: x < 50); E.alm = M.malla('almacen', lambda x, y, z: x > 50); E.grupos.update(mundo=E.mundo, almacen=E.alm); E.puntos += [luz('punto%d' % k, 'POINT', 0, (1, 1, 1), .12) for k in range(4, 8)]
        pta = lambda n, x, y, f: [bloque('%s%d' % (n, k), {(x, y, z): ('oak_door', dict(facing=f, half=h, hinge='left', open=o, powered='false')) for z, h in enumerate(('lower', 'upper'))}) for k, o in enumerate(('false', 'true'))]
        E.pcasa, E.pbak = pta('pcasa', -1, 4, 'north'), pta('pbak', 8, -5, 'south'); E.grupos.update({o.name: o for o in E.pcasa + E.pbak})
        # corazones del marcador, con grosor
        a, b = mc.pixeles('gui/sprites/hud/heart/container'), mc.pixeles('gui/sprites/hud/heart/full'); p = np.zeros((16, 16, 4), a.dtype); q = p[3:12, 3:12]; q[:] = a; m = b[..., 3] > 128; q[m] = b[m]; E.cpx = p
        cora = lambda n, pa=None, e=1.: item(n, 'corazon', pa, e, (7.5, 8.5), 180, .9, p)
        E.cor = []
        for k in range(12): v = vacio('cor%d' % k); cora('corm%d' % k, v); E.cor.append(v)
        # pan: en el mostrador, en las manos y la pila del almacen
        E.s = bichos.Jugador(); E.b = seres.Aldeano('panadero', 'butcher'); E.v = bichos.tenir(seres.Aldeano('comprador', 'farmer')); E.w = seres.Aldeano('vecino', 'librarian'); E.gente = dict(s=E.s, b=E.b, v=E.v, w=E.w)
        E.pan = vacio('pan'); pm = item('panm', 'item/bread', E.pan, .8, (8, 8), 0, .12); E.ps = item('pans', 'item/bread', E.s.manoD, .52, (8, 8), 0, .12); E.ps.rotation_euler = (math.pi / 2, 0, 0); E.ps.location = (.04, .10, -.08); E.pb = item('panb', 'item/bread', E.b.manoD, .62, (8, 8), 0, .12); E.pb.rotation_euler = (math.pi / 2, 0, 0); E.pb.location = (.05, .05, -.1)
        E.papel = vacio('papel'); item('papelm', 'item/paper', E.papel, .9, (8, 8), 0, .15); E.pluma = item('pluma', 'item/feather', E.s.manoD, .7, (4, 4), 45, .1); E.farol = bloque('farol', {(0, 0, 0): ('lantern', dict(hanging='false', waterlogged='false'))}, E.b.manoI, (-.5, -.5, -.62)); E.grupos.update(pan=E.pan, papel=E.papel)
        r = random.Random(5); E.pila = vacio('pila', None, (OX, 0, 0)); L = []
        for f in range(3):                                                      # al fondo, tres filas hasta el techo; a los lados, dos; siempre con la cara hacia fuera
            for j in range(15 - f):
                for z in range(int(11 - f * 2.8 + 1.3 * math.sin(j * 1.3 + f))): L.append((7.75 - f * .32, -3.7 + (j + .5 * (z % 2)) * .52, .30 + z * .40, math.pi / 2))
        for f in range(2):
            for i in range(12):
                for z in range(int(9 - f * 3.4 + 1.3 * math.sin(i * 1.7 + f))): L += [(.8 + (i + .5 * (z % 2)) * .52, sg * (3.75 - f * .32), .30 + z * .40, 0.) for sg in (-1, 1)]
        for x, y, z, g in L: o = bpy.data.objects.new('pilap', pm.data); E.sc.collection.objects.link(o); o.parent = E.pila; o.location = (x + r.uniform(-.06, .06), y + r.uniform(-.06, .06), z); o.scale = (.95,) * 3; o.rotation_euler = (r.uniform(-.16, .16), r.uniform(-.35, .35) + r.choice((0, math.pi)), g + r.uniform(-.16, .16))
        E.grupos['pila'] = E.pila
        # carteles: el precio del pan, el de la casa y los de los tejados
        def tabla(n, w, h, fondo=(170, 130, 78)):
            o = vacio(n); V = np.array([(0, -w / 2, -h / 2), (0, w / 2, -h / 2), (0, w / 2, h / 2), (0, -w / 2, h / 2)], float); X = []
            for (e, ex, c) in ((0., .035, (70, 46, 24)), (.012, 0., fondo)):
                P = V.copy(); P[:, 1] += np.sign(P[:, 1]) * ex; P[:, 2] += np.sign(P[:, 2]) * ex; P[:, 0] = e; me_ = bpy.data.meshes.new(n); me_.from_pydata([tuple(q) for q in P], [], [(0, 1, 2, 3)]); me_.materials.append(mc.liso(n + 'm%d' % (ex > 0), c, .9, .12 if n[0] in 'pv' else .45)); ob = bpy.data.objects.new(n + 't', me_); E.sc.collection.objects.link(ob); ob.parent = o; X.append(ob)
            return o
        def precio(n, txt, esc):
            o = tabla(n, .92, .5); o.scale = (esc,) * 3; letras(n + 'x', txt, .042, (40, 22, 8), o, .1).location = (.03, -.17, .03); c = cora(n + 'c', o, .62); c.location = (.05, .22, .0); c.rotation_euler = (0, 0, math.pi / 2); return o
        E.p1, E.p11, E.p9 = precio('precio1', '1', 1.), precio('precio11', '11', 1.), precio('precio9', '9', 1.5); E.palo = bloque('palo', {(0, 0, 0): ('oak_fence', valla())}); E.vend = tabla('vend', 1.5, .5, (190, 30, 30)); letras('vendx', 'SOLD', .055, (255, 250, 240), E.vend, .4).location = (.03, 0, 0)
        E.tej = []
        for txt, col in (('SOLD', (196, 32, 32)), ('BAKER', (232, 160, 36))):
            F_ = []
            for k, P in enumerate(TEJADOS): o = tabla('%s%d' % (txt, k), 1.62 if txt == 'SOLD' else 1.95, .55, col); letras('%s%dx' % (txt, k), txt, .058, (255, 252, 244), o, .5).location = (.03, 0, 0); o.location = P; F_.append(o)
            E.tej.append(F_)
        E.grupos.update(p1=E.p1, p11=E.p11, p9=E.p9, palo=E.palo, vend=E.vend)
        g = np.random.default_rng(5); E.puf = fx.Polvo('puf', 34, np.stack([g.normal(0, .28, 34), g.normal(0, .28, 34), g.uniform(.1, 1.2, 34)], 1), g.normal(0, 1.2, (34, 3)) + (0, 0, .5), .42, .65, (250, 250, 250), 12, 1., .5, ['generic_%d' % q for q in range(7, -1, -1)], .5)
        E.migas = fx.Polvo('migas', 24, g.normal(0, .05, (24, 3)), g.normal(0, .8, (24, 3)) + (0, 0, .4), .075, .55, (222, 170, 90), 5, 1., .3, ['generic_0'], -1.8); E.trozos = fx.Polvo('trozos', 26, g.normal(0, .06, (26, 3)), g.normal(0, 2.0, (26, 3)) + (0, 0, 1.), .10, .7, (255, 40, 40), 6, 1., 1., ['generic_0'], -2.2)
        E.verde = fx.Polvo('verde', 14, g.normal(0, .3, (14, 3)), g.normal(0, .5, (14, 3)) + (0, 0, .4), .22, .8, (110, 255, 90), 8, 1., 2., ['glint'], .5); E.sueltos = [q.s for q in (E.puf, E.migas, E.trozos, E.verde)]

    def plano(E, amb, ver=(), gente=(), pila=False):
        E.nubes.location = (-192, -144, 62)          # sin ninguna nube justo encima de la camara
        E.base(amb, (('almacen', 'pila') if pila else ('mundo', 'nubes') + (('estrellas', 'luna') if amb == 'noche' else ('solp',))) + tuple(ver), gente); E.amb = amb
        for o in E.cor: E.guarda(o)
        for F_ in E.tej:
            for o in F_: E.guarda(o)
        for o in (E.ps, E.pb, E.pluma, E.farol): o.hide_render = True
    def guarda(E, o, si=False):
        for q in [o] + list(o.children_recursive): q.hide_render = not si
    def pon(E, o, P, giro=0., esc=1., lado=0.):
        """Coloca un objeto suelto; con esc = 0 desaparece. giro en grados."""
        E.guarda(o, esc > .02); o.location = P; o.scale = (max(esc, .02),) * 3; o.rotation_euler = (rad(lado), 0, rad(giro))
    def corazon(E, k, P, esc=.5, giro=0.): E.pon(E.cor[k], P, giro + 90, esc)
    def noche(E, t):
        for l, (x, y) in zip(E.puntos, FAROLAS): bombilla(l, (x + .5, y + .5, 3.5), 130 * llama(t, x))
        E.astro(E.luna, 200, 26); E.luna.scale = (1.6,) * 3
