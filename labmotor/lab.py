# Renderiza un short del Laboratorio con el motor común.
# Uso: python lab.py <escena: escenas/pie.py> <carpeta con voz.wav, frases.json, palabras.json> <es|en> [grid | t1,t2,...]
import sys, importlib.util
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import base
escena, carpeta, lang = sys.argv[1], sys.argv[2], sys.argv[3]
base.load(carpeta, lang)
spec = importlib.util.spec_from_file_location('escena', escena); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
frame = mod.frame
if hasattr(mod, 'ARRANQUE'):   # segundo de la frase 2 en el que se ve el problema: el fotograma 0 del video es ese, y sigue desde ahi en bucle
    ini, fin = base.marks[2], base.marks[3]
    def frame(t):
        if t >= base.marks[1]: return mod.frame(t)
        im = mod.frame(ini + (mod.ARRANQUE - ini + t) % (fin - ini))
        base.canvas(im); base.hook(mod.TX['hook']); return im
if len(sys.argv) > 4:
    ts = None if sys.argv[4] == 'grid' else [float(x) for x in sys.argv[4].split(',')]
    print('prev', base.preview(frame, ts))
else:
    print('ok', base.render(frame, mod.sonidos, Path(escena).stem.capitalize() + '-' + lang.upper()))
