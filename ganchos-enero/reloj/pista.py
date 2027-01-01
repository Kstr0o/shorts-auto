# Pista de sonido de la aldea de los relojes. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def pasos_(p, a, b, db=-12, paso_=.26, tn=1.1, que='step_gravel', n=2):
    t = a
    while t < b: ev(p, t, '%s%d' % (que, rng.integers(1, n + 1)), db, tn, 0, .16); t += paso_
def tabla(p, t, db=-5, tn=.9): ev(p, t, 'dig_wood%d' % rng.integers(1, 5), db, tn, 0, .3); grave(p, t, 120, 46, .25, db)

# el reloj: un tic en cada segundo que cambia, en el mismo sitio que en la imagen (los cuatro numeros son los de planos.py)
QUINCE, TRES, DOS, UNO = .80, .03, .82, 1.62
a, b = T[1][0] + QUINCE, T[7][0]; X = [(a, 15), (b + TRES, 3), (b + DOS, 2), (b + UNO, 1), (b + UNO + .85, 0)]
MAR = [(a - k * .98, 15 + k) for k in range(1, 5)] + [(p + (q - p) * i / (m - o), m - i) for (p, m), (q, o) in zip(X, X[1:]) for i in range(m - o)]; CERO = X[-1][0]
def plano_de(g): return max((n for n in P if P[n][0] <= g + 1e-6), key=lambda n: P[n][0])
for g, n in MAR:
    if g < .1: continue
    p = plano_de(g); t = g - P[p][0]; dentro = p in ('p10', 'p11', 'p12', 'p14', 'p15', 'p17'); ev(p, t, 'random_wood_click', -11 - 5 * dentro, 1.5 if n % 2 else 1.25, 0, .08)
    if n in (15, 3, 2, 1): nota(p, t, 12, -9, 'note_bit'); grave(p, t, 90, 50, .18, -6)
p = plano_de(CERO); nota(p, CERO - P[p][0], 24, -8, 'note_bell')

# 1 a 3 sustos
tela('p01', .02, -10, 1.4); pasos_('p01', .15, d['p01'], -18, .3); soplo('p02', 0, .3, 300, 1400, -13); soplo('p03', max(0, d['p03'] * .55), .25, 400, 2200, -10)
# 4 a 7 corres de todo
pasos_('p04', .02, d['p04'], -8, .165, 1.15); [ev('p04', t, 'chicken_hurt%d' % k, -13, 1.1, -.4, .3) for t, k in ((.15, 1), (.75, 2))]
ev('p05', .0, 'step_gravel1', -5, .7, .3, .3); ev('p05', .14, 'cow_say1', -9, 1.05, -.3, .5)
pasos_('p06', .05, d['p06'], -12, .26, 1.5, 'step_wood', 4)
soplo('p07', .12, .2, 500, 2400, -10); tela('p07', .30, -2, .8); ev('p07', .31, 'dig_wood2', -9, 1.6, 0, .2); ev('p07', .36, 'villager_hit2', -12, 1., .3, .4)
# 8 y 9 la caja
[tabla('p08', t, -6) for t in (.32, .50, .69, .88)]; soplo('p08', .90, .24, 900, 250, -8); tabla('p08', 1.14, -1, .7); ev('p08', 1.16, 'random_door_close', -7, .8, 0, .4)
[ev('p09', t, 'chicken_step%d' % k, -15, 1., .2, .2) for t, k in ((.3, 1), (.6, 2))]; ev('p09', min(1.5, d['p09'] * .6), 'chicken_say1', -14, 1., .2, .5)
# 10 a 12 respiras, tsss, grito
soplo('p10', .1, .8, 260, 700, -14)
ev('p11', .04, 'random_fuse', -6, 1.05, .4, d['p11'] - .04); ev('p12', .30, 'villager_hit4', -9, 1.3, -.3, .5); ev('p12', .32, 'creeper_say1', -8, 1.3, .3, .6); tela('p12', .28, -8, 1.)
# 13 el otro reloj
tabla('p13', .14, -4, .8); ev('p13', .18, 'random_pop', -5, .7, .3); [nota('p13', .20 + .07 * i, s, -11, 'note_bit') for i, s in enumerate((7, 12))]; ev('p13', .28, 'chicken_hurt1', -13, 1.2, .1, .4)
# 14 a 17 tiembla, abrazo, cuenta
[ev('p14', t, 'dig_cloth%d' % (1 + k % 4), -16, 2., (-.15, .15)[k % 2], .07) for k, t in enumerate(np.arange(.05, d['p14'] * .95, .09))]; tela('p15', .16, -7, .7); tela('p15', .45, -6, .6)
pasos_('p16', .05, d['p16'], -14, .16, 1.2); ev('p17', .0, 'random_fuse', -15, 1.25, 0, d['p17'])
# 18 cero, y silencio; 19 se desinfla
[ev('p18', t, 'step_wood%d' % (1 + k % 4), -12, .8, (-.2, .2)[k % 2], .12) for k, t in enumerate(np.arange(.02, max(.1, CERO - P['p18'][0]), .09))]; ev('p18', min(d['p18'] - .5, CERO - P['p18'][0] + .35), 'cow_say2', -17, 1., -.5, .6)
ev('p19', .12, 'random_fizz', -15, .7, .2, .6)
# 20 y 21 caen las paredes
tabla('p20', .32, -1, .7); [tabla('p20', t, -7) for t in (.60, .64, .70)]; soplo('p20', 0, .35, 300, 1200, -9); [nota('p21', .45 + .1 * i, s, -13) for i, s in enumerate((0, 4, 7))]
# 22 y 23 el banco; el panadero
tela('p22', .15, -10, .8); tela('p22', .5, -11, .7)
G = d['p23'] * .5; ev('p23', G, 'random_wood_click', -5, 1.5, 0, .08); nota('p23', G, 12, -7, 'note_bit'); grave('p23', G, 90, 50, .2, -5); ev('p23', G + .12, 'villager_hit1', -12, 1.1, 0, .4)

# musica: "Volatile Reaction" aprieta desde el primer golpe; se corta en seco al llegar a cero y vuelve, a lo grande, cuando caen las paredes
musica(0, CERO, 0, 0, .0, .03); musica(P['p20'][0] + .28, TOT, 30, -6.5, .03, .05)
FIN = P['p20'][0] + .28

# huecos en efectos y musica para que se oiga cada palabra (medido con tapa.py)
def hueco(a, b, db):
    t = np.arange(len(FX)) / SR; g = np.interp(t, [a - .06, a, b, b + .12], [0, 1, 1, 0])
    for X, k in ((FX, 1), (MU, .5)): X *= (10 ** (db * k * g / 20))[:, None].astype(X.dtype)
for h in ((1.0, 1.3, -5), (20.55, 22.1, -4)): hueco(*h)
