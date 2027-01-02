# La aldea donde cada uno lleva en la cabeza todo lo que tiene: las casas de tejado turquesa, torres de bloques que se cimbrean y una iglesia alta.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-ganchos', 'ganchos', 'historia-reloj', 'reloj')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, efectos as fx, comun, ganchos
from mc import vacio
from seres import Q, rad
from comun import *
from ganchos import cajas, tabla
from reloj import Vaca

TESORO = ['chest', 'gold_block', 'magenta_wool', 'bookshelf', 'light_blue_wool', 'diamond_block', 'orange_wool', 'crafting_table', 'lime_wool', 'emerald_block', 'tnt', 'yellow_wool', 'hay_block', 'pink_wool', 'lapis_block', 'pumpkin', 'cyan_wool', 'gold_block', 'red_wool', 'melon', 'honeycomb_block', 'light_blue_wool', 'jukebox', 'magenta_wool']
PROP = dict(chest=dict(facing='east'), hay_block=dict(axis='y'))
IG = (-11, 15)                                                                   # la cara de la iglesia en x y su altura


class Torre:
    """Bloques apilados, cada uno suelto. en(): de pie y vencida; cae(): cada uno por su lado."""
    def __init__(s, nombre, L, esc=.80, semilla=1):
        s.o = vacio(nombre); s.p = []; s.e = esc; r = random.Random(semilla); s.g = [r.uniform(-10, 10) for _ in L]; s.v = [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 1), r.uniform(-300, 300), r.uniform(-300, 300)) for _ in L]
        for k, b in enumerate(L): v = vacio('%sp%d' % (nombre, k), s.o); bloque('%sb%d' % (nombre, k), {(0, 0, 0): (b, PROP.get(b, {}))}, v, (-.5, -.5, -.5)); v.scale = (esc,) * 3; s.p.append(v)
    def en(s, base, lado=0., frente=0., t=0., div=5.5, desde=0):
        """base: donde apoya. lado y frente: grados que se vence; crece con la altura."""
        x = y = z = 0.; e = s.e
        for k, v in enumerate(s.p):
            q = (k + .5) / div; a, b = rad(lado * q), rad(frente * q); v.location = Vector(base) + Vector((x + .05 * math.sin(k * 1.9 + t * 9), -y, z + e / 2)); v.rotation_euler = (a, b, rad(s.g[k])); y += e * math.sin(a); x += e * math.sin(b); z += e * math.cos(a) * math.cos(b)
    def cae(s, t, base, hacia=(0, 0), suelo=0., cada=.012):
        """Cada bloque cae desde su sitio, bota una vez y se queda."""
        for k, v in enumerate(s.p):
            a, b, c, g1, g2 = s.v[k]; z0 = base[2] + s.e * (k + .5); u = max(0., t - cada * k); z = z0 - 9. * u * u; zs = suelo + s.e / 2; tc = math.sqrt(max(0, z0 - zs) / 9.); q = u - tc; f = min(u, tc + .35)
            if q > 0: z = zs + max(0., (1.6 + c) * 2.2 * q - 9. * q * q) if q < .5 else zs
            w = (1 + .16 * k) * f; v.location = (base[0] + (hacia[0] + 1.3 * a) * w, base[1] + (hacia[1] + 1.6 * b) * w, z); v.rotation_euler = (rad(g1 * f) if q < .35 else 0, rad(g2 * f) if q < .35 else 0, rad(s.g[k] + 90 * f * a))


