# Los solteros (camiseta de tirantes, calzoncillos y manchas), las novias con rulos y los novios con gorro de dormir y el mismo pijama que ellas.
from cosas import *; import muneco as MU, mundo as MN, importlib.util as IU
def trae(d): s = IU.spec_from_file_location(f'gente_{d}', f'{AQ}/{d}/gente.py'); m = IU.module_from_spec(s); s.loader.exec_module(m); return m
PB = trae('pueblo'); AD, RY = PB.AD, PB.RY; JARRAS, LADOS = PB.JARRAS, PB.LADOS
TIPOS.update(soltero=dict(TIPOS['hombre'], pierna=.44, torso=.52, an=.275, fo=.235, nariz=.14, barriga=1), novia=dict(TIPOS['mujer']), novio=dict(TIPOS['hombre'], pierna=.54, torso=.50, an=.220, fo=.17, r_br=.054, r_pi=.070, mano=.078, nariz=.15))
PROPIOS = dict(mancha=((.75, .16, .02), .5), funda=((.80, .88, 1.), .8), funda2=((.42, .50, .66), .8), rulo=((.25, .80, .85), .5), queso=((1., .62, .08), .3), masa=((.72, .34, .09), .6), pepe=((.70, .06, .02), .35), manta=((.62, .05, .30), .85), manta2=((1., .62, .72), .85), almo=((.96, .95, .92), .8), hielo=((.55, .85, 1.), .08)); MATS.extend(PROPIOS); _material = MU.material
material = lambda n: mat('m_' + n, *PROPIOS[n]) if n in PROPIOS else _material(n)
MU.material = MN.material = material
# ---------- lo que llevan
def pizza(e, k='md', q=1.): c = e[k] + V(0, -.05, .12); n = 7; W_ = lambda y: .015 + .17*y; P = np.array([[c + V(b*W_(y)*q, -.012*(1 - b*b), (.36*y - .12)*q) for b in np.linspace(-1, 1, n)] for y in np.linspace(0, 1, n)]).reshape(-1, 3); return [(P, rejilla(n, n), 'queso'), (P + V(0, .02, 0), rejilla(n, n), 'masa'), (tubo([c + V(x*q, 0, .255*q) for x in (-.19, -.07, .07, .19)], [.030, .042, .042, .030], 10)) + ('masa',)] + [bola(c + V(x*q, -.018, z*q), (.036*q, .014, .036*q), 'pepe', 12) for x, z in ((-.05, .15), (.07, .12), (.0, .02))]
def almohada(e): c = (e['mi'] + e['md'])/2 + V(0, 0, .10); return [caja(c, (.34, .12, .20), 'almo', 3.2, 18)]
def tela(a, b, l, t=0., m='funda', n=11):       # sabana que cuelga entre las dos manos
    u = np.linspace(-1.25, 1.25, n); d = (b - a)/2; c = (a + b)/2; return [banda([np.array([c + d*x + V(0, -.05 - .05*np.cos(x*5 + z*3), -.05*(1 - x*x)*(1 - z) - l*z - .04*abs(x)*(abs(x) > 1)) for x in u]) for z in np.linspace(-.04, 1, 9)], False) + (m,)]
def doblada(e): c = (e['mi'] + e['md'])/2 + V(0, -.12, .03); return [caja(c + V(0, 0, .085*i), (.25 - .01*i, .17, .045), ('manta', 'manta2', 'manta')[i], 4., 18) for i in range(3)]
def fantasma(e):       # la funda por encima de todo: campana de tela, los brazos empujando y la boca que se marca
    H, c, q = e['H'], e['cc'], np.mean(e['pies'], 0); n = 40; t = np.linspace(0, 2*pi, n + 1)[:-1]; L = []; top = c[2] + H[2]*1.18; X = []
    for u, r, y in ((0, .02, 1), (.02, .16, 1), (.07, .27, 1), (.16, .345, 1), (.27, .365, .8), (.38, .345, .6), (.50, .37, .4), (.66, .42, .2), (.83, .47, .1), (1, .52, 0)):
        z = top - u*(top - .10); on = 1 + (.02 + .09*u*u)*np.sin(t*7 + 3*u)*(u > .3); L.append(np.stack([mez(q[0], c[0], y) + np.sin(t)*r*on, mez(q[1], c[1], y) - np.cos(t)*r*.94*on, 0*t + z + .02*u*np.sin(t*4)], 1))
    X.append(banda(L) + ('funda',)); h = e['cad'][2] + e['h']*.80
    for s, k in ((-1, 'mi'), (1, 'md')): a = V(e['cad'][0] + s*e['a']*.7, e['cad'][1], h); m = e[k]; X.append((tubo([a, mez(a, m, .50) - V(0, 0, .03), m, m + (m - a)*.08], [.21, .175, .135, .03], 12)) + ('funda',)); X.append(bola(m, .128, 'funda', 14))
    k = e['c']['abre']; X.append(bola(c + e['Rc'] @ V(0, -H[1]*1.12, -H[2]*.42), (.075 + .02*k, .10, .012 + .085*k), 'funda2', 14)); X += [bola(c + e['Rc'] @ V(s*H[0]*.40, -H[1]*1.10, H[2]*.12), (.060, .085, .035), 'funda2', 12) for s in (-1, 1)]; return X
