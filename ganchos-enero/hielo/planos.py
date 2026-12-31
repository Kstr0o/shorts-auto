# Si paras, te hundes. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import mar
from mar import SUELO, CORTE, X0
from comun import *
import comun

FRASES = ["If you stop, you sink.", "Your boots freeze the sea.", "The sun melts it behind you.", "Then the sun goes down.", "And the ice stops melting.", "Now there's a road behind you.", "And a zombie just found it.",
          "So you drop a torch.", "He sinks like a stone.", "But zombies don't drown.", "They change.", "And when the sun comes up,", "he's right under you, waiting.", "Because now,"]
PAUSA = [.18, .20, .25, .20, .28, .20, .28, .50, .30, .28, .45, .20, .30, 0]
BLOQUES = [(0, 2), (3, 4), (5, 6), (7, 8), (9, 10), (11, 13)]
ENTRA = [0, 1, 2, 3, 4, 5, 6, (6, 1.0, 0), 7, (7, -.12), 8, 9, 10, 11, 12, 13]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .05)
construir = mar.Mar

SOL, LUNA, CIAN, FUEGO = (255, 214, 160), (170, 198, 255), (90, 240, 235), (255, 150, 66); LADO = ('marc', 'frente', 'fondo', 'nubes', 'solp', 'luna', 'estrellas'); SUP = ('mar', 'fondo', 'nubes', 'solp', 'luna', 'estrellas')
def corre(s, f, k=1., **p):
    w = math.sin(f) * k; c = math.cos(f) * k; d = dict(musI=52 * w + 6 * k, musD=-52 * w + 6 * k, panI=-14 * k - 62 * max(0, c), panD=-14 * k - 62 * max(0, -c), braI=(-58 * w, 6), braD=(58 * w, 6), antI=62 * k, antD=62 * k, tor=(15 * k, 8 * w), cab=(-10 * k, -8 * w)); d.update(p); s.pose(**d)
def paso(E, t): E.mm['t'].outputs[0].default_value = t * 1.6
def nada_(a, t, k=1., **p):
    """Nada tumbado hacia delante, mirando arriba."""
    w = math.sin(t * 7) * k; d = dict(cuerpo=74, cab=(-62, 6 * math.sin(t * 2)), braI=(150 + 16 * w, 10), braD=(150 - 16 * w, 10), antI=14, antD=14, musI=26 * w, musD=-26 * w, panI=-16, panD=-16); d.update(p); a.pose(**d)


def _bucle(E, t):
    """El mar cortado: tu arriba, corriendo; el hielo se rompe pegado a tus talones y el, debajo, sube, te agarra la bota y te sueltas. Lo comparten el primer plano y el ultimo (alli con t negativo)."""
    s, a = E.s, E.a; x = 2. + E.v * t; f = t * 14; k = su(t / AGARRA); u = en(t, AGARRA - .04, AGARRA) - en(t, SUELTA, SUELTA + .10); z = su((t - SUELTA) / .7); tira = .55 * u * sal((t - AGARRA) / .16) + .05 * u * math.sin(t * 38)          # k: sube; u: te tiene; z: se vuelve a hundir
    paso(E, t); E.botas(t); s.en(x - tira, 0, .05 * abs(math.cos(f)) * (1 - u) - .24 * u, 0); corre(s, f, cab=(-6, 26 + 30 * u))
    if u > 0: w = math.sin(t * 30); s.pose(musD=me(6, -58, u), panD=me(-14, -8, u), musI=me(10, 52, u), panI=me(-20, -58, u), tor=(me(15, 40, u), 10 * u), cab=(me(-6, -34, u), 26 + 34 * u), braI=(60 + 80 * u + 24 * w, 20 * u), braD=(60 + 80 * u - 24 * w, 20 * u), antI=20, antD=20)
    s.cara(susto=.75 + .25 * u, boca=.45 + .55 * u); E.camino(x, t, cola=-.50 - .12 * k - .25 * u, R=2.2, corte=-1)
    a.en(x - me(me(.95, 1.16, k), 1.9, z) - tira * .6, me(-.9, -.20, k), me(me(-2.62, -1.42, k), -2.9, z) + .10 * math.sin(t * 3) * (1 - k), me(-24, -30, k)); nada_(a, t, cuerpo=me(me(74, 16, k), 60, z), braD=(me(150 - 16 * math.sin(t * 7), 146 - 52 * u, k), 10 - 6 * k), braI=(me(150 + 16 * math.sin(t * 7), 152 - 14 * u, k), 10), cab=(me(-62, -34, k), 6 * math.sin(t * 2))); a.cara(); E.brillo(1.); E.burbujas(t, (x - 1.6, -.5, -3.), 2.2, .5, .10, -1.); E.salpica(max(0, t - AGARRA + .12), (x - 1.1, -.4, .05), 1.6) if AGARRA - .12 < t < AGARRA + .7 else None
    foco(E.k1, (x + 2.6, -4.6, 3.6), (x, 0, 1.), 190, (255, 244, 224), 1.6); foco(E.k2, (x + .9, -3.6, -1.6), (x - .5, -.9, -2.2), 130, CIAN, 1.2); foco(E.k3, (x + .6, -3.8, 1.2), (x - 1.0, -.3, .2), 90 * k, CIAN, 1.2); E.ray.f.outputs[0].default_value = .45; E.ray.en(E.cam, (x, 2.5, -.1), 5, (.35, -.05, -1), t); return x
