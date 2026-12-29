# El saqueador disfrazado. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import puerta
from puerta import X, YS, brillan
from comun import *
import comun
from mc import lin

FRASES = ["One of these five villagers is a pillager.", "Let him in, and this village burns tonight.", "So you test them.", "Test one. Bread.", "A villager can't leave bread on the ground.", "All five jump on it.", "He's good.",
          "Test two. A zombie.", "Real villagers run.", "All five run.", "He's very good.", "Test three. The gate.", "Villagers can open any door.", "But never a fence gate.", "So you walk away. And you wait.", "Click.", "Got him.",
          "You let the other four in.", "Then you ring the bell.", "And a bell makes every raider nearby glow.", "You only looked for one."]
PAUSA = [.3, .4, .3, .25, .15, .5, .5, .6, .2, .5, .5, .2, .3, .4, .75, .7, 1.0, .4, .55, .8, 0]
BLOQUES = [(0, 2), (3, 6), (7, 10), (11, 13), (14, 16), (17, 20)]
ENTRA = [0, 1, 2, 3, 5, 6, 7, 8, 10, 11, 12, 13, 14, (15, -.52), 16, 17, 18, 19, 20]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, 2.0)
construir = puerta.Impostor
AZUL, CAL = (150, 184, 255), (255, 206, 160); A5 = tuple('a%d' % k for k in range(5)); Q5 = tuple('q%d' % k for k in range(5)); N5 = tuple('num%d' % k for k in range(5))


def de(E, n, k, fin=False): return E.T[k][1 if fin else 0] - E.ini[n]        # segundo del plano n en que empieza (o acaba) la frase k
def luces(E, t, x=20., k=1.): E.faroles(t); E.sol.data.energy = 5; foco(E.k1, (x - 4.5, 2.4, 3.2), (x, 0, 1.4), 150 * k, CAL, 2.4); foco(E.k2, (x + 5, -3., 4.2), (x, 0, 1.6), 420 * k, AZUL, 1.8)
def lunon(E, az=0, al=15, e=2.): E.astro(E.luna, az, al); E.luna.scale = (e,) * 3


CORTE = .75                                                          # segundo en que se pasa de la espalda a las cinco caras


def p01(E): E.calle(A5, N5)
def m01(E, t, d):
    """Por delante saluda; por detras esconde una ballesta. Corte: los cinco de cara, con su numero."""
    A = t < CORTE; [setattr(o, 'hide_render', not A) for o in E.oculta]
    if A:
        E.fila(20., t, 1.35); E.numeros(0); s = E.a[2]; k = sal(t / .30); w = math.sin(t * 17); s.pose(braI=(165, 20 + 18 * w), antI=(8, 10 * w), braD=(-24 + 3 * w * k, me(-6, -34, k)), antD=(8, me(0, -22, k)), tor=(3, 0), cab=(0, 0, 5 * w)); luces(E, t); foco(E.k1, (23.0, 2.4, 2.6), (20, 0, 1.1), 110, CAL, 1.2); foco(E.k2, (22, -3., 3.2), (20, 0, 1.4), 60, AZUL, 1.5); E.sol.data.energy = 1.; E.rayo(0); q = t / CORTE
        E.mira(Vector((me(23.0, 22.75, su(q)), me(.75, .60, q), me(1.35, 1.38, q))) + temblor(t, .05 * golpe(t, 0, .3)), (20, .12, me(.98, 1.02, q)), 25, me(5, 2, q)); lunon(E, 178, 14, 2.4); return
    t -= CORTE; d -= CORTE; q = min(1, t / d); E.fila(20., t, .84)
    for j, s in enumerate(E.a):                                          # cada uno da un salto y le sale su numero: 1, 2, 3, 4, 5
        f = golpe(t, 0, .4); u = max(0, min(1, (t - .04 - .11 * j) / .30)); s.raiz.location.z = .20 * math.sin(math.pi * u); a = 34 * math.sin(math.pi * u); s.pose(braI=(a, 3), braD=(a, 3), cab=(0, 0, 5 * math.sin(t * 5 + j * 1.3))); s.cara(susto=.4 * f + .35 * math.sin(math.pi * u), parp=parpadeo(t, .8 + j * .11), boca=.4 * math.sin(math.pi * u))
    luces(E, t, k=1.7); E.rayo(golpe(t, 0, .24)); E.mira(Vector((me(14.3, 14.75, su(q)), .1, me(1.6, 1.55, q))) + temblor(t, .06 * golpe(t, 0, .3)), (20, 0, me(1.22, 1.20, q)), 21, me(-2, 1, q)); lunon(E, 2, 15.5, 1.9); E.numeros(1)
    for j, n in enumerate(E.num): n.scale = (max(.001, en(t, .02 + .11 * j, .10 + .11 * j) * (1 + .45 * golpe(t, .08 + .11 * j, .2))),) * 3


