# Uso: python sonido.py --guion guion.json --voz voz.wav --mc carpeta_sonidos --musica cancion.mp3 --extra carpeta --salida mezcla.wav
# Los sonidos se leen del Minecraft instalado (sacados antes a wav con el nombre carpeta_nombre) y la musica de fuera: aqui no va ninguno.
import json, argparse, subprocess, os, math, numpy as np
a = argparse.ArgumentParser(); [a.add_argument('--' + k) for k in ('guion', 'voz', 'mc', 'musica', 'extra', 'salida')]; A = a.parse_args(); SR = 48000
G = json.load(open(A.guion)); P = {n: (i / 30, (f - i) / 30) for n, i, f in G['planos']}; TOT = G['planos'][-1][2] / 30; N = int(TOT * SR); T = G['frases']; rng = np.random.default_rng(3)


def lee(f, ini=0., dur=None):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ini), '-i', f] + (['-t', str(dur)] if dur else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
_c = {}
def son(n):
    if n not in _c:
        x = lee(os.path.join(A.mc, n + '.wav')); _c[n] = x / (abs(x).max() + 1e-6)
    return _c[n]
def tono(x, p):
    if p == 1: return x
    i = np.arange(0, len(x) - 1, p); k = i.astype(int); f = (i - k)[:, None]; return (x[k] * (1 - f) + x[np.minimum(k + 1, len(x) - 1)] * f).astype(np.float32)
def filtro(x, bajo=None, alto=None):
    F = np.fft.rfft(x, axis=0); w = np.fft.rfftfreq(len(x), 1 / SR)[:, None]
    if bajo: F *= 1 / np.sqrt(1 + (w / bajo) ** 4)
    if alto: F *= 1 / np.sqrt(1 + (alto / np.maximum(w, 1)) ** 4)
    return np.fft.irfft(F, len(x), axis=0).astype(np.float32)
def rampa(x, e=.004, s=.03):
    x = x.copy(); n, m = min(len(x), int(e * SR)), min(len(x), int(s * SR)); x[:n] *= np.linspace(0, 1, n)[:, None] if n else 1; x[len(x) - m:] *= np.linspace(1, 0, m)[:, None] if m else 1; return x
FX = np.zeros((N + SR * 20, 2), np.float32); AGUA = np.zeros_like(FX)
def pon(t, x, db=0., pan=0., bus=None):
    b = FX if bus is None else bus; i = int(max(0, t) * SR); x = x[:len(b) - i]; g = 10 ** (db / 20); b[i:i + len(x)] += x * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32) * g
def ev(p, t, n, db=0., tn=1., pan=0., dur=None, bajo=None, sale=.03, bus=None):
    x = tono(son(n), tn * rng.uniform(.98, 1.02))
    if dur: x = x[:int(dur * SR)]
    if bajo: x = filtro(x, bajo)
    pon(P[p][0] + t, rampa(x, .002, sale), db, pan, bus)
def soplo(p, t, dur, f0, f1, db=0., pan=0., bus=None):
    """Aire de algo grande que se mueve: ruido con un filtro que sube o baja."""
    n = int(dur * SR); x = rng.standard_normal((n, 2)).astype(np.float32); X = np.zeros_like(x); k = 8
    for j in range(k): c = f0 * (f1 / f0) ** (j / (k - 1)); w = np.maximum(0, 1 - abs(np.linspace(0, k - 1, n) - j))[:, None]; X += filtro(x, c * 1.4, c * .6) * w
    e = np.sin(np.linspace(0, math.pi, n))[:, None] ** 1.5; X *= e; pon(P[p][0] + t, X / (abs(X).max() + 1e-6), db, pan, bus)
def grave(p, t, f0=70, f1=30, dur=.9, db=0., bus=None):
    """Golpe grave que se nota en el pecho."""
    n = int(dur * SR); u = np.linspace(0, 1, n); f = f1 + (f0 - f1) * np.exp(-u * 7); x = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-u * 5); x = np.tanh(x * 1.8); pon(P[p][0] + t, rampa(np.stack([x, x], 1).astype(np.float32), .002, .05), db, 0, bus)
