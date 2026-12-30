# Marcas por palabra (Whisper) de una toma, alineadas con el guion. Uso: python palabras.py <carpeta> <wav> [salida.json] [es|en]
import os, sys, json, re, difflib
import numpy as np, soundfile as sf
os.environ.setdefault("HF_HUB_OFFLINE", "1")
from faster_whisper import WhisperModel
d, wav = sys.argv[1], sys.argv[2]; out = sys.argv[3] if len(sys.argv) > 3 else None; lang = sys.argv[4] if len(sys.argv) > 4 else 'es'
frases = [l.strip() for l in open(os.path.join(d, 'guion.txt'), encoding='utf-8-sig') if l.strip()]
NUM = {**dict(zip('zero one two three four five six seven eight nine ten eleven twelve'.split(), range(13))), **dict(zip('twenty thirty forty fifty sixty'.split(), range(20, 70, 10)))} if lang == 'en' else \
      {**dict(zip('cero - dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince'.split(), range(16))), **dict(zip('veinte treinta cuarenta cincuenta sesenta'.split(), range(20, 70, 10)))}
def norm(s):   # "treinta" y "30" son lo mismo: Whisper escribe unas veces la palabra y otras la cifra
    s = re.sub(r"[^a-záéíóúüñ0-9']", '', s.lower()); return str(NUM.get(s, s))
G = []
for i, f in enumerate(frases):
    for w in f.split(): G.append([i, w])
m = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8")
a, sr = sf.read(wav, dtype='float32')
if a.ndim > 1: a = a.mean(1)
n = int(len(a) * 16000 / sr); a16 = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype(np.float32)
segs, _ = m.transcribe(a16, language=lang, word_timestamps=True)
O = [(norm(w.word), w.start, w.end, w.probability) for s in segs for w in s.words if norm(w.word)]
r = difflib.SequenceMatcher(None, [norm(g[1]) for g in G], [o[0] for o in O], autojunk=False)
times = [None] * len(G)
for bl in r.get_matching_blocks():
    for k in range(bl.size): times[bl.a + k] = O[bl.b + k]
for op, i1, i2, j1, j2 in r.get_opcodes():
    if op != 'equal': print('  DIF', op, [g[1] for g in G[i1:i2]], '->', [o[0] for o in O[j1:j2]])
known = [k for k, x in enumerate(times) if x]
for k in range(len(G)):
    if times[k] is None:
        lo = max([q for q in known if q < k] or [None], key=lambda q: q if q is not None else -1)
        hi = min([q for q in known if q > k] or [None], key=lambda q: q if q is not None else 1e9)
        t0 = times[lo][2] if lo is not None else 0; t1 = times[hi][1] if hi is not None else len(a) / sr
        times[k] = ('?', t0, t1, 0)
res = [[g[0], g[1], round(x[1], 3), round(x[2], 3)] for g, x in zip(G, times)]
print('parecido', round(r.ratio(), 3), 'dur', round(len(a) / sr, 2), 'pal/s', round(len(G) / (len(a) / sr), 2))
pz = []
for i in range(1, len(frases)):
    fin = max(w[3] for w in res if w[0] == i - 1); ini = min(w[2] for w in res if w[0] == i)
    pz.append(round(ini - fin, 2))
print('pausas', pz)
low = [(o[0], round(o[3], 2)) for o in O if o[3] < .6]
print('palabras dudosas', low)
if out: json.dump(res, open(out, 'w', encoding='utf8'), ensure_ascii=False)
