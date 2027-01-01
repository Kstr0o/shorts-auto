# Pista de sonido de la aldea donde todos oyen lo que piensas. La ejecuta sonido.py: ev, grave, soplo... son sus funciones; P y d, el inicio y la duracion de cada plano.
def tela(p, t, db=-8, n=1.2, pan=0.): ev(p, t, 'dig_cloth%d' % rng.integers(1, 5), db, n, pan, .2)
def nota(p, t, s, db, inst='note_harp2'): ev(p, t, inst, db, 220 * 2 ** (s / 12) / 369.99, sale=.12)     # s semitonos sobre la
def pasos_(p, a, b, db=-12, paso_=.26, tn=1.1, que='step_gravel', n=2):
    t = a
    while t < b: ev(p, t, '%s%d' % (que, rng.integers(1, n + 1)), db, tn, 0, .16); t += paso_
def globo(p, t, db=-8, tn=1., pan=0.): ev(p, t, 'random_pop', db, tn, pan)
TARA = (7, 7, 12, 11, 7, 4, 7, 9)                                                # la cancioncilla que se te pega
CADA = .30; EMPIEZA = P['p10'][0] + .05
def tararea(p, voces, db=-8, banda=1, fin=0.):
    """La cancion, a compas desde p10 y sin cortes entre planos: arpa, aldeanos (o vacas) tarareandola y, con banda, bajo y palmas."""
    a = P[p][0]; b = fin or a + d[p]
    for k in range(200):
        t = EMPIEZA + k * CADA - a
        if t < 0 or t + a > b - .08: continue
        s = TARA[k % 8]; nota(p, t, s, db)
        if banda: k % 2 or nota(p, t, (-12, -5)[k % 4 // 2], db + 3); ev(p, t, 'dig_cloth%d' % (1 + k % 4), (-16, -9)[k % 2], 2.0, 0, .08)
        for v, pan in voces: ev(p, t + .015, v, db - 1, .8 * 2 ** ((s - 7) / 12), pan, CADA * .85)

# 1 a 4 la nariz
pasos_('p01', .05, d['p01'], -12, .39); globo('p01', .25, -9, .9); nota('p01', .25, 3, -12)
[globo('p02', .22 + .07 * i, -6, .9 + .12 * i, (-.3, 0, .3)[i]) for i in range(3)]; tela('p02', .08, -9, 1.3)
ev('p03', .10, 'villager_hit2', -8, .85, 0, .45); tela('p03', .2, -11, 1.3)
[tela('p04', t, -9, 1.5) for t in (.02, .18, .34)]; globo('p04', min(.72, d['p04'] - .1), -6, .8)
# 5 a 7 nada... diamantes
nota('p05', .25, 0, -14); nota('p05', .7, 0, -16); nota('p05', 1.15, 0, -18)
globo('p06', .55, -3, 1.3); [nota('p06', .55 + .06 * i, s, -9) for i, s in enumerate((12, 16, 19, 24))]
[globo('p07', .02 + .05 * i, -8, 1.1 + .1 * i, (-.3, 0, .3)[i]) for i in range(3)]; ev('p07', .30, 'villager_yes1', -7, 1.2, -.3, .5); ev('p07', .38, 'villager_yes3', -8, 1., .3, .5); pasos_('p07', .44, d['p07'], -6, .11, 1.2)
# 8 y 9 cavan
[(ev('p08', t, 'dig_stone%d' % (1 + k % 4), -5, 1., (-.3, .3, 0)[k % 3], .25), ev('p08', t + .03, 'dig_gravel%d' % (1 + k % 4), -9, .9, 0, .25)) for k, t in enumerate(np.arange(.05, d['p08'] - .1, .23))]; grave('p08', 0, 60, 40, d['p08'], -8)
[ev('p09', t, 'dig_stone%d' % (1 + k % 4), -15, .8, (-.3, .3)[k % 2], .25) for k, t in enumerate(np.arange(.1, d['p09'] - .1, .35))]; ev('p09', .3, 'dig_gravel2', -12, 1.3, .2, .3)
# 10 a 12 la cancion
pasos_('p10', .05, d['p10'], -15, .35); tararea('p10', (), -6, 0)
pasos_('p11', .05, d['p11'], -13, .35); tararea('p11', (('villager_idle1', -.3), ('villager_idle3', .3)), -6)
tararea('p12', (('cow_say1', 0.),), -6)
# 13 a 15 se callan
G = d['p13'] * .74; tararea('p13', (('villager_idle1', -.3), ('villager_idle2', 0.), ('villager_idle3', .3)), -8, 1, P['p13'][0] + G); [globo('p13', G + .2 + .05 * i, -13, .6, (-.3, 0, .3)[i]) for i in range(3)]; grave('p13', G, 70, 40, .6, -6)
tela('p14', .15, -14, .8); grave('p14', .1, 44, 44, d['p14'], -12)
[(globo('p15', t, -7, .5, (-.3, 0, .3)[i]), nota('p15', t, -12 - i, -10)) for i, t in enumerate((.55, .80, 1.0))]; soplo('p15', .1, d['p15'] * .8, 120, 500, -14)
# 16 y 17 tu cara
globo('p16', .02, -4, .45); grave('p16', .02, 70, 34, .8, -3); [nota('p16', .02, s, -10) for s in (-12, -11)]
soplo('p17', 0, d['p17'] * .9, 160, 900, -10); grave('p17', 0, 40, 66, d['p17'], -6)
# 18 y 19 vuelven a empezar
ev('p18', .14, 'villager_yes2', -9, 1.15, -.2, .5); ev('p18', .18, 'villager_yes1', -10, 1.3, .2, .5); [globo('p18', .12 + .03 * i, -10, 1.2, 0) for i in range(2)]
soplo('p19', max(0, d['p19'] - .3), .3, 300, 1500, -11)

# musica: "Quirky Dog" desde el primer golpe; se aparta cuando te aprendes la cancion (suena solo la de la aldea), silencio cuando se callan y vuelve, como si nada, con "Act normal"
musica(0, EMPIEZA, 0, 0, .0, .25); musica(P['p18'][0] + .12, TOT, 0, 0, .02, .05)
FIN = P['p18'][0] + .12
# huecos en efectos y musica para que se oiga cada palabra (medido con tapa.py)
def hueco(a, b, db):
    t = np.arange(len(FX)) / SR; g = np.interp(t, [a - .06, a, b, b + .12], [0, 1, 1, 0])
    for X, k in ((FX, 1), (MU, .6)): X *= (10 ** (db * k * g / 20))[:, None].astype(X.dtype)
for h in ((1.65, 2.05, -3), (8.80, 9.1, -24), (10.25, 10.5, -6), (15.75, 16.1, -3), (22.05, 22.4, -3)): hueco(*h)
