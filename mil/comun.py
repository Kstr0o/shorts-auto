# Lo que comparten los planos de todos los episodios: tiempos de las voces, bocas que hablan, personajes, camara y escenarios.
# El episodio en marcha es la carpeta que dice mil/caso.txt (o la variable MIL): guion.json, planos.py, sonido.py y voz/.
import json, os, sys, math, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'llamada'))
import bpy; from math import sin, cos, pi, radians
from mundo import *; from muneco import *; from multitud import *; from multitud import _M_limpia; from base import mira
AQ = os.path.dirname(os.path.abspath(__file__)); CASO = os.environ.get('MIL') or open(AQ + '/caso.txt').read().strip(); DC = f'{AQ}/{CASO}'; T = json.load(open(DC + '/voz/tiempos.json', encoding='utf-8')); I = lambda k: T[k]['ini']; F = lambda k: T[k]['fin']; W = lambda k, n: T[k]['pal'][n][0]
suave = lambda x: (lambda x: x*x*(3-2*x))(max(0., min(1., x))); paso = lambda t, a, b: suave((t-a)/(b-a)); mez = lambda a, b, k: a + (b-a)*k; onda = lambda t, f, s=0.: sin(t*f*6.283 + s)*.6 + sin(t*f*1.73*6.283 + s*2.1)*.4
rapido = lambda t, a, b: 1 - (1 - max(0., min(1., (t-a)/(b-a))))**3; hacia = lambda x, y, X, Y: np.degrees(np.arctan2(X-x, -(Y-y)))
def mg(A, B, k): return {n: tuple(mez(np.array(A.get(n, CARA[n]), float), np.array(B.get(n, CARA[n]), float), k)) if isinstance(CARA[n], tuple) else mez(A.get(n, CARA[n]), B.get(n, CARA[n]), k) for n in {*A, *B}}       # mezcla dos gestos
LET = dict(a=(.80, 1.), e=(.48, 1.12), i=(.26, 1.2), y=(.26, 1.2), o=(.62, .66), u=(.34, .5), m=(0, .9), b=(0, .9), p=(0, .9), f=(.12, 1.), v=(.12, 1.)); VIS = {q: [] for q in {f['quien'] for f in T} - {'narrador'}}
for f in T:
    if f['quien'] in VIS:
        for a, b, p in f['pal']:
            L = [LET.get(c, (.30, 1.)) for c in p.lower().translate(str.maketrans('áéíóú', 'aeiou')) if c.isalpha()]; L = [v for k, v in enumerate(L) if not k or v != L[k-1]]; b = min(b, a + .16*len(L) + .1); d = (b-a)/max(1, len(L)); VIS[f['quien']] += [(a + d*(k+.5), max(.05, d*.75), v) for k, v in enumerate(L)]
def habla(q, t, g, k=1.):
    P = [(max(0., 1 - abs(t+.03-c)/(r+.045)), v) for c, r, v in VIS[q]]; s = sum(w for w, _ in P)
    if s <= 0: return g
    h = min(1., s*1.3); return {**g, 'abre': mez(g.get('abre', 0), k*sum(w*v[0] for w, v in P)/s, h), 'an': mez(g.get('an', 1), g.get('an', 1)*sum(w*v[1] for w, v in P)/s, h)}
def parpadea(t, g, C): p = max([0.] + [max(0., 1 - abs(t-c)/.09) for c in C]); return {**g, 'parp': max(g.get('parp', 0), p)}
HC = dict(pequeno=dict(piel=PIEL[0], pelo=PELO[0], ropa=(1., .52, .005), ropa2=(1., .16, .01), pant=(.05, .13, .45)), mayor=dict(piel=(.90, .46, .29), pelo=PELO[2], ropa=(.015, .13, .85), ropa2=(.9, .9, .95), pant=(.03, .035, .07)), papa=dict(piel=(.92, .45, .28), pelo=(.07, .03, .015), ropa=(.05, .34, .14), ropa2=(.72, .05, .03), pant=(.10, .065, .05)))
FIJO = dict(pequeno=('remolino', ('tirita', 'pecas', 'cinta')), mayor=('flequillo', ('cascos', 'cinta')), papa=('calvo', ()))
class Escena:
    def __init__(s, P='pequeno', M='mayor'): s.h = {q: objeto('h_' + q, bpy.data.meshes.new('vacia'), c, (0, 0, -99)) for q, c in HC.items()}; s.i = {}; s.suelto = []; s.P = Multitud(P, 1000, 1); s.M = Multitud(M, 1000, 2)
    def limpia(s): s.P.quita(); s.M.quita(); [setattr(o, 'hide_render', True) for o in [*s.h.values(), *s.suelto]]
    def ata(s, *o): s.suelto += o; return o[0] if len(o) == 1 else o
    def heroe(s, q, loc, giro, pose, gesto, extra=(), chorros=None, inc=0.):
        e, x = FIJO[q]; x = x + tuple(extra); X = muneco(q, pose, gesto, e, 1.6, x)
        if chorros is not None: chorro(X, *chorros)
        o = s.h[q]; o.data = malla(f"h_{q}_{''.join(extra)}_{chorros is not None}", X); o.location = loc; o.rotation_euler = (radians(inc), 0, radians(giro)); o.hide_render = False; R = rot(0, giro) @ rot(inc); s.i[q] = {k: (R @ v + np.array(loc, float) if k in ('cabeza', 'mi', 'md') else R @ v if k == 'Rc' else v) for k, v in INFO.items()}; return s.i[q]
    def cabeza(s, q, c, giro, *k, **kk): i = s.heroe(q, (0, 0, 0), giro, *k, **kk); s.h[q].location = np.array(c, float) - i['cabeza']; d = np.array(c, float) - i['cabeza']; s.i[q] = {n: v + d if n in ('cabeza', 'mi', 'md') else v for n, v in i.items()}; return s.i[q]       # coloca el muneco para que su cabeza quede en c
    def pega(s, o, p, r=(0, 0, 0), esc=1.): o.location = p; o.rotation_euler = [radians(a) for a in r]; o.scale = (esc,)*3; o.hide_render = False; return o
