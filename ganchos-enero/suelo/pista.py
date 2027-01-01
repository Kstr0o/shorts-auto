# Pista de sonido de la aldea que no pisa el suelo. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def grava(p, t, db=-4, tn=.8): [ev(p, t + .03 * k, 'dig_gravel%d' % (1 + k), db - 2 * k, tn + .1 * k, (0, -.3, .3)[k], .25) for k in range(3)]
def palos(p, a, b, db=-9, cada=.13): [ev(p, t, 'step_wood%d' % (1 + k % 4), db, 1.3 + .1 * (k % 3), (-.4, .4, 0)[k % 3], .09) for k, t in enumerate(np.arange(a, b, cada))]
def tararea(t, s, dur, db, pan=0., oct_=0, des=0.):
    """Un vecino cantando con la boca cerrada: armonicos nasales con vibrato y ataque blando. s semitonos sobre el do central."""
    n = int((dur + .10) * SR); u = np.arange(n) / SR; f = 261.63 * 2 ** ((s + 12 * oct_ + des) / 12) * (1 + .012 * np.sin(2 * math.pi * 5.4 * u) * np.clip(u / .2, 0, 1) - .03 * np.exp(-u / .03)); F = np.cumsum(f) / SR * 2 * math.pi; f0 = f.mean()
    x = sum(np.sin(k * F) / k * (math.exp(-((k * f0 - 260) / 190) ** 2) + .5 * math.exp(-((k * f0 - 1050) / 260) ** 2) + .05) for k in range(1, 13)); x = x / (abs(x).max() + 1e-6) * np.clip(u / .05, 0, 1) * np.clip((dur + .10 - u) / .10, 0, 1); pon(t, np.stack([x, x], 1).astype(np.float32), db, pan)
def nana(t0, cada, N, db):
    """La nana de Brahms (1868, sin derechos): el arpa lleva la melodia y los tres vecinos la tararean. N: cuantas notas."""
    t = t0
    for k, (s, c) in enumerate(((4, 1), (4, 1), (7, 3), (4, 1), (4, 2), (7, 4), (4, 1), (7, 1), (12, 2), (11, 3), (9, 1), (9, 2), (7, 3))[:N]):
        q = db - 5 * (t > P['p20'][0]); ev('p01', t, 'note_harp2', q - 3, 523.25 * 2 ** (s / 12) / 2 / 369.99, 0, sale=.12)
        for pan, o, e in ((-.35, -1, .06), (.35, -1, -.08)) + (((0, 0, .1),) if t < P['p20'][0] else ()): tararea(t + rng.uniform(0, .025), s, c * cada * .92, q - 2 * (o == 0), pan, o, e)
        t += c * cada

