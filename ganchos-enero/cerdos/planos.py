# En esta aldea los cerdos tienen personas. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import cerdos
from comun import *
import comun
from cerdos import Q, rad, ET, EC

FRASES = ["In this village, the pigs keep the people.", "And yours just brought the saddle.", "He's got a carrot on a stick. And it works.", "He feeds you. He scratches your head. He calls you Kevin.", "And on market day, he sells you. For nine carrots.", "Nine.", "So you cry all night, in a stranger's barn.", "And then, somebody opens the gate.", "It's your pig. And he paid ten.", "And that's when you remember. You had a pig once.", "And you sold him for nine.", "So in the morning, you bring the saddle yourself."]
PAUSA = [.15, .35, .3, .3, .3, .45, .3, .35, .75, .3, .45, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 8), (9, 10), (11, 11)]
ENTRA, PLANOS, NP = [], {}, 0
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .55)
construir = cerdos.Cerdos
CAL, FRI, ALB, LUN = (255, 226, 190), (190, 214, 255), (255, 190, 130), (196, 216, 255)
CALLE = ('mundo', 'casas', 'puertas', 'hoja', 'nubes'); ZAN = tuple('zan%d' % k for k in range(10)); LAG = tuple('lag%d' % k for k in range(8)); DENTRO = ('establo', 'farol') + LAG


def plano(entra, amb, ver, gente, collar='', lloro=False):
    def h(m):
        global NP; NP += 1; ENTRA.append(entra)
        def f(E, t, d): m(E, t, d); m(E, t, d)                                   # dos pasadas: lo que mira a la camara usa la de este fotograma
        PLANOS['p%02d' % NP] = (lambda E: E.base(amb, ver, gente, collar, lloro), f); return m
    return h
def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def noche(E, t, c, k=1., far=(-3.2, 2.4, 2.1)):
    """El establo de noche: luna fria de frente, farol calido y contra."""
    x, y, z = ET.x + c[0], ET.y + c[1], ET.z + c[2]; foco(E.k1, (x + 2.6, y + 2.4, z + 3.), (x, y, z), 190 * k, LUN, 1.4); foco(E.k2, (x + 2.4, y - 2.6, z + 1.2), (x, y, z), 70 * k, FRI, 1.8); foco(E.k3, (x - 1.8, y + .5, z + 2.6), (x, y, z), 130 * k, CAL, .8); E.far.location = (ET.x + far[0], ET.y + far[1], ET.z + far[2]); bombilla(E.b1, (ET.x + far[0] + .25, ET.y + far[1], ET.z + far[2] + .3), 70 * llama(t), (255, 170, 90))
def es(x, y, z=0): return (ET.x + x, ET.y + y, ET.z + z)


# ==================== la regla ====================
@plano(0, 'dia', CALLE, 'sckfp', 'sfp')
def m(E, t, d):
    """Tu cerdo, con su sombrero, te saca a pasear a cuatro patas con correa. Detras, otra cerda con dos vecinos."""
    f = t * 11; x = -.55 + .62 * t; c = E.c; c.depie(x - .15, .62, -4, cu=4, paso=f, D=(28 + 5 * math.sin(f), 20), I=(12 + 24 * math.sin(f), 10), cab=(6 + 3 * math.sin(f), -16, 3 * math.sin(f)), bote=.05 * abs(math.cos(f))); c.cara(boca=.45, parp=.25, mira=-.5); s = E.gatea('s', x - .55, -.42, 0, f * 1.15, .8, cab=(-6 + 4 * math.sin(f), 5 * math.sin(f / 2))); s.cara(susto=.55, pena=.7, boca=.35); E.cuerda('s', E.mano(c, 'D'), .14)
    k = E.k; k.depie(-3.3 + .5 * t, -.2, 4, paso=f * .9 + 1, D=(40, 24), I=(40, 24), cab=(0, 14 * math.sin(t * 3)), bote=.04 * abs(math.cos(f * .9 + 1))); k.cara(boca=.3)
    for n, y, q in (('f', -1.25, 0), ('p', 1.25, 2)): v = E.gatea(n, -3.35 + .5 * t, y, 0, f + q, .8, cab=(-4, 8 * math.sin(t * 4 + q))); v.cara(susto=.5, pena=.6); E.cuerda(n, E.mano(k, 'D' if y < 0 else 'I'), .2)
    luz3(E, (x - .2, 0), 1.25, 1.1, h=1.1); q = su(t / d); E.mira((x + me(4.3, 4.0, q), me(.55, .2, q), me(1.15, 1.05, q)), (x - .2, .06, me(1.02, 1.05, q)), 24, me(-3, 2, q))
