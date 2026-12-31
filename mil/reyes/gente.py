# Papas Noel, Reyes Magos, abuelas con paraguas, el nino que espera y los camellos. Se suman a los tipos de muneco.py y a los clips de multitud.py.
from ropa import *; import muneco as MU, multitud as MT
TIPOS.update(
 papanoel=dict(pierna=.34, torso=.66, an=.40, fo=.36, cab=(.335, .305, .315), p=2.5, brazo=.56, r_br=.082, r_pi=.105, mano=.105, pie=(.125, .20, .085), cuello=-.02, ojo_x=.31, ojo_z=.09, ojo_a=.19, ojo_b=.22, pup=.12, ceja_g=.062, boca_z=-.40, boca_a=.25, boca_h=.58, nariz=.19, nariz_z=-.13, mofletes=1, barriga=1, puno='lana'),
 rey=dict(pierna=.50, torso=.56, an=.27, fo=.21, cab=(.295, .275, .31), p=2.6, brazo=.55, r_br=.066, r_pi=.075, mano=.085, pie=(.095, .17, .065), cuello=.02, ojo_x=.33, ojo_z=.07, ojo_a=.215, ojo_b=.235, pup=.128, ceja_g=.052, boca_z=-.42, boca_a=.26, boca_h=.60, nariz=.12, nariz_z=-.15, puno='oro'),
 abuela=dict(pierna=.26, torso=.42, an=.25, fo=.22, cab=(.275, .258, .265), p=2.6, brazo=.40, r_br=.052, r_pi=.055, mano=.070, pie=(.080, .13, .055), cuello=-.01, ojo_x=.36, ojo_z=.06, ojo_a=.235, ojo_b=.255, pup=.125, ceja_g=.030, boca_z=-.52, boca_a=.30, nariz=.13, nariz_z=-.20, mofletes=1, puno='lana'))
def random_(k): return np.random.default_rng(k)
def gorro(H, n, m='ropa', cae=1.):       # gorro de Papa Noel con borde y borla
    t = np.linspace(0, 2*pi, 33); x, y = contorno(t, .60, H, 2.5, 1.12); X = [tubo(np.stack([x, y, 0*t + (.63 - .05*np.cos(t))*H[2]], 1), np.full(33, .062), 10) + ('lana',)]
    C = np.array([(0, .02, .62), (0, .04, .94), (.03, .08, 1.24), (.14, .14, 1.50), (.38, .20, 1.62), (.66, .25, 1.50), (.88, .28, 1.20)])*np.array([H[0]*cae, H[1], H[2]]); R = np.array([1.04, .93, .74, .54, .38, .25, .15])*H[0]; X.append(tubo(C, R, max(12, n)) + (m,)); q, F = elipsoide((H[0]*.27,)*3, 2., 14); X.append((q + C[-1] + V(H[0]*cae*.08, 0, -H[2]*.16), F, 'lana')); return X
def corona(H, n):       # aro con ocho picos, bolas y piedras
    t = np.linspace(0, 2*pi, 65)[:-1]; alto = .30 + .34*np.abs(2*((t*8/(2*pi)) % 1) - 1); L = []
    for g, z in ((1.09, .60 + 0*t), (1.13, .60 + alto), (1.07, .60 + alto), (1.03, .64 + 0*t)): x, y = contorno(t, .60, H, 2.6, g); L.append(np.stack([x, y, z*H[2]], 1))
    X = [banda(L) + ('oro',)]; x, y = contorno(t, .60, H, 2.6, 1.10); X.append(tubo(np.stack([x, y, 0*t + .64*H[2]], 1)[list(range(64)) + [0]], np.full(65, .026), 8) + ('oro',))
    for i in range(8): j = i*8; P, F = elipsoide((H[0]*.085,)*3, 2., 10); X.append((P + V(x[j]*1.03, y[j]*1.03, (.60 + .66)*H[2]), F, 'oro')); j = i*8 + 4; P, F = elipsoide((H[0]*.075, H[0]*.075, H[2]*.10), 2., 10); X.append((P + V(x[j]*1.04, y[j]*1.04, .76*H[2]), F, 'rojo' if i % 2 else 'lagrima'))
    q, F = elipsoide((H[0]*.98, H[1]*.98, H[2]*.52), 2.4, n); X.append((q + V(0, 0, H[2]*.62), F, 'ropa2')); return X
