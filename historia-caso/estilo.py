# Acabado propio del caso del aldeano para montar.py. Colores en BGR; DUR = duracion de cada plano; INI = su segundo de inicio.
NUM, LOGROS, HONDO, SUAVE, ACERCA = [], [], (), ('p01', 'p20'), 0
_t = lambda k, fin=False: G['frases'][k][1 if fin else 0]
_B = [INI['p07'] + .10, _t(6) + .05, _t(7) + .05]                             # las tres explosiones
# destellos: (plano, segundo, fuerza, color BGR, caida)
FL = [('p01', 0, .25, (1., .92, .85), .10), ('p01', 1.45, .30, (1., .9, .8), .10)] + [('p07', b - INI['p07'], .85, (.85, .96, 1.), .13) for b in _B] + [('p10', DUR['p10'] * .30, .35, (.4, .4, 1.), .10), ('p13', DUR['p13'] * .30 + .2, .30, (1., .92, .85), .10), ('p15', _t(17, True) - .42 - INI['p15'], .30, (1., 1., 1.), .08), ('p20', .40, .30, (1., .92, .85), .10)]

# ---------- el marcador del juego ----------
def _caras_cama():
    """La cama roja como se ve en el inventario: sus caras visibles en perspectiva isometrica, de atras adelante."""
    t = _png('entity/bed/red'); im = np.zeros((96, 96, 4), np.float32); r = math.radians(30); q = math.radians(-45)
    def p(x, y, z): a, b = x * math.cos(q) - y * math.sin(q), x * math.sin(q) + y * math.cos(q); return (48 + a * 40, 50 - (z * math.cos(r) + b * math.sin(r)) * 40)
    def cara(P, u, v, w, h, k, gira=0, esp=False):
        c = np.rot90(t[v:v + h, u:u + w], gira).copy(); c = c[:, ::-1] if esp else c; c[..., :3] *= k; c = np.repeat(np.repeat(c, 8, 0), 8, 1); H_, W_ = c.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (W_, 0), (W_, H_), (0, H_)]), np.float32([p(*q) for q in P])); d = cv2.warpPerspective(c, M, (96, 96), flags=cv2.INTER_AREA); a = d[..., 3:]; im[..., :3] = im[..., :3] * (1 - a) + d[..., :3] * a; im[..., 3:] = np.maximum(im[..., 3:], a)
    z0, z1, L, A_ = 3 / 16, 9 / 16, 1., .5
    # el largo va en x (cabecera en x = -1), el ancho en y; se ven la cara de arriba, el costado y los pies
    cara([(-L, A_, z1), (0, A_, z1), (0, -A_, z1), (-L, -A_, z1)], 6, 6, 16, 16, 1., 1); cara([(0, A_, z1), (L, A_, z1), (L, -A_, z1), (0, -A_, z1)], 6, 28, 16, 16, 1., 1)
    cara([(-L, -A_, z1), (0, -A_, z1), (0, -A_, z0), (-L, -A_, z0)], 22, 6, 6, 16, .8, 1); cara([(0, -A_, z1), (L, -A_, z1), (L, -A_, z0), (0, -A_, z0)], 22, 28, 6, 16, .8, 1); cara([(L, -A_, z1), (L, A_, z1), (L, A_, z0), (L, -A_, z0)], 22, 22, 16, 6, .6, 2)
    return im
