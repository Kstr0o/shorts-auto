# Zombi, creeper, cerdo y saqueador del juego, y el tinte de golpe (rojo) o de explosion (blanco).
import bpy, math
import mc, seres
from mc import pieza, vacio, lin
from seres import Ser, Q, placa


def tenible(m):
    """El material se mezcla con el color del objeto segun su alfa: 1 = textura normal, 0 = color liso."""
    t = m.node_tree; p = t.nodes['P']; i = t.nodes.new('ShaderNodeObjectInfo'); f = t.nodes.new('ShaderNodeMath'); f.operation = 'SUBTRACT'; f.inputs[0].default_value = 1; t.links.new(i.outputs['Alpha'], f.inputs[1])
    x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; a, b, o = x.inputs[6], x.inputs[7], x.outputs[2]; c = p.inputs['Base Color']; t.links.new(f.outputs[0], x.inputs[0]); t.links.new(i.outputs['Color'], b)
    if c.links: t.links.new(c.links[0].from_socket, a)
    else: a.default_value = c.default_value
    t.links.new(o, c); t.links.new(o, p.inputs['Emission Color']); e = p.inputs['Emission Strength']; m['e0'] = e.default_value if not e.links else 0.
    s = t.nodes.new('ShaderNodeMath'); s.operation = 'MAXIMUM'; s.inputs[1].default_value = m['e0']; g = t.nodes.new('ShaderNodeMath'); g.operation = 'MULTIPLY'; g.inputs[1].default_value = .55; t.links.new(f.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], s.inputs[0]); t.links.new(s.outputs[0], e); return m
def tinte(s, rgb=(255, 40, 40), k=0.):
    c = (*lin(rgb), 1 - k)
    for o in s.raiz.children_recursive:
        if o.type == 'MESH': o.color = c
def tenir(s):
    """Prepara una criatura para tinte()."""
    for m in {m for o in s.raiz.children_recursive if o.type == 'MESH' for m in o.data.materials}:
        if 'e0' not in m: tenible(m)
    tinte(s); return s
def muere(s, u, giro=90.):
    """La muerte del juego: roja y de lado en un segundo. u en segundos; despues toca el humo."""
    k = max(0., min(1., u / .55)); k = math.sqrt(k); s.cad.rotation_euler.x = 0; s.raiz.rotation_euler.x = math.radians(giro) * k; tinte(s, (255, 30, 30), .45 if 0 <= u else 0.)


class Humano(Ser):
    """Cuerpo de jugador: zombi, saqueador... con codos, rodillas, ojos y cejas."""
    miembros = ('braI', 'braD', 'antI', 'antD', 'musI', 'musD', 'panI', 'panD')
    def __init__(s, nombre, tex, ojo=(14, 16, 12), ceja=(38, 62, 26), illager=False):
        a = mc.pixeles(tex).copy()
        if not illager: a[12, 8:16] = a[11, 8:16]
        M = [mc.material(tex, nombre=nombre, px=a, rug=.85)]; s.raiz = vacio(nombre); s.alto = 12 * Q; s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, s.alto)); s.j = {}; H = 10 if illager else 8
        def pz(n, cj, piv, padre): o = pieza(nombre + n, cj, M, piv, padre); s.j[n] = o; return o
        if illager: tor = pz('tor', [(16, 20, -4, -12, -3, 8, 12, 6), (0, 38, -4, -12, -3, 8, 20, 6, {'inf': .5})], (0, 0, 0), s.cad); cab = pz('cab', [(0, 0, -4, -10, -4, 8, 10, 8), (24, 0, -1, -3, -6, 2, 4, 2)], (0, -12, 0), tor); bu, bv, pu, pv = 40, 46, 0, 22
        else: tor = pz('tor', [(16, 16, -4, -12, -2, 8, 12, 4)], (0, 0, 0), s.cad); cab = pz('cab', [(0, 0, -4, -8, -4, 8, 8, 8)], (0, -12, 0), tor); bu, bv, pu, pv = 40, 16, 0, 16
        for n, sg in (('D', -1), ('I', 1)):
            e = {'espejo': sg > 0}; b = pz('bra' + n, [(bu, bv, -3 if sg < 0 else -1, -2, -2, 4, 12, 4, {'corte': (0, 6), **e})], (5 * sg, -10, 0), tor); pz('ant' + n, [(bu, bv, -3 if sg < 0 else -1, -6, -2, 4, 12, 4, {'corte': (6, 12), 'inf': -.03, **e})], (0, 4, 0), b)
            b = pz('mus' + n, [(pu, pv, -2, 0, -2, 4, 12, 4, {'corte': (0, 6), **e})], (2 * sg, 0, 0), s.cad); pz('pan' + n, [(pu, pv, -2, -6, -2, 4, 12, 4, {'corte': (6, 12), 'inf': -.03, **e})], (0, 6, 0), b)
        s.manoI = vacio(nombre + 'manoI', s.j['antI'], (0, Q, -6 * Q)); s.manoD = vacio(nombre + 'manoD', s.j['antD'], (0, -Q, -6 * Q)); X = 4 * Q; s.zo = 3.5 if not illager else 3.
        s.ojo = [] if illager else [placa(nombre + 'ojo%d' % k, 2, 1, mc.liso(nombre + 'oj', ojo, .9), cab, (X, (c - 4) * Q, 3.5 * Q), .1) for k, c in ((0, 2), (1, 6))]
        s.cej = [] if illager else [placa(nombre + 'cej%d' % k, 2.8, .8, mc.liso(nombre + 'ce', ceja, .9), cab, (X, 0, 0), .4) for k in (0, 1)]; s.boca = placa(nombre + 'boca', 2.6, 1, mc.liso(nombre + 'bo', (30, 14, 12), .9), cab, (X, 0, 1.5 * Q), .12); s.cara()
    def cara(s, susto=0., pena=0., enfado=0., parp=0., boca=0., mira=0.):
        s.boca.hide_render = boca < .05; s.boca.scale = (1, .8 + .2 * boca, max(.1, boca * 1.9))
        for k, c in ((0, 2), (1, 6)) if s.ojo else ():
            sg = -1 if k == 0 else 1; al = (1 + .9 * susto) * max(.10, 1 - parp); s.ojo[k].scale = (1, 1, al); s.ojo[k].location.y = (c - 4 + mira * .5) * Q; s.ojo[k].location.z = (3.5 + .2 * susto) * Q
            s.cej[k].location = (4 * Q, (c - 4) * Q, (4.6 + .9 * susto + .25 * pena - .2 * enfado) * Q); s.cej[k].rotation_euler.x = sg * (.36 * enfado - .40 * pena)
    def zombi(s, t=0., **k):
        """Brazos al frente, como anda el zombi."""
        w = math.sin(t * 2.2); d = dict(braI=(88 + 3 * w, -4), braD=(88 - 3 * w, -4), antI=4, antD=4); d.update(k); s.pose(**d)


