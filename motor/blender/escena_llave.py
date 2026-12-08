# Escena 3D de la prueba: por que tu llave solo abre tu puerta (cerradura de pernos por dentro).
# blender -b -P escena_llave.py -- <tiempos.json> <salida_dir> [hoja t1,t2,...]
import bpy, bmesh, math, json, sys, os, random
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
TIEMPOS, SALIDA = os.path.abspath(argv[0]), os.path.abspath(argv[1])
HOJA = argv[3].split(',') if len(argv) > 3 and argv[2] == 'hoja' else None
FPS, COLA = 30, 0.6
AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTE = os.path.join(AQUI, 'sa', 'assets', 'fuentes', 'Baloo2-ExtraBold.ttf')

# ---- tiempos de escena (igual que render.py) ----
tj = json.load(open(TIEMPOS))
pe = tj['por_escena']
cortes = [0.0] + [(a[-1]['fin'] + b[0]['ini']) / 2 for a, b in zip(pe, pe[1:])] + [tj['dur'] + COLA]
ESC = list(zip(cortes, cortes[1:]))
TOTAL = int(cortes[-1] * FPS)

# ---- limpiar ----
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, TOTAL - 1
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
for nombre in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try:
        sc.render.engine = nombre
        break
    except TypeError:
        pass
if os.environ.get('MOTOR3D') == 'cycles':
    # sin tarjeta grafica (GitHub): Cycles en CPU con pocas muestras y quitarruido
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.device = 'CPU'
    cy.samples = int(os.environ.get('MUESTRAS', '32'))
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.05
    cy.use_denoising = True
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 4, 2, 3, 2
    cy.caustics_reflective = cy.caustics_refractive = False
ee = sc.eevee
for k, v in (('taa_render_samples', 24), ('use_raytracing', True), ('use_shadows', True),
             ('shadow_ray_count', 2), ('use_fast_gi', True)):
    if hasattr(ee, k):
        try: setattr(ee, k, v)
        except Exception: pass
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 92

# ---- utilidades ----
def mat(nombre, color, metal=0.0, rug=0.4, emis=None, fuerza=0.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rug
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1)
        b.inputs['Emission Strength'].default_value = fuerza
    return m