def p02(E): E.calle(Q5, ('fuego',), sol=(178, 40), abre=(1, 1))
def m02(E, t, d):
    """La vision: la aldea ardiendo y cinco saqueadores que vienen de frente."""
    E.llama.en(t); n = E.brasas.n; z = (E.bP[:, 2] + E.bV * t) % 7; P = np.stack([E.bP[:, 0], E.bP[:, 1] + .3 * np.sin(t * 2 + E.bP[:, 0]), z], 1); E.humo.en(E.cam, t + 2.2)
    for j, s in enumerate(E.q):
        x0, y = ((-2.2, 0), (-3.6, 1.5), (-3.8, -1.5), (-5.4, .75), (-5.6, -.8))[j]; s.en(x0 + 1.35 * t, y, .03 * abs(math.sin(t * 8 + j)), 0); w = math.sin(t * 8 + j); s.pose(musI=32 * w, musD=-32 * w, braD=(84, -16), antD=6, braI=(78, -34, 10), antI=14, tor=(4, 4 * w), cab=(-4 * (j == 0), -4 * w)); s.cara()
    foco(E.k1, (4., -2, 1.2), (-1, 0, 1.5), 240, (255, 150, 70), 2.); foco(E.k2, (-9, 3, 4), (-2, 0, 1.6), 2600, (255, 120, 40), 3.); f = llama(t); [bombilla(l, p, 900 * f, (255, 130, 50)) for l, p in zip(E.puntos, ((-4, 3.6, 5), (-14, 3.6, 5.5), (7, 3.6, 5), (-4, -4.4, 5), (-14, -5, 6), (6, -4.4, 5)))]
    ambiente(E, 'noche', sol=(178, 40)); E.fondo.inputs[1].default_value = 1.3; E.nb['color'].outputs[0].default_value = (*lin((120, 52, 24)), 1); E.nb['densidad'].outputs[0].default_value = .018; E.nb['inicio'].outputs[0].default_value = 5
    q = t / d; E.mira(Vector((me(3.6, 4.6, q), me(-.5, -.2, q), me(.75, .95, q))) + temblor(t, .03), (-2, 0, me(1.75, 1.9, q)), 19, me(-5, 3, q)); E.brasas.pon(E.cam, P, np.where(z > .1, .10, 0), np.zeros(n)); E.astro(E.luna, 180, 40)


def p03(E): E.calle(A5)
def m03(E, t, d):
    """Pasada pegada a las cinco caras."""
    E.fila(20., t); q = su(t / d); y = me(1.95, -1.80, q); luces(E, t); foco(E.k1, (17.9, y + .6, 2.5), (20, y, 1.6), 60, CAL, 1.)
    for j, s in enumerate(E.a): g = math.degrees(math.atan2(y - YS[j], 1.9)); s.pose(cab=(0, max(-38, min(38, -g)), 0), braI=(4, 3), braD=(4, 3)); s.cara(mira=(max(-1, min(1, -g / 30)), 0), enfado=.7 * (j == 2), susto=.25 * (j != 2), pena=.5 * (j == 0))
    E.mira((18.45, y, 1.72), (20, y - .10, 1.62), 24, 7 * math.cos(q * math.pi)); lunon(E, 0, 20, 2.)