@plano((0, 1.0, 0), 'dia', CALLE, 'rfpbk', 'fpb')
def m(E, t, d):
    """La calle desde arriba: el cerdo de la chistera pasea a tres vecinos a la vez; uno tira hacia una flor."""
    f = t * 10; r = E.r; x = -.9 + .5 * t; r.depie(x, 0, 0, cu=-4, paso=f, D=(50, 30), I=(50, 30), cab=(-4, 0, 2 * math.sin(f)), bote=.04 * abs(math.cos(f))); r.cara(parp=.45, boca=.2); u = math.sin(t * 15)
    for n, dx, y, g, h in (('f', .75, -1.0, -18, 'D'), ('p', .95, .95, 16, 'I'), ('b', -.1, 1.75, 62, 'I')): v = E.gatea(n, x + dx, y, g, f * 1.2 + y, .9 if n != 'b' else .5, cab=(20 if n == 'b' else -6, 6 * u if n == 'b' else 0)); v.cara(susto=.3, pena=.4, boca=.4 * (n != 'b')); E.cuerda(n, E.mano(r, h), .05 if n == 'b' else .14)
    E.k.depie(-3.6 - .5 * t, -1.3, 180, paso=f + 1); luz3(E, (x + .4, .2), 1.3, 1.3, h=.9); q = su(t / d); E.mira((x + me(6.6, 6.0, q), me(-.9, -.3, q), me(3.1, 2.7, q)), (x + .25, .32, me(.72, .80, q)), 23, me(4, -2, q))
@plano(1, 'dia', CALLE + ('montura',), 'sc', 's')
def m(E, t, d):
    """Sale de la casa con una silla de montar en alto. Tu miras la silla y luego a la camara."""
    k = en(t, .0, .35); w = math.sin(t * 9); c = E.c; c.depie(me(-1.3, -.75, k), .42, -10, paso=t * 11 * (t < .36), D=(me(60, 148, k), 12), I=(me(60, 148, k), 12), cab=(-6, -8, 4 * w)); c.cara(boca=.8, susto=.25); bpy.context.view_layer.update(); a, b = E.mano(c, 'D'), E.mano(c, 'I'); E.mon.location = (a + b) / 2 + Vector((0, 0, .34)); E.mon.rotation_euler = (rad(6 * w), rad(-12), rad(90)); E.mon.scale = (1.15,) * 3
    u = en(t, .25, .55); v = en(t, .72, .95); s = E.gatea('s', -.35, -.62, me(-4, 8, u), 0, 0, cab=(me(-4, -26, u) + 22 * v, me(0, 62, u) - 66 * v, me(0, 10, u) - 10 * v)); s.cara(susto=.3 + .6 * u - .3 * v, pena=.7 * v, mira=.6 * u * (1 - v), boca=.3 * u * (1 - v)); luz3(E, (-.3, 0), 1.2, 1., h=1.3); q = su(t / d); E.mira((me(4.0, 3.5, q), me(-.3, .1, q), me(1.05, 1.12, q)), (-.3, -.05, me(1.22, 1.20, q)), 24, me(3, -2, q))
@plano((1, 1.15, 0), 'dia', CALLE + ('montura',), 'sc', 's')
def m(E, t, d):
    """Cataplum: la silla en la espalda. Se te doblan brazos y piernas, y vuelves a subir."""
    t0 = .12; h = math.exp(-max(0, t - t0) / .16) * (t > t0); s = E.gatea('s', -.5, 0, 24, 0, 0, z=-.20 * h, cab=(-10 + 26 * h, -22, 0), musI=(94 + 34 * h, 12), musD=(94 + 34 * h, 12), panI=-70 * h, panD=-70 * h, braI=(94 - 30 * h, 14), braD=(94 - 30 * h, 14), antI=6 + 60 * h, antD=6 + 60 * h); s.cara(susto=.4 + .6 * h, pena=.5, boca=.3 + .6 * h, parp=.0); E.ensilla(); z = 1.5 * max(0, 1 - t / t0) ** 1.; E.mon.location.x -= z; c = E.c; c.depie(-.55, .95, -50, cu=14 * en(t, 0, .12), D=(me(140, 52, en(t, 0, t0)), 8), I=(me(140, 52, en(t, 0, t0)), 8), cab=(16, -4)); c.cara(boca=.7, parp=.3)
    if t > t0: E.nube_de((t - t0) * 1.5, (-.9, -.1, .02), .55, 1.6)
    j = math.exp(-max(0, t - t0) / .1) * (t > t0); luz3(E, (-.3, 0), 1.25, 1., h=1.); q = su(t / d); E.mira((3.6, me(-1.1, -.7, q), 1.15 + .05 * j * math.sin(t * 70)), (-.2, .12, 1.02), 24, me(-4, -1, q) + 2 * j * math.sin(t * 60))

# ==================== la zanahoria ====================
def _monta(E, x, y, t, f, k=1., al=8., g=0, cu=4, mece=14., cab=(-4, 0), **p):
    """El cerdo encima de ti con la cana; f: fase de tu trote."""
    s = E.gatea('s', x, y, g, f, k, cab=cab, **p); E.ensilla(); a = rad(g); z = .035 * abs(math.cos(f)) * k; E.c.sienta(x + .30 * math.cos(a), y + .30 * math.sin(a), 1.02 + z + .05 * abs(math.sin(f)) * k, g, cu, D=(66 + 3 * math.sin(f), -6), I=(38, 10), cab=(4 + 3 * math.sin(f) * k, 0), cae=-34); E.pesca(E.c, t, al, mece); return s
