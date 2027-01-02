# Musica y efectos de los ninos contra los Reyes Magos. Deja voz/mezcla.flac
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from sintes import *; from sintes import _
NI, RE, NI_a, RE_a, NI_f, RE_f = gritos('nino', 0), gritos('rey', 0), gritos('nino', 1), gritos('rey', 1), gritos('nino', 2), gritos('rey', 2); P8 = NEG/2
def cascabel(d=.10): t = ej(d); return fil(sum(np.sin(2*np.pi*f*t + k) for k, f in enumerate((5200, 6100, 7300, 8400)))*.2 + ruido(d)*.15, 3500, 12000)*np.exp(-t*38)
def caja_musica(m, d=.7): f = nota(m); t = ej(d); return (np.sin(2*np.pi*f*t)*np.exp(-t*6) + .4*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*13) + .15*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*25))*.5
def ronquido(d=.5): t = ej(d)/d; return fil(ruido(d), 90, 800)*(.55 + .45*np.sign(np.sin(2*np.pi*25*t*d)))*np.sin(np.pi*np.minimum(1, t*1.3))*.45
def papelito(d=.3): t = ej(d)/d; return fil(ruido(d), 1800, 9000)*(.3 + .7*(rng.random(len(t)//260 + 1).repeat(260)[:len(t)] > .55))*np.sin(np.pi*t)**.5*.35
def clic(): return np.concatenate([golpe(1900, .03, 120, .8, 7000), np.zeros(int(.03*R)), golpe(1400, .04, 110, .8, 6000)])
def trote(a, b, db): [pon(u + d, golpe(520 - 90*i, .05, 75, .4, 3500), db, .15*(-1)**i) for u in np.arange(a, b, .30) for i, d in enumerate((0, .09, .16))]
MARCHA = [(lambda m: pizz(m, .4), [45, _, 52, _, 48, _, 52, _], -12, 0), (lambda m: marimba(m, .4), [69, _, 72, 76, _, 72, 71, _], -15, .2), (lambda: cascabel(), [X, _, X, X], -19, -.3)]
# 1. no grites
a, b, c, d = [A(p) for p in ('p02', 'p03', 'p04', 'p05')]; MMM = fil(lee('gancho_rey_g1_10'), 130, 900)       # el grito, con las manos en la boca
pon(.13, golpe(75, .5, 9, .9, 3500), -3); pon(.13, crujido(.14), -6); pon(.13, campana(103, .5), -12); pon(.14, cuerdas((64, 65, 71), a + .25, 3200), -11, 0, 'musica'); pon(a, MMM[:int((I(2) - a)*R)], -9); [pon(u, goma(.10, 900), -19) for u in np.arange(a + .05, I(2) - .1, .15)]
pon(a + .34, aire(.34, 300, 4000), -13); [pon(a + .50 + .21*k, caja_musica(m), -13, .2*(-1)**k) for k, m in enumerate((84, 79, 76, 79, 84, 83, 79, 76, 79, 83, 84, 79, 76, 79)) if a + .50 + .21*k < c - .1]; [pon(u, ronquido(.5), -13, .5*(-1)**k) for k, u in enumerate(np.arange(a + .55, c - .4, .52))]
pon(I(2) - .10, aire(.30, 900, 6000, .2), -15); g = c + .11; pon(c - .06, cae(.16, 1100, 600), -12); pon(g, golpe(90, .30, 14, .9, 3000), -6); pon(g, tono(goma(.46, 620), 1.35), -1); pon(g + .01, tono(goma(.44, 930), 1.35), -8)
# 2. que no te pillen
c, d, e, f = [A(p) for p in ('p05', 'p06', 'p07', 'p08')]
pon(c + .10, aire(.28, 300, 5000, .9), -8); pon(c + .26, golpe(60, .6, 7, .8, 1600), -6); pon(c + .26, cuerdas((52, 53, 59), I(3) - c + .25, 1800), -11, 0, 'musica'); h = F(3) + .03; pon(h, clic(), -6); pon(h + .02, pop(420, .08), -9); [pon(h + .04*k, clic(), -16, rng.uniform(-.8, .8)) for k in range(1, 7)]
sec(d, I(5) - .1, NEG, [(lambda m: pizz(m, .5), [57, 56, 57, 60], -13, 0)]); pon(d - .03, clic(), -12, -.4); pon(F(4) + .05, grillo(), -14, .2); pon(F(4) + .30, grillo(), -16, .2)
confeti(e - .02); triunfo(e, 0); pon(e, masa(NI_f, f - e + .15, 70, .02, .3, (.95, 1.2)), -11)
# 3. no dormirse
a, b, c, d = [A(p) for p in ('p08', 'p09', 'p10', 'p11')]; q = F(7) + .12
[pon(u, fil(golpe(900 - 180*(k % 2), .05, 70, .5, 4000), 300), -12, -.3) for k, u in enumerate(np.arange(a + .05, F(7), .31))]; sec(a, b, NEG, [(lambda m: pizz(m, .5), [57, 56, 57, 58], -14, 0)]); sec(b, q, NEG, [(lambda m: caja_musica(m), [84, 83, 79, 76], -13, .1)])
pon(q, cae(.26, 700, 260), -13); pon(q + .27, golpe(75, .35, 12, .8, 1600), -5); [pon(q + .42 + .034*k + .012*rng.random(), golpe(rng.uniform(70, 140), .12, 32, .7, 2000), -8 - .22*k, rng.uniform(-.8, .8)) for k in range(30)]; [pon(u, ronquido(.5), -9 - 3*k, .3*(-1)**k) for k, u in enumerate(np.arange(q + .75, c - .3, .46))]; pon(q + 1.15, campana(91, .5), -17)
pon(c - .02, pop(300, .10), -10); [pon(c + .13*k, caja_musica(m), -10, .2*(-1)**k) for k, m in enumerate((72, 76, 79, 84, 79, 84, 88, 91)) if c + .13*k < d]; [pon(u, ronquido(.4), -14, .5) for u in np.arange(c + .2, d - .3, .6)]
# 4. la carta
a, b, c, d, e = [A(p) for p in ('p11', 'p12', 'p13', 'p14', 'p15')]
pon(a - .05, aire(.3, 300, 4000), -11); sec(a, c, P8, MARCHA); [pon(a + .1 + .17*k, papelito(.2), -13, .3*(-1)**k) for k in range(int((b - a - .1)/.17))]; pon(a + .1, tono(aire(b - a, 300, 2500, .8), 1.), -15)
pon(b, aire(.22, 400, 5000, .7), -9); [pon(b + .1 + .09*k, papelito(.15), -17, rng.uniform(-.8, .8)) for k in range(int((c - b)/.09))]; pon(b + .2, masa(NI_f, c - b - .2, 30, .1, .3, (1., 1.25)), -19)
pon(c, golpe(70, .4, 9, .7, 1500), -9); sec(c + .05, F(11), NEG, [(lambda m: metal(m, .25, 1800), [45, 44, 43, 42], -15, 0)]); pon(F(11) + .04, borde(metal(38, .30), .01, .1), -12, 0, 'musica')
confeti(d - .02); triunfo(d, -3); pon(d, masa(NI_f, e - d + .15, 60, .02, .3, (.95, 1.2)), -11); trote(d + .05, e - .1, -11)
# 5. los camellos
a, b, c, d = [A(p) for p in ('p15', 'p16', 'p17', 'p18')]
def rumia(): return fil(ruido(.10), 250, 2200)*np.sin(np.pi*ej(.10)/.10)*.5
pon(a, masa(RE_a + NI_a, .9, 40, .03, .5, (.85, 1.15)), -14); sec(a, b, P8, [(lambda: timbal(62), [X, _, X, _], -11, 0), (lambda m: metal(m, P8*.9), [57, 58, 61, 58, 57, _, 52, _], -15, .1), (lambda: cascabel(), [X, X], -18, .3)]); [pon(u, rumia(), -12, rng.uniform(-.7, .7)) for u in np.arange(a + .1, b, .13)]
[pon(u, crujido(.12), -8, .1*(-1)**k) for k, u in enumerate(np.arange(b + .05, c - .1, .19))]; [pon(u, rumia(), -8) for u in np.arange(b + .1, c - .1, .19)]; pon(b + .05, cuerdas((50, 51, 57), I(14) - b, 1500), -14, 0, 'musica'); pon(F(14) + .03, borde(metal(40, .35), .01, .1), -12, 0, 'musica')
confeti(c - .02); triunfo(c, 2); [pon(u, rumia(), -12) for u in np.arange(c + .2, d, .22)]; pon(c, masa(NI_a + RE_a, d - c + .1, 30, .02, .3, (.9, 1.1)), -19)
# 6. de puntillas: enlaza con el primer segundo
q = Z('p18'); sec(d, q, P8, [(lambda m: pizz(m, .3), [45, _, 48, _, 51, _, 50, _], -11, 0), (lambda m: caja_musica(m, .3), [_, _, 81, _, _, _, 80, _], -18, .3)]); pon(q - .05, cae(.34, 1100, 700), -12); pon(q, tono(aire(.3, 500, 5000, .8), 1.), -13)
mezcla()
