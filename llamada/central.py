# La central de emergencias: mesa, monitores, mapa al fondo; y la operadora con auriculares.
from cuarto import *
def operadora():
    a = Actor(RIGS+'/rain/rain.blend', 'CH-rain', 'RIG-rain', 'rain'); a.oculta('scarf')
    for o in a.obs:
        if o.type == 'MESH' and o.name.startswith('GEO') and o.animation_data and o.name in ('GEO-rain-body',): pass
    t = mat('camisa', (.022, .035, .075), .85); [viste(o, *[t]*len(o.material_slots)) for o in a.ob('top')]
    c = next(o for o in a.obs if o.name.startswith('GEO-rain-body') and 'nomask' not in o.name); s = c.copy(); s.data = c.data.copy(); s.name = 'manga'; bpy.context.scene.collection.objects.link(s)       # manga larga: copia del cuerpo, un poco mas gorda
    s.animation_data_clear(); s.shape_key_clear() if s.data.shape_keys else None; g = s.vertex_groups.new(name='manga'); W = c.matrix_world
    g.add([v.index for v in s.data.vertices if (.055 < abs((W @ v.co).x) < .50 or abs((W @ v.co).x) <= .055) and .85 < (W @ v.co).z < (1.36 if abs((W @ v.co).x) > .055 else 1.33)], 1, 'REPLACE')
    for m in list(s.modifiers):
        if m.type in ('MASK', 'VERTEX_WEIGHT_MIX'): s.modifiers.remove(m)
    m = s.modifiers.new('mk', 'MASK'); m.vertex_group = 'manga'; s.modifiers.move(len(s.modifiers)-1, 0); d = s.modifiers.new('d', 'DISPLACE'); d.strength = .006; d.mid_level = 0; [s.data.materials.clear(), s.data.materials.append(t)]
    for p in s.data.polygons: p.material_index = 0
    a.manga = s; return a
