# Perros y gatos cabezones puestos de pie (orejas, hocico, rabo y collar), el humano que los mantiene y el bebe que acaba de aprender a gatear.
from cosas import *; import comun as CO, muneco as MU, multitud as MT, mundo as MN, importlib.util as IU
def trae(d): s = IU.spec_from_file_location(f'gente_{d}', f'{AQ}/{d}/gente.py'); m = IU.module_from_spec(s); s.loader.exec_module(m); return m
AD = trae('adultos'); POSE['cola'] = 0.
TIPOS.update(perro=dict(oreja=.01, pierna=.24, torso=.40, an=.205, fo=.180, cab=(.320, .290, .285), p=2.5, brazo=.37, r_br=.058, r_pi=.070, mano=.078, pie=(.080, .125, .060), cuello=-.02, ojo_x=.36, ojo_z=.16, ojo_a=.25, ojo_b=.30, pup=.165, ceja_g=.036, boca_z=-.50, boca_a=.32, boca_h=.66, nariz=.03, nariz_z=-.14, barriga=1),
 gato=dict(oreja=.01, pierna=.24, torso=.38, an=.175, fo=.155, cab=(.330, .280, .262), p=2.4, brazo=.37, r_br=.046, r_pi=.056, mano=.068, pie=(.068, .110, .052), cuello=-.02, ojo_x=.38, ojo_z=.08, ojo_a=.27, ojo_b=.32, pup=.150, ceja_g=.030, boca_z=-.56, boca_a=.22, boca_h=.66, nariz=.03, nariz_z=-.22, barriga=1),
 humano=dict(TIPOS['hombre']), bebe=dict(pierna=.13, torso=.27, an=.185, fo=.170, cab=(.330, .305, .300), p=2.3, brazo=.27, r_br=.054, r_pi=.066, mano=.062, pie=(.060, .090, .050), cuello=-.03, ojo_x=.36, ojo_z=-.04, ojo_a=.25, ojo_b=.30, pup=.185, ceja_g=.024, boca_z=-.56, boca_a=.22, nariz=.07, nariz_z=-.28, mofletes=1, barriga=1))
PROPIOS = dict(ojo_g=((.66, .84, .07), .12), carton_=((.66, .40, .17), .85), carton2=((.46, .26, .10), .9), pollo=((.74, .30, .05), .30), pollo2=((.90, .50, .12), .35), hueso=((.95, .90, .76), .5), chapa=((1., .62, .10), .25), celeste=((.05, .45, .95), .4), lechuga=((.18, .62, .06), .6), cojin_=((.96, .46, .52), .8)); MATS.extend(PROPIOS); _material = MU.material
material = lambda n: mat('m_' + n, *PROPIOS[n]) if n in PROPIOS else _material(n)
MU.material = MN.material = material
# ---------- lo que llevan
def carton(c, k=1., R=None):       # un trozo de caja mordido
    R = np.eye(3) if R is None else R; r = random.Random(3); n = 15; t = np.linspace(0, 2*pi, n)[:-1]; g = np.array([r.uniform(.72, 1.1) for _ in t]); C = np.stack([.20*np.cos(t)*g, 0*t, .13*np.sin(t)*g], 1); A, B = C + V(0, -.016, 0), C + V(0, .016, 0); m = len(t); return [((np.concatenate([A, B])*k) @ R.T + V(*c), [tuple(range(m)), tuple(range(2*m - 1, m - 1, -1))] + [(i, (i+1) % m, m + (i+1) % m, m + i) for i in range(m)], 'carton_'), ((np.array([(-.12, -.018, .01), (.10, -.018, .02), (.10, -.018, .035), (-.12, -.018, .025)])*k) @ R.T + V(*c), [(0, 1, 2, 3)], 'carton2')]
def muslo(c, k=1., R=None):
    R = np.eye(3) if R is None else R; X = [(tubo([V(0, 0, .16), V(0, 0, .06), V(0, 0, -.08)], [.085, .105, .040], 14)) + ('pollo',), (tubo([V(0, 0, -.08), V(0, 0, -.22)], [.024, .022], 8)) + ('hueso',)] + [bola((s*.022, 0, -.235), .028, 'hueso', 8) for s in (-1, 1)]; return [((P*k) @ R.T + V(*c), F, m) for P, F, m in X]
