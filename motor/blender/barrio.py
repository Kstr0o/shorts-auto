"""Estilo "barrio" del canal de ingenieria (decision del dueno 12/12): la maqueta encima de un trozo de terreno cortado como una
tarta (cesped, tierra, grava con piedras, roca), con casas de barrio, arboles, valla y mucho cielo; camara que se desliza de una
frase a la siguiente sin cortes, y la pieza que nombra la voz se pinta de color mientras se habla de ella.

Lo usa pintar.py cuando el episodio lleva "blender": {"mecanismo": "...", "estilo": "barrio"} (opcion "cielo": "dia" o
"atardecer"). Solo pone decorado, luz y camara: la maqueta, sus acciones y sus piezas no cambian.
"""
import bpy, math, random
from mathutils import Vector
from comun import V, lerp, suave, mat, ruido, caja, cil, esfera, enlazar, luz, FPS

CIELOS = {
    #            horizonte            cenit               sol (color, fuerza, altura)
    'dia': ((0.4, 0.66, 1.0), (0.02, 0.16, 0.78), ((1.0, 0.95, 0.85), 4.0, 0.9)),
    'atardecer': ((1.0, 0.62, 0.35), (0.42, 0.36, 0.55), ((1.0, 0.62, 0.32), 3.2, 0.35)),
}
CASAS = [((0.62, 0.72, 0.85), (0.75, 0.25, 0.1)), ((0.93, 0.92, 0.88), (0.18, 0.18, 0.2)),
         ((0.95, 0.85, 0.66), (0.55, 0.16, 0.08)), ((0.7, 0.8, 0.7), (0.3, 0.22, 0.18))]


def _caja_maqueta(centro=(0, 0, 0), tam=2.0):
    """Caja que ocupa la maqueta (sin el cortador ni el fondo), recortada a 2,5 tamanos de su centro."""
    lo, hi = V(1e9, 1e9, 1e9), V(-1e9, -1e9, -1e9)
    for o in bpy.data.objects:
        if o.type not in ('MESH', 'CURVE') or o.hide_render or o.name in ('fondo', 'cortador'):
            continue
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if (sum(pts, Vector()) / 8 - V(*centro)).length > 3 * tam:     # particulas aparcadas fuera de la vista
            continue
        for w in pts:
            lo = V(*(min(a, b) for a, b in zip(lo, w)))
            hi = V(*(max(a, b) for a, b in zip(hi, w)))
    c, r = V(*centro), 2.5 * tam
    return V(*(max(a, b - r) for a, b in zip(lo, c))), V(*(min(a, b + r) for a, b in zip(hi, c)))


def _quitar_estudio():
    for n in ('fondo', 'clave', 'contra', 'relleno'):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)


