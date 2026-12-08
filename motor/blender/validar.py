"""Comprueba los episodios de Blender sin abrir Blender: mecanismo que existe y una accion valida en cada escena
(con "auto" no hace falta: cada escena sale de sus capas).

    python3 motor/blender/validar.py episodios/ysiNNN.json ...      (sin argumentos: lista mecanismos y acciones)
"""
import ast, glob, json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))


def acciones():
    res = {}
    for f in sorted(glob.glob(os.path.join(AQUI, 'mecanismos', '*.py'))):
        nombre = os.path.basename(f)[:-3]
        if nombre.startswith('_'):
            continue
        arbol = ast.parse(open(f, encoding='utf-8').read())
        for n in ast.walk(arbol):
            if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'ACCIONES':
                res[nombre] = ast.literal_eval(n.value)
    return res


if __name__ == '__main__':
    acc = acciones()
    if len(sys.argv) == 1:
        for m, a in acc.items():
            print(m)
            for k, v in a.items():
                print(f'  {k}: {v}')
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
            if mec == 'auto' and a is None:
                continue      # "auto" saca cada escena de sus capas
            if a not in acc[mec]:
                print(f'{ruta}: escena {i + 1} sin accion valida ("{a}"); las de {mec}: {", ".join(acc[mec])}')
                mal += 1
        if not ep.get('idiomas'):
            print(f'{ruta}: falta "idiomas" (un solo idioma por episodio)')
            mal += 1
    print('OK' if not mal else f'{mal} avisos')
    sys.exit(1 if mal else 0)
