# Pista de sonido de la aldea donde hay que dar de comer a tu casa. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def pasos_(p, a, b, db=-12, paso_=.26, tn=1.1, que='step_gravel', n=2):
    t = a
    while t < b: ev(p, t, '%s%d' % (que, rng.integers(1, n + 1)), db, tn, 0, .16); t += paso_
def bocado(p, t, db=-6): ev(p, t, 'random_eat%d' % rng.integers(1, 4), db, .55, 0, .3); ev(p, t, 'dig_wood%d' % rng.integers(1, 4), db - 2, .55, 0, .25); grave(p, t, 90, 45, .22, db - 2)
def mastica(p, a, b, db=-8, paso_=.503):
    t = a
    while t < b: bocado(p, t, db); t += paso_
def cruje(p, t, db=-8, tn=.6): ev(p, t, 'random_door_open', db, tn, 0, .5); ev(p, t + .03, 'random_wood_click', db - 3, .6)
def portazo(p, t, db=-2): ev(p, t, 'random_door_close', db, .7); ev(p, t, 'dig_wood2', db - 1, .5); grave(p, t, 130, 40, .45, db)
def piso(p, t, k=0, db=-3): ev(p, t, 'random_pop', db, .55 + .12 * k); ev(p, t, 'dig_wood%d' % (1 + k % 3), db - 2, .7); grave(p, t, 110 + 20 * k, 50, .35, db - 2); [nota(p, t + .02 + .05 * i, x + 2 * k, -12) for i, x in enumerate((0, 4, 7))]

