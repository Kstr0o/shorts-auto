# En esta aldea tu abuelo lleva cuarenta anos cayendo. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import abuelo, comun
from comun import *
from abuelo import Q, rad, PO

FRASES = ["In this village, your grandpa has been falling for forty years.", "He fell down the well. And the bottom of the well is the sky.", "Every four seconds, there he goes. Hi, Grandpa.", "Grandma throws him soup. He throws back the bowl.", "But every lap, he falls a little faster.", "And today, he caught fire.", "So the whole village brings their beds. All of them.", "Three. Two. One.", "Feathers everywhere. And then, a hand.", "Grandma hugs him. Forty years.", "He looks at her. He looks at the well.", "And he says, one more."]
PAUSA = [.12, .30, .35, .35, .15, .45, .25, .40, .35, .40, .45, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11)]
ENTRA, PLANOS, NP = [], {}, 0
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .75)
construir = abuelo.Abuelo
CAL, FRI, NAR = (255, 232, 200), (196, 220, 255), (255, 140, 50)
CASA = ('aldea', 'pozo'); CAMAS = tuple('cama%d' % k for k in range(8))


def plano(entra, amb, ver, gente):
    def h(m):
        global NP; NP += 1; ENTRA.append(entra)
        def f(E, t, d): m(E, t, d); m(E, t, d)                                   # dos pasadas: lo que mira a la camara usa la de este fotograma
        PLANOS['p%02d' % NP] = (lambda E: E.base(amb, ver, gente), f); return m
    return h
def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    x, y, z = c; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def vivo(s, t, k=0, **p): w = math.sin(t * 2.3 + k); d = dict(braI=(6 + 3 * w, 5), antI=14, braD=(6 - 3 * w, 5), antD=14, tor=(0, 2 * w), cab=(2 * w, 0)); d.update(p); s.pose(**d)
def cabeza_abajo(E, t, z, x=0., y=0., g=-14, **p): a = E.a; w = math.sin(t * 21); a.raiz.location = (x, y, z); a.raiz.rotation_euler = (0, 0, rad(g)); d = dict(cuerpo=155, braI=(150 + 12 * w, 34), antI=18, braD=(150 - 12 * w, 34), antD=18, musI=(22 * w, 14), musD=(-22 * w, 14), cab=(-34, 0)); d.update(p); a.pose(**d); a.cara(boca=.8, susto=.2); return a
def cae(E, t, t0, v=12., z1=9.): u = t - t0; z = z1 - v * u - 3 * u * max(0, u); return z if u > 0 and z > -2.2 else (z1 + 30 if u <= 0 else -30)
def mira_caer(s, z, lado=0): k = max(-1., min(1., (z - 1.6) / 4)); return -42 * max(0, k) + 26 * max(0, -k)


# ==================== la regla ====================
@plano(0, 'vivo', CASA, 'absf')
def m(E, t, d):
    """Cayendo con el: la cara del abuelo de frente y, debajo, el pueblo y el pozo que se acercan."""
    u = min(1., t / (d + .06)); z = 30 - 29.0 * (.45 * u + .55 * u * u); a = E.a; w = math.sin(t * 23); a.raiz.rotation_euler = (0, 0, rad(6 * math.sin(t * 4))); a.raiz.location = (1.0 * (1 - u * .9), 0, z); a.pose(cuerpo=-84, braI=(20, 86 + 8 * w), antI=10, braD=(20, 86 - 8 * w), antD=10, musI=(24 + 12 * w, 20), musD=(24 - 12 * w, 20), cab=(10, 0)); a.cara(boca=.8, susto=.1, parp=parpadeo(t, .6))
    E.b.en(.25, 1.15, 0, -62); E.b.pose(braI=(150, 10 + 10 * w), braD=(150, 10 - 10 * w), cab=(-40, 0)); E.s.en(.65, -1.08, 0, 24); E.s.pose(braD=(165, 16 + 22 * w), cab=(-40, 0)); E.f.en(4.5, 2.4, 0, 190); vivo(E.f, t, cab=(-40, 0)); foco(E.k1, (1.5, 2, z + 3.2), (0, 0, z + .5), 170, CAL, 1.5); foco(E.k2, (1.2, -2.4, z + 2.5), (0, 0, z + .5), 80, FRI, 1.5); E.mira((1.3 - .7 * u, .15 + .05 * w, z + 3.3), (.25, 0, z + .5), 20, 5 * math.sin(t * 5))
