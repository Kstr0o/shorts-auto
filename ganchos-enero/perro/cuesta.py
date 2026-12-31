# Escenario del perro que espera: el prado con el pozo donde te caiste y, aparte, la casa con la cama (la de la historia del zombi).
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(os.path.join(A_, '..', q)) for q in ('historia-golem', 'historia-zombi')]
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, mundo, bichos, casa, efectos as fx
from mc import vacio, Mundo
from seres import Q, rad, placa
from comun import *

FONDO = -19                                                                        # el pozo ocupa x 0..2, y 0..2 y llega hasta aqui
A['oro'] = (((255, 184, 104), (236, 142, 120), (84, 96, 176)), (5.2, (255, 184, 104)), (180, 11), 1.05, (244, 170, 124), .0045, 26, (255, 196, 150), .0)          # la puesta de sol del oeste
A['dentro'] = (((40, 62, 120), (22, 36, 88), (8, 12, 40)), (1.6, (150, 180, 255)), (160, 58), 1.7, (12, 18, 40), .004, 20, (40, 54, 100), 1.2)          # la casa a oscuras
CASA = ('mundo', 'puerta'); PRADO = ('cuesta', 'cosas')


class Cuesta(casa.Casa):
    def construye(E):
        super().construye(); [s.ver(False) for s in E.gente.values()]
        rnd = random.Random(21); M = Mundo(); P = lambda *a, **k: M.pon(*a, **k); hueco = lambda x, y: 0 <= x < 2 and 0 <= y < 2
        for x in range(-1, 3):
            for y in range(-1, 3):
                P(x, y, FONDO, 'stone')
                if hueco(x, y): continue
                for z in range(FONDO + 1, 0): P(x, y, z, 'grass_block' if z == -1 else 'dirt' if z > -5 else rnd.choice(('stone',) * 9 + ('coal_ore', 'iron_ore', 'andesite', 'cobblestone')) if z > -17 else rnd.choice(('stone', 'stone', 'cobblestone')), **(dict(snowy='false') if z == -1 else {}))
        libre = lambda x, y: None if hueco(x, y) else abs(y - 1) > 9 + .10 * abs(x)                       # un pasillo despejado hacia el sol
        prado(M, rnd, libre, 48, 300, 2300, 34)
        for x in range(-3, 5):
            for y in range(-3, 5):
                if M.b.get((x, y, 0), ('',))[0] in ('short_grass', 'poppy', 'dandelion', 'cornflower', 'oxeye_daisy') and (abs(x - .5) < 2.6 and abs(y - .5) < 2.6): M.quita(x, y, 0)
        for x in range(3, 10):                                                  # sin nada delante de la camara
            for y in range(-1, 3): M.quita(x, y, 0)
        for x in range(20, 38): M.quita(x, 1, 0); M.quita(x, 2, 0)
        for x, y, n in ((-2, 2, 'poppy'), (-3, -1, 'dandelion'), (3, 3, 'oxeye_daisy'), (-2, -2, 'short_grass'), (3, -2, 'short_grass')): P(x, y, 0, n)
        E.cuesta = M.malla('cuesta'); E.grupos['cuesta'] = E.cuesta
        E.tapa = []                                                              # la grava que tapaba el pozo: cuatro bloques sueltos
        for k in range(4): N = Mundo(); N.pon(k % 2, k // 2, -1, 'gravel'); o = N.malla('tapa%d' % k); E.tapa.append(o); E.grupos['tapa%d' % k] = o
        # lo que llevabas encima, en el fondo
        E.cosas = vacio('cosas'); E.grupos['cosas'] = E.cosas
        for k, (n, x, y, g) in enumerate((('iron_sword', .7, .6, 20), ('bread', 1.35, 1.2, 80), ('bone', .6, 1.5, 140))): o = item('cosa%d' % k, 'item/' + n, E.cosas, .8, (8, 8), 0, .25); o.location = (x, y, FONDO + 1.25); o.rotation_euler = (rad(90), 0, rad(g))
        # gente
        E.s = bichos.Jugador(); E.p = bichos.Perro(); E.gente = dict(s=E.s, p=E.p)
        X = 2 * Q; E.par = [placa('parp%d' % k, 1.04, 1.04, mc.liso('parpado', (206, 200, 198), .9), E.p.j['cab'], (X, (c - 2) * Q + .5 * Q, .5 * Q), .1) for k, c in enumerate((1, 4))]
        # terrones que se desprenden del borde y caen contigo
        g = np.random.default_rng(7); n = 46; a = g.uniform(0, 6.283, n); E.tp = np.stack([1 + (.35 + .6 * g.uniform(0, 1, n)) * np.cos(a), 1 + (.35 + .6 * g.uniform(0, 1, n)) * np.sin(a), g.uniform(-1.5, .75, n)], 1); E.tp[:, 1] = 1 + np.sign(E.tp[:, 1] - 1) * (.42 + .56 * abs(E.tp[:, 1] - 1)); E.tt = g.choice((.05, .08, .12, .20), n, p=(.3, .35, .25, .1)); E.tg = g.uniform(-3, 3, (n, 3)); E.terron = fx.Cubos('terron', ['dirt', 'dirt', 'grass_block'] * 15 + ['dirt'], True, 3)
        E.polen = fx.Sprites('polen', ['generic_%d' % q for q in range(8)], 90, (255, 214, 150), 1.4); E.pr = g.uniform(0, 1, (90, 6)); E.sueltos += [E.terron, E.polen]

    def base(E, *a, **k): super().base(*a, **k); E.cierra(0); E.abre(0); E.cuesta.visible_shadow = True
    def cierra(E, k):
        """Parpadeo del perro."""
        for o in E.par: o.hide_render = k < .5
    def terrones(E, z=0., giro=0.):
        """z: cuanto han caido desde el borde; giro: cuanto han rodado."""
        P = E.tp.copy(); P[:, 2] += z; E.terron.pon(P, E.tt, E.tg * (1 + giro))
    def grava(E, z=0.):
        """z: cuanto ha caido la grava; cada bloque, a su ritmo."""
        for k, o in enumerate(E.tapa): o.location = (0, 0, z * (1, 1.10, 1.20, 1.05)[k])
    def motas(E, t, centro, radio=5., alto=3., deriva=.25):
        """Motas de polen a contraluz. Con t fija se quedan colgadas en el aire."""
        r = E.pr; P = np.array(centro, float) + np.stack([(r[:, 0] - .5) * 2 * radio + np.sin(t * .7 + 6 * r[:, 3]) * deriva, (r[:, 1] - .5) * 2 * radio + np.cos(t * .6 + 6 * r[:, 4]) * deriva, r[:, 2] * alto + .15 * np.sin(t + 6 * r[:, 5])], 1); E.polen.pon(E.cam, P, .018 + .03 * r[:, 3], (r[:, 4] * 3).astype(int))
