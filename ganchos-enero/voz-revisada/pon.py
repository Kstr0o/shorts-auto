# pon.py historia centro ["frase" voz.json carpeta bloque toma j]... : cambia frases de voz_buena.wav por otras tomas, en su sitio, con el tono acercado al centro. Deja voz_fin.wav, palabras_fin.json y guion_fin.json
import sys; from elige import *
h, C0 = sys.argv[1], float(sys.argv[2]); D = '/root/voz/' + h + '/'; x, sr = sf.read(D + 'voz_buena.wav'); y = x.copy(); GU = json.load(open(D + 'guion.json')); FR = GU['frases']; PA = json.load(open(D + 'palabras_buena.json')); A = sys.argv[3:]
for n in range(0, len(A), 6):
    tx, js, dr, b, t, j = A[n], A[n + 1], A[n + 2], int(A[n + 3]), int(A[n + 4]), int(A[n + 5]); k = [i for i, f in enumerate(FR) if f[2] == tx][0]; a, b0, _ = FR[k]; q = [q for q in json.load(open(js)) if q['b'] == b and q['t'] == t][0]['frases']; s, r = sf.read('%s/b%d_%d.wav' % (dr, b, t)); i, f = trozo(s, r, q, j); z = rapido(s[int(i * r):int(f * r)], r)
    f0 = T.rasgos(z, 48000)[0]; d = 12 * np.log2(C0 / f0) * .68; d = 0 if abs(d) < .35 else d
    if d: so = T.parselmouth.Sound(z, 48000); m = T.call(so, 'To Manipulation', .005, 65, 300); pt = T.call(m, 'Extract pitch tier'); T.call(pt, 'Multiply frequencies', so.xmin, so.xmax, 2 ** (d / 12)); T.call([pt, m], 'Replace pitch tier'); z = T.call(m, 'Get resynthesis (overlap-add)').values[0]
    e = env(z, 48000); on = np.where(e > e.max() * 10 ** -3.5)[0]; i0 = max(0, on[0] - 1440); v = x[int(a * sr):int(b0 * sr)]; rm = lambda v: np.sqrt((v[abs(v) > .02] ** 2).mean()); z = z[i0:min(len(z), on[-1] + 2400)] * (rm(v) / rm(z)); z[:576] *= np.linspace(0, 1, 576); z[-1440:] *= np.linspace(1, 0, 1440)
    sig = [g[0] for g in FR if g[2].strip() and g[0] > b0]; nx = min(sig) if sig else len(x) / sr; ant = [g[1] for g in FR if g[2].strip() and g[1] < a]; p = int((a - .03) * sr); fin = int((nx - .05) * sr); y[int(max(a - .07, max(ant) + .06 if ant else 0) * sr):fin] = 0; L = min(len(z), fin - p); y[p:p + L] += z[:L]
    I, F_ = a, a - .03 + (on[-1] - i0) / 48000; W_ = tx.split(); pal = q[j].get('pal') or []; o = lambda u: a - .03 + ((u - i) / 1.08 - i0 / 48000)
    if len(pal) == len(W_) and all(pal): B = [max(I, o(u[0])) for u in pal] + [F_]
    else: c = np.cumsum([0] + [len(w) + 1 for w in W_]); B = [I + (F_ - I) * u / c[-1] for u in c]
    PA = [u for u in PA if u[3] != k] + [[round(float(B[n_]), 3), round(float(B[n_ + 1]), 3), w, k] for n_, w in enumerate(W_)]; PA.sort(key=lambda u: u[0]); FR[k][1] = round(float(F_), 3)
    print('%-28s toma b%d_%d  f0 %.0f %+.1f st | %.2f-%.2f (antes hasta %.2f, siguiente %.2f)%s' % (tx, b, t, f0, d, a, F_, b0, nx, '  RECORTADA' if L < len(z) - 1500 else ''), [u for u in PA if u[3] == k])
sf.write(D + 'voz_fin.wav', y, sr, subtype=sf.info(D + 'voz_buena.wav').subtype); json.dump(PA, open(D + 'palabras_fin.json', 'w'), indent=1); json.dump(GU, open(D + 'guion_fin.json', 'w'), indent=1)