@plano((0, 1.5, 0), 'vivo', CASA, 'abs')
def m(E, t, d):
    """Desde el suelo: entra por el pozo y, al momento, vuelve a caer del cielo. Dos cabezas lo siguen."""
    T = .78; z = -30
    for q in (-.22, -.22 + T, -.22 + 2 * T):
        v = cae(E, t, q, 11., 8.)
        if -2.3 < v < 8.2: z = v
    cabeza_abajo(E, t, z); b = E.b; b.en(.15, 1.08, 0, -50); b.pose(braI=(20, 14), antI=70, braD=(20, 14), antD=70, cab=(mira_caer(b, z if z > -5 else 7), 0)); b.cara(boca=.3, parp=.15); s = E.s; s.en(.45, -1.02, 0, 30); w = math.sin(t * 13); s.pose(braD=(165, 16 + 22 * w), antD=8, braI=(0, 6), cab=(mira_caer(s, z if z > -5 else 7), 0)); s.cara(boca=.7, susto=.2); luz3(E, (.5, 0, 0), 1.1, 1.5, h=2.4); q = su(t / d); E.mira((me(5.6, 5.0, q), me(.8, .2, q), me(1.4, 1.5, q)), (0, .05, me(1.9, 1.8, q)), 20, me(-3, 2, q))

# ==================== el pozo ====================
@plano(1, 'vivo', CASA, 'af')
def m(E, t, d):
    """Hace cuarenta anos: se asoma, se asoma un poco mas, y se va de cabeza."""
    k = en(t, .0, .45); u = max(0., t - .62); a = E.a; a.raiz.location = (.0, me(1.15, .78, k) - .95 * min(u * 2.6, .85), 1.0 * sal(u / .18) * (u > 0) - 7.5 * u * u); a.raiz.rotation_euler = (0, 0, rad(-90)); w = math.sin(t * 26); a.pose(cuerpo=min(165, 420 * u), tor=(46 * k, 0), cab=(20 * k, 0), braI=(me(20, 60, k) + 90 * (u > 0), 20 + 20 * w * (u > 0)), braD=(me(20, 60, k) + 90 * (u > 0), 20 - 20 * w * (u > 0)), musI=(30 * w * (u > 0), 10), musD=(-30 * w * (u > 0), 10)); a.cara(susto=.9 * (u > 0), boca=.9 * (u > 0), parp=.1); f = E.f; f.en(-1.3, -.8, 0, 30); j = en(t, .7, .85); f.pose(braI=(me(10, 150, j), 16), braD=(me(10, 150, j), 16)); f.cara(susto=j, boca=j)
    luz3(E, (0, 0, 0), 1.2, 1.1, h=1.4); q = su(t / d); E.mira((me(4.2, 3.7, q), me(-1.1, -.5, q), me(2.4, 2.2, q)), (0, .18, me(1.15, .95, q)), 22, me(3, -2, q))
@plano((1, 1.15, 0), 'vivo', ('dentro',), 'a')
def m(E, t, d):
    """Te asomas: cuatro metros de piedra y, al fondo, el cielo, las nubes y un pueblo igual que este. El abuelo cae hacia alli."""
    k = su(t / d); z = 3.5 - 9 * t - 14 * t * t; a = E.a; w = math.sin(t * 20); a.raiz.location = (.1, PO + .1, z); a.raiz.rotation_euler = (0, 0, rad(60 * t)); a.pose(cuerpo=84, braI=(150, 40 + 10 * w), braD=(150, 40 - 10 * w), musI=(20 * w, 20), musD=(-20 * w, 20), cab=(-30, 0)); foco(E.k1, (2.5, PO + 2, 6), (0, PO, 0), 420, CAL, 2); foco(E.k2, (-1, PO - 3, 5), (0, PO, -1), 260, FRI, 2); E.mira((me(1.5, .35, k), PO + me(-.5, -.1, k), me(6.4, 2.2, k)), (0, PO, me(0, -8, k)), me(18, 20, k), me(-10, 14, k))

