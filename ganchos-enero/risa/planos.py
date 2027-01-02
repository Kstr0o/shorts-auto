# En esta aldea, si te ries, sales volando. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import risa
from comun import *
import comun
from risa import Q, rad, Z, FONDO

FRASES = ["In this village, if you laugh, you float away.", "And the baker just slipped on a fish.", "So everybody bites their lip.", "And then, somebody snorts.", "Nine people gone. One fish.", "So you ban jokes. And birthdays. And fish.", "And for ten years, nobody smiles.", "Until a little kid falls down the mine.", "Too deep to climb. Too deep for a rope.", "So you go and get the fish.", "And down in the dark, somebody giggles.", "And up she comes.", "And now, everybody's laughing."]
PAUSA = [.3, .35, .3, .45, .35, .35, .45, .4, .35, 1.15, .3, .4, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 12)]
ENTRA = [0, (0, 1.15, 0), 1, 2, 3, 4, (4, 1.0, 0), 5, (5, .90, 0), (5, 1.60, 0), 6, 7, (7, .85, 0), 8, (8, 1.1, 0), 9, (9, .80, 0), 10, 11, 12]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .30)
construir = risa.Risa
CAL, FRI, ALB = (255, 226, 190), (190, 214, 255), (255, 190, 130)
CALLE = ('mundo', 'casas', 'puertas', 'hoja', 'nubes'); JA = tuple('ja%d' % k for k in range(14)); GLO = tuple('globo%d' % k for k in range(9)); PRADO = ('prado', 'brocal', 'nubes')


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def zz(x, y, z): return (Z.x + x, Z.y + y, Z.z + z)
def _cuelga(E, t, x, y, z, k=1.):
    """El panadero se va riendo, tumbado en el aire, y tu cuelgas de su pierna. (x, y, z): tus pies."""
    u = math.sin(t * 7); E.carcajada('p', x - .1, y + .28, z + 2.0, 0, t, rueda=-50, musI=(40 + 24 * u, 16), musD=(6, 0), cab=(-4 + 9 * math.sin(t * 15), 0, 22)); bpy.context.view_layer.update(); pie = E.p.j['musD'].matrix_world @ Vector((0, 0, -9 * Q)); s = E.s; s.en(x, y, z, 0); s.pose(braI=(186, -10), antI=8, braD=(186, -10), antD=8, musI=(26 + 24 * u, 8), panI=-30, musD=(20 - 24 * u, 8), panD=-40, tor=(4, 0), cab=(-4, 5 * u)); s.raiz.rotation_euler.x = rad(8 * math.sin(t * 5)); h = (E.mano(s, 'I') + E.mano(s, 'D')) / 2; s.raiz.location += pie - h; s.cara(susto=.9, boca=.6)
def _boca(E, n='p'): bpy.context.view_layer.update(); p = E.gente[n].j['cab'].matrix_world @ Vector((6 * Q, 0, 9 * Q)); return (p.x, p.y, p.z)


# ---------- la regla ----------
SUBE = [(-7, -4.2, 6.2), (-11, 3.4, 9.5), (-15, -1.5, 14.), (-24, 6, 20), (-22, -9, 17), (-34, 1, 29), (-9, 7, 12), (-30, -14, 27), (-40, 12, 36)]
def p01(E): E.base('dia', CALLE + JA + GLO, 'sp')
def m01(E, t, d):
    """El panadero se va al cielo a carcajadas y tu cuelgas de su pierna. Detras, otros tres que ya vuelan."""
    z = .42 + .55 * t; _cuelga(E, t, 0, 0, z); E.vuelan(t, SUBE); luz3(E, (0, 0, z), 1.3, 1.1, h=1.7); E.mira((4.3, .45, z + .70), (0, .72, z + 1.62), 20, 3 * math.sin(t * 5)); E.rie(t + .5, _boca(E), .75, 9)
