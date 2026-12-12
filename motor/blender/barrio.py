"""Estilo "barrio" del canal de ingenieria (decision del dueno 12/12): la maqueta encima de un trozo de terreno cortado como una
tarta (cesped, tierra, grava con piedras, roca), con casas de barrio, arboles, valla y mucho cielo; camara que se desliza de una
frase a la siguiente sin cortes, y la pieza que nombra la voz se pinta de color mientras se habla de ella.

Lo usa pintar.py cuando el episodio lleva "blender": {"mecanismo": "...", "estilo": "barrio"} (opcion "cielo": "dia" o
"atardecer"). Solo pone decorado, luz y camara: la maqueta, sus acciones y sus piezas no cambian.
"""
import bpy, math, random
from mathutils import Vector
from comun import V, lerp, suave, mat, ruido, caja, cil, esfera, enlazar, luz, biselar, FPS

CIELOS = {
    #            horizonte            cenit               sol (color, fuerza, altura)
    'dia': ((0.3, 0.58, 1.0), (0.02, 0.17, 0.85), ((1.0, 0.93, 0.82), 4.5, 0.75)),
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


def _quitar_suelo_propio(centro, tam):
    """Las maquetas que traen su propio suelo enorme (planos de cesped hasta el horizonte) lo pierden: el suelo es el bloque."""
    arriba = None
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.hide_render:
            continue
        d = o.dimensions
        if max(d.x, d.y) > 6 * tam and d.z < 0.08 * max(d.x, d.y):
            o.hide_render = o.hide_viewport = True
            z = max((o.matrix_world @ Vector(c)).z for c in o.bound_box)
            arriba = z if arriba is None else max(arriba, z)
    return arriba          # altura de ese suelo: ahi va el cesped del bloque (los cimientos quedan dentro de la tierra)


def _quitar_estudio():
    for n in ('fondo', 'clave', 'contra', 'relleno'):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)


def _cielo(horizonte, cenit, alt, giro):
    """Cielo fisico (el mismo sol que la luz) con un toque del color del canal en el horizonte; si esta version de Blender no
    tiene cielo fisico, degradado de siempre."""
    w = bpy.data.worlds.new('cielo')
    bpy.context.scene.world = w
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    for n in list(N):
        N.remove(n)
    bg, out = N.new('ShaderNodeBackground'), N.new('ShaderNodeOutputWorld')
    L.new(bg.outputs['Background'], out.inputs['Surface'])
    try:
        sky = N.new('ShaderNodeTexSky')
        for t in ('MULTIPLE_SCATTERING', 'NISHITA', 'SINGLE_SCATTERING'):
            try:
                sky.sky_type = t
                break
            except TypeError:
                continue
        sky.sun_elevation, sky.sun_rotation = alt, giro
        if hasattr(sky, 'sun_disc'):
            sky.sun_disc = False               # el disco lo da la luz del sol; asi no quema el cielo
        for k, v in (('air_density', 1.0), ('dust_density', 1.6), ('altitude', 200.0)):
            if hasattr(sky, k):
                setattr(sky, k, v)
        mez = N.new('ShaderNodeMix')
        mez.data_type = 'RGBA'
        mez.inputs['Factor'].default_value = 0.12
        L.new(sky.outputs['Color'], mez.inputs['A'])
        mez.inputs['B'].default_value = (*horizonte, 1)
        bg.inputs['Strength'].default_value = 0.13
        # lo que ve la camara: degradado suave de bruma a azul (el cielo fisico por debajo del horizonte sale casi negro);
        # la luz que llega a la escena sigue siendo la del cielo fisico
        tc, sep, cr = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.0, (*horizonte, 1)
        cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.35, (*cenit, 1)
        L.new(tc.outputs['Generated'], sep.inputs['Vector'])
        L.new(sep.outputs['Z'], cr.inputs['Fac'])
        L.new(mez.outputs['Result'], bg.inputs['Color'])
        bg2, ms, lp = N.new('ShaderNodeBackground'), N.new('ShaderNodeMixShader'), N.new('ShaderNodeLightPath')
        L.new(cr.outputs['Color'], bg2.inputs['Color'])
        bg2.inputs['Strength'].default_value = 1.0
        L.new(lp.outputs['Is Camera Ray'], ms.inputs['Fac'])
        L.new(bg.outputs['Background'], ms.inputs[1])
        L.new(bg2.outputs['Background'], ms.inputs[2])
        L.new(ms.outputs['Shader'], out.inputs['Surface'])
    except Exception:
        tc, sep, cr = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.0, (*horizonte, 1)
        cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.3, (*cenit, 1)
        L.new(tc.outputs['Generated'], sep.inputs['Vector'])
        L.new(sep.outputs['Z'], cr.inputs['Fac'])
        L.new(cr.outputs['Color'], bg.inputs['Color'])


