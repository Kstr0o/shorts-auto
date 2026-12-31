# La aldea donde tu sombra se levanta de noche: tres casas con luz en las ventanas a la entrada de la calle, tu cuarto por dentro (en su propio rincon) y gente de sombra, negra y con ojos blancos.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-mentira', 'mentira', 'historia-miedo', 'miedo')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx, aldea
from mc import vacio
from seres import Q, rad
from comun import *
import comun
from mentira import Motas, Humo, tu_casa
from miedo import cajas

aldea.CASAS = [('houses/plains_library_1', -38, 5, 1), ('houses/plains_small_house_1', 12, 4, 1), ('houses/plains_small_house_7', 5, -13, 3), ('houses/plains_medium_house_1', -36, -18, 3), ('houses/plains_small_house_3', 15, -12, 3)]
aldea.FAROLAS = [(-3, 3), (8, -4)]
R = Vector((300, 0, 40))                                                         # tu cuarto: x de -4 a 3, y de -4 a 3 (celdas); la pared del fondo mira a +x en x = -3
comun.A['luna'] = (((74, 112, 186), (40, 66, 140), (14, 24, 70)), (4.6, (186, 208, 255)), (-150, 48), 1.9, (44, 64, 118), .003, 24, (92, 116, 170), 1.4)      # noche clara, para que lo negro se lea
comun.A['cuarto'] = (((20, 26, 50), (14, 18, 38), (8, 10, 24)), (0., (255, 255, 255)), (160, 58), .8, (10, 12, 26), .001, 30, (10, 12, 20), 0)
def camino(x, y): return -.0625 if x > -6 and -2 <= y < 2 else 0.


def negro(s, mat):
    """Convierte a alguien en sombra: todo negro menos los ojos, blancos y encendidos. Devuelve los ojos."""
    bl = bpy.data.materials.get('ojosombra') or mc.liso('ojosombra', (236, 244, 255), .5, 6.); oj = set(s.ojo if hasattr(s, 'ojo') and s.ojo else s.bl)
    for o in s.raiz.children_recursive:
        if o.type != 'MESH': continue
        o.data = o.data.copy(); [o.data.materials.__setitem__(k, bl if o in oj else mat) for k in range(len(o.data.materials))]
    s.fuera = [o for g in ('iris', 'par', 'cej', 'vd') for o in (getattr(s, g, None) or [])] + [s.boca]; ver = s.ver; cara = s.cara
    s.visto = True
    def v(si): s.visto = si; ver(si); [setattr(o, 'hide_render', True) for o in s.fuera]
    def c(parp=0., susto=.5, **k):
        cara(susto=susto, **{q: w for q, w in k.items() if q == 'enfado'})
        for o in (s.ojo if hasattr(s, 'ojo') and s.ojo else s.bl): o.scale = (1.6, 1.15, max(.02, (1 + .9 * susto) * (1 - parp))); o.hide_render = parp > .97 or not s.visto; o.location.x = max(o.location.x, 4.7 * Q)      # por delante de la capa de ropa
        [setattr(o, 'hide_render', True) for o in s.fuera]
    s.ver, s.cara = v, c


