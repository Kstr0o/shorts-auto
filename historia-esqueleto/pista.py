# Pista de sonido de la historia del esqueleto. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
KID_ = 1.36                                                     # el nino es un aldeano mas agudo
def dispara(p, t, db=0., pan=.3): ev(p, t, 'random_bow', -7 + db, 1., pan)
def clava_(p, t, k=1, db=0., pan=0., tn=1.): ev(p, t, 'random_bowhit%d' % (1 + k % 4), -4 + db, tn, pan); ev(p, t, 'dig_stone%d' % (1 + k % 3), -13 + db, 1.1, pan)
def bucle(p, n, t0, t1, db, tn=1., pan=0., bajo=None):
    """Repite un sonido de ambiente cruzando los trozos."""
    L = len(son(n)) / SR / tn; t = t0
    while t < t1: ev(p, t, n, db, tn, pan, min(L, t1 - t), bajo, .25); t += L - .25
def nota(p, t, k, db, inst='note_harp2'):
    """Escalon k de una escala que siempre suena bien (la mayor de cinco notas); la cancion va en la."""
    f = 220 * 2 ** ((12 * (k // 5) + (0, 2, 4, 7, 9)[k % 5]) / 12); ev(p, t, inst, db, f / 369.99, (-.25, .25)[k % 2], sale=.12)

# 1 el gancho: apunta, dispara, la flecha pasa por el oido
ev('p01', 0, 'crossbow_loading_middle1', -13, 1.1, .1, .36); dispara('p01', .36, 3, 0); soplo('p01', .40, .60, 700, 5200, -5); clava_('p01', .98, 1, 3, -.35); grave('p01', .98, 95, 36, .6, -5); ev('p01', 1.05, 'villager_hit1', -8, KID_)
dispara('p01', 2.10, -7); soplo('p01', 2.12, .26, 1200, 5200, -13, .2); clava_('p01', 2.35, 2, 0, .2); grave('p01', 2.35, 85, 36, .4, -10); ev('p01', d['p01'] - .42, 'villager_idle3', -13, KID_)
# 2 la caida
soplo('p02', 0, d['p02'], 260, 1900, -8); ev('p02', .25, 'villager_hit3', -9, KID_ * 1.05); ev('p02', .95, 'villager_hit4', -12, KID_); [ev('p02', .1 + .16 * k, 'dig_grass%d' % (1 + k % 3), -13 - k, .9, rng.uniform(-.4, .4)) for k in range(5)]; ev('p02', d['p02'] - .32, 'damage_fallsmall', -4, .8); grave('p02', d['p02'] - .32, 80, 32, .5, -4)
# 3 salta y salta
for k in range(1, int(d['p03'] / .72) + 1): ev('p03', .72 * k - .02, 'step_stone%d' % (1 + k % 4), -8, .9); ev('p03', .72 * k - .60, 'villager_hit%d' % (2 + k % 3), -15, KID_ * 1.1)
bucle('p03', 'cave_cave3', 0, d['p03'], -19)
# 4 vuelve el esqueleto
t = math.pi / 10.5
while t < d['p04'] * .66: ev('p04', t, 'skeleton_step%d' % rng.integers(1, 4), -9 + 4 * t / d['p04'], 1., .4 - .3 * t / d['p04']); ev('p04', t, 'step_grass%d' % rng.integers(1, 4), -15); t += math.pi / 10.5
ev('p04', .12, 'skeleton_say1', -11, .9, .4); ev('p04', d['p04'] * .66 + .16, 'crossbow_loading_middle1', -11, 1.05, .1)
# 5 junto a la oreja, sobre la cabeza
for j, b in enumerate((d['p05'] * .20, d['p05'] * .66)): dispara('p05', b - .24, -5); soplo('p05', b - .22, .24, 1200, 5200, -14); clava_('p05', b, 1 + j, 1, -.3 + .4 * j); grave('p05', b, 85, 36, .4, -9); ev('p05', b + .07, 'villager_hit%d' % (1 + 3 * j), -10, KID_)
# 6 ni de cerca
b = d['p06'] * .42; dispara('p06', b - .3, -6); soplo('p06', b - .30, .30, 900, 3800, -17); ev('p06', b, 'random_bowhit3', -10, .92, .1, bajo=3200); [ev('p06', b + .16 * k, 'random_bowhit3', -16 - 5 * k, .92, (-.5, .5)[k % 2], bajo=1800) for k in (1, 2, 3)]; ev('p06', d['p06'] - .46, 'villager_idle3', -11, KID_ * .94)
# 7 el peor tirador
ev('p07', .20, 'toast_in', -6); t = .45
while t < d['p07'] - .25: ev('p07', t, 'skeleton_step%d' % rng.integers(1, 4), -14, 1.35); t += math.pi / 22 * 2
ev('p07', .95, 'skeleton_say2', -12, 1.05)
# 8 la lava
a = d['p08'] * .36; n = int(a * SR); x = filtro(rng.standard_normal((n, 2)).astype(np.float32), 90); x *= np.linspace(0, 1, n)[:, None] ** 1.5 / (abs(x).max() + 1e-6); pon(P['p08'][0], x, -8); [ev('p08', .3 + .13 * k, 'dig_gravel%d' % (1 + k % 3), -19 + k, .8, rng.uniform(-.5, .5)) for k in range(int((a - .3) / .13))]
grave('p08', a, 95, 28, 1.4, 0); ev('p08', a, 'random_explode3', -7, .8); ev('p08', a, 'bucket_empty_lava1', -4, .8); [ev('p08', a + .06 * k, 'dig_stone%d' % (1 + k % 3), -10 - k, rng.uniform(.6, 1.), rng.uniform(-.6, .6)) for k in range(8)]; ev('p08', a + .1, 'villager_hit1', -7, KID_); bucle('p08', 'liquid_lava', a, d['p08'], -9)
[ev('p08', a + .4 + .33 * k, 'liquid_lavapop', -11, rng.uniform(.8, 1.2), rng.uniform(-.5, .5)) for k in range(int((d['p08'] - a - .4) / .33))]; [ev('p08', a + .22 + .21 * k, 'step_stone%d' % (1 + k % 4), -13, 1.2) for k in range(4)]
# 9 chilla, y el dispara mas deprisa
co = d['p09'] * .33; m = 11; c = (d['p09'] - co - .25) / (m - 3); bucle('p09', 'liquid_lava', 0, d['p09'], -8); ev('p09', .02, 'villager_hit4', -5, KID_ * 1.08); ev('p09', .42, 'villager_hit1', -6, KID_ * 1.12); ev('p09', co + .5, 'villager_hit2', -13, KID_)
for k, b in enumerate([d['p09'] * q for q in (.10, .19, .28)] + [co + .20 + c * k for k in range(m - 3)]): dispara('p09', b - .2, -7 + .3 * k, .4); clava_('p09', b, k, -5 + .3 * k, (-.3, .1, .3)[k % 3], 1 + .02 * k)
# 10 no quedan
bucle('p10', 'liquid_lava', 0, d['p10'], -17, .9); t = .2
while t < d['p10'] * .55: ev('p10', t, 'skeleton_step%d' % rng.integers(1, 4), -10, 1.25, -.2); t += .13
ev('p10', d['p10'] * .66, 'skeleton_say3', -9, .82); late('p10', d['p10'] * .55, -9)
# 11 la costilla
r = d['p11'] * .60; bucle('p11', 'liquid_lava', 0, d['p11'], -17, .9); ev('p11', .32, 'random_door_open', -13, .55); ev('p11', .8, 'skeleton_hurt2', -13, .8); soplo('p11', r - .7, .7, 200, 900, -14); late('p11', .5, -8); late('p11', 1.1, -6, 1.1); ev('p11', r, 'random_break', -2, .8); ev('p11', r, 'dig_wood2', -4, .7); grave('p11', r, 90, 36, .6, -4); ev('p11', r + .05, 'skeleton_hurt1', -6, .95)
# 12 y la dispara
dispara('p12', .40, 3, -.3); soplo('p12', .42, .42, 500, 3600, -7); clava_('p12', .82, 0, 3, .3, .8); ev('p12', .82, 'dig_gravel1', -8, .8, .3); grave('p12', .82, 85, 34, .6, -5); [ev('p12', .95 + .1 * k, 'dig_gravel%d' % (1 + k % 3), -17 - k, 1.1, .3) for k in range(4)]; bucle('p12', 'liquid_lava', 0, d['p12'], -18, .9)
# 13 la lava en los pies; levanta la cabeza
bucle('p13', 'liquid_lava', 0, d['p13'], -7); [ev('p13', .3 + .5 * k, 'liquid_lavapop', -9, rng.uniform(.8, 1.2), rng.uniform(-.5, .5)) for k in range(int(d['p13'] / .5))]; [late('p13', .2 + .55 * k, -7, 1 + .04 * k) for k in range(int(d['p13'] / .55))]; soplo('p13', d['p13'] * .60 - .1, d['p13'] * .40 + .4, 260, 2600, -13); ev('p13', d['p13'] * .60 + .15, 'villager_idle2', -13, KID_)
# 14 la revelacion: cada flecha que se enciende es una nota mas alta
a, b = .40, d['p14'] - 1.45; ps = (b - a) / 25
for k in range(26): t = a + ps * k; nota('p14', t, k // 2, -11 + .15 * k) if k % 2 == 0 else ev('p14', t, 'random_orb', -25 + .2 * k, .8 + .03 * k)
[nota('p14', b, k, -8) for k in (5, 7, 8, 10, 13)]; ev('p14', b, 'note_icechime', -11, 1.19); grave('p14', b, 70, 30, 1.2, -4); bucle('p14', 'liquid_lava', 0, d['p14'], -17)
# 15 tiende la mano
bucle('p15', 'liquid_lava', 0, d['p15'], -17, .9); [ev('p15', .2 + .13 * k, 'skeleton_step%d' % (1 + k), -11 - k, .9) for k in range(3)]; ev('p15', .2, 'step_grass2', -10, .8); ev('p15', .85, 'skeleton_say1', -13, 1.1)
# 16 sube de flecha en flecha
v = 18 / d['p16']; bucle('p16', 'liquid_lava', 0, d['p16'], -6); soplo('p16', 0, d['p16'], 160, 900, -9)
for k in range(3, 21): t = max(0, (k + .62 - 3) / v); ev('p16', t, 'random_bowhit%d' % (1 + k % 4), -11, 1.15 + .02 * k, (-.3, .3)[k % 2]); ev('p16', t, 'step_wood1', -11, 1.2); nota('p16', t, (k - 3) // 2, -17) if k % 2 else None
ev('p16', .5, 'villager_hit2', -12, KID_); ev('p16', 1.7, 'villager_hit3', -12, KID_)
# 17 el ultimo escalon
s_, r = d['p17'] * .34, d['p17'] * .66; bucle('p17', 'liquid_lava', 0, d['p17'], -8); clava_('p17', s_, 2, -3, .1, .8); [ev('p17', s_ + .12 + .3 * k, 'random_door_open', -11, .75 + .1 * k, dur=.4) for k in range(2)]; ev('p17', r, 'random_break', -1, .85); grave('p17', r, 95, 30, .9, -1); ev('p17', r + .03, 'villager_hit1', -5, KID_); ev('p17', r + .04, 'armor_equip_generic2', -4, .8); ev('p17', r + .2, 'skeleton_hurt3', -8, 1.); [ev('p17', r + .15 + .12 * k, 'skeleton_step%d' % (1 + k), -11, 1.2, .2) for k in range(3)]; ev('p17', min(r + .75, d['p17'] - .3), 'liquid_lavapop', -5, .7)
# 18 sale el sol y arde
a = d['p18'] * .56; soplo('p18', 0, a, 200, 1400, -15); ev('p18', a, 'fire_ignite', -3, .9); ev('p18', a, 'random_fizz', -11, .8); ev('p18', a + .08, 'skeleton_hurt4', -5, 1.); ev('p18', a + .75, 'skeleton_hurt2', -8, 1.05); ev('p18', a + .3, 'villager_hit4', -9, KID_); bucle('p18', 'fire_fire', a, d['p18'] + .1, -6)
# 19 le pone el casco
a, b = d['p19'] * .50, d['p19'] * .74; bucle('p19', 'fire_fire', 0, b, -7); ev('p19', .4, 'skeleton_hurt1', -11, 1.); ev('p19', 1.35, 'skeleton_hurt3', -13, .95); ev('p19', a - .28, 'armor_equip_generic2', -8, 1.1); ev('p19', b, 'armor_equip_diamond1', -1, .95); ev('p19', b + .02, 'random_fizz', -7, 1.1); grave('p19', b, 75, 34, .6, -7); [nota('p19', b + .05 + .07 * k, q, -12) for k, q in enumerate((5, 7, 8, 10))]; ev('p19', b + .75, 'skeleton_say2', -13, 1.15)
# 20 sentados; la escalera se enciende otra vez y salta el logro
[nota('p20', d['p20'] * .62 + .05 * k, k, -17) for k in range(13)]; fin = T[-1][1] - .30 - P['p20'][0]; ev('p20', fin, 'toast_challenge_complete', -5, dur=d['p20'] - fin, sale=1.1)

# musica: una sola toma; su subida (segundo 121 de la cancion) cae cuando se enciende la primera flecha
FIN = P['p14'][0] + .40; musica(0, TOT, 121. - FIN, 0, .02, 1.3)

FX *= 1.4
