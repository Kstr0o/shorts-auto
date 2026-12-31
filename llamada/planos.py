# Los planos del caso 1: que se ve, desde donde y que hace cada personaje. Tiempos en segundos sobre voz/<caso>/tiempos.json.
import json, os, math, random
from central import *; from base import mira; from mathutils import Matrix
AQ = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(AQ + '/voz/caso1/tiempos.json')); I = lambda k: T[k]['ini']; F = lambda k: T[k]['fin']
W = lambda k, n: T[k]['pal'][n][0]       # cuando empieza la palabra n de la frase k
def suave(x): x = max(0., min(1., x)); return x*x*(3-2*x)
def paso(t, a, b): return suave((t-a)/(b-a))
def onda(t, f, s): return math.sin(t*f*6.283 + s)*.6 + math.sin(t*f*1.73*6.283 + s*2.1)*.4
# --- boca: de las letras de cada palabra a posturas de la boca, solapadas
LET = {'a': 'A', 'e': 'E', 'i': 'I', 'y': 'I', 'o': 'O', 'u': 'U', 'w': 'U', 'm': 'M', 'b': 'M', 'p': 'M', 'f': 'F', 'v': 'F', 'h': 'E', '9': 'I', '1': 'U'}
VIS = {q: [] for q in ('nina', 'hombre', 'operadora')}
for f in T:
    q = {'abuela': 'operadora'}.get(f['quien'], f['quien'])
    for a, b, p in f['pal']:
        L = [c for c in p.lower() if c.isalnum()]; S = []
        for c in L:
            v = LET.get(c, 'L')
            if not S or S[-1] != v: S.append(v)
        b = min(b, a + .16*len(S) + .1); d = (b-a)/max(1, len(S)); VIS[q] += [(a + d*(k+.5), max(.05, d*.75), v) for k, v in enumerate(S)]
def boca(q, t):
    P = {}
    for c, r, v in VIS[q]:
        w = max(0., 1 - abs(t+.03-c)/(r+.045)); P[v] = max(P.get(v, 0), w)
    s = sum(P.values()); return ({k: w/s*min(1., s*1.15) for k, w in P.items()} if s > 0 else {}), min(1., s*1.3)
BN = dict(A=('Mouth_Aa', 1.), E=('mouth_Eh', .9), I=('mouth_Ee', 1.), O=('mouth_Oo', .9), U=('mouth_Uu', .8), F=('mouth_Ee', .5), L=('mouth_Eh', .55), M=(None, 0)); BM = dict(A=('phon_AA', .75), E=('phon_EE', .8), I=('phon_EE', .7), O=('phon_OO', .6), U=('phon_UU', .8), F=('phon_FF', 1), L=('phon_LL', .7), M=('phon_MM', 1))
def cara(a, q, t, base, gesto, calla=.35):       # base = ojos y cejas; gesto = boca callada, que se afloja al hablar
    P = dict(base); B, h = boca(q, t)
    for n, w in gesto.items(): P[n] = P.get(n, 0) + w*(1 - (1-calla)*h)
    for v, w in B.items():
        n, k = {'nina': BN, 'hombre': BM}.get(q, {}).get(v, (v, 1.))
        if n: P[n] = P.get(n, 0) + w*k
    a.mezcla(P)
