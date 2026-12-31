# Escenario del enderman: un prado al atardecer, la casa de tierra con bloques que se pueden robar, el creeper que explota y los que vienen despues.
import sys, os; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'historia-golem'))
import bpy, math, random, numpy as np
from mathutils import Vector
import mc, seres, mundo, bichos, efectos as fx
from mc import vacio, Mundo
from seres import Q, rad, placa
from bichos import tinte
from comun import *

# casa: por fuera x de -7 a -1 e y de -3 a 3; la puerta esta en y = 0 y su cara de fuera en x = 0
def pared(x, y, z): return (x in (-7, -1) or y in (-3, 3)) and 0 <= z < 3 and not (x == -1 and y == 0 and z < 2)
ROBA = [(-1, 1, 2), (-1, -2, 1), (-1, -2, 0), (-1, -1, 2), (-3, -3, 2), (-5, -3, 1), (-4, 3, 2), (-2, -2, 3), (-1, 0, 3), (-4, 1, 3), (-3, -1, 3), (-1, 2, 2), (-1, -2, 2), (-2, -3, 1), (-5, 0, 3), (-2, 2, 3),
        (-1, 0, 2), (-1, 1, 1), (-1, -1, 1), (-1, 1, 0), (-1, -1, 0), (-1, 1, 3), (-1, -1, 3), (-2, 0, 3), (-2, 1, 3), (-2, -1, 3)]          # los que se pueden sacar; los de la segunda linea son el centro de la fachada


