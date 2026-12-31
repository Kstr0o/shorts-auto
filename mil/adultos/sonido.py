# Musica y efectos de los hombres contra las mujeres. Deja voz/mezcla.flac
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from sintes import *; from sintes import _
G = lambda q, g, L=('00', '01', '10', '11', '20', '21'): [n for n in (f'guion_{q}_g{g}_{k}' for k in L) if os.path.exists(V + n + '.flac')]
HO, MU = G('hombre', 0), G('mujer', 0); HO_a, MU_a = G('hombre', 1), G('mujer', 1); HO_f, MU_f = G('hombre', 2), G('mujer', 2)
def cae(d, a=1500, b=420): t = ej(d); return np.sin(2*np.pi*np.cumsum(a + (b - a)*(t/d)**1.3)/R)*np.sin(np.pi*np.minimum(1, t/d*1.02 + .02))**.4*.5
def campana(m, d=1.4): f = nota(m); t = ej(d); return sum(g*np.sin(2*np.pi*f*h*t)*np.exp(-t*k) for h, g, k in ((1, 1, 2.2), (2.0, .6, 3), (2.76, .45, 4), (5.4, .25, 7), (8.9, .12, 12)))*np.minimum(1, t/.002)*.5
def zumba(d, f0=150, f1=210): t = ej(d); f = f0 + (f1 - f0)*t/d + 14*np.sin(2*np.pi*3.1*t); x = 2*((np.cumsum(f)/R) % 1) - 1; return borde(fil(x*(1 + .5*np.sin(2*np.pi*31*t)), 140, 3200)*.45, .06, .1)
def patas(d, n=26): x = np.zeros(int(d*R)); [x.__setitem__(slice(i, i + 300), x[i:i+300] + rng.uniform(.4, 1)*fil(ruido(300/R), 2500, 9000)*np.exp(-np.arange(300)/60)) for i in (np.linspace(0, .97, int(n*d))*(len(x) - 400)).astype(int)]; return x
def huele_(d=.34): t = ej(d); return fil(ruido(d), 700, 4200)*np.sin(np.pi*t/d)**1.2*(1 + 1.2*t/d)*.5
def triunfo(t, tono_=0):
    for q, d, ms in ((0, .13, (60, 64, 67)), (.15, .13, (60, 64, 67)), (.30, .62, (65, 69, 72))): [pon(t + q, metal(m + tono_, d + .08, 3200), -17, p, 'musica') for m, p in zip(ms, (-.4, 0, .4))]; pon(t + q, bombo(), -9, 0, 'musica'); pon(t + q, caja_(), -15, 0, 'musica')
