# Pueblo nevado, camellos, regalos, calcetines, carbon de azucar, roscon, caramelos y semaforo.
from gente import *; import random
def nieve():
    m = mat('nieve', (.84, .89, .97), .75); t = m.node_tree; N = t.nodes; L = t.links; g = N.new('ShaderNodeNewGeometry'); q = N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = 1.3; q.inputs['Detail'].default_value = 5.; u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .55; u.inputs['Distance'].default_value = .22; L.new(g.outputs['Position'], q.inputs['Vector']); L.new(q.outputs[0], u.inputs['Height']); L.new(u.outputs[0], N['Principled BSDF'].inputs['Normal']); return m
def abeto(k): r = random.Random(k); X = [(tubo([V(0, 0, -.2), V(0, 0, 1.2)], [.26, .22], 10)) + ('pelo',)]; [X.extend([(tubo([V(0, 0, z), V(0, 0, z + .55), V(0, 0, z + 1.5)], [R, R*.72, .10], 16)) + ('ropa',), (tubo([V(0, 0, z + .42), V(0, 0, z + .75), V(0, 0, z + 1.54)], [R*.80, R*.58, .10], 16)) + ('lana',)]) for z, R in ((.9, 1.7), (2.0, 1.35), (3.0, .95))]; return X
def casa_nevada():
    X = [x for x in casa() if x[2] != 'lagrima']; A = np.array([(-4.4, -3.9, 5.2), (4.4, -3.9, 5.2), (4.4, 3.9, 5.2), (-4.4, 3.9, 5.2), (-3.3, 0, 8.05), (3.3, 0, 8.05)], float); X.append(tubo([V(-4.1, 0, 7.75), V(4.1, 0, 7.75)], [.55, .55], 12) + ('lana',)); luz = mat('ventana', (1., .62, .18), .5, 2.2)
    for s in (-1, 1): q = np.linspace(0, 1, 8); X.append(banda([np.stack([np.linspace(-4.5, 4.5, 15), 0*np.linspace(0, 1, 15) + s*mez(4.0, 0, u), 0*np.linspace(0, 1, 15) + mez(5.15, 8.0, u) + .30*sin(pi*min(1, u*1.15 + .12))**.5 - (.10*np.abs(np.sin(np.linspace(0, 14, 15))) if u == 0 else 0)], 1) for u in q], False) + ('lana',))
    for x, z in ((-2.1, 3.4), (2.1, 3.4), (-2.2, 1.6), (2.2, 1.6), (0, 3.8)): X.append(caja((x, -3.07, z), (.60, .08, .53), luz, 12))
    return X
LUCES = ((1., .12, .06), (1., .75, .08), (.10, .75, .20), (.10, .45, 1.))
def pueblo():       # plaza nevada con casas, abetos, montanas de nieve, guirnaldas y nubes
    r = random.Random(4); e = bpy.context.scene; e.world = cielo(f=.85); sol((50, 0, -38), 4.2); libre('suelo', [suelo(0, 160, nieve())]); PAR = [(.90, .42, .26), (.95, .72, .30), (.36, .60, .78), (.88, .40, .42), (.44, .66, .48), (.62, .46, .74)]; TEJ = [(.45, .10, .05), (.12, .16, .36), (.30, .12, .06), (.10, .26, .24)]; me = libre('casa', casa_nevada(), (0, 0, -50)).data; ar = [libre(f'abeto{k}', abeto(k), (0, 0, -50)).data for k in range(2)]
    for i in range(30):
        a = 2*pi*i/30; R = 52 + 3*sin(5*a); x, y = R*sin(a)*.92, R*cos(a); objeto('casa', me, dict(ropa=PAR[i % 6], ropa2=TEJ[i*7 % 4], pant=TEJ[(i*3+1) % 4]), (x, y, 0), np.degrees(-a), r.uniform(1.0, 1.35))
        for j in range(2): b = a + (j + .5)*.105; objeto('abeto', ar[(i+j) % 2], dict(pelo=(.16, .07, .03), ropa=((.02, .22, .08), (.03, .28, .10))[(i+j) % 2]), ((R - 6 + 9*j)*sin(b)*.92, (R - 6 + 9*j)*cos(b), 0), r.uniform(0, 360), r.uniform(1.1, 1.9))
    libre('guirnalda', [x for i in range(30) for a, b in ((2*pi*i/30, 2*pi*(i+1)/30),) for x in [(tubo([V(47*sin(a + (b-a)*u)*.92, 47*cos(a + (b-a)*u), 7.6 - 1.7*sin(pi*u)) for u in np.linspace(0, 1, 9)], np.full(9, .035), 5)) + ('negro',)] + [bola((47*sin(a + (b-a)*u)*.92, 47*cos(a + (b-a)*u), 7.35 - 1.7*sin(pi*u)), .24, mat(f'luz{(i + k) % 4}', LUCES[(i + k) % 4], .4, 6.), 8) for k, u in enumerate(np.linspace(.08, .92, 8))]])
    n = mat('nube', (.98, .99, 1.), .9, .35)
    for i in range(16): a = 2*pi*i/16 + .2; R = 120; libre('nube', [bola((j*4.2 - 9 + r.uniform(-1, 1), 0, 2.*sin(j*1.3) + (1.5 if 0 < j < 4 else 0)), (r.uniform(3.5, 6.), 3., r.uniform(3, 4.6)), n, 16) for j in range(5)], (R*sin(a), R*cos(a), r.uniform(26, 62)), np.degrees(-a), r.uniform(.8, 1.4))
