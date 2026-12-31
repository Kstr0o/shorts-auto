# nueva.py carpeta-tomas centro_f0 salida : para una historia NUEVA. Puntua cada frase de cada toma (huella contra la voz ya aprobada, transcripcion, cola cruda, tono) y ensena las mejores.
import sys, json, glob, os; sys.path.insert(0, '/root/voz'); from elige import *
from concurrent.futures import ProcessPoolExecutor as PE
D = sys.argv[1]; J = json.load(open(D + '/frases.json')); Q = json.load(open(D + '/voz.json')); n = lambda t: ''.join(c for c in t.lower() if c.isalnum() or c == ' ')
C = json.load(open('/root/voz/centro.json'))
def uno(q):
    s, r = sf.read('%s/b%d_%d.wav' % (D, q['b'], q['t'])); s = s if s.ndim == 1 else s.mean(1); R = []
    for j, f in enumerate(q['frases']):
        k = J['BL'][q['b']][0] + j; i, z = trozo(s, r, q['frases'], j); cr = s[int(i * r):int(z * r)]; y = rapido(cr, r); e = env(y, 48000); on = np.where(e > e.max() * 10 ** -3.5)[0]; u = y[on[0]:on[-1]]
        h = [float(T.emb(m, T.largo(u, 48000), 48000) @ np.array(v)) for m, v in zip(T.EX, C)]; o = oye(cr, r)
        R.append(dict(k=k, b=q['b'], t=q['t'], j=j, h=sum(h) / 2, f0=float(T.rasgos(u, 48000)[0]), dur=len(u) / 48000, cola=float(cola(np.concatenate([cr, np.zeros(r // 10)]), r)), ok=n(o) == n(J['F'][k]), oye=o, i=i, z=z))
    return R
if __name__ == '__main__':
    with PE(4) as p: R = [x for l in p.map(uno, Q) for x in l]
    json.dump(R, open(D + '/notas.json', 'w'))
    for k, t in enumerate(J['F']):
        print('==', k, t); [print('   b%d_%d h%.2f f0 %3.0f dur %.2f cola %4.0f %s' % (x['b'], x['t'], x['h'], x['f0'], x['dur'], x['cola'], 'ok' if x['ok'] else '| ' + x['oye'])) for x in sorted([x for x in R if x['k'] == k], key=lambda x: (-x['ok'], -x['h']))[:6]]
