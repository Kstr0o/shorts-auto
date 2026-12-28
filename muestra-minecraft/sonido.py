# Mezcla de la muestra: efectos hechos por codigo + musica propia + voz.
# Uso: python sonido.py guion.json salida.wav [--voz voz.wav] [--musica carpeta]
import sys, json, subprocess, argparse, os, wave
import numpy as np
SR = 48000
a = argparse.ArgumentParser(); a.add_argument('guion'); a.add_argument('salida'); a.add_argument('--voz'); a.add_argument('--musica', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'musica')); A = a.parse_args()
G = json.load(open(A.guion)); F = G['frases']; P = {n: (f0 / 24, f1 / 24) for n, f0, f1 in G['planos']}; DUR = G['planos'][-1][2] / 24; N = int(DUR * SR)
r = np.random.default_rng(1); MIX = {k: np.zeros((N + SR * 6, 2)) for k in ('amb', 'fx', 'mus')}


def filt(x, lo=None, hi=None, orden=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); H = np.ones_like(f)
    if hi: H = H / np.sqrt(1 + (f / hi) ** (2 * orden))
    if lo: H = H * (f / lo) ** orden / np.sqrt(1 + (f / lo) ** (2 * orden))
    return np.fft.irfft(X * H, len(x))
def ruido(d, lo=None, hi=None): x = filt(r.standard_normal(int(d * SR)), lo, hi); return x / (np.abs(x).max() + 1e-9)
def env(d, at, dec, p=1.): t = np.arange(int(d * SR)) / SR; return np.minimum(1, t / max(at, 1e-4)) * np.exp(-np.maximum(0, t - at) / dec) ** p
def lento(d, hz, a=0., b=1.):
    n = int(d * SR); k = max(4, int(d * hz) + 4); return np.interp(np.arange(n) / SR * hz, np.arange(k), r.uniform(a, b, k))
def pon(cap, t, x, g=1., pan=0.):
    i = int(t * SR); x = np.asarray(x); 
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(MIX[cap]) - i); L, R = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    MIX[cap][i:i + n] += np.stack([x[:n] * L, x[:n] * R], 1) * g * 1.41
def faro(x, a=.05, b=.2): n = len(x); k = np.arange(n) / SR; return x * np.minimum(1, k / a) * np.minimum(1, (n / SR - k) / b)


# --- sonidos ---
def golpe(f=60, d=.9, duro=.5):
    t = np.arange(int(d * SR)) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-t / .03))) / SR
    return np.sin(ph) * np.exp(-t / (d * .28)) + duro * ruido(d, 200, 2600) * np.exp(-t / .035)
def bloque(tam=1.): f = r.uniform(130, 240) / tam; d = .22; t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t / .03) + .8 * ruido(d, 500, 4200) * np.exp(-t / .022)) * .6
def piedra(d, f=90):
    """Piedra que roza contra piedra: ruido grave con tirones."""
    n = int(d * SR); x = ruido(d, 45, 420) + .35 * ruido(d, 600, 2400); s = lento(d, 17) ** 2.2 * (.5 + .5 * lento(d, 3)); g = np.sin(2 * np.pi * np.cumsum(f * (.8 + .35 * lento(d, 6))) / SR) * .5
    return faro((x + g) * s, .12, .35)
def chapuzon(g=1., d=1.4): return ruido(d, 260, 5200) * env(d, .012, .24 * g) + .7 * ruido(d, 70, 420) * env(d, .02, .16)
def grave(d, sub=38): t = np.arange(int(d * SR)) / SR; return faro(np.sin(2 * np.pi * sub * t) * (.7 + .3 * lento(d, 5)) + .5 * ruido(d, 25, 95), .15, d * .5)
def metal(fs, d=1.2, dec=.35): t = np.arange(int(d * SR)) / SR; return sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t / (dec / (1 + i * .5))) / (1 + i * .6) for i, f in enumerate(fs)) + .4 * ruido(d, 2500, 9000) * np.exp(-t / .012)
def madera(f=420): d = .3; t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * t) * np.exp(-t / .035) + .5 * np.sin(2 * np.pi * f * 2.6 * t) * np.exp(-t / .016) + .3 * ruido(d, 900, 5000) * np.exp(-t / .008)
def cuerda(d=.5): t = np.arange(int(d * SR)) / SR; f = np.cumsum(260 + 120 * t / d + 40 * np.sin(2 * np.pi * 5 * t)) / SR; return faro(np.sign(np.sin(2 * np.pi * f)) * ruido(d, 500, 2600) * .7, .1, .2)
def pajaro():
    x = np.zeros(int(.7 * SR)); 
    for k in range(r.integers(2, 5)):
        d = r.uniform(.05, .11); t = np.arange(int(d * SR)) / SR; f0 = r.uniform(2600, 4300); y = np.sin(2 * np.pi * np.cumsum(f0 * (1 + r.uniform(-.25, .3) * t / d)) / SR) * np.sin(np.pi * t / d); i = int(k * .13 * SR); x[i:i + len(y)] += y
    return x
