# Plano B: la piel cortada por la mitad (y=0) con el quiste dentro. Todo nace en coordenadas sin deformar y pasa por Bloque.phi.
from base import *
import a as sup
ZC = -1.18; ANX, FON = 4.9, -4.75; TH = .085; AB = math.radians(118); SB, CB = math.sin(AB), math.cos(AB)      # AB: angulo (desde arriba) por donde revienta

class Bloque:
    """rc = radio del saco; ch = medio ancho del agujero; apr = cuanto aprietan los dedos; est = estrecha el saco a los lados; pre = bulto por donde va a reventar; rot = rotura 0-1"""
    def __init__(s, rc=.95, ch=.036, apr=0., est=0., rot=0., pre=0.): s.rc, s.ch, s.apr, s.est, s.rot, s.pre = rc, ch, apr, est, rot, pre
    def canal(s, z0): u = np.clip(z0 / ZC, 0, 1); return s.ch * (1 + 1.1 * np.exp(-(u / .10) ** 2) + 1.6 * ss(.45, 1., u))
    def aprieta(s, x, y, z):
        """Hunde la piel bajo los dos dedos y empuja hacia el centro; se apaga con la profundidad."""
        if s.apr or s.est:
            pr = np.exp(-np.maximum(-z, 0) / 1.5); dz = dx = 0.
            for l in (-1, 1):
                g = np.exp(-(np.abs(x - l * 1.10) / .62) ** 2.6 - ((y - .30) / .80) ** 2); dz = dz - .42 * s.apr * g * pr; dx = dx - l * .34 * s.apr * np.exp(-((x - l * 1.0) / .75) ** 2 - ((z - ZC * .8) / 1.1) ** 2 - (y / 1.6) ** 2)
            cen = np.exp(-(x / .8) ** 2 - ((z - ZC) / 1.0) ** 2 - (y / 1.) ** 2); x = x + dx; z = z + dz + .05 * s.apr * np.exp(-(x / .45) ** 2) * pr
            z = z - s.est * .22 * np.exp(-(x / 1.) ** 2) * ss(-.2, -2.4, z) * np.exp(-((z + 2.1) / 1.) ** 2); x = x * (1 - .16 * s.est * np.exp(-((z - ZC) / .8) ** 2) * np.exp(-(x / 1.4) ** 4))
        if s.pre: g = s.pre * np.exp(-((x - s.rc * SB) ** 2 + (z - ZC - s.rc * CB) ** 2 + y ** 2) / .42 ** 2); x = x + g * SB; z = z + g * CB
        return x, y, z
    def phi(s, x0, y0, z0, lado=None):
        """Tejido: el quiste nace de un punto y al crecer lo aparta todo."""
        rho = np.hypot(x0, y0); r0 = np.hypot(rho, z0 - ZC); r = (r0 ** 3 + (s.rc + 0.) ** 3) ** (1 / 3); k = r / np.maximum(r0, 1e-6); k = 1 + (k - 1) * np.exp(-(r0 / 3.4) ** 4); rr = rho * k; z = ZC + (z0 - ZC) * k
        c = s.canal(z0) * ss(ZC + .02, ZC + .4, z0); r2 = np.sqrt(rr ** 2 + (c * np.exp(-(rho / .5) ** 2)) ** 2); sg = np.where(rho > 1e-9, r2 / np.maximum(rho, 1e-9), 0)
        x = np.where(rho > 1e-9, x0 * sg, 0 if lado is None else lado * r2); y = y0 * sg; return s.aprieta(x, y, z - (np.maximum(rho - 1.6, 0) ** 2) * .012 + .17 * (s.rc / .95) ** 2 * np.exp(-(rho / 1.05) ** 2.6) * ss(-.55, 0, z0))
    def perfil(s, n=420):
        """Linea de la cara de fuera de la epidermis: superficie, agujero y saco (ro, z, cuanto de saco)."""
        zt = s.phi(np.array([0.]), np.array([0.]), np.array([0.]), 1)[2][0] if not s.apr else s.phi0(0.)
        ro = 5.3 * np.linspace(1, 0, n) ** 1.8; Z = np.zeros(n); X, _, Zs = s.sin_dedos().phi(ro, 0 * ro, Z, 1); sup_ = np.stack([X, Zs], -1); a0 = math.asin(min(.9, 1.15 * s.ch * 2 / max(s.rc, .06))); t = np.linspace(a0, np.pi, n); sac = np.stack([s.rc * np.sin(t), ZC + s.rc * np.cos(t)], -1)
        z1, z2 = Zs[-1], sac[0, 1]; m = 120; zc = np.linspace(z1, z2, m + 2)[1:-1]; u = (zc - z1) / (z2 - z1); can = np.stack([s.ch * (1 + 1.1 * np.exp(-(u / .10) ** 2) + 1.0 * ss(.6, 1., u)), zc], -1); P = np.concatenate([sup_, can, sac])
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); den = np.where(d < d[n - 60], 1., 4.); w = np.concatenate([[0], np.cumsum(np.diff(d) * den[1:])]); q = np.linspace(0, w[-1], 900); P = np.stack([np.interp(q, w, P[:, 0]), np.interp(q, w, P[:, 1])], -1); dd = np.interp(q, w, d)
        for k in range(2): P2 = gaussian_filter(P, (5, 0), mode='nearest'); P2[0], P2[-1] = P[0], P[-1]; P = P2
        P[-1, 0] = 0; return P, np.interp(dd, [d[n], d[n + m]], [0, 1])
    def sin_dedos(s): return Bloque(s.rc, s.ch)
    def phi0(s, x): return s.sin_dedos().phi(np.array([x]), np.array([0.]), np.array([0.]), 1)[2][0]