AGARRA, SUELTA = .50, 1.18                                                        # cuando te agarra la bota y cuando te sueltas
CAM0 = lambda x, q: ((x + me(.55, .15, q), -5.9, me(.35, .15, q)), (x + me(-.45, -.62, q), 0, me(-.52, -.05, q)))


def p01(E): E.base('dia', LADO + ('telon', 'rayos'), ('s', 'a'), velo=(.10, .75))
def m01(E, t, d): x = _bucle(E, t); q = t / d; g = golpe(t, AGARRA, .3); c, h = CAM0(x + .10 * su(t / .4), su(t / .55)); E.mira(Vector(c) + temblor(t, .03 + .14 * g), h, me(21, 30, su(t / .55)) + 3 * g, me(-4, 4, su(q)))


def p02(E): E.base('dia', SUP, ('s',))
def m02(E, t, d):
    """Las botas: cada paso congela el agua por delante."""
    s = E.s; x = -6 + 3.6 * t; f = t * 10; paso(E, t); E.botas(t, 2.2); s.en(x, 0, 0, 0); corre(s, f, .8); s.cara(); E.v = 3.6; E.camino(x, t, 0, R=1.75); E.v = 5.6; r = E.tr[:90]; k = (r[:, 0] * .5 + .5 + t * 1.6) % 1; an = 6.283 * r[:, 1]; R = 1.5 + .5 * k
    E.chi.pon(np.stack([x + np.cos(an) * R, np.sin(an) * R, .05 + 1.1 * k * (1 - k) * (1 + r[:, 2])], 1), .07 * (1 - k), r[:, 3:6] * 6 * k[:, None]); foco(E.k1, (x + 2.4, -2.4, 2.2), (x, 0, .3), 90, (255, 240, 220), 1.); foco(E.k2, (x + 1.6, 1.8, .8), (x + .4, 0, .2), 60, (150, 120, 255), .8)
    q = t / d; E.mira(Vector((x + me(2.9, 2.4, q), me(-1.9, -1.2, q), me(1.25, .95, q))), (x + me(.7, .6, q), .05, me(-.05, .08, q)), 22, me(4, -2, q))


