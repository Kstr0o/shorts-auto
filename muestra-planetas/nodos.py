# Atajos para escribir materiales como formulas.
import bpy
class S:
    """Salida de un nodo con operaciones: a + b, a * b, a.lim(), etc."""
    def __init__(s, g, k, v=False): s.g, s.k, s.v = g, k, v
    def _o(s, op, *b):
        if s.v or any(isinstance(x, S) and x.v or isinstance(x, tuple) for x in b): return s.g.vec(op, s, *b)
        return s.g.mat(op, s, *b)
    def __add__(s, b): return s._o('ADD', b)
    def __sub__(s, b): return s._o('SUBTRACT', b)
    def __rsub__(s, b): return s.g.mat('SUBTRACT', b, s)
    def __mul__(s, b): return s.g.vec('SCALE', s, b) if s.v and not isinstance(b, tuple) and not (isinstance(b, S) and b.v) else s._o('MULTIPLY', b)
    def __truediv__(s, b): return s * (1 / b) if not isinstance(b, S) else s._o('DIVIDE', b)
    def __rtruediv__(s, b): return s.g.mat('DIVIDE', b, s)
    def __pow__(s, b): return s.g.mat('POWER', s, b)
    __radd__, __rmul__ = __add__, __mul__
    def __neg__(s): return s * -1.
    def f(s, op, *b): return s.g.mat(op, s, *b)
    def max(s, b): return s.f('MAXIMUM', b)
    def min(s, b): return s.f('MINIMUM', b)
    def abs(s): return s.f('ABSOLUTE')
    def sin(s): return s.f('SINE')
    def cos(s): return s.f('COSINE')
    def frac(s): return s.f('FRACT')
    def exp(s): return s.f('EXPONENT')
    def sq(s): return s * s
    def su(s, a, b, c=0., d=1.): return s.g.rango(s, a, b, c, d)
    def dot(s, b): return s.g.vec('DOT_PRODUCT', s, b)
    def norm(s): return s.g.vec('NORMALIZE', s)
    def largo(s): return s.g.vec('LENGTH', s)
    @property
    def xyz(s): n = s.g.n('ShaderNodeSeparateXYZ', {0: s}); return [S(s.g, o) for o in n.outputs]


class G:
    def __init__(s, arbol): s.t = arbol
    def pon(s, e, v):
        if isinstance(v, S): s.t.links.new(v.k, e)
        elif v is not None:
            if hasattr(e.default_value, '__len__'): v = v if hasattr(v, '__len__') else (v,) * 3; e.default_value = tuple(v) + ((1.,) if len(e.default_value) == 4 and len(v) == 3 else ())
            else: e.default_value = v
    def n(s, tipo, ent={}, **pr):
        n = s.t.nodes.new(tipo)
        for k, v in pr.items(): setattr(n, k, v)
        for k, v in ent.items(): s.pon(n.inputs[k], v)
        return n
    def mat(s, op, *a): return S(s, s.n('ShaderNodeMath', dict(enumerate(a)), operation=op).outputs[0])
    def vec(s, op, *a):
        n = s.n('ShaderNodeVectorMath', operation=op)
        if op == 'SCALE': s.pon(n.inputs[0], a[0]); s.pon(n.inputs['Scale'], a[1])
        else:
            for i, x in enumerate(a): s.pon(n.inputs[i], x)
        e = op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE'); return S(s, n.outputs[1 if e else 0], not e)
    def rango(s, x, a, b, c, d): return S(s, s.n('ShaderNodeMapRange', {0: x, 1: a, 2: b, 3: c, 4: d}, interpolation_type='SMOOTHSTEP').outputs[0])
    def xyz(s, x, y, z): return S(s, s.n('ShaderNodeCombineXYZ', {0: x, 1: y, 2: z}).outputs[0], True)
    def mz(s, a, b, k):
        n = s.n('ShaderNodeMix', data_type='RGBA'); s.pon(n.inputs[0], k); s.pon(n.inputs[6], a); s.pon(n.inputs[7], b); return S(s, n.outputs[2], True)
    def ruido(s, p, e, o=4, r=.5, d=0., col=False): n = s.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': e, 'Detail': o, 'Roughness': r, 'Distortion': d}); return S(s, n.outputs[1 if col else 0], col)
    def voro(s, p, e, tipo='F1', sal=0, az=1.): n = s.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': e, 'Randomness': az}, feature=tipo); return S(s, n.outputs[sal], sal == 1)
    def atr(s, nom): return S(s, s.n('ShaderNodeAttribute', attribute_name=nom).outputs['Vector'], True)
    def grupo(s, arb, *ent): n = s.t.nodes.new('ShaderNodeGroup'); n.node_tree = arb; [s.pon(n.inputs[i], v) for i, v in enumerate(ent)]; return n
    def geo(s, q): return S(s, s.n('ShaderNodeNewGeometry').outputs[q], q in ('Position', 'Normal', 'Incoming', 'True Normal'))
    def azar(s): return S(s, s.n('ShaderNodeObjectInfo').outputs['Random'])
    def rayo(s, q): return S(s, s.n('ShaderNodeLightPath').outputs[q])
    def bump(s, h, f=.3, d=.02, nor=None): return S(s, s.n('ShaderNodeBump', {'Height': h, 'Strength': f, 'Distance': d, 'Normal': nor}).outputs[0], True)
    def prin(s, c, r=.6, nor=None, **k): return S(s, s.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': r, 'Normal': nor, **{q.replace('_', ' '): v for q, v in k.items()}}).outputs[0])
    def dif(s, c, nor=None): return S(s, s.n('ShaderNodeBsdfDiffuse', {'Color': c, 'Normal': nor}).outputs[0])
    def tras(s, c, nor=None): return S(s, s.n('ShaderNodeBsdfTranslucent', {'Color': c, 'Normal': nor}).outputs[0])
    def emi(s, c, f=1.): return S(s, s.n('ShaderNodeEmission', {'Color': c, 'Strength': f}).outputs[0])
    def transp(s): return S(s, s.n('ShaderNodeBsdfTransparent').outputs[0])
    def mezcla(s, k, a, b): return S(s, s.n('ShaderNodeMixShader', {0: k, 1: a, 2: b}).outputs[0])


def grupo(nombre, ent, sal):
    """Grupo de nodos: ent/sal = [(nombre, tipo)]. Devuelve (arbol, G, entradas, funcion para poner la salida)."""
    t = bpy.data.node_groups.new(nombre, 'ShaderNodeTree'); T = {'f': 'NodeSocketFloat', 'v': 'NodeSocketVector', 'c': 'NodeSocketColor', 's': 'NodeSocketShader'}
    for n, k in ent: t.interface.new_socket(n, in_out='INPUT', socket_type=T[k])
    for n, k in sal: t.interface.new_socket(n, in_out='OUTPUT', socket_type=T[k])
    g = G(t); i = t.nodes.new('NodeGroupInput'); o = t.nodes.new('NodeGroupOutput'); return t, g, [S(g, i.outputs[n], k in 'vc') for n, (_, k) in enumerate(ent)], lambda *v: [g.pon(o.inputs[n], x) for n, x in enumerate(v)]
