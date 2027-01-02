# La aldea donde los cerdos tienen personas: la calle de olvido, cerdos de pie con sombrero, tu a cuatro patas, el mercado y el establo.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-olvido', 'olvido')]
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix, Euler
import mc, seres, bichos, olvido, comun
from mc import vacio
from seres import Q, rad, placa
from comun import *
from miedo import cajas
from sillas import tabla, Soga
from olvido import luce, camino

ET = Vector((300, 200, 40))                                                      # el establo
EC = 1.2                                                                         # tamano de los cerdos de pie
Ry = lambda g: Matrix.Rotation(rad(g), 3, 'Y')
def giro(yaw, pitch, roll=0): return Matrix.Rotation(rad(yaw), 3, 'Z') @ Ry(pitch) @ Matrix.Rotation(rad(roll), 3, 'X')


class Puerco(bichos.Cerdo):
    """El cerdo del juego, de pie: las patas de delante son brazos, y la cara se mueve. gesto(): hablar en grados del mundo, no del hueso."""
    def __init__(s, nombre):
        super().__init__(nombre); cab = s.j['cab']; X = 8 * Q; L = lambda n, c, r=.8, e=0.: mc.liso(nombre + n, c, r, e); bl, ne, ro, os_, bo = L('bl', (252, 252, 252), .4, .12), L('ne', (24, 16, 20), .3), L('ro', (236, 150, 148)), L('ce', (150, 74, 78)), L('bo', (96, 34, 44))
        s.bl = [placa(nombre + 'bl', 2, 1, bl, cab, (X, y * Q, .5 * Q), .12) for y in (-3, 3)]; s.ni = [placa(nombre + 'ni', 1, 1, ne, cab, (X, 0, 0), .22) for _ in 'ab']; s.par = [placa(nombre + 'pr', 2.1, 1, ro, cab, (X, y * Q, 0), .32) for y in (-3, 3)]; s.cej = [placa(nombre + 'cj', 2.7, .8, os_, cab, (X, y * Q, 0), .5) for y in (-3, 3)]; s.boca = placa(nombre + 'boca', 3.4, 1, bo, cab, (X, 0, -3.5 * Q), .15); s.cara()
        for n in ('p2', 'p3'): o = s.j[n]; o.scale = (1, 1, 1.6); o.location = (4 * Q, math.copysign(7 * Q, o.location.y), 2 * Q)   # hombros a los lados: ningun brazo por delante de la cara
        s.manoD, s.manoI = [vacio(nombre + 'm' + n, s.j[n], (0, 0, -5.6 * Q)) for n in ('p2', 'p3')]
    def cara(s, susto=0., pena=0., enfado=0., parp=0., boca=0., mira=0.):
        if not hasattr(s, 'boca'): return
        for k, sg in ((0, -1), (1, 1)):
            al = 1 + .9 * susto; z = (.5 + .3 * susto) * Q; s.bl[k].scale.z = al; s.bl[k].location.z = z; s.ni[k].location = (8 * Q, (sg * 3 + max(-.5, min(.5, -sg * .5 * (1 - min(1, abs(mira))) + .5 * mira))) * Q, z); s.ni[k].scale.z = min(al, 1.35)
            s.par[k].scale.z = max(.02, parp * (al + .1)); s.par[k].location.z = z + (al / 2 - parp * al / 2) * Q; s.par[k].hide_render = parp < .04; s.cej[k].location.z = (1.6 + .9 * susto + .3 * pena - .25 * enfado) * Q; s.cej[k].rotation_euler.x = sg * (.40 * enfado - .42 * pena)
        s.boca.hide_render = boca < .05; s.boca.scale = (1, .7 + .3 * boca, max(.1, boca * 1.25))
    def _alto(s, cu, D, I, pa, pb, cab, alto, baja=0.):
        """cu: inclinacion del cuerpo (0 derecho, + hacia delante). D, I: brazos (0 colgando, 90 al frente, 180 arriba; segundo, hacia fuera). pa, pb: patas de andar."""
        D, I = [(v if isinstance(v, tuple) else (v, 0)) for v in (D, I)]; b = -90 + cu; s.pose(cuerpo=b, alto=alto, p0=(-90 + cu + pa, 4), p1=(-90 + cu + pb, -4), p2=(-90 + cu + D[0], D[1]), p3=(-90 + cu + I[0], -I[1])); cab = tuple(cab) + (0,) * (3 - len(cab)); s.j['cab'].rotation_euler = (Ry(-b) @ giro(cab[1], cab[0], cab[2])).to_euler()
    def depie(s, x, y, g=0, z=0., cu=0., D=10, I=10, paso=0., cab=(0, 0), bote=0.):
        """paso: fase en radianes de andar, o 0 quieto."""
        w = 26 * math.sin(paso); s.en(x, y, z + bote, g); s._alto(cu, D, I, w, -w, cab, 7)
    def sienta(s, x, y, z, g=0, cu=0., D=40, I=40, cab=(0, 0), ab=24, cae=-26):
        """Sentado en z, con las patas abiertas (ab) y caidas (cae)."""
        s.en(x, y, z, g); s._alto(cu, D, I, 90, 90, cab, 2); s.j['p0'].rotation_euler = (rad(-ab), -rad(cae - cu * 0), 0); s.j['p1'].rotation_euler = (rad(ab), -rad(cae), 0)