# ==================== cada cuatro segundos ====================
@plano(2, 'vivo', CASA, 'absvf')
def m(E, t, d):
    """Un dia cualquiera: nadie levanta la vista. Cae y ya esta."""
    z = cae(E, t, .25, 12., 9.); cabeza_abajo(E, t, z); b = E.b; b.en(.25, 1.08, 0, -20); w = math.sin(t * 8); b.pose(braI=(70, -6), antI=30 + 8 * w, braD=(70 + 10 * w, -6), antD=30, cab=(24, 0)); b.cara(parp=.5); v = E.v; v.en(-2.6 + .9 * t, -1.5, 0, 0); anda(v, t * 8, .7); s = E.s; s.en(.75, -.95, 0, 0); s.pose(musI=(86, 6), musD=(86, 6), panI=-84, panD=-84, alto=-9, braI=(50, -10), antI=50, braD=(50, -10), antD=50, cab=(22 - 50 * en(t, .9, 1.2), 0)); s.cara(parp=.3 * (t < .9), boca=.4 * (t > 1.1)); f = E.f; f.en(-3.4, 2.1, 0, -60); vivo(f, t, 2, braD=(40 + 20 * w, 0)); luz3(E, (.3, 0, 0), 1.15, 1.4, h=1.6); q = su(t / d); E.mira((me(5.9, 5.3, q), me(-.9, -.2, q), me(1.9, 1.7, q)), (0, .05, me(1.75, 1.7, q)), 20, me(2, -2, q))
@plano((2, 1.5, 0), 'vivo', CASA, 'as')
def m(E, t, d):
    """Hi, Grandpa. Camara lenta: pasa cabeza abajo a un palmo de tu cara y te saluda con la mano."""
    w = math.sin(t * 15); z = 3.25 - 1.05 * t; a = cabeza_abajo(E, t * .4, z, 0, .0, -28, braI=(172, 20 + 24 * w), antI=6, braD=(120, 40), antD=20, cab=(-26, -10)); a.cara(boca=.5, parp=.35); s = E.s; s.en(.45, -.98, 0, 62); s.pose(braD=(160, 14 + 24 * math.sin(t * 14)), antD=6, braI=(4, 6), cab=(-16, 0)); s.cara(boca=.7); luz3(E, (.3, -.3, 0), 1.2, 1., h=1.7); q = su(t / d); E.mira((me(4.2, 3.8, q), me(.7, .3, q), me(1.75, 1.7, q)), (.1, -.36, me(1.80, 1.62, q)), 22, me(-3, 2, q))

# ==================== la sopa ====================
@plano(3, 'vivo', CASA + ('taza',), 'abs')
def m(E, t, d):
    """La abuela lanza el tazon; el lo caza al pasar y desaparece por el pozo."""
    k, j = en(t, .0, .28), en(t, .30, .44); b = E.b; b.en(.25, 1.22, 0, -78); b.pose(braI=(me(me(60, 20, k), 130, j), 4), antI=20, braD=(me(me(60, 20, k), 130, j), 4), antD=20, tor=(me(14 * k, -8, j), 0), cab=(-20, 0)); b.cara(boca=.4); z = cae(E, t, .22, 9., 6.5); a = cabeza_abajo(E, t, z); T = E.grupos['taza']; h0 = Vector((.25, .75, 1.25)); u = min(1., max(0., (t - .40) / .32)); ha = E.mano(a, 'I')
    T.location = (E.mano(b) + E.mano(b, 'I')) / 2 + Vector((0, 0, .1)) if t < .40 else h0.lerp(Vector((.1, .25, 1.9)), u) + Vector((0, 0, .9 * math.sin(math.pi * u))) if u < 1 else ha; T.scale = (1.35,) * 3; T.rotation_euler = (4 * u * (u < 1), 0, 0); s = E.s; s.en(.65, -1.0, 0, 24); vivo(s, t, cab=(mira_caer(s, z if z > -5 else 1), 0)); s.cara(boca=.5); luz3(E, (.4, .2, 0), 1.2, 1.3, h=1.8); q = su(t / d); E.mira((me(5.2, 4.7, q), me(-.5, .3, q), me(1.6, 1.7, q)), (.0, .15, me(1.85, 1.65, q)), 20, me(-3, 2, q))
