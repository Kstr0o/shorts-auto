# Zombi, creeper, cerdo, saqueador, enderman y perro del juego, y el tinte de golpe (rojo) o de explosion (blanco).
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


class Jugador(Humano):
    """Steve: el cuerpo del jugador con ojos y cejas que se mueven."""
    def __init__(s, nombre='steve', tex='entity/player/wide/steve'):
        s.iris = None; super().__init__(nombre, tex, ojo=(250, 250, 250), ceja=(40, 26, 12)); iv = mc.liso(nombre + 'iris', (74, 54, 138), .5, .1); pa = mc.liso(nombre + 'parp', (178, 128, 100), .85); cab = s.j['cab']
        s.iris = [placa(nombre + 'iris%d' % k, 1, 1, iv, cab, (4 * Q, 0, 0), .2) for k in (0, 1)]; s.par = [placa(nombre + 'par%d' % k, 2.1, 1, pa, cab, (4 * Q, 0, 0), .3) for k in (0, 1)]; s.cara()
    def cara(s, susto=0., pena=0., enfado=0., parp=0., boca=0., mira=0.):
        super().cara(susto=susto, pena=pena, enfado=enfado, boca=boca)
        if not s.iris: return
        for k, c in ((0, 2), (1, 6)):
            al = 1 + .9 * susto; zc = (3.5 + .2 * susto) * Q; d = .5 if k == 0 else -.5; s.iris[k].location = (4 * Q, (c - 4 + max(-.5, min(.5, d * (1 - min(1, abs(mira))) + mira * .5))) * Q, zc); s.iris[k].scale.z = min(al, 1.35)
            s.par[k].scale.z = max(.02, parp * (al + .1)); s.par[k].location = (4 * Q, (c - 4) * Q, zc + (al / 2 - parp * al / 2) * Q); s.par[k].hide_render = parp < .04
    def agachado(s, k=1., **p):
        """Postura de ir en silencio (mayusculas del juego): tronco adelante, piernas flexionadas."""
        d = dict(tor=(28 * k, 0), cab=(-24 * k, 0), musI=(14 * k, 2), musD=(14 * k, 2), panI=-20 * k, panD=-20 * k, alto=-1.6 * k); d.update(p); s.pose(**d)


class Warden(Ser):
    """Medidas y texturas del juego (128x128). late(k): brillo del corazon; antenas(g): giro de las antenas."""
    miembros = ('braI', 'braD', 'antI', 'antD', 'musI', 'musD')
    def __init__(s, nombre='warden'):
        t = 'entity/warden/warden'; m = mc.material(t, nombre=nombre, rug=.75); s.m = m; W = dict(tw=128, th=128); s.raiz = vacio(nombre); s.alto = 21 * Q; s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, s.alto)); s.j = {}; M = [m]
        a = m.node_tree; p = a.nodes['P']; suma = None
        for n, tex in (('bio', t + '_bioluminescent_layer'), ('cor', t + '_heart'), ('pun', t + '_pulsating_spots_1')):
            i = a.nodes.new('ShaderNodeTexImage'); i.image = mc.imagen('warden_' + n, mc.pixeles(tex)); i.interpolation = 'Closest'; v = a.nodes.new('ShaderNodeValue'); v.name = n; v.outputs[0].default_value = 1.
            q = a.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; a.links.new(i.outputs[1], q.inputs[0]); a.links.new(v.outputs[0], q.inputs[1]); e = a.nodes.new('ShaderNodeVectorMath'); e.operation = 'SCALE'; a.links.new(i.outputs[0], e.inputs[0]); a.links.new(q.outputs[0], e.inputs['Scale'])
            if suma is None: suma = e
            else: r = a.nodes.new('ShaderNodeVectorMath'); r.operation = 'ADD'; a.links.new(suma.outputs[0], r.inputs[0]); a.links.new(e.outputs[0], r.inputs[1]); suma = r
        a.links.new(suma.outputs[0], p.inputs['Emission Color']); [a.links.remove(l) for l in list(p.inputs['Emission Strength'].links)]; p.inputs['Emission Strength'].default_value = 1.
        def pz(n, cj, piv, padre): o = pieza(nombre + n, cj, M, piv, padre, **W); s.j[n] = o; return o
        tor = pz('tor', [(0, 0, -9, -13, -4, 18, 21, 11)], (0, 0, 0), s.cad); s.cos = [pz('cosD', [(90, 11, -2, -11, -.1, 9, 21, 0)], (-7, -2, -4), tor), pz('cosI', [(90, 11, -7, -11, -.1, 9, 21, 0, {'espejo': True})], (7, -2, -4), tor)]
        cab = pz('cab', [(0, 32, -8, -16, -5, 16, 16, 10)], (0, -13, 0), tor); s.ant = [pz('tenD', [(52, 32, -16, -13, 0, 16, 16, 0)], (-8, -12, 0), cab), pz('tenI', [(58, 0, 0, -13, 0, 16, 16, 0)], (8, -12, 0), cab)]
        for n, sg, u, v in (('D', -1, 44, 50), ('I', 1, 0, 58)): b = pz('bra' + n, [(u, v, -4, 0, -4, 8, 28, 8, {'corte': (0, 14)})], (13 * sg, -13, 1), tor); pz('ant' + n, [(u, v, -4, -14, -4, 8, 28, 8, {'corte': (14, 28), 'inf': -.04})], (0, 14, 0), b)
        pz('musD', [(76, 48, -3.1, 0, -3, 6, 13, 6)], (-5.9, 8, 0), s.cad); pz('musI', [(76, 76, -2.9, 0, -3, 6, 13, 6)], (5.9, 8, 0), s.cad); s.late(0)
    def cara(s, **k): pass
    def late(s, k, pun=.6): n = s.m.node_tree.nodes; n['cor'].outputs[0].default_value = 6 * k; n['bio'].outputs[0].default_value = 1.6 + 1.2 * k; n['pun'].outputs[0].default_value = 3 * pun
    def antenas(s, g):
        for o, sg in zip(s.ant, (-1, 1)): o.rotation_euler = (0, 0, math.radians(g * sg))
    def costillas(s, g):
        for o, sg in zip(s.cos, (-1, 1)): o.rotation_euler = (0, 0, math.radians(g * sg))


