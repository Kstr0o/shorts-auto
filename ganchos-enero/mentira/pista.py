# Pista de sonido de la aldea donde llueve encima de quien miente. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def cae_(p, a, b, db=-9, tn=1., pan=0., bajo=None):         # chaparron de una sola nube, de a hasta b
    x = np.tile(np.concatenate([son('weather_rain%d' % k) for k in (1, 2, 3)]), (3, 1)); x = tono(x, tn)[:int((b - a) * SR)]; pon(P[p][0] + a, rampa(filtro(x, bajo) if bajo else x, .05, .06), db, pan)
def fuego_(p, a, b, db=-6): x = np.tile(son('fire_fire'), (4, 1))[:int((b - a) * SR)]; pon(P[p][0] + a, rampa(x, .04, .08), db)
def gota_(p, t, db=-4, tn=1.): ev(p, t, 'random_pop', db, 2. * tn); ev(p, t + .01, 'liquid_splash', db - 9, 1.9 * tn, 0, .16)
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def anda_(p, a, b, paso_=.34, db=-10):
    t = a
    while t < b: ev(p, t, 'step_gravel%d' % rng.integers(1, 4), db, 1.1, 0, .16); t += paso_
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la

# 1 y 2 el panadero bajo su chaparron
cae_('p01', 0, d['p01'], -6); ev('p01', .05, 'villager_hit1', -10, 1.1); [tela('p01', .1 + .24 * k, -14, 1.4) for k in range(int(d['p01'] / .24))]
cae_('p02', 0, d['p02'], -5, 1., 0, 5200); soplo('p02', 0, .22, 500, 2200, -10); ev('p02', .20, 'villager_idle3', -9, 1.5, .3); ev('p02', d['p02'] * .55, 'random_pop', -9, 1.3)
# 3 la casa en llamas
ev('p03', 0, 'fire_ignite', -2, .8); fuego_('p03', 0, d['p03'], -2); grave('p03', .02, 95, 32, 1., 0); soplo('p03', 0, .5, 180, 900, -5); [ev('p03', .4 + .37 * k, 'dig_wood%d' % (1 + k % 4), -12, .6, (-.4, .4)[k % 2]) for k in range(int((d['p03'] - .4) / .37))]
# 4 y 5 dentro
fuego_('p04', 0, d['p04'], -1); anda_('p04', .04, d['p04'] * .85, .19, -5); soplo('p04', 0, d['p04'] * .6, 300, 1500, -9); grave('p04', d['p04'] * .7, 80, 34, .6, -6)
fuego_('p05', 0, d['p05'], -6); tela('p05', .22, -6, .9); [tela('p05', .4 + .09 * k, -19, 2.) for k in range(max(0, int((d['p05'] - .4) / .09)))]      # las rodillas
# 6 el chaparron aplasta el fuego
G = .28; fuego_('p06', 0, 1., -4); soplo('p06', 0, G, 200, 1400, -7); grave('p06', G, 120, 28, 1.2, 3); cae_('p06', G, d['p06'], 0, .9); ev('p06', G + .1, 'random_fizz', -2, .8); ev('p06', G + .45, 'random_fizz', -6, .65, .3); ev('p06', G + .8, 'random_fizz', -10, .6, -.3); ev('p06', G + .05, 'damage_hit2', -8, 1.1)
# 7 y 8 ceniza; el mechero
soplo('p07', 0, d['p07'], 400, 220, -15); tela('p07', .36, -5, .8); [gota_('p07', .3 + .33 * k, -17, .9) for k in range(int(d['p07'] / .33))]; ev('p07', .7, 'random_fizz', -17, .7)
ev('p08', .30, 'dig_gravel1', -9, 1.4, 0, .15); ev('p08', .42, 'armor_equip_generic2', -5, 1.3); ev('p08', d['p08'] * .8, 'fire_ignite', -8, 1.5, 0, .2); nota('p08', d['p08'] * .8, 1, -8); nota('p08', d['p08'] * .8, 7, -10)
# 9 a 12 la fila
anda_('p09', .05, d['p09'], .35, -6); k = .16; tela('p10', .05, -4, 1.1); ev('p10', k, 'random_click', -4, .9); grave('p10', k, 105, 42, .5, -3); ev('p10', k + .1, 'villager_hit2', -9, 1.15)
[ev('p11', .06 + .13 * k, 'villager_no%d' % (1 + k % 3), -8 - k, (1., 1.45, .95, 1.1, .9)[k], (-.5, -.3, 0, .3, .5)[k]) for k in range(5)]
soplo('p12', 0, d['p12'], 900, 1500, -16); nota('p12', .35, 12, -12, 'note_icechime')
# 13 la cortina de agua y la nube encima de su tejado
k = d['p13'] * .30; cae_('p13', 0, d['p13'], -7, 1.1); [gota_('p13', .08 + .21 * j, -10, 1. + .1 * (j % 3)) for j in range(int(k / .21) + 1)]; soplo('p13', k, d['p13'] * .55, 220, 1600, -8); grave('p13', d['p13'] * .82, 85, 28, 1.3, 0); ev('p13', d['p13'] * .82, 'weather_thunder1', -9, .9, 0, 1.4, sale=.5)
# 14 el tiron
k = d['p14'] * .28; cae_('p14', 0, d['p14'], -9, 1., .3); tela('p14', k, 0, .8); grave('p14', k, 115, 40, .5, -2); soplo('p14', k, .45, 300, 2200, -6); ev('p14', k + .04, 'villager_hit3', -6, 1.); ev('p14', k + .15, 'liquid_splash', -8, 1.2, 0, .5); anda_('p14', k + .1, d['p14'] * .8, .16, -7)
# 15 y 16 la pregunta y la primera gota
tela('p15', .05, -8, 1.); ev('p15', .12, 'random_click', -8, .9); [late('p15', .2 + .5 * j, -9) for j in range(max(1, int(d['p15'] / .5)))]
k = d['p16'] * .55; soplo('p16', d['p16'] * .1, k, 900, 160, -11); gota_('p16', k, 1, .9); ev('p16', k + .06, 'villager_idle2', -10, 1.2)
# 17 el diluvio
k = d['p17'] * .22; soplo('p17', 0, k, 200, 1600, -6); grave('p17', k, 125, 28, 1.2, 4); cae_('p17', k, d['p17'], 1, .85); ev('p17', k + .05, 'villager_hit4', -7, .95); anda_('p17', k + .12, k + .4, .15, -9)
# 18 todos giran la cabeza a la vez
[tela('p18', .24 + .05 * j, -7, .9 + .08 * j, (-.4, .4, 0, .3, -.3)[j]) for j in range(5)]; grave('p18', .36, 90, 36, .8, -2)
# 19 la mano
tela('p19', .3, -8, 1.1); [gota_('p19', .2 + .31 * j, -14, .9) for j in range(int(d['p19'] / .31))]; late('p19', d['p19'] * .55, -5); late('p19', d['p19'] * .55 + .5, -5)
# 20 dices que si; enlaza con el chaparron del principio
k = d['p20'] * .34; tela('p20', .12, -9, 1.); soplo('p20', .05, k, 900, 150, -10); gota_('p20', k, 0, .9); gota_('p20', k + .22, -4, 1.); gota_('p20', k + .36, -6, 1.1); cae_('p20', k + .4, d['p20'], -10); cae_('p20', d['p20'] * .75, d['p20'], -9)

# musica: la subida fuerte de la cancion cae cuando la camara descubre la nube del tejado (p13); SUBE = segundo de la cancion en que sube
SUBE = 0.; FIN = P['p13'][0] + d['p13'] * .3; musica(0, TOT, max(0, SUBE - FIN), 0, .02, .05)