def parpadeo(t, cuando): return max([0.] + [max(0., 1 - abs(t-c)/.075) for c in cuando])
LADO = {k: (lambda h, k=k: h.endswith('.' + k)) for k in 'LR'}
# --- las dos escenas
class Cuarto:
    def __init__(s):
        s.C = cuarto(); s.L = luces(); s.tel = telefono(); s.n = nina(); s.m = malo(); s.k = cuchillo(); s.pol = policias(); s.e0 = {k: l.data.energy for k, l in s.L.items()}; s.c0 = [tuple(h.location) for h in s.C['hojas']]
        for n, loc, col in (('roja', (-1.5, -1.9, 1.9), (1., .05, .04)), ('azul', (-1.5, -1.2, 2.1), (.05, .16, 1.))): s.L[n] = luz(n, 'AREA', loc, 0, col, .5, (.2, .6, 1.)); s.e0[n] = 0
        s.L['pasillo'] = luz('pasillo', 'AREA', (-3.6, -1.5, 1.5), 0, (.85, .92, 1.), 1.6, (0, -.5, 1.)); s.e0['pasillo'] = 0; s.gota = bola('gota', (0,0,0), .0058, mat('lagrima', (1., 1., 1.), .0), (.9, .6, 1.3)); g = s.gota.active_material.node_tree.nodes['Principled BSDF'].inputs; g['Transmission Weight'].default_value = 1; g['IOR'].default_value = 1.25; g['Coat Weight'].default_value = 1
    def monta(s, t, nx=0, ny=0, nz=0, eh=0, ev=0, base=None, gesto=None, tel='oreja', mano=None, malo=True, mx=0, my=0, mz=0, mh=-5, mv=5, mb=None, mg=None, inc=0., brazo='hombro', mano2=None, cuchillo=None, gota=None, poli=0., parp=(), susto=0.):
        n, m = s.n, s.m; up = bpy.context.view_layer.update; n.reposo(); m.reposo()
        n.r.location = (-.05 + .004*onda(t, .5, 1), .58, CAMA+.06-.71 + .004*onda(t, .33, 0)); p = parpadeo(t, parp); B = dict(base or {'eyemask_scared': .9, 'eyemask_concerned': .35}); B = {k: w*(1-p) for k, w in B.items()}; B['eyemask_closed'] = max(p, B.get('eyemask_closed', 0))
        cara(n, 'nina', t, B, gesto or {'mouth_smileclosed': .85}); n.gira('FK-Head', 2+nx+.8*onda(t, .45, 2), 5+ny+1.*onda(t, .37, 5), 3+nz); n.mezcla({'hand_fist': .75}, LADO['R']); n.mezcla({'hand_relax': 1}, LADO['L'])
        c, f, i, u = n.ejes(); ear = n.donde('CTR-Ear.R'); T_ = s.tel
        if tel == 'oreja':
            T_.location = ear - i*.032 + f*.05 - u*.045; T_.rotation_euler = (f*-1).to_track_quat('Y', 'Z').to_euler(); [T_.rotation_euler.rotate_axis(a, math.radians(g)) for a, g in (('X', -22), ('Z', 90), ('Y', -8))]
            n.mano('R', ear - i*.070 + f*.095 - u*.115, u*.75 - f*.65 + i*.05, i*1 - f*.35, (-.5, .45, .55))
        else: T_.location = (.06, .02, CAMA+.125); T_.rotation_euler = [math.radians(a) for a in (-82, 0, 24)]; n.mano('R', (-.20, .33, CAMA+.17), (.6, -.6, -.1), (0, 0, -1), (-.6, .6, .7))
        n.mano('L', mano or (.10, .34, CAMA+.17), (-.6, -.5, -.1), (0, 0, -1), (.5, .6, .7)); n.ojos(9*0 + eh, ev)
        s.gota.hide_render = gota is None
        if gota is not None:       # lagrima que baja por la mejilla
            up(); g = max(0., min(1., gota)); o = c + f*.4 + i*(.050+.004*g) - u*(.034+.05*g); dg = bpy.context.evaluated_depsgraph_get(); ok, loc, nor, *_ = esc().ray_cast(dg, o, -f, distance=.6); s.gota.location = loc if ok else o; s.gota.rotation_euler = nor.to_track_quat('-Y', 'Z').to_euler() if ok else (0, 0, 0)
        for x in [s.m.col]: x.hide_render = x.hide_viewport = not malo
        bpy.data.objects['gorro'].hide_render = not malo; s.k.hide_viewport = False; [setattr(o, 'hide_render', cuchillo is None) for o in s.k.children]
        if malo:
            m.r.scale = (1.18,)*3; m.r.location = (.56 + .02*susto, .80 + .05*susto, CAMA+.02-.835*1.18 + .005*onda(t, .28, 3)); m.r.rotation_euler = [math.radians(a) for a in (6 + inc*.5 - 9*susto, -10 - inc + 8*susto, -24)]
            cara(m, 'hombre', t, mb or {'fm_suspicious': .8}, mg or {'mouth_smile3': .9}); m.gira('FK-Neck', 12, 0, 0); m.gira('FK-Head', 8 + mx + .7*onda(t, .4, 1), 16 + my + .9*onda(t, .31, 4), mz); m.mezcla({'hand_spread': 1} if susto else {'hand_relax': 1}); up(); sh = n.donde('IK-UpperArm.L')
            if susto: m.mano('R', (.06, .56, 1.36 + .06*susto), (-.15, -.1, 1), (0, -1, .1), (.0, .9, .7)); m.mano('L', (1.04, .48, 1.34 + .05*susto), (.15, -.1, 1), (0, -1, .1), (1.3, .9, .7))
            else:
                if brazo == 'hombro': m.mano('R', sh + Vector((.13, .03, .075)), (-1, -.18, -.2), (0, 0, -1), (.7, 1.2, .7))
                else: m.mano('R', brazo, (-.5, -.8, -.25), (0, 0, -1), (.4, 1.2, .8))
                m.mano('L', mano2 or (.85, .30, CAMA+.12), (-.2, -1, -.1), (0, 0, -1))
            if cuchillo is not None:
                m.mezcla({'hand_fist2': 1.0, 'hand_relax': -1}, LADO['L']); h = Vector(cuchillo); m.mano('L', h, (0, -1, -.1), (-.5, 0, -.85), (1.1, .9, .5)); g = .28*math.sin((t-C12)*5.5 - .9)
                X = Vector((-.88, -.05, .42)).normalized(); Y = Vector((0, -math.cos(g), -math.sin(g))); Y = (Y - X*Y.dot(X)).normalized(); s.k.rotation_euler = Matrix((X, Y, X.cross(Y))).transposed().to_euler(); s.k.location = h + X*.075 + Vector((0, -.10, -.03)); s.k.scale = (1.35,)*3
            m.ojos(mh, mv)
        for k, l in s.L.items(): l.data.energy = s.e0[k]
        if poli:       # luces de policia, alternas y sin parpadeo brusco
            a = .5 + .5*math.sin(t*2*math.pi*1.35); s.L['roja'].data.energy = 150*poli*a; s.L['azul'].data.energy = 190*poli*(1-a)
        if hasattr(s, 'ma'): s.ma.col.hide_render = s.ma.manga.hide_render = True
        s.C['puerta'].rotation_euler.z = 0; s.C['puerta'].location.x = -1.98; [setattr(o, 'hide_render', True) for b in s.pol for o in b.children]; bpy.data.objects['lobo'].hide_render = True
        for b, l in zip(s.C['hojas'], s.c0): b.location = l; b.rotation_euler = (0, 0, 0)
    def mama(s):       # la madre, de espaldas a la camara, de rodillas en la cama
        if not hasattr(s, 'ma'):
            s.ma = operadora(); s.ma.pb['Properties_Character_Rain']['Scarf'] = False; b = mat('bata', (.62, .46, .68), .95); [viste(o, *[b]*len(o.material_slots)) for o in s.ma.ob('top')]; s.ma.manga.data.materials[0] = b; vis = {}
            for m in {x.material for o in s.ma.obs if 'hair' in o.name for x in o.material_slots if x.material}: tinte(m, (.10, .085, .10), vis)
        return s.ma
    def abrazo(s, t):
        a = s.mama(); a.col.hide_render = a.manga.hide_render = False; a.reposo(); a.pb['Properties_Character_Rain']['Scarf'] = False; o = .012*math.sin(t*3.4); a.r.location = (.045 + o, .375, -.37); a.r.rotation_euler = [math.radians(x) for x in (-5, -4, 176)]; a.gira('FK-Head', 10, 0, 12)
        a.mano('L', (-.19, .66, .93), (.8, .3, -.1), (0, -1, 0), (-.5, .3, .7)); a.mano('R', (.12, .74, .86), (-.8, .3, -.1), (0, -1, 0), (.6, .3, .7))
        n = s.n; n.gira('FK-Head', 4, 0, -9); n.mano('L', (.17 + o, .205, .93), (-.7, .2, .5), (0, 1, 0), (.6, .3, .8)); n.mano('R', (.03 + o, .20, .84), (.8, .2, .2), (0, 1, 0), (-.5, .2, .7))
    def armario(s, t, a):       # golpes desde dentro
        g = max(0., math.sin((t-a)*2*math.pi*2.6))**3; 
        for b, l, k in zip(s.C['hojas'], s.c0, (1, -1)): b.location = (l[0] - .05*g, l[1], l[2]); b.rotation_euler = (0, 0, math.radians(-7*g*k))
