# La leyenda de los ojos blancos: no te persigue, te avisa. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, os, json, numpy as np
from mathutils import Vector
import noche
from comun import *
import comun

FRASES = ["That's not your reflection.", "He's at your window.", "He has your face.", "Update after update says it. Removed Herobrine.", "So why is he still here?", "Your torches go out. One by one.", "He's inside.",
          "So you delete the world.", "But you forgot something.", "You were still in it.", "That's why they keep removing him.", "There's always a new one.", "Then you see a light in a window.", "You try to warn them:"]
PAUSA = [.20, .18, .30, .30, .28, .22, .35, .35, .30, .60, .25, .45, .28, 0]
BLOQUES = [(0, 2), (3, 4), (5, 6), (7, 9), (10, 11), (12, 13)]
ENTRA = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, (9, .55, 0), 10, 11, 12, (12, .04)]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
_v = lambda n: os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voz', n)
cortes = lambda T: json.load(open(_v('guion.json')))['planos'] if os.path.exists(_v('gancho.json')) else comun.cortes(T, ENTRA, .06)      # los planos de siempre conservan su duracion exacta
construir = noche.Noche

CASA = ('mundo', 'marcod', 'cantod', 'vidriod', 'marcoi', 'cantoi', 'vidrioi'); PU = ('puerta',); AN = tuple('ant%d' % k for k in range(4)) + tuple('apa%d' % k for k in range(4)); CIELO = ('estrellas', 'luna', 'nubes')
FRIO, CALIDO, BLANCO = (150, 180, 255), (255, 234, 208), (214, 226, 255); VY = 2.0        # centro del ventanal de la derecha
def mz(a, b, k): return tuple(me(p, q, k) for p, q in zip(a, b))


def palmas(h, t, *b, cab=(0, 0, 0), apoyo=104):
    """Las dos palmas contra el cristal: las levanta, da un solo golpe seco y se queda clavado. Devuelve la fuerza del golpe."""
    g = sum(golpe(t, q, .22) for q in b); u = sum(su((t - q + .20) / .14) * (t < q) for q in b if q - .20 <= t); h.pose(braI=(apoyo + 34 * u - 8 * g, 16), braD=(apoyo + 34 * u - 8 * g, 16), antI=(6 * u, 0), antD=(6 * u, 0), tor=(7 - 6 * u + 4 * g, 0), cab=cab); return g
def _uno(E, t):
    """Colocacion compartida por el primer plano y el ultimo: tu dentro, sentado de espaldas al ventanal; el fuera, con la mano en el cristal."""
    E.s.en(-1.62, 1.92, -.50, 180); E.h.en(-.02, 2.02, .16, 180); E.lampara(); E.fuera(.5); E.astro(E.luna, 18, 24)
SENT = dict(braI=(38, 6), braD=(38, 6), antI=(40, 0), antD=(40, 0), musI=(86, 6), musD=(86, 6), panI=-80, panD=-80)


def p01(E): E.base('noche', tuple(q for q in CASA if q != 'cantod' and not q.endswith('i')) + CIELO, ('s', 'h'))
def m01(E, t, d):
    """Saludas a tu reflejo en el cristal y el no se mueve: tiene los ojos en blanco. Luego pega las palmas y tu te echas atras."""
    s, h = E.s, E.h; b = d * .70; g = golpe(t, b, .3); u = en(t, b - .16, b); v = 1 - en(t, d * .38, d * .55); w = math.sin(t * 15 + .6); s.en(-1.02 - .30 * sal((t - b) / .3), VY + .40, .06, -10); s.pose(braD=(me(24, 160, v) + 50 * g, 4 + 16 * w * v), antD=(me(30, 8, v), 12 * w * v), braI=(6 + 60 * g, 6), tor=(3 - 12 * g, 0), cab=(-2 - 8 * g, -12, -5 * w * v)); s.cara(susto=.2 + .8 * (1 - v), boca=.8 * g, mira=0)
    h.en(me(.16, .06, u), VY - .36, .06, 172); h.pose(braI=(104 * u, 16), braD=(104 * u, 16), tor=(4 * u, 0), cab=(6, 0, -14 * en(t, .25, b))); h.cara()
    E.lampara(.7); E.fuera(.5); foco(E.k1, (-2.6, 3.3, 2.5), (-1.1, VY + .4, 1.6), 90, CALIDO, .7); foco(E.k2, (-.75, .5, 2.6), (.1, VY - .2, 1.7), 150, BLANCO, .5); foco(E.k3, (1.5, 3.6, 2.6), (.1, VY, 1.7), 130, (120, 160, 255), .8); q = t / d; E.astro(E.luna, 24, 26)
    E.mira(Vector((me(-2.9, -2.6, q), me(1.50, 1.56, q), me(1.86, 1.84, q))) + temblor(t, .05 * g), (0, me(2.02, 1.90, q), me(1.58, 1.62, q)), me(20, 24, su(q)), me(-3, 3, q))


