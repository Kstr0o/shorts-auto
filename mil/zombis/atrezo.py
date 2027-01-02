# El cementerio de noche (luna enorme, tumbas gigantes, arboles pelados, verja), el muro con la puerta, el tendedero y la tumba mordida.
from gente import *
def lapida(k=0, muerde=0):       # de 1 de ancho y 1,25 de alto; muerde = le faltan dos bocados por arriba
    x = np.linspace(-.5, .5, 41); h = .80 + .45*np.sqrt(np.clip(1 - (x/.5)**2, 0, 1)); D = []
    if muerde:
        for cx, cz, r in ((.10, 1.24, .25), (.42, .92, .24)): w = np.abs(x - cx) < r; h = np.where(w, np.minimum(h, cz - np.sqrt(np.clip(r*r - (x - cx)**2, 0, 9))), h); D += [(cx, cz, r)]
        h = np.where(x > .5 - .24, np.minimum(h, .70), h)
    pi_, os_ = mat('piedra', (.33, .33, .44), .85), mat('piedra2', (.16, .16, .25), .9); q = lambda A, B: (np.concatenate([A, B]), [(i, i + 1, i + 1 + len(x), i + len(x)) for i in range(len(x) - 1)], pi_); L = lambda y, z: np.stack([x, 0*x + y, z], 1); X = [q(L(-.11, 0*x), L(-.11, h)), q(L(.11, h), L(.11, 0*x)), q(L(-.11, h), L(.11, h))] + [(np.array([(s*.5, -.11, 0), (s*.5, .11, 0), (s*.5, .11, h[-1 if s > 0 else 0]), (s*.5, -.11, h[-1 if s > 0 else 0])]), [(0, 1, 2, 3)], pi_) for s in (-1, 1)] + [caja((0, 0, .05), (.66, .26, .09), os_, 8., 16)]
    if k == 0: X += [caja((-.20 if muerde else 0, -.12, z), (w*(.6 if muerde else 1), .025, .035), os_, 8., 10) for z, w in ((.86, .24), (.70, .32), (.55, .20))]
    if k == 1: X += [caja((0, -.12, .74), (.045, .025, .26), os_, 8., 10), caja((0, -.12, .82), (.17, .025, .045), os_, 8., 10)]
    return X
def cruz(): m = mat('piedra', (.33, .33, .44), .85); return [caja((0, 0, .80), (.13, .11, .82), m, 7., 20), caja((0, 0, 1.12), (.46, .11, .13), m, 7., 20), caja((0, 0, .06), (.40, .28, .12), mat('piedra2', (.16, .16, .25), .9), 8., 16)]
def arbol_seco(k):
    r = random.Random(k); m = mat('tronco', (.075, .045, .07), .9); X = []
    def rama(a, d, l, g, n): b = a + d*l; c = (a + b)/2 + V(r.uniform(-.1, .1), r.uniform(-.1, .1), 0)*l; X.append(tubo([a, c, b], [g, g*.8, g*.55], 8) + (m,)); [rama(b - d*l*r.uniform(0, .25), (lambda q: q/np.linalg.norm(q))(d + V(r.uniform(-1, 1), r.uniform(-.7, .7), r.uniform(-.25, .6))), l*r.uniform(.55, .78), g*.58, n - 1) for _ in range(3 if n > 2 else 2)] if n else None
    rama(V(0, 0, -.2), V(.05, 0, 1.), 2.4, .30, 4); return X
