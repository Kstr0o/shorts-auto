# Acabado propio de la aldea donde se paga con corazones, para montar.py. Colores en BGR; DUR = duracion de cada plano; INI = su segundo de inicio.
_t = lambda k, fin=False: G['frases'][k][1 if fin else 0]
NUM, LOGROS, HONDO, SUAVE, ACERCA = [], [], (), tuple('p%02d' % k for k in range(1, 22)), 0
_c10 = (0, .25, .5, .62, .74, .83, .92, 1.01); _z = lambda n, k, r: _t(k, True) - r - INI[n]
_come8 = _t(7, True) - 1.35 - INI['p08']; _a9 = _t(8) - INI['p09'] + .80
# destellos: (plano, segundo, fuerza, color BGR, caida)
FL = [('p01', .16, .30, (.45, .45, 1.), .12), ('p03', .12, .18, (1., 1., 1.), .08), ('p05', _z('p05', 4, .30) + .1, .30, (1., 1., 1.), .08), ('p06', _t(5) - INI['p06'] + .62, .45, (.25, .25, 1.), .14), ('p11', _z('p11', 10, .30) + .1, .35, (1., 1., 1.), .08), ('p15', _t(14) - INI['p15'] + 1.05, .25, (1., 1., 1.), .08), ('p16', _z('p16', 15, .55) + .8, .30, (.35, .35, 1.), .12), ('p20', DUR['p20'] * .52, .35, (.5, .8, 1.), .16), ('p21', _t(20) - INI['p21'] + .85, .30, (.55, .85, 1.), .14)]
_h = {}
def vida(n, u):
    """Corazones que le quedan a Steve en cada momento: (valor, segundos desde el ultimo cambio)."""
    q = u / DUR[n]
    if n == 'p01': return (9, u - .02) if u >= .02 else (10, 9)
    if n == 'p08': return (9, u - .35) if u < _come8 + .75 else (10, u - _come8 - .75) if u < _come8 + 1. else (11, u - _come8 - 1.)
    if n == 'p09': return (3, 9) if u < .3 else (2, u - .3) if u < _a9 + .3 else (3, u - _a9 - .3) if u < _a9 + .55 else (4, u - _a9 - .55)
    if n == 'p10':
        j = max(k for k, c in enumerate(_c10[:-1]) if q >= c); v = 4 + j // 2; w = (q - _c10[j]) * DUR[n]; return (v - 1, w) if j % 2 == 0 else (v + 1, w)
    if n == 'p11': z = _z('p11', 10, .30) + .1; return (10, 9) if u < z else (1, u - z)
    if n == 'p13': return 9, 9
    if n == 'p14': return 10, 9
    if n == 'p19': return (max(6, 10 - int(u / .45)), u % .45)
def EXTRA(im, n, u, t):
    """El marcador de vida del juego. Tiembla y parpadea cuando cambia."""
    v = vida(n, u)
    if v is None: return
    if not _h:
        for k, a in (('v', 'container'), ('f', 'full'), ('i', 'container_blinking')): z = _png('gui/sprites/hud/heart/' + a); z = np.repeat(np.repeat(z, 10, 0), 10, 1); _h[k] = z[..., :3], z[..., 3]
    x, w = v; x = min(x, 10); g = math.exp(-w / .16) if w < 1 else 0; r = np.random.default_rng(int(t * 20))
    for k in range(10):
        X, Y = W / 2 + (k - 4.5) * 82, 1580 + int(r.integers(-1, 2)) * 8 * (g > .05); e = 1 + .8 * g * (k in (x - 1, x)); pega(im, _h['i' if w < .3 and int(w * 14) % 2 == 0 else 'v'], X, Y, 1., e)
        if k < x: pega(im, _h['f'], X, Y, 1., e)
