# Pista de sonido de la aldea donde todos te olvidan al dormir. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def pasos_(p, a, b, db=-12, paso_=.26, tn=1.1, que='step_gravel', n=2):
    t = a
    while t < b: ev(p, t, '%s%d' % (que, rng.integers(1, n + 1)), db, tn, 0, .16); t += paso_
def tabla(p, t, db=-5, tn=.9): ev(p, t, 'dig_wood%d' % rng.integers(1, 5), db, tn, 0, .3); grave(p, t, 120, 46, .25, db)
def carbon(p, t, db=-9, pan=0.): [ev(p, t + .055 * i, 'dig_sand%d' % (1 + i % 4), db - 2 * (i % 2), 1.9, pan, .07) for i in range(3)]

# 1 a 4 fuera de casa
soplo('p01', 0, d['p01'], 300, 1300, -8); ev('p01', .02, 'villager_hit1', -11, .8, -.3, .4); tela('p01', .0, -6, .8)
[ev('p02', .14 + .12 * i, 'villager_idle%d' % (1 + i), -11, 1.05 + .1 * i, (-.3, .2)[i], .5) for i in range(2)]; [nota('p02', .14 + .12 * i, (3, 5)[i], -15) for i in range(2)]
tela('p03', .0, -2, .6); grave('p03', .0, 110, 42, .3, -2); tabla('p03', .42, -2, .8); tela('p03', .44, -7, .7)
G = d['p04'] * .52; ev('p04', .05, 'villager_no1', -10, .95, 0, G); soplo('p04', G - .15, .15, 300, 1200, -9); ev('p04', G, 'random_door_close', -1, .8, 0, .5); grave('p04', G, 120, 40, .35, -1)
# 5 a 7 te lo vuelves a ganar
tela('p05', .1, -14, 1.3); ev('p05', d['p05'] * .55, 'villager_idle3', -12, 1.1, .2, .5)
[ev('p06', math.pi * (k + .5) / 13, 'step_wood%d' % (1 + k % 2), -9, 1.1, (-.2, .2)[k % 2], .15) for k in range(int(d['p06'] * 13 / math.pi))]; [ev('p06', t, 'villager_yes%d' % (1 + k % 3), -10, 1.25, -.3, .35) for k, t in enumerate(np.arange(.05, d['p06'] - .2, .42))]
G = d['p07'] * .42; soplo('p07', G - .2, .2, 500, 1800, -12); ev('p07', G, 'dig_cloth2', -1, 1.7, 0, .15); ev('p07', G, 'random_wood_click', -8, 1.2, 0, .1); [nota('p07', G + .05 + .06 * i, s, -12) for i, s in enumerate((0, 4, 7))]; tela('p07', G + .35, -11, .8)
# 8 y 9 el bostezo
ev('p08', .08, 'villager_idle1', -7, .55, -.1, 1.1); grave('p08', .1, 150, 70, d['p08'], -12); soplo('p09', 0, .30, 400, 2000, -9); grave('p09', .22, 90, 40, .5, -3)
# 10 y 11 nadie duerme
pasos_('p10', .02, d['p10'], -7, .165, 1.1); ev('p10', .25, 'villager_no2', -12, .9, -.4, .5)
[(ev('p11', t, 'random_anvil_land', -13, 1.9, .3, .25), nota('p11', t, 19 + 2 * k, -7, 'note_bell'), ev('p11', t + .04, 'villager_hit%d' % (1 + k), -14, 1.25, -.3, .25)) for k, t in enumerate((.30, .58, .86))]
# 12 a 14 una, dos y tres noches: cada una, una campanada mas baja
[(nota(p, .0, s, -8, 'note_bell'), nota(p, .0, s - 12, -10)) for p, s in (('p12', 12), ('p13', 8), ('p14', 3))]; ev('p14', .2, 'villager_idle2', -13, .6, .2, .7)
# 15 y 16 los phantoms
ev('p15', .0, 'phantom_idle1', -6, .9, 0, 1.2); [soplo('p15', d['p15'] * q, .30, 200, 800, -10 + 3 * k) for k, q in enumerate((.10, .42, .72))]; ev('p15', d['p15'] * .7, 'phantom_swoop1', -4, 1., .1, .6); grave('p15', 0, 40, 66, d['p15'], -7)
[ev('p16', t, 'phantom_flap%d' % (1 + k % 3), -7, 1., 0, .2) for k, t in enumerate(np.arange(.03, d['p16'] - .1, .26))]; ev('p16', .02, 'phantom_bite1', -6, .9, 0, .4); ev('p16', .12, 'villager_hit3', -9, 1.35, -.1, .5); tela('p16', .05, -6, .7)
# 17 caen dormidos
[tela('p17', .52 + .05 * i, -4, .6 + .05 * i, (-.4, -.1, .4)[i]) for i in range(3)]; grave('p17', .55, 100, 40, .35, -3); ev('p17', .15, 'phantom_idle2', -13, .8, .2, 1.); ev('p17', .95, 'villager_idle2', -15, .5, -.2, .8)
# 18 y 19 escribes
p_ = (d['p18'] - .30) / 5; [carbon('p18', .10 + p_ * k, -9, -.2 + .1 * k) for k in range(5)]
tela('p19', .1, -12, 1.); nota('p19', .32, 7, -12); nota('p19', .42, 12, -12)
# 20 a 22 ya estaba
soplo('p20', .05, d['p20'] * .6, 200, 600, -12); grave('p20', d['p20'] * .5, 60, 46, .6, -5); nota('p20', d['p20'] * .52, 1, -9); nota('p20', d['p20'] * .52, -5, -10)
soplo('p21', 0, d['p21'] * .8, 160, 1100, -9); grave('p21', 0, 42, 70, d['p21'], -5)
grave('p22', .05, 80, 36, .8, -3); tela('p22', .05, -10, .9)
# 23 y 24 tu tambien duermes
tela('p23', .1, -15, .7); nota('p23', d['p23'] * .75, 0, -15, 'note_bell')
[ev('p24', .2 + .08 * i, 'random_pop', -14, 1.1 + .3 * i, (-.3, .3)[i]) for i in range(2)]; G = d['p24'] * .62; ev('p24', G, 'villager_hit2', -9, .85, .2, .4); soplo('p24', d['p24'] - .25, .25, 300, 1500, -9)

# musica: "The Cannery" entra con todo en el segundo 6; se empieza ahi. Se aparta en la pared de los nombres y vuelve cuando la luz la ensena entera
musica(0, P['p20'][0] + .1, 5.9, 0, .0, .35); musica(P['p21'][0], TOT, 5.9 + 24, -2.5, .25, .05)
FIN = P['p15'][0]

# huecos en efectos y musica para que se oiga cada palabra (medido con tapa.py)
def hueco(a, b, db):
    t = np.arange(len(FX)) / SR; g = np.interp(t, [a - .06, a, b, b + .12], [0, 1, 1, 0])
    for X, k in ((FX, 1), (MU, .6)): X *= (10 ** (db * k * g / 20))[:, None].astype(X.dtype)
for h in ((3.5, 4.0, -4), (6.5, 6.8, -5), (12.1, 13.1, -3), (13.75, 14.6, -13), (15.25, 16.1, -8), (16.45, 16.75, -5), (20.3, 20.6, -5), (21.75, 22.75, -13)): hueco(*h)
