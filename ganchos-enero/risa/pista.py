# Pista de sonido de la aldea de la risa. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def arpegio(p, a, L, db=-11, cada=.16): [nota(p, a + cada * k, s, db - (k % 2)) for k, s in enumerate(L) if a + cada * k < d[p] + .2]
def jaja(p, a, b, db=-8, tn=1.15, cada=.13, pan=0., s=0):
    """Carcajada de aldeano: silabas cortas que bajan y vuelven a subir."""
    for k, t in enumerate(np.arange(a, b, cada)):
        if k % 7 != 6: ev(p, t, 'villager_yes%d' % (1 + (k + s) % 3), db - (k % 2), tn * (1.12 - .035 * (k % 7)), pan, .11, sale=.02)
def globo(p, t, dur, db=-8): soplo(p, t, dur, 350, 1300, db)
def resbala(p, t, db=-3): ev(p, t, 'liquid_lavapop', db, .7, 0, .15); soplo(p, t, .3, 500, 2400, db - 2); ev(p, t, 'dig_snow1', db - 2, 1.6, 0, .2)
def culazo(p, t, db=0.): ev(p, t, 'damage_fallsmall', db - 1, .9, 0, .3); grave(p, t, 120, 46, .3, db)

# 1 y 2 se van volando
jaja('p01', 0, d['p01'], -5, 1.1, .13, .2); globo('p01', 0, .9, -11); ev('p01', .35, 'villager_hit1', -12, 1.3, -.1, .3)
jaja('p02', 0, d['p02'] - .1, -8, 1.15, .14, .1, 1); ev('p02', .1, 'villager_no1', -8, 1.2, -.5, .5); ev('p02', .3, 'villager_no3', -9, 1.1, .5, .5)
# 3 el pez
[ev('p03', t, 'step_gravel%d' % k, -8, 1., 0, .15) for t, k in ((.05, 1), (.25, 2))]; resbala('p03', .40); culazo('p03', .95, 1); ev('p03', 1.13, 'dig_snow1', -1, .8, 0, .25); ev('p03', 1.13, 'liquid_lavapop', -5, .9, 0, .12); ev('p03', 1.3, 'random_pop', -9, 1.2, .3, .1); ev('p03', .42, 'villager_hit4', -7, 1.3, 0, .5)
# 4 y 5 aguantar; se escapa
[tela('p04', t, -18, 2., (-.3, .3)[k % 2]) for k, t in enumerate(np.arange(.05, d['p04'] - .1, .1))]; [nota('p04', t, s, -12, 'note_bell') for t, s in ((.1, 0), (.55, 1), (1.0, 2), (1.45, 3)) if t < d['p04']]
[nota('p05', t, 4 + k, -13, 'note_bell') for k, t in enumerate(np.arange(.05, d['p05'] * .46, .16))]; ev('p05', d['p05'] * .50, 'horse_breathe1', -1, 1.5, 0, .4); ev('p05', d['p05'] * .50, 'pig_say1', -6, 1.6, 0, .25); jaja('p05', d['p05'] * .62, d['p05'], -5, 1.3, .12); globo('p05', d['p05'] * .58, max(.2, d['p05'] * .42), -8)
# 6 y 7 nueve menos, un pez
jaja('p06', 0, d['p06'] * .8, -10, 1.2, .12, -.3); jaja('p06', .07, d['p06'] * .8, -12, .95, .14, .3, 1); globo('p06', 0, d['p06'], -12)
ev('p07', .30, 'dig_snow1', -3, 1.1, 0, .2); ev('p07', .38, 'liquid_lavapop', -6, .8, 0, .12); ev('p07', .05, 'cave_cave13', -20, 1., 0, .6, sale=.2) if 0 else None
# 8 a 10 prohibido
soplo('p08', .36, .2, 900, 2600, -6); [ev('p08', .40 + .07 * k, 'dig_wood1', -3 - k, .9, 0, .1) for k in range(2)]; grave('p08', .42, 110, 50, .25, -4)
tela('p09', .25, -7, .9); [ev('p09', .30 + .06 * k, 'random_fizz', -16, 2., .2, .08) for k in range(2)]; ev('p09', .5, 'villager_no2', -10, 1.7, -.2, .5)
ev('p10', .30, 'dig_snow1', -4, .8, 0, .2); ev('p10', .34, 'dig_wood2', -5, .7, 0, .2); ev('p10', .70, 'random_door_close', -3, .8, 0, .35); grave('p10', .70, 90, 42, .35, -2)
# 11 diez anos
[nota('p11', .1 + .28 * k, s, -12) for k, s in enumerate((0, 3, 2, -2, 0, 3, 2, -5)) if .1 + .28 * k < d['p11']]; [ev('p11', t, 'random_wood_click', -15, .8, 0, .05) for t in np.arange(.1, d['p11'], .28)]
# 12 y 13 la tabla
[ev('p12', t, 'dig_wood%d' % (1 + k % 3), -7, 1.5, 0, .1) for k, t in enumerate(np.arange(.05, d['p12'] * .8, .225))]; ev('p12', d['p12'] * .84, 'random_door_open', -6, .7, 0, .35); ev('p12', d['p12'] * .95, 'random_wood_click', -3, .6, 0, .07)
ev('p13', .0, 'random_break', -1, .8, 0, .4); ev('p13', .03, 'dig_wood1', 0, .6, 0, .3); ev('p13', .08, 'villager_hit4', -4, 1.75, 0, .6, sale=.3); soplo('p13', .05, min(1.1, d['p13']), 1600, 250, -5); ev('p13', min(1.15, d['p13'] - .1), 'damage_fallbig', -9, .7, 0, .4)
# 14 y 15 ni trepar ni cuerda
[ev('p14', t, 'dig_stone%d' % (1 + k % 3), -8, 1.4, 0, .12) for k, t in enumerate(np.arange(.1, d['p14'] - .1, .3))]; ev('p14', .3, 'villager_no3', -9, 1.8, 0, .5)
[tela('p15', t, -9, 1.3) for t in np.arange(.05, .62, .12)]; ev('p15', .66, 'random_bow', -7, .6, 0, .3); ev('p15', .74, 'villager_no1', -10, .9, -.2, .6); nota('p15', .66, -2, -10); nota('p15', .84, -5, -10)
# 16 y 17 el pez, otra vez
ev('p16', .05, 'random_door_open', -5, .9, 0, .3); ev('p16', .2, 'dig_snow1', -4, 1., 0, .2); arpegio('p16', .30, (0, 4, 7, 12), -7, .07); soplo('p16', .2, .3, 400, 1500, -9)
resbala('p17', .28, -2); ev('p17', .30, 'villager_hit3', -9, 1., 0, .4); culazo('p17', .84, 2); ev('p17', .96, 'dig_snow1', 0, .8, 0, .25); ev('p17', .96, 'liquid_lavapop', -4, .9, 0, .12)
# 18 a 20 la risa de abajo
ev('p18', .05, 'liquid_lavapop', -14, .6, .3, .15); [nota('p18', t, s, -13, 'note_bell') for t, s in ((.35, 7), (.62, 8), (.9, 9)) if t < d['p18'] * .48]; ev('p18', d['p18'] * .5, 'horse_breathe1', -8, 2.1, 0, .25); jaja('p18', d['p18'] * .60, d['p18'], -7, 1.9, .12)
jaja('p19', 0, d['p19'], -5, 1.85, .12); globo('p19', 0, d['p19'] * .9, -7); arpegio('p19', .1, (0, 4, 7, 12, 16, 19), -9, .12)
jaja('p20', 0, d['p20'], -6, 1.1, .13, .2); jaja('p20', .05, d['p20'], -10, .9, .15, -.4, 1); jaja('p20', .3, d['p20'], -11, 1.3, .12, .5, 2); globo('p20', d['p20'] * .4, d['p20'] * .6, -10)

# musica, siempre sonando: con la carcajada; baja con el culazo; vuelve cuando se escapa la risa y baja con el pez solo; vuelve al sacar el pez; y se queda desde que la nina sube
def seguida(s0, L, baja=-7):
    """Una sola cancion de principio a fin, sin cortes: entera en los tramos L y mas bajita en el resto."""
    x = lee(A.musica, s0, TOT); t = np.arange(len(x)) / SR; e = np.where(np.any([(t >= a) & (t < b) for a, b in L], 0), 0., baja); w = np.hanning(int(.24 * SR)); e = np.convolve(np.pad(e, len(w), 'edge'), w / w.sum(), 'same')[len(w):-len(w)]; pon(0, x * 10 ** (e / 20)[:, None], 0, bus=MU)
seguida(0, [(0, P['p03'][0] + .95), (P['p05'][0] + d['p05'] * .58, P['p07'][0]), (P['p08'][0], P['p11'][0]), (P['p16'][0] + .2, P['p17'][0] + .84), (P['p19'][0], TOT)])
FIN = P['p19'][0]
