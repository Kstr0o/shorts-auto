"""Piezas comunes de las escenas de Blender (materiales, cajas, cilindros, luces, ajustes de render)."""
import bpy, bmesh, math, os
from mathutils import Vector

FPS = 30


def V(*a):
    return Vector(a)


def lerp(a, b, p):
    return a + (b - a) * p


def suave(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


def escena_vacia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    if os.environ.get('MOTOR3D') == 'cycles':
        # sin tarjeta grafica (GitHub): Cycles en CPU con pocas muestras y quitarruido
        sc.render.engine = 'CYCLES'
        cy = sc.cycles
        cy.device = 'CPU'
        cy.samples = int(os.environ.get('MUESTRAS', '32'))
        cy.use_adaptive_sampling = True
        cy.adaptive_threshold = float(os.environ.get('UMBRAL', '0.05'))
        cy.use_denoising = True
        cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 6, 2, 3, 4
        cy.caustics_reflective = cy.caustics_refractive = False
        sc.render.use_persistent_data = True     # no rehace la escena entera en cada fotograma
    else:
        for nombre in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
            try:
                sc.render.engine = nombre
                break
            except TypeError:
                pass
        ee = sc.eevee
        for k, v in (('taa_render_samples', 24), ('use_raytracing', True), ('use_shadows', True),
                     ('shadow_ray_count', 2), ('use_fast_gi', True)):
            if hasattr(ee, k):
                try:
                    setattr(ee, k, v)
                except Exception:
                    pass
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 92
    return sc


def mundo(color=(0.012, 0.025, 0.07), fuerza=1.0):
    w = bpy.data.worlds.new('mundo')
    bpy.context.scene.world = w
    w.use_nodes = True
    f = w.node_tree.nodes['Background']
    f.inputs['Color'].default_value = (*color, 1)
    f.inputs['Strength'].default_value = fuerza
    return w


def mat(nombre, color, metal=0.0, rug=0.4, emis=None, fuerza=0.0, vidrio=0.0, alfa=1.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rug
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1)
        b.inputs['Emission Strength'].default_value = fuerza
    if vidrio:
        b.inputs['Transmission Weight'].default_value = vidrio
        b.inputs['IOR'].default_value = 1.45
    if alfa < 1:
        b.inputs['Alpha'].default_value = alfa
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
    return m


def brillo(m, color, fuerza, f):
    """Cambia y anima la emision de un material en el fotograma f."""
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value = (*color, 1)
    b.inputs['Emission Strength'].default_value = fuerza
    b.inputs['Emission Color'].keyframe_insert('default_value', frame=f)
    b.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)


