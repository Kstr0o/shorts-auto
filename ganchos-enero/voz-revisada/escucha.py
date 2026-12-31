# escucha.py wav guion palabras: tono, colas, huecos, saltos -> solo lo que se sale de lo normal
import sys, json, numpy as np, soundfile as sf, parselmouth
x, sr = sf.read(sys.argv[1]); G = [(k, *g) for k, g in enumerate(json.load(open(sys.argv[2]))['frases']) if g[2].strip()]; P = json.load(open(sys.argv[3])); G.sort(key=lambda g: g[1]); w = int(.005 * sr); e = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same')) + 1e-7)
s = parselmouth.Sound(x, sr); p = s.to_pitch_ac(time_step=.005, pitch_floor=65, pitch_ceiling=260, octave_jump_cost=.6, voicing_threshold=.5); f = p.selected_array['frequency']; ts = p.xs(); M = [np.median(f[(ts >= a) & (ts <= b) & (f > 0)]) for _, a, b, _ in G]; C = np.median(M); print('centro %.0f Hz' % C)
for i, (k, a, b, tx) in enumerate(G):
    o = []; q = e[int(a * sr):int((b + .02) * sr)]; pk = q.max(); al = int(a * sr) + np.where(q > pk - 15)[0][-1]; lim = int((G[i + 1][1] - .03) * sr) if i + 1 < len(G) else len(x); z = np.where(e[al:lim] < pk - 40)[0]; dec = z[0] / sr * 1000 if len(z) else 999
    st = 12 * np.log2(M[i] / C)
    if abs(st) > 1.6: o.append('tono %+.1f st' % st)
    if i and abs(12 * np.log2(M[i] / M[i - 1])) > 3: o.append('cambio %+.1f st con la anterior' % (12 * np.log2(M[i] / M[i - 1])))
    if dec < 26: o.append('cola %d ms' % dec)
    bajo = q < pk - 34; j = 0; W = [r for r in P if r[3] == k]
    while j < len(q):
        if bajo[j]:
            m = j
            while m < len(q) and bajo[m]: m += 1
            L = (m - j) / sr; t = a + j / sr
            if L > .11 and j > 0 and m < len(q):
                an = [r for r in W if r[0] <= t]; pa = an[-1][2] if an else '?'
                if pa[-1] not in '.,:;?!' or L > .42: o.append('hueco %.2f s tras "%s" (%.2f)' % (L, pa, t))
            j = m
        else: j += 1
    if o: print(' %2d %5.2f %-44s %s' % (k, a, tx[:44], ' | '.join(o)))
