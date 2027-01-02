# Munecos de juguete hechos por codigo: pose + cara -> malla de topologia fija (se puede recolocar en cada fotograma).
# Colores por objeto (propiedades piel, pelo, ropa, ropa2, pant), asi una misma malla vale para mil munecos distintos.
import bpy, numpy as np
from math import sin, cos, pi, radians
V = lambda *a: np.array(a, float)
def rot(p=0, y=0, r=0):        # cabeceo (adelante +), giro (a su izquierda +), balanceo; en grados
    p, y, r = map(radians, (p, y, r)); A = np.array([[1,0,0],[0,cos(p),-sin(p)],[0,sin(p),cos(p)]]); B = np.array([[cos(y),-sin(y),0],[sin(y),cos(y),0],[0,0,1]]); C = np.array([[cos(r),0,sin(r)],[0,1,0],[-sin(r),0,cos(r)]]); return B @ A @ C
MATS = ['piel', 'pelo', 'ropa', 'ropa2', 'pant', 'blanco', 'negro', 'boca', 'lengua', 'suela', 'rosa', 'lagrima', 'gris', 'rojo', 'oro', 'lana']
def material(n):
    m = bpy.data.materials.get('m_' + n)
    if m: return m
    m = bpy.data.materials.new('m_' + n); t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .42; b.inputs['Coat Weight'].default_value = .25; b.inputs['Coat Roughness'].default_value = .18
    F = dict(blanco=(.95,.95,.95), negro=(.012,.010,.014), boca=(.16,.012,.02), lengua=(.85,.16,.18), suela=(.92,.92,.9), rosa=(.95,.32,.32), lagrima=(.25,.68,1.), gris=(.08,.085,.10), rojo=(.8,.04,.03), oro=(1.,.62,.10), lana=(.93,.93,.95))
    if n in F: b.inputs['Base Color'].default_value = (*F[n], 1)
    else: a = t.nodes.new('ShaderNodeAttribute'); a.attribute_type = 'OBJECT'; a.attribute_name = n; t.links.new(a.outputs['Color'], b.inputs['Base Color'])
    if n in ('blanco', 'negro', 'lagrima'): b.inputs['Roughness'].default_value = .12
    if n == 'piel': b.inputs['Roughness'].default_value = .5; b.inputs['Coat Weight'].default_value = .1
    if n == 'pelo': b.inputs['Roughness'].default_value = .35
    if n == 'oro': b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .25
    if n == 'lana': b.inputs['Roughness'].default_value = .95; b.inputs['Coat Weight'].default_value = 0
    return m
# ---------- piezas: cada una devuelve (vertices, caras, material); las caras no dependen de la pose
def rejilla(nu, nv, cu=False, cv=False):
    F = []
    for i in range(nu - (not cu)):
        for j in range(nv - (not cv)): a, b, c, d = i*nv + j, ((i+1) % nu)*nv + j, ((i+1) % nu)*nv + (j+1) % nv, i*nv + (j+1) % nv; F.append((a, b, c, d))
    return F
