"""Pinta un episodio con un mecanismo de la biblioteca de Blender.

    blender -b -P motor/blender/pintar.py -- episodios/ysiNNN.json voz.json salida/
    TROZO=3/20   solo la tercera de veinte partes (para repartir en varias maquinas)
    MOTOR3D=cycles  Cycles en CPU (GitHub, sin tarjeta grafica); si no, EEVEE
    HOJA=1.5,6,12   solo esos segundos sueltos (para revisar)

El episodio lleva "blender": {"mecanismo": "cerradura"} y cada escena "b3d": {"accion": "...", ...opciones}.
voz.json lo deja montar.py voz: el inicio y el fin de cada escena (los de la voz de verdad).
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
comun.PALETA = ep['blender'].get('paleta', 'lab')
sc.frame_start, sc.frame_end = 0, TOTAL - 1
mec = importlib.import_module('mecanismos.' + ep['blender']['mecanismo'])
cam = comun.Camara()
m = mec.Mecanismo(ep['blender'])
BARRIO = ep['blender'].get('estilo') == 'barrio'     # terreno cortado, barrio y camara sin cortes (barrio.py)
if BARRIO:
    import barrio
    barrio.montar(ep['blender'], getattr(m, 'CENTRO', (0, 0, 0)), getattr(m, 'TAM', 2.0) * getattr(m, 'ALEJA', 1.0))

poses, cortes, k_ant = [], [], 0
for f in range(TOTAL):
    t = f / comun.FPS
    k = max([i for i, e in enumerate(escenas) if t >= e['ini']] or [0])
    if k != k_ant:
        cortes.append(f)
        k_ant = k
    e = escenas[k]
    p = (t - e['ini']) / (e['fin'] - e['ini'])
    b3d = ep['escenas'][k]['b3d']
    b3d = {'accion': b3d} if isinstance(b3d, str) else b3d
    poses.append(m.fotograma(b3d, p, t, f))
if BARRIO:
    poses = barrio.continua([barrio.encuadre(q, getattr(m, 'TAM', 2.0) * getattr(m, 'ALEJA', 1.0)) for q in poses], cortes)
for f, (c, mira, lens) in enumerate(poses):
    cam.poner(f, c, mira, lens)
comun.todo_lineal()
if BARRIO:
    barrio.resaltar(ep, escenas)

os.makedirs(SALIDA, exist_ok=True)

# rotulos "llamada": donde cae cada pieza en la pantalla en cada fotograma (montar.py dibuja la linea hasta ella).
# Lo calcula solo el primer trozo (o una pasada sin trozos) y lo deja en pos.json junto a los fotogramas.
piezas = sorted({c['pieza'] for e in ep['escenas'] for c in e.get('capas', []) if c.get('t') == 'llamada'})
if piezas and os.environ.get('TROZO', '1/1').split('/')[0] == '1':
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    pos = {n: [] for n in piezas}
    for f in range(TOTAL):
        sc.frame_set(f)
        for n in piezas:
            o = bpy.data.objects[n]
            centro = o.matrix_world @ (sum((Vector(v) for v in o.bound_box), Vector()) / 8)
            x, y, z = world_to_camera_view(sc, cam.cam, centro)
            pos[n].append([round(x * sc.render.resolution_x), round((1 - y) * sc.render.resolution_y)] if z > 0 else None)
    json.dump(pos, open(os.path.join(SALIDA, 'pos.json'), 'w'))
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
