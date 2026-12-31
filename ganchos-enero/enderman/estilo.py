# Acabado propio del enderman para montar.py. Colores en BGR; DUR = duracion de cada plano; INI = su segundo de inicio.
NUM, LOGROS, HONDO, SUAVE, ACERCA = [('p07', '1.5', AM)], [], (), ('p01', 'p15'), 0
# destellos: (plano, segundo, fuerza, color BGR, caida)
FL = [('p09', .05, .95, (.85, .96, 1.), .16), ('p10', .06, .35, (.75, .9, 1.), .12), ('p11', DUR['p11'] * .60, .18, (1., 1., 1.), .06)]
LUZ = dict(p01=.94, p06=.95, p12=.92, p13=.90, p15=.94)
PARP = dict(p01=(.30, .74), p02=(.34, .96))                                    # los mismos segundos que en planos.py
def EXTRA(im, n, u, t):
    """Parpadeos: dos parpados negros que se cierran y se abren en siete fotogramas; mientras, el se acerca."""
    if n not in PARP: return
    k = max(1 - abs(u - b) / .105 for b in PARP[n])
    if k <= 0: return
    k = min(1., k * 1.25); y = np.arange(H, dtype=np.float32)[:, None]; x = (np.arange(W, dtype=np.float32)[None] / W - .5) * 2; bor = H * .56 * (1 - k) + 90 * x ** 2 * (1 - k); a = np.clip((abs(y - H * .5) - bor) / 26, 0, 1)[..., None]; im *= 1 - a
