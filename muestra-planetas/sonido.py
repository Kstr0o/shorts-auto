# Mezcla de la muestra de planetas: sonidos hechos por codigo + musica propia + voz.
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
def grave(d, sub=38): t = np.arange(int(d * SR)) / SR; return faro(np.sin(2 * np.pi * sub * t) * (.7 + .3 * lento(d, 5)) + .5 * ruido(d, 25, 95), .15, d * .5)
def riser(d, a=60, b=420): t = np.arange(int(d * SR)) / SR; k = (t / d) ** 2; return (ruido(d, 200, 3000) * k ** 1.5 * .5 + np.sin(2 * np.pi * np.cumsum(a + (b - a) * k) / SR) * k * .35)
def llamada(d=2.2, f0=92., sube=.35, ronca=.35):
    """Voz de animal grande: armonicos con dos resonancias que se mueven."""
    n = int(d * SR); t = np.arange(n) / SR; k = t / d; f = f0 * (1 + sube * np.sin(np.pi * k ** .7) + .012 * np.sin(2 * np.pi * 5.2 * t) + .02 * lento(d, 9, -1, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.zeros(n)
    for h in range(1, 26):
        fh = f * h; r1, r2 = 330 + 260 * np.sin(np.pi * k), 980 + 420 * k; x += np.sin(ph * h + h) / h ** .7 * (np.exp(-((fh - r1) / 150) ** 2) + .45 * np.exp(-((fh - r2) / 260) ** 2) + .05)
    x *= 1 + ronca * np.sin(2 * np.pi * 27 * t) * lento(d, 3); x += .10 * ruido(d, 300, 2600) * np.abs(x).max(); return faro(x / np.abs(x).max(), .25, .8)
def casco(tam=1.): f = r.uniform(46, 70) / tam; d = .32; t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * np.exp(-t / .018))) / SR) * np.exp(-t / .07) + .55 * ruido(d, 120, 1500) * np.exp(-t / .03) + .12 * ruido(d, 2000, 7000) * np.exp(-t / .05)
def tela(d=.5): return faro(ruido(d, 180, 1700) * np.interp(np.linspace(0, 1, int(d * SR)), [0, .25, 1], [0, 1, 0]) * (.5 + .5 * lento(d, 24)), .02, .2)
def crujido(): d = .12; t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * r.uniform(300, 900) * t) * np.exp(-t / .012) + .7 * ruido(d, 900, 5200) * np.exp(-t / .015))
def aliento(d=1.3): return faro(ruido(d, 260, 1500) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 1.5 + .4 * ruido(d, 60, 200) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 2, .1, .3)
def ola(d=6.): k = np.linspace(0, 1, int(d * SR)); return ruido(d, 90, 900) * np.interp(k, [0, .35, .5, 1], [0, .45, 1, 0]) ** 1.3 + .6 * ruido(d, 900, 7000) * np.interp(k, [0, .38, .52, .8, 1], [0, .05, 1, .3, 0]) ** 1.6
def campana(fs, d=5., dec=1.8): t = np.arange(int(d * SR)) / SR; return faro(sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t / (dec / (1 + i * .5))) / (1 + i * .8) for i, f in enumerate(fs)), .06, .6)
def zumbido(d, f=110.): t = np.arange(int(d * SR)) / SR; return faro(sum(np.sin(2 * np.pi * f * h * t * (1 + .0006 * i) + i) / h ** 1.4 for i, h in enumerate((1, 1.005, 2, 3, 4.01))) * (.75 + .25 * np.sin(2 * np.pi * .27 * t)), .6, .8)
def eco(x, seg=2.2, mez=.3, lo=180, hi=5200):
    n = int(seg * SR); L = 1 << int(np.ceil(np.log2(len(x) + n))); o = np.zeros_like(x)
    for c in range(2):
        h = filt(r.standard_normal(n) * np.exp(-np.arange(n) / SR * 6.2 / seg), lo, hi); h /= np.sqrt((h ** 2).sum()); o[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], L) * np.fft.rfft(h, L), L)[:len(x)]
    return x * (1 - mez * .3) + o * mez


def pip(f=880, d=.09): t = np.arange(int(d * SR)) / SR; return np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t / (d * .4)) * .5 + np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / (d * .3)) * .3   # aviso corto de los paneles
def clic(): return np.concatenate([pip(420, .05), np.zeros(int(.03 * SR)), pip(1260, .16)])


