# Acabado propio de la leyenda de los ojos blancos, para montar.py. Colores en BGR; DUR = duracion de cada plano; INI = su segundo de inicio.
_t = lambda k, fin=False: G['frases'][k][1 if fin else 0]
NUM, LOGROS, HONDO, SUAVE, ACERCA = [], [], (), ('p01', 'p14', 'p15'), 0
_clic = DUR['p08'] - .30                                                      # cuando se pulsa Delete
_ap = [_t(5) + (_t(5, True) - _t(5)) * q - INI['p06'] for q in (.18, .46, .66, .90)]          # cada antorcha que se apaga
_c4 = (_t(3, True) - INI['p04']) * .56
# destellos: (plano, segundo, fuerza, color BGR, caida)
FL = [('p04', _c4, .30, (1., 1., 1.), .10), ('p08', _clic, .35, (1., 1., 1.), .08), ('p09', 0, .55, (1., 1., 1.), .12), ('p11', DUR['p11'] * .50, .30, (1., .95, .9), .12), ('p13', DUR['p13'] * .30, .18, (.6, 1., 1.), .08)]
GLI = [('p02', .46, .10), ('p07', DUR['p07'] * .45, .16), ('p11', DUR['p11'] * .50, .16)]          # imagen rota un instante: (plano, segundo, cuanto dura)
LUZ = dict(p01=.90, p02=.92, p03=.88, p04=.86, p05=.88, p06=.86, p07=.74, p08=.82, p09=.86, p10=.86, p11=.84, p12=.80, p13=.84, p14=.84, p15=.82)
_h = {}
def _boton(texto, sobre):
    """Un boton del juego de 130 x 20 pixeles, a tamano 5."""
    a = cv2.imdecode(np.frombuffer(zipfile.ZipFile(JAR).read('assets/minecraft/textures/gui/sprites/widget/button%s.png' % ('_highlighted' if sobre else '')), np.uint8), cv2.IMREAD_COLOR).astype(np.float32) / 255; a = np.dstack([a, np.ones(a.shape[:2], np.float32)]); a = np.concatenate([a[:, :65], a[:, -65:]], 1); a = np.repeat(np.repeat(a, 5, 0), 5, 1); im = a[..., :3].copy(); pega(im_ := np.zeros((H, W, 3), np.float32), (im, a[..., 3]), W / 2, H / 2); pega(im_, linea([(texto, BL)], 5), W / 2, H / 2 + 2)
    h, w = a.shape[:2]; y, x = H // 2 - h // 2, W // 2 - w // 2; return im_[y:y + h, x:x + w], a[..., 3]
def EXTRA(im, n, u, t):
    """La imagen se rompe un instante en los tres sustos. En p08, la pantalla del juego para borrar el mundo: el raton baja y pulsa Delete."""
    for p, a, dura in GLI:
        if n == p and a <= u < a + dura:
            r = np.random.default_rng(int(u * 30)); f = 1 - (u - a) / dura; im[..., 0] = np.roll(im[..., 0], int(16 * f), 1); im[..., 2] = np.roll(im[..., 2], -int(16 * f), 1)
            for _ in range(6): y = int(r.integers(0, H - 130)); h = int(r.integers(20, 130)); im[y:y + h] = np.roll(im[y:y + h], int(r.integers(-70, 70) * f), 1)
    if n != 'p08': return
    if not _h:
        for k, q, e in (('a', 'Are you sure you want', 7), ('b', 'to delete this world?', 7)): _h[k] = linea([(q, BL)], e)
        _h['c'] = linea([("'New World' will be lost forever!", (.66, .66, .66))], 5); _h['d'], _h['D'], _h['e'] = _boton('Delete', False), _boton('Delete', True), _boton('Cancel', False)
        r = np.zeros((90, 60), np.uint8); cv2.fillPoly(r, [np.array([(4, 4), (4, 66), (19, 53), (29, 78), (40, 73), (30, 49), (50, 49)])], 255); f = cv2.erode(r, np.ones((7, 7), np.uint8)); _h['r'] = (np.repeat(f[..., None], 3, 2).astype(np.float32) / 255, r.astype(np.float32) / 255)
    s = min(1, u / .10); y0 = (1 - s) * -60; im[:780] *= 1 - .45 * s * np.linspace(1, 0, 780)[:, None, None] ** .5
    pega(im, _h['a'], W / 2, 215 + y0, s); pega(im, _h['b'], W / 2, 290 + y0, s); pega(im, _h['c'], W / 2, 385 + y0, s); k = min(1, max(0, (u - .12) / max(.2, _clic - .25))); k = 1 - (1 - k) ** 3; enc = k > .86; p = _clic <= u < _clic + .10
    pega(im, _h['D' if enc else 'd'], W / 2, 510 + y0, s, .94 if p else 1.); pega(im, _h['e'], W / 2, 630 + y0, s); pega(im, _h['r'], 900 + (640 - 900) * k, 860 + (545 - 860) * k, s)