def poner(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o

def caja(nombre, x0, x1, y0, y1, z0, z1, m=None):
    bpy.ops.mesh.primitive_cube_add(location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object; o.name = nombre
    o.scale = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
    bpy.ops.object.transform_apply(scale=True)
    return poner(o, m) if m else o

def cil(nombre, r, prof, loc, rot=(0, 0, 0), m=None, v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=prof, location=loc, rotation=rot, vertices=v)
    o = bpy.context.object; o.name = nombre
    bpy.ops.object.transform_apply(rotation=True)
    return poner(o, m) if m else o

def restar(o, cortadores):
    for c in cortadores:
        md = o.modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = c; md.solver = 'EXACT'
        dg = bpy.context.evaluated_depsgraph_get()
        nueva = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        o.modifiers.clear(); o.data = nueva
    for c in cortadores:
        bpy.data.objects.remove(c)

def biselar(o, w=0.015, seg=3):
    md = o.modifiers.new('bis', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'
    bpy.context.view_layer.objects.active = o
    for p in o.data.polygons: p.use_smooth = True
    return o

def suave(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

LATON = mat('laton', (0.83, 0.58, 0.22), 1, 0.25)
LATON_C = mat('laton_claro', (0.95, 0.75, 0.38), 1, 0.18)
ACERO = mat('acero', (0.78, 0.8, 0.84), 1, 0.2)
ACERO_O = mat('acero_oscuro', (0.36, 0.38, 0.43), 1, 0.38)
MUELLE = mat('muelle', (0.7, 0.72, 0.76), 1, 0.15)
ROJO = mat('rojo', (0.8, 0.08, 0.06), 0.3, 0.35)

# ================= CERRADURA (cortada por la mitad, en el origen) =================
PX = [-0.8, -0.4, 0.0, 0.4, 0.8]          # pernos
LK = [0.5, 0.38, 0.58, 0.44, 0.36]        # largo de cada perno de llave
LD = 0.35                                  # perno de arriba
SUELO, CORTE = -0.2, 0.5                   # donde descansan, linea de corte
H_BUENA = [CORTE - l for l in LK]
H_MALA = [H_BUENA[0], H_BUENA[1], 0.14, H_BUENA[3], 0.02]   # uno de mas y uno de menos
TAPA_MUELLE = 1.5

rotor = bpy.data.objects.new('rotor', None); sc.collection.objects.link(rotor)

# tambor (bombin) de laton: medio cilindro con su ranura y sus agujeros
tambor = cil('tambor', 0.5, 2.5, (0, 0, 0), (0, math.radians(90), 0), LATON, 96)
c1 = caja('c', -2, 2, -1, 0.1, -1, 1)
c2 = caja('c', -1.35, 1.4, -0.2, 0.22, -0.3, 0.2)
cs = [cil('c', 0.1, 1.0, (x, 0.1, 0.25)) for x in PX]
restar(tambor, [c1, c2] + cs)
biselar(tambor, 0.01)
tambor.parent = rotor

# cuerpo (carcasa) de acero: medio bloque con hueco para el tambor y los agujeros de los pernos
cuerpo = caja('cuerpo', -1.35, 1.35, 0.1, 0.75, -0.75, 1.7, ACERO_O)
c3 = cil('c', 0.505, 3, (0, 0, 0), (0, math.radians(90), 0))
cs = [cil('c', 0.1, 1.4, (x, 0.1, 1.05)) for x in PX]
restar(cuerpo, [c3] + cs)
biselar(cuerpo, 0.03)

# linea de corte que se ilumina
LINEA = mat('linea', (1, 1, 1), 0, 0.5, (1, 1, 1), 0.0)
linea = caja('linea', -1.36, 1.36, 0.07, 0.09, CORTE - 0.022, CORTE + 0.022, LINEA)

# pernos y muelles
def perno(nombre, largo, m, punta=False):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.085, radius2=0.085, depth=largo)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, largo / 2))  # origen abajo
    if punta:
        for v in bm.verts:
            if v.co.z < 0.001: v.co.x *= 0.45; v.co.y *= 0.45
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nombre, me); sc.collection.objects.link(o)
    poner(o, m); biselar(o, 0.012)
    return o

def muelle(nombre):
    cu = bpy.data.curves.new(nombre, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); n = 9 * 24
    sp.points.add(n - 1)
    for i in range(n):
        a = i / 24 * 2 * math.pi
        sp.points[i].co = (0.07 * math.cos(a), 0.07 * math.sin(a), -i / (n - 1), 1)   # de 0 a -1: origen arriba
    cu.bevel_depth = 0.012; cu.bevel_resolution = 3
    o = bpy.data.objects.new(nombre, cu); sc.collection.objects.link(o)
    o.data.materials.append(MUELLE)
    return o

kp = [perno(f'kp{i}', LK[i], LATON_C, True) for i in range(5)]
dp = [perno(f'dp{i}', LD, ACERO) for i in range(5)]
mu = [muelle(f'mu{i}') for i in range(5)]
for i, x in enumerate(PX):
    kp[i].parent = rotor
    kp[i].location = (x, 0, SUELO)
    mu[i].location = (x, 0, TAPA_MUELLE)

# llaves
def perfil(h, x):
    """Altura del borde de arriba de la hoja en x (coordenadas de la llave metida)."""
    if x < -1.15: return None
    v = min([hi + 1.1 * abs(x - xi) for hi, xi in zip(h, PX)] + [0.16])
    v = min(v, -0.25 + (x + 1.15) * 1.6)   # punta en rampa
    return v

