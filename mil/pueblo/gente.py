# La gente del pueblo, la de la ciudad y las vecinas. Las vecinas son las abuelas del duelo de los Reyes, de luto; los demas salen del hombre del duelo de hombres contra mujeres.
from cosas import *; import muneco as MU, mundo as MN, importlib.util as IU
def trae(d): s = IU.spec_from_file_location(f'gente_{d}', f'{AQ}/{d}/gente.py'); m = IU.module_from_spec(s); s.loader.exec_module(m); return m
RY = trae('reyes'); AD = trae('adultos')
TIPOS.update(paisano=dict(TIPOS['hombre'], pierna=.42, torso=.54, an=.30, fo=.25, nariz=.165, barriga=1), urbano=dict(TIPOS['hombre'], pierna=.54, torso=.50, an=.225, fo=.17, r_br=.054, r_pi=.070, mano=.078, nariz=.10), vecina=dict(TIPOS['abuela']))
PROPIOS = dict(paja=((.92, .66, .22), .9), pan=((.80, .44, .12), .7), carton=((.62, .36, .15), .8), tomate=((.85, .035, .02), .25), rabo=((.10, .40, .06), .6), pantalla=((.35, .75, 1.), .2), corbata=((.80, .05, .08), .5), madera_c=((.62, .36, .13), .75)); MATS.extend(PROPIOS); _material = MU.material
material = lambda n: mat('m_' + n, *PROPIOS[n], *((1.2,) if n == 'pantalla' else ())) if n in PROPIOS else _material(n)
MU.material = MN.material = material
# ---------- lo que llevan en las manos
def barra(e, k='md'): c = e[k]; return [(tubo([c + V(0, -.03, -.16), c + V(0, -.05, .10), c + V(0, -.05, .42), c + V(0, -.03, .62)], [.040, .062, .062, .036], 12)) + ('pan',)] + [(tubo([c + V(-.035, -.105, z), c + V(.035, -.105, z + .07)], [.014, .014], 6)) + ('lana',) for z in (.12, .26, .40)]
def cafe(e): c = e['mi'] + V(0, -.05, .10); return [(tubo([c - V(0, 0, .10), c + V(0, 0, .08)], [.050, .066], 14)) + ('lana',), (tubo([c - V(0, 0, .05), c + V(0, 0, .03)], [.060, .068], 14)) + ('carton',), (tubo([c + V(0, 0, .085), c + V(0, 0, .11)], [.072, .066], 14)) + ('negro',)]
def movil(e): c = e['md'] + V(0, -.04, .12); return [caja(c, (.060, .012, .115), 'negro', 6., 16), caja(c + V(0, .012, 0), (.050, .006, .100), 'pantalla', 6., 14)]
def tomate(c, r=.085): c = V(*c); return [bola(c, (r, r, r*.86), 'tomate', 14)] + [(tubo([c + V(0, 0, r*.80), c + V(.05*cos(a), .05*sin(a), r*.86)], [.012, .006], 5)) + ('rabo',) for a in (0, 1.57, 3.14, 4.71)]
def tomates(e, k=1.): c = (e['mi'] + e['md'])/2 + V(0, -.12, .02); return [caja(c, (.27*k, .17*k, .025), 'madera_c', 12., 14)] + [caja(c + V(0, s*.17*k, .08*k), (.27*k, .014, .075*k), 'madera_c', 12., 14) for s in (-1, 1)] + [caja(c + V(s*.27*k, 0, .08*k), (.014, .17*k, .075*k), 'madera_c', 12., 14) for s in (-1, 1)] + sum([tomate(c + V(x*k, y*k, .13*k + .10*k*z), .085*k) for x, y, z in ((-.17, -.08, 0), (0, -.08, 0), (.17, -.08, 0), (-.17, .08, 0), (0, .08, 0), (.17, .08, 0), (-.09, 0, 1), (.09, 0, 1), (0, 0, 1.9))], [])
LL = dict(barra=barra, cafe=cafe, movil=movil, tomates=tomates, maleta=AD.maleta)
def lleva(mete, e): [mete(LL[x](e), np.eye(3), V(0, 0, 0)) for x in e['extra'] if x in LL]
# ---------- ropa
def v_paisano(mete, e):       # boina, sombrero de paja o panuelo; chaleco de pana y faja
    H, T, est = e['H'], e['T'], e['est']; X = []; S = tronco(e); w = np.linspace(.42, 2*pi - .42, 27)
    mete([banda([S(z, w, g) for z, g in ((-.52, 1.10), (-.25, 1.10), (.10, 1.09), (.45, 1.08), (.74, 1.05))], False) + ('ropa2',), aro(e, -.50, .040, 1.08, 'corbata')], e['Rt'], e['cad'])
    if est in ('p_boina', 'p_bigote'): R = rot(-8, 0, 9); X += [((P + V(.03*H[0], .04, H[2]*.90)) @ R.T, F, 'negro') for P, F in (elipsoide((H[0]*1.20, H[1]*1.20, H[2]*.27), 2.2, 24), tubo([V(0, 0, H[2]*.22), V(0, 0, H[2]*.42)], [.022, .014], 6))]
    if est == 'p_paja': t = np.linspace(0, 2*pi, 33)[:-1]; X += [banda([np.stack([np.sin(t)*H[0]*r, -np.cos(t)*H[1]*r, 0*t + H[2]*z + .03*np.cos(2*t)*(r > 1.3)], 1) for r, z in ((.90, .62), (1.75, .52), (1.80, .55), (1.08, .70), (1.00, 1.14), (.70, 1.30), (.05, 1.32))]) + ('paja',), (tubo(np.stack([np.sin(t)*H[0]*1.09, -np.cos(t)*H[1]*1.09, 0*t + H[2]*.76], 1), np.full(32, .028), 6)) + ('corbata',)]
    if est == 'p_moza': q, F = MU.cascara(H, e['p'], 1.13, lambda a: -.62 + 1.02*np.clip(np.cos(a)*1.3 + .15, 0, 1)**.6, 26); X += [(q, F, 'ropa2'), bola((0, -H[1]*.62, -H[2]*1.02), (.07, .05, .05), 'ropa2', 10)]
    if est in ('p_bigote', 'p_boina'): X += bigote(H, T, 0, .46, .13)
    if 'palillo' in e['extra']: a = AD.fuera(H, e['p'], .16, T['boca_z'] + .02, 1.0); X.append((tubo([a, a + V(.16, -.17, .02)], [.011, .008], 6)) + ('paja',))
    X and mete(X, e['Rc'], e['cc']); lleva(mete, e)