@plano((3, 1.3, 0), 'vivo', CASA + ('taza',), 'abs')
def m(E, t, d):
    """Vuelve a caer del cielo; el tazon vacio le aterriza a la abuela de sombrero."""
    z = cae(E, t, .05, 13., 8.); cabeza_abajo(E, t, z); b = E.b; g = golpe(t, .52, .25); b.en(.30, 1.02, 0, -30); b.pose(braI=(10, 8), antI=70, braD=(10, 8), antD=70, cab=(mira_caer(b, z if z > -5 else 2) * (t < .52) + 10 * g, 8 * math.sin(t * 30) * g)); b.cara(parp=1 if .52 < t < .75 else .2, enfado=.7 * (t > .75)); bpy.context.view_layer.update(); c = b.j['cab'].matrix_world @ Vector((0, 0, 12.5 * Q)); u = min(1., t / .52); T = E.grupos['taza']; T.location = Vector((.1, .5, 7.)).lerp(c, u * u); T.rotation_euler = (rad(180) + 5 * (1 - u), 0, 0); T.scale = (1.35,) * 3; s = E.s; s.en(.65, -.92, 0, 50); j = en(t, .6, .8); w = math.sin(t * 16); s.pose(braI=(90 * j, -30 * j), antI=90 * j, braD=(90 * j, -30 * j), antD=90 * j, tor=(14 * j, 0), cab=(6 * w * j, 0)); s.cara(boca=.9 * j, parp=.8 * j); luz3(E, (.3, .4, 0), 1.2, 1.1, h=1.6); q = su(t / d); E.mira((me(4.5, 3.9, q), me(.0, .5, q), me(1.7, 1.75, q)), (.1, .22, me(1.72, 1.55, q)), 21, me(3, -2, q))

# ==================== mas rapido ====================
@plano(4, 'vivo', CASA, 'absf')
def m(E, t, d):
    """Pasa, pasa, pasa: cada vez mas seguido, hasta que es una raya. El viento os tira del pelo y de la ropa."""
    L = [.02]; T = .62
    while L[-1] < d + .3: L.append(L[-1] + T); T = max(.10, T * .66)
    q0 = max([a for a in L if a <= t] or [0]); n = L.index(q0) if q0 in L else 0; T = L[n + 1] - q0; u = (t - q0) / T; z = 7.5 - 9.8 * u; cabeza_abajo(E, t * 1.5, z); k = min(1., n / 4); w = math.sin(t * 34)
    for q, x, y, g in ((E.b, .2, 1.08, -62), (E.s, .55, -1.0, 40), (E.f, -1.6, -1.0, 20)): q.en(x + .05 * k * w, y * (1 + .10 * k), 0, g); q.pose(braI=(10 + 60 * k, 20 + 40 * k + 8 * w * k), antI=20, braD=(10 + 60 * k, 20 + 40 * k - 8 * w * k), antD=20, tor=(-16 * k, 0), cab=(mira_caer(q, z) * (1 - .6 * k), 0, 3 * w * k)); q.cara(susto=.2 + .8 * k, boca=.3 + .6 * k)
    luz3(E, (.3, 0, 0), 1.15, 1.4, h=1.8); g = .05 * k; r_ = temblor(t, g); q = su(t / d); E.mira(Vector((me(5.5, 4.6, q), me(.9, .1, q), me(1.5, 1.4, q))) + r_, Vector((0, .05, me(2.0, 1.9, q))) + r_, 21, me(-3, 3, q))
@plano(5, 'vivo', CASA + ('llamas',), 'absfv')
def m(E, t, d):
    """Cae del cielo hecho una bola de fuego, encantado. Los demas, no."""
    z = 26 - 15 * t - 8 * t * t; z = z if z > -2.5 else -30; a = cabeza_abajo(E, t, z); a.cara(boca=1, susto=.3); E.arde(t, (.0, 0, z + .3), 1.5, 4.5) if z > -5 else E.arde(t, (0, 0, -80)); w = math.sin(t * 20)
    for q, x, y, g, i in ((E.b, .4, 1.15, 0, 0), (E.s, .7, -1.0, 0, 1), (E.f, -1.3, -1.5, 0, 2), (E.v, -1.5, 1.6, 0, 3)): q.en(x, y, 0, math.degrees(math.atan2(-y, -x)) * .35 + 180 * (i > 9)); q.pose(braI=(150, 14 + 10 * w), antI=10, braD=(150, 14 - 10 * w), antD=10, cab=(mira_caer(q, z if z > -5 else 1), 0)); q.cara(susto=1, boca=.9)
    luz3(E, (.3, 0, 0), 1., 1.4, h=1.8); foco(E.k4, (1.2, 0, max(1.5, min(z, 9))), (.6, 0, 0), 700 if z > -5 else 0, NAR, 1.5); q = su(t / d); E.mira((me(5.4, 5.0, q), me(-.9, -.3, q), me(.7, .8, q)), (0, .05, me(4.2, 2.6, en(t, .1, .9))), 17, me(3, -3, q))

