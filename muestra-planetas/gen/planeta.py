# Pinta el planeta (mitad quemada, anillo vivo, mitad helada) y sus nubes. Uso: python gen/planeta.py [ancho]
import numpy as np, numba as nb, sys, os, time
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'datos'); W = int(sys.argv[1]) if len(sys.argv) > 1 else 2048; H = W // 2
import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ruido import per, fbm, cresta
@nb.njit(parallel=True, fastmath=True)
def tierra(W, H):
    o = np.empty((H, W, 2), np.float32)
    for j in nb.prange(H):
        t = np.pi * (j + .5) / H; st, ct = np.sin(t), np.cos(t)
        for i in range(W):
            f = 2 * np.pi * (i + .5) / W; x, y, z = st * np.cos(f), st * np.sin(f), ct
            a, b, c = fbm(x * 1.6 + 4, y * 1.6, z * 1.6, 5), fbm(x * 1.6, y * 1.6 + 9, z * 1.6, 5), fbm(x * 1.6, y * 1.6, z * 1.6 + 17, 5)
            h = fbm(x * 1.35 + .42 * a, y * 1.35 + .42 * b, z * 1.35 + .42 * c, 12, .55); m = cresta(x * 3.4 + .10 * a, y * 3.4 + .10 * b, z * 3.4 + .10 * c, 10) * min(1., max(0., h * 3 + .35))
            o[j, i, 0] = h; o[j, i, 1] = m
    return o
@nb.njit(fastmath=True)
def viento(x, y, z, e):
    """Rotacional de tres ruidos: remolinos sin fuentes."""
    s = 2.1; q = lambda k, a, b, c: per(a * s + k * 31.7, b * s + k * 11.1, c * s) + .45 * per(a * s * 2.3 + k * 7., b * s * 2.3, c * s * 2.3 + k)
    p0 = q(0, x, y, z); p1 = q(1, x, y, z); p2 = q(2, x, y, z)
    gx = (q(2, x, y + e, z) - p2 - q(1, x, y, z + e) + p1) / e; gy = (q(0, x, y, z + e) - p0 - q(2, x + e, y, z) + p2) / e; gz = (q(1, x + e, y, z) - p1 - q(0, x, y + e, z) + p0) / e
    return gx, gy, gz
@nb.njit(parallel=True, fastmath=True)
def nubes(W, H, cic):
    o = np.empty((H, W), np.float32)
    for j in nb.prange(H):
        t = np.pi * (j + .5) / H; st, ct = np.sin(t), np.cos(t)
        for i in range(W):
            f = 2 * np.pi * (i + .5) / W; x, y, z = st * np.cos(f), st * np.sin(f), ct; X = x
            for n in range(len(cic)):                                         # ciclones: giran mas cuanto mas cerca del ojo
                c = cic[n]; d = np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2); g = c[4] * np.exp(-(d / c[3]) ** 1.3)
                if abs(g) > .002:
                    cs, sn = np.cos(g), np.sin(g); k = (c[0] * x + c[1] * y + c[2] * z) * (1 - cs); x, y, z = x * cs + (c[1] * z - c[2] * y) * sn + c[0] * k, y * cs + (c[2] * x - c[0] * z) * sn + c[1] * k, z * cs + (c[0] * y - c[1] * x) * sn + c[2] * k
            x0, y0, z0 = x, y, z
            for _ in range(5): a, b, c_ = viento(x, y, z, .01); x -= a * .0065; y -= b * .0065; z -= c_ * .0065; l = 1 / np.sqrt(x * x + y * y + z * z); x *= l; y *= l; z *= l
            x1, y1, z1 = .6 * x + .4 * x0, .6 * y + .4 * y0, .6 * z + .4 * z0
            v = fbm(x * 2.0, y * 2.0, z * 3.2, 5, .55) * .8 + fbm(x * 8, y * 8, z * 12, 9, .62) * .5 + fbm(x1 * 34, y1 * 34, z1 * 40, 6, .66) * .22 + .10 * (1 - 2 * abs(per(x1 * 70, y1 * 70, z1 * 70))); an = np.exp(-(X / .42) ** 2)
            v += .16 * an + .10 * max(0., X - .72) / .28 - .12 * (1 - an) * (X > 0)
            for n in range(len(cic)):
                c = cic[n]; d = np.sqrt((st * np.cos(f) - c[0]) ** 2 + (st * np.sin(f) - c[1]) ** 2 + (ct - c[2]) ** 2) / c[3]; v += .42 * np.exp(-(d - .3) ** 2 * 6) - .9 * np.exp(-(d / .05) ** 2)
            o[j, i] = v
    return o
