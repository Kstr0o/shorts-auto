# Pista de sonido de la aldea donde se paga con corazones. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
de = lambda p, k, fin=False: T[k][1 if fin else 0] - P[p][0]     # segundo del plano p en que empieza (o acaba) la frase k
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def saca(p, t, db=0.): ev(p, t, 'damage_hit%d' % rng.integers(1, 4), -4 + db, 1.05, -.2); ev(p, t + .02, 'random_pop', -2 + db, .8, 0.); soplo(p, t, .3, 500, 2400, -13 + db)     # el corazon sale
def entra(p, t, k=0, db=0.): ev(p, t, 'random_orb', -7 + db, 1. + .12 * k); nota(p, t, 12 + (0, 4, 7, 12)[k % 4], -11 + db)          # el corazon entra
def pan(p, t, db=0.): ev(p, t, 'dig_wood1', -9 + db, 1.3); ev(p, t, 'dig_cloth1', -7 + db, .9)
def bocado(p, t0, t1, db=-4):
    t = t0
    while t < t1: ev(p, t, 'random_eat%d' % rng.integers(1, 4), db, rng.uniform(.92, 1.08)); t += .20
def sello(p, t, db=0., tn=1.): ev(p, t, 'random_wood_click', -2 + db, .7 * tn); ev(p, t, 'dig_wood2', -2 + db, .6 * tn); grave(p, t, 100, 36, .35, -6 + db)
z = lambda p, k, r: de(p, k, True) - r
C10 = (0, .25, .5, .62, .74, .83, .92, 1.01)