def p03(E): E.base('dia', SUP, ('s',))
def m03(E, t, d):
    """De frente, con el sol detras: miras hacia atras y el hielo revienta tras de ti."""
    s = E.s; x = 0 + E.v * t; f = t * 14; paso(E, t); E.botas(t); s.en(x, 0, .05 * abs(math.cos(f)), 0); g = en(t, d * .22, d * .40) - en(t, d * .70, d * .85); corre(s, f, cab=(-8, 74 * g)); s.cara(susto=.8, boca=.5); G = E.camino(x, t, cola=-.42, R=2.6); E.salpica((t * 2.2) % 1 * .7, (x - 1.7, .6 * math.sin(int(t * 2.2) * 2.4), 0), 1.1)
    ambiente(E, 'dia', sol=(172, 34)); foco(E.k1, (x + 3., -2., 2.4), (x, 0, 1.2), 95, (255, 236, 210), 1.4); q = t / d; E.mira(Vector((x + me(3.1, 2.7, q), me(-1.1, .8, su(q)), me(1.9, 2.35, q))) + temblor(t, .035), (x - me(.2, .7, q), 0, me(.95, .75, q)), 21, me(-5, 4, q)); E.astro(E.solp, 172, 20)


def p04(E): E.base('oro', SUP, ('s',))
def m04(E, t, d):
    """El sol se mete en el mar y todo se queda azul. Tu, en silueta."""
    s = E.s; x = 4 + 4.6 * t; q = t / d; k = su(q * 1.1); h = me(5.5, -5.5, k); f = t * 12; paso(E, t); s.en(x, 0, 0, 0); corre(s, f, .8, tor=(10, 0)); s.cara(); E.v = 4.6; E.camino(x, t, 1 - .8 * k, cola=me(-.3, 1, k), R=2.4); E.v = 5.6; ambiente(E, 'oro', 'luna', en(q, .35, 1), sol=(90, max(3, h + 3))); E.botas(t, 1.5)
    foco(E.k1, (x + 1.6, -4, 3), (x, 0, 1), 40, LUNA, 1.5); foco(E.k2, (x - 1, 3.6, 2.4), (x, 0, 1.1), 260 * (1 - k), (255, 170, 90), 1.4); E.mira((x + me(-.3, .3, q), -7.6, me(1.0, 1.3, q)), (x + me(.1, .3, q), 0, me(1.75, 1.9, q)), 26, me(-2, 2, q)); E.astro(E.solp, 90, h); E.estrellas.hide_render = q < .3


def p05(E): E.base('luna', SUP, ('s',))
def m05(E, t, d):
    """Te paras. Miras abajo, esperas... y no pasa nada."""
    s = E.s; X = 14.; k = sal(t / .42); x = me(X - 1.5, X, k); paso(E, t); s.en(x, 0, 0, 0); corre(s, t * 12, 1 - k, **(dict(tor=(me(15, 4, k), 0), cab=(me(-10, 40, en(t, .3, .6)) - 34 * en(t, d * .72, d * .88), 0), braI=(18 * k, 6 + 16 * k), braD=(18 * k, 6 + 16 * k), antI=14, antD=14)))
    s.cara(susto=.6 * (1 - en(t, d * .7, d * .85)), pena=.4 * k, boca=.35, mira=0); G = E.camino(x, t, 0, R=2.5, extra=lambda G, c: np.where((G >= 0) & (E.hi.r + .10 * np.hypot(c[:, 0] - X, c[:, 1]) < .62), 1, G)); E.botas(t, 1.6)
    foco(E.k1, (X + 2.6, -2.4, 2.8), (X, 0, 1.2), 70, LUNA, 1.2); foco(E.k2, (X - 2.4, 2.2, 3.2), (X, 0, 1.3), 260, (140, 180, 255), 1.4); q = t / d; r = su(q * 1.15); E.mira(Vector((X + me(2.2, 2.0, r), me(-1.6, -.7, r), me(.35, 1.25, r))) + temblor(t, .02 * (1 - k)), (X, 0, me(.28, 1.38, r)), me(20, 21, r), me(5, -3, r)); E.astro(E.luna, 168, 27)


