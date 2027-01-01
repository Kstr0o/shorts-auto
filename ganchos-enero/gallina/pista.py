# Pista de sonido de la aldea de los cuerpos cambiados. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def arpegio(p, a, L, db=-11, cada=.16): [nota(p, a + cada * k, s, db - (k % 2)) for k, s in enumerate(L) if a + cada * k < d[p] + .2]
def patitas(p, a, b, db=-9, cada=.09): [ev(p, t, 'chicken_step%d' % (1 + k % 2), db, 1.1, (-.15, .15)[k % 2], .08) for k, t in enumerate(np.arange(a, b, cada))]
def aleteo(p, a, b, db=-10, cada=.085): [ev(p, t, 'dig_cloth%d' % (1 + k % 4), db, 2. + .2 * (k % 3), (-.25, .25)[k % 2], .07) for k, t in enumerate(np.arange(a, b, cada))]
def hacha(p, t, db=-8): ev(p, t, 'random_anvil_land', db - 6, 2.4, .1, .5, sale=.2); ev(p, t, 'armor_equip_diamond1', db, 1.3, .1, .3)
def cuerpo(p, t, db=-6, tn=.6): ev(p, t, 'chicken_say1', db, tn, 0, .5, sale=.1)                            # una gallina hablando con tu garganta

# 1 a 4 eres la gallina, y es domingo
ev('p01', .0, 'chicken_hurt1', -2, 1.15, 0, .4); ev('p01', .0, 'villager_hit1', -9, 1.5, 0, .3); aleteo('p01', .0, .75, -8); ev('p01', .46, 'chicken_hurt2', -6, 1.25, 0, .35); soplo('p01', 0, .2, 500, 1500, -12)
ev('p02', .02, 'cow_say1', -11, 1.15, .3, .5); ev('p02', .15, 'villager_idle1', -12, 1.5, -.4, .25); ev('p02', .5, 'villager_idle2', -12, 1.7, -.4, .2); [ev('p02', t, 'step_gravel%d' % (1 + k % 2), -12, .8, -.3, .12) for k, t in enumerate(np.arange(.1, d['p02'], .14))]
tela('p03', .32, -8, 1.5); ev('p03', .42, 'random_pop', -13, 1.5); aleteo('p03', .5, d['p03'] - .4, -15, .12); ev('p03', d['p03'] - .35, 'chicken_say2', -11, 1.3, 0, .35)
ev('p04', .05, 'bell_bell_use01', -10, .8, .2, 1.1, sale=.3); ev('p04', .88, 'chicken_hurt1', -6, 1.35, 0, .35); grave('p04', .88, 90, 45, .4, -5)
# 5 a 8 a casa, y ya estas dentro
patitas('p05', .0, d['p05'], -5); aleteo('p05', .0, d['p05'], -11); soplo('p05', .2, .6, 400, 1000, -14)
soplo('p06', .08, .34, 500, 1700, -9); ev('p06', .42, 'dig_wood1', 1, .7, 0, .3); ev('p06', .43, 'random_door_open', -2, 1.15, 0, .4); grave('p06', .42, 120, 48, .35, 1)
cuerpo('p07', .12, -6); cuerpo('p07', .52, -8, .68)
soplo('p08', .0, .36, 300, 1400, -7); hacha('p08', .36, -4); grave('p08', .36, 80, 34, .7, 0); aleteo('p08', .5, d['p08'], -13, .1)
# 9 a 13 se lo escribes; la gallina de dentro se acuerda de todo
[(ev('p09', .01 + k * d['p09'] * .86 / 6, 'dig_gravel%d' % (1 + k % 3), -4, 1.5, 0, .14), ev('p09', .07 + k * d['p09'] * .86 / 6, 'dig_sand%d' % (1 + k % 3), -8, 1.3, 0, .10)) for k in range(6)]
ev('p10', .25, 'chicken_say3', -7, 1.25, 0, .4); arpegio('p10', .1, (3, 0, -4), -12, .2)
ev('p11', .22, 'random_door_open', -9, .42, 0, .8, sale=.2); grave('p11', .25, 52, 34, 1.2, -2); [ev('p11', .40 + .07 * k, 'random_wood_click', -13, .9 + .06 * k, 0, .06) for k in range(6)]; cuerpo('p11', 1.15, -9, .5)
[ev('p12', t, 'step_gravel%d' % (1 + k % 2), -6, .65, 0, .2) for k, t in enumerate((.05, .5, .95))]; cuerpo('p12', .25, -9, .55); cuerpo('p12', .75, -9, .6); late('p12', .1, -8); late('p12', .8, -8)
ev('p13', .05, 'bell_bell_use01', -13, .6, .2, 1.2, sale=.3); ev('p13', .2, 'random_eat1', -8, .9, .1, .3); ev('p13', .45, 'random_eat2', -8, .9, .1, .3); [ev('p13', .8 + .22 * k, 'chicken_say%d' % (1 + k), -12, .85, pan, .4) for k, pan in enumerate((-.5, .5, 0))]
# 14 y 15 el hacha en alto; perdon
soplo('p14', .0, .6, 250, 900, -5); late('p14', .2, -3, 1.1); late('p14', .8, -3, 1.2); aleteo('p14', .5, d['p14'], -14, .08)
ev('p15', .1, 'chicken_say2', -9, .75, 0, .5); ev('p15', .45, 'liquid_lavapop', -12, 2., .1, .08); nota('p15', .1, -4, -12); nota('p15', .4, 0, -12); nota('p15', .7, 3, -12)
# 16 a 20 vuelves a ser tu; domingo de pan
arpegio('p16', .0, (0, 4, 7, 12, 16), -9, .13); tela('p16', .15, -13, 1.1); [ev('p16', .75 + .14 * k, 'villager_yes%d' % (1 + k % 3), -9, 1.5, 0, .13) for k in range(4)]
ev('p17', .42, 'chicken_say1', -5, .85, .2, .5); tela('p17', .78, -6, .8); hacha('p17', 1.0, -14)
[ev('p18', .05 + .2 * k, 'random_eat%d' % (1 + k % 3), -10, 1. + .1 * (k % 2), (-.3, .3, 0)[k % 3], .18) for k in range(int(d['p18'] / .2))]
tela('p19', .12, -10, 1.3); ev('p19', .5, 'random_pop', -9, .9); ev('p19', .7, 'chicken_say2', -11, .9, .2, .35); [ev('p19', t, 'random_eat%d' % k, -14, 1., -.3, .18) for t, k in ((.2, 1), (.85, 3))]
ev('p20', .02, 'random_eat2', -11, 1.1, 0, .15); ev('p20', .12, 'random_wood_click', -12, 1.3, .1, .06); tela('p20', .26, -12, 1.6); tela('p20', .63, -9, 1.5); nota('p20', .74, -3, -5, 'note_bell'); grave('p20', .74, 70, 36, .6, -3)

# musica: desde el grito; se corta cuando te abre la puerta tu propio cuerpo; vuelve con el sol y se vuelve a cortar cuando la gallina te mira a ti
musica(0, P['p06'][0] + .42, 0, 0, .0, .03); musica(P['p16'][0], P['p20'][0] + .62, 0, 0, .02, .03)
FIN = P['p16'][0]
