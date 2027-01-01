# Pista de sonido de la aldea de las puertas. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def pasos_(p, a, b, db=-12, paso_=.26, tn=1.1, que='step_gravel', n=2):
    t = a
    while t < b: ev(p, t, '%s%d' % (que, rng.integers(1, n + 1)), db, tn, 0, .16); t += paso_
def abre_(p, t, db=-6, tn=1.): ev(p, t, 'random_door_open', db, tn, 0, .5)
def cierra_(p, t, db=-2, tn=.85): ev(p, t, 'random_door_close', db, tn, 0, .5); grave(p, t, 120, 40, .30, db - 1)
def tiza(p, t, db=-10, pan=0.): [ev(p, t + .05 * i, 'dig_stone%d' % (1 + i % 4), db - 2 * (i % 2), 2.2, pan, .06) for i in range(2)]

# 1 a 3 el dragon, el mar, el apuro
ev('p01', .0, 'enderdragon_growl1', -5, 1.1, .2, .8); grave('p01', 0, 70, 44, .6, -6); pasos_('p01', .05, .78, -12, .12, .9); ev('p01', .22, 'dig_wood2', -5, .7, .1, .3); ev('p01', .44, 'dig_wood3', -4, .6, .1, .3); cierra_('p01', .84, 0, .8); tela('p01', 1.0, -9)
abre_('p02', .12); ev('p02', .30, 'liquid_water', -8, .8, .2, d['p02'] - .3); [ev('p02', .5 + .13 * k, 'random_pop', -14, 1.2 + .2 * k, .3) for k in range(3)]
pasos_('p03', .05, d['p03'], -9, .175, 1.3); [tela('p03', t, -14, 1.5) for t in np.arange(.1, d['p03'] - .1, .35)]
# 4 a 6 mar, desierto, banera
abre_('p04', .02, -9, .7); ev('p04', .0, 'liquid_water', -5, .6, 0, d['p04']); [ev('p04', .1 + .11 * k, 'random_pop', -10, .8 + .15 * k, (-.3, .3)[k % 2]) for k in range(5)]
abre_('p05', .02); soplo('p05', 0, d['p05'], 500, 1400, -12)
abre_('p06', .02, -8, 1.1); ev('p06', .18, 'liquid_splash', -6, 1.1, .1, .5); ev('p06', .17, 'villager_hit1', -5, 1.35, .1, .5)
# 7 y 8 los topes
ev('p07', .15, 'chicken_say1', -9, 1.05, 0, .5); ev('p07', .05, 'villager_idle2', -13, .7, -.1, .8)
ev('p08', .05, 'cow_say1', -6, 1., -.2, .8); [tela('p08', t, -9, 1.) for t in np.arange(.17, d['p08'] - .1, .35)]
# 9 y 10 el viento y el portazo
pasos_('p09', .1, d['p09'] - .2, -12, .4); soplo('p09', d['p09'] * .35, d['p09'] * .65, 300, 1500, -7)
G = d['p10'] * .56; soplo('p10', 0, G, 500, 2200, -8); pasos_('p10', .05, G, -8, .13, 1.); cierra_('p10', G, 1, .7); grave('p10', G, 90, 34, .7, -1); tela('p10', G + .04, -6, .8)
# 11 y 12 no es el
for p, f in (('p11', .74), ('p12', .70)): abre_(p, .05, -4); cierra_(p, d[p] * f + .14, -3, .95)
ev('p11', .24, 'villager_hit2', -6, 1.4, .2, .5); ev('p11', .26, 'liquid_splash', -9, 1.2, .2, .4); ev('p12', .24, 'enderdragon_growl1', -9, 1.3, .2, .6)
# 13 y 14 cuatro mil
[tiza('p13', t, -7, .1) for t in np.arange(.04, d['p13'] - .1, .16)]; [nota('p13', d['p13'] * k / 6, s, -12) for k, s in enumerate((0, 3, 7, 10, 12, 15))]
cierra_('p14', max(.3, d['p14'] * .8), -9, .8); tela('p14', .1, -14, .8); nota('p14', .05, -5, -12)
# 15 y 16 se abre sola
abre_('p15', d['p15'] * .33, -7, .6); [nota('p15', d['p15'] * .36 + .16 * k, s, -13 + k) for k, s in enumerate((0, 7, 12, 16))]; grave('p15', 0, 46, 46, d['p15'], -14)
soplo('p16', .1, .5, 300, 1000, -14); tela('p16', .4, -13, 1.1); nota('p16', .38, 19, -12); nota('p16', .38, 12, -13)
# 17 y 18 es el
pasos_('p17', .08, d['p17'], -8, .36, .8, 'step_wood', 4); nota('p18', .06, 12, -9); nota('p18', .06, 16, -10); nota('p18', .06, 4, -10); tela('p18', .15, -12)
# 19 a 22 al otro lado
[nota('p19', .1 + .12 * k, s, -12) for k, s in enumerate((4, 9, 12, 16))]; tela('p19', .2, -10)
tela('p20', .32, -4, .7); tela('p20', .42, -6, .6); nota('p20', .34, 5, -10); nota('p20', .34, 9, -11); nota('p20', .34, 12, -10)
C = d['p21'] * .62; ev('p21', max(0, C - .5), 'random_door_open', -15, .5, 0, .5); ev('p21', C, 'random_wood_click', 0, .9, 0, .2); ev('p21', C, 'random_door_close', -9, 1.3, 0, .2); grave('p21', C, 80, 40, .3, -6)
soplo('p22', max(0, d['p22'] - .35), .35, 300, 1800, -9); tela('p22', .2, -13)

# musica: "Spazzmatica Polka" desde el primer golpe; se corta en seco con el portazo del viento, vuelve al buscarlo y calla en "four thousand times"; la ultima vez entra con el clic
musica(0, P['p10'][0] + G, 0, 0, .0, .03); musica(P['p11'][0], P['p14'][0], 0, 0, .03, .5); musica(P['p21'][0] + C + .35, TOT, 0, 0, .02, .05)
FIN = P['p21'][0] + C + .35
