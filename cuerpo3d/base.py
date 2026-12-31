# Piezas comunes: mallas por numpy, materiales de piel, pasta y uña, dedos, camara y luces. 1 unidad = 1 cm.
import bpy, math, numpy as np
from mathutils import Vector
from scipy.ndimage import gaussian_filter, map_coordinates
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
lerp = lambda a, b, t: a + (b - a) * t
D = bpy.data

def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def malla(nombre, V, F, mat=None, attrs={}, suave=True):
    """Crea la malla, o si ya existe con los mismos vertices solo los mueve."""
    V = np.asarray(V, np.float32).reshape(-1, 3)
    me = D.meshes.get(nombre); ob = D.objects.get(nombre)
    if me and (not ob or len(me.vertices) != len(V)):
        if ob: D.objects.remove(ob)
        D.meshes.remove(me); me = None
    if not me:
        me = D.meshes.new(nombre); F = np.asarray(F, np.int32); n = F.shape[1]
        me.vertices.add(len(V)); me.loops.add(F.size); me.polygons.add(len(F))
        me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, F.size, n, dtype=np.int32))
        ob = D.objects.new(nombre, me); bpy.context.scene.collection.objects.link(ob)
        if mat: me.materials.append(mat)
        me.vertices.foreach_set('co', V.ravel()); me.update(calc_edges=True)
        me.polygons.foreach_set('use_smooth', np.full(len(F), suave))
    me.vertices.foreach_set('co', V.ravel())
    for k, a in attrs.items():
        a = np.asarray(a, np.float32); tipo = 'FLOAT_VECTOR' if a.ndim == 2 else 'FLOAT'
        at = me.attributes.get(k) or me.attributes.new(k, tipo, 'POINT'); at.data.foreach_set('vector' if a.ndim == 2 else 'value', a.ravel())
    me.update(); return D.objects[nombre]

def rejilla(nu, nv, cerrada=False):
    i = np.arange(nu * nv).reshape(nu, nv)
    if cerrada: i = np.concatenate([i, i[:, :1]], 1)
    return np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)

# ---------- materiales ----------
class Nodos:
    def __init__(s, nombre):
        s.m = D.materials.new(nombre); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.sal = s.n('ShaderNodeOutputMaterial')
    def n(s, tipo, ins={}, **props):
        x = s.t.nodes.new(tipo)
        for k, v in props.items(): setattr(x, k, v)
        for k, v in ins.items(): s.pon(x.inputs[k], v)
        return x
    def pon(s, inp, v):
        if hasattr(v, 'links') or hasattr(v, 'is_linked'): s.t.links.new(v, inp)
        elif hasattr(v, 'outputs'): s.t.links.new(v.outputs[0], inp)
        else: inp.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and inp.type == 'RGBA' else v
    def attr(s, k): return s.n('ShaderNodeAttribute', attribute_name=k)
    def mat(s, op, a, b=0., c=0.): x = s.n('ShaderNodeMath', operation=op); s.pon(x.inputs[0], a); s.pon(x.inputs[1], b); s.pon(x.inputs[2], c); return x.outputs[0]
    def rango(s, v, a, b, c=0., d=1.): return s.n('ShaderNodeMapRange', {'Value': v, 'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d}, interpolation_type='SMOOTHSTEP').outputs[0]
    def mezcla(s, f, a, b, modo='MIX'):
        x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=modo); s.pon(x.inputs[0], f); s.pon(x.inputs[6], a); s.pon(x.inputs[7], b); return x.outputs[2]
    def ruido(s, co, esc, det=4., rug=.55, w=None): return s.n('ShaderNodeTexNoise', {'Vector': co, 'Scale': esc, 'Detail': det, 'Roughness': rug}).outputs[0]
    def voro(s, co, esc, f='F1', sal='Distance', al=1.): return s.n('ShaderNodeTexVoronoi', {'Vector': co, 'Scale': esc, 'Randomness': al}, feature=f).outputs[sal]
    def tuerce(s, co, esc, cu):     # desplaza las coordenadas con ruido para que nada salga recto
        r = s.n('ShaderNodeTexNoise', {'Vector': co, 'Scale': esc, 'Detail': 3.}); a = s.n('ShaderNodeVectorMath', {0: r.outputs[1], 1: (.5, .5, .5)}, operation='SUBTRACT')
        b = s.n('ShaderNodeVectorMath', {0: a.outputs[0]}, operation='SCALE'); b.inputs['Scale'].default_value = cu
        return s.n('ShaderNodeVectorMath', {0: co, 1: b.outputs[0]}, operation='ADD').outputs[0]
    def relieve(s, h, fuerza, dist, normal=None):
        x = s.n('ShaderNodeBump', {'Height': h, 'Strength': fuerza, 'Distance': dist}); 
        if normal: s.pon(x.inputs['Normal'], normal)
        return x.outputs[0]
    def fin(s, **k):
        ins = {a.replace('_', ' '): v for a, v in k.items()}; p = s.n('ShaderNodeBsdfPrincipled', ins, subsurface_method='RANDOM_WALK'); s.pon(s.sal.inputs[0], p); s.p = p; return s.m

def foto(f, ancho, alto, px, color, bw=False, centro=(0, 0)):
    """Pinta un material de ruido en una imagen, una sola vez: luego cada fotograma solo la lee."""
    import os
    if os.path.exists(f): return
    os.makedirs(os.path.dirname(f), exist_ok=True); limpia(); s = Nodos('h'); p = s.n('ShaderNodeNewGeometry').outputs[0]; s.pon(s.sal.inputs[0], s.n('ShaderNodeEmission', {'Color': color(s, p)})); a, b = ancho / 2, alto / 2; cx, cy = centro
    malla('plano', [[cx - a, cy - b, 0], [cx + a, cy - b, 0], [cx + a, cy + b, 0], [cx - a, cy + b, 0]], [[0, 1, 2, 3]], s.m); ajustes(px, round(px * alto / ancho), 1); sc = bpy.context.scene
    sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.view_settings.view_transform = 'Raw'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0; o = camara((cx, cy, 5), (cx, cy, 0)); o.rotation_euler = (0, 0, 0); o.data.type = 'ORTHO'; o.data.ortho_scale = max(ancho, alto)
    e = sc.render.image_settings; e.file_format = 'OPEN_EXR'; e.color_mode = 'BW' if bw else 'RGB'; e.color_depth = '16'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); limpia()