# ---------- camello: mira hacia -y, como los munecos; altura de la silla, 1,55
def camello(f, m=1.):       # f = fase de masticar y cabecear
    a = 2*pi*f; X = []; b = .025*sin(a); ell = lambda c, r, m_='ropa', n=20, p=2.: X.append(bola(c, r, m_, n) if p == 2. else caja(c, r, m_, p, n)); ell((0, .10, 1.12 + b), (.38, .74, .36), n=24); ell((0, .16, 1.42 + b), (.27, .36, .32))
    for s in (-1, 1):
        for y, k in ((-.36, 0), (.56, 1)): d = .05*sin(a + pi*(s > 0) + k); X.append(tubo([V(s*.21, y, 1.02 + b), V(s*.23, y + .05 + d, .56), V(s*.22, y - d, .10)], [.145, .088, .070], 12) + ('ropa',)); ell((s*.22, y - .04 - d, .07), (.105, .135, .075), 'pelo', 12, 2.6)
    c = V(.03*sin(a), -1.16, 1.92 + .05*sin(a) + b); X.append(tubo([V(0, -.42, 1.10 + b), V(0, -.80, 1.02 + b), V(0, -1.02, 1.30 + b), c + V(0, .10, -.06)], [.25, .19, .155, .15], 14) + ('ropa',)); ell(c, (.185, .25, .19)); q = .035*sin(2*a); ell(c + V(q, -.30, -.07), (.150, .20, .125)); ell(c + V(-q*1.4, -.28, -.17), (.125, .17, .070), 'ropa'); ell(c + V(-q*.6, -.445, -.125), (.085, .02, .010), 'negro', 10)
    for s in (-1, 1): ell(c + V(q + s*.055, -.475, -.02), (.020, .02, .014), 'negro', 8); ell(c + V(s*.135, -.165, .085), (.080, .075, .088), 'blanco', 14); ell(c + V(s*.150, -.222, .070), (.040, .03, .046), 'negro', 12); ell(c + V(s*.137, -.170, .118), (.090, .088, .070), 'ropa', 14); X.append(tubo([c + V(s*.15, .03, .14), c + V(s*.25, .06, .24)], [.055, .032], 8) + ('ropa',))
    for z in range(4): ell(c + V((z-1.5)*.05, .0, .19), (.05, .07, .07), 'pelo', 8)
    t = np.linspace(-1.25, 1.25, 13); X.append(banda([np.stack([np.sin(t)*.42*k, 0*t + y, 1.13 + b + np.cos(t)*.40*k + (.20*np.exp(-(t/.45)**2) if abs(y - .15) < .30 else .10*np.exp(-(t/.45)**2))], 1) for y, k in ((-.22, 1.), (-.05, 1.02), (.15, 1.04), (.35, 1.02), (.52, 1.))], False) + ('ropa2',)); X += [tubo([V(sin(q)*.42, -.22 + .74*k, 1.13 + b + cos(q)*.40 + .10*math.exp(-(q/.45)**2)) for q in t], np.full(13, .022), 6) + ('oro',) for k in (0, 1)]
    X += [tubo([c + V(-.16, -.20, -.10), c + V(0, -.235, .095), c + V(.16, -.20, -.10)], [.016]*3, 6) + ('rojo',), tubo([c + V(.16, -.18, -.10), V(.30, -.70, 1.35 + b), V(.16, -.20, 1.62 + b)], [.014]*3, 6) + ('rojo',), tubo([V(0, .82, 1.15 + b), V(.05*sin(a), .95, .95 + b), V(.12*sin(a), .98, .62)], [.045, .03, .025], 8) + ('ropa',), bola((.12*sin(a), .98, .58), (.05, .05, .08), 'pelo', 8)]; return X
