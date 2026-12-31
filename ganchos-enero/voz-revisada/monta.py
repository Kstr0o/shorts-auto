# monta.py carpeta-tomas centro_f0 "b,t b,t ..." : voz limpia de una historia nueva con una toma por frase (en orden), a 1,08x, con sus pausas y el tono acercado al centro. Deja voz_fin.wav, palabras_fin.json, tiempos_fin.json y guion_fin.json
import re; from elige import *
D, C0 = sys.argv[1], float(sys.argv[2]); T_ = [tuple(map(int, u.split(','))) for u in sys.argv[3].split()]; J = json.load(open(D + '/frases.json')); Q = json.load(open(D + '/voz.json')); PA = J['PAUSA']; y = [np.zeros(5760)]; at = .12; TI, W, FR = [], [], []
rm = lambda v: np.sqrt((v[abs(v) > .02] ** 2).mean())
for k, (b, t) in enumerate(T_):
    i0b = J['BL'][b][0]; j = k - i0b; q = [q for q in Q if q['b'] == b and q['t'] == t][0]['frases']; s, r = sf.read('%s/b%d_%d.wav' % (D, b, t)); i, f = trozo(s, r, q, j); z = rapido(s[int(i * r):int(f * r)], r); f0 = T.rasgos(z, 48000)[0]; d = 12 * np.log2(C0 / f0) * .6; d = 0 if abs(d) < .5 else d
    if d: so = T.parselmouth.Sound(z, 48000); m = T.call(so, 'To Manipulation', .005, 65, 300); pt = T.call(m, 'Extract pitch tier'); T.call(pt, 'Multiply frequencies', so.xmin, so.xmax, 2 ** (d / 12)); T.call([pt, m], 'Replace pitch tier'); z = T.call(m, 'Get resynthesis (overlap-add)').values[0]
    e = env(z, 48000); on = np.where(e > e.max() * 10 ** -3.5)[0]; a0 = max(0, on[0] - 480); z1 = min(len(z), on[-1] + 2400); z = z[a0:z1] * (.1 / rm(z)); z[:240] *= np.linspace(0, 1, 240); z[-960:] *= np.linspace(1, 0, 960); fin = at + (on[-1] - a0) / 48000
    ws = J['F'][k].split(); pal = q[j].get('pal') or []; o = lambda u: at + (u - i) / 1.08 - a0 / 48000
    B = [max(at, o(u[0])) for u in pal] + [fin] if len(pal) == len(ws) and all(u and u[0] is not None for u in pal) else [at + (fin - at) * u / sum(len(w) + 1 for w in ws) for u in np.cumsum([0] + [len(w) + 1 for w in ws])]
    W += [[round(float(B[n]), 3), round(float(max(B[n] + .03, B[n + 1])), 3), w, k] for n, w in enumerate(ws)]; TI.append([round(float(at), 3), round(float(fin), 3)]); FR.append([*TI[-1], J['F'][k]]); y.append(z); fz = at + len(z) / 48000; sig = fin + PA[k]
    if sig > fz: y.append(np.zeros(int((sig - fz) * 48000)))
    at = max(sig, fz); print('%2d b%d_%d f0 %.0f %+.1f st %.2f-%.2f %s' % (k, b, t, f0, d, *TI[-1], '' if len(pal) == len(ws) else 'PALABRAS A OJO'))
y.append(np.zeros(9600)); sf.write(D + '/voz_fin.wav', np.concatenate(y), 48000, subtype='PCM_16'); json.dump(W, open(D + '/palabras_fin.json', 'w')); json.dump(TI, open(D + '/tiempos_fin.json', 'w')); json.dump({'frases': FR}, open(D + '/guion_fin.json', 'w'))
