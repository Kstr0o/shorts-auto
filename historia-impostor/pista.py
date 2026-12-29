# Pista de sonido del saqueador disfrazado. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
de = lambda p, k, fin=False: T[k][1 if fin else 0] - P[p][0]     # segundo del plano p en que empieza (o acaba) la frase k
TN = (1., 1.1, .88, 1.05, .94)                                  # la voz de cada aldeano
PAN = (-.5, -.25, 0, .25, .5)
def trueno(p, t, db=0., k=3): ev(p, t, 'weather_thunder%d' % k, -7 + db); grave(p, t, 80, 30, 1., -7 + db)
def bucle(p, n, t0, t1, db, tn=1., pan=0., bajo=None):
    L = len(son(n)) / SR / tn; t = t0
    while t < t1: ev(p, t, n, db, tn, pan, min(L, t1 - t), bajo, .25); t += L - .25
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def pasos_(p, w, t0, t1, db, tn=1., pan=0.):
    t = t0 + math.pi / w / 2
    while t < t1: ev(p, t, 'step_grass%d' % rng.integers(1, 4), db, tn, pan); ev(p, t, 'step_gravel%d' % rng.integers(1, 3), db - 6, tn, pan); t += math.pi / w
def coro(p, t, n='villager_idle%d', db=-11, paso=.05, m=3): [ev(p, t + paso * k, n % (1 + k % m), db, TN[k], PAN[k]) for k in range(5)]
def mastica(p, t1, db=-10):
    t = .05
    while t < t1: [ev(p, t + .02 * k, 'random_eat%d' % (1 + rng.integers(0, 3)), db, TN[k], PAN[k]) for k in (0, 2, 4)]; t += .29
def test_ok(p): ev(p, .10, 'toast_in', -8); [nota(p, .25 + .08 * k, s, -11) for k, s in enumerate((3, 7, 10, 15))]

