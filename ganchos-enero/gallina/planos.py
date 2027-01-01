# En esta aldea te despiertas en el cuerpo de otro. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import gallina
from comun import *
import comun
from gallina import Q, rad, S

FRASES = ["In this village, you wake up in someone else's body.", "And today, you're the chicken.", "And today is Sunday.", "So you run home, to warn yourself.", "And you're already there. With an axe.", "So you write it in the dirt. It's me.", "And your own face smiles back.", "Because that's the chicken in there. And it remembers every Sunday.",
          "So you do the only thing you can. You say sorry.", "And at sunrise, you're you again. And the chicken's looking at you.", "So now, on Sundays, everybody eats bread.", "Because tomorrow, it could be you."]
PAUSA = [.2, .25, .35, .3, .4, .35, .35, .4, .5, .35, .35, 0]
BLOQUES = [(0, 2), (3, 4), (5, 7), (8, 9), (10, 11)]
ENTRA = [0, (0, .98, 0), 1, 2, 3, (3, .95, 0), 4, (4, .76, 0), 5, (5, .98, 0), 6, 7, (7, 1.15, 0), 8, (8, 1.47, 0), 9, (9, 1.34, 0), 10, (10, .98, 0), 11]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .35)
construir = gallina.Cuerpos
CAL, FRI, ALB = (255, 226, 190), (190, 214, 255), (255, 190, 130)
CALLE = ('mundo', 'casas', 'puertas', 'hoja', 'nubes')


def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    """Tres luces alrededor de un punto: principal por la derecha de camara, relleno y contra."""
    x, y, *z = c; z = z[0] if z else 0; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)
def quieto(s, x, y, g, t, f=0., z=0, **p): r_ = math.sin(t * 2.2 + f); s.en(x, y, z, g); d = dict(braI=(8 + 3 * r_, 7), braD=(8 - 3 * r_, 7), antI=16, antD=16, tor=(2 + 1.5 * r_, 0), cab=(3 * r_, 8 * math.sin(t * 1.5 + f))); d.update(p); s.pose(**d)
def tic(t, v=3.2):
    """Cabeza de gallina: gira a golpes. Da (giro, ladeo) en grados."""
    k = int(t * v); u = en(t * v - k, 0, .22); r = lambda i: (((i * 37) % 11 - 5) * 6, ((i * 53) % 7 - 3) * 6); a, b = r(k), r(k + 1); return tuple(me(p, q, u) for p, q in zip(a, b))


# ---------- el cuerpo de otro ----------
def p01(E): E.base('dia', CALLE + ('sombrero', 'hierba'), 'gwf')
def m01(E, t, d):
    """Una gallina con tu cara se mira las alas y chilla. Detras, la vaca de pie con sombrero y el granjero pastando."""
    a = math.sin(t * 30); k = en(t, .55, .8); E.gallo('g', .9, .0, 0, 0, 0, ala=me(64, 84, k) + 20 * a, cab=-8 * k, gira=(26 * math.sin(t * 7)) * (1 - k)); z = .16 * abs(math.sin(t * 11)); E.g.raiz.location.z += z; E.g.cara(susto=1, mira=.8 * math.sin(t * 7) * (1 - k)); E.plumas(t + .6, (.9, 0, .5 + z), .7, .8); E.de_pie(-1.3, -.80, 16, t); E.a_gatas('f', -2.3, 1.10, -82, t); E.f.cara(parp=.4, boca=.25); luz3(E, (.6, 0), 1.25, 1., h=.7); q = su(t / d); E.mira((me(3.4, 3.0, q), me(-.35, .1, q), me(.72, .78, q)), (.2, .03, me(.86, .84, q)), 24, me(-4, 2, q))