def p02(E): E.base('dia', CALLE + JA + GLO, 'spfb')
def m02(E, t, d):
    """Desde la calle: los dos por encima de los tejados; el granjero y el pescador, con las manos a la cabeza."""
    z = 2.3 + 1.25 * t; _cuelga(E, t, -1.6, .1, z); E.vuelan(t + 1, SUBE); w = math.sin(t * 17)
    for q, y, g in (('f', -1.05, 150), ('b', 1.15, 205)): r = E.gente[q]; r.en(1.0, y, 0, g); r.pose(braI=(70, 120 + 5 * w), antI=100, braD=(70, 120 - 5 * w), antD=100, cab=(-34, 0), tor=(-4, 0)); r.cara(susto=1, boca=.7)
    luz3(E, (-1, 0, 1.5), 1.3, 1.5, h=1.5); q = su(t / d); E.mira((me(5.2, 4.9, q), me(.3, .1, q), .85), (-1.4, .45, me(2.9, 3.6, q)), 20, me(-2, 3, q)); E.rie(t, _boca(E), 1., 8)


# ---------- el pez ----------
def p03(E): E.base('dia', CALLE + ('pez', 'pan'), 'phf')
def m03(E, t, d):
    """El panadero pisa un pez, da la vuelta en el aire y cae sentado. El pez le cae en la cabeza."""
    a = en(t, .0, .42); k = en(t, .40, .68); c = en(t, .68, .95); q = E.p; w = math.sin(t * 15) * (1 - k); x = me(-.9, .15, a) + .25 * k; z = .62 * math.sin(math.pi * min(1, max(0, (t - .40) / .55))) if t < .95 else 0
    q.en(x, .0, 0, 0); q.pose(alto=-10.5 * c, musI=(34 * w + 96 * k - 10 * c, 6 + 14 * c), musD=(-34 * w + 104 * k - 16 * c, 6 + 14 * c), braI=(20 + 30 * k, 10 + 110 * k - 70 * c), antI=20, braD=(20 + 30 * k, 10 + 110 * k - 70 * c), antD=20, tor=(-30 * k + 34 * c, 0), cab=(-10 * k + 10 * c, 0)); q.raiz.location.z += z; q.cara(susto=k, boca=.8 * k * (1 - .7 * c), parp=0)
    E.pez.rotation_euler = (rad(90) * (1 - k), rad(720 * en(t, .42, 1.15)), rad(90)); bpy.context.view_layer.update(); h = E.p.j['cab'].matrix_world @ Vector((.5 * Q, 0, 10.6 * Q)); j = en(t, .42, 1.15); E.pez.location = mv((.42, .05, .02), h, j) + Vector((0, 0, 1.1 * math.sin(math.pi * j))); b = min(1, max(0, (t - .42) / .95)); E.pan.location = (x + .2, .5 + .25 * b, .9 - .82 * b + 1.9 * math.sin(math.pi * b) * (1 - .25 * b)); E.pan.rotation_euler = (rad(300 * min(t, 1.37)), 0, rad(90))
    for n, y, g in (('h', -1.25, 30), ('f', 1.3, -30)): r = E.gente[n]; quieto(r, -1.7, y, g, t); r.cara(susto=.9 * k, boca=.3 * k)
    luz3(E, (0, 0), 1.25, 1.1, h=1.); u = su(t / d); E.mira((me(4.1, 3.5, u), me(-.5, .1, u), 1.15), (.0, .02, me(1.12, .92, en(t, .5, 1.))), 24, me(-3, 2, u))
