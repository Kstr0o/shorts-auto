# Musica y efectos de las suegras contra los yernos. Deja voz/mezcla.flac
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from sintes import *; from sintes import _
SU, YE, SU_a, YE_a, SU_f, YE_f = gritos('suegra', 0), gritos('yerno', 0), gritos('suegra', 1), gritos('yerno', 1), gritos('suegra', 2), gritos('yerno', 2); P8 = NEG/2
def ronca(d): t = ej(d)/d; return fil(ruido(d), 90, 900)*(.55 + .45*np.sign(np.sin(2*np.pi*27*t*d)))*np.sin(np.pi*np.minimum(1, t*1.4))*.5
def silba(d=.5): t = ej(d)/d; return np.sin(2*np.pi*np.cumsum(1500 - 500*t)/R)*np.sin(np.pi*t)**1.5*.20
def aspira(d, tapado=()):       # motor de aspiradora; cuando la boquilla se pega a la cara, sube de tono y se ahoga
    t = ej(d); k = np.zeros_like(t)
    for u in tapado: k += np.exp(-((t - u)/.085)**2)
    k = np.minimum(1, k); f = 176*(1 + .30*k); q = 2*np.pi*np.cumsum(f)/R; x = np.tanh(2*(np.sin(q) + .5*np.sin(2*q) + .35*np.sin(5*q)))*.35 + fil(ruido(d), 500, 7000)*(1 - .75*k)*.30; return borde(fil(x, 120, 6500)*np.minimum(1, t/.25), .02, .12)
