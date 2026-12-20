# Renderiza un short del Laboratorio con el motor común.
# Uso: python lab.py <escena: escenas/pie.py> <carpeta con voz.wav, frases.json, palabras.json> <es|en> [grid | t1,t2,...]
import sys, importlib.util
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import base
escena, carpeta, lang = sys.argv[1], sys.argv[2], sys.argv[3]
base.load(carpeta, lang)
spec = importlib.util.spec_from_file_location('escena', escena); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
if len(sys.argv) > 4:
    ts = None if sys.argv[4] == 'grid' else [float(x) for x in sys.argv[4].split(',')]
    print('prev', base.preview(mod.frame, ts))
else:
    print('ok', base.render(mod.frame, mod.sonidos, Path(escena).stem.capitalize() + '-' + lang.upper()))
