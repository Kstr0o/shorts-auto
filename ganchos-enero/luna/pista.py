# Pista de sonido de la aldea de la luna. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def arpegio(p, a, L, db=-11, cada=.16): [nota(p, a + cada * k, s, db - (k % 2)) for k, s in enumerate(L) if a + cada * k < d[p] + .2]
def viento(p, db=-19, f=420): soplo(p, -.2, d[p] + .5, f, f * 1.5, db, .2)
def tension(p, db=-16, cada=.42):
    """Crujido de lo que aguanta peso."""
    [(ev(p, t, 'dig_wood%d' % (1 + k % 3), db - 2 * (k % 2), .42, (-.2, .2)[k % 2], .25, 900), ev(p, t + .08, 'step_stone%d' % (1 + k % 4), db - 3, .6, 0, .2)) for k, t in enumerate(np.arange(.08, d[p] - .1, cada))]
def voces(p, a, b, db=-12, L=('villager_idle1', 'villager_idle2', 'villager_idle3'), cada=.34, tn=1.): [ev(p, t, L[k % len(L)], db - (k % 3), tn * (1.12 - .07 * (k % 4)), (-.5, .4, -.1, .6)[k % 4], .5) for k, t in enumerate(np.arange(a, b, cada))]
def tarareo(p, a, db=-15, oct=0, pan=0., n=99):
    """La cancion de la madre, con la boca cerrada: una voz blanda que canta MEL (semitonos sobre TONO, tiempos)."""
    t = a
    for s, l in MEL[:n]:
        L = l * PUL; m = int((L + .10) * SR); u = np.arange(m) / SR; f = TONO * 2 ** ((s + 12 * oct) / 12) * (1 + .0055 * np.sin(2 * math.pi * 5.1 * u) * np.clip(u / .25, 0, 1)) * (1 - .03 * np.exp(-u / .05)); w = 2 * math.pi * np.cumsum(f) / SR
        x = sum(g * np.sin(k * w + k) for k, g in ((1, 1.), (2, .42), (3, .16), (4, .05))) + .02 * rng.standard_normal(m); e = np.clip(u / .09, 0, 1) * np.clip((L + .10 - u) / .14, 0, 1); x = filtro(np.stack([x * e] * 2, 1).astype(np.float32), 1100); x /= abs(x).max() + 1e-6
        if P[p][0] + t < TOT: pon(P[p][0] + t, x, db, pan); pon(P[p][0] + t + .19, x, db - 11, -pan + .25); pon(P[p][0] + t + .37, x, db - 17, pan - .25)
        t += L
TONO, PUL = 391.995, .337                                                     # sol y pulso de Ghost Story (sol menor, ~89)
MEL = [(0, 2), (3, 1), (7, 2), (5, 1), (3, 2), (2, 1), (0, 3), (-2, 2), (2, 1), (5, 2), (3, 1), (2, 3)]