def v_urbano(mete, e):       # traje, corbata, barba de moderno, gafas o cascos
    H, T, est = e['H'], e['T'], e['est']; X = []; S = tronco(e)
    mete([banda([S(z, np.linspace(-k, k, 5), 1.05) for z, k in ((-.05, .03), (.30, .22), (.60, .42), (.80, .55))], False) + ('lana',), banda([S(z, np.linspace(-k, k, 5), 1.10) for z, k in ((-.30, .03), (-.20, .16), (.30, .12), (.66, .08), (.80, .14))], False) + ('corbata',)], e['Rt'], e['cad'])
    if est == 'u_mono': X.append(AD.barba_corta(H, e['p'], e['n'](40)))
    if est == 'u_gafas':
        for s in (-1, 1): t = np.linspace(0, 2*pi, 21); X.append((tubo([AD.fuera(H, e['p'], s*T['ojo_x'] + .27*np.sin(a), T['ojo_z'] + .28*np.cos(a), 1.16) for a in t], np.full(21, .016), 6)) + ('negro',))
        X.append((tubo([AD.fuera(H, e['p'], x, T['ojo_z'] + .03, 1.16) for x in (-.09, .09)], [.016]*2, 6)) + ('negro',))
    if est == 'u_cascos': t = np.linspace(-pi/2, pi/2, 13); X += [(tubo(np.stack([np.sin(t)*H[0]*1.20, 0*t, np.cos(t)*H[2]*1.20], 1), np.full(13, .030), 8)) + ('negro',)] + [bola((s*H[0]*1.16, 0, -.02), (.05, .085, .10), 'corbata', 12) for s in (-1, 1)]
    if 'barbon' in e['extra']: X += barba(H, 1.5, 0)
    X and mete(X, e['Rc'], e['cc']); lleva(mete, e)
