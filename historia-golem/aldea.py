# Aldea del juego de noche: una calle recta (a lo largo de X) con casas a los dos lados, farolas, valla con puerta y plaza con campana.
import math, random
import mc, mundo
from mc import Mundo
from comun import *

GIRA = {'west': 'south', 'south': 'east', 'east': 'north', 'north': 'west'}     # un cuarto de vuelta a la izquierda visto desde arriba
def girada(nom, n):
    """Casa de aldea girada n cuartos de vuelta: bloques y tamano."""
    e, (sx, sy, sz) = mc.estructura('village/plains/' + nom)
    for _ in range(n):
        d = {}
        for (x, y, z), (b, p) in e.items():
            q = {}
            for k, v in p.items(): q[GIRA.get(k, k)] = GIRA[v] if k == 'facing' and v in GIRA else {'x': 'z', 'z': 'x'}.get(v, v) if k == 'axis' else v
            d[(sy - 1 - y, x, z)] = (b, q)
        e, sx, sy = d, sy, sx
    return e, (sx, sy, sz)
def coloca(M, nom, x0, y0, n=0, z0=-1, sin=()):
    """Las casas del juego traen su suelo en la capa 0, que va a ras del terreno."""
    e, t = girada(nom, n)
    for (x, y, z), v in e.items():
        if any(s in v[0] for s in sin): continue
        M.b[(x + x0, y + y0, z + z0)] = v
    return t
def farola(M, x, y): 
    for k in range(3): M.pon(x, y, k, 'oak_fence', **valla())
    M.pon(x, y, 3, 'lantern', hanging='false', waterlogged='false')


CASAS = [('houses/plains_small_house_1', -4, 3, 1), ('houses/plains_library_1', -24, 3, 1), ('houses/plains_small_house_8', 6, 3, 1), ('houses/plains_small_house_7', -5, -10, 3), ('houses/plains_medium_house_1', -19, -16, 3), ('houses/plains_small_house_3', 5, -10, 3)]
FAROLAS = [(3, 2), (-6, -3), (-7, 2), (4, -3), (-15, 2), (13, -3)]


def aldea(seed=7, sin=(), arboles=260):
    rnd = random.Random(seed); M = Mundo()
    for x in range(-34, 36):
        for y in range(-2, 2): M.pon(x, y, -1, 'dirt_path')
        for y in (-3, 2):
            if rnd.random() < .3: M.pon(x, y, -1, 'dirt_path')
    for k, (nom, x, y, n) in enumerate(CASAS): coloca(M, nom, x, y, n, sin=sin if k == 0 else ())
    for x, y in FAROLAS: farola(M, x, y); M.b.setdefault((x, y, -1), ('grass_block', {'snowy': 'false'}))
    ocupa = lambda x, y: any((x, y, z) in M.b for z in (-1, 0, 1, 2))
    prado(M, rnd, lambda x, y: False if abs(y) < 18 and -28 < x < 18 or abs(y) < 5 else True, 44, arboles, 900, 26)
    for x, y in FAROLAS: M.quita(x, y, 4)
    for (x, y, z), (b, _) in list(M.b.items()):
        if z == -1: M.b.setdefault((x, y, -2), ('dirt', {}))
        if z == 0 and b == 'short_grass' and M.b.get((x, y, -1), ('',))[0] != 'grass_block': M.quita(x, y, 0)
    return M