def p04(E): E.calle(A5, ('pant',))
def m04(E, t, d):
    """El pan vuela por encima de la puerta y cae entre ellos; diez ojos lo siguen."""
    E.fila(20.9, t); luces(E, t); foco(E.k3, (19., -1.2, 1.6), (19.9, 0, .1), 70, CAL, .5); b = de(E, 'p04', 3, True) - .38; a = b - .15; c = b + .75; k = max(0, min(1, (t - a) / (c - a))); u = max(0, t - c); P = Vector((me(15.3, 19.9, k), me(-.55, 0, k), me(1.35, .17, k) + 2.6 * k * (1 - k) + .16 * abs(math.sin(u * 9)) * math.exp(-u * 5))); E.pant.location = P; E.pant.rotation_euler = (0, math.radians(-700 * k), math.radians(60 + 240 * k)); E.pant.scale = (.95 if t >= a - .2 else .001,) * 3
    for j, s in enumerate(E.a):
        h = P - Vector((20.9, YS[j], 1.7)); yaw = math.degrees(math.atan2(h.y, -h.x)); pi = math.degrees(math.atan2(-h.z, math.hypot(h.x, h.y))); g = en(t, a, a + .12); w = en(t, c + .35 + .05 * j, c + .6 + .05 * j); s.pose(cab=(me(0, max(-30, min(44, pi)), g), max(-45, min(45, -yaw)) * g, 0), tor=(16 * w, 0), braI=(me(4, 44, w), 4), braD=(me(4, 44, w), 4)); s.cara(susto=.9 * g, boca=.8 * w, mira=(0, 0))
    q = su((t - b) / .85); w = su((t - c - .1) / max(.2, d - c - .1)); E.mira(Vector((me(14.6, 18.75, q) - .5 * (t < b) * (1 - t / b), me(.1, -.34, q), me(2.0, me(1.55, .50, su((t - b - .45) / .7)), q))), Vector((me(20, me(20.2, 20.5, w), q), 0, me(1.35, me(.75, 1.05, w), su((t - b - .35) / .7)))), me(24, 18, q), me(-3, 5, q)); lunon(E, -4, 24, 2.)


def p05(E): E.calle(A5, ('pant',)); E.pant.rotation_euler = (0, math.radians(-700), math.radians(20)); E.pant.location = (19.9, -.1, .17)
def m05(E, t, d):
    """Los cinco se tiran a por el."""
    E.pant.scale = (.95 if t < .40 else .001,) * 3; luces(E, t); T_ = ((20.42, -.30, .86, 270), (20.40, .15, .30, 360), (19.92, -.22, 1.50, 270), (19.60, -.75, .30, 180), (19.52, -.30, .86, 270))     # montados en tres pisos: dos abajo, dos cruzados y uno encima
    for j, s in enumerate(E.a):
        a = .04 + .05 * (2, 0, 4, 1, 3)[j]; k = en(t, a, a + .42); x, y, z, g = T_[j]; r = math.radians(g); f = t * 24 + j * 2; v = k * (1 - .4 * en(t, d * .7, d)); s.raiz.location = (me(20.8, x - .95 * math.cos(r), k), me(YS[j], y - .95 * math.sin(r), k), me(0, z, k) + 1.5 * k * (1 - k) + .03 * v * math.sin(f)); s.raiz.rotation_euler = (.05 * v * math.sin(f * .7), math.radians(88) * k, me(math.pi, r, k))
        s.pose(braI=(me(4, 168 + 14 * math.sin(f) * v, k), 8), braD=(me(4, 168 - 14 * math.sin(f) * v, k), 8), musI=22 * math.sin(f) * v, musD=-22 * math.sin(f) * v, cab=((-66 if j in (0, 2, 4) else -8) * k, {1: -75, 3: 75}.get(j, 0) * k + 9 * v * math.sin(f * .5))); s.cara(susto=.8, boca=.8)
    E.golpes.s.o.location = (20.0, 0, .6); E.golpes.en(E.cam, t - .46); [(setattr(m.s.o, 'location', (20.0, 0, .5)), m.en(E.cam, t - .50 - .12 * k)) for k, m in enumerate(E.migas)]
    q = t / d; g = golpe(t, .46, .3); E.mira(Vector((me(19.62, 19.5, q), me(-5.4, -5.0, q), me(1.5, 1.7, q))) + temblor(t, .10 * g), (19.95, 0, .85), 17, me(5, 3, q)); foco(E.k1, (18.9, -3., 3.4), (20, 0, .6), 170, CAL, 1.4); foco(E.k3, (18.9, -2.4, 2.6), (20, 0, .2), 60, CAL, 1.4); lunon(E, 84, 20, 2.)