def p02(E): E.base('noche', CASA + CIELO, ('h',))
def m02(E, t, d):
    """Frente a el: inmovil, con las dos palmas en el cristal; acerca la cara y da otro golpe."""
    h = E.h; h.en(me(-.02, -.12, su(t / d)), VY, .10, 180); g = palmas(h, t, .46, cab=(me(-4, 8, su(t / d)), 0, me(-15, 0, sal(t / .4)))); h.cara()
    E.lampara(.7); E.fuera(.4); foco(E.k1, (-2.4, .9, 2.3), (-.3, VY, 1.8), 34, CALIDO, .6); foco(E.k2, (1.2, 3.6, 2.8), (0, VY, 1.7), 110, FRIO, .8); q = sal(t / d); E.mira(Vector((me(-2.6, -1.95, q), me(1.86, 1.96, q), me(1.56, 1.70, q))) + temblor(t, .03 * g), (-.3, VY, me(1.80, 1.86, q)), me(24, 27, q), me(5, -2, q)); E.astro(E.luna, 24, 26)


def p03(E): E.base('noche', tuple(q for q in CASA if q != 'cantod' and not q.endswith('i')) + CIELO, ('s', 'h'))
def m03(E, t, d):
    """De perfil, nariz con nariz: la misma cara a los dos lados del cristal, una con luz calida y otra fria."""
    s, h = E.s, E.h; k = sal(t / .5); s.en(me(-1.05, -.86, k), VY, .06, -30); h.en(me(.05, -.14, k), VY, .06, 210); c = 5 * en(t, .4, d); s.pose(tor=(4, 0), cab=(-3, 0, c), braI=(6, 4), braD=(6, 4)); h.pose(tor=(4, 0), cab=(-3, 0, -c), braI=(6, 4), braD=(6, 4)); s.cara(susto=.6, boca=.15, parp=parpadeo(t, d * .55)); h.cara()
    E.lampara(.35); foco(E.k1, (-1.9, .7, 2.2), (-.9, VY, 1.8), 40, CALIDO, .5); foco(E.k2, (.9, .5, 2.4), (.0, VY, 1.8), 46, FRIO, .5); foco(E.k3, (1.5, 3.8, 2.4), (.1, VY, 1.7), 70, (120, 160, 255), .8); q = t / d; E.mira((-.50, me(.06, .22, q), me(1.72, 1.76, q)), (-.5, VY, 1.76), 20, me(-2, 2, q)); E.astro(E.luna, 60, 24)


