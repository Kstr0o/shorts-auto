# gestos.py historia [tiempos.json] : mueve cada plano fotograma a fotograma sin renderizar y avisa si alguien que se ve salta de golpe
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
for n, a, b in C:
    PL.PLANOS[n][0](E); d = (b - a) / 30; ant = {}; vel = {}; mal = {}
    for f in range(b - a):
        PL.PLANOS[n][1](E, f / 30, d); bpy.context.view_layer.update()
        for k, s in E.gente.items():
            for j, o in s.j.items():
                if j[:3] not in ('cab', 'bra', 'mus', 'ant', 'pan'): continue
                w = o.matrix_world @ Vector((0, 0, .3 if j[:3] == 'cab' else -.35)); q = cam(E.sc, E.cam, w); v = 0 < q.x < 1 and 0 < q.y < 1 and q.z > 0; w = np.array(w)
                if (k, j) in ant:
                    u = np.linalg.norm(w - ant[k, j]); p = vel.get((k, j), 0)
                    if v and u > .16 and p < .3 * u: mal.setdefault((a + f) / 30, []).append('%s.%s %.2f>%.2f' % (k, j, p, u))
                    vel[k, j] = u
                ant[k, j] = w
    for t, m in mal.items(): print('%s %5.2fs (t=%.2f de %.2f) %s' % (n, t, t - a / 30, d, ' '.join(m[:5])))
print('FIN', h)