def confeti(t): pon(t, pop(300, .12), -5); pon(t, fil(ruido(.3), 1500, 9000)*env(ej(.3), .001, 14), -14)
def pasos(a, b, n, db=-18): [pon(rng.uniform(a, b), fil(golpe(rng.uniform(90, 170), .07, 55, .9, 2600), 90), db, rng.uniform(-.9, .9)) for _k in range(int((b-a)*n))]
P8 = NEG/2
# 1. cara a cara
sec(0, A('p03'), P8, [(lambda: timbal(66), [X, _, _, X, X, _, X, _], -9, 0), (lambda: timbal(92), [_, X, _, _, _, X, _, X], -13, .3), (palma, [_, _, X, _], -14, -.3), (lambda m: metal(m, P8*1.8), [43, _, _, 43, 46, _, 45, _], -17, -.3), (lambda m: metal(m, P8*1.8), [50, _, _, 50, 53, _, 52, _], -19, .3)])
pon(0, masa(HO, Z('p02')+.1, 70, .004, .3, (.8, 1.05)), -2, 0); pon(0, masa(MU, Z('p02')+.1, 70, .004, .3, (.9, 1.15)), -3, 0); pon(0, golpe(58, .7, 6, .8, 2500), -5); pon(.02, goma(.34, 300), -14, -.2); pon(.5, goma(.3, 380), -16, .2); pon(A('p01')+.16, aire(.6, 250, 3200, .3), -9)
pon(A('p02')-.02, aire(.24, 700, 6000, .6), -8); pon(A('p02')+.18, pop(480), -9, -.3); pon(A('p02')+.25, pop(600), -9, .3)
# 2. el hotel y el desierto
a, b, c, d, e, f = [A(p) for p in ('p03', 'p04', 'p05', 'p06', 'p07', 'p08')]
pon(a - .05, aire(.35, 300, 4000), -11); sec(a, b, P8, [(lambda m: pizz(m, .35), [57, _, 60, 64, 62, _, 60, 59], -12, 0), (tecla, [X, _], -14, .3)]); [pon(q, fil(ruido(.09), 2500, 9000)*env(ej(.09), .004, 40), -15, .3) for q in np.arange(a + .2, b, .31)]
sec(b, W(3, 2), P8, [(lambda m: pizz(m, .35), [57, 60], -9, 0)]); q = W(3, 2) + .05; pon(q, aire(.6, 300, 4500, .6), -6); pon(q + .48, coro((60, 64, 67, 72), max(.4, c - q - .4)), -9, 0, 'musica'); pon(q + .50, campana(84), -8, .2); pon(q + .64, campana(88), -9, -.2); [pon(q + .5 + .055*k, marimba(m, .7), -14, -.4 + .1*k, 'musica') for k, m in enumerate((72, 76, 79, 84, 88, 91))]
pon(c - .04, aire(.4, 200, 1500), -9); pon(c, borde(fil(ruido(e - c), 180, 800), .2, .1)*(.6 + .4*np.sin(2*np.pi*.5*ej(e - c)))*.09, -3); pasos(c, e, 60, -14); [pon(c + .10 + q, metal(m, l, 1500), -11, p, 'musica') for q, l, m, p in ((0, .5, 52, -.2), (.55, .5, 53, .2), (1.1, .3, 56, -.2), (1.42, .6, 53, .1)) if c + q < d]; sec(c, e, NEG, [(lambda: timbal(74), [X, _], -13, -.3), (lambda: timbal(110), [_, X], -16, .3)])
pon(d - .02, aire(.25, 500, 5000, .6), -10); pon(F(5) + .02, pop(230, .14), -14, .1)       # el buitre
confeti(e - .02); triunfo(e); pon(e, masa(MU_f, f - e + .15, 60, .02, .3, (.9, 1.2)), -5)
# 3. la ropa
a, b, c, d, e, f = [A(p) for p in ('p08', 'p09', 'p10', 'p11', 'p12', 'p13')]
sec(a, b, P8/2, [(lambda m: pizz(m, .25), [57, 57, 60, 57, 62, 57, 64, 57], -16, 0), (caja_, [X, _, X, X], -20, .2)]); pon(b - .32, aire(.3, 500, 6000, .7), -8)
q = F(8) - .30; [pon(u, fil(ruido(.16), 300, 3500)*env(ej(.16), .02, 16), rng.uniform(-14, -7), rng.uniform(-.8, .8)) for u in np.arange(b, c, .085)]; pon(q, aire(.7, 160, 3000, .8), -4); pon(q + .55, golpe(52, .6, 6, .8, 2600), -5); pon(q + .5, masa(MU_a + MU, c - q - .5, 60, .05, .1, (.9, 1.2)), -7); sec(b, q, NEG/4, [(lambda m: pizz(m, .2), [69, 72, 76, 72, 71, 74, 77, 74], -13, 0)])
sec(c, d, NEG, [(lambda m: pizz(m, .4), [45, 48], -8, 0)]); [pon(c + u, huele_(.26), -6, 0) for u in np.arange(.04, d - c - .3, .285)]; pon(c, borde(cuerdas((50, 51), d - c, 700), .1, .1), -17, 0, 'musica')
pon(d + .02, muelle(520, .3), -9); u = .05 + .59; pon(d + .10, cae(.52, 1600, 380), -12, .4); pon(d + u, plaf(), -3, .5); pon(d + u, golpe(80, .25, 16, .6, 2200), -6, .4); pon(F(10) + .06, pop(620), -8); pon(F(10) + .06, marimba(84, .5), -10, 0, 'musica')
confeti(e - .02); triunfo(e, 2); pon(e, masa(HO_f, f - e + .15, 60, .02, .3, (.8, 1.05)), -5)
# 4. la fiebre
a, b, c, d, e, f = [A(p) for p in ('p13', 'p14', 'p15', 'p16', 'p17', 'p18')]; q = W(12, 4)
pon(a + .35, borde(np.sin(2*np.pi*np.cumsum(220 + 500*(ej(max(.3, q - a - .2))/max(.3, q - a - .2))**1.5)/R)*.3, .05, .02), -10); sec(a, q, NEG/4, [(lambda: timbal(62), [X, X], -13, 0)]); pon(q + .16, campana(88, 1.), -6); pon(q + .16, golpe(70, .3, 12, .6, 2600), -5)
sec(b, c, NEG/4*.9, [(lambda m: pizz(m, .2), [69, 72, 76, 81, 79, 76, 74, 72], -17, 0), (bombo, [X, _], -17, 0), (caja_, [_, X], -17, .2)]); pasos(b, c, 45, -13)
pon(c - .05, golpe(44, 1.2, 3, .3, 900), -6); t = ej(e - c); pon(c, borde(cuerdas((45, 52, 57, 60), e - c, 900), .3, .1), -9, 0, 'musica'); [pon(c + .12 + u, cuerdas((m,), l, 2200), -12, .2, 'musica') for u, l, m in ((0, .62, 72), (.62, .62, 71), (1.24, .9, 69), (2.14, .6, 64), (2.74, .8, 69)) if c + u + l < e]; pon(d + .3, campana(57, 2.), -13, -.3)
pon(e - .22, aire(.2, 600, 6000, .7), -10); confeti(e - .02); triunfo(e, 4); pon(e, masa(MU_f, f - e + .15, 60, .02, .3, (.9, 1.2)), -5)
# 5. la cucaracha
a, b, c, d, e, f = [A(p) for p in ('p18', 'p19', 'p20', 'p21', 'p22', 'p23')]; q = W(17, 3) + .10; w = W(19, 3)
pon(a, cuerdas((38, 44, 50), b - a, 700), -13, 0, 'musica'); pon(a + .08, patas(q - a - .1, 34), 2, -.2); pon(q + .10, pop(420), -10); pon(q + .22, marimba(63, .5), -11, 0, 'musica'); pon(q + .36, marimba(62, .5), -11, 0, 'musica'); pon(q + .7, grillo(), -20, .4)
sec(b, w - .1, P8, [(lambda: timbal(66), [X, _, X, X], -8, 0), (lambda m: metal(m, P8*1.8), [48, _, 48, 52, 55, _, 55, 60], -13, -.2), (lambda m: metal(m, P8*1.8), [55, _, 55, 60, 64, _, 64, 67], -15, .2)]); pon(b, masa(HO + MU, w - b - .15, 50, .02, .05, (.85, 1.1)), -9)
pon(w - .08, fil(ruido(.12), 1500, 8000)*env(ej(.12), .003, 30), -6); pon(w, zumba(d - w, 130, 230), -4); [pon(w + .30 + u, plaf(), -11, p) for u, p in ((0, -.4), (.09, .4))]
S = NEG/4*.86; JG = [69, 69, 72, 69, 74, 69, 75, 74, 72, 72, 75, 72, 77, 72, 78, 77]; pon(d - .16, masa(HO_a + MU_a, e - d + .25, 90, .02, .12, (.85, 1.25)), 3); pon(d, zumba(e - d, 230, 170), -3, .2); pasos(d, e, 90, -13); sec(d, e, S, [(lambda m: metal(m, S*1.4, 3400), JG, -14, -.2), (bombo, [X, _], -9, 0), (caja_, [_, X], -14, .1)])
confeti(e - .02); triunfo(e, 5); pon(e + .2, masa(HO_a + MU_a, .8, 30, .1, .5, (.8, 1.1)), -16); pon(e + .1, patas(f - e - .1, 18), -4, .1); [pon(e + 1.0 + .16*k, marimba(m, .5), -14, 0, 'musica') for k, m in enumerate((77, 81, 84)) if e + 1.0 + .16*k < f]
# 6. se pasan la zapatilla y vuelve la tension, que enlaza con el primer segundo
q1 = W(21, 3) - .05; pon(f + .30, aire(.22, 700, 6500, .6), -8, .3); pon(f + .52, pop(420), -11, -.3); pon(q1, aire(.2, 700, 6500, .6), -8, -.3); pon(q1 + .2, pop(480), -11, .3); sec(f + .1, FIN - .7, NEG, [(lambda m: pizz(m, .4), [45, 48, 47], -8, 0)]); d = .85; g = FIN - d; pon(g, masa(HO + MU, d, 60, d*.9, .004, (.8, 1.1)), 1); pon(g, trueno(d)*np.linspace(0, 1, int(d*R))**2, 1); pon(g, aire(d, 300, 5000, .97), -4); pon(g + .2, goma(.22, 380), -13)
mezcla()
