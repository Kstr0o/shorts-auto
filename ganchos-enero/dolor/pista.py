# Pista de sonido de la aldea del dolor. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def pasos_(p, a, b, db=-12, paso_=.26, tn=1.1, que='step_gravel', n=2):
    t = a
    while t < b: ev(p, t, '%s%d' % (que, rng.integers(1, n + 1)), db, tn, 0, .16); t += paso_
def llanto(p, a, b, db=-12):
    """Sollozos de aldeano, suaves y graves, y goteo."""
    for k, t in enumerate(np.arange(a, b, .46)): ev(p, t, 'villager_idle%d' % (1 + k % 3), db, .62 + .05 * (k % 3), (-.3, .3, 0)[k % 3], .4)
    for k, t in enumerate(np.arange(a + .1, b, .21)): ev(p, t, 'liquid_lavapop', db - 7, 2.2 + .3 * (k % 3), (.3, -.3)[k % 2], .08)
def arpegio(p, a, L, db=-11, cada=.24): [nota(p, a + cada * k, s, db - (k % 2)) for k, s in enumerate(L) if a + cada * k < d[p] + .2]

# 1 a 3 el salto de todos; quien ha sido
[ev('p01', .0, 'villager_hit%d' % k, -3 - k, tn, pan, .5) for k, tn, pan in ((1, 1., 0), (2, 1.2, -.4), (3, .85, .4))]; ev('p01', .0, 'random_successful_hit', -8, .9); grave('p01', 0, 130, 46, .3, -2); [tela('p01', .36 + .03 * k, -7, .8) for k in range(3)]; [ev('p01', .86, 'villager_hit%d' % k, -5 - k, tn, pan, .5) for k, tn, pan in ((3, 1.1, .2), (1, 1.3, -.4), (4, .9, .4))]; ev('p01', .86, 'dig_wood1', -4, .8); grave('p01', .86, 120, 46, .3, -3)
[tela('p02', t, -12, 1.6) for t in np.arange(.1, d['p02'] - .2, .2)]
G = d['p03'] * .45; tela('p03', .05, -14, 1.4); nota('p03', .2, 13, -14, 'note_bell'); ev('p03', G, 'villager_hit1', -1, 1.25, 0, .6); [ev('p03', G + .03, 'villager_hit%d' % k, -11, tn, pan, .5) for k, tn, pan in ((2, 1.1, -.5), (3, .9, .5))]; soplo('p03', max(0, G - .1), .3, 300, 1600, -9)
# 4 a 8 la lana
pasos_('p04', .05, d['p04'], -9, .21, 1.1); [tela('p04', t, -10, .7) for t in np.arange(.1, d['p04'] - .1, .42)]
tela('p05', .27, 0, .6); grave('p05', .27, 110, 50, .25, -3); [tela('p06', t, -2, .7, pan) for t, pan in ((.03, -.3), (.28, .3), (.50, -.3))]; [nota('p06', t, s, -12) for t, s in ((.03, 7), (.28, 12), (.50, 16))]
tela('p07', .30, -1, .7); tela('p07', .5, -7, .6); nota('p07', .32, 12, -11)
soplo('p08', .05, .5, 1600, 300, -8); tela('p08', .55, 2, .55); grave('p08', .55, 120, 50, .3, -1); nota('p08', .56, 12, -9); nota('p08', .63, 19, -10); tela('p08', 1.17, -5, .7); [ev('p08', t, 'villager_yes%d' % k, -9, 1.2, pan, .5) for t, k, pan in ((1.25, 1, -.4), (1.45, 2, .4))]; [tela('p08', t, -12, 1.3) for t in np.arange(1.3, d['p08'] - .2, .24)]
# 9 a 12 lloran
soplo('p09', 0, .25, 300, 1500, -9); ev('p09', .05, 'villager_hit4', -12, .8, 0, .4); arpegio('p09', .3, (0, 3, 7, 12))
llanto('p10', .05, d['p10'], -10); arpegio('p10', .0, (-4, 0, 3, 8, 7, 3))
llanto('p11', .05, d['p11'], -14); ev('p11', .05, 'random_fizz', -18, 1.6, .2, .2); arpegio('p11', .0, (-7, -4, 0, 5, 3))
llanto('p12', .05, d['p12'], -14); ev('p12', .2, 'villager_no1', -11, .8, -.3, .5); ev('p12', .35, 'villager_no2', -12, .9, .3, .5); arpegio('p12', .0, (-5, -2, 2, 7, 5))
# 13 a 15 puerta a puerta
pasos_('p13', .03, d['p13'], -7, .21, 1.05); arpegio('p13', .0, (0, 3, 7, 12, 7))
for p, k in (('p14', 1), ('p15', 3)): ev(p, .0, 'random_door_open', -6, .95, .1, .4); ev(p, .22, 'villager_no%d' % k, -9, .85, .1, .5)
arpegio('p14', .0, (-4, 0, 3)); arpegio('p15', .0, (-7, -4, 0, 5), -12)
# 16 a 18 la ultima casa: casi nada
arpegio('p16', .2, (0, 7, 12, 15), -12, .42); [ev('p16', t, 'random_wood_click', -19, .6, -.3, .08) for t in np.arange(.2, d['p16'], .5)]
arpegio('p17', .1, (-4, 3, 8, 12), -12, .42); [ev('p17', t, 'random_wood_click', -19, .6, -.3, .08) for t in np.arange(.2, d['p17'], .5)]
ev('p18', .45, 'dig_wood2', -8, .7, .3, .3); tela('p18', .5, -9, .8); arpegio('p18', .7, (-2, 3, 7, 12, 14), -11, .36)
# 19 a 21 se callan, y a la mesa
G = d['p19'] * .34; llanto('p19', .0, G, -10); [nota('p19', G + .1 + .11 * k, s, -9) for k, s in enumerate((3, 7, 10, 15, 19))]
[ev('p20', .05 + .28 * k, 'villager_yes%d' % (1 + k % 3), -9, 1. + .1 * k, (-.4, .4, 0)[k % 3], .5) for k in range(int(d['p20'] / .28))]; ev('p20', .2, 'random_eat1', -12, 1., .1, .3)
pasos_('p21', .03, .4, -10, .18, .9, 'step_wood', 4); ev('p21', .15, 'villager_yes1', -7, .95, .2, .5); soplo('p21', max(0, d['p21'] - .45), .45, 300, 1700, -8)

# musica: "Hyperfun" desde el primer golpe; se corta en seco cuando te despiertas llorando y vuelve cuando la mesa esta llena
musica(0, P['p09'][0], 0, 0, .0, .03); musica(P['p20'][0], TOT, 0, 0, .03, .05)
FIN = P['p20'][0]

# huecos en efectos y musica para que se oiga cada palabra (medido con tapa.py)
def hueco(a, b, db):
    t = np.arange(len(FX)) / SR; g = np.interp(t, [a - .06, a, b, b + .12], [0, 1, 1, 0])
    for X, k in ((FX, 1), (MU, .6)): X *= (10 ** (db * k * g / 20))[:, None].astype(X.dtype)
for h in ((4.81, 4.97, -9), (6.27, 6.5, -5), (9.95, 10.15, -7), (22.29, 22.53, -4), (24.31, 24.49, -3)): hueco(*h)
