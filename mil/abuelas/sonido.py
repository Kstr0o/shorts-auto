# Musica y efectos de las madres contra las abuelas. Deja voz/mezcla.flac
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from sintes import *; from sintes import _
MA, AB, MA_a, AB_a, MA_f, AB_f = gritos('madre', 0), gritos('abuela', 0), gritos('madre', 1), gritos('abuela', 1), gritos('madre', 2), gritos('abuela', 2); P8 = NEG/2
def loza(k=1.): return (campana(93, .22)*.5 + campana(98, .22)*.3 + np.pad(fil(ruido(.05), 2500, 9000)*env(ej(.05), .001, 60), (0, int(.22*R) - int(.05*R)))*.5)*k       # platos
def moneda(): return campana(100, .35)*.5 + np.pad(campana(105, .28)*.5, (int(.07*R), 0))[:int(.35*R)]
def aleteo(d): t = ej(d); return fil(ruido(d), 500, 5000)*(.5 + .5*np.sign(np.sin(2*np.pi*18*t)))*np.sin(np.pi*t/d)*.5
def tension(a, b, m=(45, 46), db=-14): pon(a, borde(cuerdas(m, b - a, 1100), .2, .1), db, 0, 'musica')
# 1. tirando del nieto
sec(0, A('p03'), P8, [(lambda: timbal(66), [X, _, _, X, X, _, X, _], -9, 0), (lambda: timbal(92), [_, X, _, _, _, X, _, X], -13, .3), (palma, [_, _, X, _], -14, -.3), (lambda m: metal(m, P8*1.8), [45, _, _, 45, 48, _, 47, _], -17, -.3), (lambda m: metal(m, P8*1.8), [52, _, _, 52, 55, _, 54, _], -19, .3)])
pon(0, masa(AB, Z('p02')+.1, 70, .004, .3, (.9, 1.2)), -5, -.2); pon(0, masa(MA, Z('p02')+.1, 70, .004, .3, (.85, 1.15)), -5, .2); pon(0, golpe(58, .7, 6, .8, 2500), -5); [pon(u, goma(.30, 300 + 60*(k % 3)), -11, .3*(-1)**k) for k, u in enumerate(np.arange(.03, Z('p02') - .3, .39))]; pon(A('p02')-.02, aire(.24, 700, 6000, .6), -10); pon(A('p02')+.2, pop(480), -11)
# 2. dar de comer
a, b, c, d, e, f = [A(p) for p in ('p03', 'p04', 'p05', 'p06', 'p07', 'p08')]
pon(a - .05, aire(.3, 300, 4000), -11); sec(a, b, P8, [(lambda m: pizz(m, .4), [57, _, 60, 64, _, 60, 62, 65], -10, 0), (lambda: plato(60), [_, X], -20, .3)]); pon(a + .2, loza(), -12, .4); pon(a + .5, loza(), -12, -.4)
q = W(3, 2) + .10; sec(b, c, NEG, [(lambda m: pizz(m, .5), [57, 60, 59, 55], -12, 0)]); pon(q, loza(1.4), -3, .1); pon(q, golpe(140, .15, 26, .5, 2500), -10); pon(q + .22, borde(metal(50, .16), .01, .05), -15, 0, 'musica'); pon(q + .42, borde(metal(44, .30), .01, .1), -14, 0, 'musica')
l = min(1.35, (d - c)*.72); sec(c + .1, d, P8/2, [(lambda: timbal(70), [X, _, X, X], -13, 0)]); [pon(c + .06 + l*u**.9, x, -10 - 3*rng.random(), rng.uniform(-.6, .6)) for u in np.linspace(0, 1, 26) for x in [(plaf, loza, pop)[rng.integers(0, 3)]()]]; pon(c + .1, borde(metal(45, l), .3, .1)*np.linspace(.2, 1, int(l*R)), -12, 0, 'musica'); pon(c + .1, borde(metal(52, l), .3, .1)*np.linspace(.2, 1, int(l*R)), -13, 0, 'musica'); pasos(c, d, 60, -17); pon(c + .3, masa(AB_f, d - c - .2, 40, .2, .1, (.9, 1.2)), -14); pon(c + .1 + l, campana(88, .8), -11)
sec(d, e - .1, NEG, [(lambda m: marimba(m, .8), [72, 76, 79, 76], -15, .2)]); [pon(d + .12 + .29*k, goma(.16, 380 + 40*(k % 2)), -15, 0) for k in range(int((e - d - .2)/.29))]
confeti(e - .02); triunfo(e, -3); pon(e, masa(AB_f, f - e + .15, 60, .02, .3, (.9, 1.2)), -12)
# 3. la chaqueta
a, b, c, d, e, f = [A(p) for p in ('p08', 'p09', 'p10', 'p11', 'p12', 'p13')]
sec(a, b, P8, [(lambda m: pizz(m, .3), [57, 58, 59, 60, 61, 62, 63, 64], -12, 0), (tecla, [X, X], -17, .3)]); [pon(u, aire(.22, 500, 4500, .3), -13, rng.uniform(-.7, .7)) for u in np.arange(a + .05, b - .1, .17)]; [pon(u, plaf(), -20, rng.uniform(-.7, .7)) for u in np.arange(a + .3, b, .31)]
tension(b, c, (57, 58), -18); pon(b + .02, golpe(52, .4, 9, .6, 1800), -9)
pon(c - .02, trueno(d - c, 28, 150)*np.linspace(.5, 1, int((d - c)*R)), -9); tension(c, d - .1, (38, 44, 50), -12); sec(c, d - .3, NEG*2, [(lambda: timbal(48), [X], -8, 0)]); pon(c, golpe(40, .9, 4, .8, 900), -4); [pon(c + .12 + .23*k, aire(.12, 900, 5000, .5), -18, .2*(-1)**k) for k in range(int((d - c - .4)/.23))]
q = I(10); pon(q - .24, aire(.24, 500, 6000, .85), -7); pon(q - .02, plaf(), -8, .2); pon(q + .02, campana(84, 1.1), -11, .1); pon(F(10) + .06, borde(metal(53, .15), .01, .05), -14, 0, 'musica'); pon(F(10) + .24, borde(metal(47, .3), .01, .12), -13, 0, 'musica')
confeti(e - .02); triunfo(e); pon(e, masa(MA_f, f - e + .15, 60, .02, .3, (.85, 1.15)), -11)
# 4. el dinero
a, b, c, d, e = [A(p) for p in ('p13', 'p14', 'p15', 'p16', 'p17')]; q = F(14) - .10
sec(a, b, NEG, [(lambda: timbal(62), [X, _, X, X], -12, 0)]); tension(a, b, (45, 52), -17); pon(a + .1, moneda(), -13, .3)
sec(b, c, NEG, [(lambda m: pizz(m, .5), [45, 52, 44, 51], -14, 0)]); [pon(b + .08 + .29*k, fil(ruido(.06), 1500, 6000)*env(ej(.06), .002, 60), -14, .2) for k in range(int((c - b - .2)/.29))]; pon(b + .42, aleteo(min(1.2, c - b - .5)), -13, .3); pon(b + .40, pop(700, .07), -10, .3)
sec(c, q, P8, [(lambda m: pizz(m, .35), [52, _, 55, _, 57, _, 58, _], -16, 0), (tecla, [X, _], -19, .3)]); pon(c + .3, fil(ruido(.25), 2500, 9000)*env(ej(.25), .02, 14), -13, .2)
pon(q, golpe(44, .9, 4, .8, 1400), -4); pon(q, borde(cuerdas((38, 44, 50, 56), d - q, 1700), .01, .08), -8, 0, 'musica')
confeti(d - .02); triunfo(d); pon(d, masa(AB_f, e - d + .15, 70, .02, .3, (.9, 1.2)), -11); [pon(d + .1 + .11*k, moneda(), -18, rng.uniform(-.7, .7)) for k in range(8)]; pon(d + .05, fil(ruido(e - d), 2500, 9000)*.10*np.linspace(1, .2, int((e - d)*R)), -10)
# 5. el nieto habla, se caen todas y sale el jamon
a, b, c, d, e, f = [A(p) for p in ('p17', 'p18', 'p19', 'p20', 'p21', 'p22')]
sec(a, b - .1, NEG, [(lambda: timbal(62), [X, _, X, X], -12, 0)]); pon(a + .1, goma(.14, 900), -20); pon(b - .3, borde(np.sin(2*np.pi*1900*ej(.22)), .05, .08)*.3, -19)       # el micro pita un poco
pon(c, golpe(36, 1.1, 3.4, .5, 700), -3); pon(c, borde(cuerdas((68, 69, 74), d - c, 2600), .01, .1), -15, 0, 'musica'); pon(c + .02, masa(AB_a, .5, 60, .02, .15, (.95, 1.25)), -5); [pon(c + .52 + .030*k, golpe(rng.uniform(80, 130), .14, 26, .7, 1600), -10 - .5*k, rng.uniform(-.8, .8)) for k in range(14)]; pon(d - .16, golpe(70, .3, 12, .8, 1500), -3)
pon(d, aire(.18, 500, 6000, .7), -9); pon(d + .14, pop(520), -6); pon(d + .14, coro((69, 73, 76), max(.3, e - d - .2)), -17, 0, 'musica')
confeti(e - .02); triunfo(e); pon(e + .3, coro((65, 69, 72, 77), .9), -15, 0, 'musica'); pon(e, masa(AB_f + MA_f, f - e + .15, 70, .02, .3, (.85, 1.2)), -11)
# 6. quien friega: enlaza con el primer segundo
q = W(20, 5); sec(f + .05, q, NEG, [(lambda m: pizz(m, .45), [45, 57, 48, 59], -13, 0)]); [pon(f + .10 + .31*k, tecla(), -9, -.3 + .15*k) for k in range(int((q - f - .15)/.31))]; pon(f + .1, loza(), -13, .5); pon(q - .04, golpe(120, .2, 18, .6, 2600), -9); pon(q + .05, aire(.35, 400, 6000, .5), -11); pon(q + .22, goma(.35, 300), -12); d = FIN - q - .20; pon(FIN - d, masa(AB, d, 60, d*.9, .004, (.9, 1.2)), -5, -.2); pon(FIN - d, masa(MA, d, 60, d*.9, .004, (.85, 1.15)), -5, .2); pon(FIN - d, trueno(d)*np.linspace(0, 1, int(d*R))**2, -3)
mezcla()