def p06(E): E.calle(A5); [setattr(p, 'hide_render', False) for p in E.pan]
def m06(E, t, d):
    """Mastican los cinco a la vez, mirandonos."""
    E.fila(19.6, t, .80); luces(E, t)
    for j, s in enumerate(E.a): f = abs(math.sin(t * 11 + j * .5)); s.pose(cab=(6 * f, 0, 2 * math.sin(t * 2 + j)), braD=(70 + 5 * f, -30, 0), antD=(52, 0), braI=(4, 3)); s.cara(parp=.42, boca=.7 * f); E.pan[j].scale = (1 - .45 * en(t, .2, d),) * 3; m = E.migas[j]; m.s.o.location = s.raiz.location + Vector((-.42, 0, 1.45)); m.en(E.cam, (t + .13 * j) % .55)
    q = t / d; foco(E.k1, (17.2, .8, 2.4), (19.6, 0, 1.6), 90, CAL, 1.4); E.mira((me(14.3, 14.8, q), me(.25, .1, q), 1.85), (19.6, 0, 1.30), 24, 2); lunon(E, 2, 19, 2.2)


def p07(E): E.calle(A5 + ('z',)); [setattr(p, 'hide_render', False) for p in E.pan]
def m07(E, t, d):
    """Detras, del bosque, sale un zombi. Se giran los cinco a la vez."""
    E.fila(19.7, t); luces(E, t); [setattr(E.a[j].raiz.location, 'y', YS[j] + .22) for j in (0, 1)]; [setattr(E.a[j].raiz.location, 'y', YS[j] - .10) for j in (2, 3, 4)]; g = d - .62; b = en(t, g, g + .16); z = E.z; z.en(me(25.5, 21.0, sal(t / (g + .1))), .49, 0, 180); w = math.sin(t * 7) * (t < g); z.zombi(t * 3, musI=24 * w, musD=-24 * w, cab=(0, 0, 8 * math.sin(t * 2.2))); z.cara(enfado=.8)
    for j, s in enumerate(E.a): f = abs(math.sin(t * 11 + j * .5)) * (1 - b); a = (75, 68, 170, 110, 85)[j] * (1 if YS[j] > .46 else -1); s.pose(cab=(4 * f, (-1 if YS[j] > .46 else 1) * min(82, abs(a)) * b, 0), braD=(70 + 5 * f - 45 * b, -30), antD=(52, 0), braI=(4, 3)); s.cara(parp=.42 * (1 - b), boca=.6 * f + .8 * b, susto=b)
    foco(E.k3, (23.5, 2.2, 3.4), (21.5, .46, 1.5), 160, (170, 220, 150), 1.); q = t / d; E.mira((me(14.4, 15.4, su(q)), me(.30, .42, q), me(2.0, 2.05, q)), (20.4, .42, me(1.35, 1.5, q)), 23, me(3, -1, q)); lunon(E, 4, 21, 2.2)


def p08(E): E.calle(A5 + ('z',))
def m08(E, t, d):
    """Los cinco corren en circulo con los brazos arriba."""
    luces(E, t, 21.6, 1.3); c = (21.9, 0.); R = 2.05; f = t * 19
    for j, s in enumerate(E.a):
        an = t * 2.9 + j * .82 + .3; r = R * (1 + .10 * math.sin(t * 3 + j * 2)); s.en(c[0] + r * math.cos(an), c[1] + r * math.sin(an), .10 * abs(math.sin(f + j)), math.degrees(an) + 90); w = math.sin(f + j); s.pose(musI=42 * w, musD=-42 * w, braI=(158 + 16 * w, 22), braD=(158 - 16 * w, 22), tor=(8, 0), cab=(-8, 30 * math.sin(t * 7 + j))); s.cara(susto=1, boca=1)
    an = t * 2.9 - .72; z = E.z; z.en(c[0] + R * math.cos(an), c[1] + R * math.sin(an), 0, math.degrees(an) + 90); w = math.sin(t * 13); z.zombi(t * 4, musI=34 * w, musD=-34 * w); z.cara(enfado=1)
    q = t / d; E.mira(Vector((me(16.6, 16.9, q), me(-1.1, -.3, q), me(4.5, 3.9, q))) + temblor(t, .02), (21.7, 0, .75), 20, me(-6, 4, q)); lunon(E, 0, 24, 2.)