def pollo(k=1., c=(0, 0, 0), R=None):       # asado entero, 0,95 de largo, apoyado en z = 0; las patas hacia x > 0
    R = np.eye(3) if R is None else R; X = [(elipsoide((.36, .27, .25), 2.3, 30)[0] + V(-.04, 0, .25), elipsoide((1, 1, 1), 2.3, 30)[1], 'pollo'), bola((-.14, -.03, .40), (.20, .17, .11), 'pollo2', 22), (tubo([V(-.36, 0, .27), V(-.46, 0, .29)], [.08, .05], 12)) + ('pollo',)]
    for s in (-1, 1): X += [(tubo([V(.02, s*.22, .24), V(.20, s*.27, .24), V(.40, s*.18, .36)], [.14, .145, .060], 14)) + ('pollo',), (tubo([V(.40, s*.18, .36), V(.52, s*.15, .42)], [.030, .028], 8)) + ('hueso',)] + [bola((.545, s*.15 + q*.024, .435), .034, 'hueso', 8) for q in (-1, 1)] + [(tubo([V(-.24, s*.24, .30), V(-.10, s*.31, .22), V(-.26, s*.33, .16)], [.070, .060, .030], 10)) + ('pollo2',)]
    return [((P*k) @ R.T + V(*c), F, m) for P, F, m in X]
def parche(H, p, cx, cz, a, b, g, m, n=22): w = np.linspace(0, 2*pi, n + 1)[:-1]; return np.array([AD.fuera(H, p, cx + a*q*cos(k), max(-.93, cz + b*q*sin(k)), g) for q in np.linspace(0, 1, 6) for k in w]), rejilla(6, n, cv=True), m
def oreja_p(H, s, k=1., m='pelo', caida=0., ab=0.):       # triangulo; caida = cuanto se echa hacia fuera
    b = V(s*H[0]*.60, .03, H[2]*.66); q = V(s*(.10 + .22*caida + .10*ab), .04*caida, .36*(1 - .62*caida))*k; O = []
    for g, d, n in ((1., 0., m), (.62, -.045, 'rosa')): P, F = tubo([b, b + q*.45, b + q*.96], np.array([.150, .098, .012])*k*g, 12); P[:, 1] = (P[:, 1] - b[1])*.45 + b[1] + d; O.append((P, F, n))
    return O
def oreja_c(H, s, l=1., m='pelo'): P, F = tubo([V(s*H[0]*.70, .0, H[2]*.84), V(s*H[0]*1.08, .0, H[2]*.66), V(s*H[0]*1.26, -.01, H[2]*.10), V(s*H[0]*1.24, -.03, -H[2]*.42*l)], [.050, .085, .108, .066], 12); return [(P, F, m)]
def panza(S, m='lana', a=.72): z = np.linspace(-.86, .74, 9); w = a*np.sqrt(np.clip(1 - ((z + .06)/.84)**2, .02, 1)); return banda([S(q, np.linspace(-v, v, 9), 1.025) for q, v in zip(z, w)], False) + (m,)
def rabo(e, P, r, m, m2=None):       # puntos respecto a la base del lomo; se menea con Q['cola']
    b = V(0, e['f']*.85, e['h']*.10); c = e['Q']['cola']; P = [(0, 0, 0), (.06, .10, -.10), (.18, .14, -.24), (.32, .10, -.36)] if e['Q']['todo'][0] > 60 else P; r = r[:len(P)]; P = [b + V(x + c*.26*(i/len(P)), y, z) for i, (x, y, z) in enumerate(P)]; X = [tubo(P, r, 10) + (m,)]
    if m2: X.append(tubo([mez(P[-2], P[-1], .4), P[-1]], [r[-2]*1.05, r[-1]*1.25], 10) + (m2,))
    return X
