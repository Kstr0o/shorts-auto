# final1.py historia "frase" carpeta j [ventana] : puntua la frase j de todas las tomas de la carpeta (voz.json) y mide como acaba su ultima palabra
import sys; sys.path.insert(0, '/root/voz'); from elige import *
from concurrent.futures import ProcessPoolExecutor as PE
h, tx, dr, j = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); D = '/root/voz/' + h + '/'; x, sr = sf.read('/root/voz/paq/%s/voz.wav' % h if os.path.exists('/root/voz/paq/%s/voz.wav' % h) else D + 'voz.wav'); x = x if x.ndim == 1 else x.mean(1); G = [f for f in json.load(open(D + 'guion.json'))['frases'] if f[2].strip()]
def finales(y, sr, ini):
    w = int(.004 * sr); e = 20 * np.log10(np.sqrt(np.add.reduceat(y[:len(y) // w * w] ** 2, np.arange(0, len(y) // w * w, w)) / w) + 1e-7); s = e[int(max(0, ini) / .004):]; pk = np.percentile(s, 95); al = np.where(s > pk - 12)[0][-1]; z = np.where(s[al:] < pk - 35)[0]; return al * 4, (z[0] * 4 if len(z) else -1)
def uno(q):
    C = centro(x, sr, G, {tx}); w = '%s/b%d_%d.wav' % (dr, q['b'], q['t'])
    if not os.path.exists(w): return
    s, r = sf.read(w); s = s if s.ndim == 1 else s.mean(1); F = q['frases']; i, f = trozo(s, r, F, j); y = rapido(s[int(i * r):int(f * r)], r); e = env(y, 48000); on = np.where(e > e.max() * 10 ** -3.5)[0]; k = y[on[0]:on[-1]]; hu = [float(T.emb(m, T.largo(k, 48000), 48000) @ v) for m, v in zip(T.EX, C)]
    p = (F[j].get('pal') or [None])[-1]; a = ((p[0] - i) / 1.08) if p else len(y) / 48000 - .3; d, c = finales(np.concatenate([y, np.zeros(9600)]), 48000, a)
    return sum(hu) / 2, 'b%d_%-2d %.2f-%.2f huella %.2f %.2f | f0 %3.0f dur %.2f | ultima %3d ms, apaga en %3d ms | %s' % (q['b'], q['t'], i, f, *hu, T.rasgos(k, 48000)[0], len(k) / 48000, d, c, oye(s[int(i * r):int(f * r)], r))
if __name__ == '__main__':
    with PE(4) as p: R = [z for z in p.map(uno, json.load(open(dr + '/voz.json'))) if z]
    [print(z[1]) for z in sorted(R, reverse=True)]
