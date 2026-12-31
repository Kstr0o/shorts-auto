# Pista de sonido de la puerta que solo se abre con ruido. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
de = lambda p, k, fin=False: T[k][1 if fin else 0] - P[p][0]     # segundo del plano p en que empieza (o acaba) la frase k
def pulso(p, bpm, t0=0., t1=None, db=-7.):
    """El corazon del Warden, que late a la vez que la luz de su pecho."""
    t = math.ceil(t0 * bpm / 60) * 60 / bpm
    while t < (d[p] if t1 is None else t1): ev(p, t, 'warden_heartbeat_%d' % rng.integers(1, 3), db); grave(p, t, 58, 34, .3, db - 5); t += 60 / bpm
def pisa(p, t, db=0., pan=0.): ev(p, t, 'warden_step_%d' % rng.integers(1, 4), -3 + db, .85, pan); grave(p, t, 70, 30, .5, -5 + db)
def sensor(p, t, db=0.): ev(p, t, 'sculk_sensor_sculk_clicking%d' % rng.integers(1, 3), -3 + db, 1.15, .2, 1.3, sale=.4)
def abre(p, t, db=0., pan=0.): ev(p, t, 'iron_door_open1', -1 + db, 1., pan); grave(p, t, 90, 40, .35, -8 + db)
def cierra(p, t, db=0., pan=0.): ev(p, t, 'iron_door_close1', 0 + db, .92, pan); grave(p, t, 100, 30, .7, -4 + db)
def bola(p, t, pan=0.): ev(p, t, 'dig_snow1', -1, .9, pan); ev(p, t, 'step_snow1', -4, .7, pan); ev(p, t, 'dig_cloth1', -9, 1.4, pan)
def lanza(p, t): ev(p, t, 'random_bow', -9, .55); soplo(p, t, .5, 700, 2400, -11)
def respira(p, t, db=-7, k=1): ev(p, t, 'warden_sniff_%d' % k, db, .9)
def mastica(p, t0, t1, db=-3):
    t = t0
    while t < t1: ev(p, t, 'random_eat%d' % rng.integers(1, 4), db, rng.uniform(.92, 1.08)); t += .285

