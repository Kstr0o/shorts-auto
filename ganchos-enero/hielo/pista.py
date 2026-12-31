# Pista de sonido del mar helado. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def corre_(p, f, db=-8, t0=0., t1=None):
    """Una bota por zancada: hielo que cruje y nieve prieta."""
    t = t0
    while t < (d[p] if t1 is None else t1): ev(p, t, 'step_snow1', db, rng.uniform(1.1, 1.35), rng.uniform(-.2, .2)); ev(p, t, 'random_glass%d' % rng.integers(1, 3), db - 11, rng.uniform(1.5, 1.9), rng.uniform(-.3, .3), .16); t += math.pi / f
def rompe(p, t, db=0., tn=.8, pan=0.): ev(p, t, 'random_glass%d' % rng.integers(1, 3), db, tn * rng.uniform(.9, 1.1), pan); ev(p, t + .01, 'dig_snow1', db - 4, .7, pan)
def cruje(p, t, n, dur, db=-6): [ev(p, t + dur * (k / n) ** .8, 'random_glass%d' % (1 + k % 2), db - 5 * rng.uniform(0, 1), rng.uniform(1.3, 2.1), rng.uniform(-.6, .6), .13) for k in range(n)]
def mar_(p, db=-17): x = np.tile(son('liquid_water'), (4, 1))[:int((d[p] + .1) * SR)]; pon(P[p][0], rampa(x, .06, .12), db)
def fondo(p, t, dur, db): x = np.tile(son('underwater_underwater_ambience'), (3, 1))[:int(dur * SR)]; pon(P[p][0] + t, rampa(x, .10, .20), db, bus=AGUA)
def bucle(p, dur, t0=0.):
    corre_(p, 14, -5, t0); t = t0
    while t < dur: rompe(p, t, -3, .75, -.35); ev(p, t + .10, 'liquid_splash', -13, rng.uniform(.8, 1.1), -.4); t += .27
    fondo(p, 0, dur + .1, -12); mar_(p, -15)

