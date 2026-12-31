# Pista de sonido de la aldea donde se cumple todo lo que dices. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def pasos_(p, a, b, db=-12, paso_=.26, tn=1.1, que='step_gravel', n=2):
    t = a
    while t < b: ev(p, t, '%s%d' % (que, rng.integers(1, n + 1)), db, tn, 0, .16); t += paso_
def gato(p, t, db=-9, tn=1.15, pan=0.): ev(p, t, 'mob_cat_meow%d' % rng.integers(1, 5), db, tn, pan, .45)
def plof(p, t, db=-8, pan=0.): tela(p, t, db, .9, pan); ev(p, t, 'random_pop', db - 6, .7, pan)          # un gato que cae
def cascos(p, L, db=-5): [ev(p, t, 'step_wood%d' % (1 + k % 2), db, .8, (-.2, .2)[k % 2], .2) for k, t in enumerate(L)]
def rugido(p, t, db=-4, tn=1., dur=1.4): ev(p, t, 'mob_enderdragon_growl1', db, tn, 0, dur, sale=.35)

# 1 y 2 llueven gatos
[plof('p01', t, -9, pan) for t, pan in ((.10, -.4), (.22, .5), (.34, .4), (.46, -.5), (.70, -.3), (.86, -.2))]; gato('p01', .02, -8, 1.2); gato('p01', .62, -13, 1.4, .5)
soplo('p02', 0, d['p02'], 300, 1500, -9); gato('p02', d['p02'] * .30, -10, 1.35); plof('p02', d['p02'] - .03, -4)
# 3 y 4 el que lo dijo, y el perro
[plof('p03', t, -14, pan) for t, pan in ((.25, .4), (.70, -.4), (1.0, .3), (1.25, -.3))]; gato('p03', .3, -16, 1.3, .5)
G = d['p04'] * .30; soplo('p04', 0, G, 1400, 400, -8); tela('p04', G, -2, .6); grave('p04', G, 120, 42, .4, -1); ev('p04', G + .06, 'mob_wolf_bark1', -7, 1.1, .1, .4); ev('p04', G + .03, 'villager_hit2', -12, .8)
# 5 las manos a la boca
[(tela('p05', .14 + .11 * i, -5, 1.5, (-.5, .3, 0, -.2, .4)[i]), nota('p05', .14 + .11 * i, (0, 3, 5, 7, 12)[i], -12)) for i in range(5)]; [ev('p05', t, 'random_wood_click', -16, 1.8) for t in (.95, 1.15)]
# 6 a 8 llegas, tienes hambre, se te tiran encima
pasos_('p06', .05, d['p06'], -10, .285, 1.1); gato('p06', .35, -17, 1.2, -.5); [tela('p06', t, -14, 1.5) for t in (.1, .3, .5, .7)]
[tela('p07', t, -15, .8) for t in np.arange(.1, d['p07'], .24)]; pasos_('p07', d['p07'] * .5, d['p07'], -13, .16, 1.2)
soplo('p08', 0, d['p08'], 240, 1300, -8); ev('p08', .05, 'villager_hit3', -12, .8, .4)
# 9 a 11 el caballo
ev('p09', .10, 'random_pop', -2, .55); grave('p09', .10, 140, 46, .35, -3); cascos('p09', (.12, .30), -4); ev('p09', .55, 'mob_horse_breathe1', -7, 1., -.2, .5)
G = d['p10'] * .40; soplo('p10', 0, G, 300, 900, -12); cascos('p10', (G,), -2); ev('p10', G, 'random_glass2', -4, 1.2, 0, .5); grave('p10', G, 110, 50, .25, -4)
[ev('p11', t, 'random_eat%d' % (1 + k % 3), -11, .8, -.3, .2) for k, t in enumerate(np.arange(.08, d['p11'], .42))]
# 12 y 13 el dragon
[soplo('p12', d['p12'] * q, .34, 200, 700, -7 + 3 * k) for k, q in enumerate((.05, .38, .70))]; grave('p12', d['p12'] * .4, 38, 60, d['p12'] * .6, -5); [ev('p12', d['p12'] * q, 'mob_enderdragon_wings%d' % (1 + k), -12 + 3 * k, 1., 0, .4) for k, q in enumerate((.05, .38, .70))]
G = d['p13'] * .22; ev('p13', G, 'random_explode1', -4, .7, 0, .8); grave('p13', G, 90, 26, .9, 1); cascos('p13', (G + .02, G + .32), -8); rugido('p13', G + .30, -9, 1.05)
# 14 a 16 prometes, cremallera, tiras
[ev('p14', t, 'random_fizz', -15, 2.2, pan, .16) for t, pan in ((.06, -.5), (.22, .5), (.40, 0))]
a, b = d['p15'] * .30, d['p15'] * .74; [ev('p15', a + (b - a) * k / 15, 'random_wood_click', -9, 1.4 + .05 * k, .3 - .04 * k, .05) for k in range(16)]; soplo('p15', a, b - a, 900, 2600, -11); ev('p15', b, 'random_click', -4, 1.3); nota('p15', b + .02, 12, -9, 'note_bell')
[ev('p16', t, 'random_wood_click', -11, 1.2 + .1 * (k % 3), 0, .05) for k, t in enumerate(np.arange(.12, d['p16'], .17))]; [ev('p16', t, 'villager_hit%d' % (1 + k % 3), -13, 1.5, 0, .2) for k, t in enumerate((.35, .95))]
# 17 el dragon si puede
rugido('p17', d['p17'] * .08, -5, .9); grave('p17', d['p17'] * .2, 40, 70, d['p17'] * .8, -4); soplo('p17', d['p17'] * .24, d['p17'] * .76, 200, 900, -5)
# 18 a 20 el cartel
G = d['p18'] * .46; pasos_('p18', .02, G * .7, -8, .15, 1.2); ev('p18', G, 'dig_grass2', -2, .8); ev('p18', G + .02, 'dig_wood1', -5, .8); soplo('p18', 0, d['p18'], 180, 500, -10)
[ev('p19', t, 'dig_cloth%d' % (1 + k % 4), -9, 2., (-.2, .2)[k % 2], .07) for k, t in enumerate(np.arange(.03, d['p19'] * .92, .075))]; soplo('p19', 0, d['p19'], 160, 900, -7); grave('p19', 0, 40, 64, d['p19'], -8)
tela('p20', .08, -5, .8); soplo('p20', 0, d['p20'] * .5, 900, 180, -9); G = d['p20'] * .58; plof('p20', G, -4); gato('p20', G + .10, -6, 1.2); [plof('p20', G + t, -11, pan) for t, pan in ((.12, .3), (.18, -.4), (.26, .5), (.34, -.3))]

# musica: "Pixel Peeker Polka - faster" suena fuerte desde el primer golpe
musica(0, TOT, 0, 0, .0, .05)