class Cabeza(ganchos.Banco):
    SIT = ('aldea',)
    def construye(E):
        super().construye(); G = E.grupos; la = lambda n, **k: mc.material('block/' + n, **k); li = mc.liso
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        al = seres.Aldeano; E.d = al('papa', 'butcher', sombrero=False); E.q = Vaca(); E.h.raiz.scale = (.62,) * 3; E.gente.update(d=E.d, q=E.q); E.esc0.update(d=E.d.raiz.scale.copy(), q=E.q.raiz.scale.copy(), h=E.h.raiz.scale.copy())
        # el padre: camisa naranja, peto azul
        t = E.d.j['tor']; cajas('camisa', [(0, 0, 4.4 * Q, 7.4 * Q, 9.4 * Q, 15.4 * Q), (0, 0, -8 * Q, 7.3 * Q, 9.3 * Q, 9.6 * Q), (3.8 * Q, 0, 2.4 * Q, .5 * Q, 6.2 * Q, 9 * Q)] + [(3.85 * Q, s * 2.4 * Q, 9 * Q, .5 * Q, 1.3 * Q, 6 * Q) for s in (-1, 1)], [li('naranja', (255, 138, 20), .9), li('azulp', (36, 84, 214), .9)], [0, 1, 1, 1, 1]).parent = t; na = bpy.data.materials['naranja']; [cajas('mangad' + n, [(0, 0, -2 * Q, 4.7 * Q, 4.7 * Q, 8.6 * Q)], [na]).__setattr__('parent', E.d.j['bra' + n]) for n in 'ID']
        pe = li('pelod', (74, 44, 24), .9); cajas('pelop', [(-.1 * Q, 0, 9.2 * Q, 9. * Q, 9. * Q, 2. * Q), (-4.4 * Q, 0, 5 * Q, 1.2 * Q, 9. * Q, 8 * Q)], [pe]).parent = E.d.j['cab']
        # torres: la del padre, las de los vecinos y una altisima para el plano que sube
        E.TP = Torre('tp', TESORO, .80, 2); G['tp'] = E.TP.o; E.V = {}
        for n, L in dict(f=['hay_block', 'melon', 'pumpkin', 'hay_block', 'lime_wool', 'pumpkin'], v=['bookshelf', 'bookshelf', 'light_blue_wool', 'bookshelf', 'bookshelf'], p=['red_wool', 'chest', 'pink_wool', 'honeycomb_block'], b=['yellow_wool', 'magenta_wool', 'cyan_wool', 'white_wool', 'orange_wool', 'pink_wool', 'lime_wool'], e=['iron_block', 'gold_block', 'tnt', 'iron_block']).items(): E.V[n] = Torre('tv' + n, L, .66, len(L)); G['tv' + n] = E.V[n].o
        v = grupo('alta'); r = random.Random(3); m = mc.Mundo()
        for k in range(70): m.pon(0, 0, k, TESORO[(k * 7 + k // 5) % len(TESORO)], **PROP.get(TESORO[(k * 7 + k // 5) % len(TESORO)], {}))
        m.malla('altam', padre=v).location = (-.5, -.5, 0)
        # iglesia con escalera por fuera
        M = mc.Mundo(); x1, H = IG
        for x in range(x1 - 5, x1):
            for y in range(-2, 3):
                b = x in (x1 - 5, x1 - 1) or abs(y) == 2; e = x in (x1 - 5, x1 - 1) and abs(y) == 2
                for z in range(H):
                    if b: M.pon(x, y, z, 'cherry_log' if e else 'stone_bricks' if z == 0 else 'pink_terracotta' if z % 5 == 0 else 'white_concrete', **(dict(axis='y') if e else {}))
                M.pon(x, y, H - 1, 'cherry_planks')
                if b and (x + y) % 2 and x < x1 - 1: M.pon(x, y, H, 'warped_planks')
        v = grupo('iglesia'); M.malla('iglesiam', padre=v); tabla('escala', [(x1 + .12, s * .36 + .5, H / 2, .10, .10, H, 0) for s in (-1, 1)] + [(x1 + .12, .5, .3 + .42 * k, .09, .72, .09, 0) for k in range(int(H / .42))], [la('oak_planks')]).parent = v
        # el dibujo que le has hecho, y la mesa
        v = grupo('dibujo'); C = ((255, 150, 30), (230, 60, 60), (250, 210, 50), (60, 170, 240), (110, 200, 60), (210, 80, 200)); cajas('dibujom', [(0, 0, 0, .03, .62, .86)] + [(.02, 0, -.10 + .085 * k, .02, .10, .08) for k in range(6)] + [(.02, 0, -.24, .02, .14, .18), (.02, -.17, -.30, .02, .07, .10), (.02, -.02, -.18, .035, .03, .07)], [li('papel', (252, 250, 240), .9)] + [li('cera%d' % k, c, .9) for k, c in enumerate(C)], [0] + [1 + k for k in range(6)] + [1, 4, 2]).parent = v
        v = grupo('mesa'); tabla('mesam', [(0, 0, .80, .9, 1.7, .10, 0)] + [(x, y, .38, .12, .12, .76, 0) for x in (-.36, .36) for y in (-.74, .74)], [la('cherry_planks')]).parent = v; cajas('plato', [(.1, 0, .88, .36, .36, .06), (.1, 0, .93, .26, .26, .05)], [li('platob', (246, 246, 250), .5), li('sopah', (255, 130, 20), .4, .4)], [0, 1]).parent = v
        v = grupo('cajon'); bloque('cajonm', {(0, 0, 0): ('barrel', dict(facing='up', open='false'))}, v, (-.5, -.5, 0))
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente)
        for n in ('dibujo', 'mesa', 'cajon', 'alta'): o = E.grupos[n]; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); o.location = (0, 0, -60)
    def coco(E, s, alto=10.5): bpy.context.view_layer.update(); return s.j['cab'].matrix_world @ Vector((0, 0, alto * Q))
    def gallina(E, t, ala=0., e=.72, gira=0.):
        """Todo lo que tienes: una gallina, sentada en tu cabeza."""
        g = E.g; g.raiz.scale = (e,) * 3; p = E.coco(E.h, 8.2); g.raiz.location = p + Vector((0, 0, -.05)); g.raiz.rotation_euler = (0, 0, E.h.raiz.rotation_euler.z); g.pose(ala=ala, gira=gira + 10 * math.sin(t * 3), cab=6 * math.sin(t * 7), pI=70, pD=70)