def p06(E): E.base('luna', SUP, ('s', 'z'))
def m06(E, t, d):
    """La camara sube: el camino llega hasta la orilla. Muy al fondo ya anda alguien por el."""
    s = E.s; X = 14.; q = .55 * sal(t / d) + .45 * t / d; z = E.z; w = math.sin(t * 6); z.en(-26 + 1.6 * t, .1, 0, 0); z.zombi(t, musI=26 * w, musD=-26 * w); s.en(X, 0, 0, me(0, 172, en(t, .0, .35))); s.pose(braI=(10, 8), braD=(10, 8), cab=(-2, 0)); s.cara(susto=.5); paso(E, t); E.camino(X, t, 0, R=1.75, extra=lambda G, c: np.where((G >= 0) & (E.hi.r < .3), 1, G)); E.botas(t, 1.6)
    ambiente(E, 'luna', sol=(200, 40)); foco(E.k1, (X + 3, -2.4, 4), (X, 0, 1), 130, LUNA, 1.4); foco(E.k2, (-18, -10, 12), (-14, 0, 0), 5200, (160, 196, 255), 6); E.mira((X + me(2.6, 6.4, q), me(-.9, -2.4, q), me(1.9, 8.2, q)), (me(X - 3, X - 9, q), me(0, -.2, q), me(1.0, 0, q)), me(21, 25, q), me(-5, 4, q)); foco(E.k3, (-24, -5, 7), (-25, 0, .5), 900, (190, 214, 255), 2.); E.astro(E.luna, 180, 14)


def p07(E): E.base('luna', SUP, ('s', 'z'))
def m07(E, t, d):
    """Desde detras de sus pies: pisa el hielo, y tu estas al fondo."""
    z = E.z; q = t / d; x = 1.6 + 1.5 * t; f = t * 5.2; w = math.sin(f + .6); z.en(x, .2, 0, 0); z.zombi(t, musI=26 * w, musD=-26 * w, panI=-18 * max(0, -w), panD=-18 * max(0, w), tor=(6, 5 * w), cab=(4, 0, 10)); z.cara(enfado=1); E.s.en(14.5, -.25, 0, 176); E.s.pose(); E.s.cara(susto=1); paso(E, t); E.camino(14.5, t, 0, R=1.75, extra=lambda G, c: np.where((G >= 0) & (E.hi.r < .3), 1, G)); E.botas(t, 2)
    foco(E.k1, (x - 1.8, -2.2, 3.4), (x, .2, .8), 110, LUNA, 1.2); foco(E.k2, (x + 2.8, 2.4, 3.2), (x, .2, 1.2), 240, (150, 190, 255), 1.2); foco(E.k3, (12.4, -2, 3), (14.5, -.25, 1), 120, LUNA, 1.); r = su(q); E.mira((x - me(1.5, 2.5, r), me(-.75, -.22, r), me(.34, 1.95, r)), (x + me(.6, 6, r), me(.12, .06, r), me(.30, 1.0, r)), me(22, 27, r), me(6, -3, q)); E.astro(E.luna, 20, 19)


def p08(E): E.base('luna', SUP, ('s', 'z'))
def m08(E, t, d):
    """De frente: viene por tu camino, con la luna detras."""
    z = E.z; q = t / d; x = 6.2 + 1.9 * t; w = math.sin(t * 6.2); z.en(x, .1, .03 * abs(w), 0); z.zombi(t * 2, braI=(92 + 5 * w, -5), braD=(84 - 5 * w, -5), musI=30 * w, musD=-30 * w, panI=-20 * max(0, -w), panD=-20 * max(0, w), tor=(8, 7 * w), cab=(-6, -7 * w, 14 + 4 * w)); z.cara(enfado=1, boca=.5 + .3 * math.sin(t * 9)); E.s.ver(False); paso(E, t); E.camino(14.5, t, 0, R=1.75, extra=lambda G, c: np.where((G >= 0) & (E.hi.r < .3), 1, G))
    foco(E.k1, (x + 2.6, -2.0, 2.6), (x, 0, 1.4), 62, LUNA, 1.); foco(E.k2, (x - 2.2, 1.8, 3.2), (x, 0, 1.5), 320, (140, 190, 255), 1.2); foco(E.k3, (x - 2.2, -2.2, 3.), (x, 0, 1.5), 200, (140, 190, 255), 1.2); E.mira(Vector((x + me(3.3, 2.2, su(q)), me(.55, .15, q), me(.75, 1.25, q))) + temblor(t, .03), (x, .05, me(1.35, 1.55, q)), 21, me(-6, 3, q)); E.astro(E.luna, 181, 24)


