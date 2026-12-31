# Musica y efectos de los solteros contra las parejas. Deja voz/mezcla.flac
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from sintes import *; from sintes import _
SO, NO, SO_a, NO_a, SO_f, NO_f = gritos('soltero', 0), gritos('novia', 0), gritos('soltero', 1), gritos('novia', 1), gritos('soltero', 2), gritos('novia', 2); P8 = NEG/2
def ladrido(k=1.): d = .20/k; t = ej(d); f = (520*np.exp(-t*7) + 190)*k; return fil(np.tanh(4*(np.sin(2*np.pi*np.cumsum(f)/R) + .5*np.sin(4*np.pi*np.cumsum(f)/R)) + .8*ruido(d)*np.exp(-t*30)), 180, 3600)*env(t, .006, 13)*.8
def jadeo(d=.17): t = ej(d)/d; return fil(ruido(d), 900, 5200)*np.sin(np.pi*t)**1.5*.45
def ronca(d): t = ej(d)/d; return fil(ruido(d), 90, 900)*(.55 + .45*np.sign(np.sin(2*np.pi*27*t*d)))*np.sin(np.pi*np.minimum(1, t*1.4))*.5
def silba(d=.5): t = ej(d)/d; return np.sin(2*np.pi*np.cumsum(1500 - 500*t)/R)*np.sin(np.pi*t)**1.5*.20       # el pitido de despues del ronquido
def tela(d=.35): return aire(d, 250, 3800, .45)
def hueso(): return marimba(int(rng.integers(76, 92)), .12)*.8 + golpe(420, .12, 60, .5, 5000)*.4
def fantasma(d, m=62): t = ej(d); f = nota(m)*(1 + .06*np.sin(np.pi*t/d) + .012*np.sin(2*np.pi*5.5*t)); return borde(fil(np.sin(2*np.pi*np.cumsum(f)/R) + .3*np.sin(4*np.pi*np.cumsum(f)/R), 150, 1600)*.4, .15, .2)
def tension(a, b, m=(45, 46), db=-14): pon(a, borde(cuerdas(m, b - a, 1100), .2, .1), db, 0, 'musica')
# 1. tirando de la manta con el perro dormido
sec(0, A('p03'), P8, [(lambda: timbal(66), [X, _, _, X, X, _, X, _], -9, 0), (lambda: timbal(92), [_, X, _, _, _, X, _, X], -13, .3), (palma, [_, _, X, _], -14, -.3), (lambda m: metal(m, P8*1.8), [45, _, _, 45, 48, _, 47, _], -17, -.3), (lambda m: metal(m, P8*1.8), [52, _, _, 52, 55, _, 54, _], -19, .3)])
pon(0, masa(SO, Z('p01')+.1, 70, .004, .3, (.9, 1.15)), -7, -.2); pon(0, masa(NO, Z('p01')+.1, 70, .004, .3, (.9, 1.2)), -7, .2); pon(0, golpe(58, .7, 6, .8, 2500), -6); [pon(u, goma(.28, 300 + 50*(k % 3)), -12, .3*(-1)**k) for k, u in enumerate(np.arange(.02, Z('p01') - .3, .42))]; pon(A('p02') - .02, aire(.24, 700, 6000, .6), -10); pon(A('p02') + .30, pop(480), -11); pon(F(1) + .02, ronca(.28), -9)
# 2. la funda del edredon
a, b, c, d, e, f = [A(p) for p in ('p03', 'p04', 'p05', 'p06', 'p07', 'p08')]
pon(a - .05, aire(.3, 300, 4000), -11); sec(a, b, P8, [(lambda m: pizz(m, .4), [57, _, 60, 64, _, 60, 62, 65], -11, 0), (lambda: plato(60), [_, X], -20, .3)]); [pon(u, tela(.22), -16, -.4) for u in np.arange(a + .25, b - .2, .34)]
q = I(3) + .55; sec(b, q, P8/2, [(caja_, [X, _], -19, 0)]); pon(b + .05, tela(.4), -10); pon(q - .22, tela(.40), -5); pon(q + .20, plaf(), -6); pon(q + .26, campana(88, 1.0), -11, 0); pon(q + .36, campana(93, .8), -13, .3)
pon(c, coro((50, 57, 62, 65), d - c + .1), -13, 0, 'musica'); [pon(u, fantasma(.9, int(m)), -13, p) for u, m, p in ((c + .35, 62, -.6), (c + .75, 65, .6), (c + 1.05, 60, 0))]; [pon(u, plaf(), -13, rng.uniform(-.8, .8)) for u in np.arange(c + .5, d - .1, .24)]
pon(d + .02, fantasma(.4, 67), -14, .2); pon(F(5) + .04, golpe(110, .25, 16, .5, 1400), -7); pon(F(5) + .10, borde(metal(45, .25), .01, .1), -13, 0, 'musica')
confeti(e - .02); triunfo(e, -3); pon(e, masa(NO_f, f - e + .15, 60, .02, .3, (.9, 1.2)), -11)
# 3. la cena
a, b, c, d, e, f, g = [A(p) for p in ('p08', 'p09', 'p10', 'p11', 'p12', 'p13', 'p14')]
sec(a, b, P8, [(lambda m: pizz(m, .3), [57, 58, 59, 60, 61, 62, 63, 64], -12, 0), (tecla, [X, X], -15, .3)]); pon(a + .1, campana(100, .3), -16, .2)
sec(b, c, NEG, [(lambda m: marimba(m, .8), [72, 76, 79, 84], -14, .2)]); pon(b + .03, campana(91, .6), -15)
pon(c, aire(.22, 400, 5000, .7), -10); pon(c + .20, pop(560), -9); pon(c + .20, coro((65, 69, 72), max(.3, d - c - .1)), -17, 0, 'musica')
pon(d - .02, golpe(46, .7, 6, .6, 1200), -8); pon(F(10) + .02, borde(metal(38, .35), .01, .1), -13, 0, 'musica')
pon(e, golpe(70, .3, 12, .6, 1500), -9); [pon(e + .04 + .055*k, hueso(), -11 - k, rng.uniform(-.4, .6)) for k in range(7)]; [pon(u, grillo(), -15, .5*(-1)**k) for k, u in enumerate(np.arange(e + .30, f - .2, .40))]; pon(e + .68, pop(700, .06), -13, .2)
confeti(f - .02); triunfo(f); pon(f, masa(SO_f, g - f + .15, 60, .02, .3, (.85, 1.1)), -11); [pon(u, plaf(), -18, rng.uniform(-.8, .8)) for u in np.arange(f + .2, g, .16)]
# 4. a dormir
a, b, c, d, e, f = [A(p) for p in ('p14', 'p15', 'p16', 'p17', 'p18', 'p19')]
sec(a, b, NEG, [(lambda m: marimba(m, .9), [76, 72, 67, 64], -13, 0), (lambda m: pizz(m, .5), [48, 43], -14, 0)]); pon(a + .25, tono(tela(.7), .6), -14)
pon(b, coro((53, 60, 65, 69), c - b), -15, 0, 'musica'); [(pon(u, ronca(.42), -7, p), pon(u + .46, silba(.38), -12, p)) for u, p in ((b + .10, 0), (b + 1.0, -.2)) if u + .8 < c + .2]; [pon(u, ronca(.42), -15, rng.uniform(-.9, .9)) for u in np.arange(F(13) - .1, c - .2, .12)]
tension(c, d, (57, 58), -19); [pon(u, tecla(), -12, .4) for u in np.arange(c + .04, d - .02, .062)]; pon(c, fil(ruido(d - c), 300, 1100)*.10, -8)
pon(d + .02, golpe(46, .7, 6, .6, 1200), -9); pon(F(15) + .02, tela(.26), -5); pon(F(15) + .10, goma(.2, 340), -14)
confeti(e - .02); triunfo(e); pon(e, masa(SO_f, f - e + .15, 70, .02, .3, (.85, 1.1)), -11); [pon(u, plaf(), -15, rng.uniform(-.8, .8)) for u in np.arange(e + .1, f, .19)]
# 5. el perro
a, b, c, d = [A(p) for p in ('p19', 'p20', 'p21', 'p22')]; q = b - .62
sec(a, q, P8/2, [(lambda: timbal(62), [X, _, X, X], -11, 0), (lambda m: metal(m, P8*.9), [45, 45, 46, 45, 48, 47, 46, 45], -19, 0)]); [pon(u, golpe(90, .12, 26, .7, 1200), -17 + 9*(u - a)/(q - a), 0) for u in np.arange(a, q, .125)]; [pon(u, jadeo(), -17 + 6*(u - a)/(q - a), .1) for u in np.arange(a + .1, q, .24)]; pon(a + .06, ladrido(), -8, .1); pon(q, masa(SO_a + NO_a, b - q + .05, 60, .04, .05, (.9, 1.2)), -8); pon(q, borde(cae(.62, 700, 1500), .03, .03), -13); pon(q - .02, ladrido(1.1), -7)
pon(b + .02, golpe(38, 1.0, 4, .7, 900), -3); pon(b + .05, muelle(170, .6, 6), -8); pon(b + .08, plaf(), -6); [pon(b + .12 + .07*k, golpe(rng.uniform(90, 130), .14, 26, .6, 1600), -10, (-.6, .6, -.5)[k]) for k in range(3)]; u = F(18) + .05; pon(u, ronca(.42), -6); pon(u + .44, silba(.3), -12)
confeti(c - .02); triunfo(c); pon(F(19) + .04, ladrido(1.05), -7); pon(F(19) + .26, ladrido(1.15), -8); pon(c + .3, coro((65, 69, 72, 77), .9), -15, 0, 'musica')
# 6. quien lo saca: enlaza con el primer segundo
q = FIN - .46; sec(d + .05, q, NEG, [(lambda m: pizz(m, .45), [45, 57, 48, 59], -13, 0)]); pon(d + .1, ronca(.4), -13); pon(d + .1 + .9, ronca(.4), -13); pon(q, tela(.30), -8); pon(q + .10, goma(.34, 280), -10); z = .34; pon(FIN - z, masa(SO, z, 60, .3, .004, (.9, 1.15)), -7, -.2); pon(FIN - z, masa(NO, z, 60, .3, .004, (.9, 1.2)), -7, .2)
mezcla()
