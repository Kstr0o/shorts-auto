# Pista de sonido de la aldea donde el miedo te encoge. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def encoge(p, a, b, n=3, db=-8):
    """Cada tiron de menguar: un pop cada vez mas agudo y el aire que se va."""
    for k in range(n): t = a + (b - a) * k / n; ev(p, t + .02, 'random_pop', db, .8 + .28 * k); soplo(p, t, (b - a) / n * .9, 1500 + 500 * k, 500 + 200 * k, db - 5)
def crece(p, a, b, db=-6): soplo(p, a, b - a, 180, 1500, db); grave(p, a, 44, 96, b - a, db + 1); [nota(p, a + (b - a) * k / 6, (0, 3, 7, 12, 15, 19)[k], db - 5) for k in range(6)]
def patas(p, a, b, db=-10, pan=0., paso_=.07):
    t = a
    while t < b: ev(p, t, 'mob_spider_step%d' % rng.integers(1, 5), db, 1., pan, .15); t += paso_
def hierba(p, a, b, db=-12, paso_=.1, tn=1.5):
    t = a
    while t < b: ev(p, t, 'step_grass%d' % rng.integers(1, 5), db, tn, 0, .12); t += paso_
def paso_gigante(p, t, db=0.): grave(p, t, 74, 26, .9, db); ev(p, t, 'dig_gravel1', db - 5, .5, 0, .5); ev(p, t, 'random_explode1', db - 12, .55, 0, .6)

# 1 y 2 el panadero mengua delante de la arana
encoge('p01', 0, 1.3, 4, -6); ev('p01', .05, 'mob_spider_say1', -5, .75); patas('p01', 0, 1.2, -13); ev('p01', .48, 'dig_cloth2', -9, .8)
k = d['p02'] * .42; hierba('p02', 0, k, -14, .09, 1.7); ev('p02', k, 'dig_gravel2', -3, .7, .2, .4); grave('p02', k, 110, 45, .4, -4); encoge('p02', k + .04, k + .4, 1, -10)
# 3 te ve
ev('p03', d['p03'] * .28, 'mob_spider_say3', -4, .8); grave('p03', d['p03'] * .24, 70, 40, .7, -5); patas('p03', d['p03'] * .55, d['p03'], -8)
# 4 a 7 menguas y te persigue
encoge('p04', .04, d['p04'] * .85, 3, -6); patas('p05', 0, d['p05'], -7, -.2, .055); hierba('p05', 0, d['p05'], -13, .1, 1.6); ev('p05', d['p05'] * .4, 'mob_spider_say2', -9, .9, -.3)
[ev('p06', t, 'dig_gravel%d' % (1 + i), -5, .7, (-.3, .3)[i], .3) for i, t in enumerate((.10, .5))]; late('p06', .15, -6); late('p06', .15 + d['p06'] * .5, -5); ev('p06', d['p06'] * .45, 'mob_spider_say4', -9, .6)
encoge('p07', .04, d['p07'] * .9, 3, -7); hierba('p07', 0, d['p07'], -11, .1, 1.3); soplo('p07', 0, d['p07'], 700, 200, -14)
# 8 y 9 la gallina
k = d['p08'] * .36; ev('p08', .02, 'mob_chicken_say1', -4, .55); soplo('p08', k - .2, .22, 300, 2400, -7); ev('p08', k, 'dig_grass1', 0, .6, 0, .4); grave('p08', k, 120, 34, .6, 0); hierba('p08', k + .45, d['p08'], -12, .1, 1.7)
k = d['p09'] * .5; hierba('p09', 0, k, -11, .09, 1.7); [(grave('p09', .15 + .36 * i, 80, 40, .3, -6), ev('p09', .15 + .36 * i, 'step_grass%d' % (1 + i % 3), -7, .5)) for i in range(int(d['p09'] / .36))]; ev('p09', k, 'dig_grass3', -8, 1.3); ev('p09', d['p09'] * .7, 'mob_chicken_say2', -9, .6, -.2)
# 10 y 11 el nino
soplo('p10', 0, .35, 900, 350, -14); [ev('p10', d['p10'] * .3 + .16 * i, 'villager_no1', -17, 1.9, .3, .10) for i in range(3)]; nota('p11', .08, 3, -9); nota('p11', .24, 0, -10); nota('p11', d['p11'] * .5, 7, -9); tela('p11', d['p11'] * .42, -12, 1.5)
# 12 la flor sale volando
k = d['p12'] * .24; ev('p12', k, 'dig_grass2', -1, .8, 0, .4); soplo('p12', k, .5, 300, 1900, -7); grave('p12', k, 100, 40, .6, -3); ev('p12', d['p12'] * .55, 'mob_chicken_say3', -5, .5); encoge('p12', d['p12'] * .5, d['p12'] * .8, 2, -12)
# 13 y 14 te pones delante y gritas
tela('p13', .08, -7, 1.); ev('p13', d['p13'] * .34, 'step_grass1', -5, .8); grave('p13', d['p13'] * .34, 90, 46, .4, -5)
soplo('p14', .04, d['p14'] - .04, 500, 2600, -4); grave('p14', .05, 150, 60, d['p14'], -3); ev('p14', .16, 'mob_chicken_hurt1', -4, .7, -.3); [tela('p14', .15 + .07 * i, -13, 1.7, -.3) for i in range(5)]
# 15 a 18 creces
crece('p15', .1, d['p15'] * .95, -9); crece('p16', 0, d['p16'], -8); ev('p16', .12, 'mob_chicken_hurt2', -8, 1.1, .3); k = d['p17'] * .42; patas('p17', 0, k, -8, .2, .05); ev('p17', k, 'mob_spider_death', -4, .9); paso_gigante('p17', k, -3); ev('p17', k, 'dig_wood1', -6, .6)
crece('p18', 0, d['p18'] * .9, -6); soplo('p18', 0, d['p18'], 250, 500, -12)
# 19 toda la aldea mira
soplo('p19', 0, d['p19'], 420, 300, -14); [ev('p19', .2 + .13 * i, 'villager_idle%d' % (1 + i % 3), -17, 1.5 + .1 * (i % 3), (-.3, .3, 0)[i % 3], .3) for i in range(6)]
# 20 la bota y vuelta a empezar
k = d['p20'] * .30; soplo('p20', 0, k, 300, 120, -8); paso_gigante('p20', k, 0); encoge('p20', k + .1, d['p20'], 3, -7); [ev('p20', k + .2 + .11 * i, 'villager_hit%d' % (1 + i % 3), -13, 1.2 + .15 * i, (-.4, .4)[i % 2]) for i in range(3)]

# musica: la subida fuerte de la cancion cae cuando empiezas a crecer (p15); SUBE = segundo de la cancion en que sube
SUBE = 0.; FIN = P['p15'][0] + d['p15'] * .1; musica(0, TOT, max(0, SUBE - FIN), 0, .02, .05)