def p04(E): E.base('nada', ('lista', 'estrellas'), ('h',))
def m04(E, t, d):
    """La lista de cambios pasa a toda velocidad, version a version, y se para en la ultima; detras se abren sus ojos."""
    n = len(noche.VERS); T = E.T[3]; i0 = E.ini['p04']; c = (T[1] - i0) * .56; u = sal(t / c); pos = me(1.0, n - 1, u); fin = en(t, c * .80, c); g = golpe(t, c, .3)
    for k, o in enumerate(E.ren): u_ = k == n - 1; o.location = (1.5, 0, 1.30 + (pos - k) * .36 + (0 if u_ else 2.2 * fin * fin)); o.scale = (.94 + (.08 * g if u_ else 0),) * 3; [setattr(x, 'hide_render', not u_ and fin > .97) for x in o.children]
    h = E.h; r = en(t, c, c + .30); z = su((t - c - .50) / max(.3, d - c - .50)); h.en(me(.95, 2.15, z), 0, me(-.05, .10, r), 0); h.pose(cab=(me(16, 2, r) - 4 * z, 0, 9 * z), braI=(4, 4), braD=(4, 4)); h.cara(); h.ver(t > c * .8); E.ojosb(h, 1, 6. * r + .02); foco(E.k1, (3.9, -1.7, 3.0), (1.6, 0, 1.6), 60 * r, BLANCO, .7); foco(E.k2, (-.6, 1.6, 2.8), (1, 0, 1.6), 70 * r, FRIO, .7)
    q = t / d; E.mira(Vector((me(3.95, 3.80, q), me(.10, 0, q), me(1.44, 1.52, q))) + temblor(t, .03 * g), (0, 0, me(1.62, 1.56, q)), 24, me(4, 0, q))


def p05(E): E.base('noche', CASA + CIELO + PU, ('s', 'h'))
def m05(E, t, d):
    """Desde detras de ti: sigue ahi, clavado en el cristal, y dice que no con la cabeza, muy despacio."""
    s, h = E.s, E.h; s.en(-2.35, 1.74, -.06, 10); s.pose(braI=(8, 6), braD=(8, 6), cab=(0, 14), tor=(-5 * en(t, .1, .4), 0)); h.en(-.05, 2.12, .10, 180); g = palmas(h, t, .05, cab=(2, 20 * math.sin(max(0, t - .35) * 4.2))); h.cara(); s.cara(susto=.8)
    E.lampara(.8); E.fuera(.4); foco(E.k1, (-3.6, 3.0, 2.6), (-2.4, 1.6, 1.6), 22, CALIDO, .7); foco(E.k2, (1.0, .4, 2.6), (0, VY, 1.7), 90, FRIO, .7); foco(E.k3, (-1.3, 3.2, 2.5), (-.1, VY, 1.7), 14, (220, 230, 255), .5); k = temblor(t, .035 * g); q = t / d; E.mira(Vector((me(-3.75, -3.35, q), me(2.36, 2.42, q), 1.92)) + k, Vector((-.3, me(1.90, 1.98, q), 1.74)) + k, me(24, 27, q), me(3, -3, q)); E.astro(E.luna, 22, 26)


def p06(E): E.base('noche', CASA + AN + PU + CIELO, ('s', 'h'))
def m06(E, t, d):
    """Las antorchas del suelo se apagan una a una hacia ti. A la segunda, en la ventana ya no hay nadie."""
    T = E.T[5]; f = lambda q: me(T[0], T[1], q) - E.ini['p06']; b = [f(.18), f(.46), f(.66), f(.90)]; on = [t < q for q in b]; E.antorchas(t, on, 1.1); s = E.s; s.en(-1.85, .55, 0, 180); k = sum(en(t, q, q + .14) for q in b[:3]); s.pose(tor=(-5 * k / 3, 0), cab=(me(8, 14, k / 3), me(-8, 8, k / 3)), braI=(10 + 14 * k, 6), braD=(10 + 14 * k, 6)); s.cara(susto=.4 + .2 * k, boca=.15 * k)
    h = E.h; h.ver(t < b[1]); h.en(-.02, 1.62, .1, 180); h.cara()
    for j, (x, y) in enumerate(noche.ANT): E.hu[j].s.o.location = (x, y, .75); E.hu[j].en(E.cam, t - b[j])
    foco(E.k2, (-1.2, 3.4, 2.9), (-3, 1, 0), 26, FRIO, .5); foco(E.k1, (-4.2, -1.8, 2.9), (-1.9, .55, 1.4), 22, FRIO, .8); ambiente(E, 'noche', 'dentro', en(t, b[2], b[3])); foco(E.k3, (-3.6, 3.2, 3.2), (-1.85, .55, 1.5), 60 * en(t, b[3], b[3] + .08), FRIO, .7); q = t / d; E.mira((me(-6.75, -6.1, q), me(.42, .60, q), me(.98, 1.16, q)), (-1.85, me(.72, .62, q), me(1.18, 1.24, q)), me(25, 29, q), me(-4, 3, q))