def cam(c, loc, a, f=30, giro=0., tb=0., t=0.): c.data.lens = f; c.location = np.array(loc, float) + tb*np.array([onda(t, 5.1, 1), onda(t, 4.3, 2), onda(t, 6.2, 3)]); mira(c, np.array(a, float) + tb*.6*np.array([onda(t, 4.7, 4), 0, onda(t, 5.6, 5)]), giro)
class Salon(Escena):
    def __init__(s):
        super().__init__(); salon(); s.sofa = s.ata(libre('sofa', sofa())); s.palo = s.ata(libre('palomitas', palomitas())); s.maiz = s.ata(libre('maiz', [bola((0, 0, 0), .028, mat('maiz', (1., .86, .48), .6), 10)]))
        libre('pared2', [(np.array([(-40, -27, 0), (40, -27, 0), (40, -27, 60), (-40, -27, 60)], float), [(0, 1, 2, 3)], bpy.data.materials['pared'])]); w = mat('zocalo', (.98, .93, .84), .6); [libre('cuadro', [caja((0, 0, 0), (l + .35, .16, h + .35), w, 12, 24), caja((0, .12, 0), (l, .10, h), mat(f'cu{i}', k, .4, .12), 14, 24)], (x, -26.8, z)) for i, (x, z, l, h, k) in enumerate(((-6.5, 9.5, 2.6, 3.4, (.10, .52, .95)), (.4, 10.2, 1.9, 1.5, (.12, .55, .30)), (.4, 6.3, 1.5, 1.2, (.85, .12, .10)), (7., 9.5, 2.6, 3.4, (.10, .52, .95))))]
class Jardin(Escena):
    def __init__(s):
        super().__init__(); jardin(); s.agua = Agua(); s.conf = Confeti(); s.mesa = s.ata(libre('mesa', mesa())); f, t = caja_pizza(); s.caja = s.ata(libre('caja', f)); s.tapa = s.ata(libre('tapa', t)); s.por = s.ata(libre('porcion', porcion())); me = s.por.data.copy(); s.mor = s.ata(objeto('mordida', me, {})); P = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); k = -.16 + .05*np.abs(np.sin(P[:, 0]*22)); P[:, 1] = np.maximum(P[:, 1], k); me.vertices.foreach_set('co', P.ravel()); me.update()
        l = bpy.data.lights.new('foco', 'SPOT'); l.energy = 420; l.color = (1, .86, .5); l.spot_size = radians(34); s.foco = s.ata(objeto('foco', l, {}, (0, 0, 5.2))); s.arbol = s.ata(libre('arbolito', arbolito(), col=dict(pelo=(.20, .09, .035), ropa=(.18, .50, .06)))); s.luna = s.ata(libre('luna', [bola((0, 0, 0), 5., mat('luna', (1., .95, .78), .9, 1.6), 24)]))
    def limpia(s): super().limpia(); s.agua.quita(); s.conf.quita(); s.hora(0.)
    def hora(s, k):       # 0 de dia, .5 atardecer, 1 de noche
        f = lambda d, a, n: [mez(x, y, 2*k) if k < .5 else mez(y, z, 2*k - 1) for x, y, z in zip(d, a, n)]; e = bpy.context.scene; N = e.world.node_tree.nodes; r = next(n for n in N if n.type == 'VALTORGB').color_ramp.elements; r[0].color = (*f((.62, .86, 1.), (1., .42, .16), (.05, .09, .30)), 1); r[1].color = (*f((.10, .36, .95), (.22, .20, .60), (.010, .018, .10)), 1); bpy.data.materials['nube'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = f([.35], [.2], [.0])[0]; N['Background'].inputs[1].default_value = f([.85], [.75], [1.5])[0]
        o = bpy.data.objects['sol']; o.data.energy = f([4.6], [3.4], [3.0])[0]; o.data.color = f((1, .90, .74), (1., .50, .20), (.45, .62, 1.)); o.rotation_euler = [radians(q) for q in f((50, 0, -38), (76, 0, 40), (48, 0, -20))]
    def pizza(s, z=0., ang=112., por=True, dx=0.): s.pega(s.mesa, (0, 0, 0)); s.pega(s.caja, (dx, 0, .775 + z)); s.pega(s.tapa, (dx, .52, .875 + z), (-ang, 0, 0)); por and s.pega(s.por, (dx, .02, .80 + z), (0, 0, 8), .92)
