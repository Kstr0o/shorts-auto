# Pista de sonido del enderman. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
de = lambda p, k, fin=False: T[k][1 if fin else 0] - P[p][0]     # segundo del plano p en que empieza (o acaba) la frase k
def mira(p, t, dur, db=-7, tn=1.): ev(p, t, 'endermen_stare', db, tn, 0, dur, sale=.15)
def pisa(p, cada, t1, db=-10, tn=1., t0=.05):
    t = t0
    while t < t1: ev(p, t, 'dig_grass%d' % rng.integers(1, 4), db, tn * rng.uniform(.9, 1.1), rng.uniform(-.2, .2), .22); t += cada
def coge(p, t, db=0., pan=0.): ev(p, t, 'dig_gravel%d' % rng.integers(1, 4), -6 + db, rng.uniform(.75, 1.), pan); ev(p, t + .02, 'random_pop', -12 + db, .7, pan)

# 1 y 2 cada parpadeo: un instante de silencio, el salto y un golpe grave, cada vez mas cerca
for p, bs in (('p01', (.30, .74)), ('p02', (.34, .96))):
    for k, b in enumerate(bs): j = k + 2 * (p == 'p02'); ev(p, b, 'endermen_portal', -9 + 2.5 * j, .85 + .1 * j); grave(p, b + .04, 80 + 10 * j, 30, .5, -9 + 3 * j); soplo(p, max(0, b - .05), .22, 500, 1800, -15 + 2 * j)
mira('p01', 0, d['p01'], -14); mira('p02', 0, d['p02'], -9); ev('p02', .98, 'endermen_scream2', -6, 1.05); [late('p02', .10 + .45 * k, -9) for k in range(int(d['p02'] / .45))]
# 3 y 4 la puerta, lejos; andar de espaldas
mira('p03', 0, d['p03'], -9, .9); soplo('p03', 0, d['p03'], 180, 900, -11); ev('p03', .1, 'cave_cave14', -15, 1., 0, d['p03'], sale=.3); [late('p03', .10 + .45 * k, -6) for k in range(int(d['p03'] / .45))]
pisa('p04', math.pi / 8.5, d['p04'], -7, .9); mira('p04', 0, d['p04'], -12, .9)
# 5 a 8 el creeper
q = P['p05'][0] + .30; F0 = P['p09'][0] + .05 - q; x = son('random_fuse'); n = len(x) / SR; t = 0.          # una sola mecha, de principio a fin, que sube
while t < F0: ev('p05', .30 + t, 'random_fuse', -7 + 7 * t / F0, .85 + .45 * t / F0, .15 * (1 - t / F0), min(n, F0 - t + .02), sale=.04); t += n * .82
pisa('p05', .16, .55, -9, 1.2); ev('p05', .10, 'creeper_say1', -7, .9, .4); [late('p06', .04 + .34 * k, -3, 1.1) for k in range(int(d['p06'] / .34))]; pisa('p07', .12, .36, -7, 1.2); grave('p07', .35, 80, 34, .6, -5); [late('p07', .5 + .30 * k, -4, 1.2) for k in range(int(max(0, d['p07'] - .5) / .30))]; soplo('p07', d['p07'] * .4, d['p07'] * .6 + .1, 200, 2200, -9)
soplo('p08', 0, d['p08'] + .05, 300, 4200, -4); ev('p08', .16, 'random_orb', -13, .8)
# 9 revienta, a camara lenta
[ev('p09', .05, 'random_explode%d' % k, 3 - 2 * j, (.78, .6)[j]) for j, k in enumerate((1, 3))]; grave('p09', .05, 120, 22, 1.8, 4); ev('p09', .25, 'random_explode2', -8, .42, 0, d['p09'], 900, .4); soplo('p09', .25, d['p09'] - .2, 2600, 260, -8)
# 10 entras volando
ev('p10', .06, 'random_break', 0, .7); ev('p10', .06, 'dig_wood1', -1, .7); ev('p10', .07, 'random_door_open', -3, .8); grave('p10', .06, 100, 30, .9, 0); ev('p10', .52, 'damage_fallbig', -2, .9); grave('p10', .52, 90, 34, .5, -4); [ev('p10', .30 + .08 * k, 'dig_gravel%d' % (1 + k % 3), -15, 1.1, rng.uniform(-.5, .5)) for k in range(6)]
# 11 portazo
b = d['p11'] * .60; pisa('p11', .10, b, -7, .9); ev('p11', max(0, b - .55), 'endermen_scream3', -4, 1.); ev('p11', b - .02, 'random_door_close', 3, .85); ev('p11', b, 'dig_wood2', 0, .55); grave('p11', b, 110, 30, .8, 1)
# 12 empuja y luego mira la pared
[(ev('p12', t, 'dig_wood%d' % k, -3, .6), grave('p12', t, 90, 36, .35, -6)) for k, t in ((1, .12), (3, .50))]; mira('p12', d['p12'] * .42, d['p12'] * .58, -9, .75); ev('p12', d['p12'] * .42, 'endermen_idle1', -5, .8)
# 13 saca un bloque
a = d['p13'] * .34; coge('p13', a, 6); arrastre('p13', a - .05, .40, -5); grave('p13', a, 85, 30, .8, -2); ev('p13', a + .55, 'endermen_idle3', -2, .85); mira('p13', a + .40, d['p13'] - a - .40, -8, .85)
# 14 son siete y no paran
n = 18; [coge('p14', t, -1, rng.uniform(-.6, .6)) for j in range(n) for t in [(d['p14'] * .92 + .3) * j / n - .45] if t > 0]; [ev('p14', .15 + .42 * k, 'endermen_idle%d' % (1 + k % 5), -7, rng.uniform(.75, 1.05), (-.5, .5, -.2, .3)[k % 4]) for k in range(int(d['p14'] / .42))]; grave('p14', 0, 80, 30, 1.2, -3); soplo('p14', 0, d['p14'], 200, 900, -12)
# 15 se cae la fachada y se te echa encima
[coge('p15', .03 + .045 * k, 1, rng.uniform(-.6, .6)) for k in range(6)]; grave('p15', .05, 95, 30, .9, -1); pisa('p15', .12, d['p15'], -6, .9); ev('p15', max(0, d['p15'] - .60), 'endermen_scream4', -2, 1.); soplo('p15', 0, d['p15'] + .05, 250, 3000, -5)

# musica: FIN = desde donde sube
FIN = P['p09'][0]; musica(0, TOT, 149. - FIN, 0, .02, .06)          # el golpe de la cancion cae con la explosion