def p07(E): E.base('dentro', CASA + PU + CIELO, ('s', 'h'))
def m07(E, t, d):
    """El mismo encuadre del principio, pero dentro: a oscuras solo se ven sus ojos detras de ti; vuelve la luz y esta pegado."""
    s, h = E.s, E.h; s.en(-3.0, .52, -.42, 180); a = en(t, .04, .12); z = sal(t / d); h.en(me(-1.55, -2.15, z), .74, me(.10, .16, z), 180); h.pose(cab=(me(12, 4, z), 0), braI=(me(4, 40, z), 10), braD=(4, 8)); h.cara(); E.ojosb(h, 1, 6.5 * a); s.pose(cab=(0, 16 * en(t, .35, .6)), braI=(10, 4), braD=(10, 4)); 
    L = en(t, d * .44, d * .50); s.cara(susto=1, boca=.4 * L, mira=.95 * en(t, d * .5, d * .62)); s.mi.node_tree.nodes['P'].inputs['Emission Strength'].default_value = .1 * L; ambiente(E, 'dentro', 'nada', .85 * (1 - L)); foco(E.k1, (-4.6, -.8, 2.2), (-3.1, .5, 1.3), 24 * L, BLANCO, .7); foco(E.k2, (-1.0, -1.4, 2.9), (-2.0, .7, 1.8), 60 * L, FRIO, .6); foco(E.k3, (-2.6, 2.9, 2.8), (-2.6, .6, 1.6), 5 + 45 * L, (120, 156, 255), .6); q = t / d; E.mira((me(-4.75, -4.55, q), .56, 1.52), (-1.8, .62, me(1.28, 1.32, q)), me(23, 26, q), me(-3, 2, q))


def p08(E): E.base('dentro', CASA + PU + CIELO, ('h',))
def m08(E, t, d):
    """Viene hacia ti con la mano tendida, diciendo que no; encima sale la pantalla de borrar el mundo (la pone el montaje)."""
    h = E.h; z = su(t / d); h.en(me(-1.9, -3.1, z), .45, 0, 180); anda(h, t * 7, .5 * (1 - z), braD=(me(30, 92, sal(t / .5)), -6), antD=(6, 0), braI=(me(20, 80, sal(t / .7)), -2), tor=(8, 0), cab=(2, 18 * math.sin(t * 4.2))); h.cara()
    foco(E.k1, (-5.0, -1.2, 2.3), (-2.8, .45, 1.6), 70, BLANCO, .7); foco(E.k2, (-1.2, 2.2, 2.9), (-2.6, .4, 1.6), 80, (120, 156, 255), .7); q = t / d; E.mira((me(-5.6, -5.3, q), .45, 1.66), (-2.4, .45, me(1.98, 2.05, q)), 24, me(2, -1, q))


def p09(E): E.base('noche', CIELO, ('s',))
def m09(E, t, d):
    """El mundo entero se va por el aire bloque a bloque; tu te quedas en medio, sobre el ultimo."""
    s = E.s; s.en(4.4, .5, 0, 0); k = en(t, .15, .45); s.pose(cab=(-24 * k, 14 * math.sin(t * 4)), braI=(10 + 30 * k, 16 * k), braD=(10 + 30 * k, 16 * k), tor=(-6 * k, 0)); s.cara(susto=.9, boca=.6); ambiente(E, 'noche', 'nada', en(t, d * .45, d), sol=(-30, 46))
    foco(E.k1, (8.2, -2.4, 3.0), (4.4, .5, 1.4), 130, CALIDO, 1.2); foco(E.k2, (1.5, 3.5, 6), (4, .5, 1), 240, FRIO, 2.); foco(E.k3, (7.5, 5.5, 5), (-3, 0, 2.4), 800, FRIO, 3.); q = t / d; E.mira(Vector((me(9.6, 10.4, q), me(-.2, .2, q), me(1.1, .75, q))) + temblor(t, .05 * (1 - q)), (1.2, .4, me(2.2, 3.0, q)), me(22, 19, q), me(-5, 4, q)); E.astro(E.luna, 196, 40); bpy.context.view_layer.update(); E.deshace(t * .8 + .40, (4.4, .5))


