"""Fotos de muestra de la biblioteca: una imagen por accion de cada mecanismo y una hoja por mecanismo.

    blender -b -P motor/blender/muestras.py -- salida/ [mecanismo ...]      (sin nombres: todos)
    ANCHO=360 MUESTRAS=16 por defecto (Cycles en CPU, rapido); sale salida/<mecanismo>/<accion>.jpg y salida/<mecanismo>.jpg
"""
import bpy, sys, os, glob, importlib

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
os.environ.setdefault('MOTOR3D', 'cycles')
os.environ.setdefault('MUESTRAS', '16')
import comun

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SALIDA = os.path.abspath(argv[0] if argv else 'muestras_blender')
nombres = argv[1:] or sorted(os.path.basename(f)[:-3] for f in glob.glob(os.path.join(AQUI, 'mecanismos', '*.py'))
                             if not os.path.basename(f).startswith('_'))
ANCHO = int(os.environ.get('ANCHO', '360'))

for nombre in nombres:
    mod = importlib.import_module('mecanismos.' + nombre)
    for accion in mod.Mecanismo.ACCIONES:
        sc = comun.escena_vacia()
        sc.render.resolution_x, sc.render.resolution_y = ANCHO, ANCHO * 16 // 9
        cam = comun.Camara()
        m = mod.Mecanismo(dict(getattr(mod, 'MUESTRA', {})))
        # 1,5 s de accion para que lo que se mueve llegue a su sitio; se pinta el ultimo fotograma
        n = int(1.5 * comun.FPS)
        for f in range(n):
            c, mira, lens = m.fotograma({'accion': accion}, 0.25 + 0.5 * f / (n - 1), f / comun.FPS, f)
            cam.poner(f, c, mira, lens)
        comun.todo_lineal()
        sc.frame_set(n - 1)
        os.makedirs(os.path.join(SALIDA, nombre), exist_ok=True)
        sc.render.filepath = os.path.join(SALIDA, nombre, accion + '.jpg')
        bpy.ops.render.render(write_still=True)
    print('muestras', nombre, len(mod.Mecanismo.ACCIONES))