class Camellos:
    def __init__(s, n=420):
        r = random.Random(8); s.me = [malla(f'camello{k}', camello(k/8)) for k in range(8)]; s.f = [r.random() for _ in range(n)]; s.o = []
        for i in range(n): c = r.choice(((.62, .34, .12), (.72, .44, .19), (.50, .25, .085))); s.o.append(objeto(f'cam{i}', s.me[0], dict(ropa=c, pelo=tuple(.45*x for x in c), ropa2=r.choice(((.75, .02, .05), (.02, .25, .62), (.02, .42, .22), (.55, .05, .50)))), (0, 0, -99), 0, r.uniform(.95, 1.05))); s.o[i].hide_render = True
    def pon(s, X, Y, giro, t, desde=0):
        for i, (x, y, g) in enumerate(zip(X, Y, np.broadcast_to(giro, len(X)))): o = s.o[desde + i]; o.data = s.me[int((s.f[i] + t*.8) % 1*8)]; o.location = (x, y, 0); o.rotation_euler = (0, 0, radians(g)); o.hide_render = False
    def quita(s): [setattr(o, 'hide_render', True) for o in s.o]
def semaforo():
    X = [tubo([V(0, 0, 0), V(0, 0, 3.0)], [.07, .07], 10) + ('gris',), caja((0, 0, 3.45), (.24, .18, .58), 'negro', 6, 20)]
    for z, c, e in ((3.80, (1., .03, .02), 9.), (3.45, (.30, .18, .01), 0), (3.10, (.01, .20, .04), 0)): X += [bola((0, -.17, z), (.135, .05, .135), mat(f'sem{z}', c, .3, e), 14), caja((0, -.24, z + .13), (.16, .12, .02), 'negro', 4, 12)]
    X.append(caja((0, 0, 4.05), (.26, .20, .06), 'lana', 3, 14)); return X
# ---------- regalos
def regalo(col, lazo, l=.5):       # caja sin tapa (hueca) y tapa con lazo, por separado
    m = mat('reg' + str(col), col, .45, coat=.3); z = mat('laz' + str(lazo), lazo, .3, coat=.5); C = [caja((s*l*.94, 0, l*.8), (l*.07, l, l*.8), m, 8, 14) for s in (-1, 1)] + [caja((0, s*l*.94, l*.8), (l, l*.07, l*.8), m, 8, 14) for s in (-1, 1)] + [caja((0, 0, .04), (l, l, .04), m, 8, 14)] + [caja((0, -l*1.01, l*.8), (l*.13, .02, l*.8), z, 8, 10), caja((l*1.01, 0, l*.8), (.02, l*.13, l*.8), z, 8, 10), caja((-l*1.01, 0, l*.8), (.02, l*.13, l*.8), z, 8, 10)]
    T_ = [caja((0, 0, 0), (l*1.08, l*1.08, l*.13), m, 8, 24), caja((0, 0, .004), (l*.14, l*1.095, l*.135), z, 8, 16), caja((0, 0, .004), (l*1.095, l*.14, l*.135), z, 8, 16), bola((0, 0, l*.2), l*.13, z, 12)] + [tubo([V(0, 0, l*.18), V(s*l*.35, 0, l*.55), V(s*l*.62, 0, l*.38), V(s*l*.40, 0, l*.20), V(0, 0, l*.18)], [l*.05, l*.10, l*.11, l*.09, l*.05], 10) + (z,) for s in (-1, 1)]; return C, T_
