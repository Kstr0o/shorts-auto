# Madres, abuelas y el nieto. La abuela viene del duelo de los Reyes y la madre es la mujer del duelo de hombres contra mujeres, con delantal.
from cosas import *; import muneco as MU, mundo as MN, importlib.util as IU
def trae(d): s = IU.spec_from_file_location(f'gente_{d}', f'{AQ}/{d}/gente.py'); m = IU.module_from_spec(s); s.loader.exec_module(m); return m
trae('reyes'); AD = trae('adultos')
TIPOS.update(madre=dict(TIPOS['mujer']), nieto=dict(TIPOS['pequeno']), gordo=dict(TIPOS['pequeno'], an=.40, fo=.37, torso=.42, r_br=.075, r_pi=.095, brazo=.30, cab=(.335, .29, .275), barriga=1))
PROPIOS = dict(brocoli=((.06, .34, .05), .8), tallo=((.42, .62, .18), .7), croqueta=((.66, .30, .05), .85), billete=((.12, .50, .20), .6), jamon=((.42, .12, .035), .35), corte=((.78, .10, .08), .4), chaq=((1., .50, .01), .6)); MATS.extend(PROPIOS); _material = MU.material
material = lambda n: mat('m_' + n, *PROPIOS[n]) if n in PROPIOS else _material(n)
MU.material = MN.material = material
def brocoli(c, k=1.): v = 'brocoli'; return [(tubo([V(*c), V(*c) + V(0, 0, .06*k)], [.022*k, .030*k], 8)) + ('tallo',)] + [bola(V(*c) + V(.030*cos(a)*k, .030*sin(a)*k, .078*k), .034*k, v, 8) for a in (0, 2.1, 4.2)] + [bola(V(*c) + V(0, 0, .10*k), .036*k, v, 8)]
def plato(c, r=.20, lleno=True): c = V(*c); t = np.linspace(0, 2*pi, 25); return [caja(c, (r, r, .014), 'lana', 2., 20), (tubo(np.stack([c[0] + r*np.sin(t), c[1] - r*np.cos(t), 0*t + c[2] + .022], 1), np.full(25, .014), 6)) + ('blanco',)] + (sum([brocoli(c + V(x, y, .01), 1.0) for x, y in ((-.05, .02), (.06, -.03))], []) if lleno else [])
CROQ = lambda: 'croqueta'
def fuente(c): c = V(*c); r = random.Random(4); return plato(c, .24, False) + [caja(c + V(r.uniform(-.13, .13), r.uniform(-.13, .13), .035 + .045*(i//6)), (.055, .034, .034), CROQ(), 2.4, 10) for i in range(16)] + [bola(c + V(0, 0, .16), .05, CROQ(), 8)]
def billetes(c, k=1.): c = V(*c); v = 'billete'; return [(tubo([c + V(-.10*k, 0, 0), c + V(.10*k, 0, 0)], [.050*k, .050*k], 14)) + (v,), (tubo([c + V(-.02*k, 0, 0), c + V(.02*k, 0, 0)], [.054*k, .054*k], 14)) + ('rojo',)]
def jamon(c=(0, 0, 0), k=1., g=0.):       # tumbado, con la pezuna hacia x > 0; 1,1 de largo
    m, p = 'jamon', 'corte'; R = rot(0, 0, g); X = [tubo([V(-.44, 0, .01), V(-.30, 0, .03), V(-.10, 0, .02), V(.12, 0, 0), V(.32, 0, 0), V(.50, 0, .02)], [.15, .185, .17, .105, .055, .050], 18) + (m,), caja((-.30, -.13, .07), (.19, .075, .115), p, 2.6, 18), caja((.585, 0, .02), (.075, .045, .050), 'negro', 2.6, 12)] + [(tubo([V(-.44 + .10*i, -.205, .05 + .07*sin(i*2.)), V(-.38 + .10*i, -.207, .10 + .05*sin(i))], [.008, .008], 5)) + ('lana',) for i in range(3)]; return [((P*k) @ R.T + V(*c), F, q) for P, F, q in X]
LL = dict(plato=lambda e: plato((e['mi'] + e['md'])/2 + V(0, -.10, .03)), fuente=lambda e: fuente((e['mi'] + e['md'])/2 + V(0, -.12, .03)), chaqueta=lambda e: AD.camiseta((e['mi'] + e['md'])/2 + V(0, -.05, .03), 1.15, 'chaq'), zapa=lambda e: AD.zapatilla(e), rollo=lambda e: billetes(e['md'] + V(0, -.07, .05), 1.15), jamon=lambda e: jamon((e['mi'] + e['md'])/2 + V(0, -.12, .05), .95, 12), paraguas=lambda e: [])
def lleva(mete, e): [mete(LL[x](e), np.eye(3), V(0, 0, 0)) for x in e['extra'] if x in LL]
_madre, _abuela = VISTE['mujer'], VISTE['abuela']
def v_madre(mete, e):       # delantal con peto encima del vestido
    S = tronco(e); w = np.linspace(-.85, .85, 9); mete([banda([S(z, w*k, 1.10) for z, k in ((-.62, 1.), (-.30, 1.), (.05, .75), (.42, .62), (.60, .60))], False) + ('lana',), aro(e, -.34, .026, 1.10, 'lana')], e['Rt'], e['cad']); _madre(mete, e)
    c = e['cad']; q = np.mean(e['pies'], 0); a = np.linspace(-.80, .80, 11); L = [np.stack([mez(c[0], q[0], u) + np.sin(a)*e['a']*mez(1.10, 1.78, u), mez(c[1], q[1], u) - np.cos(a)*(e['f']*mez(1.35, 2.25, u) + .03), 0*a + mez(c[2] + e['h']*.12, c[2]*.55, u)], 1) for u in np.linspace(0, 1, 6)]; mete([banda(L, False) + ('lana',)], np.eye(3), V(0, 0, 0)); lleva(mete, e)
def v_abuela(mete, e): _abuela(mete, e); lleva(mete, e)
def v_nieto(mete, e): lleva(mete, e)
VISTE.update(madre=v_madre, abuela=v_abuela, nieto=v_nieto, gordo=v_nieto)
# ---------- colores: ellas en rojos y rosas con delantal; las abuelas, canosas y en morados, verdes y azules
COL['madre'] = [q for q in COL['mujer']]; COL['abuela'] = [q for q in COL['abuela'] if q['ropa'][0] < .5]
N_ = dict(piel=PIEL[0], pelo=PELO[0], ropa=(1., .58, .01), ropa2=(.05, .30, .85), pant=(.05, .13, .45)); a_ = {k: v for k, v in COL['abuela'][0].items() if k != 'est'}; m_ = dict(HC['mujer'], piel=(.92, .48, .29), pelo=(.20, .06, .02)); HC.clear(); HC.update(madre=m_, abuela=dict(a_, ropa=(.36, .14, .55), ropa2=(.95, .80, .55)), nieto=N_, gordo=N_); FIJO.clear(); FIJO.update(madre=('m_melena', ()), abuela=('mono', ()), nieto=('remolino', ('pecas',)), gordo=('remolino', ('pecas',)))
GESTO.update(amenaza=dict(parp=.42, abajo=.25, ceja_ang=1.4, ceja=-.10, curva=-.9, an=.95, abre=0, pup_t=.8), susto=dict(ojo=1.2, pup_t=.5, ceja=.18, ceja_ang=-.6, abre=1., curva=-.2, an=.8), pillo=dict(parp=.35, curva=1., an=.9, ceja=.06, tuerce=.4, pup=(.7, 0)), ilusion=dict(ojo=1.15, pup_t=1.15, ceja=.12, abre=.45, curva=1., an=1.1), harto=dict(parp=.42, curva=-.8, an=.8, abre=0, ceja_ang=-.3))
# ---------- movimientos
JARRAS = dict(mi=(.42, -.10, -.66), md=(.42, -.10, -.66), codo=(0, .45, -.1))
def jarras(t, f): a = 2*pi*f; return dict(quieto(t, f), torso=(-3 + 1.5*sin(a), 0, 2*sin(a)), cab=(6, 0, 4*sin(a)), pd=(.06, .06, .05*max(0, sin(2*a)), 14*max(0, sin(2*a))), **JARRAS)
def sirve(t, f): a = 2*pi*f; return dict(quieto(t, f), mi=(-.10, -.66, -.20 + .05*sin(a)), md=(-.10, -.66, -.20 + .05*sin(a)), cab=(4, 0, 4*sin(a)), codo=(0, .4, -.8))
def ensena(t, f): a = 2*pi*f; return dict(quieto(t, f), mi=(-.16, -.62, .66 + .06*sin(a)), md=(-.16, -.62, .66 + .06*sin(a)), cab=(0, 0, 5*sin(a)), codo=(0, .4, -.8))
def desmaya(t, f): a = 2*pi*f; return dict(quieto(t, 0), torso=(-8, 0, 4*sin(a)), cab=(-14, 0, 6*sin(a)), mi=(.55, -.10, .72 + .06*sin(a)), md=(-.35, -.42, -.10), codo=(0, .3, -.6))
def chis(t, f): a = 2*pi*f; return dict(quieto(t, f), torso=(8, 0, 0), cab=(4, 18*sin(a), 3), md=(-.52, -.52, .22), codo=(0, .2, -.9))
CLIP.update({
 'm_anima': ('madre', 10, lambda f: salta('madre', f), 'grita', ()), 'm_fiesta': ('madre', 10, lambda f: salta('madre', f), 'feliz', ()), 'm_zapa': ('madre', 10, lambda f: dict(salta('madre', f), md=(.25, -.20, .95)), 'grita', ('zapa',)), 'm_plato': ('madre', 8, lambda f: sirve('madre', f), 'calma', ('plato',)), 'm_jarras': ('madre', 8, lambda f: jarras('madre', f), 'amenaza', ()), 'm_chaqueta': ('madre', 8, lambda f: ensena('madre', f), 'calma', ('chaqueta',)), 'm_mira': ('madre', 8, lambda f: quieto('madre', f), 'harto', ()), 'm_susto': ('madre', 8, lambda f: dict(quieto('madre', f), mi=(-.10, -.50, .30), md=(-.10, -.50, .30), codo=(0, .2, -.9)), 'susto', ()),
 'a_anima': ('abuela', 10, lambda f: salta('abuela', f), 'grita', ()), 'a_fiesta': ('abuela', 10, lambda f: salta('abuela', f), 'feliz', ()), 'a_fuente': ('abuela', 8, lambda f: sirve('abuela', f), 'ilusion', ('fuente',)), 'a_corre': ('abuela', 12, lambda f: dict(corre('abuela', f, 0., .9), mi=(-.10, -.66, -.10), md=(-.10, -.66, -.10)), 'ilusion', ('fuente',)), 'a_chis': ('abuela', 10, lambda f: chis('abuela', f), 'pillo', ('rollo',)), 'a_mira': ('abuela', 8, lambda f: quieto('abuela', f), 'calma', ()), 'a_susto': ('abuela', 8, lambda f: desmaya('abuela', f), 'susto', ()), 'a_jamon': ('abuela', 10, lambda f: ensena('abuela', f), 'ilusion', ('jamon',))})