def p09(E): E.calle(A5 + ('z',))
def m09(E, t, d):
    """Apretados contra la puerta, asomando los ojos; el zombi, solo, no entiende nada."""
    luces(E, t, 19.4); z = E.z; z.en(22.4, -.1, 0, 180); z.zombi(t, braI=(30, 4), braD=(30, 4), antI=0, antD=0, cab=(0, 0, 16 * en(t, d * .45, d * .6))); z.cara(susto=.6, pena=.6)
    for j, s in enumerate(E.a): f = math.sin(t * 30 + j * 1.7); s.en(19.42 + (.35 if j in (1, 3) else 0), (1.05, .62, 0, -.60, -1.05)[j], (0, .26, .02, .30, 0)[j] + .012 * f, 180 + (8, 4, 0, -4, -8)[j]); s.pose(cab=(6, (-10, -5, 0, 5, 10)[j], 4 * math.sin(j)), braI=(74, -8), braD=(74, -8), antI=30, antD=30); s.cara(susto=1, pena=.8, boca=.25 + .2 * f, parp=parpadeo(t, .4 + .13 * j))
    q = t / d; foco(E.k1, (16.6, .8, 2.3), (19.4, 0, 1.5), 90, CAL, 1.4); E.mira((me(15.7, 16.35, su(q)), me(-.2, .05, q), 1.72), (19.6, 0, 1.45), 23, 0); lunon(E, 8, 22, 2.)


def p10(E): E.calle(A5)
def m10(E, t, d):
    """La puerta de la valla, en grande; detras, los cinco."""
    E.fila(20.5, t); luces(E, t); [s.cara(parp=.2) for s in E.a]; foco(E.k1, (15.8, 1.6, 2.2), (18.4, 0, .6), 90, CAL, .8); q = su(t / d); E.mira((me(15.4, 16.2, q), me(1.7, .5, q), me(.42, .62, q)), (18.5, 0, me(.75, .95, q)), 20, me(-6, 0, q)); lunon(E, -2, 20, 2.2)


def p11(E): E.calle(('v',)); E.port[0].hide_render = True; [setattr(o, 'hide_render', True) for o in E.port[0].children_recursive]
def m11(E, t, d):
    """Un vecino cualquiera abre su puerta y se mete en casa."""
    v = E.v; E.faroles(t); a = d * .34; k = en(t, 0, a); x = -.5; v.en(me(1.3, x, su(t / a)), me(1.4, 2.95, su(t / a)), 0, me(140, 90, k)); w = math.sin(t * 12) * (t < a); h = en(t, a - .1, a + .06) * (1 - en(t, a + .25, a + .4))
    if t > a + .3: u = t - a - .3; v.en(x, 2.95 + 2.2 * u, 0, 90); w = math.sin(t * 12)
    v.pose(musI=30 * w, musD=-30 * w, braD=(me(-20 * w, 88, h), 0), braI=(20 * w, 4), cab=(0, 0)); v.cara(parp=.15)
    for j, o in enumerate(E.port):
        for q in [o] + list(o.children_recursive): q.hide_render = (j == 0) == (t >= a + .06)
    bombilla(E.puntos[8], (-.5, 5.8, 2.), 70 * (t > a)); foco(E.k1, (2.6, .2, 2.8), (-.5, 3.5, 1.2), 120, CAL, 1.2); foco(E.k2, (-4, .4, 3.6), (-.5, 3, 1.4), 220, AZUL, 1.4); q = t / d; E.mira((me(1.35, .85, q), me(-1.9, -1.5, q), 1.75), (-.45, 4, 1.25), 21, me(3, 0, q)); E.astro(E.luna, 60, 40)


def p12(E): E.calle(A5)
def m12(E, t, d):
    """Los cinco empujan la verja con la cara, como en el juego."""
    luces(E, t, 19.2)
    for j, s in enumerate(E.a): f = t * 9 + j * 1.3; e = max(0, math.sin(f)); s.en(19.50 - .22 * e + (.62 if j in (1, 3) else 0), (.98, .62, .05, -.55, -.98)[j], .03 * abs(math.cos(f)), 180); w = math.sin(f * 2); s.pose(tor=(7 * e, 0), cab=(-9 * e, 6 * math.sin(t * 5 + j), 0), musI=26 * w, musD=-26 * w, braI=(6 - 12 * w, 3), braD=(6 + 12 * w, 3)); s.cara(parp=.25, susto=.15)
    q = t / d; foco(E.k1, (16.2, -2.4, 2.4), (19, 0, 1.2), 110, CAL, 1.1); E.mira((me(16.6, 16.9, q), me(-3.0, -2.5, q), me(1.45, 1.35, q)), (19.0, .1, 1.05), 20, me(-3, 1, q)); lunon(E, 30, 24, 2.)


