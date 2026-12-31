from actor import *
import os
RIGS = os.environ.get('RIGS', '/tmp/rigs')       # personajes de Blender Studio (CC-BY): Ellie, Rex y Rain
def mat(n, col, rug=.6, bump=None, lunares=None, emi=None, met=0, sss=0, escala=40, fuerza=.3):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = met
    if sss: b.inputs['Subsurface Weight'].default_value = sss
    if emi: b.inputs['Emission Color'].default_value = (*emi[0], 1); b.inputs['Emission Strength'].default_value = emi[1]
    if lunares:       # lunares claros repartidos por la tela (UV)
        c = t.nodes.new('ShaderNodeTexCoord'); v = t.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = escala; v.inputs['Randomness'].default_value = .35; r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .2; r.color_ramp.elements[0].color = (*lunares, 1); r.color_ramp.elements[1].position = .24; r.color_ramp.elements[1].color = (*col, 1)
        t.links.new(c.outputs['UV'], v.inputs['Vector']); t.links.new(v.outputs['Distance'], r.inputs['Fac']); t.links.new(r.outputs['Color'], b.inputs['Base Color'])
    if bump:
        i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images[bump]; i.image.colorspace_settings.name = 'Non-Color'; u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = fuerza; u.inputs['Distance'].default_value = .01
        t.links.new(i.outputs['Color'], u.inputs['Height']); t.links.new(u.outputs['Normal'], b.inputs['Normal'])
    return m
def viste(o, *ms):
    for k, m in enumerate(ms):
        if k < len(o.material_slots): o.material_slots[k].link = 'DATA'; o.data.materials[k] = m
def suelta(o):       # quita lo que manda sobre la visibilidad, para mandar nosotros
    if o.animation_data:
        for d in list(o.animation_data.drivers):
            if d.data_path in ('hide_render', 'hide_viewport'): o.animation_data.drivers.remove(d)
def nina():
    a = Actor(RIGS+'/ellie/ellie.blend', 'CH-ellie', 'RIG-Ellie', 'ellie'); a.pelo = []
    for o in a.ob('hair'): suelta(o); o.hide_render = 'cut' in o.name or o.name in ('GEO-ellie_hair',); a.pelo += [o] if o.particle_systems and 'cut' not in o.name else []
    [pega(o, a, 'DEF-Head_Top') for o in a.pelo]; a.oculta('earrings', 'fannypack', 'jacket_pin', 'watch', 'handkerchief', 'boots', 'socks', 'laces'); f = [i.name for i in bpy.data.images if 'jacket.folds' in i.name][0]
    p = mat('pijama', (.86, .30, .36), .85, f, (1., .85, .75)); q = mat('pijama_dentro', (.95, .72, .66), .85)
    for o in a.ob('jacket'): viste(o, p, q) if o.name.startswith('GEO-ellie_jacket') and 'button' not in o.name else viste(o, mat('boton', (1, .95, .85), .3))
    for o in a.ob('trousers'): viste(o, p)
    return a
def malo():
    a = Actor(RIGS+'/rex/rex.blend', 'CH-rex', 'RIG-rex', 'rex'); a.oculta('rolex', 'belt_b')
    k = mat('cuello', (.012, .013, .018), .7); v = mat('jersey', (.035, .036, .045), .9)
    for o in a.ob('polo'): viste(o, k)
    vis = {}
    for m in {s.material for o in a.ob('sweater') for s in o.material_slots}: tinte(m, (.07, .07, .09), vis)
    for o in a.ob('eyebrows'): viste(o, mat('cejas', (.02, .015, .012), .8))
    a.oculta('hair'); gorro(a, 1.625, .25)
    return a
def tinte(m, col, vis=None):       # multiplica el color de un material suyo sin perder su textura
    vis = vis if vis is not None else {}
    def rec(t):
        for x in list(t.nodes):
            if x.type == 'GROUP' and x.node_tree:
                if x.node_tree.name not in vis: k = x.node_tree.name; vis[k] = c = x.node_tree.copy(); vis[c.name] = c; rec(c)
                x.node_tree = vis[x.node_tree.name]
            elif x.type == 'BSDF_PRINCIPLED':
                i = x.inputs['Base Color']; n = t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'MULTIPLY'; n.inputs[0].default_value = 1; n.inputs[7].default_value = (*col, 1)
                if i.is_linked: t.links.new(i.links[0].from_socket, n.inputs[6])
                else: n.inputs[6].default_value = i.default_value
                t.links.new(n.outputs[2], i)
    rec(m.node_tree)
def pega(o, a, h):       # lo une rigido a un hueso, sin moverlo de donde esta
    bpy.context.view_layer.update(); m = o.matrix_world.copy(); o.parent = a.r; o.parent_type = 'BONE'; o.parent_bone = h; bpy.context.view_layer.update(); o.matrix_world = m
def gorro(a, z, inc=0., tam=.014, col=(.02, .022, .03)):       # gorro de lana sobre la coronilla, pegado al hueso de la cabeza
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); o = a.ob('head')[0]; o = next(x for x in a.ob('head') if x.name.startswith('GEO-rex_head') and 'rig' not in x.name); ev = o.evaluated_get(dg); me = ev.to_mesh(); W = o.matrix_world
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.transform(W); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z + inc * f.calc_center_median().y < z or len(f.verts) < 3], context='FACES'); bm.normal_update()
    for v in bm.verts: v.co += v.normal * tam
    n = bpy.data.meshes.new('gorro'); bm.to_mesh(n); g = bpy.data.objects.new('gorro', n); bpy.context.scene.collection.objects.link(g); [setattr(p, 'use_smooth', True) for p in n.polygons]
    s = g.modifiers.new('s', 'SMOOTH'); s.iterations = 12; s.factor = .5; s = g.modifiers.new('g', 'SOLIDIFY'); s.thickness = .012; s.offset = 1
    n.materials.append(mat('lana', col, .95)); pega(g, a, 'DEF-Head_Top'); return g
