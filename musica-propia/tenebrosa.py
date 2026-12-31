"""Musica tenebrosa propia para un Short (sin muestras de nadie). Uso: python tenebrosa.py salida.wav duracion golpe
golpe = segundo donde se deshace el mundo: antes crece, ahi rompe, despues queda vacio y vuelve a crecer hacia el principio."""
import sys, wave, numpy as np
SR = 48000; TOT, G = float(sys.argv[2]), float(sys.argv[3]); N = int(TOT * SR); t = np.arange(N) / SR; rng = np.random.default_rng(31); M = np.zeros((N, 2))
def rampa(*p): return np.interp(t, [a for a, _ in p], [b for _, b in p])
def pon(t0, x, g=1., pan=0.):
    i = int(t0 * SR); j = max(0, -i); i = max(0, i); x = x[j:j + N - i]; M[i:i + len(x)] += x[:, None] * np.array([1 - max(0, pan), 1 + min(0, pan)]) * g
def banda(x, a, b):
    F = np.fft.rfft(x); w = np.fft.rfftfreq(len(x), 1 / SR) + 1e-3; return np.fft.irfft(F / np.sqrt(1 + (w / b) ** 6) / np.sqrt(1 + (a / w) ** 6), len(x))
def eco(x, s=3.2, m=.5):
    n = int(s * SR); L = 1 << int(np.ceil(np.log2(len(x) + n))); y = np.zeros_like(x)
    for c in range(2): r = banda(rng.standard_normal(n), 120, 3200) * np.exp(-np.arange(n) / SR * 5 / s); r /= np.sqrt((r ** 2).sum()); y[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], L) * np.fft.rfft(r, L), L)[:len(x)]
    return x * (1 - m) + y * m
# 1. zumbido grave desafinado en re, con la segunda menor que roza
crece = rampa((0, .55), (G * .6, .7), (G - .05, 1.15), (G + .25, .30), (G + 2.5, .55), (TOT, .8))
for f, g in ((36.71, .5), (36.95, .4), (73.42, .30), (73.9, .28), (77.78, .16), (110., .10)):
    fase = 2 * np.pi * np.cumsum(f * (1 + .0025 * np.sin(2 * np.pi * .13 * t + f))) / SR; x = np.tanh(2.2 * (np.sin(fase) + .5 * np.sin(2 * fase) + .33 * np.sin(3 * fase))); x = banda(x, 30, 420); p = .5 * np.sin(2 * np.pi * .07 * t + f)
    M += (x * g * crece)[:, None] * np.stack([1 - p, 1 + p], 1) * .5
# 2. cuerdas en racimo, muy altas, que suben poco a poco hasta el golpe
s = np.zeros(N)
for k, f in enumerate((587.3, 622.3, 659.3, 698.5, 880., 932.3)):
    sube = 1 + .10 * np.clip(t / G, 0, 1) ** 3 * (t < G); vib = 1 + .006 * np.sin(2 * np.pi * (5.1 + .3 * k) * t + k); fase = 2 * np.pi * np.cumsum(f * sube * vib) / SR; s += np.sin(fase) + .4 * np.sin(2 * fase) + .2 * np.sin(3 * fase)
M += (banda(s, 300, 2600) * (.6 + .4 * np.sin(2 * np.pi * 9 * t)) * rampa((0, .010), (G * .5, .02), (G - .03, .085), (G, 0), (G + 3, 0), (TOT, .03)))[:, None]
# 3. aire que respira
M += (banda(rng.standard_normal(N), 250, 900) * (.5 - .5 * np.cos(2 * np.pi * t / 3.4)) * .10)[:, None]
# 4. latido: cada vez mas junto hasta el golpe
def bum(d=.42, f0=78, f1=36): u = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-u * 26)) / SR) * np.exp(-u * 9)
b = .0
while b < G - .25: pon(b, bum(), .62); pon(b + .24, bum(), .40); b += 1.25 - .55 * b / G
b = G + 3.
while b < TOT - .4: pon(b, bum(), .45); pon(b + .24, bum(), .3); b += 1.25
# 5. piano de caja, dos notas que no casan
def nota(f, d=2.6): u = np.arange(int(d * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * h * u) * np.exp(-u * (1.6 + h)) for h, a in ((1, 1), (2.01, .4), (3.03, .22), (5.4, .10)))
for s0, f in ((.0, 587.3), (.42, 622.3), (G * .33, 587.3), (G * .33 + .42, 830.6), (G * .66, 554.4), (G * .66 + .42, 622.3), (G + 2.0, 587.3), (G + 2.42, 622.3), (G + 4.6, 440.), (G + 5.02, 466.2)): pon(s0, nota(f), .13, .35 if f > 600 else -.35)
# 6. succion y golpe
n = int(1.3 * SR); pon(G - 1.3, banda(rng.standard_normal(n), 200, 3000) * np.linspace(0, 1, n) ** 4, .55)
pon(G, bum(2.2, 120, 28), 1.25); n = int(1.6 * SR); pon(G, banda(rng.standard_normal(n), 60, 1800) * np.exp(-np.arange(n) / SR * 4), .6)
M = eco(M, 3.2, .38); M = np.stack([banda(M[:, c], 45, 20000) + 1.1 * banda(M[:, c], 280, 3000) for c in (0, 1)], 1)  # que se oiga tambien en un movil
M = np.tanh(M * .9 / np.percentile(abs(M), 99.5)); M *= .89 / abs(M).max(); e = int(.01 * SR); M[:e] *= np.linspace(0, 1, e)[:, None]; M[-e:] *= np.linspace(1, 0, e)[:, None]
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((M * 32767).astype('<i2').tobytes()); w.close()
