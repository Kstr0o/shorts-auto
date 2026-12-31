# Cosas que sirven para cualquier duelo: rotulos, coche, sillon, podio, calendario y los planos que se repiten (bandos, corrillo, fiesta).
from ropa import *; import random
FUENTE = AQ + '/../assets/fuentes/Baloo2-ExtraBold.ttf'
def malla_(n, X):       # como malla(), para piezas con materiales de Blender
    P = np.concatenate([x[0] for x in X]).astype(np.float32); me = bpy.data.meshes.get('x_' + n)
    if me and len(me.vertices) == len(P): me.vertices.foreach_set('co', P.ravel()); me.update(); return me
    o = libre('x_' + n, X); me = o.data; bpy.data.objects.remove(o); return me
def rotulo(n, txt, m, tam, fondo=.12): c = bpy.data.curves.new(n, 'FONT'); c.body = txt; c.font = bpy.data.fonts.load(FUENTE, check_existing=True); c.size = tam; c.extrude = fondo; c.align_x = 'CENTER'; c.align_y = 'CENTER'; o = bpy.data.objects.new(n, c); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m); return o
def pon_rotulo(o, p, k=1., inc=0.): o.location = p; o.rotation_euler = (pi/2 + radians(inc), 0, 0); o.scale = (-k - 1e-3, k + 1e-3, 1); o.hide_render = False       # mira a -y y ya va girado para el espejo de montar.py
def caja_(x, y, z): return np.array([(a*x, b*y, c*z) for c in (0, 1) for b in (-1, 1) for a in (-1, 1)], float), [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)]       # con aristas vivas, apoyada en z = 0
def rueda(c, r, a): t = np.linspace(0, 2*pi, 25); return [(tubo(np.stack([0*t + c[0], c[1] + (r - a)*np.cos(t), c[2] + (r - a)*np.sin(t)], 1), np.full(25, a), 10)) + ('negro',), bola(c, (a*.9, r*.62, r*.62), 'gris', 16)]
def coche():       # mira a -y; 1,3 x 2,5 x 1,15
    v = mat('luna_c', (.45, .75, .95), .1, coat=.5); f = mat('faro', (1., .93, .65), .3, 1.5); X = [caja((0, 0, .50), (.66, 1.26, .27), 'ropa', 5., 30), caja((0, .12, .88), (.55, .68, .28), 'ropa', 4., 26), caja((0, .10, .90), (.565, .60, .17), v, 5., 20), caja((0, .12, .90), (.47, .70, .17), v, 5., 20), caja((0, -1.22, .34), (.56, .10, .07), 'gris', 6., 14)]
    for s in (-1, 1): X += [bola((s*.42, -1.20, .56), (.13, .09, .11), f, 14)] + sum([rueda((s*.60, y, .25), .27, .09) for y in (-.78, .80)], [])
    return X
def sillon(): return [caja((0, .06, .24), (1.05, .44, .24), 'ropa', 5., 28), caja((0, .46, .58), (1.05, .17, .50), 'ropa', 4., 28)] + [caja((s*1.12, .06, .36), (.17, .48, .36), 'ropa', 4., 20) for s in (-1, 1)] + [caja((s*.50, -.02, .47), (.49, .40, .09), 'ropa2', 4., 22) for s in (-1, 1)]       # dos plazas, asiento a 0,54
def podio(): m = mat('podio', (1., .50, .02), .35, coat=.4); return [caja((0, 0, .35), (.95, .60, .35), m, 16, 28), caja((-1.45, .05, .23), (.50, .52, .23), 'lana', 16, 24), caja((1.45, .05, .15), (.50, .52, .15), 'lana', 16, 24)]
def calendario():       # hoja de pared de 2,2 x 2,4, de pie en z = 0
    return [caja((0, 0, 1.2), (1.1, .06, 1.2), 'lana', 14., 24), caja((0, -.03, 2.08), (1.12, .08, .34), 'rojo', 14., 24)] + [(tubo([V(x, -.02, 2.34), V(x, -.12, 2.50), V(x, .06, 2.56)], [.05]*3, 8)) + ('gris',) for x in (-.6, .6)]
def corona(r=.30): t = np.linspace(0, 2*pi, 41)[:-1]; al = .16 + .20*np.abs(2*((t*5/(2*pi)) % 1) - 1); return [banda([np.stack([q*np.sin(t), -q*np.cos(t), z], 1) for q, z in ((r*.92, 0*t), (r, al), (r*.95, al), (r*.86, 0*t))]) + ('oro',)] + [bola((r*sin(k*2*pi/5), -r*cos(k*2*pi/5), .39), .040, 'rojo', 10) for k in range(5)]
# ---------- planos que se repiten. P es el bando de x < 0 y M el de x > 0
def bandos(S, t, cl, dy=1.0, dx=1.3, r=2.2, e=(.86, .86), sep=.84): X, Y = bloque(25, 40, e[0], sep, S.P.j); S.P.pon(cl[0], -dx - 12.4*e[0] + X, dy + Y, 0, 60, t, r); X, Y = bloque(25, 40, e[1], sep, S.M.j); S.M.pon(cl[1], dx + 12.4*e[1] + X, dy + Y, 0, -60, t, r)
def lados(S, t, cl, y=1.9, x=8.0, g=25, col=14, e=(.95, .98), r=2.): X, Y = bloque(col, 40, e[0], .95, S.P.j); S.P.pon(cl[0], X - x, y + Y, 0, g, t, r); X, Y = bloque(col, 40, e[1], .95, S.M.j); S.M.pon(cl[1], X + x + .4, y + Y, 0, -g, t, r)
def fiesta(S, c, t, a, b, q, M_, clip, g=6, d=1.): S.limpia(); X, Y = bloque(25, 40, d, 1.0, M_.j); M_.pon(clip, X + .5, 1.7 + Y, 0, 0, t, 2.1); S.heroe(q, (0, 0, 0), g, salta(q, (t-a)*2.1 + .03), dict(abre=.85, curva=1., an=1.25, ceja=.1, parp=.2)); S.conf.pon(t - a + .12, (0, .3, 1.6), (2.4, 2.2, 2.6)); cam(c, (0, mez(-3.5, -3.0, (t-a)/(b-a)), 1.15), (0, 1, 1.72), 27, 0, .02, t)
