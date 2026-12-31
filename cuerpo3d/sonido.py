# Sonido de la muestra, todo sintetizado (sin muestras de nadie): voz.flac + ambiente, efectos y musica > mezcla.wav
import json, os, numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(AQ + '/tiempos.json')); K = json.load(open(AQ + '/marcas.json')); R = 48000; rng = np.random.default_rng(7)
P = {n: (a / 24, b / 24) for n, a, b in K['planos']}; FIN = K['total'] / 24; N = int(FIN * R); M = np.zeros((N, 2)); norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
def W(k, w, n=0): return [p for p in T[k]['pal'] if norm(p[2]) == w][n][0]
def fil(x, a=None, b=None, p=2):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / R) + 1e-9; g = np.ones_like(f)
    if a: g /= np.sqrt(1 + (a / f) ** (2 * p))
    if b: g /= np.sqrt(1 + (f / b) ** (2 * p))
    return np.fft.irfft(X * (g[:, None] if x.ndim > 1 else g), len(x), axis=0)
def pon(t, x, db=0., pan=0.):
    i = int(t * R); x = np.asarray(x); x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414 if x.ndim == 1 else x; a, b = max(0, i), min(N, i + len(x))
    if b > a: M[a:b] += x[a - i:b - i] * 10 ** (db / 20)
