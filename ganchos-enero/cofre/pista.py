# Pista de sonido de la aldea de los cofres. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def arpegio(p, a, L, db=-11, cada=.16): [nota(p, a + cada * k, s, db - (k % 2)) for k, s in enumerate(L) if a + cada * k < d[p] + .2]
def bisagra(p, t, db=-6, tn=.8, dur=.5): ev(p, t, 'random_door_open', db, tn, 0, dur, sale=.15)
def tapa(p, t, db=-2, tn=.75): ev(p, t, 'random_door_close', db, tn, 0, .35); ev(p, t, 'dig_wood1', db, .7, 0, .25); grave(p, t, 110, 44, .3, db)
def brillo(p, a, db=-13, L=(12, 19, 16, 24), cada=.11): [nota(p, a + cada * k, s, db - .7 * k, 'note_icechime') for k, s in enumerate(L) if a + cada * k < d[p]]

# 1 y 2 lo abres; cada uno sentado en el suyo
bisagra('p01', .0, -3, .9, .5); brillo('p01', .02); [ev('p01', t, 'villager_no%d' % k, db, tn, pan, .45) for t, k, db, tn, pan in ((.0, 1, -6, 1.2, -.5), (.18, 2, -7, 1.1, .5), (.5, 3, -8, 1.3, 0))]; bisagra('p01', .62, -6, 1.1, .4)
[ev('p02', t, 'dig_wood%d' % k, -9, .8, pan, .2) for t, k, pan in ((.05, 1, -.4), (.14, 2, 0), (.23, 3, .4))]; ev('p02', .4, 'villager_no2', -6, .8, 0, .7, sale=.1)
# 3 a 5 el tuyo, la rendija y la luz
bisagra('p03', .05, -7, .55, .9); brillo('p03', .2, -12); ev('p03', .6, 'villager_hit1', -8, 1.1, -.4, .4); grave('p03', .5, 62, 34, .8, -6)
bisagra('p04', .1, -6, .6, .6); brillo('p04', .05, -11, (7, 12, 15, 19)); ev('p04', .45, 'step_gravel1', -14, 2., 0, .08); ev('p04', .6, 'step_gravel2', -14, 2., 0, .08)
brillo('p05', .1, -12, (12, 15, 19, 24, 27)); tela('p05', .15, -12, 1.); ev('p05', .7, 'villager_idle1', -22, 2., 0, .3) if 0 else None
# 6 y 7 el monton
c_ = d['p06'] / 1.6
for k, (s, tn) in enumerate((('dig_wood1', .7), ('dig_cloth1', .7), ('dig_cloth2', .8))): t_ = [.33, .46, .70][k] * c_ if k else .32; ev('p06', t_, s, 0, tn, 0, .25); grave('p06', t_, 130 - 15 * k, 50, .3, 0); ev('p06', t_, 'villager_hit%d' % (1 + k), -7, 1. + .12 * k, 0, .35)
ev('p06', min(.95 * c_, d['p06'] - .2), 'chicken_hurt1', -3, 1.1, 0, .4); ev('p06', min(.95 * c_, d['p06'] - .2), 'random_pop', -5, .8, 0, .1)
[ev('p07', t, 'horse_breathe1', -9 - 2 * k % 3, .6 + .08 * k, (-.3, .3, 0)[k % 3], .9, sale=.2) for k, t in enumerate(np.arange(.1, d['p07'] - .3, .75))]; [ev('p07', t, 'step_gravel%d' % (1 + k % 2), -15, 1.3, .4, .1) for k, t in enumerate((.25, .5, .75))]
# 8 a 12 te asomas
bisagra('p08', .0, -2, .7, .8); brillo('p08', .15, -8, (0, 7, 12, 16, 19, 24)); soplo('p08', .05, .6, 300, 1400, -10)
arpegio('p09', .02, (12, 16, 19, 24), -9, .13); arpegio('p10', .05, (19, 16, 12, 16, 19), -11, .16); [ev('p10', t, 'step_gravel%d' % (1 + k % 2), -17, 2., (-.4, .4)[k % 2], .06) for k, t in enumerate(np.arange(.05, d['p10'], .16))]; ev('p10', .4, 'cow_say1', -17, 2., -.4, .4)
brillo('p11', .05, -12, (12, 19, 24)); brillo('p12', .05, -13, (7, 12, 19)); nota('p12', .5, 3, -10); nota('p12', .75, 2, -10); grave('p12', .5, 60, 36, .8, -8)
# 13 y 14 el palo
soplo('p13', .10, .24, 700, 2200, -10); ev('p13', .34, 'random_wood_click', -3, 1.5, 0, .06); ev('p13', .36, 'villager_hit1', -12, 2., 0, .2); ev('p13', .78, 'random_wood_click', -5, 1.6, 0, .06)
soplo('p14', .05, .32, 180, 700, 0); ev('p14', .36, 'dig_wood1', 2, .5, 0, .35); ev('p14', .36, 'random_successful_hit', -6, .6, 0, .2); grave('p14', .36, 110, 32, .6, 3); ev('p14', .42, 'damage_hit1', -6, 1., 0, .3); soplo('p14', .52, .4, 600, 200, -6)
# 15 y 16 eres tu
late('p15', .05, -5); late('p15', .55, -4, 1.05); soplo('p15', .1, d['p15'], 120, 500, -6)
grave('p16', .0, 58, 26, 1.5, 3); ev('p16', .05, 'warden_step_1', 0, .6, 0, .9, sale=.2); ev('p16', .1, 'weather_thunder1', -10, .6, 0, 1.3, sale=.4)
# 17 a 19 la tapa, despacio; y la de arriba
bisagra('p17', .1, -7, .5, 1.); bisagra('p17', .85, -9, .45, .9); late('p17', .5, -9)
bisagra('p18', .05, -9, .5, 1.); [nota('p18', t, s, -12) for t, s in ((.1, 3), (.45, 2), (.8, 0)) if t < d['p18']]
ev('p19', .0, 'random_door_open', 1, .28, 0, 1.8, sale=.4); grave('p19', .1, 48, 28, 1.6, 2); soplo('p19', .1, d['p19'] - .15, 500, 120, -3); ev('p19', .5, 'villager_hit2', -11, 1.1, -.4, .4); ev('p19', .7, 'villager_hit4', -12, 1.2, .4, .4)

# musica, siempre sonando: al abrir; baja con la rendija; vuelve con el monton y baja al dormirse; vuelve con la aldea pequena y baja con el palo; vuelve con la tapa del cielo
def seguida(s0, L, baja=-7):
    """Una sola cancion de principio a fin, sin cortes: entera en los tramos L y mas bajita en el resto."""
    x = lee(A.musica, s0, TOT); t = np.arange(len(x)) / SR; e = np.where(np.any([(t >= a) & (t < b) for a, b in L], 0), 0., baja); w = np.hanning(int(.24 * SR)); e = np.convolve(np.pad(e, len(w), 'edge'), w / w.sum(), 'same')[len(w):-len(w)]; pon(0, x * 10 ** (e / 20)[:, None], 0, bus=MU)
seguida(3.0, [(0, P['p03'][0] + .5), (P['p06'][0], P['p07'][0]), (P['p09'][0], P['p14'][0] + .36), (P['p19'][0], TOT)])
FIN = P['p19'][0]
