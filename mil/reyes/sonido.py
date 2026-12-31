# Musica y efectos de los Papas Noel contra los Reyes Magos. Deja voz/mezcla.flac
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from sintes import *; from sintes import _
G = lambda q, g, L=('00', '01', '10', '11', '20', '21'): [n for n in (f'guion_{q}_g{g}_{k}' for k in L) if os.path.exists(V + n + '.flac')]
PN, RY, AB = G('papanoel', 0), G('rey', 0), G('abuela', 0); PN_a, RY_a = G('papanoel', 1), G('rey', 1); JO, RY_f, AB_f = G('papanoel', 2), G('rey', 2), G('abuela', 2)
def cascabel(d=.16): t = ej(d); return (sum(np.sin(2*np.pi*f*t + k)*np.exp(-t*(20 + 3*k)) for k, f in enumerate((5210, 6130, 7420, 8810, 10350)))/5 + .25*fil(ruido(d), 6000, 15000)*np.exp(-t*30))*np.minimum(1, t/.002)
def campana(m, d=1.4): f = nota(m); t = ej(d); return sum(g*np.sin(2*np.pi*f*h*t)*np.exp(-t*k) for h, g, k in ((1, 1, 2.2), (2.0, .6, 3), (2.76, .45, 4), (5.4, .25, 7), (8.9, .12, 12)))*np.minimum(1, t/.002)*.5
def claxon(m, d=.22): t = ej(d); return borde(fil(np.tanh(2.2*(np.sin(2*np.pi*nota(m)*t) + np.sin(2*np.pi*nota(m + 4)*t))), 300, 3800)*.5, .012, .05)
def camello_(d=.7): t = ej(d); f = 88 + 26*np.sin(np.pi*t/d) + 5*np.sin(2*np.pi*9*t); x = 2*((np.cumsum(f)/R) % 1) - 1; return borde(fil(x*(1 + .6*np.sin(2*np.pi*23*t)), 180, 1300)*.7, .08, .2)
def cae(d, a=1500, b=420): t = ej(d); return np.sin(2*np.pi*np.cumsum(a + (b - a)*(t/d)**1.3)/R)*np.sin(np.pi*np.minimum(1, t/d*1.02 + .02))**.4*.5
def triunfo(t, tono_=0):
    for q, d, ms in ((0, .13, (60, 64, 67)), (.15, .13, (60, 64, 67)), (.30, .62, (65, 69, 72))): [pon(t + q, metal(m + tono_, d + .08, 3200), -17, p, 'musica') for m, p in zip(ms, (-.4, 0, .4))]; pon(t + q, bombo(), -9, 0, 'musica'); pon(t + q, caja_(), -15, 0, 'musica'); pon(t + q, cascabel(.3), -12, .3, 'musica')
