# Musica y efectos de los zombis contra los fantasmas. Deja voz/mezcla.flac
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from sintes import *; from sintes import _
ZO, FA, ZO_a, FA_a, ZO_f, FA_f = gritos('zombi', 0), gritos('fantasma', 0), gritos('zombi', 1), gritos('fantasma', 1), gritos('zombi', 2), gritos('fantasma', 2); P8 = NEG/2
def theremin(ms, d):       # voz de fantasma: desliza de una nota a otra con mucho temblor
    t = ej(d); m = np.interp(t, np.linspace(0, d, len(ms)), ms); f = nota(m)*(1 + .018*np.sin(2*np.pi*5.6*t)); q = 2*np.pi*np.cumsum(f)/R; return borde(fil(np.sin(q) + .22*np.sin(2*q) + .08*np.sin(3*q), 120, 3200)*.38, .08, .15)
def organo(ms, d): t = ej(d); return borde(fil(sum(g*np.sin(2*np.pi*nota(m)*h*t) for m in ms for h, g in ((1, 1), (2, .6), (3, .35), (4, .25), (6, .12)))/len(ms)*.35, 60, 4500), .012, .06)
def grunido(d=.5, f0=72): t = ej(d)/d; f = f0*(1 + .35*np.sin(np.pi*t))*(1 + .05*np.sin(2*np.pi*31*t*d)); q = 2*np.pi*np.cumsum(f)/R; return borde(fil(np.tanh(3*(np.sin(q) + .6*np.sin(2*q) + .4*np.sin(5*q))) + .25*ruido(d), 90, 1700)*np.sin(np.pi*t)**.7*.5, .01, .05)
def eructo(d=.42): t = ej(d)/d; f = 105 - 34*t + 9*np.sin(2*np.pi*38*t*d); q = 2*np.pi*np.cumsum(f)/R; x = np.tanh(5*(np.sin(q) + .7*np.sin(3*q)))*(.7 + .3*np.sign(np.sin(2*np.pi*46*t*d))) + .5*ruido(d); return borde(fil(x, 140, 1500)*np.minimum(1, t*9)*(1 - t)**.45, .005, .05)
def tela(d=.35): return aire(d, 250, 3800, .45)
def hueso(): return marimba(int(rng.integers(74, 92)), .12)*.8 + golpe(420, .12, 60, .5, 5000)*.4
def chirrido(d=.8): t = ej(d)/d; f = 420 + 190*np.sin(2*np.pi*1.1*t) + 40*np.sin(2*np.pi*17*t*d); return borde(fil(np.tanh(4*np.sin(2*np.pi*np.cumsum(f)/R))*(.5 + .5*np.sign(np.sin(2*np.pi*34*t*d))), 500, 3800)*.22, .05, .1)
BAJO = [40, _, 40, 43, _, 40, 38, 39]
def noche(t0, t1, db=0.): sec(t0, t1, P8, [(lambda m: pizz(m, .35), BAJO, -11, 0), (lambda m: organo((m, m + 7), P8*.5), [_, _, 64, _, _, _, 63, _], -22, .35), (lambda: plato(60), [_, X], -22, .3), (palma, [_, _, _, _, X, _, _, _], -18, -.3)], db)
# 1. contra el cristal
def cristalazo(): return golpe(210, .25, 20, .6, 5200) + .5*np.pad(campana(74, .2), (0, int(.05*R)))[:int(.25*R)]
a, b, c, d, e, f = [A(p) for p in ('p02', 'p06', 'p21', 'p04', 'p07', 'p08')]
pon(0, cristalazo(), -2); [pon(u, cristalazo(), -8) for u in np.arange(.35, a - .05, .349)]; pon(.06, chirrido(a - .05), -12); [pon(u, grunido(.34, 84 + 9*(k % 3)), -12) for k, u in enumerate(np.arange(.15, a, .35))]; sec(0, a, P8, [(lambda m: pizz(m, .35), BAJO, -13, 0)])
pon(a - .04, aire(.34, 300, 5000), -9); pon(a + .05, masa(ZO + ZO_a, b - a, 70, .1, .05, (.7, .95)), -9); [pon(u, golpe(rng.uniform(55, 80), .2, 18, .7, 1300), -7, .2) for u in np.arange(a + .1, b, .16)]; pon(a + .05, organo((40, 47, 52), b - a), -15, 0, 'musica')
pon(b + .02, theremin((60, 72), .26), -12, -.3); pon(b + .14, pop(520), -9, -.3); q = W(2, -1); pon(q + .02, campana(95, .5), -13, -.1); pon(F(2) + .05, grillo(), -15, .3)
q = F(3) - .02; pon(q, crujido(.16), -3); pon(q, golpe(70, .4, 10, .8, 2600), -3); pon(q + .10, muelle(190, .6, 7), -9); pon(q + .25, grillo(), -14, -.3)
pon(d + .22, aire(1.3, 350, 5200, .4), -4); pon(d + .22, theremin((64, 76, 84, 79), 1.3), -11, 0, 'musica'); [pon(u, theremin((int(m), int(m) + 7), .45), -18, p) for u, m, p in zip(np.arange(d + .3, e - .3, .16), (69, 72, 67, 74, 70, 76, 65, 72, 77, 70), (-.7, .6, -.3, .8, 0, -.8, .4, -.5, .7, 0))]; pon(F(4) - .10, campana(88, .8), -12)
confeti(e - .02); triunfo(e, -3); pon(e, masa(FA_f, f - e + .15, 60, .02, .3, (.95, 1.2)), -11)
# 3. el bocadillo
a, b, c, d, e = [A(p) for p in ('p08', 'p09', 'p10', 'p11', 'p12')]
noche(a, b); pon(a + .05, campana(79, .5), -16, .3)
q1, q2 = b + .30, b + .58; pon(b + .05, aire(.2, 500, 4000, .7), -13); pon(q1, pop(420, .1), -8); pon(q1 + .08, borde(cae(.24, 1500, 480), .01, .03), -11); pon(q2 - .02, plaf(), -6); pon(q2 + .10, plaf(), -12); pon(q2 + .2, borde(metal(45, .3), .01, .1), -15, 0, 'musica'); [pon(u, plaf(), -19, rng.uniform(-.8, .8)) for u in np.arange(b + .3, c - .05, .15)]; sec(q2 + .5, c, NEG, [(lambda m: pizz(m, .4), [52, 51, 50, 49], -13, 0)])
q = c + .50; [pon(u, crujido(.11), -7, .1*(-1)**k) for k, u in enumerate(np.arange(c + .02, q - .06, .12))]; pon(q - .02, eructo(.44), -2); pon(q, trueno(.5, 40, 220), -12); pon(F(8) + .05, campana(91, .6), -15, .2)
confeti(d - .02); triunfo(d); pon(d, masa(ZO_f, e - d + .15, 60, .02, .3, (.75, 1.0)), -11)
# 4. el susto
a, b, c, d, e, f = [A(p) for p in ('p12', 'p13', 'p14', 'p15', 'p16', 'p17')]
pon(a, cuerdas((45, 46, 52), b - a, 1100), -15, 0, 'musica'); sec(a, b, P8, [(lambda: timbal(58), [X, _, X, X], -13, 0)]); pon(a + .1, grunido(.4, 76), -13, .4)
pon(b + .02, grunido(.5, 96), -7); pon(b + .02, borde(metal(50, .45), .01, .1), -13, 0, 'musica'); q = b + .34; pon(q, hueso(), -6); pon(q + .02, pop(300, .1), -8); pon(q + .36, golpe(95, .2, 20, .6, 1500), -7, .2); pon(q + .36, hueso(), -11, .2); pon(q + .48, hueso(), -16, .3); sec(F(11) - .4, c, NEG, [(lambda m: pizz(m, .4), [50, 49], -14, 0)])
pon(I(12) - .35, aire(.34, 300, 5000, .9), -9); u = I(12) - .02; pon(u, cuerdas((62, 63, 68, 69, 75), .8, 4200), -5, 0, 'musica'); pon(u, golpe(44, .8, 5, .7, 1600), -3); pon(u, theremin((86, 90, 84), .8), -12, 0, 'musica'); pon(u, masa(FA_a, .9, 30, .01, .3, (1., 1.25)), -13)
pon(d, masa(ZO_a, .5, 50, .02, .3, (.75, 1.05)), -11); [pon(u, hueso(), -9 - 5*(u - d), np.clip(rng.uniform(-.3, .9), -1, 1)) for u in np.arange(d + .06, e, .035)]; [pon(u, golpe(rng.uniform(80, 140), .14, 26, .6, 1600), -11, rng.uniform(-.2, .9)) for u in np.arange(d + .30, e + .1, .07)]
confeti(e - .02); triunfo(e, -3); pon(e, masa(FA_f, f - e + .15, 60, .02, .3, (.95, 1.2)), -11)
# 5. la madre
a, b, c, d = [A(p) for p in ('p17', 'p18', 'p19', 'p20')]
pon(a, cuerdas((40, 41), b - a, 900), -14, 0, 'musica'); [pon(a + k/3.8, golpe(50, .4, 9, .6, 1300), -7 + 5*min(1, k/3.8/(b - a)), .15*(-1)**k) for k in range(int((b - a)*3.8) + 1)]; pon(a + .1, masa(FA_a, b - a, 40, .2, .15, (.95, 1.2)), -13, -.3); pon(a + .1, masa(ZO_a, b - a, 40, .2, .15, (.75, 1.)), -13, .3)
pon(b, golpe(46, .5, 8, .6, 1500), -7); [pon(u, tela(.20), -8, -.2*(-1)**k) for k, u in enumerate(np.arange(b + .05, c - .1, .13))]; sec(b, c, P8/2, [(lambda: timbal(72), [X, _, X, X], -15, 0)]); pon(b + .1, theremin((74, 70, 75, 69), c - b - .15), -17, -.4, 'musica')
confeti(c - .02); triunfo(c); pon(c + .3, coro((65, 69, 72, 77), .9), -15, 0, 'musica'); [pon(u, pop(rng.uniform(700, 1300), .05), -19, rng.uniform(0, .9)) for u in np.arange(c + .1, d, .07)]
# 6. a la salida, otra vez el cristal: enlaza con el primer segundo
q = A('p22'); sec(d + .02, q, NEG, [(lambda m: pizz(m, .45), [40, 52, 43, 51], -12, 0)]); [pon(u, golpe(95, .10, 32, .6, 1500), -10, .15*(-1)**k) for k, u in enumerate(np.arange(d + .08, q - .05, .31))]; pon(q, golpe(130, .2, 16, .7, 4000), -5)
mezcla()