def hornea(tex):
    def comun(s, p): q = s.tuerce(p, 3., .10); return q, s.rango(s.voro(q, 7., 'DISTANCE_TO_EDGE'), 0., .09), s.ruido(p, 60., 3.), s.rango(s.voro(p, 3.4), .0, .11)
    def relieve(s, p):
        q, s1, gr, poro = comun(s, p); s2 = s.rango(s.voro(q, 17., 'DISTANCE_TO_EDGE'), 0., .16); h = s.mat('ADD', s.mat('MULTIPLY', s1, .5), s.mat('ADD', s.mat('MULTIPLY', s2, .32), s.mat('MULTIPLY', gr, .22))); return s.mat('MULTIPLY', s.mat('ADD', h, s.mat('MULTIPLY', poro, .55)), .6)
    def color(s, p):
        q, s1, gr, poro = comun(s, p); c = s.mezcla(s.rango(s.ruido(p, 1.3, 5.), .3, .7), (.60, .315, .205), (.74, .455, .32)); c = s.mezcla(s.mat('MULTIPLY', s.rango(s.ruido(p, 9., 4.), .35, .75), .45), c, (.50, .20, .135))
        c = s.mezcla(s.mat('MULTIPLY', s.mat('SUBTRACT', 1., poro), .45), c, (.33, .13, .08)); return s.mezcla(s.mat('MULTIPLY', s.mat('SUBTRACT', 1., s1), .22), c, (.45, .19, .12))
    foto(f'{tex}/piel_relieve.exr', 11, 11, 6144, relieve, True); foto(f'{tex}/piel_color.exr', 11, 11, 3072, color)
    # corte: dermis con fibras y grasa en lobulillos (x, profundidad)
    def capas(s, p):
        y = s.n('ShaderNodeSeparateXYZ', {0: p}).outputs[1]; lim = s.mat('ADD', y, s.mat('MULTIPLY', s.mat('SUBTRACT', s.ruido(s.n('ShaderNodeMapping', {'Vector': p, 'Scale': (1., .15, 1.)}).outputs[0], 1.5, 3.), .5), 1.1)); grasa = s.rango(lim, -2.02, -2.14)
        q = s.tuerce(p, 1.2, .5); fib = s.ruido(s.n('ShaderNodeMapping', {'Vector': q, 'Scale': (.8, 5.5, 1.), 'Rotation': (0, 0, .12)}).outputs[0], 3.2, 6., .62); g = s.tuerce(p, 2., .14); d1 = s.voro(g, 2.2, 'DISTANCE_TO_EDGE'); d2 = s.voro(g, 4.6); return y, grasa, fib, d1, d2
    def c_rel(s, p):
        y, grasa, fib, d1, d2 = capas(s, p); lob = s.mat('ADD', s.mat('MULTIPLY', s.rango(d1, 0., .14), .45), s.mat('MULTIPLY', s.mat('SQRT', s.mat('MAXIMUM', s.mat('SUBTRACT', 1., s.mat('MULTIPLY', s.mat('MULTIPLY', d2, d2), 1.9)), 0.)), .75)); return s.n('ShaderNodeMix', {0: grasa, 2: s.mat('MULTIPLY', fib, .6), 3: lob}).outputs[0]
    def c_col(s, p):
        y, grasa, fib, d1, d2 = capas(s, p); de = s.mezcla(s.rango(fib, .30, .70), (.62, .17, .13), (.90, .50, .40)); de = s.mezcla(s.mat('MULTIPLY', s.rango(y, -.55, -.05), .55), de, (.88, .42, .34)); de = s.mezcla(s.mat('MULTIPLY', s.rango(s.ruido(p, 2.3, 4.), .52, .75), .5), de, (.55, .08, .07))
        gr = s.mezcla(s.rango(s.ruido(p, 5., 4.), .3, .7), (.90, .55, .14), (.97, .74, .30)); gr = s.mezcla(s.mat('MULTIPLY', s.rango(d2, .45, .75), .8), gr, (.85, .36, .10)); gr = s.mezcla(s.rango(d1, .05, .0), gr, (.78, .24, .15)); return s.mezcla(grasa, de, gr)
    foto(f'{tex}/corte_relieve.exr', 10, 5, 4096, c_rel, True, (0, -2.4)); foto(f'{tex}/corte_color.exr', 10, 5, 3072, c_col, False, (0, -2.4))