def p10(E): E.base('nada', ('isla', 'estrellas'), ('s',))
def m10(E, t, d):
    """Un solo bloque en mitad de la nada, y tambien se va."""
    s = E.s; a = d * .50; c = max(0, t - a); E.isla.scale = (max(.001, 1 - sal(c / .22)),) * 3; E.isla.rotation_euler.z = c * 5; z = -.6 * c * c; s.en(0, 0, z, 0); w = en(t, a, a + .3); s.pose(braI=(10 + 50 * w, 6 + 60 * w), braD=(10 + 40 * w, 6 + 66 * w), musI=(24 * w, 10 * w), musD=(-20 * w, 12 * w), cab=(me(22, -10, w), 0), cuerpo=-8 * w); s.cara(susto=.9, boca=.5 * w)
    foco(E.k1, (2.6, -2.2, 3.2), (0, 0, 1.1), 170, BLANCO, 1.); foco(E.k2, (-2.4, 2.4, 2.8), (0, 0, 1.2), 240, (110, 146, 255), 1.2); q = t / d; E.mira((me(5.6, 4.6, q), me(1.0, .4, q), me(2.5, 1.9, q)), (0, 0, me(.60, .85, q)), 24, me(-6, 3, q))


def p11(E): E.base('nada', ('estrellas',), ('s',))
def m11(E, t, d):
    """Tu cara, muy cerca: los ojos se te quedan en blanco."""
    s = E.s; k = en(t, d * .20, d * .60); s.en(0, 0, .05 * math.sin(t * 2), 0); s.pose(cab=(me(-4, 5, k), me(6, 0, k), 4 * math.sin(t * 1.5)), braI=(20, 40), braD=(20, 40)); s.cara(susto=me(1., .1, k), boca=.3 * (1 - k)); E.ojosb(s, k, 6.)
    foco(E.k1, (1.8, -1.7, 2.5), (0, 0, 1.7), me(36, 30, k), mz((255, 234, 212), FRIO, k), .8); foco(E.k2, (-1.2, 1.5, 2.5), (0, 0, 1.7), 60, (110, 146, 255), .8); q = t / d; E.mira((me(2.15, 1.55, su(q)), me(.16, 0, q), 1.72), (0, 0, me(1.70, 1.70, q)), 27, me(4, 0, q))


def p12(E): E.base('nada', ('filas', 'estrellas'), ('s',))
def m12(E, t, d):
    """La camara se aleja: no eres el unico. Filas y filas, cada uno con la version en la que lo borraron."""
    for o in E.nomb: o.scale = (1, 1, 1)
    s = E.s; E.ojosb(s, 1); s.en(0, 0, 0, 0); q = 1 - (1 - t / d) ** 2; s.pose(braI=(4, 4), braD=(4, 4), cab=(me(5, -28, q), 0)); s.cara(); foco(E.k1, (6.5, -4.5, 7.5), (-3, 0, 1), 1500, (190, 210, 255), 3.); foco(E.k2, (-12, 6, 9), (-5, 0, 1), 2600, (96, 136, 255), 4.); foco(E.k3, (2.4, 1.6, 2.6), (0, 0, 1.6), 40, BLANCO, .8)
    E.mira((me(1.7, 6.6, q), me(0, .5, q), me(1.74, 5.6, q)), (me(0, -3.4, q), 0, me(1.72, 1.0, q)), me(27, 25, q), me(0, -4, q))