class Perro(Ser):
    """El lobo domesticado del juego, con su collar. pose(sienta, cab, tor, p0..p3, cola, oreja): sienta de 0 (de pie) a 1; cola=(alzada, a los lados); oreja: cuanto las baja."""
    PIE = dict(cab=((-1, 13.5, -7), 0), mel=((-1, 14, -3), 90), cu=((0, 14, 2), 90), cola=((-1, 12, 8), 36), p0=((-2.5, 16, 7), 0), p1=((.5, 16, 7), 0), p2=((-2.5, 16, -4), 0), p3=((.5, 16, -4), 0))
    SEN = dict(cab=((-1, 13.5, -7), 0), mel=((-1, 16, -3), 72), cu=((0, 18, 0), 45), cola=((-1, 21, 6), 60), p0=((-2.5, 22.7, 2), -90), p1=((.5, 22.7, 2), -90), p2=((-2.49, 17, -4), -27), p3=((.51, 17, -4), -27))
    def __init__(s, nombre='perro', collar=(200, 44, 38)):
        t = 'entity/wolf/wolf_tame'; a = mc.pixeles(t).copy(); c = mc.pixeles('entity/wolf/wolf_collar'); q = c[..., 3] > 40; a[q] = [(*(int(v) * k // 255 for v, k in zip(p[:3], collar)), 255) for p in c[q]]; M = [mc.material(t, nombre=nombre, px=a, rug=.85)]; W = dict(tw=64, th=32); s.raiz = vacio(nombre); s.alto = 8 * Q; s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, s.alto)); s.j = {}
        for n, cj in dict(cab=[(0, 0, -2, -3, -2, 6, 6, 4), (0, 10, -.5, 0, -5, 3, 3, 4)], mel=[(21, 0, -3, -3, -3, 8, 6, 7)], cu=[(18, 14, -3, -2, -3, 6, 9, 6)], cola=[(9, 18, 0, 0, -1, 2, 8, 2)], **{'p%d' % k: [(0, 18, 0, 0, -1, 2, 8, 2)] for k in range(4)}).items(): s.j[n] = pieza(nombre + n, cj, M, (0, 0, 0), s.cad, **W)
        s.ore = [pieza(nombre + 'ore%d' % k, [(16, 14, -1, -2, -.5, 2, 2, 1)], M, (x, -3, .5), s.j['cab'], **W) for k, x in enumerate((-1, 3))]; s.pose()
    def pose(s, sienta=0., cab=0, tor=0, cola=(0, 0), oreja=0., **p):
        cab = tuple(cab) + (0,) * (3 - len(cab)) if isinstance(cab, tuple) else (cab, 0, 0)
        for n, o in s.j.items():
            (a, g), (b, h) = s.PIE[n], s.SEN[n]; x, y, z = (u + (v - u) * sienta for u, v in zip(a, b)); o.location = (-z * Q, x * Q, (16 - y) * Q); r = g + (h - g) * sienta
            if n == 'cab': o.rotation_euler = (math.radians(cab[2]), math.radians(cab[0]), math.radians(cab[1]))
            elif n == 'cola': o.rotation_euler = (math.radians(cola[1]), math.radians(r + cola[0]), 0)
            else: o.rotation_euler = (0, math.radians(r - p.get(n, 0) * (n[0] == 'p')), 0)
        for o in s.ore: o.rotation_euler = (0, -math.radians(oreja), 0)
        s.cad.location.z = s.alto
    def cara(s, **k): pass
    def anda(s, f, k=1., **p): w = 40 * k * math.sin(f); s.pose(p0=w, p1=-w, p2=-w, p3=w, **p)


class Enderman(Ser):
    """Medidas y textura del juego. cara(boca): al enfadarse la cabeza se le separa de la mandibula, como en el juego; luz: brillo de los ojos."""
    miembros = ('braI', 'braD', 'antI', 'antD', 'musI', 'musD', 'panI', 'panD')
    def __init__(s, nombre='enderman'):
        t = 'entity/enderman/enderman'; M = [mc.material(t, nombre=nombre, rug=.6)]; W = dict(tw=64, th=32); s.raiz = vacio(nombre); s.alto = 29 * Q; s.cad = vacio(nombre + 'cad', s.raiz, (0, 0, s.alto)); s.j = {}
        def pz(n, cj, piv, padre): o = pieza(nombre + n, cj, M, piv, padre, **W); s.j[n] = o; return o
        tor = pz('tor', [(32, 16, -4, -9, -2, 8, 12, 4)], (0, 0, 0), s.cad); cab = s.j['cab'] = vacio(nombre + 'cab', tor, (0, 0, 8 * Q)); s.cra = pieza(nombre + 'cra', [(0, 0, -4, -8, -4, 8, 8, 8)], M, (0, 0, 0), cab, **W); pieza(nombre + 'man', [(0, 16, -4, -8, -4, 8, 8, 8, {'inf': -.5})], M, (0, 0, 0), cab, **W)
        for n, sg in (('D', -1), ('I', 1)):
            e = {'espejo': sg > 0}; b = pz('bra' + n, [(56, 0, -1, -2, -1, 2, 30, 2, {'corte': (0, 15), **e})], (5 * sg, -7, 0), tor); pz('ant' + n, [(56, 0, -1, -15, -1, 2, 30, 2, {'corte': (15, 30), 'inf': -.02, **e})], (0, 13, 0), b)
            b = pz('mus' + n, [(56, 0, -1, 0, -1, 2, 30, 2, {'corte': (0, 15), **e})], (2 * sg, 0, 0), s.cad); pz('pan' + n, [(56, 0, -1, -15, -1, 2, 30, 2, {'corte': (15, 30), 'inf': -.02, **e})], (0, 15, 0), b)
        s.mo = [mc.liso(nombre + 'o%d' % k, c, .5, 4.) for k, c in enumerate(((250, 121, 224), (250, 0, 204)))]; s.ojo = [placa(nombre + 'ojo%d' % c, 1, 1, s.mo[c in (1, 6)], s.cra, (4 * Q, (c - 3.5) * Q, 3.5 * Q), .06) for c in (0, 1, 2, 5, 6, 7)]
        s.manoI = vacio(nombre + 'manoI', s.j['antI'], (0, 0, -14 * Q)); s.manoD = vacio(nombre + 'manoD', s.j['antD'], (0, 0, -14 * Q)); s.cara()
    def cara(s, boca=0., luz=4., **k):
        s.cra.location.z = 5 * Q * boca
        for m in s.mo: m.node_tree.nodes['P'].inputs['Emission Strength'].default_value = luz
