# Pista de sonido de la aldea de los pasos. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def arpegio(p, a, L, db=-11, cada=.16): [nota(p, a + cada * k, s, db - (k % 2)) for k, s in enumerate(L) if a + cada * k < d[p] + .2]
def pisa(p, v, n0=0, db=-6, tn=1., sube=0., a=0., b=None, ev_=True):
    """Un paso y una nota por ano: la nota sube (o baja) con la edad."""
    for k, t in enumerate(np.arange(a, (b or d[p]) - .02, 1 / v)): ev(p, t, 'step_gravel%d' % (1 + k % 2), db, tn, (-.15, .15)[k % 2], .12); nota(p, t, n0 + sube * k, db - 8, 'note_hat') if 0 else ev(p, t, 'random_wood_click', db - 7, 1. * 2 ** ((n0 + sube * k) / 12), 0, .05)
def patitas(p, a, b, db=-11, cada=.08): [ev(p, t, 'chicken_step%d' % (1 + k % 2), db, 1.2, .25, .07) for k, t in enumerate(np.arange(a, b, cada))]
def cruje(p, t, db=-8): ev(p, t, 'random_wood_click', db, .55, 0, .07); ev(p, t + .05, 'random_wood_click', db - 2, .48, 0, .07)

# 1 a 3 la carrera; todos quietos; la tienes, y la barba cae
ev('p01', 0, 'chicken_hurt1', -4, 1.1, .2, .4); pisa('p01', 5.5, 0, -5, 1., .5); patitas('p01', 0, d['p01']); ev('p01', .7, 'chicken_hurt2', -9, 1.2, .25, .35)
pisa('p02', 5.5, 5, -7, .95, .35); ev('p02', .3, 'chicken_say1', -10, 1.2, .1, .3); [ev('p02', t, 'villager_hit%d' % k, -13, 1.2, pan, .25) for t, k, pan in ((.25, 1, -.5), (.6, 2, .5))]
ev('p03', .02, 'chicken_hurt1', -4, 1.05, .3, .4); tela('p03', .05, -6, .9); ev('p03', .1, 'random_pop', -8, .8); soplo('p03', .62, .3, 1200, 300, -6); tela('p03', .80, -2, .6); cruje('p03', .95, -5); [tela('p03', t, -17, 2., .3) for t in np.arange(.2, d['p03'] - .1, .13)]
# 4 y 5 noventa; la lapida
cruje('p04', .1, -6); cruje('p04', .32, -8); nota('p04', .05, 3, -10); nota('p04', .25, -2, -10); nota('p04', .5, -9, -9)
ev('p05', .20, 'bell_bell_use01', -8, .55, -.2, 1.4, sale=.4); [ev('p05', t, 'dig_gravel%d' % k, -8, .8, -.4, .2) for t, k in ((.25, 1), (.62, 2))]; grave('p05', .2, 60, 34, .9, -5)
# 6 a 8 el cerdo
ev('p06', .03, 'pig_say1', -3, 1.15, .1, .4); pisa('p06', 7, 0, -5, 1.25, .4); ev('p06', .9, 'pig_say2', -8, 1.25, .1, .35)
[ev('p07', t, 'step_gravel%d' % (1 + k % 2), -6 - k * .4, 1.1 - .05 * k, 0, .14) for k, t in enumerate((.0, .15, .31, .50, .74)) if t < d['p07']]; ev('p07', .45, 'pig_say2', -5, .72, .1, .6)
[ev('p08', t, 'random_door_open', -12, 1.7 - .2 * (k % 2), .2, .22, sale=.08) for k, t in enumerate(np.arange(.1, d['p08'] - .2, .75))]; ev('p08', .35, 'pig_say1', -6, .6, .2, .7); arpegio('p08', .05, (7, 4, 0), -12, .22)
# 9 y 10 el secreto
tela('p09', .05, -9, 1.); ev('p09', .15, 'villager_idle2', -11, .75, .2, .6); cruje('p09', .45, -10)
ev('p10', .55, 'random_orb', -12, .7, 0, .4); tela('p10', .15, -12, 1.4); tela('p10', .5, -12, 1.5)
# 11 a 14 marcha atras
pisa('p11', 6, 12, -5, 1., -.5); ev('p11', .05, 'villager_hit1', -12, 1.1, .5, .3)
pisa('p12', 6.5, 8, -5, 1.05, -.5); soplo('p12', 0, d['p12'], 300, 1200, -9)
pisa('p13', 6, 2, -5, 1.1, -.5, 0, .24); soplo('p13', .1, .4, 400, 1800, -6); ev('p13', .14, 'random_levelup', -11, 1.4, 0, .7, sale=.2); ev('p13', min(.64, d['p13'] - .05), 'step_gravel1', -4, .8, 0, .2)
pisa('p14', 4.2, 0, -5, 1.15, -.5); [ev('p14', t, 'dig_wood%d' % (1 + k % 3), -11, 2.1, (-.4, .4)[k % 2], .05) for k, t in enumerate(np.arange(.05, d['p14'] * .55, math.pi / 15))]; ev('p14', d['p14'] * .6, 'villager_hit2', -8, 1., -.4, .4); ev('p14', d['p14'] * .68, 'villager_hit4', -9, 1.15, .4, .4)
# 15 a 17 nueve, cuatro, oh no
pisa('p15', 4., -2, -4, 1.3, -1.); pisa('p16', 3.5, -6, -4, 1.5, -1.); ev('p17', .02, 'random_pop', -4, .9, 0, .2); grave('p17', .05, 85, 36, .6, -5); nota('p17', .45, 0, -9); nota('p17', .6, -4, -9)
# 18 a 21 el bebe, nadie se mueve, y la gallina
[ev('p18', t, 'villager_hit%d' % k, -11, 1. + .1 * k, pan, .3) for t, k, pan in ((.05, 1, -.5), (.2, 2, .5), (.35, 3, 0))]; ev('p18', .55, 'chicken_say3', -16, 2.2, 0, .25)
late('p19', .05, -6); late('p19', .62, -5, 1.05) if d['p19'] > .8 else None; late('p19', 1.15, -4, 1.1) if d['p19'] > 1.3 else None
patitas('p20', 0, d['p20'] * .8, -9, .11); ev('p20', .12, 'chicken_say2', -7, 1.05, -.4, .4)
ev('p21', .0, 'chicken_hurt1', -4, 1.1, .2, .4); pisa('p21', 6, -8, -4, 1.3, .7); patitas('p21', 0, d['p21']); ev('p21', .3, 'villager_no1', -8, 1.3, -.4, .5); ev('p21', .45, 'villager_no2', -9, 1.2, .4, .5)

# musica, siempre sonando: con la carrera; baja al ver la barba; vuelve con el cerdo y baja cuando se jubila; vuelve marcha atras y baja en "oh no"; vuelve con la gallina
def seguida(s0, L, baja=-7):
    """Una sola cancion de principio a fin, sin cortes: entera en los tramos L y mas bajita en el resto."""
    x = lee(A.musica, s0, TOT); t = np.arange(len(x)) / SR; e = np.where(np.any([(t >= a) & (t < b) for a, b in L], 0), 0., baja); w = np.hanning(int(.24 * SR)); e = np.convolve(np.pad(e, len(w), 'edge'), w / w.sum(), 'same')[len(w):-len(w)]; pon(0, x * 10 ** (e / 20)[:, None], 0, bus=MU)
seguida(0, [(0, P['p03'][0] + .62), (P['p06'][0], P['p07'][0] + .6), (P['p11'][0], P['p17'][0]), (P['p21'][0], TOT)])
FIN = P['p21'][0]