def p02(E): E.base('dia', CALLE + ('sombrero', 'hierba', 'cubo'), 'gwfbp')
def m02(E, t, d):
    """La calle entera cambiada: el pescador picotea como una gallina, la vaca lleva el cubo, el panadero galopa."""
    E.pica('b', -.2, -1.0, 40, t); E.b.cara(parp=.0, susto=.5); E.de_pie(-1.7, .65, -14, t, p0=(74, 6), p1=(20, 30)); E.cub.location = E.w.raiz.location + Vector((.95, .25, 1.35)); x = me(-4.4, -2.9, t / d); E.a_gatas('p', x, -1.6, 10, t * 2.2); E.p.raiz.location.z += .12 * abs(math.sin(t * 11)); E.p.cara(boca=.7); E.a_gatas('f', -3.9, 1.7, -60, t, 1.); E.f.cara(parp=.4, boca=.25); k = en(t, .1, .4); E.gallo('g', .95, .75, me(-150, -8, k), t, 0, ala=me(10, 60, k)); E.g.cara(susto=1); luz3(E, (-.6, 0), 1.3, 1.3); q = su(t / d); E.mira((me(5.4, 4.7, q), me(.5, .0, q), me(1.9, 1.75, q)), (-.8, -.05, me(1.15, 1.10, q)), 24, me(3, -2, q))
def p03(E): E.base('dia', CALLE, 'g')
def m03(E, t, d):
    """Tu: una gallina con tu pelo. Te lo tocas con el ala. Parpadeas."""
    k = en(t, .3, .55) * (1 - en(t, d - .45, d - .2)); g, l = tic(t, 2.4); E.gallo('g', 0, 0, me(18, 0, k), t, 0, gira=g * .5 * (1 - k), cab=6 * k); E.g.j['alD'].rotation_euler.x = -rad(12 + 84 * k + 12 * k * math.sin(t * 26)); E.g.cara(susto=.3 + .6 * k, pena=.7, parp=parpadeo(t, .18, d - .25), mira=-.8 * k); luz3(E, (0, 0), 1.0, .75, h=.5); q = su(t / d); E.mira((me(1.55, 1.25, q), me(-.35, -.12, q), me(.62, .72, q)), (0, me(.02, .10, q), me(.60, .68, q)), 25, me(4, -2, q))


# ---------- domingo ----------
def p04(E): E.base('dia', CALLE + ('cartel',), 'g')
def m04(E, t, d):
    """El cartel: SUNDAY y un pollo asado. La gallina lo mira y se gira despacio hacia la camara."""
    v = E.grupos['cartel']; v.location = (-1.1, .12, 2.25); v.rotation_euler = (0, rad(4), rad(-6)); bpy.data.objects['carteli'].rotation_euler = (rad(7 * math.sin(t * 5)), 0, rad(90)); k = en(t, .62, 1.0); E.gallo('g', .25, -.12, me(170, 6, k), t, 0, cab=me(-26, 4, k), ala=8 + 34 * k * abs(math.sin(t * 22))); E.g.cara(susto=1 * k, pena=1 * k); luz3(E, (-.6, 0), 1.2, 1.1, h=1.5); q = su(t / d); E.mira((me(3.6, 3.0, q), me(-.3, .1, q), me(1.0, .95, q)), (-.5, .04, me(1.62, 1.50, q)), 24, me(-3, 2, q))


# ---------- a casa ----------
def p05(E): E.base('dia', CALLE + ('hierba',), 'gfb')
def m05(E, t, d):
    """Corres calle abajo con las alas abiertas, esquivando a los vecinos."""
    x = me(-3.2, 1.3, t / d); y = .5 * math.sin(t * 4.5); E.gallo('g', x, y, 22 * math.cos(t * 4.5), t, 1, tor=14, cab=-12); E.g.raiz.location.z += .07 * abs(math.sin(t * 24)); E.g.cara(susto=.8, enfado=.4); E.plumas(t * 1.3, (x - .5, y, .3), .8, .8); E.a_gatas('f', -2.9, 1.95, -40, t); E.f.cara(parp=.4); E.pica('b', -2.8, -1.25, 20, t, .3); E.b.cara(susto=.5); luz3(E, (x, 0), 1.25, .9, h=.6); q = su(t / d); E.mira(Vector((x + me(2.9, 2.3, q), me(.55, -.35, q), me(.50, .62, q))) + temblor(t, .008), (x, y * .6, me(.70, .58, q)), 22, me(5, -4, q))