# 1 el corazon sale del pecho; el panadero lo muerde como una moneda
saca('p01', 0, 4); grave('p01', .02, 110, 34, .7, -1); ev('p01', .05, 'random_break', -9, 1.4); ev('p01', .5, 'villager_haggle1', -9, .9, .3); ev('p01', 1.65, 'random_eat2', -8, 1.4, .3); ev('p01', 1.68, 'note_iron_xylophone', -9, 1.6, .3); ev('p01', 2.0, 'villager_yes1', -9, .9, .3)
# 2 y 3 precios
pan('p02', .3); ev('p02', .1, 'step_wood1', -9, .8); ev('p02', .9, 'villager_idle2', -11, .9); sello('p03', .12); soplo('p03', .3, .9, 300, 1200, -15)
# 4 diez
[nota('p04', .1 + .075 * k, (0, 2, 4, 5, 7, 9, 11, 12, 14, 16)[k], -9) for k in range(10)]; [ev('p04', .1 + .075 * k, 'random_pop', -11, 1. + .06 * k) for k in range(10)]
# 5 y 6 la compra y la puerta
[ev('p05', .1 + .045 * k, 'random_pop', -10, 1.5 - .06 * k) for k in range(9)]; q = z('p05', 4, .30); sello('p05', q + .08, 2); ev('p05', q + .15, 'villager_yes2', -6, 1.1)
b = de('p06', 5) + .62; [ev('p06', x, 'step_grass%d' % (1 + k % 3), -8) for k, x in enumerate(np.arange(.08, b - .05, .24))]; ev('p06', b - .03, 'random_door_open', -1, 1.); ev('p06', b, 'damage_hit2', 0, .9); grave('p06', b, 110, 34, .4, -3); ev('p06', b + .04, 'villager_death', -5, 1.05); ev('p06', b + .12, 'random_glass1', -10, 1.4); ev('p06', b + .62, 'random_pop', -3, .7); sello('p06', b + 1.0, -4, 1.2)
# 7 la idea
ev('p07', d['p07'] * .58, 'dig_cloth2', -10, 1.1); nota('p07', d['p07'] * .72, 19, -9, 'note_icechime')
# 8 uno sale, dos entran
c = z('p08', 7, 1.35); saca('p08', .35, -3); bocado('p08', max(.7, c), c + .8, -11); entra('p08', c + .75, 0, 2); entra('p08', c + 1.0, 2, 2)
# 9 y 10 compra y come
a = de('p09', 8) + .80; saca('p09', a * .1, -2); pan('p09', a * .45); bocado('p09', a, a + .7); entra('p09', a + .25, 0); entra('p09', a + .45, 1); ev('p09', a + .76, 'random_levelup', -8, 1.2, 0, 1., sale=.3)
for k in range(7):
    t0, t1 = C10[k] * d['p10'], min(d['p10'], C10[k + 1] * d['p10'])
    if k % 2 == 0: saca('p10', t0 + .02, -3); pan('p10', t0 + (t1 - t0) * .5, -2)
    else: bocado('p10', t0 + .02, t1, -5); entra('p10', t0 + (t1 - t0) * .4, k // 2, 1); entra('p10', t0 + (t1 - t0) * .7, k // 2 + 1, 1)
# 11 y 12 vendido, vendido, vendido
q = z('p11', 10, .30); sello('p11', q + .08, 3); ev('p11', q + .1, 'random_successful_hit', -9, 1.); [sello('p12', .49 + .30 * k, 0, 1. + .06 * k) for k in range(5)]; soplo('p12', 0, d['p12'], 200, 700, -17)
# 13 y 14 no queda pan
ev('p13', .2, 'random_pop', -9, .9); ev('p13', d['p13'] * .42, 'villager_no1', -4, .85, .3); q = z('p14', 13, .15); bocado('p14', .02, q - .05); ev('p14', q + .12, 'random_burp', -4, 1.); grave('p14', q, 80, 30, .8, -9)
# 15 once
ev('p15', .1, 'step_wood1', -7, .7); pan('p15', .48, 2); q = de('p15', 14) + .95; soplo('p15', q, .24, 600, 2600, -8); sello('p15', q + .2, 2, .9); ev('p15', q + .5, 'villager_haggle3', -9, .8)
# 16 el once no cabe
q = z('p16', 15, .55); soplo('p16', q, .36, 2400, 600, -10); ev('p16', q + .38, 'random_pop', -2, .6); grave('p16', q + .38, 90, 40, .3, -8); soplo('p16', q + .4, .4, 1800, 400, -12); ev('p16', q + .80, 'random_glass2', -4, 1.2); ev('p16', q + .80, 'damage_hit3', -8, 1.1)
# 17 el trato
ev('p17', .1, 'step_wood1', -8, .6); ev('p17', .25, 'villager_idle3', -5, .72); ev('p17', .75, 'cartography_table_drawmap1', -5, 1.); ev('p17', d['p17'] * .66, 'villager_haggle2', -6, .75)
# 18 cambian de dueno
c = de('p18', 17) + .72; pan('p18', .08, 2); [ev('p18', c + .11 + .10 * k, 'random_wood_click', -5, .8 + .05 * k) for k in range(6)]; [sello('p18', c + .22 + .10 * k, -3, .8) for k in range(6)]
# 19 firma
q = de('p19', 18) + 1.15; ev('p19', .1, 'zombie_villager_say1', -15, .5, bajo=500); ev('p19', .62, 'zombie_villager_say2', -16, .45, bajo=450); grave('p19', .15, 60, 40, .5, -12); ev('p19', q + .05, 'cartography_table_drawmap1', -3, 1.25)
# 20 a casa
a = d['p20'] * .52; [ev('p20', x, 'step_gravel%d' % (1 + k % 2), -9, .95) for k, x in enumerate(np.arange(.1, a - .1, .33))]; ev('p20', a, 'random_door_open', -3, .9); soplo('p20', a, .9, 300, 1000, -14)
# 21 pan hasta el techo
c = de('p21', 20) + .85; ev('p21', .05, 'random_door_close', -7, .85); soplo('p21', c - .15, .5, 400, 3000, -5); grave('p21', c, 95, 30, 1.2, -1); ev('p21', c + .05, 'toast_challenge_complete', -6, 1., 0, 2.2, sale=.5); ev('p21', c + .9, 'villager_yes1', -5, .75); sello('p21', c + 1.0, -2)

# musica: va marcando el ritmo todo el rato; se para en seco cuando se acaba el pan y vuelve con el trato
X = P['p13'][0]; Y = P['p17'][0]; musica(0, X + .05, 8., 0, .03, .12); musica(Y, TOT, 8. + Y, 0, .15, 1.3); FIN = P['p21'][0]

FX *= 1.4