# ==================== las camas ====================
@plano(6, 'vivo', ('aldea',) + CAMAS[:5], 'sfpve')
def m(E, t, d):
    """Todo el pueblo corre hacia el pozo, cada uno con su cama encima de la cabeza."""
    for i, (n, x, y, v) in enumerate((('s', -1.4, -.35, 2.0), ('f', -2.2, 1.1, 1.9), ('p', -3.6, -1.2, 1.9), ('v', -4.6, .7, 2.0), ('e', -5.8, -.4, 1.9))): q = E.gente[n]; f = t * 15 + i * 1.3; j = .06 * abs(math.sin(f)); q.en(x + v * t, y, j, 4 * math.sin(i * 3)); anda(q, f, 1.3, braI=(168, 10), braD=(168, 10), antI=4, antD=4, tor=(8, 0), cab=(-4, 0)); q.cara(susto=.5, boca=.7); c = E.cam_[i]; c.location = (x + v * t, y, j + 2.34 + .03 * math.sin(f * 2)); c.rotation_euler = (rad(4 * math.sin(f)), 0, rad(6 * math.sin(i * 3)))
    luz3(E, (-.6, 0, 0), 1.2, 1.5, h=1.8); foco(E.k4, (4, 3, 7), (-2, 0, 2), 900, CAL, 3); q = su(t / d); E.mira((me(4.6, 4.9, q), me(-1.0, -.3, q), me(1.1, 1.2, q)), (-1.2, .1, me(1.85, 1.8, q)), 19, me(-3, 3, q))
@plano((6, 1.7, 0), 'vivo', CASA + ('monton',) + CAMAS[:3], 'sbfp')
def m(E, t, d):
    """El monton de camas tapa el pozo. Lanzan las ultimas tres a la cima."""
    E.monta()
    for i, (n, x, y) in enumerate((('s', 2.1, -1.5), ('b', 1.7, 2.1), ('f', -1.6, -2.6))): q = E.gente[n]; k = en(t, .08 + .12 * i, .30 + .12 * i); q.en(x, y, 0, math.degrees(math.atan2(-y, -x))); q.pose(braI=(me(80, 160, k), 8), braD=(me(80, 160, k), 8), antI=6, antD=6, tor=(-10 * k, 0), cab=(-20, 0)); q.cara(boca=.7); u = min(1., max(0., (t - .18 - .12 * i) / .5)); c = E.cam_[i]; c.location = Vector((x * .8, y * .8, 2.3)).lerp(Vector(((-.3, .4, .1)[i], (.4, -.3, .1)[i], 3.15 + .25 * i)), u) + Vector((0, 0, 1.6 * math.sin(math.pi * u))); c.rotation_euler = (5 * u * (1 - u), 4 * u * (1 - u), 1.3 * i + u)
    p = E.p; p.en(-2.6, 1.6, 0, -30); vivo(p, t, cab=(-30, 0), braD=(165, 10)); luz3(E, (.5, 0, 0), 1.15, 1.6, h=2.); q = su(t / d); E.mira((me(7.6, 7.0, q), me(-.8, .2, q), me(1.7, 1.8, q)), (0, .05, me(2.3, 2.2, q)), 20, me(3, -2, q))