def p13(E): E.calle(A5)
def m13(E, t, d):
    """Nos alejamos calle adentro sin dejar de mirarlos."""
    E.fila(20.2, t); luces(E, t); [s.cara(parp=parpadeo(t, 1.7 + .02 * j), susto=.15) for j, s in enumerate(E.a)]; q = su(t / (d * .75)); p = t * 7.5 * (t < d * .7); E.mira((me(15.6, 8.6, q), .15 + .05 * math.sin(p / 2), 1.68 + .05 * abs(math.sin(p))), (20, 0, me(1.55, 1.25, q)), me(22, 25, q), .8 * math.sin(p / 2)); lunon(E, 1, 16, 2.4)


def p14(E): E.calle(A5)
def m14(E, t, d):
    """Clic: el del sombrero ha abierto la verja. Nos ve. Los otros cuatro le senalan."""
    c = de(E, 'p14', 15) + .12; luces(E, t, 19.4); E.verja(0, t >= c); k = en(t, c + .28, c + .42); p = en(t, c + .50, c + .66)
    for j, s in enumerate(E.a):
        s.en(*((19.30, -.42), (20.0, .98), (20.7, .42), (20.6, -1.28), (19.9, -1.75))[j], 0, 180)
        if j == 0: s.pose(braD=(62, -4), antD=(16, 0), braI=(6, 3), tor=(14 * (1 - k), 0), cab=(me(22, -4, k), 0)); s.cara(susto=me(0, 1, k), parp=.5 * (1 - k), boca=.7 * k, pena=.6 * p)
        else: y = YS[j]; lado = 1 if s.raiz.location.y < -.42 else -1; s.pose(**{('braD' if lado > 0 else 'braI'): (86 * p, -34 * p), ('braI' if lado > 0 else 'braD'): (4, 3)}, cab=(4 * p, -30 * lado * p, 0)); s.cara(susto=.5 * p, enfado=0)
    q = su((t - c - .1) / .34); foco(E.k1, (16.6, .6, 2.1), (19.3, -.4, 1.4), 80, CAL, .9); E.rayo(golpe(t, c + .34, .26)); E.mira(Vector((me(17.15, 16.0, q), me(.55, -.30, q), me(1.02, 1.55, q))), (me(18.7, 19.4, q), me(-.35, -.42, q), me(.72, 1.55, q)), me(23, 22, q), me(-5, 1, q)); lunon(E, 6, 22, 2.)