@plano(2, 'dia', CALLE + ('montura', 'cana'), 'sc', 's')
def m(E, t, d):
    """Encima de ti, con una zanahoria colgando de una cana. Te plantas: no piensas moverte. Pero los ojos se te van."""
    w = math.sin(t * 5); s = _monta(E, -1.15, 0, t, 0, 0, 7 + 2 * w, 0, 4, 20, cab=(-16, 9 * math.sin(t * 6))); s.cara(enfado=1 - en(t, .5, .8), susto=.8 * en(t, .55, .85), boca=.5 * en(t, .8, 1.1), mira=.8 * math.sin(t * 6)); E.c.cara(boca=.5, parp=.3); luz3(E, (-.5, 0), 1.25, 1.1, h=1.2); q = su(t / d); E.mira((me(4.3, 3.9, q), me(1.3, .9, q), 1.3), (-.35, .0, 1.30), 24, me(3, -2, q))
@plano((2, 1.55, 0), 'dia', CALLE + ('montura', 'cana'), 'scfkb', 's')
def m(E, t, d):
    """Y funciona: a galope por la calle detras de la zanahoria, con la boca abierta. Los demas se apartan."""
    v = 4.2; x = -3.4 + v * t; f = t * 21; s = _monta(E, x, 0, t, f, 1.25, 9, 0, 12, 24, cab=(-18, 6 * math.sin(t * 9))); s.cara(susto=1, boca=1); E.c.cara(boca=.9, parp=.2); E.c.j['p3'].rotation_euler = (0, rad(-60 - 20 * math.sin(t * 14)), 0); k = en(t, .1, .4)
    for n, y, g in (('f', -1.3, 30), ('b', 1.5, -30)): o = E.gente[n]; o.en(-.9, y + (.35 * k) * (1 if y > 0 else -1), .12 * math.sin(math.pi * k), g); o.pose(braI=(150 * k, 20), braD=(150 * k, 20), antI=10, antD=10, tor=(-10 * k, 0)); o.cara(susto=1, boca=.8)
    E.nube_de((t * 2) % .9, (x - 1.0, .1, .02), .5, 1.); luz3(E, (x + .3, 0), 1.25, 1.2, h=1.2); E.mira((x + 4.5, .9, 1.2 + .04 * math.sin(t * 42)), (x + .55, 0, 1.28), 24, 3 * math.sin(t * 10)); E.k.ver(False)

# ==================== Kevin ====================
@plano(3, 'dia', CALLE + ('comedero',) + ZAN[:4], 'sc', 's')
def m(E, t, d):
    """Te echa zanahorias en el comedero; tu masticas una a dos carrillos."""
    w = math.sin(t * 20); E.com.location = (.55, -.1, -.0625); E.com.rotation_euler = (0, 0, rad(4)); s = E.gatea('s', -1.0, -.1, 0, 0, 0, cu=104, cab=(14 + 7 * w, 0)); s.cara(boca=.5 + .5 * w, parp=.3, susto=.2); bpy.context.view_layer.update(); z = E.zan[0]; z.location = s.j['cab'].matrix_world @ Vector((5.5 * Q, .4 * Q, 1.4 * Q)); z.rotation_euler = (rad(90 + 10 * w), rad(20), rad(70)); z.scale = (1.3,) * 3
    c = E.c; c.depie(-.35, 1.05, -42, cu=12, D=(64 + 8 * math.sin(t * 9), -4), I=(20, 14), cab=(14, -4)); c.cara(boca=.4, parp=.5); h = E.mano(c, 'D')
    for i in (1, 2, 3): u = (t * 1.7 + i / 3) % 1; E.zan[i].location = (me(h.x + .05, .62, u), me(h.y - .05, -.05 + .2 * (i - 2), u), me(h.z, .30, u * u)); E.zan[i].rotation_euler = (rad(300 * u), rad(200 * u + 90 * i), 0); E.zan[i].scale = (1.3,) * 3
    luz3(E, (-.1, 0), 1.2, 1., h=.9); q = su(t / d); E.mira((me(3.7, 3.3, q), me(-.9, -.5, q), me(1.35, 1.25, q)), (-.15, .25, .86), 24, me(-3, 2, q))