def rollo(e):       # enrollada en la manta de pies a cuello
    c, z1 = e['cad'], e['cad'][2] + e['h']*.96; z0 = c[2] - e['T']['pierna']; Z = np.linspace(z0 - .04, z1, 9); Z[0] -= .09; R = [.02, .31, .31, .30, .31, .315, .31, .29, .25]; t = np.linspace(0, 2*pi, 33)[:-1]; L = [np.stack([np.sin(t)*r*(1 + .02*np.sin(5*t + z*6)), -np.cos(t)*r*.92, 0*t + z], 1) for z, r in zip(Z, R)]; a = np.linspace(.3, 1.6, 9); return [banda(L) + ('manta',), (tubo([V(0, 0, z1), V(0, 0, z1 + .02)], [.25, .20], 20)) + ('manta2',), (tubo([V(.06 + .05*sin(z*3), -r*.95, z) for z, r in zip(Z, R)], [.028]*9, 8)) + ('manta2',)] + [(tubo(np.concatenate([L[i], L[i][:1]])*V(1.02, 1.02, 1), np.full(33, .018), 6)) + ('manta2',) for i in (0, 8)]
def carambanos(e): H, T, c = e['H'], e['T'], e['cc']; return [(lambda P, F, m: (P @ e['Rc'].T + c, F, m))(*mechon(AD.fuera(H, e['p'], x, z, 1.05), (0, -.10, -1), l, .030, 6), 'hielo') for x, z, l in ((-.07, T['nariz_z'] - .10, .15), (.06, T['nariz_z'] - .10, .20), (0, -.92, .14), (-.28, -.84, .10), (.28, -.84, .12))]
LL = dict(pizza=pizza, almohada=almohada, doblada=doblada, movil=PB.movil, funda=fantasma, rollo=rollo, carambanos=carambanos, sabana=lambda e: tela(e['mi'], e['md'], .62))
def lleva(mete, e): [mete(LL[x](e), np.eye(3), V(0, 0, 0)) for x in e['extra'] if x in LL]
# ---------- ropa
def botones(e, m='lana'): S = tronco(e); return [bola(S(z, np.array([0.]), 1.04)[0], (.022, .014, .022), m, 8) for z in (-.35, .0, .35)] + [banda([S(z, np.linspace(-k, k, 5), 1.05) for z, k in ((.42, .02), (.62, .22), (.80, .50))], False) + (m,), aro(e, .80, .026, 1.02, m)]
def piernas(e):       # los calzoncillos son el color del pantalon; de medio muslo abajo, piel
    X = []
    for k, s in ((0, -1), (1, 1)): a = e['cad'] + V(s*e['a']*.42, 0, .04); q = np.asarray(e['pies'][k], float); r = e['T']['r_pi']; X += [(tubo([mez(a, q, .52), mez(a, q, .75), mez(a, q, .97)], [r*1.12, r*1.12, r*1.05], 14)) + ('piel',), (tubo([mez(a, q, .47), mez(a, q, .56)], [r*1.30, r*1.30], 14)) + ('lana',)]
    return X