class Cerdos(olvido.Olvido):
    def construye(E):
        super().construye(); G = E.grupos; la = lambda n, **k: mc.material('block/' + n, **k); li = mc.liso
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        # cerdos: el tuyo (sombrero de paja), el rico (chistera), la del gorro rojo y el pequeno, a cuatro patas
        E.c, E.r, E.k, E.q = Puerco('tuyo'), Puerco('rico'), Puerco('rojo'), bichos.Cerdo('chico'); E.gente.update(c=E.c, r=E.r, k=E.k, q=E.q)
        for n in 'crk': E.gente[n].raiz.scale = (EC,) * 3
        for n in 'crkq': o = E.gente[n]; o.en = lambda x, y, z=0, giro=0, en=o.en: en(x, y, z + (camino(x, y) if z < .5 and x < 100 else 0), giro)
        T = lambda n, L, m, p: tabla(n, [tuple(v * Q for v in l[:6]) + (l[6],) for l in L], m).__setattr__('parent', p)
        pa, ro, ne, oro = la('hay_block_side'), la('red_wool'), la('black_wool'), la('gold_block')
        E.paj = vacio('sompaja', E.c.j['cab']); T('paja', [(0, 0, 4.6, 14, 14, 1, 0), (0, 0, 7., 8.6, 8.6, 4, 0), (0, 0, 5.6, 8.9, 8.9, 1.2, 1)], [pa, ro], E.paj); T('chist', [(0, 0, 4.6, 12, 12, 1, 0), (0, 0, 9., 8, 8, 8, 0), (0, 0, 5.8, 8.4, 8.4, 1.4, 1)], [ne, oro], E.r.j['cab']); T('monoc', [(8.4, 3, .5 + d, .5, 3.6, .7, 0) for d in (-1.5, 1.5)] + [(8.4, 3 + d, .5, .5, .7, 3.6, 0) for d in (-1.5, 1.5)], [oro], E.r.j['cab']); T('gorro', [(0, 0, 5., 8.8, 8.8, 2.4, 0), (1.5, 0, 6.8, 6, 7.4, 1.6, 0), (0, 0, 8.2, 2.4, 2.4, 2, 1)], [ro, la('white_wool')], E.k.j['cab'])
        # collares y cuerdas
        E.col = {}
        for n, (w, f) in dict(s=(5.2, 9.2), f=(7.6, 9.6), p=(7.6, 9.6), b=(7.6, 9.6)).items(): v = E.col[n] = vacio('col' + n, E.gente[n].j['tor'], (0, 0, 11.2 * Q)); T('colm' + n, [(0, 0, 0, w, f, 1.5, 0), (w / 2 + .5, 0, -1., 1.4, 1.8, 1.8, 1)], [ro, oro], v)
        E.cue = {n: Soga('cu' + n, 12) for n in 'sfpb'}; cl = li('correa', (214, 150, 84), .9, .08); [(setattr(c.o, 'px', .03), c.o.o.data.materials.__setitem__(0, cl)) for c in E.cue.values()]; E.sueltos += list(E.cue.values()); E.ria = Soga('rienda', 10); E.sueltos.append(E.ria)
        # silla de montar
        cu, hi, man = la('spruce_planks'), la('iron_block'), la('red_wool'); S = [(0, 0, .3, 10, 9.4, .7, 2), (0, 0, 1.1, 8, 6.4, 1.2, 0), (3.6, 0, 2.5, 1.4, 5, 2.2, 0), (-3.6, 0, 2.4, 1.6, 6, 2., 0)] + [(0, a * 4.9, -2.4, 4.4, .9, 6, 0) for a in (-1, 1)] + [(0, a * 5.3, -6.2, 2.6, .7, .7, 1) for a in (-1, 1)] + [(b, a * 5.3, -7.2, .6, .7, 2.2, 1) for a in (-1, 1) for b in (-1.2, 1.2)] + [(0, a * 5.3, -8.2, 2.6, 1.2, .6, 1) for a in (-1, 1)]
        E.mon = grupo('montura'); T('monm', S, [cu, hi, man], E.mon)
        # cana con zanahoria
        E.can = grupo('cana'); T('canm', [(12, 0, 0, 24, 1, 1, 0), (1.5, 0, 0, 4, 1.5, 1.5, 1)], [la('oak_planks'), ro], E.can); E.hil = vacio('hilo', E.can, (23.4 * Q, 0, 0)); cajas('hilom', [(0, 0, -5 * Q, .35 * Q, .35 * Q, 10 * Q)], [li('hilob', (240, 240, 236), .8, .1)]).parent = E.hil; v = vacio('cebo', E.hil, (0, 0, -12.5 * Q)); item('cebom', 'item/carrot', v, .74, (8, 8), -45); v.rotation_euler = (0, 0, rad(90)); E.ceb = v
        E.zan = []
        for k in range(10): v = grupo('zan%d' % k); item('zanm%d' % k, 'item/carrot', v, .42, (8, 8), -45); E.zan.append(v)
        # carteles de precio: el tuyo, al cuello, y los numeros que salen
        def num(n, t, rgb, px=.085): v = grupo(n); letras(n + 'l', t, px, rgb, v, 1.5); w = letras(n + 's', t, px, (20, 14, 16), v); w.location = (-.014, .04, -.045); return v
        E.n9, E.n10 = num('nueve', '9', (255, 190, 60), .15), num('diez', '1O', (120, 255, 90), .15)
        def cartel(n, t, e=1.): v = grupo(n); T(n + 'm', [(0, 0, 0, 1, 9 * e, 7 * e, 0), (0, -3.2 * e, 5.5 * e, .5, .5, 5 * e, 1), (0, 3.2 * e, 5.5 * e, .5, .5, 5 * e, 1)], [la('birch_planks'), la('spruce_planks')], v); o = letras(n + 'l', t, .047 * e, (40, 26, 18), v); o.location = (.6 * Q, 0, .01); return v
        E.ca9, E.ca4, E.ca6 = cartel('car9', '9'), cartel('car4', '4'), cartel('car6', '6')
        v = E.kev = grupo('kevin'); letras('kevl', 'KEVIN', .058, (255, 255, 255), v, 1.1).location = (.02, 0, 0); cajas('kevp', [(0, 0, -.03, .01, 1.78, .56)], [li('placan', (12, 12, 16), .9, 0., .55)]).parent = v
        # el mercado: tarima, toldo a rayas y mostrador
        v = grupo('mercado', (-3.0, 0, 0)); ta = [(0, 0, 8, 30, 92, 2, 0), (14, 0, 3.5, 2, 92, 7, 1)] + [(-13, y, 32, 2.4, 2.4, 48, 1) for y in (-43, 43)] + [(13, y, 30, 2.4, 2.4, 44, 1) for y in (-43, 43)]; T('merm', ta, [la('oak_planks'), la('dark_oak_planks')], v); T('toldo', [(0, -42 + 12 * k, 55 - .0 * k, 34, 12, 2, k % 2) for k in range(8)] + [(17, -42 + 12 * k, 52.5, 1.6, 12, 5, k % 2) for k in range(8)], [la('red_wool'), la('white_wool')], v)
        # cubo de comida
        v = E.com = grupo('comedero'); T('comm', [(0, 0, .8, 14, 22, 1.6, 0), (6.4, 0, 4, 1.4, 22, 6, 0), (-6.4, 0, 4, 1.4, 22, 6, 0), (0, 10.4, 4, 14, 1.4, 6, 0), (0, -10.4, 4, 14, 1.4, 6, 0), (0, 0, 3.4, 11.6, 19.6, 3, 1)], [la('spruce_planks'), la('hay_block_top')], v)
        # lagrimas
        la_ = li('lagr', (150, 214, 255), .08, .3); E.lag = cajas('lagrimas', [(0, 0, 0, .7 * Q, .8 * Q, 1.2 * Q)], [la_]); E.lags = [E.lag]; G['lag0'] = E.lag
        for k in range(1, 8): o = E.lag.copy(); bpy.context.scene.collection.objects.link(o); E.lags.append(o); G['lag%d' % k] = o
        E.sur = [placa('surco%d' % k, 1., 3.2, la_, E.s.j['cab'], (4 * Q, y * Q, 1.5 * Q), .2) for k, y in enumerate((-2, 2))]
        # el establo por dentro: abierto hacia la camara (+x); la puerta, al fondo
        C = mc.Mundo()
        for x in range(-5, 5):
            for y in range(-5, 5):
                C.pon(x, y, -1, 'coarse_dirt' if (x * 7 + y * 3) % 5 else 'podzol', **({} if (x * 7 + y * 3) % 5 else dict(snowy='false'))); C.pon(x, y, 5, 'dark_oak_planks')
                for z in range(5):
                    if x == -5 or y in (-5, 4): C.pon(x, y, z, *(('spruce_log',) if (x == -5 and y in (-5, 4)) else ('spruce_planks',)), **(dict(axis='y') if x == -5 and y in (-5, 4) else {}))
        for y in (-1, 0): [C.quita(-5, y, z) for z in (0, 1, 2)]
        for x, y, z in ((-4, -4, 0), (-4, -3, 0), (-4, -4, 1), (-4, 3, 0), (-3, 3, 0), (-4, 3, 1), (-4, 2, 0)): C.pon(x, y, z, 'hay_block', axis='y' if z else 'x')
        E.est = vacio('establo'); C.malla('establom', padre=E.est); E.est.location = ET; G['establo'] = E.est; tabla('lecho_', [(1.0, .2, .03, 4.2, 4.6, .07, 0)], [la('hay_block_top')]).parent = E.est
        tabla('fuera', [(-5.4, 0, -.5, 1.8, 6, 1, 0)], [la('grass_block_top', tinte=(124, 189, 107))]).parent = E.est; E.ver_ = vacio('verja', E.est, (-4.9, -1., 0)); T('verjam', [(0, 8, z, 2, 32 - 16, 3, 0) for z in (6, 14, 22, 30, 38)] + [(0, y, 22, 2.4, 2.4, 42, 1) for y in (1.2, 14.8)], [la('spruce_planks'), la('dark_oak_planks')], E.ver_); E.ver2 = vacio('verja2', E.est, (-4.9, 1., 0)); T('verjan', [(0, -8, z, 2, 16, 3, 0) for z in (6, 14, 22, 30, 38)] + [(0, -y, 22, 2.4, 2.4, 42, 1) for y in (1.2, 14.8)], [la('spruce_planks'), la('dark_oak_planks')], E.ver2)
        E.far = grupo('farol'); bloque('farolm', {(0, 0, 0): ('lantern', dict(hanging='false', waterlogged='false'))}, E.far, (-.5, -.5, 0))
        for c in 'sfpb': E.ens(E.col[c], False)
    def base(E, amb, ver=(), gente=(), collar='', lloro=False):
        super().base(amb, ver, gente)
        for c in 'sfpb': E.ens(E.col[c], c in collar and c in gente)
        for o in E.sur: o.hide_render = not lloro
        for v in (E.mon, E.can, E.hil, E.kev, E.far, E.com, E.ca9, E.ca4, E.ca6, *E.zan): v.parent = None if v is not E.hil else E.can; v.rotation_euler = (0, 0, 0); v.scale = (1, 1, 1)
        for v in (E.mon, E.can, E.kev, E.far, E.com, E.n9, E.n10, E.ca9, E.ca4, E.ca6, *E.zan, *E.lags): v.location = (0, 0, -60)
        E.ver_.rotation_euler = E.ver2.rotation_euler = (0, 0, 0); E.paj.parent = E.c.j['cab']; E.paj.location = E.paj.rotation_euler = (0, 0, 0); E.paj.scale = (1, 1, 1); E.q.raiz.scale = (1, 1, 1)

    # ---------- ayudas ----------
    def gatea(E, n, x, y, g=0, f=0., k=1., z=0., cu=94, cab=(0, 0), **p):
        """A cuatro patas, con brazos y piernas rectos, como una mesa. f: fase de andar; cab: (agacha, gira, ladea) en grados del mundo."""
        s = E.gente[n]; w = 30 * k * math.sin(f); s.en(x, y, z + .035 * abs(math.cos(f)) * k, g); d = dict(cuerpo=cu, musI=(cu + w, 4), musD=(cu - w, 4), panI=-16 * k * (1 - math.cos(f)), panD=-16 * k * (1 + math.cos(f)), braI=(cu - w, 4), braD=(cu + w, 4), antI=6, antD=6); d.update(p); s.pose(**d); cab = tuple(cab) + (0,) * (3 - len(cab)); s.j['cab'].rotation_euler = (Ry(-cu) @ giro(cab[1], cab[0], cab[2])).to_euler(); return s
    def lomo(E, n='s', d=5.):
        """Punto de su espalda, a d pixeles de la cadera."""
        bpy.context.view_layer.update(); s = E.gente[n]; return s.j['tor'].matrix_world @ Vector((-2.1 * Q, 0, d * Q))
    def ensilla(E, n='s'): s = E.gente[n]; E.mon.parent = s.j['tor']; E.mon.location = (-2.2 * Q, 0, 5. * Q); E.mon.rotation_euler = (0, rad(-90), 0)
    def cuerda(E, n, a, comba=.16):
        """De la mano a al cuello de n."""
        bpy.context.view_layer.update(); b = E.col[n].matrix_world @ Vector((-3.2 * Q if n == 's' else -4.2 * Q, 0, 0)); E.tira(E.cue[n], a, b, comba)
    def tira(E, c, a, b, comba=.1): a, b = np.array(a, float), np.array(b, float); u = np.linspace(0, 1, c.n + 1)[:, None]; P = a + (b - a) * u; P[:, 2] -= (comba * 4 * u * (1 - u))[:, 0]; c.o.por(P)
    def pesca(E, s, t, alza=10., mece=14., n='D'):
        """La cana en la mano de s, y la zanahoria balanceandose."""
        p = E.mano(s, n); g = s.raiz.rotation_euler.z; E.can.location = p; E.can.rotation_euler = (0, rad(-alza), g); E.hil.rotation_euler = (rad(mece * math.sin(t * 6)), rad(alza + .6 * mece * math.cos(t * 6)), 0)
    def sombrero(E, p, r=(0, 0, 0)):
        """El sombrero de paja, suelto, en p."""
        E.paj.parent = None; E.paj.location = p; E.paj.rotation_euler = tuple(rad(v) for v in r); E.paj.scale = (EC,) * 3
    def encara(E, o, p, e=1., dz=0.): c = E.cam.location; o.location = p; o.rotation_euler = (0, 0, math.atan2(c[1] - p[1], c[0] - p[0])); o.scale = (max(.001, e),) * 3
    def sobre(E, s, dz=.3): bpy.context.view_layer.update(); h = s.j['cab'].matrix_world @ Vector((0, 0, 0)); return (h.x, h.y, h.z + .5 + dz)
    def llora(E, t, k=1., n=8):
        """Lagrimas que saltan de los dos ojos y caen."""
        bpy.context.view_layer.update(); M = E.s.j['cab'].matrix_world; v = M.to_3x3()
        for i, o in enumerate(E.lags[:n]): u = (t * 1.5 + i / n) % 1; sg = (-1, 1)[i % 2]; p = M @ Vector((4.4 * Q, sg * 2.4 * Q, 3 * Q)); d = v @ Vector((.35, sg * .55, .9)); o.location = p + d * u * .6 - Vector((0, 0, 1.5 * u * u)); o.scale = (1.3 * k * min(1, 6 * u),) * 3; o.rotation_euler = (0, 0, M.to_euler().z)
