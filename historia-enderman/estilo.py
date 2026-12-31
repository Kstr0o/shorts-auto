# Acabado propio del enderman para montar.py. Colores en BGR; DUR = duracion de cada plano; INI = su segundo de inicio.
NUM, LOGROS, HONDO, SUAVE, ACERCA = [('p07', '1.5', AM)], [], (), ('p01', 'p15'), 0
# destellos: (plano, segundo, fuerza, color BGR, caida)
FL = [('p02', .10 + (DUR['p02'] - .10) * .50, .30, (1., .7, .9), .10), ('p09', .05, .95, (.85, .96, 1.), .16), ('p10', .06, .35, (.75, .9, 1.), .12), ('p11', DUR['p11'] * .60, .18, (1., 1., 1.), .06)]
LUZ = dict(p01=.94, p06=.95, p12=.92, p13=.90, p15=.94)
def EXTRA(im, n, u, t):
    """Donde el te toca la cara, la imagen tiembla en morado y se rompe un instante."""
    a = .10 + (DUR['p02'] - .10) * .50
    if n == 'p02' and a <= u < a + .14:
        r = np.random.default_rng(int(u * 30)); f = 1 - (u - a) / .14; im[..., 0] = np.roll(im[..., 0], int(18 * f), 1); im[..., 2] = np.roll(im[..., 2], -int(18 * f), 1)
        for _ in range(6): y = int(r.integers(0, H - 130)); h = int(r.integers(20, 130)); im[y:y + h] = np.roll(im[y:y + h], int(r.integers(-70, 70) * f), 1)