XT = 11.2                                                                       # donde cae la antorcha
def _luz(E, t, k=1.): bombilla(E.b1, (XT, 0, .75), 320 * k * llama(t), FUEGO)
def p09(E): E.base('luna', SUP + ('antorcha',), ('s', 'z'))
def m09(E, t, d):
    """Cae la antorcha en primer termino y lo tine todo de naranja; el zombi, a dos pasos."""
    b = .42; u = min(1, t / b); s, z = E.s, E.z; x = 7.3 + 1.0 * t; w = math.sin(t * 5.5); z.en(x, .15, 0, 0); z.zombi(t * 2, musI=24 * w, musD=-24 * w, tor=(8, 5 * w), cab=(-4, 0, 12)); z.cara(enfado=1, boca=.6); s.en(12.4 + .8 * en(t, .3, .9), -.35, 0, 180); s.pose(braD=(me(74, 26, en(t, 0, .35)), 6), antD=10, braI=(20, 12), tor=(me(16, -6, en(t, .1, .5)), 0), cab=(12, 0)); s.cara(susto=.9, enfado=.4)
    o = E.ant; o.location = (XT, 0, 1.25 * (1 - u * u) + .16 * abs(math.sin(max(0, t - b) * 11)) * math.exp(-max(0, t - b) * 7)); o.rotation_euler = (0, 3.6 * (1 - u), 0); o.scale = (1.35,) * 3; paso(E, t); g = en(t, b, b + .12); _luz(E, t, .35 + .65 * g); r = max(0, t - b - .25) * 2.6; E.camino(14.5, t, 0, R=1.75, extra=lambda G, c: np.where(G >= 0, np.clip(np.floor((r - np.hypot(c[:, 0] - XT, c[:, 1])) * 1.4 + E.hi.r), 0, 3), G))
    foco(E.k1, (XT + 1, -3, 3), (XT - 1, 0, .8), 50, LUNA, 1.2); foco(E.k2, (x - 2, 2, 3.2), (x, 0, 1.4), 240, (140, 190, 255), 1.2); q = t / d; E.mira(Vector((me(XT + 2.7, XT + 2.35, q), me(1.0, .75, q), me(.55, .75, q))) + temblor(t, .04 * golpe(t, b, .25)), (me(XT - .2, XT - .9, q), .02, me(.62, .72, q)), 21, me(-4, 2, q)); E.astro(E.luna, 190, 24)


def p10(E): E.base('luna', SUP + ('antorcha',), ('z',))
def m10(E, t, d):
    """Desde arriba: las grietas corren desde la antorcha hasta sus pies."""
    z = E.z; x = 8.8 + .5 * min(t, .3); z.en(x, .1, 0, 0); k = en(t, d * .55, d * .8); z.zombi(t, cab=(me(-4, 46, k), 0, 6), musI=14, musD=-14); z.cara(susto=.6 * k); E.ant.location = (XT, 0, 0); E.ant.scale = (1.35,) * 3; E.ant.rotation_euler = (0, 0, 0); paso(E, t); _luz(E, t); r = me(1.2, 5.2, t / d); E.camino(14.5, t, 0, R=1.75, extra=lambda G, c: np.where(G >= 0, np.clip(np.floor((r - np.hypot(c[:, 0] - XT, c[:, 1])) * 1.7 + E.hi.r), 0, 3), G))
    foco(E.k1, (x - 1, -2.6, 3.8), (x, 0, 1), 130, LUNA, 1.); q = t / d; E.mira(Vector((me(XT + 1.9, XT + 1.1, q), me(-1.0, -.6, q), me(3.0, 2.6, q))) + temblor(t, .05 * q), (me(10.1, 9.4, q), .05, me(.35, .55, q)), 21, me(8, -4, q))


