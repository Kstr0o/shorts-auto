# Short del Laboratorio con el LabMotor, de principio a fin en la nube (CPU): voz clonada, Whisper, hoja de revision y video.
# Uso: python labmotor/montar.py <video: ysi240_es | pie_en> <salida>      (episodio en episodios/ o en labmotor/ejemplos/)
#      python labmotor/montar.py <video> <salida> --seco                   (sin voz: tiempos repartidos por letras, solo la hoja;
#                                                                           sirve para revisar una escena nueva sin Qwen ni Whisper)
# El episodio es un json normal de la serie ysi (titulo, descripcion, tags, escenas[].texto, "idiomas") con
# "labmotor": {"escena": "<tema>"} -> labmotor/escenas/<tema>.py. Cada escena del json es una frase del guion.
# Una frase con texto "" esta quitada: no se dice ni se ve, y las demas conservan su numero (asi la escena no se toca).
# Voz: el guion ENTERO de una vez, 3 tomas (semillas 11+97*t, como en el PC). Se queda la que Whisper oye mejor; a igualdad,
# la que tiene todas las pausas entre frases de 0,1 a 0,5 s y, si siguen empatadas, la mas lenta (como se eligieron pie y pomo).
# Si ninguna llega a 0,98 de parecido, el video no sale (falla el job y el lote sigue con los demas).
import json, os, re, shutil, subprocess as sp, sys
from pathlib import Path
import numpy as np, soundfile as sf

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
REF = {'es': (RAIZ / 'voz' / 'qwen' / 'es_voz.wav', RAIZ / 'voz' / 'qwen' / 'es_voz.txt'),
       'en': (AQUI / 'voz' / 'en_ref.wav', AQUI / 'voz' / 'en_ref.txt')}
LENTO_EN = 1.09   # ingles un 9 % mas lento sin cambiar el tono (atempo=1/1.09, pedido del dueno 20/12); el espanol nunca se estira
MINIMO = 0.98


def episodio(ep):
    for d in (RAIZ / 'episodios', AQUI / 'ejemplos'):
        if (d / f'{ep}.json').exists():
            return json.load(open(d / f'{ep}.json', encoding='utf-8'))
    sys.exit(f'no existe el episodio {ep}')


def recortar(a, sr):
    nz = np.where(np.abs(a) > 0.01)[0]
    return a[max(0, nz[0] - int(sr * 0.04)):nz[-1] + int(sr * 0.1)] if len(nz) else a


def tomas(texto, idi, d, n=3):
    import torch
    from qwen_tts import Qwen3TTSModel
    sys.path.insert(0, str(RAIZ / 'motor'))
    from voz import _acortar_silencios
    torch.set_num_threads(os.cpu_count() or 4)
    m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base', device_map='cpu', dtype=torch.float32)
    wav, txt = REF[idi]
    prompt = m.create_voice_clone_prompt(ref_audio=str(wav), ref_text=txt.read_text(encoding='utf-8-sig').strip())
    for t in range(n):
        torch.manual_seed(11 + 97 * t)
        wavs, sr = m.generate_voice_clone(text=texto, language='Spanish' if idi == 'es' else 'English', voice_clone_prompt=prompt)
        a = _acortar_silencios(recortar(np.asarray(wavs[0], dtype=np.float32).squeeze(), sr), sr, 0.5)
        p = d / f'toma{t}.wav'
        sf.write(p, a, sr)
        if idi == 'en':
            sp.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', f'atempo={1 / LENTO_EN:.4f}', d / f'toma{t}_l.wav'], check=True)
            shutil.move(d / f'toma{t}_l.wav', p)
        yield t, p


def oir(d, wav, idi):
    """palabras.py sobre una toma: (parecido, pausas entre frases bien, duracion); deja palabras.json en d"""
    r = sp.run([sys.executable, AQUI / 'palabras.py', d, wav, d / 'palabras.json', idi], capture_output=True, text=True, env={**os.environ, 'HF_HUB_OFFLINE': '0'})
    print(r.stdout, r.stderr[-2000:] if r.returncode else '', flush=True)
    if r.returncode:
        raise RuntimeError('palabras.py fallo')
    pausas = [float(x) for x in re.findall(r'-?\d+\.?\d*', re.search(r'pausas (\[.*\])', r.stdout).group(1).replace('np.float64', ''))]
    return (float(re.search(r'parecido ([\d.]+)', r.stdout).group(1)), all(0.1 <= x <= 0.5 for x in pausas),
            float(re.search(r' dur ([\d.]+)', r.stdout).group(1)))


