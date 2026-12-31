# Gato, caballo y dragon del juego, con sus cajas y texturas, mas ojos y dientes que se leen en el movil.
import bpy, math, numpy as np
import mc, efectos as fx
from mc import pieza, vacio, objeto
from seres import Ser, Q, rad, placa
from miedo import cajas

TEX_GATO = 'entity/cat/%s'; TEX_CABALLO = 'entity/horse/horse_brown'; TEX_DRAGON = 'entity/enderdragon/dragon'


class Gato(Ser):
    def __init__(s, nombre, piel='tabby', iris=(96, 190, 70)):
        M = [mc.material(TEX_GATO % piel, nombre='gato_' + piel, rug=.9)]; W = dict(tw=64, th=32); s.raiz = vacio(nombre); s.cad = vacio(nombre + 'cad', s.raiz); s.j = {}; s.j['tor'] = vacio(nombre + 'tor', s.cad)
        def pz(n, cj, piv, padre=None): o = pieza(nombre + n, cj, M, piv, padre or s.j['tor'], **W); s.j[n] = o; return o
        s.alto = 9 * Q; pz('cu', [(20, 0, -2, 3, -8, 4, 16, 6)], (0, -3, -10)).rotation_euler.y = math.pi / 2          # el cuerpo del modelo va tumbado
        cab = pz('cab', [(0, 0, -2.5, -2, -3, 5, 4, 5), (0, 24, -1.5, 0, -4, 3, 2, 2), (0, 10, -2, -3, 0, 1, 1, 2), (6, 10, 1, -3, 0, 1, 1, 2)], (0, 0, -9))
        pz('c1', [(0, 15, -.5, 0, 0, 1, 8, 1)], (0, 0, 8)); pz('c2', [(4, 15, -.5, 0, 0, 1, 8, 1)], (0, 8, 0), s.j['c1'])
        for k, (x, z) in enumerate(((-1.2, -5), (1.2, -5), (-1.1, 5), (1.1, 5))): pz('p%d' % k, [(40, 0, -1, 0, 0, 2, 10, 2)] if k < 2 else [(8, 13, -1, 0, 1, 2, 6, 2)], (x, -1 if k < 2 else 3, z))
        bl, ne, iv = mc.liso('gatobl', (250, 250, 246), .3, .25), mc.liso('gatone', (12, 12, 12), .3), mc.liso('gatoiris%d' % iris[0], iris, .3, .3)
        s.oj = []
        for k in (-1, 1): s.oj += [placa(nombre + 'ob%d' % k, 1.5, 1.4, bl, cab, (3 * Q, 1.35 * k * Q, .75 * Q), .12), placa(nombre + 'oi%d' % k, 1.1, 1.2, iv, cab, (3 * Q, 1.25 * k * Q, .75 * Q), .2), placa(nombre + 'on%d' % k, .5, 1.1, ne, cab, (3 * Q, 1.2 * k * Q, .75 * Q), .28)]
        s.pose()
    def cara(s, **k): pass
    def pose(s, abre=0., f=0., k=0., cab=(0, 0), cola=(40, 30), giro=(0, 0, 0), aplasta=0., **_):
        """abre: patas en aspa, como cuando cae; f, k: fase y zancada; giro: del cuerpo entero; aplasta: 0 a 1."""
        s.cad.location.z = s.alto * (1 - .75 * aplasta); s.cad.scale = (1 + .35 * aplasta, 1 + .35 * aplasta, 1 - .55 * aplasta); s.cad.rotation_euler = tuple(rad(q) for q in giro)
        for n in range(4):
            sg = -1 if n % 2 == 0 else 1; d = 1 if n < 2 else -1; w = math.sin(f + (0, math.pi, math.pi, 0)[n]) * k; v = math.sin(f * 1.3 + n * 1.9) * abre; s.j['p%d' % n].rotation_euler = (rad(sg * (62 + 16 * v) * abre), rad(-(44 * d + 18 * v) * abre - 34 * w), 0)
        s.j['cab'].rotation_euler = (0, rad(cab[0]), rad(cab[1])); s.j['c1'].rotation_euler = (0, rad(cola[0] + 50 * abre), rad(14 * math.sin(f * .9) * abre)); s.j['c2'].rotation_euler = (0, rad(cola[1] * (1 - abre)), 0)


