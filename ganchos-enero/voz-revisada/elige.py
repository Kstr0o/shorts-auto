# elige.py historia "frase" voz.json carpeta bloque j : puntua esa frase en todas las tomas del bloque (huella de voz, tono, cola, transcripcion). La primera es la mejor.
import sys, json, subprocess, os; sys.path.insert(0, '/root/voz')
import numpy as np, soundfile as sf, sherpa_onnx, timbre as T
P = '/root/wh/sherpa-onnx-whisper-small.en/small.en-'; W = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=P + 'encoder.int8.onnx', decoder=P + 'decoder.int8.onnx', tokens=P + 'tokens.txt', num_threads=2)
def oye(a, r):
    a = np.interp(np.arange(0, len(a) / r, 1 / 16000), np.arange(len(a)) / r, a).astype(np.float32); s = W.create_stream(); s.accept_waveform(16000, np.concatenate([np.zeros(4000, np.float32), a, np.zeros(8000, np.float32)])); W.decode_stream(s); return s.result.text.strip()
def rapido(s, r, v=1.08): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(r), '-ac', '1', '-i', '-', '-af', 'aresample=48000,atempo=%.4f' % v, '-f', 'f32le', '-'], input=s.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32).astype(float)
def env(y, r, ms=10): w = int(ms / 1000 * r); return np.convolve(y ** 2, np.ones(w) / w, 'same')
def cola(y, r=48000): e = 10 * np.log10(env(y, r, 8) + 1e-10); e -= e.max(); u = np.where(e > -14)[0][-1]; q = np.where(e[u:] < -40)[0]; return q[0] / r * 1000 if len(q) else -1
def corte(s, r, a, b): e = env(s, r); i, j = int(max(0, a) * r), int(min(len(s) / r, b) * r); z = e[i:j]; return (i + int(np.where(z <= z.min() * 1.5 + 1e-12)[0].mean())) / r
def trozo(s, r, F, j): return 0. if j == 0 else corte(s, r, F[j - 1]['fin'] - .12, F[j]['ini'] + .12), len(s) / r if j + 1 == len(F) else corte(s, r, F[j]['fin'] - .04, F[j + 1]['ini'] + .08)
def centro(x, sr, G, quita):
    C = []
    for e in T.EX: v = np.mean([T.emb(e, T.largo(x[int(a * sr):int((q + .05) * sr)], sr), sr) for a, q, t in G if t not in quita], 0); C.append(v / np.linalg.norm(v))
    return C
if __name__ == '__main__':
    h, tx, js, dr, b, j = *sys.argv[1:5], int(sys.argv[5]), int(sys.argv[6]); D = '/root/voz/' + h + '/'; x, sr = sf.read(D + 'voz_buena.wav'); G = [f for f in json.load(open(D + 'guion.json'))['frases'] if f[2].strip()]; C = centro(x, sr, G, {tx}); R = []
    for q in json.load(open(js)):
        w = '%s/b%d_%d.wav' % (dr, b, q['t'])
        if q['b'] != b or not os.path.exists(w): continue
        s, r = sf.read(w); i, f = trozo(s, r, q['frases'], j); y = rapido(s[int(i * r):int(f * r)], r); e = env(y, 48000); on = np.where(e > e.max() * 10 ** -3.5)[0]; k = y[on[0]:on[-1]]; c = [float(T.emb(m, T.largo(k, 48000), 48000) @ v) for m, v in zip(T.EX, C)]
        R.append((sum(c) / 2, 'b%d_%-2d %.2f-%.2f  huella %.2f %.2f | f0 %3.0f dur %.2f cola %3.0f ms fin %.1f | %s' % (b, q['t'], i, f, *c, T.rasgos(k, 48000)[0], len(k) / 48000, cola(np.concatenate([y, np.zeros(4800)])), len(s) / r, oye(s[int(i * r):int(f * r)], r))))
    v = [g for g in G if g[2] == tx][0]; k = x[int(v[0] * sr):int((v[1] + .05) * sr)]; print('== %s | %s | ahora huella %.2f %.2f f0 %.0f' % (h, tx, *[float(T.emb(m, T.largo(k, sr), sr) @ c) for m, c in zip(T.EX, C)], T.rasgos(k, sr)[0])); [print('  ' + z[1]) for z in sorted(R, reverse=True)[:7]]