def elipsoide(R, p=2., n=20, tapa=None):       # superelipsoide: p=2 bola, p=3 cubo redondeado
    u = np.linspace(0, 2*pi, n, endpoint=False); v = np.linspace(-pi/2, pi/2, n//2 + 1); U, W = np.meshgrid(u, v, indexing='ij'); d = np.stack([np.cos(W)*np.sin(U), -np.cos(W)*np.cos(U), np.sin(W)], -1).reshape(-1, 3); q = (np.abs(d)**p).sum(1)**(-1/p); return d*q[:, None]*np.asarray(R, float), rejilla(n, n//2 + 1, cu=True)
def tubo(P, r, n=10):       # tubo por los puntos P con radios r, con puntas redondas
    P = np.asarray(P, float); r = np.asarray(r, float); u, v = P[0]-P[1], P[-1]-P[-2]; u /= np.linalg.norm(u) + 1e-9; v /= np.linalg.norm(v) + 1e-9; P = np.concatenate([[P[0] + u*r[0]*.8, P[0] + u*r[0]*.62], P, [P[-1] + v*r[-1]*.62, P[-1] + v*r[-1]*.8]]); r = np.concatenate([[0, r[0]*.66], r, [r[-1]*.66, 0]]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; k = V(0, 1, 0) if abs(T[0][1]) < .8 else V(1, 0, 0); O = []
    for i in range(len(P)): a = np.cross(T[i], k); a /= np.linalg.norm(a) + 1e-9; b = np.cross(T[i], a); w = np.linspace(0, 2*pi, n, endpoint=False); O.append(P[i] + r[i]*(np.outer(np.cos(w), a) + np.outer(np.sin(w), b)))
    return np.concatenate(O), rejilla(len(P), n, cv=True)
def dos_huesos(A, B, l, polo):       # codo o rodilla; si el objetivo queda lejos, se estira como goma
    d = B - A; D = np.linalg.norm(d) + 1e-9; u = d/D; h = np.sqrt(max(0, (l/2)**2 - (min(D, l)/2)**2)); q = polo - u*(polo @ u); q /= np.linalg.norm(q) + 1e-9; return A + d/2 + q*h
def curva(A, C, B, n=9):
    t = np.linspace(0, 1, n)[:, None]; M = C*2 - (A+B)/2; return .45*((1-t)**2*A + 2*t*(1-t)*M + t*t*B) + .55*np.where(t < .5, A + (C-A)*2*t, C + (B-C)*(2*t-1))
# ---------- cara dibujada: formas planas proyectadas sobre la cabeza
CARA = dict(ojo=1., ojo_an=1., pup=(0., 0.), pup_t=1., parp=0., parp_ang=0., abajo=0., ceja=0., ceja_ang=0., ceja_d=0., boca=(0., 0.), an=1., abre=0., curva=.5, dientes=1., diente_abajo=0., lengua=1., tuerce=0., lagr=0., mofl=.0)
def cara(H, p, c, T, det=1.):
    R = np.asarray(H, float); out = []
    def pega(x, z, o):       # (x, z) en unidades de media cabeza -> superficie, o = capa
        x, z = np.broadcast_arrays(np.asarray(x, float), np.maximum(-.93, np.asarray(z, float))); s = np.clip(1 - np.abs(x)**p - np.abs(z)**p, .02, 1); y = -s**(1/p); P = np.stack([x*R[0], y*R[1], z*R[2]], -1); n = np.stack([np.sign(x)*np.abs(x)**(p-1)/R[0], np.sign(y)*np.abs(y)**(p-1)/R[1], np.sign(z)*np.abs(z)**(p-1)/R[2]], -1); n /= np.linalg.norm(n, axis=-1)[..., None]; return P + n*np.asarray(o, float)[..., None]*R[1]
    N = max(8, int(22*det)); K = max(3, int(6*det)); w = np.linspace(0, 2*pi, N, endpoint=False); r = np.linspace(0, 1, K)
    def disco(cx, cz, a, b, o, m, corte=None, ab=0.0):       # ovalo abombado; corte = (altura del parpado, inclinacion, signo): solo lo de encima
        X = np.outer(r, np.cos(w)); Z = np.outer(r, np.sin(w))
        if corte: h, q, s = corte; Z = s*np.maximum(s*Z, np.minimum(s*(h + q*X), np.sqrt(np.clip(1 - X**2, 0, 1))))
        out.append((pega(cx + a*X, cz + b*Z, o + ab*(1 - np.outer(r**2, np.ones(N)))).reshape(-1, 3), rejilla(K, N, cv=True), m))
    def banda(xs, zs, g, o, m): xs = np.asarray(xs); zs = np.asarray(zs); g = np.asarray(g); q = np.linspace(-1, 1, 5); X = np.repeat(xs[:, None], 5, 1); Z = zs[:, None] + g[:, None]*q; out.append((pega(X, Z, o + .02*(1-q**2)).reshape(-1, 3), rejilla(len(xs), 5), m))
    ex, ez, ea, eb = T['ojo_x'], T['ojo_z'], T['ojo_a'], T['ojo_b']*c['ojo']; ea *= c['ojo_an']
    for s in (-1, 1):
        disco(s*ex, ez, ea*1.10, eb*1.07 + .004, .006, 'negro'); disco(s*ex, ez, ea, eb, .014, 'blanco', ab=.012)
        px, pz = c['pup']; pa = T['pup']*c['pup_t']; qx = np.clip(px, -1, 1)*max(0, ea - pa*.75); qz = np.clip(pz, -1, 1)*max(0, eb - pa*.85); disco(s*ex - s*.02 + qx, ez + qz, pa, min(pa*1.12, eb*.97), .032, 'negro', ab=.008); disco(s*ex - s*.02 + qx - pa*.32, ez + qz + pa*.42, pa*.34, pa*.34, .046, 'blanco'); disco(s*ex - s*.02 + qx + pa*.34, ez + qz - pa*.36, pa*.17, pa*.17, .046, 'blanco')
        h = 1.02 - 2.04*c['parp']; disco(s*ex, ez, ea*1.13, eb*1.12, .060, 'piel', (h, s*c['parp_ang'], 1), ab=.01) if c['parp'] > .01 else disco(s*ex, ez, .01, .01, -.1, 'piel'); hb = -1.02 + 1.2*c['abajo']; disco(s*ex, ez, ea*1.13, eb*1.12, .058, 'piel', (hb, 0, -1), ab=.01) if c['abajo'] > .01 else disco(s*ex, ez, .01, .01, -.1, 'piel')
        t = np.linspace(-1, 1, 9); a = c['ceja_ang'] + s*c['ceja_d']; banda(s*ex + t*ea*1.05, ez + T['ojo_b']*1.0 + .10 + c['ceja'] + s*c['ceja_d']*.10 - s*0 + (t*s)*a*.13 - .035*t*t, T['ceja_g']*np.sqrt(np.clip(1.06 - t*t*.9, .05, 1)), .15, 'pelo')
        T.get('mofletes') and disco(s*(ex + .24), ez - T['ojo_b'] - .10, .13, .085, .004, 'rosa')
        L = c['lagr']; q = np.linspace(0, 1, 12); banda(s*(ex + .02) + 0*q + np.linspace(-1, 1, 12)*(.12 if L > 0 else .0001), ez - eb*.75 - (.02 + .5*L)*np.sqrt(np.clip(1 - np.linspace(-1, 1, 12)**2, 0, 1))/2 - .02, (.02 + .5*L)*np.sqrt(np.clip(1 - np.linspace(-1, 1, 12)**2, .0, 1))/2*(L > 0) + 1e-4, .075 if L > 0 else -.1, 'lagrima')
    mx, mz = c['boca'][0], T['boca_z'] + c['boca'][1]; a = T['boca_a']*c['an']; n = max(9, int(21*det)); u = np.linspace(-1, 1, n); e = np.sqrt(np.clip(1 - u*u, 0, 1)); arco = c['curva']*.16*(u*u - .5) + c['tuerce']*.10*u; A = c['abre']*T.get('boca_h', .82); sup = arco + (.008 + .087*A)*e; inf = arco - (.006 + .526*A)*e
    def zona(f, g, o, m, k=7): q = np.linspace(0, 1, k); Z = f[:, None]*(1-q) + g[:, None]*q; out.append((pega(np.repeat((mx + a*u)[:, None], k, 1), mz + Z, o).reshape(-1, 3), rejilla(n, k), m))
    zona(sup + .025, inf - .025, .012, 'negro'); zona(sup, inf, .022, 'boca'); al = sup - inf; d = np.minimum(al*.9, .15*c['dientes']*min(1, A*4)); zona(sup, sup - d, .030, 'blanco'); d = np.minimum(al*.6, .12*c['diente_abajo']*min(1, A*4)); zona(inf + d, inf, .030, 'blanco')
    l = al*.42*c['lengua']*np.clip(1.25*e - .35, 0, 1); zona(inf + l, inf, .027, 'lengua')
    if T.get('hueco'): d = np.minimum(al*.9, .155*c['dientes']*min(1, A*4)); q = np.linspace(-.02, .10, 4); i = np.interp(q, u, sup); j = np.interp(q, u, d); out.append((np.concatenate([pega(mx + q*a*2, mz + i, .036), pega(mx + q*a*2, mz + i - j*1.02, .036)]), [(k, k+1, k+5, k+4) for k in range(3)], 'boca'))
    if T.get('bigotillo'): q = np.linspace(-1, 1, 9); banda(mx + q*.24, mz + .155 + .04*A - .05*np.abs(q), .012 + .022*(1 - np.abs(q)), .04, 'pelo')
    if T.get('pecas'):
        for s in (-1, 1):
            for x, z in ((.0, 0), (.09, .035), (.07, -.05)): disco(s*(ex + .13 + x), ez - T['ojo_b'] - .07 + z, .018, .018, .012, 'pecas')
    b = T.get('nariz', .06); P, F = elipsoide((b*R[0], b*R[1]*1.1, b*.85*R[2]), n=max(8, int(14*det))); out.append((P + pega(0, T.get('nariz_z', -.12), .03), F, 'piel')); return out
# ---------- tipos
TIPOS = dict(
 pequeno=dict(pierna=.20, torso=.27, an=.165, fo=.135, cab=(.285, .262, .262), p=2.7, brazo=.27, r_br=.044, r_pi=.058, mano=.062, pie=(.066, .10, .05), cuello=-.01, ojo_x=.36, ojo_z=.02, ojo_a=.27, ojo_b=.34, pup=.175, ceja_g=.036, boca_z=-.50, boca_a=.30, mofletes=1, nariz=.075, nariz_z=-.22, hueco=1),
 mayor=dict(pierna=.56, torso=.46, an=.205, fo=.15, cab=(.285, .27, .30), p=2.6, brazo=.52, r_br=.052, r_pi=.068, mano=.078, pie=(.085, .15, .06), cuello=.03, ojo_x=.34, ojo_z=.08, ojo_a=.235, ojo_b=.25, pup=.135, ceja_g=.048, boca_z=-.48, boca_a=.30, nariz=.085, nariz_z=-.17, bigotillo=1),
 papa=dict(pierna=.50, torso=.72, an=.37, fo=.33, cab=(.33, .30, .33), p=2.5, brazo=.62, r_br=.075, r_pi=.095, mano=.105, pie=(.115, .20, .075), cuello=.0, ojo_x=.30, ojo_z=.12, ojo_a=.20, ojo_b=.22, pup=.115, ceja_g=.055, boca_z=-.56, boca_a=.27, nariz=.16, nariz_z=-.13, boca_h=.62))
POSE = dict(alto=0., cad=(0., 0.), torso=(0, 0, 0), cab=(0, 0, 0), mi=(-.0, 0, 0), md=(0, 0, 0), pi=(0, 0, 0), pd=(0, 0, 0), gi=0., gd=0., todo=(0, 0, 0), apl=1., codo=(0, .6, -.8))
def cascara(H, p, g, corte, n=28, caida=0.):       # casco de pelo: la cabeza inflada y recortada por una linea del pelo
    d, F = elipsoide((1, 1, 1), p, n); a = np.arctan2(d[:, 0], -d[:, 1]); lim = corte(a); z = d[:, 2]; k = np.maximum(z, lim); f = np.where(z < lim, .985, g); q = d.copy(); q[:, 2] = k; s = np.clip(1 - np.abs(k)**p, 0, 1)**(1/p); r = np.sqrt(d[:, 0]**2 + d[:, 1]**2) + 1e-9; m = (np.abs(d[:, 0]/r)**p + np.abs(d[:, 1]/r)**p)**(-1/p); q[:, 0] = d[:, 0]/r*m*s; q[:, 1] = d[:, 1]/r*m*s; return q*f[:, None]*np.asarray(H), F
def mechon(A, d, l, r, n=6, cae=0.):       # punta de pelo
    d = np.asarray(d, float); d /= np.linalg.norm(d); t = np.linspace(0, 1, n); P = np.asarray(A) + np.outer(t*l, d) + np.outer(t*t*cae, V(0, 0, -1)); return tubo(P, r*(np.sqrt(1 - t**2*.985)), 8)
def pelo(tipo, H, p, est, det=1.):
    H = np.asarray(H, float); n = max(14, int(30*det)); S = lambda x, z, y=None: np.array([x*H[0], (-(max(.0, 1 - abs(x)**p - abs(z)**p))**(1/p) if y is None else y)*H[1], z*H[2]]); fr = lambda al, ab: (lambda a: ab + (al - ab)*np.clip(np.cos(a)*1.25 + .1, 0, 1)**.6); O = []
    if est == 'remolino': O.append(cascara(H, p, 1.075, fr(.62, -.30), n)); O += [mechon(S(-.02 + .10*i, .97, .1), (.35*i - .15, -.25, 1), H[2]*(.62 - .16*abs(i)), H[0]*.13, cae=-.01) for i in (-1, 0, 1)]; O += [mechon(S(x, .66), (x*.9 + .25, -.55, -.42), H[2]*.30, H[0]*.13) for x in (-.5, -.2, .12, .44)]
    if est == 'pinchos': O.append(cascara(H, p, 1.07, fr(.60, -.25), n)); O += [mechon(S(x, .80, y), (x*1.1, y*.9 - .15, 1), H[2]*.42, H[0]*.20) for x, y in ((-.6, -.3), (-.2, -.5), (.25, -.5), (.62, -.25), (-.4, .2), (.05, .1), (.45, .25), (0, .6))]
    if est == 'coletas': O.append(cascara(H, p, 1.07, fr(.60, -.42), n)); O += [mechon(S(s*.93, .48, .1), (s*1., .1, .35), H[2]*.75, H[0]*.27, 8, cae=.16) for s in (-1, 1)]; O += [mechon(S(x, .70), (-x*.4, -.45, -.5), H[2]*.26, H[0]*.17) for x in (-.4, 0, .4)]
    if est == 'mono': O.append(cascara(H, p, 1.07, fr(.56, -.50), n)); q, F = elipsoide(H*.42, n=max(10, n//2)); O.append((q + S(0, 1.22, .1), F)); O += [mechon(S(s*.72, .55), (s*.12, -.12, -1), H[2]*.62, H[0]*.10) for s in (-1, 1)]
    if est == 'flequillo': O.append(cascara(H, p, 1.08, fr(.60, -.42), n)); O += [mechon(S(x, .82), (.75, -.42, -.42), H[2]*l, H[0]*.20, 7, cae=.07) for x, l in ((-.70, .72), (-.42, .80), (-.10, .78), (.22, .66), (.5, .42))]; O += [mechon(S(x, .93, y), (.35, y, .55), H[2]*.34, H[0]*.2) for x, y in ((-.3, .2), (.15, .35), (.4, 0))]
    if est == 'melena': O.append(cascara(H, p, 1.08, fr(.58, -.95), n)); O += [mechon(S(s*.55, .74), (s*.55, -.34, -.72), H[2]*.85, H[0]*.2, 7, cae=.05) for s in (-1, 1)]; O += [mechon(S(s*.9, -.5, y), (s*.12, .05, -1), H[2]*.72, H[0]*.30, 6) for s in (-1, 1) for y in (0, .45)]; O += [mechon(S(x, -.5, .95), (0, .1, -1), H[2]*.75, H[0]*.34) for x in (-.5, 0, .5)]
    if est == 'coleta': O.append(cascara(H, p, 1.07, fr(.62, -.42), n)); O.append(mechon(S(0, .62, .98), (0, 1, .4), H[2]*1.35, H[0]*.32, 9, cae=.34)); O += [mechon(S(-.25, .80), (.8, -.4, -.35), H[2]*.62, H[0]*.17, cae=.04)]
    if est == 'rapado': O.append(cascara(H, p, 1.045, fr(.66, -.15), n)); O += [mechon(S(x, .90, -.3), (.1, -.5, 1), H[2]*.26, H[0]*.26) for x in (-.36, 0, .36)]
    if est == 'calvo': O.append(cascara(H, p, 1.05, lambda a: .999 - 1.34*np.clip(-np.cos(a)*2.2 + .75, 0, 1), n)); O += [mechon(S(x, .985, 0), (d, -.2, 1), H[2]*.42, H[0]*.028, 7, cae=.05) for x, d in ((-.12, -.6), (0, .1), (.12, .7))]
    return O
VISTE = {}       # tipo -> funcion(mete, e): ropa y complementos de los personajes de cada episodio
def muneco(tipo, pose=None, gesto=None, est='remolino', det=1., extra=()):
    T = dict(TIPOS[tipo]); Q = {**POSE, **(pose or {})}; c = {**CARA, **(gesto or {})}; H = V(*T['cab'])*V(1, 1, Q['apl']); p = T['p']; O = []; G = rot(*Q['todo'])
    if 'pecas' in extra: T['pecas'] = 1
    if 'chica' in extra: T['bigotillo'] = 0
    n = lambda k: max(8, int(k*det)); mete = lambda X, R, t: [O.append((P @ R.T + t, F, m)) for P, F, m in X]
    cad = V(Q['cad'][0], Q['cad'][1], T['pierna'] + Q['alto']); Rt = rot(*Q['torso']); h = T['torso']; a, f = T['an'], T['fo']
    q, F = elipsoide((1, 1, 1), 2.5, n(24)); z = q[:, 2]
    if tipo == 'papa' or 'barriga' in T: g = 1.0 - .16*np.clip(z, 0, 1) + .06*np.exp(-((z + .25)/.4)**2)
    else: g = 1.02 - .16*np.clip(z, -1, 1)
    B = np.stack([q[:, 0]*a*g, q[:, 1]*f*g, z*h*.56 + h*.46], 1); mete([(B, F, 'ropa')], Rt, cad)
    q2, F2 = elipsoide((a*1.04, f*1.05, h*.20 + .04), 2.3, n(22)); mete([(q2 + V(0, 0, -.005), F2, 'pant')], Rt, cad)
    if tipo == 'mayor' : mete([(tubo(np.stack([np.cos(np.linspace(0, 2*pi, 17))*a*.70, np.sin(np.linspace(0, 2*pi, 17))*f*.95 + .015, .02*np.sin(np.linspace(0, 2*pi, 17)) + h*.955 + 0*np.linspace(0, 1, 17)], 1), np.full(17, .042), 8) + ('ropa',))], Rt, cad); mete([(tubo([V(s*.035, -f*.93, h*.86), V(s*.04, -f*1.08, h*.76), V(s*.045, -f*1.10, h*.62)], [.008]*3, 6) + ('blanco',)) for s in (-1, 1)], Rt, cad)
    if tipo == 'pequeno': k = np.linspace(-1, 1, n(14)); y = lambda x, z_: -f*(np.clip(1 - np.abs(x/a)**2.5 - np.abs((z_ - h*.46)/(h*.56))**2.5, .01, 1))**.4*1.06; zz = h*.47 + .0*k; mete([(np.concatenate([np.stack([k*a*.9, np.array([y(x, z1) for x, z1 in zip(k*a*.9, zz + d)]), zz + d], 1) for d in (-.032, .032)]), [(i, i+1, i + 1 + len(k), i + len(k)) for i in range(len(k)-1)], 'ropa2')], Rt, cad)
    if tipo == 'papa':
        for s in (-1, 1): t = np.linspace(-1, 1, 14); zz = h*.46 + t*h*.40; x = s*(.10 + .06*np.clip(t, 0, 1)); y = -f*1.05*(np.clip(1 - np.abs(x/a)**2.5 - np.abs(t*.72)**2.5, .02, 1))**.4*(1.0 - .10*np.clip(t, 0, 1) + .06*np.exp(-((t*.72 + .25)/.4)**2)); mete([(tubo(np.stack([x + 0*t, y, zz], 1), np.full(14, .020), 6) + ('ropa2',))], Rt, cad)
    for s, k_, g_ in ((-1, 'mi', 'gi'), (1, 'md', 'gd')):       # brazos: mano pedida respecto al hombro, en ejes del torso (x hacia fuera)
        S_ = V(s*a*.86, 0, h*.86); m_ = V(*Q[k_]); m_ = V(s*(T['r_br']*1.3), -.02, -T['brazo']*.96) if not m_.any() else V(s*m_[0], m_[1], m_[2])*T['brazo']; M_ = S_ + m_; E_ = dos_huesos(S_, M_, T['brazo'], V(s*.8, *Q['codo'][1:])); C_ = curva(S_, E_, M_); r = np.linspace(1.12, .88, 9)*T['r_br']*(1 + T.get('musculo', 0)*np.exp(-((np.linspace(0, 1, 9) - .27)/.17)**2)); k = T.get('manga', 9 if tipo == 'mayor' or 'puno' in T else 5)
        X = [(elipsoide((T['r_br']*1.55,)*3, 2.2, n(12))[0] + S_ - V(s*T['r_br']*.35, 0, .0), elipsoide((1, 1, 1), 2.2, n(12))[1], 'ropa'), (tubo(C_, r*.96, n(10)) + ('piel',)), (tubo(C_[:k], r[:k]*1.28 + .004, n(12)) + ('ropa',))]; q3, F3 = elipsoide((T['mano'],)*3, 2.2, n(14)); d = C_[-1] - C_[-2]; d /= np.linalg.norm(d) + 1e-9; X.append((q3 + C_[-1] + d*T['mano']*.55, F3, 'piel')); L_ = np.cross(d, V(s, 0, 0)); L_ = L_/(np.linalg.norm(L_) + 1e-9); q4, F4 = elipsoide((T['mano']*.36,)*3, n=n(10)); X.append((q4 + C_[-1] + d*T['mano']*.65 + L_*T['mano']*.95*1, F4, 'piel')); T.get('puno') and X.append(tubo(C_[-3:-1], [T['r_br']*1.6]*2, n(12)) + (T['puno'],)); mete(X, Rt, cad)
        if k_ == 'mi': O_mi = Rt @ (C_[-1] + d*T['mano']*.55) + cad
        else: O_md = Rt @ (C_[-1] + d*T['mano']*.55) + cad
    PIES = []
    for s, k_ in ((-1, 'pi'), (1, 'pd')):       # piernas: pie pedido respecto a su sitio en el suelo (lado, delante, alto) y cabeceo del pie
        A_ = cad + V(s*a*.48, 0, 0); f_ = Q[k_]; B_ = V(s*a*.52 + f_[0], -f_[1], T['pie'][2]*1.0 + f_[2]); K_ = dos_huesos(A_, B_ + V(0, 0, T['pie'][2]*.6), T['pierna']*1.04, V(0, -1, .1)); C_ = curva(A_, K_, B_ + V(0, 0, T['pie'][2]*.6)); r = np.linspace(1.15, .85, 9)*T['r_pi']; pie_a = f_[3] if len(f_) > 3 else 0; PIES.append(B_)
        k = 5 if tipo == 'pequeno' else 9; O.append(tubo(C_, r*.80, n(10)) + ('piel',)); O.append(tubo(C_[:k], r[:k]*1.18, n(12)) + ('pant',)); w, l, z_ = T['pie']; q5, F5 = elipsoide((w, l, z_), 2.6, n(14)); R5 = rot(pie_a, 0, 0); q5 = q5*V(1, 1, 1) + V(0, -l*.38, 0); O.append((q5 @ R5.T + B_, F5, 'ropa2')); q6 = q5.copy(); q6[:, 2] = np.minimum(q6[:, 2], -z_*.38)*1.04; q6[:, :2] *= 1.05; O.append((q6 @ R5.T + B_, F5, 'suela'))
    cu = Rt @ V(0, 0, h*.99 + T['cuello']) + cad; Rc = Rt @ rot(*Q['cab']); cc = Rc @ V(0, 0, H[2]*.93) + cu
    if T['cuello'] > 0 or tipo == 'papa': O.append(tubo([Rt @ V(0, 0, h*.88) + cad, cc - Rc @ V(0, 0, H[2]*.6)], [T['r_br']*1.35]*2, n(12)) + ('piel',))
    q, F = elipsoide(H, p, n(40)); X = [(q, F, 'piel')]
    oj = T.get('oreja', 1.)
    for s in (-1, 1): q7, F7 = elipsoide((H[0]*.13*oj, H[1]*.22*oj, H[2]*.24*oj), 2.2, n(14)); X.append((q7 + V(s*H[0]*1.02, H[1]*.05, -H[2]*.08), F7, 'piel'))
    X += cara(H, p, c, T, det); X += [(P, F, 'pelo') for P, F in pelo(tipo, H, p, est, det)]
    if tipo == 'papa': t = np.linspace(-1, 1, 13); zb = -.335 - .16*np.abs(t)**1.6 + c['abre']*.02; xb = t*.50; y = -(np.clip(1 - np.abs(xb)**p - np.abs(zb)**p, .05, 1))**(1/p)*1.06; X.append(tubo(np.stack([xb*H[0], y*H[1], zb*H[2]], 1), H[2]*(.035 + .115*(1 - np.abs(t)**2.2)), n(10)) + ('pelo',))
    if 'gafas' in extra: d = lambda x: elipsoide((H[0]*.36, H[1]*.09, H[2]*.27), 3., n(18)); X += [(d(0)[0] @ rot(0, s*-16).T + V(s*H[0]*.40, -H[1]*1.04, H[2]*.03), d(0)[1], 'negro') for s in (-1, 1)] + [tubo([V(-H[0]*.12, -H[1]*1.10, H[2]*.10), V(H[0]*.12, -H[1]*1.10, H[2]*.10)], [.012]*2, 8) + ('negro',)]
    if 'salsa' in extra: X += [(elipsoide((H[0]*r, H[1]*.05, H[2]*r*.8), n=12)[0] + V(x*H[0], -H[1]*1.0*(1 - abs(x)**p - abs(z)**p)**(1/p) - .004, z*H[2]), elipsoide((1, 1, 1), n=12)[1], 'rojo') for x, z, r in ((.46, -.60, .085), (.60, -.50, .05), (-.40, -.64, .06))]
    if 'cinta' in extra: t = np.linspace(0, 2*pi, 33); k = lambda z, g: (np.abs(np.cos(t))**p + np.abs(np.sin(t))**p)**(-1/p)*(1 - abs(z)**p)**(1/p)*g; X.append(tubo(np.stack([np.sin(t)*k(.60, 1.075)*H[0], -np.cos(t)*k(.60, 1.075)*H[1], (.60 - .10*np.cos(t))*H[2]], 1), np.full(33, .030), 8) + ('ropa',))       # cinta de equipo
    if 'cascos' in extra:       # auriculares al cuello
        t = np.linspace(-.18, 1.18, 13)*pi; mete([(tubo(np.stack([np.cos(t)*a*.92, np.sin(t)*f*1.15 + .02, h*1.0 + .02 - .03*np.sin(t)], 1), np.full(13, .020), 8) + ('blanco',))] + [(elipsoide((.075, .05, .085), 2.4, n(16))[0] + V(s*a*.80, -f*.75, h*.99), elipsoide((1, 1, 1), 2.4, n(16))[1], 'rojo') for s in (-1, 1)], Rt, cad)
    if 'tirita' in extra: t = np.linspace(-1, 1, 9); R_ = H; k = lambda x, z_: np.stack([x*H[0], -(np.clip(1 - np.abs(x)**p - np.abs(z_)**p, .02, 1))**(1/p)*H[1]*1.03, z_*H[2]], 1); X.append((np.concatenate([k(.52 + .17*t, .44 + .10*t + d + 0*t) for d in (-.05, .05)]), [(i, i+1, i+10, i+9) for i in range(8)], 'rosa'))
    if 'flotador' in extra: t = np.linspace(0, 2*pi, 25); mete([(tubo(np.stack([np.cos(t)*(a + .11), np.sin(t)*(f + .13), 0*t + h*.18], 1), np.full(25, .095), n(14)) + ('rojo',))], rot(Q['torso'][0]*.5), cad); mete([(tubo(np.stack([np.cos(t[i:i+3])*(a + .11), np.sin(t[i:i+3])*(f + .13), 0*t[i:i+3] + h*.18], 1), np.full(3, .100), n(14)) + ('blanco',)) for i in range(1, 24, 4)], rot(Q['torso'][0]*.5), cad)
    if tipo in VISTE: VISTE[tipo](mete, dict(T=T, Q=Q, c=c, h=h, a=a, f=f, H=H, p=p, n=n, Rt=Rt, cad=cad, Rc=Rc, cc=cc, est=est, extra=extra, pies=PIES, mi=O_mi, md=O_md))
    mete(X, Rc, cc); INFO.update(cabeza=G @ cc, Rc=G @ Rc, mi=G @ O_mi, md=G @ O_md, H=H); return [(P @ G.T, F, m) for P, F, m in O if len(F)]
INFO = {}
def malla(nombre, X):       # crea la malla la primera vez; despues solo mueve los vertices
    P = np.concatenate([x[0] for x in X]).astype(np.float32); me = bpy.data.meshes.get(nombre)
    if me and len(me.vertices) == len(P): me.vertices.foreach_set('co', P.ravel()); me.update(); return me
    me = bpy.data.meshes.new(nombre); F, M, k = [], [], 0
    for p, f, m in X: F += [tuple(i + k for i in q) for q in f]; M += [MATS.index(m if m in MATS else 'pelo')]*len(f); k += len(p)
    me.from_pydata(P, [], F); [me.materials.append(material(m)) for m in MATS]; me.polygons.foreach_set('material_index', np.array(M, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(); return me
def objeto(nombre, me, col, loc=(0, 0, 0), giro=0., esc=1., coleccion=None):
    o = bpy.data.objects.new(nombre, me); (coleccion or bpy.context.scene.collection).objects.link(o); o.location = loc; o.rotation_euler = (0, 0, radians(giro)); o.scale = (esc,)*3
    for k, v in col.items(): o[k] = [*v, 1.]
    return o
