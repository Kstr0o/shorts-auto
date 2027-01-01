# Pista de sonido de la aldea de las manos sueltas. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def arpegio(p, a, L, db=-11, cada=.2): [nota(p, a + cada * k, s, db - (k % 2)) for k, s in enumerate(L) if a + cada * k < d[p] + .2]
def torta(p, t, db=0.):
    """Bofetada: chasquido seco, carne y un golpe corto debajo."""
    ev(p, t, 'damage_hit1', -2 + db, 1.35, 0, .2); ev(p, t, 'random_successful_hit', -9 + db, 1.2, 0, .15); ev(p, t, 'dig_cloth1', -3 + db, 2.1, 0, .09); grave(p, t, 170, 70, .16, -3 + db)
def roce(p, a, b, db=-9, cada=.11, tn=.9, que='dig_gravel%d', n=3): [ev(p, t, que % (1 + k % n), db, tn + .1 * (k % 3), (-.2, .2, 0)[k % 3], .15) for k, t in enumerate(np.arange(a, b, cada))]
def piedra(p, t, db=-5, tn=.7, pan=0.): ev(p, t, 'dig_stone%d' % rng.integers(1, 5), db, tn, pan, .25)

# 1 a 3 la bofetada, toda la calle igual, y el herrero que se gira
torta('p01', 0, 1); ev('p01', .05, 'villager_hit1', -6, .8, .2, .4); torta('p01', .62, 1); ev('p01', .67, 'villager_hit3', -6, .75, .2, .4); tela('p01', .30, -12, 1.5)
[tela('p02', t, -11, 1.7, (-.4, .4, 0)[k % 3]) for k, t in enumerate(np.arange(.02, d['p02'] - .1, .12))]; ev('p02', .1, 'villager_hit2', -11, 1.2, -.4, .3); ev('p02', .4, 'villager_no1', -12, 1.3, .4, .4)
ev('p03', .2, 'random_door_open', -14, .5, 0, .7, sale=.2); ev('p03', .65, 'villager_no2', -5, .62, .1, .7, sale=.1); grave('p03', .9, 62, 32, .8, -3); [tela('p03', t, -15, 1.9, -.4) for t in (.15, .45, .7)]
# 4 y 5 el nudo; de noche se despiertan solas
[tela('p04', t, -5, .8) for t in (.10, .32, .5)]; ev('p04', .12, 'random_door_open', -11, 1.5, 0, .4); [ev('p04', t, 'random_wood_click', -12, .9, 0, .05) for t in (.34, .52)]; ev('p04', .55, 'villager_yes1', -10, 1., .4, .4)
tela('p05', .08, -11, 1.4); [nota('p05', t, s, -12) for t, s in ((.30, 3), (.50, 2), (.70, 3))]; tela('p05', .92, -3, .8); soplo('p05', .88, .35, 400, 1500, -8)
# 6 a 9 a rastras
roce('p06', .0, d['p06'], -8, .10, .8, 'dig_wood%d'); ev('p06', .05, 'villager_hit4', -6, 1.35, 0, .6)
roce('p07', .0, d['p07'], -5, .08, 1.); soplo('p07', 0, d['p07'], 400, 1200, -9); ev('p07', .35, 'villager_idle1', -12, 1.2, -.4, .3)
[(piedra('p08', t, -5, 1.1), ev('p08', t, 'villager_hit%d' % (1 + k % 4), -12, 1.3 + .06 * k, 0, .14)) for k, t in enumerate(np.arange(.02, d['p08'] - .05, math.pi / 15))]
roce('p09', .05, d['p09'] * .5, -7, .12, .7, 'dig_stone%d', 4); soplo('p09', d['p09'] * .45, d['p09'] * .55, 1300, 250, -5); ev('p09', d['p09'] * .5, 'villager_hit1', -8, 1.2, 0, .5); ev('p09', .1, 'cave_cave14', -12, .9, 0, d['p09'] - .1, sale=.2)
# 10 a 12 cavan; suplicas; y algo responde
roce('p10', .0, d['p10'], -2, math.pi / 21, 1., 'dig_stone%d', 4); roce('p10', .05, d['p10'], -10, .17, .8)
[tela('p11', t, -14, 1.6, (-.2, .2)[k % 2]) for k, t in enumerate(np.arange(.05, d['p11'] - .1, .2))]; ev('p11', .2, 'villager_idle2', -14, 1.35, 0, .4)
[(piedra('p12', d['p12'] - .66 + .17 * i, 1, .5), grave('p12', d['p12'] - .66 + .17 * i, 120, 50, .22, 1)) for i in range(3)]
# 13 a 15 otra mano; el panadero; tres dias
piedra('p13', .02, -1, .8); roce('p13', .05, .4, -5, .09, .7); ev('p13', .03, 'random_pop', -9, .5); tela('p13', .62, -3, .7); torta('p13', .66, -9); soplo('p13', .8, max(.2, d['p13'] - .8), 300, 900, -9); roce('p13', .85, d['p13'], -8, .12, .6)
tela('p14', .05, -9, .9); ev('p14', .15, 'villager_idle3', -7, 1.1, 0, .6); roce('p14', .1, .4, -14, .12, 1.3); arpegio('p14', .1, (0, 3, 7, 12), -11, .22)
[ev('p15', t, 'dig_stone1', -9, 1.9, .2, .08) for t in (.15, .35, .55)]; arpegio('p15', .05, (8, 7, 3, 0, -4), -11, .22)
# 16 y 17 la ultima piedra, y el herrero que se sacude las manos
arrastre('p16', .40, .46, -3, .7); piedra('p16', .84, 2, .45); grave('p16', .84, 90, 32, .6, 2); ev('p16', .2, 'villager_no3', -10, 1.1, -.2, .5)
tela('p17', .10, -6, 1.1); tela('p17', .28, -7, 1.2); ev('p17', .55, 'chain_step1', -8, .8, .2, .3); grave('p17', .6, 55, 30, 1., -2); ev('p17', .65, 'villager_idle1', -10, .6, 0, .6, sale=.1)
# 18 y 19 no las paras; se corta justo antes, y empalma con la primera bofetada
[tela('p18', t, -13, 1.9, (-.3, .3)[k % 2]) for k, t in enumerate(np.arange(.02, d['p18'] - .1, .09))]; tela('p18', .55, -5, .9); ev('p18', .7, 'villager_hit2', -13, 1.3, .4, .3)
soplo('p19', .05, .5, 250, 600, -12); tela('p19', .1, -9, .8); soplo('p19', max(0, d['p19'] - .22), .22, 700, 2200, -3)

# musica: con la primera bofetada; se corta cuando el herrero se gira; vuelve cuando te arrastran y se corta al entrar en la mina; vuelve con el dia
musica(0, P['p03'][0] + .1, 0, 0, .0, .03); musica(P['p06'][0], P['p09'][0] + d['p09'] * .5, 12, 1, .0, .05); musica(P['p18'][0], TOT, 0, 0, .02, .0)
FIN = P['p18'][0]
