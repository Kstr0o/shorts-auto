# Hombres y mujeres, con lo que llevan encima en cada ronda, y la cucaracha. Se suman a los tipos de muneco.py y a los clips de multitud.py.
from ropa import *; import muneco as MU, multitud as MT
TIPOS.update(
 hombre=dict(pierna=.50, torso=.55, an=.275, fo=.20, cab=(.30, .278, .315), p=2.7, brazo=.55, r_br=.066, r_pi=.082, mano=.090, pie=(.098, .17, .065), cuello=.02, ojo_x=.33, ojo_z=.08, ojo_a=.215, ojo_b=.235, pup=.128, ceja_g=.056, boca_z=-.47, boca_a=.29, nariz=.125, nariz_z=-.15),
 mujer=dict(pierna=.52, torso=.46, an=.195, fo=.155, cab=(.285, .265, .295), p=2.5, brazo=.50, r_br=.046, r_pi=.066, mano=.070, pie=(.078, .14, .055), cuello=.03, ojo_x=.35, ojo_z=.06, ojo_a=.245, ojo_b=.275, pup=.150, ceja_g=.032, boca_z=-.50, boca_a=.29, nariz=.075, nariz_z=-.18, mofletes=1))
fuera = lambda H, p, x, z, g=1.: V(x*H[0], -max(.03, 1 - abs(x)**p - abs(z)**p)**(1/p)*H[1]*g, z*H[2])       # punto de la cara, inflado g
# ---------- lo que llevan en la mano o puesto; e trae las manos (mi, md) y los ejes de la cabeza
def maleta(e): c = e['mi'] + V(-.03, 0, -.40); return [caja(c, (.115, .24, .29), 'rojo', 5., 20), (tubo([c + V(0, -.09, .28), c + V(0, -.08, .39), c + V(0, .08, .39), c + V(0, .09, .28)], [.018]*4, 8)) + ('gris',)] + [caja(c + V(0, y, 0), (.120, .022, .296), 'oro', 6., 14) for y in (-.12, .12)]
def mapa(e):       # abierto entre las dos manos
    a, b = e['mi'], e['md']; m = (a + b)/2 + V(0, -.03, .10); n = 7; x = np.linspace(-1, 1, n); d = (b - a)/2; P = np.array([[m + d*1.05*u + V(0, .05*(-1)**i, v) for v in (-.24, .26)] for i, u in enumerate(x)]).reshape(-1, 3); F = [(2*i, 2*i + 2, 2*i + 3, 2*i + 1) for i in range(n-1)]; Q = lambda u, v: m + d*1.05*u + V(0, -.065, v); return [(P, F, 'lana'), (P + V(0, .012, 0), F, 'lana'), (tubo([Q(-.8, -.12), Q(-.45, .10), Q(-.1, -.08), Q(.25, .12), Q(.7, -.02)], [.012]*5, 6)) + ('lagrima',)] + [(tubo([Q(.7, -.02) + V(0, -.01, 0) + V(s*.05, 0, -.05), Q(.7, -.02) + V(0, -.01, 0) + V(-s*.05, 0, .05)], [.013]*2, 6)) + ('rojo',) for s in (-1, 1)]
def camiseta(c, k=1., m='pant'):       # colgando de c
    t = np.linspace(-1, 1, 9); X = [banda([np.stack([(.17 + .02*u)*t*k, -.05*np.cos(t*5 + u*2)*u*k - .035*(1 - t*t)*k, 0*t - .46*u*k], 1) for u in np.linspace(0, 1, 6)], False), banda([np.stack([(.17 + .02*u)*t*k, .035 - .05*np.cos(t*5 + u*2)*u*k, 0*t - .46*u*k], 1) for u in np.linspace(0, 1, 6)], False)]; X += [tubo([V(s*.13*k, 0, -.05*k), V(s*.27*k, .01, -.17*k)], [.062*k, .055*k], 10) for s in (-1, 1)]; return [(P + np.asarray(c), F, m) for P, F in X]