def pinta(M, B, relleno=1., luz=0., rojo=0., tapon=1., negro_tex=0., frente=0., capas_r=None):
    P, en = B.perfil(); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([T[:, 1], -T[:, 0]], -1)      # hacia el tejido
    if N[5, 1] > 0: N = -N
    # 1) cara de fuera, girada media vuelta (y >= 0): piel de arriba y dentro del saco
    m = 140; a = np.linspace(0, np.pi, m); X = P[:, :1] * np.cos(a); Y = P[:, :1] * np.sin(a); Z = np.repeat(P[:, 1:], m, 1); k = int(np.argmax(en > 0)); sd = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); x, y, z = B.aprieta(X, Y, Z)
    rr = np.hypot(X, Y); neg = tapon * np.where(en[:, None] < .22, ss(.10, .055, rr), 0) * (Z > ZC + .3)
    malla('arriba', np.stack([x, y, z], -1)[:k + 14], rejilla(k + 14, m), M['piel'], dict(p0=np.stack([X, Y - 2., 0 * X], -1)[:k + 14].reshape(-1, 3), rojo=(np.clip(.60 * np.exp(-(rr / 1.) ** 2) + rojo * np.exp(-(rr / 1.6) ** 2), 0, 1))[:k + 14].ravel(), negro=neg[:k + 14].ravel(), palido=(.4 * np.exp(-(rr / .3) ** 2))[:k + 14].ravel()))
    i0 = max(k - 2, 0); nx = np.stack([X, Y, Z], -1); malla('dentro', np.stack([x, y, z], -1)[i0:], rejilla(n - i0, m), M['saco'], dict(p0=nx[i0:].reshape(-1, 3), luz=np.full((n - i0) * m, luz)))
    # 2) borde cortado de la epidermis: una sola tira, de la superficie al saco
    nh = 12; H = np.linspace(-.06, 1, nh); res = []
    for l in (-1, 1):
        g = TH * (1 + .22 * np.sin(sd * 9) * (en < .01) * ss(0, 1, sd)); Q = P[:, None] + N[:, None] * (H[None, :, None] * g[:, None, None]); yy = -.012 - .030 * np.sin(np.clip(H, 0, 1) * np.pi)[None] ** .6 * np.ones((n, 1)); x, y, z = B.aprieta(l * Q[..., 0], yy * 0, Q[..., 1]); V = np.stack([x, yy, z], -1)
        A_ = [np.stack([sd[:, None] * np.ones(nh) * l, H * g[:, None], 0 * Q[..., 0]], -1), np.tile(np.clip(H, 0, 1), (n, 1)), np.repeat((luz * ss(0, .2, en))[:, None], nh, 1)]; tr = [slice(0, n)]
        if B.rot > 0 and l > 0: V, kb = rompe(V, P, en, B); tr = [slice(0, kb), slice(kb, n)]
        for j in range(2):
            nom = f'pared{l}_{j}'
            if j < len(tr): q = tr[j]; malla(nom, V[q], rejilla(q.stop - q.start, nh), M['pared'], dict(p0=A_[0][q].reshape(-1, 3), h=A_[1][q].ravel(), luz=A_[2][q].ravel()))
            elif nom in D.objects: D.objects.remove(D.objects[nom])
    # 3) tejido cortado
    f1, f2 = 420, 230; ph = np.linspace(np.pi / 2, 2.5 * np.pi, f1); c, s_ = np.cos(ph), np.sin(ph); c[0] = c[-1] = 0; Rb = np.minimum(np.where(np.abs(c) > 1e-6, ANX / np.maximum(np.abs(c), 1e-6), 99), np.where(s_ > 0, -ZC / np.maximum(s_, 1e-6), (ZC - FON) / np.maximum(-s_, 1e-6))); q = np.linspace(.0008, 1, f2) ** 1.5; r0 = q[None] * Rb[:, None]
    x0 = r0 * c[:, None]; z0 = ZC + r0 * s_[:, None]; ld = np.where(ph < 1.5 * np.pi, -1., 1.)[:, None]; x, y, z = B.phi(x0, 0 * x0, z0, ld); d = np.hypot(x0 - .55, z0 + 1.9); inf = np.clip(rojo * 1.5 * np.exp(-(d / (.5 + 1.5 * rojo)) ** 2), 0, 1)
    malla('tejido', np.stack([x, 0 * x + .004, z], -1), rejilla(f1, f2), M['corte'], dict(p0=np.stack([x0, z0, 0 * x0], -1).reshape(-1, 3), rojo=inf.ravel()))
    # 4) relleno cortado
    if relleno > .02:
        t1, t2 = 260, 120; R = B.rc * relleno ** (1 / 3) * .985; t = np.linspace(0, 2 * np.pi, t1, endpoint=False); u = np.linspace(0, 1, t2)[None]; r = R * u; on = 1 + (1 - relleno) * .10 * (np.sin(3 * t + 1) + .6 * np.sin(7 * t))[:, None] * u; baja = (B.rc - R) * .9
        X = r * on * np.sin(t)[:, None]; Z = ZC - baja + r * on * np.cos(t)[:, None]; bul = -.012 - .16 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) * (.5 + .5 * relleno) - .012 * np.sin(r * 41 + 2 * np.sin(3 * t)[:, None]); x, y, z = B.aprieta(X, 0 * X, Z); V = np.stack([x, bul * np.ones_like(X), z], -1)
        malla('capas', V, rejilla(t1, t2)[:, ::-1] if 0 else np.concatenate([rejilla(t1, t2), np.stack([np.arange(t2 - 1) + (t1 - 1) * t2, np.arange(t2 - 1), np.arange(1, t2), np.arange(1, t2) + (t1 - 1) * t2], -1)]), M['capas'], dict(p0=np.stack([X, Z, 0 * X], -1).reshape(-1, 3), r=(r * np.ones_like(X)).ravel()))
        # trozo de detras, para que el relleno tenga cuerpo si no llega a la pared
        a = np.linspace(0, np.pi, 40); X2 = (R * np.sin(np.linspace(0, np.pi, 80)))[:, None] * np.cos(a); Y2 = (R * np.sin(np.linspace(0, np.pi, 80)))[:, None] * np.sin(a); Z2 = (ZC - baja + R * np.cos(np.linspace(0, np.pi, 80)))[:, None] * np.ones(40); x, y, z = B.aprieta(X2, Y2, Z2); malla('masa', np.stack([x, y, z], -1), rejilla(80, 40), M['pasta'], dict(p0=np.stack([X2, Y2, Z2], -1).reshape(-1, 3)))
    else:
        for k_ in ('capas', 'masa'):
            if k_ in D.objects: D.objects.remove(D.objects[k_])
    # 5) pasta dentro del agujero, con el tapon negro arriba
    pc = P[(en > .001) & (en < .999)]; 
    if len(pc) > 4 and relleno > .02:
        X = pc[:, :1] * .96 * np.linspace(-1, 1, 14); Z = np.repeat(pc[:, 1:], 14, 1); x, y, z = B.aprieta(X, 0 * X, Z); prof = (pc[0, 1] - pc[:, 1])[:, None] * np.ones(14)
        malla('tapon', np.stack([x, -.012 - .04 * np.sqrt(np.clip(1 - np.linspace(-1, 1, 14) ** 2, 0, 1)) * np.ones_like(X), z], -1), rejilla(len(pc), 14), M['tapon'], dict(p0=np.stack([X, Z + negro_tex, 0 * X], -1).reshape(-1, 3), negro=(tapon * ss(.30, .10, prof)).ravel()))
    tapa(M, B, tapon)