@plano(7, 'vivo', CASA + ('monton', 'llamas'), 'sbfp')
def m(E, t, d):
    """Three. Todos de la mano, de espaldas; arriba, un punto de fuego en el cielo."""
    E.monta(); w = math.sin(t * 18)
    for i, (n, y) in enumerate((('f', -1.75), ('s', -.6), ('b', .55), ('p', 1.7))): q = E.gente[n]; q.en(3.0, y, 0, 180); q.pose(braI=(6, 30), antI=4, braD=(6, 30), antD=4, cab=(-34, 0), tor=(-4, 0)); q.cara(susto=1)
    k = .7 + .5 * t; E.arde(t, (-12, .3, 21 - 2 * t), 2.2 * k, 6.); foco(E.k1, (5, 3, 4), (2.6, 0, 1.4), 320, CAL, 2); foco(E.k2, (5, -3, 3), (2.6, 0, 1.4), 180, FRI, 2); q = su(t / d); E.mira((me(8.0, 7.6, q), me(.5, .2, q), me(.8, .9, q)), (0, 0, me(4.4, 4.9, q)), 18, me(-3, 1, q))
@plano((7, .62, 0), 'vivo', ('aldea',), 'bs')
def m(E, t, d):
    """Two. La abuela, con las manos juntas; la luz naranja le crece en la cara."""
    k = en(t, 0, d); w = math.sin(t * 30); b = E.b; b.en(0, .12, 0, 0); b.pose(braI=(70, -22), antI=70, braD=(70, -22), antD=70, cab=(-20, .8 * w)); b.cara(susto=.9, pena=1, boca=.2); s = E.s; s.en(-.35, -.72, 0, 4); s.pose(cab=(-24, 0), braI=(80, -20), antI=90, braD=(80, -20), antD=90); s.cara(susto=1, boca=.6); luz3(E, (0, 0, 0), .9, .9, h=1.6); foco(E.k4, (1.8, .6, 4.), (0, 0, 1.6), 60 + 420 * k, NAR, 1.2); q = su(t / d); E.mira((me(2.6, 2.1, q), me(-.3, -.1, q), 1.6), (0, -.18, me(1.66, 1.70, q)), 24, me(2, -2, q))
@plano((7, 1.22, 0), 'vivo', CASA + ('monton', 'llamas'), 'asbfp')
def m(E, t, d):
    """One. Cayendo con el, en llamas: el monton de camas se viene encima."""
    u = min(1., t / (d * .97)); z = 24 - 20.3 * (.55 * u + .45 * u * u); E.monta(); a = E.a; w = math.sin(t * 23); a.raiz.rotation_euler = (0, 0, rad(8 * w * .3)); a.raiz.location = (1.0 * (1 - u), 0, z); a.pose(cuerpo=-84, braI=(20, 86 + 8 * w), antI=10, braD=(20, 86 - 8 * w), antD=10, musI=(24 + 12 * w, 20), musD=(24 - 12 * w, 20), cab=(10, 0)); a.cara(boca=1, susto=.9); E.arde(t, (.1 * (1 - u) - .9, 0, z - .1), 1.1, 1.5)
    for i, (n, x, y) in enumerate((('s', 2.6, -1.6), ('b', 2.2, 2.0), ('f', -1.8, -2.6), ('p', -2.4, 2.2))): q = E.gente[n]; q.en(x, y, 0, math.degrees(math.atan2(-y, -x))); q.pose(braI=(150, 20 + 10 * w), braD=(150, 20 - 10 * w), cab=(-44, 0)); q.cara(susto=1, boca=1)
    foco(E.k1, (1.5, 2, z + 3.2), (0, 0, z + .5), 200, CAL, 1.5); foco(E.k2, (1.4, -2, z + 2.6), (0, 0, z + .5), 120, NAR, 1.5); E.mira((1.4 - .6 * u, .15 + .05 * w, z + 3.4), (.25, 0, z + .5), 20, 6 * math.sin(t * 7))

