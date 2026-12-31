# repara.py historia centro fuerza [k,k,k = frases a las que se alarga la cola] : iguala.py + colas naturales. Frase k = numero en guion.json
import sys, json, numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
h, C, F = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); COLA = {int(k) for k in sys.argv[4].split(',')} if len(sys.argv) > 4 and sys.argv[4] else set(); D = '/root/voz/' + h + '/'; G = [(k, *g) for k, g in enumerate(json.load(open(D + 'guion.json'))['frases']) if g[2].strip()]; G.sort(key=lambda g: g[1])
x, sr = sf.read(D + 'voz.wav'); PA = json.load(open(D + 'palabras.json'))
for m in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else []):       # frase:palabras:segundos  las primeras palabras de la frase se acercan a la siguiente (quita un hueco)
    k, c, de = m.split(':'); k, c, de = int(k), int(c), float(de); W = [p for p in PA if p[3] == k]; a0 = int((W[0][0] - .05) * sr); w5 = int(.005 * sr); e5 = np.sqrt(np.convolve(x ** 2, np.ones(w5) / w5, 'same')); z = np.arange(int((W[c - 1][0] + .06) * sr), int((W[c][0] + .35) * sr)); ca = z[e5[z] < e5[a0:z[-1]].max() * .025]; ca = ca[:np.where(np.diff(np.append(ca, 10 ** 9)) > 1)[0][0] + 1]; L = (ca[-1] - ca[0]) / sr; assert L > de + .03, (L, de); a1 = int(ca[0]) + int(.02 * sr); t = x[a0:a1].copy(); j = int(de * sr); x[a0:a1] = 0; x[a0 + j:a1 + j] = t; print('frase', k, 'hueco de %.2f s, muevo %.2f' % (L, de))
    for p in W[:c]: p[0], p[1] = round(p[0] + de, 3), round(min(p[1], ca[0] / sr + .02) + de, 3)
n = len(x); y = np.zeros(n); w = int(.004 * sr); env = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same')); prev = 0; FIJA = {int(k) for k in sys.argv[6].split(',')} if len(sys.argv) > 6 else set()
for i, (k, a, b, tx) in enumerate(G):
    i0 = prev; i1 = n if i + 1 == len(G) else int((b + G[i + 1][1]) / 2 * sr); prev = i1
    if i + 1 < len(G): z = np.arange(int((b - .02) * sr), int(G[i + 1][1] * sr)); i1 = prev = int(z[np.where(env[z] <= env[z].min() + 2e-5)[0][-1]]) if len(z) > 10 else i1      # corta en el punto mas callado entre las dos frases
    seg = x[i0:i1]; s = parselmouth.Sound(seg, sr); p = s.to_pitch_ac(time_step=.005, pitch_floor=65, pitch_ceiling=260, octave_jump_cost=.6, voicing_threshold=.5); f = p.selected_array['frequency']; med = np.median(f[f > 0]); d = float(np.clip(12 * np.log2(C / med) * F, -4.3, 4.3)); d = 0. if abs(d) < .35 or k in FIJA else d; z = seg
    pk = env[i0:i1].max(); fu = i0 + np.where(env[i0:i1] > pk * 10 ** (-14 / 20))[0][-1]; tf = (fu - i0) / sr
    if d or k in COLA:
        m = call(s, 'To Manipulation', .005, 65, 300)
        if d: t = call(m, 'Extract pitch tier'); call(t, 'Multiply frequencies', s.xmin, s.xmax, 2 ** (d / 12)); call([t, m], 'Replace pitch tier')
        z = call(m, 'Get resynthesis (overlap-add)').values[0]
        if k in COLA:       # los ultimos 50 ms con sonido se repiten periodo a periodo mientras se apagan
            T1 = int(tf * sr) - int(.012 * sr); q = np.array([v for v in f[-60:] if v > 0]); per = int(sr / (np.median(f[(p.xs() > tf - .45) & (p.xs() < tf + .01) & (f > 0)][-8:]) * 2 ** (d / 12))); L = int(.16 * sr); u = z[T1 - 3 * per:T1]; g = np.zeros(L + 2 * per); han = np.hanning(2 * per)
            for r in range((L // per) + 1): c = u[per // 2 + (r % 2) * (per // 3):][:2 * per]; g[r * per:r * per + 2 * per][:len(c)] += (c * han[:len(c)])[:len(g) - r * per]
            g = g[per // 2:per // 2 + L] * np.exp(-np.arange(L) / sr / .034); z = z.copy(); c = int(.010 * sr); e0 = T1 - c; v = z[e0:T1].copy(); z[T1:] = 0; hueco = min(L, len(z) - e0); z[e0:e0 + hueco] = 0; z[e0:T1] = v * np.linspace(1, 0, c); g[:c] *= np.linspace(0, 1, c); z[e0:e0 + hueco] += g[:hueco]
    z = np.pad(z, (0, max(0, len(seg) - len(z))))[:len(seg)].copy(); r = int(.004 * sr); z[:r] *= np.linspace(0, 1, r); z[-r:] *= np.linspace(1, 0, r); y[i0:i1] += z; print('%2d %-48s %3.0f %+.1f st -> %3.0f %s' % (k, tx[:48], med, d, med * 2 ** (d / 12), 'cola' if k in COLA else ''))
# silencios limpios en la voz original
json.dump(PA, open(D + 'palabras_buena.json', 'w'), indent=1); sf.write(D + 'voz_buena.wav', y, sr, subtype=sf.info(D + 'voz.wav').subtype)