def p06(E): E.base('dia', CALLE, 'g')
def m06(E, t, d):
    """Saltas contra tu puerta y la abres de una patada."""
    G = .42; k = en(t, .10, G); u = t - G; E.abre(sal(u / .25) if u > 0 else 0); x = me(-4.4, -6.55, k); z = .75 * math.sin(math.pi * min(1, k * .8)) if u < 0 else max(0., .44 - 2.8 * u * u); E.gallo('g', x + .5 * max(0, u) , .5, 180, t, 1 - .6 * (u > 0), z, tor=-30 * (k if u < 0 else max(0, 1 - 4 * u)), ala=80 + 30 * math.sin(t * 34)); E.g.cara(enfado=1); foco(E.k1, (-3.2, 2.8, 3.4), (-6.8, .5, .8), 190, CAL, 1.4); foco(E.k2, (-3.2, -2.4, 2.4), (-6.6, .3, .8), 100, FRI, 1.8); q = su(t / d); E.mira(Vector((me(-2.9, -3.7, q), me(1.9, 1.3, q), me(.7, .85, q))) + temblor(t, .04 * golpe(t, G, .2) * (t > G)), (-6.9, .48, me(.95, 1.0, q)), 24, me(-4, 2, q))
def _puerta(E, t, x=-7.35): E.abre(1); foco(E.k1, (-4.2, 2.6, 3.0), (-7.1, .5, 1.3), 170, CAL, 1.3); foco(E.k2, (-4.0, -2.0, 1.2), (-7.0, .4, 1.2), 90, FRI, 1.6); foco(E.k3, (-9.5, .9, 2.6), (-7.4, .5, 1.5), 70, FRI, .8)
def p07(E): E.base('dia', CALLE, 'gs')
def m07(E, t, d):
    """En la puerta esta tu cuerpo. Mueve la cabeza a golpes, como una gallina."""
    _puerta(E, t); g, l = tic(t, 3.); s = E.s; k = en(t, 0, .5); s.en(-7.55 + .35 * k, .5, 0, 0); s.pose(braI=(-26, 26), antI=86, braD=(-10, 12), antD=20, tor=(10, 0), cab=(6, g * .9, l)); s.cara(susto=.75, parp=parpadeo(t, .5)); E.gallo('g', -5.55, .42, 176, t, 0, cab=-34, ala=10 + 20 * abs(math.sin(t * 20))); E.g.cara(); q = su(t / d); E.mira((me(-3.5, -3.9, q), me(.15, .45, q), me(.55, .62, q)), (-7.2, .47, me(1.22, 1.16, q)), 24, me(3, -1, q))
def p08(E): E.base('dia', CALLE + ('hacha',), 'gs')
def m08(E, t, d):
    """Y saca el hacha de detras de la espalda."""
    _puerta(E, t); k = en(t, .05, .40); g, l = tic(t + 1, 2.4); s = E.s; s.en(-5.95, .5, 0, 0); s.pose(braI=(-20, 24), antI=70, braD=(me(-40, 62, k), me(4, 58, k)), antD=me(30, 84, k), tor=(8, -6 * k), cab=(12, 5 * k, me(l, 14, k))); s.cara(susto=.7, parp=0); E.empuna(me(-120, -2, k) + 4 * golpe(t, .40, .3) * (t > .40), (.10, -.02, 0)); E.gallo('g', -4.75, .98, 180, t, 0, cab=-40, ala=40 * abs(math.sin(t * 24))); foco(E.k4, (-3.6, -1.2, 2.8), (-5.6, -.1, 1.8), 60 * k, (255, 255, 255), .5); q = su(t / d); E.mira(Vector((me(-2.5, -2.9, q), me(.6, .25, q), me(.50, .42, q))) + temblor(t, .012 * golpe(t, .36, .25) * (t > .36)), (-5.9, me(.28, .10, k), me(1.40, 1.55, q)), 22, me(-4, 2, q))