def verja(n=12): m = mat('hierro', (.035, .035, .06), .5); return [(tubo([V(x, 0, 0), V(x, 0, 2.0), V(x, 0, 2.35)], [.05, .05, .012], 7)) + (m,) for x in np.arange(n)*.5 - n*.25 + .25] + [(tubo([V(-n*.25, 0, z), V(n*.25, 0, z)], [.045]*2, 7)) + (m,) for z in (.35, 1.75)]
def farol(): m = mat('hierro', (.035, .035, .06), .5); return [(tubo([V(0, 0, 0), V(0, 0, 2.6)], [.07, .05], 8)) + (m,), caja((0, 0, 2.85), (.20, .20, .27), mat('farol', (1., .55, .12), .5, 7.), 5., 14), caja((0, 0, 3.16), (.27, .27, .05), m, 5., 12), caja((0, 0, 2.56), (.22, .22, .04), m, 5., 12)]
CERCA = [(-3.05, .9, 0, 8), (3.1, 1.0, 1, -10), (-2.9, 3.6, 2, 5), (3.3, 4.2, 0, -6)]       # tumbas al lado de los heroes: las multitudes las rodean
def fuera_de(X, Y, r=.72): return np.all([np.hypot(X - x, Y - y) > r for x, y, *_ in CERCA], 0)
def cementerio():
    e = bpy.context.scene; e.world = cielo((.045, .030, .17), (.38, .20, .58), 1.3); g = mat('hierba', (.055, .15, .085), .95); t = g.node_tree; N, L = t.nodes, t.links; n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.1; n.inputs['Detail'].default_value = 6.; q = N.new('ShaderNodeNewGeometry'); L.new(q.outputs['Position'], n.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[0].color = (.030, .105, .070, 1); r.color_ramp.elements[1].position = .65; r.color_ramp.elements[1].color = (.085, .20, .085, 1); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], N['Principled BSDF'].inputs['Base Color'])
    libre('suelo', [suelo(0, 160, g)]); libre('lunaza', [bola((0, 0, 0), (9.5, .5, 9.5), mat('lunaza', (1., .90, .62), .9, 1.5), 40)] + [bola((x, -.45, z), (q_, .2, q_), mat('crater', (.95, .74, .42), .9, 1.1), 20) for x, z, q_ in ((-3.4, 3., 1.7), (2.8, -1.8, 2.2), (3.6, 4.2, 1.1), (-4.4, -3.2, 1.2), (-.4, 6.4, .8))], (-9, 88, 27))
    a = random.Random(7); Q = [libre(f'seco{k}', arbol_seco(k), (0, 0, -99)).data for k in range(3)]; Z = [libre('lap', x, (0, 0, -99)).data for x in (lapida(0), lapida(1), cruz())]
    for i, (x, y, k) in enumerate(((-9, 34, 2.1), (9.5, 36, 2.4), (-17, 30, 1.9), (18, 29, 2.0), (-25, 24, 2.2), (26, 22, 2.1), (-4.6, 46, 2.6), (3.8, 50, 2.5), (-34, 34, 2.6), (35, 36, 2.6))): objeto('seco', Q[i % 3], {}, (x, y, 0), a.uniform(0, 360), k)
    for i in range(46): x = -46 + 2*i + a.uniform(-.6, .6); objeto('lapz', Z[a.choice((0, 0, 1, 2))], {}, (x, 41 + a.uniform(-2, 3) - abs(x)*.25, -.05), a.uniform(-14, 14), a.uniform(2.0, 3.6))
    for x, y, k, g_ in CERCA: objeto('lapc', Z[k], {}, (x, y, 0), g_, 1.)
    v = libre('verja', verja(), (0, 0, -99)).data; [objeto('verja', v, {}, (-45 + 6*i, 44.5 - abs(-45 + 6*i)*.18, 0), 0, 1.5) for i in range(16)]; f = libre('farol', farol(), (0, 0, -99)).data; [objeto('farol', f, {}, (x, y, 0), 0, k) for x, y, k in ((-12.5, 22, 1.7), (13, 24, 1.7), (-20, 14, 1.7), (21, 13, 1.7))]; libre('humo', [bola((x, 60, 1.5), (12, 2., a.uniform(3., 5.)), mat('humo', (.36, .22, .55), 1., .35), 18) for x in np.arange(-60, 61, 11.)])
    sol((50, 0, -34), 2.9, (.68, .78, 1.), 3.); area((-6, -10, 11), (0, 3, .6), 2900, 8, (1., .82, .66)); area((9, -6, 8), (0, 2, .8), 800, 6, (.62, .66, 1.)); area((0, 26, 16), (0, 10, 0), 4200, 22, (.55, .95, .62))