def quieto(s, x, y, g, t, f=0., z=0, **p): r_ = math.sin(t * 2.2 + f); s.en(x, y, z, g); d = dict(braI=(8 + 3 * r_, 7), braD=(8 - 3 * r_, 7), antI=16, antD=16, tor=(2 + 1.5 * r_, 0), cab=(3 * r_, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def p04(E): E.base('dia', CALLE, 'sfbh')
def m04(E, t, d):
    """Cuatro caras con los mofletes hinchados, temblando, sin mirarse."""
    k = en(t, .0, .35); E.aguanta('s', .25, -.30, 6, t, k); E.aguanta('f', -.35, .52, -12, t, k, 1); E.aguanta('b', -.75, -1.28, 16, t, k, 2); E.aguanta('h', -1.1, 1.28, -18, t, k, 3); E.s.cara(susto=.9 * k, pena=.5, mira=.5 * math.sin(t * 5)); m = math.sin(t * 5); E.f.cara(susto=.9 * k, pena=.5, mira=(-m, 0)); E.hincha(dict(s=k, f=k, b=k, h=k)); luz3(E, (0, 0), 1.1, 1., h=1.5); q = su(t / d); E.mira((me(4.4, 3.8, q), me(.4, .15, q), 1.35), (-.2, .08, me(1.22, 1.28, q)), 21, me(3, -2, q))
def p05(E): E.base('dia', CALLE + JA, 'bf')
def m05(E, t, d):
    """De cerca: el pescador se pone rojo, se le escapa por la nariz... y los pies se le levantan del suelo."""
    k = en(t, d * .50, d * .58); z = .9 * en(t, d * .56, d + .35)
    if k < .5: E.aguanta('b', 0, -.1, 0, t, 1.3)
    else: q, u = en(t, d * .54, d * .54 + .35), math.sin(t * 7); E.carcajada('b', 0, -.1, z, 0, t, musI=((40 + 34 * u) * q, 10 * q), musD=((40 - 34 * u) * q, 10 * q))
    E.hincha(dict(b=(1.15 + .12 * math.sin(t * 30)) * (1 - k), f=1)); E.aguanta('f', -.9, .72, -20, t, 1, 1); E.f.cara(susto=1, mira=(-1, 0), pena=.5); luz3(E, (.2, 0), 1., .95, h=1.5); q = su(t / d); E.mira((me(2.9, 2.7, q), me(-.35, .1, q), me(1.35, 1.3, q)), (.0, .08, 1.42 + .6 * z), 24, me(-3, 3, q)); E.rie(t, (.30, -.1, 2.02 + z), .52 * k, 8)


# ---------- nueve menos ----------
def p06(E): E.base('dia', CALLE + GLO + JA, 's')
def m06(E, t, d):
    """Nueve vecinos como globos sobre la calle. Tu, abajo, los ves irse."""
    L = [(-3.2, -1.2, 3.1), (-4.6, 1.5, 3.8), (-6.5, -2.6, 5.6), (-6.2, .3, 5.9), (-8, 2.9, 7.0), (-10, -1.2, 9.2), (-12, 2.2, 11.5), (-15, -4.6, 13.), (-17, 5.4, 15)]; E.vuelan(t, L); s = E.s; s.en(1.5, .35, 0, 176); s.pose(cab=(-36, 0), tor=(-6, 0), braI=(10, 14), antI=10, braD=(10, 14), antD=10); s.cara(); luz3(E, (-1, 0, 1.), 1.3, 1.6, h=2.); q = su(t / d); E.mira((me(5.2, 4.8, q), me(-.3, .2, q), .95), (-2.2, .0, me(3.1, 3.5, q)), 19, me(2, -3, q)); E.rie(t, (-2.8, -1.2, 4.6), 1., 7)
def p07(E): E.base('dia', CALLE + ('pez',), 's')
def m07(E, t, d):
    """El pez, solo, en medio de la calle. Da un coletazo. Tu lo miras muy serio."""
    k = math.exp(-((t - .35) / .09) ** 2); E.pez.location = (1.0, .0, .24 + .22 * k); E.pez.rotation_euler = (rad(10 * k), rad(18 * k * math.sin(t * 40)), rad(90)); E.pez.scale = (.9,) * 3; s = E.s; s.en(-.55, .1, 0, 0); s.pose(alto=-5.2, musI=(84, 16), panI=-96, musD=(84, 16), panD=-96, tor=(16, 0), cab=(14, 4 * math.sin(t * 3)), braI=(44, 2), antI=30, braD=(44, 2), antD=30); s.cara(enfado=.8, parp=.25); luz3(E, (.2, 0), 1.1, .9, h=.7); q = su(t / d); E.mira((me(3.3, 2.8, q), me(.35, .0, q), .52), (.0, .0, me(.66, .62, q)), 24, me(-3, 2, q))


# ---------- prohibido ----------
def _cartel(E, x=0., y=0., z=1.65): v = E.grupos['cartel']; v.location = (x, y, z); return v
def p08(E): E.base('dia', CALLE + ('cartel',), 'sf')
def m08(E, t, d):
    """Cartel: HA HA, la tarta y el pez. Tachas las risas de un brochazo."""
    _cartel(E, -.9, .42, 1.62); k = en(t, .25, .45); s = E.s; s.en(.15, -.98, 0, 128); s.pose(braD=(me(60, 118, k), 20), antD=me(70, 14, k), braI=(10, 8), antI=20, cab=(-10, -30), tor=(0, me(-14, 10, k))); s.cara(enfado=.9); E.tacha(0, t - .40); luz3(E, (-.6, 0), 1.2, 1.1, h=1.6); q = su(t / d); E.mira((me(5.0, 4.6, q), me(.5, .25, q), 1.4), (-.8, -.06, me(1.40, 1.44, q)), 24, me(3, -1, q)); quieto(E.f, -2.2, 1.55, -30, t); E.f.cara(pena=.9)
def p09(E): E.base('dia', CALLE + ('mesita', 'tarta'), 'sn')
def m09(E, t, d):
    """Cumpleanos: la nina iba a soplar las velas. Le quitas la tarta."""
    k = en(t, .22, .62); E.grupos['mesita'].location = (.15, 0, -.0625); E.grupos['tarta'].location = (.15, me(.0, .78, k), .86 + .12 * k); E.grupos['tarta'].rotation_euler.x = rad(-10 * k); E.grupos['tarta'].scale = (.66,) * 3; n = E.n; n.en(-.62, -.05, .42, 0); n.pose(braI=(40, 10), antI=30, braD=(40, 10), antD=30, cab=(0, me(0, 34, k))); n.cara(boca=.7 * (1 - k), pena=k, susto=.5 + .3 * k, mira=(k, 0)); s = E.s; s.en(-.15, me(1.30, 1.42, k), 0, me(-60, -24, k)); s.pose(braI=(66, 4), antI=20, braD=(66, 4), antD=20, tor=(8, 0), cab=(6, -14)); s.cara(enfado=.8); luz3(E, (0, .2), 1.15, 1., h=1.2); q = su(t / d); E.mira((me(4.3, 3.9, q), me(.3, .5, q), 1.35), (-.1, me(.45, .62, q), me(1.05, 1.08, q)), 24, me(-2, 2, q))
def p10(E): E.base('dia', CALLE + ('barrilab', 'pez'), 's')
def m10(E, t, d):
    """El pez, de cabeza al barril. Te sientas encima."""
    k = en(t, .05, .35); j = en(t, .42, .72); E.grupos['barrilab'].location = (.2, 0, -.0625); E.pez.location = mv((.2, -.05, 1.75), (.2, 0, .55), k); E.pez.rotation_euler = (rad(70), 0, rad(90)); s = E.s; s.en(me(-.55, .15, j), 0, 0, 0); s.pose(alto=me(0, 3.2, j), musI=(84 * j, 10), panI=-80 * j, musD=(84 * j, 10), panD=-80 * j, braI=(me(80, 44, j), me(4, -20, j)), antI=me(20, 90, j), braD=(me(80, 44, j), me(4, -20, j)), antD=me(20, 90, j), cab=(0, 0)); s.raiz.location.z += .35 * math.sin(math.pi * j); s.cara(enfado=.9, parp=.15); luz3(E, (.2, 0), 1.2, 1., h=1.2); q = su(t / d); E.mira((me(3.9, 3.4, q), me(-.3, .1, q), 1.2), (.1, .0, me(1.15, 1.25, q)), 24, me(2, -2, q))


# ---------- diez anos serios ----------
def p11(E): E.base('ocaso', CALLE, 'fbhpn')
def m11(E, t, d):
    """Todos en fila, serios, mientras los dias pasan por encima."""
    u = (t / d * 2.) % 1; a = 'dia' if t / d * 2 % 2 < 1 else 'ocaso'; comun.ambiente(E, 'dia', 'ocaso', .5 - .5 * math.cos(t / d * 12.5), sol=(-140 + 200 * t / d, 40 + 16 * math.sin(t / d * 12.5)))
    for i, (n, x, y, g) in enumerate((('f', -.4, -1.25, 12), ('b', -.4, -.45, 4), ('h', -.4, .45, -4), ('p', -.4, 1.25, -12))): r = E.gente[n]; r.en(x, y, 0, g); r.pose(braI=(34, -14), antI=70, braD=(34, -14), antD=70, cab=(3 + 2 * math.sin(t * 2 + i), 0)); r.cara(pena=.6, parp=max(.45, parpadeo(t, .4 + .3 * i)))
    n = E.n; n.en(.45, .0, 0, 0); n.pose(braI=(20, -8), antI=60, braD=(20, -8), antD=60, cab=(0, 10 * math.sin(t * 2.4))); n.cara(pena=.7, parp=.3); luz3(E, (0, 0), 1.1, 1.1, h=1.3); q = su(t / d); E.mira((me(4.4, 3.6, q), me(-.5, .2, q), me(1.35, 1.2, q)), (-.2, .0, me(1.18, 1.06, q)), 24, me(-2, 2, q))


# ---------- el pozo ----------
def p12(E): E.base('dia', PRADO + ('tablon',), 'n')
def m12(E, t, d):
    """La nina cruza dando saltitos por encima del pozo. La tabla cruje."""
    u = t / d; x = me(-2.1, .1, u); n = E.n; w = math.sin(t * 14); n.en(*zz(x, 0, .10 * (abs(x) < 1.75) + .16 * abs(math.sin(t * 7)) * (1 - en(u, .8, .95))), 0); n.pose(musI=(40 * w, 2), musD=(-40 * w, 2), braI=(-30 * w, 24), braD=(30 * w, 24), antI=20, antD=20, cab=(8, 0)); n.cara(pena=.4, parp=.2, susto=en(u, .8, .95)); E.grupos['tablon'].location = Z + Vector((0, 0, -.06 * en(u, .8, 1.))); luz3(E, zz(0, 0, 0), 1.2, 1.1, h=.9); q = su(u); E.mira(zz(me(3.9, 3.1, q), me(1.1, .4, q), me(2.1, 1.8, q)), zz(-.5, .0, me(.45, .35, q)), 24, me(3, -2, q))
def p13(E): E.base('dia', PRADO + ('rotos',), 'n')
def m13(E, t, d):
    """Desde arriba: cae, cada vez mas pequena, hasta que no se ve."""
    z = -.3 - 11. * max(0, t - .05) ** 1.7; w = math.sin(t * 17); n = E.n; n.en(*zz(.1, 0, max(z, FONDO + .6)), 0); n.pose(braI=(40, 120 + 10 * w), antI=10, braD=(40, 120 - 10 * w), antD=10, musI=(50 * w, 20), musD=(-50 * w, 20), cab=(-50, 0)); n.raiz.rotation_euler = (rad(40 * t), rad(-60), 0); n.cara(susto=1, boca=1)
    for i, o in enumerate(E.rot): o.location = ((.5, -.6, .4, -.5)[i], (.5, .55, -.6, -.5)[i], max(FONDO, z * (.7 + .12 * i) + .3)); o.rotation_euler = (rad(200 * t + 60 * i), rad(140 * t), rad(50 * i))
    foco(E.k1, zz(.6, .4, 5), zz(0, 0, -6), 900, CAL, 1.2); foco(E.k2, zz(2.5, -2.5, 3.), zz(0, 0, 0), 160, FRI, 1.5); q = su(t / d); E.mira(zz(me(1.6, 1.1, q), .15, me(4.3, 3.3, q)), zz(.0, .0, -3), 22, me(0, 14, q))
def p14(E): E.base('dia', ('prado', 'rotos'), 'n')
def m14(E, t, d):
    """Desde dentro del pozo, mirando abajo: la nina salta con los brazos en alto y no llega a nada."""
    w = math.sin(t * 11); k = (t * 1.7) % 1; n = E.n; n.en(*zz(-.25, .1, FONDO + .5 * math.sin(math.pi * min(1, k * 1.5))), 0); n.pose(braI=(168 + 8 * w, 8), antI=10, braD=(168 - 8 * w, 8), antD=10, musI=(20 * w, 8), musD=(-20 * w, 8), cab=(-44, 0), tor=(-8, 0)); n.cara(pena=1, susto=.8, boca=.5)
    for i, o in enumerate(E.rot): o.location = ((-.9, .7, .2, -.6)[i], (-.8, .8, -1.1, 1.0)[i], FONDO + .10 + .05 * i); o.rotation_euler = (rad(6 * i), rad(8), rad(50 * i))
    foco(E.k1, zz(.3, .3, FONDO + 8), zz(-.2, 0, FONDO), 420, (214, 228, 255), .9); foco(E.k2, zz(1.0, -.8, FONDO + 2.6), zz(-.3, 0, FONDO + .8), 26, (255, 206, 160), .6); q = su(t / d); E.mira(zz(me(1.35, 1.25, q), .1, FONDO + me(3.6, 5.2, q)), zz(-.35, .05, FONDO + .55), 20, me(-5, 6, q))
def p15(E): E.base('dia', ('prado', 'nubes', 'cuerda'), 'sfp')
def m15(E, t, d):
    """Desde dentro: tres caras asomadas al borde y una cuerda que baja... y se queda corta."""
    k = en(t, .05, .64); w = math.sin(t * 9); s = E.s; s.en(*zz(-1.95, 0, 0), 0); s.pose(alto=-2.5, musI=(50, 12), panI=-70, musD=(20, 12), panD=-60, tor=(58, 0), cab=(8 + 4 * w, 0), braI=(66 + 16 * math.sin(t * 16) * (1 - k), -4), antI=6, braD=(66 - 16 * math.sin(t * 16) * (1 - k), -4), antD=6); s.cara(pena=1, susto=.6, boca=.5 * k); h = E.mano(s, 'D'); g = E.grupos['cuerda']; g.location = (h.x, h.y + .06, h.z); g.rotation_euler = (rad(4 * w * k), rad(3 * w), 0); E.cue.scale.z = me(.10, .80, k)
    for n, y, a in (('f', 1.0, -20), ('p', -1.05, 20)): r = E.gente[n]; r.en(*zz(-1.9, y, 0), a); r.pose(alto=-1, tor=(50, 0), cab=(12, 0), braI=(30, 6), antI=60, braD=(30, 6), antD=60); r.cara(pena=1, susto=.7, boca=.3)
    foco(E.k1, zz(.9, .6, -3.2), zz(-1.2, 0, .8), 210, CAL, 1.); foco(E.k2, zz(.6, -.8, -8.5), zz(-.6, 0, -4), 120, FRI, 1.); q = su(t / d); E.mira(zz(1.1, me(.5, .2, q), me(-6.6, -7.4, q)), zz(-.75, .0, me(-1.4, -2.2, q)), 20, me(-4, 4, q))


# ---------- el pez, otra vez ----------
def p16(E): E.base('dia', CALLE + ('barrilab', 'pez'), 's')
def m16(E, t, d):
    """Abres el barril. Sacas el pez y lo levantas como una espada."""
    k = en(t, .18, .48); w = math.sin(t * 30) * (1 - k); E.grupos['barrilab'].location = (.55, -.45, -.0625); s = E.s; s.en(-.15, .0, 0, me(-14, 0, k)); s.pose(braD=(me(54, 172, k), me(4, 8, k)), antD=me(20, 6, k), braI=(14, 12), antI=60, tor=(me(30, -4, k), 0), cab=(me(10, -12, k), 0)); s.cara(enfado=.7 * k, susto=.15); h = E.mano(s, 'D'); E.pez.location = (h.x + .04, h.y, h.z + .30 * k); E.pez.rotation_euler = (0, rad(me(0, 45, k)), rad(90)); E.pez.scale = (1.15,) * 3; luz3(E, (.1, 0), 1.3, 1.1, h=1.5); foco(E.k4, (-2.2, .0, 2.8), (0, 0, 2.3), 130 * k, (255, 220, 140), .8); q = su(t / d); E.mira((me(3.7, 3.2, q), me(.3, -.1, q), .85), (.0, -.06, me(1.35, 1.66, q)), 24, me(-4, 3, q))
def p17(E): E.base('dia', ('prado', 'nubes', 'pez'), 'sfp')
def m17(E, t, d):
    """En el borde del pozo: respiras hondo... y te resbalas con el pez a proposito."""
    a = en(t, .0, .25); k = en(t, .28, .52); c = en(t, .56, .84); s = E.s; z = .75 * math.sin(math.pi * min(1, max(0, (t - .28) / .56))) if t < .84 else 0; s.en(*zz(-3.0 + .25 * a, .0, z), 0); s.pose(alto=-9.6 * c, musI=(me(30 * (1 - a), 118, k) - 26 * c, 6 + 16 * c), panI=-20 * (1 - c), musD=(me(0, 96, k) - 8 * c, 6 + 16 * c), panD=-10, braI=(30, 20 + 120 * k - 60 * c), antI=20, braD=(30, 20 + 120 * k - 60 * c), antD=20, tor=(-46 * k + 50 * c, 0), cab=(-10 * k + 6 * c, 0)); s.cara(susto=.9 * k, boca=.9 * k * (1 - .4 * c)); j = en(t, .30, .96); E.pez.location = mv(zz(-2.45, .05, .06), zz(-2.72, .0, 1.25), j) + Vector((0, 0, 1.2 * math.sin(math.pi * j))); E.pez.rotation_euler = (rad(90 * (1 - k)), rad(720 * j), rad(90))
    for n, y, g in (('f', 1.35, -16), ('p', -1.4, 16)): r = E.gente[n]; quieto(r, Z.x - 3.9, Z.y + y, g, t, z=Z.z); r.cara(susto=.9 * k, boca=.4 * k)
    luz3(E, zz(-2.8, 0, 0), 1.3, 1.1, h=1.); q = su(t / d); E.mira(zz(me(1.6, 1.0, q), me(.5, .1, q), 1.0), zz(-2.9, .0, me(1.02, .84, q)), 24, me(3, -2, q))


# ---------- la risa de abajo ----------
def p18(E): E.base('oscuro', ('prado',) + JA, 'n')
def m18(E, t, d):
    """Oscuridad. Dos ojos. Un moflete que tiembla, y un HA pequenito."""
    k = en(t, d * .5, d * .68); w = math.sin(t * 32) * (1 - k) * en(t, .3, .6); n = E.n; n.en(*zz(-.3, .012 * w, FONDO), 0)
    if k < .5: n.pose(braI=(40, -14), antI=80, braD=(40, -14), antD=80, cab=(4 + 2 * w, 2 * w)); n.cara(susto=.6, pena=.8 * (1 - en(t, .3, .6)))
    else: E.carcajada('n', *zz(-.3, 0, FONDO + .25 * en(t, d * .62, d + .2)), 0, t, musI=(10, 4), musD=(6, 4))
    E.hincha(dict(n=en(t, .3, .6) * (1 - k))); foco(E.k1, zz(.3, .2, FONDO + 5), zz(-.3, 0, FONDO + .6), me(70, 170, k), (200, 220, 255), .6); foco(E.k2, zz(1.0, -.8, FONDO + 1.1), zz(-.3, 0, FONDO + .8), me(7, 22, k), (255, 206, 150), .5); q = su(t / d); E.mira(zz(me(1.45, 1.3, q), me(-.2, .0, q), FONDO + .75), zz(-.3, .0, FONDO + me(.80, .92, q)), 22, me(-4, 3, q)); E.rie(t, zz(.0, 0, FONDO + 1.22), .42 * k, 6)
def p19(E): E.base('dia', ('prado', 'nubes') + JA, 'nsfp')
def m19(E, t, d):
    """Y sube: sale del pozo riendose, hacia el sol. Tu alargas la mano."""
    z = me(-1.2, 1.55, sal(t / (d * .9))); E.carcajada('n', *zz(.1, 0, z), 0, t); k = en(t, .35, .7); s = E.s; s.en(*zz(-1.95, -.92, 0), 22); s.pose(braI=(me(40, 104, k), 4), antI=14, braD=(30, 12), antD=40, tor=(10, 0), cab=(me(20, -14, k), 0)); s.cara(boca=.7 * k, susto=.5, pena=.3 * (1 - k))
    for n, y, g in (('f', 1.35, -18), ('p', -2.1, 24)): r = E.gente[n]; r.en(*zz(-2.5, y, 0), g); r.pose(braI=(me(30, 60, k), me(6, 120, k)), antI=40, braD=(me(30, 60, k), me(6, 120, k)), antD=40, cab=(me(16, -12, k), 0)); r.cara(boca=.8 * k, susto=.6)
    luz3(E, zz(-.6, 0, 0), 1.35, 1.2, h=1.3); foco(E.k4, zz(-2.5, .3, 4.5), zz(0, 0, 1.6), 200, (255, 226, 150), .8); q = su(t / d); E.mira(zz(me(4.2, 3.8, q), me(.5, .1, q), me(1.7, 1.25, q)), zz(-.3, .0, me(.75, 1.65, q)), 22, me(-3, 2, q)); E.rie(t, zz(.5, 0, z + .9), .7, 8)
def p20(E): E.base('dia', CALLE + JA + GLO, 'spfbh')
def m20(E, t, d):
    """Toda la calle a carcajadas, despegando uno tras otro; te agarras a la pierna del panadero."""
    k = en(t, d * .45, d * .7); zp = me(.0, .42, su(t / d)); E.vuelan(t, SUBE)
    for i, (n, x, y) in enumerate((('f', -1.5, -1.35), ('b', -2.1, 1.35), ('h', -3.2, -.5))): E.carcajada(n, x, y, .25 + .16 * i + (.55 + .1 * i) * t, (14, -14, 6)[i], t, i * 2.)
    _cuelga(E, t, 0, 0, zp); 
    if k < 1: s = E.s; s.raiz.location = Vector(s.raiz.location).lerp(Vector((.35, -.05, -.0625)), 1 - k)
    luz3(E, (-.3, 0, zp), 1.3, 1.2, h=1.6); q = su(t / d); E.mira((me(5.0, 4.3, q), me(-.3, .45, q), me(1.3, 1.12, q)), (me(-.6, 0, q), me(.1, .72, q), me(1.55, 2.04, q)), 20, me(3, 0, q)); E.rie(t + .5 - d, _boca(E), .75, 9)


def _dos(m):
    """Dos pasadas: lo que mira a la camara usa la del fotograma y no la del plano anterior."""
    def f(E, t, d): m(E, t, d); m(E, t, d)
    return f
PLANOS = {'p%02d' % k: (globals()['p%02d' % k], _dos(globals()['m%02d' % k])) for k in range(1, 21)}
