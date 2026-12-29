# Criaturas del juego con sus medidas y texturas reales, partidas por codos y rodillas y con cara movible.
import bpy, math, numpy as np
from mathutils import Vector
import mc
from mc import pieza, vacio, PI

Q = 1 / 16
rad = math.radians


def placa(nombre, w, h, mat, padre, loc, grosor=.35):
    """Pixel suelto de la cara: cajita fina con el pivote en su centro."""
    a, b = w * Q / 2, h * Q / 2; g = grosor * Q
    V = [(x, y, z) for x in (0, g) for y in (-a, a) for z in (-b, b)]
    F = [(4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(nombre); me.from_pydata(V, [], F); me.materials.append(mat); o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); o.parent = padre; o.location = loc; return o


class Ser:
    def en(s, x, y, z=0, giro=0): s.raiz.location = (x, y, z); s.raiz.rotation_euler = (0, 0, rad(giro))
    def ver(s, si):
        for o in [s.raiz] + list(s.raiz.children_recursive): o.hide_render = not si
        if si: s.arreglar()
    def arreglar(s): pass
    def gira(s, n, x=0, y=0, z=0):
        """x: inclinar de lado, y: positivo hacia delante, z: girar a su izquierda. En grados."""
        o = s.j[n]; o.rotation_euler = (rad(x), rad(y), rad(z))
    def pose(s, **k):
        """nombre=(delante, abrir, girar) en miembros; tor/cab=(delante, girar, lado)."""
        for n in s.miembros:
            v = k.get(n, 0); v = v if isinstance(v, tuple) else (v,); v = tuple(v) + (0,) * (3 - len(v)); sg = 1 if n.endswith('I') else -1
            s.j[n].rotation_euler = (rad(v[1]) * sg, -rad(v[0]), rad(v[2]) * sg)
        for n in ('tor', 'cab'):
            v = k.get(n, 0); v = v if isinstance(v, tuple) else (v,); v = tuple(v) + (0,) * (3 - len(v)); s.j[n].rotation_euler = (rad(v[2]), rad(v[0]), rad(v[1]))
        s.cad.location.z = s.alto + k.get('alto', 0) * Q; s.cad.rotation_euler = (0, rad(k.get('cuerpo', 0)), 0)


class Golem(Ser):
    """Golem de hierro. grietas: 0 a 3, con las texturas de grietas del propio juego."""
    miembros = ('braI', 'braD', 'antI', 'antD', 'musI', 'musD', 'panI', 'panD')
    def __init__(s, nombre='golem'):
        t = 'entity/iron_golem/iron_golem'; s.mats = []
        for k, g in enumerate((None, 'low', 'medium', 'high')):
            a = mc.capas(*([t] + ([t + '_crackiness_' + g] if g else []))).copy()
            if g: q = mc.pixeles(t + '_crackiness_' + g)[..., 3] > 40; a[q, :3] = a[q, :3] * .74
            a[12, 7:17] = a[11, 7:17]                                            # ceja y ojos pasan a ser piezas movibles
            for r in (13, 14):
                for c in (9, 10, 13, 14): a[r, c] = (38, 24, 26, 255)
            s.mats.append(mc.material(t, nombre='golem%d' % k, px=a, rug=.5, espec=.5))
        W = dict(tw=128, th=128); s.raiz = vacio(nombre); s.alto = 15 * Q; s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, s.alto)); s.j = {}; M = [s.mats[0]]; s.p = []
        def pz(n, cj, piv, padre): o = pieza(nombre + n, cj, M, piv, padre, **W); s.j[n] = o; s.p.append(o); return o
        tor = pz('tor', [(0, 40, -9, -18, -6, 18, 12, 11), (0, 70, -4.5, -6, -3, 9, 5, 6, {'inf': .5})], (0, 0, 0), s.cad)
        cab = pz('cab', [(0, 0, -4, -12, -5.5, 8, 10, 8), (24, 0, -1, -5, -7.5, 2, 4, 2)], (0, -16, -2), tor)
        for n, sg, u, v in (('D', -1, 60, 21), ('I', 1, 60, 58)):
            b = pz('bra' + n, [(u, v, -2, -2.5, -3, 4, 30, 6, {'corte': (0, 15)})], (11 * sg, -16, 0), tor)
            pz('ant' + n, [(u, v, -2, -15, -3, 4, 30, 6, {'corte': (15, 30)})], (0, 12.5, 0), b)
        for n, sg, u, v, e in (('D', -1, 37, 0, False), ('I', 1, 60, 0, True)):
            b = pz('mus' + n, [(u, v, -3.5 if sg < 0 else -2.5, -3, -3, 6, 16, 5, {'corte': (0, 9), 'espejo': e})], (4.5 * sg, 2, 0), s.cad)
            pz('pan' + n, [(u, v, -3.5 if sg < 0 else -2.5, -9, -3, 6, 16, 5, {'corte': (9, 16), 'espejo': e})], (0, 6, 0), b)
        s.manoI = vacio(nombre + 'manoI', s.j['antI'], (0, 0, -15 * Q)); s.manoD = vacio(nombre + 'manoD', s.j['antD'], (0, 0, -15 * Q))
        s.ojo = mc.liso(nombre + 'ojo', (205, 0, 45), .4, 3.); osc = mc.liso(nombre + 'ceja', (87, 64, 48), .8); piel = mc.liso(nombre + 'parp', (176, 152, 134), .7)
        X = 5.5 * Q; z = lambda r: (12 - r) * Q; y = lambda c: (c - 4) * Q
        s.pup = [placa(nombre + 'pup%d' % k, 1, 1, s.ojo, cab, (X, 0, 0)) for k in (0, 1)]; s.pc = [(X, y(1.5), z(6.5)), (X, y(6.5), z(6.5))]
        s.cej = [placa(nombre + 'cej%d' % k, 5.1, 1.1, osc, cab, (X, 0, 0), .9) for k in (0, 1)]; s.cc = [(X, y(1.5), z(4.5)), (X, y(6.5), z(4.5))]
        s.par = [placa(nombre + 'par%d' % k, 2.1, 1, piel, cab, (X, 0, 0), .5) for k in (0, 1)]; s.lc = [(X, y(2), z(5)), (X, y(6), z(5))]
        s.luz = None; s.cara()

    def grietas(s, n):
        for o in s.p: o.data.materials[0] = s.mats[n]

    def cara(s, mira=(0, 0), enfado=0., pena=0., parp=0., luz=3.):
        """mira: -1 a 1 (izquierda suya, arriba). enfado y pena giran las cejas. parp: 1 = ojos cerrados."""
        for k in (0, 1):
            sg = -1 if k == 0 else 1; x, y, z = s.pc[k]; c = (2 if k == 0 else 6)       # ojo de 2x2 pixeles
            s.pup[k].location = (x, (c - 4) * Q + max(-.5, min(.5, mira[0] * .5)) * Q, (12 - 6) * Q + max(-.5, min(.5, mira[1] * .5 - .25)) * Q); s.pup[k].hide_render = parp > .9
            x, y, z = s.cc[k]; s.cej[k].location = (x, y, z + (-.5 * enfado + .5 * pena) * Q); s.cej[k].rotation_euler.x = sg * (enfado * .30 - pena * .38)
            x, y, z = s.lc[k]; s.par[k].scale.z = max(.02, parp * 2.05); s.par[k].location = (x, y, z - parp * 1.02 * Q); s.par[k].hide_render = parp < .03
        n = s.ojo.node_tree.nodes['P']; n.inputs['Emission Strength'].default_value = luz