def collar(e, m, d): h = e['h']; t = np.linspace(0, 2*pi, 29); return [(tubo(np.stack([e['a']*.80*np.sin(t), -e['f']*.90*np.cos(t) + .005, 0*t + h*.90], 1), np.full(29, .034), 8)) + (m,), bola((0, -e['f']*1.10, h*.80), d, 'chapa', 12)]
def v_perro(mete, e):
    H, T, p, est, x, c = e['H'], e['T'], e['p'], e['est'], e['extra'], e['c']; f = lambda a, b, g=1.03: AD.fuera(H, p, a, b, g); S = tronco(e); ab = c['abre']; X = [parche(H, p, 0, -.52, .50, .40, 1.008, 'lana')]
    if est == 'p_parche': X.append(parche(H, p, .37, .16, .42, .46, 1.006, 'pelo'))
    X += [(elipsoide((H[0]*.23, H[1]*.20, H[2]*.17), 2.2, 16)[0] + f(s*.19, -.30, .98), elipsoide((1, 1, 1), 2.2, 16)[1], 'lana') for s in (-1, 1)] + [bola(f(0, -.13, 1.10), (H[0]*.19, H[1]*.15, H[2]*.13), 'negro', 16), bola(f(-.05, -.07, 1.22), (.016, .010, .010), 'blanco', 8)] + [bola(f(s*q, z, 1.19), .008, 'negro', 6) for s in (-1, 1) for q, z in ((.16, -.30), (.24, -.25), (.25, -.35))]
    for s in (-1, 1):
        if est == 'p_punta': X += oreja_p(H, s, .92)
        elif est == 'p_rizo': X += [bola((s*H[0]*1.10, .0, H[2]*z), r, 'pelo', 12) for z, r in ((.42, .10), (.05, .125), (-.36, .135))]
        else: X += oreja_c(H, s, 1.2 if est == 'p_caida' else .6)
    if est == 'p_rizo': X += [bola((.13*cos(a)*(k > 0), .02 + .11*sin(a)*(k > 0), H[2]*(1.02 + .14*(k == 0))), .125, 'pelo', 12) for k, a in enumerate([0, *np.linspace(0, 2*pi, 7)[:-1]])]
    if 'lengua' in x: q = f(.10, T['boca_z'] - .12, 1.04); X.append(tubo([q + V(0, .04, .02), q + V(.01, -.05, -.02), q + V(.02, -.06, -.13)], [.050, .056, .050], 10) + ('lengua',))
    if 'carton' in x: X += carton(f(0, -.60, 1.0) + V(0, -.09, 0), 1.15, rot(0, 0, 12))
    if 'correa' in x:       # mordida por el medio; cuelga el lazo por un lado y el mosqueton por el otro
        def red(P):
            P = np.array(P, float)
            for _ in range(2): P = np.concatenate([P[:1], np.stack([.75*P[:-1] + .25*P[1:], .25*P[:-1] + .75*P[1:]], 1).reshape(-1, 3), P[-1:]])
            return (tubo(P, [.028]*len(P), 8)) + ('celeste',)
        a, b = f(-.34, -.50, 1.06), f(.34, -.50, 1.06); X += [red([a + V(-.07, -.05, -.26), a + V(-.06, -.05, -.06), a, f(-.15, -.60, 1.15), f(.15, -.60, 1.15), b, b + V(.10, -.05, -.06), b + V(.12, -.06, -.26), b + V(.0, -.06, -.36), b + V(-.09, -.06, -.22), b + V(-.01, -.05, -.02)]), bola(a + V(-.07, -.05, -.30), (.034, .022, .050), 'chapa', 10)]
    mete(X, e['Rc'], e['cc']); mete([panza(S)] + collar(e, 'rojo', (.045, .014, .045)) + rabo(e, [(0, 0, 0), (.02, .12, .10), (.04, .17, .26), (.03, .14, .40)], [.050, .050, .044, .030], 'ropa', 'lana' if est != 'p_rizo' else None), e['Rt'], e['cad'])
    if 'muslo' in x: mete(muslo(e['md'] + V(0, -.05, .10), 1.), np.eye(3), V(0, 0, 0))
