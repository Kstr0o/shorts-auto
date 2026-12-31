# python cuerpo3d/tiempos.py t21      reparte por frases las palabras que oyo Whisper en esa toma y deja tiempos.json y voz.flac
import json, sys, difflib, shutil, os
D = os.path.dirname(os.path.abspath(__file__)); G = json.load(open(D + '/guion.json')); P = json.load(open(f'{D}/voz/{sys.argv[1]}.json')); norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
esp = [(k, w) for k, g in enumerate(G) for w in g.split()]; m = {}
for _, a, b, c, d in difflib.SequenceMatcher(None, [norm(w) for _, w in esp], [norm(p[2]) for p in P], autojunk=False).get_opcodes():
    for i in range(a, b): m[i] = min(c + i - a, max(d - 1, c), len(P) - 1)
T = [dict(ini=0, fin=0, pal=[]) for _ in G]
for i, (k, w) in enumerate(esp): T[k]['pal'].append([P[m[i]][0], P[m[i]][1], w])
for t in T: t['ini'], t['fin'] = t['pal'][0][0], t['pal'][-1][1]
json.dump(T, open(D + '/tiempos.json', 'w'), ensure_ascii=False, indent=0); shutil.copy(f'{D}/voz/{sys.argv[1]}.flac', D + '/voz.flac'); print([(t['ini'], t['fin']) for t in T])