class Central:
    def __init__(s): s.L = central(); s.a = operadora(); s.a.pb['Properties_Character_Rain']['Scarf'] = False; cascos(s.a); gestos(s.a)
    def monta(s, t, hx=0, hy=0, hz=0, eh=0, ev=0, base=None, gesto=None, adel=0., parp=(), roja=0., mano=None, calla=.35):
        a = s.a; a.reposo(); a.pb['Properties_Character_Rain']['Scarf'] = False; p = parpadeo(t, parp); B = {k: w*(1-p) for k, w in (base or {}).items()}; B['cierra'] = p; cara(a, 'operadora', t, B, gesto or {}, calla)
        a.gira('FK-Head', 3 + hx + 1.1*onda(t, .4, 2), hy + 1.4*onda(t, .33, 1), hz + 1.*onda(t, .27, 3)); a.gira('FK-Neck', 4, 0, 0); a.mueve('MSTR-Chest', (.004*onda(t, .3, 1), -.05 - adel, -.01 + .004*onda(t, .36, 0)))
        a.mano('L', (.17, -.46-adel, .80), (-.5, -1, 0), (0, 0, -1), (.5, .1, .85))
        if mano == 'casco': H = a.donde('FK-Head'); a.mano('R', H + Vector((-.21, -.05, .02)), (.25, -.1, 1), (1, 0, 0), (-.5, -.1, .95))
        else: a.mano('R', (-.17, -.46-adel, .80), (.5, -1, 0), (0, 0, -1), (-.5, .1, .85))
        a.ojos(eh, ev); s.L['cal'].data.color = (1., .78 - .5*roja, .58 - .5*roja)
