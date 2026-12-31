# La montana de comida, el armario, el monedero con su polilla, los billetes que vuelan y la pila de platos por fregar.
from gente import *
def comidas():       # una malla por plato; la montana se hace con muchas copias
    p = mat('pan', (.80, .46, .14), .7); t = mat('tortilla', (.98, .66, .10), .5, coat=.3); q = mat('tosta', (.70, .34, .05), .6); ch = mat('chorizo', (.60, .05, .02), .4, coat=.5); cl = mat('clara', (.97, .97, .93), .35, coat=.4); y = mat('yema', (1., .55, .01), .2, coat=.6); lt = mat('lenteja', (.36, .17, .05), .4, coat=.4); r = random.Random(1); s = np.linspace(0, 2*pi, 20)
    return dict(
     croq=[caja((.10*cos(a)*d, .10*sin(a)*d, z), (.085, .052, .052), CROQ(), 2.4, 12) for a, d, z in ((0, 1, .05), (2.1, 1, .05), (4.2, 1, .05), (1, .3, .13))],
     tort=[caja((0, 0, .06), (.24, .24, .065), t, 3., 26)] + [caja((.13*cos(a), .13*sin(a), .118), (.05, .04, .012), q, 2., 8) for a in (.4, 2., 3.4, 5.)],
     pan=[(tubo([V(-.32, 0, .07), V(-.16, 0, .08), V(.16, 0, .08), V(.32, 0, .07)], [.05, .082, .082, .05], 14)) + (p,)] + [(tubo([V(x - .03, -.05, .135), V(x + .04, .05, .135)], [.018, .018], 6)) + (mat('miga', (.98, .82, .52), .8),) for x in (-.18, 0, .18)],
     chor=[(tubo([V(.15*sin(a), -.15*cos(a), .06) for a in np.linspace(.4, 5.9, 14)], np.full(14, .052), 12)) + (ch,)],
     huevo=[caja((0, 0, .02), (.20, .17, .022), cl, 2.2, 18), bola((.02, 0, .045), (.075, .075, .05), y, 14)],
     cocido=[(tubo([V(0, 0, .02), V(0, 0, .10), V(0, 0, .20)], [.13, .21, .24], 20)) + ('rojo',), bola((0, 0, .235), (.215, .215, .05), lt, 18)] + [bola((.10*cos(a), .10*sin(a), .275), .038, ch, 8) for a in (0, 2., 4.)],
     jam=[(P + V(0, 0, .16), F, m) for P, F, m in jamon(k=.8)])
def monte(n=230, R=1.35, alto=3.3):       # sitios de un monton en forma de cono: (x, y, z), de abajo arriba
    r = random.Random(9); O = []
    for i in range(n): u = (i/n)**.85; z = u*alto; q = R*(1 - u)**.8 + .10; a = i*2.39996; d = q*(1 if i % 4 else r.uniform(.3, .8)); O.append((d*cos(a), d*sin(a)*.72, z))
    return O
def armario():       # abierto hacia -y; 2,3 de ancho y 2,6 de alto; con ropa dentro
    w, w2 = mat('madera', (.40, .17, .05), .5, coat=.3), mat('fondo', (.16, .065, .02), .7); X = [(P + V(*c), F, m) for (P, F), c, m in ((caja_(1.15, .06, 2.6), (0, .55, 0), w2), (caja_(.06, .5, 2.6), (-1.12, .1, 0), w), (caja_(.06, .5, 2.6), (1.12, .1, 0), w), (caja_(1.2, .56, .14), (0, .1, 2.55), w), (caja_(1.15, .5, .10), (0, .1, 0), w))]
    for s in (-1, 1): R = rot(0, s*28); X += [((P + V(s*.50, 0, 0)) @ R.T + V(s*1.12, -.40, 0), F, m) for P, F, m in [caja((0, 0, 1.32), (.52, .035, 1.24), w, 14., 20), bola((-s*.40, -.07, 1.3), .045, 'oro', 10)]]
    X.append((tubo([V(-1.1, .1, 2.30), V(1.1, .1, 2.30)], [.025, .025], 8)) + ('gris',)); C = ((.10, .30, .70), (.75, .10, .15), (.12, .45, .30), (.55, .35, .65), (.85, .82, .75))
    for i, x in enumerate((-.88, -.68, -.48, .52, .70, .88)): X += [caja((x, .1, 1.72), (.075, .26, .46), mat(f'ropa{i % 5}', C[i % 5], .8), 3., 16)]
    r = random.Random(3); X += [caja((r.uniform(-.8, .8), r.uniform(-.2, .3), .20 + .1*(i % 3)), (.28, .20, .10), mat(f'ropa{i % 5}', C[i % 5], .8), 2.4, 14) for i in range(9)]; return X
