# La aldea donde, si te ries, sales volando: la calle de olvido, un prado con un pozo de mina, un pez y muchas carcajadas.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-olvido', 'olvido')]
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import mc, seres, olvido, comun, mundo
from mc import vacio
from seres import Q, rad, placa
from comun import *
from miedo import cajas
from sillas import tabla
from olvido import luce, camino

Z = Vector((300, 320, 40))                                                      # el prado; el pozo es el hueco de 3 x 3 del centro
FONDO = -17                                                                     # suelo del pozo


class Risa(olvido.Olvido):
    def construye(E):
        super().construye(); G = E.grupos; r = random.Random(9); la = lambda n: mc.material('block/' + n)
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        E.h = seres.Aldeano('herrero', 'armorer'); E.n = seres.Aldeano('nina', None, esc=.52, cabeza=1.32); E.gente.update(h=E.h, n=E.n)
        for n in 'hn': q = E.gente[n]; q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + (camino(x, y) if z < .5 and x < 100 else 0), giro)
        ro = mc.liso('lazo', (232, 70, 110), .8, .1); cajas('lazom', [(0, s * 2. * Q, 10.9 * Q, 1.4 * Q, 2.6 * Q, 2.4 * Q) for s in (-1, 1)] + [(0, 0, 10.8 * Q, 1.6 * Q, 1.6 * Q, 1.6 * Q)], [ro]).parent = E.n.j['cab']
        # mofletes que se hinchan al aguantar la risa
        mo = mc.liso('moflete', (226, 128, 110), .8); E.mof = {}
        for k in 'sfpbhn':
            E.mof[k] = [cajas('mof%s%d' % (k, i), [(0, 0, 0, 3.4 * Q, 2.2 * Q, 3. * Q)], [mo]) for i in (0, 1)]
            for o, sg in zip(E.mof[k], (-1, 1)): o.parent = E.gente[k].j['cab']; o.location = (2.9 * Q, sg * 4. * Q, 1.7 * Q)
        # JA JA: letras que salen de la boca
        E.ja = []; am, ne = mc.liso('jaj', (255, 206, 40), .45, .55), mc.liso('jajn', (24, 18, 16), .9)
        for k in range(14): v = vacio('ja%d' % k); o = letras('jal%d' % k, 'HA', .05, (255, 226, 70), v); o.data.materials[0] = am; q = o.modifiers.new('g', 'SOLIDIFY'); q.thickness, q.offset = .055, -1; w = letras('jas%d' % k, 'HA', .05, (24, 18, 16), v); w.data.materials[0] = ne; w.location = (-.066, .026, -.03); G['ja%d' % k] = v; E.ja.append(v)
        # el pez, el barril, la tarta, el cartel y la cuerda
        E.pez = vacio('pez'); item('pezm', 'item/salmon', E.pez, .95, (8, 8), 0); G['pez'] = E.pez
        for n, ab in (('barril', 'false'), ('barrilab', 'true')): v = grupo(n); bloque(n + 'm', {(0, 0, 0): ('barrel', dict(facing='up', open=ab))}, v, (-.5, -.5, 0))
        v = grupo('mesita'); tabla('mesitam', [(0, 0, .80, .9, 1.3, .12, 0)] + [(a * .34, b * .5, .37, .13, .13, .74, 1) for a in (-1, 1) for b in (-1, 1)], [la('oak_planks'), la('spruce_planks')]).parent = v
        v = grupo('tarta'); bloque('tartam', {(0, 0, 0): ('cake', dict(bites='0'))}, v, (-.5, -.5, 0)); cajas('velitas', [(x, y, .62, .05, .05, .24) for x, y in ((-.2, -.2), (.2, -.2), (0, .05), (-.2, .25), (.2, .25))], [mc.liso('velr', (90, 170, 250), .6, .2)]).parent = v; E.lms = cajas('llamitas', [(x, y, .79, .05, .05, .09) for x, y in ((-.2, -.2), (.2, -.2), (0, .05), (-.2, .25), (.2, .25))], [luce('llt', (255, 180, 70), 7.)]); E.lms.parent = v
        v = grupo('cartel'); tabla('cartelm', [(0, 0, 0, .12, 2.5, 2.3, 0)] + [(0, y, -.1, .16, .14, 2.5, 1) for y in (-1.25, 1.25)] + [(0, 0, z, .16, 2.64, .14, 1) for z in (-1.15, 1.15)] + [(-.02, y, -1.9, .14, .16, 1.6, 1) for y in (-.9, .9)], [la('birch_planks'), la('spruce_planks')]).parent = v
        o = letras('prohi', 'HA HA', .060, (52, 30, 18), v); o.location = (.075, -.02, .66); w = vacio('ctar', v, (.11, 0, -.08)); w.scale = (.1, .62, .62); bloque('ctarm', {(0, 0, 0): ('cake', dict(bites='0'))}, w, (-.5, -.5, -.25)); w = vacio('cpez', v, (.10, 0, -.74)); w.rotation_euler.z = rad(90); item('cpezm', 'item/salmon', w, .66, (8, 8), 0)
        rj = luce('tacha', (226, 36, 30), .5); E.tac = []
        for k, z in enumerate((.66, -.04, -.74)):
            o = cajas('tacha%d' % k, [(0, t * .030, s * t * .0095, .03, .034, .11) for s in (-1, 1) for t in range(-22, 23)], [rj]); o.parent = v; o.location = (.17, 0, z); E.tac.append(o)
        v = grupo('cuerda'); E.cue = cajas('cuerdam', [(.012 * math.sin(k * 1.7), .012 * math.cos(k * 1.7), -.1 * k - .05, .05, .05, .11) for k in range(60)], [mc.liso('cu0', (206, 168, 104), .95), mc.liso('cu1', (170, 132, 78), .95)], [k % 2 for k in range(60)]); E.cue.parent = v
        # el prado con el pozo de la mina
        C = mc.Mundo(); pi = lambda: r.choice(('stone',) * 7 + ('cobblestone', 'andesite', 'coal_ore', 'iron_ore'))
        for x in range(-58, 13):
            for y in range(-34, 35):
                if abs(x) <= 1 and abs(y) <= 1: continue
                C.pon(x, y, -1, 'grass_block', snowy='false'); C.pon(x, y, -2, 'dirt')
        for z in range(FONDO, 0):
            for x in range(-2, 3):
                for y in range(-2, 3):
                    if max(abs(x), abs(y)) == 2 and z < -1: C.pon(x, y, z, 'dirt' if z > -4 else pi())
        [C.pon(x, y, FONDO - 1, 'gravel' if r.random() < .4 else 'stone') for x in range(-2, 3) for y in range(-2, 3)]
        for x, y, h in ((-11, -7, 5), (-12, 3, 6), (-8, 9, 5), (-9, -11, 6), (-14, -2, 5), (-6, -12, 5), (-13, 10, 6), (-10, 6, 4), (3, 11, 5), (4, -11, 5)): mundo.roble(C, x, y, 0, h, r, 'oak_leaves', 'oak_log')
        ar = []
        for k in range(260):                                                     # el bosque del fondo: el prado ya no acaba en blanco
            x, y = r.randrange(-56, -16), r.randrange(-32, 33)
            if all(math.hypot(x - a, y - b) > 3.6 for a, b in ar): ar.append((x, y)); mundo.roble(C, x, y, 0, r.randint(5, 9), r, *(('birch_leaves', 'birch_log') if r.random() < .2 else ('oak_leaves', 'oak_log')))
        r2 = random.Random(5)
        for x0 in (-19, -24, -31):                                               # maleza entre los troncos, que no se vea el cielo por debajo
            for y in range(-33, 34):
                for z in range(r2.choice((2, 3, 3, 4))):
                    if (x0, y, z) not in C.b: C.pon(x0, y, z, 'oak_leaves', distance='1', persistent='true', waterlogged='false')
        for k in range(240):
            x, y = r.randrange(-24, 10), r.randrange(-11, 12)
            if max(abs(x), abs(y)) > 2 and (x, y, 0) not in C.b: C.pon(x, y, 0, r.choice(('short_grass', 'short_grass', 'poppy', 'dandelion', 'oxeye_daisy')))
        v = grupo('prado', Z); C.malla('pradom', padre=v).location = (-.5, -.5, 0)
        v = grupo('brocal', Z); tabla('brocalm', [(x, y, .55, .24, .24, 1.1, 1) for x in (-1.7, 1.7) for y in (-1.7, 1.7)] + [(0, y, .95, 3.4, .14, .16, 0) for y in (-1.7, 1.7)] + [(-1.7, 0, .95, .14, 3.4, .16, 0)], [la('oak_planks'), la('spruce_log')]).parent = v
        v = grupo('tablon', Z); tabla('tablonm', [(0, s * .36, .05, 3.5, .66, .10, 0) for s in (-1, 1)], [la('spruce_planks')]).parent = v; v = grupo('rotos', Z); E.rot = [tabla('roto%d' % k, [(0, 0, 0, 1.3, .6, .10, 0)], [la('spruce_planks')]) for k in range(4)]; [setattr(o, 'parent', v) for o in E.rot]
        # los que ya se fueron volando: copias quietas, con las piernas al aire
        for k in range(9):
            q = E.gente['fpbh'[k % 4]]; q.en(0, 0, 0, 0); s = 1 if k % 2 else -1; q.pose(braI=(20, 120 - 12 * (k % 3)), antI=20, braD=(10, 90 + 14 * (k % 4)), antD=40, musI=(50 * s, 14), panI=0, musD=(-40 * s, 14), tor=(-8, 0), cab=(-20, 10 * s)); q.cara(boca=1, parp=1); bpy.context.view_layer.update(); v = grupo('globo%d' % k); I = q.raiz.matrix_world.inverted()
            for o in q.raiz.children_recursive:
                if o.type == 'MESH' and not o.name.startswith('mof') and not (o.hide_render and 'boca' not in o.name): c = bpy.data.objects.new('gl%d%s' % (k, o.name), o.data); bpy.context.scene.collection.objects.link(c); c.parent = v; c.matrix_local = I @ o.matrix_world
        E.glo = [G['globo%d' % k] for k in range(9)]
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); E.hincha({}); E.cue.scale = (1, 1, 1)
        for o in (E.pez, E.grupos['cartel'], E.grupos['tarta'], E.grupos['barril'], *E.glo): o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
        for o in E.tac: o.scale = (.001,) * 3

    # ---------- ayudas ----------
    def hincha(E, k):
        """Mofletes: k es {persona: 0 a 1}."""
        for n, L in E.mof.items():
            a = k.get(n, 0.)
            for o in L: o.hide_render = a < .05; o.scale = (1, .3 + .8 * a, .5 + .6 * a)
    def rie(E, t, p, e=1., k=14, v=1.1, ab=1.):
        """HA HA que sale de p y sube en abanico, siempre de cara a la camara. k: cuantos."""
        c = E.cam.location
        for i, o in enumerate(E.ja):
            f = (t * v + i / max(1, k)) % 1; w = i * 2.4; o.location = (p[0] + .15 * f, p[1] + ab * (.25 + .75 * f) * math.sin(w) * e, p[2] + e * (.10 + 1.1 * f + .25 * math.cos(w * 1.7) * f)); s = e * math.sin(math.pi * min(1, f * 1.15)) if i < k else 0; o.scale = (max(.001, s),) * 3; o.rotation_euler = (rad(16 * math.sin(w * 3 + t * 9)), 0, math.atan2(c[1] - o.location.y, c[0] - o.location.x))
    def carcajada(E, n, x, y, z, g, t, f=0., tumba=0., rueda=0., **p):
        """Flota riendose: se agarra la tripa y patalea."""
        q = E.gente[n]; w, u = math.sin(t * 15 + f), math.sin(t * 7 + f); q.en(x, y, z, g); q.pose(**{**dict(braI=(26 + 7 * w, -20), antI=72, braD=(26 - 7 * w, -20), antD=72, musI=(40 + 34 * u, 10), musD=(40 - 34 * u, 10), tor=(10 + 8 * w, 0), cab=(-12 + 10 * w, 6 * u)), **p}); q.raiz.rotation_euler = (rad(8 * u + rueda), rad(tumba), rad(g)); q.cara(boca=.8 + .2 * w, parp=1, susto=0)
    def aguanta(E, n, x, y, g, t, k=1., f=0., **p):
        """Tiembla con la boca cerrada y los mofletes llenos."""
        q = E.gente[n]; w = math.sin(t * 38 + f) * k; q.en(x, y + .012 * w, 0, g); q.pose(**{**dict(braI=(34 + 2 * w, -14), antI=70, braD=(34 - 2 * w, -14), antD=70, tor=(5 + 1.5 * w, 0), cab=(3 * w, 2 * w)), **p}); q.cara(susto=.9 * k, pena=.5 * k)
    def vuelan(E, t, L, e=1.):
        """Los globos: L = [(x, y, z)]; suben y giran despacio."""
        for k, (o, p) in enumerate(zip(E.glo, L)): o.location = (p[0], p[1], p[2] + .5 * t * (1 + .2 * (k % 3))); o.rotation_euler = (rad(14 * math.sin(t * 2 + k)), rad(-10 + 8 * math.sin(t * 2.6 + 2 * k)), rad(20 * math.sin(k * 2.1) + 20 * t * (1 if k % 2 else -1))); o.scale = (e,) * 3
    def tacha(E, k, u): E.tac[k].scale = (1, *(max(.001, me(2.2, 1, sal(u / .16)) if u > 0 else .001),) * 2)
