# En esta aldea el ultimo en sentarse muere. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import sillas
from comun import *
import comun
from sillas import R

FRASES = ["In this village, the last one to sit dies.", "There are twelve chairs. And you make thirteen.", "The bell rings. You make it. She doesn't.", "And one chair turns to dust.",
          "So nobody gets up anymore. Not to eat. Not to sleep.", "Then they start stealing chairs.", "Until there's two of you. And one chair.", "And he's closer.", "The bell rings. And he breaks it.",
          "Because if nobody sits, nobody's last.", "One day. Two days. Three.", "But he's very old.", "And if he sits before you do..."]
PAUSA = [.25, .3, .3, .3, .3, .3, .25, .3, .35, .3, .25, .2, 0]
BLOQUES = [(0, 1), (2, 3), (4, 5), (6, 8), (9, 10), (11, 12)]
ENTRA = [0, (0, 1.12, 0), 1, (1, .86, 0), 2, (2, .77, 0), (2, 1.44, 0), 3, 4, (4, 1.30, 0), (4, 1.98, 0), 5, 6, (6, .93, 0), 7, 8, (8, .72, 0), 9, (9, 1.05, 0), 10, 11, 12]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .5)
construir = sillas.Plaza
CAL, FRI, NAR, ELE = (255, 226, 190), (190, 214, 255), (255, 170, 100), (176, 204, 255)