def p15(E): E.calle(('a0', 'q0', 'r'), abre=(0, 1))
def m15(E, t, d):
    """Puf: era un saqueador. El golem lo manda a las estrellas."""
    a, g = .24, .92; s, q0, r = E.a[0], E.q[0], E.r; luces(E, t, 18.6); s.ver(t < a); q0.ver(t >= a); E.secreto[0].hide_render = t >= a; brillan(s, False); brillan(q0, False); P = Vector((18.75, -.42, 0)); s.en(P.x, P.y, 0, 180); s.pose(braI=(150, 22), braD=(150, 22)); s.cara(susto=1, boca=1); E.puf[0].s.o.location = P; E.puf[0].en(E.cam, t - a)
    u = max(0, t - g); v = min(1, u / .75); q0.raiz.location = P + Vector((2.0 * u + 30 * u * u, 1.2 * u, 15 * u + 22 * u * u)) if u > 0 else P; q0.raiz.rotation_euler = (math.radians(60 * u), math.radians(-760 * u), math.radians(180)); m = en(t, .5, .66); q0.pose(braD=(me(20, 160, min(1, m + u * 9)), 20), braI=(me(20, 160, min(1, m + u * 9)), 20), cab=(-14 * m, 34 * m * (u == 0)), musI=30 * (u > 0), musD=-24 * (u > 0)); q0.cara(boca=m)
    b = en(t, .30, .66); h = en(t, g - .16, g + .06); r.en(me(15.3, 16.95, b), me(-3.1, -1.35, b), .05 * abs(math.sin(b * 9)), 28); r.pose(braD=(me(me(0, -70, en(t, .5, .76)), 158, h), 8), antD=(10, 0), braI=(-24 * h, 8), tor=(me(10, -8, h), me(-26 * en(t, .5, .76), 26, h)), cab=(me(6, -16, h), 0), musI=14, musD=-14); r.cara(enfado=1)
    E.golpes.s.o.location = P + Vector((-.1, 0, 1.3)); E.golpes.en(E.cam, u if u > 0 else -1); n = E.estela.n; kk = np.arange(n) / n * .8; w = u - kk; Z = np.stack([P.x + 2 * kk + 30 * kk ** 2, P.y + 1.2 * kk, 1 + 15 * kk + 22 * kk ** 2], 1); E.estela.pon(E.cam, Z, np.where((w > 0) & (w < .7), .35 + 1.6 * kk + .8 * np.maximum(w, 0), 0), (np.clip(w / .7, 0, .99) * 12).astype(int)); f = math.sin(max(0, min(1, (u - .72) / .34)) * math.pi)
    k = en(t, g + .02, g + .5); L = Vector((me(18.2, 30, k), me(-.7, .6, k), me(1.45, 21, k))); E.mira(Vector((14.5, .9, .95)) + temblor(t, .12 * golpe(t, g, .3)), L, 19, me(-4, 3, k)); dr = (L - E.cam.location).normalized(); E.lucero.pon(E.cam, [E.cam.location + dr * 30], [2.6 * f], [0], np.array([t * 3])); lunon(E, 20, 26, 1.8); q0.ver(t >= a and u < .8); brillan(q0, False)


def p16(E): E.calle(A5[1:], abre=(1, 1))
def m16(E, t, d):
    """Entran los cuatro. Las sombras, por delante."""
    luces(E, t, 17.5, .8); foco(E.k3, (12.2, -1.6, 2.4), (15.5, 0, 1.), 45, CAL, 1.2); L = ((None,), (19.3, .70), (19.9, -.30), (21.2, .62), (21.9, -.40))
    for j in range(1, 5):
        s = E.a[j]; x, y = L[j]; f = t * 9.5 + j * 1.7; s.en(x - 2.7 * t, y, .04 * abs(math.sin(f)), 180); anda(s, f, .8, cab=(0, 0)); s.cara(susto=.1, parp=parpadeo(t, .5 + .2 * j))
    q = t / d; E.mira((me(12.4, 11.2, q), me(-1.9, -1.8, q), me(.75, .95, q)), (me(17.4, 14.2, q), .25, me(1.05, 1.0, q)), 20, me(4, -2, q)); lunon(E, 6, 20, 2.4)


def p17(E): E.calle(A5[1:], abre=(1, 1))
def m17(E, t, d):
    """La campana: el golpe, y como se balancea."""
    detras(E, t); g = de(E, 'p17', 18, True) - .30; toca(E, t - g); E.faroles(t); foco(E.k1, (8.6, 1.4, 2.4), (6.5, 0, .9), 70, CAL, .8); foco(E.k2, (3.4, -1.8, 3.), (6.5, 0, .8), 220, AZUL, 1.2); q = t / d; E.mira(Vector((me(8.9, 8.25, su(q)), me(.75, .35, q), me(1.35, 1.15, q))) + temblor(t, .05 * golpe(t, g, .3)), (6.5, 0, .72), 22, me(4, 0, q)); E.astro(E.luna, 178, 26); E.luna.scale = (1.6,) * 3


def toca(E, u):
    """Balanceo de la campana u segundos despues del golpe."""
    E.badajo.rotation_euler = (0, math.radians(34) * math.sin(u * 12.5) * math.exp(-u * 1.1), 0) if u > 0 else (0, 0, 0)
def detras(E, t, x=(12.2, 10.9, 10.9, 12.2)):
    for j, y in zip(range(1, 5), (1.2, .46, -.46, -1.2)): s = E.a[j]; s.en(x[j - 1], y, 0, 180); s.pose(braI=(3, 3), braD=(3, 3), cab=(2, 0, 1.5 * math.sin(t * 1.5 + j))); s.cara(parp=.12)