# ---------- soy yo ----------
def s3(*p): return (S.x + p[0], S.y + p[1], S.z + p[2])
def p09(E): E.base('dia', ('tierra', 'escrito'), 'g')
def m09(E, t, d):
    """Con la pata, letra a letra, en la tierra."""
    n = 6 * min(1, t / (d * .86)); E.escribe(n + .02); i = min(5, int(n)); u = n - i; P = ((-.52, -.95), (-.52, -.36), (-.52, .06), (-.52, .52), (.50, -.36), (.50, .42)); p = P[i]; a = math.sin(t * 30); v = en(u, 0, .35); o = P[max(0, i - 1)]; x, y = me(o[0], p[0], v) - .42, me(o[1], p[1], v); E.gallo('g', S.x + x, S.y + y, 0, 0, 0, S.z, pI=30 + 30 * a, pD=-6, ala=14 + 10 * a, cab=24, tor=6); E.g.cara(enfado=.5); foco(E.k1, s3(2.4, 2.4, 4.), s3(0, 0, 0), 260, CAL, 1.4); foco(E.k2, s3(2., -2.6, 3.), s3(0, 0, 0), 120, FRI, 1.8); foco(E.k3, s3(-3, .6, 3.4), s3(0, 0, .3), 150, FRI, 1.); q = su(t / d); E.mira(s3(me(2.3, 2.0, q), me(.35, -.1, q), me(3.7, 4.0, q)), s3(-.02, -.05, .05), 25, me(-6, 2, q))
def p10(E): E.base('dia', ('tierra', 'escrito'), 'g')
def m10(E, t, d):
    """IT'S ME. Te señalas con el ala, con ojos de pena."""
    w = math.sin(t * 20); E.gallo('g', S.x - 1.05, S.y - .05, 0, t, 0, S.z, cab=-30, ala=10); E.g.j['alD'].rotation_euler.x = -rad(10); E.g.j['alI'].rotation_euler.x = rad(118 + 16 * w); E.g.cara(pena=1, susto=.6, parp=parpadeo(t, .5)); foco(E.k1, s3(2.0, 2.0, 3.), s3(-.8, 0, .4), 190, CAL, 1.2); foco(E.k2, s3(1.8, -2.4, 2.2), s3(-.8, 0, .4), 100, FRI, 1.6); foco(E.k3, s3(-3, .6, 2.6), s3(-.8, 0, .4), 130, FRI, .9); q = su(t / d); E.mira(s3(me(2.8, 2.5, q), me(-.35, -.10, q), me(2.8, 2.6, q)), s3(-.22, -.07, me(.10, .14, q)), 24, me(4, -2, q))
def p11(E): E.base('dia', CALLE + ('hacha',), 's')
def m11(E, t, d):
    """Tu propia cara, de cerca: se ladea y sonrie poco a poco, con todos los dientes."""
    k = en(t, .25, .85); s = E.s; s.en(-.0, 0, 0, 0); s.pose(tor=(16, 0), cab=(14, 0, me(0, 20, k)), braD=(70, 10), antD=70, braI=(-20, 20), antI=60); s.cara(susto=.55 - .35 * k, parp=.0, enfado=.3 * k); E.sonrie(k); luz3(E, (.3, 0), .75, .8, h=1.6); foco(E.k4, (1.6, .2, .6), (.3, 0, 1.6), 46, CAL, .5); q = su(t / d); E.mira((me(1.85, 1.35, q), me(.12, -.02, q), me(1.20, 1.32, q)), (.25, -.03, me(1.60, 1.62, q)), 26, me(-3, 3, q))


# ---------- la gallina que hay dentro ----------
def p12(E): E.base('dia', CALLE + ('hacha', 'sombrag'), 's')
def m12(E, t, d):
    """Anda hacia ti picoteando el aire, y la sombra que deja en la pared es la de una gallina."""
    c = (t * 2.0) % 1; b = en(c, 0, .2) * (1 - en(c, .3, .6)); x = me(-5.3, -4.3, t / d); w = math.sin(t * 9); s = E.s; s.en(x, -.35, 0, 8); s.pose(musI=(30 * w, 3), musD=(-30 * w, 3), panI=-24 - 20 * w, panD=-24 + 20 * w, tor=(16 + 14 * b, 0), cab=(-6 + 10 * b, 18 * (1 - 2 * (int(t * 2) % 2)), 8), braI=(-34, 34), antI=104, braD=(-20, 30), antD=70); s.cara(susto=.6); E.sonrie(.8); E.empuna(-14 + 8 * b, (.14, .05, -.46)); v = E.grupos['sombrag']; v.location = (-6.975, .78 + .25 * t / d, 0); v.rotation_euler = (rad(-3 - 9 * b), 0, 0); v.scale = (1, .82, .92); foco(E.k1, (-2.2, -2.9, 1.6), (x, -.3, 1.2), 210, CAL, .6); foco(E.k2, (-2.2, 2.6, 3.0), (-6, .4, 1.6), 110, FRI, 1.8); q = su(t / d); E.mira((me(-.6, -1.0, q), me(.5, .3, q), me(1.25, 1.35, q)), (-5.9, me(-.16, -.24, q), me(1.50, 1.52, q)), 21, me(3, -2, q))