_h = {}
def marcador(im, sel, y=1555, op=1., etiqueta=None, zoom=1.):
    """Barra de objetos con la cama en el septimo hueco. sel: hueco elegido (0 a 8)."""
    if 'b' not in _h:
        e = 5; b = _png('gui/sprites/hud/hotbar'); b = np.repeat(np.repeat(b, e, 0), e, 1); obj = {0: 'item/iron_sword', 1: 'item/bread', 2: 'item/clock_00', 3: 'item/filled_map', 4: 'item/spyglass', 7: 'item/porkchop', 8: 'item/bone'}
        def pon(c, q, x, yy): h, w = q.shape[:2]; r = c[yy:yy + h, x:x + w]; a = q[..., 3:]; r[..., :3] = r[..., :3] * (1 - a) + q[..., :3] * a; r[..., 3:] = np.maximum(r[..., 3:], a)
        for k, n in obj.items(): pon(b, np.repeat(np.repeat(_png(n), e, 0), e, 1), (3 + 20 * k) * e, 3 * e)
        c = _caras_cama(); pon(b, c[:, :], (3 + 20 * 6) * e - 8, 3 * e - 8); _h['b'] = (b[..., :3], b[..., 3]); s = np.repeat(np.repeat(_png('gui/sprites/hud/hotbar_selection'), e, 0), e, 1); _h['s'] = (s[..., :3], s[..., 3])
        fila = np.zeros((9 * 4, 81 * 4, 4), np.float32); f2 = fila.copy()
        for k in range(10):
            for F_, a, b2 in ((fila, 'heart/container', 'heart/full'), (f2, 'food_empty', 'food_full')):
                for n in (a, b2): pon(F_, np.repeat(np.repeat(_png('gui/sprites/hud/' + n), 4, 0), 4, 1), k * 32, 0)
        _h['v'], _h['c'] = [(z[..., :3], z[..., 3]) for z in (fila, f2)]
    pega(im, _h['b'], W / 2, y, op, zoom); pega(im, _h['s'], W / 2 + (sel - 4) * 100 * zoom, y, op, zoom); pega(im, _h['v'], 86 + 162, y - 88, op); pega(im, _h['c'], W - 86 - 162, y - 88, op)
    if etiqueta: pega(im, etiqueta, W / 2, y - 275, op)
_r = np.random.default_rng(3); _GL = [c for c in 'ABCDEFGHJKLMNOPQRSTUVWXYZ0123456789#$%&?' if glifo(c).shape[1] == 6]
def muerte(im, u):
    """Mensaje de muerte del juego con el nombre del asesino en letras que cambian."""
    k = int(u * 20); r = np.random.default_rng(k); s = ''.join(r.choice(_GL, 7)); e = min(1, .7 + u / .3) if u < .1 else 1.
    for q, (tr, y) in enumerate(((([('Gary was slain by', BL)]), 300), ([(s, RO)], 395))):
        if (q, k if q else 0) not in _h: _h[(q, k if q else 0)] = linea(tr, 9 if q == 0 else 11)
        pega(im, _h[(q, k if q else 0)], W / 2, y, 1., e)
def EXTRA(im, n, u, t):
    if n == 'p01': muerte(im, u); marcador(im, 0)
    if n == 'p12':                                                            # mirando por el catalejo
        if 'cat' not in _h: c = _png('misc/spyglass_scope'); c = cv2.resize(c, (W, W), interpolation=cv2.INTER_NEAREST); _h['cat'] = c
        c = _h['cat']; y0 = (H - W) // 2 - 60; im[:y0] = 0; im[y0 + W:] = 0; r = im[y0:y0 + W]; r[:] = r * (1 - c[..., 3:]) + c[..., :3] * c[..., 3:]
    if n == 'p17':                                                            # Zzz
        for k in range(4):
            v = (u - .25 - .42 * k) / 1.5
            if 0 < v < 1:
                if ('z', k) not in _h: _h[('z', k)] = linea([('Z', BL)], 12)
                pega(im, _h[('z', k)], W * .60 + 150 * v + 26 * math.sin(v * 7 + k), H * .40 - 420 * v, min(1, v * 5, (1 - v) * 3), .7 + .9 * v)
    if n == 'p20':
        a = max(0, min(1, (u - .55) / .25)); a0 = _t(22, True) - INI['p20'] - .55; k = min(6, max(0, int((u - a0) / .075) + 1)) if u > a0 else 0
        if 'et' not in _h: _h['et'] = linea([("Gary's Bed", (1., 1., 1 / 3))], 8)
        marcador(im, k, 1555, a, _h['et'] if k == 6 else None)
