# Voz del narrador, por bloques de frases seguidas para que la entonacion tenga contexto. Tres pasos:
#   python voz.py tomas carpeta 8      Qwen3-TTS en la grafica (QWEN_DIR; REF_VOZ = wav de referencia con su .txt al lado)
#   python voz.py oye carpeta          transcribe cada toma con Whisper y mide ritmo, huecos y entonacion (voz.json)
#   python voz.py monta carpeta 1.08 [4:2,7:0]   mejor toma de cada bloque (o la pedida), con las pausas del guion: voz.wav, tiempos.json, palabras.json
import sys, os, ast, json, re, glob, difflib, subprocess, time, threading, numpy as np, soundfile as sf
paso, D = sys.argv[1], sys.argv[2]; AQ = os.environ.get('HISTORIA') or os.path.dirname(os.path.abspath(__file__)); os.makedirs(D, exist_ok=True)
C = {n.targets[0].id: ast.literal_eval(n.value) for n in ast.parse(open(AQ + '/planos.py', encoding='utf-8').read()).body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') in ('FRASES', 'PAUSA', 'BLOQUES')}; F = C['FRASES']
B = C.get('BLOQUES') or [(0, 2), (3, 5), (6, 8), (9, 10), (11, 13), (14, 15), (16, 17), (18, 20), (21, 22)]       # primera y ultima frase de cada bloque
NUM = {'1': 'one', '2': 'two', '3': 'three'}
def norm(s): return [NUM.get(w, w) for w in re.sub(r"[^a-z0-9 ]", '', s.lower().replace('-', ' ').replace('’', "'")).split()]


TANDA = int(os.environ.get('TANDA', 4))          # tomas a la vez: con menos gasta menos memoria
def tomas(K):
    import torch, ctypes
    from qwen_tts import Qwen3TTSModel
    class MEM(ctypes.Structure): _fields_ = [('l', ctypes.c_ulong), ('uso', ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ('ram', 'libre', 'limite', 'queda', 'v', 'vl', 'x')]
    def vigila():       # si el PC se queda sin memoria, este programa se cierra solo antes de colgar nada
        while True:
            q = MEM(); q.l = ctypes.sizeof(MEM); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(q))
            if q.queda / 2 ** 30 < 3.5: print('PARO: queda poca memoria', flush=True); os._exit(3)
            time.sleep(.5)
    threading.Thread(target=vigila, daemon=True).start(); torch.cuda.set_per_process_memory_fraction(.78)
    ref = os.environ['REF_VOZ']; m = Qwen3TTSModel.from_pretrained(os.environ['QWEN_DIR'], device_map='cuda:0', dtype=torch.bfloat16); p = m.create_voice_clone_prompt(ref_audio=ref, ref_text=open(ref[:-4] + '.txt', encoding='utf-8').read().strip())
    for b, (i, f) in enumerate(B):
        for k in range(0, K, TANDA):
            ts = [t for t in range(k, min(K, k + TANDA)) if not os.path.exists(f'{D}/b{b}_{t}.wav')]
            if not ts: continue
            torch.manual_seed(7 + 101 * k + b); W, sr = m.generate_voice_clone(text=[' '.join(F[i:f + 1])] * len(ts), language='English', voice_clone_prompt=p)
            for t, w in zip(ts, W):
                a = np.asarray(w, np.float32).squeeze(); nz = np.where(abs(a) > .01)[0]; a = a[max(0, nz[0] - int(sr * .04)):nz[-1] + int(sr * .12)]; sf.write(f'{D}/b{b}_{t}.wav', a, sr); print(b, t, round(len(a) / sr, 1), flush=True)
            torch.cuda.empty_cache()
    print('VOZ LISTA')


def f0(x, sr):
    W = int(.04 * sr); o = []
    for i in range(0, len(x) - W, int(.01 * sr)):
        q = x[i:i + W] * np.hanning(W)
        if np.sqrt((q ** 2).mean()) < .008: continue
        r = np.fft.irfft(abs(np.fft.rfft(q, 4096)) ** 2); lo, hi = sr // 360, sr // 80; k = lo + r[lo:hi].argmax()
        if r[k] > .35 * r[0]: o.append(sr / k)
    return np.array(o)


def oye():
    from faster_whisper import WhisperModel
    m = WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=8); R = []
    for b, (i0, f_) in enumerate(B):
        G = [(w, j, n) for j in range(i0, f_ + 1) for n, t in enumerate(F[j].split()) for w in norm(t)]
        for n in sorted(glob.glob(f'{D}/b{b}_*.wav')):
            a, sr = sf.read(n, dtype='float32'); x = np.interp(np.linspace(0, len(a) - 1, int(len(a) * 16000 / sr)), np.arange(len(a)), a).astype(np.float32)
            P = [(w, k.start, k.end) for s in m.transcribe(x, language='en', word_timestamps=True)[0] for k in s.words for w in norm(k.word)]
            q = difflib.SequenceMatcher(None, [g[0] for g in G], [p[0] for p in P], autojunk=False); H = {}
            for u in q.get_matching_blocks():
                for k in range(u.size): _, j, w = G[u.a + k]; _, t0, t1 = P[u.b + k]; H[(j, w)] = (min(t0, H.get((j, w), (9e9, 0))[0]), max(t1, H.get((j, w), (0, 0))[1]))
            fr = []
            for j in range(i0, f_ + 1):
                T = [H.get((j, w)) for w in range(len(F[j].split()))]; ok = [t for t in T if t]
                if not ok: fr.append(None); continue
                y = a[int(ok[0][0] * sr):int(ok[-1][1] * sr)]; h = f0(y, sr); c = max(3, len(h) // 5); st = 12 * np.log2(h / np.median(h)) if len(h) > 6 else np.zeros(6); fr.append(dict(ini=ok[0][0], fin=ok[-1][1], pal=T, ritmo=round(len(T) / max(.1, ok[-1][1] - ok[0][0]), 2), vida=round(float(np.percentile(st, 90) - np.percentile(st, 10)), 1), cae=round(float(np.median(st[-c:])), 1)))
            r = dict(b=b, t=int(n.split('_')[-1][:-4]), igual=round(q.ratio(), 3), dur=round(len(a) / sr, 2), oido=' '.join(p[0] for p in P), frases=fr); v = [z for z in fr if z]
            r['nota'] = round(-60 * (1 - q.ratio()) - 5 * sum(z is None for z in fr) + np.mean([min(z['vida'], 12) * .5 - max(0, z['cae'] + 1) * 1. for z in v] or [-99]), 2); R.append(r)
            print(b, r['t'], r['igual'], 'nota', r['nota'], '| ritmo', [z['ritmo'] for z in v], '| vida', [z['vida'] for z in v], '| cae', [z['cae'] for z in v], '' if r['igual'] == 1 else r['oido'], flush=True)
    json.dump(R, open(D + '/voz.json', 'w'))


def monta(vel, elige):
    R = json.load(open(D + '/voz.json')); FF = os.environ.get('FFMPEG', 'ffmpeg'); T, W, S = [], [], []; t = .12
    for b, (i0, f_) in enumerate(B):
        c = [r for r in R if r['b'] == b]; r = [x for x in c if x['t'] == elige[b]][0] if b in elige else max(c, key=lambda x: x['nota']); a, sr = sf.read(f"{D}/b{b}_{r['t']}.wav", dtype='float32'); print('bloque', b, 'toma', r['t'], 'nota', r['nota'])
        h = int(.005 * sr); e = np.convolve([np.sqrt((a[j:j + h] ** 2).mean()) for j in range(0, len(a) - h, h)], np.ones(5) / 5, 'same'); Q = r['frases']; corte = lambda x, y: (int(x / .005) + int(np.argmin(e[int(x / .005):max(int(x / .005) + 1, int(y / .005))]))) * .005
        for n, j in enumerate(range(i0, f_ + 1)):
            c0 = 0. if n == 0 else corte(Q[n - 1]['fin'] - .05, Q[n]['ini'] + .12); c1 = len(a) / sr if j == f_ else corte(Q[n]['fin'] - .05, Q[n + 1]['ini'] + .12)
            s = a[int(c0 * sr):int(c1 * sr)].copy(); v = np.where(abs(s) > .012)[0]; k0 = max(0, v[0] - int(.03 * sr)); s = s[k0:v[-1] + int(.08 * sr)]; k = int(.012 * sr); s[:k] *= np.linspace(0, 1, k); k = int(.05 * sr); s[-k:] *= np.linspace(1, 0, k)
            s = np.frombuffer(subprocess.run([FF, '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af', 'aresample=48000,atempo=%.4f' % vel, '-f', 'f32le', '-'], input=s.tobytes(), capture_output=True, check=True).stdout, '<f4').copy()
            s *= .09 / np.sqrt((s[abs(s) > .02] ** 2).mean()); S.append((t, s)); u = c0 + k0 / sr; pal = Q[n]['pal']; x = F[j].split()
            for w, z in enumerate(pal):       # palabra que Whisper no separo: se reparte el hueco
                if z is None: i = max([q[1] for q in pal[:w] if q] or [Q[n]['ini']]); g = min([q[0] for q in pal[w + 1:] if q] or [Q[n]['fin']]); pal[w] = z = (i, max(g, i + .1))
                W.append([round(t + max(0, z[0] - u) / vel, 3), round(t + (z[1] - u) / vel, 3), x[w], j])
            T.append([round(t + .03, 3), round(t + len(s) / 48000 - .08, 3)]); t = T[-1][1] + C['PAUSA'][j] - .03
    V = np.zeros(int((T[-1][1] + 1) * 48000), np.float32)
    for t, s in S: j = int(t * 48000); V[j:j + len(s)] += s
    sf.write(D + '/voz.wav', V, 48000); json.dump(T, open(D + '/tiempos.json', 'w')); json.dump(W, open(D + '/palabras.json', 'w')); print('voz hasta %.2f s' % T[-1][1], T)


if paso == 'tomas': tomas(int(sys.argv[3]))
elif paso == 'oye': oye()
else: monta(float(sys.argv[3]), {int(k): int(v) for k, v in (z.split(':') for z in sys.argv[4].split(','))} if len(sys.argv) > 4 else {})
