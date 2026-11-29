"""Monta un largo 3D a partir de su guion: voz del canal con tiempos por palabra, render por trozos y union.

    python3 motor/tres/montar3d.py voz   largos3d/his030.json     -> _trabajo/voz.wav y _trabajo/guion.json (con tiempos)
    python3 motor/tres/montar3d.py trozo 2/4                      -> _trabajo/seg_02.mp4 (solo imagen)
    python3 motor/tres/montar3d.py unir  salida/his030.mp4        -> une los trozos y pone la voz

VOZ3D=sin salta la voz (tiempos estimados, video mudo): para probar la imagen sin descargar modelos.
"""
import glob
import json
import os
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
TRABAJO = os.path.join(AQUI, '_trabajo')
sys.path.insert(0, os.path.join(AQUI, '..'))
FPS = 30


def _voz(textos, idioma, tono, wav):
    import voz
    intentos = [('qwen', lambda: voz.sintetizar_qwen(textos, idioma, wav, tono)),
                ('supertonic', lambda: voz.sintetizar_supertonic(textos, idioma, wav))]
    intentos += [(v, (lambda v=v: voz.sintetizar_continuo(textos, idioma, wav, v))) for v in voz.VOCES_EDGE[idioma]]
    if idioma == 'es' and os.environ.get('VOZ_ES') != 'qwen':
        intentos = intentos[2:] + intentos[1:2]
    for nombre, f in intentos:
        try:
            dur, por = f()
            print('voz:', nombre, f'{dur:.1f} s', flush=True)
            return dur, por
        except Exception as e:
            print(f'voz: {nombre} no disponible ({type(e).__name__}: {str(e)[:120]})', flush=True)
    raise SystemExit('no hay ninguna voz disponible')


def cmd_voz(ruta):
    with open(ruta, encoding='utf-8') as f:
        g = json.load(f)
    shutil.rmtree(TRABAJO, ignore_errors=True)
    os.makedirs(TRABAJO)
    extra = ruta[:-5] + '.js'
    if os.path.exists(extra):
        shutil.copy(extra, os.path.join(TRABAJO, 'extra.js'))
    esc = [e for e in g['escenas'] if e.get('texto')]
    if os.environ.get('VOZ3D') != 'sin' and esc:
        wav = os.path.join(TRABAJO, 'voz.wav')
        tono = g.get('tono_voz', 'misterio')
        dur, por = _voz([e.get('di', e['texto']) for e in esc], g.get('idioma', 'en'), tono, wav)
        # cada escena empieza a mitad del silencio que la separa de la anterior
        cortes = [0.0] + [(por[i - 1][-1]['fin'] + por[i][0]['ini']) / 2 for i in range(1, len(esc))] + [dur + 0.35]
        for i, e in enumerate(esc):
            e['dur'] = round(cortes[i + 1] - cortes[i], 3)
            e['palabras'] = [[w['p'], round(w['ini'] - cortes[i], 3), round(w['fin'] - cortes[i], 3)] for w in por[i]]
    with open(os.path.join(TRABAJO, 'guion.json'), 'w', encoding='utf-8') as f:
        json.dump(g, f, ensure_ascii=False)
    for e in g['escenas']:                                          # sin voz: lo que tarda en leerse (igual que el motor)
        e.setdefault('dur', round(max(1.8, len(e.get('texto', '').split()) * 0.34 + 0.5), 3))
    with open(os.path.join(TRABAJO, 'guion.json'), 'w', encoding='utf-8') as f:
        json.dump(g, f, ensure_ascii=False)
    import sonido3d
    sonido3d.mezclar(TRABAJO)
    print('escenas', len(g['escenas']), 'con voz', sum('palabras' in e for e in g['escenas']))


def _render(modo, *resto, entorno=None):
    env = dict(os.environ, GUION='_trabajo/guion.json', **(entorno or {}))
    if os.path.exists(os.path.join(TRABAJO, 'extra.js')):
        env['EXTRA'] = '_trabajo/extra.js'
    r = subprocess.run(['node', os.path.join(AQUI, 'render3d.js'), *resto[:1], modo, *resto[1:]], env=env, cwd=AQUI)
    if r.returncode:
        raise SystemExit(f'el render ha fallado ({modo})')


def cmd_validar():
    _render('validar', os.path.join(TRABAJO, 'val'))


def cmd_trozo(trozo):
    k = int(trozo.split('/')[0])
    fr = os.path.join(TRABAJO, f'fr_{k:02d}')
    shutil.rmtree(fr, ignore_errors=True)
    _render(str(FPS), fr, entorno={'TROZO': trozo})
    seg = os.path.join(TRABAJO, f'seg_{k:02d}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-pattern_type', 'glob', '-i', os.path.join(fr, 'f_*.jpg'),
                    '-vf', 'noise=alls=3:allf=t,format=yuv420p', '-c:v', 'libx264', '-crf', '21', '-preset', 'medium', seg], check=True)
    shutil.rmtree(fr)
    print('trozo', trozo, 'listo')


def cmd_unir(salida):
    segs = sorted(glob.glob(os.path.join(TRABAJO, 'seg_*.mp4')))
    if not segs:
        raise SystemExit('no hay trozos que unir')
    lista = os.path.join(TRABAJO, 'lista.txt')
    with open(lista, 'w') as f:
        f.writelines(f"file '{s}'\n" for s in segs)
    os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
    wav = os.path.join(TRABAJO, 'mezcla.wav')
    audio = ['-i', wav] if os.path.exists(wav) else ['-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, *audio, '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '160k', '-shortest', '-movflags', '+faststart', salida], check=True)
    print('hecho', salida)


if __name__ == '__main__':
    orden, args = sys.argv[1], sys.argv[2:]
    {'voz': cmd_voz, 'validar': cmd_validar, 'trozo': cmd_trozo, 'unir': cmd_unir}[orden](*args)