# 1 a 3 te caes; la calle se para; la cara en la tierra
G = .34; ev('p01', .0, 'villager_hit2', -8, 1.25, 0, .3); soplo('p01', 0, G, 1500, 500, -12); grava('p01', G - .01, 0, .7); grave('p01', G - .01, 130, 42, .35, 0); ev('p01', G + .04, 'villager_hit1', -5, .9, 0, .45); tela('p01', G, -3, .6)
palos('p02', .0, .34, -7); [ev('p02', .40, 'step_wood%d' % k, -5, .9, pan, .2) for k, pan in ((1, -.4), (3, .4))]; ev('p02', .44, 'chicken_say1', -13, 1.2, .4, .3)
grava('p03', .25, -12, 1.3); ev('p03', .55, 'random_pop', -13, .7)
# 4 a 7 nadie respira: todos cogen aire a la vez y se acaba el sonido
soplo('p04', .20, .40, 500, 2400, -4); [tela('p04', .5 + .02 * k, -9, 1.5, pan) for k, pan in enumerate((-.4, .4, 0))]
late('p05', .15, -4); late('p05', .85, -4)
late('p06', .10, -3, 1.1); ev('p06', .45, 'dig_cloth2', -14, 2.2, .3, .12)
ev('p07', .36, 'dig_cloth1', -12, 1.3, 0, .2)
# 8 a 10 te levantas, te ries, saltas
grava('p08', .08, -10, 1.1); grava('p08', .36, -11, 1.2)
[ev('p09', .05 + .13 * k, 'villager_yes%d' % (1 + k % 3), -8, 1.55, 0, .12) for k in range(4)]
tela('p10', .02, -5, 1.1); soplo('p10', .02, .4, 400, 1100, -12); grava('p10', .48, 1, .7); grave('p10', .48, 110, 38, .5, 1)
# 11 el suelo coge aire
soplo('p11', 0, d['p11'] + .1, 90, 420, 2); soplo('p11', .1, d['p11'] - .1, 300, 900, -8); ev('p11', .05, 'additions_earth_crack', -7, .7); [ev('p11', t, 'dig_gravel%d' % (1 + k % 3), -12 + k, .6, (-.4, .4)[k % 2], .3) for k, t in enumerate(np.arange(.1, d['p11'] - .1, .2))]; palos('p11', .5, d['p11'], -13, .16)
# 12 a 14 arriba van
grave('p12', 0, 100, 40, .4, -2); ev('p12', .05, 'cow_say1', -4, 1.25, -.2, .8); ev('p12', .35, 'chicken_hurt1', -9, 1.1, .4, .4); soplo('p12', 0, .6, 400, 1300, -10)
ev('p13', .0, 'random_pop', -2, .5); ev('p13', .05, 'liquid_splash', -4, 1.1, 0, .5); ev('p13', .12, 'villager_hit4', -10, 1.2, .2, .4)
ev('p14', .0, 'dig_wood1', -2, .5, -.3, .4); ev('p14', .18, 'dig_wood2', -3, .45, .3, .4); ev('p14', .1, 'random_door_open', -8, .7, .4, .5); [ev('p14', .25 + .12 * k, 'villager_hit%d' % k, -9, 1. + .1 * k, pan, .4) for k, pan in ((1, -.5), (3, .5))]; soplo('p14', .05, d['p14'] - .05, 900, 250, -6)
# 15 a 17 debajo hay pelo; es su espalda; se despierta
grava('p15', .12, -4, .8); ev('p15', .15, 'dig_grass1', -6, .8, 0, .25); ev('p15', .60, 'cat_purr1', -5, .6, 0, d['p15'] - .55, sale=.1)
ev('p16', .0, 'cat_purr2', -2, .42, 0, d['p16'], sale=.15); soplo('p16', .0, 1.2, 1400, 200, -6); grave('p16', .9, 60, 28, 1., 0); nota('p16', .9, -5, -8, 'note_bell')
tela('p17', .12, 0, .4); ev('p17', .14, 'liquid_lavapop', -9, .5, 0, .2); grave('p17', .14, 70, 34, .6, -2); ev('p17', .50, 'cat_meow1', -4, .36, 0, d['p17'] - .5, sale=.2); tela('p17', .86, -5, .5)
# 18 a 21 la nana
nana(P['p18'][0] + .04, .215, 13, -9)
ev('p18', .02, 'cow_say2', -19, .8, -.5, .5); ev('p21', .1, 'cat_purr1', -4, .45, 0, d['p21'] - .1, sale=.3)
# 22 y 23 de puntillas, a la cama, y otra vez
[ev('p22', t, 'step_gravel%d' % (1 + k % 2), -12, 1.4, (-.1, .1)[k % 2], .1) for k, t in enumerate(np.arange(.2, d['p22'] - .1, .42))]; ev('p22', .05, 'cat_purr3', -12, .45, 0, d['p22'] - .05, sale=.1)
tela('p23', .05, -7, .8); ev('p23', .10, 'step_wood2', -11, .6, 0, .25); tela('p23', d['p23'] * .40, -10, .7); ev('p23', d['p23'] * .62, 'step_wood3', -8, .55, 0, .3); soplo('p23', d['p23'] * .78, d['p23'] * .22, 500, 1500, -9)

# musica: arranca con la caida, se corta en seco cuando dejan de respirar, vuelve cuando te ries, se corta cuando el suelo respira y vuelve con todo volando; desde el lomo, solo ella y la nana
musica(0, P['p04'][0] + .2, 0, 0, .0, .03); musica(P['p08'][0], P['p11'][0], 8, 0, .02, .03); musica(P['p12'][0], P['p15'][0], 16, 1, .0, .05); musica(P['p22'][0], TOT, 0, -1, .03, .05)
FIN = TOT

# huecos en efectos y musica para que se oiga cada palabra (medido con tapa.py)
def hueco(a, b, db):
    t = np.arange(len(FX)) / SR; g = np.interp(t, [a - .06, a, b, b + .12], [0, 1, 1, 0])
    for X, k in ((FX, 1), (MU, .6)): X *= (10 ** (db * k * g / 20))[:, None].astype(X.dtype)
for h in ((0.98, 1.36, -2), (2.75, 2.87, -3), (8.54, 8.65, -3), (8.97, 9.05, -2), (10.55, 10.83, -5), (11.08, 11.40, -3), (17.03, 17.36, -2), (17.91, 18.37, -5), (18.91, 19.89, -4), (22.67, 22.91, -3), (23.90, 24.25, -6)): hueco(*h)
