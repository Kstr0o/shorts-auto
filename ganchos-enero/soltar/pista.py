# Pista de sonido de la aldea donde no puedes soltar lo que agarras. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def alas(p, a, b, db=-10, paso_=.068):
    t = a
    while t < b: tela(p, t, db + 2 * math.sin(t * 9), 1.7); t += paso_
def pasos_(p, a, b, db=-12, paso_=.26, tn=1.1, que='step_gravel', n=3):
    t = a
    while t < b: ev(p, t, '%s%d' % (que, rng.integers(1, n + 1)), db, tn, 0, .16); t += paso_
def chispea(p, a, b, db=-9): soplo(p, a, b - a, 5200, 6800, db); [ev(p, a + k * .09, 'random_click', db - 9, 2.2 + .3 * (k % 3), 0, .05) for k in range(int((b - a) / .09))]
def motor(p, a, b, db=-5): soplo(p, a, b - a, 900, 1500, db); soplo(p, a, b - a, 160, 260, db + 1)

# 1 y 21 los dos tirando y la gallina, aleteando
def tira(p, a, b): alas(p, a, b, -13); [(tela(p, t, -9, .8), ev(p, t + .05, 'step_gravel%d' % rng.integers(1, 4), -8, .9, 0, .2)) for t in np.arange(a + .04, b, .42)]
alas('p01', 0, d['p01'], -14); pasos_('p01', .04, d['p01'], -9, .13, .9); ev('p01', .02, 'pig_say2', -6, 1.35); ev('p01', d['p01'] * .48, 'mob_chicken_hurt1', -11, 1.05, -.2); ev('p01', d['p01'] * .75, 'pig_say1', -11, 1.5)
# 2 el portazo andante
k = d['p02'] * .42; soplo('p02', k - .16, .22, 400, 1800, -8); ev('p02', k, 'random_door_close', -3, 1.1); ev('p02', k, 'dig_wood2', -4, .8); grave('p02', k, 130, 50, .35, -4); ev('p02', k + .06, 'villager_hit1', -9, 1., .3)
# 3 el yunque a rastras
[(ev('p03', t, 'dig_gravel%d' % (1 + i % 2), -5, .6, 0, .35), grave('p03', t, 70, 40, .3, -9)) for i, t in enumerate(np.arange(.06, d['p03'], .38))]; ev('p03', .12, 'villager_no2', -13, .8)
# 4 y 5 nueve anos sin tocar nada
pasos_('p04', .02, d['p04'], -10, .285); [soplo('p04', d['p04'] * q, .22, 500, 1300, -13) for q in (.18, .50, .80)]; [ev('p04', d['p04'] * q, 'villager_idle%d' % (1 + i), -15, 1.1, (-.3, .3, -.3)[i], .4) for i, q in enumerate((.1, .42, .72))]
k = d['p05'] * .32; ev('p05', k, 'dig_snow1', -4, .8); [ev('p05', k + .07 + .10 * i, 'dig_cloth%d' % (1 + i % 4), -11, 2., 0, .08) for i in range(max(1, int(d['p05'] * .28 / .10)))]; ev('p05', d['p05'] * .66, 'random_pop', -8, .8)
# 6 y 7 el tropezon y la mano
k = d['p06'] * .34; pasos_('p06', .02, k, -9, .26); ev('p06', k, 'random_anvil_land', -6, 1.25, 0, .8); grave('p06', k, 120, 40, .5, -2); soplo('p06', k + .05, d['p06'] - k, 1400, 300, -10); [tela('p06', k + .12 + .13 * i, -12, 1.4) for i in range(int((d['p06'] - k) / .13))]
k = d['p07'] * .46; soplo('p07', 0, k, 300, 1500, -9); ev('p07', k, 'dig_wood1', -3, 1.3); tela('p07', k, -4, 1.); chispea('p07', k, d['p07'], -15)
# 8 y 9 encendido
chispea('p08', 0, d['p08'], -12); nota('p08', .10, 3, -9); nota('p08', .22, -3, -9); ev('p08', d['p08'] * .55, 'villager_no3', -15, 1.8, -.3); chispea('p09', 0, d['p09'], -9); late('p09', .10, -6); late('p09', .10 + d['p09'] * .42, -4)
# 10 a 12 arriba
ev('p10', .08, 'random_explode2', -4, 1.4, 0, .8); grave('p10', .08, 150, 30, .9, 0); motor('p10', .08, d['p10'], -5); soplo('p10', .1, d['p10'] - .1, 500, 3000, -7)
k = d['p11'] * .36; ev('p11', .04, 'mob_chicken_say1', -12, .85); grave('p11', max(0, k - .2), 60, 90, .2, -8); ev('p11', k, 'random_break', -1, .7); ev('p11', k, 'dig_wood3', -1, .6); grave('p11', k, 120, 34, .6, 0); ev('p11', k + .10, 'mob_chicken_hurt2', -4, 1.1); motor('p11', k, d['p11'], -8)
motor('p12', 0, d['p12'], -9); soplo('p12', 0, .5, 2600, 600, -8); alas('p12', .2, d['p12'], -15); [nota('p12', .12 + .10 * k, (0, 4, 7, 12, 16)[k], -12) for k in range(5)]
# 13 se apaga: silencio y viento
k = d['p13'] * .36; [ev('p13', q * k, 'random_fizz', -11, 1.5 + .3 * i, 0, .12) for i, q in enumerate((.05, .45, .80))]; soplo('p13', k, .6, 3000, 500, -9); ev('p13', k + .05, 'dig_gravel3', -12, 1.6); soplo('p13', k, d['p13'] - k, 380, 420, -17); ev('p13', d['p13'] * .84, 'mob_chicken_say3', -9, .95, .1)
# 14 a 16 caeis
soplo('p14', 0, d['p14'], 400, 1800, -5); alas('p14', 0, d['p14'], -16); soplo('p15', 0, d['p15'], 900, 1100, -9); alas('p15', 0, d['p15'], -14, .09); nota('p15', d['p15'] * .45, 7, -10); nota('p15', d['p15'] * .45 + .14, 12, -10); ev('p15', d['p15'] * .68, 'mob_chicken_say1', -10, 1.1, .3)
k = d['p16'] * .40; soplo('p16', 0, d['p16'], 900, 800, -11); tela('p16', k, -2, .9); ev('p16', k, 'mob_chicken_hurt1', -3, 1.2); alas('p16', k + .1, d['p16'], -9)
# 17 y 18 el tiron y la bajada
soplo('p17', .10, .5, 1800, 260, -5); grave('p17', .16, 110, 50, .5, -3); tela('p17', .16, -3, .7); alas('p17', .16, d['p17'], -9); [nota('p17', .30 + .11 * k, (0, 3, 7, 12, 15, 19)[k], -11) for k in range(6)]
alas('p18', 0, d['p18'], -11); [ev('p18', .2 + .45 * i, 'villager_idle%d' % (1 + i % 3), -17, 1.2 + .1 * (i % 3), (-.3, .3, 0)[i % 3], .4) for i in range(max(1, int((d['p18'] - .3) / .45)))]; ev('p18', d['p18'] * .5, 'mob_chicken_say2', -11, 1.)
# 19 y 20 la mano
tela('p19', .14, -10, 1.); ev('p19', .06, 'step_gravel2', -9, 1.); ev('p19', d['p19'] * .45, 'villager_idle2', -12, 1.05); ev('p19', d['p19'] * .7, 'mob_chicken_say3', -14, 1.1, .3)
k = d['p20'] * .42; tela('p20', k, -3, .8); ev('p20', k, 'random_pop', -8, .7); grave('p20', k, 100, 60, .25, -8)
# 21 os dais cuenta y vuelta a empezar
k = d['p21'] * .30; nota('p21', k, 3, -9); nota('p21', k + .13, -3, -9); tira('p21', d['p21'] * .62, d['p21']); ev('p21', d['p21'] * .60, 'mob_chicken_say1', -9, 1.2, .2)

# musica: la subida fuerte de la cancion cae cuando despega el cohete (p10); SUBE = segundo de la cancion en que sube
SUBE = 0.; FIN = P['p10'][0] + .08; musica(0, TOT, max(0, SUBE - FIN), 0, .02, .05)
