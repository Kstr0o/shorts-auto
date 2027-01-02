# Ninos en pijama que no se quieren dormir, los Reyes Magos del duelo de Papa Noel (con saco, carta o pantalla de lampara) y sus camellos.
from cosas import *; import comun as CO, muneco as MU, multitud as MT, mundo as MN, importlib.util as IU
def trae(d, f='gente'): s = IU.spec_from_file_location(f'{f}_{d}', f'{AQ}/{d}/{f}.py'); m = IU.module_from_spec(s); s.loader.exec_module(m); return m
RE = trae('reyes'); globals().update({k: v for k, v in vars(RE).items() if not k.startswith('__')})
TIPOS.update(nino=dict(TIPOS['pequeno']))
PROPIOS = dict(pantalla=((1., .66, .26), .8, 1.1), saco=((.52, .33, .14), .9), papel=((.96, .92, .80), .8), tinta=((.10, .08, .22), .8), estre=((1., .86, .20), .5), linterna=((.90, .10, .08), .35), luz_l=((1., .92, .60), .4, 9.)); MATS.extend(PROPIOS); _mater = MU.material
material = lambda n: mat('m_' + n, *PROPIOS[n]) if n in PROPIOS else _mater(n)
MU.material = MN.material = material
def papel(P, B, w, ren=.09, hr=.014, sem=1, largo=False):       # tira de papel escrita por los puntos P; B = direccion del ancho, w = medio ancho; largo = renglones a lo largo
    P = np.array(P, float); B = np.broadcast_to(np.array(B, float), P.shape); n = len(P); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9; N = np.cross(T_, B); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; X = [(np.concatenate([P - B*w, P + B*w]), rejilla(2, n), 'papel')]; r = random.Random(sem); V_, F_ = [], []
    if largo:
        q = lambda A, u: np.array([np.interp(u, s, A[:, k]) for k in range(3)])
        for z in (-.5, 0, .5):
            u = .1
            while u < s[-1] - .3:
                l = r.uniform(.15, .55); M = np.linspace(u, min(s[-1], u + l), 4); C = [q(P, v) + q(B, v)*w*z + q(N, v)*.006*g + q(B, v)*hr*e for g in (-1, 1) for e in (-1, 1) for v in M]; i = len(V_); V_ += C; F_ += [(i + o + k, i + o + k + 1, i + o + k + 5, i + o + k + 4) for o in (0, 8) for k in range(3)]; u += l + .09
    for u in [] if largo else np.arange(ren*.9, s[-1] - ren*.4, ren):
        q = lambda A: np.array([np.interp(u, s, A[:, k]) for k in range(3)]); p, b, t, m = q(P), q(B), q(T_)*hr, q(N)*.006; x1 = r.uniform(.2, .80)
        for g in (-1, 1): i = len(V_); V_ += [p + m*g - b*w*.80 - t, p + m*g + b*w*x1 - t, p + m*g + b*w*x1 + t, p + m*g - b*w*.80 + t]; F_.append((i, i+1, i+2, i+3))
    return X + ([(np.array(V_), F_, 'tinta')] if V_ else [])
def pantalla(z0=.10, z1=.64, r0=.50, r1=.29, fl=True):       # de lampara de mesilla, con flecos y cadenita
    t = np.linspace(0, 2*pi, 33); c = lambda r, z: np.stack([r*np.sin(t), -r*np.cos(t), 0*t + z], 1); X = [banda([c(r1*.97, z1), c(r1, z1), c(r0, z0), c(r0*.975, z0)], False) + ('pantalla',), (tubo(c(r1, z1), np.full(33, .018), 6)) + ('oro',), (tubo(c(r0, z0), np.full(33, .020), 6)) + ('oro',)]; P, F = elipsoide((r1, r1, .012), 2., 20); X.append((P + V(0, 0, z1), F, 'pantalla'))
    if fl: X += [bola((r0*sin(a), -r0*cos(a), z0 - .045), (.016, .016, .034), 'oro', 6) for a in np.linspace(0, 2*pi, 21)[:-1]] + [(tubo([V(r0*.62, -r0*.72, z0), V(r0*.62, -r0*.74, z0 - .30)], [.007]*2, 5)) + ('oro',), bola((r0*.62, -r0*.74, z0 - .33), .030, 'oro', 8)]
    return X
