# Voces del caso: el narrador es la voz clonada de siempre (voz/qwen/es_voz.wav) y los personajes, Qwen3-TTS VoiceDesign.
#   python mil/voces.py narrador 0      personaje y tanda; deja flac + json (lo que oye Whisper, palabra a palabra) en mil/voz/
import sys, json, os, numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
quien, tanda = sys.argv[1], int(sys.argv[2]); D = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(f'{D}/caso1.json', encoding='utf-8')); S = f'{D}/voz'; os.makedirs(S, exist_ok=True)
nar = quien == 'narrador'; torch.set_num_threads(os.cpu_count()); m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-' + ('Base' if nar else 'VoiceDesign'), device_map='cpu', dtype=torch.float32)
w = WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo', device='cpu', compute_type='int8'); suyas = [t for q, t in C['frases'] if q == quien]
if nar: P_ = m.create_voice_clone_prompt(ref_audio=f'{D}/../voz/qwen/es_voz.wav', ref_text=open(f'{D}/../voz/qwen/es_voz.txt', encoding='utf-8-sig').read().strip())
def graba(n, texto, como, semilla):
    torch.manual_seed(semilla); a, sr = m.generate_voice_clone(text=texto, language='Spanish', voice_clone_prompt=P_) if nar else m.generate_voice_design(text=texto, language='Spanish', instruct=como); a = np.asarray(a[0], np.float32).squeeze()
    x = np.interp(np.linspace(0, len(a) - 1, int(len(a) * 16000 / sr)), np.arange(len(a)), a).astype(np.float32); P = [[round(p.start, 2), round(p.end, 2), p.word.strip()] for s in w.transcribe(x, language='es', word_timestamps=True)[0] for p in s.words]
    sf.write(f'{S}/{n}.flac', a, sr); json.dump(P, open(f'{S}/{n}.json', 'w'), ensure_ascii=False); print(n, round(len(a) / sr, 1), ' '.join(p[2] for p in P), flush=True)
for v, como in enumerate([None] if nar else C['voces'][quien]):
    for k in range(3): graba(f'{quien}_{tanda}{v}{k}', ' '.join(suyas), como, 11 + 97 * (3 * tanda + k) if nar else 1000 * tanda + 10 * v + k)
    for g, t in enumerate(C['gritos'].get(quien, [])): graba(f'{quien}_g{g}_{tanda}{v}', t, como and como + ' Grita con todas sus fuerzas.', 500 + 10 * tanda + v)
