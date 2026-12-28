"""Monta un largo 3D a partir de su guion: voz del canal con tiempos por palabra, render por trozos y union.

    python3 motor/tres/montar3d.py voz   his030_en                -> _trabajo/voz.wav y _trabajo/guion.json (con tiempos)
    python3 motor/tres/montar3d.py trozo 2/4                      -> _trabajo/seg_02.mp4 (solo imagen)
    python3 motor/tres/montar3d.py unir  salida/his030_en.mp4     -> une los trozos, pone la voz y deja al lado el .json para subirlo
    python3 motor/tres/montar3d.py lista his030_en ep050_es       -> en cuantos trozos se reparte cada uno (para la matriz de Actions)

Un id es largos3d/<id>.json. Los Shorts diarios van en un solo archivo con los dos idiomas (largos3d/ep050.json, con "texto",
"titulo", "descripcion" y "tags" como {"es": ..., "en": ...}) y se piden como ep050_es y ep050_en.

VOZ3D=sin salta la voz (tiempos estimados, video mudo): para probar la imagen sin descargar modelos.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
TRABAJO = os.path.join(AQUI, '_trabajo')
sys.path.insert(0, os.path.join(AQUI, '..'))
FPS = 30
GUIONES = os.path.join(AQUI, '..', '..', 'largos3d')
VERTICAL = ('vertical', '9:16')


def ruta_de(vid):
    """(archivo del guion, idioma que hay que sacar de el o None si el guion ya es de un solo idioma)."""
    if vid.endswith('.json'):
        return vid, None
    r = os.path.join(GUIONES, vid + '.json')
    if os.path.exists(r):
        return r, None
    base, _, idi = vid.rpartition('_')
    return os.path.join(GUIONES, base + '.json'), idi


def cargar(vid):
    ruta, idi = ruta_de(vid)
    with open(ruta, encoding='utf-8') as f:
        g = json.load(f)
    if idi:   # guion en dos idiomas: se queda con el pedido
        def uno(v):
            return v[idi] if isinstance(v, dict) and idi in v else v
        for k in ('titulo', 'descripcion', 'tags', 'hud'):
            if k in g:
                g[k] = uno(g[k])
        for e in g['escenas']:
            for k in ('texto', 'di'):
                if k in e:
                    e[k] = uno(e[k])
        g['idioma'] = idi
    return g, ruta


def validar_guion(ruta):
    """Lo que el lote comprueba al planificar (sin navegador). Los sitios, marcas y camaras los comprueba `validar` al renderizar."""
    try:
        with open(ruta, encoding='utf-8') as f:
            g = json.load(f)
    except Exception as e:
        return [f'json ilegible: {e}']
    mal = [f'falta "{k}"' for k in ('titulo', 'descripcion', 'tags', 'reparto', 'escenas') if not g.get(k)]
    for i, e in enumerate(g.get('escenas') or [], 1):
        if not e.get('sitio'):
            mal.append(f'escena {i}: falta "sitio"')
        if not e.get('texto') and not e.get('dur'):
            mal.append(f'escena {i}: sin "texto" ni "dur"')
    return mal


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


def cmd_voz(vid):
    g, ruta = cargar(vid)
    shutil.rmtree(TRABAJO, ignore_errors=True)
    os.makedirs(TRABAJO)
    base = os.path.basename(ruta)[:-5]
    g.setdefault('id', base)
    extra = os.path.join(os.path.dirname(ruta), re.sub(r'(_s\d+)?(_[a-z]{2})?$', '', base) + '.js')
    if os.path.exists(extra):   # decorados propios: los del largo valen tambien para sus Shorts (his030_s2_en usa his030.js)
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
    with open(os.path.join(TRABAJO, 'guion.json'), encoding='utf-8') as f:
        g = json.load(f)
    if g.get('titulo'):   # lo que necesita motor/subir.py
        meta = {k: g[k] for k in ('titulo', 'descripcion', 'tags', 'formato', 'miniatura') if k in g}
        with open(os.path.join(TRABAJO, 'musica.json')) as f:
            meta['musica'] = json.load(f)
        with open(salida[:-4] + '.json', 'w', encoding='utf-8') as f:
            json.dump({**meta, 'idioma': g.get('idioma', 'en'), 'voz': 'motor 3D'}, f, ensure_ascii=False, indent=1)
    if g.get('partes'):   # serie por partes (prueba HSB): Shorts verticales <id>_pN_<idioma> al lado del largo
        import partes
        partes.cortar(salida, g)
    print('hecho', salida)


def cmd_lista(*vids):
    """Para la matriz de Actions: un largo se pinta en 12 maquinas a la vez y un Short (vertical) en 2."""
    trozos = []
    for v in vids:
        n = 2 if cargar(v)[0].get('formato') in VERTICAL else 12
        trozos += [{'id': v, 'trozo': k, 'de': n} for k in range(1, n + 1)]
    print(json.dumps({'ids': list(vids), 'trozos': trozos}))


if __name__ == '__main__':
    orden, args = sys.argv[1], sys.argv[2:]
    {'voz': cmd_voz, 'validar': cmd_validar, 'trozo': cmd_trozo, 'unir': cmd_unir, 'lista': cmd_lista}[orden](*args)