def zapatilla(e, k='md'): c = e[k] + V(0, -.02, .16); return [caja(c, (.075, .030, .19), 'rojo', 3., 16), (tubo([c + V(-.07, -.02, .06), c + V(0, -.10, .08), c + V(.07, -.02, .06)], [.035, .042, .035], 10)) + ('lana',)]
def termometro(e, v=.35): R, H, c = e['Rc'], e['H'], e['cc']; a = c + R @ fuera(H, e['p'], .10, e['T']['boca_z'], 1.0); d = R @ V(.55, -1, .10); d /= np.linalg.norm(d); return [(tubo([a, a + d*.30], [.026, .026], 10)) + ('lana',), (tubo([a + d*.10 + V(0, 0, .020), a + d*(.10 + .18*v) + V(0, 0, .020)], [.012]*2, 6)) + ('rojo',), bola(a + d*.02, .032, 'rojo', 12)]
def albornoz(e): return falda(e, 'lana', .26, 1.62), esclavina(e, 'lana', .30, 1.0, 1.22) + [aro(e, -.45, .040, 1.04, 'rosa')]
def buitre(e, c=None):       # posado en la cabeza, o suelto en c
    c = e['cc'] + e['Rc'] @ V(0, .02, e['H'][2]*1.42) if c is None else c; X = [bola(c, (.13, .17, .14), 'negro', 16), bola(c + V(0, -.10, .10), (.10, .09, .05), 'lana', 12), (tubo([c + V(0, -.10, .10), c + V(0, -.17, .22), c + V(0, -.22, .22)], [.030, .028, .034], 8)) + ('rosa',), bola(c + V(0, -.23, .25), (.058, .062, .055), 'rosa', 12), (tubo([c + V(0, -.27, .245), c + V(0, -.335, .235), c + V(0, -.350, .195)], [.026, .020, .006], 8)) + ('oro',)]
    for s in (-1, 1): X += [bola(c + V(s*.030, -.278, .275), .020, 'blanco', 8), bola(c + V(s*.032, -.294, .272), .010, 'negro', 6), bola(c + V(s*.10, .05, .0), (.045, .15, .10), 'negro', 12), (tubo([c + V(s*.05, -.02, -.10), c + V(s*.05, -.04, -.17)], [.014]*2, 6)) + ('oro',)]
    return X
def panuelo(e): H, c = e['H'], e['cc']; t = np.linspace(-1, 1, 11); return [(lambda q: (q[0] @ e['Rc'].T + c, q[1], 'lagrima'))(banda([np.stack([.62*t*H[0], np.array([fuera(H, e['p'], .62*u, z, 1.07)[1] for u in t]), 0*t + z*H[2] + .012*np.sin(t*6)], 1) for z in (.40, .52, .66, .80)], False))]
LLEVA = dict(maleta=maleta, mapa=mapa, zapatilla=zapatilla, termo=termometro, fiebre=lambda e: termometro(e, .9), buitre=buitre, panuelo=panuelo, camiseta=lambda e: camiseta((e['mi'] + e['md'])/2 + V(0, -.03, .02), 1.05))
def lleva(mete, e):
    [mete(LLEVA[x](e), np.eye(3), V(0, 0, 0)) for x in e['extra'] if x in LLEVA]
    if 'albornoz' in e['extra']: a, b = albornoz(e); mete(a, np.eye(3), V(0, 0, 0)); mete(b, e['Rt'], e['cad'])