def grillo(d): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 31 * t) > .2) * (np.sin(2 * np.pi * 1.55 * t) > .1) * lento(d, 2, .5, 1)
def riser(d, a=60, b=420): t = np.arange(int(d * SR)) / SR; k = (t / d) ** 2; return (ruido(d, 200, 3000) * k ** 1.5 * .5 + np.sin(2 * np.pi * np.cumsum(a + (b - a) * k) / SR) * k * .35)
def eco(x, seg=2.2, mez=.3, lo=180, hi=5200):
    n = int(seg * SR); L = 1 << int(np.ceil(np.log2(len(x) + n))); o = np.zeros_like(x)
    for c in range(2):
        h = filt(r.standard_normal(n) * np.exp(-np.arange(n) / SR * 6.2 / seg), lo, hi); h /= np.sqrt((h ** 2).sum()); o[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], L) * np.fft.rfft(h, L), L)[:len(x)]
    return x * (1 - mez * .3) + o * mez


# --- ambiente por plano ---
for n, (t0, t1) in P.items():
    d = t1 - t0 + .3; noche = n in ('p01', 'p06', 'p07', 'p08', 'p09', 'p10', 'p11', 'p12', 'p13')
    for pan in (-.8, .8): pon('amb', t0 - .15, faro(ruido(d, 120, 900) * lento(d, .45, .25, 1) + .25 * ruido(d, 900, 4200) * lento(d, .45, .05, 1), .15, .15), (.10 if n in ('p06', 'p07', 'p08', 'p09', 'p10', 'p13') else .06) * (.4 if n in ('p11', 'p12') else 1), pan)
    pon('amb', t0 - .15, faro(ruido(d, 250, 900) * lento(d, .8, .1, 1), .15, .15), .05 if noche else .03, .2)
    if n in ('p01', 'p06'): pon('amb', t0, faro(grillo(d), .2, .2), .012, -.4)
    if n in ('p02', 'p03', 'p04', 'p05'):
        for _ in range(int(d * .9)): pon('amb', t0 + r.uniform(0, d - .7), pajaro(), r.uniform(.012, .035), r.uniform(-.9, .9))
def lluvia(t, d, n, g, agua=.0):
    for q in np.sort(r.random(n) ** 1.7) * d: pon('fx', t + q, bloque(r.uniform(.6, 1.5)), g * r.uniform(.3, 1), r.uniform(-.7, .7))
    for q in r.random(int(n * agua)) * d: pon('fx', t + 1.7 + q, chapuzon(r.uniform(.4, 1)), g * r.uniform(.2, .6), r.uniform(-.7, .7))