class Creeper(Ser):
    miembros = ('p0', 'p1', 'p2', 'p3')
    def __init__(s, nombre='creeper'):
        t = 'entity/creeper/creeper'; M = [mc.material(t, nombre=nombre, rug=.85)]; W = dict(tw=64, th=32); s.raiz = vacio(nombre); s.alto = 6 * Q; s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, s.alto)); s.j = {}
        def pz(n, cj, piv, padre): o = pieza(nombre + n, cj, M, piv, padre, **W); s.j[n] = o; return o
        tor = pz('tor', [(16, 16, -4, -12, -2, 8, 12, 4)], (0, 0, 0), s.cad); cab = pz('cab', [(0, 0, -4, -8, -4, 8, 8, 8)], (0, -12, 0), tor)
        for k, (x, z) in enumerate(((-2, 4), (2, 4), (-2, -4), (2, -4))): pz('p%d' % k, [(0, 16, -2, 0, -2, 4, 6, 4)], (x, 0, z), s.cad)
        ver = mc.liso(nombre + 'par', (86, 160, 78), .9); osc = mc.liso(nombre + 'cej', (34, 92, 34), .9); X = 4 * Q
        s.par = [placa(nombre + 'par%d' % k, 2.05, 1, ver, cab, (X, 0, 0), .12) for k in (0, 1)]; s.cej = [placa(nombre + 'cej%d' % k, 2.6, .7, osc, cab, (X, 0, 0), .4) for k in (0, 1)]; s.cara()
    def cara(s, parp=0., pena=0., enfado=0.):
        """Los ojos son los de la textura (filas 2 y 3); solo se mueven parpados y cejas."""
        for k, c in ((0, 2), (1, 6)):
            sg = -1 if k == 0 else 1; s.par[k].hide_render = parp < .05; s.par[k].scale = (1, 1, max(.05, 2 * parp)); s.par[k].location = (4 * Q, (c - 4) * Q, (6 - parp) * Q)
            s.cej[k].hide_render = pena + enfado < .05; s.cej[k].location = (4 * Q, (c - 4) * Q, (6.45 + .2 * pena - .2 * enfado) * Q); s.cej[k].rotation_euler.x = sg * (.36 * enfado - .42 * pena)
    def anda(s, f, k=1.): w = 34 * k * math.sin(f); s.pose(p0=w, p1=-w, p2=-w, p3=w)


class Cerdo(Ser):
    miembros = ('p0', 'p1', 'p2', 'p3')
    def __init__(s, nombre='cerdo'):
        t = 'entity/pig/temperate_pig'; M = [mc.material(t, nombre=nombre, rug=.8)]; s.raiz = vacio(nombre); s.alto = 6 * Q; s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, s.alto)); s.j = {}
        def pz(n, cj, piv, padre): o = pieza(nombre + n, cj, M, piv, padre); s.j[n] = o; return o
        s.j['tor'] = vacio(nombre + 'tor', s.cad); c = pieza(nombre + 'cu', [(28, 8, -5, -10, -7, 10, 16, 8)], M, (0, -7, 2), s.j['tor']); c.rotation_euler.y = math.pi / 2; pz('cab', [(0, 0, -4, -4, -8, 8, 8, 8), (16, 16, -2, 0, -9, 4, 3, 1)], (0, -6, -6), s.j['tor'])
        for k, (x, z) in enumerate(((-3, 7), (3, 7), (-3, -5), (3, -5))): pz('p%d' % k, [(0, 16, -2, 0, -2, 4, 6, 4)], (x, 0, z), s.cad)
    def cara(s, **k): pass