def llave(nombre, h, m_hoja, m_cabeza):
    xs = [-1.15 + i * 0.01 for i in range(int((1.45 + 1.15) / 0.01) + 1)]
    arriba = [(x, max(perfil(h, x), -0.22)) for x in xs]
    poly = [(-1.15, -0.25)] + arriba + [(1.45, -0.25)]
    bm = bmesh.new()
    vs = [bm.verts.new((x, -0.055, z)) for x, z in poly]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0.11, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free()
    hoja = bpy.data.objects.new(nombre, me); sc.collection.objects.link(hoja)
    poner(hoja, m_hoja); biselar(hoja, 0.008, 2)
    # surco a lo largo de la hoja
    surco = caja(nombre + '_surco', -1.0, 1.4, -0.075, -0.045, -0.17, -0.11, ACERO_O); surco.parent = hoja
    hombro = caja(nombre + '_hombro', 1.4, 1.62, -0.08, 0.08, -0.32, 0.3, m_cabeza); biselar(hombro, 0.03); hombro.parent = hoja
    bpy.ops.mesh.primitive_torus_add(major_radius=0.48, minor_radius=0.14, location=(2.1, 0, 0), rotation=(math.radians(90), 0, 0))
    aro = bpy.context.object; aro.name = nombre + '_aro'; poner(aro, m_cabeza); aro.parent = hoja
    for p in aro.data.polygons: p.use_smooth = True
    return hoja

buena = llave('buena', H_BUENA, LATON, LATON)
mala = llave('mala', H_MALA, ACERO, ROJO)
for k in (buena, mala): k.parent = rotor

# ================= PUERTA (lejos, en y=100) =================
PU = Vector((0, 100, 0))
MADERA = mat('madera', (0.13, 0.045, 0.02), 0, 0.4)
PARED = mat('pared', (0.78, 0.72, 0.62), 0, 0.85)
SUELO_M = mat('suelo', (0.2, 0.18, 0.17), 0, 0.6)
caja('pared', -6, 6, PU.y + 0.1, PU.y + 0.4, -1, 7, PARED)
caja('suelo', -6, 6, PU.y - 6, PU.y + 0.4, -1.1, -1, SUELO_M)
puerta = caja('puerta', -1.0, 1.0, PU.y - 0.05, PU.y + 0.1, -1, 3.2, MADERA); biselar(puerta, 0.02)
for zz in (0.1, 1.9):   # cuarterones
    caja('cuart', -0.75, 0.75, PU.y - 0.09, PU.y - 0.04, zz, zz + 1.0, MADERA)
for xx in (-1.12, 1.12):
    caja('marco', xx - 0.1, xx + 0.1, PU.y - 0.12, PU.y + 0.12, -1, 3.35, MADERA)
caja('marco_a', -1.22, 1.22, PU.y - 0.12, PU.y + 0.12, 3.2, 3.42, MADERA)
LOCK = Vector((0.65, PU.y - 0.06, 1.0))
escudo = cil('escudo', 0.16, 0.05, LOCK + Vector((0, -0.02, 0)), (math.radians(90), 0, 0), LATON, 64); biselar(escudo, 0.01)
cara = cil('cara', 0.11, 0.05, LOCK + Vector((0, -0.05, 0)), (math.radians(90), 0, 0), LATON_C, 64)
caja('ranura', LOCK.x - 0.012, LOCK.x + 0.012, LOCK.y - 0.09, LOCK.y - 0.07, LOCK.z - 0.07, LOCK.z + 0.05, ACERO_O)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=LOCK + Vector((0, -0.12, -0.45)))
pomo = bpy.context.object; poner(pomo, LATON); [setattr(p, 'use_smooth', True) for p in pomo.data.polygons]
cil('cuello', 0.05, 0.12, LOCK + Vector((0, -0.07, -0.45)), (math.radians(90), 0, 0), LATON)
# farol junto a la puerta
LUZF = mat('farol', (1, 0.8, 0.5), 0, 0.3, (1, 0.7, 0.35), 25)
cil('farol', 0.12, 0.35, (1.9, PU.y - 0.15, 2.4), m=LUZF)