XH = 9.0
def p11(E): E.base('luna', LADO, ('z', 's'), (8, 40, 78), (40, 110, 170), velo=(.36, 1.0))
def m11(E, t, d):
    """El mar cortado: se abre el hielo bajo sus pies y cae a plomo."""
    b = .10; u = max(0, t - b); h = -(1.5 * u + 3.6 * u * u) if u < .55 else -(1.914 + 5.4 * (u - .55)); h = max(h, SUELO + .5); z = E.z; w = math.sin(t * 9); a = en(u, .05, .3); z.en(XH, .1, h, -30 - 25 * u); z.pose(braI=(me(88, 158, a), 18), braD=(me(88, 150, a), 24), antI=10, antD=16, musI=14 + 10 * w, musD=-10 - 10 * w, panI=-20, panD=-26, cab=(-26 * a, 0, 8), cuerpo=-8 * a); z.cara(susto=1, boca=1); E.s.en(12.9, 0, 0, 180); E.s.pose(cab=(22, 0), tor=(8, 0)); E.s.cara(susto=.6); paso(E, t)
    c = E.hi.c; dist = np.hypot(c[:, 0] - XH, c[:, 1]); roto = dist < 1.9 + .5 * E.hi.r; E.camino(14.5, t, 0, R=1.75, corte=CORTE, extra=lambda G, c: np.where(G < 0, -1, np.where(roto & (u > .06 * dist), -1, np.where(dist < 3.4, 3, 0)))); g = np.where(roto & (abs(c[:, 1]) < 1.75) & (c[:, 1] > CORTE) & (u > .06 * dist) & (u < .06 * dist + .8))[0]; E.pedazos(c[g], u - .06 * dist[g]); E.salpica(u, (XH, -.3, 0), 1.3) if u else E.gota.nada()
    E.burbujas(t, (XH, -.1, h + 1.2), 4.5, .4, .17, -.3); E.ray.f.outputs[0].default_value = .35; bombilla(E.b1, (11.4, 0, .75), 60 * llama(t), FUEGO); foco(E.k1, (XH + 2, -4.2, h + 3), (XH, 0, h + 1), 330, (140, 200, 255), 1.4); foco(E.k2, (XH - 1, 2.5, h + 4.5), (XH, 0, h + 1), 420, (120, 190, 255), 1.4); q = t / d; zc = me(.3, h + 1.0, en(u, .15, .7)); E.mira(Vector((XH + me(1.0, .3, q), -6.2, zc + .5)) + temblor(t, .10 * golpe(t, b, .3)), (XH + .1, 0, zc), 23, me(-3, 4, q)); E.astro(E.luna, 80, 24)


def p12(E): E.base('abismo', ('fondo', 'rayos', 'marc'), ('z',), bajo=(20, 70, 120))
def m12(E, t, d):
    """En el fondo, a oscuras. No se ahoga: se queda de pie, y levanta la cabeza."""
    z = E.z; X = XH; zs = suelo(E, X, 0); q = t / d; k = en(t, d * .35, d * .75); z.en(X, 0, zs, 180 + 20); z.pose(braI=(10 + 5 * math.sin(t * 1.6), 14), braD=(10 - 5 * math.sin(t * 1.6), 14), cab=(me(38, -30, k), 0, 6 * k), tor=(me(10, -4, k), 0), musI=4, musD=-4); z.cara(); E.burbujas(t, (X - .3, 0, zs + 1.6), 4., .10, .10 * (1 - en(t, d * .3, d * .6)), 0); E.ray.f.outputs[0].default_value = .5; E.ray.en(E.cam, (X + 1, 2, zs + 9), 4, (-.15, -.1, -1), t)
    foco(E.k1, (X - 2.2, -2.2, zs + 3.6), (X, 0, zs + 1.2), 110, (120, 190, 255), 1.); foco(E.k2, (X + 2, 2, zs + 3.6), (X, 0, zs + 1.3), 420, (90, 170, 255), 1.2); E.mira((X - me(3.6, 2.4, su(q)), me(-1.0, -.6, q), zs + me(.7, 1.1, q)), (X, 0, zs + me(1.05, 1.45, q)), 22, me(5, -2, q))


