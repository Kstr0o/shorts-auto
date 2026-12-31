# objetos.py historia [tiempos.json] : como gestos.py, pero con las cosas (mechero, pan, carteles...): avisa si algo que se ve salta, gira de golpe, aparece o desaparece
import sys, os, json; sys.path.insert(0, '/root/m'); import stub
h = sys.argv[1]; D = '/root/m/historia-'; sys.path[:0] = [D + h, D + 'golem', D + 'zombi', D + 'esqueleto']
import bpy, mc, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as cam
def _est(nom): return {(x, y, 0): ('cobblestone', {}) for x in range(7) for y in range(7)}, (7, 7, 6)
mc.estructura = _est
import planos as PL
E = PL.construir(); T = PL.tiempos(json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None); E.T = T; C = PL.cortes(T); E.ini = {n: i / 30 for n, i, _ in C}
E.sc.render.resolution_x, E.sc.render.resolution_y = 1080, 1920

gente = set(); [gente.update([s.raiz] + list(s.raiz.children_recursive)) for s in E.gente.values()]
def raizde(o):
    while o.parent: o = o.parent
    return o
raices = {s.raiz for s in E.gente.values()}
OB = [o for o in E.sc.objects if o.type == 'MESH' and len(o.data.vertices) and not (raizde(o) in raices and any(o.name.startswith(x) for x in ('cab', 'cue', 'bra', 'ant', 'mus', 'pan', 'bl', 'vd', 'cej', 'par')))]
ITEMS = {o.name for o in OB if raizde(o) in raices and o.parent and (o.name.endswith('m') or 'item' in o.data.name)}
print('objetos', len(OB))
for n, a, b in C:
    PL.PLANOS[n][0](E); d = (b - a) / 30; ant = {}; mal = {}
    for f in range(b - a):
        PL.PLANOS[n][1](E, f / 30, d); bpy.context.view_layer.update()
        for o in OB:
            M = np.array(o.matrix_world); w = Vector(M[:3, 3]); v = not o.hide_render and np.linalg.norm(M[:3, 0]) > .02
            q = cam(E.sc, E.cam, w); en_ = -.05 < q.x < 1.05 and -.05 < q.y < 1.05 and q.z > 0 and q.z < 14; w = M[:3, 3]; r = M[:3, :3] / max(1e-6, np.linalg.norm(M[:3, 0]))
            if o.name in ant and raizde(o) not in raices or o.name in ant and o.name in ITEMS:
                v0, w0, r0, u0, g0, e0 = ant[o.name]; u = np.linalg.norm(w - w0); g = np.linalg.norm(r - r0); m = mal.setdefault(o.name, [])
                if v != v0 and (en_ or e0): m.append('%.2f %s' % (f / 30, 'APARECE' if v else 'DESAPARECE'))
                elif v and en_ and e0 and u > .22 and u0 < .3 * u: m.append('%.2f salta %.2f>%.2f' % (f / 30, u0, u))
                elif v and en_ and e0 and g > .7 and g0 < .3 * g: m.append('%.2f gira %.2f>%.2f' % (f / 30, g0, g))
            else: u = g = 0
            ant[o.name] = (v, w, r, u, g, en_)
    vis = {}
    for k, m in mal.items():
        for x in m: vis.setdefault(x, []).append(k)
    for x, k in sorted(vis.items()): print('%s de %.2f (abs %.2f) %s: %s' % (n, d, a / 30 + float(x.split()[0]), x, ' '.join(k[:4]) + (' +%d' % (len(k) - 4) if len(k) > 4 else '')))
print('FIN', h)
