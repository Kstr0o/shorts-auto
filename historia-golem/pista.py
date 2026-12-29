# Pista de sonido de la historia del golem. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
# 1 gancho
ev('p01', 0, 'random_explode3', -8, .55); arrastre('p01', 0, 1.7, -7, .75, 3.); empujon('p01', .28, 1); ev('p01', .5, 'villager_hit1', -7, 1.32, .3); ev('p01', 1.15, 'villager_hit3', -8, 1.4, .3); ev('p01', .9, 'random_door_open', -14, .5)
empujon('p01', 1.98, 1, .9); arrastre('p01', 1.7, d['p01'] - 1.7, -10, .8, 6.); ev('p01', 2.2, 'villager_hit2', -4, 1.35); ev('p01', 2.75, 'villager_no3', -7, 1.4); ev('p01', 2.9, 'liquid_splash', -17, .8); ev('p01', 3.15, 'liquid_splash', -19, 1.)
# 2 tres noches
for k, b in enumerate((0., d['p02'] * .31, d['p02'] * .60)): empujon('p02', b + .16, 0, 1 + .06 * k); soplo('p02', b - .05, .2, 900, 3000, -20)
# 3 la cama
arrastre('p03', 0, .5, -9, 1.1, 5.); ev('p03', .4, 'dig_wood2', -5, .7); ev('p03', .45, 'random_break', -10, .8); ev('p03', .75, 'villager_no1', -6, 1.4, -.3); soplo('p03', .5, 1.6, 700, 200, -13); ev('p03', min(2.14, d['p03'] - .5), 'liquid_heavy_splash', -5, .9)
# 4 muro
for i in range(15): ev('p04', .05 + (d['p04'] - .55) * i / 14 + .11, 'dig_stone%d' % (1 + i % 3), -6, rng.uniform(.75, .9), rng.uniform(-.4, .4))
pasos('p04', 6.2, d['p04'], -7); [ev('p04', t, n, -15, q, pp) for t, n, q, pp in ((.3, 'villager_haggle1', 1, .3), (1., 'villager_no2', 1.1, -.4), (1.6, 'villager_haggle2', .95, .4))]
# 5 lo atraviesa
grave('p05', .22, 60, 40, .4, -8); ev('p05', .22, 'dig_stone1', -6, .55); ev('p05', .40, 'dig_stone2', -8, .6); soplo('p05', .36, .28, 300, 1500, -14)
grave('p05', .62, 95, 28, 1.6, 0); ev('p05', .62, 'random_explode1', -1, .8); ev('p05', .62, 'warden_sonic_boom1', -9, .8); ev('p05', .63, 'irongolem_hit4', -6, .5)
[ev('p05', .66 + .07 * k + rng.uniform(0, .05), 'dig_stone%d' % (1 + k % 3), -7 - .6 * k, rng.uniform(.6, 1.1), rng.uniform(-.7, .7)) for k in range(14)]; ev('p05', .8, 'villager_hit1', -8, 1., -.6); ev('p05', .95, 'villager_hit2', -9, .95, .6); pasos('p05', 5, d['p05'], -4, 1.2, 1.)
# 6 9 11 cuenta atras
for k, p in enumerate(('p06', 'p09', 'p11')): empujon(p, .12, 1, 1 + .08 * k); ev(p, .12, 'bell_bell_use01', -13, .5 + .06 * k); late(p, .62, -5, 1 + .1 * k); late(p, 1.05, -7, 1 + .1 * k)
# 7 cadenas
[ev('p07', .1 + .39 * k, 'chain_step%d' % (1, 2, 4)[k % 3], -6, rng.uniform(.8, 1.), (-.5, .5)[k % 2]) for k in range(int(d['p07'] / .39))]; ev('p07', .2, 'irongolem_damage1', -8, .6); ev('p07', .35, 'villager_haggle1', -10, .9, -.5); ev('p07', .9, 'villager_haggle2', -10, .85, .5); ev('p07', .7, 'bell_bell_use02', -15, .9); ev('p07', d['p07'] - .6, 'warden_sonic_charge1', -13, .7)
# 8 se lleva la campana
pasos('p08', 7.2, d['p08'], 0); arrastre('p08', 0, d['p08'], -8, .8, 2.); [ev('p08', math.pi / 9 * k + .1, 'bell_bell_use0%d' % (1 + k % 2), -8 - (k % 2) * 3, rng.uniform(.9, 1.05), -.3) for k in range(int(d['p08'] / (math.pi / 9)))]; ev('p08', .25, 'villager_hit3', -5, 1.05, -.3); ev('p08', 1.1, 'villager_hit1', -6, 1.1, -.3); ev('p08', 0, 'chain_break1', -6, .8)
[ev('p08', .2 + .42 * k, 'chain_step%d' % (1, 2, 4)[k % 3], -11, 1.1) for k in range(int(d['p08'] / .42))]
# 10 grietas
t0 = d['p10'] * .42; x = rng.standard_normal((int((d['p10'] + .1) * SR), 2)).astype(np.float32); pon(P['p10'][0], rampa(filtro(x, 5000, 500), .05, .1) * .12, -5); ev('p10', t0 - .1, 'weather_thunder1', -3, .9); grave('p10', t0, 85, 30, 1.2, -3); ev('p10', t0, 'irongolem_damage2', 0, .75); ev('p10', t0 + .02, 'random_glass1', -10, .5); ev('p10', t0 + .05, 'random_anvil_land', -11, .5); [ev('p10', t0 + .15 + .1 * k, 'dig_stone%d' % (1 + k % 3), -13, 1.5, rng.uniform(-.6, .6)) for k in range(5)]; ev('p10', .2, 'irongolem_damage1', -10, .6)
# 12 delante de el
w = (1.1 + 2.4 * math.pi) / (d['p12'] - .5); [paso('p12', (k * math.pi - 1.1) / (2.4 * math.pi) * (d['p12'] - .5), 1 + k) for k in (1, 2)]; paso('p12', d['p12'] - .5, 4); t = .1; g = .62
while t < d['p12']: late('p12', t, -7, 1.); t += g; g = max(.36, g * .9)
# 13 el puno
soplo('p13', .05, .5, 250, 900, -6); ev('p13', .45, 'irongolem_damage1', -6, .5); ev('p13', .3, 'villager_no1', -9, 1.4, -.4); [late('p13', .5 + .34 * k, -5, 1.1) for k in range(int((d['p13'] - .6) / .34))]; ev('p13', max(0, d['p13'] - 1.62), 'warden_sonic_charge1', -10, .9)
# 14 senala
soplo('p14', .12, .5, 900, 250, -7); grave('p14', 1.08, 55, 30, .7, -7); ev('p14', .6, 'irongolem_hit4', -13, .5); ev('p14', 1.05, 'cave_cave6', -9, .8)
# 15 16 17 el vacio
ev('p15', 0, 'end_portal_endportal', -7, .8, sale=1.); ev('p15', 0, 'wither_spawn', -17, .6, sale=1.); grave('p15', 0, 50, 24, 2.2, -4)
[ev('p15', .2 + .16 * k, ('dig_grass%d' if k % 2 else 'dig_gravel%d') % (1 + k % 3), -14, rng.uniform(.6, 1.), rng.uniform(-.7, .7)) for k in range(int(d['p15'] / .16) - 1)]
for f in (.10, .38, .68):
    b = d['p16'] * f; grave('p16', b, 75, 26, 1.3, -1); ev('p16', b, 'random_explode3', -7, .5); ev('p16', b, 'additions_earth_crack', -9, .8); [ev('p16', b + .06 * k, ('dig_grass%d', 'dig_gravel%d', 'dig_wood%d')[k % 3] % (1 + k % 3), -10 - .4 * k, rng.uniform(.6, 1.1), rng.uniform(-.8, .8)) for k in range(12)]