def barba_corta(H, p, n):       # pegada a la cara: la boca queda dibujada encima
    d, F = elipsoide((1, 1, 1), p, n); a = np.abs(np.arctan2(d[:, 0], -d[:, 1])); z = d[:, 2]; lim = np.where(a < 1.75, -.27 + .42*np.clip((a - .75)/.7, 0, 1)**1.5, -2.); k = np.minimum(z, lim); g = np.where(z > lim, .985, 1.008 + .055*np.clip(np.hypot(a/.75, (z + .5)/.42) - .75, 0, 1)); q = d.copy(); r = np.hypot(d[:, 0], d[:, 1]) + 1e-9; m = (np.abs(d[:, 0]/r)**p + np.abs(d[:, 1]/r)**p)**(-1/p)*np.clip(1 - np.abs(k)**p, 0, 1)**(1/p); q[:, 0] = d[:, 0]/r*m; q[:, 1] = d[:, 1]/r*m; q[:, 2] = k; q[lim < -1] = d[lim < -1]*.9; return q*g[:, None]*H, F, 'pelo'
def v_hombre(mete, e):
    H, est = e['H'], e['est']; X = []
    if est == 'h_barba': X = [barba_corta(H, e['p'], e['n'](44))] + bigote(H, e['T'], 0, .30, .075)
    if est == 'h_calvo': X = bigote(H, e['T'], 0, .50, .13)
    X and mete(X, e['Rc'], e['cc']); lleva(mete, e)
def v_mujer(mete, e):       # pestanas, pendientes y cuello del vestido
    H, T, p, c = e['H'], e['T'], e['p'], e['c']; X = []
    for s in (-1, 1):
        for q in (.25, .62, 1.0): d = V(s*cos(q), -.55, sin(q)); X.append(mechon(fuera(H, p, s*(T['ojo_x'] + T['ojo_a']*1.08*cos(q)), T['ojo_z'] + T['ojo_b']*c['ojo']*1.05*sin(q)*(1 - .9*c['parp']), 1.05), d, H[0]*.27, H[0]*.040, 5) + ('negro',))
        P, F = elipsoide((.034,)*3, 2., 10); X.append((P + V(s*H[0]*1.14, -.01, -H[2]*.40), F, 'oro'))
    mete(X, e['Rc'], e['cc'])
    if e['est'] in ('m_melena', 'm_mono') and 'albornoz' not in e['extra']: mete(falda(e, 'ropa', e['cad'][2]*.46, 1.92), np.eye(3), V(0, 0, 0))
    lleva(mete, e)
VISTE.update(hombre=v_hombre, mujer=v_mujer)
_pelo = MU.pelo
def pelo(tipo, H, p, est, det=1.):
    b = dict(h_barba='rapado', h_calvo='calvo', h_flequi='flequillo', h_pinchos='pinchos', m_melena='melena', m_coleta='coleta', m_mono='mono', m_corto='flequillo').get(est, est); return _pelo(tipo, H, p, b, det)