def p18(E): E.calle(A5[1:], abre=(1, 1), sol=(1, 21))
def m18(E, t, d):
    """Al sonar, los cuatro giran la cabeza a la vez. Luego la campana: una luz blanca crece a nuestra espalda y trae cuatro sombras con ballesta."""
    detras(E, t); toca(E, t + .55); c = d * .36; [brillan(s, t >= c) for s in E.a[1:]]
    if t < c:
        k = en(t, .28, .42); E.sol.data.energy = 1.2; E.faroles(t); E.badajo.rotation_euler = (0, 0, 0); q = t / c
        for j, g in zip(range(1, 5), (38, -34, 30, -40)): s = E.a[j]; s.pose(braI=(3, 3), braD=(3, 3), cab=(me(-4, 7, k), g * (1 - k), 0)); s.cara(parp=me(.12, .34, k))
        foco(E.k1, (8.2, 1.3, 2.7), (11, 0, 1.6), 80, CAL, 1.); foco(E.k2, (13.4, -2.2, 3.6), (11.4, 0, 1.8), 260, AZUL, 1.4); E.mira((me(7.9, 8.35, su(q)), me(.2, .05, q), 1.62), (11.2, 0, 1.62), 21, 0); lunon(E, 0, 20, 2.4); return
    E.faroles(t, .8); b = en(t, d * .42, d * .85); p = 1 + .06 * math.sin(t * 9); foco(E.k1, (8.6, 1.4, 2.4), (6.5, 0, .9), 50 * (1 - .6 * b), CAL, .8); foco(E.k2, (3.4, -1.8, 3.), (6.5, 0, .8), 160, AZUL, 1.2); E.sol.data.color = (1, 1, 1); E.sol.data.energy = me(1.2, 15, b) * p; q = t / d; E.mira((me(8.7, 8.95, q), me(.3, .05, q), me(1.35, 1.9, su(q))), (me(6.5, 5.6, b), 0, me(.75, .45, b)), 21, me(-3, 0, q)); E.astro(E.luna, 178, 26); E.luna.scale = (1.6,) * 3


def p19(E): E.calle(A5[1:] + Q5[1:], abre=(1, 1)); E.port[0].hide_render = False
def m19(E, t, d):
    """Nos damos la vuelta: los cuatro brillan. Puf: los cuatro."""
    c = de(E, 'p19', 20, True) - .30; detras(E, t); g = sal(t / .30); a = math.radians(180 * (1 - g)); o = Vector((8.0, 0, 1.70)); E.faroles(t); v = 1 + .10 * math.sin(t * 9)
    for j in range(1, 5):
        s, q = E.a[j], E.q[j]; b = c + .05 * (j - 1); s.ver(t < b); q.ver(t >= b); E.secreto[j].hide_render = t >= b; brillan(s, t < b); brillan(q, t >= b); s.cara(parp=.30, enfado=.5 * en(t, .3, .6)); s.pose(braI=(3, 3), braD=(3, 3), cab=(8, 0, (9, -7, 8, -9)[j - 1] * en(t, .35, .9))); q.raiz.location = s.raiz.location; q.raiz.rotation_euler = s.raiz.rotation_euler; k = en(t, b + .08, b + .28); y = s.raiz.location.y; q.pose(braD=(88 * k, me(4, -10 + 5 * y, k)), antD=(4 * k, 0), braI=(76 * k, -34 * k), antI=(12 * k, 0), cab=(6, -8 * y)); q.cara(); E.puf[j].s.o.location = s.raiz.location; E.puf[j].en(E.cam, t - b); E.pan[j].hide_render = True
    foco(E.k1, (8.4, 1.1, 2.6), (10.9, 0, 1.4), 60, (225, 235, 255), 1.); foco(E.k3, (11, 0, 3.6), (11, 0, 0), 60 * v, (255, 255, 255), 2.); E.rayo(max(golpe(t, c, .3), .9 * golpe(t, d - .55, .3))); z = su((t - .3) / max(.3, d - .3)); E.mira(o + Vector((.55 * z, 0, 0)) + temblor(t, .06 * golpe(t, c, .3)), o + Vector((math.cos(a), math.sin(a), me(-.35, -.10, g))) * 1. + Vector((.55 * z, 0, 0)), 19, 16 * (1 - g)); lunon(E, 0, 20, 2.4)


PLANOS = {'p%02d' % (k + 1): (globals()['p%02d' % (k + 1)], globals()['m%02d' % (k + 1)]) for k in range(len(ENTRA))}
