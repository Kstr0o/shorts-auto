# Multitudes: cada muneco es una copia barata de unas pocas mallas (peinado x fase del movimiento) con sus propios colores.
import bpy, numpy as np, random
from math import sin, cos, pi, radians
from muneco import V, muneco, malla, objeto, TIPOS, INFO, elipsoide, tubo
PIEL = [(.92, .48, .29), (.92, .48, .29), (.95, .56, .38), (.70, .32, .15), (.42, .17, .075), (.24, .09, .045)]; PELO = [(.28, .09, .02), (.10, .035, .012), (.035, .018, .014), (.75, .38, .05), (.60, .16, .03)]
COL = dict(pequeno=[((1., .52, .005), (1., .20, .01)), ((1., .58, .01), (.95, .95, .9)), ((1., .46, .005), (.85, .08, .02))], mayor=[((.015, .12, .80), (.9, .9, .95)), ((.02, .18, .92), (.85, .88, .95)), ((.01, .08, .60), (.9, .9, .95))]); PANT = dict(pequeno=[(.05, .13, .45), (.10, .05, .30), (.25, .10, .04)], mayor=[(.03, .035, .07), (.06, .08, .16), (.09, .075, .06)])
EST = dict(pequeno=['remolino', 'coletas', 'pinchos', 'mono', 'rapado', 'melena'], mayor=['flequillo', 'coleta', 'rapado', 'melena', 'pinchos', 'mono']); CHICA = ('coletas', 'mono', 'coleta', 'melena')
GESTO = dict(grita=dict(ceja_ang=1.1, ceja=-.05, abre=.9, curva=0, an=1.15, diente_abajo=1, pup_t=.85), feliz=dict(abre=.8, curva=1., an=1.2, ceja=.08), panico=dict(ojo=1.2, pup_t=.6, ceja=.15, ceja_ang=-.8, abre=.9, curva=-.4), llora=dict(ceja_ang=-1.3, ceja=.05, abre=1, curva=-.9, an=1.25, parp=.36, parp_ang=-.5, abajo=.45, dientes=.6), puchero=dict(ceja_ang=-1.4, ceja=.08, abre=0, curva=-1.6, an=.75, pup_t=1.25, pup=(0, .25), lagr=.2), enfado=dict(ceja_ang=1.35, ceja=-.09, abre=.0, curva=-1., an=1., pup_t=.8, parp=.12), risa=dict(parp=.45, curva=1., tuerce=.5, ceja_d=.5, an=1.1), juega=dict(ceja_ang=.9, ceja=-.03, abre=.45, curva=.8, an=1.1, diente_abajo=.6, pup_t=.9), calma=dict(parp=.5, curva=.9, an=.8), travieso=dict(curva=1., an=1., ceja=.10, abre=.25, pup=(.5, .1)))
def corre(t, f, arriba=0., largo=.85):
    a = 2*pi*f; L = TIPOS[t]['pierna']; s = L*largo; P = lambda b: (0, s*sin(b), max(0, cos(b))*L*.6, 45*max(0, -sin(b)) - 15*max(0, sin(b)))
    B = lambda b: (.42 - .1*arriba, -.70*sin(b)*(1-arriba) - .12*arriba, (-.52 + .28*max(0, sin(b)))*(1-arriba) + (.95 + .10*sin(2*b))*arriba); return dict(pi=P(a), pd=P(a+pi), mi=B(a+pi), md=B(a), alto=L*.14*abs(cos(a)) - L*.05, torso=(17, 9*sin(a), 0), cab=(-13, -9*sin(a), 5*sin(a)), codo=(0, .7, -.6))