def su(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def mz(a, b, k): return a * (1 - k[..., None]) + b * k[..., None]
t = time.time(); T = tierra(W, H); print('tierra', time.time() - t, flush=True); h, m = T[..., 0], T[..., 1]
th = np.pi * (np.arange(H) + .5) / H; fi = 2 * np.pi * (np.arange(W) + .5) / W; X = np.sin(th)[:, None] * np.cos(fi)[None]           # X = 1 cara al sol, 0 anillo, -1 noche
n2 = T[..., 0]; q = X + n2 * .22 + (m - .5) * .05; nivel = .0; mar = su(.012, -.012, h - nivel) * su(.62, .5, q); C = lambda *c: np.array(c, float)
des = mz(np.broadcast_to(C(.44, .22, .10), T.shape[:2] + (3,)), C(.62, .42, .25), su(-.3, .5, h)); des = mz(des, C(.23, .10, .06), su(.5, 1.2, m) * .8); des = mz(des, C(.72, .64, .54), su(-.05, -.35, h) * su(.35, .7, q) * .8)
ver = mz(np.broadcast_to(C(.035, .06, .025), T.shape[:2] + (3,)), C(.13, .115, .045), su(-.1, .3, h + .3 * q)); ver = mz(ver, C(.17, .14, .11), su(.45, 1., m)); ver = mz(ver, C(.8, .82, .85), su(1.05, 1.35, m) * su(.3, -.1, q))
hie = mz(np.broadcast_to(C(.62, .70, .78), T.shape[:2] + (3,)), C(.85, .88, .92), su(-.3, .4, h)); hie = mz(hie, C(.30, .36, .43), su(.5, 1.1, m) * .55)
c = mz(ver, des, su(.18, .46, q)); c = mz(c, hie, su(-.16, -.36, q)); prof = su(0, -.5, h); ag = mz(np.broadcast_to(C(.03, .11, .13), T.shape[:2] + (3,)), C(.006, .022, .05), prof ** .45); c = mz(c, ag, mar * su(-.36, -.2, q)); c = mz(c, C(.50, .62, .72), mar * su(-.2, -.36, q) * .8)
Image.fromarray((np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(os.path.join(D, 'planeta_color.jpg'), quality=93, subsampling=0)
alt = np.where(h > nivel, .25 + .35 * np.clip(h, 0, 1) + .4 * np.clip(m, 0, 1.6) / 1.6 * su(0, .1, h), .25); Image.fromarray((np.clip(alt, 0, 1) * 255).astype(np.uint8)).save(os.path.join(D, 'planeta_altura.jpg'), quality=94)
Image.fromarray((mar * su(-.36, -.2, q) * 255).astype(np.uint8)).save(os.path.join(D, 'planeta_mar.jpg'), quality=90)
cic = []
for lon, lat, r, g in ((78, 24, .30, 3.6), (100, -30, .26, -3.4), (268, 32, .26, 3.5), (285, -20, .22, -3.2), (0, 2, .45, 2.6), (60, -8, .13, -3), (95, 58, .17, 3.3)):
    a, b = np.radians(lon), np.radians(lat); cic.append((np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b), r, g))
t = time.time(); N = nubes(W, H, np.array(cic)); print('nubes', time.time() - t, N.mean(), N.std(), flush=True); N = su(-.02, .95, N) ** 1.05
Image.fromarray((N * 255).astype(np.uint8)).save(os.path.join(D, 'planeta_nubes.jpg'), quality=94)
