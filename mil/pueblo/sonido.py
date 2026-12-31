# Musica y efectos del pueblo contra la ciudad. Deja voz/mezcla.flac
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from sintes import *; from sintes import _
PU, CI, PU_f, CI_f = gritos('paisano', 0), gritos('urbano', 0), gritos('paisano', 2), gritos('urbano', 2); P8 = NEG/2
def cloc(d=.13, f=760): t = ej(d); s = np.sin(2*np.pi*np.cumsum(f*(1 + .35*np.sin(np.pi*t/d)))/R); return fil(np.tanh(4*s*(1 + .8*np.sin(2*np.pi*58*t)))*.35, 450, 4200)*np.sin(np.pi*t/d)**.7       # gallina
def cocorico(d=.62): t = ej(d)/d; f = np.interp(t, [0, .18, .24, .55, .8, 1], [620, 700, 940, 1180, 1100, 700]); s = np.sin(2*np.pi*np.cumsum(f)/R*1.); return fil(np.tanh(3*s*(1 + .5*np.sin(2*np.pi*70*t*d)))*.35, 500, 5000)*np.interp(t, [0, .05, .20, .23, .9, 1], [0, 1, .5, 1, .8, 0])
def pito(d=.35, m=69, k=1.): t = ej(d); return borde(fil(sum(np.sign(np.sin(2*np.pi*nota(m)*h*t)) for h in (1, 1.26)), 250, 2400)*.22*k, .008, .04)       # bocina
def motor(d, f=11, tono_=70): t = ej(d); p = (t*f) % 1; return np.tanh(3*(np.sin(2*np.pi*tono_*t)*np.exp(-p*7) + .5*fil(ruido(d), 60, 700)*np.exp(-p*10)*2))*.45       # tractor: pof pof pof
def candado(): return (golpe(210, .16, 26, .8, 4500) + np.pad(campana(91, .14)*.6 + fil(ruido(.14), 2500, 9000)*env(ej(.14), .001, 60)*.7, (0, int(.16*R) - int(.14*R))))
def ronca(d): t = ej(d)/d; return fil(ruido(d), 90, 900)*(.55 + .45*np.sign(np.sin(2*np.pi*27*t*d)))*np.sin(np.pi*np.minimum(1, t*1.4))*.5
def paloma(): t = ej(.55); return np.sin(2*np.pi*np.cumsum(330 + 60*np.sin(2*np.pi*1.8*t) + 14*np.sign(np.sin(2*np.pi*24*t)))/R)*np.sin(np.pi*t/.55)**.6*.5
def viento(d): t = ej(d); x = fil(ruido(d), 250, 900); return x/x.std()*.12*(.6 + .4*np.sin(2*np.pi*.7*t))
def tension(a, b, m=(45, 46), db=-14): pon(a, borde(cuerdas(m, b - a, 1100), .2, .1), db, 0, 'musica')
rng2 = np.random.default_rng(4); ladr = lambda a, b, n, db: [pon(rng2.uniform(a, b), pito(rng2.uniform(.08, .5), int(rng2.choice([64, 66, 68, 69, 71, 73]))), db + rng2.uniform(-5, 0), rng2.uniform(-.9, .9)) for _k in range(n)]
# 1. la gallina en la cabeza
sec(0, A('p03'), P8, [(lambda: timbal(66), [X, _, _, X, X, _, X, _], -9, 0), (lambda: timbal(92), [_, X, _, _, _, X, _, X], -13, .3), (palma, [_, _, X, _], -14, -.3), (lambda m: pizz(m, .3), [57, 64, 69, 64, 57, 64, 71, 64], -13, .2), (lambda m: metal(m, P8*1.8), [45, _, _, 45, 48, _, 47, _], -18, -.3)])
pon(0, masa(PU, Z('p01')+.1, 70, .004, .3, (.9, 1.15)), -7, -.2); pon(0, masa(CI, Z('p01')+.1, 70, .004, .3, (.9, 1.15)), -7, .2); pon(0, golpe(58, .7, 6, .8, 2500), -6); pon(.0, cocorico(), -6, .3); [pon(u, cloc(.11, rng.uniform(700, 860)), -8, .3) for u in np.arange(.70, Z('p01') - .1, .24)]; pon(A('p02')-.02, aire(.24, 700, 6000, .6), -10); pon(I(1) - .16, cloc(.16, 700), -8, .3); pon(F(1) + .03, cloc(.12, 780), -8, .3)
# 2. aparcar
a, b, c, d, e, f = [A(p) for p in ('p03', 'p04', 'p05', 'p06', 'p07', 'p08')]
pon(a - .05, aire(.3, 300, 4000), -11); sec(a, b, P8, [(lambda m: pizz(m, .4), [45, _, 45, 48, _, 45, 50, 51], -10, 0), (caja_, [_, X], -18, 0)]); pon(a, motor(b - a, 13, 62), -12, -.4); pon(a + .15, pito(.12), -14, .4); pon(a + .33, pito(.30), -14, .4)
sec(b, c, P8/2, [(tecla, [X, _], -16, .3), (lambda m: pizz(m, .2), [57, 58, 57, 58, 59, 60, 59, 60], -13, 0)]); ladr(b, c - .2, 16, -15); pon(b, motor(c - b, 34, 90)*.6, -17)
ladr(c, d - .1, 9, -20); tension(c, d - .1, (45, 51), -17); pon(c + .02, goma(.22, 500), -14, 0)
sec(d, e, NEG, [(lambda m: pizz(m, .5), [52, 59, 57, 59], -12, 0)]); pon(d, motor(e - d, 10, 58)*np.linspace(.5, 1, int((e - d)*R)), -7)
pon(e - .16, borde(cae(.40, 1300, 300), .02, .02), -14); q = e + .26; pon(q, golpe(46, .8, 5, .8, 1600), -4); pon(q, crujido(), -9); [pon(q + .05 + .06*k, crujido(.12), -14 - 2*k, .3*(-1)**k) for k in range(4)]; [pon(F(6) + .06 + .10*k, palma(), -10, .2*(-1)**k) for k in range(2)]
confeti(f - .02); triunfo(f); pon(f, masa(PU_f, A('p09') - f + .15, 60, .02, .3, (.85, 1.1)), -11)
# 3. el pan
a, b, c, d, e, f = [A(p) for p in ('p09', 'p10', 'p11', 'p12', 'p13', 'p14')]
sec(a, b, P8, [(lambda m: pizz(m, .3), [57, 58, 59, 60, 61, 62, 63, 64], -12, 0), (tecla, [X, X], -16, .3)]); tension(a, b, (45, 52), -17); pon(a + .1, campana(88, .5), -15, 0)
sec(b, c, P8/2, [(lambda m: pizz(m, .2), [57, 57, 64, 57, 60, 57, 63, 57], -11, 0), (lambda: timbal(80), [X, _, _, X], -13, 0)]); pasos(b, c, 70, -14); [pon(u, aire(.18, 700, 6000, .3), -12, rng.uniform(-.7, .7)) for u in np.arange(b + .1, c - .1, .21)]
pon(c - .02, borde(metal(38, .5), .01, .2), -11, 0, 'musica'); sec(c + .3, d, NEG, [(lambda m: pizz(m, .5), [45, _, 44, _], -13, 0)]); q = I(10) + .10; pon(q, aire(.26, 300, 3500, .5), -7); [pon(q + .03 + .008*k, fil(ruido(.10), 300, 3000)*env(ej(.10), .004, 40), -15, rng.uniform(-.9, .9)) for k in range(26)]; pon(q + .24, borde(cuerdas((56, 57, 62), max(.4, d - q - .3), 2200), .01, .1), -13, 0, 'musica')
pon(d + .02, goma(.30, 620), -10, .1); pon(F(11) + .05, goma(.22, 520), -11, .1); sec(d + .1, e - .1, NEG, [(lambda m: marimba(m, .7), [60, 64, 67, 64], -17, .2)])
confeti(e - .02); triunfo(e, -3); pon(e, masa(CI_f, f - e + .15, 60, .02, .3, (.9, 1.15)), -11)
# 4. la puerta
a, b, c, d, e = [A(p) for p in ('p14', 'p15', 'p16', 'p17', 'p18')]
sec(a, b, NEG, [(lambda: timbal(62), [X, _, X, X], -11, 0)]); tension(a, b, (45, 52), -16); pon(a + .15, golpe(120, .3, 12, .6, 1500), -10, .4)
for k in range(7): q = I(14) + .22 + .19*k; pon(q, candado(), -5, -.15); pon(q, marimba(60 + k, .3), -14, 0, 'musica')
pon(I(14) + .22 + 1.2, borde(metal(57, .28), .01, .1), -14, 0, 'musica'); pon(b, viento(c - b), -20)
q = I(15); pon(c + .05, ronca(max(.4, q - c - .25)), -9, -.2); [pon(u, grillo(), -20, .5) for u in np.arange(c + .2, q - .2, .42)]; pon(q - .16, crujido(.14), -9, .2); pon(q - .12, aire(.20, 500, 6000, .8), -7); pon(q + .02, pop(480), -5, .2); pon(q, borde(cuerdas((45, 51, 57, 63), .5, 2600), .005, .2), -10, 0, 'musica'); [pon(q + .20 + .012*k, pop(rng.uniform(380, 700), .07), -17, rng.uniform(-.9, .9)) for k in range(20)]
confeti(d - .02); triunfo(d); pon(d, masa(PU_f, e - d + .15, 70, .02, .3, (.85, 1.1)), -11); [pon(u, plaf(), -16, rng.uniform(-.8, .8)) for u in np.arange(d + .15, e, .13)]
# 5. agosto, todos al pueblo; y en la ciudad, la paloma
a, b, c, d, e = [A(p) for p in ('p18', 'p19', 'p20', 'p21', 'p22')]
sec(a, c - .05, P8, [(lambda: timbal(66), [X, _, _, X, X, _, X, _], -9, 0), (palma, [_, _, X, _], -13, -.3), (lambda m: metal(m, P8*1.8), [57, _, 60, 57, 62, _, 60, 57], -17, .2)]); pasos(a, b, 60, -15); [pon(u, fil(ruido(.3), 200, 1400)*np.sin(np.pi*ej(.3)/.3)*.5, -15, rng.uniform(-.8, .8)) for u in np.arange(a, b, .22)]
pon(b, golpe(44, .8, 5, .8, 1500), -5); pon(b, masa(PU_f + CI_f, c - b, 80, .02, .05, (.85, 1.2)), -7)
pon(c, viento(d - c), -8); pon(c + .02, tono(paloma(), 1.), -13, 0); [pon(u, fil(ruido(.10), 1200, 5000)*np.sin(np.pi*ej(.10)/.10)*.3, -15, .5 - .6*(u - c)) for u in np.arange(c + .15, d - .1, .29)]
confeti(d - .02); triunfo(d); pon(F(19) + .10, paloma(), -7); pon(d + .3, coro((65, 69, 72, 77), .9), -15, 0, 'musica')
# 6. en septiembre, otra vez: enlaza con el primer segundo
q = FIN - .46; sec(e + .05, q, NEG, [(lambda m: pizz(m, .45), [45, 57, 48, 59], -13, 0)]); [pon(u, cloc(.10, rng.uniform(640, 760)), -11, -.2) for u in np.arange(e + .15, q - .1, .38)]; pon(q, aire(.40, 400, 5000, .6), -10); pon(q + .05, muelle(260, .35), -14); pon(FIN - .24, masa(PU, .24, 60, .22, .004, (.9, 1.15)), -7, -.2); pon(FIN - .24, masa(CI, .24, 60, .22, .004, (.9, 1.15)), -7, .2)
mezcla()