def percha(): return [(tubo([V(0, 0, .10), V(.05, 0, .17), V(0, 0, .22)], [.014]*3, 6)) + ('gris',), (tubo([V(-.24, 0, -.03), V(0, 0, .10), V(.24, 0, -.03)], [.016]*3, 6)) + ('gris',)]
def chaqueta(k=1.): m = mat('chaq', (1., .50, .01), .6); return AD.camiseta((0, 0, 0), k, m) + [(tubo([V(0, -.05*k, -.02*k), V(0, -.075*k, -.44*k)], [.012*k]*2, 6)) + ('lana',)]
def prendas(): return [[(P, F, mat(f'pr{i}', c, .8)) for P, F, m in AD.camiseta((0, 0, .2), 1.)] for i, c in enumerate(((.10, .30, .80), (.85, .10, .15), (.10, .55, .30), (.90, .88, .80)))]
def monedero(): m = mat('monedero', (.55, .03, .08), .4, coat=.4); return [caja((0, 0, .11), (.17, .07, .13), m, 2.6, 18), caja((0, 0, -.015), (.145, .055, .03), 'negro', 2.4, 14), (tubo([V(-.16, 0, 0), V(-.10, -.06, -.01), V(.10, -.06, -.01), V(.16, 0, 0)], [.018]*4, 8)) + ('oro',), (tubo([V(-.16, 0, 0), V(-.10, .06, -.01), V(.10, .06, -.01), V(.16, 0, 0)], [.018]*4, 8)) + ('oro',)]       # boca abajo y abierto
def polilla(f):       # alas = sin(f)
    m, m2 = mat('polilla', (.70, .60, .46), .8), mat('polilla2', (.46, .36, .24), .8); h = radians(50*sin(2*pi*f)); X = [bola((0, 0, 0), (.022, .055, .022), m2, 10), bola((-.018, -.055, .018), .014, 'blanco', 8), bola((.018, -.055, .018), .014, 'blanco', 8), bola((-.018, -.067, .018), .007, 'negro', 6), bola((.018, -.067, .018), .007, 'negro', 6)]
    for s in (-1, 1): X += [(tubo([V(s*.01, -.05, .02), V(s*.04, -.09, .06)], [.004, .003], 5)) + (m2,)]; P, F = elipsoide((.085, .070, .006), 2.4, 14); R = rot(0, 0, 0); P = P + V(s*.085, .01, 0); P = np.stack([P[:, 0]*cos(h), P[:, 1], np.abs(P[:, 0])*sin(h) + P[:, 2]], 1); X.append((P, F, m))
    return X
def billete(): v = mat('billete', (.12, .50, .20), .6); return [caja((0, 0, 0), (.17, .085, .006), v, 10., 14), caja((0, 0, .002), (.05, .05, .007), mat('billete2', (.62, .85, .60), .6), 2., 12)]
def cajon(): w = mat('madera', (.40, .17, .05), .5, coat=.3); return [caja((0, 0, .20), (.42, .34, .20), w, 10., 22)] + [caja((0, -.345, z), (.40, .012, .045), mat('fondo', (.16, .065, .02), .7), 8., 12) for z in (.10, .30)]
def micro(e): c = e['md'] + V(0, -.02, .10); return [(tubo([c - V(0, 0, .10), c], [.022, .026], 8)) + ('negro',), bola(c + V(0, 0, .05), .050, 'gris', 12)]
LL['micro'] = micro; LL['loncha'] = lambda e: [caja(e['md'] + V(0, -.03, .07), (.075, .012, .10), mat('corte', (.78, .10, .08), .4, coat=.4), 2.4, 12)]
def platos(n, sem, sucio=True):       # torre de platos torcida
    r = random.Random(sem); X = []; x = y = 0.
    for i in range(n):
        x += r.uniform(-.03, .03); y += r.uniform(-.02, .02); X.append(caja((x, y, .03 + .055*i), (.27, .27, .022), 'lana', 2., 18)); s = np.linspace(0, 2*pi, 21); X.append((tubo(np.stack([x + .255*np.sin(s), y - .255*np.cos(s), 0*s + .045 + .055*i], 1), np.full(21, .020), 6)) + (('lagrima', 'rojo', 'oro')[(i + sem) % 3],))
        if sucio and i % 3 == 0: a = r.uniform(3.6, 5.8); X.append(bola((x + .25*cos(a), y + .25*sin(a), .045 + .055*i), (.06, .03, .035), CROQ(), 8))
    return X
def olla(): g = mat('acero', (.60, .64, .70), .3, metal=.7); return [(tubo([V(0, 0, .02), V(0, 0, .40)], [.32, .32], 24)) + (g,), (tubo([V(-.42, 0, .30), V(.42, 0, .30)], [.035]*2, 8)) + ('negro',), bola((0, 0, .42), (.30, .30, .05), mat('lenteja', (.36, .17, .05), .4, coat=.4), 16)]