# llave de la puerta: la misma malla, pequena y apuntando a la cerradura (+y)
llaveP = buena.copy(); llaveP.data = buena.data; sc.collection.objects.link(llaveP); llaveP.parent = None
for hijo in buena.children:
    h2 = hijo.copy(); h2.data = hijo.data; sc.collection.objects.link(h2); h2.parent = llaveP
llaveP.scale = (0.17, 0.17, 0.17)
llaveP.rotation_euler = (0, 0, math.radians(-90))

# ================= MUCHAS LLAVES (en x=200) =================
MU = Vector((200, 0, 0))
random.seed(7)
variantes = []
for v in range(10):
    h = [random.choice([-0.1, -0.04, 0.02, 0.08, 0.14]) for _ in range(5)]
    mcab = [LATON, ACERO, ROJO, LATON_C][v % 4]
    variantes.append(llave(f'var{v}', h, [LATON, ACERO][v % 2], mcab))
filas, cols = 34, 14
copias = []
for f in range(filas):
    for c in range(cols):
        base = variantes[(f * 7 + c * 3) % 10]
        o = base.copy(); o.data = base.data; sc.collection.objects.link(o)
        for hijo in base.children:
            h2 = hijo.copy(); h2.data = hijo.data; sc.collection.objects.link(h2); h2.parent = o
        o.location = MU + Vector(((c - cols / 2) * 3.9, random.uniform(-0.6, 0.6), (f - filas / 2) * 1.35))
        o.rotation_euler = (random.uniform(-0.25, 0.25), 0, random.uniform(-0.12, 0.12))
        copias.append((o, random.uniform(0, 6.28)))
for v in variantes:
    v.location = (0, 1000, 0)   # las originales fuera de plano

# ================= LUCES Y MUNDO =================
mundo = bpy.data.worlds.new('mundo'); sc.world = mundo; mundo.use_nodes = True
fondo = mundo.node_tree.nodes['Background']
fondo.inputs['Color'].default_value = (0.012, 0.025, 0.07, 1); fondo.inputs['Strength'].default_value = 1.0

def luz(nombre, tipo, loc, energia, color, tam=1.0, mira=None):
    d = bpy.data.lights.new(nombre, tipo); d.energy = energia; d.color = color
    if tipo == 'AREA': d.size = tam
    o = bpy.data.objects.new(nombre, d); sc.collection.objects.link(o); o.location = loc
    if mira is not None:
        o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

# laboratorio (cerradura)
luz('clave', 'AREA', (-4, -6, 5), 1500, (1, 0.95, 0.88), 4, (0, 0, 0.4))
luz('contra', 'AREA', (4, 3, 4), 1200, (0.3, 0.8, 1.0), 3, (0, 0, 0.4))
luz('relleno', 'AREA', (5, -5, -2), 400, (1, 0.7, 0.45), 3, (0, 0, 0.4))
fondo_lab = caja('fondo_lab', -30, 30, 6, 6.5, -30, 30, mat('azul', (0.02, 0.05, 0.14), 0, 0.9))
# puerta: atardecer
luz('farol_l', 'POINT', (1.9, PU.y - 0.4, 2.3), 120, (1, 0.65, 0.3))
luz('cielo_p', 'AREA', (-3, PU.y - 6, 4), 500, (0.55, 0.65, 1.0), 6, (0.5, PU.y, 1))
luz('sol_p', 'AREA', (5, PU.y - 4, 2), 450, (1, 0.6, 0.35), 3, (0.6, PU.y, 1))
# muchas llaves
luz('m1', 'AREA', MU + Vector((-10, -25, 15)), 40000, (1, 0.95, 0.9), 20, MU)
luz('m2', 'AREA', MU + Vector((15, 10, 10)), 30000, (0.3, 0.75, 1.0), 20, MU)