def p13(E): E.base('dia', CALLE + ('mesita', 'asado', 'babero', 'tabur', 'percha'), 'shij')
def m13(E, t, d):
    """Cada domingo: tu, con babero, a punto de comerte un asado. Y tres gallinas mirandolo todo desde la valla."""
    E.grupos['mesita'].location = (.0, 0, -.0625); E.grupos['mesita'].rotation_euler.z = 0; E.asa.location = (.10, 0, .80); E.pol_.rotation_euler = (rad(4 * math.sin(t * 7)), 0, rad(90)); E.grupos['tabur'].location = (-.92, 0, -.0625); E.grupos['percha'].location = (-2.65, 0, 0); s = E.s; w = math.sin(t * 11); s.en(-.88, 0, 0, 0); s.pose(alto=-1.6, musI=(86, 6), musD=(86, 6), panI=-84, panD=-84, braI=(66 + 10 * w, 6), antI=46, braD=(66 - 10 * w, 6), antD=46, tor=(10, 0), cab=(10 + 3 * w, 0)); s.cara(boca=.7 + .3 * w, parp=.5, enfado=-.3)
    for i, (n, y) in enumerate((('h', -1.15), ('i', .0), ('j', 1.15))): E.gallo(n, -2.6, y, -14 * y, t + i, 0, 1.51, gira=tic(t + i * .7, 2.)[0] * .2); E.gente[n].cara()
    luz3(E, (-.4, 0), 1.2, 1.1); q = su(t / d); E.mira((me(3.3, 2.9, q), me(-.5, .05, q), me(1.55, 1.7, q)), (-.8, .0, me(1.28, 1.42, q)), 24, me(-3, 2, q))


# ---------- perdon ----------
def p14(E): E.base('ocaso', CALLE + ('hacha',), 'gs')
def m14(E, t, d):
    """El hacha en alto. Abajo, tu, temblando, cada vez mas pequeño."""
    k = en(t, .0, .6); s = E.s; w = math.sin(t * 40); s.en(-.85, .0, 0, 0); s.pose(braD=(me(70, 128, k), me(40, 52, k)), antD=me(60, 66, k), braI=(me(70, 150, k), -8), antI=me(40, 50, k), tor=(-8, 0), cab=(24, 0, 8), musI=(10, 8), musD=(-10, 8)); s.cara(susto=.5, enfado=.8); E.sonrie(.9 * (1 - en(t, .2, .6))); E.empuna(me(30, 4, k) + .8 * w, (.06, 0, 0)); E.gallo('g', 1.0, .38, 178, t, 0, cab=-46, ala=6 + 10 * abs(w)); E.g.raiz.location.y += .006 * w; luz3(E, (-.4, 0), 1.1, 1.1, ALB, FRI); q = su(t / d); E.mira((me(3.3, 2.9, q), me(.55, .2, q), me(.34, .30, q)), (-.5, .02, me(1.35, 1.45, q)), 22, me(5, -2, q))
def p15(E): E.base('ocaso', CALLE + ('hacha',), 'gs')
def m15(E, t, d):
    """Bajas la cabeza hasta el suelo, con las alas juntas. Una lagrima. Detras, el hacha baja despacio."""
    k = en(t, .05, .5); u = en(t, .6, d * .95); E.gallo('g', .55, .0, 0, t, 0, tor=34 * k, cab=me(-10, 30, k), ala=me(6, 24, k)); E.g.cara(pena=1, parp=.9 * k, susto=.2 * (1 - k)); E.llora(t, E.g, k); s = E.s; s.en(-1.5, .05, 0, 0); s.pose(braD=(me(128, 24, u), me(52, 14, u)), antD=me(66, 20, u), braI=(me(150, 10, u), me(-8, 8, u)), antI=me(50, 20, u), tor=(me(-8, 8, u), 0), cab=(me(20, 22, u), 0, me(8, 0, u))); E.empuna(me(4, 130, u), (.06, 0, 0)); s.cara(susto=.3, pena=u, enfado=.8 * (1 - u)); luz3(E, (.2, 0), 1.0, 1., ALB, FRI, h=.7); q = su(t / d); E.mira((me(2.9, 2.5, q), me(-.4, -.1, q), me(.55, .62, q)), (-.3, .01, me(.95, .88, q)), 24, me(-4, 2, q))