def v_nino(mete, e):       # cuello, botones y estrella en la barriga; gorro de dormir si toca
    S = tronco(e); a, f, h, H, x = e['a'], e['f'], e['h'], e['H'], e['extra']; t = np.linspace(0, 2*pi, 21); g = np.linspace(0, 2*pi, 11)[:-1]; R = np.where(np.arange(10) % 2 == 0, 1., .45); C = [S(.02 + .30*q*cos(w), np.array([.46*q*sin(w)]), 1.09)[0] for q, w in zip(R, g)]
    mete([(np.array([S(.02, np.zeros(1), 1.11)[0]] + C), [(0, i + 1, (i + 1) % 10 + 1) for i in range(10)], 'estre'), (tubo(np.stack([np.cos(t)*a*.72, np.sin(t)*f*.95, 0*t + h*.95], 1), np.full(21, .040), 8)) + ('ropa2',), aro(e, -.72, .030, 1.03, 'ropa2')], e['Rt'], e['cad'])
    if 'gorro' in x: mete(gorro(H, e['n'](22), 'ropa', .8), e['Rc'], e['cc'])
    if 'pantalla' in x: mete(pantalla(.06, .62, .52, .30), e['Rc'], e['cc'])
    if 'linterna' in x: p, d = e['md'], V(-.05, -1, .02); mete([(tubo([p + d*-.10, p + d*.14], [.040, .040], 10)) + ('linterna',), (tubo([p + d*.13, p + d*.22], [.050, .075], 12)) + ('linterna',), (tubo([p + d*.225, p + d*.235], [.066, .066], 12)) + ('luz_l',)], np.eye(3), V(0, 0, 0))
_v_rey = RE.v_rey
def v_rey2(mete, e):
    _v_rey(mete, e); x = e['extra']
    if 'pantalla' in x: mete(pantalla(), e['Rc'], e['cc'])
    if 'saco' in x: mete([bola((-.06, .44, .30), (.34, .30, .40), 'saco', 20), (tubo([V(-.06, .40, .62), V(.10, .20, .78), V(.24, -.02, .66)], [.13, .06, .07], 10)) + ('saco',), (tubo(np.stack([.10*np.sin(np.linspace(0, 2*pi, 13)) - .05, .36 - .10*np.cos(np.linspace(0, 2*pi, 13)), .66 + 0*np.linspace(0, 1, 13)], 1), np.full(13, .022), 6)) + ('rojo',)], e['Rt'], e['cad'])
    if 'hoja' in x: c = (e['mi'] + e['md'])/2 + V(0, -.05, .10); mete(papel([c + V(0, .03*q*q, .24 - .50*q) for q in np.linspace(0, 1, 8)], (1, 0, 0), .20, .065, .010), np.eye(3), V(0, 0, 0))
