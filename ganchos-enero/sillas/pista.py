# Pista de sonido de la aldea donde muere el ultimo en sentarse. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def anda_(p, a, b, paso_=.34, db=-10, pan=0.):
    t = a
    while t < b: ev(p, t, 'step_gravel%d' % rng.integers(1, 4), db, 1.1, pan, .16); t += paso_
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def camp(p, t, db=-3): ev(p, t, 'block_bell_use1', db, .92); ev(p, t + .30, 'block_bell_use2', db - 7, .92)
def rayo_(p, t, db=-3): ev(p, t, 'random_explode1', db - 3, 1.5, 0, .5); ev(p, t, 'weather_thunder1', db - 1, 1.25, 0, 1.6, sale=.6); grave(p, t, 130, 28, 1.2, 3)
def cruje(p, a, n, dt, db=-9, tn=.8): [ev(p, a + dt * k, 'dig_wood%d' % (1 + k % 4), db - .8 * (k % 3), tn + .07 * (k % 4), (-.3, .3)[k % 2], .15) for k in range(n)]

# 1 y 2 el rayo y el sombrero
rayo_('p01', 0, -5); ev('p01', .02, 'villager_hit1', -10, .9); ev('p01', .28, 'random_fizz', -10, .7); [ev('p01', .86 + .06 * k, 'dig_gravel%d' % (1 + k), -10 - k, 1.2, (-.2, .2)[k % 2], .2) for k in range(3)]
tela('p02', .03, -13, .8); soplo('p02', 0, d['p02'], 300, 260, -18)
# 3 y 4 las sillas y tu
soplo('p03', 0, d['p03'], 1400, 300, -12); [nota('p03', .08 + d['p03'] * .75 * k / 11, (0, 3, 7)[k % 3] + 12 * (k // 6), -17, 'note_hat' if k % 2 else 'note_harp2') for k in range(12)]
k = d['p04'] * .42; tela('p04', k, -6, 1.); nota('p04', k + .12, 1, -7); nota('p04', k + .12, 7, -9); grave('p04', k + .12, 90, 40, .6, -5)
# 5 a 7 campana, carrera, y ella
camp('p05', .08, -2); ev('p05', .28, 'villager_hit3', -13, 1.2, -.4); anda_('p05', .34, d['p05'], .11, -9)
k = d['p06'] * .46; anda_('p06', 0, k, .10, -5); ev('p06', k, 'dig_wood2', -2, .7); grave('p06', k, 110, 45, .4, -2); cruje('p06', k + .1, 3, .11, -10)
k = d['p07'] * .70; anda_('p07', 0, .22, .1, -7); ev('p07', .22, 'dig_wood1', -7, 1.); soplo('p07', d['p07'] * .2, d['p07'] * .5, 200, 1800, -9); rayo_('p07', k, -3)
# 8 la silla se deshace
k = d['p08'] * .30; cruje('p08', 0, 3, .1, -9, 1.1); cruje('p08', k, 9, .07, -3, .7); ev('p08', k, 'dig_gravel1', -4, .8, 0, .4); soplo('p08', k, .6, 1800, 300, -10)
# 9 a 11 nadie se levanta
cruje('p09', .1, 5, d['p09'] / 5.2, -12, .6); tela('p09', .2, -9, .7); soplo('p09', 0, d['p09'], 260, 220, -17)
tela('p10', .1, -9, .9); tela('p10', d['p10'] * .55, -9, 1.); cruje('p10', .2, 2, .35, -9, .65)
k = d['p11'] * .55; ev('p11', .05, 'villager_idle3', -14, .7, .3); tela('p11', k, -2, .9); ev('p11', k + .05, 'villager_hit2', -7, 1.1, .3)
# 12 se la llevan
[(ev('p12', .05 + .42 * k, 'step_gravel%d' % (1 + k % 3), -3, .55, 0, .34), cruje('p12', .15 + .42 * k, 1, .1, -8, .55)) for k in range(int(d['p12'] / .42))]; [nota('p12', .06 + .21 * k, (0, 0, 3, 0)[k % 4], -16) for k in range(int(d['p12'] / .21))]
# 13 a 15 quedais dos
soplo('p13', 0, d['p13'], 900, 200, -12); nota('p13', .1, -5, -7); nota('p13', .1, 2, -9)
cruje('p14', .1, 1, .1, -5, .6); grave('p14', .05, 80, 40, .8, -4); late('p15', .1, -4); late('p15', .1 + d['p15'] * .5, -3); ev('p15', d['p15'] * .55, 'dig_wood3', -8, 1.1)
# 16 y 17 campana y hachazo
camp('p16', .02, -2); anda_('p16', .1, d['p16'], .10, -4); k = d['p17'] * .40; soplo('p17', 0, k, 200, 2200, -8); anda_('p17', 0, k, .11, -9, .4); ev('p17', k, 'random_break', 0, .8); cruje('p17', k, 7, .06, -2, .65); grave('p17', k, 130, 34, .8, 3)
# 18 y 19 la nube no sabe a quien darle
[soplo('p18', d['p18'] * k / 3, d['p18'] / 3, (300, 700)[k % 2], (700, 300)[k % 2], -11) for k in range(3)]; ev('p18', .1, 'weather_thunder2', -13, .8, 0, 1.4, sale=.5)
grave('p19', 0, 50, 46, d['p19'], -5); ev('p19', .15, 'weather_thunder3', -12, .7, 0, 1.2, sale=.5)
# 20 un dia, dos, tres
[(ev('p20', d['p20'] / 3 * k + .02, 'random_click', -4, .8 - .1 * k), nota('p20', d['p20'] / 3 * k + .02, (7, 3, 0)[k], -7), grave('p20', d['p20'] / 3 * k, 90 - 14 * k, 42, .5, -4)) for k in range(3)]
# 21 las rodillas
[ev('p21', .05 + .085 * k, 'dig_wood%d' % (1 + k % 4), -15, 1.7, (-.2, .2)[k % 2], .05) for k in range(int(d['p21'] / .085))]; late('p21', .2, -6)
# 22 se va sentando; enlaza con el rayo del principio
cruje('p22', .1, 4, .3, -9, .6); [late('p22', .1 + .42 * k, -6 + 1.2 * k) for k in range(int((d['p22'] - .2) / .42))]; soplo('p22', d['p22'] * .35, d['p22'] * .64, 160, 2600, -5); grave('p22', d['p22'] * .4, 44, 70, d['p22'] * .58, -3)

# musica: la subida fuerte de la cancion cae en el hachazo (p17); SUBE = segundo de la cancion en que sube
SUBE = 47.04; FIN = P['p17'][0] + d['p17'] * .40; musica(0, TOT, max(0, SUBE - FIN), 0, .02, .05)

# hueco para la voz: baja efectos y musica solo donde tapaban una palabra (segundo inicial, final, dB)
def hueco(a, b, db):
    t = np.arange(len(FX)) / SR; g = np.interp(t, [a - .06, a, b, b + .12], [0, 1, 1, 0])
    for X, k in ((FX, 1), (MU, .5)): X *= (10 ** (db * k * np.interp(np.arange(len(X)) / SR, t, g) / 20))[:, None].astype(X.dtype)
for h in ((16.88, 17.1, -7), (20.18, 20.6, -6)): hueco(*h)