def v_papanoel(mete, e):
    H, T, h, n = e['H'], e['T'], e['h'], e['n']; S = tronco(e); t = np.linspace(-1, 1, 9); B = [aro(e, -.70, .075, 1.09, 'lana'), aro(e, .86, .070, .84, 'lana')]
    w = np.linspace(0, 2*pi, 41); B.append(banda([S(-.34 + d*.10, w, 1.035 if abs(d) < .9 else 1.0) for d in (-1, -.8, .8, 1)]) + ('negro',)); q, F = elipsoide((.105, .030, .085), 5., 16); y = S(-.34, np.zeros(1), 1.04)[0]; B.append((q + y, F, 'oro')); q, F = elipsoide((.066, .032, .050), 5., 14); B.append((q + y + V(0, -.006, 0), F, 'negro'))
    B.append(tubo(np.array([S(z, np.zeros(1), 1.02)[0] for z in np.linspace(-.18, .84, 9)]), np.full(9, .046), 8) + ('lana',)); mete(B, e['Rt'], e['cad'])
    mete(barba(H, 'nube', e['c']['abre']) + bigote(H, T, 0, .62, .15) + gorro(H, n(26)), e['Rc'], e['cc'])
    if 'haba' in e['extra']: mete([haba((H[0]*.30, -H[1]*1.34, -H[2]*1.02), .115)], e['Rc'], e['cc'])
def haba(c, r): t = np.linspace(-1, 1, 11); P, F = tubo(np.stack([t*r, 0*t, -r*.45*(1 - t*t)], 1), r*.62*np.sqrt(np.clip(1.05 - t*t*.75, .1, 1)), 12); return P + V(*c), F, 'haba'
def v_rey(mete, e):
    H, T, h, n, est = e['H'], e['T'], e['h'], e['n'], e['est']; w = np.linspace(0, 2*pi, 33); S = tronco(e); mete(falda(e, 'ropa', .035, 1.45, 'oro'), np.eye(3), V(0, 0, 0)); B = [aro(e, -.42, .030, 1.03, 'oro')] + esclavina(e, 'lana', .60, 1.0, 1.42)
    B += [(lambda q: (q[0] + V(0, -e['f']*1.30, h*.74), q[1], 'oro'))(elipsoide((.055, .025, .055), 2., 12))]
    g, a, f = [], e['a'], e['f']; c = e['cad']; q = np.mean(e['pies'], 0)       # manto por detras, de los hombros al suelo
    for u in np.linspace(0, 1, 8): A = np.linspace(-1.75, 1.75, 21); o = e['Rt'] @ V(0, 0, h*.86) + c; g.append(np.stack([mez(o[0], q[0], u) + np.sin(A)*a*mez(1.12, 1.95, u), mez(o[1], q[1] + .12, u) + np.cos(A)*f*mez(1.10, 2.35, u)*(1 + .05*u*np.cos(A*7)), 0*A + mez(o[2], .05 + max(0, q[2] - .15), u)], 1))
    mete([banda(g, False) + ('ropa2',), tubo(g[-1], np.full(21, .034), 8) + ('lana',)], np.eye(3), V(0, 0, 0)); mete(B, e['Rt'], e['cad'])
    mete(barba(H, dict(melchor=1.15, gaspar=.85).get(est, .60), e['c']['abre']) + bigote(H, T, 0, .52, .11) + corona(H, n(20)), e['Rc'], e['cc'])
    if 'haba' in e['extra']: mete([haba((-H[0]*.26, -H[1]*1.26, -H[2]*1.0), .105)], e['Rc'], e['cc'])
