# Esculpe los dos animales con formas suaves y los guarda con su esqueleto. Uso: python gen/bicho.py .015,.045
import numpy as np, numba as nb, time, sys, os
from skimage.measure import marching_cubes
from scipy.sparse import coo_matrix
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'datos')

# ---- piezas: tipo 0 cono redondo (a, b, ra, rb), tipo 1 elipsoide (centro, radios, giro en y y en x). op 1 suma, -1 resta
def esq(raro=False):
    J = dict(H=(-1.2, 0, 2.75), M=(0, 0, 2.86), C=(1.15, 0, 2.85), N1=(1.85, 0, 3.3), N2=(2.42, 0, 3.95), N3=(2.78, 0, 4.66), X=(3.6, 0, 4.42), T1=(-1.75, 0, 2.62), T2=(-2.15, 0, 2.1), T3=(-2.32, 0, 1.5))
    if raro: J.update(H=(-1.2, 0, 2.35), M=(0, 0, 2.75), C=(1.15, 0, 2.95), N1=(1.8, 0, 3.02), N2=(2.4, 0, 3.0), N3=(2.95, 0, 2.86), X=(3.75, 0, 2.5), T1=(-1.75, 0, 2.15), T2=(-2.2, 0, 1.6), T3=(-2.5, 0, 1.0))
    for s, k in ((1, 'I'), (-1, 'D')):
        dz = .15 if raro else 0.
        J.update({'F1' + k: (1.12, .34 * s, 2.55 + dz), 'F2' + k: (.93, .43 * s, 1.95 + dz * .5), 'F3' + k: (1.12, .43 * s, 1.03), 'F4' + k: (1.08, .43 * s, .2), 'F5' + k: (1.34, .43 * s, .07)})
        dz = -.3 if raro else 0.
        J.update({'P1' + k: (-1.12, .32 * s, 2.55 + dz), 'P2' + k: (-.8, .43 * s, 1.86 + dz * .7), 'P3' + k: (-1.38, .4 * s, 1.08), 'P4' + k: (-1.24, .4 * s, .2), 'P5' + k: (-.98, .4 * s, .07)})
    B = [('H', 'M'), ('M', 'C'), ('C', 'N1'), ('N1', 'N2'), ('N2', 'N3'), ('N3', 'X'), ('H', 'T1'), ('T1', 'T2'), ('T2', 'T3')]
    for k in 'ID': B += [('F%d%s' % (i, k), 'F%d%s' % (i + 1, k)) for i in range(1, 5)] + [('P%d%s' % (i, k), 'P%d%s' % (i + 1, k)) for i in range(1, 5)]
    return {k: np.array(v, float) for k, v in J.items()}, B


