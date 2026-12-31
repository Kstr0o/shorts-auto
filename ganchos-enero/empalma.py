# Cambia las primeras frases de un Short sin tocar lo demas: une la voz nueva del gancho con la voz ya montada y corre los tiempos un numero entero de fotogramas.
# Uso: python empalma.py plan.json carpeta_voz_vieja guion_viejo.json carpeta_salida
# plan.json: {"frases": [[k, texto, wav, [[ini, fin, palabra], ...]], ...]  las nuevas, en orden, con sus palabras en segundos dentro de cada wav,
#   "pausas": [segundos despues de cada una], "desde": plano viejo que sigue al gancho, "frase_desde": su primera frase, "quita": [planos viejos que desaparecen],
#   "corte": [frase del gancho, palabra tras la que cae el golpe, silencio total que se deja ahi] o null}
import sys, json, os, numpy as np, soundfile as sf
plan, V, G, S = json.load(open(sys.argv[1], encoding='utf-8')), sys.argv[2], json.load(open(sys.argv[3], encoding='utf-8')), sys.argv[4]; os.makedirs(S, exist_ok=True)
viejo, sr = sf.read(V + '/voz.wav', dtype='float32'); viejo = viejo if viejo.ndim == 1 else viejo.mean(1); PAL = json.load(open(V + '/palabras.json', encoding='utf-8')); C = G['planos']; FR = G['frases']
O = next(i for n, i, f in C if n == plan['desde']); t = .10; pistas, pal, ini, golpe = [], [], {}, None
for (k, texto, wav, ps), pausa in zip(plan['frases'], plan['pausas']):
    a, r = sf.read(wav, dtype='float32'); a = a if a.ndim == 1 else a.mean(1); assert r == sr, (r, sr); ps = [list(p) for p in ps]; assert len(ps) == len(texto.split()), (texto, ps)
    if plan.get('corte') and plan['corte'][0] == k:
        n, hueco = plan['corte'][1:]; x, y = ps[n][1], ps[n + 1][0]; m = (x + y) / 2; falta = max(0., hueco - (y - x)); z = np.zeros(int(falta * sr), np.float32); i = int(m * sr); q = int(.008 * sr); a = a.copy(); a[i - q:i] *= np.linspace(1, 0, q); a[i:i + q] *= np.linspace(0, 1, q)
        a = np.concatenate([a[:i], z, a[i:]]); ps = [p if j <= n else [p[0] + falta, p[1] + falta, p[2]] for j, p in enumerate(ps)]; golpe = t + x - ps[0][0] + .07
    t0 = t - ps[0][0]; pistas.append((t0, a)); pal += [[round(t0 + p[0], 3), round(t0 + p[1], 3), p[2], k] for p in ps]; ini[k] = (t, t0 + ps[-1][1]); t = ini[k][1] + pausa
f0 = plan['frase_desde']; N = round((t - (FR[f0][0] - O / 30)) * 30); d = (N - O) / 30                     # el plano que sigue entra con el mismo margen de siempre
largo = int((len(viejo) / sr + d) * sr); y = np.zeros(largo, np.float32); c = int(O / 30 * sr) - int(.03 * sr); m = viejo[c:].copy(); m[:int(.03 * sr)] *= np.linspace(0, 1, int(.03 * sr)); e = c + int(round(d * sr)); y[e:e + len(m)] += m[:largo - e]
for t0, a in pistas: i = max(0, int(t0 * sr)); a = a[max(0, -int(t0 * sr)):]; y[i:i + len(a)] += a[:largo - i]
textos = {k: x for k, x, *_ in plan['frases']}; ks = sorted(textos); T = []
for k, (a, b, x) in enumerate(FR): T.append([*ini[k], textos[k]] if k in textos else [a + d, b + d, x] if k >= f0 else [N / 30, N / 30, ''])
nom = plan['planos']; cor = [0] + [round((ini[k][0] - .1) * 30) for k in ks[1:]] if len(nom) == len(ks) else [0]; P = [[n, a, b] for n, a, b in zip(nom, cor, cor[1:] + [N])] + [[n, a + N - O, b + N - O] for n, a, b in C if a >= O]
pal += [[round(a + d, 3), round(b + d, 3), x, k] for a, b, x, k in PAL if k >= f0]
sf.write(S + '/voz.wav', y, sr); J = lambda n, o: json.dump(o, open(S + '/' + n, 'w', encoding='utf-8'), indent=1); J('palabras.json', pal); J('tiempos.json', [q[:2] for q in T]); J('guion.json', {'frases': T, 'planos': P}); J('gancho.json', {'golpe': round(golpe, 3) if golpe else None, 'corrido': d})
print('planos', P[:4], '... total', P[-1][2] / 30, 's | golpe', golpe, '| corrido', round(d, 3)); [print('%.2f-%.2f %s' % tuple(q)) for q in T[:f0 + 2]]
