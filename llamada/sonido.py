# Sonido del caso 1, todo sintetizado (sin muestras de nadie): voces por telefono, ambiente, musica y efectos. Deja voz/caso1/mezcla.wav
import json, os, numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); V = AQ + '/voz/caso1/'; T = json.load(open(V + 'tiempos.json')); R = 48000; rng = np.random.default_rng(7)
I = lambda k: T[k]['ini']; F = lambda k: T[k]['fin']; W = lambda k, n: T[k]['pal'][n][0]
KNOCK = [F(12)+.12, F(12)+.30, F(12)+.48]; ENTRA = F(14)+.18; FIN = F(15)+.06; N = int(FIN*R); M = np.zeros((N, 2)); SUSTO = F(3)+.12
def fil(x, a=None, b=None, p=2):       # paso banda suave por frecuencias
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1/R) + 1e-9; g = np.ones_like(f)
    if a: g /= np.sqrt(1 + (a/f)**(2*p))
    if b: g /= np.sqrt(1 + (f/b)**(2*p))
    return np.fft.irfft(X*(g[:, None] if x.ndim > 1 else g), len(x), axis=0)
def pon(t, x, db=0., pan=0.):
    i = int(t*R); x = np.asarray(x); x = np.stack([x*np.cos((pan+1)*np.pi/4), x*np.sin((pan+1)*np.pi/4)], 1)*1.414 if x.ndim == 1 else x; a, b = max(0, i), min(N, i+len(x))
    if b > a: M[a:b] += x[a-i:b-i]*10**(db/20)
ej = lambda d: np.arange(int(d*R))/R; ruido = lambda d: rng.standard_normal(int(d*R)); env = lambda t, a, k: np.minimum(1, t/a)*np.exp(-t*k)
def borde(x, a=.02, b=.05): n, m = int(a*R), int(b*R); x = x.copy(); x[:n] *= np.linspace(0, 1, n) if x.ndim == 1 else np.linspace(0, 1, n)[:, None]; x[-m:] *= np.linspace(1, 0, m) if x.ndim == 1 else np.linspace(1, 0, m)[:, None]; return x
def eco(x, d, dec, br=5000):       # sala: cola de ruido corta
    t = ej(d); h = fil(ruido(d), 250, br)*np.exp(-t*dec); h /= np.sqrt((h**2).sum()); n = len(x)+len(h); return np.fft.irfft(np.fft.rfft(x, n)*np.fft.rfft(h, n), n)
# --- voces
A, _ = sf.read(V + 'voz.flac'); A = np.pad(A, (0, max(0, N-len(A))))[:N]
def trozo(a, b): x = np.zeros(N); i, j = int(a*R), int(b*R); x[i:j] = borde(A[i:j], .004, .01); return x
tel = [(W(8, 2)-.05, F(8)+.05), (W(12, 5)-.05, F(12)+.05)]       # la operadora se oye por el altavoz del telefono: estamos en el cuarto
limpia = A.copy(); T_ = np.zeros(N)
for a, b in tel: x = trozo(a, b); limpia -= x; T_ += x
T_ = fil(np.tanh(fil(T_, 420, 3300, 4)*7)/4.2, 380, 3600, 3)*1.25
pon(0, limpia, 0); pon(0, T_, 0, .12); VOZ = M.copy(); M[:] = 0; cu = sum(trozo(I(k)-.02, F(k)+.02) for k in (0, 2, 3, 4, 6, 7, 9, 10, 11, 13, 14)); pon(0, eco(cu, .5, 11)[:N], -17)
# --- ambientes: central (murmullo y teclas) y cuarto (noche)
central = [(F(0)+.06, F(1)+.08), (F(3)+.05, I(4)-.05), (F(4)+.05, F(5)+.07), (F(7)+.17, W(8, 2)-.05), (F(11)+.12, W(12, 5)-.05), (ENTRA+2.85, FIN)]
mur = fil(ruido(FIN), 180, 900)*(1 + .5*np.sin(ej(FIN)*2*np.pi*3.1)*np.sin(ej(FIN)*2*np.pi*.7)); mur /= mur.std(); gr = fil(rng.standard_normal((N, 2)), 60, 420); gr /= gr.std()
g = np.zeros(N)
for a, b in central: g[int(a*R):int(b*R)] = 1
g = np.convolve(g, np.ones(960)/960, 'same'); pon(0, mur*g, -44); pon(0, gr*(1-g)[:, None], -46)
for a, b in central:
    t = a+.1
    while t < b-.05: d = ej(.03); pon(t, fil(ruido(.03), 1800, 7000)*env(d, .0008, 220), -34, rng.uniform(-.7, .7)); t += rng.uniform(.07, .28)