def m_piel(tex, nombre='piel', dedo=False, lado=11.):
    """Piel de cerca. Usa 'p0' (posicion sin deformar, en cm) y las manchas 'rojo', 'negro' y 'palido'."""
    s = Nodos(nombre); p = s.n('ShaderNodeMapping', {'Vector': s.attr('p0').outputs[1], 'Location': (.5, .5, 0.), 'Scale': ((2.2 if dedo else 1.) / lado,) * 2 + (0.,)}); im = []
    for k, esp in (('relieve', 'Non-Color'), ('color', 'Linear Rec.709')):
        i = D.images.load(f'{tex}/piel_{k}.exr', check_existing=True); i.colorspace_settings.name = esp; assert i.size[0] and len(i.pixels), 'textura sin leer'; im.append(s.n('ShaderNodeTexImage', {'Vector': p}, image=i, extension='REPEAT').outputs[0])
    h, c = im
    if dedo:      # yema con huella dactilar
        w = s.n('ShaderNodeTexWave', {'Vector': s.attr('huella').outputs[1], 'Scale': 6.2, 'Distortion': 1.2, 'Detail': 1., 'Detail Scale': .6}, wave_type='RINGS', rings_direction='Z'); h = s.n('ShaderNodeMix', {0: s.attr('yema').outputs[2], 2: h, 3: s.mat('MULTIPLY', w.outputs[1], .8)}).outputs[0]
    c = s.mezcla(s.attr('rojo').outputs[2], c, (.62, .10, .07)); c = s.mezcla(s.attr('palido').outputs[2], c, (.86, .66, .50)); c = s.mezcla(s.attr('negro').outputs[2], c, (.018, .010, .007))
    return s.fin(Base_Color=c, Roughness=s.mat('ADD', .30, s.mat('MULTIPLY', h, .24)), Subsurface_Weight=.9 if not dedo else .8, Subsurface_Radius=(.16, .055, .03), Subsurface_Scale=1., Specular_IOR_Level=.55, Coat_Weight=.12, Coat_Roughness=.22, Normal=s.relieve(h, .26 if dedo else .62, .025))