# ================= CAMARA =================
cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
mira = bpy.data.objects.new('mira', None); sc.collection.objects.link(mira)
tc = cam.constraints.new('TRACK_TO'); tc.target = mira; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
cam_d.dof.use_dof = True; cam_d.dof.focus_object = mira; cam_d.dof.aperture_fstop = 2.8

def lerp(a, b, p): return a + (b - a) * p
def V(*a): return Vector(a)

# ================= ANIMACION FOTOGRAMA A FOTOGRAMA =================
LLAVE_A, LLAVE_B = V(1.15, PU.y - 1.0, 1.0), V(0.65, PU.y - 0.33, 1.0)
CAM_A, MIRA_A = V(2.1, PU.y - 2.5, 1.35), V(0.85, PU.y - 0.4, 1.0)
COL_LINEA = {'blanca': (1, 1, 1), 'roja': (1, 0.08, 0.05), 'verde': (0.15, 1, 0.3)}

def estado(t):
    k = max(i for i, (a, b) in enumerate(ESC) if t >= a or i == 0)
    a, b = ESC[k]; p = (t - a) / (b - a)
    e = dict(k=k, rot=0.0, off_b=9.0, off_m=9.0, linea=('blanca', 0.4), lens=50)
    if k in (0, 7):                                   # puerta
        if k == 0:
            q = suave(p)
            e['llaveP'] = lerp(LLAVE_A, LLAVE_B, q)
            e['cam'] = lerp(CAM_A, V(1.55, PU.y - 1.75, 1.2), q)
            e['mira'] = lerp(MIRA_A, V(0.75, PU.y - 0.3, 1.0), q)
        else:
            q = suave(p)
            # primer plano de los dientes y vuelve al encuadre del principio (bucle)
            e['llaveP'] = LLAVE_A
            e['cam'] = lerp(LLAVE_A + V(1.1, -0.45, 0.22), CAM_A, q)
            e['mira'] = lerp(LLAVE_A + V(0, 0.05, 0.02), MIRA_A, q)
        e['lens'] = 50
    elif k == 1:                                      # se ve por dentro
        q = suave(p)
        ang = lerp(-0.75, -0.08, q)
        d = lerp(7.5, 8.6, q)
        e['cam'] = V(math.sin(ang) * d, -math.cos(ang) * d, lerp(2.6, 0.9, q))
        e['mira'] = V(0, 0, lerp(0.7, 0.95, q))
    elif k == 2:                                      # bloqueado
        e['cam'] = V(-0.3, -6.2, 1.0); e['mira'] = V(0, 0, 0.95)
        env = math.sin(math.pi * min(1, p * 1.15))
        e['rot'] = math.radians(5) * math.sin(t * 38) * env
        e['linea'] = ('roja', 12 + 10 * abs(math.sin(t * 12)))
    elif k == 3:                                      # entra la llave
        q = suave(min(1, p / 0.85))
        e['off_b'] = lerp(3.2, 0.0, q)
        e['cam'] = lerp(V(1.6, -8.0, 0.9), V(0.4, -7.2, 0.7), suave(p)); e['mira'] = lerp(V(1.2, 0, 0.85), V(0.3, 0, 0.95), suave(p))
    elif k == 4:                                      # la buena gira
        e['off_b'] = 0.0
        e['linea'] = ('verde', 18.0 if p > 0.12 else 0.4)
        e['rot'] = math.radians(-75) * suave((p - 0.3) / 0.5)
        e['cam'] = lerp(V(0.4, -7.2, 0.7), V(-2.4, -6.0, 1.9), suave(p)); e['mira'] = V(0.2, 0, 0.9)
    elif k == 5:                                      # la de un desconocido
        e['off_m'] = lerp(3.2, 0.0, suave(min(1, p / 0.4)))
        env = max(0.0, math.sin(math.pi * min(1, (p - 0.45) / 0.55))) if p > 0.45 else 0
        e['rot'] = math.radians(5) * math.sin(t * 38) * env
        e['linea'] = ('roja', 12 + 10 * abs(math.sin(t * 12))) if p > 0.45 else ('blanca', 0.4)
        e['cam'] = lerp(V(0.9, -6.4, 0.6), V(0.0, -5.6, 0.55), suave(p)); e['mira'] = V(0.3, 0, 0.9)
    elif k == 6:                                      # miles de llaves
        q = suave(p)
        e['cam'] = MU + lerp(V(0.6, -4.5, 0.4), V(-2, -58, 6), q ** 1.3)
        e['mira'] = MU + lerp(V(0.6, 0, 0.2), V(0, 0, 0), q)
        e['lens'] = lerp(50, 35, q)
    return e