# ---------- amanece ----------
def p16(E): E.base('alba', CALLE + ('hacha',), 'gs')
def m16(E, t, d):
    """Sale el sol. Te miras las manos: son tuyas. Te tocas la cara y te ries."""
    k = en(t, .7, 1.0); w = math.sin(t * 16) * k; s = E.s; E.arma(False); s.en(-.35, .0, 0, 0); s.pose(alto=-5.2, musI=(84, 16), panI=-96, musD=(84, 16), panD=-96, tor=(6 - 8 * k, 0), cab=(me(26, -10, k), 0, 3 * w), braI=(me(60, 78, k), me(-4, -10, k)), antI=me(60, 84, k), braD=(me(60, 78, k), me(-4, -10, k)), antD=me(60, 84, k)); s.cara(susto=.6 * (1 - k), boca=.3 + .5 * k, parp=.7 * k, pena=.3); E.gallo('g', 0, 0, 0, t, 0, -300); luz3(E, (-.2, 0), 1.2, 1., ALB, FRI, h=1.); foco(E.k4, (3.0, -2.6, 1.0), (-.2, 0, 1.1), 130, (255, 170, 90), .8); q = su(t / d); E.mira((me(3.4, 2.9, q), me(.5, .1, q), me(1.2, 1.25, q)), (-.1, .0, me(1.12, 1.16, q)), 24, me(3, -2, q))
def p17(E): E.base('alba', CALLE + ('hacha',), 'hs')
def m17(E, t, d):
    """A tu lado, la gallina, ya gallina, te mira fijamente. Tu tienes el hacha en la mano. La escondes."""
    k = en(t, .75, 1.15); g = en(t, .3, .55); s = E.s; s.en(-.35, -.30, 0, 0); s.pose(alto=-5.2, musI=(84, 16), panI=-96, musD=(84, 16), panD=-96, tor=(4, me(0, 6, g)), cab=(me(0, 22, g), me(-10, 52, g) - 34 * k), braD=(me(64, -44, k), me(10, 6, k)), antD=me(40, 26, k), braI=(16, 14), antI=24); s.cara(susto=.9 * g, mira=me(0, .8, g) * (1 - k), pena=.4 * k, boca=.15 * k); E.empuna(me(-6, -14, k), (me(.10, -.35, k), me(.0, .34, k), me(0, -.1, k))); E.gallo('h', .15, .62, me(-112, -106, g), t, 0, cab=-16, gira=0); E.gente['h'].cara(); luz3(E, (-.1, .1), 1.2, 1., ALB, FRI, h=.9); foco(E.k4, (3.0, -2.6, 1.0), (-.2, 0, 1.), 120, (255, 170, 90), .8); q = su(t / d); E.mira((me(3.2, 2.8, q), me(-.2, .15, q), me(.95, 1.05, q)), (-.1, -.14, me(1.06, 1.10, q)), 20, me(-3, 2, q))


# ---------- pan ----------
def _mesa(E, t, giro=0.):
    """La mesa larga en la calle, todos con pan; la gallina, de invitada, en su taburete."""
    E.grupos['mesa'].location = (-.2, 0, -.0625); w = math.sin(t * 9)
    for i, (n, x, y, g) in enumerate((('f', -1.15, -1.30, 10), ('p', -1.15, -.46, 4), ('b', -1.15, 1.30, -10))): q = E.gente[n]; a = math.sin(t * 9 + i * 1.9); q.en(x, y, 0, g); q.pose(braI=(52 + 12 * a, 2), antI=44, braD=(52 - 12 * a, 2), antD=44, tor=(6 + 3 * a, 0), cab=(4 * a, 0)); q.cara(boca=.4 + .4 * a, parp=.35)
    for k, (x, y) in enumerate(((-.50, -1.30), (-.50, -.46), (-.50, 1.30), (.05, .42), (.10, -.9), (.12, 1.0))): o = E.pnes[k]; z = .99 if k > 2 else 1.12 + .05 * math.sin(t * 9 + k * 1.9); o.location = (x, y, z); o.rotation_euler = (0, rad(-24), rad(10 * k)) if k > 2 else (rad(12 * math.sin(t * 9 + k)), 0, rad(90)) 
    E.grupos['tabur'].location = (-1.0, .48, .28)
