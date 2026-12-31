# Sonido del episodio, todo hecho aqui (sin muestras de nadie): voces, griterio, musica por secciones y efectos. Deja voz/mezcla.wav
import json, os, numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); V = AQ + '/voz/'; T = json.load(open(V + 'tiempos.json', encoding='utf-8')); B = json.load(open(V + 'planos.json')); R = 48000; rng = np.random.default_rng(11)
I = lambda k: T[k]['ini']; F = lambda k: T[k]['fin']; W = lambda k, n: T[k]['pal'][n][0]; A = lambda p: B[p][0]; Z = lambda p: B[p][1]; FIN = Z('p25'); N = int(FIN*R); BUS = {k: np.zeros((N, 2)) for k in ('voz', 'musica', 'efectos')}
def fil(x, a=None, b=None, p=2):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1/R) + 1e-9; g = np.ones_like(f)
    if a: g /= np.sqrt(1 + (a/f)**(2*p))
    if b: g /= np.sqrt(1 + (f/b)**(2*p))
    return np.fft.irfft(X*(g[:, None] if x.ndim > 1 else g), len(x), axis=0)
def pon(t, x, db=0., pan=0., bus='efectos'):
    M = BUS[bus]; i = int(t*R); x = np.asarray(x); pan = np.clip(pan, -1, 1); x = np.stack([x*np.cos((pan+1)*np.pi/4), x*np.sin((pan+1)*np.pi/4)], 1)*1.414 if x.ndim == 1 else x; a, b = max(0, i), min(N, i+len(x))
    if b > a: M[a:b] += x[a-i:b-i]*10**(db/20)