def luz3(E, c, k=1., a=CAL, b=FRI, z=2.4):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y = c; foco(E.k1, (x + 3.0, y + 2.4, z + 1.2), (x, y, 1.2), 190 * k, a, 1.6); foco(E.k2, (x + 2.6, y - 2.8, z), (x, y, 1.1), 90 * k, b, 2.); foco(E.k3, (x - 3.0, y + .8, z + 1.8), (x, y, 1.6), 170 * k, b, 1.2)
def quieto(s, x, y, g, t, f=0., **p): r = math.sin(t * 2.2 + f); s.en(x, y, 0, g); d = dict(braI=(8 + 3 * r, 7), braD=(8 - 3 * r, 7), antI=16, antD=16, tor=(2 + 1.5 * r, 0), cab=(3 * r, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def corre(s, f, k=1., **p): s_ = math.sin(f) * k; d = dict(musI=46 * s_, musD=-46 * s_, braI=(-50 * s_ + 14, 6), braD=(50 * s_ + 14, 6), tor=(14, 6 * s_), cab=(0, -6 * s_)); d.update(p); s.pose(**d)
def viejo(E, x, y, g, t, k=0., **p):
    """El viejo: encorvado sobre su baston, que le tiembla. k: cuanto se le doblan las piernas."""
    v = E.v; w = math.sin(t * 23) * (1 + 2.2 * k); v.en(x, y, 0, g); d = dict(alto=-3.4 * k, musI=(30 * k + w, 3 + 5 * k), musD=(24 * k - w, 3 + 5 * k), tor=(24 + 12 * k, 0), cab=(-16 - 6 * k, 3 * math.sin(t * 3)), braD=(46 + w, 4), antD=26, braI=(10 + w, 6), antI=20); d.update(p); v.pose(**d); a = rad(g); c, e = math.cos(a), math.sin(a); E.bas.parent = None; E.bas.location = (x + .72 * c + .30 * e, y + .72 * e - .30 * c, 0); E.bas.rotation_euler = (rad(1.5 * w), rad(4 + 1.2 * w), a)
ELLOS = 'bcdefghik'


def _sentados(E, t, **p):
    """Los que ya se han sentado: seis al fondo y dos pegados al que cae, agarrados a su silla."""
    E.corro(range(1, 11)); E.silla(0, -.75, -1.08, 6); E.silla(11, -.75, 1.10, -6)
    for i, (s, n) in enumerate(((E.h, 0), (E.k, 11), (E.b, 6), (E.c, 5), (E.d, 7), (E.e, 4), (E.f, 8), (E.g, 3))): E.sienta(s, n, t, i, **p); s.cara(susto=1, pena=.6, boca=.5 * (i > 1))


CAE = .86                                                                         # segundo de p01 en que el chamuscado se deshace
def p01(E): E.base('tormenta', ('mundo', 'campana', 'sillas', 'nub', 'nuc', 'som', 'quemados'), 'pzbcdefghk')
def m01(E, t, d):
    """Todos sentados menos uno: le cae el rayo, se queda negro, parpadea y se deshace en carbon. El sombrero cae encima."""
    p, z = E.p, E.z; _sentados(E, t, tor=(-4, 0)); E.quema([(0, 0)]); E.nube((0, 0), 4.0, 1.25, .9 * golpe(t, 0, .5)); k = E.cae(t, (0, 0), 4.1, 3, 1.95); w = math.sin(t * 70); n = t >= .27; p.ver(not n); z.ver(n and t < CAE); u = en(t, .30, .52)
    for s in (p, z): s.en(0, 0, .10 * (1 - en(t, .14, .27)), 0); s.pose(braI=(me(150, 34, u) + 6 * w * (1 - u), me(40, 30, u)), braD=(me(150, 34, u) - 6 * w * (1 - u), me(40, 30, u)), antI=20, antD=20, musI=(6 * w * (1 - u), 12), musD=(-6 * w * (1 - u), 12), tor=(me(-10, 4, u), 0), cab=(me(-20, 0, u), 8 * w * (1 - u))); s.cara(susto=1, pena=me(1, .3, u), boca=1 - n, **(dict(parp=1. * (.56 < t < .63 or .70 < t < .77)) if s is z else {}))
    h = min(t, CAE + .3); v = max(0, t - CAE); y = 2.0 + 1.1 * math.sin(math.pi * min(1, t / .80)) * (t < .80); E.som.location = (0, 0, max(.52, y - .02 - 4.5 * v * v)); E.som.rotation_euler = (rad(360 * su(min(1, t / .80))), 0, rad(18 * min(1, v * 4))); E.ens(E.som, True); E.cen.en(t - CAE)
    if n: E.hu.en(E.cam, t + 3, (0, 0, max(.5, 2.0 - 3 * v)), (.12, .12), .7, .26, .4)
    luz3(E, (0, 0), 1., ELE, FRI); foco(E.k4, (-1.4, .2, 3.6), (-4, 0, .8), 160 + 260 * k, ELE, 1.5); q = su(t / d); E.mira(Vector((me(4.9, 4.4, q), me(-.7, -.45, q), me(1.15, 1.25, q))) + temblor(t, .012 + .07 * golpe(t, 0, .4)), (-.2, 0, me(1.55, 1.25, q)), me(24, 25, q), me(-3, 0, q))


def p02(E): E.base('tormenta', ('mundo', 'sillas', 'som', 'quemados', 'campana'), 'bcdefghk')
def m02(E, t, d):
    """Queda un monton de carbon con su sombrero encima; nadie suelta la silla."""
    _sentados(E, t, tor=(-2, 0), cab=(14, 0)); E.quema([(0, 0)]); b = abs(math.sin(min(1, t / .26) * math.pi)) * .10 * (t < .26); E.cen.en(1.4 + t); E.som.location = (0, 0, .34 + b); E.som.rotation_euler = (rad(10), rad(-6), rad(20 + 40 * min(t, .26))); E.hu.en(E.cam, t + 2, (0, 0, .5), (.10, .10), .6, .20, .3)
    foco(E.k1, (1.6, 1.4, 2.2), (0, 0, .2), 90, NAR, .8); foco(E.k2, (-1.2, -.6, 2.8), (-1.6, 0, .9), 170, FRI, 1.6); foco(E.k3, (2.4, -1.6, 2.4), (-.7, 0, .9), 120, ELE, 1.4); q = su(t / d); E.mira(Vector((me(2.9, 2.5, q), me(-.6, -.4, q), me(.62, .70, q))), (-.4, 0, me(.72, .78, q)), me(22, 24, q), 3)


DOCE = 'mbcdefghiknv'
def p03(E): E.base('dia', ('mundo', 'campana', 'sillas', 'quemados'), 's' + DOCE)
def m03(E, t, d):
    """Desde arriba: doce sillas en corro, un vecino delante de cada una, y tu en medio."""
    E.quema([(1.1, .6), (-1.3, -.7)]); q = su(t / d); s = E.s; quieto(s, 0, 0, 40 + 200 * q, t, 0, cab=(4, 26 * math.sin(t * 5)), braI=(20, 18), braD=(20, 18))
    for i, n in enumerate(DOCE): a = 30 * i; z = getattr(E, n); quieto(z, (R - .85) * math.cos(rad(a)), (R - .85) * math.sin(rad(a)), a + 180, t, i, cab=(-6, 0), tor=(6, 0)); z.cara(enfado=.4)
    E.mira((me(2.6, 1.0, q), me(-1.4, -.4, q), me(11.4, 9.8, q)), (0, 0, 0), 17.5, me(-18, 4, q))


def p04(E): E.base('dia', ('mundo', 'campana', 'sillas'), 's' + DOCE)
def m04(E, t, d):
    """Cuentas sillas con el dedo y el dedo acaba en ti."""
    s = E.s; c = d * .42; k = en(t, c, c + .22); s.en(0, 0, 0, -14); s.pose(braD=(me(84, 66, k), me(20 - 34 * math.sin(t * 8), -30, k)), antD=me(6, 112, k), braI=(10, 8), antI=16, cab=(me(-2, 14, k), me(24 * math.sin(t * 8), 0, k)), tor=(3, 0)); s.cara(susto=.9 * k, pena=k, mira=0, boca=.35 * k, parp=parpadeo(t, c))
    for i, n in enumerate(DOCE): a = 30 * i; z = getattr(E, n); quieto(z, (R - .85) * math.cos(rad(a)), (R - .85) * math.sin(rad(a)), a + 180, t, i, cab=(-2, 0), tor=(5, 0)); z.cara(enfado=.6); z.ver(4 <= i <= 8)
    luz3(E, (0, 0), 1.); q = su(t / d); E.mira(Vector((me(3.0, 1.95, q), me(-.75, -.45, q), me(1.35, 1.55, q))) + temblor(t, .008), (0, 0, me(1.42, 1.60, q)), 27, me(4, -1, q))


def p05(E): E.base('dia', ('mundo', 'campana', 'nubes'), 'bcd')
def m05(E, t, d):
    """La campana, sola, se pone a sonar; debajo, las cabezas se giran y echan a correr."""
    E.campanada(t - .06); [(quieto(z, x, y, me(180, g, en(t, .18, .32)), t, i), z.cara(susto=en(t, .1, .2), boca=.6 * en(t, .1, .2))) for i, (z, x, y, g) in enumerate(((E.b, -5.3, -.95, -40), (E.c, -5.0, 1.75, 20), (E.d, -7.4, 1.6, 30)))]
    for z in (E.b, E.c, E.d): z.raiz.location.z = .12 * abs(math.sin(max(0, t - .3) * 14))
    foco(E.k1, (-3.2, -1.6, 4.2), (-5.5, .5, 2.6), 160, CAL, 1.); foco(E.k3, (-7.4, 1.4, 3.6), (-5.5, .5, 2.6), 130, FRI, 1.); q = su(t / d); E.mira(Vector((me(-1.5, -2.0, q), me(-.2, .1, q), me(1.6, 1.8, q))) + temblor(t, .01 + .05 * golpe(t, .14, .5)), (-5.4, .5, me(2.35, 2.45, q)), 24, me(-8, 5, q))


def p06(E): E.base('dia', ('mundo', 'campana', 'sillas'), 'sbcdemn')
def m06(E, t, d):
    """Te tiras de culo a la ultima silla libre y te agarras."""
    s = E.s; G = d * .46; E.corro(12); g = en(t, G - .16, G); x, y = R - .22, 0.
    if t < G: q = t / G; s.en(me(.6, x, q), me(-.7, 0, q), .30 * math.sin(max(0, q - .55) / .45 * math.pi) * (q > .55), me(12, 180, g)); corre(s, t * 20, 1 - g, braI=(40, 50), braD=(40, 50)); s.j['musI'].rotation_euler.y -= rad(80 * g); s.j['musD'].rotation_euler.y -= rad(80 * g)
    else: b = golpe(t, G, .3); E.silla(0, R + .10 * b * math.sin((t - G) * 40), 0, 180 + 4 * b); E.sienta(s, 0, t, 0, tor=(-14 * b + 8, 0), cab=(10 * b, 14 * math.sin(t * 9)), braI=(6, 14), braD=(6, 14))
    s.cara(susto=.6, enfado=.4 * (t < G), pena=.5 * (t > G), boca=.7); E.pol.P = E.pie * (1, 1, .05) + np.array((R, 0, 0)); E.pol.en(E.cam, t - G)
    for i, (z, n) in enumerate(((E.b, 1), (E.c, 11), (E.d, 2), (E.e, 10))): E.sienta(z, n, t, i, tor=(6, 0)); z.cara(susto=.9, boca=.4)
    m = E.m; m.en(me(-2.2, 1.2, t / d), me(1.6, .7, t / d), 0, -12); corre(m, t * 18, 1, braI=(70, 14), braD=(70, 14)); m.cara(susto=1, pena=1, boca=.8); E.n.ver(False)
    foco(E.k1, (1.2, -2.2, 3.), (R, 0, .9), 170, CAL, 1.4); foco(E.k2, (1., 2., 1.8), (R, 0, .9), 80, FRI, 1.6); q = su(t / d); E.mira(Vector((me(.2, .9, q), me(-2.0, -1.4, q), me(.75, 1.0, q))) + temblor(t, .015 + .06 * golpe(t, G)), (me(2.4, 3.4, su(min(1, t / G))), 0, me(1.1, 1.05, q)), 23, me(6, -2, q))


def p07(E): E.base('dia', ('mundo', 'campana', 'sillas', 'nub', 'nuc'), 'smbcd')
def m07(E, t, d):
    """Ella llega un paso tarde, se agarra a tu respaldo y se le hace de noche encima."""
    m, s = E.m, E.s; G = d * .70; E.sienta(s, 0, t, 0, cab=(-8, 30), tor=(-6, 12), braI=(8, 12), braD=(8, 12)); s.cara(susto=1, pena=1, boca=.3); k = en(t, d * .25, d * .6); h = sal(t / .22); m.en(me(1.7, 2.35, h), me(.75, .55, h), 0, -22); m.pose(braI=(me(40, 74, h), 8), braD=(me(40, 74, h), -4), antI=14, antD=14, tor=(18 - 14 * k, 0), cab=(me(12, -26, k), 0), musI=-12, musD=14); m.cara(susto=1, pena=1, boca=.35 + .4 * k)
    ambiente(E, 'dia', 'tormenta', k); E.nube((2.35, .55), 4.0, sal((t - d * .12) / .4) * 1.2, .9 * golpe(t, G, .5)); z = E.cae(t - G, (2.35, .55), 4.1, 5, 2.0)
    E.silla(11, 0, 0, 0, False); [(E.sienta(q_, n, t, i), q_.cara(susto=1, pena=.7)) for i, (q_, n) in enumerate(((E.b, 1), (E.c, 3), (E.d, 2)))]
    foco(E.k1, (1.4, -2.4, 2.8), (2.6, .4, 1.3), 150 * (1 - .5 * k), CAL, 1.2); foco(E.k2, (.4, 2.2, 1.6), (2.6, .4, 1.3), 80, FRI, 1.5); q = su(t / d); E.mira(Vector((me(2.3, 2.6, q), me(-2.9, -2.6, q), me(1.3, 1.05, q))) + temblor(t, .01 + .08 * golpe(t, G)), (2.92, .32, me(1.2, 1.5, q)), me(27, 24, q), me(-4, 2, q))


def p08(E): E.base('tormenta', ('mundo', 'sillas', 'quemados', 'campana'), 'sbcde')
def m08(E, t, d):
    """La silla de al lado se deshace en astillas; la flor de ella, en la mancha."""
    G = d * .30; E.quema([(1.75, .95)]); E.rompe(t - G, 1); a = rad(30); s = E.s; E.sienta(s, 0, t, 0, tor=(4, 8 + 20 * en(t, G, G + .2)), cab=(4, 34 * en(t, G - .1, G + .1)), braI=(8, 12), braD=(8, 12)); s.cara(susto=.9, pena=1, boca=.3); E.pol.P = E.pie * (1, 1, .3) + np.array((R * math.cos(a), R * math.sin(a), .1)); E.pol.en(E.cam, t - G)
    for i, (q_, n) in enumerate(((E.b, 2), (E.c, 11), (E.d, 3), (E.e, 10))): E.sienta(q_, n, t, i, cab=(6, -30 if n in (2, 3) else 30)); q_.cara(susto=1, pena=.6)
    w = .02 * math.sin(t * 60) * (t < G); E.sil[1].location.x += w; foco(E.k1, (.6, .2, 2.8), (3.1, 1.6, .5), 170, CAL, 1.); foco(E.k2, (1.2, 3.4, 1.8), (3.1, 1.4, .6), 90, FRI, 1.5); q = su(t / d); E.mira(Vector((me(.5, .9, q), me(.1, .3, q), me(1.35, 1.15, q))) + temblor(t, .006 + .04 * golpe(t, G)), (3.3, me(.95, .78, q), .80), 21, me(4, -2, q))


QUEDAN = [0, 2, 3, 5, 6, 7, 9, 10]
def atados(E, t, L, **p):
    for i, (z, n) in enumerate(L):
        E.sienta(z, n, t, i, **p); bpy.context.view_layer.update()
        if i < 5: E.so[i].ata(E.sil[n].matrix_world)
def p09(E): E.base('ocaso', ('mundo', 'campana', 'sillas', 'quemados', 'solp'), 'sbcdefgh')
def m09(E, t, d):
    """Al atardecer siguen todos sentados, atados a la silla."""
    E.corro(QUEDAN); E.quema([(1.75, .95), (0, 0), (-1.4, 1.6), (.5, -1.9)]); atados(E, t, ((E.s, 0), (E.b, 2), (E.c, 3), (E.d, 10), (E.e, 9), (E.f, 5), (E.g, 6), (E.h, 7)), tor=(8, 0), cab=(12, 0)); [z.cara(pena=.7, parp=.35) for z in (E.b, E.c, E.d, E.e, E.f, E.g, E.h)]; E.s.cara(pena=.8, parp=.3); E.s.j['braI'].rotation_euler.y = rad(-20)
    luz3(E, (1.5, 0), 1.7, CAL, FRI); foco(E.k4, (0, 0, 6), (0, 1.5, .5), 420, CAL, 3.); q = su(t / d); E.mira((me(-1.8, -.4, q), me(-7.0, -6.4, q), me(4.6, 3.8, q)), (0, .1, .35), 21, me(-3, 2, q))


def p10(E): E.base('ocaso', ('mundo', 'sillas', 'pan', 'campana'), 'bcd')
def m10(E, t, d):
    """Un pan en el suelo, a un palmo de los dedos, y no llega."""
    b = E.b; E.corro(QUEDAN); k = .5 + .5 * math.sin(t * 7); E.sienta(b, 10, t, 0, tor=(46 + 5 * k, 0), cab=(-34, 0), braD=(88 + 6 * k, 0), antD=2, braI=(-30, 16), antI=30); bpy.context.view_layer.update(); E.so[0].ata(E.sil[10].matrix_world); b.cara(pena=1, susto=.4, boca=.5); a = rad(300); c, e = -math.cos(a), -math.sin(a); x, y = E.sil[10].location.x, E.sil[10].location.y; P = (x + 1.75 * c + .2, y + 1.75 * e, .06); E.pan.location = P; E.pan.rotation_euler = (rad(90), 0, rad(50)); E.sienta(E.c, 9, t, 1); E.c.cara(pena=.6); E.sienta(E.d, 0, t, 2); E.d.cara(pena=.6)
    foco(E.k1, (P[0] + 1.2, P[1] + .3, 1.8), (x + c, y + e, .6), 80, NAR, 1.); foco(E.k2, (P[0] - 1.4, P[1] + 1.2, 1.4), (x + c, y + e, .6), 45, FRI, 1.2); q = su(t / d); E.mira((x + 1.0 * c + me(2.9, 2.5, q) * -e * (-1), y + 1.0 * e + me(2.9, 2.5, q) * -c, me(.62, .55, q)), (x + 1.0 * c, y + 1.0 * e, me(.66, .60, q)), 16.5, me(4, 0, q))


def p11(E): E.base('noche', ('mundo', 'sillas', 'estrellas', 'luna', 'campana'), 'scdef')
def m11(E, t, d):
    """De noche, todos con los ojos como platos; a uno se le cierran y el de al lado le da un codazo."""
    E.corro([4, 5, 6, 7, 8]); [E.silla(n, -3.5 + .10 * abs(n - 6), 1.08 * (6 - n), 180 - 180 - 3 * (6 - n)) for n in (4, 5, 6, 7, 8)]; L = ((E.s, 6), (E.c, 5), (E.d, 7), (E.e, 4), (E.f, 8)); atados(E, t, L, tor=(4, 0), cab=(0, 0)); [z.cara(susto=1, parp=0) for z, _ in L]; c = E.c; G = d * .55; k = en(t, 0, G * .9) * (t < G); c.cara(parp=.9 * k, susto=1 * (t >= G), pena=.6, boca=.5 * (t >= G)); c.j['cab'].rotation_euler.y = rad(26 * k - 10 * golpe(t, G)); s = E.s; h = en(t, G - .1, G) - en(t, G + .15, G + .4); s.j['braD'].rotation_euler = (-rad(8 + 62 * h), -rad(20), 0); s.j['cab'].rotation_euler.z = rad(-30 * h); s.cara(susto=.9, parp=0, enfado=.5 * h)
    foco(E.k1, (-1., -1.8, 2.6), (-3.4, .5, 1.1), 130, ELE, 1.4); foco(E.k2, (-1., 2.4, 1.2), (-3.4, .5, 1.1), 60, NAR, 1.6); q = su(t / d); E.mira((me(.3, -.1, q), me(.2, .45, q), me(1.30, 1.26, q)), (-3.4, .50, 1.16), 23, me(-3, 0, q))


def p12(E): E.base('noche', ('mundo', 'sillas', 'estrellas', 'luna', 'campana', 'quemados'), 'scde')
def m12(E, t, d):
    """Uno se lleva a rastras la silla de otro, con el dueno dormido encima. Tu lo ves."""
    c, z, s = E.c, E.d, E.s; E.corro([5, 6, 7]); E.quema([(0, 0), (-1.2, 1.3)]); f = t * 5; x = me(-2.2, -.6, t / d) + .10 * math.sin(f); E.silla(5, x, .25, 180, True); E.sil[5].rotation_euler.y = rad(-14 - 3 * math.sin(f)); E.sienta(c, 5, t, 0, tor=(-4, 0), cab=(-14 + 5 * math.sin(t * 3), 0, 16)); c.raiz.rotation_euler = (0, rad(-14 - 3 * math.sin(f)), rad(180)); c.raiz.location.z = .10; bpy.context.view_layer.update(); E.so[0].ata(E.sil[5].matrix_world); c.cara(parp=1, boca=.35 + .3 * math.sin(t * 3))
    z.en(x + .98, .25, .03 * abs(math.sin(f)), 180); z.pose(braI=(76, -4), braD=(76, -4), antI=6, antD=6, tor=(-16 + 6 * math.sin(f), 0), cab=(14, 40 * math.sin(t * 2.4)), musI=22 * math.sin(f), musD=-22 * math.sin(f)); z.cara(enfado=.5, mira=(math.sin(t * 5), 0)); E.silla(6, -2.9, 2.9, -65); E.sienta(s, 6, t, 0, cab=(0, 10)); s.cara(susto=1); E.sienta(E.e, 7, t, 2, cab=(20, 0, 10)); E.e.cara(parp=1)
    foco(E.k1, (x - .4, -2.8, 2.8), (x + .3, .2, .9), 230, ELE, 1.4); foco(E.k2, (x + 1.8, -2.4, 1.4), (x + .4, .2, .9), 90, NAR, 1.6); foco(E.k4, (-2., 1.2, 2.6), (-2.9, 2.9, 1.1), 90, ELE, 1.2); q = su(t / d); E.mira((x + me(.9, 1.1, q), me(-4.7, -4.3, q), me(1.35, 1.3, q)), (x + .30, .2, 1.02), 24, me(3, -1, q))


QUEM = [(2.9, 1.7), (1.6, 2.9), (0, 3.3), (-1.7, 2.8), (-2.9, 1.6), (-3.3, 0), (-2.8, -1.7), (-1.6, -2.8), (.1, -3.3), (1.7, -2.9), (2.9, -1.5)]
def p13(E): E.base('alba', ('mundo', 'campana', 'sillas', 'quemados', 'bas', 'solp'), 'sv')
def m13(E, t, d):
    """Desde arriba: once manchas negras, una silla, tu y un viejo."""
    E.corro([]); E.silla(0, 0, 0, 200); E.quema(QUEM); q = su(t / d); quieto(E.s, 3.4, -.3, 175, t, 0); viejo(E, -1.6, .3, -10, t); E.mira((me(6.4, 6.0, q), me(-.6, 0, q), me(7.6, 6.6, q)), (.75, 0, 0), 24, me(-6, 0, q)); foco(E.k3, (0, 0, 6), (0, 0, 0), 260, CAL, 1.)


def p14(E): E.base('alba', ('mundo', 'campana', 'sillas', 'quemados', 'bas'), 'sv')
def m14(E, t, d):
    """La ultima silla, y uno a cada lado."""
    E.corro([]); E.silla(0, 0, 0, 90); E.quema(QUEM); quieto(E.s, 0, 0, 0, t); E.s.en(-.2, 1.95, 0, -90); E.s.cara(enfado=.4, susto=.3); viejo(E, -.2, -1.5, 90, t); E.v.cara(enfado=.3)
    foco(E.k1, (2.4, 1.2, 2.6), (0, 0, .6), 150, CAL, 1.); foco(E.k3, (-2.2, 0, 2.4), (0, 0, .8), 160, FRI, 1.); q = su(t / d); E.mira((me(7.6, 6.6, q), .25, me(.55, .65, q)), (0, .22, me(1.25, 1.2, q)), 23, me(-2, 0, q))


def p15(E): E.base('alba', ('mundo', 'campana', 'sillas', 'quemados', 'bas'), 'sv')
def m15(E, t, d):
    """Su mano ya casi toca el respaldo; tu estas al fondo, diminuto."""
    E.corro([]); E.silla(0, 0, 0, 0); E.quema(QUEM[3:8]); k = en(t, .1, d * .7); viejo(E, -1.15, -.42, 14, t, 0, braI=(me(40, 74, k), -4), antI=6, tor=(26, 0), cab=(-18, me(0, -20, k))); E.v.cara(enfado=.5, mira=(-.4, 0)); s = E.s; s.en(6.2, .9, 0, 188); s.pose(tor=(20, 0), braI=(30, 16), braD=(-20, 16), antI=40, antD=40, musI=24, musD=-20, panD=-20, cab=(-14, 0)); s.cara(susto=.7, enfado=.5)
    foco(E.k1, (-.4, 2., 2.4), (-.6, 0, 1.), 110, CAL, 1.); foco(E.k2, (-2.4, 1.2, 1.6), (-.9, 0, 1.1), 60, FRI, 1.2); foco(E.k4, (4.6, -.6, 2.8), (6.2, .9, 1.2), 160, CAL, 1.2); q = su(t / d); E.mira(Vector((me(-3.0, -2.8, q), me(.95, 1.10, q), me(1.45, 1.3, q))) + temblor(t, .006), (me(.6, .9, q), -.16, me(1.02, 1.0, q)), 19.5, me(-4, 0, q))


def p16(E): E.base('alba', ('mundo', 'campana', 'quemados', 'solp'), 's')
def m16(E, t, d):
    """Campana, y sales disparado."""
    s = E.s; E.campanada(t - .04); E.quema(QUEM[3:8]); x = me(-3.6, -.9, max(0, t - .12) / d); s.en(x, .15, .06 * abs(math.sin(t * 17)), 0); corre(s, t * 19, 1, cab=(-4, 0), tor=(22, 5 * math.sin(t * 19))); s.cara(enfado=.8, susto=.5, boca=.8)
    foco(E.k1, (x + 2.2, 1.8, 2.6), (x, .1, 1.4), 150, CAL, 1.2); foco(E.k2, (x + 2., -1.8, 1.4), (x, .1, 1.2), 70, FRI, 1.4); foco(E.k4, (-4.2, 1.6, 4.4), (-5.5, .5, 2.7), 140, CAL, 1.); q = t / d; E.mira(Vector((x + me(2.7, 2.3, q), -.75, me(.85, 1.0, q))) + temblor(t, .035), (x - .6, .22, me(1.75, 1.6, q)), 23, me(5, -4, q))


def p17(E): E.base('alba', ('mundo', 'campana', 'sillas', 'hacha', 'quemados'), 'sv')
def m17(E, t, d):
    """No se sienta: levanta un hacha y la parte en dos."""
    v, s = E.v, E.s; G = d * .40; E.corro([]); E.silla(0, 0, 0, 20); E.quema(QUEM[3:8]); u = en(t, .0, G * .55); k = en(t, G - .16, G + .02); E.rompe(t - G, 0); a = me(30, 172, u) * (1 - k) + 40 * k; v.en(-1.05, 0, 0, 0); v.pose(braD=(a, -6), antD=10, braI=(a, -10), antI=10, tor=(me(-14 * u, 34, k), 0), cab=(me(-6, -16, k), 0), musI=14 * k, musD=-16 * k); v.cara(enfado=1, boca=.8 * (1 - k) * u); E.hac.rotation_euler = (0, rad(20), 0)
    x = me(2.6, 1.15, sal(t / (G + .1))); g = en(t, G, G + .15); s.en(x, .25, 0, 184); w = t * 19; f = 1 - g; corre(s, w, f, tor=(me(16, -16, g), 0), braI=(me(20, 70, g), me(6, 40, g)), braD=(me(20, 70, g), me(6, 40, g))); s.cara(susto=g, enfado=.5 * f, boca=.8); E.pol.P = E.pie * (1, 1, .4); E.pol.en(E.cam, t - G)
    foco(E.k1, (1.2, -2.6, 3.), (0, 0, 1.), 190, CAL, 1.4); foco(E.k2, (-1.6, -2.2, 1.6), (0, 0, 1.), 80, FRI, 1.6); foco(E.k3, (-.4, 2.4, 3.2), (0, 0, 1.2), 180, FRI, 1.); q = su(t / d); E.mira(Vector((me(.35, .1, q), me(-5.4, -4.7, q), me(1.0, 1.1, q))) + temblor(t, .008 + .07 * golpe(t, G)), (me(-.15, .05, q), 0, me(1.3, 1.2, q)), 24, me(-4, 2, q))


def resto(E, si=True):
    """Lo que queda de la silla, por el suelo."""
    E.silla(0, 0, .15, 20, False); E.rompe(6., 0)
def p18(E): E.base('alba', ('mundo', 'sillas', 'nub', 'nuc', 'campana', 'bas'), 'sv')
def m18(E, t, d):
    """Los dos de pie, sin sentarse. La nube va de uno a otro sin saber a quien darle."""
    E.corro([]); resto(E); ambiente(E, 'alba', 'tormenta', .75 * en(t, 0, .5)); x = 1.25 * math.sin(t * 3.2 + .4); E.nube((x, 0), 3.5, 1.15, .25 + .2 * math.sin(t * 21)); s = E.s; s.en(1.25, 0, 0, 180); a = -24; s.pose(cab=(a, 0), tor=(-4, 0), braI=(14, 14), braD=(14, 14), antI=30, antD=30); s.cara(susto=.8, pena=.6, boca=.2); viejo(E, -1.25, 0, 0, t, 0, cab=(-40, 0), tor=(14, 0)); E.v.cara(susto=.5, enfado=.2)
    foco(E.k1, (1., -2.8, 2.4), (0, 0, 1.3), 170, CAL, 1.4); foco(E.k2, (-1.6, -2.4, 1.4), (0, 0, 1.2), 90, FRI, 1.6); bombilla(E.b2, (x, -.2, 3.1), 60, ELE); q = su(t / d); E.mira(Vector((me(.5, .15, q), me(-6.2, -5.7, q), me(.75, .85, q))), (0, 0, me(1.95, 2.0, q)), 22, me(3, 0, q))


def p19(E): E.base('tormenta', ('mundo', 'nub', 'nuc'), 'sv')
def m19(E, t, d):
    """Desde el suelo: las dos caras miran a la nube, que se queda quieta encima."""
    s = E.s; E.nube((0, 0), 5.0, 1.7, .2 + .25 * abs(math.sin(t * 9))); s.en(.62, 0, 0, 180); s.pose(cab=(-34, 0), tor=(0, 0), braI=(10, 12), braD=(10, 12)); s.cara(susto=.9, pena=.4, boca=.2); E.v.en(-.70, 0, 0, 0); E.v.pose(cab=(-34, 0), tor=(8, 0), braI=(10, 8), braD=(10, 8)); E.v.cara(susto=.8, boca=.3)
    foco(E.k1, (.4, -1.8, 1.2), (0, 0, 1.8), 90, CAL, 1.2); foco(E.k2, (-.4, 1.8, 1.4), (0, 0, 1.8), 60, FRI, 1.2); bombilla(E.b2, (0, 0, 4.2), 90, ELE); q = su(t / d); E.mira((me(.12, -.05, q), me(-2.5, -2.3, q), .45), (0, .05, me(1.75, 1.85, q)), 13, me(-5, 3, q))


def p20(E): E.base('dia', ('mundo', 'nub', 'nuc', 'estrellas', 'luna', 'solp', 'campana', 'bas', 'sillas'), 'sv')
def m20(E, t, d):
    """Un dia, dos dias, tres: la luz cambia y ellos siguen de pie, cada vez mas doblados."""
    E.corro([]); resto(E); n = min(2, int(t / d * 3)); u = t / d * 3 - n; k = n / 2; ambiente(E, ('dia', 'ocaso', 'noche')[n]); E.ens(E.luna, n == 2); E.ens(E.solp, False); E.nube((.3 * math.sin(t * 2), .1), 3.9, 1.15, .25)
    s = E.s; s.en(1.05, 0, 0, 180); w = math.sin(t * 27) * k; s.pose(tor=(me(4, 34, k), 0), cab=(me(0, 12, k), 0), braI=(me(8, 40, k), 6), braD=(me(8, 40, k), 6), antI=me(14, 6, k), antD=me(14, 6, k), musI=(20 * k + 2 * w, 5), musD=(20 * k - 2 * w, 5), panI=-34 * k, panD=-34 * k, alto=-1.5 * k); s.cara(pena=me(.2, 1, k), parp=(0, .35, .6)[n]); viejo(E, -1.05, 0, 0, t, .25 + .35 * k, tor=(me(20, 44, k), 0), cab=(me(-10, 6, k), 0)); E.v.cara(pena=k, parp=(0, .4, .65)[n])
    c = (CAL, NAR, ELE)[n]; foco(E.k1, (.8, -2.6, 2.6), (0, 0, 1.1), (170, 170, 130)[n], c, 1.4); foco(E.k2, (-1.4, -2.2, 1.4), (0, 0, 1.1), 80, FRI, 1.6); foco(E.k3, (0, 2.4, 3.), (0, 0, 1.3), 150, c, 1.2); E.mira((me(.12, -.12, t / d), me(-5.3, -4.6, t / d), 1.05), (0, 0, me(1.42, 1.32, t / d)), 23, 0)


def p21(E): E.base('alba', ('mundo', 'campana', 'bas', 'solp'), 'sv')
def m21(E, t, d):
    """Al viejo le bailan las rodillas y el baston; le corre el sudor."""
    q = su(t / d); viejo(E, 0, 0, 0, t, .55 + .25 * q); E.v.cara(pena=1, parp=.45 + .2 * math.sin(t * 5), boca=.4); E.suda(E.v, t, .9); s = E.s; s.en(2.4, .9, 0, 200); s.pose(tor=(8, 0), braI=(14, 10), braD=(14, 10), antI=20, antD=20); s.cara(susto=.8)
    foco(E.k1, (1.8, -1.6, 2.4), (0, 0, 1.), 120, CAL, 1.1); foco(E.k2, (1.4, 1.8, 1.4), (0, 0, 1.), 60, FRI, 1.4); foco(E.k3, (-1.8, .6, 2.6), (0, 0, 1.4), 120, NAR, 1.); E.mira(Vector((me(2.9, 2.6, q), me(-1.5, -1.2, q), me(.45, 1.35, su(t / (d * .75))))) + temblor(t, .006), (.12, -.05, me(.50, 1.42, su(t / (d * .75)))), 27, me(-5, 2, q))


def p22(E): E.base('tormenta', ('mundo', 'campana', 'nub', 'nuc', 'bas', 'sillas', 'quemados'), 'sv')
def m22(E, t, d):
    """El encuadre del principio contigo en medio: detras, el viejo se va sentando y la nube se enciende encima de ti."""
    s = E.s; E.corro([]); E.quema([(0, 0)]); k = su(t / (d * .95)); v = E.v; viejo(E, -2.0, 2.0, -45, t, me(.5, .9, k), alto=me(-3, -7.2, k), musI=(me(26, 84, k), 8), musD=(me(22, 84, k), 8)); v.cara(pena=1, parp=.5, boca=.4); g = en(t, d * .35, d * .62); s.en(0, 0, 0, me(180, 0, g)); s.pose(cab=(-26 * en(t, d * .60, d * .85), 0), tor=(2, 0), braI=(me(30, 14, g), 12), braD=(me(76, 40, g), 14), antI=20, antD=20); s.cara(susto=.6 + .4 * g, pena=1, boca=.6)
    E.nube((0, 0), 4.0, 1.25, .15 + .85 * en(t, d * .4, d)); bombilla(E.b1, (.5, -.4, 3.2), 260 * en(t, d * .5, d), ELE); luz3(E, (0, 0), .8, ELE, FRI); foco(E.k4, (-.4, .9, 2.6), (-2.0, 2.0, .9), 150, CAL, 1.2); E.mira(Vector((4.8, -1.5, 1.0)) + temblor(t, .010 + .02 * k), (-.1, 0, 1.62), 25, -3)


PLANOS = {'p%02d' % k: (globals()['p%02d' % k], globals()['m%02d' % k]) for k in range(1, 23)}