def m_pasta():
    """Queratina: crema, espesa, con grumos."""
    s = Nodos('pasta'); p = s.attr('p0').outputs[1]; a = s.ruido(p, 14., 5., .68); b = s.voro(s.tuerce(p, 8., .08), 24.)
    c = s.mezcla(s.rango(a, .32, .70), (.88, .60, .34), (.99, .83, .60)); c = s.mezcla(s.mat('MULTIPLY', s.rango(b, .35, .62), .35), c, (.72, .46, .19))
    return s.fin(Base_Color=c, Roughness=.46, Subsurface_Weight=.55, Subsurface_Radius=(.05, .035, .018), Subsurface_Scale=1., Coat_Weight=.18, Coat_Roughness=.25, Normal=s.relieve(s.mat('ADD', a, s.mat('MULTIPLY', b, .6)), .8, .03))

def m_corte(tex):
    """Tejido cortado: se lee por la posicion que tenia antes de deformarse. 'rojo' = inflamacion."""
    s = Nodos('corte'); m = s.n('ShaderNodeMapping', {'Vector': s.attr('p0').outputs[1], 'Location': (.5, .98, 0.), 'Scale': (.1, .2, 0.)}); im = []
    for k, esp in (('relieve', 'Non-Color'), ('color', 'Linear Rec.709')):
        i = D.images.load(f'{tex}/corte_{k}.exr', check_existing=True); i.colorspace_settings.name = esp; assert i.size[0] and len(i.pixels), 'textura sin leer'; im.append(s.n('ShaderNodeTexImage', {'Vector': m}, image=i, extension='EXTEND').outputs[0])
    r = s.attr('rojo').outputs[2]; c = s.mezcla(s.mat('MULTIPLY', r, .8), im[1], (.72, .035, .02)); x = s.fin(Base_Color=c, Roughness=.30, Subsurface_Weight=.5, Subsurface_Radius=(.12, .04, .025), Subsurface_Scale=1., Coat_Weight=.35, Coat_Roughness=.16, Normal=s.relieve(im[0], .85, .05))
    s.pon(s.p.inputs['Emission Color'], (1., .06, .03)); s.pon(s.p.inputs['Emission Strength'], s.mat('MULTIPLY', r, .13)); return x

def m_pared():
    """Epidermis: la piel de arriba y la pared del saco son la misma tira. 'h' va de 0 (cara de fuera) a 1 (dentro del tejido); 'luz' la enciende."""
    s = Nodos('pared'); p = s.attr('p0').outputs[1]; h = s.attr('h').outputs[2]; n = s.ruido(p, 7., 4.); ce = s.voro(p, 16., 'DISTANCE_TO_EDGE'); hh = s.mat('ADD', h, s.mat('MULTIPLY', s.mat('SUBTRACT', n, .5), .35))
    c = s.mezcla(s.rango(hh, .12, .38), (.96, .74, .50), (.95, .44, .33)); c = s.mezcla(s.rango(hh, .55, .95), c, (.60, .10, .17)); c = s.mezcla(s.mat('MULTIPLY', s.rango(ce, .05, .0), .30), c, (.62, .14, .12))
    x = s.fin(Base_Color=c, Roughness=.32, Subsurface_Weight=.6, Subsurface_Radius=(.07, .03, .02), Subsurface_Scale=1., Coat_Weight=.4, Coat_Roughness=.15, Normal=s.relieve(s.mat('ADD', s.rango(ce, 0., .10), n), .5, .02)); s.pon(s.p.inputs['Emission Color'], (1., .55, .30)); s.pon(s.p.inputs['Emission Strength'], s.mat('MULTIPLY', s.attr('luz').outputs[2], .9)); return x

def m_saco():
    """Cara interior del saco: humeda, rosada, con escamas."""
    s = Nodos('saco'); p = s.attr('p0').outputs[1]; e = s.voro(s.tuerce(p, 3., .1), 7., 'DISTANCE_TO_EDGE'); n = s.ruido(p, 5., 5.); c = s.mezcla(s.rango(n, .3, .7), (.90, .56, .44), (.96, .78, .62)); c = s.mezcla(s.mat('MULTIPLY', s.rango(e, .08, 0.), .4), c, (.70, .28, .22))
    x = s.fin(Base_Color=c, Roughness=.30, Subsurface_Weight=.7, Subsurface_Radius=(.12, .05, .03), Subsurface_Scale=1., Coat_Weight=.4, Coat_Roughness=.15, Normal=s.relieve(s.mat('ADD', s.rango(e, 0., .12), n), .6, .03)); s.pon(s.p.inputs['Emission Color'], (1., .45, .25)); s.pon(s.p.inputs['Emission Strength'], s.mat('MULTIPLY', s.attr('luz').outputs[2], .5)); return x