def salta(t, f): a = 2*pi*f; h = max(0, sin(a)); L = TIPOS[t]['pierna']; k = min(0, sin(a)); return dict(todo=(0, 0, 0), alto=L*(.9*h*(1.4 if t == 'pequeno' else .7) + .30*k), pi=(-.02, 0, L*.9*h*(1.4 if t == 'pequeno' else .7), 35*h), pd=(.02, .03, L*.9*h*(1.4 if t == 'pequeno' else .7), 35*h), mi=(.42, -.15, .92 + .1*h), md=(.42, -.15, .92 + .1*h), cab=(-10, 0, 6*sin(a)), torso=(-3 - 8*k, 0, 0))
def quieto(t, f): a = 2*pi*f; return dict(alto=-.012 + .012*sin(a), torso=(2*sin(a), 0, 2*sin(a+1)), cab=(0, 0, 3*sin(a)), mi=(.30, -.1, -.92), md=(.30, -.1, -.92))
def sentado(t, f, br=1.): a = 2*pi*f; L = TIPOS[t]; return dict(alto=-L['pierna'] + L['torso']*.16 + .035*abs(sin(a)), pi=(-.03, L['pierna']*.95, .02, -55), pd=(.03, L['pierna']*.95, .02, -55), torso=(8 + 4*sin(a), 0, 5*sin(a)), cab=(-6 + 5*sin(2*a), 0, 6*cos(a)), mi=(-.10, -.66 - .05*sin(2*a), -.26 + .07*sin(3*a)), md=(-.10, -.66 + .05*sin(2*a), -.26 - .07*sin(3*a)), codo=(0, .5, -.9))
def lloron(t, f): a = 2*pi*f; return dict(alto=-.01 + .012*sin(a), torso=(-7 + 2*sin(a), 0, 0), cab=(-19 + 4*sin(a), 0, 4*sin(a/1)), mi=(.62, -.25, -.68), md=(.62, -.25, -.68))
def flota(t, f): a = 2*pi*f; return dict(torso=(-9, 0, 3*sin(a)), cab=(6, 0, 4*sin(a+1)), mi=(.62, -.45, -.02), md=(.62, -.45, -.02), pi=(-.02, .10, .02, 0), pd=(.02, .10, .02, 0))
def arrastra(t, f): a = 2*pi*f; return dict(torso=(-10 + 14*sin(a), 10*sin(a), 14*cos(a)), cab=(-8, 12*sin(a), 10*cos(a)), mi=(.50, -.30*sin(2*a), .85 + .15*sin(2*a)), md=(.50, .30*sin(2*a), .85 - .15*sin(2*a)), pi=(-.1, .1, .1, 30), pd=(.1, -.1, .1, 30))
def escondido(t, f): a = 2*pi*f; L = TIPOS[t]; return dict(alto=-L['pierna']*.45 + .012*sin(2*a), cad=(0., .02), torso=(20, 0, 9*sin(a)), cab=(-12, 14*sin(a), 9*sin(a)), mi=(-.05, -.78, .30), md=(-.05, -.78, .30), pi=(-.03, .02, 0, 0), pd=(.03, -.02, 0, 0))       # agachado y asomandose a un lado y a otro
def chorro(X, f, l=1.25):       # dos chorros de llanto que salen de los ojos
    c, R, H = INFO['cabeza'], INFO['Rc'], INFO['H']
    for s in (-1, 1): p = c + R @ (H*V(s*.55, -.95, .05)); v = R @ V(s*.95, -.75, .75); t = np.linspace(0, 1, 11)[:, None]; P = p + v*t*.62*l + V(0, 0, -1)*t*t*1.15*l; X.append(tubo(P, .020 + .030*t[:, 0] + .012*np.sin(t[:, 0]*14 - 2*pi*f), 8) + ('lagrima',))
    return X
CLIP = {       # nombre: (fases, pose, gesto, extras)
 'carga_p': ('pequeno', 12, lambda f: corre('pequeno', f, 1.), 'grita', ()), 'carga_m': ('mayor', 12, lambda f: corre('mayor', f, .0), 'grita', ()), 'junta_p': ('pequeno', 12, lambda f: corre('pequeno', f, 0.), 'grita', ()), 'huye_m': ('mayor', 12, lambda f: corre('mayor', f, 1.), 'panico', ()),
 'anima_p': ('pequeno', 10, lambda f: salta('pequeno', f), 'grita', ()), 'anima_m': ('mayor', 10, lambda f: salta('mayor', f), 'grita', ()), 'fiesta_p': ('pequeno', 10, lambda f: salta('pequeno', f), 'feliz', ('flotador',)), 'fiesta_m': ('mayor', 10, lambda f: salta('mayor', f), 'feliz', ()),
 'juega': ('pequeno', 10, lambda f: sentado('pequeno', f), 'juega', ('mando',)), 'burla': ('mayor', 8, lambda f: dict(quieto('mayor', f), cab=(-6 + 5*sin(4*pi*f), 0, 6), torso=(-4 + 3*sin(4*pi*f), 0, 0)), 'risa', ()), 'puchero': ('pequeno', 8, lambda f: dict(quieto('pequeno', f), cab=(8, 0, 2*sin(6*pi*f))), 'puchero', ('flotador',)),
 'llora': ('pequeno', 8, lambda f: lloron('pequeno', f), 'llora', ('flotador', 'chorro')), 'flota': ('pequeno', 8, lambda f: flota('pequeno', f), 'calma', ('flotador',)), 'arrastra': ('mayor', 10, lambda f: arrastra('mayor', f), 'panico', ()),
 'juega_b': ('pequeno', 10, lambda f: dict(quieto('pequeno', f), torso=(12, 0, 24*sin(2*pi*f)), cab=(-8, 0, -14*sin(2*pi*f)), mi=(-.12, -.80, .22 + .25*sin(4*pi*f)), md=(-.12, -.80, .22 + .25*sin(4*pi*f)), pi=(-.03, 0, .06*max(0, sin(2*pi*f)), 0), pd=(.03, 0, .06*max(0, -sin(2*pi*f)), 0)), 'juega', ('mando',)), 'alto_m': ('mayor', 8, lambda f: dict(quieto('mayor', f), torso=(-9, 0, 3*sin(2*pi*f)), cab=(4, 0, 0), mi=(.40, -.35, .80 + .06*sin(4*pi*f)), md=(.40, -.35, .80 - .06*sin(4*pi*f))), 'panico', ()),
 'asoma_p': ('pequeno', 8, lambda f: dict(torso=(34, 0, 0), cab=(26, 0, 4*sin(2*pi*f)), mi=(.5, -.6, -.5), md=(.5, -.6, -.5)), 'panico', ()), 'asoma_m': ('mayor', 8, lambda f: dict(torso=(38, 0, 0), cab=(26, 0, 4*sin(2*pi*f)), mi=(.5, -.6, -.5), md=(.5, -.6, -.5)), 'panico', ()), 'corre_m': ('mayor', 12, lambda f: corre('mayor', f, 1.), 'grita', ()),
 'esconde_p': ('pequeno', 12, lambda f: escondido('pequeno', f), 'travieso', ()), 'fiesta2_p': ('pequeno', 12, lambda f: corre('pequeno', f, 1.), 'feliz', ()), 'fiesta2_m': ('mayor', 12, lambda f: corre('mayor', f, 1.), 'feliz', ()), 'mira_p': ('pequeno', 8, lambda f: dict(quieto('pequeno', 0), cab=(-14, 0, 0)), 'enfado', ()), 'mira_m': ('mayor', 8, lambda f: dict(quieto('mayor', 0), cab=(4, 0, 0)), 'enfado', ())}