def muro():       # muro de piedra con hueco de puerta en x = 0; el frente en y = 0
    r = random.Random(2); M = [mat(f'sil{i}', c, .9) for i, c in enumerate(((.36, .33, .46), (.29, .28, .41), (.42, .38, .50)))]; X = []
    for f in range(7):
        z = .24 + f*.48; x = -13 + (f % 2)*.45
        while x < 13:
            w = r.uniform(.38, .56)
            if abs(x + w*.5) > .86 + w*.5 or z > 2.55: X.append(caja((x + w*.5, .22, z), (w*.5 - .012, .22 + r.uniform(0, .035), .232), M[r.randrange(3)], 9., 12))
            x += w
    X += [caja((s*.80, .18, 1.22), (.11, .27, 1.24), 'pinza', 9., 14) for s in (-1, 1)] + [caja((0, .18, 2.50), (.92, .27, .12), 'pinza', 9., 14)]; return X
def hoja():       # la puerta: tablas, herrajes, pomo y mirilla
    m, m2, h = mat('puerta', (.44, .10, .045), .55, coat=.2), mat('puerta2', (.33, .07, .03), .6), mat('hierro', (.035, .035, .06), .5); return [caja((-.60 + .24*i, .12, 1.18), (.116, .06, 1.18), (m, m2)[i % 2], 9., 14) for i in range(6)] + [caja((0, .05, z), (.68, .03, .055), h, 8., 14) for z in (.34, 2.06)] + [bola((.50, -.02, 1.02), .075, 'oro', 16), (tubo([V(.50, .06, 1.02), V(.50, -.02, 1.02)], [.035]*2, 8)) + ('oro',)]
def vidrio():       # puerta de cristal: marco, tirador, brillos y el cartel de TIRAR
    v = mat('vidrio', (.80, .93, 1.), .05); v.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .035; d = mat('brillo', (1., 1., 1.), .4); d.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .22; A = .86; H = 2.34; m = mat('marco', (.95, .55, .06), .4, coat=.4)
    R = lambda x, l, g: ([V(x, -.012, .15), V(x + g, -.012, .15), V(x + g + .55*l, -.012, .15 + l), V(x + .55*l, -.012, .15 + l)], [(0, 1, 2, 3)], d)
    return [([V(-A, 0, .05), V(A, 0, .05), V(A, 0, H), V(-A, 0, H)], [(0, 1, 2, 3)], v), R(-.84, .75, .13), R(-.62, .75, .05), R(.20, .70, .10)] + [caja((s*(A + .05), 0, H/2), (.075, .07, H/2 + .04), m, 8., 14) for s in (-1, 1)] + [caja((0, 0, z), (A + .12, .07, .075), m, 8., 14) for z in (.06, H)] + [(tubo([V(.66, -.02, .78), V(.66, -.13, .82), V(.66, -.13, 1.34), V(.66, -.02, 1.38)], [.035]*4, 10)) + (m,), caja((0, -.02, 1.74), (.44, .035, .165), 'lana', 8., 18), caja((0, -.01, 1.74), (.48, .03, .20), 'rojo', 8., 18)]
def cartel(): return [caja((0, .02, 1.62), (.47, .035, .20), 'lana', 8., 18), caja((0, .03, 1.62), (.50, .03, .23), 'rojo', 8., 18)]
def cuerda(l=26.): return [(tubo([V(x, 0, -.10*(1 - abs(((x/4.) % 2) - 1))) for x in np.linspace(-l, l, 53)], np.full(53, .022), 6)) + ('lana',)] + [(tubo([V(x, .02, -2.4), V(x, .02, .05)], [.05]*2, 8)) + ('pinza',) for x in np.arange(-20, 21, 8.)]