# aire de la ciudad antigua en todo lo que pasa dentro
for p in ('p01', 'p06', 'p11'): ev(p, 0, 'cave_cave%d' % dict(p01=13, p06=14, p11=6)[p], -20, .8, 0, d[p], sale=.4)
# 1 el aldeano hace un ruido y el Warden lo aplasta en el hueco de la frase; despues, solo su corazon
g = json.load(open(os.path.join(os.path.dirname(A.guion), 'gancho.json')))['golpe']
ev('p01', 0, 'villager_idle2', -5, .95, .3); ev('p01', .05, 'sculk_sensor_sculk_clicking1', -12, 1.2, .3, .6, sale=.3); soplo('p01', max(0, g - .22), .24, 300, 2600, -3, .1); ev('p01', g, 'warden_attack_impact_1', 1, .85, .2); grave('p01', g, 115, 26, 1., 1); ev('p01', g + .01, 'dig_stone2', -5, .6, .2); ev('p01', g + .03, 'villager_hit2', -8, 1.05, .4); pulso('p01', 90, g + .45, None, -9); respira('p01', g + .75, -10, 1)
# 2 empuja sin hacer ruido; el Warden ya viene
ev('p02', .05, 'dig_cloth2', -14, .8); pulso('p02', 90, .2, None, -9); c = d['p02'] * .46; ev('p02', c + .02, 'dig_cloth1', -13, 1.2); pisa('p02', c + .25, -3, -.4); pisa('p02', c + .75, 0, -.3); ev('p02', d['p02'] - .5, 'warden_nearby_closest_1', -9, .9, -.3)
# 3 ciego: las antenas
b = de('p03', 2) + .75; pulso('p03', 76, 0, None, -9); respira('p03', .1, -6, 2); ev('p03', b, 'warden_tendril_clicks_1', 0, 1.); ev('p03', b + .25, 'warden_tendril_clicks_2', -3, 1.1); ev('p03', b + .1, 'warden_listening_1', -8, .95)
# 4 de la puerta al sensor
soplo('p04', 0, d['p04'] * .8, 300, 1400, -13); ev('p04', d['p04'] * .75, 'sculk_sensor_sculk_clicking_stop1', -8, .9)
# 5 una gota: segundo y medio
o = d['p05'] - 2.37; ev('p05', o - .38, 'liquid_lavapop', 0, 1.5); soplo('p05', o - .33, .34, 900, 3200, -14); sensor('p05', o); abre('p05', o + .02); [ev('p05', o + .25 * k, 'random_click', -11, 1.4 + .08 * k) for k in range(1, 6)]; cierra('p05', o + 1.5)
# 6 dos bolas
pulso('p06', 76, 0, None, -13); ev('p06', .1, 'random_pop', -5, 1.2); ev('p06', .22, 'random_pop', -5, 1.4); ev('p06', d['p06'] * .6, 'damage_hit1', -14, .7)
# 7 lanza
b = d['p07'] - .52; ev('p07', max(0, b - .45), 'dig_cloth2', -12, .8); lanza('p07', b)
# 8 impacto, clic, abre
bola('p08', .10, .2); soplo('p08', .12, .30, 900, 3200, -14); sensor('p08', .42); abre('p08', .44, 1)
# 9 el Warden llega antes
ev('p09', 0, 'warden_angry_2', -5, 1.); [pisa('p09', .30 + (k + .5) * math.pi / 17, 0, -.4 + .1 * k) for k in range(4)]; soplo('p09', .5, .6, 200, 1800, -5); cierra('p09', 1.03); ev('p09', 1.45, 'warden_attack_impact_1', 0, .9); grave('p09', 1.45, 110, 26, 1.2, 1); ev('p09', 1.46, 'dig_stone2', -4, .6); respira('p09', 2.1, -8, 3)
# 10 queda una
ev('p10', d['p10'] * .55, 'dig_snow1', -14, 1.2)
# 11 ocho bloques
a = de('p11', 10) + .55; ev('p11', a, 'sculk_sensor_sculk_clicking1', -8, .7, 0, .9, sale=.4); soplo('p11', a, .8, 200, 1500, -8); grave('p11', a, 65, 30, 1., -7); pulso('p11', 70, 0, None, -13)
# 12 agachado: solo su corazon
pulso('p12', 72, 0, None, -8); respira('p12', .8, -9, 1); ev('p12', d['p12'] * .7, 'warden_tendril_clicks_1', -11, .9, -.4)
# 13 cara con cara
pulso('p13', 88, 0, None, -4); respira('p13', d['p13'] * .28, -1, 2); ev('p13', d['p13'] * .6, 'warden_listening_2', -7, .9)
# 14 la ultima
b = d['p14'] * .62; ev('p14', max(0, b - .5), 'dig_cloth2', -14, .8); lanza('p14', b); pulso('p14', 80, 0, None, -10)
# 15 revienta y corre
r = .58; Z = d['p15'] - .42; bola('p15', .16); sensor('p15', .6, -5); ev('p15', .5, 'warden_agitated_1', -4, 1.); t = r + .09
while t < Z: pisa('p15', t, 1); t += math.pi / 17
ev('p15', Z + .10, 'warden_attack_impact_1', 1, .85); grave('p15', Z + .10, 115, 26, 1.1, 2); ev('p15', Z + .11, 'dig_stone1', -4, .55)
# 16 se abre
abre('p16', .16, 2); soplo('p16', .2, .7, 300, 900, -13); ev('p16', .3, 'note_icechime', -11, .9)
# 17 fuera
c = d['p17'] * .42; [ev('p17', x, 'step_wood1', -8, 1. + .05 * k) for k, x in enumerate(np.arange(.1, c, .30))]; cierra('p17', c, 2); ev('p17', c + .5, 'dig_cloth1', -5, .8); ev('p17', c + .62, 'step_wood1', -7, .6); [ev('p17', c + .9 + .85 * k, 'warden_heartbeat_1', -20, 1., 0, bajo=500) for k in range(int(max(0, (d['p17'] - c - .9) / .85)) + 1)]
# 18 come
a = de('p18', 17, True) - .30; ev('p18', max(0, a - .3), 'dig_cloth2', -13, 1.2); mastica('p18', a, d['p18'])
# 19 el ruido, el sensor, la puerta
a = de('p19', 18, True) - .12; mastica('p19', .02, a - .2); sensor('p19', a - .30, 2); abre('p19', a, 3); ev('p19', a + .10, 'dig_cloth1', -7, .8); [pisa('p19', a + .16 + .2 * k, -1 + k) for k in range(3)]; pulso('p19', 150, a + .3, None, -3); respira('p19', a + .72, 1, 3)

# musica: Sneaky Snitch, de Kevin MacLeod (CC BY 4.0). Se calla mientras come y vuelve con la primera frase del bucle
FIN = P['p16'][0] + .16; musica(0, P['p17'][0] + d['p17'] * .8, 0., 0, .05, 1.0)

FX *= 1.4