class Prado(Escenario):
    def construye(E):
        rnd = random.Random(12); M = Mundo(); P = lambda *a, **k: M.pon(*a, **k)
        for x in range(-7, 0):
            for y in range(-3, 4):
                P(x, y, -1, 'oak_planks'); P(x, y, -2, 'dirt')
                for z in range(4):
                    if (pared(x, y, z) or z == 3) and (x, y, z) not in ROBA: P(x, y, z, 'dirt')
        P(-6, 2, 0, 'red_bed', facing='west', part='head', occupied='false'); P(-5, 2, 0, 'red_bed', facing='west', part='foot', occupied='false'); P(-6, -2, 0, 'crafting_table'); P(-5, -2, 0, 'furnace', facing='south', lit='true'); P(-6, 0, 1, 'wall_torch', facing='east'); P(0, 2, 1, 'wall_torch', facing='east')
        for x in range(0, 22):                                                  # senda pisada hasta la puerta
            for y in (0,) if x > 3 else (-1, 0, 1):
                if rnd.random() < .8: P(x, y, -1, 'dirt_path'); P(x, y, -2, 'dirt')
        for x, y in ((3, 5), (4, 5), (5, 5)): P(x, y, 0, 'oak_fence', **valla(east=str(x < 5).lower(), west=str(x > 3).lower()))
        libre = lambda x, y: None if -7 <= x < 0 and -3 <= y < 4 else not (-14 < x < 40 and abs(y) < 12 - .1 * max(0, x) or x >= 24 and abs(y) < 16)
        prado(M, rnd, libre, 46, 300, 1700, 32)
        for x in range(-1, 24):                                                # sin hierba alta donde pasa todo
            for y in range(-5, 7):
                if M.b.get((x, y, 0), ('',))[0] in ('short_grass', 'poppy', 'dandelion', 'cornflower', 'oxeye_daisy') and (abs(y) < 3 or rnd.random() < .7): M.quita(x, y, 0)
        E.mundo = M.malla('mundo'); E.grupos['mundo'] = E.mundo
        E.quita = [bloque('q%d' % k, {(0, 0, 0): ('dirt', {})}, vacio('quita%d' % k), (-.5, -.5, -.5)).parent for k in range(len(ROBA))]; E.grupos.update({o.name: o for o in E.quita})
        E.puerta = vacio('puerta'); p = dict(facing='west', hinge='right', open='false', powered='false'); bloque('hoja', {(-1, 0, 0): ('oak_door', dict(half='lower', **p)), (-1, 0, 1): ('oak_door', dict(half='upper', **p))}, E.puerta); E.grupos['puerta'] = E.puerta
        # gente; cada enderman lleva su bloque de tierra en las manos
        E.e = [bichos.Enderman('e%d' % k) for k in range(7)]; E.s = bichos.Jugador(); E.c = bichos.tenir(bichos.Creeper()); E.gente = {'e%d' % k: o for k, o in enumerate(E.e)}; E.gente.update(s=E.s, c=E.c)
        E.lleva = [bloque('lleva%d' % k, {(0, 0, 0): ('dirt', {})}, o.j['tor'], (.38, -.36, -.30)) for k, o in enumerate(E.e)]
        for o in E.lleva: o.scale = (.72,) * 3
        cab, X = E.s.j['cab'], 4 * Q; bo = mc.liso('sonrisa', (30, 14, 12), .9); E.son = [placa('son%d' % k, w, .8, bo, cab, (X, y * Q, z * Q), .14) for k, (w, y, z) in enumerate(((3.2, 0, 1.2), (1, -2, 2.0), (1, 2, 2.0)))]
        # la explosion del creeper
        g = np.random.default_rng(5); n = 170; an = g.uniform(0, 2 * math.pi, n); ra = 1.7 * np.sqrt(g.uniform(.03, 1, n)); T = ['grass_block', 'dirt', 'dirt', 'dirt_path']
        E.salta = fx.Estallido('salta', [T[i % 4] for i in range(n)], np.stack([ra * np.cos(an), ra * np.sin(an), g.uniform(0, .8, n)], 1), np.stack([np.cos(an) * g.uniform(1, 6, n), np.sin(an) * g.uniform(1, 6, n), g.uniform(2, 9, n)], 1), g.choice((.62, .36, .2), n, p=(.25, .35, .4)), 5, 15., suelo=0., giro=6.)
        m = 40; an = g.uniform(0, 2 * math.pi, m); E.nube = fx.Polvo('nube', m, np.stack([np.cos(an), np.sin(an), g.uniform(0, 1.6, m)], 1), np.stack([np.cos(an) * g.uniform(.5, 5, m), np.sin(an) * g.uniform(.5, 5, m), g.uniform(.6, 4, m)], 1), 2.3, 1.7, (190, 176, 166), 7, .7, .10, None, .7)
        m = 11; an = g.uniform(0, 2 * math.pi, m); E.bola = fx.Polvo('bola', m, np.stack([1.1 * np.cos(an), 1.1 * np.sin(an), g.uniform(.3, 2, m)], 1), np.zeros((m, 3)), 3.3, .55, (255, 214, 160), 9, 1., 5., ['explosion_%d' % q for q in range(16)], 0)
        E.tierra = [fx.Estallido('tierra%d' % k, ['dirt'] * 22, np.zeros((22, 3)), np.stack([g.uniform(-1.6, 1.2, 22), g.uniform(-1.2, 1.2, 22), g.uniform(-.4, 1.8, 22)], 1), g.uniform(.04, .11, 22), 15 + k, 10., True, None, 8., 1.1) for k in range(4)]
        E.mota = fx.Sprites('mota', ['generic_%d' % q for q in range(8)], 120, (190, 60, 255), 2.2); E.mr = g.uniform(0, 1, (120, 5)); E.sueltos = [E.salta.c, E.nube.s, E.bola.s, E.mota] + [q.c for q in E.tierra]

    def plano(E, amb, gente=(), ver=(), k=.0, sol=(14, 9)):
        """Todo el prado con la casa entera. k: cuanto ha caido ya la noche."""
        E.base(amb, ('mundo', 'puerta', 'nubes', 'solp') + tuple('quita%d' % j for j in range(len(ROBA))) + tuple(ver), gente); E.k, E.sl = k, sol; ambiente(E, amb, 'noche', k, sol)
        for o, p in zip(E.quita, ROBA): o.location = Vector(p) + Vector((.5, .5, .5)); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
        for o in E.lleva + E.son: o.hide_render = True
        tinte(E.c); E.c.raiz.scale = (1, 1, 1); E.abre(0); E.s.raiz.rotation_euler = (0, 0, 0)
    def abre(E, g): E.puerta.rotation_euler = (0, 0, rad(g))              # hacia dentro
    def lumbre(E, t, k=1.):
        """La antorcha de dentro y la de la puerta."""
        bombilla(E.b1, (-5.0, .5, 1.9), 150 * k * llama(t), (255, 176, 96)); bombilla(E.b3, (.45, 2.5, 1.95), 30 * k * llama(t, 2)); E.astro(E.solp, *E.sl)
    def roba(E, j, k):
        """El bloque j sale hacia fuera y desaparece; k: 0 en su sitio, 1 fuera."""
        o = E.quita[j]; p = Vector(ROBA[j]) + Vector((.5, .5, .5)); f = Vector((p.x + 3.5, p.y, 1.6 if p.z > 3 else .1)).normalized(); o.location = p + f * 1.2 * k; o.scale = (max(.02, 1 - .5 * k),) * 3; o.rotation_euler = (.5 * k, .4 * k, 0)
        for x in o.children: x.hide_render = k >= 1
    def sonrie(E, si=True):
        for o in E.son: o.hide_render = not si
        E.s.boca.hide_render = si or E.s.boca.hide_render
    def tiembla(E, o, t, x, y, giro, k=.02, z=0.):
        """Cuando lo miras se queda en el sitio, temblando, como en el juego."""
        r = temblor(t, k, x); o.en(x + r.x, y + r.y, z, giro)
    def motas(E, t, donde, rad_=.7, alto=2.9):
        """Las particulas moradas que lo rodean. donde: una o varias posiciones."""
        D = np.array(donde, float).reshape(-1, 3); r = E.mr; n = len(r); j = np.arange(n) % len(D); q = (r[:, 3] + t * (.5 + .5 * r[:, 4])) % 1; a = 6.283 * r[:, 0]; R = rad_ * (.35 + .9 * r[:, 1]) * (1 - .45 * q)
        P = D[j] + np.stack([R * np.cos(a), R * np.sin(a), alto * r[:, 2] - .4 * q], 1); E.mota.pon(E.cam, P, .085 * np.sin(math.pi * q), (q * 7).astype(int))
    def estalla(E, t, donde):
        """El creeper revienta en `donde`."""
        for o in (E.salta.c.o, E.nube.s.o, E.bola.s.o): o.location = donde
        E.salta.en(t); E.nube.en(E.cam, t); E.bola.en(E.cam, t); g = golpe(t, 0, .4); E.b4.location = Vector(donde) + Vector((0, 0, 1.3)); E.b4.data.energy = 5200 * g; E.b4.data.color = lin((255, 150, 70)); E.b4.data.shadow_soft_size = .8; return g
