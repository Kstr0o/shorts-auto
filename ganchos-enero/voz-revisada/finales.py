# final de cada frase: cuanto dura la ultima palabra, cuanto tarda en apagarse y cuanto silencio hay detras. Corto + seco + silencio = suena cortado
import sys, json, numpy as np, soundfile as sf
for h, vz, pa in [a.split(',') for a in sys.argv[1:]]:
    x, sr = sf.read(vz); x = x if x.ndim == 1 else x.mean(1); P = json.load(open(pa)); w = int(.004 * sr); e = 20 * np.log10(np.sqrt(np.add.reduceat(x[:len(x) // w * w] ** 2, np.arange(0, len(x) // w * w, w)) / w) + 1e-7); print('==', h)
    F = sorted({p[3] for p in P})
    for k in F:
        q = [p for p in P if p[3] == k]; a, b, t = q[-1][:3]; nx = min([p[0] for p in P if p[3] > k] or [len(x) / sr]); i0 = int((a) / .004); i1 = int(min(nx - .02, b + .5) / .004); s = e[i0:i1]
        if len(s) < 8: continue
        pk = np.percentile(s, 95); al = np.where(s > pk - 12)[0][-1]; z = np.where(s[al:] < pk - 35)[0]; cola = z[0] * 4 if len(z) else -1; fin = a + al * .004; hueco = nx - fin
        print('  %s %-10s palabra %3d ms  apaga en %3d ms  hueco %.2f  %s' % ('!!' if 0 <= cola <= 36 and hueco > .15 and (b - a) < .2 else '  ', t, (fin - a) * 1000, cola, hueco, ' '.join(p[2] for p in q)[-40:]))
