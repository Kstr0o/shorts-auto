# Acabado propio del perro que espera, para montar.py. Colores en BGR; DUR = duracion de cada plano; INI = su segundo de inicio.
_t = lambda k, fin=False: G['frases'][k][1 if fin else 0]
NUM, LOGROS, HONDO, SUAVE, ACERCA = [], [], (), ('p01', 'p04', 'p05', 'p10', 'p11', 'p12', 'p14', 'p15', 'p16'), 0
_clic = DUR['p02'] - .16                                                      # cuando se pulsa Respawn
_msj = _t(5) + (_t(5, True) - _t(5)) * .62 - INI['p07']                       # cuando salta el aviso del chat
# destellos: (plano, segundo, fuerza, color BGR, caida)
FL = [('p02', 0, .55, (.1, .1, .75), .16), ('p03', 0, .60, (1., 1., 1.), .14), ('p10', 0, .50, (.75, .92, 1.), .20), ('p14', 0, .35, (1., .95, .85), .14)]
LUZ = {k: 1.12 for k in ('p01', 'p04', 'p05', 'p10', 'p11', 'p12', 'p16')}; LUZ.update(p02=.9, p06=.86, p07=.88, p09=.95)
_h = {}
def _boton(texto, sobre):
    """Un boton del juego de 130 x 20 pixeles, a tamano 5."""
    a = cv2.imdecode(np.frombuffer(zipfile.ZipFile(JAR).read('assets/minecraft/textures/gui/sprites/widget/button%s.png' % ('_highlighted' if sobre else '')), np.uint8), cv2.IMREAD_COLOR).astype(np.float32) / 255; a = np.dstack([a, np.ones(a.shape[:2], np.float32)]); a = np.concatenate([a[:, :65], a[:, -65:]], 1); a = np.repeat(np.repeat(a, 5, 0), 5, 1); im = np.zeros((H, W, 3), np.float32); pega(im, (a[..., :3], a[..., 3]), W / 2, H / 2); pega(im, linea([(texto, BL)], 5), W / 2, H / 2 + 2)
    h, w = a.shape[:2]; y, x = H // 2 - h // 2, W // 2 - w // 2; return im[y:y + h, x:x + w], a[..., 3]
def _chat(im, filas, y0, op=1., e=5):
    """El chat del juego: renglones blancos sobre una tira oscura, pegados a la izquierda. filas: textos de arriba abajo."""
    alto = 9 * e + 1
    for k, txt in enumerate(filas):
        y = int(y0 + alto * k); im[y:y + alto, :180 * e] *= 1 - .50 * op
        if not txt: continue
        if txt not in _h: _h[txt] = linea([(txt, BL)], e)
        pega(im, _h[txt], 24 + _h[txt][0].shape[1] / 2, y + alto / 2, op)
def EXTRA(im, n, u, t):
    if n == 'p02':                                                            # la pantalla de muerte del juego
        s = min(1, u / .12); im *= 1 - s * .45; im[..., 2] += s * (.30 * np.linspace(.6, 1.2, H)[:, None]); k = 'D' if u > _clic - .12 else 'd'
        if 'd' not in _h: _h['d'], _h['D'], _h['m'] = _boton('Respawn', False), _boton('Respawn', True), linea([('You Died!', BL)], 13)
        pega(im, _h['m'], W / 2, 520, s, 1 + .5 * (1 - s)); pega(im, _h[k], W / 2, 860, s, .94 if u >= _clic else 1.)
    if n == 'p06': _chat(im, ['Sleeping through this night'] * 3 + ['', '> ' + ('_' if u % .5 < .28 else '')], 1010, min(1, u / .12))
    if n == 'p07' and u >= _msj: v = min(1, (u - _msj) / .06); _chat(im, ['Wolf fell from a high place'], 1170, v, 7)
    if n == 'p08':                                                            # las cuarenta noches
        q = 1 - (1 - min(1, u / DUR['p08'] * 1.02)) ** 3; num = 'Night %d' % round(1 + 39 * q)
        if num not in _h: _h[num] = linea([(num, AM)], 17)
        pega(im, _h[num], W / 2, H * .17, min(1, u / .06))
    if n in ('p14', 'p15'):                                                   # el sitio congelado: sin color y frio; en p16 vuelve
        k = min(1, u / .18) if n == 'p14' else 1 - .55 * min(1, u / DUR['p15']); m = im.mean(2, keepdims=True); im[:] = im * (1 - .72 * k) + m * np.array((1.10, 1.0, .90), np.float32) * .72 * k
