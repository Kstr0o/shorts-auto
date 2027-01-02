# Musica y efectos de los perros contra los gatos. Deja voz/mezcla.flac
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from sintes import *; from sintes import _
PE, GA, PE_a, GA_a, PE_f, GA_f = gritos('perro', 0), gritos('gato', 0), gritos('perro', 1), gritos('gato', 1), gritos('perro', 2), gritos('gato', 2); P8 = NEG/2
def rasga(d=.22): t = ej(d)/d; return fil(ruido(d), 700, 5200)*(.35 + .65*(rng.random(len(t)//90 + 1).repeat(90)[:len(t)] > .45))*np.sin(np.pi*t)**.6*.6       # carton que se rompe
def patitas(a, b, n, db): [pon(u, golpe(rng.uniform(300, 520), .04, 90, .9, 4200), db, rng.uniform(-.8, .8)) for u in np.arange(a, b, 1/n)]
def triste(m, d): t = ej(d); return borde(fil(sum(np.sin(2*np.pi*nota(m)*h*t + .9*np.sin(2*np.pi*5.5*t))/h for h in range(1, 7)), 200, 4200)*.20, .10, .10)       # violin
# 1. has dicho paseo
GU = lee('gancho_perro_g1_20'); a, b, c, d, e = [A(p) for p in ('p02', 'p03', 'p04', 'p05', 'p06')]
def ladea(t, m): pon(t, tono(goma(.13, m), 1.3), -9); [pon(t + .004*k, crujido(.06), -17, rng.uniform(-.9, .9)) for k in range(14)]; pon(t, pizz(m//12, .3), -13, 0, 'musica')       # mil cuellos a la vez
pon(0, golpe(62, .5, 8, .7, 2000), -8); pon(0, campana(91, .5), -17); ladea(.34, 560); ladea(I(1) + .04, 700); pon(a - .05, aire(.30, 400, 5000), -12); pon(a, cuerdas((52, 53, 58), b - a + .05, 1700), -16, 0, 'musica'); [pon(a + .05 + .1*k, golpe(70, .10, 30, .5, 900), -16 + 1.2*k) for k in range(int((b - a)/.1))]
for k, u in enumerate([W(2, n) for n in (0, 1, 2)]): pon(u, golpe(64 - 6*k, .5, 9, .8, 2200), -7 + 1.5*k); pon(u - .06, aire(.18, 500, 5000), -13)
pon(b, masa(PE + PE_f, c - b + .10, 90, .01, .05, (.85, 1.25)), -14); [pon(u, golpe(rng.uniform(60, 120), .12, 30, .7, 1800), -11, rng.uniform(-.8, .8)) for u in np.arange(b, c, .045)]; sec(b, c, P8, [(lambda: timbal(66), [X, X, _, X], -9, 0), (lambda m: metal(m, P8*.9), [52, _, 55, 57], -15, .2)])
pon(c - .02, golpe(48, .8, 6, .8, 2200), -4); pon(c, GU, -9); pon(c, masa(PE_f, d - c + .05, 90, .01, .05, (.85, 1.3)), -7); [pon(u, golpe(rng.uniform(60, 120), .12, 30, .7, 1800), -11, rng.uniform(-.8, .8)) for u in np.arange(c, d, .05)]; c, d, e = d, e, A('p07')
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
# 6. se duermen... y levantan la cabeza los mil: enlaza con el primer segundo
q = A('p20'); pon(q, aire(.25, 200, 1500, .6), -14); pon(FIN - .25, campana(96, .25), -12); [pon(FIN - .24 + .008*k, pop(rng.uniform(380, 700), .05), -17, rng.uniform(-.9, .9)) for k in range(22)]
mezcla()