# 1 corres, el hielo se rompe detras y el sale, te agarra la bota y te sueltas de un tiron
bucle('p01', d['p01']); soplo('p01', .10, .38, 200, 2600, -7); ev('p01', .42, 'liquid_heavy_splash', -5, 1.1); rompe('p01', .46, 1, .7, -.3); grave('p01', .50, 118, 30, .9, 3); ev('p01', .50, 'zombie_say1', -8, 1.15, -.3); ev('p01', .52, 'damage_hit2', -3, 1.); [ev('p01', .62 + .14 * k, 'dig_cloth%d' % (1 + k), -11, 1.2, -.2) for k in range(4)]; ev('p01', 1.18, 'damage_hit1', -5, 1.2); soplo('p01', 1.18, .3, 2400, 500, -9); ev('p01', 1.22, 'underwater_enter1', -9, 1.1, -.3); grave('p01', 0, 95, 30, .9, -6); ev('p01', .10, 'additions_bass_whale1', -10, .8, sale=.4, bus=AGUA, dur=d['p01'])
# 2 las botas congelan
corre_('p02', 10, -3); mar_('p02'); cruje('p02', .05, 9, d['p02'] - .2, -8); [ev('p02', .02 + .314 * k, 'note_icechime', -13, 1.2 + .12 * k, (-.3, .3)[k % 2], .5, sale=.3) for k in range(int(d['p02'] / .314))]
# 3 se rompe tras de ti
corre_('p03', 14, -5); mar_('p03', -15); [(rompe('p03', .10 + .30 * k, -1, .7, (-.4, .4)[k % 2]), ev('p03', .2 + .30 * k, 'liquid_splash', -9, .9, (-.4, .4)[k % 2])) for k in range(int(d['p03'] / .30))]; grave('p03', .10, 85, 32, .7, -4)
# 4 y 5 cae la noche y te paras
corre_('p04', 12, -9); mar_('p04', -19); soplo('p04', 0, d['p04'], 1500, 180, -9); corre_('p05', 12, -5, 0, .35); ev('p05', .38, 'dig_snow1', -5, .7); mar_('p05', -23); soplo('p05', .4, d['p05'] - .4, 160, 240, -14); cruje('p05', .75, 2, .5, -13)
# 6 a 8 el camino, y el que lo pisa
soplo('p06', 0, d['p06'], 220, 1500, -9); mar_('p06', -20); grave('p06', d['p06'] * .55, 70, 28, 1.3, -4); ev('p06', d['p06'] * .5, 'cave_cave14', -13, .9, 0, 1.4, sale=.4)
[(ev('p07', t, 'step_snow1', 0, .62), ev('p07', t + .01, 'random_glass1', -11, 1.4, 0, .2), grave('p07', t, 80, 34, .35, -5)) for t in (.12, .12 + math.pi / 5.2)]; ev('p07', .30, 'zombie_say1', -5, .85, -.3)
[(ev('p08', t, 'step_snow1', -3, .7), grave('p08', t, 75, 34, .3, -8)) for t in np.arange(.1, d['p08'], math.pi / 6.2)]; ev('p08', .05, 'zombie_say2', 0, .85); [late('p08', .15 + .42 * k, -7) for k in range(int(d['p08'] / .42))]
# 9 y 10 la antorcha y las grietas
b = .42; soplo('p09', 0, b, 600, 2200, -11); ev('p09', b, 'dig_wood1', -3, 1.2); ev('p09', b, 'fire_ignite', -5, 1.); ev('p09', b + .1, 'fire_fire', -13, 1., 0, d['p09'] + d['p10'] - b, sale=.2); ev('p09', .75, 'zombie_say3', -5, .9, -.2); cruje('p09', b + .35, 4, max(.2, d['p09'] - b - .4), -11); cruje('p10', 0, 14, d['p10'], -3); grave('p10', 0, 60, 45, d['p10'] + .3, -5); soplo('p10', 0, d['p10'] + .08, 260, 2600, -9)
# 11 se abre y cae a plomo
b = .10; [rompe('p11', b + .05 * k, 2 - 2 * k, .6 + .1 * k, (0, -.4, .4)[k % 3]) for k in range(4)]; grave('p11', b, 115, 26, 1.3, 3); ev('p11', b + .12, 'liquid_heavy_splash', -6, .8); ev('p11', b + .10, 'zombie_hurt1', -10, .8); ev('p11', b + .45, 'underwater_enter1', -7, .9); fondo('p11', b + .4, d['p11'] - b - .3, -8); ev('p11', b + .5, 'additions_bubbles1', -5, .9, 0, bus=AGUA)
# 12 el fondo, casi en silencio
fondo('p12', -.1, d['p12'] + d['p13'] + .1, -4); [late('p12', .15 + .62 * k, -2 - k, .75) for k in range(int(d['p12'] / .62))]; ev('p12', .1, 'additions_bubbles3', -11, .9, 0, bus=AGUA); ev('p12', d['p12'] * .35, 'zombie_say1', -7, .6, 0, bajo=700)
# 13 cambia
b = d['p13'] * .42; soplo('p13', 0, b + .03, 180, 3000, -6); grave('p13', b, 130, 24, 1.7, 5); ev('p13', max(0, b - .25), 'zombie_infect', -1, .7); ev('p13', b, 'beacon_ambient', -7, .6, sale=.8, dur=d['p13'] - b + .3); ev('p13', b + .02, 'warden_sonic_boom1', -9, .55); ev('p13', b + .05, 'additions_bass_whale1', -2, .6, bus=AGUA, sale=.4); ev('p13', b, 'additions_bubbles1', -5, 1.1, 0, bus=AGUA)
# 14 amanece, y cruje
ev('p14', 0, 'underwater_exit1', -7, 1.); mar_('p14', -18); soplo('p14', 0, d['p14'] * .5, 300, 1400, -14); cruje('p14', d['p14'] * .47, 7, d['p14'] * .5, -5)
# 15 miras abajo
b = d['p15'] * .40; cruje('p15', 0, 6, b, -3); [rompe('p15', b + .05 * k, 1 - 2 * k, .65, (0, -.3, .3)[k]) for k in range(3)]; grave('p15', b, 110, 26, 1.2, 1); fondo('p15', b, d['p15'] - b, -8); ev('p15', b + .15, 'zombie_villager_say1', -3, .6, 0, bajo=1500); ev('p15', b + .1, 'additions_bubbles1', -8, 1., 0, bus=AGUA); [late('p15', b + .2 + .4 * k, -3) for k in range(int(max(0, d['p15'] - b - .2) / .4))]
# 16 otra vez a correr
ev('p16', 0, 'underwater_exit1', -8, 1.1); bucle('p16', d['p16'], (d['p16'] * 14 % math.pi) / 14)

# musica: FIN = desde donde sube
FIN = P['p13'][0] + d['p13'] * .42; musica(0, TOT, 163.32 - FIN, 0, .02, .06)          # la cancion se vacia mientras se hunde y vuelve a entrar cuando cambia