def tapa(M, B, tapon):
    """El punto negro visto desde arriba."""
    if tapon < .02:
        if 'tapa' in D.objects: D.objects.remove(D.objects['tapa'])
        return
    zt = B.phi0(0.); R_, A_ = np.meshgrid(np.linspace(0, 1, 14), np.linspace(0, 2 * np.pi, 48, endpoint=False), indexing='ij'); r = R_ * .088; X, Y = r * np.cos(A_), r * np.sin(A_) + .004; Y = np.where(D.objects.get('frente') is None, np.maximum(Y, -.008), Y); x, y, z = B.aprieta(X, Y, zt - .115 + .115 * np.sqrt(1 - .98 * R_ ** 2)); malla('tapa', np.stack([x, y, z], -1), rejilla(14, 48, True), M['tapon'], dict(p0=np.stack([X, Y, 0 * X], -1).reshape(-1, 3), negro=np.full(14 * 48, tapon)))

def rompe(V, P, en, B):
    """Abre la pared: los dos labios se separan y se doblan hacia fuera."""
    d = np.arctan2(P[:, 0], P[:, 1] - ZC) - AB; sac = en > .999; hueco = .30 * B.rot; kb = int(np.argmax(sac & (d > 0))); g = np.arange(len(P)); c = np.maximum(np.abs(d), hueco)
    j = np.where(d < 0, np.interp(-c, d[sac], g[sac]), np.interp(c, d[sac], g[sac])); j = np.where(sac, j, g); i = np.clip(j.astype(int), 0, len(P) - 2); f = (j - i)[:, None, None]; W = V[i] * (1 - f) + V[i + 1] * f
    fl = (.20 * B.rot * np.exp(-(np.abs(d) - hueco).clip(0) / .16) * sac)[:, None]; W[..., 0] += fl * SB; W[..., 2] += fl * CB; W[..., 1] -= .10 * fl; return W, kb