def cam(c, t, a, b, l0, l1, m0, m1, f0=40, f1=None, foco=None, fst=2.2, giro=0., pulso=1.):       # travelling de l0 a l1 mirando de m0 a m1
    u = suave((t-a)/(b-a)*.92 + .04) if b > a else 0; L = Vector(l0).lerp(Vector(l1), u); M = Vector(m0).lerp(Vector(m1), u); j = .0035*pulso; L += Vector((onda(t, .7, 1)*j, 0, onda(t, .9, 4)*j)); M += Vector((onda(t, .6, 7)*j, 0, onda(t, .8, 2)*j))
    c.location = L; mira(c, M, giro); c.data.lens = f0 + ((f1 or f0)-f0)*u; c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fst; c.data.dof.focus_distance = (Vector(foco)-L).length if foco else (M-L).length
# --- los planos: (nombre, escena, principio, fin, que pasa)
P = []
def plano(n, e, a, b): return lambda f: P.append((n, e, a, b, f))
GOLPES = [F(12)+.12, F(12)+.30, F(12)+.48]       # toc, toc, toc
LLEGA = GOLPES[0]; ENTRA = F(14)+.18; FIN = F(15)+.06
C1 = F(0)+.06; C2 = F(1)+.08; C3 = F(2)+.09; C4 = F(3)+.05; C5 = I(4)-.05; C6 = F(4)+.05; C7 = F(5)+.07; C8 = F(6)+.10; C9 = F(7)+.17; C10 = W(8, 2)-.05; C11 = F(8)+.08; C12 = W(9, 2)-.05; C13 = F(9)+.05; C14 = F(10)+.08; C15 = F(11)+.12; C16 = W(12, 5)-.05; C17 = GOLPES[2]+.10; C18 = F(13)+.12
@plano('p01', 'cuarto', 0, C1)
def _(S, c, t, a, b): S.monta(t, eh=9*(1-paso(t, .35, .6)) , ev=1, nx=-1.5*paso(t, .1, .5), parp=(.82,)); cam(c, t, a, b, (-.24, -.92, .96), (-.17, -.70, .99), (.085, .6, 1.125), (.06, .6, 1.12), 44, foco=(-.03, .45, 1.03))
@plano('p02', 'central', C1, C2)
def _(S, c, t, a, b): S.monta(t, base={'preocupa': .15}, gesto={'sonrie': .9}, calla=.1, hy=-5, hz=3, parp=(a+.35,)); cam(c, t, a, b, (-.30, -1.28, 1.44), (-.20, -1.06, 1.46), (.02, -.05, 1.42), (.02, -.05, 1.44), 46, foco=(0, -.15, 1.46))
@plano('p03', 'cuarto', C2, C3)
def _(S, c, t, a, b): S.monta(t, eh=-2 + 10*paso(t, F(2)-.1, F(2)+.05), ev=1, nx=2, base={'eyemask_concerned': 1.}, gesto={'mouth_squeeze': .45}, gota=(t-a-.05)/1.15, mx=2); cam(c, t, a, b, (-.17, -.24, .99), (-.13, -.12, 1.0), (.0, .6, 1.045), (-.01, .6, 1.045), 46, foco=(-.03, .44, 1.03), fst=2.)
@plano('p04', 'cuarto', C3, C4)
def _(S, c, t, a, b): S.monta(t, eh=8, ev=2, gesto={'mouth_squeeze': .6}, inc=3, mb={'fm_suspicious': .7}, mg={'mouth_smile3': .75}, mx=3, my=6, mh=-6); C = S.m.ejes()[0]; cam(c, t, a, b, (-.10, -.52, 1.04), (-.03, -.34, 1.07), C + Vector((-.02, 0, -.10)), C + Vector((-.02, 0, -.07)), 46, foco=C + Vector((0, -.1, 0)), fst=2.4)
@plano('p05', 'central', C4, C5)
def _(S, c, t, a, b): u = paso(t, a+.05, a+.28); S.monta(t, base={'susto': 1.*u, 'preocupa': .3}, gesto={'sonrie': .7*(1-u), 'O': .55*u}, hy=-4, hx=-3*u, roja=.6*u); cam(c, t, a, b, (-.10, -.86, 1.45), (-.07, -.72, 1.46), (.0, -.05, 1.455), (.0, -.05, 1.46), 46, foco=(0, -.16, 1.46))
@plano('p06', 'cuarto', C5, C6)
def _(S, c, t, a, b): S.monta(t, eh=-6 + 11*paso(t, b-.55, b-.35), ev=1, ny=-12, gesto={'mouth_smileclosed': .8}, base={'eyemask_scared': .6, 'eyemask_concerned': .6}, mb={'fm_annoyed': .8}, mg={'mouth_neutral': .5}, mh=-6, mv=4, parp=(a+.75,)); cam(c, t, a, b, (-.66, -.40, .98), (-.56, -.24, 1.0), (.04, .62, 1.08), (.03, .62, 1.09), 42, foco=(-.07, .46, 1.04), fst=2.)
@plano('p07', 'central', C6, C7)
def _(S, c, t, a, b): S.monta(t, base={'preocupa': .9, 'susto': .25}, hy=8, hx=2, adel=.07, mano='casco', roja=.6); cam(c, t, a, b, (.26, -1.0, 1.41), (.20, -.88, 1.42), (-.01, -.1, 1.425), (-.01, -.1, 1.43), 46, foco=(0, -.22, 1.45))
@plano('p08', 'cuarto', C7, C8)
def _(S, c, t, a, b): S.monta(t, eh=-3, ny=-6, base={'eyemask_scared': 1.}, mb={'fm_annoyed': .9}, mg={'mouth_neutral': .4}, mx=-4, my=2, mh=-7, mv=5); bpy.data.objects['lobo'].hide_render = False; cam(c, t, a, b, (-1.02, -1.86, 1.34), (-.80, -1.52, 1.30), (.18, .75, 1.12), (.22, .75, 1.16), 27, foco=(.1, .6, 1.1), fst=5.6)
@plano('p09', 'cuarto', C8, C9)
def _(S, c, t, a, b): u = paso(t, I(7)+.1, F(7)); S.monta(t, eh=8, ev=3, nx=-2, gesto={'mouth_squeeze': .5}, inc=2, mb={'fm_suspicious': 1.}, mg={'mouth_angry': .3}, mx=4+3*u, my=2, mh=-6, mv=4, brazo=tuple(Vector((.16, .60, .98)).lerp(Vector((.08, .22, 1.02)), u))); cam(c, t, a, b, (.02, -.30, 1.12), (.06, -.14, 1.15), (C := S.m.ejes()[0]) + Vector((0, 0, -.09)), C + Vector((0, 0, -.07)), 42, foco=C + Vector((0, -.1, 0)), fst=2.4)
@plano('p10', 'central', C9, C10)
def _(S, c, t, a, b): S.monta(t, base={'preocupa': 1., 'susto': .35}, gesto={'sonrie': 1.}, calla=.75, hy=-7, hz=7*math.sin((t-a)*4), hx=-2, adel=.02, mano='casco', roja=.6, parp=(a+.3,)); cam(c, t, a, b, (-.22, -1.05, 1.45), (-.17, -.95, 1.46), (.01, -.05, 1.44), (.01, -.05, 1.445), 46, foco=(0, -.17, 1.46))
@plano('p11', 'cuarto', C10, C11)
def _(S, c, t, a, b): S.monta(t, tel='cama', nx=16, ny=4, eh=2, ev=-4, gesto={'mouth_squeeze': .5}, inc=1, mb={'fm_suspicious': 1.}, mg={'mouth_neutral': .4}, mx=14, my=-2, mh=-3, mv=3, brazo=(.30, .20, CAMA+.22)); cam(c, t, a, b, (-.10, -.66, .90), (-.04, -.52, .93), (.10, .40, .93), (.10, .40, .95), 34, foco=(.06, .02, .70), fst=2.4)
@plano('p12', 'cuarto', C11, C12)
def _(S, c, t, a, b): S.monta(t, tel='cama', nx=5, ny=8, eh=1+7*paso(t, a+.35, a+.6), ev=-1-5*paso(t, a+.35, a+.6), base={'eyemask_concerned': .9, 'eyemask_scared': .4}, gesto={'mouth_smileclosed': .5}); cam(c, t, a, b, (-.20, -.42, 1.0), (-.17, -.32, 1.01), (.05, .6, 1.10), (.05, .6, 1.10), 40, foco=(-.03, .44, 1.03), fst=2.)
@plano('p13', 'cuarto', C12, C13)
def _(S, c, t, a, b): S.monta(t, tel='cama', nx=5, ny=8, eh=8, ev=-6, base={'eyemask_scared': 1.}, gesto={'mouth_squeeze': .5}, mb={'fm_suspicious': .8}, mg={'mouth_smile3': .6}, mx=6, cuchillo=(.56, .12, .80)); cam(c, t, a, b, (.10, -.72, .90), (.18, -.52, .89), (.42, .1, .88), (.44, .1, .86), 40, foco=(.45, .02, .84), fst=2.8)
@plano('p14', 'cuarto', C13, C14)
def _(S, c, t, a, b): S.monta(t, tel='cama', malo=False); S.armario(t, a+.1); cam(c, t, a, b, (.62, -.62, 1.20), (.92, -.36, 1.14), (1.95, .36, 1.12), (1.95, .36, 1.06), 30, fst=5.6, pulso=2)
@plano('p15', 'cuarto', C14, C15)
def _(S, c, t, a, b): u = paso(t, a+.1, I(11)+.5); S.monta(t, tel='cama', nx=4, eh=6, ev=3, gesto={'mouth_squeeze': .6}, inc=2, mb={'fm_suspicious': 1.}, mg={'mouth_angry': .45*u}, mx=10-6*u, my=-14+18*u, mz=6*u, mh=-7+5*u, mv=4); cam(c, t, a, b, (.02, -.26, 1.06), (.06, -.02, 1.12), (C := S.m.ejes()[0]) + Vector((.02, 0, -.08)), C + Vector((.01, 0, -.045)), 40, foco=C + Vector((0, -.1, 0)), fst=2.2)
@plano('p16', 'central', C15, C16)
def _(S, c, t, a, b): u = paso(t, I(12)-.12, I(12)+.15); S.monta(t, base={'susto': .9*(1-u), 'preocupa': .5*(1-u), 'firme': 1.*u}, gesto={'M': .6, 'triste': .3}, hy=3, hx=3*u, adel=.05*u, mano='casco', roja=.8); cam(c, t, a, b, (-.10, -.92, 1.44), (-.05, -.74, 1.45), (.0, -.08, 1.45), (.0, -.08, 1.455), 46, foco=(0, -.18, 1.46))
@plano('p17', 'cuarto', C16, C17)
def _(S, c, t, a, b):
    S.monta(t, tel='cama', malo=False); g = max([0.] + [math.exp(-(t-k)*16) for k in GOLPES if t >= k]); S.C['puerta'].location.x = -1.98 + .02*g; S.C['puerta'].rotation_euler.z = math.radians(-3.2 - 1.8*g); r = paso(t, a, a+.9); q = .5 + .5*math.sin(t*2*math.pi*1.35)
    [setattr(l.data, 'energy', l.data.energy*.5) for l in S.L.values()]; S.L['pasillo'].data.energy = 330*r; S.L['pasillo'].data.color = (.12 + .88*q, .08, .12 + .88*(1-q)); cam(c, t, a, b, (-.35, -.80, 1.22), (-.78, -1.06, 1.12), (-2.0, -1.50, 1.08), (-2.0, -1.50, 1.05), 27, fst=5.6, pulso=1+3*g)