# ==================== la mano ====================
@plano(8, 'vivo', CASA + ('monton',), 'sbf')
def m(E, t, d):
    """Golpe: las camas saltan y todo se llena de plumas."""
    E.monta(t, 5.5); E.plumas(t + .03, (0, 0, 2.6)); g = golpe(t, 0, .25); w = math.sin(t * 24)
    for i, (n, x, y) in enumerate((('s', 2.3, -1.5), ('b', 2.0, 1.7), ('f', -2.2, -2.6))): q = E.gente[n]; q.en(x + .35 * (1 - g), y * (1 + .15 * (1 - g)), .25 * math.sin(min(3.14, t * 9)), math.degrees(math.atan2(-y, -x))); q.pose(braI=(120, -14), antI=70, braD=(120, -14), antD=70, tor=(-18 * g, 0), cab=(-10, 0)); q.cara(susto=1, boca=.9)
    luz3(E, (.5, 0, 0), 1.2, 1.6, h=2.); z = temblor(t, .25 * g); q = su(t / d); E.mira(Vector((me(8.0, 7.4, q), me(.9, .2, q), 1.6)) + z, Vector((0, .05, me(2.5, 2.1, q))) + z, 20, me(-3, 2, q) + 3 * g * math.sin(t * 50))
@plano((8, 1.15, 0), 'vivo', CASA + ('monton',), 'a')
def m(E, t, d):
    """Plumas que bajan despacio. De entre las camas sale una mano, con el pulgar arriba."""
    E.monta(); E.plumas(t + 1.15, (0, 0, 2.2)); k = sal((t - .42) / .16); w = math.sin(t * 16) * en(t, .75, .9); a = E.a; a.raiz.location = (.75, .05, me(.2, 1.45, k)); a.raiz.rotation_euler = (0, 0, 0); a.pose(braD=(176, 4 + 12 * w), antD=4, braI=(0, 0), cab=(0, 0), cuerpo=0); a.cara(); br = {a.j['braD']} | set(a.j['braD'].children_recursive); [setattr(o, 'hide_render', o not in br) for o in a.raiz.children_recursive]; luz3(E, (.7, 0, 0), 1.2, 1.2, h=2.6); q = su(t / d); E.mira((me(5.4, 4.5, q), me(-.6, -.1, q), me(3.2, 3.15, q)), (.4, -.05, me(2.7, 2.9, q)), 24, me(3, -2, q))

# ==================== el abrazo ====================
def juntos(E, t, sep=.36):
    w = math.sin(t * 2.5); b = E.b; b.en(0, sep, 0, -90); a = E.a; a.en(0, -sep, 0, 90); return a, b, w
@plano(9, 'vivo', ('aldea',), 'absfpv')
def m(E, t, d):
    """La abuela se le echa encima y lo levanta del suelo. Detras, todos saltando; aun caen plumas."""
    k = en(t, .0, .25); E.plumas(t + 2.4, (0, 0, 2.5)); a, b, w = juntos(E, t, me(.75, .34, k)); u = en(t, .3, .6); g = 24 * math.sin(t * 2.2) * u; b.raiz.rotation_euler.z = rad(-90 + g); p = Vector((math.cos(rad(-90 + g)), math.sin(rad(-90 + g)), 0)) * .68; a.raiz.location = b.raiz.location + p * me(2.2, 1, k) + Vector((0, 0, .16 * u)); a.raiz.rotation_euler.z = rad(90 + g); b.pose(braI=(78, -26), antI=34, braD=(78, -26), antD=34, tor=(-6 * u, 0), cab=(0, 0, 8)); a.pose(braI=(80, 30 * (1 - k)), antI=20, braD=(80, 30 * (1 - k)), antD=20, musI=(-14 * u, 4), musD=(-20 * u, 4), cab=(0, 0, 8)); b.cara(parp=1, boca=.4); a.cara(parp=.9, boca=.4)
    for i, (n, x, y) in enumerate((('s', -1.0, -2.3), ('f', -2.3, -1.4), ('p', -2.5, 1.3), ('v', -1.1, 2.6))): q = E.gente[n]; j = abs(math.sin(t * 8 + i)); q.en(x, y, .25 * j, math.degrees(math.atan2(-y, .6 - x))); q.pose(braI=(150, 14 + 20 * j), braD=(150, 14 + 20 * j)); q.cara(boca=.9)
    luz3(E, (0, 0, 0), 1.2, 1.1, h=1.5); q = su(t / d); E.mira((me(3.9, 3.3, q), me(1.1, .2, q), me(1.7, 1.6, q)), (-.1, .0, me(1.45, 1.5, q)), 22, me(-3, 2, q))
