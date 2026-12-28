# Montanas con erosion de agua (gotas). Uso: python gen/terreno.py
import numpy as np, numba as nb, os, time, sys
sys.argv = ['x', '64']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ruido import fbm, cresta
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'datos')
@nb.njit(parallel=True)
def base(N, e, modo):
    h = np.empty((N, N))
    for i in nb.prange(N):
        for j in range(N):
            x, y = i / N * e, j / N * e; a = fbm(x * .8, y * .8, 3.3, 4); b = fbm(x * .8 + 7, y * .8, 8.8, 4); c = cresta(x + .35 * a, y + .35 * b, modo * 5.5, 7)
            v = y / e - .5 - .10 * np.sin(x / e * 7.5 + 1) - .05 * a; va = min(1., max(0., (abs(v) - .02) / .30)); va = va * va * (3 - 2 * va)
            h[i, j] = (c * (.42 + .25 * b) + .25 * a + .5) * va + .03 * va * fbm(x * 5, y * 5, 1., 6) if modo == 1 else c * (.5 + .3 * b) + .3 * a + .05 * fbm(x * 5, y * 5, 1., 6)
    return h
@nb.njit
def gotas(h, n, sem):
    np.random.seed(sem); N = h.shape[0]
    for _ in range(n):
        x, y = np.random.random() * (N - 3) + 1, np.random.random() * (N - 3) + 1; dx = dy = 0.; v = 1.; w = 1.; s = 0.
        for _ in range(70):
            i, j = int(x), int(y); u, q = x - i, y - j; a, b, c, d = h[i, j], h[i + 1, j], h[i, j + 1], h[i + 1, j + 1]; gx = (b - a) * (1 - q) + (d - c) * q; gy = (c - a) * (1 - u) + (d - b) * u; h0 = a * (1 - u) * (1 - q) + b * u * (1 - q) + c * (1 - u) * q + d * u * q
            dx = dx * .08 - gx * .92; dy = dy * .08 - gy * .92; l = np.sqrt(dx * dx + dy * dy)
            if l < 1e-12: break
            dx /= l; dy /= l; x += dx; y += dy
            if x < 1 or y < 1 or x > N - 3 or y > N - 3: break
            k, m = int(x), int(y); p, r = x - k, y - m; h1 = h[k, m] * (1 - p) * (1 - r) + h[k + 1, m] * p * (1 - r) + h[k, m + 1] * (1 - p) * r + h[k + 1, m + 1] * p * r; dh = h1 - h0; cap = max(-dh, .0004) * v * w * 5.
            if s > cap or dh > 0:
                q_ = min(dh, s) if dh > 0 else (s - cap) * .3; s -= q_; h[i, j] += q_ * (1 - u) * (1 - q); h[i + 1, j] += q_ * u * (1 - q); h[i, j + 1] += q_ * (1 - u) * q; h[i + 1, j + 1] += q_ * u * q
            else:
                q_ = min((cap - s) * .3, -dh); s += q_
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1): h[max(0, i + di), max(0, j + dj)] -= q_ * (.24 if di == dj == 0 else .11 if di * dj == 0 else .08)
            v = np.sqrt(max(.01, v * v - dh * 40)); w *= .985
    return h
for n, modo, e, g in (('valle', 1, 6., 900000), ('sierra', 2, 5., 900000)):
    t = time.time(); h = base(1024, e, modo); h = gotas(h, g, 3); h = h[24:-24, 24:-24]; a, b = np.percentile(h, (.02, 99.95)); h = np.clip((h - a) / (b - a), 0, 1.); np.savez_compressed(os.path.join(D, n + '.npz'), h=(h * 65535).astype(np.uint16)); print(n, round(time.time() - t, 1), flush=True)

