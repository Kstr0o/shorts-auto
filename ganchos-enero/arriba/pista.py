# Pista de sonido de la aldea donde te caes hacia arriba. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
de = lambda p, k, fin=False: T[k][1 if fin else 0] - P[p][0]     # segundo del plano p en que empieza (o acaba) la frase k
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def tierra(p, a, b, db=-13):
    t = a
    while t < b: ev(p, t, ('dig_gravel%d', 'dig_grass%d')[int(rng.integers(0, 2))] % rng.integers(1, 4), db, rng.uniform(.9, 1.5), rng.uniform(-.6, .6), .14); t += .11
def sube(p, a, b, db=-7): soplo(p, a, b - a, 200, 2600, db)          # aire que tira hacia arriba
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la

# 1 y 2 la madre se cae al cielo; el pie se le va a los .75
g = .75; ev('p01', .02, 'villager_hit1', -9, 1.25); tierra('p01', 0, g, -14); sube('p01', 0, g, -9); [tela('p01', .08 + .16 * k, -13, 1.4) for k in range(4)]; tela('p01', g, -1, .9); ev('p01', g, 'random_pop', -4, .8); grave('p01', g, 110, 40, .5, -4); sube('p01', g, d['p01'], -5); ev('p01', g + .16, 'damage_fallsmall', -9, 1.2)
sube('p02', 0, d['p02'], -4); ev('p02', .10, 'villager_hit2', -10, 1.2, 0, .5, 3000)
# 3 le tira de la manga y senala
[tela('p03', .10 + .35 * k, -8, 1.3, -.2) for k in range(3)]; ev('p03', .5, 'villager_idle2', -13, 1.5, -.2)
# 4 el zapato cambia de manos
tela('p04', d['p04'] * .5, -7, .9); nota('p04', d['p04'] * .5, 3, -12)
# 5 nudo en el poste y vuelta en la cintura
[tela('p05', .10 + .42 * k, -5, .8, .2) for k in range(max(1, int(d['p05'] * .5 / .42)))]; ev('p05', d['p05'] * .5 + .26, 'armor_equip_generic2', -3, 1.); tela('p05', d['p05'] * .5 + .26, -5, .7)
# 6 levanta la vista: el aire se calla y vuelve
k = d['p06'] * .6; soplo('p06', 0, k, 1200, 200, -14); nota('p06', k, 7, -9, 'note_icechime'); grave('p06', k, 80, 34, .8, -6)
# 7 los pies se despegan
tierra('p07', .10, d['p07'] * .6, -12); grave('p07', .18, 100, 34, .8, -2); sube('p07', .15, d['p07'], -5); tela('p07', .2, -6, 1.)
# 8 gallinas
sube('p08', 0, d['p08'], -8); ev('p08', .12, 'chicken_say1', -7, 1., .3); ev('p08', .52, 'chicken_hurt1', -4, 1.1); [tela('p08', .5 + .09 * k, -14, 1.8) for k in range(6)]; ev('p08', d['p08'] * .75, 'chicken_say2', -9, 1.2, -.3)
# 9 la nube: todo se apaga y se da la vuelta
k = d['p09'] * .5; soplo('p09', 0, k, 2600, 300, -7); soplo('p09', k, d['p09'] - k, 300, 2800, -5); nota('p09', k, 12, -9, 'note_icechime'); nota('p09', k + .12, 7, -11, 'note_icechime')
# 10 el batacazo
k = .30; ev('p10', k, 'damage_fallbig', 1, .9); ev('p10', k, 'dig_gravel2', -2, .7); grave('p10', k, 120, 30, .8, 2); tierra('p10', k + .05, k + .5, -14)
# 11 la camara gira y la aldea cuelga del cielo
k = d['p11'] * .30; soplo('p11', k, d['p11'] - k, 300, 1800, -8); grave('p11', d['p11'] * .84, 90, 30, 1., -3); [nota('p11', d['p11'] * .84 + .10 * j, s, -9, 'note_icechime') for j, s in enumerate((0, 7, 12))]
# 12 los que se cayeron, y ella con un pie descalzo
ev('p12', .10, 'villager_idle3', -9, 1.1, -.4); ev('p12', .42, 'villager_idle2', -11, .95, .4); t = .2; j = 0
while t < d['p12'] * .75: ev('p12', t, ('step_gravel%d' if j % 2 else 'step_cloth%d') % (1 + j % 2), -9 if j % 2 else -14, 1.1, 0, .2); t += .35; j += 1
# 13 le tapa los ojos
k = d['p13'] * .36; soplo('p13', d['p13'] * .1, k - d['p13'] * .1, 300, 1600, -11); tela('p13', k + .14, 0, .9); grave('p13', k + .14, 120, 50, .35, -5); ev('p13', k + .2, 'villager_hit3', -11, 1.15)
# 14 uno se suelta y lo agarran de los pies
tierra('p14', 0, .4, -14); sube('p14', 0, .42, -7); tela('p14', .42, 1, .8); grave('p14', .42, 110, 40, .5, -2); ev('p14', .30, 'villager_hit4', -8, 1.1); [tela('p14', .6 + .16 * k, -13, 1.3) for k in range(max(0, int((d['p14'] - .6) / .16)))]
# 15 el zapato entra
k = .12 + d['p15'] * .45; tela('p15', .15, -10, 1.2); ev('p15', k, 'armor_equip_generic2', -5, 1.2); [nota('p15', k + .08 * j, s, -9) for j, s in enumerate((3, 7, 10))]
# 16 la cuerda se deshilacha
k = d['p16'] * .42; [tela('p16', .05 + .39 * j, -11, .7) for j in range(max(1, int(k / .39)))]; ev('p16', k, 'random_break', -5, 1.3); ev('p16', k + .03, 'random_bow', -7, 1.4); [ev('p16', k + .10 + .13 * j, 'random_click', -12, 1.6) for j in range(3)]
# 17 la deja caer hacia la tierra
k = d['p17'] * .30; ev('p17', .10, 'armor_equip_generic2', -5, .9); soplo('p17', k, d['p17'] - k, 1800, 250, -5); [tela('p17', k + .07 * j, -13, 1.7) for j in range(max(1, int((d['p17'] - k) / .07)))]
# 18 el abrazo; luego levanta la cara
t = .05
while t < .42: ev('p18', t, 'step_gravel%d' % rng.integers(1, 4), -9, 1.4, .3, .15); t += .12
tela('p18', .45, -3, .8); k = d['p18'] * .75; soplo('p18', d['p18'] * .55, d['p18'] * .45, 200, 2200, -9); nota('p18', k, 7, -9, 'note_icechime')
# 19 se despega y ella lo agarra del pie: igual que al principio
tierra('p19', 0, d['p19'], -14); sube('p19', 0, .4, -5); tela('p19', .36, 0, .9); grave('p19', .40, 110, 40, .5, -3); ev('p19', .20, 'villager_hit1', -9, 1.5); [tela('p19', .55 + .16 * k, -13, 1.4) for k in range(max(0, int((d['p19'] - .55) / .16)))]; sube('p19', .5, d['p19'], -9)

# musica: la subida fuerte de la cancion cae en el batacazo (p10); SUBE = segundo de la cancion en que sube
SUBE = 0.; FIN = P['p10'][0] + .3; musica(0, TOT, max(0, SUBE - FIN), 0, .02, .05)
