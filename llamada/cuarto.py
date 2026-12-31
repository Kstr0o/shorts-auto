# El cuarto de la nina, de noche: cama, mesilla con lampara, ventana, armario de lamas y puerta.
import bpy, random, bmesh
from reparto import *; from base import luz, mira
esc = lambda: bpy.context.scene
def obj(n, me, m=None, loc=(0,0,0), rot=(0,0,0), liso=True, sub=0, bis=0):
    o = bpy.data.objects.new(n, me); esc().collection.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    if m: me.materials.append(m)
    if bis: b = o.modifiers.new('b', 'BEVEL'); b.width = bis; b.segments = 3; b.limit_method = 'ANGLE'
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    if liso: [setattr(p, 'use_smooth', True) for p in me.polygons]
    return o
def malla(f): bm = bmesh.new(); f(bm); me = bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free(); return me
def caja(n, c, d, m, bis=.008, rot=(0,0,0)): return obj(n, malla(lambda b: bmesh.ops.create_cube(b, size=1, matrix=Matrix.Diagonal((*d, 1)))), m, c, rot, False, 0, bis)
def bola(n, c, r, m, e=(1,1,1), rot=(0,0,0), seg=24): return obj(n, malla(lambda b: bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=seg//2, radius=r, matrix=Matrix.Diagonal((*e, 1)))), m, c, rot)
def cil(n, c, r, h, m, r2=None, rot=(0,0,0), bis=.003, seg=32): return obj(n, malla(lambda b: bmesh.ops.create_cone(b, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)), m, c, rot, True, 0, bis)
def rejilla(n, x0, x1, y0, y1, nx, ny, f, m, sub=1):
    V = [(x0 + (x1-x0)*i/nx, y0 + (y1-y0)*j/ny) for j in range(ny+1) for i in range(nx+1)]; me = bpy.data.meshes.new(n)
    me.from_pydata([(x, y, f(x, y)) for x, y in V], [], [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]); u = me.uv_layers.new(name='UVMap')
    for l in me.loops: x, y = V[l.vertex_index]; u.data[l.index].uv = (x, y)
    return obj(n, me, m, sub=sub)
def ruido(x, y, s=1.): from mathutils import noise; return noise.noise(Vector((x*s, y*s, 3.1)))
def telefono(m=None):       # inalambrico antiguo: sin pantalla, para que nadie vea a quien llama
    b = bpy.data.objects.new('telefono', None); esc().collection.objects.link(b); c = mat('tel', (.82, .80, .74), .35); k = mat('tel_b', (.1, .1, .12), .4)
    P = [caja('t1', (0,0,0), (.05, .03, .19), c, .012), cil('t2', (0,-.012,.07), .02, .02, c, rot=(90,0,0)), cil('t3', (0,-.012,-.07), .02, .02, c, rot=(90,0,0)), cil('ant', (.018,.004,.125), .005, .07, k)]
    P += [caja('b', ((i-1)*.013, -.0165, .028-.014*j), (.009, .005, .009), k, .002) for i in range(3) for j in range(4)] + [bola('led', (0, -.017, .043), .004, mat('led', (.1,.1,.1), emi=((.2, 1, .35), 6)))]
    [setattr(p, 'use_smooth', True) for p in P[0].data.polygons]; [setattr(m, 'harden_normals', True) for m in P[0].modifiers if m.type == 'BEVEL']
    for o in P: o.parent = b
    return b
def oso(loc, rot=0, k=1.):
    b = bpy.data.objects.new('oso', None); esc().collection.objects.link(b); p = mat('peluche', (.42, .22, .10), .95); q = mat('hocico', (.72, .50, .30), .95); n = mat('ojo_oso', (.01,.01,.01), .15)
    for o in [bola('o', (0,0,.13), .115, p, (1,.85,1.1)), bola('o', (0,-.02,.31), .1, p), bola('o', (-.08,-.01,.39), .035, p, (1,.6,1)), bola('o', (.08,-.01,.39), .035, p, (1,.6,1)), bola('o', (0,-.105,.29), .042, q, (1.1,.8,.8)), bola('o', (0,-.14,.302), .014, n), bola('o', (-.038,-.105,.335), .012, n), bola('o', (.038,-.105,.335), .012, n),
              bola('o', (-.12,-.05,.17), .045, p, (.8,.9,1.6), (20,35,0)), bola('o', (.12,-.05,.17), .045, p, (.8,.9,1.6), (20,-35,0)), bola('o', (-.075,-.13,.05), .05, p, (.9,1.5,.9)), bola('o', (.075,-.13,.05), .05, p, (.9,1.5,.9))]: o.parent = b
    b.location = loc; b.rotation_euler.z = math.radians(rot); b.scale = (k,)*3; return b
CAMA = .56
def lobo(c):       # la sombra del ladron en la pared, que parece la de un lobo
    P = [(-.50,-.62),(-.46,-.20),(-.40,.02),(-.74,-.02),(-.80,.06),(-.72,.13),(-.44,.24),(-.33,.34),(-.30,.62),(-.14,.42),(.02,.42),(.16,.66),(.22,.34),(.32,.14),(.44,-.10),(.52,-.62)]
    m = bpy.data.materials.new('sombra'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.004, .006, .014, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Alpha'].default_value = .80
    me = bpy.data.meshes.new('lobo'); me.from_pydata([(x, 0, z) for x, z in P], [], [list(range(len(P)))]); o = obj('lobo', me, m, c, liso=False); o.hide_render = True; o.scale = (.82, 1, .82); return o
def cuchillo():
    b = bpy.data.objects.new('cuchillo', None); esc().collection.objects.link(b); k = mat('acero', (.86, .90, .95), .36, met=1, emi=((.55, .72, 1.), .05)); me = bpy.data.meshes.new('hoja')
    me.from_pydata([(0,0,-.017),(0,0,.017),(.15,0,.017),(.205,0,-.004),(.17,0,-.015),(0,.003,-.017),(0,.003,.017),(.15,.003,.017),(.205,.003,-.004),(.17,.003,-.015)], [], [(0,1,2,3,4),(9,8,7,6,5),(0,5,6,1),(1,6,7,2),(2,7,8,3),(3,8,9,4),(4,9,5,0)])
    for o in (obj('hoja', me, k, liso=False), caja('mango', (-.055, .0015, 0), (.11, .02, .03), mat('mango', (.02,.02,.022), .5), .007)): o.parent = b
    return b
def policias():       # dos agentes a contraluz en la puerta
    m = mat('agente', (.002, .002, .003), 1.); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; g = m; L = []; P = mat('placa', (.9, .75, .35), .3, met=.6, emi=((1., .78, .3), .9)); F = mat('linterna', (1, 1, 1), .5, emi=((.95, .97, 1.), 60))
    for x, y, h in ((-2.35, -1.66, 1.0), (-2.75, -1.28, .95)):
        b = bpy.data.objects.new('agente', None); esc().collection.objects.link(b); b.location = (x, y, 0); b.scale = (h,)*3; L.append(b)
        for o in (bola('o', (0,0,1.34), .24, m, (.75,1.12,1.0)), bola('o', (0,0,1.05), .2, m, (.8,.98,2.0)), cil('o', (0,0,.95), .185, .10, m, rot=(0,0,0)), bola('o', (.01,0,1.70), .125, m, (1,.9,1.15)), cil('o', (0,0,1.80), .15, .07, m), cil('o', (.05,0,1.765), .15, .015, g), cil('o', (.15,-.27,1.30), .055, .42, m, rot=(0,75,0)), cil('o', (.13,.25,1.22), .055, .40, m, rot=(0,60,0)), cil('o', (.36,-.27,1.36), .03, .14, g, rot=(0,90,0)), bola('o', (.435,-.27,1.36), .028, F, (.3,1,1)), cil('o', (.185,.10,1.40), .028, .012, P, rot=(0,90,0), seg=6), cil('o', (.15,0,1.815), .022, .012, P, rot=(0,90,0), seg=6), caja('o', (.16,-.11,1.44), (.03,.05,.09), m, .004), cil('o', (.16,-.125,1.53), .006, .12, m), caja('o', (0,0,1.03), (.36,.40,.05), g, .01), cil('o', (0,-.095,.45), .092, .9, m), cil('o', (0,.095,.45), .092, .9, m), cil('o', (.06,-.1,.04), .09, .08, m), cil('o', (.06,.1,.04), .09, .08, m)): o.parent = b
    return L
def cuarto():
    R = random.Random(4); W = bpy.data.worlds.new('noche'); esc().world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.045, .07, .16, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .38
    pared = mat('pared', (.075, .135, .25), .9); mad = mat('madera', (.55, .33, .17), .5); bl = mat('blanco', (.80, .78, .74), .5); suelo = mat('suelo', (.30, .17, .09), .45)
    caja('suelo', (0, -.6, -.05), (5.2, 4.4, .1), suelo); caja('fondo', (0, 1.3, 1.4), (5.2, .1, 2.8), pared); caja('der', (2.45, -.6, 1.4), (.1, 4.4, 2.8), pared); caja('techo', (0, -.6, 2.75), (5.2, 4.4, .1), pared); caja('zoc', (0, 1.24, .07), (5, .03, .14), bl)
    # cama
    caja('cabecero', (0, 1.17, .78), (1.42, .07, .82), mad, .05); [cil('pata', (x, 1.17, .62), .045, 1.24, mad) for x in (-.72, .72)]; [bola('pomo', (x, 1.17, 1.27), .06, mad) for x in (-.72, .72)]
    caja('somier', (0, .1, .28), (1.36, 2.1, .16), mad, .02); caja('colchon', (0, .1, CAMA-.1), (1.32, 2.05, .2), mat('sabana', (.86, .86, .90), .9), .06)
    al = mat('almohada', (.90, .88, .93), .92); o = caja('almohada', (-.02, .98, CAMA+.23), (.78, .2, .42), al, .08, (-14, 0, 2)); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 2
    def edr(x, y):       # edredon: cae por los lados, dos bultos de las piernas y arrugas
        a = abs(x); z = CAMA + .05; pier = .06*math.exp(-((a-.09)/.09)**2) * (1 - max(0, min(1, (-.45-y)/.35))) + .03*math.exp(-((x)/.25)**2 - ((y-.33)/.13)**2)
        z += pier + .022*ruido(x, y, 5) + .012*ruido(x+5, y, 11); c = max(0, a - .64); return z - 6*c*c - 1.6*c
    rejilla('edredon', -.88, .88, -1.02, .40, 70, 60, edr, mat('edredon', (.12, .26, .62), .9, lunares=(1., .82, .35), escala=7.), 1)
    o = rejilla('embozo', -.80, .80, .30, .43, 60, 8, lambda x, y: edr(x, .36) + .035 + .02*math.sin((y-.30)/.13*math.pi), mat('embozo', (.88, .88, .94), .9), 1); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = .02
    # mesilla y lampara (la luz calida del cuarto)
    caja('mesilla', (-1.05, .95, .30), (.44, .42, .60), mad, .015); caja('cajon', (-1.05, .735, .42), (.36, .02, .2), bl, .01); bola('tir', (-1.05, .715, .42), .018, mad)
    cil('pie', (-1.05, .95, .68), .035, .16, bl); cil('pantalla', (-1.05, .95, .87), .15, .22, mat('pantalla', (1., .75, .42), .8, emi=((1., .60, .25), 3.2)), .09)
    # guirnalda de lucecitas
    for i in range(22): t = i/21; x = -1.9 + 3.6*t; bola('luz', (x, 1.225, 2.02 - .20*math.sin(t*math.pi*3)**2), .017, mat('guirnalda', (1,.7,.3), emi=((1., .62, .25), 14)) if i == 0 else bpy.data.materials['guirnalda'], seg=12)
    # dibujos en la pared
    for x, z, c, d in ((-.98, 1.52, (.95,.75,.3), 'sol'), (1.12, 1.62, (.85,.35,.35), 'casa')):
        caja('papel', (x, 1.243, z), (.30, .006, .24), mat('papel', (.86, .84, .78), .9), .002, (0, 3 if x < 0 else -4, 0)); cil(d, (x, 1.238, z+.02), .05, .004, mat(d, c, .9), rot=(90,0,0))
    # ventana con luna
    caja('marco', (-1.99, -.35, 1.55), (.06, 1.0, 1.25), bl, .01); caja('cielo', (-1.955, -.35, 1.55), (.01, .88, 1.13), mat('cielo', (.02,.03,.08), .3, emi=((.10, .20, .55), .9)), 0); [caja('trav', (-1.945, -.35, 1.55), d, bl, .004) for d in ((.03, .035, 1.13), (.03, .88, .035))]
    # armario de lamas, a la derecha
    caja('armario', (2.12, .35, 1.08), (.56, 1.25, 2.16), bl, .012); P = []
    for y in (.05, .65):
        b = bpy.data.objects.new('hoja', None); esc().collection.objects.link(b); b.location = (1.83, y, 1.08); P.append(b); H = [caja('b', (0, s*.265, 0), (.04, .06, 2.0), bl, .006) for s in (-1, 1)] + [caja('b', (0, 0, s*.97), (.04, .5, .08), bl, .006) for s in (-1, 1)] + [caja('l', (.004, 0, -.9 + i*.0563), (.012, .48, .05), bl, .002, (0, 32, 0)) for i in range(33)] + [bola('p', (-.04, .2*(1 if y < .3 else -1), 0), .022, mat('laton', (.8, .55, .2), .3, met=1))]
        for h in H: h.parent = b
    # puerta de la habitacion, en la pared izquierda cerca de la camara; detras, el pasillo
    q = bpy.data.objects.new('puerta', None); esc().collection.objects.link(q); q.location = (-1.98, -1.95, 0); q.rotation_euler = (0, 0, 0); H = [caja('hoja_p', (.01, .43, 1.03), (.05, .86, 2.02), bl, .006)] + [caja('cuad', (.036, .43, z), (.02, .58, .72), mat('cuad', (.72, .70, .66), .5), .012) for z in (.56, 1.48)] + [bola('pomo_p', (.075, .78, 1.0), .034, bpy.data.materials['laton'])]
    for h in H: h.parent = q
    caja('contraluz', (-4.2, -1.5, 1.6), (.02, 7, 5), mat('contraluz', (0, 0, 0), 1, emi=((.62, .76, 1.), 0)))       # se enciende cuando entran
    [caja('jamba', c, d, bl, .006) for c, d in (((-1.97, -2.0, 1.04), (.12, .08, 2.1)), ((-1.97, -1.04, 1.04), (.12, .08, 2.1)), ((-1.97, -1.52, 2.10), (.12, 1.04, .08)))]
    for n, c, d in (('izq1', (-2.05, .13, 1.4), (.1, 2.26, 2.8)), ('izq2', (-2.05, -2.40, 1.4), (.1, .80, 2.8)), ('izq3', (-2.05, -1.5, 2.45), (.1, 1.0, .7))): caja(n, c, d, pared)
    lobo((.72, 1.243, 1.62))
    return dict(hojas=P, puerta=q, oso=oso((-.42, .62, CAMA+.02), 25, .95))
def luces():
    L = {}
    L['lampara'] = luz('lampara', 'POINT', (-1.05, .80, 1.02), 40, (1., .56, .26)); L['lampara'].data.shadow_soft_size = .12
    L['luna'] = luz('luna', 'AREA', (-1.8, -.5, 2.0), 38, (.35, .55, 1.), .9, (.2, .3, .9)); L['relleno'] = luz('relleno', 'AREA', (-.9, -1.9, 1.5), 13, (1., .74, .52), 1.6, (.1, .5, 1.)); L['contra'] = luz('contra', 'AREA', (1.6, 1.0, 2.1), 40, (.30, .50, 1.), .6, (.35, .4, 1.2))
    return L