_M = {}
def _M_limpia(): _M.clear()
def fotograma(clip, est, k, det=.95):
    if (clip, est, k, det) in _M: return _M[clip, est, k, det]
    t, n, pose, g, ex = CLIP[clip]; X = muneco(t, pose(k/n), GESTO[g], est, det, (('chica',) if est in CHICA else ()) + (('cinta',) if t in ('pequeno', 'mayor') else ()) + tuple(ex))
    if 'chorro' in ex: chorro(X, k/n)
    if 'mando' in ex: P, F = elipsoide((.115, .055, .034), 3.2, 12); X.append((P + (INFO['mi'] + INFO['md'])/2 + V(0, -.02, .02), F, 'blanco'))
    _M[clip, est, k, det] = malla(f'{clip}_{est}_{k}_{det}', X); return _M[clip, est, k, det]
class Multitud:
    def __init__(s, tipo, n, sem=1):
        r = random.Random(sem); s.t, s.n = tipo, n; s.co = bpy.data.collections.new(f'multitud_{tipo}'); bpy.context.scene.collection.children.link(s.co); b = bpy.data.meshes.new('nada'); s.o, s.e = [], []; s.f = np.array([r.random() for _ in range(n)]); s.v = np.array([r.uniform(.9, 1.12) for _ in range(n)]); s.s = np.array([r.uniform(.92, 1.08) for _ in range(n)]); s.j = np.array([[r.uniform(-1, 1) for _ in range(4)] for _ in range(n)])
        for i in range(n):
            if isinstance(COL[tipo][0], dict): q = dict(r.choice(COL[tipo])); s.e.append(q.pop('est')); s.o.append(objeto(f'{tipo}{i}', b, q, (0, 0, -99), 0, s.s[i], s.co)); s.o[i].hide_render = True; continue       # colores y peinado que van juntos
            a, c = r.choice(COL[tipo]); s.o.append(objeto(f'{tipo}{i}', b, dict(piel=r.choice(PIEL), pelo=r.choice(PELO), ropa=a, ropa2=c, pant=r.choice(PANT[tipo])), (0, 0, -99), 0, s.s[i], s.co)); s.e.append(r.choice(EST[tipo])); s.o[i].hide_render = True
    def pon(s, clip, X, Y, Z=0., giro=0., t=0., ritmo=2.6, inc=None, det=.95, desde=0):       # clip: nombre, lista de nombres repartidos o uno por muneco; giro en grados
        X = np.asarray(X, float); m = len(X); Y, Z, G = (np.broadcast_to(np.asarray(q, float), m) for q in (Y, Z, giro)); C = [clip] if isinstance(clip, str) else clip
        for i in range(s.n):
            o = s.o[i]
            if i < desde or i - desde >= m: o.hide_render = True; continue
            k = i - desde; c = C[k] if len(C) == m else C[(i*7 + i//3) % len(C)]; n = CLIP[c][1]; o.data = fotograma(c, s.e[i], int((s.f[i] + t*ritmo*s.v[i]) % 1*n), det); o.location = (X[k], Y[k], Z[k]); o.rotation_euler = (0 if inc is None else inc[k][0], 0 if inc is None else inc[k][1], radians(G[k])); o.hide_render = False
    def quita(s):
        for o in s.o: o.hide_render = True
def bloque(col, fil, dx, dy, j=None, a=.22):       # rejilla centrada en x que crece hacia +y, con desorden
    X, Y = np.meshgrid((np.arange(col) - (col-1)/2)*dx, np.arange(fil)*dy); X, Y = X.ravel(), Y.ravel(); X = X + (np.arange(len(X))//col % 2)*dx*.5
    return (X, Y) if j is None else (X + j[:len(X), 0]*a*dx, Y + j[:len(X), 1]*a*dy)