def m_capas():
    """Relleno del saco cortado: queratina en capas, como una cebolla. 'r' = distancia al centro, 'p0' pegado al material."""
    s = Nodos('capas'); p = s.attr('p0').outputs[1]; r = s.attr('r').outputs[2]; n = s.ruido(p, 3.2, 5., .6); q = s.mat('ADD', r, s.mat('MULTIPLY', s.mat('SUBTRACT', n, .5), .16)); f = s.mat('FRACT', s.mat('MULTIPLY', q, 13.)); f2 = s.mat('FRACT', s.mat('ADD', s.mat('MULTIPLY', q, 31.), n)); gr = s.ruido(p, 22., 4., .65)
    h = s.mat('ADD', s.mat('MULTIPLY', s.mat('POWER', f, 1.6), .75), s.mat('ADD', s.mat('MULTIPLY', f2, .25), s.mat('MULTIPLY', gr, .35))); c = s.mezcla(s.rango(f, .0, .55), (.66, .35, .15), (.99, .79, .55)); c = s.mezcla(s.mat('MULTIPLY', s.rango(gr, .35, .7), .45), c, (.99, .89, .72))
    return s.fin(Base_Color=c, Roughness=.42, Subsurface_Weight=.5, Subsurface_Radius=(.05, .035, .02), Subsurface_Scale=1., Coat_Weight=.2, Coat_Roughness=.22, Normal=s.relieve(h, .9, .045))

def m_liso(nombre, color, rug=.35, sss=.4, coat=.3):
    s = Nodos(nombre); return s.fin(Base_Color=color, Roughness=rug, Subsurface_Weight=sss, Subsurface_Radius=(.08, .03, .02), Subsurface_Scale=1., Coat_Weight=coat, Coat_Roughness=.15)

def m_una():
    s = Nodos('una'); u = s.attr('nx').outputs[2]; p = s.attr('p0').outputs[1]; st = s.n('ShaderNodeMapping', {'Vector': p, 'Scale': (.5, 14., 1.)}); r = s.ruido(st, 3., 2.)
    c = s.mezcla(s.rango(u, .045, .085), (.95, .84, .72), (.88, .44, .34)); c = s.mezcla(s.mat('MULTIPLY', s.rango(u, .80, .92), .45), c, (.95, .70, .60))
    return s.fin(Base_Color=c, Roughness=.33, Subsurface_Weight=.5, Subsurface_Radius=(.10, .03, .02), Subsurface_Scale=1., Coat_Weight=.15, Coat_Roughness=.15, Normal=s.relieve(r, .10, .01))

