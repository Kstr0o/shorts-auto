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

d = {k: v[1] for k, v in P.items()}
# 1 gancho
ev('p01', 0, 'random_explode3', -8, .55); arrastre('p01', 0, 1.7, -7, .75, 3.); empujon('p01', .28, 1); ev('p01', .5, 'villager_hit1', -7, 1.32, .3); ev('p01', 1.15, 'villager_hit3', -8, 1.4, .3); ev('p01', .9, 'random_door_open', -14, .5)
empujon('p01', 1.98, 1, .9); arrastre('p01', 1.7, d['p01'] - 1.7, -10, .8, 6.); ev('p01', 2.2, 'villager_hit2', -4, 1.35); ev('p01', 2.75, 'villager_no3', -7, 1.4); ev('p01', 2.9, 'liquid_splash', -17, .8); ev('p01', 3.15, 'liquid_splash', -19, 1.)
# 2 tres noches
for k, b in enumerate((0., d['p02'] * .31, d['p02'] * .60)): empujon('p02', b + .16, 0, 1 + .06 * k); soplo('p02', b - .05, .2, 900, 3000, -20)
# 3 la cama
arrastre('p03', 0, .5, -9, 1.1, 5.); ev('p03', .4, 'dig_wood2', -5, .7); ev('p03', .45, 'random_break', -10, .8); ev('p03', .75, 'villager_no1', -6, 1.4, -.3); soplo('p03', .5, 1.6, 700, 200, -13); ev('p03', 2.2, 'liquid_heavy_splash', -6, .9)
# 4 muro
for i in range(15): ev('p04', .05 + (d['p04'] - .55) * i / 14 + .11, 'dig_stone%d' % (1 + i % 3), -6, rng.uniform(.75, .9), rng.uniform(-.4, .4))
pasos('p04', 6.2, d['p04'], -7); [ev('p04', t, n, -15, q, pp) for t, n, q, pp in ((.3, 'villager_haggle1', 1, .3), (1., 'villager_no2', 1.1, -.4), (1.6, 'villager_haggle2', .95, .4))]
# 5 lo atraviesa
grave('p05', .22, 60, 40, .4, -8); ev('p05', .22, 'dig_stone1', -6, .55); ev('p05', .40, 'dig_stone2', -8, .6); soplo('p05', .36, .28, 300, 1500, -14)
grave('p05', .62, 95, 28, 1.6, 0); ev('p05', .62, 'random_explode1', -1, .8); ev('p05', .62, 'warden_sonic_boom1', -9, .8); ev('p05', .63, 'irongolem_hit4', -6, .5)
[ev('p05', .66 + .07 * k + rng.uniform(0, .05), 'dig_stone%d' % (1 + k % 3), -7 - .6 * k, rng.uniform(.6, 1.1), rng.uniform(-.7, .7)) for k in range(14)]; ev('p05', .8, 'villager_hit1', -8, 1., -.6); ev('p05', .95, 'villager_hit2', -9, .95, .6); pasos('p05', 5, d['p05'], -4, 1.2, 1.)
# 6 9 11 cuenta atras
for k, p in enumerate(('p06', 'p09', 'p11')): empujon(p, .12, 1, 1 + .08 * k); ev(p, .12, 'bell_bell_use01', -13, .5 + .06 * k); late(p, .62, -5, 1 + .1 * k); late(p, 1.05, -7, 1 + .1 * k)
# 7 cadenas
[ev('p07', .1 + .39 * k, 'chain_step%d' % (1, 2, 4)[k % 3], -6, rng.uniform(.8, 1.), (-.5, .5)[k % 2]) for k in range(int(d['p07'] / .39))]; ev('p07', .2, 'irongolem_damage1', -8, .6); ev('p07', .35, 'villager_haggle1', -10, .9, -.5); ev('p07', .9, 'villager_haggle2', -10, .85, .5); ev('p07', .7, 'bell_bell_use02', -15, .9); ev('p07', d['p07'] - .6, 'warden_sonic_charge1', -13, .7)
# 8 se lleva la campana
pasos('p08', 7.2, d['p08'], 0); arrastre('p08', 0, d['p08'], -8, .8, 2.); [ev('p08', math.pi / 9 * k + .1, 'bell_bell_use0%d' % (1 + k % 2), -8 - (k % 2) * 3, rng.uniform(.9, 1.05), -.3) for k in range(int(d['p08'] / (math.pi / 9)))]; ev('p08', .25, 'villager_hit3', -5, 1.05, -.3); ev('p08', 1.1, 'villager_hit1', -6, 1.1, -.3); ev('p08', 0, 'chain_break1', -6, .8)
[ev('p08', .2 + .42 * k, 'chain_step%d' % (1, 2, 4)[k % 3], -11, 1.1) for k in range(int(d['p08'] / .42))]
# 10 grietas
t0 = d['p10'] * .42; x = rng.standard_normal((int((d['p10'] + .1) * SR), 2)).astype(np.float32); pon(P['p10'][0], rampa(filtro(x, 5000, 500), .05, .1) * .12, -5); ev('p10', t0 - .1, 'weather_thunder1', -3, .9); grave('p10', t0, 85, 30, 1.2, -3); ev('p10', t0, 'irongolem_damage2', 0, .75); ev('p10', t0 + .02, 'random_glass1', -10, .5); ev('p10', t0 + .05, 'random_anvil_land', -11, .5); [ev('p10', t0 + .15 + .1 * k, 'dig_stone%d' % (1 + k % 3), -13, 1.5, rng.uniform(-.6, .6)) for k in range(5)]; ev('p10', .2, 'irongolem_damage1', -10, .6)
# 12 delante de el
w = (1.1 + 2.4 * math.pi) / (d['p12'] - .5); [paso('p12', (k * math.pi - 1.1) / (2.4 * math.pi) * (d['p12'] - .5), 1 + k) for k in (1, 2)]; paso('p12', d['p12'] - .5, 4); t = .1; g = .62
while t < d['p12']: late('p12', t, -7, 1.); t += g; g = max(.36, g * .9)
# 13 el puno
soplo('p13', .05, .5, 250, 900, -6); ev('p13', .45, 'irongolem_damage1', -6, .5); ev('p13', .3, 'villager_no1', -9, 1.4, -.4); [late('p13', .5 + .34 * k, -5, 1.1) for k in range(int((d['p13'] - .6) / .34))]; ev('p13', max(0, d['p13'] - 1.62), 'warden_sonic_charge1', -10, .9)
# 14 senala
soplo('p14', .12, .5, 900, 250, -7); grave('p14', .62, 55, 30, 1.2, -7); ev('p14', .6, 'irongolem_hit4', -13, .5); ev('p14', .8, 'cave_cave6', -9, .8)
# 15 16 17 el vacio
ev('p15', 0, 'end_portal_endportal', -7, .8, sale=1.); ev('p15', 0, 'wither_spawn', -17, .6, sale=1.); grave('p15', 0, 50, 24, 2.2, -4)
[ev('p15', .2 + .16 * k, ('dig_grass%d' if k % 2 else 'dig_gravel%d') % (1 + k % 3), -14, rng.uniform(.6, 1.), rng.uniform(-.7, .7)) for k in range(int(d['p15'] / .16) - 1)]
for f in (.10, .38, .68):
    b = d['p16'] * f; grave('p16', b, 75, 26, 1.3, -1); ev('p16', b, 'random_explode3', -7, .5); ev('p16', b, 'additions_earth_crack', -9, .8); [ev('p16', b + .06 * k, ('dig_grass%d', 'dig_gravel%d', 'dig_wood%d')[k % 3] % (1 + k % 3), -10 - .4 * k, rng.uniform(.6, 1.1), rng.uniform(-.8, .8)) for k in range(12)]
