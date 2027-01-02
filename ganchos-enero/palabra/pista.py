# Pista de sonido de la aldea de una palabra al dia. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def arpegio(p, a, L, db=-11, cada=.16): [nota(p, a + cada * k, s, db - (k % 2)) for k, s in enumerate(L) if a + cada * k < d[p] + .2]
def suelta(p, t, db=-4, tn=1.): ev(p, t, 'random_pop', db, tn, 0, .15); ev(p, t + .03, 'random_wood_click', db - 6, .8, 0, .05)
def gasta(p, t, db=-9): nota(p, t, 7, db); nota(p, t + .11, 0, db)
def patas(p, a, b, db=-10, cada=.11): [ev(p, t, 'step_gravel%d' % (1 + k % 2), db, 1.4, .25, .07) for k, t in enumerate(np.arange(a, b, cada))]

# 1 a 3 la regla
suelta('p01', .0, -4, 1.1); gasta('p01', .34); [tela('p01', .5, -7, 1.3)]; [ev('p01', t, 'villager_hit%d' % k, -13, 1.1, pan, .3) for t, k, pan in ((.55, 1, -.5), (.68, 2, .5))]
[tela('p02', t, -12, 1.5, -.2) for t in np.arange(.1, d['p02'] - .1, .35)]; [ev('p02', t, 'additions_bubbles1', -15, 1.4, -.2, .4) for t in (.15, .9) if t < d['p02'] - .2]
tela('p03', .0, -8, 1.2); soplo('p03', .1, d['p03'], 300, 900, -12); nota('p03', .25, -5, -11); nota('p03', .45, -9, -11)
# 4 y 5 el creeper
ev('p04', .05, 'villager_yes1', -9, 1.05, -.2, .5); patas('p04', .35, min(1., d['p04']), -9); ev('p04', .95, 'random_fuse', -17, .8, .4, .6) if d['p04'] > 1.1 else None
ev('p05', .05, 'horse_breathe1', -8, 1.7, 0, .4); [ev('p05', .25 + .16 * k, 'random_wood_click', -9, .9, 0, .05) for k in range(3)]
# 6 a 9 las senas
[(soplo('p06', .02, .14, 900, 2600, -6), tela('p06', .08, -6, 1.4))]; [tela('p06', t, -12, 1.7) for t in np.arange(.2, d['p06'], .13)]
[(ev('p07', t, 'step_gravel1', -6, 1.1, 0, .14), soplo('p07', t, .2, 600, 1600, -11)) for t in np.arange(.0, d['p07'], .34)]
patas('p08', .05, d['p08'], -7, .105); ev('p08', .1, 'random_fuse', -9, 1.6, 0, .8); ev('p08', .6, 'creeper_say1', -9, 1., -.5, .6) if d['p08'] > .8 else None
[ev('p09', t, 'dig_wood%d' % (1 + k % 3), -7, 2.1, (-.15, .15)[k % 2], .05) for k, t in enumerate(np.arange(.05, d['p09'] - .05, math.pi / 15))]; ev('p09', .05, 'random_fuse', -7, 1., .4, max(.4, d['p09']))
# 10 boom
ev('p10', .0, 'random_explode1', 1, .9, 0, 1.6, sale=.4); grave('p10', .0, 95, 26, 1.1, 2); [ev('p10', t, 'dig_gravel%d' % (1 + k % 2), -9 - k, .9, (-.5, .5)[k % 2], .2) for k, t in enumerate((.45, .6, .72, .9, 1.05)) if t < d['p10']]; ev('p10', .12, 'villager_hit4', -7, 1.2, .2, .5)
# 11 y 12 la cola
ev('p11', .0, 'random_door_open', -5, 1., 0, .35); ev('p11', .35, 'step_wood1', -9, .8, .3, .15); ev('p11', .6, 'villager_no2', -9, .8, 0, .5)
[ev('p12', t, 'step_gravel%d' % (1 + k % 2), -11, 1.2, (-.5, .5)[k % 2], .12) for k, t in enumerate(np.arange(.05, d['p12'] - .1, .26))]; ev('p12', .35, 'chicken_say1', -10, 1., 0, .5); ev('p12', .75, 'irongolem_walk1', -13, .8, -.4, .6)
# 13 a 17 una palabra cada uno
for k_, (p_, n_) in enumerate((('p13', 0), ('p14', 2), ('p15', 4), ('p16', 5), ('p17', 7))): suelta(p_, .02, -7, 1. + .05 * k_); nota(p_, .03, n_, -9, 'note_bell')
ev('p15', .1, 'chicken_hurt1', -12, 1.1, 0, .3); ev('p16', .1, 'irongolem_damage1', -15, .7, 0, .5); tela('p17', .5, -12, 1.2)
# 18 y 19 toda la noche
[ev('p18', t, 'cartography_table_drawmap1', -13, 1.3, .1, .35) for t in np.arange(.05, d['p18'] - .2, .42)]; ev('p18', .1, 'fire_fire', -24, 1.2, .3, 1.)
[ev('p19', t, 'cartography_table_drawmap1', -9, 1.1, 0, .5) for t in (.15, .7) if t < d['p19'] - .3]; [nota('p19', .2 + .24 * k, s, -13) for k, s in enumerate((0, 4, 7, 11)) if .2 + .24 * k < d['p19']]
# 20 a 22 al amanecer
ev('p20', .05, 'chicken_say1', -15, 1., -.5, .6); [ev('p20', t, 'step_%s%d' % (('gravel', 'wood')[k % 2], 1), -9, .95, .1, .14) for k, t in enumerate(np.arange(.1, d['p20'], .39))]
ev('p21', .05, 'villager_yes1', -9, 1.05, -.2, .5); patas('p21', .15, .75, -8); ev('p21', .7, 'random_fuse', -13, .9, .4, .8)
ev('p22', .1, 'horse_breathe1', -6, 1.5, 0, .5); soplo('p22', .1, .5, 300, 1700, -8); tela('p22', .65, -8, 1.3)

# musica: entera en la regla y las senas; baja al ver el creeper y tras la explosion; vuelve con la cola; baja de noche
def seguida(s0, L, baja=-7):
    """Una sola cancion de principio a fin, sin cortes: entera en los tramos L y mas bajita en el resto."""
    x = lee(A.musica, s0, TOT); t = np.arange(len(x)) / SR; e = np.where(np.any([(t >= a) & (t < b) for a, b in L], 0), 0., baja); w = np.hanning(int(.24 * SR)); e = np.convolve(np.pad(e, len(w), 'edge'), w / w.sum(), 'same')[len(w):-len(w)]; pon(0, x * 10 ** (e / 20)[:, None], 0, bus=MU)
seguida(160.35, [(0, P['p04'][0] + .4), (P['p06'][0], P['p10'][0]), (P['p11'][0], P['p13'][0]), (P['p20'][0], TOT)])
FIN = P['p22'][0]