class Sombra(Escenario):
    def construye(E):
        M = aldea.aldea(arboles=170)
        for x in range(-18, -5):
            for y in range(-17, 19):
                for z in range(0, 10): M.quita(x, y, z)
                M.pon(x, y, -1, 'grass_block', snowy='false')
        for x in range(-7, -5): [M.pon(x, y, -1, 'dirt_path') for y in range(-2, 2)]
        for c in (0, 10, -10):
            for x in range(-14, -7): [M.quita(x, y + c, -1) for y in range(-3, 4)]
        for x in range(-9, 13): [M.quita(x, y, z) for y in range(-8, 8) for z in (0, 1) if M.b.get((x, y, z), ('',))[0] in ('short_grass', 'poppy', 'dandelion', 'cornflower', 'oxeye_daisy')]
        E.mundo = M.malla('mundo'); E.casa = vacio('casas'); o = tu_casa().malla('casa0', padre=E.casa); o.location = (0, 0, 0)
        for y in (10, -10): q = o.copy(); bpy.context.scene.collection.objects.link(q); q.parent = E.casa; q.location = (0, y, 0)
        E.grupos.update(mundo=E.mundo, casas=E.casa); p = dict(facing='west', hinge='left', open='false', powered='false')
        E.luz = [cajas('luz%d%d' % (c, y), [(-7.52, c + y + .5, 1.5, .10, .96, .96)], [mc.liso('luzv', (255, 196, 104), .5, 5.)]) for c in (0, 10, -10) for y in (-2, 2)]; E.lu = vacio('ventanas'); [setattr(o, 'parent', E.lu) for o in E.luz]; E.grupos['ventanas'] = E.lu
        E.pue = vacio('puertas'); [bloque('pu%d' % c, {(-8, c, z): ('oak_door', dict(half=h, **p)) for z, h in enumerate(('lower', 'upper'))}, E.pue) for c in (0, 10, -10)]; E.grupos['puertas'] = E.pue
        # tu cuarto
        C = mc.Mundo()
        for x in range(-4, 4):
            for y in range(-4, 4):
                C.pon(x, y, -1, 'oak_planks'); C.pon(x, y, 4, 'spruce_planks')
                for z in range(4):
                    if x == -4 or y in (-4, 3): C.pon(x, y, z, *(('oak_log',) if (x == -4 and y in (-4, 3)) else ('birch_planks',)), **(dict(axis='y') if x == -4 and y in (-4, 3) else {}))
        for z in (1, 2): C.quita(0, 3, z); C.quita(-1, 3, z)
        C.pon(-3, -3, 0, 'red_bed', facing='west', part='head', occupied='false'); C.pon(-2, -3, 0, 'red_bed', facing='west', part='foot', occupied='false'); C.pon(-3, -2, 0, 'barrel', facing='up', open='false'); C.pon(-3, 2, 0, 'bookshelf'); C.pon(-3, 2, 1, 'bookshelf')
        E.cuarto = vacio('cuarto'); C.malla('cuartom', padre=E.cuarto); E.cuarto.location = R; E.grupos['cuarto'] = E.cuarto
        # vela: cera, mecha y llama; el origen es por donde se coge
        E.vela = vacio('vela'); cajas('velam', [(0, 0, .16, .15, .15, .32), (0, 0, .345, .03, .03, .06), (0, 0, -.01, .28, .28, .04), (.085, .03, .25, .03, .05, .14)], [mc.liso('cera', (244, 232, 206), .5, .25), mc.liso('mecha', (30, 24, 20), .9), mc.liso('laton', (190, 140, 60), .35, .05)], [0, 1, 2, 0]).parent = E.vela
        E.lla = cajas('llama', [(0, 0, .045, .075, .075, .09), (0, 0, .11, .045, .045, .07)], [mc.liso('lla1', (255, 168, 60), .5, 16.), mc.liso('lla2', (255, 236, 170), .5, 22.)], [0, 1]); E.lla.parent = E.vela; E.lla.location = (0, 0, .36); E.grupos['vela'] = E.vela
        # lo negro: charco que avanza por la calle y ojos sueltos
        E.neg = mc.liso('negro', (5, 6, 12), .95); r = random.Random(4); L = [(0, 0, 0, 1, 1, 1)]; E.man = Motas('mancha', 150, E.neg); E.mr = np.random.default_rng(3).uniform(0, 1, (150, 4)); E.oj = Motas('ojos', 120, mc.liso('ojosn', (236, 244, 255), .5, 2.2)); E.jr = np.random.default_rng(8).uniform(0, 1, (60, 6)); E.hu = Humo('hu', 26, (210, 214, 226), .7, 1.1, 5)
        a = np.random.default_rng(6); w = a.uniform(0, 6.283, 40); E.pP = np.stack([np.cos(w) * .2, np.sin(w) * .2, a.uniform(0, .1, 40)], 1); E.pol = fx.Polvo('pol', 40, E.pP, np.stack([np.cos(w) * a.uniform(1, 4, 40), np.sin(w) * a.uniform(1, 4, 40), a.uniform(.1, .8, 40)], 1), .5, .9, (220, 206, 186))
        # gente y sus sombras
        al = lambda n, of, **k: seres.Aldeano(n, of, **k); E.s = bichos.Jugador(); E.o = bichos.Jugador('sombra'); E.o2 = bichos.Jugador('sombra2'); E.p = al('panadero', 'butcher'); E.q = al('panaderon', 'butcher'); E.b, E.c, E.d = al('vb', 'fisherman'), al('vc', 'mason', sombrero=False), al('vd', 'farmer'); [negro(x, E.neg) for x in (E.o, E.o2, E.q)]
        E.gente = dict(s=E.s, o=E.o, r=E.o2, p=E.p, q=E.q, b=E.b, c=E.c, d=E.d)
        for q in E.gente.values(): q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + (camino(x, y) if z < 2 else 0), giro)
        E.sueltos += [E.man, E.oj, E.hu, E.pol.s]
    def base(E, *a, **k):
        super().base(*a, **k)
        for s in E.gente.values(): s.raiz.scale = (1, 1, 1)
        for s in (E.o, E.o2, E.q): s.cad.scale = (1, 1, 1)

    # ---------- ayudas ----------
    def mano(E, s, n='D'): bpy.context.view_layer.update(); return (s.manoD if n == 'D' else s.manoI).matrix_world.translation.copy()
    def tumba(E, s, x, y, h, k, z=0., largo=1., **p):
        """Sombra que nace de los pies (x, y) y se alarga hacia h grados. k: 0 pegada al suelo, boca arriba; 1 de pie, mirando a su dueno. Se levanta tiesa, como una tabla."""
        f = min(1, k * 4); a = rad(h); u = .75 * (1 - k); s.en(x + u * math.cos(a) * largo, y + u * math.sin(a) * largo, z + .012 + .10 * (1 - f) * 0, h + 180); s.raiz.scale = (me(largo, 1, k), 1, me(.03, 1, f)); d = dict(braI=(6, 12), braD=(6, 12), antI=6, antD=6); d.update(p); s.pose(cuerpo=-90 * (1 - k), alto=-10.5 * (1 - k) * f + (0 if f >= 1 else -10.5 * (1 - f)), **d)
    def enciende(E, t, k=1., pos=None, giro=0, fuerza=60):
        """La vela: k de 0 (apagada) a 1. Pone su luz en b1."""
        if pos is not None: E.vela.location = pos; E.vela.rotation_euler = (0, 0, rad(giro))
        E.lla.scale = (max(.001, k) * (1 + .08 * math.sin(t * 23)), max(.001, k), max(.001, k) * (1 + .16 * math.sin(t * 17) + .08 * math.sin(t * 31))); E.lla.hide_render = k < .02; p = E.vela.location; bombilla(E.b1, (p[0] + .12, p[1], p[2] + .55), fuerza * k * llama(t), (255, 176, 92))
    def ojos(E, t, L, abre=1.):
        """Parejas de ojos blancos en los puntos L (x, y, z, tamano, eje): eje 0 = miran a +x, 1 = miran a -y."""
        P, T = [], []
        for i in range(60):
            if i < len(L):
                x, y, z, e, eje = L[i]; a = abre if np.isscalar(abre) else abre[i]; a *= 0 if (t * 1.1 + i * .37) % 2.3 < .10 else 1
                for g in (-1, 1): P.append((x, y + g * .15 * e, z) if eje == 0 else (x + g * .15 * e, y, z)); T.append(((.03, .17 * e, .11 * e * a) if eje == 0 else (.17 * e, .03, .11 * e * a)) if a > .02 else (0, 0, 0))
            else: P += [(0, 0, -300)] * 2; T += [(0, 0, 0)] * 2
        E.oj.pon(P, T)
    def mancha(E, t, x1, x0=-9., y=0., ancho=2.6, z=0.):
        """Lo negro que avanza por el suelo desde x0 hasta x1, con el borde a dedos."""
        r = E.mr; l = x1 - x0; P, T = [], []
        for i in range(150):
            f = (i % 30 + .5) / 30; c = i // 30; yy = y + (c - 2 + .8 * (r[i, 1] - .5)) * ancho * 2 / 5; fin = l * (.80 + .20 * abs(math.sin(r[c * 30, 2] * 9 + t * (2 + 3 * r[c * 30, 3])))) if l > 0 else 0; P.append((x0 + f * fin, yy, z + .012 + .002 * c + camino(x0 + f * fin, yy))); T.append((fin / 30 * 1.05, ancho * 2 / 5 * (1.25 if f < .8 else 1.25 * (1 - (f - .8) / .2 * (.35 + .5 * r[i, 0]))), .02) if fin > 0 else (0, 0, 0))
        E.man.pon(P, T)