# --- ambiente por plano ---
ESP, NOC, COS = ('p03', 'p07'), ('p12', 'p13', 'p14', 'p15', 'p16'), ('p11', 'p15', 'p16')
for n, (t0, t1) in P.items():
    d = t1 - t0 + .3
    if n in ESP: pon('fx', t0 - .1, grave(d + .5, 36), .30); continue
    g = dict(p09=.10, p10=.11, p04=.12).get(n, .05 if n in NOC else .075)
    for pan in (-.8, .8): pon('amb', t0 - .15, faro(ruido(d, 110, 800) * lento(d, .4, .3, 1) + .22 * ruido(d, 900, 4000) * lento(d, .5, .05, 1), .15, .15), g, pan)
    if n in ('p01', 'p05', 'p06', 'p08'): pon('amb', t0 - .15, faro(ruido(d, 1800, 7000) * lento(d, 1.3, .0, 1) ** 2, .15, .15), .022, .3)      # hierba
t0, t1 = P['p11'][0], P['p11'][1]
for a, b in ((P['p11'][0], P['p11'][1]), (P['p15'][0], P['p16'][1])):
    for k in np.arange(a - 2.5, b - 1, 3.1): x = ola(6.2); i = max(0, a - k); x = x[int(i * SR):]; x = faro(x[:int((b - max(a, k) + .3) * SR)], .12, .25); pon('amb', max(a, k), x, .16 if a < P['p12'][0] else .10, r.uniform(-.5, .5))

T = lambda k: F[k][0]
t0, t1 = P['p01']; pon('fx', t0, faro(llamada(2.6, 84)[int(.35 * SR):], .02, .5), .34, -.4); pon('fx', t0 + 1.9, llamada(1.9, 118, .2), .10, .6)
t0, t1 = P['p02']; pon('fx', t0 + .15, aliento(1.4), .10); pon('fx', t0 + 1.3, grave(t1 - t0 - .6, 40), .35)
t0, t1 = P['p04']; pon('fx', t0 + 1.2, llamada(2.4, 74, .3), .07, .5); pon('fx', t0 + 2.6, llamada(2., 101, .25), .045, -.6)
t0, t1 = P['p05']
for q in np.linspace(.5, 2.2, 15): pon('fx', t0 + q + r.uniform(-.03, .03), crujido(), .035, -.1)
pon('fx', t0 + .5, tela(1.9), .22, -.1); pon('fx', t0 + 1.7, tela(1.3), .08, .4); pon('fx', t0 + 2.4, llamada(1.6, 176, .4, .1), .06, .45)
t0, t1 = P['p06']
for q in np.arange(.3, t1 - t0 - .3, .62): pon('fx', t0 + q, tela(.22), .05, -.1); pon('fx', t0 + q + .2, crujido(), .025, -.1)
t0, t1 = P['p07']; bo = t0 + 1.15; pon('fx', bo, clic(), .55); pon('fx', bo + .02, golpe(34, 2.8, .35), 1.); pon('fx', bo + .05, grave(t1 - bo + .6, 31), .9); pon('fx', bo + .05, riser(t1 - bo + .1, 40, 120), .22)
t0, t1 = P['p08']; tc = T(8); pon('fx', t0, riser(tc - t0, 48, 130), .20); pon('fx', tc - .06, golpe(30, 3., .1), .9); pon('fx', tc + .5, llamada(1.2, 190, .5, .1), .13, .35)
t0, t1 = P['p09'][0], P['p10'][1]
for i in range(26):                                                            # la estampida: cada animal, cuatro golpes por zancada
    lej = r.uniform(.12, .55) if i else .9; fa = r.random() * .74; pan = r.uniform(-.8, .8) if i else 0.; ini = r.uniform(0, .9) if i else 0.
    for q in np.arange(t0 + ini + fa, t1 - .15, .74):
        for u in (0, .074, .325, .414): pon('fx', q + u + r.uniform(-.012, .012), casco(r.uniform(.9, 1.3)), .17 * lej, pan)
