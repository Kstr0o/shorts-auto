# Acabado propio de la puerta que solo se abre con ruido, para montar.py. Colores en BGR; DUR = duracion de cada plano; INI = su segundo de inicio.
_t = lambda k, fin=False: G['frases'][k][1 if fin else 0]
CI = (.94, .89, .24); _o = DUR['p05'] - 2.37; NUM, LOGROS, HONDO, SUAVE, ACERCA = [], [], (), ('p01', 'p17', 'p18'), 0
_tiro = [INI['p07'] + DUR['p07'] - .52, INI['p14'] + DUR['p14'] * .62]; _come = _t(17, True) - .30; _fin = _t(18, True) - .12          # cuando gasta cada bola, cuando muerde y cuando se abre la puerta al final
# destellos: (plano, segundo, fuerza, color BGR, caida)
_go = json.load(open(os.path.join(os.path.dirname(A.palabras), 'gancho.json')))['golpe']
FL = [('p01', _go, .20, (.75, .85, 1.), .08), ('p05', _o, .30, CI, .10), ('p08', .10, .25, (1., 1., 1.), .08), ('p08', .44, .30, (.5, .8, 1.), .12), ('p09', 1.45, .30, (1., 1., 1.), .08), ('p15', .16, .25, (1., 1., 1.), .08), ('p15', DUR['p15'] - .32, .40, CI, .10), ('p16', .16, .35, (.55, .85, 1.), .14), ('p19', _fin - INI['p19'], .45, CI, .12)]
# planos oscuros que se aclaran para que se lean en el movil (exponente: menos de 1 aclara)
LUZ = dict(p01=.90, p02=.94, p03=.66, p07=.88, p09=.74, p10=.88, p11=.80, p12=.68, p13=.70, p14=.74, p15=.74, p19=.80)
_h = {}
def _mas(n, e): z = np.repeat(np.repeat(_png(n), e, 0), e, 1); return z[..., :3], z[..., 3]
def EXTRA(im, n, u, t):
    """La vida (medio corazon que tiembla) y la barra de objetos: bolas de nieve y pan."""
    if n == 'p05' and _o <= u < _o + 1.85:                                     # la cuenta atras mientras esta abierta
        s = '%.1f' % max(0, 1.5 - (u - _o)); e = 1 + .8 * math.exp(-(u - _o) * 16)
        if s not in _h: _h[s] = linea([(s, CI if s != '0.0' else RO)], 40)
        pega(im, _h[s], W / 2, H * .17, 1., e)
    if n in ('p01', 'p02', 'p11'): return                                    # el gancho, sin marcador
    if 'b' not in _h:
        for k, a, e in (('b', 'gui/sprites/hud/hotbar', 5), ('s', 'gui/sprites/hud/hotbar_selection', 5), ('v', 'gui/sprites/hud/heart/container', 7), ('m', 'gui/sprites/hud/heart/half', 7), ('i', 'gui/sprites/hud/heart/container_blinking', 7), ('n', 'item/snowball', 5), ('p', 'item/bread', 5)): _h[k] = _mas(a, e)
        for c in '12': _h[c] = linea([(c, BL)], 5)
    y = 1600; q = 2 - sum(t >= x for x in _tiro); pan = t < _come; mano = 1 if t >= INI['p18'] else 0; pega(im, _h['b'], W / 2, y); pega(im, _h['s'], W / 2 + (mano - 4) * 100, y); X = lambda k: W / 2 + (k - 4) * 100
    if q: e = 1 + .5 * max(0, 1 - (u - .1) / .3) if n == 'p06' and u > .1 else 1; pega(im, _h['n'], X(0), y, 1., e); pega(im, _h[str(q)], X(0) + 28, y + 26, 1., e)
    if pan: pega(im, _h['p'], X(1), y)
    g = n == 'p06' or t < 1.6 or (n == 'p17' and t > _t(17) - .1); r = np.random.default_rng(int(t * 15))                    # el juego hace temblar los corazones cuando queda poca vida
    for k in range(10): pega(im, _h['i' if g and int(t * 6) % 2 else 'v'], 120 + k * 56, y - 100 + int(r.integers(-1, 2)) * 5)
    r = np.random.default_rng(int(t * 15)); pega(im, _h['m'], 120, y - 100 + int(r.integers(-1, 2)) * 5, 1., 1.25 if g and int(t * 6) % 2 else 1.)
