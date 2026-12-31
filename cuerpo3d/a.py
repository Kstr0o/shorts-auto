# Plano A: la piel por fuera (bulto, dedos, pasta, gasa).
from base import *
from mathutils import Matrix
from functools import lru_cache
NX, NY = 460, 420; LX = 5.4
gx, gy = np.meshgrid(np.linspace(-1, 1, NX), np.linspace(-1, 1, NY), indexing='ij'); gx = LX * np.sign(gx) * np.abs(gx) ** 1.5; gy = np.where(gy < 0, 3.6, 5.8) * np.sign(gy) * np.abs(gy) ** 1.5
R = np.hypot(gx, gy); PF = rejilla(NX, NY); RX = .045                       # radio del agujero
inv = lambda x, l: np.sign(x) * (np.abs(x) / l) ** (1 / 1.5)
def ij(x, y): return (inv(x, LX) + 1) / 2 * (NX - 1), (inv(y, np.where(y < 0, 3.6, 5.8)) + 1) / 2 * (NY - 1)
base = lambda x, y: -x ** 2 / 34 - np.maximum(y, 0) ** 2 / 20 - np.minimum(y, 0) ** 2 / 40
DEDO = None

def pon_dedos(apr, ab=0.):
    sal = []
    for l in (-1, 1):
        inc = math.radians(38 if l < 0 else 34); hor = math.radians(14 if l < 0 else -18)
        sal.append(Matrix.Translation((l * (1.12 - .30 * apr + 1.9 * ab), -.10 + .05 * l - .5 * ab, .17 - .17 * apr + 1.9 * ab)) @ Matrix.Rotation(hor + (math.pi if l < 0 else 0), 4, 'Z') @ Matrix.Rotation(-inc, 4, 'Y') @ Matrix.Rotation(.18 * l, 4, 'X') @ Matrix.Translation((-.30, 0, .42)))
    return sal

def piel_en(alto=.34, ancho=.80, apr=0., mats=()):
    """Altura de la piel con el bulto y hundida bajo los dedos."""
    w = ancho * (1 - .22 * apr); b = (alto + .13 * apr) * np.exp(-(np.hypot(gx / (1 - .25 * apr), gy) / w) ** 2.4); h = base(gx, gy) + b
    hund = np.zeros_like(h)
    for M in mats:
        V = mueve(DEDO[0][0], M); i, j = ij(V[:, 0], V[:, 1]); ok = (i > 1) & (i < NX - 2) & (j > 1) & (j < NY - 2) & (V[:, 2] < 1.2); z = np.full(h.shape, 9.); np.minimum.at(z, (i[ok].astype(int), j[ok].astype(int)), V[ok, 2])
        from scipy.ndimage import minimum_filter; z = minimum_filter(z, 5); hund = np.maximum(hund, np.where(z < 8, h - z + .012, 0))
    if len(mats):
        s1, s2 = gaussian_filter(hund, 9), gaussian_filter(hund, 26); hund = np.maximum(hund, np.maximum(s1 * .85, s2 * .8)); h = h - hund
    cr = np.hypot(gx, gy); return h - .07 * np.exp(-(cr / RX) ** 2.) * 1. + .018 * np.exp(-((cr - .085) / .035) ** 2), hund

muestra = lambda h, x, y: map_coordinates(h, np.stack(ij(np.atleast_1d(x), np.atleast_1d(y))), order=1, mode='nearest')

def cuerda(n_fot, sale, hfun, semilla=3, r=.05, paso=.030, sub=6):
    """Hilo de pasta que sale por el agujero (dinamica de posiciones). sale(f) = cm totales salidos en el fotograma f. Devuelve lista de (puntos, s_material) por fotograma."""
    rng = np.random.default_rng(semilla); P = np.zeros((0, 3)); Q = P.copy(); out = []; fuera = 0.
    for f in range(n_fot):
        h, z0 = hfun(f)
        for k in range(sub):
            t = f + (k + 1) / sub; L = sale(t)
            while L - fuera >= paso:      # nace un punto nuevo en la boca (indice 0 = el ultimo en salir)
                j = rng.normal(0, .0025, 3) + [.0016 * math.sin(fuera * 5.), .0016 * math.cos(fuera * 3.7), 0]; P = np.concatenate([[[0, 0, z0 - .02] + j], P]); Q = np.concatenate([P[:1] - [0, 0, .004], Q]); fuera += paso
            if len(P) < 3: continue
            v = (P - Q) * .80; Q = P.copy(); P = P + np.clip(v, -.02, .02) + [0, 0, -.0011]; ex = L - fuera; ancla = np.array([[0, 0, z0 - .02 + ex], [0, 0, z0 - .02 + ex + paso]])
            for it in range(14):
                P[:2] = ancla
                for a, d0, ri in ((1, paso, 1.), (2, 2 * paso, .55), (4, 4 * paso, .16)):
                    for q in range(2 if a == 1 else 1):
                        i = np.arange(q, len(P) - a, 2 if a == 1 else 1); d = P[i + a] - P[i]; l = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; c = d * (1 - d0 / l) * .5 * ri * (1 if a == 1 else .5)
                        np.add.at(P, i, c); np.add.at(P, i + a, -c)
                if it % 3 == 0 and len(P) > 8:     # no se atraviesa a si mismo
                    d = P[:, None] - P[None]; l = np.linalg.norm(d, axis=2) + 1e-9; ii = np.arange(len(P)); m = (l < 1.75 * r) & (np.abs(ii[:, None] - ii[None]) > 4); P += (d / l[..., None] * np.where(m, (1.75 * r - l) * .25, 0)[..., None]).sum(1).clip(-.02, .02)
                suelo = muestra(h, P[:, 0], P[:, 1]) + r * .82; b = P[:, 2] < suelo; b[:3] = False; P[b, 2] = suelo[b]; Q[b, :2] = P[b, :2] + (Q[b, :2] - P[b, :2]) * .25
        out.append((P.copy(), sale(f + 1) - np.arange(len(P)) * paso))
    return out