ej = lambda d: np.arange(int(d * R)) / R; ruido = lambda d: rng.standard_normal(int(d * R)); env = lambda t, a, k: np.minimum(1, t / a) * np.exp(-t * k)
def borde(x, a=.02, b=.05): n, m = int(a * R), int(b * R); x = x.copy(); f = lambda v: v if x.ndim == 1 else v[:, None]; x[:n] *= f(np.linspace(0, 1, n)); x[-m:] *= f(np.linspace(1, 0, m)); return x
def golpe(f, d, k, ru=.5, br=1800): t = ej(d); return np.tanh(1.6 * (np.sin(2 * np.pi * (f * t + f * .6 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * k) + ru * fil(ruido(d), 120, br) * env(t, .001, k * 3.2)))
def barrido(d, a, b, sube=False): t = ej(d) / d; x = fil(ruido(d), a, b); return x * (t ** 2.2 * np.minimum(1, (1 - t) / .06) if sube else np.sin(np.pi * t) ** 2)
def viscoso(d, dens=60, grave=1.):
    """Ruido humedo: muchas burbujitas cortas con el tono subiendo."""
    x = np.zeros(int((d + .2) * R))
    for t in np.sort(rng.uniform(0, d, int(d * dens))):
        l = rng.uniform(.012, .055); q = ej(l); f = rng.uniform(180, 850) * grave; b = np.sin(2 * np.pi * (f * q + f * rng.uniform(4, 14) * q ** 2)) * np.sin(np.pi * q / l) ** 1.5 * rng.uniform(.2, 1) ** 2; i = int(t * R); x[i:i + len(b)] += b
    return borde(x + .25 * fil(rng.standard_normal(len(x)), 300, 1500) * np.abs(fil(rng.standard_normal(len(x)), None, 14)) * 8, .05, .15)
def latido(t, db): pon(t, fil(golpe(52, .30, 17, .05), 25, 170), db); pon(t + .24, fil(golpe(46, .32, 15, .05), 25, 150), db - 3)
def tic(f=2600): t = ej(.03); return fil(ruido(.03), f * .7, f * 1.5) * env(t, .0008, 190)
n_ = lambda m: 440 * 2 ** ((m - 69) / 12)
def acorde(ms, d, br, lento=.4):
    t = ej(d); x = np.zeros((len(t), 2))
    for m in ms:
        for c in (0, 1):
            for de in (-.004, .0035): x[:, c] += 2 * ((n_(m) * (1 + de * (1 if c else -1)) * t + rng.uniform()) % 1) - 1
    return borde(fil(x / len(ms) / 2, 45, br, 1.5) * (1 + .25 * np.sin(2 * np.pi * t * lento))[:, None], min(.6, d / 4), min(.7, d / 3))
# --- fuera: aprieta, limpia, vuelve
a, b = P['aprieta'][0], P['pasta'][1]; pon(a, viscoso(b - a, 55), -21); pon(a, viscoso(b - a, 26, .55), -20, -.2); pon(P['pasta'][0], viscoso(1.6, 90, 1.2), -20, .2)
a, b = P['gasa']; pon(a, fil(ruido(b - a), 900, 6500) * np.sin(np.pi * np.minimum(1, ej(b - a) / (.85 * (b - a)))) ** 2 * (1 + .5 * np.sin(ej(b - a) * 40)), -30)
a, b = P['meses']; d = b - a
for k in range(3): pon(a + d * k / 3, barrido(d / 3, 250, 1800), -29, (-.5, .5, -.3)[k]); pon(a + d * k / 3 + .03, golpe(160, .2, 26, .4, 2500), -19)
q = ej(d * .9); pon(a, np.sin(2 * np.pi * np.cumsum(55 + 60 * (q / d) ** 2) / R) * np.minimum(1, q / .5) * np.minimum(1, (d * .9 - q) / .2), -21)
# --- entramos
a, b = P['abre']; pon(a - 1.1, barrido(1.35, 200, 2600, True), -19); pon(a + .25, golpe(44, 1.5, 3.2, .5, 700), -7); pon(a + .25, viscoso(1.7, 70, .7), -20); pon(a + .3, barrido(1.6, 120, 900), -19)
dentro = [(P['abre'][0] + .6, P['bolsa'][1]), P['cebolla'], (P['dentro'][0], W(10, 'revienta') + .34)]
g = np.zeros(N)
for x, y in dentro: g[int(x * R):int(y * R)] = 1
g = np.convolve(g, np.ones(9600) / 9600, 'same'); agua = fil(rng.standard_normal((N, 2)), 40, 210); agua /= agua.std(); pon(0, agua * g[:, None], -39)
for x, y in dentro:
    t, per = x + .3, 1.0
    while t < y - .4: latido(t, -17 if y < P['dentro'][0] else -14); t += per; per = per if y < P['dentro'][0] else max(.52, per * .955)
t = W(4, 'bolsa'); q = ej(1.2); pon(t - .05, sum(np.sin(2 * np.pi * f * q) * z for f, z in ((587, 1), (880, .6), (1174, .3))) * env(q, .02, 3.4), -27); pon(W(4, 'puntito') - .05, golpe(110, .4, 13, .1), -15)
# --- celulas: se enrosca, sueltan escamas
a, b = P['tira']; t = W(5, 'revés'); pon(t - 1.1, barrido(1.7, 300, 1500), -25); pon(t - 1.0, viscoso(1.5, 40, .8), -26); pon(t + .45, golpe(82, .6, 9, .3), -14)
for (a, b), z in ((P['fuera'], 26), (P['hacia'], 40), ((P['queda'][0] + 1.4, P['queda'][1]), 16)):
    for t in rng.uniform(a, b, int((b - a) * z)): pon(t, tic(rng.uniform(1800, 5200)), rng.uniform(-40, -31), rng.uniform(-.8, .8))
a, b = P['cebolla']
for k in range(9): t = a + (b - a) * (k + .4) / 9.3; pon(t, golpe(120 + 9 * k, .16, 30, .8, 1600), -20 + .4 * k); pon(t, viscoso(.14, 60, .8), -24)
a, b = P['muerta']; pon(a, barrido(b - a, 700, 5000), -31); [pon(t, tic(rng.uniform(1500, 6000)), rng.uniform(-40, -32), rng.uniform(-.9, .9)) for t in rng.uniform(a, b, 130)]; pon(W(8, 'piel') - .04, golpe(58, 1., 5, .4, 900), -9)
# --- aprieta por dentro y se queda la bolsa
a, b = P['dentro']; s = W(9, 'sale') - .3; pon(a + .6, viscoso(s - a - .5, 35, .5), -22); pon(s, viscoso(b - s, 95), -18); a, b = P['queda']; pon(a + .1, barrido(.7, 200, 1400), -24)
# --- revienta
a, b = P['revienta']; h, r = W(10, 'demasiado'), W(10, 'revienta') + .36; pon(a + .3, viscoso(r - a - .3, 40, .5), -20); d = r - h + .5; q = ej(d); pon(h - .5, np.tanh(2 * np.sin(2 * np.pi * np.cumsum(70 + 160 * (q / d) ** 2) / R)) * (q / d) ** 1.6, -23); pon(h - .5, barrido(d, 200, 3000, True), -22)
pon(r, golpe(40, 1.6, 3., .9, 700), -4); pon(r, viscoso(.4, 260, .8), -13); pon(r + .05, viscoso(b - r - .3, 70, .7), -20); pon(r, fil(ruido(.3), 400, 3800) * env(ej(.3), .001, 26), -17); q = ej(b - r); pon(r, (np.sin(2 * np.pi * 3150 * q) * .5 + np.sin(2 * np.pi * 3180 * q) * .5) * env(q, .3, .5), -44)
for k in range(4): latido(r + .9 + .62 * k, -9)
# --- musica: colchon tenso
L = [0, P['meses'][0], P['punto'][0], P['abre'][0] + .3, P['tira'][0], P['cebolla'][0], P['dentro'][0], P['revienta'][0], r, FIN + .5]; H = [[45, 57, 58], [45, 57, 60], [44, 56, 59], [40, 52, 55, 59], [45, 57, 60, 64], [43, 55, 58, 62], [41, 53, 56, 60], [40, 52, 58, 59], [28, 40, 41, 52]]
for k in range(9): pon(L[k] - .1, acorde(H[k], L[k + 1] - L[k] + .4, (520, 620, 480, 420, 900, 700, 560, 800, 380)[k], .35 + .1 * k), (-31, -30, -31, -29, -31, -30, -30, -28, -24)[k])
# --- mezcla: la voz manda
A, sr = sf.read(AQ + '/voz.flac'); A = np.interp(np.arange(int(len(A) * R / sr)) * sr / R, np.arange(len(A)), A) if sr != R else A; A = fil(np.pad(A, (0, max(0, N - len(A))))[:N], 70, None); A *= .11 / np.sqrt((A[np.abs(A) > .02] ** 2).mean())
v = np.sqrt(np.convolve(A ** 2, np.ones(7200) / 7200, 'same')); M = np.stack([A, A], 1) + M * (1 - .45 * np.clip(v / .06, 0, 1))[:, None]; M = np.tanh(M * 1.1) / 1.05; M[:480] *= np.linspace(0, 1, 480)[:, None]; M[-4800:] *= np.linspace(1, 0, 4800)[:, None]
sf.write(AQ + '/mezcla.wav', M, R); print('mezcla', round(FIN, 2), 's')
