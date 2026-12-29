# Pista de sonido del caso del aldeano. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
DET = .86                                                       # el detective es un aldeano mas grave
de = lambda p, k, fin=False: T[k][1 if fin else 0] - P[p][0]     # segundo del plano p en que empieza (o acaba) la frase k
def trueno(p, t, db=0., k=3, tn=1.): ev(p, t, 'weather_thunder%d' % k, -7 + db, tn); grave(p, t, 80, 30, 1., -7 + db)
def anda_(p, w, t1, db=-12, tn=1., pan=0., t0=0.):
    t = t0 + math.pi / w / 2
    while t < t1: ev(p, t, 'step_grass%d' % rng.integers(1, 4), db, tn, pan); ev(p, t, 'step_gravel%d' % rng.integers(1, 3), db - 6, tn, pan); t += math.pi / w
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def ronca(p, t, db=0.): ev(p, t, 'villager_idle1', -8 + db, .50, 0, .62, 900, .2); soplo(p, t + .60, .50, 1500, 500, -17 + db)

# 1 el gancho: el grito, el rayo y todos senalan al de al lado
ev('p01', 0, 'villager_death', -3, 1.); trueno('p01', .06, 3); ev('p01', .02, 'damage_fallbig', -7, .9); soplo('p01', .28, .26, 700, 3200, -9); ev('p01', .42, 'skeleton_say1', -11, 1.05, -.4); ev('p01', .48, 'zombie_say2', -13, 1.1, .4); ev('p01', .75, 'creeper_say1', -10, 1.1); trueno('p01', 1.45, -7, 2)
# 2 yo no, yo no, yo no
[(soplo('p02', q * d['p02'] - .12, .26, 900, 3600, -13), ev('p02', q * d['p02'] + .04, n, -9, tn)) for q, n, tn in ((.20, 'skeleton_say3', 1.15), (.50, 'creeper_say3', 1.2), (.78, 'zombie_say3', 1.2))]
# 3 llega el detective
f = d['p03'] * .55; anda_('p03', 10, f - .1, -8, .8); ev('p03', f + .15, 'spyglass_use', -2, .95); ev('p03', f + .22, 'random_wood_click', -13, .8); trueno('p03', f + .32, -5, 1); ev('p03', f + .42, 'villager_idle3', -9, DET)
# 4 el arco
ev('p04', .10, 'crossbow_loading_middle1', -5, .95); ev('p04', .45, 'skeleton_say2', -9, .9); grave('p04', .55, 75, 34, .7, -9)
# 5 pasa un aldeano y no le hace nada
anda_('p05', 9.5, d['p05'], -9, 1.1); ev('p05', d['p05'] * .45, 'villager_idle2', -8, 1.12); ev('p05', .20, 'crossbow_loading_start', -14, .8, .2); ev('p05', .9, 'skeleton_step1', -13, .9, .2)
# 6 el creeper se enciende
ev('p06', .10, 'random_fuse', -3, .95 + .1 * (d['p06'] < 1.8), 0, d['p06']); soplo('p06', d['p06'] - 1.0, 1.05, 200, 2400, -10); ev('p06', .1, 'creeper_say1', -9, .9)
# 7 sin camino, sin casas, sin aldea; la puerta
B = [.10, de('p07', 6) + .05, de('p07', 7) + .05]
for k, b in enumerate(B):
    ev('p07', b, 'random_explode%d' % (1 + k), -4 + 1.5 * k, .9 - .1 * k); grave('p07', b, 95, 26, 1.3, -4 + 2 * k); [ev('p07', b + .10 + .07 * j, ('dig_gravel%d', 'dig_wood%d', 'dig_stone%d')[(j + k) % 3] % (1 + j % 3), -12 - .6 * j, rng.uniform(.6, 1.1), rng.uniform(-.7, .7)) for j in range(8)]
