"""Pinta un episodio con un mecanismo de la biblioteca de Blender.

    blender -b -P motor/blender/pintar.py -- episodios/ysiNNN.json voz.json salida/
    TROZO=3/20   solo la tercera de veinte partes (para repartir en varias maquinas)
    MOTOR3D=cycles  Cycles en CPU (GitHub, sin tarjeta grafica); si no, EEVEE
    HOJA=1.5,6,12   solo esos segundos sueltos (para revisar)

El episodio lleva "blender": {"mecanismo": "cerradura"} y cada escena "b3d": {"accion": "...", ...opciones}.
Con "mecanismo": "auto" no hace falta "b3d": cada escena sale de sus capas (mecanismos/auto.py).
voz.json lo deja montar.py voz: el inicio y el fin de cada escena (los de la voz de verdad); al lado, emojis/ con las pegatinas.
"""
import bpy, sys, os, json, importlib

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import comun

argv = sys.argv[sys.argv.index('--') + 1:]
EP, VOZ, SALIDA = (os.path.abspath(a) for a in argv[:3])
ep = json.load(open(EP, encoding='utf-8'))
voz = json.load(open(VOZ, encoding='utf-8'))
escenas = voz['escenas']                     # [{"ini": s, "fin": s}, ...] en el orden del guion
TOTAL = int(escenas[-1]['fin'] * comun.FPS)

sc = comun.escena_vacia()
sc.frame_start, sc.frame_end = 0, TOTAL - 1
mec = importlib.import_module('mecanismos.' + ep['blender']['mecanismo'])
cam = comun.Camara()
m = mec.Mecanismo(dict(ep['blender'], _ep=ep, _emojis=os.path.join(os.path.dirname(VOZ), 'emojis')))

for f in range(TOTAL):
    t = f / comun.FPS
    k = max([i for i, e in enumerate(escenas) if t >= e['ini']] or [0])
    e = escenas[k]
    p = (t - e['ini']) / (e['fin'] - e['ini'])
    b3d = ep['escenas'][k].get('b3d') or 'auto'
    b3d = {'accion': b3d} if isinstance(b3d, str) else b3d
    c, mira, lens = m.fotograma(dict(b3d, _k=k, _dur=e['fin'] - e['ini']), p, t, f)
    cam.poner(f, c, mira, lens)
comun.todo_lineal()

os.makedirs(SALIDA, exist_ok=True)
if os.environ.get('HOJA'):
    for s in os.environ['HOJA'].split(','):
        f = int(float(s) * comun.FPS)
        sc.frame_set(f)
        sc.render.filepath = os.path.join(SALIDA, f'hoja_{f:05d}.jpg')
        bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(SALIDA, 'f_')
    if os.environ.get('TROZO'):
        i, n = map(int, os.environ['TROZO'].split('/'))
        sc.frame_start, sc.frame_end = TOTAL * (i - 1) // n, TOTAL * i // n - 1
    bpy.ops.render.render(animation=True)