def natural(nombre, c1, c2, escala=20.0, bultos=0.3, rug=0.85, c3=None, piedras=0.0):
    """Material con aspecto natural: manchas grandes y pequenas de color, rugosidad que varia, relieve y, si se pide,
    piedrecitas (voronoi) de otro color (grava, tierra)."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    gr = N.new('ShaderNodeTexNoise')
    gr.inputs['Scale'].default_value = escala * 0.08
    gr.inputs['Detail'].default_value = 4
    fi = N.new('ShaderNodeTexNoise')
    fi.inputs['Scale'].default_value = escala
    fi.inputs['Detail'].default_value = 10
    fi.inputs['Roughness'].default_value = 0.6
    for n in (gr, fi):
        L.new(tc.outputs['Object'], n.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.4, (*c1, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.62, (*c2, 1)
    mz = N.new('ShaderNodeMath')
    mz.operation = 'MULTIPLY_ADD'
    L.new(gr.outputs['Fac'], mz.inputs[0])
    mz.inputs[1].default_value = 0.6
    L.new(fi.outputs['Fac'], mz.inputs[2])
    mz2 = N.new('ShaderNodeMath')
    mz2.operation = 'MULTIPLY'
    L.new(mz.outputs['Value'], mz2.inputs[0])
    mz2.inputs[1].default_value = 0.65
    L.new(mz2.outputs['Value'], cr.inputs['Fac'])
    color = cr.outputs['Color']
    altura = fi.outputs['Fac']
    if piedras:
        vo = N.new('ShaderNodeTexVoronoi')
        vo.inputs['Scale'].default_value = escala * 1.5
        L.new(tc.outputs['Object'], vo.inputs['Vector'])
        um = N.new('ShaderNodeMath')
        um.operation = 'LESS_THAN'
        L.new(vo.outputs['Distance'], um.inputs[0])
        um.inputs[1].default_value = piedras
        mx = N.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        L.new(um.outputs['Value'], mx.inputs['Factor'])
        L.new(color, mx.inputs['A'])
        L.new(vo.outputs['Color'], mx.inputs['B']) if c3 is None else None
        if c3 is not None:
            mx.inputs['B'].default_value = (*c3, 1)
        color = mx.outputs['Result']
        sm = N.new('ShaderNodeMath')
        sm.operation = 'ADD'
        L.new(altura, sm.inputs[0])
        L.new(um.outputs['Value'], sm.inputs[1])
        altura = sm.outputs['Value']
    L.new(color, b.inputs['Base Color'])
    rr = N.new('ShaderNodeMapRange')
    L.new(fi.outputs['Fac'], rr.inputs['Value'])
    rr.inputs['To Min'].default_value, rr.inputs['To Max'].default_value = rug - 0.12, min(1.0, rug + 0.1)
    L.new(rr.outputs['Result'], b.inputs['Roughness'])
    if bultos:
        bu = N.new('ShaderNodeBump')
        bu.inputs['Strength'].default_value = bultos
        bu.inputs['Distance'].default_value = 0.05
        L.new(altura, bu.inputs['Height'])
        L.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m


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
    """Pone el terreno cortado, el decorado de su sitio y el cielo alrededor de la maqueta ya construida (centro y tam de la maqueta)."""
    suelo = _quitar_suelo_propio(centro, tam)
    lo, hi = _caja_maqueta(centro, tam)
    r_maq = tam
    sitio = opc.get('sitio') or SITIO_DE.get(opc.get('mecanismo', ''), 'taller')
    dentro = sitio in ('casa', 'escritorio', 'taller')
    _quitar_estudio()
    horizonte, cenit, (csol, fsol, alt) = CIELOS.get(opc.get('cielo', 'dia'), CIELOS['dia'])
    vs = bpy.context.scene.view_settings                # colores vivos y naturales (el "medio alto" de estudio deslava el exterior)
    for look in ('AgX - Punchy', 'AgX - High Contrast'):
        try:
            vs.look = look
            break
        except TypeError:
            continue
    vs.exposure = 0.0
    giro = math.radians(-35)
    _cielo(horizonte, cenit, alt, giro + math.pi)
    sol = luz('sol', 'SUN', (0, 0, 10), fsol, csol)
    sol.rotation_euler = (math.pi / 2 - alt, 0, giro)
    sol.data.angle = math.radians(1.5)                 # sombras naturales: nitidas cerca, suaves lejos

    tam = max(hi.x - lo.x, hi.y - lo.y, 1.6 * r_maq)
    m = tam * (0.6 if dentro else 0.18)
    x0, x1, y0, y1 = lo.x - m, hi.x + m, lo.y - m * 0.6, hi.y + tam * 0.9      # detras queda sitio para el decorado
    if sitio == 'mar':
        z = centro[2] + 0.6 * r_maq                  # el submarino va bajo el agua
    else:
        z = suelo if suelo is not None else lo.z
    capas = CAPAS.get(sitio, CAPAS['campo'])
    arriba = z
    for k, (parte, c1, c2, esc, bultos, alfa) in enumerate(capas):
        abajo = arriba - 1.3 * r_maq * parte
        mt = natural(f'capa{k}', c1, c2, esc * 0.5, bultos, 0.88, piedras=0.12 if esc >= 80 else 0.0,
                     c3=(0.6, 0.58, 0.55) if esc >= 80 else None)
        if alfa < 1:
            mt = mat(f'capa{k}', c1, 0, 0.05, alfa=alfa)
        cp = caja(f'capa_{k}', x0, x1, y0, y1, abajo, arriba, mt)
        if k == 0:
            biselar(cp, 0.02 * r_maq, 2)               # canto redondeado arriba, como un corte de verdad
        arriba = abajo
    D = dict(x0=x0, x1=x1, y0=y0, y1=y1, z=z, yd=hi.y + tam * 0.12, yf=hi.y + tam * 0.45, a=tam * 0.5 if dentro else max(tam * 0.22, 0.6),
             tam=tam, rnd=random.Random(7))
    FONDOS.get(sitio, _f_campo)(D)
    if sitio not in ('casa', 'escritorio', 'taller'):
        _nubes(D)


# ---------------------------------------------------------------- sitios: cada maqueta en un lugar donde tenga sentido
# (dueno 12/12: "no vas a poner en medio de un barrio una esclusa del canal de Panama"). Opcion "sitio" para cambiarlo.
SITIO_DE = {
    'esclusa': 'canal',
    'molino_agua': 'rio', 'tornillo_arquimedes': 'rio', 'puente_levadizo': 'rio', 'puente_colgante': 'rio',
    'presa': 'montana', 'tuneladora': 'montana',
    'amortiguador_masa': 'ciudad', 'ascensor': 'ciudad', 'escalera_mecanica': 'ciudad', 'junta_dilatacion': 'ciudad',
    'grua': 'obra', 'excavadora': 'obra', 'polipasto': 'obra',
    'deposito_agua': 'barrio', 'paraguas': 'barrio', 'cadena_bici': 'barrio',
    'aerogenerador': 'campo', 'panel_solar': 'campo',
    'reactor_nuclear': 'industrial', 'transformador': 'industrial', 'maquina_vapor': 'industrial', 'brazo_robot': 'industrial',
    'submarino': 'mar',
    'turbina_avion': 'aeropuerto', 'helicoptero': 'aeropuerto', 'dron': 'aeropuerto', 'motor_cohete': 'aeropuerto',
    'microondas': 'casa', 'lavadora': 'casa', 'tostadora': 'casa', 'cafetera': 'casa', 'grifo': 'casa', 'cisterna': 'casa',
    'nevera': 'casa', 'secador': 'casa', 'aspiradora': 'casa', 'olla_presion': 'casa', 'extintor': 'casa', 'bascula': 'casa',
    'altavoz': 'casa', 'sacacorchos': 'casa', 'mechero': 'casa', 'piano_tecla': 'casa', 'reloj_mecanico': 'casa',
    'boligrafo': 'escritorio', 'grapadora': 'escritorio', 'teclado': 'escritorio', 'disco_duro': 'escritorio',
    'camara_foto': 'escritorio', 'candado': 'escritorio',
    # el resto (motor de coche, caja de cambios, frenos, turbo, bomba, impresora 3D...): 'taller'
}

# capas del corte, de arriba abajo: (parte del alto, color 1, color 2, escala del ruido, relieve, opacidad)
_CESPED = (0.035, (0.16, 0.42, 0.1), (0.3, 0.55, 0.14), 30, 0.2, 1)
_TIERRA = (0.28, (0.2, 0.11, 0.05), (0.3, 0.17, 0.08), 40, 0.3, 1)
_GRAVA = (0.32, (0.55, 0.42, 0.24), (0.78, 0.6, 0.3), 90, 0.6, 1)
_ROCA = (0.365, (0.3, 0.28, 0.32), (0.42, 0.4, 0.44), 12, 0.4, 1)
CAPAS = {
    'campo': [_CESPED, _TIERRA, _GRAVA, _ROCA], 'barrio': [_CESPED, _TIERRA, _GRAVA, _ROCA],
    'canal': [_CESPED, _TIERRA, _GRAVA, _ROCA], 'rio': [_CESPED, _TIERRA, _GRAVA, _ROCA],
    'montana': [(0.05, (0.42, 0.4, 0.38), (0.55, 0.53, 0.5), 20, 0.5, 1), _GRAVA, _ROCA, _ROCA],
    'obra': [(0.06, (0.45, 0.3, 0.16), (0.58, 0.4, 0.22), 25, 0.5, 1), _TIERRA, _GRAVA, _ROCA],
    'ciudad': [(0.03, (0.12, 0.12, 0.13), (0.2, 0.2, 0.21), 60, 0.1, 1), (0.12, (0.55, 0.55, 0.53), (0.65, 0.65, 0.62), 30, 0.2, 1),
               _TIERRA, _GRAVA, _ROCA],
    'industrial': [(0.04, (0.45, 0.45, 0.44), (0.55, 0.55, 0.53), 30, 0.2, 1), _TIERRA, _GRAVA, _ROCA],
    'aeropuerto': [(0.03, (0.1, 0.1, 0.11), (0.18, 0.18, 0.19), 60, 0.1, 1), (0.12, (0.55, 0.55, 0.53), (0.65, 0.65, 0.62), 30, 0.2, 1),
                   _GRAVA, _ROCA],
    'mar': [(0.55, (0.05, 0.3, 0.55), (0.1, 0.45, 0.75), 1, 0, 0.22), (0.15, (0.85, 0.75, 0.5), (0.95, 0.85, 0.6), 60, 0.4, 1), _ROCA],
    'casa': [(0.04, (0.62, 0.45, 0.28), (0.7, 0.52, 0.33), 8, 0.1, 1), (0.25, (0.55, 0.55, 0.53), (0.62, 0.62, 0.6), 30, 0.2, 1),
             (0.3, (0.75, 0.72, 0.66), (0.8, 0.77, 0.7), 20, 0.1, 1)],
    'escritorio': [(0.05, (0.5, 0.33, 0.18), (0.6, 0.4, 0.22), 6, 0.1, 1), (0.6, (0.42, 0.28, 0.15), (0.5, 0.34, 0.18), 5, 0.1, 1)],
    'taller': [(0.04, (0.48, 0.48, 0.47), (0.58, 0.58, 0.56), 30, 0.25, 1), (0.3, (0.55, 0.55, 0.53), (0.62, 0.62, 0.6), 25, 0.2, 1), _GRAVA],
}


def _nubes(D):
    mnube, rnd, t = mat('nube', (1, 1, 1), 0, 0.9, (1, 1, 1), 0.3), D['rnd'], D['tam']
    for i in range(4):
        c = V(rnd.uniform(D['x0'] - t, D['x1'] + t), D['y1'] + t * rnd.uniform(2.5, 4), D['z'] + t * rnd.uniform(1.4, 2.4))
        for j in range(4):
            esfera(f'nube{i}_{j}', t * rnd.uniform(0.16, 0.26), c + V(j * t * 0.2, 0, rnd.uniform(-0.05, 0.08) * t), mnube, seg=16)


def _arboles(D, n, pino=False, oscuro=False, y=None):
    rnd, a = D['rnd'], D['a']
    mtronco = mat('tronco', (0.3, 0.2, 0.12), 0, 0.8)
    mhoja = natural('hoja' + ('o' if oscuro else ''), (0.04, 0.2, 0.05) if oscuro else (0.09, 0.3, 0.07),
                    (0.1, 0.33, 0.08) if oscuro else (0.22, 0.45, 0.12), 6, 0.6, 0.75)
    mtronco = natural('tronco', (0.22, 0.14, 0.08), (0.32, 0.22, 0.13), 30, 0.5, 0.9)
    for i in range(n):
        x = rnd.uniform(D['x0'] + a * 0.3, D['x1'] - a * 0.3)
        yy = y if y is not None else rnd.uniform(D['yf'] + a * 0.2, D['y1'] - a * 0.3)
        s = a * rnd.uniform(1.0, 1.5)
        if pino:
            cil(f'tronco_p{i}', s * 0.05, s * 0.3, (x, yy, D['z'] + s * 0.15), m=mtronco, v=10)
            bpy.ops.mesh.primitive_cone_add(radius1=s * 0.28, depth=s * 0.9, location=(x, yy, D['z'] + s * 0.7), vertices=10)
            bpy.context.object.data.materials.append(mhoja)
        else:
            _arbol(i, x, yy, D['z'], s, mtronco, mhoja, rnd)


def _montes(D, n, color=(0.2, 0.45, 0.15), alto=0.6, nieve=False):
    rnd, t = D['rnd'], D['tam']
    m = natural('monte%d' % int(alto * 10), color, tuple(min(1, c * 1.35) for c in color), 3, 0.4, 0.9)
    mn = mat('nieve', (0.95, 0.96, 1), 0, 0.6)
    for i in range(n):
        x = lerp(D['x0'] - t * 0.6, D['x1'] + t * 0.6, (i + rnd.uniform(-0.2, 0.2)) / max(1, n - 1))
        y = D['y1'] + t * rnd.uniform(1.2, 2.2)
        h, r = t * alto * rnd.uniform(0.7, 1.2), t * rnd.uniform(0.45, 0.7)
        if not nieve:                                   # colina redondeada y algo irregular
            bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=4, location=(x, y, D['z'] - t * 0.05))
            o = bpy.context.object
            o.scale = (1, 0.75, h / r * 0.42)
            tx = bpy.data.textures.new('colina%d' % i, 'CLOUDS')
            tx.noise_scale = 0.6
            md = o.modifiers.new('relieve', 'DISPLACE')
            md.texture, md.strength = tx, r * 0.12
            for pl in o.data.polygons:
                pl.use_smooth = True
            o.data.materials.append(m)
        else:
            bpy.ops.mesh.primitive_cone_add(radius1=r, depth=h, location=(x, y, D['z'] + h / 2 - t * 0.05), vertices=7)
            bpy.context.object.data.materials.append(m)
            bpy.ops.mesh.primitive_cone_add(radius1=r * 0.3, depth=h * 0.3, location=(x, y, D['z'] + h * 0.85 - t * 0.05), vertices=7)
            bpy.context.object.data.materials.append(mn)


def _edificio(i, x, y, z, w, h, color, mv):
    caja(f'edif{i}', x - w / 2, x + w / 2, y - w / 2, y + w / 2, z, z + h, natural(f'edif{i}', color, tuple(c * 0.9 for c in color), 25, 0.15, 0.75))
    filas, cols = max(2, int(h / (w * 0.35))), 3
    for f in range(filas):
        for c in range(cols):
            cx = x - w / 2 + w * (c + 0.5) / cols
            cz = z + h * (f + 0.6) / (filas + 0.3)
            caja(f'edifv{i}_{f}_{c}', cx - w * 0.1, cx + w * 0.1, y - w / 2 - 0.01 * w, y - w / 2, cz - w * 0.07, cz + w * 0.07, mv)


def _nave(i, x, y, z, w, color):
    """Nave o almacen con tejado a dos aguas bajo."""
    caja(f'nave{i}', x - w / 2, x + w / 2, y - w * 0.4, y + w * 0.4, z, z + w * 0.45, mat(f'nave{i}', color, 0.3, 0.5))
    _tejado(f'navet{i}', x - w / 2, x + w / 2, y - w * 0.42, y + w * 0.42, z + w * 0.45, w * 0.12, mat('chapa', (0.5, 0.52, 0.55), 0.6, 0.4))


def _f_campo(D):
    rnd, a = D['rnd'], D['a']
    msurco = mat('surco', (0.75, 0.62, 0.25), 0, 0.8)
    for k in range(6):
        y = D['yf'] + a * 0.2 + k * a * 0.18
        if y < D['y1'] - a * 0.1:
            caja(f'surco{k}', D['x0'] + a * 0.2, D['x1'] - a * 0.2, y, y + a * 0.07, D['z'], D['z'] + a * 0.03, msurco)
    _nave(0, D['x1'] - a, D['y1'] - a * 0.6, D['z'], a * 1.2, (0.6, 0.12, 0.08))
    _montes(D, 4)
    _arboles(D, 3)


def _f_barrio(D):
    rnd, a = D['rnd'], D['a']
    mv, mpuerta = mat('ventana', (0.08, 0.16, 0.35), 0, 0.15), mat('puerta_casa', (0.32, 0.18, 0.1), 0, 0.6)
    n = max(2, min(5, int((D['x1'] - D['x0']) / (a * 1.5))))
    for i in range(n):
        x = lerp(D['x0'] + a * 0.8, D['x1'] - a * 0.8, i / max(1, n - 1))
        cp, ct = CASAS[i % len(CASAS)]
        _casa(i, x, D['yf'] + rnd.uniform(-0.1, 0.1) * a, D['z'], a, natural(f'pared{i}', cp, tuple(c * 0.92 for c in cp), 30, 0.15, 0.8),
              natural(f'teja{i}', ct, tuple(c * 0.8 for c in ct), 40, 0.4, 0.7), mv, mpuerta)
    _arboles(D, n + 2)
    mvalla = mat('valla', (0.55, 0.36, 0.2), 0, 0.7)
    k, x = 0, D['x0'] + a * 0.1
    while x < D['x1'] - a * 0.1:
        caja(f'valla{k}', x, x + a * 0.05, D['yd'], D['yd'] + a * 0.04, D['z'], D['z'] + a * 0.32, mvalla)
        x += a * 0.14
        k += 1


def _f_canal(D):
    """Canal entre colinas de selva: orillas verdes, edificio de control y montes."""
    a = D['a']
    _nave(0, D['x0'] + a * 1.2, D['yf'], D['z'], a * 1.3, (0.85, 0.85, 0.8))
    caja('torre_control', D['x0'] + a * 2.2, D['x0'] + a * 2.6, D['yf'] - a * 0.2, D['yf'] + a * 0.2, D['z'], D['z'] + a * 1.2,
         mat('torre_c', (0.85, 0.85, 0.8), 0, 0.6))
    _montes(D, 6, (0.12, 0.38, 0.1), 0.7)
    _arboles(D, 10, oscuro=True)


def _f_rio(D):
    a = D['a']
    agua = mat('rio', (0.15, 0.45, 0.85), 0, 0.1, (0.1, 0.4, 0.9), 0.15, alfa=0.85)
    caja('rio_fondo', D['x0'], D['x1'], D['yd'] + a * 0.1, D['yd'] + a * 0.9, D['z'] - a * 0.08, D['z'] + 0.005 * a, agua)
    _montes(D, 5, (0.18, 0.42, 0.13), 0.6)
    _arboles(D, 6, pino=True, y=None)


def _f_montana(D):
    _montes(D, 5, (0.4, 0.38, 0.36), 1.3, nieve=True)
    _arboles(D, 8, pino=True)


def _f_ciudad(D):
    rnd, a = D['rnd'], D['a']
    mv = mat('ventana_e', (0.12, 0.25, 0.45), 0.2, 0.1)
    cols = [(0.7, 0.72, 0.75), (0.55, 0.6, 0.68), (0.8, 0.76, 0.68), (0.45, 0.5, 0.55)]
    n = max(3, min(7, int((D['x1'] - D['x0']) / (a * 1.1))))
    for i in range(n):
        x = lerp(D['x0'] + a * 0.6, D['x1'] - a * 0.6, i / max(1, n - 1))
        _edificio(i, x, D['yf'] + rnd.uniform(0, 0.6) * a, D['z'], a * rnd.uniform(0.8, 1.1), a * rnd.uniform(1.8, 4.0), cols[i % 4], mv)
    mf = mat('farola', (0.2, 0.2, 0.22), 0.6, 0.4)
    for k in range(3):
        x = lerp(D['x0'] + a, D['x1'] - a, k / 2)
        cil(f'farola{k}', a * 0.025, a * 0.8, (x, D['yd'], D['z'] + a * 0.4), m=mf, v=10)


def _f_obra(D):
    rnd, a = D['rnd'], D['a']
    mval = mat('valla_obra', (0.95, 0.45, 0.05), 0, 0.5)
    k, x = 0, D['x0'] + a * 0.1
    while x < D['x1'] - a * 0.4:
        caja(f'vobra{k}', x, x + a * 0.35, D['yd'], D['yd'] + a * 0.03, D['z'], D['z'] + a * 0.25, mval)
        x += a * 0.45
        k += 1
    mh = mat('hormigon_o', (0.62, 0.62, 0.6), 0, 0.8)
    x = D['x1'] - a * 1.4                                        # edificio a medio hacer: pilares y forjados
    for p in range(3):
        caja(f'forjado{p}', x - a * 0.7, x + a * 0.7, D['yf'], D['yf'] + a, D['z'] + p * a * 0.5, D['z'] + p * a * 0.5 + a * 0.05, mh)
        for cx in (-0.65, 0.65):
            for cy in (0.05, 0.95):
                caja(f'pilar{p}{cx}{cy}', x + cx * a - a * 0.04, x + cx * a + a * 0.04, D['yf'] + cy * a - a * 0.04,
                     D['yf'] + cy * a + a * 0.04, D['z'] + p * a * 0.5, D['z'] + (p + 1) * a * 0.5, mh)
    mt = mat('montonte', (0.45, 0.3, 0.16), 0, 0.9)
    bpy.ops.mesh.primitive_cone_add(radius1=a * 0.6, depth=a * 0.45, location=(D['x0'] + a, D['yf'] + a * 0.3, D['z'] + a * 0.22))
    bpy.context.object.data.materials.append(mt)
    _f_ciudad_lejos(D)


def _f_ciudad_lejos(D):
    rnd, a = D['rnd'], D['a']
    mv = mat('ventana_l', (0.12, 0.25, 0.45), 0.2, 0.1)
    for i in range(5):
        x = lerp(D['x0'] - a, D['x1'] + a, i / 4)
        _edificio(100 + i, x, D['y1'] + D['tam'] * 0.8, D['z'], a * 1.1, a * rnd.uniform(2, 4), (0.65, 0.68, 0.72), mv)


def _f_industrial(D):
    a = D['a']
    _nave(0, D['x0'] + a * 1.0, D['yf'], D['z'], a * 1.6, (0.6, 0.65, 0.7))
    _nave(1, D['x1'] - a * 1.0, D['yf'] + a * 0.4, D['z'], a * 1.4, (0.7, 0.68, 0.62))
    mch = mat('chimenea', (0.6, 0.3, 0.25), 0, 0.7)
    cil('chimenea', a * 0.12, a * 2.2, (D['x0'] + a * 2.2, D['yf'] + a * 0.5, D['z'] + a * 1.1), m=mch, v=16)
    _montes(D, 4, (0.25, 0.42, 0.18), 0.5)


def _f_aeropuerto(D):
    a = D['a']
    mb = mat('pintura_pista', (0.95, 0.95, 0.9), 0, 0.5)
    k, x = 0, D['x0'] + a * 0.2
    while x < D['x1'] - a * 0.4:
        caja(f'pista{k}', x, x + a * 0.3, D['yd'] - a * 0.03, D['yd'] + a * 0.03, D['z'], D['z'] + a * 0.005, mb)
        x += a * 0.55
        k += 1
    _nave(0, D['x0'] + a * 1.3, D['yf'] + a * 0.3, D['z'], a * 1.8, (0.75, 0.77, 0.8))
    mt = mat('torre_aer', (0.85, 0.85, 0.82), 0, 0.6)
    cil('torre_aer', a * 0.15, a * 1.6, (D['x1'] - a, D['yf'], D['z'] + a * 0.8), m=mt, v=16)
    cil('torre_aer_cab', a * 0.3, a * 0.3, (D['x1'] - a, D['yf'], D['z'] + a * 1.75), m=mat('cristal_t', (0.2, 0.4, 0.6), 0.3, 0.1), v=12)
    _montes(D, 4, (0.25, 0.45, 0.18), 0.4)


def _f_mar(D):
    a = D['a']
    mpez = mat('pez', (1, 0.55, 0.1), 0, 0.5)
    for i in range(5):
        r = D['rnd']
        esfera(f'pez{i}', a * 0.06, (r.uniform(D['x0'], D['x1']), r.uniform(D['y0'], D['yf']), D['z'] - D['tam'] * r.uniform(0.05, 0.3)), mpez, seg=12)
        bpy.context.object.scale = (1.8, 0.6, 1)
    mal = ruido('alga', (0.1, 0.4, 0.15), (0.2, 0.55, 0.2), 5)
    for i in range(6):
        r = D['rnd']
        cil(f'alga{i}', a * 0.03, a * 0.6, (r.uniform(D['x0'], D['x1']), r.uniform(D['yd'], D['y1']), D['z'] - D['tam'] * 0.55 + a * 0.3), m=mal, v=8)


def _f_casa(D):
    """Cocina o salon en corte: pared con ventana y armarios detras de la encimera."""
    a = D['a']
    mp = mat('pared_casa', (0.93, 0.9, 0.82), 0, 0.8)
    caja('pared', D['x0'], D['x1'], D['yd'] + a * 0.4, D['yd'] + a * 0.5, D['z'], D['z'] + a * 2.2, mp)
    mc = mat('cielo_v', (0.45, 0.68, 1.0), 0, 0.3, (0.45, 0.68, 1.0), 0.6)
    xv = (D['x0'] + D['x1']) / 2
    caja('ventana_casa', xv - a * 0.6, xv + a * 0.6, D['yd'] + a * 0.39, D['yd'] + a * 0.4, D['z'] + a * 0.8, D['z'] + a * 1.7, mc)
    mm = mat('mueble', (0.35, 0.5, 0.45), 0, 0.5)
    for s in (-1, 1):
        x = xv + s * a * 1.6
        caja(f'armario{s}', x - a * 0.5, x + a * 0.5, D['yd'] + a * 0.15, D['yd'] + a * 0.4, D['z'] + a * 1.2, D['z'] + a * 1.8, mm)
    mpl = ruido('planta', (0.12, 0.4, 0.12), (0.2, 0.55, 0.18), 6)
    esfera('maceta_planta', a * 0.18, (D['x1'] - a * 0.4, D['yd'] + a * 0.2, D['z'] + a * 0.35), mpl, seg=16)
    cil('maceta', a * 0.12, a * 0.2, (D['x1'] - a * 0.4, D['yd'] + a * 0.2, D['z'] + a * 0.1), m=mat('barro', (0.7, 0.35, 0.2), 0, 0.7), v=16)


def _f_escritorio(D):
    a = D['a']
    mp = mat('pared_desp', (0.82, 0.86, 0.9), 0, 0.8)
    caja('pared', D['x0'], D['x1'], D['yd'] + a * 0.4, D['yd'] + a * 0.5, D['z'], D['z'] + a * 2.2, mp)
    caja('pantalla', D['x0'] + a * 0.4, D['x0'] + a * 1.6, D['yd'] + a * 0.1, D['yd'] + a * 0.15, D['z'] + a * 0.3, D['z'] + a * 1.0,
         mat('pantalla_d', (0.05, 0.05, 0.06), 0.3, 0.2, (0.2, 0.45, 0.9), 0.4))
    mlib = [mat(f'libro{i}', c, 0, 0.6) for i, c in enumerate(((0.7, 0.15, 0.1), (0.1, 0.3, 0.6), (0.85, 0.65, 0.1)))]
    for i in range(6):
        x = D['x1'] - a * 1.2 + i * a * 0.13
        caja(f'libro{i}', x, x + a * 0.11, D['yd'] + a * 0.1, D['yd'] + a * 0.38, D['z'], D['z'] + a * (0.45 + 0.05 * (i % 3)), mlib[i % 3])
    _f_casa_planta(D)


def _f_casa_planta(D):
    a = D['a']
    mpl = ruido('planta', (0.12, 0.4, 0.12), (0.2, 0.55, 0.18), 6)
    esfera('maceta_planta', a * 0.15, (D['x1'] - a * 0.3, D['yd'] - a * 0.1, D['z'] + a * 0.3), mpl, seg=16)
    cil('maceta', a * 0.1, a * 0.18, (D['x1'] - a * 0.3, D['yd'] - a * 0.1, D['z'] + a * 0.09), m=mat('barro', (0.7, 0.35, 0.2), 0, 0.7), v=16)


def _f_taller(D):
    """Taller: pared con panel de herramientas, estanteria y bidones."""
    a = D['a']
    caja('pared', D['x0'], D['x1'], D['yd'] + a * 0.4, D['yd'] + a * 0.5, D['z'], D['z'] + a * 2.2, mat('pared_t', (0.78, 0.76, 0.7), 0, 0.85))
    xv = (D['x0'] + D['x1']) / 2
    caja('panel_herr', xv - a * 0.9, xv + a * 0.9, D['yd'] + a * 0.37, D['yd'] + a * 0.4, D['z'] + a * 0.7, D['z'] + a * 1.6,
         mat('panel_h', (0.55, 0.42, 0.28), 0, 0.7))
    mh = mat('herramienta', (0.75, 0.1, 0.08), 0.3, 0.4)
    for i in range(5):
        x = xv - a * 0.7 + i * a * 0.35
        caja(f'herr{i}', x - a * 0.03, x + a * 0.03, D['yd'] + a * 0.33, D['yd'] + a * 0.37, D['z'] + a * 0.85, D['z'] + a * 1.35, mh)
    mb = mat('bidon', (0.1, 0.3, 0.6), 0.4, 0.4)
    for i in range(2):
        cil(f'bidon{i}', a * 0.18, a * 0.5, (D['x1'] - a * (0.35 + 0.4 * i), D['yd'] + a * 0.15, D['z'] + a * 0.25), m=mb, v=20)


FONDOS = {'campo': _f_campo, 'barrio': _f_barrio, 'canal': _f_canal, 'rio': _f_rio, 'montana': _f_montana,
          'ciudad': _f_ciudad, 'obra': _f_obra, 'industrial': _f_industrial, 'aeropuerto': _f_aeropuerto, 'mar': _f_mar,
          'casa': _f_casa, 'escritorio': _f_escritorio, 'taller': _f_taller}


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
