import bpy, math, sys
from mathutils import Vector, Matrix, Euler, Quaternion
def curvas(a):
    for l in a.layers:
        for s in l.strips:
            for b in s.channelbags: yield from b.fcurves
class Actor:
    """Un personaje: poses de su biblioteca mezcladas por peso, manos por IK en coordenadas del mundo, cabeza, ojos."""
    def __init__(s, f, col, rig, pref):
        with bpy.data.libraries.load(f, link=False) as (a, b): b.collections = [col]; b.actions = a.actions
        s.col = b.collections[0]; bpy.context.scene.collection.children.link(s.col); s.acc = {x.name.split('.0')[0] if x.name[-4:-3] == '.' else x.name: x for x in b.actions if x}
        bpy.context.view_layer.update(); s.obs = [o for o in s.col.all_objects if o]; s.r = next(o for o in s.obs if o.type == 'ARMATURE' and o.name.startswith(rig)); s.pref = pref
        if s.r.animation_data: s.r.animation_data.action = None
        s.pb = s.r.pose.bones; s.base = {b.name: (b.location.copy(), b.rotation_quaternion.copy(), b.rotation_euler.copy(), b.scale.copy()) for b in s.pb}; s.cache = {}; s.act = {}
        for o in s.obs:
            if o.name.startswith('WGT') or o.type in ('LIGHT', 'CAMERA'): o.hide_render = True
    def ob(s, t): return [o for o in s.obs if o.name.startswith(f'GEO-{s.pref}_{t}') or o.name.startswith(f'GEO-{s.pref}-{t}')]
    def oculta(s, *ts):
        for t in ts:
            for o in s.ob(t):
                for d in list(o.animation_data.drivers) if o.animation_data else []:
                    if d.data_path in ('hide_render', 'hide_viewport'): o.animation_data.drivers.remove(d)
                o.hide_render = True
    def reposo(s):
        for b in s.pb:
            l, q, e, z = s.base[b.name]; b.location = l; b.rotation_quaternion = q; b.rotation_euler = e; b.scale = z
    def _pose(s, n):
        if n not in s.cache:
            D = {}
            for c in curvas(s.acc[n]):
                if '["' in c.data_path and c.data_path.endswith(']') and not c.data_path.startswith('pose.bones'): continue
                if not c.data_path.startswith('pose.bones["'): continue
                h, r = c.data_path[12:].split('"]', 1)
                if h in s.pb and r in ('.location', '.rotation_quaternion', '.rotation_euler', '.scale'): D[(h, r[1:], c.array_index)] = c.evaluate(c.range()[0])
            s.cache[n] = D
        return s.cache[n]
    def mezcla(s, P, solo=None):
        """P = {pose: peso}; suma las diferencias con el reposo."""
        A = {}
        for n, w in P.items():
            if abs(w) < 1e-3: continue
            for (h, p, i), v in s._pose(n).items():
                if solo and not solo(h): continue
                b0 = s.base[h][('location', 'rotation_quaternion', 'rotation_euler', 'scale').index(p)][i]; A[(h, p, i)] = A.get((h, p, i), 0) + w * (v - b0)
        for (h, p, i), d in A.items(): x = getattr(s.pb[h], p); x[i] = x[i] + d
    def gira(s, h, x=0, y=0, z=0):
        b = s.pb[h]; q = Euler((math.radians(x), math.radians(y), math.radians(z))).to_quaternion()
        if b.rotation_mode == 'QUATERNION': b.rotation_quaternion = b.rotation_quaternion @ q
        else: b.rotation_euler = (b.rotation_euler.to_quaternion() @ q).to_euler(b.rotation_mode)
    def mueve(s, h, v):       # desplazamiento en ejes del mundo
        b = s.pb[h]; m = (s.r.matrix_world.to_3x3() @ b.bone.matrix_local.to_3x3()).inverted(); b.location = b.location + m @ Vector(v)
    def pon(s, h, loc, rot=None):       # coloca un control en el mundo
        bpy.context.view_layer.update(); b = s.pb[h]; m = s.r.matrix_world @ b.matrix; q = m.to_quaternion() if rot is None else (rot if isinstance(rot, Quaternion) else Euler([math.radians(a) for a in rot]).to_quaternion())
        b.matrix = s.r.matrix_world.inverted() @ Matrix.LocRotScale(Vector(loc), q, m.to_scale()); bpy.context.view_layer.update()
    def donde(s, h, cola=False): b = s.pb[h]; return s.r.matrix_world @ (b.tail if cola else b.head)
    def mano(s, L, loc, dedos, palma, codo=None):       # muneca en loc, con los dedos y la palma hacia donde se diga (mundo)
        def base(a, b): a = Vector(a).normalized(); b = Vector(b); b = (b - a*b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
        h = 'IK-MSTR-Wrist.' + L if 'IK-MSTR-Wrist.' + L in s.pb else 'IK-Hand.' + L; m0 = s.pb[h].bone.matrix_local.to_3x3(); R = base(dedos, palma) @ base((-1 if L == 'R' else 1, 0, 0), (0, 0, -1)).transposed()
        s.pon(h, loc, (R @ m0).to_quaternion())
        if codo: s.pon('IK-POLE-Arm.' + L if 'IK-POLE-Arm.' + L in s.pb else 'IK-Pole-Forearm.' + L, codo)
    def ejes(s):       # hacia donde mira la cabeza: centro de los ojos, frente, izquierda suya, arriba
        bpy.context.view_layer.update(); b = s.pb['DEF-Head']; q = (s.r.matrix_world @ b.matrix).to_quaternion() @ b.bone.matrix_local.to_quaternion().inverted(); c = (s.donde('DEF-Eye.L') + s.donde('DEF-Eye.R'))/2; return c, q @ Vector((0,-1,0)), q @ Vector((1,0,0)), q @ Vector((0,0,1))
    def ojos(s, h=0, v=0, d=1.6):       # grados a su izquierda (+) y hacia arriba (+), respecto a la cabeza
        c, f, i, u = s.ejes(); s.pon('MSTR-TGT-Eyes' if 'MSTR-TGT-Eyes' in s.pb else 'TGT-Eyes', c + d*(f + math.tan(math.radians(h))*i + math.tan(math.radians(v))*u))