def p13(E): E.base('nada', ('filas', 'estrellas', 'tu'), ('s',))
def m13(E, t, d):
    """Y el nuevo, con su cartel, eres tu."""
    for o in E.nomb: o.scale = (.001 if abs(o.location.y) < .9 or o.location.x < -1 else 1,) * 3          # sin numeros detras del cartel
    s = E.s; E.ojosb(s, 1); k = en(t, d * .30, d * .30 + .16); s.en(0, 0, 0, 0); s.pose(braI=(4, 4), braD=(4, 4), cab=(me(12, -2, en(t, .1, .5)), 0)); s.cara(); E.tu.location = (0, 0, 2.24); E.tu.scale = (max(.001, k * (1 + .5 * golpe(t, d * .30 + .1, .2))),) * 3; foco(E.k1, (3.2, -2.6, 3.4), (0, 0, 1.5), 150, BLANCO, 1.2); foco(E.k2, (-6, 4, 6), (-2, 0, 1), 700, (96, 136, 255), 3.); foco(E.k3, (3.5, 2.5, 4.0), (-2, .5, 1.4), 200, (150, 180, 255), 2.)
    q = t / d; E.mira((me(3.6, 2.9, su(q)), me(-.6, -.2, q), me(1.72, 1.86, q)), (0, me(.05, 0, q), me(1.70, 1.76, q)), 24, me(4, -1, q))


def p14(E): E.base('noche', CASA + CIELO + PU, ('s', 'h'))
def m14(E, t, d):
    """De noche, lejos, una ventana con luz y alguien dentro. Vas hacia ella."""
    ambiente(E, 'noche', sol=(-35, 40)); E.lampara(3.2); E.fuera(1.3); s, h = E.s, E.h; s.en(-1.62, 1.92, -.50, 180); s.pose(cab=(6, 0), tor=(4, 0), **SENT); x = me(9.6, 6.4, t / d); y = me(1.25, 1.38, t / d); h.en(x, y, 0, 176); anda(h, t * 10, .85, cab=(-3, 0)); h.cara(); foco(E.k3, (-2.6, 2, 2.6), (4, 2.2, .5), 230, (255, 200, 126), .8); foco(E.k1, (x + 1.6, 4.2, 3.0), (x, y, 1.5), 100, FRIO, 1.2); foco(E.k2, (x + 1.0, -2.6, 3.2), (x, y, 1.5), 130, FRIO, 1.2)
    q = t / d; E.mira((x + me(3.4, 2.4, q), me(1.9, 1.95, q), me(1.55, 1.75, q)), (0, me(1.45, 1.7, q), me(2.1, 1.85, q)), me(25, 29, su(q)), me(-3, 1, q)); E.astro(E.luna, 172, 28)


def p15(E): E.base('noche', CASA + CIELO, ('s', 'h'))
def m15(E, t, d):
    """Por encima de tu hombro blanco: dentro hay alguien de espaldas, tranquilo. Corres, levantas la mano, y al tocar el cristal vuelve a empezar."""
    _uno(E, t); s, h = E.s, E.h; k = sal(t / (d * .72)); h.en(me(2.6, -.02, k), me(1.75, 2.02, k), .16 * k, 180); r = en(t, d * .30, d * .74); f = en(t, d - .13, d); w = math.sin(t * 15) * (1 - k); h.pose(braD=(me(20, 150, r) - 40 * f - 40 * w, 16), braI=(me(20, 46, en(t, d - .30, d)) + 40 * w, 8), musI=(-46 * w, 2), musD=(46 * w, 2), tor=(10 * (1 - k) + 5, 0), cab=(-4, 0)); h.cara(); s.pose(cab=(6, 4 * math.sin(t * 2)), tor=(4, 0), **SENT)
    E.lampara(1.5); foco(E.k1, (-3.2, .8, 2.7), (-1.6, 1.9, 1.3), 30, CALIDO, .7); foco(E.k2, (2.9, -.4, 3.0), (h.raiz.location.x, 1.9, 1.6), 90, FRIO, .9); foco(E.k3, (-1.4, 3.2, 2.4), (.4, 1.9, 1.7), 30, CALIDO, .6); foco(E.k4, (-.8, 1.1, 2.7), (-1.65, 1.92, 1.35), 26, (255, 240, 220), .4); q = su(t / d); E.mira((me(4.4, 1.75, q), me(1.45, .55, q), me(1.85, 2.24, q)), (-1.6, me(1.95, 1.98, q), me(1.62, 1.36, q)), me(24, 26, q), me(3, -2, q)); E.astro(E.luna, 176, 28)


PLANOS = {'p%02d' % (k + 1): (globals()['p%02d' % (k + 1)], globals()['m%02d' % (k + 1)]) for k in range(len(ENTRA))}