def paraguas(c, m='pant', r=.62):       # abierto y del reves: la tela hace de cuenco; c = punta que agarra la mano
    N = 8; t = np.linspace(0, 2*pi, 49)[:-1]; L = [np.stack([np.sin(t)*r*u*(1 - .10*u*np.abs(np.sin(t*N/2))), -np.cos(t)*r*u*(1 - .10*u*np.abs(np.sin(t*N/2))), 0*t + .30 + .36*u**1.9 - .03*u*np.abs(np.sin(t*N/2))], 1) for u in np.linspace(.02, 1, 9)]
    X = [banda(L) + (m,)] + [tubo([V(sin(q)*r*u, -cos(q)*r*u, .305 + .36*u**1.9) for u in np.linspace(.03, 1.03, 6)], np.full(6, .009), 6) + ('gris',) for q in np.arange(N)*2*pi/N]; X += [tubo([V(0, 0, -.12), V(0, 0, .5), V(0, 0, 1.02)], [.017]*3, 8) + ('gris',), tubo([V(0, 0, 1.0), V(0, 0, 1.12), V(.05, 0, 1.18), V(.11, 0, 1.14), V(.12, 0, 1.06)], [.028]*5, 8) + ('pelo',)]; return [(P + np.asarray(c), F, q) for P, F, q in X]
def v_abuela(mete, e):
    H, T, h, n = e['H'], e['T'], e['h'], e['n']; mete(falda(e, 'ropa', .13, 1.34, 'lana'), np.eye(3), V(0, 0, 0)); mete(esclavina(e, 'ropa2', .46, 1.0, 1.36, 'lana'), e['Rt'], e['cad']); X = []; p = e['p']
    for s in (-1, 1):       # gafas y pendientes
        t = np.linspace(0, 2*pi, 25); x = s*T['ojo_x'] + np.cos(t)*T['ojo_a']*1.34; z = T['ojo_z'] + np.sin(t)*T['ojo_b']*1.25; y = -(np.clip(1 - np.abs(x)**p - np.abs(z)**p, .02, 1))**(1/p)*1.09; X.append(tubo(np.stack([x*H[0], y*H[1], z*H[2]], 1), np.full(25, .017), 8) + ('rojo' if e['est'] == 'mono' else 'oro',)); q, F = elipsoide((.026,)*3, 2., 10); X.append((q + V(s*H[0]*1.13, -.01, -H[2]*.36), F, 'blanco'))
    mete(X, e['Rc'], e['cc']); 'paraguas' in e['extra'] and mete(paraguas(e['md']), np.eye(3), V(0, 0, 0))
def v_pequeno(mete, e):       # el nino que espera: barba de doce dias y nieve encima
    H, x = e['H'], e['extra']
    if 'barbudo' in x: mete(barba(H, 'nube', 0, 'lana') + bigote(H, e['T'], 0, .55, .13, 'lana'), e['Rc'], e['cc'])
    if 'nevado' in x: P, F = elipsoide((H[0]*1.02, H[1]*1.0, H[2]*.42), 2.3, 20); mete([(P + V(0, 0, H[2]*1.02), F, 'lana')], e['Rc'], e['cc']); mete([(lambda q: (q[0] + V(s*e['a']*1.15, 0, e['h']*1.0), q[1], 'lana'))(elipsoide((.11, .12, .06), 2.2, 14)) for s in (-1, 1)], e['Rt'], e['cad'])
    if 'tizne' in x: mete([(elipsoide((H[0]*r, H[1]*.05, H[2]*r*.8), n=12)[0] + V(X*H[0], -H[1]*1.0*(1 - abs(X)**2.7 - abs(z)**2.7)**(1/2.7) - .004, z*H[2]), elipsoide((1, 1, 1), n=12)[1], 'negro') for X, z, r in ((.40, -.52, .10), (-.36, -.62, .09), (.22, -.74, .08), (-.5, -.40, .05))], e['Rc'], e['cc'])