# --- efectos
def golpe(f, d, k, ru=.5, br=1800): t = ej(d); x = np.sin(2*np.pi*(f*t + f*.6*(1-np.exp(-t*30))/30))*np.exp(-t*k) + ru*fil(ruido(d), 120, br)*env(t, .001, k*3.2); return np.tanh(x*1.6)
def puerta_toc(): return np.concatenate([golpe(118, .32, 24, .9, 2600)])
for k, t in enumerate(KNOCK): x = puerta_toc(); pon(t, x, -4.5, -.35); pon(t, eco(x, .7, 7), -15, -.35)
def latido(t, db): pon(t, fil(golpe(52, .30, 17, .05), 25, 170), db); pon(t+.21, fil(golpe(46, .32, 15, .05), 25, 150), db-3)
t = SUSTO+.35; per = 1.05
while t < KNOCK[0]-.5: latido(t, -11); t += per; per = max(.62, per*.972)
for t in (F(13)+.12, F(13)+.86): latido(t, -13)       # el silencio antes de 'The end'
def barrido(d, a, b, k=1.): t = ej(d); x = fil(ruido(d), a, b); return x*np.sin(np.pi*np.minimum(1, t/d))**2*k
t = ej(1.6); pon(SUSTO, np.sin(2*np.pi*(62*t - 9*t*t))*env(t, .01, 2.6), -8); q = ej(.9); pon(SUSTO-.02, sum(np.sin(2*np.pi*f*q*(1+.012*np.sin(2*np.pi*6*q)) + p)*env(q, .05, 3.4) for f, p in ((1244, 0), (1318, 1), (1479, 2)))/3, -27)       # se da cuenta
t = ej(1.1); C12 = W(9, 2)-.05; pon(C12+.10, (sum(np.sin(2*np.pi*f*t)*a for f, a in ((2310, 1), (3470, .7), (5120, .5), (6890, .35)))*env(t, .012, 4.5) + .8*fil(ruido(1.1), 4500, 12000)*env(t, .05, 11))/2, -25, .3)       # brillo del cuchillo
a = F(9)+.05
for i in range(1, 5): x = golpe(150 + 14*i, .22, 30, .9, 2200); pon(a + .1 + (i+.25)/2.6, x, -13 + (i > 2)*2, .5); pon(a + .1 + (i+.25)/2.6, eco(x, .4, 11), -23, .5)
m = A[int(I(5)*R):int(F(5)*R)]; m = np.interp(np.arange(0, len(m), .82), np.arange(len(m)), m); m = fil(m, 160, 430, 4); pon(a + .75, borde(m/np.abs(m).max()*.35, .03, .1), -12, .5)       # la madre, amordazada, dentro del armario
t = ej(1.3); x = golpe(74, .9, 6.5, 1.5, 4200); pon(ENTRA, x, -1.5, -.3); pon(ENTRA, eco(x, 1.1, 5), -10, -.3); pon(ENTRA+.02, fil(ruido(.5), 700, 5200)*env(ej(.5), .001, 14), -14, -.3)
for i in range(7): pon(ENTRA + .10 + rng.uniform(0, .42), fil(golpe(rng.uniform(190, 420), .09, 60, 1.2, 5000), 150), -19, rng.uniform(-.7, .2))
pon(KNOCK[2]+.10, barrido(.25, 500, 3000), -28); pon(ENTRA-.32, barrido(.36, 300, 2600), -22)
for b in (.35, .52, .70, .86, 1.02): pon(ENTRA+b, golpe(82, .16, 30, .7, 1500), -14, -.3)       # botas
d = FIN - ENTRA - .3; t = ej(d); f = 690 + 230*np.sin(2*np.pi*t/1.9 - 1.2); s = np.tanh(2.2*np.sin(2*np.pi*np.cumsum(f)/R)); s = fil(s, 400, 1700)*np.minimum(1, t/.25)*np.interp(t, [0, .9, 2.4, 2.75, 3.3], [1, 1, .55, .12, 0]); pon(ENTRA+.3, s, -27, -.25)       # sirena fuera
def timbre(d): t = ej(d); return (np.sin(2*np.pi*440*t) + np.sin(2*np.pi*480*t))*.5*np.minimum(1, np.minimum(t/.01, (d-t)/.02))
r = I(15); pon(r-1.02, timbre(.34), -20, .2); pon(r-.56, timbre(.34), -20, .2); pon(r-.13, fil(ruido(.02), 900, 5000)*env(ej(.02), .001, 260), -14)
# --- musica: colchon tenso que sube, corte en los golpes y acorde calido al final
def acorde(fs, d, br, lento=.6):
    t = ej(d); x = np.zeros((len(t), 2))
    for f in fs:
        for c in (0, 1):
            for de in (-.004, .0035): fa = rng.uniform(0, 1); x[:, c] += 2*((f*(1+de*(1 if c else -1))*t + fa) % 1) - 1
    x = fil(x/len(fs)/2, 45, br, 1.5); return borde(x*(1 + .25*np.sin(2*np.pi*t*lento))[:, None], min(.5, d/4), min(.6, d/3))