@plano('p18', 'cuarto', C17, C18)
def _(S, c, t, a, b): u = paso(t, a-.05, a+.22); S.monta(t, tel='cama', eh=-4, ev=2, gesto={'mouth_smileclosed2': .4}, mb={'fm_scared': 1.*u, 'fm_suspicious': .6*(1-u)}, mg={'mouth_huh': .5}, mx=-6*u, my=2-34*u, mh=-7, mv=6, poli=.35); cam(c, t, a, b, (-.40, -.40, 1.14), (-.32, -.16, 1.18), (C := S.m.ejes()[0]) + Vector((0, 0, -.09)), C + Vector((0, 0, -.05)), 44, foco=C + Vector((0, -.1, 0)), fst=2.6)
@plano('p19', 'cuarto', C18, ENTRA)
def _(S, c, t, a, b): u = paso(t, a+.35, a+.95); S.monta(t, tel='cama', nx=2-3*u, ny=10-12*u, eh=8-8*u, ev=4-3*u, base={'eyemask_scared': .8*(1-u), 'eyemask_concerned': .5*(1-u), 'eyemask_content': .8*u}, gesto={'mouth_smileclosed2': 1.7*u, 'mouth_squeeze': .4*(1-u)}, mb={'fm_scared': .8, 'fm_annoyed': .2}, mg={'mouth_neutral': .7}, mx=6, my=8, mh=-6, mv=3, poli=.35+.5*u, parp=(a+.3,)); cam(c, t, a, b, (-.24, -.86, .97), (-.13, -.42, 1.0), (.09, .6, 1.13), (.02, .6, 1.07), 44, foco=(-.03, .45, 1.03))
@plano('p20', 'cuarto', ENTRA, ENTRA+.80)
def _(S, c, t, a, b):
    S.monta(t, tel='cama', malo=False, poli=.5); u = 1-math.exp(-(t-a)*9); S.C['puerta'].rotation_euler.z = math.radians(-112*u + 9*math.sin((t-a)*22)*math.exp(-(t-a)*5)); S.L['pasillo'].data.energy = 420*u; bpy.data.materials['contraluz'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3.2
    for k, q in enumerate(S.pol): q.location.x = (-2.55, -2.95)[k] + .62*paso(t, a+.1, b+.2); q.location.z = .02*abs(math.sin(t*9+k)); [setattr(o, 'hide_render', False) for o in q.children]
    cam(c, t, a, b, (.06, -.90, 1.02), (-.22, -1.0, 1.05), (-2.0, -1.50, 1.36), (-2.0, -1.50, 1.42), 32, fst=5.6, pulso=3)
@plano('p21', 'cuarto', ENTRA+.80, ENTRA+1.80)
def _(S, c, t, a, b): S.monta(t, tel='cama', nx=0, ny=-6, eh=-4, ev=2, base={'eyemask_content': .6}, gesto={'mouth_smileclosed2': .8}, susto=paso(t, a-.1, a+.25), mb={'fm_scared': 1.2}, mg={'mouth_angry': .7}, mx=-4, my=-20, mh=-6, mv=6, poli=1.); cam(c, t, a, b, (-.06, -.98, 1.34), (.02, -.80, 1.36), (.40, .7, 1.46), (.43, .7, 1.47), 40, foco=(.46, .62, 1.42), fst=3.5)
@plano('p22', 'cuarto', ENTRA+1.80, ENTRA+2.85)
def _(S, c, t, a, b): S.monta(t, tel='cama', malo=False, mano=(.19, .145, .96), nx=1, ny=-4, base={'eyemask_content': .5, 'eyemask_concerned': .3, 'eyemask_closed': .95*paso(t, a+.12, a+.36)}, gesto={'mouth_smileclosed2': 1.45}, poli=.8); S.abrazo(t); cam(c, t, a, b, (-.52, -.56, 1.20), (-.44, -.36, 1.17), (.05, .45, 1.0), (.04, .45, 1.02), 37, foco=(-.03, .45, 1.03))
@plano('p23', 'central', ENTRA+2.85, FIN)
def _(S, c, t, a, b): u = paso(t, I(15)-.35, I(15)-.05); S.monta(t, base={'cierra': .9*(1-paso(t, a+.25, a+.5)), 'preocupa': .4*(1-u)}, gesto={'sonrie': 1.*(1-.4*u)}, calla=.15, hx=7*(1-u), hy=-6, hz=2, mano='casco', parp=(I(15)+1.0,)); cam(c, t, a, b, (-.28, -1.24, 1.44), (-.19, -.98, 1.46), (.02, -.05, 1.43), (.01, -.05, 1.445), 46, foco=(0, -.15, 1.46))