def frases_json(d, frases, dur):
    P = json.load(open(d / 'palabras.json', encoding='utf8'))
    dichas = [i for i, f in enumerate(frases) if f]      # palabras.py numera solo las dichas
    P = [[dichas[w[0]], *w[1:]] for w in P]
    json.dump(P, open(d / 'palabras.json', 'w', encoding='utf8'), ensure_ascii=False)
    F = []
    for i in range(len(frases)):
        w = [w for w in P if w[0] == i]
        if w: F.append({'ini': min(x[2] for x in w), 'fin': max(x[3] for x in w)})
        else: F.append({'ini': 2 * dur - F[-1]['fin'], 'fin': dur} if i > dichas[-1] else {'ini': F[-1]['fin'], 'fin': F[-1]['fin']})
    json.dump({'duracion': round(dur, 3), 'frases': F}, open(d / 'frases.json', 'w', encoding='utf8'))


def seco(d, frases):
    """tiempos falsos por letras (3,4 palabras/s) para ver la escena sin voz"""
    frases_todas, frases = frases, [f for f in frases if f]
    G = [[i, w] for i, f in enumerate(frases) for w in f.split()]
    t, P = 0.3, []
    for i, w in G:
        dw = 0.08 + 0.055 * len(w)
        P.append([i, w, round(t, 3), round(t + dw, 3)]); t += dw + (0.3 if w == frases[i].split()[-1] else 0.02)
    json.dump(P, open(d / 'palabras.json', 'w', encoding='utf8'), ensure_ascii=False)
    sf.write(d / 'voz.wav', np.zeros(int((t + 0.5) * 24000), np.float32), 24000)
    frases_json(d, frases_todas, t + 0.5)


def main():
    vid, salida = sys.argv[1], Path(sys.argv[2]).resolve()
    ep_id, idi = vid.rsplit('_', 1)
    ep = episodio(ep_id)
    frases = [e['texto'][idi].strip() for e in ep['escenas']]
    escena = AQUI / 'escenas' / (ep.get('labmotor', {}).get('escena', ep_id) + '.py')
    d = salida / vid
    d.mkdir(parents=True, exist_ok=True)
    (d / 'guion.txt').write_text('\n'.join(f for f in frases if f) + '\n', encoding='utf-8')
    lab = [sys.executable, AQUI / 'lab.py', escena, d, idi]
    if '--seco' in sys.argv:
        seco(d, frases)
        sp.run(lab + ['grid'], check=True)
        print('hoja:', d / 'prev.jpg')
        return
    mejor = None
    for t, p in tomas(' '.join(f for f in frases if f), idi, d):
        nota = oir(d, p, idi)
        print(f'toma {t}: parecido {nota[0]}, pausas bien {nota[1]}, {nota[2]} s', flush=True)
        if mejor is None or nota > mejor[0]:
            mejor = (nota, t, p)
            shutil.copy(d / 'palabras.json', d / 'palabras_mejor.json')
    (parecido, _, _), t, p = mejor
    if parecido < MINIMO:
        sys.exit(f'{vid}: ninguna toma llega a {MINIMO} (mejor {parecido}): no sale')
    shutil.copy(p, d / 'voz.wav'); shutil.move(d / 'palabras_mejor.json', d / 'palabras.json')
    a, sr = sf.read(d / 'voz.wav')
    frases_json(d, frases, len(a) / sr)
    sp.run(lab + ['grid'], check=True)
    animo = ep.get('musica', 'curioso')     # "musica": false lo deja solo con la voz y los efectos
    sp.run(lab, check=True, env={**os.environ, 'LAB_MUSICA': f'{vid} {animo}' if animo else ''})
    mp4 = salida / f'{vid}.mp4'
    shutil.move(next(d.glob('*-final.mp4')), mp4)
    shutil.copy(d / 'prev.jpg', salida / f'{vid}_hoja.jpg')
    dur = float(sp.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4], capture_output=True, text=True).stdout)
    meta = {'formato': 'labmotor', 'titulo': ep['titulo'][idi], 'descripcion': ep['descripcion'][idi], 'idea_de': ep.get('idea_de'), 'comentario_canal': '',
            'tags': ep['tags'][idi], 'sintetico': False,  # sin etiqueta de IA (pedido del dueno 20/12)
            'idioma': idi, 'voz': f'qwen clonada (toma {t}, parecido {parecido})',
            'musica': json.loads((d / 'musica.json').read_text()) if (d / 'musica.json').exists() else [],
            'duracion': round(dur, 1), 'archivo': mp4.name}
    json.dump(meta, open(salida / f'{vid}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{mp4}  {dur:.1f}s  toma {t}  parecido {parecido}')


if __name__ == '__main__':
    main()
