# Acabado propio del saqueador disfrazado para montar.py. Colores en BGR; DUR = duracion de cada plano; INI = su segundo de inicio.
_t = lambda k, fin=False: G['frases'][k][1 if fin else 0]
NUM, HONDO, SUAVE, ACERCA = [], (), ('p01', 'p09', 'p19'), 0
LOGROS = [('p06', .10, DUR['p06'], 'Test Passed!', 'Bread: 5 out of 5', 'item/bread', (1 / 3, 1., 1 / 3)), ('p09', .10, DUR['p09'], 'Test Passed!', 'Zombie: 5 out of 5', 'item/rotten_flesh', (1 / 3, 1., 1 / 3))]
_c = _t(20, True) - .30 - INI['p19']
# destellos: (plano, segundo, fuerza, color BGR, caida)
FL = [('p01', .75, .20, (1., .92, .85), .10), ('p02', 0, .55, (.35, .65, 1.), .16), ('p03', 0, .30, (1., 1., 1.), .10), ('p15', .24, .35, (1., 1., 1.), .08), ('p15', .92, .60, (.85, .96, 1.), .10), ('p17', _t(18, True) - .30 - INI['p17'], .25, (.6, .9, 1.), .12), ('p19', _c, .55, (1., 1., 1.), .14), ('p19', DUR['p19'] - .55, .30, (1., .92, .85), .10)]
# planos oscuros que se aclaran para que se lean en el movil (exponente: menos de 1 aclara)
LUZ = dict(p01=.85, p04=.88, p05=.80, p06=.88, p07=.85, p09=.88, p10=.80, p11=.80, p12=.72, p13=.85, p14=.88, p15=.88, p16=.80, p17=.90, p18=.90)
_h = {}
def barra(im, k, texto, op=1.):
    """La barra de asalto del juego: k de 0 a 1."""
    if 'f' not in _h:
        e = 5
        for q, n in (('f', 'background'), ('p', 'progress')):
            z = _png('gui/sprites/boss_bar/red_' + n).copy(); m = _png('gui/sprites/boss_bar/notched_10_' + n); al = m[..., 3:]; z[..., :3] = z[..., :3] * (1 - al) + m[..., :3] * al; z = np.repeat(np.repeat(z, e, 0), e, 1); _h[q] = (z[..., :3], z[..., 3])
    if texto not in _h: _h[texto] = linea([(texto, BL)], 6)
    pega(im, _h[texto], W / 2, 235, op); pega(im, _h['f'], W / 2, 290, op); w = int(_h['p'][1].shape[1] * k)
    if w > 4: c, a = _h['p']; pega(im, (c[:, :w], a[:, :w]), W / 2 - a.shape[1] / 2 + w / 2, 290, op)
def EXTRA(im, n, u, t):
    if n == 'p01' and u >= .75: barra(im, 1., 'Raid - Raiders Remaining: ?')
    if n == 'p19' and u > _c: barra(im, min(1, (u - _c) / .5), 'Raid - Raiders Remaining: 4')