ej = lambda d: np.arange(int(d*R))/R; ruido = lambda d: rng.standard_normal(int(d*R)); env = lambda t, a, k: np.minimum(1, t/a)*np.exp(-t*k); nota = lambda m: 440*2**((m-69)/12)
def borde(x, a=.02, b=.05): n, m = int(a*R), int(b*R); x = np.array(x, float); s = (slice(None), None) if x.ndim > 1 else slice(None); x[:n] *= np.linspace(0, 1, n)[s]; x[-m:] *= np.linspace(1, 0, m)[s]; return x
def eco(x, d, dec, br=5000): t = ej(d); h = fil(ruido(d), 250, br)*np.exp(-t*dec); h /= np.sqrt((h**2).sum()); n = len(x)+len(h); return np.fft.irfft(np.fft.rfft(x, n)*np.fft.rfft(h, n), n)
def lee(n): a, sr = sf.read(V + n + '.flac'); a = np.interp(np.arange(0, len(a), sr/R), np.arange(len(a)), a); z = np.where(np.abs(a) > .03)[0]; return a[z[0]:z[-1]]
def tono(x, k): return np.interp(np.arange(0, len(x)-1, k), np.arange(len(x)), x)       # mas agudo y rapido (k > 1) o mas grave
# ---------- voces
v, _ = sf.read(V + 'voz.flac'); v = np.pad(v, (0, max(0, N-len(v))))[:N]; pon(0, v, 0, 0, 'voz')
def masa(nombres, d, n, sube=.05, baja=.25, k=(.86, 1.22), mono=False):       # muchas voces a la vez a partir de unas pocas
    X = [lee(q) for q in nombres]; X = [x/np.sqrt((x[np.abs(x) > .02]**2).mean()) for x in X]; m = int(d*R); O = np.zeros((m, 2))
    for i in range(n):
        x = tono(X[i % len(X)], rng.uniform(*k)); l = min(len(x), int(rng.uniform(.5, 1.6)*R)); s = rng.integers(0, max(1, len(x)-l)); x = borde(x[s:s+l], .03, .12); p = rng.uniform(-.9, .9); g = rng.uniform(.35, 1.)
        a = rng.integers(-l//2, m) if i > n//3 else rng.integers(0, max(1, int(.06*R))); j0, j1 = max(0, a), min(m, a+l)
        if j1 > j0: O[j0:j1] += np.outer(x[j0-a:j1-a]*g, (np.cos((p+1)*np.pi/4), np.sin((p+1)*np.pi/4)))
    O = O/np.sqrt((O**2).mean())*.1; r = np.stack([eco(O[:, c], .7, 6)[:m] for c in (0, 1)], 1); return borde(O*.8 + r*.45, sube, baja)
GP, GM = ['pequeno_g1_00', 'pequeno_g1_01', 'pequeno_g1_20', 'pequeno_g1_21'], ['mayor_g0_00', 'mayor_g0_01', 'mayor_g0_11', 'mayor_g0_21']; LL = ['pequeno_g0_00', 'pequeno_g0_01', 'pequeno_g0_20', 'pequeno_g0_21']; BP, BM = ['pequeno_g2_01', 'pequeno_g2_20', 'pequeno_g1_20'], ['mayor_g2_01', 'mayor_g2_11', 'mayor_g2_21']
# ---------- efectos
def golpe(f, d, k, ru=.5, br=1800): t = ej(d); x = np.sin(2*np.pi*(f*t + f*.6*(1-np.exp(-t*30))/30))*np.exp(-t*k) + ru*fil(ruido(d), 120, br)*env(t, .001, k*3.2); return np.tanh(x*1.6)
def aire(d, a, b, sube=.5): t = ej(d)/d; x = fil(ruido(d), a, b); return x/x.std()*.2*np.where(t < sube, (t/sube)**2, ((1-t)/(1-sube))**1.5)
def muelle(f=300, d=.4, k=9): t = ej(d); return np.sin(2*np.pi*(f*t + 28*np.sin(2*np.pi*13*t)*np.exp(-t*6)/13))*np.exp(-t*k)*.6
def pop(f=520, d=.09): t = ej(d); return np.sin(2*np.pi*(f*t + f*3.2*t*t/d*.5))*env(t, .003, 26)
def plaf(): return fil(ruido(.22), 200, 2600)*env(ej(.22), .002, 22)*.9 + golpe(130, .22, 22, .2)
def crujido(d=.16): x = np.zeros(int(d*R)); [x.__setitem__(slice(i, i+240), x[i:i+240] + rng.uniform(.3, 1)*rng.standard_normal(240)*np.exp(-np.arange(240)/50)) for i in rng.integers(0, len(x)-240, 26)]; return fil(x, 900, 7000)*np.linspace(1, .3, len(x))
def tecla(): return fil(ruido(.03), 1500, 6500)*env(ej(.03), .0008, 200)
def trueno(d, a=30, b=170): x = fil(ruido(d), a, b); return x/x.std()*.25
def goma(d=.3, f=420): t = ej(d); s = np.sin(2*np.pi*np.cumsum(f + 90*np.sin(2*np.pi*7*t) + 160*t)/R); return fil(np.tanh(3*s)*.3 + .1*ruido(d), 300, 2600)*np.sin(np.pi*t/d)**1.5
grillo = lambda: np.concatenate([np.sin(2*np.pi*4300*ej(.022))*np.sin(np.pi*ej(.022)/.022) if i % 2 == 0 else np.zeros(int(.016*R)) for i in range(7)])
# ---------- instrumentos y secuenciador
def marimba(m, d=.5): f = nota(m); t = ej(d); return (np.sin(2*np.pi*f*t)*np.exp(-t*8) + .35*np.sin(2*np.pi*4*f*t)*np.exp(-t*26) + .12*np.sin(2*np.pi*10*f*t)*np.exp(-t*60))*np.minimum(1, t/.002)
def pizz(m, d=.4): f = nota(m); t = ej(d); return fil(sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(7+4*h))/h for h in range(1, 7)), 60, 4200)*np.minimum(1, t/.003)
def sierra(m, d, br=1400, de=.004): f = nota(m); t = ej(d); return borde(fil(sum(2*((f*(1+q)*t + rng.random()) % 1) - 1 for q in (-de, 0, de))/3, 40, br), min(.02, d/4), min(.08, d/3))
def metal(m, d, br=2600): x = sierra(m, d, br, .006); t = ej(d); return x*(np.minimum(1, t/.03)*(.75 + .25*np.exp(-t*6)))
def cuerdas(ms, d, br=1500): x = np.stack([sum(sierra(m, d, br, .005 + .001*c) for m in ms)/len(ms) for c in (0, 1)], 1); return borde(x, min(.12, d/3), min(.25, d/3))
def coro(ms, d): t = ej(d); x = sum(sum(np.sin(2*np.pi*nota(m)*h*t*(1 + q) + 2.5*np.sin(2*np.pi*5.2*t + q*900)*.12*h + rng.random()*6)*g for h, g in ((1, 1), (2, .55), (3, .32), (4, .1))) for m in ms for q in (-.003, .003)); return borde(x/len(ms)/3, .10, .35)
bombo = lambda: golpe(54, .28, 13, .25, 1200); caja_ = lambda: fil(ruido(.18), 350, 7500)*env(ej(.18), .001, 24)*.8 + golpe(185, .18, 28, .1)*.5; plato = lambda k=70: fil(ruido(.07), 6500, 15000)*env(ej(.07), .001, k); palma = lambda: sum(np.pad(fil(ruido(.09), 900, 4200)*env(ej(.09), .001, 45), (round(o*R), round((.03-o)*R))) for o in (0, .012, .024))*.6; timbal = lambda f=72: golpe(f, .5, 7, .35, 900)
def sec(t0, t1, paso, pistas, db=0.):       # pistas: (funcion(nota) -> sonido, lista de notas o None, volumen, pan)
    for g, L, vol, pan in pistas:
        i = 0
        while t0 + i*paso < t1 - .02:
            m = L[i % len(L)]
            if m is not None: x = np.asarray(g(m) if m is not True else g()); l = int((t1 - t0 - i*paso)*R); pon(t0 + i*paso, borde(x[:l], .001, .02) if len(x) > l > 2000 else x[:max(l, 0)], db + vol, pan, 'musica')
            i += 1