def v_soltero(mete, e):
    H, T, est = e['H'], e['T'], e['est']; X = []; S = tronco(e); mete([aro(e, .76, .022, 1.02, 'lana'), bola(S(.12, np.array([.35]), .99)[0], (.060, .030, .050), 'mancha', 10), bola(S(-.12, np.array([.15]), 1.01)[0], (.030, .020, .040), 'mancha', 8)], e['Rt'], e['cad']); mete(piernas(e), np.eye(3), V(0, 0, 0))
    if est == 's_barba': X.append(AD.barba_corta(H, e['p'], e['n'](36)))
    if est == 's_gafas':
        for s in (-1, 1): t = np.linspace(0, 2*pi, 21); X.append((tubo([AD.fuera(H, e['p'], s*T['ojo_x'] + .27*np.sin(a), T['ojo_z'] + .28*np.cos(a), 1.16) for a in t], np.full(21, .016), 6)) + ('negro',))
    X and mete(X, e['Rc'], e['cc']); lleva(mete, e)
def v_novia(mete, e):
    H = e['H']; AD.v_mujer(mete, e); mete(botones(e), e['Rt'], e['cad'])
    if e['est'] == 'n_rulos': mete([(tubo([V(x*H[0] - .085, y*H[1], z*H[2]), V(x*H[0] + .085, y*H[1], z*H[2])], [.062, .062], 10)) + ('rulo',) for x, y, z in ((0, -.62, .98), (0, -.12, 1.20), (0, .42, 1.12), (-.72, -.30, .88), (.72, -.30, .88), (-.68, .30, .92), (.68, .30, .92))], e['Rc'], e['cc'])
    lleva(mete, e)
def v_novio(mete, e):
    H = e['H']; mete(botones(e), e['Rt'], e['cad']); X = []
    if e['est'] == 'o_gorro': X = RY.gorro(H, e['n'](24))
    if e['est'] == 'o_barba': X = [AD.barba_corta(H, e['p'], e['n'](36))]
    X and mete(X, e['Rc'], e['cc']); lleva(mete, e)