VISTE.update(papanoel=v_papanoel, rey=v_rey, abuela=v_abuela, pequeno=v_pequeno); MATS.append('haba')
_material = MU.material
material = lambda n: mat('m_haba', (.42, .20, .05), .35, coat=.5) if n == 'haba' else _material(n)
MU.material = material
# ---------- colores: cada rey con su pelo, su piel y su ropa
_b = (.93, .93, .95); ROJOS = [(.86, .015, .02), (.72, .01, .02), (.92, .03, .03)]
REYES = dict(melchor=dict(piel=PIEL[0], pelo=_b, ropa=(.34, .05, .72), ropa2=(.62, .02, .10)), gaspar=dict(piel=(.92, .48, .29), pelo=(.42, .13, .02), ropa=(.26, .07, .80), ropa2=(.02, .42, .22)), baltasar=dict(piel=(.20, .075, .038), pelo=(.02, .014, .012), ropa=(.46, .06, .66), ropa2=(.95, .50, .02)))
COL['papanoel'] = [dict(piel=p, pelo=_b, ropa=r, ropa2=(.012, .010, .014), pant=r, est='calvo') for r in ROJOS for p in (PIEL[0], PIEL[2], PIEL[3])]
COL['rey'] = [dict(q, pant=q['ropa'], est=k) for k, q in REYES.items()]
COL['abuela'] = [dict(piel=p, pelo=c, ropa=r, ropa2=s, pant=u, est=k) for i, (r, s, u) in enumerate((((.05, .36, .30), (.90, .30, .42), (.95, .60, .02)), ((.10, .28, .62), (.92, .70, .30), (.90, .10, .30)), ((.62, .16, .30), (.30, .62, .60), (.02, .50, .80)), ((.36, .20, .50), (.95, .86, .70), (.10, .62, .20)), ((.80, .36, .06), (.10, .30, .50), (.55, .10, .75)))) for p, c, k in ((PIEL[0], (.72, .72, .76), 'mono'), (PIEL[2], (.86, .84, .88), 'rizos'))]
_pelo = MU.pelo
def pelo(tipo, H, p, est, det=1.):
    if est in ('melchor', 'gaspar'): return _pelo(tipo, H, p, 'melena', det)
    if est == 'baltasar': return _pelo(tipo, H, p, 'rapado', det)
    if est == 'rizos':       # permanente de abuela
        H = np.asarray(H, float); r = random_(3); n = max(8, int(12*det)); O = []
        for a in np.linspace(-2.7, 2.7, 13): O.append((elipsoide((H[0]*.30,)*3, 2., n)[0] + V(sin(a + pi)*H[0]*.98, -cos(a + pi)*H[1]*.98, H[2]*(.22 + .34*(abs(a) > 1.7))), elipsoide((1, 1, 1), 2., n)[1]))
        for a in np.linspace(0, 2*pi, 10)[:-1]: O.append((elipsoide((H[0]*.36,)*3, 2., n)[0] + V(sin(a)*H[0]*.66, -cos(a)*H[1]*.66, H[2]*.84), elipsoide((1, 1, 1), 2., n)[1]))
        O.append((elipsoide((H[0]*.5,)*3, 2., n)[0] + V(0, 0, H[2]*.98), elipsoide((1, 1, 1), 2., n)[1])); return O
    return _pelo(tipo, H, p, est, det)
