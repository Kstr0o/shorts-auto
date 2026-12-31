# Narra cuerpo3d/guion.json entero de una vez con la voz clonada de siempre (voz/qwen/es_voz.wav). Deja flac + json (lo que oye Whisper).
#   python cuerpo3d/voz.py 0      tanda (3 tomas por tanda)
import sys, json, os, difflib, numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
D = os.path.dirname(os.path.abspath(__file__)); Q = D + '/../voz/qwen/es_voz'; tanda = int(sys.argv[1]); os.makedirs(D + '/voz', exist_ok=True)
texto = ' '.join(json.load(open(D + '/guion.json', encoding='utf-8'))); norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
torch.set_num_threads(os.cpu_count()); m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base', device_map='cpu', dtype=torch.float32)
w = WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo', device='cpu', compute_type='int8')
voz = m.create_voice_clone_prompt(ref_audio=Q + '.wav', ref_text=open(Q + '.txt', encoding='utf-8-sig').read().strip())
for k in range(3):
    torch.manual_seed(11 + 97 * (3 * tanda + k)); a, sr = m.generate_voice_clone(text=texto, language='Spanish', voice_clone_prompt=voz); a = np.asarray(a[0], np.float32).squeeze()
    x = np.interp(np.linspace(0, len(a) - 1, int(len(a) * 16000 / sr)), np.arange(len(a)), a).astype(np.float32)
    P = [[round(p.start, 2), round(p.end, 2), p.word.strip()] for s in w.transcribe(x, language='es', word_timestamps=True)[0] for p in s.words]; n = f'{D}/voz/t{tanda}{k}'
    sf.write(n + '.flac', a, sr); json.dump(P, open(n + '.json', 'w'), ensure_ascii=False)
    print(n, round(len(a) / sr, 1), round(difflib.SequenceMatcher(None, norm(texto), norm(' '.join(p[2] for p in P)), autojunk=False).ratio(), 3), ' '.join(p[2] for p in P), flush=True)