@plano((3, .95, 0), 'dia', CALLE, 'sc', 's')
def m(E, t, d):
    """Te rasca la cabeza. Cierras los ojos y la pierna te va sola, como a un perro."""
    w = math.sin(t * 24); r = math.sin(t * 31); s = E.gatea('s', -.75, -.1, 10, 0, 0, cab=(-8 + 2 * w, 10, 14 + 3 * w), musI=(94 - 30 + 24 * r, 46), panI=-70 + 30 * r); s.cara(parp=1, boca=.7); c = E.c; c.depie(-.25, .95, -74, cu=16, D=(84 + 6 * w, 4), I=(16, 16), cab=(20, 4 * math.sin(t * 5))); c.cara(boca=.45, parp=.4); h = E.mano(c, 'D'); bpy.context.view_layer.update(); p = s.j['cab'].matrix_world @ Vector((0, 1.5 * Q * w, 8.4 * Q)); c.raiz.location += Vector((p.x - h.x, p.y - h.y, 0)); luz3(E, (-.3, .1), 1.2, 1., h=1.); q = su(t / d); E.mira((me(3.4, 3.0, q), me(-.9, -.5, q), me(1.25, 1.2, q)), (-.25, .22, 1.04), 24, me(3, -3, q))
@plano((3, 2.05, 0), 'dia', CALLE + ('kevin',), 'sc', 's')
def m(E, t, d):
    """KEVIN, en la etiqueta que flota encima de tu cabeza. Miras a la camara sin decir nada."""
    k = sal((t - .22) / .25); s = E.gatea('s', -.9, -.05, 0, 0, 0, cab=(-4, 0)); pa = float(abs(t - .78) < .08); s.cara(parp=max(.35, pa), pena=.15, mira=0); p = E.sobre(s, .36); E.encara(E.kev, p, max(.01, .62 * k * (1 + .2 * golpe(t, .25, .2)))); c = E.c; c.depie(-1.5, .95, -20, D=(20, 10), I=(me(20, 96, en(t, .1, .35)), -14), cab=(4, -18)); c.cara(boca=.7, parp=.6); luz3(E, (-.3, 0), 1.2, .95, h=1.1); q = su(t / d); E.mira((me(3.2, 2.5, q), me(.35, .05, q), me(1.1, 1.12, q)), (0, .03, me(1.12, 1.14, q)), 24, me(-2, 1, q))

# ==================== el mercado ====================
@plano(4, 'dia', CALLE + ('mercado', 'car9', 'car4', 'car6'), 'sfbcrk', 'sfb')
def m(E, t, d):
    """Dia de mercado: tres personas en la tarima con su precio al cuello; los cerdos miran y senalan."""
    for n, y, v, g in (('f', -1.12, E.ca4, 6), ('s', 0, E.ca9, 0), ('b', 1.12, E.ca6, -6)): s = E.gatea(n, -3.75, y, g, 0, 0, z=.5625, cab=(-8 if n == 's' else 6, 14 * math.sin(t * 3 + y))); s.cara(pena=.8, susto=.5, boca=.0); bpy.context.view_layer.update(); p = s.j['tor'].matrix_world @ Vector((3.5 * Q, 0, 12 * Q)); v.location = (p.x + .26 if n == 's' else p.x + .22, p.y, p.z - .46); v.rotation_euler = (rad(5 * math.sin(t * 5 + y)), 0, rad(g))
    r, c, k = E.r, E.c, E.k; u = en(t, .15, .45); r.depie(-1.0, 1.28, 158, D=(me(14, 92, u), -6), I=(20, 14), cab=(-6, 10)); r.cara(); c.depie(-1.1, -1.32, 150, D=(20, 10), I=(20 + 60 * abs(math.sin(t * 8)), 6), cab=(-8, 20 * math.sin(t * 4))); k.depie(-3.0, 2.35, -100, D=(12, 10), I=(12, 10), cab=(-6, 14 * math.sin(t * 5)), bote=.08 * abs(math.sin(t * 9))); luz3(E, (-2.6, 0), 1.2, 1.5, h=1.3); q = su(t / d); E.mira((me(4.2, 3.5, q), me(.6, .2, q), me(3.3, 3.0, q)), (-3.0, .0, me(1.16, 1.18, q)), 24, me(4, -2, q))