def derrame(M, B, t, semilla=3):
    """Lo que sale del saco roto: una masa con lobulos que se mete en el tejido, y trozos sueltos."""
    if t <= 0: return
    n1, n2 = 150, 60; a = np.linspace(0, 2 * np.pi, n1, endpoint=False)[:, None]; u = np.linspace(0, 1, n2)[None]; bx, bz = (B.rc + .10) * SB, ZC + (B.rc + .10) * CB; R = .62 * t ** .6; al = np.cos(a - math.atan2(CB, SB))
    ruido = .16 * np.sin(2 * a + .7) + .10 * np.sin(3 * a + 2.1) + .07 * np.sin(5 * a + 4.) + .045 * np.sin(9 * a + 1.3) + .025 * np.sin(17 * a); k0 = .36 * R; lob = R * (.80 + .22 * al + ruido) * u; ax, az = np.cos(a), np.sin(a)
    X = bx + SB * k0 + lob * ax; Z = bz + CB * k0 + lob * az; bul = np.sqrt(np.clip(1 - u ** 2, 0, 1)); Y = -.03 - (.22 * bul + .05 * bul * np.sin(6 * X + 1) * np.sin(7 * Z)) * t ** .5 - .016 * u * np.sin(31 * u * R + 4 * np.sin(2 * a) + 2 * np.sin(5 * a))
    malla('derrame', np.stack([X, Y * np.ones_like(X), Z], -1), np.concatenate([rejilla(n1, n2), np.stack([np.arange(n2 - 1) + (n1 - 1) * n2, np.arange(n2 - 1), np.arange(1, n2), np.arange(1, n2) + (n1 - 1) * n2], -1)]), M['pasta'], dict(p0=np.stack([X - SB * k0, Z - CB * k0, 0 * X], -1).reshape(-1, 3)))
    import c as cel; g = np.random.default_rng(semilla); n = 90; an = math.atan2(CB, SB) + g.normal(0, .62, n); v = g.uniform(.5, 1.5, n); dist = R * .5 + v * t ** .7 * 1.0; C = np.stack([bx + dist * np.cos(an), -.06 - .10 * g.uniform(0, 1, n), bz + dist * np.sin(an)], -1)
    cel.escamas_sueltas(M, C, cel.Rot.from_rotvec(g.normal(0, 1, (n, 3)) + g.normal(0, 1.2, (n, 3)) * t), g.uniform(.035, .10, n) * ss(0, .15, t), 'trozos', 'miga')

