# Musica y efectos del gimnasio contra el sofa. Deja voz/mezcla.flac
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from sintes import *; from sintes import _
CA, VA, CA_a, VA_a, CA_f, VA_f = gritos('cachas', 0), gritos('vago', 0), gritos('cachas', 1), gritos('vago', 1), gritos('cachas', 2), gritos('vago', 2); P8 = NEG/2
def hierro(k=1.): return campana(47, .5*k)*.6 + np.pad(golpe(150, .25, 18, .6, 4200)*.5, (0, max(0, int(.5*k*R) - int(.25*R))))[:int(.5*k*R)]
def claxon(m, d=.22): t = ej(d); return borde(fil(np.tanh(2.2*(np.sin(2*np.pi*nota(m)*t) + np.sin(2*np.pi*nota(m + 4)*t))), 300, 3800)*.5, .012, .05)
def maraca(): return fil(ruido(.05), 5000, 12000)*env(ej(.05), .008, 60)
def tiembla(d, f=300): t = ej(d); return goma(d, f)*(.5 + .5*np.sin(2*np.pi*17*t))
# 1. el sillon por los aires
sec(0, A('p03'), P8, [(lambda: timbal(66), [X, _, _, X, X, _, X, _], -9, 0), (lambda: timbal(92), [_, X, _, _, _, X, _, X], -13, .3), (palma, [_, _, X, _], -14, -.3), (lambda m: metal(m, P8*1.8), [43, _, _, 43, 46, _, 45, _], -17, -.3), (lambda m: metal(m, P8*1.8), [50, _, _, 50, 53, _, 52, _], -19, .3)])
pon(0, masa(CA, Z('p02')+.1, 80, .004, .3, (.8, 1.1)), -2, .1); pon(0, golpe(58, .7, 6, .8, 2500), -5); pon(.04, tiembla(.5, 260), -12, 0); [pon(u, crujido(), -8, -.1) for u in (.30, .95, 1.5, 2.05) if u < A('p03')]; pon(A('p02')-.02, aire(.24, 700, 6000, .6), -9); pon(A('p02')+.2, pop(480), -10, .2)
# 2. levantar peso
a, b, c, d, e, f = [A(p) for p in ('p03', 'p04', 'p05', 'p06', 'p07', 'p08')]
pon(a - .05, aire(.3, 300, 4000), -11); sec(a, c, NEG, [(bombo, [X], -9, 0)]); sec(a, c, P8, [(lambda m: sierra(m, P8*.8, 900), [33, 33, 45, 33, 33, 36, 33, 31], -13, 0), (lambda: plato(60), [_, X], -20, .3), (palma, [_, _, X, _], -17, -.2)]); [pon(q, hierro(), -9, .3) for q in np.arange(a + .15, b, .66)]
pon(b, golpe(50, .5, 8, .9, 2500), -5); pon(b + .02, hierro(1.2), -8, 0); [pon(b + u, claxon(m), -15, p) for u, m, p in ((.30, 62, -.5), (.62, 66, .5), (.80, 59, .1)) if b + u < c]; pon(b, masa(CA_f + CA, c - b + .1, 40, .05, .1, (.75, 1.0)), -13)
pon(c - .02, aire(.25, 500, 5000, .6), -12); sec(c, d - .1, NEG, [(lambda m: marimba(m, .8), [64, 67, 71, 69], -12, .2), (maraca, [X, X], -20, -.3)]); pon(c + .35, borde(cuerdas((57, 58), max(.3, d - c - .3), 1400), .2, .05), -16, 0, 'musica'); pon(c + .5, tiembla(max(.3, d - c - .55), 380), -13, .2)
pon(d - .04, golpe(46, .8, 5, .7, 1800), -6); pon(d, borde(cuerdas((38, 45, 50, 53), e - d, 1300), .05, .1), -9, 0, 'musica'); sec(d, e, P8/2, [(lambda: timbal(62), [X, X, X, X], -15, 0)]); pon(d + .1, tiembla(e - d - .15, 240), -10)
confeti(e - .02); triunfo(e, -3); pon(e, masa(CA_f, f - e + .15, 60, .02, .3, (.8, 1.1)), -12)
# 3. la escalera
a, b, c, d, e = [A(p) for p in ('p08', 'p09', 'p10', 'p11', 'p12')]
sec(a, b, P8, [(lambda m: pizz(m, .3), [57, 59, 61, 62, 64, 66, 68, 69], -14, 0), (tecla, [X, _], -15, .3)]); pon(a + .28, aire(.45, 250, 3500, .7), -8); pon(a + .7, borde(cuerdas((45, 52), max(.3, b - a - .7), 900), .1, .1), -14, 0, 'musica')
[pon(b + .08 + .13*k, muelle(150 + 40*(k % 3), .26, 11), -13, .3*(-1)**k) for k in range(int((c - b - .2)/.13))]; pon(b, borde(cuerdas((41, 48, 56), c - b, 900), .05, .1), -13, 0, 'musica'); pon(b, masa(CA_a, c - b, 50, .05, .1, (.75, 1.)), -14)
pon(c - .20, campana(88, 1.2), -11, -.2); pon(c - .05, campana(84, 1.2), -11, .2); sec(c, d, P8, [(lambda m: marimba(m, .6), [72, _, 76, 79, _, 81, 79, _, 74, _, 77, 81, _, 79, 77, _], -17, .1), (lambda m: pizz(m, .5), [48, _, _, 55, 50, _, _, 57], -17, 0), (maraca, [X, X, X, X], -24, -.3)]); pon(c, borde(trueno(d - c, 60, 220), .2, .2), -16)
confeti(d - .02); triunfo(d); pon(d, masa(VA_f, e - d + .15, 60, .02, .3, (.85, 1.15)), -5)
# 4. el bote
a, b, c, d, e, f = [A(p) for p in ('p12', 'p13', 'p14', 'p15', 'p16', 'p17')]; q = W(13, 1) + .20
sec(a, b, NEG, [(lambda: timbal(62), [X, _, X, X], -11, 0)]); pon(a, borde(cuerdas((45, 46), b - a, 1100), .3, .1), -16, 0, 'musica'); pon(a + .15, campana(96, .5), -16, .1)
[pon(b + .05 + .29*k, goma(.26, 330 + 60*(k % 3)), -10, .15*(-1)**k) for k in range(int((c - b - .1)/.29))]; pon(b, masa(CA_a, c - b, 40, .05, .1, (.7, .95)), -13); sec(b, c, P8/2, [(lambda: timbal(70), [X, _, X, X], -15, 0)]); pon(b, borde(cuerdas((38, 44, 50), c - b, 1100), .1, .05), -12, 0, 'musica')
pon(q - .06, tecla(), 2, .2); pon(q - .05, campana(98, .25), -14, .2); pon(q, pop(300, .14), -1, .2); pon(q, golpe(120, .2, 18, .7, 3000), -8, .2); pon(q + .05, cae(.55, 500, 1500), -16, .3); [pon(q + .5 + .07*k, plaf(), -15, p) for k, p in enumerate((-.5, .4, -.1))]
pon(F(14) - .02, crujido(.2), -1, -.2); pon(F(14) + .14, crujido(.14), -6, -.2)
confeti(e - .02); triunfo(e, 2); pon(e, masa(VA_f, f - e + .15, 70, .02, .3, (.85, 1.15)), -5)
# 5. los propositos
a, b, c, d, e = [A(p) for p in ('p17', 'p18', 'p19', 'p20', 'p21')]; q = W(16, 2)
sec(a, q, P8, [(lambda: timbal(66), [X, _, X, X], -11, 0)]); pon(q - .02, aire(.16, 400, 4000, .8), -9); pon(q + .10, golpe(54, .5, 9, .9, 2600), -4); pon(q + .12, campana(76, .8), -14)
sec(b, c, P8, [(lambda m: metal(m, P8*1.8), [48, _, 48, 52, 55, _, 55, 60], -13, -.2), (lambda m: metal(m, P8*1.8), [55, _, 55, 60, 64, _, 64, 67], -15, .2), (bombo, [X, _], -11, 0), (caja_, [_, X], -15, .1)]); pasos(b, c, 110, -13); pon(b, masa(CA + VA_f + CA_f, c - b, 80, .02, .06, (.8, 1.15)), -7)
pon(c, borde(fil(ruido(d - c), 160, 900), .25, .15)*(.55 + .45*np.sin(2*np.pi*.6*ej(d - c)))*.10, 1); [pon(c + .35 + .38*k, crujido(.10), -15, -.4 + .3*k) for k in range(4) if c + .35 + .38*k < d - .1]; pon(c + .9, grillo(), -17, .4); pon(c + 1.5, grillo(), -18, .4); pon(F(18) + .1, campana(57, 1.6), -16, -.3)
confeti(d - .02); triunfo(d, 2); pon(d + .3, coro((65, 69, 72, 77), .9), -15, 0, 'musica'); pon(d, masa(VA_f + CA_f, e - d + .15, 70, .02, .3, (.85, 1.15)), -7)
# 6. tan a gusto en el sofa hasta que llega el lunes, que enlaza con el primer segundo
q = W(20, 4) - .05; sec(e + .05, q, NEG, [(lambda m: marimba(m, .8), [64, 67, 71, 69], -14, .2)]); [pon(u, crujido(), -9, p) for u, p in ((e + .25, -.2), (e + .62, .2), (e + 1.0, -.2)) if u < q - .1]; pon(q, pop(520), -8, .1); pon(q + .02, aire(.3, 400, 6000, .5), -8); d = FIN - q - .15; g = FIN - d; pon(g, masa(CA, d, 70, d*.9, .004, (.8, 1.1)), -4); pon(g, trueno(d)*np.linspace(0, 1, int(d*R))**2, -3); pon(g, aire(d, 300, 5000, .97), -10); pon(g, tiembla(d, 240), -13)
mezcla()