_vecina = VISTE['abuela']
def v_vecina(mete, e): _vecina(mete, e); lleva(mete, e)
VISTE.update(paisano=v_paisano, urbano=v_urbano, vecina=v_vecina)
_pelo = MU.pelo
def pelo(tipo, H, p, est, det=1.): return _pelo(tipo, H, p, dict(p_boina='rapado', p_bigote='calvo', p_paja='rapado', p_moza='coleta', u_mono='mono', u_gafas='flequillo', u_cascos='pinchos', u_moza='melena').get(est, est), det)
MU.pelo = pelo
# ---------- colores: el pueblo en verdes, ocres y pana; la ciudad en azules, grises y morados
CAM = [(.10, .42, .10), (.86, .62, .10), (.80, .80, .74), (.55, .20, .05)]; PANA = [(.24, .11, .035), (.16, .17, .05), (.30, .16, .06)]; TRA = [(.035, .06, .16), (.14, .16, .22), (.10, .05, .22), (.03, .20, .34)]; CANA = [(.62, .62, .66), (.20, .10, .04), (.80, .80, .84)]
COL['paisano'] = [dict(piel=(PIEL[0], (.85, .38, .20), PIEL[2])[(i + j) % 3], pelo=CANA[(i + j) % 3], ropa=c, ropa2=PANA[(i + j) % 3], pant=PANA[(i + 2*j + 1) % 3], est=k) for i, c in enumerate(CAM) for j, k in enumerate(('p_boina', 'p_bigote', 'p_paja', 'p_moza'))]
COL['urbano'] = [dict(piel=PIEL[(i*3 + j) % 6], pelo=PELO[(i + 2*j) % 5], ropa=c, ropa2=(.90, .90, .94), pant=c, est=k) for i, c in enumerate(TRA) for j, k in enumerate(('u_mono', 'u_gafas', 'u_cascos', 'u_moza'))]
LUTO = [((.030, .030, .050), (.75, .72, .80)), ((.10, .10, .13), (.55, .45, .62)), ((.05, .06, .14), (.80, .80, .78))]; COL['vecina'] = [dict(piel=p, pelo=c, ropa=r, ropa2=s, pant=(.03, .03, .04), est=k) for r, s in LUTO for p, c, k in ((PIEL[0], (.72, .72, .76), 'mono'), (PIEL[2], (.86, .84, .88), 'rizos'))]
HC.clear(); HC.update(paisano=dict(piel=(.90, .42, .24), pelo=(.62, .62, .66), ropa=CAM[0], ropa2=PANA[0], pant=PANA[1]), urbano=dict(piel=(.95, .56, .38), pelo=(.12, .045, .015), ropa=(.04, .10, .34), ropa2=(.92, .92, .96), pant=(.04, .10, .34)), vecina=dict(piel=PIEL[0], pelo=(.78, .78, .82), ropa=(.035, .035, .060), ropa2=(.78, .74, .84), pant=(.03, .03, .04)))
FIJO.clear(); FIJO.update(paisano=('p_boina', ()), urbano=('u_mono', ()), vecina=('mono', ()))
GESTO.update(susto=dict(ojo=1.2, pup_t=.5, ceja=.18, ceja_ang=-.6, abre=1., curva=-.2, an=.8), sorna=dict(parp=.42, curva=.7, an=.85, ceja=.05, ceja_d=.4, tuerce=.4, abre=0), cotilla=dict(ojo=1.1, ceja=.10, ceja_d=.3, curva=.6, an=.8, abre=.10, pup_t=1.1), agobio=dict(ojo=1.12, pup_t=.65, ceja=.12, ceja_ang=-1.0, abre=.35, curva=-.6, an=1.), harto=dict(parp=.42, curva=-.8, an=.8, abre=0, ceja_ang=-.3), ilusion=dict(ojo=1.15, pup_t=1.15, ceja=.12, abre=.45, curva=1., an=1.1))
# ---------- movimientos
JARRAS = dict(mi=(.42, -.10, -.66), md=(.42, -.10, -.66), codo=(0, .45, -.1)); LADOS = dict(mi=(.30, -.1, -.92), md=(.30, -.1, -.92))
def jarras(t, f): a = 2*pi*f; return dict(quieto(t, f), torso=(-3 + 1.5*sin(a), 0, 2*sin(a)), cab=(4, 0, 4*sin(a)), **JARRAS)
def sirve(t, f): a = 2*pi*f; return dict(quieto(t, f), mi=(-.10, -.66, -.20 + .05*sin(a)), md=(-.10, -.66, -.20 + .05*sin(a)), cab=(4, 0, 4*sin(a)), codo=(0, .4, -.8))
def mira_movil(t, f): a = 2*pi*f; return dict(quieto(t, f), md=(-.10, -.62, .10 + .02*sin(2*a)), mi=(.10, -.55, -.10), cab=(16, 0, 2*sin(a)), codo=(0, .4, -.8))
def cotillea(t, f): a = 2*pi*f; return dict(quieto(t, f), torso=(10 + 3*sin(a), 0, 4*sin(a)), cab=(-4, 12*sin(a), 6*cos(a)), mi=(-.12, -.50, .10), md=(-.12, -.50, .10), codo=(0, .3, -.9))
def con_prisa(t, f): a = 2*pi*f; return dict(corre(t, f, 0., 1.05), mi=(-.02, -.62, .10 + .04*sin(2*a)), md=(.10, -.45, .02))
CLIP.update({
 'p_anima': ('paisano', 10, lambda f: salta('paisano', f), 'grita', ()), 'p_fiesta': ('paisano', 10, lambda f: salta('paisano', f), 'feliz', ()), 'p_jarras': ('paisano', 8, lambda f: jarras('paisano', f), 'sorna', ()), 'p_mira': ('paisano', 8, lambda f: quieto('paisano', f), 'calma', ()), 'p_susto': ('paisano', 8, lambda f: dict(quieto('paisano', f), mi=(-.10, -.50, .30), md=(-.10, -.50, .30), codo=(0, .2, -.9)), 'susto', ()),
 'u_anima': ('urbano', 10, lambda f: salta('urbano', f), 'grita', ()), 'u_fiesta': ('urbano', 10, lambda f: salta('urbano', f), 'feliz', ('barra',)), 'u_movil': ('urbano', 8, lambda f: mira_movil('urbano', f), 'harto', ('cafe', 'movil')), 'u_prisa': ('urbano', 12, lambda f: con_prisa('urbano', f), 'agobio', ('cafe', 'barra')), 'u_maleta': ('urbano', 12, lambda f: dict(corre('urbano', f, 0., .9), mi=(.12, 0, -.95)), 'feliz', ('maleta',)), 'u_susto': ('urbano', 8, lambda f: dict(quieto('urbano', f), mi=(-.10, -.50, .30), md=(-.10, -.50, .30), codo=(0, .2, -.9)), 'susto', ()), 'u_salta': ('urbano', 10, lambda f: salta('urbano', f), 'feliz', ()),
 'v_cotilla': ('vecina', 10, lambda f: cotillea('vecina', f), 'cotilla', ()), 'v_tomate': ('vecina', 8, lambda f: sirve('vecina', f), 'ilusion', ('tomates',))})