MU.pelo = pelo
# ---------- colores: ellos en azules y ellas en rosas y rojos, para distinguirlos de lejos
AZ = [(.015, .13, .85), (.02, .30, .80), (.01, .07, .50), (.05, .45, .75)]; RS = [(.90, .03, .30), (.95, .16, .10), (.80, .02, .45), (1., .30, .32)]; _c = lambda L, E, S, PT: [dict(piel=PIEL[(i*3 + j) % 6], pelo=PELO[(i + 2*j) % 5], ropa=r, ropa2=S, pant=PT[(i + j) % len(PT)], est=k) for i, r in enumerate(L) for j, k in enumerate(E)]
COL['hombre'] = _c(AZ, ('h_barba', 'h_calvo', 'h_flequi', 'h_pinchos'), (.92, .92, .95), [(.03, .035, .07), (.18, .12, .06), (.10, .10, .13)]); COL['mujer'] = _c(RS, ('m_melena', 'm_coleta', 'm_mono', 'm_corto'), (.95, .90, .92), [(.05, .08, .22), (.03, .035, .07), (.55, .02, .20)]); [q.update(pant=q['ropa']) for q in COL['mujer'] if q['est'] in ('m_melena', 'm_mono')]       # medias del color de la falda
HC.clear(); HC.update(hombre=dict(piel=(.92, .48, .29), pelo=(.10, .035, .012), ropa=AZ[0], ropa2=(.92, .92, .95), pant=(.03, .035, .07)), mujer=dict(piel=(.95, .56, .38), pelo=(.28, .09, .02), ropa=RS[0], ropa2=(.95, .90, .92), pant=RS[0]), pequeno=dict(piel=PIEL[3], pelo=PELO[2], ropa=(1., .52, .005), ropa2=(1., .16, .01), pant=(.05, .13, .45)))
FIJO.update(hombre=('h_barba', ()), mujer=('m_melena', ()), pequeno=('remolino', ('pecas',)))
# ---------- movimientos de las multitudes
def anda(t, f): a = 2*pi*f; return dict(corre(t, f, 0., .55), torso=(6, 6*sin(a), 0), cab=(4, -6*sin(a), 4*sin(a)), mi=(.12, 0, -.95))       # con la maleta
def huele(t, f): a = 2*pi*f; return dict(quieto(t, f), torso=(3 + 3*sin(a), 0, 0), cab=(6 + 4*sin(a), 0, 0), mi=(-.12, -.62, .44), md=(-.12, -.62, .44), codo=(0, .2, -.9))
def rebusca(t, f): a = 2*pi*f; return dict(torso=(32 + 8*sin(a), 14*sin(a), 0), cab=(-12, 0, 6*sin(a)), mi=(.12, -.60 - .3*sin(a), -.45 + .5*max(0, sin(a))), md=(.12, -.60 + .3*sin(a), -.45 + .5*max(0, -sin(a))), codo=(0, .4, -.8))
def tumbado(t, f): a = 2*pi*f; return dict(todo=(-90, 0, 0), alto=-TIPOS[t]['pierna'], torso=(0, 0, 0), cab=(8, 0, 10*sin(a)), mi=(.20, -.35, -.80), md=(.20, -.35, -.80))
def ataca(t, f): a = 2*pi*f; return dict(quieto(t, f), md=(.35, -.20, .95 + .05*sin(a)), mi=(.45, -.45, -.30), torso=(-6, 0, 0), pi=(-.06, .12, 0, 0), pd=(.06, -.10, 0, 0))
GESTO.update(harto=dict(parp=.42, curva=-.8, an=.8, abre=0, ceja_ang=-.3), agonia=dict(ceja_ang=-1.2, ceja=.08, parp=.45, abre=.45, curva=-.8, an=1., pup=(0, .4)), asco=dict(parp=.35, curva=-.5, an=.7, ceja_ang=.4, ceja_d=.4, tuerce=.4), prisa=dict(ceja_ang=.5, abre=0, curva=.2, an=.7, ojo=1.05), valiente=dict(ceja_ang=1.1, ceja=-.05, curva=.4, an=.9, abre=.12))
CLIP.update({f'{a}_{n}': (q, k, (lambda q, fn: lambda f: fn(q, f))(q, fn), g, ex) for q, a in (('hombre', 'h'), ('mujer', 'm')) for n, k, fn, g, ex in (('anima', 10, salta, 'grita', ()), ('fiesta', 10, salta, 'feliz', ()), ('mira', 8, lambda q, f: dict(quieto(q, 0), cab=(-2, 0, 0)), 'enfado', ()), ('maleta', 8, lambda q, f: dict(quieto(q, f), mi=(.12, 0, -.95)), 'feliz', ('maleta',)), ('perdido', 12, anda, 'harto', ('maleta',)), ('huele', 8, huele, 'asco', ('camiseta',)), ('rebusca', 10, rebusca, 'grita', ()), ('cama', 6, tumbado, 'agonia', ('fiebre',)), ('ataca', 8, ataca, 'valiente', ('zapatilla',)), ('huye', 12, lambda q, f: corre(q, f, 1.), 'panico', ()), ('bata', 10, salta, 'grita', ('albornoz',)), ('tiembla', 6, lambda q, f: dict(quieto(q, 0), cad=(.02*sin(2*pi*f), 0), cab=(4, 0, 5*sin(2*pi*f)), mi=(-.10, -.55, .30), md=(-.10, -.55, .30), codo=(0, .2, -.9)), 'panico', ()), ('fiebre', 12, lambda q, f: dict(corre(q, f, 0., .7), mi=(.12, 0, -.95)), 'prisa', ('termo', 'maleta')))})
# ---------- cucaracha: mira hacia -y; mide 1 de largo sin antenas; alas = 0 cerradas, 1 abiertas
CU, CU2 = (.20, .052, .012), (.36, .115, .025)
def cucaracha(f=0., alas=0., cara_=0., corona_=False):
    a = 2*pi*f; m, m2, w = mat('cuca', CU, .22, coat=.6), mat('cuca2', CU2, .25, coat=.6), mat('ala', (.75, .42, .14), .2, coat=.4); X = [bola((0, .12, .17), (.235, .44, .125), m, 24), bola((0, -.26, .20), (.205, .155, .115), m2, 20), bola((0, -.40, .22), (.125, .10, .10), m, 18)] + [(tubo([V(-.20, y, .21), V(0, y, .30 - abs(y - .1)*.12), V(.20, y, .21)], [.012]*3, 6)) + (m2,) for y in (.32, .42)]
    for s in (-1, 1):
        X += [bola((s*.062, -.475, .285), .070, 'blanco', 14), bola((s*.056 + .012*cara_, -.532, .285), .036, 'negro', 12), bola((s*.056 - .010, -.562, .300), .012, 'blanco', 8), (tubo([V(s*.03, -.44, .31), V(s*.12, -.62, .52 + .03*sin(a + s)), V(s*.26, -.80 + .04*sin(a), .58 + .05*sin(a*1. + s)), V(s*.40, -.92, .50 + .05*sin(a + s))], [.014, .011, .009, .006], 6)) + (m,), (tubo([V(s*.025, -.375 - .10, .355), V(s*.105, -.375 - .10, .372 + .02*s*cara_)], [.014]*2, 6)) + ('negro',)]
        for k, (y, q) in enumerate(((-.22, -.75), (.02, .10), (.24, .85))): b = a + pi*(k % 2) + (pi if s > 0 else 0); X.append((tubo([V(s*.15, y, .13), V(s*.33, y + q*.12 + .05*sin(b), .24 + .03*max(0, cos(b))), V(s*.45, y + q*.30 + .09*sin(b), .02 + .05*max(0, cos(b)))], [.026, .020, .010], 7)) + (m,))
        A = radians(8 + 78*alas); q = np.linspace(0, 1, 9); c, d = V(s*.05, -.14, .29 + .02*alas), V(s*sin(A), cos(A), .30*alas*(1 + .9*sin(a*6)) - .10*(1 - alas)); n = V(s*cos(A), -sin(A), 0); X.append(banda([c + np.outer(q*.62, d) + np.outer(np.sin(pi*np.clip(q*.92 + .06, 0, 1))**.7*u*.17, n) + V(0, 0, .035*(1 - u*u)) for u in np.linspace(-1, 1, 7)], False) + (m2 if alas < .5 else w,))
    X.append((tubo([V(-.05, -.500, .195), V(0, -.510, .178), V(.055, -.497, .205)], [.010]*3, 6)) + ('negro',))
    if corona_: t = np.linspace(0, 2*pi, 25)[:-1]; al = .06 + .075*np.abs(2*((t*5/(2*pi)) % 1) - 1); L = [np.stack([r*np.sin(t), -.40 - r*np.cos(t), .33 + z], 1) for r, z in ((.095, 0*t), (.11, al), (.10, al), (.085, 0*t))]; X.append(banda(L) + ('oro',))
    return X