def tubo(P, sm, r=.05, nv=22, sub=5, boca=1.):
    """Malla del hilo, con grumos pegados al material (sm)."""
    n = len(P); 
    if n < 4: return None
    t = np.linspace(0, n - 1, n * sub); i = np.clip(t.astype(int), 0, n - 2); f = (t - i)[:, None]; g = lambda k: P[np.clip(i + k, 0, n - 1)]; C = .5 * (2 * g(0) + (g(1) - g(-1)) * f + (2 * g(-1) - 5 * g(0) + 4 * g(1) - g(2)) * f ** 2 + (3 * g(0) - g(-1) - 3 * g(1) + g(2)) * f ** 3); S = sm[i] + (sm[i + 1] - sm[i]) * f[:, 0]
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.zeros_like(T); u = np.array([1., 0, 0])
    for k in range(len(T)): u = u - T[k] * (u @ T[k]); u /= np.linalg.norm(u) + 1e-9; N[k] = u
    B = np.cross(T, N); a = np.linspace(0, 2 * np.pi, nv, endpoint=False); fin = np.sqrt(np.clip((S - S[-1]) / .05, 0, 1)); 
    gr = lambda x, y, s: np.sin(x * 23 + 2 * np.sin(y * 2 + s)) * .5 + np.sin(x * 51 + 3 * y + 1.7 * s) * .3 + np.sin(x * 97 - 2 * y + s) * .2
    rr = r * (1 + .16 * gr(S[:, None], a[None], .3) + .10 * np.sin(S[:, None] * 9 + 1)) * fin[:, None]
    V = C[:, None] + rr[..., None] * (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * B[:, None]); p0 = np.stack([np.repeat(S[:, None], nv, 1), .9 * r * np.repeat(np.cos(a)[None], len(S), 0), .9 * r * np.repeat(np.sin(a)[None], len(S), 0)], -1)
    return V.reshape(-1, 3), rejilla(len(C), nv, True), dict(p0=p0.reshape(-1, 3))

def monta(tex):
    global DEDO
    hornea(tex); limpia(); DEDO = dedo(); M = dict(piel=m_piel(tex), dedo=m_piel(tex, 'piel_dedo', True), una=m_una(), pasta=m_pasta())
    mundo((.05, .07, .09), .6); luz('key', (-4, 5, 6), (0, 0, 0), 420, 3., (1, .95, .88)); luz('fill', (5, -5, 5), (0, 0, 0), 130, 4, (.98, .95, .93)); luz('rim', (3, 7, 2.5), (0, 0, 0), 260, 2, (1, .85, .75)); return M

def pinta_piel(M, h, hund=0., rojo=.5, tapon=0., mancha=1.):
    r = R; h = h + tapon * .075 * np.exp(-(r / .062) ** 4); malla('piel', np.stack([gx, gy, h], -1), PF, M['piel'], dict(p0=np.stack([gx, gy, 0 * gx], -1).reshape(-1, 3), rojo=np.clip(rojo * np.exp(-(r / 1.0) ** 2) + .25 * mancha * np.exp(-((r - .25) / .22) ** 2) * rojo, 0, 1).ravel(),
        negro=(tapon * ss(.095, .060, r)).ravel(), palido=np.clip(.45 * np.exp(-(r / .30) ** 2) + 1.4 * np.clip(hund, 0, .3), 0, .8).ravel()))

def pinta_dedos(M, mats):
    for i, m in enumerate(mats):
        for k, (V, F, A) in zip(('dedo', 'una'), DEDO): malla(f'{k}{i}', mueve(V, m), F, M[k], A)