# ---- la norma ----
viento('p01'); tension('p01', -13, .36); grave('p01', .02, 90, 40, .7, -3); tela('p01', .3, -14, .7)
viento('p02', -20); voces('p02', .15, .8, -17)
[ev('p03', t, 'dig_stone%d' % k, db, 1.9, .2, .18) for t, k, db in ((.28, 1, -6), (.42, 2, -9), (.56, 3, -8))]; soplo('p03', .25, .5, 1800, 3600, -13)
tension('p04', -14, .30); viento('p04', -18)
# ---- si la sueltas ----
TC = min(1.25, d['p05'] * .6); soplo('p05', .1, TC, 1500, 180, -6); voces('p05', TC * .45, TC * .95, -9, ('villager_hit1', 'villager_hit2', 'villager_hit3'), .16, 1.1); grave('p05', TC, 84, 26, 1.1, 3); ev('p05', TC, 'random_explode1', -7, .62, 0, .9); ev('p05', TC + .02, 'dig_stone1', -4, .5, 0, .4); [ev('p05', TC + .55 + .22 * k, 'dig_cloth%d' % (1 + k % 4), -13, 1.2, (-.4, .4)[k % 2], .12) for k in range(4)]
ev('p06', .12, 'villager_idle2', -9, 1.15, 0, .4); ev('p06', .62, 'villager_no1', -8, .85, -.4, .5); ev('p06', .72, 'villager_no2', -9, .9, .4, .5); nota('p06', 1.05, -5, -11); nota('p06', 1.22, -9, -11)
[ev('p07', t, 'random_eat%d' % (1 + k % 3), -8, .9, .1, .2) for k, t in enumerate(np.arange(.15, d['p07'] - .2, .30))]; ev('p07', .05, 'villager_idle3', -14, .8, 0, .6)
ev('p08', .05, 'step_wood1', -10, .7, 0, .2); ev('p08', .25, 'pig_say1', -15, .55, 0, .6, 900); nota('p08', .2, 0, -14); nota('p08', .6, 3, -14)
# ---- pero mi padre tiembla ----
tension('p09', -12, .28); viento('p09', -19); ev('p09', .2, 'villager_idle1', -11, 1., -.3, .4); ev('p09', .75, 'damage_hit1', -20, .7)
viento('p10', -15, 300); [nota('p10', .2 + .34 * k, s, -14) for k, s in enumerate((0, 3, 2))]
[ev('p11', t, 'dig_cloth%d' % (1 + k % 4), -9 - (k % 3), 1.7, (-.5, .1, .5, -.2)[k % 4], .07) for k, t in enumerate(np.arange(.05, d['p11'], .085))]; voces('p11', .1, d['p11'], -12, ('villager_yes1', 'villager_yes2', 'villager_yes3'), .36)
[ev('p12', t, 'dig_cloth%d' % (1 + k % 4), -17 - (k % 3), 1.7, (-.5, .1, .5, -.2)[k % 4], .07, 1800) for k, t in enumerate(np.arange(.05, d['p12'] * .5, .085))]
# ---- el pan y la escalera ----
soplo('p13', .26, .22, 700, 2600, -5); ev('p13', .34, 'random_pop', -6, 1.1, 0, .1); ev('p13', .42, 'villager_hit1', -9, 1., .2, .4); [ev('p13', t, 'step_gravel%d' % (1 + k % 4), -9, 1.25, 0, .1) for k, t in enumerate(np.arange(.02, d['p13'], .14))]
[ev('p14', t, 'step_stone%d' % (1 + k % 4), -7, 1.25, .1, .12) for k, t in enumerate(np.arange(.05, d['p14'], .26))]; [nota('p14', .05 + .26 * k, s, -13) for k, s in enumerate((0, 2, 3, 5, 7, 8)) if .05 + .26 * k < d['p14']]
ev('p15', .10, 'random_pop', -7, .8, 0, .1); [(ev('p15', .12 + .24 * k, 'dig_cloth%d' % (1 + k % 4), -5 - 1.5 * k, 1.25, -.1 * k, .14), nota('p15', .12 + .24 * k, 12 - 2 * k, -12 - k)) for k in range(1, 7) if .12 + .24 * k < d['p15']]
[ev('p16', t, 'step_stone%d' % (1 + k % 4), -9, .85, 0, .16) for k, t in enumerate(np.arange(.05, d['p16'], .35))]; ev('p16', .2, 'horse_breathe1', -13, 1.9, 0, .5)
# ---- arriba ----
viento('p17', -12, 520); tension('p17', -16); [ev('p17', t, 'random_wood_click', -18, 2., -.2, .03) for t in np.arange(.5, d['p17'], .07)]
viento('p18', -19, 380); tarareo('p18', .1, -9)
tela('p19', .05, -10, 1.5); ev('p19', .62, 'damage_hit1', -22, .7); tension('p19', -17)
[(tela('p20', t, -9, 1.6), ev('p20', t + .44, 'step_wood1', -10, 1.3, -.2, .12)) for t in np.arange(0, d['p20'] - .1, .46)]
grave('p21', .0, 95, 38, .5, 0); soplo('p21', .0, .35, 2400, 400, -9)
viento('p22', -14, 300)
# ---- las botas ----
tela('p23', .35, -13, .9); [nota('p23', .45 + .22 * k, s, -14, 'note_bell') for k, s in enumerate((-5, -4)) if .45 + .22 * k < d['p23']]
grave('p24', .0, 62, 34, 1.1, -3); tension('p24', -12, .5); nota('p24', .05, -9, -9, 'note_bell'); nota('p24', .05, -3, -11, 'note_bell')
tension('p25', -10, .45); soplo('p25', .1, .9, 260, 600, -13); grave('p25', .7, 70, 36, .6, -6)
tension('p26', -10, .40); viento('p26', -14, 260); soplo('p26', .1, 1., 240, 560, -12)
# ---- mama ----
viento('p28', -16, 300)
tarareo('p29', .0, -14, 0, .1, 6); ev('p29', .3, 'cat_meow1', -24, 1.6, -.2, .4)
viento('p30', -14, 260); ev('p30', .2, 'bell_bell_use01', -13, .55, 0, 1.6)
soplo('p31', .0, d['p31'] + .2, 260, 1900, -7); [nota('p31', .1 + .14 * k, s, -13) for k, s in enumerate((0, 3, 7, 12, 15, 19, 24)) if .1 + .14 * k < d['p31']]
viento('p32', -11, 700); tela('p32', .25, -12, 1.1)
tarareo('p33', .05, -11, -1, .15); ev('p33', .05, 'fire_fire', -24, 1.2, .1, 1.2)
tarareo('p34', .0, -12, 0, 0., 3); tarareo('p35', .05, -8); soplo('p35', .0, 1.2, 300, 1200, -14)
# ---- me agarro ----
[ev('p36', t, 'dig_cloth%d' % (1 + k), db, 1.2, 0, .14) for k, (t, db) in enumerate(((.36, -3), (.62, -8), (.80, -13)))]
[ev('p37', t, 'step_wood%d' % (1 + k), -9, 1.3, -.2, .1) for k, t in enumerate((.04, .15, .26))]; soplo('p37', .26, .36, 500, 2000, -7); ev('p37', .64, 'dig_stone2', -4, .8, 0, .2); grave('p37', .64, 100, 46, .4, -3)
ev('p38', .42, 'random_bow', -3, .7, 0, .4); ev('p38', .42, 'random_break', -6, 1.2, 0, .3); soplo('p38', .4, d['p38'] - .3, 300, 1400, -6); tela('p38', .98, -5, .9); grave('p38', .5, 80, 38, .6, -3)
soplo('p39', .0, d['p39'] + .1, 500, 1900, -6); tela('p39', .2, -12); ev('p39', .1, 'dig_stone3', -12, .9, 0, .2)
# ---- la fila ----
ev('p40', .0, 'villager_hit4', -3, 1.95, 0, .7, sale=.3); viento('p40', -12, 800)
ev('p41', .0, 'pig_say1', -14, .55, 0, .3, 900); ev('p41', .30, 'random_pop', -8, 1.5, 0, .08); ev('p41', .36, 'villager_idle2', -9, 1.3, 0, .4)
[ev('p42', t, 'step_wood%d' % (1 + k % 3), -8, 1.1, 0, .1) for k, t in enumerate((.05, .18, .31))]; soplo('p42', .4, .34, 500, 1900, -7); tela('p42', .76, -3, .8); grave('p42', .76, 96, 44, .35, -4); ev('p42', .78, 'villager_hit2', -10, 1., 0, .4)
tela('p43', .05, -4, .8); grave('p43', .05, 96, 44, .35, -5); ev('p43', .15, 'villager_hit3', -10, .95, .1, .4)
ev('p44', .02, 'dig_wood2', -5, .9, 0, .2); [ev('p44', t, 'pig_say1', -12, .5, .1, .6, 900) for t in np.arange(.3, d['p44'] - .2, .9)]; tension('p44', -15)
viento('p45', -10, 420); voces('p45', .2, d['p45'] * .9, -15, ('villager_hit1', 'villager_no1', 'villager_hit3', 'villager_no2'), .26); [nota('p45', .1 + .15 * k, s, -13) for k, s in enumerate((0, 3, 7, 12, 7, 3, 0, 3, 7, 12)) if .1 + .15 * k < d['p45']]
viento('p46', -8, 700)
grave('p47', .22, 110, 34, .8, 2); ev('p47', .22, 'random_anvil_land', -11, .6, 0, .35, 1600); tela('p47', .24, -5, .7); voces('p47', .28, .6, -11, ('villager_hit2', 'villager_hit4'), .12)
nota('p48', .05, 0, -10, 'note_bell'); nota('p48', .05, 7, -12, 'note_bell'); ev('p48', .5, 'irongolem_walk1', -10, .7)
# ---- abajo ----
[(ev('p49', t, 'irongolem_walk1', -7, .6, 0, .3), tela('p49', t + .1, -7, .8), grave('p49', t, 72, 40, .3, -6)) for t in np.arange(.05, d['p49'], .46)]
soplo('p50', .0, d['p50'] + .1, 1300, 220, -7); [(ev('p50', t, 'irongolem_walk1', -11, .6, 0, .3), ev('p50', t + .2, 'villager_hit%d' % (1 + k % 4), -15, 1., (-.5, .5)[k % 2], .3)) for k, t in enumerate(np.arange(.1, d['p50'], .46))]
soplo('p51', .0, 1.3, 420, 160, -10); ev('p51', 1.02, 'dig_cloth2', -6, .45, 0, .4); grave('p51', 1.02, 56, 32, .9, -7); [nota('p51', 1.05 + .2 * k, s, -13) for k, s in enumerate((0, 7, 12)) if 1.05 + .2 * k < d['p51'] + .2]
tarareo('p52', .1, -12, n=7); tarareo('p53', .0, -8)
tela('p54', .5, -11, 1.5)
nota('p55', .1, 3, -14)
tela('p56', .6, -14, 1.5)
tela('p57', .28, -6, .9); arpegio('p57', .1, (0, 3, 7, 12, 15, 19), -10, .16)
# ---- ahora ----
[ev('p58', t, 'random_eat%d' % (1 + k % 3), -12, 1.2, 0, .15) for k, t in enumerate(np.arange(.3, d['p58'] - .2, .42))]; viento('p58', -22, 300)
[paso('p59', t, -4) for t in np.arange(.1, d['p59'], .483)]; tension('p59', -20, .6)
voces('p60', .15, .6, -16); nota('p60', .35, 7, -12, 'note_bell')
tension('p61', -12, .4); [ev('p61', t, 'random_eat%d' % (1 + k % 3), -9, .9, .1, .2) for k, t in enumerate(np.arange(.15, d['p61'] - .2, .30))]; grave('p61', .05, 90, 40, .7, -3)

# musica: una sola, de principio a fin; baja para el tarareo, el secreto y la pregunta de la madre
def seguida(s0, L, baja=-7):
    """Una sola cancion de principio a fin, sin cortes: entera fuera de los tramos L y mas bajita dentro."""
    x = lee(A.musica, s0, TOT); t = np.arange(len(x)) / SR; e = np.where(np.any([(t >= a) & (t < b) for a, b in L], 0), baja, 0.); w = np.hanning(int(.5 * SR)); e = np.convolve(np.pad(e, len(w), 'edge'), w / w.sum(), 'same')[len(w):-len(w)]; pon(0, x * 10 ** (e / 20)[:, None], 0, bus=MU)
fin = lambda p: P[p][0] + d[p]
seguida(5.97, [(P['p18'][0], fin('p18')), (P['p22'][0], fin('p24')), (P['p27'][0], fin('p28')), (P['p33'][0], fin('p35')), (P['p47'][0] + .22, P['p48'][0]), (P['p52'][0], P['p57'][0])])
FIN = P['p57'][0]