def piezas(J, raro):
    P = []
    def c(a, b, ra, rb, k=.12, op=1): P.append([0, *a, *b, ra, rb, 0, k, op])
    def e(o, r, gy=0., gx=0., k=.12, op=1, gz=0.): P.append([1, *o, *r, gy, gx, gz, k, op])
    j = J.__getitem__; g = 1.12 if raro else 1.
    H, M, C = j('H'), j('M'), j('C')
    # tronco: caja del pecho, vientre recogido, grupa y lomo
    e(C + [-.15, 0, -.18], (.86 * g, .5 * g, .7 * g), .12); e(M + [.1, 0, -.22], (1.05, .47 * g, .57 * g), .05, k=.2); e(H + [.12, 0, -.12], (.72, .43, .56), -.1, k=.2)
    c(H + [0, 0, .24], C + [.1, 0, .3], .24, .3, .2); e(C + [.42, 0, -.42], (.38, .33, .42), .5, k=.16)
    # cuello: ancho en la base, con traquea y musculo a los lados
    N1, N2, N3, X = j('N1'), j('N2'), j('N3'), j('X')
    c(C + [.25, 0, -.02], N1, .44 * g, .31 * g, .2); c(N1, N2, .3 * g, .2 * g, .1); c(N2, N3, .2 * g, .17 * g, .08); c(C + [.45, 0, -.35], N2 + [.1, 0, -.12], .22, .1, .12)
    for s in (1, -1): c(C + [.3, .2 * s, .1], N3 + [-.08, .07 * s, -.1], .15, .07, .08)
    # cabeza
    h = X - N3; L = np.linalg.norm(h); h /= L; ang = -np.arctan2(h[2], h[0]); u = np.array([-h[2], 0, h[0]]); q = lambda a, y, b: N3 + h * a * L + u * b + np.array([0, y, 0])
    e(q(.2, 0, .06), (.33, .185, .225), ang, k=.1); c(q(.2, 0, .02), q(.92, 0, -.02), .185, .115, .1); e(q(.99, 0, .0), (.11, .135, .1), ang, k=.06)
    c(q(.02, 0, -.16), q(.8, 0, -.13), .13, .07, .06); e(q(.93, 0, -.115), (.09, .085, .045), ang, k=.03)
    for s in (1, -1):
        c(q(.1, .13 * s, .17), q(.5, .115 * s, .13), .055, .035, .07)                                       # ceja
        c(q(.25, .15 * s, -.1), q(.72, .085 * s, -.05), .06, .03, .08)                                       # pomulo
        r = .128 if not raro else .06
        e(q(.31, .14 * s, .065), (r * 1.08, r * .95, r * .95), ang, k=.035)                                  # bulto del ojo
        e(q(.315, .25 * s, .06), (.105 if not raro else .035, .11, .068 if not raro else .014), ang + .12, k=.014, op=-1)   # abertura
        e(q(1.06, .066 * s, .04), (.05, .04, .02), ang + .6, k=.02, op=-1)                                   # nariz
        c(q(.62, .15 * s, -.095), q(.8, .125 * s, -.092), .014, .012, .02, -1); c(q(.8, .125 * s, -.092), q(1.02, .085 * s, -.07), .012, .012, .02, -1)   # boca
        c(q(.2, .19 * s, -.02), q(.55, .13 * s, .0), .02, .012, .05)                                         # tendon de la mejilla
        if not raro:
            e(q(-.3, .3 * s, .2), (.27, .04, .105), ang + .05, k=.05, gz=-.55 * s); e(q(-.27, .345 * s, .2), (.2, .036, .062), ang + .05, k=.02, op=-1, gz=-.55 * s)   # oreja, hueca por fuera
        else:
            for t in range(4): c(q(.02 - .1 * t, .1 * s, .14), q(-.18 - .14 * t, (.2 + .05 * t) * s, .26 - .05 * t), .045, .012, .04)
    # huesos y tendones que se marcan bajo la piel
    for t in range(9): x = -1.05 + .27 * t; e([x, 0, np.interp(x, [H[0], M[0], C[0]], [H[2], M[2], C[2]]) + (.475 if not raro else .45) + .05 * np.sin(1.3 * x + .4)], (.07, .05, .06), k=.07)
    for s in (1, -1):
        e(H + [.05, .3 * s, .3], (.16, .09, .09), .3, k=.09); c(C + [-.12, .37 * s, .25], C + [.05, .43 * s, -.3], .05, .06, .1); c(N1 + [-.1, .12 * s, .2], N3 + [-.12, .06 * s, .02], .07, .04, .06)
        for t in range(7): a = t / 6; w = .375 * s * g * ((.83, .92, .97)[t] if t < 3 else 1); c(M + [-.45 + 1.15 * a, w, .1], M + [-.75 + 1.15 * a, w, -.4 - .08 * a], .03, .02, .09)
    # cola
    c(H + [-.3, 0, .05], j('T1'), .24, .11, .16); c(j('T1'), j('T2'), .11, .06, .05); c(j('T2'), j('T3'), .06, .03, .04); e(j('T3') + [-.02, 0, -.08], (.06, .055, .17), k=.05)
    # patas: hombro y muslo con musculo, rodilla marcada, cana fina, pie ancho de tres dedos
    for k, s in (('I', 1), ('D', -1)):
        f1, f2, f3, f4, f5 = (j('F%d%s' % (i, k)) for i in range(1, 6)); o = np.array([0, s, 0])
        e(f1 + [-.02, .06 * s, .02], (.33 * g, .17 * g, .52), -.2, k=.13); c(f1 + [0, .03 * s, -.1], f2, .24 * g, .145 * g, .12); c(f2, f3 + [0, 0, .12], .15 * g, .085, .06)
        e(f3 + [.015, 0, .01], (.115, .105, .15), k=.05); c(f3, f4, .082, .068, .05); e(f4 + [0, 0, .02], (.1, .095, .1), k=.05)
        p1, p2, p3, p4, p5 = (j('P%d%s' % (i, k)) for i in range(1, 6))
        e(p1 + [.08, .05 * s, -.12], (.42 * g, .19, .58), .3, k=.15); c(p1 + [.05, .02 * s, -.2], p2, .28, .16, .14); c(p2, p3, .165, .085, .07); c(p2 + [-.12, 0, .05], p3 + [-.08, 0, .1], .09, .045, .07)
        e(p3 + [-.03, 0, .02], (.12, .09, .14), .4, k=.05); c(p3, p4, .085, .068, .05); e(p4 + [0, 0, .02], (.1, .092, .1), k=.05)
        for a, b in ((f4, f5), (p4, p5)):
            e(a + [.06, 0, -.09], (.17, .15, .1), k=.06)
            for y in (-.095, 0, .095): c(a + [.08, y * .8, -.06], b + [.02 - abs(y) * .5, y * 1.5, -.005], .075, .055, .035)
    return np.array(P, float)