def enlazar(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def poner(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


def liso(o):
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def caja(nombre, x0, x1, y0, y1, z0, z1, m=None):
    bpy.ops.mesh.primitive_cube_add(location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object
    o.name = nombre
    o.scale = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
    bpy.ops.object.transform_apply(scale=True)
    return poner(o, m) if m else o


def cil(nombre, r, prof, loc, rot=(0, 0, 0), m=None, v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=prof, location=loc, rotation=rot, vertices=v)
    o = bpy.context.object
    o.name = nombre
    bpy.ops.object.transform_apply(rotation=True)
    return poner(o, m) if m else o


def esfera(nombre, r, loc, m=None, seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object
    o.name = nombre
    liso(o)
    return poner(o, m) if m else o


def restar(o, cortadores):
    for c in cortadores:
        md = o.modifiers.new('b', 'BOOLEAN')
        md.operation = 'DIFFERENCE'
        md.object = c
        md.solver = 'EXACT'
        dg = bpy.context.evaluated_depsgraph_get()
        nueva = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        o.modifiers.clear()
        o.data = nueva
    for c in cortadores:
        bpy.data.objects.remove(c)


def biselar(o, w=0.015, seg=3):
    md = o.modifiers.new('bis', 'BEVEL')
    md.width = w
    md.segments = seg
    md.limit_method = 'ANGLE'
    return liso(o)


def malla(nombre, bm, m=None):
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    o = enlazar(bpy.data.objects.new(nombre, me))
    return poner(o, m) if m else o


def extruir(nombre, poly, grosor, m=None, y0=None):
    """Poligono en el plano XZ extruido en Y (centrado en y=0)."""
    y0 = -grosor / 2 if y0 is None else y0
    bm = bmesh.new()
    vs = [bm.verts.new((x, y0, z)) for x, z in poly]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, grosor, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return malla(nombre, bm, m)


def copia(o, loc=None):
    """Copia enlazada (misma malla) con sus hijos."""
    n = enlazar(o.copy())
    n.data = o.data
    n.parent = None
    for h in o.children:
        h2 = enlazar(h.copy())
        h2.data = h.data
        h2.parent = n
    if loc is not None:
        n.location = loc
    return n


def vacio(nombre, loc=(0, 0, 0)):
    o = enlazar(bpy.data.objects.new(nombre, None))
    o.location = loc
    return o


def luz(nombre, tipo, loc, energia, color, tam=1.0, mira=None):
    d = bpy.data.lights.new(nombre, tipo)
    d.energy = energia
    d.color = color
    if tipo == 'AREA':
        d.size = tam
    o = enlazar(bpy.data.objects.new(nombre, d))
    o.location = loc
    if mira is not None:
        o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


# Colores del estudio por canal ("paleta" en el objeto "blender" del episodio): fondo, contraluz y relleno.
PALETAS = {
    'lab': ((0.02, 0.05, 0.14), (0.3, 0.8, 1.0), (1, 0.7, 0.45)),        # El Laboratorio: azul de siempre
    'arctic': ((0.08, 0.16, 0.22), (0.7, 0.95, 1.0), (0.75, 0.85, 1.0)),  # Mad Maybe Lab: hielo, blancos y cian
    'ember': ((0.12, 0.035, 0.02), (1.0, 0.45, 0.15), (1, 0.6, 0.3)),     # Historias Sin Blanca: brasas
}
PALETA = 'lab'


def estudio(centro=(0, 0, 0), dist=6, fondo_y=6, color_fondo=None):
    """Luz de estudio del canal: clave calida, contraluz y relleno con los colores de la paleta, y fondo liso."""
    fondo, contra, relleno = PALETAS.get(PALETA, PALETAS['lab'])
    color_fondo = color_fondo or fondo
    c = Vector(centro)
    luz('clave', 'AREA', c + V(-0.7, -1, 0.85) * dist, 1500 * (dist / 6) ** 2, (1, 0.95, 0.88), 4, c)
    luz('contra', 'AREA', c + V(0.7, 0.5, 0.7) * dist, 1200 * (dist / 6) ** 2, contra, 3, c)
    luz('relleno', 'AREA', c + V(0.85, -0.85, -0.35) * dist, 400 * (dist / 6) ** 2, relleno, 3, c)
    caja('fondo', c.x - 60, c.x + 60, c.y + fondo_y, c.y + fondo_y + 0.5, c.z - 60, c.z + 60, mat('fondo_azul', color_fondo, 0, 0.9))


def estrellas(densidad=300, fuerza=3.0):
    """Cielo negro con estrellas (mundo) para los mecanismos del espacio."""
    w = mundo((0, 0, 0), 1)
    nt = w.node_tree
    N, L = nt.nodes, nt.links
    for n in list(N):
        N.remove(n)
    tc = N.new('ShaderNodeTexCoord')
    vo = N.new('ShaderNodeTexVoronoi')
    vo.inputs['Scale'].default_value = densidad
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.0
    mr.inputs['From Max'].default_value = 0.06
    mr.inputs['To Min'].default_value = fuerza
    mr.inputs['To Max'].default_value = 0.0
    bg = N.new('ShaderNodeBackground')
    out = N.new('ShaderNodeOutputWorld')
    L.new(tc.outputs['Generated'], vo.inputs['Vector'])
    L.new(vo.outputs['Distance'], mr.inputs['Value'])
    L.new(mr.outputs['Result'], bg.inputs['Strength'])
    bg.inputs['Color'].default_value = (0.8, 0.85, 1, 1)
    L.new(bg.outputs['Background'], out.inputs['Surface'])
    return w


def curva(nombre, pts, grosor, m=None, liso_=True):
    """Tubo que pasa por los puntos (x, y, z). liso_=False: tramos rectos."""
    cu = bpy.data.curves.new(nombre, 'CURVE')
    cu.dimensions = '3D'
    if liso_:
        sp = cu.splines.new('BEZIER')
        sp.bezier_points.add(len(pts) - 1)
        for bp, co in zip(sp.bezier_points, pts):
            bp.co = co
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
    else:
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for pt, co in zip(sp.points, pts):
            pt.co = (*co, 1)
    cu.bevel_depth = grosor
    cu.bevel_resolution = 4
    o = enlazar(bpy.data.objects.new(nombre, cu))
    if m:
        o.data.materials.append(m)
    return o


def ruido(nombre, color1, color2, escala=4.0, metal=0.0, rug=0.5, emis=None, fuerza=0.0, bultos=0.0, emis_ruido=False):
    """Material con manchas de ruido entre dos colores (piel, roca, lava...) y relieve opcional.
    emis_ruido: la luz propia sigue las manchas (soles, plasma) en vez de ser de un color liso que se quema a blanco."""
    m = mat(nombre, color1, metal, rug, emis, fuerza)
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N['Principled BSDF']
    ns = N.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value = escala
    ns.inputs['Detail'].default_value = 6
    cr = N.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.35, (*color1, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.65, (*color2, 1)
    L.new(ns.outputs['Fac'], cr.inputs['Fac'])
    L.new(cr.outputs['Color'], b.inputs['Base Color'])
    if emis_ruido:
        L.new(cr.outputs['Color'], b.inputs['Emission Color'])
    if bultos:
        bu = N.new('ShaderNodeBump')
        bu.inputs['Strength'].default_value = bultos
        L.new(ns.outputs['Fac'], bu.inputs['Height'])
        L.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m


class Camara:
    def __init__(self):
        d = bpy.data.cameras.new('cam')
        self.cam = enlazar(bpy.data.objects.new('cam', d))
        bpy.context.scene.camera = self.cam
        self.mira = vacio('mira')
        tc = self.cam.constraints.new('TRACK_TO')
        tc.target = self.mira
        tc.track_axis = 'TRACK_NEGATIVE_Z'
        tc.up_axis = 'UP_Y'
        d.dof.use_dof = True
        d.dof.focus_object = self.mira
        d.dof.aperture_fstop = 2.8
        d.clip_end = 2000
        self.d = d

    def poner(self, f, cam, mira, lens=50):
        self.cam.location = cam
        self.mira.location = mira
        self.d.lens = lens
        self.cam.keyframe_insert('location', frame=f)
        self.mira.keyframe_insert('location', frame=f)
        self.d.keyframe_insert('lens', frame=f)


def clave(o, prop, f, index=-1):
    o.keyframe_insert(prop, frame=f, index=index)


def todo_lineal():
    for o in list(bpy.data.objects) + list(bpy.data.materials) + list(bpy.data.cameras):
        ad = getattr(o, 'animation_data', None)
        if o.__class__.__name__ == 'Material' and o.node_tree:
            ad = o.node_tree.animation_data
        if ad and ad.action:
            try:
                for fc in ad.action.fcurves:
                    for kf in fc.keyframe_points:
                        kf.interpolation = 'LINEAR'
            except AttributeError:
                pass
