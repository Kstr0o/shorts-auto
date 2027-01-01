# Pista de sonido de la aldea donde tu sombra se levanta de noche. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def pasos_(p, a, b, db=-12, paso_=.26, tn=1.1, que='step_gravel', n=2):
    t = a
    while t < b: ev(p, t, '%s%d' % (que, rng.integers(1, n + 1)), db, tn, 0, .16); t += paso_
def despega(p, t, dur, db=-8): soplo(p, t, dur, 180, 620, db); grave(p, t, 52, 74, dur, db - 2); tela(p, t + .03, db - 2, .55)     # lo negro que se despega del suelo
def sopla(p, t, db=-5): soplo(p, t - .14, .20, 900, 2600, db); ev(p, t, 'random_fizz', db - 6, 1.5, 0, .22)
def prende(p, t, db=-6): ev(p, t, 'fire_ignite', db, 1.1); ev(p, t + .05, 'random_fizz', db - 10, 1.8, 0, .2)
def ojo(p, t, db=-12, pan=0.): ev(p, t, 'random_wood_click', db, 1.9, pan, .08); nota(p, t, 15, db - 4, 'note_icechime')

# 1 y 2 se levanta y te pone la mano encima
despega('p01', 0, d['p01'], -6); ojo('p01', .06, -10); ev('p01', d['p01'] * .5, 'dig_wood1', -14, .5)
late('p02', .05, -7); late('p02', d['p02'] * .34, -5); tela('p02', d['p02'] * .60, -4, .8); grave('p02', d['p02'] * .60, 90, 45, .4, -3); ev('p02', d['p02'] * .68, 'villager_hit4', -13, 1.3)
# 3 y 4 el panadero
pasos_('p03', .02, d['p03'], -10, .21, 1.2); ev('p03', .06, 'villager_hit1', -9, 1.1); soplo('p03', 0, d['p03'], 200, 700, -9); tela('p03', d['p03'] * .78, -4, .7)
G = d['p04'] * .26; ev('p04', G, 'random_pop', -2, .5); grave('p04', G, 150, 40, .5, -1); ev('p04', G + .06, 'villager_hit3', -8, .9); soplo('p04', G + .05, .5, 900, 220, -6); ev('p04', G + .62, 'dig_snow1', -4, .6); ev('p04', G + .72, 'villager_yes2', -11, .8)
# 5 y 6 nadie enciende una vela
sopla('p05', d['p05'] * .52); [ev('p06', d['p06'] * q, 'random_click', -7 - 2 * k, .9 - .08 * k) for k, q in enumerate((.10, .24, .46, .68))]; soplo('p06', 0, d['p06'], 420, 160, -13)
# 7 y 8 pasos
[ev('p07', d['p07'] * q, 'step_wood1', -8 + 2 * k, .75) for k, q in enumerate((.18, .56))]; late('p07', d['p07'] * .36, -8)
[ev('p08', t, 'step_wood1', -4, .65) for t in np.arange(.05, d['p08'], .42)]; ev('p08', d['p08'] * .5, 'random_door_open', -14, .5, .3)
# 9, 10 y 11 la vela, la mano y la pared
prende('p09', d['p09'] * .28, -4); ev('p09', d['p09'] * .4, 'fire_fire', -20, 1.3, 0, d['p09'] * .55); tela('p10', d['p10'] * .18, -7, 1.3); nota('p10', d['p10'] * .62, 3, -10)
k = d['p11'] * .22; ojo('p11', k, -6); grave('p11', k, 66, 50, .8, -3); [nota('p11', k + .02 + .06 * i, s, -10) for i, s in enumerate((3, 6))]; tela('p11', d['p11'] * .40, -7, .7)
# 12 y 13 a oscuras
sopla('p12', d['p12'] * .50, -4); [ojo('p13', .05 + d['p13'] * .62 * (i / 26) ** 1.6, -15, (-.6, .6, 0)[i % 3]) for i in range(0, 26, 2)]; grave('p13', d['p13'] * .1, 44, 66, d['p13'] * .8, -5); late('p13', d['p13'] * .3, -5); late('p13', d['p13'] * .7, -4)
# 14 y 15 a correr
ev('p14', 0, 'random_door_open', -8, 1.1); pasos_('p14', .02, d['p14'], -8, .185, 1.2); soplo('p14', 0, d['p14'], 160, 640, -5); ev('p14', .10, 'villager_hit2', -12, 1.3)
pasos_('p15', .02, d['p15'], -7, .185, 1.2); soplo('p15', 0, d['p15'], 300, 1300, -6); tela('p15', d['p15'] * .84, -4, .7); grave('p15', d['p15'] * .84, 100, 46, .35, -4)
# 16 y 17 amanece
soplo('p16', d['p16'] * .08, d['p16'] * .52, 1400, 240, -8); [nota('p16', d['p16'] * .16 + .09 * k, s, -9) for k, s in enumerate((0, 4, 7, 12))]; [tela('p17', t, -11, 1.3) for t in np.arange(.02, d['p17'], .42)]; [ev('p17', t, 'step_gravel1', -10, .9, 0, .16) for t in np.arange(.42, d['p17'], .42)]; ev('p17', .15, 'villager_yes1', -13, 1.2, .4)
# 18 te pisan
[(ev('p18', t, 'step_gravel%d' % (1 + i % 2), -4, .7), grave('p18', t, 110, 46, .22, -4)) for i, t in enumerate(np.arange(.12, d['p18'], .36))]; ev('p18', .2, 'villager_idle2', -13, 1.)
# 19 se va a tu casa contigo a rastras
pasos_('p19', .04, d['p19'], -10, .35, 1.); arrastre('p19', 0, d['p19'], -12); k = d['p19'] * .5; grave('p19', k, 70, 48, .8, -4); [nota('p19', k + .06 * i, s, -10) for i, s in enumerate((0, 3, 6))]
# 20 y 21 pasa el dia y vuelve la noche
soplo('p20', 0, d['p20'], 700, 180, -11); [ev('p20', t, 'step_gravel1', -14, 1.4, 0, .1) for t in np.arange(.05, d['p20'] * .8, .17)]; nota('p20', d['p20'] * .7, -5, -11)
ojo('p21', d['p21'] * .20, -8); late('p21', d['p21'] * .1, -8); despega('p21', d['p21'] * .42, d['p21'] * .58, -7)

# musica: "Danse Macabre" entra fuerte en el segundo 22,75; se empieza ahi para que se oiga desde el primer fotograma (antes va casi en silencio)
musica(0, TOT, 22.6, 0, .02, .05)
FIN = P['p13'][0]       # a partir de aqui, cuando todo es sombra, la musica sube

# hueco para la voz: baja efectos y musica solo donde apretaban una palabra (segundo inicial, final, dB)
def hueco(a, b, db):
    t = np.arange(len(FX)) / SR; g = np.interp(t, [a - .06, a, b, b + .12], [0, 1, 1, 0])
    for X, k in ((FX, 1), (MU, .5)): X *= (10 ** (db * k * np.interp(np.arange(len(X)) / SR, t, g) / 20))[:, None].astype(X.dtype)
for h in ((2.12, 3.4, -5), (4.9, 5.4, -5), (7.7, 8.35, -4), (12.65, 13.0, -4), (22.45, 23.35, -4)): hueco(*h)