def piel_frente(M, B, ido):
    """La mitad de delante: se aparta para dejar ver el corte."""
    if ido >= .999:
        if 'frente' in D.objects: D.objects.remove(D.objects['frente'])
        return
    P, en = B.perfil(); k = int(np.argmax(en > 0)) + 14; m = 140; a = np.linspace(np.pi, 2 * np.pi, m); X = P[:k, :1] * np.cos(a); Y = P[:k, :1] * np.sin(a); Z = np.repeat(P[:k, 1:], m, 1); rr = np.hypot(X, Y)
    malla('frente', np.stack([X, Y - 7.5 * ido, Z - 2.6 * ido], -1), rejilla(k, m), M['piel'], dict(p0=np.stack([X, Y - 2., 0 * X], -1).reshape(-1, 3), rojo=(.60 * np.exp(-(rr / 1.) ** 2)).ravel(), negro=np.where(en[:k, None] < .22, ss(.10, .055, rr), 0).ravel(), palido=(.4 * np.exp(-(rr / .3) ** 2)).ravel()))

def suelo(B):
    """Altura de la piel en la rejilla del plano A, para que la pasta caiga encima."""
    P, en = B.perfil(); k = int(np.argmax(en > 0)); ro = P[:k, 0][::-1]; z = np.interp(sup.R, ro, P[:k, 1][::-1]); return B.aprieta(sup.gx, sup.gy, z)[2]

def m_miga(): return m_liso('miga', (.92, .76, .48), .5, 0., .1)

def m_tapon():
    s = Nodos('tapon'); p = s.attr('p0').outputs[1]; a = s.ruido(p, 16., 5., .65); c = s.mezcla(s.rango(a, .32, .70), (.88, .60, .34), (.99, .83, .60)); c = s.mezcla(s.attr('negro').outputs[2], c, (.022, .013, .008))
    return s.fin(Base_Color=c, Roughness=.4, Subsurface_Weight=.4, Subsurface_Radius=(.05, .035, .018), Subsurface_Scale=1., Coat_Weight=.2, Normal=s.relieve(a, .8, .03))