def altura_perno(i, off, h):
    z = perfil(h, PX[i] - off)
    return SUELO if z is None else max(SUELO, z)

def aplicar(t, f):
    e = estado(t)
    cam.location = e['cam']; mira.location = e['mira']; cam_d.lens = e['lens']
    cam.keyframe_insert('location', frame=f); mira.keyframe_insert('location', frame=f); cam_d.keyframe_insert('lens', frame=f)
    rotor.rotation_euler = (e['rot'], 0, 0); rotor.keyframe_insert('rotation_euler', frame=f)
    usa_mala = e['k'] == 5
    buena.location = (e['off_b'] if not usa_mala else 9.0, 0, 0); buena.keyframe_insert('location', frame=f)
    mala.location = (e['off_m'] if usa_mala else 9.0, 0, 0); mala.keyframe_insert('location', frame=f)
    h, off = (H_MALA, e['off_m']) if usa_mala else (H_BUENA, e['off_b'])
    for i in range(5):
        zb = altura_perno(i, off, h)
        kp[i].location.z = zb; kp[i].keyframe_insert('location', frame=f)
        # el perno de arriba se queda en el cuerpo: si el tambor gira, se queda en la linea de corte
        zd = zb + LK[i]
        dp[i].location = (PX[i], 0, zd); dp[i].keyframe_insert('location', frame=f)
        mu[i].scale = (1, 1, TAPA_MUELLE - (zd + LD)); mu[i].keyframe_insert('scale', frame=f)
    col, fuerza = e['linea']
    nb = LINEA.node_tree.nodes['Principled BSDF']
    nb.inputs['Emission Color'].default_value = (*COL_LINEA[col], 1); nb.inputs['Emission Strength'].default_value = fuerza
    nb.inputs['Emission Color'].keyframe_insert('default_value', frame=f); nb.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    if 'llaveP' in e:
        llaveP.location = e['llaveP']; llaveP.keyframe_insert('location', frame=f)
    for o, fase in copias:
        o.rotation_euler.x = 0.25 * math.sin(t * 1.3 + fase); o.keyframe_insert('rotation_euler', index=0, frame=f)

for f in range(TOTAL):
    aplicar(f / FPS, f)
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        try:
            for fc in o.animation_data.action.fcurves:
                for kf in fc.keyframe_points: kf.interpolation = 'LINEAR'
        except AttributeError:
            pass

os.makedirs(SALIDA, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SALIDA, 'escena.blend'))
if HOJA:
    for t in HOJA:
        f = int(float(t) * FPS); sc.frame_set(f)
        sc.render.filepath = os.path.join(SALIDA, f'hoja_{f:05d}.jpg')
        bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(SALIDA, 'f_')
    if os.environ.get('TROZO'):   # "2/20": solo la segunda de veinte partes
        i, n = map(int, os.environ['TROZO'].split('/'))
        sc.frame_start, sc.frame_end = TOTAL * (i - 1) // n, TOTAL * i // n - 1
    bpy.ops.render.render(animation=True)
