# Telas, barbas y bigotes para vestir a los personajes de los episodios (las piezas que se le pasan a "mete" en las funciones de VISTE).
from comun import *
def contorno(t, z, H, p, g): k = (np.abs(np.sin(t))**p + np.abs(np.cos(t))**p)**(-1/p)*(1 - min(.98, abs(z))**p)**(1/p)*g; return np.sin(t)*k*H[0], -np.cos(t)*k*H[1]       # la cabeza (o el tronco) a la altura z, inflada g
def banda(filas, cierra=True, n=33):       # superficie por filas de puntos
    P = np.array(filas); return P.reshape(-1, 3), rejilla(P.shape[0], P.shape[1], cv=cierra)
def tronco(e):       # (z de -1 a 1, angulos) -> superficie del tronco en sus ejes
    a, f, h = e['a'], e['f'], e['h']; return lambda z, t, g: (lambda xy: np.stack([xy[0], xy[1], 0*t + z*h*.56 + h*.46], 1))(contorno(t, z, (a, f), 2.5, g*((1.0 - .16*max(0, min(1, z)) + .06*math.exp(-((z + .25)/.4)**2)) if 'barriga' in e['T'] else 1.02 - .16*z)))
def aro(e, z, r, g, m, k=1., n=37): t = np.linspace(0, 2*pi, n); P, F = tubo(tronco(e)(z, t, g), np.full(n, r), 10); return P, F, m
def falda(e, m, z1, vuelo, ribete=None):       # tela que cuelga de la cintura y arrastra los pies
    n = e['n'](36); t = np.linspace(0, 2*pi, n, endpoint=False); c = e['cad']; q = np.mean(e['pies'], 0); lx = abs(e['pies'][0][0] - e['pies'][1][0])/2; ly = abs(e['pies'][0][1] - e['pies'][1][1])/2; z1 = max(z1, q[2] - .12 + z1*.5); L = []
    for u in np.linspace(0, 1, 9): w = u**1.3; r = mez(1.03, vuelo, w); on = 1 + .035*u*np.sin(t*9); L.append(np.stack([mez(c[0], q[0], w) + np.sin(t)*(e['a']*r + lx*.25*w)*on, mez(c[1], q[1], w) - np.cos(t)*(e['f']*r*1.12 + ly*.9*w)*on, 0*t + mez(c[2] + e['h']*.10, z1, u)], 1))
    X = [banda(L) + (m,)]
    if ribete: X.append(tubo(np.concatenate([L[-1], L[-1][:1]]), np.full(n + 1, .030), 8) + (ribete,))
    return X
def esclavina(e, m, z0, z1, ancho, ribete=None):       # capa corta sobre los hombros
    t = np.linspace(0, 2*pi, 33)[:-1]; a, f, h = e['a'], e['f'], e['h']; L = [np.stack([np.sin(t)*a*mez(.42, ancho, u**.6), -np.cos(t)*f*mez(.62, ancho*1.1, u**.6), 0*t + h*mez(z1, z0, u**1.4) + .012*np.sin(t*8)*u], 1) for u in np.linspace(0, 1, 7)]; X = [banda(L) + (m,)]
    if ribete: X.append(tubo(np.concatenate([L[-1], L[-1][:1]]), np.full(33, .028), 8) + (ribete,))
    return X
def barba(H, estilo, abre=0., m='pelo', det=1.):       # por la mandibula; baja al abrir la boca. nube = copos; un numero = mechones de ese largo
    d = -H[2]*.20*abre; X = []; pos = lambda q, z, g: V(sin(q)*H[0]*g, -cos(q)*H[1]*g, z*H[2] + d*(1 if abs(q) < .9 else .4))
    if estilo == 'nube':
        for A, n, z, arco, g, R in ((1.36, 9, -.10, 1.66, .93, .30), (.95, 5, -.62, 1.16, .92, .38), (.50, 3, -1.16, .56, .84, .38), (0, 1, -1.72, 0, .66, .28)):
            for q in (np.linspace(-A, A, n) if n > 1 else [0.]): P, F = elipsoide((H[0]*R, H[1]*R*.9, H[2]*R), 2., max(10, int(16*det))); X.append((P + pos(q, z - arco*cos(q*1.2)*.5, g), F, m))
        return X
    for fila, (A, n, z, arco, g, l) in enumerate(((1.42, 11, -.02, 1.52, .93, .62), (1.0, 7, -.42, .92, .95, .85), (.45, 3, -.66, .44, .90, 1.))):
        for q in np.linspace(-A, A, n): X.append(mechon(pos(q, z - arco*cos(q*1.2)*.5, g), (sin(q)*.25*(1 if fila == 0 else -.5), -.22*cos(q), -1), H[2]*estilo*l*(.55 + .45*cos(q)), H[0]*.27, 6) + (m,))
    return X
def bigote(H, T, abre, largo=.60, g=.13, m='pelo'):       # dos puntas desde debajo de la nariz
    z = T['nariz_z'] - .13; return [mechon_(H, s, z, largo, g) + (m,) for s in (-1, 1)]
def mechon_(H, s, z, l, g): t = np.linspace(0, 1, 9); x = s*(.03 + l*t); zz = z - .10*np.sin(t*pi*.9) + .16*t**3; y = -(np.clip(1 - np.abs(x)**2.5 - np.abs(zz)**2.5, .05, 1))**.4*1.07; return tubo(np.stack([x*H[0], y*H[1], zz*H[2]], 1), H[2]*g*np.sqrt(np.clip(1.02 - t**1.8, .02, 1)), 9)
