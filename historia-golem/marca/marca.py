# Foto y banner del canal: personaje, texturas y paisaje propios (nada del juego). Uso: marca.py foto|banner salida.png muestras
import bpy, sys, math, numpy as np
from mathutils import Vector
modo, sal, mu = sys.argv[-3:]; R = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W = sc.collection
def lin(c): return tuple(((v/255+.055)/1.055)**2.4 if v > 10 else v/255/12.92 for v in c)
def tex(nom, a, rug=.8, emi=0.):
    a = np.asarray(a, np.float32); h, w = a.shape[:2]; im = bpy.data.images.new(nom, w, h); b = np.ones((h, w, 4), np.float32); b[..., :3] = a[::-1]/255; im.pixels.foreach_set(b.ravel()); im.pack()
    m = bpy.data.materials.new(nom); m.use_nodes = True; n = m.node_tree; p = n.nodes['Principled BSDF']; t = n.nodes.new('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Closest'; n.links.new(t.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rug
    if emi: n.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emi
    return m
def grano(col, h=16, w=16, v=.13, s=0):
    r = np.random.default_rng(s); k = r.choice([-1.4, -.7, 0, 0, .5, 1.1], (h, w)); return np.clip(np.array(col)[None, None]*(1+v*k[..., None]), 0, 255)
def caja(nom, tam, loc, mat, padre=None, rot=(0, 0, 0), frente=None, arriba=None, px=None):
    """Caja con la textura repetida a tantos pixeles por unidad; 'frente' es la cara -Y."""
    x, y, z = [t/2 for t in tam]; V = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]; C = [((0,1,5,4),(tam[0],tam[2])),((1,2,6,5),(tam[1],tam[2])),((2,3,7,6),(tam[0],tam[2])),((3,0,4,7),(tam[1],tam[2])),((4,5,6,7),(tam[0],tam[1])),((3,2,1,0),(tam[0],tam[1]))]
    me = bpy.data.meshes.new(nom); me.from_pydata(V, [], [c for c, _ in C]); me.materials.append(mat); me.materials.append(frente or mat); me.materials.append(arriba or mat); uv = me.uv_layers.new().data; k = 0
    for i, (c, (a, b)) in enumerate(C):
        f = me.polygons[i]; f.material_index = 1 if i == 0 else 2 if i == 4 else 0; q = 1 if (i == 0 and frente) or px is None else 0; u, v = (1, 1) if q else (a*px/16, b*px/16)
        for s, t in ((0,0),(u,0),(u,v),(0,v)): uv[k].uv = (s, t); k += 1
    o = bpy.data.objects.new(nom, me); W.objects.link(o); o.location = loc; o.rotation_euler = rot; o.parent = padre; bv = o.modifiers.new('b', 'BEVEL'); bv.width = min(tam)*.018; bv.segments = 2; return o
def vac(loc, padre=None, rot=(0, 0, 0)): o = bpy.data.objects.new('v', None); W.objects.link(o); o.location = loc; o.parent = padre; o.rotation_euler = rot; return o

PIEL, OSC, PANZA = (104, 66, 176), (62, 36, 118), (150, 112, 214)
def cara():
    a = grano(PIEL, 16, 16, .10, 3); a[:3] = grano(OSC, 3, 16, .14, 4); a[3, [0,1,2,5,6,9,10,13,14,15]] = OSC; a[0:16, 0] *= .86; a[0:16, 15] *= .86
    a[4, 2:7] = a[4, 9:14] = (36, 18, 74); a[5, 5:7] = a[5, 9:11] = (36, 18, 74)            # cejas serias
    for x0 in (2, 10): a[5:9, x0:x0+4] = (255, 250, 236)
    a[5, 5] = a[5, 10] = (36, 18, 74)
    for x0 in (3, 11): a[5:7, x0+0:x0+2] = (24, 14, 40); a[5, x0+1] = (255, 255, 255)       # mira hacia arriba, a la flor
    a[9, 2:6] = a[9, 10:14] = (78, 46, 142)
    a[9:11, 1:3] = a[9:11, 13:15] = (232, 104, 150)                                        # colorete
    a[11, 3:13] = (44, 14, 52); a[12, 3:13] = (92, 22, 60); a[13, 4:12] = (44, 14, 52)
    for x in (4, 11): a[10:12, x] = (255, 246, 214)                                        # colmillos de abajo arriba
    for x in (6, 9): a[11, x] = (255, 246, 214)
    return a
M = tex('piel', grano(PIEL, s=1)); MO = tex('osc', grano(OSC, s=2)); MF = tex('cara', cara(), .7); MP = tex('panza', grano(PANZA, s=5)); MC = tex('cuerno', grano((255, 252, 244), 4, 4, .03, 6), .5, .25)
PET, POL, TAL = tex('petalo', grano((255, 92, 138), 4, 4, .06, 8), .6, .25), tex('polen', grano((255, 214, 70), 4, 4, .05, 9), .6, .4), tex('tallo', grano((72, 176, 74), 4, 4, .12, 10))
def flor(padre, loc, e=1., rot=(0, 0, 0)):
    f = vac(loc, padre, rot); f.scale = (e,)*3; caja('t', (.09, .09, .5), (0, 0, .37), TAL, f); caja('h', (.24, .05, .1), (.14, 0, .3), TAL, f, (0, -.5, 0))
    caja('c', (.2, .13, .2), (0, -.02, .74), POL, f)
    for x, z in ((.2, 0), (-.2, 0), (0, .2), (0, -.2)): caja('p', (.2, .1, .2), (x, 0, .74+z), PET, f)
    return f
def bicho(loc, giro=0., flor_mano=False):
    b = vac(loc, None, (0, 0, giro)); c = vac((0, 0, 2.05), b); caja('cabeza', (2, 1.9, 2), (0, 0, 1), M, c, frente=MF, arriba=MO, px=8)
    for s in (-1, 1):
        caja('cu1', (.4, .4, .34), (s*.78, .15, 2.15), MC, c); caja('cu2', (.26, .26, .34), (s*.88, .15, 2.46), MC, c); caja('or', (.34, .2, .5), (s*1.12, .25, 1.0), MO, c, (0, s*.35, 0), px=8)
    caja('cuerpo', (1.7, 1.2, 1.35), (0, .1, 1.4), M, b, px=8); caja('panza', (1.1, .1, .95), (0, -.53, 1.35), MP, b, px=8)
    for s in (-1, 1): caja('pie', (.62, .8, .75), (s*.5, 0, .38), MO, b, px=8)
    if flor_mano:
        caja('brI', (.5, .5, 1.3), (-1.12, .0, 1.35), M, b, (0, .12, 0), px=8); caja('brD', (.5, 1.35, .5), (1.12, -.62, 1.7), M, b, (.18, 0, -.12), px=8); flor(b, (1.05, -1.3, 1.75), 1.35, (.12, .1, 0))
    else: [caja('br', (.5, .5, 1.3), (s*1.12, 0, 1.35), M, b, (0, -s*.12, 0), px=8) for s in (-1, 1)]
    flor(c, (.12, -.45, 1.72), 1.35, (.1, .16, 0)) if not flor_mano else None; return b, c
def area(loc, hacia, e, tam, col): d = bpy.data.lights.new('a', 'AREA'); d.energy = e; d.size = tam; d.color = lin(col); o = bpy.data.objects.new('a', d); W.objects.link(o); o.location = loc; o.rotation_euler = (Vector(hacia)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def camara(loc, hacia, lente, shx=0, shy=0): d = bpy.data.cameras.new('c'); d.lens = lente; d.shift_x = shx; d.shift_y = shy; o = bpy.data.objects.new('c', d); W.objects.link(o); o.location = loc; o.rotation_euler = (Vector(hacia)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = int(mu); sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'
if modo == 'foto':
    r.resolution_x = r.resolution_y = 1024; bg.inputs[0].default_value = (*lin((255, 196, 84)), 1); bg.inputs[1].default_value = .4
    b, c = bicho((0, 0, -2.05), .24); c.rotation_euler = (.0, .05, 0)
    m = bpy.data.materials.new('f'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputMaterial'); e = n.nodes.new('ShaderNodeEmission'); g = n.nodes.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; tc = n.nodes.new('ShaderNodeTexCoord'); mp = n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.085,)*3; cr = n.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'; el = cr.color_ramp.elements
    el[0].color = (*lin((255, 138, 40)), 1); el[1].position = .38; el[1].color = (*lin((255, 168, 48)), 1); q = el.new(.56); q.color = (*lin((255, 196, 62)), 1); q = el.new(.72); q.color = (*lin((255, 222, 98)), 1)
    n.links.new(tc.outputs['Object'], mp.inputs[0]); n.links.new(mp.outputs[0], g.inputs[0]); n.links.new(g.outputs[0], cr.inputs[0]); n.links.new(cr.outputs[0], e.inputs[0]); n.links.new(e.outputs[0], o.inputs[0]); e.inputs[1].default_value = 1.
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 6, 1.2), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(m)
    area((-4, -6, 6), (0, 0, 1), 620, 3, (255, 240, 222)); area((5, -3, 2), (0, 0, 1), 170, 2, (120, 190, 255)); area((2.5, 4, 5), (0, 0, 1.4), 600, 2, (255, 214, 120)); camara((0, -9.2, 1.75), (.06, 0, 1.42), 84)
if modo == 'banner':
    # 2560x1440; lo que se ve en todos los aparatos es el centro, 1546x423
    r.resolution_x, r.resolution_y = 2560, 1440; r.film_transparent = False
    m = bpy.data.materials.new('cielo'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputMaterial'); e = n.nodes.new('ShaderNodeEmission'); im = bpy.data.images.new('c', 96, 54)
    yy, xx = np.mgrid[0:54, 0:96]; P = [(0, (18, 12, 58)), (.38, (84, 40, 132)), (.58, (232, 96, 128)), (.74, (255, 176, 84)), (1, (255, 214, 120))]; q = np.round(yy/53*18)/18; A_ = np.stack([np.interp(q, [p for p, _ in P], [np.array(lin(k))[z] for _, k in P]) for z in range(3)], -1)
    es = R.random((54, 96)) > .985; A_[es & (yy < 22)] = lin((255, 240, 220)); d = np.hypot(xx-60, yy-33); A_[d < 8] = lin((255, 236, 170))
    b_ = np.ones((54, 96, 4), np.float32); b_[..., :3] = A_[::-1]; im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(b_.ravel()); im.pack(); t = n.nodes.new('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Closest'; n.links.new(t.outputs[0], e.inputs[0]); n.links.new(e.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 40, 4.5), rotation=(math.pi/2, 0, 0)); p = bpy.context.object; p.scale = (76, 42.75, 1); p.data.materials.append(m)
    HI, TI, LA, TR, HO = tex('hierba', grano((58, 150, 118), s=20)), tex('tierra', grano((104, 62, 84), s=21)), tex('lado', np.vstack([grano((58, 150, 118), 4, 16, s=22), grano((104, 62, 84), 12, 16, s=23)])), tex('tronco', grano((92, 60, 70), s=24)), tex('hojas', grano((226, 92, 120), s=25, v=.2))
    al = lambda x, y: int(round(1.3*math.sin(x*.33+.6)+.9*math.sin(x*.17+y*.3)+max(0, y-4)*.28))
    for x in range(-19, 20):
        for y in range(-1, 17):
            z = al(x, y) if y > 1 else 0
            for k in range(0, 3 if y > 1 else 2): caja('b', (1, 1, 1), (x, y, z-.5-k), LA if k == 0 else TI, None, arriba=HI if k == 0 else TI, px=None if k == 0 else 16)
    for x, y, h in ((-15, 9, 5), (-10, 13, 6), (10.0, 12, 5), (15, 8, 6), (-18, 5, 4), (18, 12, 5), (3, 15, 5)):
        z = al(int(x), int(y)); x, y = int(x), int(y)
        for k in range(h): caja('t', (1, 1, 1), (x, y, z+.5+k), TR, px=16)
        for i in range(-2, 3):
            for j in range(-2, 3):
                for k in range(3):
                    if abs(i)+abs(j)+k*1.2 < 3.9 and R.random() > .1: caja('h', (1, 1, 1), (x+i, y+j, z+h-.5+k), HO, px=16)
    b, c = bicho((3.75, .1, 0), -.3); c.rotation_euler = (.02, -.05, .06); b.scale = (.7,)*3
    for x, y, e_ in ((5.6, -.7, .8), (7.9, .3, .9), (-9, -.6, .9), (-12.5, .2, 1), (10.5, -.3, .9), (-6.4, .6, .7)): flor(None, (x, y, 0 if y < 1.5 else al(int(x), int(y))), e_, (0, 0, .2))
    bg.inputs[0].default_value = (*lin((190, 130, 190)), 1); bg.inputs[1].default_value = .55
    area((-6, -9, 9), (3, 0, 1.5), 1900, 4, (255, 236, 220)); area((9, 16, 10), (0, 2, 1), 9000, 6, (255, 170, 90)); area((12, -4, 3), (3.7, 0, 1.5), 420, 2, (120, 170, 255)); camara((0, -19, 3.1), (0, 0, 2.35), 41)
sc.render.filepath = sal; bpy.ops.render.render(write_still=True)