ev('p16', .4, 'villager_hit2', -8, 1., .3); ev('p16', 1.5, 'villager_hit3', -8, 1.05, -.2); ev('p16', 2.7, 'villager_hit1', -7, .95, -.3); ev('p16', 0, 'portal_portal', -16, .7, sale=.6)
ev('p17', 0, 'portal_portal', -13, .6, sale=.6); arrastre('p17', .1, d['p17'] - .2, -11, .7, 4.); ev('p17', .3, 'irongolem_damage1', -8, .55); ev('p17', 1.8, 'irongolem_damage2', -9, .55); [ev('p17', .3 * k, 'dig_gravel%d' % (1 + k % 3), -15, .8, rng.uniform(-.8, 0)) for k in range(int(d['p17'] / .3))]
# 18 se rompe la tierra
ag = 1.35 + 1.18; ev('p18', .25, 'additions_earth_crack', -3, .8); grave('p18', .3, 60, 30, 1., -5); [ev('p18', .5 + .08 * k, 'dig_gravel%d' % (1 + k % 3), -9, rng.uniform(.6, 1.), rng.uniform(-.6, .6)) for k in range(12)]; grave('p18', 1.35, 100, 26, 1.4, -1); ev('p18', 1.35, 'random_explode1', -5, .6); soplo('p18', 1.3, 1.3, 250, 1100, -7); ev('p18', 1.5, 'villager_hit1', -9, 1.35); ev('p18', 1.7, 'villager_hit3', -10, 1.); ev('p18', 1.9, 'villager_hit2', -10, .95, .4)
grave('p18', ag, 90, 22, 2.2, 1); ev('p18', ag, 'liquid_heavy_splash', 2, .7); ev('p18', ag + .05, 'liquid_heavy_splash', -2, .95, .4); ev('p18', ag, 'random_explode3', -7, .5)
# 19 20 bajo el agua
def fondo(p, t, dur, db): x = son('underwater_underwater_ambience')[:int(dur * SR)]; pon(P[p][0] + t, rampa(x, .25, .3), db, bus=AGUA)
fondo('p19', -.2, d['p19'] + d['p20'] + .3, -5); ev('p19', 0, 'underwater_enter1', -3, .8, bus=AGUA); ev('p19', .5, 'additions_bass_whale1', -7, .7, bus=AGUA, sale=.5); ev('p19', .3, 'additions_bubbles1', -9, .8, .3, bus=AGUA); late('p19', .5, -6, .7); late('p19', 1.7, -9, .62)
grave('p20', .02, 60, 26, 1.2, -4, AGUA); late('p20', .12, -2, .8); ev('p20', .30, 'beacon_ambient', -9, .6, sale=1., bus=AGUA, dur=2.5); ev('p20', .32, 'warden_sonic_boom1', -9, .5); tc = d['p20'] * .42; grave('p20', tc, 90, 28, 1.4, -1); ev('p20', tc, 'irongolem_hit4', -4, .45, bus=AGUA); ev('p20', tc, 'random_anvil_land', -13, .4); ev('p20', d['p20'] * .5, 'additions_earth_crack', -5, .7, bus=AGUA); ev('p20', d['p20'] * .5, 'additions_bubbles3', -8, .8, bus=AGUA); soplo('p20', d['p20'] * .45, 1.1, 150, 600, -8)
# 21 22 los lleva
ev('p21', 0, 'underwater_exit1', -5, 1.); x = np.tile(son('liquid_water'), (3, 1))[:int((d['p21'] + .1) * SR)]; pon(P['p21'][0], rampa(x, .1, .2), -14); ev('p21', .35, 'villager_yes1', -9, 1.05, -.3); ev('p21', .8, 'villager_yes2', -10, 1., .3); ev('p21', 1.15, 'villager_yes1', -11, 1.35, .1); ev('p21', .3, 'bell_bell_use02', -15, 1.)
fondo('p22', 0, d['p22'], -8); ev('p22', 0, 'underwater_enter2', -8, 1., bus=AGUA)
k = 1
while k * math.pi / 3.3 < d['p22']: grave('p22', k * math.pi / 3.3, 60, 32, .5, -9, AGUA); ev('p22', k * math.pi / 3.3, 'dig_gravel3', -12, .6, bajo=900, bus=AGUA); k += 1
m = d['p22'] * .42; ev('p22', m + .25, 'random_pop', -6, .9); ev('p22', m + .75, 'villager_yes2', -6, 1.45, .4); ev('p22', m + .6, 'random_levelup', -14, 1.)

# musica
rompe = P['p18'][0] + 1.35; FIN = P['p20'][0] + .3
musica(0, rompe + .25, 67.6 - rompe, 5, .02, .5); musica(P['p18'][0] + ag + .5, P['p20'][0] + .35, 93.5, 3, .8, .25); musica(P['p20'][0] + .30, TOT, 111.6, 6, .03, .12)