@nb.njit(parallel=True, fastmath=True)
def campo(P, xs, ys, zs, det):
    nx, ny, nz = len(xs), len(ys), len(zs); o = np.empty((nx, ny, nz), np.float32); m = len(P)
    for i in nb.prange(nx):
        for jj in range(ny):
            for kk in range(nz):
                x, y, z = xs[i], ys[jj], zs[kk]; d = 9.
                for n in range(m):
                    p = P[n]
                    if p[0] == 0:
                        ax, ay, az = p[1], p[2], p[3]; bx, by, bz = p[4] - ax, p[5] - ay, p[6] - az; qx, qy, qz = x - ax, y - ay, z - az
                        l2 = bx * bx + by * by + bz * bz; h = (qx * bx + qy * by + qz * bz) / l2; h = min(1., max(0., h)); hh = h
                        dx, dy, dz = qx - bx * h, qy - by * h, qz - bz * h; e = np.sqrt(dx * dx + dy * dy + dz * dz) - (p[7] + (p[8] - p[7]) * hh)
                    else:
                        qx, qy, qz = x - p[1], y - p[2], z - p[3]
                        c, s = np.cos(p[9]), np.sin(p[9]); qx, qy = qx * c + qy * s, -qx * s + qy * c
                        c, s = np.cos(p[7]), np.sin(p[7]); qx, qz = qx * c - qz * s, qx * s + qz * c
                        k0 = np.sqrt((qx / p[4]) ** 2 + (qy / p[5]) ** 2 + (qz / p[6]) ** 2); k1 = np.sqrt((qx / p[4] ** 2) ** 2 + (qy / p[5] ** 2) ** 2 + (qz / p[6] ** 2) ** 2) + 1e-9; e = k0 * (k0 - 1) / k1
                    k = p[10]
                    if p[11] > 0: h = max(k - abs(d - e), 0.) / k; d = min(d, e) - h * h * k * .25
                    else: e = -e; h = max(k - abs(d - e), 0.) / k; d = max(d, e) + h * h * k * .25
                o[i, jj, kk] = d
    return o


def suaviza(v, f, n=2, k=.5):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); N = len(v)
    A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (N, N)).tocsr(); A.data[:] = 1; g = np.asarray(A.sum(1)).ravel()
    for _ in range(n): v = v * (1 - k) + (A @ v) / g[:, None] * k
    return v


def pesos(v, J, B, f):
    W = np.zeros((len(v), len(B)))
    for n, (a, b) in enumerate(B):
        p, q = J[a], J[b]; d = q - p; h = np.clip(((v - p) @ d) / (d @ d), 0, 1); r = np.linalg.norm(v - p - h[:, None] * d, axis=1)
        ra = dict(H=.5, M=.55, C=.5, N1=.3, N2=.2, N3=.2, T1=.15, T2=.1).get(a, .2 if a[1:2] == '1' else .1)
        w = 1 / np.maximum(r - ra * .75, .02) ** 3
        if a[-1] in 'ID': s = 1 if a[-1] == 'I' else -1; w *= 1 / (1 + np.exp(-(v[:, 1] * s - .1) * 26)); w *= (.25 if a[1] == '1' else 1.); w = np.where((a[1] == '1') & (v[:, 2] > p[2] + .1), w * np.exp(-(v[:, 2] - p[2] - .1) * 6), w)
        W[:, n] = w
    c = v[:, 2] < 1.9                                                      # bajo el vientre solo mandan las patas
    if c.any(): t = np.array([a[0] in 'FP' for a, _ in B]); cola = v[:, 0] < -1.62; W[np.ix_(c & ~cola & (v[:, 0] < 1.9), ~t)] *= .02; W[np.ix_(cola & (v[:, 2] > .4), t)] = 0
    W /= W.sum(1, keepdims=True); W = suaviza(W, f, 6, .5); s = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, s, 1); return s.astype(np.uint8), (w / w.sum(1, keepdims=True)).astype(np.float32)


def hace(nombre, raro, voxs):
    J, B = esq(raro); P = piezas(J, raro); o = {}
    for l, h in enumerate(voxs):
        t = time.time(); zt = 5.35 if not raro else 4.; xs, ys, zs = np.arange(-2.95, 4.05, h), np.arange(-1.0, 1.0 + h, h), np.arange(-.06, zt, h)
        F = campo(P, xs, ys, zs, 0); F = np.maximum(F, (-zs + .0)[None, None, :].astype(np.float32))
        v, f, _, _ = marching_cubes(F, 0., spacing=(h, h, h)); v += [xs[0], ys[0], zs[0]]; f = f[:, ::-1]
        # solo la pieza grande
        n = len(v); e = coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (n, n)); from scipy.sparse.csgraph import connected_components as cc
        _, lab = cc(e, directed=False); g = np.bincount(lab).argmax(); ok = lab == g; m = np.cumsum(ok) - 1; f = m[f[ok[f[:, 0]]]]; v = v[ok]; v = suaviza(v, f, 1, .4)
        s, w = pesos(v, J, B, f); o['v%d' % l], o['f%d' % l], o['s%d' % l], o['w%d' % l] = np.round(v, 4).astype(np.float32), f.astype(np.int32), s, np.round(w * 255).astype(np.uint8); print(nombre, l, len(v), 'vert', round(time.time() - t, 1), 's', flush=True)
    o['j'] = np.array(list(J.values())); o['jn'] = np.array(list(J)); o['b'] = np.array(B); np.savez_compressed(os.path.join(D, nombre + '.npz'), **o)


if __name__ == '__main__':
    r = [float(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else [.018, .035, .06]
    hace('solero', False, r); hace('farol', True, r)
