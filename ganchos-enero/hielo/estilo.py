# Acabado propio del mar helado para montar.py. Colores en BGR; DUR = duracion de cada plano; INI = su segundo de inicio.
NUM, LOGROS, HONDO, SUAVE, ACERCA = [], [], ('p12', 'p13'), ('p01', 'p02', 'p03', 'p04', 'p14', 'p16'), 0
# destellos: (plano, segundo, fuerza, color BGR, caida)
FL = [('p09', .42, .22, (.45, .75, 1.), .12), ('p11', .10, .22, (1., .95, .85), .10), ('p13', DUR['p13'] * .42, .55, (.95, 1., .55), .14), ('p15', DUR['p15'] * .40, .20, (1., 1., .9), .08)]
ALTO = dict(p01=.79, p16=.79)                                                # el subtitulo, mas abajo para no tapar lo que nada debajo
LUZ = dict(p01=1.18, p02=1.12, p03=1.12, p16=1.18, p05=.92, p06=.92, p07=.90, p08=.86, p09=.92, p11=.86, p12=.90, p13=.92)
def EXTRA(im, n, u, t):
    """Al cambiar, la imagen da un latigazo de color."""
    a = DUR['p13'] * .42
    if n == 'p13' and a <= u < a + .16:
        f = 1 - (u - a) / .16; im[..., 0] = np.roll(im[..., 0], int(16 * f), 1); im[..., 2] = np.roll(im[..., 2], -int(16 * f), 1)