VISTE.update(nino=v_nino, rey=v_rey2)
# ---------- colores: pijamas vivos; los Reyes ya traen los suyos
PI_ = [((1., .66, .02), (1., .95, .85)), ((.03, .62, .66), (1., .92, .70)), ((1., .36, .05), (1., .90, .70)), ((.96, .22, .42), (1., .90, .92)), ((.34, .74, .10), (.95, 1., .85))]
COL['nino'] = [dict(piel=PIEL[(i*2 + j) % 6], pelo=PELO[(i + 2*j) % 5], ropa=a, ropa2=b, pant=a, est=k) for i, (a, b) in enumerate(PI_) for j, k in enumerate(EST['pequeno'])]
n_ = dict(piel=PIEL[0], pelo=PELO[0], ropa=PI_[0][0], ropa2=PI_[0][1], pant=PI_[0][0]); r_ = dict(REYES['melchor'], pant=REYES['melchor']['ropa']); HC.clear(); HC.update(nino=n_, rey=r_); FIJO.clear(); FIJO.update(nino=('remolino', ('pecas',)), rey=('melchor', ()))
GESTO.update(platos=dict(ojo=1.38, pup_t=.55, ceja=.20, abre=.10, curva=-.1, an=.7), frito=dict(parp=1., curva=.3, an=.7, abre=.35, ceja=.04), vampiro=dict(ojo=1.35, pup_t=.50, ceja=.16, abre=0, curva=-.1, an=.6), susto=dict(ojo=1.2, pup_t=.5, ceja=.18, ceja_ang=-.6, abre=1., curva=-.2, an=.8), sigilo=dict(ceja=.10, ceja_d=.4, abre=0, curva=.5, an=.7, pup=(.5, -.1)), aguanta=dict(ojo=1.34, pup_t=.35, ceja=.18, ceja_ang=-1.3, abre=.30, curva=-1., an=1.3, dientes=2.2, lengua=0, lagr=.25), lampara=dict(ojo=1.12, pup_t=.8, ceja=0, abre=0, curva=-.1, an=.5, pup=(.6, 0)), tira=dict(ceja_ang=1.2, ceja=-.06, abre=.55, curva=.9, an=1.15, diente_abajo=.7, parp=.1), dolor=dict(parp=.25, abajo=.25, ceja_ang=-1.3, ceja=.10, abre=.95, curva=-.8, an=1.15, dientes=.8), ilusion=dict(ojo=1.15, pup_t=1.15, ceja=.12, abre=.55, curva=1., an=1.1), apuro=dict(ojo=1.15, pup_t=.6, ceja=.14, ceja_ang=-1.2, abre=.35, curva=-.5, an=.9), mosca=dict(parp=.28, ceja_d=.9, ceja=.04, abre=0, curva=-.3, an=.7, pup=(-.6, .1)), secreto=dict(ceja=.12, curva=1., an=1., abre=.0, parp=.15))
# ---------- movimientos
TI = dict(mi=(.02, .02, -.98), md=(.02, .02, -.98), pi=(.04, 0, 0, 0), pd=(-.04, 0, 0, 0))       # tieso
def punt(f): a = 2*pi*f; return dict(torso=(16, 7*sin(a), 0), cab=(-10, -7*sin(a), 5*sin(a)), pi=(0, .22*sin(a), .17*max(0, cos(a)), -25*max(0, cos(a))), pd=(0, -.22*sin(a), .17*max(0, -cos(a)), -25*max(0, -cos(a))), mi=(.02, -.62, .22 + .08*sin(a)), md=(.02, -.62, .22 - .08*sin(a)), codo=(0, .1, -.9), alto=-.02)       # de puntillas
def shh(q, f): return dict(salta(q, f), md=(-.34, -.52, .34), codo=(0, .2, -.8))
def ojos(f): a = 2*pi*f; return dict(quieto('nino', f), mi=(-.05, -.40, .95), md=(-.05, -.40, .95), codo=(0, .2, -.6), cab=(0, 0, 5*sin(a)))
CLIP.update({'n_' + n: ('nino', k, fn, g, ex) for n, k, fn, g, ex in (
 ('anima', 10, lambda f: salta('nino', f), 'grita', ()), ('fiesta', 10, lambda f: salta('nino', f), 'feliz', ()), ('carta', 8, lambda f: dict(quieto('nino', f), mi=(.10, -.14, .98), md=(.10, -.14, .98), cab=(-6, 0, 6*sin(2*pi*f)), alto=.03*abs(sin(2*pi*f))), 'ilusion', ()), ('ojos', 8, ojos, 'platos', ()), ('frito', 4, lambda f: dict(TI, cab=(0, 0, 10)), 'frito', ()), ('vampiro', 4, lambda f: dict(TI), 'vampiro', ()), ('foco', 8, lambda f: dict(quieto('nino', f), md=(-.05, -.90, .10 + .05*sin(2*pi*f))), 'mosca', ('linterna',)))})
CLIP.update({'r_' + n: ('rey', k, fn, g, ex) for n, k, fn, g, ex in (
 ('anima', 10, lambda f: salta('rey', f), 'grita', ()), ('fiesta', 10, lambda f: salta('rey', f), 'feliz', ()), ('shh', 10, lambda f: shh('rey', f), 'secreto', ()), ('hoja', 8, lambda f: dict(quieto('rey', f), mi=(-.02, -.66, .10), md=(-.02, -.66, .10), cab=(10, 9*sin(2*pi*f), 0), codo=(0, .2, -.9)), 'apuro', ('hoja',)), ('punt', 12, punt, 'sigilo', ('saco',)), ('susto', 8, lambda f: dict(quieto('rey', f), mi=(-.10, -.50, .30), md=(-.10, -.50, .30), codo=(0, .2, -.9), cad=(.02*sin(2*pi*f), 0)), 'susto', ('saco',)), ('lampara', 6, lambda f: dict(TI, cab=(0, 0, 1.5*sin(2*pi*f))), 'lampara', ('pantalla',)))})
