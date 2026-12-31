# Corta cada frase de la toma elegida y la coloca en la linea de tiempo: voz/voz.flac + voz/tiempos.json (frase, inicio, fin, palabras)
import difflib, json, os, subprocess, unicodedata, numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); V = AQ + '/voz/'; C = json.load(open(AQ + '/caso1.json', encoding='utf-8'))['frases']
TOMA = dict(narrador='narrador_202', pequeno='pequeno_210', mayor='mayor_011', papa='papa_101'); VEL = dict(narrador=1.06, pequeno=1.0, mayor=1.0, papa=1.08)
HUECO = [.06, .10, .12, .08, .12, .14, .36, .34, .42, .45, 1.45, .30, .42, .10, .90, 1.35, .20, .55, .80, .14]       # silencio antes de cada frase: los largos son para el chiste
SUELTA = {2: 'caso1_r1_narrador_100', 3: 'caso1_r1_pequeno_100', 4: 'caso1_r1_narrador_100', 5: 'caso1_r1_narrador_100', 6: 'caso1_r1_mayor_000'}       # frase -> otra toma
VEL_F = {6: 1.12}       # frase -> otra velocidad
FIJA = {7: 11.198}       # frase -> segundo exacto en que empieza: desde aqui todo sigue donde estaba
NUM = {'0': 'cero', '1': 'uno', '2': 'dos'}; norm = lambda s: ''.join(NUM.get(c, c) for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum())
lee = lambda t: (sf.read(V + t + '.flac', dtype='float32'), json.load(open(V + t + '.json', encoding='utf-8')))
def busca(P, obj):       # las palabras de la toma que mas se parecen a la frase
    O = []
    for i in range(len(P)):
        ac, j = '', i
        while j < len(P) and len(ac) < len(obj): ac += norm(P[j][2]); j += 1
        O.append((difflib.SequenceMatcher(None, ac, obj).ratio(), -i, i, j))
    return max(O)[2:]
T = []; t = 0.; piezas = []
for k, (q, txt) in enumerate(C):
    (a, sr), P = lee(SUELTA.get(k, TOMA[q])); vel = VEL_F.get(k, VEL[q]); i, j = busca(P, norm(txt)); W = P[i:j]; e = np.sqrt(np.convolve(a**2, np.ones(int(.02*sr))/int(.02*sr), 'same')); lo = P[i-1][1] if i else 0; hi = P[j][0] if j < len(P) else len(a)/sr
    s0 = max(lo, W[0][0] - .25); s1 = min(hi, W[-1][1] + .35); z = np.where(e[int(s0*sr):int(s1*sr)] > .010)[0]; s0, s1 = s0 + max(0, z[0]/sr - .03), s0 + z[-1]/sr + .06
    x = a[int(s0*sr):int(s1*sr)].copy(); n = int(.01*sr); x[:n] *= np.linspace(0, 1, n); n = int(.04*sr); x[-n:] *= np.linspace(1, 0, n); pal = [[max(0, w[0]-s0), w[1]-s0, w[2]] for w in W]
    e = np.sqrt(np.convolve(x**2, np.ones(int(.03*sr))/int(.03*sr), 'same')) > .010; q0 = None; cortes = []       # pausas de dentro de la frase: como mucho 0,16 s
    for m in range(0, len(x), 240):
        if not e[m]: q0 = m if q0 is None else q0
        elif q0 is not None:
            if m - q0 > .16*sr: cortes.append((q0 + int(.08*sr), m - int(.08*sr)))
            q0 = None
    for c0, c1 in reversed(cortes): x = np.concatenate([x[:c0], x[c1:]]); pal = [[max(c0/sr, u - (c1-c0)/sr) if u > c0/sr else u, max(c0/sr, v - (c1-c0)/sr) if v > c0/sr else v, p] for u, v, p in pal]
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af', f'aresample=48000,atempo={vel}', '-f', 'f32le', '-'], input=x.astype('<f4').tobytes(), capture_output=True, check=True).stdout, '<f4').copy(); x *= .10/np.sqrt((x[abs(x) > .02]**2).mean())
    t = FIJA.get(k, t + HUECO[k]); f = t + len(x)/48000; G = txt.split(); L = np.cumsum([0] + [len(norm(w)) for w in G]); O = np.cumsum([0] + [len(norm(p[2])) for p in pal]); u = [p[0] for p in pal] + [pal[-1][1]]; pos = lambda n: float(np.interp(n*O[-1]/L[-1], O, u))/vel
    T.append(dict(quien=q, texto=txt, ini=round(t, 3), fin=round(f, 3), pal=[[round(t + pos(L[m]), 3), round(min(f, t + pos(L[m+1])), 3), w] for m, w in enumerate(G)])); piezas.append((t, x)); print(k, q, round(t, 2), round(f, 2), round(f-t, 2), '|', txt, '|', ' '.join(p[2] for p in pal), '| cortes', len(cortes)); t = f
json.dump(T, open(V + 'tiempos.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); A = np.zeros(int((t + .1)*48000), np.float32)
for u, x in piezas: A[int(u*48000):int(u*48000) + len(x)] += x
sf.write(V + 'voz.flac', A, 48000); print('total', round(t, 2))
