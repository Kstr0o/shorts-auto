# Ruido de Perlin en 3D para el planeta y el terreno.
import numpy as np, numba as nb
rng = np.random.default_rng(11); PM = np.concatenate([rng.permutation(256)] * 3).astype(np.int64); GR = rng.standard_normal((256, 3)); GR /= np.linalg.norm(GR, axis=1, keepdims=True)
@nb.njit(fastmath=True, inline='always')
def per(x, y, z):
    xi, yi, zi = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); x -= xi; y -= yi; z -= zi; xi &= 255; yi &= 255; zi &= 255
    u, v, w = x * x * x * (x * (x * 6 - 15) + 10), y * y * y * (y * (y * 6 - 15) + 10), z * z * z * (z * (z * 6 - 15) + 10); r = 0.
    for i in range(2):
        for j in range(2):
            for k in range(2):
                g = GR[PM[PM[PM[xi + i] + yi + j] + zi + k]]; r += (g[0] * (x - i) + g[1] * (y - j) + g[2] * (z - k)) * (u if i else 1 - u) * (v if j else 1 - v) * (w if k else 1 - w)
    return r * 1.5
@nb.njit(fastmath=True)
def fbm(x, y, z, o, g=.5, l=2.03):
    a, s = 1., 0.
    for _ in range(o): s += a * per(x, y, z); a *= g; x, y, z = x * l + 13.7, y * l + 5.1, z * l + 9.3
    return s
@nb.njit(fastmath=True)
def cresta(x, y, z, o):
    a, s, p = 1., 0., 1.
    for _ in range(o): n = 1 - abs(per(x, y, z)) * 2.; n *= n; s += a * n * p; p = min(1., max(0., n * 1.4)); a *= .5; x, y, z = x * 2.05 + 3.1, y * 2.05 + 7.7, z * 2.05 + 1.3
    return s
