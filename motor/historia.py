"""Validacion de los guiones de Historias Sin Blanca (historias/hisNNN_en.json) sin necesitar el estudio privado.

  python3 motor/historia.py historias/his008_en.json [historias/his008_s1_en.json ...]

El render lo hace el estudio privado (repo estudio-animacion, montar/montar.py) desde lote_semanal.yml.
"""
import json
import os
import re
import sys

PLANOS = ['alarm', 'alley', 'arm', 'brass', 'bus', 'cafe', 'call', 'countdown', 'cup', 'face', 'lottery', 'memory', 'montage',
          'night', 'notes', 'outro', 'phone', 'reset', 'rules', 'shopext', 'sunset', 'title', 'bed3d', 'shop3d', 'street3d',
          'escena', 'inserto', 'cartel']   # escenas montadas (25/11)
# moods del estudio (28/11): cada uno tiene 3-6 versiones que rotan solas de un video a otro. happy y funny son alias.
MOODS = ['tension', 'suspense', 'mystery', 'dark', 'sad', 'warm', 'calm', 'hopeful', 'wonder', 'curious', 'playful', 'action', 'epic',
         'triumph', 'happy', 'funny']
# sonidos que un plano puede pedir con "sfx" (el resto de efectos los pone el montaje solo)
SONIDOS = ['knock', 'door', 'notif', 'chime', 'phonebuzz', 'phonering', 'typing', 'paper', 'cash', 'coin', 'shutter', 'alarmbeep', 'scanbeep',
           'clock', 'heartbeat', 'thunder', 'carpass', 'footstep', 'cheer', 'applause', 'whistle', 'success', 'error', 'tada', 'scratch',
           'boing', 'slidedown', 'sigh', 'drone', 'riser', 'reverse', 'swell', 'impact', 'subdrop', 'thud', 'braam', 'stab', 'pianohit',
           'stinger', 'shimmer', 'powerup', 'glitch', 'flash', 'freeze', 'slowmo', 'whoosh', 'swoosh', 'pop', 'ding']


def extra_de(ruta):
    """historias/his008_s1_en.json -> historias/his008.js (planos nuevos de esa historia, si los hay)."""
    base = re.sub(r'(_s\d+)?_[a-z]{2}\.json$', '.js', ruta)
    return base if os.path.exists(base) else None


def validar(ruta, extra=None):
    try:
        g = json.load(open(ruta, encoding='utf-8'))
    except Exception as e:
        return [f'json roto: {e}']
    mal = [f'falta {k}' for k in ('id', 'titulo', 'descripcion', 'tags', 'lineas') if not g.get(k)]
    if mal:
        return mal
    extra = extra or extra_de(ruta)
    ok = set(PLANOS) | set(re.findall(r"reg2?\('([A-Za-z0-9_]+)'", open(extra).read()) if extra else [])
    for i, ln in enumerate(g['lineas']):
        if not ln.get('texto'):
            mal.append(f'linea {i}: sin texto')
        if not ln.get('planos'):
            mal.append(f'linea {i}: sin planos')
        for p in ln.get('planos', []):
            if p.get('t') not in ok:
                mal.append(f'linea {i}: plano desconocido {p.get("t")}')
            pedidos = p.get('sfx') or []
            for nom in ([pedidos] if isinstance(pedidos, str) else pedidos):
                if nom not in SONIDOS:
                    mal.append(f'linea {i}: sfx desconocido {nom} (vale {", ".join(SONIDOS)})')
    for m in g.get('musica', []):
        if len(m) != 3 or m[1] not in MOODS:
            mal.append(f'musica: {m} (formato [linea, mood, intensidad]; moods {MOODS})')
    if extra:
        import shutil
        import subprocess
        if shutil.which('node'):  # un error de sintaxis en los planos nuevos tiraria el render entero
            r = subprocess.run(['node', '--input-type=module', '--check'], stdin=open(extra), capture_output=True, text=True)
            if r.returncode:
                err = ' '.join(r.stderr.strip().splitlines()[:4])[:300]
                mal.append(f'{os.path.basename(extra)}: error de JavaScript: {err}')
    palabras = sum(len(ln['texto'].split()) for ln in g['lineas'])
    if g.get('formato_yt', 'largo') == 'largo' and not 1300 <= palabras <= 2600:
        mal.append(f'largo de {palabras} palabras (hacen falta 1300-2600; 1.389 dieron 8:50, para 14-16 min 2.200-2.500)')
    return mal


if __name__ == '__main__':
    fallos = {r: validar(r) for r in sys.argv[1:]}
    for r, m in fallos.items():
        print(r, 'OK' if not m else '\n  - ' + '\n  - '.join(m))
    sys.exit(1 if any(fallos.values()) else 0)