_ = None; X = True; NEG = 60/138       # negra
# 1. los dos bandos: tambores de guerra
P8 = NEG/2; sec(0, A('p03'), P8, [(lambda: timbal(66), [X, _, _, X, X, _, X, _], -9, 0), (lambda: timbal(92), [_, X, _, _, _, X, _, X], -13, .3), (caja_, [_, _, X, _, _, _, X, X], -17, -.2), (lambda m: metal(m, P8*1.8), [45, _, _, 45, 48, _, 47, _], -17, -.3), (lambda m: metal(m, P8*1.8), [52, _, _, 52, 55, _, 54, _], -19, .3)])
pon(0, masa(GP, Z('p02')+.1, 70, .004, .3), 0, 0); pon(0, masa(GM, Z('p02')+.1, 70, .004, .3, (.68, .95)), -1, 0); pon(0, golpe(58, .7, 6, .8, 2500), -5); pon(.02, goma(.34, 330), -13, -.2); pon(.45, goma(.3, 420), -15, .2); pon(A('p01')+.16, aire(.6, 250, 3200, .3), -9)
pon(A('p02')-.02, aire(.24, 700, 6000, .6), -8); pon(A('p02')+.18, pop(480), -9, -.3); pon(A('p02')+.25, pop(600), -9, .3)
# 2. el escondite: de puntillas, risitas y, cuando se hace de noche, grillos y un buho
a, b, c, d = A('p03'), A('p04'), A('p05'), A('p06'); e = A('p07'); PU = [57, _, 60, _, 63, 62, 60, _, 57, _, 60, _, 64, _, 63, _]
sec(a, d, NEG/2, [(lambda m: pizz(m, .35), PU, -6, 0), (lambda m: marimba(m + 24, .3), [_, 57, _, _, _, 60, _, _], -19, .3), (plato, [_, X], -28, -.2)])
pon(a - .05, aire(.35, 400, 5000), -10); pon(a, masa(BP, b - a + .1, 60, .02, .3, (.95, 1.3)), -6); [pon(rng.uniform(a, b), golpe(rng.uniform(110, 210), .06, 60, .8, 2600), -20, rng.uniform(-.8, .8)) for _k in range(int((b-a)*60))]; pon(a + .47, pop(420), -11, .2)
pon(b - .02, aire(.22, 700, 6000, .6), -10); pon(b + .10, muelle(320, .3), -13, -.2); pon(b + .55, goma(.35, 300), -18)
pon(c - .02, aire(.9, 220, 3800, .55), -4); [pon(c + .12 + .062*k, marimba(m, .5), -15, -.6 + .075*k, 'musica') for k, m in enumerate((57, 60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84, 86, 88, 91, 93))]; pon(c + .2, masa(BP, d - c - .2, 40, .5, .15, (1.05, 1.35)), -15)
pon(d - .02, aire(.9, 160, 2400, .5), -7); [pon(d + .55*k**.72/6, tecla(), -9 - .5*k, .3*(-1)**k) for k in range(12)]; pon(d + .3, cuerdas((45, 52, 57, 60), e - d - .3, 700), -13, 0, 'musica'); [pon(q, grillo(), -15, s) for q, s in ((d + .62, -.5), (d + .84, .5), (d + 1.06, -.5), (d + 1.28, .5)) if q < e - .1]
t = ej(.5); [pon(d + .95 + q, np.sin(2*np.pi*np.cumsum(f + 14*np.sin(2*np.pi*6*t))/R)*np.sin(np.pi*t/.5)**1.5*g, -17, .4) for q, f, g in ((0, 350, .6), (.24, 330, 1.))]
# 3. el mayor, tan tranquilo
sec(A('p07'), A('p08'), NEG/2, [(lambda m: pizz(m, .4), [40, _, 43, 44, 45, _, 44, 43], -7, 0), (plato, [_, X], -27, .2)])
for q in (.04, F(6) - A('p07') + .02, F(6) - A('p07') + .16): pon(A('p07') + q, crujido(.10), -17, .1)
def triunfo(t, tono_=0):       # fanfarria corta
    for k, (q, d, ms) in enumerate(((0, .13, (60, 64, 67)), (.15, .13, (60, 64, 67)), (.30, .62, (65, 69, 72)))): [pon(t + q, metal(m + tono_, d + .08, 3200), -17, p, 'musica') for m, p in zip(ms, (-.4, 0, .4))]; pon(t + q, bombo(), -9, 0, 'musica'); pon(t + q, caja_(), -15, 0, 'musica')
