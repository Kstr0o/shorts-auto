# Pista de sonido de la aldea de los cerdos. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def arpegio(p, a, L, db=-11, cada=.16): [nota(p, a + cada * k, s, db - (k % 2)) for k, s in enumerate(L) if a + cada * k < d[p] + .2]
def trote(p, v, db=-7, tn=1.1, a=0., b=None): [ev(p, t, 'step_gravel%d' % (1 + k % 2), db - (k % 2), tn, (-.15, .15)[k % 2], .12) for k, t in enumerate(np.arange(a, (b or d[p]) - .02, 1 / v))]
def masca(p, a, b, db=-7, cada=.16): [ev(p, t, 'random_eat%d' % (1 + k % 2), db, 1.1, 0, .14) for k, t in enumerate(np.arange(a, b, cada))]
def caen(p, a, n, cada, db=-7, t0=0): [(ev(p, a + cada * k, 'random_pop', db - 2, 1. + .06 * k, .2, .08), nota(p, a + cada * k, t0 + (0, 2, 4, 5, 7, 9, 11, 12, 14, 16)[k], db - 5)) for k in range(n)]

# 1 a 4 el paseo y la silla
trote('p01', 7); ev('p01', .02, 'pig_say1', -4, .95, .2, .5); ev('p01', .1, 'chain_step1', -14, 1.6, -.2, .2)
trote('p02', 6.4, -9, 1.); ev('p02', .15, 'villager_idle2', -11, 1.15, -.4, .4); ev('p02', .5, 'villager_idle3', -12, 1.2, .5, .4); ev('p02', .3, 'pig_say2', -11, .7, 0, .5)
ev('p03', .02, 'random_door_open', -9, 1., .3, .3); tela('p03', .12, -6, .9); ev('p03', .35, 'pig_say2', -6, 1.1, .2, .5); nota('p03', .55, 0, -11); nota('p03', .72, -4, -11)
ev('p04', .12, 'armor_equip_generic2', -2, .8, 0, .5); tela('p04', .12, -2, .6); grave('p04', .12, 100, 42, .4, -3); ev('p04', .15, 'villager_hit2', -7, 1.05, 0, .4)
# 5 y 6 la zanahoria
soplo('p05', .05, .3, 900, 2200, -10); [ev('p05', t, 'random_wood_click', -15, 1.5 - .2 * (k % 2), 0, .05) for k, t in enumerate(np.arange(.3, d['p05'] - .1, .52))]; [nota('p05', .55 + .18 * k, s, -12) for k, s in enumerate((0, 4, 7)) if .55 + .18 * k < d['p05']]
trote('p06', 13, -5, 1.25); ev('p06', .03, 'pig_say1', -4, 1.25, 0, .4); soplo('p06', 0, d['p06'], 500, 1500, -11); [ev('p06', t, 'villager_hit%d' % k, -10, 1.15, pan, .3) for t, k, pan in ((.18, 1, -.6), (.32, 3, .6)) if t < d['p06']]
# 7 a 9 Kevin
masca('p07', .05, d['p07'] - .05); [ev('p07', t, 'random_pop', -13, .8 + .1 * (k % 3), .2, .08) for k, t in enumerate(np.arange(.15, d['p07'] - .05, .19))]
[tela('p08', t, -9, 1.7) for t in np.arange(.02, d['p08'] - .05, .13)]; [ev('p08', t, 'step_gravel%d' % (1 + k % 2), -9, 1.4, -.3, .08) for k, t in enumerate(np.arange(.05, d['p08'] - .05, .2))]; ev('p08', .2, 'cat_purr1', -13, 1., 0, .9)
ev('p09', .24, 'random_pop', -4, 1., 0, .15); ev('p09', .26, 'note_bell', -11, .9, 0, .6); ev('p09', .8, 'random_wood_click', -14, .7, 0, .06)
# 10 a 12 el mercado
ev('p10', .03, 'bell_bell_use01', -9, 1.05, -.3, 1.); [ev('p10', t, 'pig_say%d' % k, db, tn, pan, .5) for t, k, db, tn, pan in ((.25, 1, -9, .8, .6), (.5, 2, -10, 1.25, -.6), (.85, 1, -12, 1.1, .1)) if t < d['p10'] - .1]
caen('p11', .28, 9, .115); ev('p11', .05, 'pig_say2', -9, .7, -.5, .4)
ev('p12', .06, 'random_anvil_land', -10, .8, 0, .35, 1800); grave('p12', .06, 90, 40, .5, -3)
# 13 a 15 el establo
[ev('p13', t, 'liquid_splash', -19, 1.8, pan, .18) for t, pan in ((.1, -.3), (.45, .3), (.8, -.2), (1.1, .2)) if t < d['p13'] - .1]; ev('p13', .1, 'villager_no1', -8, 1.25, 0, .6); ev('p13', .75, 'villager_no3', -9, 1.3, 0, .6) if d['p13'] > 1. else None
ev('p14', .1, 'villager_no2', -12, 1.3, 0, .5); soplo('p14', .42, .45, 5200, 6800, -11, .5); [ev('p14', t, 'horse_breathe1', -17, .8, -.5, .7) for t in (.1, 1.2) if t < d['p14'] - .3]
ev('p15', .12, 'fence_gate_open1', -3, .8, 0, .6); soplo('p15', .15, .7, 260, 900, -9); grave('p15', .3, 70, 40, .8, -8)
# 16 a 18 diez
trote('p16', 9, -7, 1.1, 0, .45); ev('p16', .2, 'pig_say1', -3, 1.05, 0, .5); ev('p16', .7, 'horse_breathe1', -10, 1.5, 0, .5)
caen('p17', .28, 10, .035, -6, 2); ev('p17', .24, 'random_levelup', -13, 1.3, 0, .7, sale=.2); ev('p17', .35, 'pig_say2', -7, .7, .4, .5)
tela('p18', .08, -3, .7); grave('p18', .08, 70, 40, .4, -6); tela('p18', .55, -12, .8); ev('p18', .25, 'pig_say2', -12, .75, .2, .6)
# 19 a 21 tu tuviste un cerdo
grave('p19', .5, 62, 32, 1., -3); soplo('p19', .3, max(.3, d['p19'] - .2), 300, 1700, -10); late('p19', .5, -6)
arpegio('p20', .0, (12, 7, 4, 0), -10, .09); trote('p20', 9, -10, 1.5); ev('p20', .3, 'pig_say1', -8, 1.6, .2, .35); ev('p20', .9, 'pig_say2', -10, 1.6, .2, .35) if d['p20'] > 1.2 else None
trote('p21', 6, -12, 1.4); ev('p21', .6, 'pig_say2', -7, 1.45, .3, .6); nota('p21', .78, 3, -9); nota('p21', .98, -2, -9); nota('p21', 1.18, -9, -8)
# 22 a 24 la silla la llevas tu
trote('p22', 8, -7, 1.05); ev('p22', .2, 'chicken_say1', -19, 1., -.6, .5)
ev('p23', .22, 'armor_equip_generic2', -5, .9, 0, .5); tela('p23', .24, -6, .7); ev('p23', .5, 'pig_say2', -7, .85, .3, .6)
trote('p24', 7); ev('p24', .05, 'pig_say1', -4, .95, .2, .5)

# musica: con el paseo; baja en la noche y al recordar; vuelve por la manana
def seguida(s0, L, baja=-7):
    """Una sola cancion de principio a fin, sin cortes: entera en los tramos L y mas bajita en el resto."""
    x = lee(A.musica, s0, TOT); t = np.arange(len(x)) / SR; e = np.where(np.any([(t >= a) & (t < b) for a, b in L], 0), 0., baja); w = np.hanning(int(.24 * SR)); e = np.convolve(np.pad(e, len(w), 'edge'), w / w.sum(), 'same')[len(w):-len(w)]; pon(0, x * 10 ** (e / 20)[:, None], 0, bus=MU)
seguida(18.58, [(0, P['p12'][0]), (P['p17'][0], P['p19'][0]), (P['p22'][0], TOT)])
FIN = P['p24'][0]
