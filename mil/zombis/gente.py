# Los zombis (verdes, con costuras, un jiron de pantalon y medio cerebro al aire) y los fantasmas (una sabana con cara que flota). La madre es la del duelo de las abuelas.
from cosas import *; import comun as CO, muneco as MU, multitud as MT, mundo as MN, importlib.util as IU
def trae(d): s = IU.spec_from_file_location(f'gente_{d}', f'{AQ}/{d}/gente.py'); m = IU.module_from_spec(s); s.loader.exec_module(m); return m
AB = trae('abuelas'); AD = AB.AD; JARRAS = AB.JARRAS
TIPOS.update(zombi=dict(TIPOS['hombre'], pierna=.52, torso=.50, an=.235, fo=.165, cab=(.30, .275, .325), p=2.5, brazo=.58, r_br=.050, r_pi=.066, mano=.088, manga=3, ojo_z=.06, ojo_a=.235, ojo_b=.265, pup=.100, ceja_g=.045, boca_a=.33, nariz=.10),
 fantasma=dict(pierna=.50, torso=.50, an=.24, fo=.24, cab=(.345, .325, .350), p=2.2, brazo=.50, ojo_x=.37, ojo_z=.04, ojo_a=.235, ojo_b=.32, pup=.165, ceja_g=.036, boca_z=-.44, boca_a=.27, nariz=.002, nariz_z=-.2))