ev('p16', .4, 'villager_hit2', -8, 1., .3); ev('p16', 1.5, 'villager_hit3', -8, 1.05, -.2); ev('p16', 2.7, 'villager_hit1', -7, .95, -.3); ev('p16', 0, 'portal_portal', -16, .7, sale=.6)
ev('p17', 0, 'portal_portal', -13, .6, sale=.6); arrastre('p17', .1, d['p17'] - .2, -11, .7, 4.); ev('p17', .3, 'irongolem_damage1', -8, .55); ev('p17', 1.8, 'irongolem_damage2', -9, .55); [ev('p17', .3 * k, 'dig_gravel%d' % (1 + k % 3), -15, .8, rng.uniform(-.8, 0)) for k in range(int(d['p17'] / .3))]
# 18 se rompe la tierra
ag = 1.35 + 1.18; ev('p18', .25, 'additions_earth_crack', -3, .8); grave('p18', .3, 60, 30, 1., -5); [ev('p18', .5 + .08 * k, 'dig_gravel%d' % (1 + k % 3), -9, rng.uniform(.6, 1.), rng.uniform(-.6, .6)) for k in range(12)]; grave('p18', 1.35, 100, 26, 1.4, -1); ev('p18', 1.35, 'random_explode1', -5, .6); soplo('p18', 1.3, 1.3, 250, 1100, -7); ev('p18', 1.5, 'villager_hit1', -9, 1.35); ev('p18', 1.7, 'villager_hit3', -10, 1.); ev('p18', 1.9, 'villager_hit2', -10, .95, .4)
grave('p18', ag, 90, 22, 2.2, 1); ev('p18', ag, 'liquid_heavy_splash', 2, .7); ev('p18', ag + .05, 'liquid_heavy_splash', -2, .95, .4); ev('p18', ag, 'random_explode3', -7, .5)
# 19 20 bajo el agua
def fondo(p, t, dur, db): x = son('underwater_underwater_ambience')[:int(dur * SR)]; pon(P[p][0] + t, rampa(x, .25, .3), db, bus=AGUA)
fondo('p19', -.2, d['p19'] + d['p20'] + .3, -5); ev('p19', 0, 'underwater_enter1', -3, .8, bus=AGUA); ev('p19', .5, 'additions_bass_whale1', -7, .7, bus=AGUA, sale=.5); ev('p19', .3, 'additions_bubbles1', -9, .8, .3, bus=AGUA); late('p19', .5, -6, .7); late('p19', 1.7, -9, .62)
grave('p20', .02, 60, 26, 1.2, -4, AGUA); late('p20', .12, -2, .8); ev('p20', .30, 'beacon_ambient', -9, .6, sale=1., bus=AGUA, dur=2.5); ev('p20', .32, 'warden_sonic_boom1', -9, .5); tc = d['p20'] * .42; grave('p20', tc, 90, 28, 1.4, -1); ev('p20', tc, 'irongolem_hit4', -4, .45, bus=AGUA); ev('p20', tc, 'random_anvil_land', -13, .4); ev('p20', d['p20'] * .5, 'additions_earth_crack', -5, .7, bus=AGUA); ev('p20', d['p20'] * .5, 'additions_bubbles3', -8, .8, bus=AGUA); soplo('p20', d['p20'] * .45, 1.1, 150, 600, -8)
# 21 22 los lleva
ev('p21', 0, 'underwater_exit1', -5, 1.); x = np.tile(son('liquid_water'), (3, 1))[:int((d['p21'] + .1) * SR)]; pon(P['p21'][0], rampa(x, .1, .2), -14); ev('p21', .35, 'villager_yes1', -9, 1.05, -.3); ev('p21', .8, 'villager_yes2', -10, 1., .3); ev('p21', 1.15, 'villager_yes1', -11, 1.35, .1); ev('p21', .3, 'bell_bell_use02', -15, 1.)
fondo('p22', 0, d['p22'], -8); ev('p22', 0, 'underwater_enter2', -8, 1., bus=AGUA)
k = 1
while k * math.pi / 3.3 < d['p22']: grave('p22', k * math.pi / 3.3, 60, 32, .5, -9, AGUA); ev('p22', k * math.pi / 3.3, 'dig_gravel3', -12, .6, bajo=900, bus=AGUA); k += 1
m = d['p22'] * .42; ev('p22', m + .25, 'random_pop', -6, .9); ev('p22', m + .75, 'villager_yes2', -6, 1.45, .4); ev('p22', m + .6, 'random_levelup', -14, 1.)