# 1 se come a alguien; 2 el vecino da de comer a la suya
mastica('p01', .12, d['p01'], -7); ev('p01', .02, 'villager_hit1', -9, 1.15); ev('p01', d['p01'] * .55, 'villager_hit3', -11, 1.2)
G = d['p02'] * .46; cruje('p02', .02, -13, 1.2); ev('p02', G, 'random_eat2', -7, 1.2); mastica('p02', G + .25, d['p02'], -14, .24); ev('p02', G + .25, 'villager_yes1', -14, 1.1, .3)
# 3 y 4 vuelves a casa y te mira
k = d['p03'] * .42; pasos_('p03', .02, k, -11, .24); cruje('p03', d['p03'] * .34, -6, .55); k = d['p03'] * .55; grave('p03', k, 70, 52, .8, -3); ev('p03', k, 'additions_bubbles1', -7, .5, 0, .8); ev('p03', k + .08, 'liquid_lavapop', -9, .5)
soplo('p04', 0, d['p04'], 260, 420, -12); cruje('p04', .05, -8, .5); ev('p04', d['p04'] * .5, 'random_drink', -11, .8, 0, .2)
# 5 y 6 el pan va y vuelve
L, G = d['p05'] * .34, d['p05'] * .62; soplo('p05', L - .05, G - L + .05, 500, 1500, -10); cruje('p05', L * .6, -11, .8); bocado('p05', G, -3); mastica('p05', G + .28, d['p05'], -11, .37)
L = d['p06'] * .36; ev('p06', .05, 'liquid_lavapop', -9, .6); ev('p06', L - .02, 'random_pop', -4, .6); soplo('p06', L, .22, 1500, 700, -6); ev('p06', L + .20, 'dig_cloth1', -1, .8); ev('p06', L + .20, 'damage_hit2', -6, 1.1); grave('p06', L + .20, 120, 60, .2, -6); ev('p06', L + .62, 'dig_cloth3', -13, 1.3)
# 7 el cerdo
L, A7, G = d['p07'] * .36, d['p07'] * .50, d['p07'] * .74; pasos_('p07', .03, A7, -13, .24); ev('p07', .05, 'pig_say1', -9, 1.); cruje('p07', L * .5, -10, .6); ev('p07', L, 'dig_snow1', -5, .7); soplo('p07', A7, G - A7, 400, 1600, -8); ev('p07', A7 + .03, 'pig_say2', -7, 1.35); portazo('p07', G, -2); bocado('p07', G + .02, -5); ev('p07', A7 + .3, 'dig_gravel2', -10, .9)
# 8 el eructo; 9 brota un piso
G = d['p08'] * .42; ev('p08', G - .03, 'random_burp', 0, .55); ev('p08', G, 'random_burp', -4, .8); soplo('p08', G, .5, 300, 1200, -6); grave('p08', G, 80, 46, .6, -4)
G = d['p09'] * .36; ev('p09', .02, 'dig_wood1', -14, .5); soplo('p09', 0, G, 200, 900, -12); piso('p09', G, 0, -1); ev('p09', G + .3, 'villager_hit2', -13, 1.1, -.3)
# 10 y 11 toda la despensa y piso tras piso
[tela('p10', t, -10, 1.3) for t in np.arange(.02, d['p10'], .21)]; mastica('p10', .14, d['p10'], -9, .39)
[tela('p11', t, -14, 1.3) for t in np.arange(.02, d['p11'], .21)]; [piso('p11', d['p11'] * q, k + 1, -2) for k, q in enumerate((.12, .38, .64))]
# 12 la mas grande
[nota('p12', .10 + .09 * k, s, -9) for k, s in enumerate((0, 4, 7, 12, 16))]; soplo('p12', d['p12'] * .2, d['p12'] * .7, 300, 700, -14)
# 13 no queda nada
[ev('p13', t, 'random_wood_click', -9, .8, 0, .12) for t in np.arange(.04, d['p13'] * .5, .185)]; k = d['p13'] * .30; ev('p13', k + .5, 'random_click', -8, 1.6); cruje('p13', d['p13'] * .6, -7, .5); nota('p13', d['p13'] * .45, 3, -10); nota('p13', d['p13'] * .45 + .15, -3, -10)
# 14 y 15 la casita
[ev('p14', t, 'random_wood_click', -12, 1.5, 0, .08) for t in np.arange(d['p14'] * .2, d['p14'], .09)]; ev('p14', d['p14'] * .3, 'villager_hit4', -9, 1.2, .3); soplo('p14', 0, d['p14'], 180, 520, -8); grave('p14', d['p14'] * .15, 60, 60, .8, -9)
G = d['p15'] * .55; soplo('p15', 0, G, 260, 1500, -6); portazo('p15', G, 0); ev('p15', G, 'random_break', -2, .6); ev('p15', G + .05, 'random_glass1', -7, .8); ev('p15', G, 'dig_stone1', -3, .6); [bocado('p15', t, -6) for t in np.arange(G + .30, d['p15'], .42)]
# 16 traga y te mira
[bocado('p16', t, -8) for t in np.arange(.06, d['p16'] * .36, .39)]; ev('p16', d['p16'] * .42, 'random_drink', -4, .45, 0, .3); k = d['p16'] * .52; cruje('p16', k, -5, .5); late('p16', k + .15, -4); late('p16', k + .62, -3)
# 17 y 18 se vende
G = d['p17'] * .40; soplo('p17', G - .12, .12, 600, 1600, -10); ev('p17', G, 'dig_wood3', -1, .9); ev('p17', G, 'dig_gravel1', -5, .8); grave('p17', G, 120, 60, .25, -5); ev('p18', d['p18'] * .45, 'random_orb', -7, .9); ev('p18', d['p18'] * .1, 'villager_yes2', -14, 1.05, .3)
# 19 y 20 el nuevo
ev('p19', .08, 'villager_haggle2', -13, 1.05); pasos_('p19', .05, d['p19'], -15, .39, 1.3)
G = d['p20'] * .74; cruje('p20', d['p20'] * .16, -8, .5); soplo('p20', d['p20'] * .2, G - d['p20'] * .2, 160, 700, -11); ev('p20', G - .03, 'dig_snow1', -5, .7); portazo('p20', G + .06, -1); ev('p20', G + .10, 'villager_hit1', -7, 1.15); [bocado('p20', t, -7) for t in np.arange(G + .30, d['p20'], .42)]

# musica: la subida fuerte de la cancion cae cuando brota el primer piso (p09); SUBE = segundo de la cancion en que sube
SUBE = 70.; FIN = P['p09'][0] + d['p09'] * .36; musica(0, TOT, max(0, SUBE - FIN), 0, .02, .05)