def p13(E): E.base('abismo', ('fondo', 'rayos'), ('z', 'a'), bajo=(20, 70, 120))
def m13(E, t, d):
    """La cara, muy cerca: un espasmo, y ya es otra cosa. Los ojos se encienden."""
    X = XH; zs = suelo(E, X, 0); b = d * .42; v = t < b; par = (not v) and t < b + .16 and int(t * 30) % 2; v = v or par; z = E.z if v else E.a; (E.a if v else E.z).ver(False); z.ver(True); q = t / d; e = golpe(t, b, .35) + .5 * en(t, b * .3, b) * (t < b); r = temblor(t, .05 * e); z.en(X + r.x, r.y, zs, 180); z.pose(cab=(me(-22, 4, en(t, b, b + .35)), 9 * math.sin(t * 38) * e, 14 * math.sin(t * 31) * e), tor=(-6, 0), braI=(16 + 50 * en(t, b, b + .5), 12), braD=(16 + 56 * en(t, b, b + .5), 12), antI=20, antD=20); z.cara(); E.brillo(en(t, b, b + .22) * (1 + .8 * golpe(t, b + .1, .3)))
    E.burbujas(t * 1.6, (X - .2, 0, zs + .6), 3., .7, .09 * en(t, b, b + .1), 0); E.ray.f.outputs[0].default_value = .3; E.ray.en(E.cam, (X + 1, 2, zs + 9), 4, (-.15, -.1, -1), t); foco(E.k1, (X - 1.8, -1.6, zs + 2.8), (X, 0, zs + 1.6), me(70, 44, en(t, b, b + .3)), (120, 210, 240), .8); foco(E.k2, (X + 1.4, 1.6, zs + 2.8), (X, 0, zs + 1.7), 160, (90, 200, 220), 1.); bombilla(E.b1, (X - .55, 0, zs + 1.72), 5 * en(t, b, b + .2), CIAN); E.mira(Vector((X - me(1.75, 1.45, su(q)), me(-.35, -.1, q), zs + me(1.45, 1.58, q))) + temblor(t, .05 * golpe(t, b, .3)), (X, 0, zs + 1.64), 23, me(-6, 3, q))


XA = -6.                                                                        # donde te pilla el amanecer: el bucle acaba en x = 2
def p14(E): E.base('sale', SUP, ('s',))
def m14(E, t, d):
    """Sale el sol detras de ti y se te pasa el miedo... hasta que cruje el hielo."""
    s = E.s; q = t / d; k = en(t, d * .55, d * .75); s.en(XA, 0, 0, 0); s.pose(tor=(me(-2, 6, k), 0), cab=(me(-14, 40, k), 0), braI=(me(10, 24, k), 10 + 16 * k), braD=(me(10, 24, k), 10 + 16 * k)); s.cara(susto=.9 * k, boca=.4 * k, parp=.0); paso(E, t); E.botas(t, 1.2); r = max(0, t - d * .45) * 5; E.camino(XA, t, 0, R=2.5, extra=lambda G, c: np.where(G >= 0, np.clip(np.floor(r - 2.2 * E.hi.r), 0, 3), G))
    ambiente(E, 'luna', 'sale', sal(q * 2.2), sol=(168, 9)); foco(E.k1, (XA + 2.8, -2.2, 2.8), (XA, 0, 1.3), me(40, 80, q), (255, 226, 200), 1.3); foco(E.k2, (XA - 2.4, 2., 2.8), (XA, 0, 1.4), 420 * sal(q * 1.6), (255, 190, 110), 1.2); foco(E.k3, (XA - 2.4, -2., 2.8), (XA, 0, 1.4), 300 * sal(q * 1.6), (255, 190, 110), 1.2); r = su((q - .30) / .62); E.mira(Vector((XA + me(2.1, 2.6, q), me(.75, -.45, q), me(1.30, 1.15, r))) + temblor(t, .02 * k), (XA, me(.10, 0, q), me(1.50, .55, r)), me(20, 21, q), me(-5, 3, q)); E.astro(E.solp, 170, me(1, 11, sal(q)))