MU.pelo = pelo
HC.update(papanoel={k: v for k, v in COL['papanoel'][0].items() if k != 'est'}, rey=dict(REYES['melchor'], pant=REYES['melchor']['ropa']), abuela={k: v for k, v in COL['abuela'][0].items() if k != 'est'}, pequeno=dict(HC['pequeno'], ropa=(.03, .50, .62), ropa2=(.95, .72, .10), pant=(.03, .42, .54)))
HC.pop('mayor'); HC.pop('papa'); FIJO.update(papanoel=('calvo', ()), rey=('melchor', ()), abuela=('mono', ()), pequeno=('remolino', ('pecas',)))
# ---------- movimientos de las multitudes
def desliza(t, f): a = 2*pi*f; return dict(todo=(78, 0, 7*sin(a)), alto=-.34, torso=(0, 0, 0), cab=(-52, 0, 6*sin(a + 1)), mi=(.55, -.10, .80), md=(.55, -.10, .80), pi=(-.10, 0, .06*sin(a), 30), pd=(.10, 0, -.06*sin(a), 30))       # en plancha sobre la barriga
def ofrece(t, f, z=.95): a = 2*pi*f; return dict(quieto(t, f), mi=(.12, -.62, z + .06*sin(a)), md=(.12, -.62, z + .06*sin(a)), cab=(-6, 0, 5*sin(a)), codo=(0, .2, -.9))
def muerde(t, f): a = 2*pi*f; return dict(torso=(30 + 12*sin(a), 0, 0), cab=(-6 + 10*sin(a), 0, 8*sin(a/1 + 1)), mi=(.10, -.92, .05), md=(.10, -.92, .05), pi=(-.02, -.10, 0, 0), pd=(.02, .12, 0, 0), codo=(0, .4, -.8))
def monta(t, f): a = 2*pi*f; L = TIPOS[t]; return dict(alto=-L['pierna']*.55, pi=(-.20, .16, -L['pierna']*.2, 10), pd=(.20, .16, -L['pierna']*.2, 10), torso=(4*sin(a), 0, 3*sin(a)), cab=(0, 18*sin(a), 4*sin(a)), mi=(-.05, -.70, -.15), md=(-.05, -.70, -.15))
def llueve(t, f, k=1.): a = 2*pi*f; return dict(corre(t, f, 0., .8), md=(.10, -.30, .95), torso=(12*k, 6*sin(a), 0), cab=(-14, -6*sin(a), 5*sin(a)))
GESTO.update(ronca=dict(parp=.9, curva=-.3, an=.6, abre=.1), ansia=dict(ojo=1.15, pup_t=.8, abre=.75, curva=.9, an=1.25, ceja_ang=.9, ceja=.02, diente_abajo=.7), come=dict(abre=.65, curva=.3, an=1.15, parp=.35, diente_abajo=1.), harto=dict(parp=.42, curva=-.8, an=.8, abre=0, ceja_ang=-.3))
q_ = lambda t, c, t_=0: dict(quieto(t, 0), cab=(c, 0, 0))
CLIP.update({'pn_anima': ('papanoel', 10, lambda f: salta('papanoel', f), 'grita', ()), 'pn_corre': ('papanoel', 12, lambda f: corre('papanoel', f, .0), 'grita', ()), 'pn_desliza': ('papanoel', 8, lambda f: desliza('papanoel', f), 'feliz', ()), 'pn_fiesta': ('papanoel', 10, lambda f: salta('papanoel', f), 'feliz', ()), 'pn_mira': ('papanoel', 8, lambda f: q_('papanoel', -2), 'enfado', ()), 'pn_huye': ('papanoel', 12, lambda f: corre('papanoel', f, 1.), 'panico', ()), 'pn_ofrece': ('papanoel', 8, lambda f: ofrece('papanoel', f), 'feliz', ('calcetines',)), 'pn_muerde': ('papanoel', 8, lambda f: muerde('papanoel', f), 'come', ()), 'pn_vuela': ('papanoel', 10, lambda f: arrastra('papanoel', f), 'panico', ()),
 'rey_anima': ('rey', 10, lambda f: salta('rey', f), 'grita', ()), 'rey_corre': ('rey', 12, lambda f: corre('rey', f, .0), 'grita', ()), 'rey_fiesta': ('rey', 10, lambda f: salta('rey', f), 'feliz', ()), 'rey_mira': ('rey', 8, lambda f: q_('rey', -2), 'enfado', ()), 'rey_huye': ('rey', 12, lambda f: corre('rey', f, 1.), 'panico', ()), 'rey_muerde': ('rey', 8, lambda f: muerde('rey', f), 'come', ()), 'rey_monta': ('rey', 8, lambda f: monta('rey', f), 'harto', ()), 'rey_ofrece': ('rey', 8, lambda f: ofrece('rey', f), 'feliz', ('carbon',)), 'rey_vuela': ('rey', 10, lambda f: arrastra('rey', f), 'panico', ()),
 'ab_corre': ('abuela', 12, lambda f: llueve('abuela', f), 'ansia', ('paraguas',)), 'ab_fiesta': ('abuela', 10, lambda f: dict(salta('abuela', f), md=(.10, -.25, .97)), 'feliz', ('paraguas',))})