class Caballo(Ser):
    """alza: grados que baja el cuello; mastica: 0 a 1, abre la boca; orejas: grados hacia atras."""
    def __init__(s, nombre='caballo', esc=1.):
        M = [mc.material(TEX_CABALLO, nombre=nombre, rug=.85)]; s.raiz = vacio(nombre); s.raiz.scale = (esc,) * 3; s.cad = vacio(nombre + 'cad', s.raiz); s.alto = 13 * Q; s.j = {}
        def pz(n, cj, piv, padre=None): o = pieza(nombre + n, cj, M, piv, padre or s.cad); s.j[n] = o; return o
        pz('tor', [(0, 32, -5, -8, -17, 10, 10, 22, {'inf': .05})], (0, 0, 5)); cue = pz('cue', [(0, 35, -2.05, -6, -2, 4, 12, 7), (56, 36, -1, -11, 5.01, 2, 16, 2)], (0, -7, -12))
        cab = pz('cab', [(0, 13, -3, -5, -2, 6, 5, 7), (0, 25, -2, -5, -7, 4, 5, 5)], (0, -6, 0), cue)
        for n, x in (('oD', -2.55), ('oI', .55)): pz(n, [(19, 16, x, -3, 0, 2, 3, 1)], (0, -4, 4), cab)
        for k, (x, z) in enumerate(((-4, -12), (4, -12), (-4, 7), (4, 7))): pz('p%d' % k, [(48, 21, -1 if x < 0 else -3, -1, -1.9 if z < 0 else -1, 4, 11, 4, {'espejo': x > 0})], (x, 3, z))
        pz('cola', [(42, 36, -1.5, 0, 0, 3, 14, 4)], (0, -5, 7), s.j['tor'])
        di, bo, bl, ne, pi = mc.liso(nombre + 'di', (244, 238, 214), .4, .1), mc.liso(nombre + 'bo', (120, 40, 44), .7), mc.liso(nombre + 'bl', (250, 250, 250), .3, .25), mc.liso(nombre + 'ne', (16, 12, 10), .3), mc.liso(nombre + 'pi', (112, 70, 40), .9)
        s.j['jaw'] = vacio(nombre + 'jaw', cab, (2 * Q, 0, .2 * Q)); placa(nombre + 'ja', 3.6, 1.2, pi, s.j['jaw'], (0, 0, -.6 * Q), 4.8); placa(nombre + 'jb', 3., .3, bo, s.j['jaw'], (.2 * Q, 0, .1 * Q), 4.3); placa(nombre + 'jd', 2.6, .9, di, s.j['jaw'], (3.9 * Q, 0, .5 * Q), .7); placa(nombre + 'jd2', 2.6, .9, di, cab, (6.0 * Q, 0, .1 * Q), .7)
        s.ob, s.on, s.pa = [], [], []
        for k in (-1, 1): s.ob.append(placa(nombre + 'ob%d' % k, .5, 2., bl, cab, (-.9 * Q, 3.1 * k * Q, 3.2 * Q), 2.6)); s.on.append(placa(nombre + 'on%d' % k, .5, 1.3, ne, cab, (.2 * Q, 3.3 * k * Q, 3. * Q), 1.3)); s.pa.append(placa(nombre + 'pa%d' % k, .8, 1.1, pi, cab, (-1.1 * Q, 3.3 * k * Q, 4. * Q), 3.))
        s.pose()
    def cara(s, sueno=.6, **k):
        for o in s.pa: o.location.z = (4.6 - .9 * sueno) * Q
    def pose(s, cue=30., cab=0., gira=0., mastica=0., p0=0., p1=0., p2=0., p3=0., cola=(20, 0), orejas=0., alto=0., cuerpo=0., **_):
        s.cad.location.z = s.alto + alto * Q; s.cad.rotation_euler = (0, rad(-cuerpo), 0); s.j['cue'].rotation_euler = (0, rad(cue), rad(gira)); s.j['cab'].rotation_euler = (0, rad(cab), rad(gira * .5)); s.j['jaw'].rotation_euler = (0, rad(26 * mastica), 0); s.j['cola'].rotation_euler = (rad(cola[1]), rad(cola[0]), 0)
        for n, a in zip(range(4), (p0, p1, p2, p3)): s.j['p%d' % n].rotation_euler = (0, -rad(a), 0)
        for n in ('oD', 'oI'): s.j[n].rotation_euler = (0, -rad(orejas), 0)


