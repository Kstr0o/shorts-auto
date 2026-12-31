# timbre.py wav guion.json : cuanto se parece la voz de cada frase (y de cada trozo de una frase) a la del resto. Lo mas bajo suena "a otra voz".
import sys, json, numpy as np, soundfile as sf, sherpa_onnx as so, parselmouth, glob
from parselmouth.praat import call
EX = [so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model=m, num_threads=4)) for m in ('/root/wh/wespeaker_en_voxceleb_CAM++.onnx', '/root/wh/nemo_en_titanet_small.onnx')]
def emb(e, x, sr):
    s = e.create_stream(); s.accept_waveform(sr, x.astype(np.float32)); s.input_finished(); v = np.array(e.compute(s)); return v / np.linalg.norm(v)
def largo(x, sr, m=2.2): return np.tile(x, max(1, int(np.ceil(m * sr / len(x)))))      # repetida: las frases cortas dan una huella inestable
def rasgos(x, sr):
    s = parselmouth.Sound(x, sr); p = s.to_pitch_ac(pitch_floor=65, pitch_ceiling=300); f = p.selected_array['frequency']; f = f[f > 0]; X = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; q = np.fft.rfftfreq(len(x), 1 / sr); b = lambda a, c: 10 * np.log10(X[(q >= a) & (q < c)].sum() + 1e-12); h = call(s.to_harmonicity_cc(), 'Get mean', 0, 0); return np.median(f) if len(f) else 0, b(80, 1000) - b(1000, 4000), b(80, 1000) - b(4000, 9000), h
if __name__ == '__main__':
    x, sr = sf.read(sys.argv[1]); x = x if x.ndim == 1 else x.mean(1); T = []
    for a, b, tx in json.load(open(sys.argv[2]))['frases']:
        if not tx.strip(): continue
        T.append((tx, x[int(a * sr):int((b + .05) * sr)]))
    E = [np.array([emb(e, largo(s, sr), sr) for _, s in T]) for e in EX]; R = np.array([rasgos(s, sr) for _, s in T]); M = np.median(R, 0)
    for k, (tx, s) in enumerate(T):
        c = [float(e[k] @ (lambda v: v / np.linalg.norm(v))(np.delete(e, k, 0).mean(0))) for e in E]; r = R[k] - M; print('%-46s parecido %.2f %.2f | f0 %3.0f  graves-medios %+5.1f  graves-agudos %+5.1f  limpieza %+5.1f' % (tx[:46], *c, R[k][0], *r[1:]))