@plano(10, 'vivo', ('aldea',), 'ab')
def m(E, t, d):
    """La mira, sonriendo. Despues, solo con los ojos, mira a un lado."""
    k = en(t, 1.05, 1.25); a = E.a; a.en(0, 0, 0, 0); a.pose(braI=(6, 6), braD=(6, 6), cab=(0, me(14, -6, k), 0)); a.cara(boca=.25, parp=me(.25, 0, k), susto=.30 * k, mira=(me(.7, -1., k), 0)); b = E.b; b.en(.85, .95, 0, 215); b.pose(cab=(0, 0), braI=(20, 0)); luz3(E, (0, 0, 0), 1.2, .9, h=1.7); q = su(t / d); E.mira((me(2.9, 2.2, q), me(-.35, -.10, q), 1.72), (0, me(.12, .02, q), me(1.68, 1.72, q)), 24, me(2, -2, q))
@plano((10, 1.5, 0), 'vivo', CASA, 'a')
def m(E, t, d):
    """El pozo, solo, con un resplandor azul que sale de dentro. Y la sombra del abuelo que se acerca."""
    q = su(t / d); foco(E.k4, (0, 0, .25), (0, 0, 4), 160 + 60 * math.sin(t * 5), (90, 180, 255), 1.); luz3(E, (0, 0, 0), 1., 1.2, h=.8); a = E.a; a.en(-1.0, -me(2.6, 1.7, q), 0, 70); anda(a, t * 9, .6); a.cara(susto=.3, boca=.3); E.mira((me(4.0, 3.2, q), me(.6, .2, q), me(2.9, 2.6, q)), (0, me(-.25, -.15, q), .75), 22, me(3, -2, q))
@plano(11, 'vivo', CASA, 'abs')
def m(E, t, d):
    """One more. Salta de bomba al pozo, feliz; la abuela se queda con los brazos estirados."""
    k = en(t, .28, .48); u = max(0., t - .42); a = E.a; y = me(-1.5, -.98, k) + .98 * min(1, u / .42); z = 3.4 * u - 9 * u * u + .0; a.raiz.location = (0, y, z if u > 0 else -.12 * k); a.raiz.rotation_euler = (0, 0, rad(50)); w = math.sin(t * 18); a.pose(braI=(me(20, 160, k), 20), braD=(me(20, 160, k), 20), musI=(80 * (u > .05), 8), musD=(80 * (u > .05), 8), tor=(14 * k * (u <= 0), 0), cab=(-6, 0)); a.cara(boca=1, parp=.4); b = E.b; j = en(t, .45, .6); b.en(-.9, -1.9, 0, 60); b.pose(braI=(me(10, 92, j), 4), braD=(me(10, 92, j), 4), antI=4, antD=4, tor=(16 * j, 0)); b.cara(susto=j, boca=.9 * j); s = E.s; s.en(.9, 1.35, 0, -130); s.pose(cab=(0, 0), braI=(110 * j, -20), antI=70 * j, braD=(110 * j, -20), antD=70 * j); s.cara(susto=j, boca=j); luz3(E, (0, -.3, 0), 1.2, 1.2, h=1.5); q = su(t / d); E.mira((me(4.9, 4.4, q), me(.7, .1, q), me(1.6, 1.6, q)), (-.1, me(-.5, -.2, q), me(1.5, 1.35, q)), 21, me(-3, 2, q))
@plano((11, 1.05, 0), 'vivo', CASA, 'absf')
def m(E, t, d):
    """Como al principio: cae del cielo de frente, con una sonrisa enorme."""
    z = 46 - 16 * t; a = E.a; w = math.sin(t * 23); a.raiz.rotation_euler = (0, 0, rad(6 * math.sin(t * 4 - 1))); a.raiz.location = (1.0, 0, z); a.pose(cuerpo=-84, braI=(20, 86 + 8 * w), antI=10, braD=(20, 86 - 8 * w), antD=10, musI=(24 + 12 * w, 20), musD=(24 - 12 * w, 20), cab=(10, 0)); a.cara(boca=.9, parp=.4); foco(E.k1, (1.5, 2, z + 3.2), (0, 0, z + .5), 170, CAL, 1.5); foco(E.k2, (1.2, -2.4, z + 2.5), (0, 0, z + .5), 80, FRI, 1.5); E.mira((1.3, .15 + .05 * w, z + 3.3), (.25, 0, z + .5), 20, 5 * math.sin(t * 5 - 1))