n = lambda m: 440*2**((m-69)/12)
pon(0, acorde([n(57), n(60), n(64)], F(3)+.4, 700), -29); L = [SUSTO, I(6)-.1, W(8, 2)-.05, F(9)+.05, F(11)+.12, KNOCK[0]-.02]; H = [[45, 57, 58], [45, 57, 58, 64], [44, 56, 59, 65], [43, 55, 58, 64, 67], [42, 54, 60, 66, 69]]
for k in range(5): pon(L[k]-.15, acorde([n(m) for m in H[k]], L[k+1]-L[k]+.4, 650 + 260*k, 2.2 + .7*k), -31 + k*.8)
d = KNOCK[0]-F(11)-.1; pon(F(11)+.1, barrido(d, 200, 1500)*np.linspace(0, 1, int(d*R))**2, -26)
pon(KNOCK[2]+.1, acorde([n(33), n(45), n(46)], ENTRA-KNOCK[2], 420, 3.), -24); pon(ENTRA+.8, acorde([n(41), n(53), n(60), n(64), n(69)], 2.3, 1500, .3), -25); pon(ENTRA+2.75, acorde([n(45), n(57), n(60), n(64)], FIN-ENTRA-2.75, 800, .3), -27)
# --- acabado
v = np.sqrt(np.convolve(A**2, np.ones(7200)/7200, 'same')); M = VOZ + M*(1 - .42*np.clip(v/.05, 0, 1))[:, None]; pico = np.abs(M).max(); M = np.tanh(M*1.15)/1.05; M[:int(.004*R)] *= np.linspace(0, 1, int(.004*R))[:, None]; M[-int(.01*R):] *= np.linspace(1, 0, int(.01*R))[:, None]
sf.write(V + 'mezcla.wav', M, R); print('mezcla', round(FIN, 2), 's, pico antes', round(pico, 2))