def v_gato(mete, e):
    H, T, p, est, x, c = e['H'], e['T'], e['p'], e['est'], e['extra'], e['c']; f = lambda a, b, g=1.03: AD.fuera(H, p, a, b, g); S = tronco(e); X = [parche(H, p, 0, -.56, .40, .36, 1.008, 'lana')]
    X += [(elipsoide((H[0]*.17, H[1]*.15, H[2]*.145), 2.1, 14)[0] + f(s*.14, -.37, .99), elipsoide((1, 1, 1), 2.1, 14)[1], 'lana') for s in (-1, 1)] + [bola(f(0, -.24, 1.08), (H[0]*.085, H[1]*.07, H[2]*.065), 'rosa', 12)] + [bola((s*H[0]*.93, -.03, -H[2]*.34), (H[0]*.26, H[1]*.52, H[2]*.46), 'piel', 16) for s in (-1, 1)]
    X += [tubo([f(s*.28, -.36 + .05*k, 1.10), f(s*.50, -.36 + .12*k, 1.20) + V(s*.06, -.03, 0), V(s*H[0]*1.55, -H[1]*.62, H[2]*(-.38 + .24*k))], [.008, .007, .003], 5) + ('negro',) for s in (-1, 1) for k in (-1, 0, 1)]
    for s in (-1, 1): X += oreja_p(H, s, .92, 'pelo' if est == 'g_siames' else 'piel', .9*e['Q'].get('orejas', 0.))
    if est == 'g_raya': X += [tubo([f(a, .96, 1.02), f(a*.9, .66 - .10*(a == 0), 1.03)], [.034, .016], 8) + ('pelo',) for a in (-.24, 0, .24)] + [tubo([V(s*H[0]*1.10, -.10, H[2]*z), V(s*H[0]*.99, -H[1]*.60, H[2]*(z - .03))], [.028, .010], 7) + ('pelo',) for s in (-1, 1) for z in (.14, -.10)]
    mete(X, e['Rc'], e['cc']); m = 'pelo' if est == 'g_siames' else 'ropa'; mete([panza(S, 'lana', .62)] + collar(e, 'celeste', .040) + rabo(e, [(0, 0, 0), (.06, .14, .04), (.17, .20, .18), (.20, .18, .38), (.13, .15, .54), (.17, .13, .64)], [.040, .040, .038, .037, .035, .026], m, 'pelo'), e['Rt'], e['cad'])
    if est == 'g_raya': mete([aro(e, z, .018, 1.0, 'pelo') for z in (.34, .02, -.30)], e['Rt'], e['cad'])
    if 'muslo' in x: mete(muslo(e['md'] + V(0, -.05, .10), 1.), np.eye(3), V(0, 0, 0))
    if 'pollo' in x: mete(pollo(.92, (e['mi'] + e['md'])/2 + V(-.02, -.10, -.16), rot(0, 0, -14)), np.eye(3), V(0, 0, 0))
def v_bebe(mete, e):       # panal, babero y un solo rizo
    H, a, f, h = e['H'], e['a'], e['f'], e['h']; S = tronco(e); t = np.linspace(0, 2.6*pi, 17); z = np.linspace(.55, -.02, 7)
    mete([(elipsoide((a*1.24, f*1.26, h*.36), 2.5, 24)[0] + V(0, .01, h*.06), elipsoide((1, 1, 1), 2.5, 24)[1], 'lana')] + [bola(S(-.42, np.array([s*.7]), 1.26)[0], (.035, .018, .030), 'celeste', 10) for s in (-1, 1)] + [banda([S(q, np.linspace(-v, v, 9), 1.06) for q, v in zip(z, (.3, .5, .62, .66, .60, .45, .12))], False) + ('ropa2',)], e['Rt'], e['cad'])
    mete([tubo(np.stack([.075*np.cos(t)*(1 - t/14), -.05 + .030*np.sin(t), H[2]*.97 + .05 + .018*t + .05*np.sin(t)], 1), .030*(1 - t/11), 8) + ('pelo',), bola((0, -.03, H[2]*.97), (.10, .09, .05), 'pelo', 12)], e['Rc'], e['cc'])
VISTE.update(perro=v_perro, gato=v_gato, bebe=v_bebe, humano=VISTE['hombre'])
_muneco = MU.muneco
def muneco(tipo, pose=None, gesto=None, est='', det=1., extra=()):       # a los gatos se les pone el blanco del ojo verde
    X = _muneco(tipo, pose, gesto, est, det, extra)
    if tipo == 'gato': n = max(3, int(6*det))*max(8, int(22*det)); X = [(P, F, 'ojo_g') if m == 'blanco' and len(P) == n and np.ptp(P, 0).max() > .10 else (P, F, m) for P, F, m in X]
    return X