def vasos(M, B, rojo=0.):
    """Venas y arterias que asoman en el corte, y unos pelos con su raiz."""
    rng = np.random.default_rng(5); k = 0
    for mat, pts, r in (('arteria', [(-4.8, -2.55), (-3.4, -2.35), (-2.2, -2.7), (-1.2, -3.1), (.2, -3.25), (1.6, -2.95), (2.9, -2.6), (4.8, -2.75)], .055), ('vena', [(-4.8, -2.85), (-3.2, -2.75), (-1.9, -3.1), (-.5, -3.6), (1.2, -3.5), (2.6, -3.0), (4.8, -3.15)], .075), ('arteria', [(-2.2, -2.7), (-2.45, -2.0), (-2.2, -1.4), (-2.5, -.8), (-2.3, -.35)], .030), ('arteria', [(2.9, -2.6), (2.5, -1.9), (2.75, -1.2), (2.45, -.7), (2.6, -.3)], .030), ('vena', [(2.6, -3.0), (3.3, -2.1), (3.1, -1.4), (3.5, -.8), (3.4, -.35)], .036), ('vena', [(-3.2, -2.75), (-3.6, -1.9), (-3.35, -1.1), (-3.7, -.4)], .036)):
        p = np.array(pts); t = np.linspace(0, len(p) - 1, 26 * len(p)); from_ = np.arange(len(p)); from scipy.interpolate import CubicSpline
        c = CubicSpline(from_, p)(t); c[:, 1] += .02 * np.sin(t * 9); x, y, z = B.phi(c[:, 0], 0 * t, c[:, 1], 1); C = np.stack([x, 0 * x + .012, z], -1); Tn = np.gradient(C, axis=0); Tn /= np.linalg.norm(Tn, axis=1, keepdims=True); Nn = np.stack([-Tn[:, 2], 0 * x, Tn[:, 0]], -1); a = np.linspace(0, 2 * np.pi, 12, endpoint=False); rr = r * (1 + .10 * np.sin(t * 5 + k)) * (1 + .5 * rojo)
        malla(f'vaso{k}', C[:, None] + rr[:, None, None] * (np.cos(a)[None, :, None] * Nn[:, None] + np.sin(a)[None, :, None] * np.array([0, 1, 0])), rejilla(len(t), 12, True), M[mat]); k += 1
    for j, (x0, inc, lar) in enumerate(((-3.0, .34, 1.7), (-1.75, .30, 1.2), (1.95, -.36, 1.5), (3.05, -.28, 1.3), (4.1, -.3, 1.6))):
        t = np.linspace(-1.05, lar, 70); xx = x0 + inc * t + .10 * inc * np.maximum(t, 0) ** 2; zz = np.minimum(t, 0); x, y, z = B.phi(xx, 0 * t, zz, 1); z = z + np.maximum(t, 0) - .10 * np.maximum(t, 0) ** 2; C = np.stack([x, 0 * x - .015, z], -1); a = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        for nom, rad, mat in (('pelo', .017 * (1 - .75 * ss(0, lar, t)), 'pelo'), ('raiz', np.where(t < -.02, .050 + .055 * np.exp(-((t + .98) / .10) ** 2), 1e-4), 'raiz')): malla(f'{nom}{j}', C[:, None] + [0, .035 if nom == 'raiz' else 0, 0] + rad[:, None, None] * np.stack([np.cos(a), np.sin(a), 0 * a], -1)[None], rejilla(70, 10, True), M[mat])

def monta(tex):
    hornea(tex); limpia(); sup.DEDO = dedo(); M = dict(piel=m_piel(tex), dedo=m_piel(tex, 'piel_dedo', True), una=m_una(), pasta=m_pasta(), corte=m_corte(tex), pared=m_pared(), saco=m_saco(), capas=m_capas(), tapon=m_tapon(), miga=m_miga(), arteria=m_liso('arteria', (.62, .03, .03)), vena=m_liso('vena', (.16, .05, .22)), pelo=m_liso('pelo', (.03, .016, .01), .35, 0.), raiz=m_liso('raiz', (.80, .42, .34)))
    mundo((.04, .06, .08), .55); luz('key', (-4.5, -4.5, 5.), (0, 0, -1.2), 420, 3., (1, .95, .88)); luz('fill', (5.5, -5, .5), (0, 0, -1.5), 150, 4, (1, .93, .86)); luz('rim', (2.5, 6, 4), (0, 0, 0), 420, 2.5, (1, .85, .72)); return M
