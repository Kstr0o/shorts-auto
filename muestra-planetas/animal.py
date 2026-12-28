# Mueve los animales: postura -> huesos -> piel, mas el abanico (o el farol) del lomo. Solo numpy.
import os, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); PI = np.pi
def V(*a): return np.array(a, float)
def su(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])      # a > 0 baja el morro
def rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def gira(a, b):
    """Giro minimo que lleva la direccion a hasta la b."""
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c + 1e-9)

# marcha: apoyo (parte del ciclo con el pie en el suelo), fase de cada pata, zancada, periodo, altura del pie
PASO = dict(D=.64, f=dict(PI=.0, FI=.25, PD=.5, FD=.75), S=1.55, T=1.9, z=.34, bote=.035, cab=.035, inc=.0)
CARRERA = dict(D=.33, f=dict(PD=.0, PI=.1, FD=.44, FI=.56), S=2.5, T=.74, z=.62, bote=.16, cab=.13, inc=.075)
def velocidad(m): return m['S'] / (m['D'] * m['T'])


class Animal:
    def __init__(s, nombre):
        s.n = nombre; d = np.load(os.path.join(AQ, 'datos', nombre + '.npz')); s.raro = nombre == 'farol'; s.J = {str(k): v for k, v in zip(d['jn'], d['j'])}; s.B = [tuple(map(str, b)) for b in d['b']]
        p = lambda w: (w / w.sum(1, keepdims=True)).astype(np.float32)
        s.L = [(d['v%d' % i], d['f%d' % i], d['s%d' % i], p(d['w%d' % i].astype(np.float32))) for i in range(9) if 'v%d' % i in d]
        J = s.J; h = J['X'] - J['N3']; s.hl = np.linalg.norm(h); h = h / s.hl; s.u = V(-h[2], 0, h[0]); s.h = h
        s.ojo = [J['N3'] + h * .31 * s.hl + s.u * .062 + V(0, .137 * k, 0) for k in (1, -1)]

    def postura(s, marcha=None, fase=0., mezcla=1., z=0., inc=0., cuello=0., giro=0., cabeza=0., cola=0., resp=0., pies=None, lado=0.):
        """marcha/fase: ciclo; mezcla 0 quieto..1 en marcha; cuello/cabeza: cabeceo; giro: gira cuello y cabeza a un lado (rad)."""
        J = s.J; o = {}; m = marcha; k = mezcla if m else 0.; w = 2 * PI * fase
        b = z + (m['bote'] * k * (np.cos(2 * w + .6) if m is PASO else np.sin(w - .9)) if m else 0); i = inc + (m['inc'] * k * np.sin(w + .5) if m else 0); R = ry(i); O = J['M']
        ondula = lado + (.03 * k * np.sin(w) if m is PASO else 0)
        tr = lambda p: R @ (p - O) + O + V(0, ondula * (1 if p[0] > 0 else -1) * .5, b)
        for q in ('H', 'M', 'C'): o[q] = tr(J[q])
        if m is CARRERA: o['H'] = o['H'] + V(.10 * k * np.sin(w + 2.4), 0, -.05 * k * np.sin(w + 2.4)); 
        dH = o['H'] - tr(J['H']); r = R.copy(); ant = 'C'
        cab = (m['cab'] * k * (np.sin(2 * w + 1.) if m is PASO else np.sin(w + 1.7)) if m else 0) + .008 * np.sin(resp)
        for n, q in enumerate(('N1', 'N2', 'N3', 'X')):
            pit = (.35, .45, .2, 0)[n] * (cuello + cab) + (cabeza - .6 * (cuello + cab) if n == 3 else 0); g = giro * (.22, .3, .3, .18)[n]; r = rz(g) @ r @ ry(pit); o[q] = o[ant] + r @ (J[q] - J[ant]); ant = q
            if n == 3: s.Rcab = r
        r = R.copy(); ant = 'H'
        for n, q in enumerate(('T1', 'T2', 'T3')): r = r @ rz(cola * (.3, .5, .7)[n] + (.12 * k * np.sin(w - n * .8) if m else 0)) @ ry((-.5 if m is CARRERA else 0) * k * (.5, .5, .1)[n]); o[q] = o[ant] + r @ (J[q] - J[ant]); ant = q
        for pata in ('FI', 'FD', 'PI', 'PD'):
            c, l = pata; de = c == 'F'; q = [c + str(n) + l for n in range(1, 6)]; a = tr(J[q[0]]) + (0 if de else dH); x = zz = ang = 0.
            if m:
                p = (fase - m['f'][pata]) % 1.; D = m['D']
                if p < D: e = p / D; x = m['S'] * (.5 - e); ang = .75 * su((e - .72) / .28); zz = .11 * su((e - .72) / .28)
                else: e = (p - D) / (1 - D); x = m['S'] * (-.5 + su(e * 1.02)); zz = m['z'] * np.sin(PI * min(1, e ** .8)) ** 1.2 + .11 * (1 - su(e / .3)); ang = .75 * (1 - su(e / .25)) + (.9 * np.sin(PI * e) if e < 1 else 0) * (1 - e) - .25 * np.sin(PI * su((e - .5) / .5)) 
                x += (.0 if de else .05) * k
            if pies and pata in pies: dx, dz, da = pies[pata]; x, zz, ang = x * k + dx, zz * k + dz, ang * k + da
            else: x, zz, ang = x * k, zz * k, ang * k
            s._pata(o, q, a, J[q[3]] + V(x, 0, zz), ang, de)
        return o

    def _pata(s, o, q, a, pie, ang, de):
        J = s.J; sg = [J[q[n + 1]] - J[q[n]] for n in range(3)]; fl = (-.55, .8, -1.05) if de else (-.62, .62, -.62); d = pie - a; L = np.hypot(d[0], d[2])
        def cadena(k): return sum(ry(-f * k) @ v for f, v in zip(fl, sg))                                  # k dobla la pata
        def largo(k): c = cadena(k); return np.hypot(c[0], c[2])
        lo, hi = -.32, 1.5
        if L >= largo(lo): k = lo
        else:
            for _ in range(22):
                k = (lo + hi) / 2
                if largo(k) > L: lo = k
                else: hi = k
        c = cadena(k); g = np.arctan2(-d[2], d[0]) - np.arctan2(-c[2], c[0]); R = ry(g); p = a; o[q[0]] = a
        for n in range(3): p = p + R @ ry(-fl[n] * k) @ sg[n]; p[1] += (d[1] - c[1]) / 3; o[q[n + 1]] = p.copy()
        o[q[4]] = o[q[3]] + ry(ang) @ (J[q[4]] - J[q[3]])

    def huesos(s, o):
        M = np.zeros((len(s.B), 3, 4))
        for n, (a, b) in enumerate(s.B): R = s.Rcab if b == 'X' else gira(s.J[b] - s.J[a], o[b] - o[a]); M[n, :, :3] = R; M[n, :, 3] = o[a] - R @ s.J[a]
        return M

    def piel(s, M, lod=0):
        v, f, i, w = s.L[lod]; T = np.einsum('vk,vkab->vab', w, M[i]) if len(v) < 60000 else sum(w[:, k, None, None] * M[i[:, k]] for k in range(4)); return np.einsum('vab,vb->va', T[:, :, :3], v) + T[:, :, 3]

    # ---------- abanico ----------
    RAY, COL, FIL = 17, 5, 16
    def abanico(s, M, plie=0., t=0., viento=.4, tam=1., abre=1.):
        """Tela (malla con uv) y varillas (tubos). plie 0 abierto, 1 plegado hacia atras."""
        nc = (s.RAY - 1) * s.COL + 1; a = np.linspace(-1, 1, nc)[:, None]; r = np.linspace(0, 1, s.FIL)[None]; fr = np.linspace(-1, 1, nc) * (s.RAY - 1) / 2 + (s.RAY - 1) / 2; entre = np.sin(PI * (fr % 1.))[:, None] ** 2
        fi = a * np.radians(104) * (1 - .9 * plie) * abre; al = .16 + 1.22 * plie + (.16 - .1 * plie) * r + .05 * viento * np.sin(1.9 * t + 1.7 * a + 1.5 * r) * r + .02 * viento * np.sin(5.3 * t + 7 * a) * r
        L = 2.35 * tam * (.80 + .2 * np.cos(fi)) * (1 - .085 * entre) * r; L = L * (1 - .06 * np.abs(np.sin(9.7 * a + 2)))
        cola = .1 * viento * np.sin(1.3 * t + 3 * a) * r ** 2
        x = -np.sin(al) * L - .11 * entre * r ** .7 * (1 - .4 * plie) + .10 * np.sin(PI * r) * L * .3; y = np.cos(al) * np.sin(fi) * L + .2 * np.sin(fi) * (1 - .5 * plie) + cola * .4; z = np.cos(al) * np.cos(fi) * L * (1 - .1 * plie) + .1 * np.cos(fi) + plie * .12 * (1 - a ** 2)
        P = np.stack([x + 0 * a, y, z], -1).reshape(-1, 3) + s.J['M'] + V(.12, 0, .36); T = M[1]; P = P @ T[:, :3].T + T[:, 3]
        i = np.arange(nc - 1)[:, None] * s.FIL + np.arange(s.FIL - 1)[None]; F = np.stack([i, i + s.FIL, i + s.FIL + 1, i + 1], -1).reshape(-1, 4); uv = np.stack(np.broadcast_arrays((a + 1) / 2, r), -1).reshape(-1, 2)
        G = P.reshape(nc, s.FIL, 3)[::s.COL]; tv = []; tf = []; n = 0; th = np.arange(6) * PI / 3
        for g in G:
            d = np.gradient(g, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; e1 = np.cross(d, V(1, 0, 0) + 1e-3); e1 /= np.linalg.norm(e1, axis=1, keepdims=True); e2 = np.cross(d, e1); ra = np.linspace(.05, .007, s.FIL)[:, None, None] * tam
            c = g[:, None] + ra * (np.cos(th)[None, :, None] * e1[:, None] + np.sin(th)[None, :, None] * e2[:, None]); tv.append(c.reshape(-1, 3)); k = np.arange(s.FIL - 1)[:, None] * 6; j = np.arange(6)[None]; j2 = (j + 1) % 6; tf.append(n + np.stack([k + j, k + j2, k + 6 + j2, k + 6 + j], -1).reshape(-1, 4)); n += s.FIL * 6
        return P, F, uv, np.concatenate(tv), np.concatenate(tf)

    # ---------- farol ----------
    def farol(s, M, t=0., tam=1.):
        """Globo de gajos en el lomo, con luz dentro."""
        nu, nv = 60, 26; u = np.linspace(0, 2 * PI, nu, endpoint=False)[:, None]; v = np.linspace(0, 1, nv)[None]; g = 1 - .13 * np.abs(np.cos(u * 5)) ** .7 * np.sin(PI * v) ** .5; la = 1 + .025 * np.sin(t * 1.7)
        ra = .66 * tam * la * np.sin(PI * (.06 + .9 * v)) ** .8 * g; z = 1.42 * tam * v + .05; x = ra * np.cos(u) - .12 * v + .03 * np.sin(t * 1.1) * v; y = ra * np.sin(u) + .04 * np.sin(t * .8) * v
        P = np.stack(np.broadcast_arrays(x, y, z + 0 * u), -1).reshape(-1, 3) + s.J['M'] + V(.1, 0, .42); T = M[1]; P = P @ T[:, :3].T + T[:, 3]
        i = np.arange(nu)[:, None]; j = np.arange(nv - 1)[None]; a = i * nv + j; b = (i + 1) % nu * nv + j; F = np.stack([a, b, b + 1, a + 1], -1).reshape(-1, 4); uv = np.stack(np.broadcast_arrays(u / 2 / PI, v), -1).reshape(-1, 2)
        return P, F, uv, T[:, :3] @ (s.J['M'] + V(.05, 0, 1.15)) + T[:, 3]