class Dragon(Ser):
    """El dragon del juego. cue: grados de cada tramo de cuello; jaw: grados de boca; ala: grados que suben las alas; plie: las recoge hacia atras."""
    N, C = 5, 8
    def __init__(s, nombre='dragon', esc=1.):
        M = [mc.material(TEX_DRAGON, nombre=nombre, rug=.7)]; W = dict(tw=256, th=256); s.raiz = vacio(nombre); s.raiz.scale = (esc,) * 3; s.cad = vacio(nombre + 'cad', s.raiz); s.alto = 44 * Q; s.j = {}
        def pz(n, cj, piv, padre): o = pieza(nombre + n, cj, M, piv, padre, **W); s.j[n] = o; return o
        tor = pz('tor', [(0, 0, -12, -12, -16, 24, 24, 64)] + [(220, 53, -1, -18, z, 2, 6, 12) for z in (-10, 10, 30)], (0, 0, 0), s.cad); p = tor
        for k in range(s.N): p = pz('n%d' % k, [(192, 104, -5, -5, -10, 10, 10, 10), (48, 0, -1, -9, -8, 2, 4, 6)], (0, -4, -14) if k == 0 else (0, 0, -9), p)
        cab = pz('cab', [(176, 44, -6, -1, -24, 12, 5, 16), (112, 30, -8, -8, -10, 16, 16, 16), (0, 0, -5, -12, -4, 2, 4, 6, {'espejo': True}), (0, 0, 3, -12, -4, 2, 4, 6), (112, 0, -5, -3, -22, 2, 2, 4, {'espejo': True}), (112, 0, 3, -3, -22, 2, 2, 4)], (0, 0, -14), p); jaw = pz('jaw', [(176, 65, -6, 0, -16, 12, 4, 16)], (0, 4, -8), cab)
        p = tor
        for k in range(s.C): p = pz('t%d' % k, [(192, 104, -5, -5, 0, 10, 10, 10), (48, 0, -1, -9, 2, 2, 4, 6)], (0, -2, 46) if k == 0 else (0, 0, 9), p); p.scale = (1, .93, .93)
        for n, sg in (('I', 1), ('D', -1)):
            e = {'espejo': sg > 0}; x = 0 if sg > 0 else -56; a = pz('al' + n, [(112, 88, x, -4, -4, 56, 8, 8, e), (-56, 88, x, 0, 2, 56, 0, 56, e)], (12 * sg, -7, 2), tor); pz('pu' + n, [(112, 136, x, -2, -2, 56, 4, 4, e), (-56, 144, x, 0, 2, 56, 0, 56, e)], (56 * sg, 0, 0), a)
            f = pz('f' + n, [(112, 104, -4, -4, -4, 8, 24, 8, e)], (12 * sg, 8, 2), s.cad); f = pz('g' + n, [(226, 138, -3, -1, -3, 6, 24, 6, e)], (0, 20, -1), f); pz('h' + n, [(144, 104, -4, 0, -12, 8, 4, 16, e)], (0, 23, 0), f)
            f = pz('q' + n, [(0, 0, -8, -4, -8, 16, 32, 16, e)], (16 * sg, 2, 40), s.cad); f = pz('r' + n, [(196, 0, -6, -2, 0, 12, 32, 12, e)], (0, 32, -4), f); pz('s' + n, [(112, 0, -9, 0, -20, 18, 6, 24, e)], (0, 31, 4), f)
        mo, bl, ne, di = mc.liso(nombre + 'mo', (206, 70, 255), .4, 5.), mc.liso(nombre + 'bl', (250, 214, 255), .3, 7.), mc.liso(nombre + 'ce', (14, 12, 16), .8), mc.liso(nombre + 'di', (238, 232, 218), .4, .25)
        s.oj, s.ce = [], []
        for k in (-1, 1): s.oj += [placa(nombre + 'oj%d' % k, 4.6, 3.2, mo, cab, (10 * Q, 4.6 * k * Q, 4. * Q), .5), placa(nombre + 'op%d' % k, 1.6, 2.4, bl, cab, (10.4 * Q, 3.7 * k * Q, 3.8 * Q), .5)]; s.ce.append(placa(nombre + 'ce%d' % k, 7., 2., ne, cab, (10 * Q, 4.6 * k * Q, 6.4 * Q), 1.8))
        L = lambda z, h: [(23.4 * Q, y * Q, z * Q, .9 * Q, 1.5 * Q, h * Q) for y in (-4.6, -1.6, 1.6, 4.6)] + [((23.4 - 3.4 * i) * Q, 5.6 * sg * Q, z * Q, 1.4 * Q, .8 * Q, h * Q) for i in range(1, 4) for sg in (-1, 1)]
        o = cajas(nombre + 'd1', L(-5., 2.6), [di]); o.parent = cab; o = cajas(nombre + 'd2', [(a - 8 * Q, b, .9 * Q, *q) for a, b, _, *q in L(0, 2.2)], [di]); o.parent = jaw; s.boca = vacio(nombre + 'boca', cab, (14 * Q, 0, -4.5 * Q)); s.pose(); s.cara()
    def cara(s, enfado=1., parp=0., **k):
        for sg, o in zip((-1, 1), s.ce): o.rotation_euler.x = rad(20 * enfado * sg); o.location.z = (6.4 - .8 * enfado - 2.6 * parp) * Q
    def pose(s, cue=(-34, -30, 6, 34, 34), gira=0., cab=0., cabz=0., jaw=0., ala=34., punta=30., plie=20., pata=0., cola=0., alto=0., cuerpo=0., **_):
        """cue: negativo sube, positivo baja."""
        s.cad.location.z = s.alto + alto * Q; s.cad.rotation_euler = (0, rad(-cuerpo), 0)
        for k in range(s.N): s.j['n%d' % k].rotation_euler = (0, rad(cue[k]), rad(gira / s.N))
        s.j['cab'].rotation_euler = (0, rad(cab), rad(cabz)); s.j['jaw'].rotation_euler = (0, rad(jaw), 0)
        for k in range(s.C): s.j['t%d' % k].rotation_euler = (0, -rad(5 if k < 3 else -4), rad(cola * math.sin(k * .7 + 1)))
        for n, sg in (('I', 1), ('D', -1)):
            s.j['al' + n].rotation_euler = (rad(ala * sg), 0, rad(plie * sg)); s.j['pu' + n].rotation_euler = (rad(-punta * sg), 0, rad(plie * .6 * sg))
            s.j['f' + n].rotation_euler = (0, rad(-28 + pata), 0); s.j['g' + n].rotation_euler = (0, rad(48 - pata), 0); s.j['h' + n].rotation_euler = (0, rad(-20), 0)
            s.j['q' + n].rotation_euler = (0, rad(-52 + pata), 0); s.j['r' + n].rotation_euler = (0, rad(74 - pata), 0); s.j['s' + n].rotation_euler = (0, rad(-22), 0)
