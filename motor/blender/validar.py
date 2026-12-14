"""Comprueba los episodios de Blender sin abrir Blender: mecanismo que existe y una accion valida en cada escena.

    python3 motor/blender/validar.py episodios/ysiNNN.json ...      (sin argumentos: lista mecanismos y acciones)
"""
import ast, re, glob, json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))


def acciones(que='ACCIONES'):
    res = {}
    for f in sorted(glob.glob(os.path.join(AQUI, 'mecanismos', '*.py'))):
        nombre = os.path.basename(f)[:-3]
        if nombre.startswith('_'):
            continue
        arbol = ast.parse(open(f, encoding='utf-8').read())
        for n in ast.walk(arbol):
            if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == que:
                res[nombre] = ast.literal_eval(n.value)
    # maquetas que solo existen en three.js (motor tres): export const ACCIONES = [...] / PIEZAS = [...]
    for f in sorted(glob.glob(os.path.join(AQUI, '..', 'tres', 'ingenieria', 'maquetas', '*.js'))):
        nombre = os.path.basename(f)[:-3]
        m = re.search(r'export const ' + que + r' = (\[[^\]]*\])', open(f, encoding='utf-8').read())
        if nombre not in res and m:
            res[nombre] = {k: '' for k in ast.literal_eval(m.group(1))}
    return res


if __name__ == '__main__':
    acc, piezas = acciones(), acciones('PIEZAS')
    if len(sys.argv) == 1:
        for m, a in acc.items():
            print(m)
            for k, v in a.items():
                print(f'  {k}: {v}')
            for k, v in acciones('PIEZAS').get(m, {}).items():
                print(f'  pieza {k}: {v}')
        sys.exit()
    mal = 0
    for ruta in sys.argv[1:]:
        ep = json.load(open(ruta, encoding='utf-8'))
        mec = ep.get('blender', {}).get('mecanismo')
        if mec not in acc:
            print(f'{ruta}: mecanismo "{mec}" no existe ({", ".join(acc)})')
            mal += 1
            continue
        for i, e in enumerate(ep['escenas']):
            b = e.get('b3d')
            a = b if isinstance(b, str) else (b or {}).get('accion')
            if a not in acc[mec]:
                print(f'{ruta}: escena {i + 1} sin accion valida ("{a}"); las de {mec}: {", ".join(acc[mec])}')
                mal += 1
            for c in e.get('capas', []):
                if c.get('t') == 'llamada' and c.get('pieza') not in piezas.get(mec, {}):
                    print(f'{ruta}: escena {i + 1}, llamada a "{c.get('pieza')}"; las piezas de {mec}: {", ".join(piezas.get(mec, {})) or "ninguna"}')
                    mal += 1
        if not ep.get('idiomas'):
            print(f'{ruta}: falta "idiomas" (un solo idioma por episodio)')
            mal += 1
    print('OK' if not mal else f'{mal} avisos')
    sys.exit(1 if mal else 0)
