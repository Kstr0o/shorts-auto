# Musica y efectos de los perros contra los gatos. Deja voz/mezcla.flac
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from sintes import *; from sintes import _
PE, GA, PE_a, GA_a, PE_f, GA_f = gritos('perro', 0), gritos('gato', 0), gritos('perro', 1), gritos('gato', 1), gritos('perro', 2), gritos('gato', 2); P8 = NEG/2
def sorbo(d=.36, a=260, b=820): t = ej(d)/d; x = np.sin(2*np.pi*np.cumsum(a + (b - a)*t**1.6)/R)*(.55 + .45*np.sin(2*np.pi*31*t*d))*.35 + fil(ruido(d), 500, 3800)*(.5 + .5*np.sin(2*np.pi*31*t*d))*.45; return x*np.sin(np.pi*np.minimum(1, t))**.7*.8       # lenguetazo
def rasga(d=.22): t = ej(d)/d; return fil(ruido(d), 700, 5200)*(.35 + .65*(rng.random(len(t)//90 + 1).repeat(90)[:len(t)] > .45))*np.sin(np.pi*t)**.6*.6       # carton que se rompe
def patitas(a, b, n, db): [pon(u, golpe(rng.uniform(300, 520), .04, 90, .9, 4200), db, rng.uniform(-.8, .8)) for u in np.arange(a, b, 1/n)]
def triste(m, d): t = ej(d); return borde(fil(sum(np.sin(2*np.pi*nota(m)*h*t + .9*np.sin(2*np.pi*5.5*t))/h for h in range(1, 7)), 200, 4200)*.20, .10, .10)       # violin
# 1. el lenguetazo
sec(0, A('p03'), P8, [(lambda: timbal(66), [X, _, _, X, X, _, X, _], -9, 0), (lambda: timbal(92), [_, X, _, _, _, X, _, X], -13, .3), (palma, [_, _, X, _], -14, -.3), (lambda m: metal(m, P8*1.8), [45, _, _, 45, 48, _, 47, _], -17, -.3), (lambda m: marimba(m, .3), [69, _, 69, 72, _, 72, 71, _], -18, .3)])
pon(0, masa(PE, Z('p01')+.1, 60, .004, .3, (.85, 1.2)), -8, -.2); pon(0, masa(GA, Z('p01')+.1, 60, .004, .3, (.9, 1.2)), -8, .2); pon(0, golpe(58, .7, 6, .8, 2500), -6); pon(0, sorbo(.30, 420, 760), -5); [pon((k - .62)/1.55, sorbo(), -5, 0) for k in range(1, 4) if (k - .62)/1.55 < A('p03') - .2]; pon(A('p02') - .02, aire(.24, 700, 6000, .6), -10)
# 2. saludar
a, b, c, d, e = [A(p) for p in ('p03', 'p04', 'p05', 'p06', 'p07')]
pon(a - .05, aire(.3, 300, 4000), -11); pon(a + .02, np.concatenate([campana(88, .35), campana(84, .8)]), -12); pon(a + .1, golpe(95, .3, 12, .8, 1500), -9, -.2); [pon(a + .25 + .09*k, campana(m, .2), -20, .3) for k, m in enumerate((103, 100, 105, 101))]; sec(a + .1, b, P8, [(lambda m: pizz(m, .4), [60, _, 67, _, 64, _, 67, _], -12, 0), (lambda m: marimba(m, .4), [84, _, 88, _, 91, 88, _, 84], -16, .2)])
pon(b - .10, masa(PE, c - b + .12, 90, .02, .05, (.8, 1.25)), -10); [pon(b + .1 + .052*k, golpe(rng.uniform(65, 130), .12, 30, .7, 1800), -10, rng.uniform(-.8, .8)) for k in range(int((c - b - .2)/.052))]; sec(b, c, P8, [(lambda: timbal(70), [X, X, _, X], -10, 0), (lambda m: metal(m, P8*.9), [52, _, 55, 57], -16, .2)]); [pon(u, sorbo(.28), -11, .2) for u in (b + .9, b + 1.5)]
pon(c + .02, campana(84, .8), -18); [pon(u, grillo(), -17, .5*(-1)**k) for k, u in enumerate(np.arange(c + .05, I(4) - .1, .3))]; [pon(c + .12 + .5*k, fil(golpe(900 - 180*(k % 2), .05, 70, .5, 4000), 300), -15, -.3) for k in range(4) if c + .5*k < d - .3]; pon(F(4) + .04, np.concatenate([borde(metal(m, .16), .01, .05) for m in (52, 51)]), -13, 0, 'musica')
confeti(d - .02); triunfo(d, -3); pon(d, masa(PE_f, e - d + .15, 60, .02, .3, (.85, 1.2)), -11)
# 3. la caja
a, b, c, d, e = [A(p) for p in ('p07', 'p08', 'p09', 'p10', 'p11')]
pon(a + .16, golpe(80, .35, 11, .8, 1600), -6); pon(a + .2, crujido(.25), -12); sec(a + .25, b, NEG, [(lambda m: pizz(m, .4), [57, 60, 64, 60], -13, 0), (lambda m: marimba(m, .5), [_, 76, _, 79], -16, .2)])
[pon(b + .07*k, rasga(rng.uniform(.14, .26)), -8 - .5*k, rng.uniform(-.6, .6)) for k in range(7)]; pon(b, masa(PE, I(7) - b, 40, .01, .08, (.7, .95)), -11); [pon(I(7) - .1 + .11*k, crujido(.10), -17, rng.uniform(-.7, .7)) for k in range(4)]; pon(F(7) + .02, pop(300, .1), -11)
q = I(8) - .12; sec(c, q, P8, [(lambda: timbal(74), [X, X, X, X], -12, 0), (lambda m: pizz(m, .3), [60, 62, 64, 65, 67, 69, 71, 72], -11, 0)]); n = int((q - c)/.055); [pon(c + .055*k, pop(300 + 14*k, .07), -13, rng.uniform(-.5, .5)) for k in range(n)]; pon(c, masa(GA, q - c + .05, 70, .03, .06, (.9, 1.3)), -11); pon(c, aire(q - c, 400, 5000, .85), -12); pon(q + .02, plaf(), -10); pon(F(8) + .05, campana(91, .5), -15)
confeti(d - .02); triunfo(d, 0); pon(d, masa(GA_f, e - d + .15, 60, .02, .3, (.9, 1.2)), -11)
# 4. el pollo
a, b, c, d, e, f = [A(p) for p in ('p11', 'p12', 'p13', 'p14', 'p15', 'p16')]
pon(a, coro((65, 69, 72, 77), b - a + .1), -12, 0, 'musica'); [pon(a + .04 + .06*k, campana(m, .8), -18, .2*(-1)**k) for k, m in enumerate((84, 88, 91, 96, 100))]
v = (b - .02, I(11) - .1); [pon(v[0] + (v[1] - v[0])*k/4, triste(m, (v[1] - v[0])/4 + .06), -11, 0, 'musica') for k, m in enumerate((76, 75, 72, 69))]; pon(b + .1, masa(PE_a, v[1] - b, 25, .15, .3, (1.15, 1.5)), -17)
sec(c + .1, d, P8, [(lambda m: pizz(m, .35), [48, _, 51, _, 50, _, 53, _], -13, 0)]); [pon(u, goma(.16, 240 + 30*k), -18, .5) for k, u in enumerate(np.arange(I(11) + .25, d - .15, .22))]
pon(d, aire(.18, 500, 5000, .7), -10); pon(d + .16, plaf(), -11); pon(F(12) + .02, campana(96, .6), -13, .2); confeti(e - .02); triunfo(e, 2); pon(e, masa(GA_f, f - e + .15, 60, .02, .3, (.9, 1.2)), -11)
# 5. el bebe
a, b, c, d, e = [A(p) for p in ('p16', 'p17', 'p18', 'p19', 'p20')]
sec(a, b, P8, [(lambda: timbal(58), [X, _, X, _], -10, 0), (lambda m: metal(m, P8*1.6), [41, _, 42, _], -14, -.2)]); pon(a, masa(PE_a + GA_a, b - a, 50, .05, .3, (.9, 1.3)), -14); patitas(a + .1, b, 9, -14); [pon(u, goma(.10, 620), -19, 0) for u in np.arange(a + .1, b, .262)]
pon(b, pop(620, .1), -11); pon(F(15) + .04, borde(metal(45, .35), .01, .1), -11, 0, 'musica'); pon(F(15) + .10, masa(PE_f, max(.3, c - F(15) - .05), 25, .02, .15, (.9, 1.2)), -14, -.3); sec(b + .05, I(15) - .05, NEG, [(lambda m: marimba(m, .6), [84, 88], -15, 0)])
confeti(c - .02); triunfo(c, 3); [pon(u, goma(.24, 300 + 60*(k % 2)), -12, .4*(-1)**k) for k, u in enumerate(np.arange(c + .1, d - .15, .26))]; pon(c, masa(PE_f + GA_f, d - c + .1, 40, .02, .3, (.9, 1.2)), -15)
[pon(d + .03 + .16*k, campana(m, .7), -15, .2*(-1)**k) for k, m in enumerate((91, 88, 84, 88, 91, 86)) if d + .16*k < e]; pon(d + .5, pop(700, .06), -14, .4); pon(d + .56, pop(760, .06), -14, -.4)
# 6. otra vez la lengua: enlaza con el primer segundo
q = FIN - .36; pon(q, tono(aire(.2, 700, 6000, .6), 1.), -10); pon(q + .02, sorbo(.33, 220, 420), -5); z = .30; pon(FIN - z, masa(PE, z, 50, .26, .004, (.85, 1.2)), -8, -.2); pon(FIN - z, masa(GA, z, 50, .26, .004, (.9, 1.2)), -8, .2)
mezcla()
