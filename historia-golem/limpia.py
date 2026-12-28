# Uso: python limpia.py entrada.wav salida.wav modelo.onnx [hz]     (FFMPEG = ruta de ffmpeg si no esta en el PATH)
# Quita el ruido de fondo de una voz con DPDFNet (dpdfnet2_48khz_hr.onnx, de la entrega speech-enhancement-models de k2-fsa/sherpa-onnx). Necesita sherpa-onnx y soundfile.
import sys, os, subprocess, numpy as np, soundfile as sf, sherpa_onnx as S
FF = os.environ.get('FFMPEG', 'ffmpeg'); ent, sal, mod = sys.argv[1:4]; hz = sys.argv[4] if len(sys.argv) > 4 else '24000'
c = S.OfflineSpeechDenoiserConfig(); c.model.dpdfnet.model = mod; c.model.num_threads = 4; d = S.OfflineSpeechDenoiser(c)
x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', ent, '-ac', '1', '-ar', str(d.sample_rate), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); r = d.run(x, d.sample_rate); y = np.array(r.samples, np.float32)
subprocess.run([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(r.sample_rate), '-ac', '1', '-i', '-', '-ar', hz, '-c:a', 'pcm_s16le', sal], input=y.tobytes(), check=True)
n = lambda v: np.percentile(20 * np.log10(np.sqrt((v[:len(v) // 960 * 960].reshape(-1, 960) ** 2).mean(1)) + 1e-9), [5, 50]); print('fondo y voz, dB: antes %.0f %.0f, despues %.0f %.0f' % (*n(x), *n(y)))
