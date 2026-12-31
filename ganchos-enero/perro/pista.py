# Pista de sonido del perro que espera. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
de = lambda p, k, fin=False: T[k][1 if fin else 0] - P[p][0]     # segundo del plano p en que empieza (o acaba) la frase k
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def pisa(p, cada, t1, db=-9, t0=.05, tn=1.):
    t = t0
    while t < t1: ev(p, t, 'dig_grass%d' % rng.integers(1, 4), db, tn * rng.uniform(.9, 1.1), rng.uniform(-.2, .2), .22); t += cada
def tierra(p, t, n, db, dur=.6): [ev(p, t + dur * rng.uniform(0, 1), 'dig_gravel%d' % rng.integers(1, 4), db - 4 * rng.uniform(0, 1), rng.uniform(.8, 1.4), rng.uniform(-.6, .6)) for _ in range(n)]
def prado(p, db=-20): soplo(p, 0, d[p] + .1, 380, 520, db)

# 1 le mandas quieto; la grava cede y caes mientras el se asoma
prado('p01'); ev('p01', .02, 'wolf_panting', -8, 1., .1); c = .42; [ev('p01', c - .24 + .08 * k, 'step_gravel%d' % (1 + k), -10 + 2 * k, .9) for k in range(3)]; ev('p01', c, 'dig_gravel1', 2, .7); ev('p01', c + .05, 'dig_gravel2', -2, .8); grave('p01', c, 105, 30, .9, 2); tierra('p01', c, 8, -8, .8); soplo('p01', c, d['p01'] - c, 260, 3400, -3); ev('p01', c + .20, 'wolf_whine', 0, 1.)
# 2 el golpe y la pantalla de muerte
ev('p02', 0, 'damage_fallbig', 3, .8); grave('p02', 0, 115, 24, 1.3, 4); ev('p02', .02, 'damage_hit2', -2, .8); ev('p02', d['p02'] - .16, 'random_click', 2, 1.)
# 3 despiertas lejisimos
ev('p03', 0, 'step_cloth1', -4, .8); soplo('p03', 0, .45, 2600, 500, -4); grave('p03', .06, 85, 34, .7, -3); ev('p03', .10, 'dig_cloth1', -4, .8)
# 4 y 5 el, solo
prado('p04'); prado('p05'); ev('p04', .25, 'wolf_panting', -8, 1., 0, d['p04'] - .3, sale=.15); ev('p05', .30, 'wolf_whine', -1, .95)
# 6 el chat de noche
soplo('p06', 0, d['p06'], 180, 420, -15); [ev('p06', .30 + .13 * k, 'random_wood_click', -19, 1.5 + .1 * (k % 3)) for k in range(4)]
# 7 casi se cae
a = d['p07'] * .42; soplo('p07', 0, a, 200, 900, -12); tierra('p07', a, 12, -3, .5); grave('p07', a, 95, 28, 1.0, 0); ev('p07', a + .06, 'wolf_whine', 1, 1.12); m = de('p07', 5) + (de('p07', 5, True) - de('p07', 5)) * .62; ev('p07', m, 'random_pop', 2, .7); grave('p07', m, 70, 30, 1., 0); [late('p07', m + .15 + .4 * k, -3) for k in range(3)]
# 8 cuarenta noches
n = 7
for j in range(1, 2 * n): u = d['p08'] / 1.02 * (1 - (1 - j / (2 * n)) ** (1 / 3)); ev('p08', u, 'random_wood_click', -7, 1.2 - .05 * (j % 2) * 4); soplo('p08', max(0, u - .08), .20, 500, 1800, -13, (-.4, .4)[j % 2])
soplo('p08', 0, d['p08'], 2200, 240, -12)
# 9 y 10 el recuerdo
soplo('p09', .1, d['p09'], 240, 2400, -9); [nota('p09', .25 + .16 * k, s, -9) for k, s in enumerate((3, 6, 10, 15))]; grave('p10', 0, 80, 34, 1., -4); prado('p10'); ev('p10', .35, 'wolf_bark1', -4, 1.); [nota('p10', 0, s, -9) for s in (3, 10, 18)]
# 11 y 12 hacia el sol
pisa('p11', math.pi / 11, d['p11'], -5); prado('p11'); pisa('p12', .20, .40, -5); prado('p12'); [late('p12', .45 + .5 * k, -5, .9) for k in range(int(max(0, d['p12'] - .45) / .5))]
# 13 el fondo
soplo('p13', 0, d['p13'], 2000, 160, -5); ev('p13', d['p13'] * .45, 'cave_cave7', -12, 1., 0, d['p13'] * .6, sale=.3); grave('p13', d['p13'] * .55, 70, 28, 1.2, -4)
# 14 congelado
grave('p14', 0, 100, 26, 1.4, 1); nota('p14', 0, 15, -5, 'note_icechime'); nota('p14', .06, 22, -8, 'note_icechime'); soplo('p14', 0, .5, 3200, 500, -8); soplo('p14', .5, d['p14'] - .5, 150, 210, -14)
# 15 y 16 la mano; el instante vuelve atras, la grava sube a su sitio, y vuelta a empezar
ev('p15', .15, 'step_cloth2', -8, .8); ev('p15', .50, 'step_grass1', -8, .8); ev('p16', .15, 'wolf_whine', -5, .9); soplo('p16', d['p16'] * .25, d['p16'] * .72, 200, 2800, -5); tierra('p16', d['p16'] * .45, 5, -11, 1.3); [ev('p16', d['p16'] * .97 - .09 * k, 'dig_gravel%d' % (1 + k), -5 - 2 * k, 1.2) for k in range(3)]

# musica: FIN = desde donde sube
FIN = P['p11'][0]; musica(0, TOT, 221. - P['p12'][0], 0, .02, .06)          # la cancion llega arriba cuando lo ves