ev('p07', B[2] + 1.0, 'random_door_open', -8, .62, .2, .6); ev('p07', B[2] + 1.5, 'dig_wood1', -2, .7, .2); ev('p07', B[2] + 1.51, 'random_door_close', -4, .8, .2); grave('p07', B[2] + 1.5, 80, 36, .4, -11)
# 8 los otros dos miran al zombi
[soplo('p08', .06 + .12 * k, .24, 700, 2600, -13, (-.4, 0)[k]) for k in range(2)]; ev('p08', .50, 'zombie_hurt1', -7, 1.15, .3); trueno('p08', .46, -7, 2)
# 9 traga saliva
[late('p09', .15 + .48 * k, -8, 1 + .03 * k) for k in range(int(d['p09'] / .48))]; ev('p09', d['p09'] * .80, 'random_drink', -7, .7, 0, .22); ev('p09', d['p09'] * .34, 'zombie_say1', -14, 1.2)
# 10 mata al aldeano y se levanta verde
a, le = d['p10'] * .30, de('p10', 11) - .55; t = .12
while t < a: ev('p10', t, 'step_grass%d' % rng.integers(1, 4), -8, 1.15); t += math.pi / 12
ev('p10', .10, 'zombie_say3', -8, 1., -.3); ev('p10', a - .30, 'villager_hit2', -9, 1.1); ev('p10', a, 'damage_hit1', -3, .9); ev('p10', a + .02, 'villager_death', -5, 1.05); grave('p10', a, 90, 36, .5, -6); ev('p10', a + .32, 'damage_fallsmall', -7, .8)
soplo('p10', le - .6, .6, 200, 1400, -12); ev('p10', le, 'zombie_infect', -3, 1.); ev('p10', le + .02, 'zombie_remedy', -14, 1.2, 0, .8); ev('p10', le + .5, 'zombie_villager_say1', -8, 1.)
# 11 tres sospechosos, tres coartadas: una nota por cada uno
anda_('p11', 8, d['p11'], -12, .8); [nota('p11', de('p11', 12) + .18 + .42 * k, (-2, 1, 5)[k], -9) for k in range(3)]; [nota('p11', de('p11', 12, True) - .95 + .32 * k, (10, 8, 5)[k], -9) for k in range(3)]; ev('p11', d['p11'] - .5, 'villager_no1', -11, DET)
# 12 por el catalejo
ev('p12', 0, 'spyglass_use', -4, 1.); [late('p12', .3 + .62 * k, -5, .95 + .04 * k) for k in range(int(d['p12'] / .62))]; soplo('p12', .1, d['p12'] * .72, 180, 700, -15)
# 13 lo ve
a = d['p13'] * .30; ev('p13', a, 'spyglass_stop', -5, 1.); trueno('p13', a + .2, -1, 1); ev('p13', a + .30, 'villager_hit3', -9, DET)
# 14 hay un cuerpo
soplo('p14', 0, .5, 300, 1800, -8); grave('p14', .02, 95, 28, 1.3, -2); [nota('p14', .02, s, -9) for s in (-14, -7, -2, 1)]
# 15 el cerdo: golpe y puf
a, b = de('p15', 17) - .10, de('p15', 17, True) - .42; ev('p15', .35, 'pig_say1', -8, 1.); ev('p15', max(.9, a - .9), 'pig_say2', -11, 1.05); soplo('p15', a - .18, .2, 900, 3600, -11); ev('p15', a, 'damage_hit3', -4, 1.); ev('p15', a + .03, 'pig_death', -6, 1.05); ev('p15', b, 'random_pop', -1, .75); soplo('p15', b, .4, 2600, 700, -10); ev('p15', b + .4, 'random_pop', -12, 1.4)
# 16 se asoman las cuatro cabezas
[(soplo('p16', .02 + .10 * k, .24, 600, 2200, -14, (-.4, .4, .3, -.3)[k]), ev('p16', .20 + .10 * k, n, -11, tn, (-.4, .4, .3, -.3)[k])) for k, (n, tn) in enumerate((('villager_idle2', DET), ('skeleton_say1', 1.1), ('zombie_say2', 1.15), ('creeper_say3', 1.1)))]
# 17 ronca; 18 y sigue roncando
v = 2 * math.pi / 5.2; [ronca('p17', .05 + v * k) for k in range(int(d['p17'] / v) + 1)]; [ronca('p18', .25 + v * k, -5) for k in range(int(d['p18'] / v))]; soplo('p18', .2, 1.2, 250, 900, -16)
# 19 el hueco de la cama
ev('p19', .02, 'random_door_open', -12, .7, -.2); nota('p19', .10, -2, -8); nota('p19', .42, 5, -10); nota('p19', .80, 1, -9); ev('p19', d['p19'] - .55, 'cave_cave13', -13, 1., 0, .6, sale=.2)
# 20 todos nos miran; la barra de objetos corre hasta la cama
[soplo('p20', .08 + .09 * k, .24, 700, 3000, -12, (-.3, .2, 0, .4, 0)[k]) for k in range(5)]; trueno('p20', .40, 0, 3); ev('p20', .55, 'spyglass_use', -7, .95, -.3); ev('p20', .80, 'villager_no2', -5, .8); a = de('p20', 22, True) - .55; [ev('p20', a + .075 * k, 'random_wood_click', -7, 1. + .05 * k) for k in range(6)]; ev('p20', a + .45, 'random_click', -2, .9); [nota('p20', a + .45, s, -7) for s in (-14, -2, 1, 4)]; grave('p20', a + .45, 90, 28, 1.3, -1); trueno('p20', d['p20'] - 1., -3, 1); [late('p20', a + .75 + .5 * k, -7) for k in range(2)]

# musica: una sola toma que va subiendo; su golpe (segundo 105 de la cancion) cae cuando el detective ve que hay un cuerpo
FIN = P['p14'][0]; musica(0, TOT, 105. - FIN, 0, .3, 1.0)

FX *= 1.4