# ---------- dedo ----------
def dedo(L=4.6, nu=240, nv=240):
    """Falange con la punta en x=0, yema hacia -z y uña hacia +z. Devuelve piel (V, F, attrs) y uña (V, F, attrs)."""
    t = np.linspace(0, 1, nu); x = L * t ** 1.7; a = np.linspace(-np.pi / 2, 1.5 * np.pi, nv, endpoint=False); X, A = np.meshgrid(x, a, indexing='ij')
    pun = lambda X: np.sqrt(np.clip(1 - (1 - np.clip(X / .95, 0, 1)) ** 2.3, 0, 1)); alto = lambda X: .50 + .13 * ss(.6, 2.6, X)
    r = pun(X); jt = np.exp(-((X - 2.75) / .42) ** 2); w = (.72 + .06 * ss(1.8, 3., X) + .035 * jt) * r; ht = (alto(X) + .03 * jt) * r ** .8; hb = (.58 + .10 * np.exp(-((X - 1.05) / .62) ** 2) - .05 * jt) * r
    c, sn = np.cos(A), np.sin(A); e = lambda v, n: np.sign(v) * np.abs(v) ** n; Y = w * e(c, .92); Z = np.where(sn > 0, ht * e(sn, .95), hb * e(sn, .95))
    x0, x1, uw = .17, 1.16, .47; an = lambda X: uw * (1 - .10 * ss(.7, x1, X) - .06 * ss(.4, .1, X)); med = lambda X: x1 - .10 * (np.clip(Y / uw, -1, 1)) ** 2
    dx = np.maximum(x0 - .25 - X, X - med(X)); dy = np.abs(Y) - an(X); d = np.where((dx > 0) & (dy > 0), np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)), np.maximum(dx, dy)); arr = sn > .05     # lecho hundido y pliegues
    Z += arr * (-.05 * ss(.03, -.05, d) * ss(.1, .3, X) + .045 * np.exp(-((d - .065) / .055) ** 2) * ss(.25, .6, X))
    for k in (-.17, -.06, .05, .16): Z += arr * -.016 * np.exp(-((X - 2.75 - k - .05 * np.sin(5 * Y + 9 * k)) / .024) ** 2) * ss(.75, .3, np.abs(Y))
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); yema = ss(-.1, -.45, sn) * ss(2.3, 1.7, X); z0 = 0 * X.ravel()
    piel = (V, rejilla(nu, nv, True), dict(p0=np.stack([X, .66 * (A + np.pi / 2), 0 * X], -1).reshape(-1, 3), yema=yema.ravel(), huella=np.stack([(X - 1.05) * .8, Y, 0 * X], -1).reshape(-1, 3), rojo=(.26 * ss(1.0, .1, X)).ravel(), negro=z0, palido=(.55 * np.exp(-(((X - .75) / .5) ** 2 + (Y / .5) ** 2)) * (sn < -.2)).ravel()))
    n1, n2 = 90, 70; U, W = np.meshgrid(np.linspace(0, 1, n1), np.linspace(-1, 1, n2), indexing='ij'); NX = lerp(x0, x1 + .03, U) + (.09 * W ** 2 + .16 * W ** 6) * ss(.45, 0, U) - .10 * W ** 2 * ss(.55, 1, U); NY = W * (an(NX) + .015)
    Xe = np.maximum(NX, .55); perf = np.sqrt(np.clip(1 - (np.abs(NY) / (.72 * pun(Xe))) ** 2, .01, 1)); f0 = np.clip(.55 - NX, 0, 1)
    NZ = alto(Xe) * pun(Xe) ** .8 * perf ** .95 - .10 * f0 - .30 * f0 ** 2 - .012 - .03 * ss(.93, 1, U)
    N = np.stack([NX, NY, NZ], -1); lo = N - [0, 0, .022]; NV = np.concatenate([N.reshape(-1, 3), lo.reshape(-1, 3)]); f = rejilla(n1, n2); k = n1 * n2; i = np.arange(k).reshape(n1, n2)
    borde = np.concatenate([i[0, :], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]]); b2 = np.roll(borde, -1); f2 = np.concatenate([f, f[:, ::-1] + k, np.stack([borde, b2, b2 + k, borde + k], -1)])
    return piel, (NV, f2, dict(p0=NV, nx=np.tile(U.ravel(), 2)))

def mueve(V, M): return np.asarray(V) @ np.array(M.to_3x3()).T + np.array(M.translation)

# ---------- escena ----------
def luz(nombre, pos, a, energia, tam, color=(1, 1, 1), tam2=None):
    l = D.lights.new(nombre, 'AREA'); l.energy = energia; l.size = tam; l.color = color
    if tam2: l.shape = 'RECTANGLE'; l.size_y = tam2
    o = D.objects.new(nombre, l); bpy.context.scene.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(a) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); return o

def camara(pos, a, mm=85, foco=None, f=4., gira=0.):
    sc = bpy.context.scene; o = D.objects.get('cam')
    if not o: o = D.objects.new('cam', D.cameras.new('cam')); sc.collection.objects.link(o); sc.camera = o; o.data.clip_start = .01
    o.location = pos; q = (Vector(a) - Vector(pos)).to_track_quat('-Z', 'Y'); o.rotation_euler = q.to_euler(); o.rotation_euler.rotate_axis('Z', gira); o.data.lens = mm
    o.data.dof.use_dof = f is not None
    if f: o.data.dof.focus_distance = (Vector(foco or a) - Vector(pos)).length; o.data.dof.aperture_fstop = f
    return o

def mundo(color, fuerza):
    w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*color, 1); b.inputs[1].default_value = fuerza

def ajustes(w, h, m):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = m; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 4; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sc.render.fps = 24; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .55
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95; sc.render.use_persistent_data = True
