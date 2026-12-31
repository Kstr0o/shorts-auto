# Pista de sonido de la leyenda de los ojos blancos. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
de = lambda p, k, fin=False: T[k][1 if fin else 0] - P[p][0]     # segundo del plano p en que empieza (o acaba) la frase k
def toc(p, t, db=0., pan=0.):
    """Un golpe con la mano en el cristal."""
    ev(p, t, 'dig_wood%d' % rng.integers(1, 4), -5 + db, 1.35, pan, .16); ev(p, t, 'random_glass%d' % rng.integers(1, 3), -19 + db, .55, pan, .10, 1800); grave(p, t, 130, 62, .22, -8 + db)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def bosque(p, db=-17): ev(p, 0, 'fire_fire', db, .8, .3, d[p] + .05, 2400, .05)

# 1 y 2 un golpe con las dos manos en la ventana y se queda clavado; luego otro
def palmas(p, t, db): toc(p, t, db, -.3); toc(p, t + .015, db - 2, .3)
g = d['p01'] * .70; bosque('p01'); [ev('p01', .02 + .21 * k, 'dig_cloth1', -16, 1.4) for k in range(3)]; soplo('p01', .1, g - .1, 160, 1400, -10); palmas('p01', g, 4); grave('p01', g, 95, 32, .8, 0); ev('p01', g + .02, 'random_break', -20, .6); [late('p01', .10 + .40 * k, -8) for k in range(3)]
palmas('p02', .46, 3); grave('p02', .46, 90, 36, .7, -2); soplo('p02', 0, d['p02'], 200, 1200, -12); [late('p02', .06 + .40 * k, -7) for k in range(3) if k != 1]
# 3 la misma cara
soplo('p03', 0, .35, 700, 2600, -10); nota('p03', .30, 0, -8, 'note_icechime'); nota('p03', .30, 1, -10, 'note_icechime'); ev('p03', .25, 'cave_cave14', -13, 1., 0, d['p03'], sale=.3)
# 4 la lista pasa como una ruleta y se para
c = de('p04', 3, True) * .56; n = 25; [ev('p04', c * (1 - (1 - k / n) ** (1 / 3)), 'random_click', -13 + 4 * k / n, 1.5 - .5 * k / n) for k in range(n)]; soplo('p04', 0, c, 2600, 400, -11); grave('p04', c, 100, 30, 1.1, 0); ev('p04', c, 'random_anvil_land', -13, .6); ev('p04', c + .05, 'cave_cave6', -11, .9, 0, d['p04'] - c, sale=.3); soplo('p04', c + .35, d['p04'] - c - .35, 180, 1500, -8)
# 5 sigue ahi
palmas('p05', .05, 2); bosque('p05'); soplo('p05', .4, d['p05'] - .4, 160, 1000, -12); [late('p05', .45 + .42 * k, -7) for k in range(int((d['p05'] - .45) / .42))]
# 6 las antorchas
[(ev('p06', t, 'random_fizz', -8, .9 + .08 * k, (-.3, .3, -.2, .2)[k]), grave('p06', t, 85 - 10 * k, 34, .6, -6 + 1.5 * k)) for k, t in enumerate(de('p06', 5) + (de('p06', 5, True) - de('p06', 5)) * q for q in (.18, .46, .66, .90))]; ev('p06', 0, 'fire_fire', -10, 1., 0, max(.3, de('p06', 5, True) * .9), None, .05)
# 7 dentro: a oscuras y, al volver la luz, el golpe
k = d['p07'] * .45; ev('p07', .02, 'cave_cave1', -8, 1.15, 0, d['p07'] + .2, sale=.3); soplo('p07', 0, k, 160, 2600, -7); grave('p07', k, 110, 26, 1.1, 3); ev('p07', k, 'random_anvil_land', -14, .55); [late('p07', .12 + .33 * j, -3) for j in range(int(d['p07'] / .33))]
# 8 borrar el mundo
k = d['p08'] - .30; ev('p08', k, 'random_click', 2, 1.); grave('p08', k, 90, 34, .5, -5); soplo('p08', 0, k, 300, 1500, -14); [late('p08', .05 + .36 * j, -8) for j in range(int(k / .36))]
# 9 se deshace
ev('p09', 0, 'random_explode2', -4, .7); grave('p09', 0, 100, 26, 1.4, 1); soplo('p09', 0, d['p09'] + .3, 300, 3200, -4); t = .05
while t < d['p09']: ev('p09', t, ('dig_wood%d', 'dig_stone%d', 'dig_gravel%d')[int(rng.integers(0, 3))] % rng.integers(1, 4), -11, rng.uniform(.7, 1.3), rng.uniform(-.7, .7)); t += .055
# 10 y 11 el vacio
a = d['p10'] * .5; ev('p10', a, 'dig_grass1', -3, .8); ev('p10', a + .02, 'random_pop', -6, .6); soplo('p10', a, .8, 1800, 200, -7); ev('p11', d['p11'] * .20, 'beacon_ambient', -9, .7, 0, d['p11'], sale=.2); grave('p11', d['p11'] * .5, 95, 28, 1.1, 0); nota('p11', d['p11'] * .5, 0, -6, 'note_icechime'); nota('p11', d['p11'] * .5, 6, -8, 'note_icechime')
# 12 y 13 la fila
soplo('p12', 0, d['p12'], 1800, 200, -6); grave('p12', 0, 80, 30, 1.2, -3); ev('p12', .1, 'cave_cave7', -12, .9, 0, d['p12'], sale=.3); k = d['p13'] * .30; ev('p13', k, 'random_pop', 0, .8); grave('p13', k, 90, 32, .8, -3); nota('p13', k + .02, -5, -7, 'note_icechime')
# 14 y 15 la ventana encendida y otra vez
t = .12
while t < d['p14']: ev('p14', t, 'dig_grass%d' % rng.integers(1, 4), -12, 1.1, rng.uniform(-.2, .2), .2); t += .314
bosque('p14', -19); t = .05
while t < d['p15'] * .7: ev('p15', t, 'dig_grass%d' % rng.integers(1, 4), -7, 1.2, 0, .2); t += .20
soplo('p15', 0, d['p15'] + .05, 250, 3000, -6)

# musica: FIN = desde donde sube
FIN = P['p09'][0]; musica(0, TOT, max(0, 85. - FIN), 0, .02, .06)          # el golpe de la cancion (segundo 85) cae cuando se deshace el mundo