T = lambda k: F[k][0]
t = P['p01'][0]; pon('fx', t + 1.05, piedra(.9), .55); pon('fx', t + 1.36, golpe(44, 1.5, .7), .95); pon('fx', t + 1.36, grave(2.6), .5); lluvia(t + 1.4, 2.2, 60, .16, .5); lluvia(t, 1.2, 6, .07)
t = P['p02'][0]; pon('fx', t + 2.42, metal((523, 1310, 2140, 3010), .7, .16), .09, .3); pon('fx', t + 3.75, chapuzon(.7), .10, .35); lluvia(t + .4, 4, 7, .05)
t = P['p03'][0]; pon('fx', t + .25, madera(300), .22, -.4); pon('fx', T(3) + .1, madera(620), .22, -.3)
for k, f in ((4, 560), (5, 500)): pon('fx', T(k) - .1, piedra(.5), .4); pon('fx', T(k) + .1, golpe(50, .9, .8), .7); pon('fx', T(k) + .16, madera(f), .22, -.3); lluvia(T(k) + .1, .9, 26, .13, .5)
t0, t1 = P['p04']
for q in np.arange(t0 + .15, t1 - 1.0, .35): pon('fx', q, bloque(.8) if int((q - t0) / .35) % 2 else madera(700), .14, .25)
for k in range(3): pon('fx', t1 - .75 + k * .2, madera(880 + 90 * k), .06, -.2)
t = P['p05'][0]; lluvia(t + .8, 2., 9, .14, .7)
t0, t1 = P['p06']
for q in np.arange(t0 + .3, t1 - .3, .62): pon('fx', q, cuerda(.42), r.uniform(.03, .06), .1); pon('fx', q + .3, bloque(.6), .05, .15)
t = P['p07'][0]; pon('fx', T(9) - .05, golpe(38, 2.6, .15), .8); pon('fx', t + 1.3, piedra(.8, 70), .62); lluvia(t + 1.4, .7, 14, .1); pon('fx', t, grave(P['p07'][1] - t + .6, 41), .22)
t0, t1 = P['p08']; pon('fx', t0, riser(t1 - t0 - .1, 45, 160), .30); pon('fx', t0, grave(t1 - t0 + .4, 34), .5)
for k in range(2): pon('fx', t0 + .6 + 2.6 * k, faro(ruido(2.2, 40, 260) * np.sin(np.pi * np.linspace(0, 1, int(2.2 * SR))) ** 2, .3, .5), .4)
t0, t1 = P['p09']; t2 = T(12) - T(11) + .35; pon('fx', t0 + .5, piedra(.8, 60), .6, -.2); pon('fx', t0 + .62, golpe(33, 3., .25), 1.); pon('fx', t0 + .7, metal((311, 622, 933, 1244, 1866), 3.2, 1.1), .06); lluvia(t0 + .6, 1.4, 30, .09)
pon('fx', t0 + t2 + .45, piedra(t1 - t0 - t2 + .6, 52), .85); lluvia(t0 + t2 + .5, 1.6, 34, .1); pon('fx', t0 + t2, grave(2.6, 36), .4)
t0, t1 = P['p10']; pon('fx', t0, faro(ruido(t1 - t0 + .3, 300, 1600) * np.linspace(0, 1, int((t1 - t0 + .3) * SR)) ** 2, .1, .1), .06)
t0, t1 = P['p11'][0], P['p12'][1]; d = t1 - t0
pon('fx', t0, golpe(30, 3.4, .1), .9); x = np.arange(int(d * SR)) / SR; z = sum(np.sin(2 * np.pi * f * x + 3 * np.sin(2 * np.pi * .23 * x + i)) for i, f in enumerate((49, 73.6, 98.3, 147, 155.8))); pon('fx', t0, faro(z / 5 * lento(d, 1.2, .5, 1), .25, .4), .34)
for q in np.arange(0, d, .055): pon('fx', t0 + q + r.uniform(0, .05), bloque(r.uniform(.5, 1.)), r.uniform(.01, .05) * (1.8 if t0 + q > P['p12'][0] else .8), r.uniform(-.9, .9))
for q in np.arange(.2, d, .8): pon('fx', t0 + q, faro(ruido(.7, 400, 3800)[::-1] * np.linspace(0, 1, int(.7 * SR)) ** 3, .05, .02), .09, r.uniform(-.8, .8))
t0, t1 = P['p13']; pon('fx', t0 + .35, piedra(3.6, 45), .8); pon('fx', t0 + .3, grave(4.6, 32), .75); lluvia(t0 + .5, 4.4, 90, .10, .7)
pon('fx', t0 + .6, faro(ruido(5.4, 200, 3600) * np.interp(np.linspace(0, 1, int(5.4 * SR)), [0, .25, .7, 1], [0, 1, .5, 0]), .2, .4), .20)
pon('fx', t0 + 6.1, golpe(28, 3.6, .4), 1.); pon('fx', t0 + 6.12, chapuzon(3.2, 3.4), .34); pon('fx', t0 + 6.1, grave(3., 30), .6)

# --- musica propia (pad de misterio hasta que abre los ojos, piano con emocion al final) ---
def lee(f):
    x = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(x, np.float32).reshape(-1, 2).astype(float)
def musica(f, t0, t1, g, ent=.6, sal=1., desde=0.):
    x = lee(os.path.join(A.musica, f))[int(desde * SR):]; n = min(len(x), int((t1 - t0) * SR)); x = x[:n] / (np.sqrt((x[:n] ** 2).mean()) + 1e-9) * .1
    k = np.arange(n) / SR; e = np.minimum(1, k / ent) * np.minimum(1, np.maximum(0, (n / SR - k) / sal)); i = int(t0 * SR); MIX['mus'][i:i + n] += x * e[:, None] * g
musica('misterio.ogg', .0, P['p09'][0] + .7, 1.0, .3, .5, 2.); musica('misterio.ogg', P['p09'][0] + 1.5, P['p12'][1] + .4, 1.15, 1.2, .6, 24.); musica('emocion.ogg', P['p13'][0] - .1, DUR, 1.7, .5, 1.6, .5)

fx = eco(MIX['fx'][:N], 2.4, .30); amb = MIX['amb'][:N]; mus = MIX['mus'][:N]
if A.voz:
    v = lee(A.voz); vz = np.zeros((N, 2)); n = min(N, len(v)); vz[:n] = v[:n]; act = vz[np.abs(vz).max(1) > .02]; vz *= .125 / (np.sqrt((act ** 2).mean()) + 1e-9)
    e = np.sqrt(np.maximum(0, np.convolve((vz ** 2).mean(1)[::48], np.ones(120) / 120, 'same'))); e = np.minimum(1, e / .05); m = e.copy()
    for i in range(1, len(m)): m[i] = max(e[i], m[i - 1] * .9965)            # baja rapido, sube despacio
    duck = np.interp(np.arange(N) / 48, np.arange(len(m)), m)[:, None]; fx *= 1 - .52 * duck; mus *= 1 - .45 * duck; amb *= 1 - .3 * duck
else: vz = 0
s = vz + fx * .55 + amb + mus; k = np.arange(N) / SR; s *= np.minimum(1, np.maximum(0, (DUR - k) / .35))[:, None]
s = np.tanh(s * 1.15) / 1.15; s *= .89 / np.abs(s).max()
w = wave.open(A.salida, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype('<i2').tobytes()); w.close(); print('mezcla', A.salida, round(DUR, 2), 's')