@plano((4, 1.45, 0), 'dia', CALLE + ('mercado', 'car9') + ZAN, 'scr', 's')
def m(E, t, d):
    """El de la chistera deja caer zanahorias, una a una, en los brazos de tu cerdo. Tu, en medio, las cuentas."""
    c, r = E.c, E.r; y0 = .92; r.depie(-.55, -y0, 48, cu=6, D=(20, 10), I=(74 + 5 * math.sin(t * 22), -10), cab=(8, 6)); r.cara(parp=.5); c.depie(-.55, y0, -48, cu=-4, D=(62, -12), I=(62, -12), cab=(16, -4)); c.cara(susto=.7, boca=.8); a, b = E.mano(r, 'I'), (E.mano(c, 'D') + E.mano(c, 'I')) / 2
    for i in range(9):
        z = E.zan[i]; u = (t - .02 - .115 * i) / .26; q = Vector((b.x + .10 + .05 * ((i * 5) % 3 - 1), b.y - .05 + .10 * (i % 3 - 1), b.z + .05 + .075 * (i // 3)))
        if u < 0: z.location = (0, 0, -60)
        elif u < 1: z.location = Vector(a).lerp(q, u) + Vector((0, 0, 1.5 * u * (1 - u))); z.rotation_euler = (rad(360 * u), rad(30), 0)
        else: z.location = q; z.rotation_euler = (rad(90), rad(8 * (i % 3) - 8), rad(20 * (i % 3) + 70))
        z.scale = (1.25,) * 3
    s = E.gatea('s', -1.75, 0, 0, 0, 0, cab=(-16, -20 * math.cos(max(0, t) * 12))); s.cara(susto=.9, pena=.6, boca=.3); bpy.context.view_layer.update(); p = s.j['tor'].matrix_world @ Vector((3.5 * Q, 0, 12 * Q)); E.ca9.location = (p.x + .3, p.y, p.z - .44); luz3(E, (-.5, 0), 1.25, 1.1, h=1.2); q = su(t / d); E.mira((me(4.3, 3.8, q), me(-.3, .2, q), me(1.4, 1.35, q)), (-.6, 0, me(1.18, 1.20, q)), 24, me(-3, 2, q))
@plano(5, 'dia', CALLE + ('nueve',), 's', 's')
def m(E, t, d):
    """«Nueve.» Tu cara, de cerca, con un 9 enorme encima."""
    k = sal((t - .05) / .2); s = E.gatea('s', -1.2, 0, 0, 0, 0, cab=(-6 + 4 * en(t, .3, .6), 0, me(0, 9, en(t, .25, .5)))); s.cara(susto=.35, enfado=.0, pena=.3, boca=.0, parp=max(.15, float(abs(t - .55) < .07))); E.encara(E.n9, E.sobre(s, .48), .46 * k * (1 + .25 * golpe(t, .06, .25))); luz3(E, (-.3, 0), 1.1, .85, h=1.); q = su(t / d); E.mira((me(2.3, 1.75, q), me(-.2, .05, q), 1.02), (-.15, 0, me(1.16, 1.18, q)), 24, me(2, -1, q))

# ==================== la noche ====================
@plano(6, 'noche', DENTRO, 's', 's', True)
def m(E, t, d):
    """Lloras a chorros, en la paja."""
    w = math.sin(t * 13); s = E.s; s.en(*es(.3, 0, .06), 0); s.pose(alto=-9.6, musI=(84, 16), panI=-20, musD=(84, 16), panD=-20, tor=(16 + 3 * w, 0), cab=(-26 + 4 * w, 5 * math.sin(t * 3)), braI=(44, -10), antI=50, braD=(44, -10), antD=50); s.cara(parp=.75, pena=1, boca=.9 + .1 * w); E.llora(t, .8); noche(E, t, (.3, 0, .8), 1.); q = su(t / d); E.mira(es(me(3.0, 2.4, q), me(.5, .15, q), me(.95, .92, q)), es(.3, 0, me(.88, .92, q)), 24, me(-3, 2, q))
@plano((6, 1.3, 0), 'noche', DENTRO, 'sfb', 'sfb', True)
def m(E, t, d):
    """El establo entero: otros dos duermen hechos un ovillo; uno abre un ojo y te manda callar."""
    w = math.sin(t * 11); s = E.s; s.en(*es(-.6, -.15, .06), 8); s.pose(alto=-9.6, musI=(84, 16), panI=-20, musD=(84, 16), panD=-20, tor=(16 + 3 * w, 0), cab=(-20 + 4 * w, 0), braI=(44, -10), antI=50, braD=(44, -10), antD=50); s.cara(parp=.8, pena=1, boca=.9); E.llora(t, .75)
    f = E.f; k = en(t, .25, .5); f.en(*es(.5, 1.45, .10), -32); f.pose(alto=-9.4, musI=(86, 14), musD=(86, 14), tor=(12 - 8 * k, 0), cab=(34 - 34 * k, 26 * k, 10), braD=(20, 4), antD=40, braI=(20 + 60 * k, -22), antI=30 + 66 * k); f.cara(parp=1 - .8 * k, enfado=.9 * k, boca=.25 * k); b = E.b; u = math.sin(t * 2.6); b.en(*es(.2, -1.75, .22), 20); b.pose(cuerpo=-84, tor=(4 * u, 0), cab=(6, 30), braI=(10, 20), braD=(30, 10), antD=60, musI=(8, 8), musD=(20, 8)); b.cara(parp=1, boca=.5 + .3 * u); noche(E, t, (0, 0, .8), 1.25, (-3.4, 2.5, 2.1)); q = su(t / d); E.mira(es(me(4.5, 4.0, q), me(-.7, -.2, q), me(1.75, 1.55, q)), es(-.3, 0, me(.82, .84, q)), 24, me(3, -2, q))
def _abre(E, k): E.ver_.rotation_euler = (0, 0, rad(-100 * k)); E.ver2.rotation_euler = (0, 0, rad(100 * k))
@plano(7, 'noche', DENTRO, 'sc', 's', True)
def m(E, t, d):
    """La verja del fondo se abre y entra un haz de luz: una silueta con sombrero. Tu te giras."""
    k = en(t, .15, .6); _abre(E, k); c = E.c; c.en(0, 0, 0, 0); c.depie(ET.x - 5.6, ET.y, 0, z=ET.z, D=(14, 12), I=(40, 8), cab=(0, 0)); c.cara(pena=.6); u = en(t, .3, .65); s = E.s; s.en(*es(-.1, -.80, .06), me(0, 30, u)); s.pose(alto=-9.6, musI=(84, 16), panI=-20, musD=(84, 16), panD=-20, tor=(16 * (1 - u), 50 * u), cab=(-10, 66 * u), braI=(30, 6), antI=40, braD=(30, 6), antD=40); s.cara(parp=.5 * (1 - u), susto=.8 * u, pena=.8, boca=.4); noche(E, t, (.2, -.6, .8), .8, (-3.4, 2.5, 2.1)); foco(E.k4, es(-7.4, 0, 3.4), es(-1, -.2, .2), 900 * k, (255, 214, 150), .7); q = su(t / d); E.mira(es(me(3.9, 3.3, q), me(.9, .5, q), me(1.35, 1.3, q)), es(-1.6, -.25, me(1.0, 1.06, q)), 24, me(-3, 2, q))

# ==================== pago diez ====================
@plano(8, 'noche', DENTRO, 'sc', 's', True)
def m(E, t, d):
    """Es tu cerdo, sin aliento, con las patas abiertas."""
    w = math.sin(t * 15); k = en(t, .1, .45); _abre(E, 1); c = E.c; c.en(0, 0, 0, 0); c.depie(ET.x + me(-2.6, -1.3, k), ET.y + .1, -4, z=ET.z, paso=t * 13 * (t < .45), cu=6, D=(34 + 4 * w, 62), I=(34 - 4 * w, 62), cab=(2 + 3 * w, 0, 5)); c.cara(pena=1, boca=.45 + .3 * w, susto=.35); noche(E, t, (-1.2, 0, 1.2), 1.15, (-3.4, 2.5, 2.1)); foco(E.k4, es(-6.5, 0, 3.4), es(-1, 0, 1.2), 700, (255, 214, 150), .7); s = E.s; s.en(*es(.9, -1.0, .06), 150); s.pose(alto=-9.6, musI=(84, 16), musD=(84, 16), cab=(-16, 6)); s.cara(); q = su(t / d); E.mira(es(me(2.6, 2.0, q), me(.5, .25, q), me(1.35, 1.45, q)), es(-1.3, 0, me(1.38, 1.46, q)), 24, me(-3, 1, q))
@plano((8, .95, 0), 'noche', DENTRO + ZAN + ('diez',), 'cr')
def m(E, t, d):
    """Le vuelca al de la chistera diez zanahorias encima. Un 10 enorme."""
    _abre(E, 1); r, c = E.r, E.c; r.en(0, 0, 0, 0); r.depie(ET.x - .9, ET.y + .70, -24, z=ET.z, D=(60, -10), I=(60, -10), cab=(18, -10)); r.cara(susto=1, boca=.7); k = en(t, .0, .2); c.depie(ET.x - .7, ET.y - .76, 26, z=ET.z, cu=8, D=(me(150, 70, k), 4), I=(me(150, 70, k), 4), cab=(6, 20)); c.cara(enfado=.8, boca=.3); b = (E.mano(r, 'D') + E.mano(r, 'I')) / 2; a = (E.mano(c, 'D') + E.mano(c, 'I')) / 2
    for i in range(10):
        z = E.zan[i]; u = (t - .06 - .02 * i) / .28; q = Vector((b.x + .10 + .06 * ((i * 5) % 3 - 1), b.y - .02 + .10 * (i % 3 - 1), b.z + .04 + .075 * (i // 3)))
        if u < 0: z.location = a + Vector((.05 * (i % 3), .06 * (i % 4) - .1, .1 + .05 * (i // 4)))
        elif u < 1: z.location = (a + Vector((.05 * (i % 3), .06 * (i % 4) - .1, .1))).lerp(q, u) + Vector((0, 0, 1.3 * u * (1 - u)))
        else: z.location = q
        z.rotation_euler = (rad(360 * min(1, max(0, u)) + 90), rad(8 * (i % 3) - 8), rad(20 * (i % 3) + 70)); z.scale = (1.25,) * 3
    noche(E, t, (-.6, 0, 1.2), 1.2, (-3.4, 2.5, 2.1)); E.encara(E.n10, es(-.6, .05, 2.38), .40 * sal((t - .22) / .22) * (1 + .25 * golpe(t, .24, .25))); q = su(t / d); E.mira(es(me(3.2, 2.9, q), me(-.3, .0, q), 1.5), es(-.7, .0, 1.58), 24, me(3, -2, q))
def _abrazo(E, t, k=1., g=0., **p):
    """Abrazados, de rodillas los dos. g: giro del conjunto."""
    w = math.sin(t * 5); a = rad(g); s, c = E.s, E.c; P = lambda x, y: (ET.x + x * math.cos(a) - y * math.sin(a), ET.y + x * math.sin(a) + y * math.cos(a)); x, y = P(.34, -.22 - .25 * (1 - k)); s.en(x, y, ET.z + .06, 90 + g); s.pose(alto=-6, musI=(6, 6), panI=-92, musD=(6, 6), panD=-92, tor=(10 + 1.5 * w, 0), braI=(86 * k, 4), antI=40, braD=(86 * k, 4), antD=40, cab=(-6, me(0, -46, k), 10 * k)); x, y = P(-.16, .32 + .25 * (1 - k)); c.en(0, 0, 0, 0); c.depie(x, y, -90 + g, z=ET.z - .28, cu=10 + 1.5 * w, D=(84 * k, -4), I=(84 * k, -4), cab=(14, 30 * k, -8 * k))
@plano((8, .03), 'noche', DENTRO, 'sc', 's', True)
def m(E, t, d):
    """Y te abraza. Lloras en su hombro."""
    k = en(t, -.1, .22); _abre(E, 1); _abrazo(E, t, k); u = max(0, t - .12); bpy.context.view_layer.update(); p = E.paj.matrix_world.translation.copy(); r = E.paj.matrix_world.to_euler(); E.sombrero((p.x - .9 * min(u, .6), p.y + .55 * min(u, .6), max(ET.z - .18, p.z + 1.1 * u - 6.5 * u * u)), [math.degrees(v) for v in (r.x, r.y - 4.2 * min(u, .6), r.z)]) if u else None; E.s.cara(parp=1, pena=1, boca=.5); E.c.cara(parp=1, pena=.6, boca=.3); noche(E, t, (.1, 0, 1.), 1.1, (-3.4, 2.5, 2.1)); foco(E.k4, es(-6.5, 0, 3.4), es(-1, 0, 1.2), 700, (255, 214, 150), .7); q = su(t / d); E.mira(es(me(3.4, 3.0, q), me(-.5, -.1, q), 1.2), es(.1, .05, 1.16), 24, me(-3, 2, q))

# ==================== tu tuviste un cerdo ====================
@plano(9, 'noche', DENTRO, 'sc', 's')
def m(E, t, d):
    """Por encima de su hombro, tus ojos se abren de golpe."""
    k = en(t, .45, .7); _abre(E, 1); _abrazo(E, t, 1, -90); E.sombrero((0, 0, -60)); E.c.raiz.location.z -= .34; s = E.s; s.raiz.location.z += .06; s.cara(parp=1 - k, susto=.9 * k, pena=.4 + .5 * k, boca=.25 * k); s.j['cab'].rotation_euler = (0, rad(me(4, -10, k)), rad(me(-24, 0, k))); E.c.cara(parp=1); noche(E, t, (.1, 0, 1.1), 1., (-3.4, -2.9, 2.1)); q = su(t / d); E.mira(es(me(2.9, 2.2, q), me(.35, .2, q), 1.72), es(-.3, me(-.24, -.30, q), me(1.30, 1.36, q)), 24, me(4, -2, q))
@plano((9, 1.35, 0), 'ocaso', CALLE + ('montura', 'cana'), 'sq')
def m(E, t, d):
    """Hace tiempo, al reves: tu de pie, con la cana, y un cerdito con la silla puesta que trota feliz detras de la zanahoria."""
    f = t * 15; x = -.9 + .8 * t; q_ = E.q; w = math.sin(f); q_.en(x + .15, .35, .05 * abs(math.cos(f)), 0); q_.pose(p0=32 * w, p1=-32 * w, p2=-32 * w, p3=32 * w, cab=(-12 + 5 * w, 5 * w)); E.mon.parent = q_.j['tor']; E.mon.location = (-1 * Q, 0, 8.2 * Q); s = E.s; s.en(x - .75, -.55, 0, 8); anda(s, f * .6, 1., braD=(30 + 4 * w, 2), antD=40, cab=(8, 20)); s.cara(boca=.7, parp=.3); E.pesca(s, t, 16, 18); E.can.rotation_euler.z = rad(22); luz3(E, (x, 0), 1.2, 1.1, CAL, ALB, 1.1); q = su(t / d); E.mira((x + me(4.3, 3.9, q), me(-.4, .0, q), me(1.1, 1.05, q)), (x - .05, -.02, me(1.08, 1.06, q)), 24, me(-3, 2, q))
@plano(10, 'ocaso', CALLE + ZAN[:9] + ('nueve',), 'spq')
def m(E, t, d):
    """Y lo vendiste: el carnicero se lleva al cerdito de la cuerda; tu cuentas nueve zanahorias. El cerdito se vuelve a mirarte."""
    k = en(t, .5, .8); f = t * 10; w = math.sin(f); p = E.p; x = -1.3 - .55 * t; p.en(x - .9, .72, 0, 176); anda(p, f, .9, braI=(-20, 8), antI=10); q_ = E.q; q_.en(x, .55, 0, 180); q_.pose(p0=28 * w, p1=-28 * w, p2=-28 * w, p3=28 * w, cab=(-6, 74 * k)); bpy.context.view_layer.update(); E.tira(E.ria, E.mano(p, 'I'), q_.j['tor'].matrix_world @ Vector((6 * Q, 0, 6 * Q)), .1); s = E.s; s.en(.25, -.38, 0, 10); s.pose(braI=(38, -14), antI=44, braD=(38, -14), antD=44, cab=(20, 0), tor=(3, 0)); s.cara(boca=.55, parp=.25); b = (E.mano(s, 'D') + E.mano(s, 'I')) / 2
    for i in range(9): z = E.zan[i]; z.location = (b.x + .08 + .05 * ((i * 5) % 3 - 1), b.y + .09 * (i % 3 - 1), b.z + .07 + .075 * (i // 3)); z.rotation_euler = (rad(90), rad(8 * (i % 3) - 8), rad(20 * (i % 3) + 70)); z.scale = (1.25,) * 3
    E.encara(E.n9, (b.x + .1, b.y + .05, b.z + 1.22), .40 * sal((t - .75) / .2) * (1 + .25 * golpe(t, .78, .25))); luz3(E, (-.2, 0), 1.2, 1.1, CAL, ALB, 1.2); q = su(t / d); E.mira((me(4.1, 3.8, q), me(.5, .3, q), 1.5), (-.2, .02, 1.34), 24, me(3, -2, q))

# ==================== por la manana ====================
@plano(11, 'alba', CALLE + ('montura',), 's', 's')
def m(E, t, d):
    """Al amanecer vas a cuatro patas por la calle, con la silla en la boca."""
    f = t * 13; x = -2.2 + 1.25 * t; s = E.gatea('s', x, 0, 0, f, .9, cab=(-14 + 4 * math.sin(f), 5 * math.sin(f / 2))); s.cara(boca=.5, pena=.35, susto=.15); bpy.context.view_layer.update(); M = s.j['cab'].matrix_world; E.mon.location = M @ Vector((6.6 * Q, 0, -1.6 * Q)); E.mon.rotation_euler = (rad(4 * math.sin(f)), rad(20), rad(90)); E.mon.scale = (.95,) * 3; luz3(E, (x + .4, 0), 1.25, 1., CAL, ALB, 1.); q = su(t / d); E.mira((x + me(4.0, 3.6, q), me(.5, .2, q), me(.95, 1.0, q)), (x + .5, 0, me(1.0, 1.02, q)), 24, me(-3, 2, q))
@plano((11, 1.35, 0), 'alba', CALLE + ('montura',), 'sc', 's')
def m(E, t, d):
    """La dejas a sus pies. El cerdo la mira, te mira, y se le llenan los ojos."""
    k = en(t, .0, .25); u = en(t, .35, .65); s = E.gatea('s', -.95, -.75, 32, 0, 0, cu=94 + 8 * (1 - k), cab=(me(16, -20, u), me(0, 14, u))); s.cara(pena=.6, susto=.3 * u, boca=.3 * (1 - k)); E.mon.location = (.36, -.10, me(.52, .12, k)); E.mon.rotation_euler = (0, 0, rad(60)); E.mon.scale = (1.05,) * 3; c = E.c; c.depie(-.35, .66, -42, D=(14, 12), I=(me(14, 78, en(t, .7, 1.)), -8), cab=(me(30, 10, u), me(-10, -22, u), 6 * u)); c.cara(susto=.6 * u, pena=.8 * u, boca=.35 * u); luz3(E, (-.1, 0), 1.25, 1., CAL, ALB, 1.1); q = su(t / d); E.mira((me(4.2, 3.8, q), me(-.2, .1, q), me(1.25, 1.2, q)), (-.2, .0, me(1.02, 1.06, q)), 24, me(3, -2, q))
@plano((11, 2.2, 0), 'alba', CALLE + ('montura',), 'sc', 's')
def m(E, t, d):
    """Y a pasear, como al principio, pero el que lleva la correa en la mano sonrie, y tu tambien."""
    f = t * 11; x = -.85 + .62 * t; c = E.c; c.depie(x - .15, .62, -4, cu=4, paso=f, D=(28 + 5 * math.sin(f), 20), I=(12 + 24 * math.sin(f), 10), cab=(6 + 3 * math.sin(f), -16, 3 * math.sin(f)), bote=.05 * abs(math.cos(f))); c.cara(boca=.45, parp=.25, mira=-.5); s = E.gatea('s', x - .55, -.42, 0, f * 1.15, .8, cab=(-6 + 4 * math.sin(f), 5 * math.sin(f / 2))); s.cara(boca=.7, parp=.35); E.ensilla(); E.cuerda('s', E.mano(c, 'D'), .14); luz3(E, (x - .2, 0), 1.25, 1.1, CAL, ALB, 1.1); q = su(t / d); E.mira((x + me(4.4, 4.3, q), me(.3, .55, q), 1.15), (x - .2, .06, 1.02), 24, me(1, -3, q))