VISTE.update(soltero=v_soltero, novia=v_novia, novio=v_novio)
_pelo = MU.pelo
def pelo(tipo, H, p, est, det=1.): return [] if est == 'nada' else _pelo(tipo, H, p, dict(s_pelo='remolino', s_barba='pinchos', s_gafas='flequillo', s_calvo='calvo', n_rulos='rapado', n_melena='melena', n_coleta='coleta', n_mono='mono', o_gorro='flequillo', o_barba='rapado', o_pelo='pinchos').get(est, est), det)
MU.pelo = pelo
# ---------- colores: solteros en naranjas y amarillos; parejas en rosas, rojos y morados
BOX = [(.10, .28, .80), (.85, .06, .08), (.05, .45, .42)]; NAR = [(1., .42, .01), (1., .68, .02), (.92, .90, .84), (.95, .30, .02)]; PIJ = [(.95, .10, .32), (1., .34, .50), (.70, .03, .22), (.62, .12, .62)]
COL['soltero'] = [dict(piel=q, pelo=PELO[(i + 2*j) % 5], ropa=c, ropa2=(.95, .95, .95), pant=q, est=k) for i, c in enumerate(NAR) for j, k in enumerate(('s_pelo', 's_barba', 's_gafas', 's_calvo')) for q in (PIEL[(i*3 + j) % 6],)]; [q.update(pant=BOX[i % 3]) for i, q in enumerate(COL['soltero'])]
COL['novia'] = [dict(piel=PIEL[(i*3 + j) % 6], pelo=PELO[(i + 2*j) % 5], ropa=c, ropa2=(.95, .92, .95), pant=c, est=k) for i, c in enumerate(PIJ) for j, k in enumerate(('n_rulos', 'n_melena', 'n_coleta', 'n_mono'))]
COL['novio'] = [dict(piel=PIEL[(i*3 + j + 1) % 6], pelo=PELO[(i + 2*j + 1) % 5], ropa=c, ropa2=(.95, .92, .95), pant=c, est=k) for i, c in enumerate(PIJ) for j, k in enumerate(('o_gorro', 'o_barba', 'o_gorro', 'o_pelo'))]
HC.clear(); HC.update(soltero=dict(piel=(.93, .50, .30), pelo=(.16, .06, .02), ropa=NAR[0], ropa2=(.95, .95, .95), pant=BOX[0]), novia=dict(piel=(.95, .58, .40), pelo=(.40, .12, .03), ropa=PIJ[0], ropa2=(.95, .92, .95), pant=PIJ[0]), novio=dict(piel=(.90, .46, .28), pelo=(.06, .03, .02), ropa=PIJ[0], ropa2=(.95, .92, .95), pant=PIJ[0]))
FIJO.clear(); FIJO.update(soltero=('s_pelo', ()), novia=('n_rulos', ()), novio=('o_gorro', ()))
GESTO.update(dulce=dict(ojo=1.08, pup_t=1.15, ceja=.10, ceja_ang=-.5, curva=1., an=.9, abre=0), seca=dict(parp=.45, curva=-.15, an=.55, abre=0, ceja_ang=.2), sueno=dict(parp=1., curva=.7, an=.8, abre=.30, ceja=.05), frio=dict(ojo=1.1, pup_t=.6, ceja=.14, ceja_ang=-1.1, abre=.22, curva=-.5, an=1.15), lio=dict(ceja_ang=.5, ceja_d=.7, ceja=.04, abre=.08, an=.7, curva=-.4, pup=(.2, -.6)))
# ---------- movimientos
def camina(q, f): a = 2*pi*f; return dict(corre(q, f, 0., .5), torso=(6, 8*sin(a), 0), cab=(0, 0, 6*sin(a)), mi=(.10 + .08*sin(a), -.85, .02 + .10*sin(a)), md=(.10 - .08*sin(a), -.85, .02 - .10*sin(a)), codo=(0, .2, -.4))
def estrella(q, f): a = 2*pi*f; return dict(todo=(-90, 0, 0), alto=-TIPOS[q]['pierna'], torso=(0, 0, 0), cab=(4, 0, 12), mi=(.92, 0, .42 + .03*sin(a)), md=(.92, 0, .42 + .03*sin(a)), pi=(-.22, 0, .02 - TIPOS[q]['pierna'], 0), pd=(.22, 0, .02 - TIPOS[q]['pierna'], 0))
def tieso(q, f, v=1.): a = 2*pi*f; return dict(todo=(-90, 0, 0), alto=-TIPOS[q]['pierna'], torso=(0, 0, 1.5*v*sin(3*a)), cab=(6, 0, 3*v*sin(3*a)), mi=(-.10, -.40, -.25), md=(-.10, -.40, -.25), pi=(.02, 0, -TIPOS[q]['pierna'], 0), pd=(-.02, 0, -TIPOS[q]['pierna'], 0), codo=(0, .3, -.9))
def sujeta(q, f, z=-.22): a = 2*pi*f; return dict(quieto(q, f), mi=(.02, -.66, z + .03*sin(a)), md=(.02, -.66, z + .03*sin(a)), cab=(8, 0, 4*sin(a)), codo=(0, .4, -.8))
_t = lambda q, L: {f'{q[0] if q != "novio" else "o"}_{n}': (q, k, (lambda fn: lambda f: fn(q, f))(fn), g, ex) for n, k, fn, g, ex in L}
_c = [('anima', 10, salta, 'grita', ()), ('mira', 8, quieto, 'calma', ()), ('susto', 8, lambda q, f: dict(quieto(q, f), mi=(-.10, -.50, .30), md=(-.10, -.50, .30), codo=(0, .2, -.9)), 'susto', ()), ('salta', 10, salta, 'feliz', ()), ('movil', 8, PB.mira_movil, 'lio', ('movil',))]
CLIP.update(_t('soltero', _c + [('fiesta', 10, salta, 'feliz', ('pizza',)), ('almohada', 10, salta, 'feliz', ()), ('sabana', 8, lambda q, f: sujeta(q, f, .10), 'lio', ('sabana',)), ('fantasma', 14, camina, 'calma', ('funda',)), ('estrella', 8, estrella, 'sueno', ())]))
CLIP.update({k.replace('n_', 'n_', 1): v for k, v in _t('novia', _c + [('fiesta', 10, salta, 'feliz', ()), ('doblada', 8, sujeta, 'sorna', ('doblada',)), ('rollo', 6, lambda q, f: dict(tieso(q, f, .2), mi=(-.25, -.08, -.80), md=(-.25, -.08, -.80), codo=(0, .5, -.8)), 'sueno', ('rollo',))]).items()})
CLIP.update(_t('novio', _c + [('fiesta', 10, salta, 'feliz', ()), ('doblada', 8, sujeta, 'sorna', ('doblada',)), ('frio', 8, tieso, 'frio', ('carambanos',))]))