CO.muneco = MT.muneco = muneco
# ---------- colores: ellos en marrones y cremas; ellos en grises, negros y algun naranja
def pelaje(c, o, pat): return dict(piel=c, pelo=o, ropa=c, ropa2=pat, pant=c)
B_ = (.93, .90, .84); PE = [((.78, .40, .11), (.30, .11, .03)), ((.90, .68, .36), (.62, .34, .10)), ((.40, .17, .06), (.16, .06, .025)), ((.92, .88, .80), (.34, .14, .05)), ((.62, .28, .07), (.24, .09, .03)), ((.09, .075, .08), (.05, .04, .045))]; GA = [((.34, .37, .47), (.10, .10, .16)), ((.10, .10, .13), (.05, .05, .07)), ((.86, .87, .92), (.45, .47, .56)), ((.95, .40, .05), (.60, .17, .02)), ((.52, .55, .64), (.20, .21, .30))]
COL['perro'] = [dict(pelaje(c, o, B_ if i % 2 == 0 else c), est=k) for i, (c, o) in enumerate(PE) for j, k in enumerate(('p_caida', 'p_punta', 'p_medio', 'p_parche', 'p_rizo')) if not (k == 'p_rizo' and i in (0, 4))]
COL['gato'] = [dict(pelaje(c, o, B_ if (i + j) % 2 == 0 else c), est=k) for i, (c, o) in enumerate(GA) for j, k in enumerate(('g_raya', 'g_liso', 'g_raya'))] + [dict(pelaje((.88, .80, .68), (.16, .09, .06), (.16, .09, .06)), est='g_siames')]*2
HC.clear(); HC.update(perro=pelaje(*PE[0], B_), gato=pelaje(*GA[0], B_), humano=dict(piel=(.92, .48, .29), pelo=(.16, .05, .015), ropa=(.10, .42, .20), ropa2=(.92, .92, .95), pant=(.06, .10, .28)), bebe=dict(piel=(.96, .58, .42), pelo=(.55, .22, .05), ropa=(1., .74, .12), ropa2=(.95, .30, .30), pant=(.96, .58, .42))); FIJO.clear(); FIJO.update(perro=('p_caida', ()), gato=('g_raya', ()), humano=('h_flequi', ()), bebe=('b', ()))
GESTO.update(susto=dict(ojo=1.2, pup_t=.5, ceja=.18, ceja_ang=-.6, abre=1., curva=-.2, an=.8), asco=dict(parp=.42, abajo=.25, ceja_ang=.6, ceja_d=.5, curva=-.9, an=1.1, abre=.25, tuerce=.5, dientes=1.5, lengua=0), baboso=dict(parp=.15, curva=1., abre=.95, an=1.15, ceja=.12, pup=(-.5, .1), lengua=1.3), creido=dict(parp=.50, curva=.35, an=.8, ceja=.05, abre=0), indiferente=dict(parp=.55, curva=-.15, an=.7, ceja=.02, abre=0), pena=dict(ojo=1.22, ojo_an=1.12, pup_t=1.55, ceja=.20, ceja_ang=-1.5, abre=0, curva=-.9, an=.55), ilusion=dict(ojo=1.15, pup_t=1.15, ceja=.12, abre=.55, curva=1., an=1.1), inocente=dict(ojo=1.08, ceja=.16, ceja_ang=-.7, pup=(.7, .35), abre=.10, curva=.3, an=.8), ofendido=dict(ojo=1.22, pup_t=.45, ceja=.16, ceja_d=.5, abre=.9, curva=-.5, an=1.), dormido=dict(parp=1., curva=.4, an=.7, abre=.25, ceja=.05), derretido=dict(parp=.30, ceja=.14, ceja_ang=-1.2, curva=1., an=1., abre=.15, pup=(.5, -.2)), atento=dict(ojo=1.24, pup_t=1.30, ceja=.18, ceja_ang=-.3, abre=.10, curva=.5, an=.55), apretado=dict(ojo=1.25, pup_t=.45, ceja=.16, ceja_ang=-.9, abre=.35, curva=-.9, an=.8, dientes=1.5))
# ---------- movimientos
def menea(q, f, k=1.): a = 2*pi*f; return dict(quieto(q, f), cola=k*sin(2*a), torso=(0, 0, 4*sin(2*a)*k))
def pide(q, f): a = 2*pi*f; return dict(quieto(q, f), mi=(-.10, -.62, .10 + .03*sin(a)), md=(-.10, -.62, .10 + .03*sin(a)), cab=(-6, 0, 9 + 4*sin(a)), codo=(0, .2, -.9), cola=.4*sin(2*a))
def bola_(f, mira=0.): a = 2*pi*f; return dict(todo=(84, 0, 0), torso=(0, 0, 0), cab=(-80, mira, 3*sin(a)), mi=(-.18, -.34, .40), md=(-.18, -.34, .40), pi=(.02, .16, .12, 80), pd=(-.02, .16, .12, 80), alto=-.10, codo=(0, .2, -.6), cola=.5*sin(a))       # tumbado como una hogaza, mirando a camara
def gatea(f): a = 2*pi*f; return dict(todo=(74, 0, 0), cab=(-66, 5*sin(a), 8*sin(a)), torso=(0, 0, 8*sin(a)), mi=(.10, -.95, .10 + .28*sin(a)), md=(.10, -.95, .10 - .28*sin(a)), pi=(.05, .20, .03 - .09*sin(a), 70), pd=(-.05, .20, .03 + .09*sin(a), 70))
def apunta(q, f): a = 2*pi*f; return dict(sentado(q, f), mi=(1.25, -.95, .55 + .12*sin(a)), md=(.10, -.60, -.10))
CLIP.update({'d_' + n: ('perro', k, fn, g, ex) for n, k, fn, g, ex in (
 ('anima', 10, lambda f: dict(salta('perro', f), cola=sin(4*pi*f)), 'grita', ()), ('fiesta', 10, lambda f: dict(salta('perro', f), cola=sin(4*pi*f)), 'feliz', ('lengua',)), ('corre', 12, lambda f: dict(corre('perro', f, 1.), cola=sin(4*pi*f)), 'ilusion', ('lengua',)), ('mira', 8, lambda f: menea('perro', f), 'ilusion', ()), ('carton', 8, lambda f: menea('perro', f, .6), 'inocente', ('carton',)), ('pena', 8, lambda f: pide('perro', f), 'pena', ()), ('susto', 8, lambda f: dict(quieto('perro', f), mi=(-.10, -.50, .30), md=(-.10, -.50, .30), codo=(0, .2, -.9), cad=(.02*sin(2*pi*f), 0)), 'susto', ()), ('risa', 8, lambda f: dict(quieto('perro', f), torso=(8*sin(4*pi*f), 0, 0), cab=(-10 + 6*sin(4*pi*f), 0, 6), mi=(-.10, -.45, -.30), md=(-.10, -.45, -.30), cola=sin(4*pi*f)), 'risa', ()))})
