import bpy, math
from mathutils import Vector
def mira(cam, a, giro=0.):
    q = (Vector(a) - cam.location).to_track_quat('-Z', 'Y'); cam.rotation_euler = q.to_euler(); cam.rotation_euler.rotate_axis('Z', math.radians(giro))
def luz(n, tipo, loc, e, col=(1,1,1), tam=1., a=(0,0,1)):
    l = bpy.data.lights.new(n, tipo); l.energy = e; l.color = col
    if tipo == 'AREA': l.size = tam
    o = bpy.data.objects.new(n, l); bpy.context.scene.collection.objects.link(o); o.location = loc; mira(o, a); return o
def cycles(w, h, s):
    e = bpy.context.scene; r = e.render; r.engine = 'CYCLES'; c = e.cycles; c.device = 'CPU'; c.samples = s; c.use_denoising = True; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_light_tree = True
    r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = 100; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95; r.use_compositing = False; r.use_sequencer = False; r.use_persistent_data = True
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 6
