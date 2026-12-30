# Repaso de la voz ya montada, frase a frase y por separado, antes de renderizar. Caza lo que la transcripcion seguida no ve:
# una silaba de la frase siguiente pegada al final (o que falta al principio) y frases que salieron con otro timbre.
#   python repasa_voz.py carpeta_voz MODELO     carpeta_voz con voz.wav y tiempos.json; HISTORIA = carpeta de la historia
# MODELO: carpeta con sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8 y wespeaker_en_voxceleb_CAM++.onnx (releases de k2-fsa/sherpa-onnx)
import sys, os, ast, json, re, numpy as np, soundfile as sf, sherpa_onnx as so
D, M = sys.argv[1:3]; P = M + '/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/'; src = open(os.environ['HISTORIA'] + '/planos.py', encoding='utf-8').read()
F = [ast.literal_eval(n.value) for n in ast.parse(src).body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'FRASES'][0]
R = so.OfflineRecognizer.from_transducer(encoder=P + 'encoder.int8.onnx', decoder=P + 'decoder.int8.onnx', joiner=P + 'joiner.int8.onnx', tokens=P + 'tokens.txt', num_threads=4, model_type='nemo_transducer')
E = so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model=M + '/wespeaker_en_voxceleb_CAM++.onnx', num_threads=4))
NUM = {'1': 'one', '2': 'two', '3': 'three', '10': 'ten', '11': 'eleven'}; norm = lambda s: ''.join(NUM.get(w, w) for w in re.sub(r'[^a-z0-9 ]', '', s.lower()).split())
a, sr = sf.read(D + '/voz.wav', dtype='float32'); V, T = [], []
for t0, t1 in json.load(open(D + '/tiempos.json')):
    x = a[int((t0 - .05) * sr):int((t1 + .12) * sr)]; z = np.zeros(int(.3 * sr), np.float32); s = R.create_stream(); s.accept_waveform(sr, np.r_[z, x, z]); R.decode_stream(s); T.append(s.result.text)
    s = E.create_stream(); s.accept_waveform(sr, x); s.input_finished(); v = np.array(E.compute(s)); V.append(v / np.linalg.norm(v))
m = np.median(V, 0); m /= np.linalg.norm(m)
for f, t, v in zip(F, T, V): print('%-5s voz %.2f%s' % ('bien' if norm(f) == norm(t) else 'MIRAR', v @ m, ' OTRO TIMBRE' if v @ m < .6 else ''), '|', f, '' if norm(f) == norm(t) else '-> ' + t)