def cascos(a):       # auriculares con micro, pegados a la cabeza
    n = mat('casco', (.03, .03, .035), .35); g = mat('almohadilla', (.10, .10, .12), .8); dg = bpy.context.evaluated_depsgraph_get(); o = next(x for x in a.obs if x.name.startswith('GEO-rain-head')); V = [o.matrix_world @ v.co for v in o.evaluated_get(dg).data.vertices]; L, R = max(V, key=lambda v: v.x), min(V, key=lambda v: v.x); print('orejas', L, R); c, f, i, u = a.ejes(); O = []
    m = (L+R)/2; w = (L-R).length/2 + .002
    cu = bpy.data.curves.new('banda', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .009; sp = cu.splines.new('POLY'); sp.points.add(24)
    for k in range(25): t = math.pi*k/24; p = m + Vector((w*math.cos(t), .02, .195*math.sin(t)+.01)); sp.points[k].co = (*p, 1)
    b = bpy.data.objects.new('banda', cu); esc().collection.objects.link(b); cu.materials.append(n); O.append(b)
    for s in (1, -1): O.append(cil('copa', m + Vector((s*(w+.004), .01, 0)), .043, .032, n, rot=(0, 90, 0), bis=.008)); O.append(cil('esp', m + Vector((s*(w-.012), .01, 0)), .038, .02, g, rot=(0, 90, 0), bis=.006))
    cu = bpy.data.curves.new('micro', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0045; sp = cu.splines.new('POLY'); sp.points.add(12); A = m + Vector((-w, -.01, -.02)); Z = c + Vector((-.045, -.055, -.115)); 
    for k in range(13): t = k/12; p = A.lerp(Z, t) + Vector((-.035*math.sin(t*math.pi), 0, -.02*math.sin(t*math.pi))); sp.points[k].co = (*p, 1)
    b = bpy.data.objects.new('micro', cu); esc().collection.objects.link(b); cu.materials.append(n); O += [b, bola('esponja', Z, .013, g)]
    for o in O: pega(o, a, 'DEF-Head')
def central():
    W = bpy.data.worlds.new('central'); esc().world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.03, .07, .13, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .6
    p = mat('pared_c', (.03, .05, .09), .8); d = mat('mesa', (.10, .11, .13), .4); n = mat('negro', (.015, .015, .02), .4); caja('fondo', (0, 2.2, 1.4), (7, .1, 3), p); caja('mesa', (0, -.42, .70), (1.9, .62, .04), d, .01)
    az = mat('pantalla_az', (0, 0, 0), .3, emi=((.06, .28, .75), .8)); li = mat('lineas', (0, 0, 0), .3, emi=((.15, .55, .9), 1.6)); ro = mat('rojo', (0, 0, 0), .3, emi=((1., .06, .04), 9)); ve = mat('verde', (0,0,0), .3, emi=((.1, 1., .35), 5)); am = mat('ambar', (0,0,0), .3, emi=((1., .55, .1), 6)); R = random.Random(9)
    caja('mapa', (.1, 2.13, 1.65), (3.4, .02, 1.5), mat('mapa', (0,0,0), .4, emi=((.012, .05, .12), 1.)), 0)       # mapa de la ciudad con calles y avisos
    for _ in range(22): h = R.random() < .5; caja('calle', (.1 + R.uniform(-1.6, 1.6)*(not h), 2.115, 1.65 + R.uniform(-.7, .7)*h), (3.3 if h else .008, .004, .008 if h else 1.45), li if R.random() < .3 else az, 0, (0, R.choice([0,0,0,90*0+R.uniform(-14,14)]), 0))
    for _ in range(9): bola('aviso', (.1 + R.uniform(-1.5, 1.5), 2.10, 1.65 + R.uniform(-.6, .6)), .03, R.choice([ro, am, ve]), seg=12)
    for x, y, r in ((-1.5, 1.2, 12), (1.45, 1.3, -14), (-2.2, .4, 30), (2.2, .5, -28)): caja('mon', (x, y, 1.05), (.62, .04, .38), n, .01, (0, 0, r)); caja('pan', (x, y-.024, 1.05), (.58, .006, .34), az, 0, (0, 0, r)); caja('mesa2', (x, y-.1, .70), (1.1, .5, .04), d); [caja('txt', (x-.12+R.uniform(-.05,.05), y-.03, 1.17-.05*k), (R.uniform(.12,.3), .004, .012), li, 0, (0,0,r)) for k in range(5)]
    for x, r in ((-.52, 38), (.52, -38)): caja('mon', (x, -.52, 1.0), (.56, .03, .35), n, .01, (0, 0, r+180)); 
    L = dict(pant=luz('pant', 'AREA', (0, -.95, 1.15), 15, (.45, .72, 1.), .9, (0, 0, 1.3)), cal=luz('cal', 'AREA', (1.3, -.6, 2.1), 48, (1., .78, .58), .7, (0, 0, 1.35)), con=luz('con', 'AREA', (-1.2, 1.1, 2.0), 46, (.25, .55, 1.), .7, (0, 0, 1.4)))
    return L
def gestos(a):       # poses propias de la operadora, con los mismos mandos que usa su biblioteca
    def p(**k):
        D = {}
        for q, v in k.items():
            h, c, i = {'boca': ('MSTR-Jaw', 'rotation_euler', 0), 'comis': ('ACT-Lips_Corner', 'location', 1), 'ancho': ('ACT-Lips_Corner', 'location', 2), 'parp': ('ACT-Eyelid_Upper', 'location', 1), 'parpi': ('ACT-Eyelid_Lower', 'location', 1), 'ceja': ('MSTR-Eyebrow', 'location', 1), 'cejar': ('MSTR-Eyebrow', 'rotation_euler', 2), 'ls': ('MSTR-UpperLip', 'location', 1), 'li': ('MSTR-LowerLip', 'location', 1)}[q]
            for n, s in ([(h, 1)] if h in a.pb else [(h + '.L', 1), (h + '.R', -1 if q == 'cejar' else 1)]): D[(n, c, i)] = a.base[n][1 if 0 else ('location', 'rotation_quaternion', 'rotation_euler').index(c)][i] + s*v
        return D
    a.cache.update(sonrie=p(comis=.028, ancho=.008, parpi=.006), triste=p(comis=-.02), susto=p(parp=.032, parpi=-.022, ceja=.022, cejar=-.22), preocupa=p(ceja=.006, cejar=-.36, parp=.008), firme=p(ceja=-.012, cejar=.14), cierra=p(parp=-.032, parpi=.006),
                   A=p(boca=.24, ls=.004), E=p(boca=.10, ancho=.012, ls=.007, li=-.005), I=p(boca=.06, ancho=.017, ls=.008, li=-.006), O=p(boca=.17, ancho=-.026), U=p(boca=.07, ancho=-.036), M=p(boca=-.05), F=p(boca=.02, ls=.007), L=p(boca=.12, ls=.004))
