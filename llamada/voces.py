# Voces de un caso con Qwen3-TTS VoiceDesign: cada personaje dice todas sus frases seguidas, para que sea siempre la misma voz.
#   python llamada/voces.py caso1 nina 0      personaje y tanda; deja flac + json (lo que oye Whisper, palabra a palabra) en llamada/voz/<caso>
import sys, json, os, numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
caso, quien, tanda = sys.argv[1], sys.argv[2], int(sys.argv[3])
D = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(f'{D}/{caso}.json', encoding='utf-8')); S = f'{D}/voz/{caso}'; os.makedirs(S, exist_ok=True)
texto = '\n'.join(t for q, t in C['frases'] if q == quien); torch.set_num_threads(os.cpu_count())
m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign', device_map='cpu', dtype=torch.float32)
w = WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo', device='cpu', compute_type='int8')
for v, como in enumerate(C['voces'][quien]):
    for k in range(3):
        torch.manual_seed(1000 * tanda + 10 * v + k); a, sr = m.generate_voice_design(text=texto, language='English', instruct=como); a = np.asarray(a[0], np.float32).squeeze()
        x = np.interp(np.linspace(0, len(a) - 1, int(len(a) * 16000 / sr)), np.arange(len(a)), a).astype(np.float32); n = f'{S}/{quien}_{tanda}{v}{k}'
        P = [[round(p.start, 2), round(p.end, 2), p.word.strip()] for s in w.transcribe(x, language='en', word_timestamps=True)[0] for p in s.words]
        sf.write(n + '.flac', a, sr); json.dump(P, open(n + '.json', 'w')); print(n, round(len(a) / sr, 1), ' '.join(p[2] for p in P), flush=True)