PANES = tuple('pane%d' % k for k in range(6))
def p18(E): E.base('dia', CALLE + ('mesa', 'tabur', 'cartelpan') + PANES, 'fpbh')
def m18(E, t, d):
    """Domingo: todos comen pan, y la gallina preside la mesa."""
    _mesa(E, t); c = (t * 2.4) % 1; b = en(c, 0, .2) * (1 - en(c, .3, .6)); E.gallo('h', -.92, .48, 0, t, 0, .80, tor=26 * b, cab=20 * b); E.gente['h'].cara(); v = E.grupos['cartelpan']; v.location = (-3.6, .1, 3.25); v.rotation_euler = (0, rad(4), 0); luz3(E, (-.6, 0), 1.25, 1.2); q = su(t / d); E.mira((me(5.6, 4.9, q), me(-.6, -.1, q), me(2.2, 2.3, q)), (-.9, .03, me(1.70, 1.74, q)), 24, me(3, -1, q))
def p19(E): E.base('dia', CALLE + ('mesa', 'tabur') + PANES, 'sh')
def m19(E, t, d):
    """Le das tu pan a la gallina y te apartas muy educado."""
    E.grupos['mesa'].location = (-.2, 0, -.0625); E.grupos['tabur'].location = (-1.0, .48, .28); k = en(t, .1, .5); [setattr(o, 'location', (0, 0, -300)) for o in E.pnes]; s = E.s; s.en(-1.15, -.55, 0, 20); s.pose(alto=-1.4, braI=(me(50, 76, k), me(0, -26, k)), antI=me(50, 12, k), braD=(30, 6), antD=60, tor=(me(4, 14, k), me(0, 16, k)), cab=(me(0, 10, k), me(0, 32, k))); s.cara(boca=.25, susto=.35, pena=.7, mira=.6); h = E.mano(s, 'I'); E.pnes[0].location = h + Vector((.10, .05, .06)); E.pnes[0].rotation_euler = (rad(-20), 0, rad(100)); b = en(t, .75, .9) * (1 - en(t, 1.0, 1.2)); E.gallo('h', -.92, .48, -30, t, 0, .80, tor=18 * b, cab=14 * b - 8); E.gente['h'].cara(); luz3(E, (-.8, 0), 1.2, 1.); q = su(t / d); E.mira((me(2.5, 2.1, q), me(.5, .15, q), me(1.55, 1.6, q)), (-.9, .0, me(1.32, 1.34, q)), 25, me(-3, 2, q))
def p20(E): E.base('ocaso', CALLE + ('mesa', 'tabur') + PANES, 'fpbhs')
def m20(E, t, d):
    """Todos comen; la gallina deja de picar, gira la cabeza a golpes y te mira a ti, el que ve el video."""
    _mesa(E, t); E.pnes[3].location = (-.45, .48, .99); k = en(t, .25, .42); u = en(t, .62, .78); E.gallo('h', -.92, .48, 0, t, 0, .80, cab=me(18, -4, k), gira=me(0, 46, k) * (1 - u), tor=0); E.gente['h'].cara(); s = E.s; quieto(s, -2.3, .55, 0, t); s.cara(susto=.3); luz3(E, (-.6, .2), 1.1, 1.1, ALB, FRI); foco(E.k4, (1.2, .9, 1.9), (-.9, .48, 1.5), 40, CAL, .5); q = su(t / (d * .92)); E.mira((me(3.6, .75, q), me(.1, .44, q), me(1.9, 1.55, q)), (-.9, me(.20, .47, q), me(1.45, 1.48, q)), me(24, 28, q), me(3, 0, q))


def _dos(m):
    """Dos pasadas: lo que mira a la camara usa la del fotograma y no la del plano anterior."""
    def f(E, t, d): m(E, t, d); m(E, t, d)
    return f
PLANOS = {'p%02d' % k: (globals()['p%02d' % k], _dos(globals()['m%02d' % k])) for k in range(1, 21)}