def _cielo(horizonte, cenit):
    w = bpy.data.worlds.new('cielo')
    bpy.context.scene.world = w
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    for n in list(N):
        N.remove(n)
    tc, sep, cr = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeValToRGB')
    bg, out = N.new('ShaderNodeBackground'), N.new('ShaderNodeOutputWorld')
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.0, (*horizonte, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.3, (*cenit, 1)
    L.new(tc.outputs['Generated'], sep.inputs['Vector'])
    L.new(sep.outputs['Z'], cr.inputs['Fac'])
    L.new(cr.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.0
    L.new(bg.outputs['Background'], out.inputs['Surface'])


def _tejado(nombre, x0, x1, y0, y1, z0, alto, m):
    me = bpy.data.meshes.new(nombre)
    xm = (x0 + x1) / 2
    vs = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (xm, y0, z0 + alto), (xm, y1, z0 + alto)]
    fs = [(0, 1, 4), (3, 5, 2), (0, 4, 5, 3), (1, 2, 5, 4), (0, 3, 2, 1)]
    me.from_pydata(vs, [], fs)
    o = enlazar(bpy.data.objects.new(nombre, me))
    o.data.materials.append(m)
    return o


def _casa(i, x, y, z, a, mp, mt, mv, mpuerta):
    """Casa de barrio de ancho a mirando a -y: cuerpo, tejado a dos aguas, ventanas y puerta."""
    h, p = a * 0.62, a * 0.7
    caja(f'casa{i}', x - a / 2, x + a / 2, y - p / 2, y + p / 2, z, z + h, mp)
    _tejado(f'tejado{i}', x - a / 2 - a * 0.06, x + a / 2 + a * 0.06, y - p / 2 - a * 0.06, y + p / 2 + a * 0.06, z + h, a * 0.38, mt)
    f = y - p / 2 - 0.004 * a
    for k, (cx, cz) in enumerate(((-0.3, 0.68), (0.3, 0.68), (-0.3, 0.3), (0.3, 0.3))):
        caja(f'ventana{i}_{k}', x + cx * a - a * 0.09, x + cx * a + a * 0.09, f - 0.01 * a, f, z + cz * h - a * 0.1, z + cz * h + a * 0.1, mv)
    caja(f'puerta{i}', x - a * 0.07, x + a * 0.07, f - 0.01 * a, f, z, z + h * 0.42, mpuerta)


def _arbol(i, x, y, z, a, mtronco, mhoja, rnd):
    cil(f'tronco{i}', a * 0.06, a * 0.5, (x, y, z + a * 0.25), m=mtronco, v=12)
    for k in range(3):
        esfera(f'copa{i}_{k}', a * rnd.uniform(0.22, 0.3), (x + rnd.uniform(-0.12, 0.12) * a, y + rnd.uniform(-0.12, 0.12) * a,
                                                          z + a * (0.55 + 0.17 * k)), mhoja, seg=16)


def montar(opc, centro=(0, 0, 0), tam=2.0):
    """Pone el terreno cortado, el barrio y el cielo alrededor de la maqueta ya construida (centro y tam de la maqueta)."""
    lo, hi = _caja_maqueta(centro, tam)
    r_maq = tam
    _quitar_estudio()
    horizonte, cenit, (csol, fsol, alt) = CIELOS.get(opc.get('cielo', 'dia'), CIELOS['dia'])
    _cielo(horizonte, cenit)
    sol = luz('sol', 'SUN', (0, 0, 10), fsol, csol)
    sol.rotation_euler = (math.pi / 2 - alt, 0, math.radians(-35))
    sol.data.angle = math.radians(3)

    tam = max(hi.x - lo.x, hi.y - lo.y, 0.5)
    m = tam * 0.18
    x0, x1, y0, y1 = lo.x - m, hi.x + m, lo.y - m, hi.y + tam * 0.9      # detras hay sitio para las casas
    z = lo.z
    prof = 1.3 * r_maq
    capas = [
        ('cesped', 0.035, ruido('cesped', (0.16, 0.42, 0.1), (0.3, 0.55, 0.14), 30, rug=0.9, bultos=0.2)),
        ('tierra', 0.28, ruido('tierra', (0.2, 0.11, 0.05), (0.3, 0.17, 0.08), 40, rug=0.95, bultos=0.3)),
        ('grava', 0.32, ruido('grava', (0.55, 0.42, 0.24), (0.78, 0.6, 0.3), 90, rug=0.9, bultos=0.6)),
        ('roca', 0.365, ruido('roca', (0.3, 0.28, 0.32), (0.42, 0.4, 0.44), 12, rug=0.85, bultos=0.4)),
    ]
    arriba = z
    for nombre, parte, mt in capas:
        abajo = arriba - prof * parte
        caja(f'capa_{nombre}', x0, x1, y0, y1, abajo, arriba, mt)
        arriba = abajo

    # barrio detras de la maqueta y a los lados del fondo
    rnd = random.Random(7)
    a = max(tam * 0.22, 0.6)
    mv, mpuerta = mat('ventana', (0.08, 0.16, 0.35), 0, 0.15), mat('puerta_casa', (0.32, 0.18, 0.1), 0, 0.6)
    yc = hi.y + tam * 0.45
    n = max(2, min(5, int((x1 - x0) / (a * 1.5))))
    for i in range(n):
        x = lerp(x0 + a * 0.8, x1 - a * 0.8, i / max(1, n - 1))
        cp, ct = CASAS[i % len(CASAS)]
        _casa(i, x, yc + rnd.uniform(-0.1, 0.1) * a, z, a, mat(f'pared{i}', cp, 0, 0.7), mat(f'teja{i}', ct, 0, 0.6), mv, mpuerta)
    mtronco, mhoja = mat('tronco', (0.3, 0.2, 0.12), 0, 0.8), ruido('hoja', (0.12, 0.38, 0.1), (0.25, 0.52, 0.15), 8, rug=0.8)
    for i in range(n + 2):
        x = rnd.uniform(x0 + a * 0.3, x1 - a * 0.3)
        _arbol(i, x, rnd.uniform(yc + a * 0.6, y1 - a * 0.3), z, a * rnd.uniform(1.1, 1.5), mtronco, mhoja, rnd)
    mvalla = mat('valla', (0.55, 0.36, 0.2), 0, 0.7)
    yv = hi.y + tam * 0.12
    k, x = 0, x0 + a * 0.1
    while x < x1 - a * 0.1:
        caja(f'valla{k}', x, x + a * 0.05, yv, yv + a * 0.04, z, z + a * 0.32, mvalla)
        x += a * 0.14
        k += 1
    caja('valla_barra', x0 + a * 0.1, x1 - a * 0.1, yv - a * 0.01, yv, z + a * 0.2, z + a * 0.25, mvalla)
    # unas nubes al fondo
    mnube = mat('nube', (1, 1, 1), 0, 0.9, (1, 1, 1), 0.3)
    for i in range(4):
        c = V(rnd.uniform(x0 - tam, x1 + tam), y1 + tam * rnd.uniform(2.5, 4), z + tam * rnd.uniform(1.4, 2.4))
        for j in range(4):
            esfera(f'nube{i}_{j}', tam * rnd.uniform(0.16, 0.26), c + V(j * tam * 0.2, 0, rnd.uniform(-0.05, 0.08) * tam), mnube, seg=16)


def encuadre(pose, tam, aleja=1.45, baja=0.3, sube=0.9):
    """Plano mas abierto y algo mas alto que el de estudio: se ve el bloque de tierra con sus capas debajo y cielo arriba."""
    cam, mira, lente = pose
    mira = V(*mira) - V(0, 0, baja * tam)
    return mira + (V(*cam) - mira) * aleja + V(0, 0, sube * tam), mira, lente


def continua(poses, cortes, seg=0.9):
    """Desliza la camara de una frase a la siguiente: en vez de saltar al plano nuevo, sale del ultimo plano de la frase
    anterior y llega al nuevo en `seg` segundos. poses = [(camara, mira, lente)] por fotograma; cortes = fotogramas de inicio."""
    n = max(1, int(seg * FPS))
    out = list(poses)
    for c in cortes:
        if c <= 0 or c >= len(poses):
            continue
        cam0, mira0, lens0 = poses[c - 1]
        for f in range(c, min(c + n, len(poses))):
            w = suave((f - c) / n)
            cam1, mira1, lens1 = poses[f]
            out[f] = (lerp(V(*cam0), V(*cam1), w), lerp(V(*mira0), V(*mira1), w), lerp(lens0, lens1, w))
    return out


def resaltar(ep, escenas):
    """La pieza de la llamada se pinta de naranja brillante mientras dura su frase (copia exacta encima que se enciende y se apaga)."""
    color = mat('resalte', (1.0, 0.3, 0.02), 0, 0.4, (1.0, 0.28, 0.0), 1.2)
    fin = int(escenas[-1]['fin'] * FPS)
    for k, e in enumerate(ep['escenas']):
        for c in e.get('capas', []):
            o = bpy.data.objects.get(c.get('pieza', '')) if c.get('t') == 'llamada' else None
            if not o or o.type not in ('MESH', 'CURVE'):
                continue
            r = bpy.data.objects.get(o.name + '_resalte')
            if r is None:
                r = o.copy()
                r.name = o.name + '_resalte'
                ad = r.animation_data
                if ad and ad.action:                      # su propia accion: el mismo movimiento, su propio encendido
                    slot = getattr(ad, 'action_slot', None)
                    ad.action = ad.action.copy()
                    if slot is not None and getattr(ad, 'action_slot', None) is None and ad.action.slots:
                        ad.action_slot = ad.action.slots[0]
                for col in o.users_collection:
                    col.objects.link(r)
                for s in r.material_slots:
                    s.link = 'OBJECT'
                    s.material = color
                r.hide_render = True
                r.keyframe_insert('hide_render', frame=0)
                r.keyframe_insert('hide_render', frame=fin)
                o.hide_render = False
                o.keyframe_insert('hide_render', frame=0)
            ini, fi = int(escenas[k]['ini'] * FPS), int(escenas[k]['fin'] * FPS)
            for f, vis in ((ini, True), (fi, False)):
                r.hide_render = not vis
                r.keyframe_insert('hide_render', frame=f)
                o.hide_render = vis
                o.keyframe_insert('hide_render', frame=f)
