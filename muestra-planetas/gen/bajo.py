# Pasa los animales esculpidos a pocos poligonos (aspecto de videojuego). Uso, despues de bicho.py: python gen/bajo.py
import bpy, numpy as np, os
from mathutils.kdtree import KDTree
AQ = os.path.dirname(os.path.abspath(__file__)); A = B = os.path.join(AQ, '..', 'datos')
def baja(v, f, caras):
    m = bpy.data.meshes.new('m'); m.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new('o', m); bpy.context.scene.collection.objects.link(o)
    q = o.modifiers.new('d', 'DECIMATE'); q.ratio = caras / len(f); q.use_symmetry = True; q.symmetry_axis = 'Y'; q.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); r = e.to_mesh(); r.calc_loop_triangles(); V = np.array([x.co[:] for x in r.vertices]); F = np.array([t.vertices[:] for t in r.loop_triangles]); e.to_mesh_clear(); bpy.data.objects.remove(o); return V, F
for n, c in (('solero', (2400, 1000)), ('farol', (2400, 1000))):
    d = np.load(os.path.join(A, n + '.npz')); s = {k: d[k] for k in ('jn', 'j', 'b')}; k = min(1, sum('v%d' % i in d for i in range(9)) - 1); v0, f0 = d['v%d' % k], d['f%d' % k]; t = KDTree(len(v0)); [t.insert(p, n_) for n_, p in enumerate(v0.tolist())]; t.balance()
    for i, caras in enumerate(c): v, f = baja(v0, f0, caras); q = np.array([t.find(p)[1] for p in v.tolist()]); s.update({'v%d' % i: v.astype(np.float32), 'f%d' % i: f.astype(np.int32), 's%d' % i: d['s%d' % k][q], 'w%d' % i: d['w%d' % k][q]}); print(n, i, len(v0), '->', len(v), len(f))
    np.savez_compressed(os.path.join(B, n + '.npz'), **s)