def p15(E): E.base('hondo', ('mar',), ('s', 'a'), tapa=.22)
def m15(E, t, d):
    """Lo que ves al mirar abajo: tus botas, las grietas, y por el hueco, el."""
    s, a = E.s, E.a; b = d * .40; q = t / d; s.en(XA, 0, 0, 0); s.pose(tor=(0, 0), cab=(0, 0), braI=(30, 34), braD=(30, 34)); s.cara(); [setattr(o, 'hide_render', True) for o in [s.j['cab']] + list(s.j['cab'].children_recursive)]; paso(E, t); E.botas(t, 1.5); k = en(t, b, d); xa = XA + 1.25; c = E.hi.c
    roto = (abs(c[:, 0] - xa) < 1.05) & (abs(c[:, 1]) < 1.3); u = t - b - .10 * E.hi.r; E.camino(XA, t, 0, R=2.6, extra=lambda G, c: np.where(G < 0, -1, np.where(roto & (u > 0), -1, np.where(roto, np.clip(np.floor(1.6 + t / b * 2), 0, 3), np.where(E.hi.r < .5, 2, 1))))); g = np.where(roto & (u > 0) & (u < .8))[0]; E.pedazos(c[g], u[g])
    a.en(xa - .15, 0, me(-4.1, -2.15, k), 180); w = math.sin(t * 5); a.pose(cab=(-74, 0, 5 * w), tor=(-12, 0), braI=(me(120, 172, k) + 5 * w, me(24, 9, k)), braD=(me(120, 165, k) - 5 * w, me(24, 12, k)), antI=16, antD=10, musI=14 * w, musD=-14 * w); a.cara(); E.brillo(.35 + .9 * k); E.burbujas(t, (xa, 0, -2.4), 2.2, .5, .09, -.15); foco(E.k1, (XA - 2.6, -2.2, 3.0), (xa, 0, -.3), 160, (255, 246, 230), 1.); foco(E.k2, (xa + 1.3, -1.0, -.35), (xa, 0, -.9), 26 * k, (170, 240, 250), .6)
    E.mira(Vector((XA + me(.38, .62, q), me(-.05, 0, q), me(2.05, 1.85, q))) + temblor(t, .02 + .03 * golpe(t, b, .3)), (XA + me(1.0, 1.12, q), 0, -.9), me(17, 20, su(q)), me(-6, 3, q))


def p16(E): E.base('dia', LADO + ('telon', 'rayos'), ('s', 'a'), velo=(.10, .75))
def m16(E, t, d):
    """Echas a correr con el debajo. Acaba justo como empieza el video."""
    u = t - d; x = _bucle(E, u); q = su(t / d); c, h = CAM0(x, 0); E.mira(Vector(c) + Vector((.9 * (1 - q), 1.3 * (1 - q), -1.9 * (1 - q))) + temblor(u, .03), Vector(h) + Vector((-.6 * (1 - q), 0, -.9 * (1 - q))), 21, me(6, -4, q))


def suelo(E, x, y):
    """Altura del fondo en ese punto."""
    return SUELO - 1 + int(E.suelo[int(x) + 70, int(y) + 30])


PLANOS = {'p%02d' % (k + 1): (globals()['p%02d' % (k + 1)], globals()['m%02d' % (k + 1)]) for k in range(len(ENTRA))}