PIE = lee(os.path.join(A.extra, 'piedra.mp3')); PIE /= abs(PIE).max()
def arrastre(p, t, dur, db=-6., tn=.8, ini=1.):
    x = tono(PIE[int(ini * SR):int((ini + dur * tn + .1) * SR)], tn)[:int(dur * SR)]; pon(P[p][0] + t, rampa(x, .02, .15), db)
def empujon(p, t, db=0., tn=1.):
    grave(p, t, 80, 34, .8, -5 + db); ev(p, t, 'irongolem_hit4', -7 + db, .62 * tn); ev(p, t + .02, 'dig_gravel1', -7 + db, .7); ev(p, t + .10, 'dig_gravel2', -10 + db, .62); ev(p, t + .04, 'dig_wood1', -7 + db, .55); arrastre(p, t - .06, .55, -9 + db)
    [ev(p, t + .22 + .09 * k + rng.uniform(0, .05), 'dig_gravel%d' % (1 + k % 3), -15 + db - k, rng.uniform(.8, 1.2), rng.uniform(-.4, .5)) for k in range(5)]
def paso(p, t, db=0.): ev(p, t, 'irongolem_walk%d' % rng.integers(1, 5), -8 + db, .6); grave(p, t, 60, 32, .4, -12 + db); ev(p, t, 'dig_gravel3', -14 + db, .6)
def pasos(p, w, t1, db=0., f0=0., t0=0.):
    k = 1
    while (k * math.pi - f0) / w < t1:
        if (k * math.pi - f0) / w > t0: paso(p, (k * math.pi - f0) / w, db)
        k += 1
def late(p, t, db=-6., tn=1.): ev(p, t, 'warden_heartbeat_1', db, tn)

# ---------- musica ----------
MU = np.zeros_like(FX)
def musica(t0, t1, s0, db, e, s):
    """De t0 a t1 del video suena la cancion desde el segundo s0."""
    x = lee(A.musica, s0, t1 - t0); pon(t0, rampa(x, e, s), db, bus=MU)

# ---------- lo propio de cada historia: sus efectos, sus entradas de musica y FIN, el segundo desde el que la musica sube ----------
d = {k: v[1] for k, v in P.items()}
exec(compile(open(os.path.join(os.environ.get('HISTORIA') or os.path.dirname(os.path.abspath(__file__)), 'pista.py'), encoding='utf-8').read(), 'pista.py', 'exec'))

# ---------- mezcla ----------
V = lee(A.voz)[:N]; V = np.pad(V, ((0, N - len(V)), (0, 0))); V = filtro(V, None, 85); V *= 10 ** (-16 / 20) / (np.sqrt((V[abs(V[:, 0]) > .02] ** 2).mean()) + 1e-6)
e = np.sqrt(np.convolve((V ** 2).mean(1), np.ones(4800) / 4800, 'same')); e = np.convolve(np.clip(e / .06, 0, 1), np.hanning(9600) / np.hanning(9600).sum(), 'same')[:, None]
FX, AGUA, MU = FX[:N], AGUA[:N], MU[:N]; AGUA = filtro(AGUA, 2600)
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
MU *= 10 ** ((-24 - rms(MU)) / 20); fin = (np.arange(N) / SR > FIN)[:, None]; MU *= np.where(fin, 1.6, 1.)
Y = V + (FX * .42 + AGUA * .5) * (1 - .45 * e) + MU * (1 - .40 * e); Y = filtro(Y, None, 28)
print('voz %.1f  efectos %.1f  musica %.1f dB' % (rms(V), rms(FX * .42 + AGUA * .5), rms(MU)))
tmp = A.salida + '.tmp.f32'; Y.astype(np.float32).tofile(tmp)
f = ['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', tmp]
cm = 'acompressor=threshold=-16dB:ratio=2:attack=12:release=160'
r = subprocess.run(f[:1] + ['-hide_banner'] + f[3:] + ['-af', cm + ',ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(r[r.rindex('I:') + 2:].split()[0])
subprocess.run(f + ['-af', cm + ',volume=%.2fdB,alimiter=limit=0.86:attack=3:release=60:level=false' % (-13.6 - I), '-ar', str(SR), '-c:a', 'pcm_s24le', A.salida], check=True); os.remove(tmp); print('LUFS antes %.1f' % I, '->', A.salida)