# ---------- musica ----------
MU = np.zeros_like(FX); rompe = P['p18'][0] + 1.35
def musica(t0, t1, s0, db, e, s):
    """De t0 a t1 del video suena la cancion desde el segundo s0."""
    x = lee(A.musica, s0, t1 - t0); pon(t0, rampa(x, e, s), db, bus=MU)
musica(0, rompe + .25, 67.6 - rompe, 5, .02, .5); musica(P['p18'][0] + ag + .5, P['p20'][0] + .35, 93.5, 3, .8, .25); musica(P['p20'][0] + .30, TOT, 111.6, 6, .03, .12)

# ---------- mezcla ----------
V = lee(A.voz)[:N]; V = np.pad(V, ((0, N - len(V)), (0, 0))); V = filtro(V, None, 85); V *= 10 ** (-16 / 20) / (np.sqrt((V[abs(V[:, 0]) > .02] ** 2).mean()) + 1e-6)
e = np.sqrt(np.convolve((V ** 2).mean(1), np.ones(4800) / 4800, 'same')); e = np.convolve(np.clip(e / .06, 0, 1), np.hanning(9600) / np.hanning(9600).sum(), 'same')[:, None]
FX, AGUA, MU = FX[:N], AGUA[:N], MU[:N]; AGUA = filtro(AGUA, 2600)
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
MU *= 10 ** ((-21 - rms(MU)) / 20); fin = (np.arange(N) / SR > P['p20'][0] + .3)[:, None]; MU *= np.where(fin, 1.35, 1.)
Y = V + (FX * .42 + AGUA * .5) * (1 - .45 * e) + MU * (1 - .40 * e); Y = filtro(Y, None, 28)
print('voz %.1f  efectos %.1f  musica %.1f dB' % (rms(V), rms(FX * .42 + AGUA * .5), rms(MU)))
tmp = A.salida + '.tmp.f32'; Y.astype(np.float32).tofile(tmp)
f = ['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', tmp]
r = subprocess.run(['ffmpeg', '-hide_banner', '-y'] + f[4:] + ['-af', 'acompressor=threshold=-14dB:ratio=2.5:attack=8:release=120:makeup=1,loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
subprocess.run(f + ['-af', 'acompressor=threshold=-14dB:ratio=2.5:attack=8:release=120:makeup=1,loudnorm=I=-14:TP=-1.2:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true' % tuple(j[k] for k in ('input_i', 'input_tp', 'input_lra', 'input_thresh', 'target_offset')), '-ar', str(SR), '-c:a', 'pcm_s24le', A.salida], check=True); os.remove(tmp); print('LUFS antes', j['input_i'], '->', A.salida)