# 1 el gancho: la ballesta se carga a la espalda; corte a los cinco con sus numeros
C1 = .75; ev('p01', 0, 'crossbow_loading_end', 2, 1.); grave('p01', 0, 100, 34, .5, -2); ev('p01', .16, 'armor_equip_generic2', -8, .9); ev('p01', .05, 'villager_yes1', -13, 1.05, -.2); trueno('p01', C1, 1, 1); [ev('p01', C1 + .04 + .11 * k, 'random_wood_click', -5, .9 + .08 * k, PAN[k]) for k in range(5)]; [ev('p01', C1 + .08 + .11 * k, 'villager_%s' % ('yes1', 'idle2', 'haggle1', 'yes2', 'idle3')[k], -12, TN[k], PAN[k]) for k in range(5)]
# 2 la vision
ev('p02', 0, 'raid_raidhorn_01', -3, 1., 0, d['p02'] + .3, sale=.3); bucle('p02', 'fire_fire', 0, d['p02'], -4); [grave('p02', .2 + .39 * k, 75, 34, .35, -8) for k in range(int(d['p02'] / .39))]; ev('p02', .5, 'pillager_idle1', -8, 1., -.3); ev('p02', 1.3, 'pillager_celebrate1', -8, 1., .3); ev('p02', .9, 'random_explode2', -14, .8)
# 3 las cinco caras
soplo('p03', 0, d['p03'], 400, 1600, -13); [ev('p03', d['p03'] * (.10 + .2 * k), 'villager_idle%d' % (1 + k % 3), -13, TN[k]) for k in (0, 2, 4)]
# 4 el pan
b = de('p04', 3, True) - .38; a = b - .15; c = b + .75; soplo('p04', a, .8, 500, 1800, -9); ev('p04', a, 'random_bow', -12, .7); coro('p04', a + .08, db=-12); ev('p04', c, 'dig_cloth1', -4, .8); ev('p04', c + .30, 'dig_cloth2', -10, .9); [late('p04', c + .45 + .5 * k, -7) for k in range(int(max(1, (d['p04'] - c - .4) / .5)))]
# 5 la montonera
[ev('p05', .02 + .05 * k, 'villager_%s' % ('hit1', 'haggle2', 'hit3', 'haggle3', 'hit4')[k], -9, TN[k] * 1.05, PAN[k]) for k in range(5)]; soplo('p05', 0, .5, 500, 2600, -9); [ev('p05', .40 + .06 * k, 'damage_fallsmall', -5, .8 + .1 * k, PAN[k]) for k in range(5)]; grave('p05', .46, 90, 32, .7, -3); ev('p05', .5, 'dig_gravel1', -7, .8); ev('p05', .62, 'random_pop', -4, 1.2); t = .8
while t < d['p05'] - .1: ev('p05', t, 'dig_cloth%d' % rng.integers(1, 3), -12, rng.uniform(.8, 1.2), rng.uniform(-.5, .5)); t += .13
# 6 mastican
mastica('p06', d['p06'], -8); test_ok('p06')
# 7 el zombi por detras
g = d['p07'] - .62; mastica('p07', g, -10); t = .1
while t < g: ev('p07', t, 'step_grass%d' % rng.integers(1, 4), -15 + 5 * t / g, .85, .1); t += .45
ev('p07', .25, 'zombie_say1', -14, .85, .1, bajo=1800); ev('p07', g - .05, 'zombie_say2', -3, .85); grave('p07', g, 90, 30, .9, -5); coro('p07', g + .10, 'villager_hit%d', -11, .03, 4); [late('p07', g - .9 + .45 * k, -9) for k in range(2) if g > 1]
# 8 corren
[pasos_('p08', 19, .01 * k, d['p08'], -13, 1 + .1 * k, PAN[k]) for k in range(5)]; t = .05
while t < d['p08'] - .2: k = int(rng.integers(0, 5)); ev('p08', t, 'villager_hit%d' % rng.integers(1, 5), -10, TN[k] * 1.15, PAN[k]); t += .23
ev('p08', .7, 'zombie_say3', -8, .95, .3)
# 9 asomados
test_ok('p09'); [ev('p09', .15 + .3 * k, 'villager_idle%d' % (1 + k % 3), -13, 1.3, PAN[k % 5]) for k in range(int(d['p09'] / .3))]; ev('p09', d['p09'] * .55, 'zombie_say1', -10, 1.25)
# 10 la verja
soplo('p10', 0, .7, 160, 700, -10); grave('p10', .02, 75, 30, 1.1, -5); ev('p10', .05, 'random_wood_click', -7, .7)
# 11 una puerta cualquiera
a = d['p11'] * .34; pasos_('p11', 12, 0, a, -9); ev('p11', a + .06, 'random_door_open', -4, 1.); ev('p11', a + .3, 'villager_yes1', -9, 1.); pasos_('p11', 12, a + .3, d['p11'], -13)
# 12 empujan
t = .1
while t < d['p12']: k = int(rng.integers(0, 5)); ev('p12', t, 'dig_wood%d' % rng.integers(1, 4), -9, .7 + .1 * k, PAN[k]); t += .17
ev('p12', .5, 'villager_no1', -9, TN[2]); ev('p12', 1.2, 'villager_no2', -11, TN[4], .4)
# 13 nos alejamos
pasos_('p13', 7.5, 0, d['p13'] * .7, -9, .9); ev('p13', d['p13'] * .55, 'cave_cave13', -15, 1., 0, d['p13'] * .45, sale=.2)
# 14 clic
c = de('p14', 15) + .12; ev('p14', c, 'random_wood_click', 0, 1.1); ev('p14', c + .02, 'fence_gate_open1', -3, .9); soplo('p14', c + .1, .34, 700, 2800, -10); trueno('p14', c + .34, -3, 1); ev('p14', c + .36, 'villager_hit4', -7, TN[0] * 1.15); [ev('p14', c + .50 + .06 * k, 'villager_no%d' % (1 + k % 3), -11, TN[k], PAN[k]) for k in range(1, 5)]
# 15 puf, y el golem
ev('p15', .24, 'random_pop', 0, .7); soplo('p15', .24, .4, 2600, 700, -10); ev('p15', .34, 'pillager_hurt1', -8, 1.05); grave('p15', .5, 60, 32, .4, -8); ev('p15', .50, 'irongolem_walk1', -6, .6); soplo('p15', .74, .2, 500, 3000, -7); ev('p15', .92, 'irongolem_throw', -1, .8); ev('p15', .92, 'irongolem_hit2', -3, .7); grave('p15', .92, 100, 26, 1.2, 1); ev('p15', .98, 'pillager_death1', -5, 1.25); soplo('p15', 1.0, .8, 3200, 500, -8)
if d['p15'] > 1.75: ev('p15', 1.72, 'note_icechime', -6, 1.6); nota('p15', 1.72, 27, -8)
# 16 entran
[pasos_('p16', 9.5, .05 * k, d['p16'], -12, TN[k], PAN[k]) for k in range(1, 5)]; ev('p16', .3, 'villager_yes1', -11, TN[1]); ev('p16', .9, 'villager_haggle2', -12, TN[2]); ev('p16', 1.5, 'villager_yes2', -11, TN[4])
# 17 y 18 la campana
g = de('p17', 18, True) - .30; soplo('p17', 0, max(.3, g), 200, 700, -14); ev('p17', g, 'bell_bell_use01', 0, 1.); grave('p17', g, 70, 34, .8, -7); ev('p18', d['p18'] * .30, 'bell_resonate', -2, 1., 0, d['p18'] * .7 + .3, sale=.3); soplo('p18', d['p18'] * .4, d['p18'] * .6, 200, 3200, -9); [late('p18', .3 + .55 * k, -6) for k in range(int(d['p18'] / .55))]
# 19 estaban todos
c = de('p19', 20, True) - .30; soplo('p19', 0, .34, 500, 3400, -4); grave('p19', .28, 95, 28, 1.2, -1); ev('p19', .30, 'villager_idle1', -9, .6); ev('p19', .9, 'villager_idle3', -11, .62, .3); [ev('p19', c + .05 * k, 'random_pop', -2, .65 + .06 * k, PAN[k + 1]) for k in range(4)]; ev('p19', c, 'raid_raidhorn_03', -1, 1., sale=.4); grave('p19', c, 95, 26, 1.4, 1); ev('p19', c + .25, 'pillager_celebrate3', -7, 1., -.3); ev('p19', c + .5, 'pillager_idle2', -7, .9, .3); [ev('p19', c + .30 + .07 * k, 'crossbow_loading_end', -4, 1. + .05 * k, PAN[k + 1]) for k in range(4)]; trueno('p19', d['p19'] - .55, 0, 1)

# musica: una sola toma; su golpe (segundo 55 de la cancion) cae al darnos la vuelta
FIN = P['p19'][0]; musica(0, TOT, max(0, 55. - FIN), 0, .05, 1.0)

FX *= 1.4