pon('fx', t0, faro(ruido(t1 - t0, 28, 120) * lento(t1 - t0, 7, .5, 1), .5, .4), .55)
for q in np.arange(t0 + .4, P['p09'][1] - .5, .74): pon('fx', q, aliento(.42), .07, .05)
pon('fx', t0 + .3, llamada(1.8, 128, .45), .20, -.4); pon('fx', P['p10'][0] + 1., llamada(2.2, 88, .3), .14, .4)
t0, t1 = P['p11']; fin = T(12) - .35 - (T(11) - .3); pon('fx', t0 + fin * .62, tela(.9), .12, -.4); pon('fx', t0 + fin * .74, tela(.9), .10, .5); pon('fx', t0 + fin * .82, golpe(27, 3., .05), .6)
t0, t1 = P['p12']; pon('fx', t0 + .05, campana((220, 440.5, 661, 1108)), .16, -.05)
for i, q in enumerate(np.linspace(.8, 2.7, 9)): pon('fx', t0 + q, campana((r.choice([164.8, 220, 246.9, 329.6, 440]), 660, 1320), 3., 1.), .05, r.uniform(-.8, .8))
t0, t1 = P['p13'][0], P['p14'][1]; pon('fx', t0, zumbido(t1 - t0 + .4, 110), .10)
for q in np.arange(t0 + .2, t1 - .2, .475): pon('fx', q, casco(1.5), .10, r.uniform(-.2, .3)); pon('fx', q + .05, tela(.25), .03, .1)
pon('fx', P['p14'][0] + .6, llamada(3., 58, .22, .5), .20)
t0, t1 = P['p15'][0], P['p16'][1]; pon('fx', t0, zumbido(t1 - t0, 110), .08); pon('fx', t0 + (P['p15'][1] - t0) * .55, llamada(1., 186, .5, .1), .12, .1)
t0 = P['p16'][0]
for q in np.sort(r.uniform(.4, 4., 34)): pon('fx', t0 + q, casco(1.4), r.uniform(.03, .08), r.uniform(-.8, .8))
for q in np.sort(r.uniform(2.2, 5., 9)): pon('fx', t0 + q, tela(r.uniform(.7, 1.3)), .10, r.uniform(-.8, .8))
pon('fx', t0 + 4.4, llamada(2.8, 84, .3), .20, -.3); pon('fx', t0 + 5.6, llamada(2.4, 62, .2, .5), .13, .5)

# --- avisos de los paneles, en los mismos instantes que hud.py ---
a, b = P['p03']; [pon('fx', a + k * (b - a), pip(q), .10, -.4) for k, q in zip((.04, *G['cortes3']), (660, 880, 520))]
[pon('fx', P[n][0] + q, pip(f), .08, -.4) for n, q, f in (('p01', .5, 880), ('p04', .4, 740), ('p05', .5, 990), ('p06', .05, 660), ('p11', .8, 330), ('p14', .6, 1175))]
[pon('fx', P['p12'][0] + .67 + k * .667, pip(392, .16), .13) for k in range(int((P['p12'][1] - P['p12'][0] - .67) / .667))]
a, b = P['p15']; pon('fx', a + (b - a) * .85, pip(1175, .16), .16, -.3); a = P['p16'][0]; [pon('fx', a + .9 + 4.2 * k ** .6, pip(700 + 500 * k, .045), .035, -.4) for k in np.linspace(.03, 1, 26)]

# --- musica propia ---
def lee(f):
    x = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(x, np.float32).reshape(-1, 2).astype(float)
def musica(f, t0, t1, g, ent=.6, sal=1., desde=0.):
    x = lee(os.path.join(A.musica, f))[int(desde * SR):]; n = min(len(x), int((t1 - t0) * SR)); x = x[:n] / (np.sqrt((x[:n] ** 2).mean()) + 1e-9) * .1
    k = np.arange(n) / SR; e = np.minimum(1, k / ent) * np.minimum(1, np.maximum(0, (n / SR - k) / sal)); i = int(t0 * SR); MIX['mus'][i:i + n] += x * e[:, None] * g
musica('misterio.ogg', .0, P['p07'][0] + .4, .75, .4, .4, 4.); musica('misterio.ogg', P['p07'][0] + 2.2, P['p09'][0] + .3, .8, .8, .3, 20.); musica('emocion.ogg', P['p09'][0] - .1, P['p11'][1] - 1.6, 1.25, .5, 1.6, 22.); musica('emocion.ogg', P['p14'][0] + .8, DUR, 1.5, 1.6, 1.8, .5)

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