def confeti(t): pon(t, pop(300, .12), -5); pon(t, fil(ruido(.3), 1500, 9000)*env(ej(.3), .001, 14), -14)
confeti(A('p08')-.02); triunfo(A('p08')); pon(A('p08'), masa(BM + GM, Z('p08')-A('p08')+.15, 60, .02, .3, (.7, 1.)), -2)
# 4. el puchero, el llanto y la ola
a, b = A('p09'), A('p10'); pon(a - .02, aire(.3, 300, 3000), -13); pon(a + .1, cuerdas((57, 60, 64), (b-a)*.52, 1300), -12, 0, 'musica'); pon(a + (b-a)*.48, cuerdas((56, 59, 64), (b-a)*.55, 1500), -11, 0, 'musica')
for k, m in enumerate((76, 72, 71, 69, 68)): pon(a + .15 + k*(b-a)*.19, pizz(m, .7), -9, .2, 'musica')
t = a + .9
while t < b - .05: pon(t, goma(.09, 620 + 60*rng.random()), -21); t += .13
a, b = A('p10'), A('p11'); pon(a, timbal(60), -5); d = b - a + .02; pon(a, trueno(d)*np.linspace(.15, 1, int(d*R))**2, -4); q = ej(d); pon(a, np.sin(2*np.pi*np.cumsum(180 + 520*(q/d)**2)/R)*.3*(q/d)**1.5, -13); [pon(a + k*.075, caja_(), -29 + 14*k*.075/d, 0, 'musica') for k in range(int(d/.075))]
a, c, e = A('p11'), A('p12'), A('p13'); pon(a, golpe(48, 1.1, 4, .8, 3000), -2); pon(a, masa(LL, e - a + .1, 90, .004, .35, (.9, 1.3)), 4.5); x = tono(lee('pequeno_g0_20'), 1.); pon(a, borde(x[:int((c-a+.3)*R)], .005, .3), -4); pon(a, borde(fil(ruido(c-a), 900, 6500), .1, .1)*.12, -8)
q = e - c + .5; pon(c - .1, borde(trueno(q, 25, 260), .25, .4), 3); pon(c - .1, borde(fil(ruido(q), 300, 4200), .4, .35)*.16, -3); pon(c, masa(GM, e - c + .1, 60, .02, .3, (.75, 1.05)), 0); sec(c, e, NEG/4, [(lambda: timbal(62), [X, _, X, X], -9, 0)]); pon(e - .28, plaf(), -5)
# 5. flotadores: guitarrita de playa
U = NEG*.5; AC = [(60, 64, 67, 72), (65, 69, 72, 77), (67, 71, 74, 79), (60, 64, 67, 72)]
for k in range(int((Z('p13') - A('p13'))/U)): ms = AC[k//2 % 4]; [pon(A('p13') + k*U + j*.012 + (.03 if k % 2 else 0), pizz(m, .42), -17 - 3*(k % 2), .25, 'musica') for j, m in enumerate(ms if k % 2 == 0 else ms[::-1])]
q = Z('p14') - A('p13'); pon(A('p13'), borde(fil(ruido(q), 250, 2600), .1, .3)*(.6 + .4*np.sin(2*np.pi*.8*ej(q)))*.08, -7); x = lee('mayor_g1_11'); pon(A('p13') + .10, fil(x, 200, 5200), -11, .45)
confeti(A('p14')-.02); triunfo(A('p14'), 2); pon(A('p14'), masa(BP, Z('p14')-A('p14')+.15, 60, .02, .3, (.95, 1.3)), -1); pon(A('p14'), plaf(), -10)
# 6. la pizza
a, b = A('p15'), A('p16'); pon(a, coro((60, 64, 67, 72, 76), b - a - .25), -9, 0, 'musica'); [pon(a + .08 + .11*k, marimba(m, .9), -17, -.5 + .2*k, 'musica') for k, m in enumerate((84, 88, 91, 96, 100, 103))]; d = .75; pon(b - d, trueno(d)*np.linspace(0, 1, int(d*R))**2, 0); pon(b - .09, golpe(150, .2, 24, .8, 3000), -4)
a, b, c = A('p16'), A('p17'), A('p18'); pon(a, borde(trueno(b-a+.1, 30, 240), .05, .1), 4); pon(a, masa(GP, b - a + .08, 70, .02, .1), 1); pon(a, masa(GM, b - a + .08, 70, .02, .1, (.68, .95)), 0); [pon(rng.uniform(a, b), fil(golpe(rng.uniform(80, 160), .08, 50, .8, 2500), 90), -17, rng.uniform(-.9, .9)) for _k in range(int((b-a)*70))]; sec(a, b, NEG/4, [(lambda: timbal(62), [X, _, X, X], -8, 0), (caja_, [_, X, _, X], -17, 0), (lambda m: metal(m, NEG/3), [45, 45, 48, 45, 50, 45, 52, 45], -16, 0)])
d = c - b; pon(b - .02, aire(d + .1, 90, 900, .75), -1); x = masa(GP + GM, d, 50, .05, .1, (.5, .7)); pon(b, fil(x, 60, 700), -1); pon(b, golpe(44, .8, 5, .3, 500), -3); pon(b + .42, golpe(44, .8, 5, .3, 500), -4)       # camara lenta
pon(c + .08, aire(.45, 500, 5200, .25), -7); pon(c + .08, pop(260, .12), -9); pon(c + .52, golpe(66, .8, 5, .3, 900), -4)
[pon(c + .72 + .42*i, grillo(), -21, -.4) for i in range(2)]
b = A('p18b'); [pon(b + .02 + q, metal(m, d, 2400), -4, 0, 'musica') for q, d, m in ((0, .16, 58), (.19, .16, 57), (.38, .42, 56))]
# 7. papa
a = A('p19'); [pon(q, crujido(.13), 3, .1) for q in np.arange(a + .02, I(15) - .16, .19)]; pon(I(15) - .13, goma(.10, 700), -17); sec(I(15) + .30, A('p20'), NEG/2, [(lambda m: pizz(m, .35), [45, _, 48, 47, 46, _, 45, _], -7, 0)]); [pon(a + q, np.sin(2*np.pi*np.cumsum(f + 900*np.sin(2*np.pi*22*ej(.11)))/R)*np.sin(np.pi*ej(.11)/.11)**2, -29, .6) for q, f in ((.12, 3300), (.27, 3700), (1.25, 3400), (1.42, 3000))]       # pajaritos
a = A('p20'); pon(a + .02, aire(.42, 300, 4500, .7), -3); [pon(a + .24 + .10*k + rng.uniform(0, .02), golpe(120 - 6*k, .10, 40, 1., 3200), -7 - 1.2*k, rng.uniform(-.7, .7)) for k in range(9)]; pon(a + .3, golpe(46, 1.2, 3.2, .3, 700), -2); pon(a + .3, cuerdas((38, 45, 50, 51), Z('p21') - a - .35, 700), -13, 0, 'musica')
a = A('p21'); t = ej(.16); pon(a + .60, np.sin(2*np.pi*np.cumsum(240 - 900*t + 5200*t*t)/R)*np.sin(np.pi*t/.16)*.7, -5); pon(a + 1.10, plaf(), -8, .2)
# 8. persecucion: galope a toda pastilla
a, b, c = A('p22'), A('p24'), A('p25'); S = NEG/4*.86; pon(a, golpe(60, .6, 6, .9, 3000), -3); GA = [57, 57, 57, _, 57, 57, 57, _, 57, 57, 62, _, 64, _, 65, _, 57, 57, 57, _, 57, 57, 62, _, 65, 64, 62, _, 61, _, 57, _]
sec(a, b, S, [(lambda m: metal(m + 12, S*1.3, 3400), GA, -15, -.2), (lambda m: pizz(m - 12, .2), [50, _, 57, _], -9, 0), (bombo, [X, _, _, _], -9, 0), (caja_, [_, _, X, _], -15, .1), (plato, [_, X], -24, .3)]); q = b - a; pon(a, borde(trueno(q, 30, 260), .05, .1), 0); pon(a, masa(GP + GM, q, 90, .02, .2, (.75, 1.2)), -3); x = lee('papa_g0_11'); pon(F(17) + .16, x, -5, .1)
GB = [m + 3 if m else m for m in [57, 57, 57, _, 60, 60, 60, _, 64, _, 62, _, 60, _, 62, _, 64, 64, 64, _, 65, _, 64, _, 62, _, 60, _, 57, _, 60, _]]
sec(b, c + .28, S, [(lambda m: metal(m + 12, S*1.3, 3800), GB, -15, -.2), (lambda m: metal(m + 16, S*1.3, 3800), GB, -18, .3), (lambda m: pizz(m - 9, .2), [48, _, 55, _], -9, 0), (bombo, [X, _, _, _], -9, 0), (caja_, [_, _, X, _], -15, .1), (palma, [_, _, X, _], -17, 0)]); pon(b, masa(BP + BM, c - b + .3, 70, .05, .3, (.8, 1.2)), -4)
# 9. se miran: se corta la musica y vuelve la tension, que enlaza con el primer segundo
t = ej(.3); pon(c + .26, fil(np.sin(2*np.pi*np.cumsum(500*np.exp(-t*8) + 60)/R)*.5 + .25*ruido(.3), 200, 3000)*np.exp(-t*6), -9); pon(c + .5, goma(.22, 380), -13); d = FIN - c - .5; pon(c + .5, masa(GP + GM, d, 60, d*.9, .004, (.7, 1.15)), 1); pon(c + .5, trueno(d)*np.linspace(0, 1, int(d*R))**2, 1); pon(c + .5, aire(d, 300, 5000, .97), -4)
# ---------- mezcla: la musica y el griterio se apartan cuando alguien habla
e = np.sqrt(np.convolve(v**2, np.ones(5760)/5760, 'same')); g = np.clip(e/.045, 0, 1); g = np.convolve(g, np.ones(2400)/2400, 'same')[:, None]; vo = BUS['voz']; r = np.stack([eco(vo[:, 0], .35, 14)[:N]]*2, 1); vz = fil(vo, 85, None); M = vz*1.25 + r*.05 + BUS['musica']*.85*(1 - .62*g) + BUS['efectos']*.72*(1 - .80*g); pico = np.abs(M).max(); M = np.tanh(M*1.35)/1.12; k = int(.003*R); M[:k] *= np.linspace(.3, 1, k)[:, None]; M[-k:] *= np.linspace(1, .3, k)[:, None]
sf.write(V + 'mezcla.wav', M, R); print('mezcla', round(FIN, 2), 's, pico antes', round(pico, 2))