def oye(f, k): return dict(quieto('perro', f), cab=(-13, 0, 19*k), torso=(3, 0, 3*k), mi=(.06, -.22, -.90), md=(.06, -.22, -.90), cola=.3*k)       # cabeza ladeada: k de -1 a 1
CLIP.update({f'd_oye{i}': ('perro', 4, lambda f, i=i: oye(f, i/2 - 1), 'atento', ()) for i in range(5)}); CLIP['d_duerme'] = ('perro', 8, lambda f: dict(oye(f, 0), cab=(16, 0, 3*sin(2*pi*f))), 'dormido', ()); CLIP['d_correa'] = ('perro', 12, lambda f: dict(corre('perro', f, 1.), cola=sin(4*pi*f)), 'ilusion', ('correa',))
CLIP.update({'c_' + n: ('gato', k, fn, g, ex) for n, k, fn, g, ex in (
 ('anima', 10, lambda f: dict(salta('gato', f), cola=sin(4*pi*f)), 'grita', ()), ('fiesta', 10, lambda f: dict(salta('gato', f), cola=sin(4*pi*f)), 'feliz', ()), ('festin', 10, lambda f: dict(salta('gato', f), cola=sin(4*pi*f)), 'feliz', ('muslo',)), ('corre', 12, lambda f: corre('gato', f, 0.), 'ilusion', ()), ('mira', 8, lambda f: dict(quieto('gato', f), cola=sin(2*pi*f)), 'indiferente', ()), ('hogaza', 8, lambda f: bola_(f), 'indiferente', ()), ('muslo', 8, lambda f: dict(quieto('gato', f), md=(.10, -.60, .18), codo=(0, .3, -.8), cola=sin(2*pi*f)), 'creido', ('muslo',)), ('ofendido', 8, lambda f: dict(quieto('gato', f), cola=.3*sin(2*pi*f)), 'ofendido', ()), ('susto', 8, lambda f: dict(quieto('gato', f), mi=(-.10, -.50, .30), md=(-.10, -.50, .30), codo=(0, .2, -.9), cad=(.02*sin(2*pi*f), 0), orejas=1.), 'susto', ()))})
