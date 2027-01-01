# La aldea donde cada paso cuesta un ano: la calle de olvido y tu, de bebe a abuelo, con tu edad encima de la cabeza.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-olvido', 'olvido')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, bichos, olvido, comun, miedo
from mc import vacio
from seres import Q, rad, placa
from comun import *
from miedo import cajas
from sillas import tabla
from olvido import luce, camino

CANAS = dict(marron=((70, 46, 26), (56, 36, 20), (82, 56, 32)), gris=((150, 148, 146), (128, 126, 126), (172, 170, 168)), blanco=((244, 244, 242), (222, 222, 222), (252, 252, 250)))
def entre(x, X, Y): return float(np.interp(x, X, Y))


class Pasos(olvido.Olvido):
    def construye(E):
        super().construye(); G = E.grupos; la = lambda n: mc.material('block/' + n)
        def grupo(n, loc=(0, 0, 0)): G[n] = vacio(n, None, loc); return G[n]
        E.g, E.c, E.v = miedo.Gallina('gal'), bichos.Cerdo('cer'), seres.Aldeano('viejo', 'librarian'); E.gente.update(g=E.g, c=E.c, v=E.v)
        for n in 'gcv': q = E.gente[n]; q.en = lambda x, y, z=0, giro=0, en=q.en: en(x, y, z + (camino(x, y) if z < .5 and x < 100 else 0), giro)
        M = {k: [mc.liso('cana%s%d' % (k, i), c, .95, .04) for i, c in enumerate(v)] for k, v in CANAS.items()}
        # barba, bigote, cejas y pelo de cada color
        def barba(nom, pa, m, x, z, an=8, e=1.):
            """La barba cuelga de (x, z) de la cabeza; mide 16 pixeles y se acorta con scale.z."""
            r = random.Random(4); v = vacio(nom, pa, (x * Q, 0, z * Q)); L = []
            for j in range(an):
                y = j - (an - 1) / 2; lar = 16 * (1 - .62 * (abs(y) / (an / 2)) ** 1.5) * r.uniform(.9, 1.05); k = 0
                while k < lar: h = min(2., lar - k); L.append((.9 * Q * (1 - k / 30), y * Q * e, -(k + h / 2) * Q, 1.9 * Q * (1 - k / 32), 1.03 * Q * e, h * 1.03 * Q, r.randrange(3))); k += 2
            cajas(nom + 'm', [l[:6] for l in L], m, [l[6] for l in L]).parent = v; return v
        r = random.Random(7); cb = E.s.j['cab']; pe = [(x, y, 8.15, 1.04, 1.04, .7 + .5 * r.random()) for x in np.arange(-3.5, 4) for y in np.arange(-3.5, 4)] + [(x, s * 4.2, z, 1.04, .5, 1.04) for s in (-1, 1) for x in np.arange(-3.5, 4) for z in (7.5, 6.5, 5.5, 4.5) if z > 6 or x < .6] + [(-4.2, y, z, .5, 1.04, 1.04) for y in np.arange(-3.5, 4) for z in (7.5, 6.5, 5.5, 4.5, 3.5)] + [(4.2, y, 7.5, .5, 1.04, 1.04) for y in np.arange(-3.5, 4)] + [(4.2, s * 3.5, 6.5, .5, 1.04, 1.04) for s in (-1, 1)]
        E.bar, E.pel, E.big = {}, {}, {}
        for k, m in M.items():
            E.bar[k] = barba('barba' + k, cb, m, 3.4, 1.3); v = E.pel[k] = vacio('pelo' + k, cb); cajas('pelom' + k, [tuple(q * Q for q in l) for l in pe], m, [r.randrange(3) for _ in pe]).parent = v
            v = E.big[k] = vacio('bigote' + k, cb); cajas('bigm' + k, [(4.4 * Q, s * (1.1 + 1. * i) * Q, (2.1 - .45 * i) * Q, .9 * Q, 1.04 * Q, .9 * Q) for s in (-1, 1) for i in range(3)] + [(s_ * 0 + 2.6 * Q - i * 1. * Q, s_ * 4.2 * Q, (1.5 + .5 * i) * Q, 1.04 * Q, .6 * Q, 3. * Q) for s_ in (-1, 1) for i in range(2)], m, [(i * 7) % 3 for i in range(10)]).parent = v
        E.cjs = [cajas('cejab%d' % k, [(.25 * Q, 0, .1 * Q, .8 * Q, 2.5 * Q, 1. * Q)], [M['blanco'][0]]) for k in (0, 1)]
        for o, c in zip(E.cjs, E.s.cej): o.parent = c
        # cara sin barba y panal, para cuando eres pequeno
        pi = mc.liso('pielb', (184, 134, 106), .8); E.lam = cajas('lampino', [(4.03 * Q, 0, 1. * Q, .12 * Q, 6.1 * Q, 2.1 * Q)], [pi]); E.lam.parent = cb; co = mc.liso('colorete', (226, 130, 120), .9); E.col = cajas('coloretes', [(4.08 * Q, s * 3. * Q, 2.4 * Q, .12 * Q, 1. * Q, 1. * Q) for s in (-1, 1)], [co]); E.col.parent = cb
        E.pnl = cajas('panal', [(0, 0, .6 * Q, 5.2 * Q, 9. * Q, 4.4 * Q), (0, 0, 2.4 * Q, 5.6 * Q, 9.4 * Q, .8 * Q)], [mc.liso('panalm', (250, 250, 252), .9, .1), mc.liso('panalb', (150, 200, 250), .9)], [0, 1]); E.pnl.parent = E.s.cad
        # el viejo y el cerdo, con sus barbas
        E.bav = barba('barbav', E.v.j['cab'], M['blanco'], 3.6, 1.6); E.bav.scale.z = .95; cajas('cejav', [(4.4 * Q, s * 2. * Q, 5. * Q, .9 * Q, 2.6 * Q, 1.1 * Q) for s in (-1, 1)], [M['blanco'][0]]).parent = E.bav.parent; bpy.data.objects['cejav'].name = 'cejav'
        E.bac = barba('barbac', E.c.j['cab'], M['blanco'], 7., -3.4, 7); cj = vacio('cejac', E.c.j['cab']); cajas('cejacm', [(8.3 * Q, s * 2.9 * Q, 2.4 * Q, .7 * Q, 2.4 * Q, 1. * Q) for s in (-1, 1)], [M['blanco'][1]]).parent = cj; E.cec = cj
        # numeros de la edad: blancos, o rojos desde los 80
        E.dig = vacio('edad'); G['edad'] = E.dig; E.cif = {}
        for col, rgb in (('b', (255, 250, 236)), ('r', (255, 70, 48))):
            for p in range(3):
                for n in range(10):
                    v = vacio('c%s%d%d' % (col, p, n), E.dig); o = letras('cf%s%d%d' % (col, p, n), str(n), .07, rgb, v, 1.6); w = letras('cs%s%d%d' % (col, p, n), str(n), .07, (16, 12, 18), v); w.location = (-.012, .035, -.04); E.cif[col, p, n] = (v, o, w)
        E.dig2 = vacio('cien'); G['cien'] = E.dig2; o = letras('cienl', '100', .09, (255, 70, 48), E.dig2, 1.6); w = letras('ciens', '100', .09, (16, 12, 18), E.dig2); w.location = (-.012, .035, -.035)
        E.dig3 = vacio('noventa'); G['noventa'] = E.dig3; o = letras('novl', '90', .07, (255, 70, 48), E.dig3, 1.6); w = letras('novs', '90', .07, (16, 12, 18), E.dig3); w.location = (-.012, .035, -.04)
        # lapida, pala y mecedora
        v = grupo('lapida'); tabla('lapm', [(0, 0, .55, .24, .90, 1.1, 0), (0, 0, 1.16, .24, .62, .16, 0), (0, 0, .05, .42, 1.1, .12, 1), (.75, 0, .02, 1.3, .95, .10, 2)], [la('stone'), la('cobblestone'), la('dirt')]).parent = v; o = letras('lapl', 'STEVE', .026, (40, 40, 44), v); o.location = (.13, 0, .72)
        E.pla = vacio('pala'); item('palam', 'item/iron_shovel', E.pla, 1.2, (4, 12), 45); G['pala'] = E.pla
        v = grupo('mecedora'); tabla('mecm', [(0, 0, .52, .80, .84, .10, 0), (-.40, 0, 1.0, .10, .84, 1.0, 0)] + [(a, b, .30, .10, .10, .46, 1) for a in (-.32, .32) for b in (-.34, .34)] + [(.05, b * 1.24, .82, .76, .10, .08, 1) for b in (-.34, .34)] + [(.34, b * 1.24, .66, .08, .08, .30, 1) for b in (-.34, .34)] + [(x, b, .06 + .10 * abs(x) ** 2 * 1.2, .30, .10, .09, 1) for x in (-.56, -.28, 0, .28, .56) for b in (-.34, .34)], [la('oak_planks'), la('spruce_planks')]).parent = v; E.mec = v
    def base(E, amb, ver=(), gente=()):
        super().base(amb, ver, gente); E.bac.scale.z = .01; E.ens(E.bac, False); E.ens(E.cec, False); E.mec.rotation_euler = (0, 0, 0)
        for n in 'sgcv': E.gente[n].raiz.scale = (1, 1, 1)
        E.cn = 's' in gente; E.anos(30) if E.cn else None

    # ---------- ayudas ----------
    def anos(E, n, sopla=0.):
        """Tu cuerpo a los n anos: tamano, cabeza, pelo, barba y cejas. sopla: barba al viento, en grados."""
        if not E.cn: return
        s = E.s; e = entre(n, (1, 4, 9, 14, 19), (.44, .54, .70, .87, 1.)); s.raiz.scale = (e,) * 3; s.j['cab'].scale = (entre(n, (1, 4, 9, 19), (1.5, 1.36, 1.2, 1.)),) * 3
        co = 'marron' if n < 42 else 'gris' if n < 62 else 'blanco'; L = entre(n, (30, 40, 60, 90), (.0, .16, .5, 1.15))
        for k in CANAS: si = k == co; E.ens(E.bar[k], si and n > 31); E.ens(E.pel[k], si and n >= 42); E.ens(E.big[k], si and n >= 46); E.bar[k].scale = (1, .8 + .2 * min(1, L), max(.02, L)); E.bar[k].rotation_euler.y = rad(sopla)
        for o in E.cjs: o.hide_render = n < 62
        E.lam.hide_render = E.col.hide_render = n >= 17; E.pnl.hide_render = n > 2.5
    def encara(E, o, e): c = E.cam.location; o.rotation_euler = (0, 0, math.atan2(c[1] - o.location.y, c[0] - o.location.x)); o.scale = (e,) * 3
    def edad(E, n, p, e=1., pop=0.):
        """El numero n encima de p, mirando a la camara. pop: 1 recien cambiado."""
        n = int(n); t = str(n); col = 'r' if n >= 80 else 'b'; E.dig.location = p; c = E.cam.location; E.dig.rotation_euler = (0, 0, math.atan2(c[1] - p[1], c[0] - p[0])); E.dig.scale = (e * (1 + .28 * pop),) * 3
        for (k, i, d), (v, o, w) in E.cif.items(): si = k == col and i < len(t) and int(t[i]) == d; o.hide_render = w.hide_render = not si; v.location = (0, (i - (len(t) - 1) / 2) * .44, 0)
    def sobre(E, s, dz=.34):
        """Punto encima de la cabeza de s."""
        bpy.context.view_layer.update(); m = s.j['cab'].matrix_world; h = m @ Vector((0, 0, 8 * Q)); return (h.x, h.y, h.z + dz)
    def corre(E, x0, y, g, t, n0, v=5.5, z=.34, dx=.40, sg=1, zan=.9, sopla=-34, **p):
        """Pasitos muy rapidos: v por segundo, y en cada uno cumples (sg=1) o descumples (sg=-1) un ano. Da (x, edad)."""
        s = E.s; u = t * v; n = n0 + sg * int(u); e = entre(n, (1, 9, 19), (.44, .7, 1.)); x = x0 + dx * u; f = math.pi * u; vi = entre(n, (62, 90), (0, 1)); w = math.sin(f); s.en(x, y, 0, g); s.raiz.location.z += .07 * abs(math.cos(f)) * e
        d = dict(musI=(46 * w * zan, 3), musD=(-46 * w * zan, 3), panI=-15 * (1 - math.cos(f)) - 4, panD=-15 * (1 + math.cos(f)) - 4, braI=(-32 * w, 8), antI=58, braD=(32 * w, 8), antD=58, tor=(10 + 12 * vi, 5 * w), cab=(-6 - 10 * vi, -5 * w)); d.update(p); s.pose(**d); E.anos(n, sopla); return x, n
    def pio(E, n, x, y, g, t, v=1., **p): a = math.sin(t * 26); q = E.gente[n]; q.en(x, y, 0, g); q.pose(**{**dict(pI=40 * a * v, pD=-40 * a * v, ala=8 + 56 * abs(a) * v, cab=4 * math.sin(t * 5)), **p})
    def estatua(E, n, x, y, g, t, k=0, **p):
        """Un vecino quieto a medio paso, sin atreverse a pisar. Solo tiembla."""
        q = E.gente[n]; w = math.sin(t * 23 + k); q.en(x, y, 0, g); q.pose(**{**[dict(musI=(58 + 3 * w, 2), panI=-70, musD=(-2, 2), braI=(-44, 24), antI=30, braD=(54, 24), antD=40, tor=(4, 3 * w)), dict(musD=(64 + 3 * w, 2), panD=-60, braI=(10, 82 + 4 * w), braD=(10, 82 - 4 * w), antI=10, antD=10, tor=(0, 0, 4 * w)), dict(musI=(-40 + 2 * w, 2), panI=-30, braI=(66, 10), antI=30, braD=(-30, 20), antD=30, tor=(16, 2 * w))][k % 3], **p})