PROPIOS = dict(pan=((.80, .42, .11), .6), miga=((.98, .84, .55), .8), lechuga=((.18, .62, .06), .6), queso=((1., .62, .08), .35), hondo=((.10, .12, .28), .9), pinza=((.95, .55, .12), .5), cubo=((.95, .18, .30), .35), espuma=((.93, .96, 1.), .9), hueso=((.93, .88, .70), .5)); MATS.extend([*PROPIOS, 'sab']); _material = MU.material
def material(n):
    if n in PROPIOS: return mat('m_' + n, *PROPIOS[n])
    m = bpy.data.materials.get('m_' + n) or _material(n)
    if n == 'sab': b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .8; b.inputs['Coat Weight'].default_value = 0; a = next(x for x in m.node_tree.nodes if x.type == 'ATTRIBUTE'); m.node_tree.links.new(a.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .16       # la tela brilla un poco en lo oscuro
    return m
MU.material = MN.material = material
# ---------- bocadillo de 0,5 de largo; m = bocados que le faltan
def bocadillo(c=(0, 0, 0), k=1., R=None):
    R = np.eye(3) if R is None else R; X = [(elipsoide((.27, .095, .055), 2.6, 20)[0] + V(0, 0, -.045), elipsoide((1, 1, 1), 2.6, 20)[1], 'pan'), (elipsoide((.27, .100, .080), 2.4, 20)[0] + V(0, 0, .050), elipsoide((1, 1, 1), 2.4, 20)[1], 'pan'), caja((0, 0, -.010), (.255, .104, .014), 'rosa', 4., 18), caja((0, 0, .008), (.250, .110, .012), 'queso', 6., 18)]; t = np.linspace(0, 2*pi, 41); X.append(tubo(np.stack([.25*np.cos(t), .100*np.sin(t), .022 + .012*np.sin(9*t)], 1), np.full(41, .016), 6) + ('lechuga',)); X += [(tubo([V(x - .03, -.075, .105), V(x + .03, -.02, .128)], [.008, .008], 5)) + ('miga',) for x in (-.14, -.04, .06, .16)]; return [((P*k) @ R.T + V(*c), F, m) for P, F, m in X]
# ---------- fantasma: la cabeza y una campana de tela que ondea. tira = (punto, fuerza): alguien tira de la tela hacia ese punto
def fantasma(Q=None, g=None, det=1., extra=()):
    Q = {**POSE, 'f': 0., 'tira': None, 'largo': 1., 'ancho': 1., **(Q or {})}; c = {**CARA, **(g or {})}; T = TIPOS['fantasma']; H = V(*T['cab']); p = T['p']; Rt = rot(*Q['torso']); Rc = Rt @ rot(*Q['cab']); G = rot(*Q['todo']); up = V(0, 0, .12 + Q['alto']); piv = V(Q['cad'][0], Q['cad'][1], .62); dob = lambda P, w: (1 - w)[:, None]*((P - piv) @ Rt.T + piv) + w[:, None]*P; n = max(18, int(44*det)); t = np.linspace(0, 2*pi, n + 1)[:-1]; a = 2*pi*Q['f']; L = []; O = []
    for u in np.linspace(0, 1, max(9, int(15*det))):
        r = np.interp(u, (0, .08, .2, .4, .6, .8, 1), (.20, .265, .285, .295, .325, .385, .46))*Q['ancho']**u; on = 1 + .13*u**1.4*np.sin(7*t + a); z = mez(1.10, .14 - .45*(Q['largo'] - 1), u) + .055*u*u*np.sin(4*t - a); P = np.stack([np.sin(t)*r*on + .05*u*u*sin(a), -np.cos(t)*r*.95*on + .10*u*u, 0*t + z], 1); P = dob(P, np.full(n, u**1.5))
        if Q['tira'] is not None: q, k = Q['tira']; q = V(*q) - up; d = np.arctan2(np.sin(t - np.arctan2(q[0], -q[1])), np.cos(t - np.arctan2(q[0], -q[1]))); w = np.clip(k*np.exp(-(d/.62)**2)*np.exp(-((u - .62)/.38)**2)*1.02, 0, 1)**1.3; P = P + (q - P)*w[:, None]
        L.append(P)
    O.append(banda(L) + ('sab',)); q, F = elipsoide((.27*Q['ancho'], .25, .02), 2., max(12, int(20*det))); O.append((q + V(0, .06, .36), F, 'hondo')); M = {}
    for s, k in ((-1, 'mi'), (1, 'md')): S_ = dob(V(s*.20, -.03, .93)[None], np.zeros(1))[0]; m = V(*Q[k]); m = V(.55, -.35, -.55) if not m.any() else m; m = Rt @ (V(s*m[0], m[1], m[2])*T['brazo']); E_ = S_ + m; d = m/(np.linalg.norm(m) + 1e-9); O.append(tubo([S_, S_ + m*.35 + V(0, 0, -.02), S_ + m*.72 + V(0, 0, -.015), E_, E_ + d*.07], [.135, .115, .088, .078, .045], max(8, int(12*det))) + ('sab',)); M[k] = E_ + d*.05
    cc = (V(0, 0, 1.10) - piv + V(Q['cad'][0], Q['cad'][1], 0)) @ Rt.T + piv + Rc @ V(0, 0, H[2]*.66); mete = lambda X, R, t_: [O.append((P @ R.T + t_, F, m)) for P, F, m in X]; q, F = elipsoide(H, p, max(18, int(40*det))); mete([(q, F, 'sab')] + cara(H, p, c, T, det), Rc, cc)
    if 'bocata' in extra: mete(bocadillo((M['mi'] + M['md'])/2 + V(0, -.05, .05), 1.), np.eye(3), V(0, 0, 0))
    if 'pinzas' in extra: mete([caja((s*.17, -.01, H[2]*.90), (.030, .045, .10), 'pinza', 6., 12) for s in (-1, 1)], Rc, cc)
    INFO.update(cabeza=G @ (cc + up), Rc=G @ Rc, mi=G @ (M['mi'] + up), md=G @ (M['md'] + up), H=H); return [((P + up) @ G.T, F, m) for P, F, m in O]
# ---------- zombi
def espuma(c, r, n, k=1): q = random.Random(k); return [bola(V(*c) + V(q.uniform(-r, r), q.uniform(-r, r), q.uniform(0, r*.5)), q.uniform(.06, .12), 'espuma', 10) for _ in range(n)]
def v_zombi(mete, e):
    H, T, p, est, x = e['H'], e['T'], e['p'], e['est'], e['extra']; S = tronco(e); f = lambda a, b, g=1.03: AD.fuera(H, p, a, b, g); X = []
    L = [(.62, .36), (.50, .50), (.40, .66), (.34, .80)] if est != 'z_calvo' else [(-.60, .62), (-.25, .70), (.12, .66), (.45, .74)]; X.append(tubo([f(*q) for q in L], np.full(len(L), .013), 6) + ('negro',)); X += [tubo([f(a - dx, b - dz), f(a + dx, b + dz)], [.011]*2, 5) + ('negro',) for a, b in [((L[i][0] + L[i+1][0])/2, (L[i][1] + L[i+1][1])/2) for i in range(len(L) - 1)] for dx, dz in (((.085, .05) if est != 'z_calvo' else (.02, .10)),)]       # costura
    X += [(elipsoide((H[0]*T['ojo_a']*1.25, H[1]*.05, H[2]*.055), 2., 12)[0] + f(s*T['ojo_x'], T['ojo_z'] - T['ojo_b'] - .03, .99), elipsoide((1, 1, 1), 2., 12)[1], 'ojera') for s in (-1, 1)]
    if est == 'z_seso': X += [bola((.07*cos(a)*(1 + .3*(k % 2)), .03 + .08*sin(a), H[2]*(.98 + .05*(k % 2))), .085, 'rosa', 10) for k, a in enumerate(np.linspace(0, 2*pi, 7)[:-1])] + [bola((0, .03, H[2]*1.08), .085, 'rosa', 10)]
    mete(X, e['Rc'], e['cc']); w = np.array([.42]); c_ = S(.18, w, .98)[0]; mete([bola(c_, (.095, .035, .10), 'negro', 14)] + [(tubo([c_ + V(-.085, -.018, z), c_ + V(0, -.040, z + .010), c_ + V(.080, -.008, z)], [.012]*3, 6)) + ('hueso',) for z in (-.05, 0, .05)] + [bola(S(-.25, np.array([-.5]), 1.0)[0], (.05, .03, .06), 'ropa2', 10)], e['Rt'], e['cad'])
    a = e['cad'] + V(e['a']*.42, 0, .04); q = np.asarray(e['pies'][1], float); r = T['r_pi']; mete([(tubo([mez(a, q, .58), mez(a, q, .78), mez(a, q, .97)], [r*1.24, r*1.22, r*1.14], 12)) + ('piel',)] + [mechon(mez(a, q, .55) + V(r*1.15*cos(k), r*1.15*sin(k), 0), (cos(k)*.25, sin(k)*.25, -1), .11, .030, 5) + ('pant',) for k in np.arange(6)*pi/3], np.eye(3), V(0, 0, 0))       # una pernera rota
    if 'bocata' in x: mete(bocadillo((e['mi'] + e['md'])/2 + V(0, -.03, .04)), np.eye(3), V(0, 0, 0))
    if 'espuma' in x: t = np.linspace(0, 2*pi, 29)[:-1]; mete(espuma((0, 0, H[2]*.95), .17, 12), e['Rc'], e['cc']); z0 = -.02; mete([banda([np.stack([r_*np.sin(t), -r_*np.cos(t), 0*t + z], 1) for r_, z in ((.02, .03), (.40, .03), (.46, .30), (.50, .56), (.54, .58), (.47, .55), (.42, .40), (.02, .40))]) + ('cubo',)] + espuma((0, 0, .50), .36, 22, 2) + espuma((0, -.25, .55), .16, 8, 3), np.eye(3), V(0, 0, z0))
def partes(X, z):       # en que trozo cae cada pieza: los primeros 20 los pone muneco() siempre en el mismo orden
    G = dict(torso=[0, 1], mi=[*range(2, 7)], md=[*range(7, 12)], pi=[*range(12, 16)], pd=[*range(16, 20)], cab=[]); [G['cab' if X[i][0][:, 2].mean() > z else 'torso'].append(i) for i in range(20, len(X))]; return G
CAIDA = dict(torso=((.02, .05, .19), (82, 12, 20), .25), cab=((-.02, -.12, .62), (4, -6, 10), .55), mi=((-.50, -.22, .07), (70, 40, 80), .45), md=((.50, -.30, .08), (-80, 60, -70), .65), pi=((-.34, .25, .10), (86, 50, 0), .30), pd=((.36, .18, .10), (-84, -40, 10), .35))       # donde acaba cada trozo, girado, y cuanto salta
def desmonta(X, k, solo=None, z=None):       # k: 0 entero, 1 en el suelo
    z = INFO['cabeza'][2] - INFO['H'][2]*1.02 if z is None else z; X = list(X)
    for g, I_ in partes(X, z).items():
        if solo and g not in solo: continue
        A = np.concatenate([X[i][0] for i in I_]); c = (A.min(0) + A.max(0))/2; d, r, h = CAIDA[g]; R = rot(*[q*k for q in r]); m = mez(c, V(*d), k) + V(0, 0, 4*h*k*(1 - k))
        for i in I_: X[i] = ((X[i][0] - c) @ R.T + m, *X[i][1:])
    return X
_muneco = MU.muneco
def muneco(tipo, pose=None, gesto=None, est='', det=1., extra=()):
    if tipo == 'fantasma': return fantasma(pose, gesto, det, extra)
    X = _muneco(tipo, pose, gesto, est, det, extra); k = (pose or {}).get('roto'); return X if not k else desmonta(X, *k)
CO.muneco = MT.muneco = muneco
VISTE.update(zombi=v_zombi); PROPIOS['ojera'] = ((.11, .22, .10), .7); MATS.append('ojera')
_pelo = MU.pelo
def pelo(tipo, H, p, est, det=1.): return _pelo(tipo, H, p, dict(z_pelo='pinchos', z_seso='rapado', z_calvo='calvo', z_melena='melena').get(est, est), det)
MU.pelo = pelo
# ---------- la madre, con el cesto de la ropa
def cesto(e): c = (e['mi'] + e['md'])/2 + V(0, -.16, -.02); t = np.linspace(0, 2*pi, 29)[:-1]; return [banda([np.stack([c[0] + r*1.35*np.sin(t), c[1] - r*np.cos(t), 0*t + c[2] + z], 1) for r, z in ((.02, -.16), (.17, -.16), (.21, .06), (.235, .08), (.20, .05), (.02, .02))]) + ('cubo',)] + [bola(c + V(x, y, .09), (.10, .09, .07), m, 12) for x, y, m in ((-.13, 0, 'lana'), (.12, .02, 'lagrima'), (0, -.06, 'lana'), (.02, .08, 'rosa'))]
AB.LL.update(cesto=cesto)
# ---------- colores
VZ = [(.30, .60, .13), (.20, .50, .17), (.44, .66, .16), (.16, .45, .26)]; TR = [(.34, .16, .09), (.28, .12, .34), (.10, .17, .34), (.42, .30, .12), (.40, .07, .07)]; PZ = [(.04, .035, .05), (.16, .15, .17), (.22, .09, .03), (.25, .12, .30)]
COL['zombi'] = [dict(piel=VZ[(i + j) % 4], pelo=PZ[(i + 2*j) % 4], ropa=c, ropa2=(.45, .40, .30), pant=((.07, .08, .14), (.14, .10, .07), (.10, .12, .10))[(i + j) % 3], est=k) for i, c in enumerate(TR) for j, k in enumerate(('z_pelo', 'z_seso', 'z_calvo', 'z_melena'))]
SB = [(.90, .93, 1.), (.90, .93, 1.), (.90, .93, 1.), (.62, .78, 1.), (.98, .74, .84), (.80, .72, 1.)]; COL['fantasma'] = [dict(sab=c, piel=c, pelo=(.06, .07, .22), est='f') for c in SB]
HC.pop('abuela'); HC.pop('nieto'); HC.pop('gordo'); HC.update(zombi=dict(piel=VZ[0], pelo=PZ[0], ropa=TR[1], ropa2=(.45, .40, .30), pant=(.07, .08, .14)), fantasma=dict(sab=SB[0], piel=SB[0], pelo=(.06, .07, .22))); FIJO.update(zombi=('z_seso', ()), fantasma=('f', ()))
GESTO.update(hambre=dict(ceja_ang=.5, ceja_d=.5, abre=.55, an=1.1, curva=.5, diente_abajo=1.3, dientes=1.2, parp=.15), ido=dict(parp=.35, ceja_d=.6, abre=.25, curva=-.2, an=1., diente_abajo=1.2, pup=(.2, .2)), bu=dict(ojo=1.15, pup_t=.7, ceja=.08, ceja_ang=1.0, abre=1.15, curva=-.2, an=1.35, lengua=1.2), burla=dict(parp=.35, curva=1., an=1., ceja=.06, tuerce=.4), fuerza=dict(ceja_ang=1.3, ceja=-.06, abre=.35, curva=-.6, an=1.1, dientes=1.6, diente_abajo=1.6, lengua=0, parp=.25), mareo=dict(parp=.45, ceja_ang=-1., ceja=.06, abre=.25, curva=-.9, an=.8, pup=(.3, -.5)))
# ---------- movimientos
def zanda(q, f): a = 2*pi*f; s = .30*sin(a); return dict(pi=(0, s, .10*max(0, cos(a)), 20*max(0, -sin(a))), pd=(.03, -s, .02, 8), alto=-.03 + .02*abs(cos(a)), torso=(13, 8*sin(a), 7*sin(a)), cab=(-8, -6*sin(a), 14 + 6*sin(a)), mi=(.02, -.88, .10 + .06*sin(a)), md=(.06, -.80, -.08 + .06*cos(a)), codo=(0, .3, -.8))
def vuela(f, inc=16, z=.0): a = 2*pi*f; return dict(f=f, alto=.07*sin(a) + z, torso=(inc, 6*sin(a), 5*sin(a + 1)), cab=(-inc*.7, 0, 5*sin(a)), mi=(.45, -.72, .10 + .12*sin(a)), md=(.45, -.72, .10 - .12*sin(a)))
def flota_(f, z=.0): a = 2*pi*f; return dict(f=f, alto=.06*sin(a) + z, torso=(2, 0, 3*sin(a)), cab=(0, 0, 4*sin(a + 1)))
def cuelga(f): a = 2*pi*f; return dict(f=f, largo=1.35, ancho=.80, torso=(0, 0, 0), cab=(10, 0, 3*sin(a)), mi=(.14, -.10, -.95), md=(.14, -.10, -.95), cad=(.02*sin(a), 0))
def sujeta(q, f, z=.16): a = 2*pi*f; return dict(quieto(q, f), mi=(-.02, -.60, z + .03*sin(a)), md=(-.02, -.60, z + .03*sin(a)), cab=(4, 0, 6*sin(a)), codo=(0, .4, -.8))
def empuja(q, f): a = 2*pi*f; return dict(torso=(24 + 3*sin(a), 0, 4*sin(a)), cab=(-16, 0, 8*sin(a)), mi=(-.02, -.92, .22), md=(-.02, -.92, .16), pi=(0, -.34 + .10*sin(a), 0, 25), pd=(0, .16 - .10*sin(a), 0, 10), alto=-.07, codo=(0, .4, -.6))
CLIP.update({'z_' + n: ('zombi', k, fn, g, ex) for n, k, fn, g, ex in (
 ('anima', 10, lambda f: dict(salta('zombi', f), cab=(-6, 0, 14*sin(2*pi*f))), 'grita', ()), ('fiesta', 10, lambda f: salta('zombi', f), 'feliz', ()), ('anda', 12, lambda f: zanda('zombi', f), 'ido', ()), ('mira', 8, lambda f: dict(quieto('zombi', f), cab=(2, 0, 16 + 4*sin(2*pi*f))), 'ido', ()), ('empuja', 8, lambda f: empuja('zombi', f), 'fuerza', ()), ('bocata', 8, lambda f: sujeta('zombi', f), 'hambre', ('bocata',)),
 ('come', 8, lambda f: dict(sujeta('zombi', f, .46), cab=(8*sin(4*pi*f), 0, 4)), 'hambre', ('bocata',)), ('gas', 10, lambda f: dict(salta('zombi', f), ), 'feliz', ()), ('garra', 8, lambda f: dict(quieto('zombi', f), mi=(.30, -.62, .62 + .08*sin(2*pi*f)), md=(.30, -.62, .62 - .08*sin(2*pi*f)), torso=(8, 0, 6*sin(2*pi*f)), codo=(0, .3, -.6)), 'grita', ()), ('susto', 8, lambda f: dict(quieto('zombi', f), mi=(-.10, -.50, .30), md=(-.10, -.50, .30), codo=(0, .2, -.9), cad=(.02*sin(2*pi*f), 0)), 'susto', ()),
 ('bano', 8, lambda f: dict(quieto('zombi', f), alto=-.34, pi=(0, .05, .14, 0), pd=(0, .05, .14, 0), mi=(.10, -.45, -.25), md=(.10, -.45, -.25), cab=(6, 0, 5*sin(2*pi*f))), 'harto', ('espuma',)))})
CLIP.update({f'z_roto{j}': ('zombi', 1, (lambda j: lambda f: dict(quieto('zombi', 0), mi=(.55, -.2, -.3), md=(.55, -.2, -.3), **({'roto': (j/8,)} if j else {})))(j), 'susto' if j < 6 else 'mareo', ()) for j in range(9)})
CLIP.update({'f_' + n: ('fantasma', k, fn, g, ex) for n, k, fn, g, ex in (
 ('anima', 10, lambda f: dict(salta('fantasma', f), f=f), 'grita', ()), ('fiesta', 10, lambda f: dict(salta('fantasma', f), f=f, todo=(0, 0, 0)), 'feliz', ()), ('vuela', 12, lambda f: vuela(f), 'feliz', ()), ('mira', 8, lambda f: flota_(f), 'calma', ()), ('burla', 8, lambda f: flota_(f), 'burla', ()), ('bocata', 8, lambda f: dict(flota_(f), mi=(.05, -.74, .10), md=(.05, -.74, .10)), 'ilusion', ('bocata',)), ('bu', 8, lambda f: dict(flota_(f), mi=(.55, -.55, .62), md=(.55, -.55, .62)), 'bu', ()), ('susto', 8, lambda f: dict(flota_(f), mi=(.02, -.60, .22), md=(.02, -.60, .22), cad=(.02*sin(4*pi*f), 0)), 'susto', ()), ('cuelga', 10, cuelga, 'mareo', ('pinzas',)))})