def confeti(t): pon(t, pop(300, .12), -5); pon(t, fil(ruido(.3), 1500, 9000)*env(ej(.3), .001, 14), -14)
def pasos(a, b, n, db=-18): [pon(rng.uniform(a, b), fil(golpe(rng.uniform(90, 170), .07, 55, .9, 2600), 90), db, rng.uniform(-.9, .9)) for _k in range(int((b-a)*n))]
# 1. los dos bandos: tambores de guerra con cascabeles
P8 = NEG/2; sec(0, A('p03'), P8, [(lambda: timbal(66), [X, _, _, X, X, _, X, _], -9, 0), (lambda: timbal(92), [_, X, _, _, _, X, _, X], -13, .3), (cascabel, [X], -15, -.3), (lambda m: metal(m, P8*1.8), [45, _, _, 45, 48, _, 47, _], -17, -.3), (lambda m: metal(m, P8*1.8), [52, _, _, 52, 55, _, 54, _], -19, .3)])
pon(0, masa(PN, Z('p02')+.1, 70, .004, .3, (.8, 1.05)), -5, 0); pon(0, masa(RY, Z('p02')+.1, 70, .004, .3, (.85, 1.1)), -6, 0); pon(0, golpe(58, .7, 6, .8, 2500), -5); pon(.02, goma(.34, 300), -14, -.2); pon(.5, goma(.3, 380), -16, .2); pon(A('p01')+.16, aire(.6, 250, 3200, .3), -9)
pon(A('p02')-.02, aire(.24, 700, 6000, .6), -8); pon(A('p02')+.18, pop(480), -9, -.3); pon(A('p02')+.25, pop(600), -9, .3)
# 2. la espera de noche, mil en plancha, doce dias despues y el atasco
a, b, c, d, e = A('p03'), A('p04'), A('p05'), A('p06'), A('p07')
pon(a - .05, aire(.4, 300, 4000), -11); pon(a, borde(fil(ruido(b - a), 250, 1400), .3, .1)*(.6 + .4*np.sin(2*np.pi*.5*ej(b - a)))*.05, -5); sec(a, b, NEG/2, [(lambda m: marimba(m, .7), [76, 79, 84, 83, 79, 76, 77, 74], -13, .2), (cascabel, [X, _], -22, -.3)]); [pon(q, tecla(), -11, .1) for q in np.arange(a + .15, b, .33)]
s_ = b + .72*(c - b); pon(b - .05, aire(s_ - b + .3, 160, 3000, .8), -3); pon(b, trueno(s_ - b + .1)*np.linspace(.3, 1, int((s_ - b + .1)*R)), -3); pon(b, masa(JO, c - b + .1, 60, .05, .25, (.8, 1.1)), -5); sec(b, s_, NEG/4, [(cascabel, [X], -19, .3), (lambda m: pizz(m, .2), [57, 60, 64, 69, 60, 64, 69, 72], -14, -.2)]); pon(s_ - .02, goma(.26, 520), -8); pon(s_ + .05, plaf(), -5); [pon(s_ + .05 + .06*k, marimba(m, .6), -13, 0, 'musica') for k, m in enumerate((72, 76, 79, 84))]
pon(c, borde(fil(ruido(d - c), 200, 900), .2, .2)*(.55 + .45*np.sin(2*np.pi*.6*ej(d - c)))*.09, -3); pon(c + .05, cuerdas((45, 52), (d - c)*.95, 600), -15, 0, 'musica'); [pon(c + q, pizz(m, .6), -8, .2, 'musica') for q, m in ((.15, 57), (.55, 56), (.95, 55), (1.35, 54))]; pon(d - .42, cascabel(.3), -15, .6)
pon(d - .02, aire(.25, 500, 5000, .6), -9); [pon(rng.uniform(d + .05, e - .1), claxon(rng.choice([60, 62, 63, 65, 67, 70]), rng.uniform(.10, .34)), rng.uniform(-19, -10), rng.uniform(-.9, .9)) for _k in range(int((e - d)*13))]; [pon(d + q, camello_(l), -7, p) for q, l, p in ((.10, .7, -.4), (.85, .6, .5), (1.5, .8, -.1)) if d + q < e - .2]
confeti(e - .02); triunfo(e); pon(e, masa(JO, Z('p07') - e + .15, 60, .02, .3, (.8, 1.1)), -2)
# 3. los regalos
a, b, c, d, f, g = [A(p) for p in ('p08', 'p09', 'p10', 'p11', 'p12', 'p13')]
for q, k in ((a + .32, 1), (a + .54, 1.15)): pon(q, golpe(70*k, .35, 12, .8, 2600), -2, .4 - .8*(k > 1)); pon(q, crujido(.12), -10)
sec(a + .65, b, NEG/2, [(lambda m: pizz(m, .35), [57, _, 60, 64, 62, _, 65, 64], -7, 0), (cascabel, [_, X], -18, .3)])
u = W(8, 3); [pon(q, crujido(.12), -11, -.1) for q in np.arange(b + .05, u - .15, .17)]; pon(u - .18, aire(.24, 600, 6000, .7), -8); [pon(u - .02, metal(m, .7, 3600), -13, p, 'musica') for m, p in ((60, -.4), (64, 0), (67, .3), (72, .5))]; pon(u - .02, caja_(), -10, 0, 'musica'); [pon(u + .05*k, cascabel(.25), -13, .3) for k in range(5)]; pon(u, masa(JO, c - u, 40, .05, .08, (.8, 1.1)), -7)
pon(c + .04, plaf(), -13, .1); [pon(c + .18 + q, metal(m, l, 1700), -9, 0, 'musica') for q, l, m in ((0, .16, 55), (.19, .30, 54))]       # chasco
pon(d - .02, aire(.3, 300, 3000), -12); [pon(d + q, metal(m, l, 2600), -18, p, 'musica') for q, l, m, p in ((0, .20, 60, -.3), (.22, .10, 60, -.3), (.34, .10, 60, -.3), (.46, .5, 67, -.3), (.46, .5, 64, .3), (1.0, .6, 72, 0), (1.0, .6, 67, .3)) if d + q < f]; sec(d, f, NEG/2, [(lambda: timbal(66), [X, _, X, X], -13, 0)]); pon(d + .5, muelle(180, .4), -17)
m_ = W(10, 3) - .10; sec(f, m_ - .1, NEG/2, [(lambda m: pizz(m, .35), [45, _, 47, 48], -8, 0)]); pon(m_ + .02, crujido(.24), 5); pon(m_ + .03, golpe(190, .12, 30, .9, 4200), -8); [pon(m_ + .42 + .21*k, crujido(.12), -5 - k) for k in range(4) if m_ + .42 + .21*k < g]; [pon(m_ + .20 + .055*k, marimba(m, .7), -16, -.4 + .1*k, 'musica') for k, m in enumerate((72, 76, 79, 84, 88, 91, 96, 100))]; pon(m_ + .25, coro((60, 64, 67, 72), max(.3, g - m_ - .2)), -15, 0, 'musica')
confeti(g - .02); triunfo(g, 2); pon(g, masa(RY_f, Z('p13') - g + .15, 60, .02, .3, (.85, 1.15)), -2)
# 4. el roscon y el haba
a, b, c, d, e, f, g = [A(p) for p in ('p14', 'p15', 'p16', 'p17', 'p18', 'p19', 'p20')]
pon(a, coro((60, 64, 67, 72, 76), b - a), -10, 0, 'musica'); [pon(a + .08 + .11*k, marimba(m, .9), -17, -.5 + .2*k, 'musica') for k, m in enumerate((84, 88, 91, 96, 100, 103))]; pon(a + .1, campana(72), -13, .3, 'musica')
pon(b, cuerdas((50, 57, 62, 65), c - b, 900), -14, 0, 'musica'); sec(b, c - .62, NEG/2, [(lambda m: pizz(m, .3), [50, 53], -10, 0)]); pon(c - .60, cae(.36, 1700, 500), -13); pon(c - .24, pop(240, .13), -3); pon(c - .24, plaf(), -11)
pon(c, golpe(50, .6, 6, .9, 3000), -3); pon(c, masa(PN + RY, d - c, 80, .03, .04, (.8, 1.2)), -10); [pon(rng.uniform(c, d - .05), crujido(rng.uniform(.08, .16)), rng.uniform(-12, -4), rng.uniform(-.9, .9)) for _k in range(int((d - c)*36))]; pasos(c, d, 40); sec(c, d - .1, NEG/4, [(lambda: timbal(62), [X, _, X, X], -8, 0), (caja_, [_, X, _, X], -17, 0), (cascabel, [X], -15, .3), (lambda m: metal(m, NEG/3), [57, 57, 60, 57, 62, 57, 64, 57], -16, 0)])
pon(d, borde(fil(ruido(e - d), 200, 900), .1, .1)*.06, -5); [pon(d + q, grillo(), -19, p) for q, p in ((.30, -.4), (.62, .4)) if d + q < e - .1]; pon(d + .22, goma(.12, 520), -18)
sec(e + .1, f, NEG, [(lambda m: pizz(m, .4), [45, 48, 47, 46], -8, 0)]); pon(e + .5, goma(.16, 460), -18)
pon(f + .04, aire(.28, 700, 6500, .6), -7); pon(f + .32, plaf(), -8, -.3); pon(f + .32, pop(420), -10, -.3); sec(f + .45, g, NEG, [(lambda m: pizz(m, .4), [45, 48, 47, 46], -8, 0)]); pon(F(15) + .10, goma(.22, 380), -14, -.2)
# 5. el caramelo y las abuelas
a, b, c, d, e, f = [A(p) for p in ('p20', 'p21', 'p22', 'p23', 'p24', 'p25')]; t0 = W(16, 5) - .55
pon(a, cuerdas((38, 45, 50, 51), b - a, 700), -13, 0, 'musica'); pon(t0 + .10, cae(.64, 2100, 700), -14); [pon(t0 + q, golpe(420, .06, 60, .6, 5000), v_) for q, v_ in ((.76, -8), (1.08, -14))]; [pon(t0 + q, marimba(m, .5), -13, 0, 'musica') for q, m in ((.76, 91), (1.08, 96))]; pon(t0 + 1.15, grillo(), -20, .4)
q = e - b; pon(b - .25, trueno(q + .3, 30, 260)*np.minimum(1, np.linspace(.1, 2.2, int((q + .3)*R))), -2); pon(b, masa(AB, q, 90, .6, .2, (.9, 1.3)), -8); pasos(b, e, 70, -20); S = NEG/4*.88
JG = [69, _, 69, 71, 72, _, 71, 69, 76, _, 76, 77, 76, _, 74, 72, 74, _, 74, 76, 77, _, 76, 74, 76, 74, 72, 71, 69, _, 64, _]
sec(b, e, S, [(lambda m: metal(m, S*1.4, 3400), JG, -18, -.2), (lambda m: pizz(m - 12, .2), [57, _, 64, _], -8, 0), (bombo, [X, _, _, _], -9, 0), (caja_, [_, _, X, _], -15, .1), (cascabel, [X, _], -14, .3)])
[pon(rng.uniform(b, f), marimba(rng.choice([84, 88, 91, 93, 96]), .2), -26, rng.uniform(-.9, .9)) for _k in range(int((f - b)*14))]       # caramelos en los paraguas
pon(c + .05, golpe(74, .5, 8, .9, 3400), -3); pon(c + .05, muelle(260, .4), -10); pon(c + .1, masa(PN_a + RY_a, d - c, 16, .02, .3, (.8, 1.15)), -10, .3); pon(d, masa(PN_a + RY_a, e - d + .1, 80, .03, .2, (.8, 1.2)), 0); pon(d - .02, aire(e - d, 150, 3200, .5), -3)
confeti(e - .02); triunfo(e, 4); pon(e, masa(AB_f, f - e + .2, 60, .02, .3, (.95, 1.3)), -1); sec(e + .95, f + .3, S, [(lambda m: metal(m + 4, S*1.4, 3800), JG, -15, -.2), (lambda m: metal(m + 8, S*1.4, 3800), JG, -18, .3), (lambda m: pizz(m - 8, .2), [57, _, 64, _], -8, 0), (bombo, [X, _, _, _], -9, 0), (caja_, [_, _, X, _], -15, .1), (palma, [_, _, X, _], -16, 0), (cascabel, [X, _], -14, .3)])
# 6. se miran: se corta la musica y vuelve la tension, que enlaza con el primer segundo
t = ej(.3); pon(f + .28, fil(np.sin(2*np.pi*np.cumsum(500*np.exp(-t*8) + 60)/R)*.5 + .25*ruido(.3), 200, 3000)*np.exp(-t*6), -9); pon(f + .55, goma(.22, 380), -13); d = FIN - f - .55; pon(f + .55, masa(PN + RY, d, 60, d*.9, .004, (.8, 1.1)), -4.5); pon(f + .55, trueno(d)*np.linspace(0, 1, int(d*R))**2, -2); pon(f + .55, aire(d, 300, 5000, .97), -7)
mezcla()