def acordeon(m, d): t = ej(d); return borde(fil(sum(g*np.sign(np.sin(2*np.pi*nota(m)*h*t + .6*np.sin(2*np.pi*5*t))) for h, g in ((1, .5), (1.006, .5), (2, .25))), 120, 3000)*.30, .015, .05)
def timbre(): return np.concatenate([campana(83, .42), campana(79, .9)])
VALS = [(lambda m: pizz(m, .4), [45, 57, 57, 43, 55, 55], -12, 0), (lambda m: acordeon(m, NEG*.9), [69, 72, 76, 74, 71, 67], -21, .3)]
# 1. la oreja
sec(0, A('p03'), P8, [(lambda: timbal(66), [X, _, _, X, X, _, X, _], -9, 0), (lambda: timbal(92), [_, X, _, _, _, X, _, X], -13, .3), (palma, [_, _, X, _], -14, -.3), (lambda m: metal(m, P8*1.8), [45, _, _, 45, 48, _, 47, _], -17, -.3), (lambda m: acordeon(m, P8*.9), [69, _, 69, _, 72, _, 71, _], -21, .3)])
pon(0, masa(SU, Z('p01')+.1, 70, .004, .3, (.9, 1.15)), -7, -.2); pon(0, masa(YE, Z('p01')+.1, 70, .004, .3, (.85, 1.1)), -7, .2); pon(0, golpe(58, .7, 6, .8, 2500), -6); [pon(u, goma(.30, 340 + 70*(k % 3)), -9, .2*(-1)**k) for k, u in enumerate(np.arange(.02, Z('p01') - .2, .34))]; pon(A('p02') - .02, aire(.24, 700, 6000, .6), -10); pon(A('p02') + .20, goma(.5, 260), -12)
# 2. las flores
a, b, c, d, e = [A(p) for p in ('p03', 'p04', 'p05', 'p06', 'p07')]
pon(a - .05, aire(.3, 300, 4000), -11); sec(a, b, P8, VALS)
pon(b, aire(.22, 400, 5000, .7), -9); pon(b + .18, pop(560), -10); [pon(b + .2 + .07*k, campana(m, .6), -17, .2*(-1)**k) for k, m in enumerate((84, 88, 91, 96))]
pon(c + .02, aire(.20, 600, 6000, .7), -10); pon(c + .20, campana(98, .3), -14, .2); q = W(4, -1); pon(q, pop(380, .1), -9); pon(q + .02, golpe(60, .5, 8, .6, 1400), -8); pon(F(4) + .02, borde(metal(40, .35), .01, .1), -12, 0, 'musica'); sec(c, q, NEG, [(lambda m: pizz(m, .4), [57, 56, 55, 54], -14, 0)])
confeti(d - .02); triunfo(d, -3); pon(d, masa(SU_f, e - d + .15, 60, .02, .3, (.9, 1.2)), -11)
# 3. la siesta
a, b, c, d = [A(p) for p in ('p07', 'p08', 'p09', 'p10')]
sec(a, b, NEG, [(lambda m: marimba(m, .9), [76, 72, 67, 64], -14, 0), (lambda m: pizz(m, .5), [48, 43], -15, 0)]); [(pon(u, ronca(.42), -8, p), pon(u + .46, silba(.38), -13, p)) for u, p in ((a + .15, 0), (a + 1.05, -.2)) if u + .6 < b + .2]; [pon(u, ronca(.42), -17, rng.uniform(-.9, .9)) for u in np.arange(F(6), b - .1, .13)]
pon(b, aspira(d - b - .75, [u for u in np.arange(.18, d - b, .571)]), -11, -.1); pon(b + .02, pop(300, .1), -10); pon(F(7) + .30, ronca(.45), -5); pon(F(7) + .76, silba(.3), -12)
confeti(c - .02); triunfo(c, -3); pon(c + .5, ronca(.42), -8); pon(c + .05, masa(YE_f, .5, 30, .02, .3, (.85, 1.1)), -17)
# 4. la visita
a, b, c, d, e = [A(p) for p in ('p10', 'p11', 'p12', 'p13', 'p14')]
pon(a + .02, timbre(), -8); sec(a + .45, b, P8, VALS, -1); [pon(u, golpe(rng.uniform(70, 120), .08, 45, .8, 2200), -16, rng.uniform(-.8, .8)) for u in np.arange(a + .3, b, .09)]
pon(b, campana(91, .6), -13); sec(b + .1, c, NEG, [(lambda m: marimba(m, .8), [72, 76, 79, 84], -15, .2)])
pon(c - .02, aire(.6, 200, 3000, .8), -8); pon(c + .04, cuerdas((40, 41, 47), I(11) - c + .3, 1200), -11, 0, 'musica'); [pon(c + .08 + .055*k, golpe(rng.uniform(70, 130), .12, 30, .7, 1800), -9 - .4*k, rng.uniform(-.8, .8)) for k in range(11)]; pon(I(11) - .10, golpe(44, .8, 5, .7, 1000), -5); pon(F(11) + .03, borde(metal(38, .4), .01, .1), -12, 0, 'musica')
confeti(d - .02); triunfo(d); pon(d, masa(SU_f, e - d + .15, 70, .02, .3, (.9, 1.2)), -14)
# 5. la hija
a, b, c, d, e = [A(p) for p in ('p14', 'p15', 'p16', 'p17', 'p18')]
pon(a, masa(SU_a + YE_a, 1.0, 50, .03, .6, (.85, 1.15)), -11); sec(a + .2, b, P8, [(lambda m: marimba(m, .4), [84, _, 88, 91, _, 88, 84, 86], -13, 0), (lambda m: pizz(m, .3), [60, _, 67, _], -15, 0)]); [pon(u, campana(m, .5), -18, .3) for u, m in zip(np.arange(a + .1, b, .24), (96, 98, 100, 103, 96, 98, 100, 103, 105))]
sec(b, c, NEG, [(lambda m: marimba(m, .8), [76, 79, 84, 79], -15, .2)]); pon(b + .03, campana(91, .6), -14); [pon(u, grillo(), -18, .5*(-1)**k) for k, u in enumerate(np.arange(F(14) + .05, c, .3))]
pon(c, plaf(), -11); [pon(u, goma(.26, 210 + 20*k), -12, -.1) for k, u in enumerate(np.arange(c + .15, d - .2, .36))]; sec(c, d, P8, [(lambda m: acordeon(m, P8*.9), [72, _, 76, _, 79, _, 76, _], -19, .3), (lambda m: pizz(m, .4), [48, _, 55, _], -14, 0)])
confeti(d - .02); triunfo(d); pon(d + .3, coro((65, 69, 72, 77), .7), -15, 0, 'musica'); pon(d, masa(SU_f + YE_f, e - d + .1, 50, .02, .3, (.9, 1.15)), -13)
# 6. se va: enlaza con el primer segundo
q = FIN - .40; pon(e + .02, golpe(70, .25, 14, .7, 1500), -10, -.3); pon(e + .30, borde(metal(45, .3), .01, .1), -15, 0, 'musica'); sec(e + .05, q, NEG, [(lambda m: pizz(m, .45), [57, 56], -13, 0)]); pon(q, tono(aire(.2, 700, 6000, .6), 1.), -9); pon(q + .05, goma(.34, 360), -7); z = .30; pon(FIN - z, masa(SU, z, 60, .26, .004, (.9, 1.15)), -7, -.2); pon(FIN - z, masa(YE, z, 60, .26, .004, (.85, 1.1)), -7, .2)
mezcla()