class Aldeano(Ser):
    miembros = ('braI', 'braD', 'antI', 'antD', 'musI', 'musD', 'cruz')
    def __init__(s, nombre, oficio=None, bioma='plains', esc=1., cabeza=1., cruzados=False, sombrero=True, zombi=False):
        v = 'zombie_villager' if zombi else 'villager'; L = ['entity/%s/%s' % (v, v), 'entity/%s/type/%s' % (v, bioma)] + (['entity/%s/profession/%s' % (v, oficio)] if oficio else []); a = mc.capas(*L)
        lisa = a.copy(); lisa[13, 9:15] = lisa[12, 9:15]; lisa[14, 9:15] = lisa[12, 9:15]
        m = mc.material(L[0], nombre='%s_%s_%s' % ('zombi' if zombi else 'aldeano', oficio, bioma), px=lisa, rug=.85); M = [m]
        s.raiz = vacio(nombre); s.raiz.scale = (esc,) * 3; s.alto = 12 * Q; s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, s.alto)); s.j = {}
        def pz(n, cj, piv, padre): o = pieza(nombre + n, cj, M, piv, padre); s.j[n] = o; return o
        tor = pz('tor', [(16, 20, -4, -12, -3, 8, 12, 6), (0, 38, -4, -12, -3, 8, 20, 6, {'inf': .5})], (0, 0, 0), s.cad)
        ca = [(0, 0, -4, -10, -4, 8, 10, 8), (24, 0, -1, -3, -6, 2, 4, 2)]
        if oficio and sombrero: ca += [(32, 0, -4, -10, -4, 8, 10, 8, {'inf': .51})]
        cab = pz('cab', ca, (0, -12, 0), tor); cab.scale = (cabeza,) * 3
        if oficio in ('farmer', 'fisherman', 'shepherd', 'butcher') and sombrero:
            V, U = mc.caja_mob(30, 47, -8, -8, -.5, 16, 16, 1, 64, 64); W = V.copy(); W[:, 0] = V[:, 2]; W[:, 2] = V[:, 0]; W[:, 2] += 6 * Q; mc.objeto(nombre + 'ala', W.reshape(-1, 4, 3)[:, ::-1].reshape(-1, 3), U.reshape(-1, 4, 2)[:, ::-1].reshape(-1, 2), [0] * 6, M, cab)
        cz = pz('cruz', [(44, 22, -8, -2, -2, 4, 8, 4), (44, 22, 4, -2, -2, 4, 8, 4, {'espejo': True}), (40, 38, -4, 2, -2, 8, 4, 4)], (0, -9, -1), tor)
        for n, sg in (('D', -1), ('I', 1)):
            b = pz('bra' + n, [(44, 22, -2, -2, -2, 4, 12 if zombi else 8, 4, {'espejo': sg > 0, 'corte': (0, 6 if zombi else 8)})], (6 * sg, -9.5, 0), tor)
            if zombi: pz('ant' + n, [(44, 22, -2, -6, -2, 4, 12, 4, {'espejo': sg > 0, 'corte': (6, 12), 'inf': -.03})], (0, 4, 0), b)
            else: pz('ant' + n, [(44, 22, -2, -2, -2, 4, 8, 4, {'espejo': sg > 0, 'corte': (2, 6), 'inf': -.05}), (0, 8, -1.8, 4, -1.8, 4, 3, 4, {'inf': -.15})], (0, 5.5, 0), b)
            pz('mus' + n, [(0, 22, -2, 0, -2, 4, 12, 4, {'espejo': sg > 0})], (2 * sg, 0, 0), s.cad)
        s.manoI = vacio(nombre + 'manoI', s.j['antI'], (0, 0, -6 * Q)); s.manoD = vacio(nombre + 'manoD', s.j['antD'], (0, 0, -6 * Q)); s.cruzados = cruzados
        C = ((236, 232, 226), (176, 22, 26), (44, 40, 16), (112, 156, 62), (34, 44, 16)) if zombi else ((250, 250, 250), (0, 150, 24), (52, 36, 22), (183, 126, 102), (110, 58, 50))
        bl = mc.liso(nombre + 'bl', C[0], .4, .15); vd = mc.liso(nombre + 'vd', C[1], .3, .6 if zombi else .1); ce = mc.liso(nombre + 'ce', C[2], .8); pi = mc.liso(nombre + 'pi', C[3], .85); bo = mc.liso(nombre + 'bo', C[4], .8)
        X = 4 * Q; s.bl, s.vd, s.cej, s.par = [], [], [], []
        for k, c in ((0, 2), (1, 6)):                                             # ojos de 2 pixeles, como en el juego
            s.bl.append(placa(nombre + 'bl', 2, 1, bl, cab, (X, (c - 4) * Q, 3.5 * Q), .12)); s.vd.append(placa(nombre + 'vd', 1, 1, vd, cab, (X, 0, 0), .2))
            s.cej.append(placa(nombre + 'cj', 3.05, 1, ce, cab, (X, 0, 0), .45)); s.par.append(placa(nombre + 'pr', 2.1, 1, pi, cab, (X, (c - 4) * Q, 4 * Q), .3))
        s.boca = placa(nombre + 'boca', 4.2, 1, bo, cab, (X, 0, 1.4 * Q), .15); s.cara(); s.arreglar()

    def arreglar(s):
        for n in ('braI', 'braD', 'antI', 'antD'): s.j[n].hide_render = s.cruzados
        s.j['cruz'].hide_render = not s.cruzados

    def pose(s, **k):
        k.setdefault('cruz', 43); super().pose(**k)

    def cara(s, mira=(0, 0), susto=0., pena=0., enfado=0., parp=0., boca=0.):
        """susto agranda los ojos y sube las cejas; pena las inclina."""
        for k, c in ((0, 2), (1, 6)):
            sg = -1 if k == 0 else 1; al = 1 + 1.15 * susto; zc = (3.5 + .25 * susto) * Q
            s.bl[k].scale = (1, 1, al); s.bl[k].location.z = zc
            dentro = .5 if k == 0 else -.5; s.vd[k].location = (4 * Q, (c - 4 + max(-.5, min(.5, dentro * (1 - min(1, abs(mira[0]))) + mira[0] * .5))) * Q, zc + mira[1] * .5 * susto * Q); s.vd[k].scale = (1, 1, min(al, 1.35) if susto > .2 else 1)
            s.cej[k].location = (4 * Q, (c - 4 + (.5 if k == 0 else -.5)) * Q, (4.5 + 1.3 * susto + .35 * pena - .15 * enfado) * Q); s.cej[k].rotation_euler.x = sg * (.42 * enfado - .42 * pena - .12 * susto)
            s.par[k].scale.z = max(.02, parp * (al + .1)); s.par[k].location.z = zc + (al / 2 - parp * al / 2) * Q; s.par[k].hide_render = parp < .04
        s.boca.hide_render = boca < .05; s.boca.scale = (1, .75 + .25 * boca, max(.1, boca * 1.8)); s.boca.location.z = (1.2 - .4 * boca) * Q