def calcetin(k=1.):       # calcetin gordo a rayas, colgando desde la mano
    P = np.array([V(0, 0, 0), V(0, 0, -.16), V(0, 0, -.32), V(0, -.015, -.45), V(0, -.09, -.56), V(0, -.22, -.60), V(0, -.33, -.59)])*k; a = mat('calc1', (.90, .06, .10), .9); b = mat('calc2', (.98, .92, .80), .9); X = []; u = np.linspace(0, 1, 23); Q = np.stack([np.interp(u, np.linspace(0, 1, 7), P[:, i]) for i in range(3)], 1); r = np.interp(u, (0, .1, .55, .75, .95, 1), (.092, .080, .080, .092, .080, .06))*k
    for i in range(0, 22, 2): X.append(tubo(Q[i:i+3], r[i:i+3]*(1.02 if i % 4 else 1), 14) + ((a, b)[i//2 % 2],))
    X.append(tubo(Q[:3] + V(0, 0, .01), [.105*k]*3, 14) + (b,)); return X
def carbon(r=.13, k=1, m=None):       # terron con brillo de azucar
    P, F = elipsoide((r, r*.9, r*.85), 2.6, 16); d = P/np.linalg.norm(P, axis=1)[:, None]; q = random_(k).normal(size=(7, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; P = P*(1 - .30*np.clip((d @ q.T).max(1) - .80, 0, 1)*4)[:, None]; return P, F, m or mat('carbon', (.018, .018, .024), .35, coat=.6)
def _sock(mete, e, L): mete([(P + np.asarray(e[k]) + V(0, -.03, .02), F, m) for k in ('mi', 'md') for P, F, m in L], np.eye(3), V(0, 0, 0))
def con_cosas(f):       # lo que llevan en las manos los de la multitud
    def g(mete, e): f(mete, e); x = e['extra']; 'calcetines' in x and _sock(mete, e, calcetin(1.1)); 'carbon' in x and mete([(lambda q: (q[0] + (e['mi'] + e['md'])/2 + V(0, -.03, .10), q[1], 'negro'))(carbon(.15, 3))], np.eye(3), V(0, 0, 0))
    return g
VISTE.update(papanoel=con_cosas(v_papanoel), rey=con_cosas(v_rey))
def caramelo(col, r=.10):       # envuelto, con los dos picos
    m = mat('car' + str(col), col, .25, coat=.6); X = [bola((0, 0, 0), (r*1.05, r*.8, r*.8), m, 14)]; t = np.linspace(0, 2*pi, 17)[:-1]
    for s in (-1, 1): X.append(banda([np.stack([0*t + s*x*r, np.cos(t)*R*r*(1 + .22*np.cos(6*t)*k), np.sin(t)*R*r*(1 + .22*np.cos(6*t)*k)], 1) for x, R, k in ((.95, .20, 0), (1.25, .32, .5), (1.75, .80, 1))]) + (m,))
    return X
CARAM = ((.95, .05, .08), (.98, .70, .03), (.05, .60, .20), (.05, .35, .95), (.90, .15, .60))
class Lluvia:       # caramelos que caen
    def __init__(s, n=900): r = random_(9); s.k = r.uniform(0, 1, (n, 7)); me = [libre('car', caramelo(c), (0, 0, -99)).data for c in CARAM]; s.o = [objeto('caramelo', me[i % 5], {}, (0, 0, -99)) for i in range(n)]
    def pon(s, t, c, amp, alto=9., v=5.5, esc=1.0, n=600):
        for o, k in zip(s.o[:n], s.k): z = alto*k[2] + 1.2 - v*(.8 + .4*k[3])*(t + 10); z = z % (alto + .8) + .05; o.location = (c[0] + (k[0]-.5)*amp[0], c[1] + (k[1]-.5)*amp[1], z); o.rotation_euler = (6*t*k[4] + 6*k[0], 7*t*k[5] + 6*k[1], 6*k[6]); o.scale = (esc,)*3; o.hide_render = False
    def quita(s): [setattr(o, 'hide_render', True) for o in s.o]
class Copos:       # nieve que cae cerca de la camara
    def __init__(s, n=260): r = random_(2); s.k = r.uniform(0, 1, (n, 5)); me = libre('copo', [bola((0, 0, 0), .03, mat('copo', (1, 1, 1), .8, .6), 6)], (0, 0, -99)).data; s.o = [objeto('copo', me, {}, (0, 0, -99)) for _ in range(n)]
    def pon(s, t, c, amp=(9, 10, 6)):
        for o, k in zip(s.o, s.k): o.location = (c[0] + (k[0]-.5)*amp[0] + .25*sin(t*1.3 + 9*k[3]), c[1] + k[1]*amp[1], (k[2]*amp[2] - (.9 + .5*k[4])*t) % amp[2]); o.scale = (.6 + .8*k[3],)*3; o.hide_render = False
    def quita(s): [setattr(o, 'hide_render', True) for o in s.o]
# ---------- roscon: aro que se come a bocados
class Roscon:
    FR = ((.85, .02, .03), (.02, .45, .08), (.98, .45, .02))
    def __init__(s, nu=360, nv=26):
        s.nu, s.nv = nu, nv; me = bpy.data.meshes.new('roscon'); me.from_pydata(np.zeros((nu*nv, 3)), [], rejilla(nu, nv, True, True)); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.attributes.new('miga', 'FLOAT', 'POINT'); s.me = me; m = bpy.data.materials.new('bollo'); t = m.node_tree; N = t.nodes; L = t.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .42; b.inputs['Coat Weight'].default_value = .25
        a = N.new('ShaderNodeAttribute'); a.attribute_name = 'miga'; r = N.new('ShaderNodeValToRGB'); E = r.color_ramp.elements; E[0].position = 0; E[0].color = (.50, .17, .03, 1); E[1].position = 1; E[1].color = (.98, .84, .55, 1); L.new(a.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color']); me.materials.append(m); s.o = objeto('roscon', me, {}); q = random_(6); s.B = q.uniform(0, 1, (90, 4))
        s.fr = [objeto('fruta', libre(f'fr{i}', [caja((0, 0, 0), (.42, .16, .10), mat(f'fr{i}', c, .15, coat=1.), 2.6, 14)], (0, 0, -99)).data, {}, (0, 0, -99)) for i, c in enumerate(s.FR) for _ in range(10)]; s.az = [objeto('azucar', libre('az', [caja((0, 0, 0), (.07, .06, .05), 'lana', 4, 8)], (0, 0, -99)).data if i == 0 else None, {}, (0, 0, -99)) for i in range(1)]; me = s.az[0].data; s.az += [objeto('azucar', me, {}, (0, 0, -99)) for _ in range(420)]; s.ka = q.uniform(0, 1, (421, 3))
    def pon(s, R, r, c=(0, 0, 0), k=0., esc=1.):       # R radio del aro, r grosor, k = parte comida
        u = np.linspace(0, 2*pi, s.nu, endpoint=False); v = np.linspace(0, 2*pi, s.nv, endpoint=False); U, W = np.meshgrid(u, v, indexing='ij'); g = 1 + .035*np.sin(U*9) + .02*np.sin(U*23 + 2*W); com = 0*U
        for a, b, d, e in s.B:       # cada bocado hunde una bola en el aro
            if e < k: h = np.minimum(1, (k - e)*5); D = np.sqrt(((np.angle(np.exp(1j*(U - a*2*pi))))*R/r/.95)**2 + (np.angle(np.exp(1j*(W - (b - .25)*2*pi)))/1.0)**2); com = np.maximum(com, h*np.clip(1.25 - D, 0, 1)**.6)
        rr = r*g*(1 - .80*com); X = (R + rr*np.cos(W))*np.sin(U); Y = -(R + rr*np.cos(W))*np.cos(U); Z = np.maximum(rr*np.sin(W)*.85 + r*.62*(1 - .5*com), .01); s.me.vertices.foreach_set('co', np.stack([X, Y, Z], -1).astype(np.float32).ravel()); s.me.attributes['miga'].data.foreach_set('value', np.clip(com*3, 0, 1).astype(np.float32).ravel()); s.me.update(); s.o.location = c; s.o.scale = (esc,)*3; s.o.hide_render = False; s.C = com
        def sobre(o, a, w, e_, g_): i, j = int(a/(2*pi)*s.nu) % s.nu, int((w % (2*pi))/(2*pi)*s.nv) % s.nv; o.hide_render = bool(com[i, j] > .10); q = r*g[i, j]; o.location = (c[0] + esc*(R + q*cos(w))*sin(a), c[1] - esc*(R + q*cos(w))*cos(a), c[2] + esc*(q*sin(w)*.85 + r*.62)); o.rotation_euler = (0, 0, a + g_); o.scale = (esc*e_,)*3
        for i, o in enumerate(s.fr): sobre(o, 2*pi*(i + .5)/30, pi/2 + (.45 if i % 2 else -.35), r*1.0, pi/2*(i % 3 == 0) + .3*(i % 5))
        for o, q in zip(s.az, s.ka): sobre(o, q[0]*2*pi, pi/2 + (q[1] - .5)*1.9, r*(.6 + .7*q[2]), q[1]*6)
    def quita(s): [setattr(o, 'hide_render', True) for o in [s.o, *s.fr, *s.az]]
