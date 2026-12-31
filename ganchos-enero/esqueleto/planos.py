# Historia del esqueleto que siempre falla. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, os, json, numpy as np
from mathutils import Vector
import pozo
from pozo import HO, R, NF, camino
from mundo import luz
from mc import lin

FPS = 30
FRASES = ["This skeleton has shot at you twenty times. And missed every single one.", "You fell down here three nights ago.", "No ladder. No way up.", "And every night, he's back.", "One by your ear. One over your head.", "One... not even close.",
          "Worst shot you've ever seen.", "Then, on the fourth night, the lava starts to rise.", "You scream. And he shoots even faster.", "He's out of arrows.", "So he pulls out his own rib.", "And he shoots that.",
          "The lava's at your feet. And you look up.", "Every arrow. Every night.", "They're stairs.", "He was never aiming at you.", "So you climb.", "And the last step is his rib.", "But now the sun's coming up. And skeletons burn.",
          "He gave you every arrow he had. So you give him your helmet.", "This skeleton shot at you for four nights.", "And he never missed once."]
PAUSA = [.3, .3, .35, .45, .35, .5, .4, .35, .6, .45, .5, .7, .6, .55, 1.1, .4, 1.5, .8, .5, .7, .35, 0]
BLOQUES = [(0, 1), (2, 3), (4, 6), (7, 8), (9, 11), (12, 14), (15, 17), (18, 19), (20, 21)]       # frases que se graban juntas
FRASE_PLANO = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20]              # frase con la que entra cada plano


def tiempos(voz=None):
    if voz: return voz
    t, l = .12, []
    for f, p in zip(FRASES, PAUSA): d = len(f.split()) / 2.95 + .2; l.append((t, t + d)); t += d + p
    return l


_v = lambda n: os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voz', n)
def cortes(T):
    """[(plano, primer fotograma, ultimo)]"""
    if os.path.exists(_v('gancho.json')): return json.load(open(_v('guion.json')))['planos']      # los planos de siempre conservan su duracion exacta
    ini = [0.] + [T[k][0] - .1 for k in FRASE_PLANO[1:]]; fin = ini[1:] + [T[-1][1] + 1.7]; return [('p%02d' % (k + 1), round(a * FPS), round(b * FPS)) for k, (a, b) in enumerate(zip(ini, fin))]


def su(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def en(t, a, b): return su((t - a) / (b - a)) if b > a else float(t >= a)
def me(a, b, k): return a + (b - a) * k
def mv(a, b, k): return Vector(a).lerp(Vector(b), k)
def sal(x): x = max(0., min(1., x)); return 1 - (1 - x) ** 3
def temblor(t, k, s=0): return Vector((math.sin(t * 41 + s) + math.sin(t * 67 + s * 2), math.sin(t * 53 + 1 + s) + math.sin(t * 29 + s), math.sin(t * 47 + 2 + s) + math.sin(t * 71 + s))) * k * .5
def golpe(t, t0, v=.35): return math.exp(-(t - t0) / v * 2.2) if t >= t0 else 0.

# ---------- ambientes: (cielo, sol, direccion, fuerza, niebla, densidad, inicio, nube, estrellas) ----------
A = dict(
    noche=(((52, 84, 150), (26, 44, 104), (7, 12, 42)), (3.2, (176, 200, 255)), (160, 58), 1.5, (26, 40, 84), .004, 20, (66, 86, 138), 1.6),
    dia=(((186, 214, 255), (118, 168, 250), (66, 116, 220)), (5., (255, 242, 216)), (-140, 70), 1.3, (176, 206, 250), .003, 26, (255, 255, 255), 0),
    lava=(((62, 60, 104), (34, 36, 86), (10, 12, 38)), (2.2, (176, 196, 255)), (160, 58), 1.2, (70, 30, 26), .012, 12, (70, 74, 120), 1.6),
    ocaso=(((255, 214, 178), (186, 176, 214), (96, 132, 210)), (4.6, (255, 206, 150)), (-104, 17), 1.1, (236, 196, 176), .003, 26, (255, 224, 208), .0),
    alba=(((255, 184, 112), (220, 160, 180), (80, 116, 200)), (4.4, (255, 214, 164)), (0, 9), 1.05, (244, 186, 150), .004, 22, (255, 216, 196), .0))


def ambiente(E, a, b=None, k=0.):
    a = A[a]; b = A[b] if b else a; m = lambda x, y: tuple(p + (q - p) * k for p, q in zip(x, y)); c = [m(p, q) for p, q in zip(a[0], b[0])]
    E.ambiente([(0, c[0]), (.26, c[1]), (1, c[2])], (me(a[1][0], b[1][0], k), m(a[1][1], b[1][1])), m(a[2], b[2]), me(a[3], b[3], k), m(a[4], b[4]), me(a[5], b[5], k), me(a[6], b[6], k), m(a[7], b[7]), me(a[8], b[8], k))


def construir():
    E = pozo.Pozo(); E.amb = None; return E


OPC = 'suelo corte lava isla ant estrellas luna solp nubes fuego cl'.split()
def base(E, amb, ver=(), gente=(), flechas=(), casco='n'):
    """Deja solo lo que pide el plano."""
    def v(o, si):
        for q in [o] + list(o.children_recursive): q.hide_render = not si
    for n in OPC: v(getattr(E, n), n in ver)
    for l in E.lasca + [E.terron, E.grieta]: l.c.nada(); l.c.o.location = (0, 0, 0); l.c.o.rotation_euler = (0, 0, 0)
    for p in (E.humo, E.hunde): p.s.nada(); p.s.o.location = (0, 0, 0); p.s.o.scale = (1, 1, 1)
    E.nubes.location = (120, 168, 62)          # sin ninguna nube justo encima de la camara: de cerca parecen un carton
    E.gotas.nada(); E.brasas.nada(); E.halo.nada(); [q.nada() for q in E.crit]; E.estela = .16; E.luna.location = E.solp.location = (0, 0, -2000); E.luna.scale = (1, 1, 1); E.suelta.hide_render = True; E.suelta.color = (0, 0, 0, 1)
    for s, k in ((E.s, 's'), (E.n, 'n')): s.ver(k in gente); s.raiz.rotation_euler = (0, 0, 0); s.cad.rotation_euler = (0, 0, 0); s.pose(); s.cara()
    if 's' in gente: E.s.lleva('arco', casco == 's')
    else: E.s.lleva('', False)
    E.cn.hide_render = not ('n' in gente and casco == 'n'); E.puestas(flechas); E.fuego.parent = None; E.fuego.scale = (1, 1, 1)
    for l in (E.k1, E.k2, E.k3, E.contra2, E.punto, E.lant): l.data.energy = 0; l.data.color = (1, 1, 1)
    E.lant.data.color = lin((255, 164, 84)); ambiente(E, amb); E.cam.data.dof.use_dof = False


def foco(l, pos, hacia, energia, rgb=(255, 255, 255), tam=2.):
    l.location = pos; l.rotation_euler = (Vector(hacia) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); l.data.energy = energia; l.data.color = lin(rgb); l.data.size = tam
def antorcha(E, t, k=1.): E.lant.location = (-2.6, 1.05, -HO + .75); E.lant.data.energy = k * 95 * (1 + .10 * math.sin(t * 17) + .07 * math.sin(t * 31 + 1))
def lunar(E, k=1.): foco(E.k3, (0, 0, 3.), (0, 0, -9), 900 * k, (140, 176, 255), 6.5)       # claridad de la luna que baja por el pozo


def apunta(s, incl, tira=1., cab=None, **k):
    """Tensa el arco con el cuerpo inclinado incl grados hacia abajo; tira = cuanto lleva atras la mano de la cuerda."""
    d = dict(tor=(incl * .45, 0), braI=(90 + incl * -.55, 6, 0), antI=0, braD=(70 - incl * .55 + 14 * tira, 34 * tira, 10), antD=(30 + 62 * tira, 0, 26), cab=(incl * .35 if cab is None else cab, 0), musI=(20, 4), panI=(-14, 0), musD=(-22, 6), panD=(-16, 0), alto=-.9); d.update(k); s.pose(**d)


KID = Vector((-3.42, -1.12, -HO))      # rincon donde se arrima el nino: el escalon 1 queda junto a su oreja y el 2 sobre su cabeza
ESQ = Vector((4.75, -.9, 0))           # el borde desde el que dispara


# ---------- planos ----------
TIROS = ((1, .56), (2, .94), (3, 1.30), (0, 1.62))                              # flecha y segundo en que se clava


def p01(E): base(E, 'noche', ('suelo', 'estrellas', 'luna', 'ant'), ('s', 'n'), ())
def m01(E, t, d):
    """Pegado a la pared: cuatro flechas seguidas se clavan a un dedo de el. Corte: se palpa entero, no tiene ni una."""
    s, n = E.s, E.n; ini = Vector((4.05, -.9, 1.05)); c = max(1.95, d * .56); antorcha(E, t, 1.3); lunar(E, 1.2); E.puestas([k for k, b in TIROS if t >= b]); s.en(ESQ.x, ESQ.y, 0, 180); s.lleva('tenso' if t < .06 else 'arco'); apunta(s, 54 - 8 * golpe(t, .06, .25), 1. if t < .06 else .2); s.cara(enfado=.7)
    foco(E.k1, (-1.0, 1.2, -HO + 2.6), KID + Vector((0, 0, .9)), 130, (255, 206, 160), 1.2); foco(E.k2, (-.6, -3.4, -HO + 2.6), KID + Vector((0, 0, .8)), 60, (190, 210, 255), 1.6)
    if t < .48:                                                                # la suelta y la camara baja con ella
        p1, _ = camino(1); dr = (p1 - ini).normalized(); w = max(0, (t - .06) / .42); E.tiro(1, t, .56, ini, .50, 0); n.en(*KID, 0); n.pose(braI=(26, 30), braD=(26, 30), cab=(-10, 0)); n.cara(susto=1, boca=.4)
        q = me(1.75, 1.65, t / .06) if t < .06 else (p1 - ini).length * .84 * w + 1.15 * (1 - w) ** 1.5 + .5; a = ini + dr * q + Vector((-.16, .10, -.12)) * (1 - .5 * w); E.mira(a + temblor(t, .06), ini + Vector((.50, 0, .22)), me(21, 13, su(w * 1.6)), -8 + 20 * w); foco(E.contra2, a + Vector((0, .5, .3)), ini, 34, (200, 215, 255), .6); foco(E.k1, (1.2, 2.2, .6), (4.7, -.9, 1.4), 300, (190, 210, 255), 1.4); E.luna.scale = (1.5,) * 3; E.astro(E.luna, 26, 70); return
    if t < c:
        k = max([q for q in range(4) if t >= TIROS[q][1] - .22] or [0]); b = TIROS[k][1]; E.tiro(TIROS[k][0], t, b, ini, .22, k % 2); g = golpe(t, b, .30); lado = (1, -1, 1, -1)[k]
        n.en(KID.x + .05 * g, KID.y + .07 * lado * g, KID.z, 0); n.pose(braI=(150 * g + 26, 30), braD=(150 * g + 26, 30), cab=(-4 - 8 * g, 26 * lado * en(t, b - .02, b + .10) * (1 - .4 * en(t, b + .2, b + .4)), 10 * lado * g), alto=-1.8 * g - .6, tor=(2, 6 * lado * g), musI=16 * g, musD=-10 * g); n.cara(susto=1, boca=.35 + .65 * g, pena=.5, mira=(.8 * lado, .2))
        q = t / c; z = temblor(t, .10 * g); E.mira(Vector((me(-1.00, -1.16, q), me(-1.24, -.98, q), -HO + me(1.02, 1.16, q))) + z, KID + Vector((-.2, .06, .98)) + z, me(18, 20, q), me(-5, 4, q)); return
    t -= c; d -= c; q = t / d; m = 1 - en(t, d * .55, d * .75); w = math.sin(t * 17); n.en(*KID, 8 * w * m); n.pose(braI=(me(16, 66 + 20 * w, m), me(26, -26, m)), antI=70 * m, braD=(me(16, 66 - 20 * w, m), me(26, -26, m)), antD=70 * m, cab=(me(-34, 24, m), 0), tor=(6 * m, 0)); n.cara(susto=.5 * m + .2, boca=.4 * (1 - m), parp=0, mira=(0, 1 - 2 * m))
    E.mira(Vector((me(.55, .15, su(q)), me(-.35, -.55, q), -HO + me(1.0, 1.15, q))), KID + Vector((-.3, .30, me(1.12, 1.22, q))), me(17, 18, q), me(3, -2, q))


def p02(E): base(E, 'dia', ('suelo',), ('n',))
def m02(E, t, d):
    """La caida: desde el fondo, el nino baja contra el cielo de dia."""
    t0 = .18; q = max(0, t - t0); dur = d - t0 - .32; v = min(t, d - .34); k = min(1., q / dur) ** 1.7; z = -3.4 - (HO - 6.1) * k; n = E.n; n.en(me(.1, 1.1, k), me(.1, .1, k), z, 40 + 120 * v); n.raiz.rotation_euler = (.5 * math.sin(v * 2.2), math.radians(70) + .5 * v, math.radians(30) + 1.6 * v); w = math.sin(t * 24)
    n.pose(braI=(150 + 25 * w, 45), braD=(150 - 25 * w, 45), musI=(35 * w, 14), musD=(-35 * w, 14), cab=(-20, 0)); n.cara(susto=1, boca=1); E.terron.c.o.location = (0, 0, -2.6); E.terron.en(t * .9 + .1)
    foco(E.k3, (0, 0, 2), (0, 0, -9), 2600, (255, 246, 226), 7); foco(E.k1, (1.5, -2, -HO + 1), (0, 0, -HO + 6), 240, (190, 214, 255), 2.5); g = golpe(t, d - .30, .3); E.mira(Vector((.5, -.6, -HO + .7)) + temblor(t, .2 * g), (-.05, .1, 0), 15, 14 * t)


def p03(E): base(E, 'noche', ('suelo', 'estrellas', 'luna', 'ant'), ('n',), (0,)); 
def m03(E, t, d):
    """Salta y salta: la pared no se acaba nunca."""
    antorcha(E, t); lunar(E, .9); n = E.n; per = .72; u = (t % per) / per; h = max(0, 4 * u * (1 - u)) * .62 if u < 1 else 0; n.en(-3.3, .15 + .1 * math.sin(t * 3), -HO + h, 180); est = min(1, h / .3); n.pose(braI=(me(30, 176, est), 8), braD=(me(30, 172, est), 8), musI=16 * est, musD=-10 * est, cab=(-32, 0), alto=-1.6 * (1 - est)); n.cara(susto=.6, pena=.5)
    foco(E.k1, (.6, 2.6, -HO + 2.4), (-3.4, .2, -HO + 1), 120, (255, 206, 160), 1.5); k = en(t, 0, d); E.mira((me(-1.05, -.55, k), me(1.35, .95, k), -HO + me(.35, .22, k)), (-3.4, .05, -HO + me(1.5, 3.0, k)), 11.5, me(4, -3, k)); E.astro(E.luna, 150, 64)


def p04(E): base(E, 'noche', ('suelo', 'estrellas', 'luna', 'nubes'), ('s',), range(4))
def m04(E, t, d):
    """Llega andando desde el prado con la luna detras y se asoma."""
    s = E.s; fin = d * .66; x = me(8.6, 4.78, min(1, t / fin) ** .9); f = t * 10.5; an = 1 - en(t, fin - .12, fin); w = math.sin(f) * an; lv = en(t, fin, fin + .22); s.en(x, -.9, 0, 180); s.lleva('tenso' if t > fin + .24 else 'arco')
    if lv < .05: s.pose(musI=34 * w, musD=-34 * w, panI=-max(0, -math.cos(f)) * 38 * an, panD=-max(0, math.cos(f)) * 38 * an, braI=(40, 6), braD=(-26 * w, 6), antI=20, antD=20, tor=(9, 2 * w), cab=(10, 0, 2 * w))
    else: apunta(s, 34 * lv, lv)
    s.cara(enfado=.7); foco(E.k1, (1.6, -3.6, 1.0), (4.8, -.9, 1.2), 150, (150, 186, 255), 1.5); foco(E.k2, (x + 2.6, .8, 3.4), (x, -.9, 1.5), 420, (170, 200, 255), 1.4); k = t / d; E.mira((me(2.05, 2.25, k), -.70, me(.42, .30, k)), (6., -.92, me(1.45, 1.75, k)), me(19, 21, k), me(-3, 2, k)); E.luna.scale = (1.7,) * 3; E.astro(E.luna, -13, 25)


def _cara_nino(E, t, tiros):
    """Primer plano del nino contra la pared mientras caen flechas: [(escalon, segundo)]."""
    antorcha(E, t); lunar(E, .8); n = E.n; g = max([golpe(t, b, .4) for _, b in tiros] + [0]); m = 0.
    for k, b in tiros: m = me(m, -1 if camino(k)[0].y < KID.y else 1, en(t, b + .03, b + .18))
    for j, (k, b) in enumerate(tiros): E.tiro(k, t, b, (4.05, -.9, 1.05), .22, j)
    return n, g, m


def p05(E): base(E, 'noche', ('suelo', 'estrellas', 'luna', 'ant'), ('n',), (0,))
def m05(E, t, d):
    """De perfil: una junto a la oreja, otra por encima del casco."""
    a, b = d * .20, d * .66; n, g, m = _cara_nino(E, t, [(1, a), (2, b)]); n.en(*KID, 22); n.pose(braI=(40 + 90 * g, 14), braD=(40 + 90 * g, 14), cab=(4 - 22 * en(t, b + .05, b + .2), (12 if m < 0 else 30) * m - 8), alto=-1.2 - 2.6 * en(t, b - .02, b + .08), tor=(4, 0)); n.cara(susto=.8 + .2 * g, boca=.3 + .6 * g, pena=.5, mira=(m, .6 * en(t, b, b + .2)))
    foco(E.k2, (-.9, .2, -HO + 2.4), KID + Vector((0, 0, .8)), 90, (255, 206, 160), 1.5); s = temblor(t, .10 * g); k = t / d; E.mira(Vector((-1.75 - .15 * k, .95 - .15 * k, -HO + 1.05)) + s, Vector((-3.40, -1.10, -HO + 1.10 + .10 * en(t, b, b + .3))) + s, 21, me(4, -3, k))


def p06(E): base(E, 'noche', ('suelo', 'estrellas', 'luna', 'ant'), ('n',), range(3))
def m06(E, t, d):
    """La tercera se va altisima: el nino la mira y luego nos mira."""
    b = d * .42; E.tiro(11, t, b, (4.2, -1.2, 1.05), .3, 0); antorcha(E, t); lunar(E, 1.1); g = golpe(t, b, .35); n = E.n; n.en(-.55, .55, -HO, -22); v = en(t, b, b + .2); w = en(t, d - .62, d - .42); mi = v * (1 - w); n.pose(braI=(8, 6), braD=(8, 6), cab=(me(-14, -30, mi) * (1 - w) + 2 * w, 82 * mi - 60 * w), tor=(-6 * mi, 0)); n.cara(susto=.4 * (1 - w), parp=.45 * w, boca=.25 * (1 - w))
    foco(E.k1, (1.6, -1.8, -HO + 2.6), (-.5, .5, -HO + 1), 150, (255, 206, 160), 1.5); foco(E.k2, (-1.5, -.5, -5), camino(11)[0], 200, (170, 200, 255), 1.5); s = temblor(t, .05 * g); E.mira(Vector((-.15, -1.75, -HO + .35)) + s, Vector((-.30, 3., -HO + 1.85)) + s, 12.5, 0)


def p07(E): base(E, 'noche', ('suelo', 'estrellas', 'luna', 'nubes'), ('s',), (0, 1, 2, 3, 11))
def m07(E, t, d):
    """El peor tirador del mundo se rasca la cabeza."""
    s = E.s; s.en(4.72, -.9, 0, 180); r = en(t, .1, .35); w = math.sin(t * 22) * en(t, .3, .45) * (1 - en(t, d - .35, d - .2)); s.pose(braI=(28, 8), antI=(26, 0), braD=(me(20, 150, r), 26), antD=(me(20, 112 + 12 * w, r), 0, 30), cab=(22 - 6 * en(t, .3, .6), -10 + 16 * en(t, .7, 1.1), 12 * r), tor=(10, 0), musI=(8, 3), musD=(-8, 3)); s.cara(pena=.9, susto=.25, parp=float(abs(t - d * .72) < .07))
    foco(E.k1, (1.6, 1.8, 2.8), (4.7, -.9, 1.5), 330, (176, 204, 255), 1.4); foco(E.k2, (7.6, -3.4, 3.4), (4.7, -.9, 1.5), 520, (150, 190, 255), 1.6); k = t / d; E.mira((me(2.35, 2.15, k), me(.15, 0, k), .75), (4.75, -.95, 1.50), 19, -3); E.astro(E.luna, -30, 26)



def p08(E): base(E, 'noche', ('suelo', 'lava', 'isla', 'estrellas', 'luna'), ('n',), range(6))
def m08(E, t, d):
    """El suelo se raja y sube la lava."""
    a = d * .36; k = en(t, a, a + .5); ambiente(E, 'noche', 'lava', k); z = me(-.6, .34, en(t, a, d)); E.lava_en(z, t, k, k); g = golpe(t, a, .7); E.grieta.c.o.location = (0, 0, -HO); E.grieta.en(t - a); E.hunde.s.o.location = (0, 0, -HO + .1); E.hunde.en(E.cam, t - a)
    antorcha(E, t, 1 - k); lunar(E, .8); n = E.n; su_ = en(t, a, a + .15); f = max(0, t - a - .15) * 15; av = en(t, a + .15, a + .95); alza = max(0, z + .10); E.isla.location = (-3.7, -.9, -HO + alza - 1.01); n.en(me(-.8, -3.2, av), me(-.6, -.4, av), -HO + alza + .28 * golpe(t, a, .5), me(38, 190, en(t, a + .1, a + .35)) - 150 * en(t, a + .85, a + 1.1)); w = math.sin(f) * (1 if av < 1 else 0)
    n.pose(musI=38 * w, musD=-38 * w, braI=(me(10, 130, su_) - 30 * w, 14), braD=(me(10, 130, su_) + 30 * w, 14), cab=(me(16 + 12 * en(t, .3, .6), -8, su_), 0)); n.cara(susto=max(su_, .5 * en(t, .3, .6)), boca=su_, pena=.4, mira=(0, -.8 * (1 - su_)))
    E.punto.data.energy = 260 * k + (1 - k) * 60 * en(t, .25, a) * (1 + .5 * math.sin(t * 23) * math.sin(t * 9)); E.punto.data.color = lin((255, 120, 30)); E.punto.location = (.5, .5, -HO + 1.2); foco(E.k2, (-.2, -2.6, -HO + 3.2), (-1.6, -.8, -HO + .8), 330, (255, 206, 160), 1.5); foco(E.k1, (1.4, -.4, -HO + 1.6), (-.8, -.6, -HO + .9), 130 * (1 - k), (255, 214, 176), 1.2); s = temblor(t, .05 * en(t, .3, a) * (t < a) + .22 * g + .02 * k); q = t / d; E.mira(Vector((me(1.9, 1.5, q), me(1.9, 1.5, q), -HO + me(2.5, 3.1, q))) + s, Vector((-2.1, -.8, -HO + .75)) + s, 17, me(-3, 5, q))


def p09(E): base(E, 'lava', ('corte', 'lava', 'isla', 'estrellas', 'luna', 'nubes'), ('s', 'n'), range(6))
def m09(E, t, d):
    """El nino chilla con la lava en los pies; corte al pozo entero: las flechas llueven."""
    n, s = E.n, E.s; co = d * .33; w = math.sin(t * 26); z = me(.35, .95, t / d); E.lava_en(z, t, 1., 1.); E.isla.location = (-3.7, -.9, -HO + z - .90); m = 11; c = (d - co - .25) / (m - 3); T0 = [d * .10, d * .19, d * .28] + [co + .20 + c * i for i in range(m - 3)]
    for i in range(m): E.tiro(6 + i, t, T0[i], (4.05, -.6, 1.1), .20, i % 3)
    for o in E.fl: o.color = (.10, 0, 0, 1)
    E.punto.data.energy = 420; E.punto.data.color = lin((255, 120, 30)); g = max([golpe(t, q, .25) for q in T0[:3]] + [0]) if t < co else 0
    n.pose(braI=(155 + 20 * w, 24), braD=(155 - 20 * w, 24), musI=14 * w, musD=-14 * w, cab=(-14 + 4 * w, 5 * w)); n.cara(susto=1, boca=1, pena=.7)
    if t < co:
        n.en(-3.2, -.4, -HO + z + .10 + .22 * abs(math.sin(t * 13)), 8); s.ver(False); s.lleva(''); E.punto.location = (-1.4, 1.2, -HO + z + .8); E.punto.data.energy = 130; foco(E.k2, (-.6, -2.2, -HO + z + 1.9), (-3.2, -.4, -HO + z + .8), 90, (255, 206, 160), 1.2); q = t / co; r = temblor(t, .05 + .08 * g); E.mira(Vector((me(-1.35, -1.75, q), me(-.75, -.60, q), -HO + z + .62)) + r, Vector((-3.2, -.36, -HO + z + 1.0)) + r, 17, me(-6, 5, q)); return
    s.ver(True); s.en(4.75, -.6, 0, 180); fase = ((t - co) % c) / c; s.lleva('tenso' if fase < .55 else 'arco'); apunta(s, 50 + 4 * math.sin(t * 9), 1 if fase < .55 else .3); s.cara(enfado=.9); n.en(-3.2, -.4, -HO + z + .10 + .25 * abs(math.sin(t * 11)), 0); E.estela = .34
    E.punto.location = (0, -1.5, -HO + z + 1.6); foco(E.contra2, (-1.6, -4.2, -HO + z + 2.6), (-3.2, -.4, -HO + z + .7), 130, (255, 214, 170), 1.); foco(E.k1, (2, -14, 2), (0, 0, -7), 2300, (150, 180, 255), 6); foco(E.k2, (1, -8, 5), (4.6, -.6, 1.2), 420, (170, 200, 255), 2.); q = (t - co) / (d - co); E.mira(Vector((me(.9, .3, q), me(-17.2, -14.0, q), me(-4.6, -5.4, q))) + temblor(t, .06), Vector((.62, 0, -5.45)), 19.5, me(3, -2, q)); E.astro(E.luna, 78, 14)


def p10(E): base(E, 'lava', ('suelo', 'estrellas', 'luna', 'nubes'), ('s',), range(NF - 1))
def m10(E, t, d):
    """Echa mano atras y no queda ninguna."""
    s = E.s; s.en(4.72, -.9, 0, 180); a = en(t, .02, .22); b = en(t, d * .5, d * .72); w = math.sin(t * 34) * a * (1 - b); s.pose(braI=(34, 8), antI=(30, 0), braD=(me(20, 168, a) * (1 - b) + 62 * b, 16 + 6 * w), antD=(me(20, 128, a) * (1 - b) + 46 * b + 8 * w, 0, me(0, -20, b)), cab=(me(6, 40, b), -26 * a * (1 - b) + 6 * b), tor=(8 + 6 * b, 0), musI=(8, 3), musD=(-8, 3)); s.cara(susto=.4 + .6 * b, pena=b)
    _fondo_lava(E, t); k = t / d; E.mira((me(2.35, 2.15, k), me(.35, .15, k), .85), (4.72, -.94, 1.42), 18, 3); E.astro(E.luna, -32, 26)
def _fondo_lava(E, t, x=4.7):
    """Luz naranja que sale del pozo y contra azul de la luna."""
    foco(E.k1, (x - 2.2, -.9, -1.6), (x, -.9, 1.5), 190 * (1 + .12 * math.sin(t * 9)), (255, 128, 44), 2.4); foco(E.k2, (x - 1.6, 2.4, 3.8), (x, -.9, 1.5), 420, (150, 190, 255), 1.6)


def p11(E): base(E, 'lava', ('suelo', 'estrellas', 'luna', 'nubes'), ('s',), range(NF - 1))
def m11(E, t, d):
    """Se arranca una costilla."""
    s = E.s; s.en(4.72, -.9, 0, 180); r = d * .60; a = en(t, 0, .3); ti = en(t, .3, r) ; b = sal((t - r) / .22) if t > r else 0; w = math.sin(t * 60) * .5 * ti * (b == 0); s.pose(braI=(20, 12), antI=(24, 0), braD=(me(40, 34, a) + 52 * b, me(6, -8, a) + 34 * b), antD=(me(50, 104, a) - 40 * b, 0, me(0, 62, a) * (1 - b)), cab=(me(34, 26, ti) - 34 * b + 2 * w, 8 * w), tor=(10 + 10 * ti - 22 * b, 3 * w), musI=(8, 3), musD=(-8, 3)); s.cara(enfado=.9 * ti * (b == 0), pena=.7 * b, parp=.75 * ti * (b == 0), susto=.4 * b); s.costilla.hide_render = b == 0; s.costilla.scale = (.78,) * 3; s.costilla.rotation_euler = (0, 0, 0)
    _fondo_lava(E, t); g = golpe(t, r, .35); q = temblor(t, .015 * ti * (b == 0) + .09 * g); k = t / d; E.mira(Vector((me(2.95, 2.6, k), -.15, 1.05)) + q, Vector((4.72, -.90, 1.40)) + q, 17.5, me(-4, 2, k)); E.astro(E.luna, -30, 24)


def p12(E): base(E, 'lava', ('suelo', 'lava', 'estrellas', 'luna'), ('s',), range(NF - 1))
def m12(E, t, d):
    """La costilla vuela girando y se clava arriba del todo."""
    s = E.s; a = .40; b = a + .42; p, nn = camino(NF - 1); s.en(-4.75, -2.4, 0, -8); s.lleva('arco', hueso=t < a); r = golpe(t, a, .3); apunta(s, 14 - 12 * r, 1 if t < a else .2, cab=6); s.cara(enfado=.8, pena=.4 * en(t, b, b + .2)); E.tiro(NF - 1, t, b, (-4.05, -2.5, 1.35), b - a, 0); E.lava_en(1.6, t, 1., 1.)
    foco(E.k1, (0, 0, -5), (3.5, -2.5, 0), 700, (255, 128, 44), 4.); foco(E.k2, (-1.2, .8, 3.2), (-4.6, -2.4, 1.3) if t < (a + b) / 2 else p, 260, (170, 200, 255), 1.4); g = golpe(t, b, .4); q = temblor(t, .06 * g); u = en(t, a + .04, b + .04); an = me(math.radians(208), math.radians(326), u); o = Vector((me(-1.7, .9, u), me(-.9, -1.5, u), me(1.15, .55, u))); o = o.lerp(p, .30 * en(t, b, d + .5)); E.mira(o + q, Vector((me(-1.7, .9, u) + 4 * math.cos(an), me(-.9, -1.5, u) + 4 * math.sin(an), me(1.35, -.42, u))) + q, me(18, 27, u), 5 * math.sin(math.pi * u)); E.astro(E.luna, 205, 22)


def p13(E): base(E, 'lava', ('suelo', 'lava', 'isla', 'estrellas', 'luna'), ('n',), range(NF)); E.isla.location = (-3.9, -1.6, -HO + 1.0)
def m13(E, t, d):
    """Lo ultimo de suelo seco; levanta la cabeza."""
    z = me(1.62, 1.86, t / d); E.lava_en(z, t, 1., 1.); n = E.n; a = d * .60; k = en(t, a, a + .5); n.en(-3.4, -1.1, -HO + 2., 14); w = math.sin(t * 20) * (1 - k); n.pose(braI=(me(60, 14, k), 40 + 8 * w), braD=(me(60, 14, k), 40 - 8 * w), cab=(me(38, -52, k), 0), musI=6, musD=-6, alto=-.6 + .5 * k); n.cara(susto=me(.8, 1., k), boca=me(.7, .5, k), pena=1 - k, mira=(0, me(-1, 1, k)))
    E.punto.data.energy = 190; E.punto.data.color = lin((255, 124, 34)); E.punto.location = (-1.6, .6, -HO + z + .5); foco(E.k2, (-1.4, -3.2, -HO + 4.5), (-3.4, -1.1, -HO + 2.8), 60, (180, 206, 255), 1.5); lunar(E, 1.); q = t / d; E.mira(Vector((me(-1.35, -1.6, q), me(-.1, -.4, q), -HO + me(3.2, 2.45, en(t, a - .2, d)))) + temblor(t, .02), (-3.4, -1.1, -HO + me(2.55, 2.95, k)), 14.5, me(5, -3, q))


def p14(E): base(E, 'lava', ('corte', 'lava', 'isla', 'estrellas', 'luna', 'nubes'), ('n', 's'), range(NF)); E.isla.location = (-3.9, -1.6, -HO + 1.0)
def m14(E, t, d):
    """La revelacion: las flechas se encienden una a una, vuelta a vuelta, del nino hasta arriba."""
    z = 1.9; E.lava_en(z, t, 1., 1.); s = E.s; s.en(4.9, -3.3, 0, 180); s.lleva('arco'); s.pose(cab=(38, 0), tor=(14, 0), braI=(20, 8), braD=(10, 8)); s.cara(pena=.5)
    a, b = .40, d - 1.45; paso = (b - a) / (NF - 1); q = t - a - paso * np.arange(NF); w = np.where(q < 0, 0, .62 + .10 * np.sin(t * 5 - np.arange(NF) * .5) + 1.3 * np.exp(-np.maximum(q, 0) * 7)); luz_ = max(0, min(NF - 1, (t - a) / paso)); pl = camino(int(luz_))[0]
    n = E.n; n.en(-3.35, -1.1, -HO + 2., me(20, -10, en(t, a, b))); n.pose(cab=(me(-20, -50, en(t, a, b)), 0), braI=(10, 12), braD=(10, 12)); n.cara(susto=1, boca=.5); foco(E.contra2, (-1.7, -4.6, -HO + 4.6), (-3.35, -1.1, -HO + 2.7), 150, (255, 214, 170), 1.)
    u = en(t, .15, b + .15); foco(E.k1, (2, -13, 0), (0, 0, -7), 900, (140, 170, 255), 6); E.punto.data.energy = 420; E.punto.data.color = lin((255, 118, 30)); E.punto.location = (0, -1.5, -HO + z + 1.3); foco(E.k2, (1, -8, 5), (4.8, -3.3, 1.2), 420, (170, 200, 255), 2.); lunar(E, .7)
    E.mira(mv((-1.3, -4.9, -HO + 3.0), (.30, -17.2, -4.7), u), mv((-3.7, -1.1, -HO + 2.95), (.62, 0, -5.4), en(t, .05, b - .3)), me(15, 20., u), 0); E.enciende(w); E.astro(E.luna, 97, 21)


def p15(E): base(E, 'lava', ('suelo', 'estrellas', 'luna', 'nubes'), ('s',), range(NF)); E.nubes.location = (168, 96, 62)
def m15(E, t, d):
    """Baja el arco y tiende la mano."""
    s = E.s; s.en(4.6, -2.2, 0, 180); a = en(t, .15, .6); s.lleva('arco'); s.pose(braI=(16, 8), antI=(16, 0), braD=(me(20, 80, a), 2), antD=(me(20, 6, a), 0), tor=(me(10, 30, a), 0), cab=(me(20, 8, a), 0, 8 * en(t, .7, 1.1)), musI=(24 * a, 3), panI=(-40 * a, 0), musD=(-14 * a, 3), panD=(-26 * a, 0), alto=-1.6 * a); s.cara(pena=.8, susto=.2, parp=float(abs(t - d * .62) < .07))
    foco(E.k1, (2.4, -2.2, -1.6), (4.6, -2.2, 1.5), 190 * (1 + .12 * math.sin(t * 9)), (255, 128, 44), 2.4); foco(E.k2, (2.8, 1.2, 3.8), (4.6, -2.2, 1.5), 420, (150, 190, 255), 1.6); k = t / d; E.mira((me(2.35, 2.55, k), me(.35, .15, k), me(.55, .7, k)), (4.25, -2.1, 1.12), 17, 0); E.astro(E.luna, -66, 30)


def _sube(E, t, ini, vel, z):
    """El nino salta de flecha en flecha. Devuelve por donde va."""
    q = ini + t * vel; k = int(q); u = q - k; k = min(k, NF - 2); a, na = camino(k); b, nb = camino(k + 1); a = a + na * .42; b = b + nb * .42; f = su(u / .62); p = a.lerp(b, f); h = .42 * math.sin(math.pi * min(1, u / .62)); n = E.n; di = b - a; n.en(p.x, p.y, p.z + h + .08, math.degrees(math.atan2(di.y, di.x)))
    e = math.sin(math.pi * min(1, u / .62)); sg = 1 if k % 2 else -1; n.pose(musI=(46 * e * sg, 4), musD=(-46 * e * sg, 4), braI=(60 + 80 * e, 34), braD=(60 + 80 * e, 34), cab=(-22, 0), tor=(10 * e, 0)); n.cara(susto=.6, boca=.4, enfado=.4)
    for j, o in enumerate(E.fl): dentro = camino(j)[0].z < -HO + z - .1; o.hide_render = dentro; o.color = (.30 if j > q else .08, 0, 0, 1); r = q - j; E.clava(j, .8 * math.sin(r * 30) * math.exp(-r * 3) if 0 < r < 2 else 0)
    return p


def p16(E): base(E, 'lava', ('corte', 'lava', 'estrellas', 'luna', 'nubes'), ('n',), range(NF))
def m16(E, t, d):
    """Sube con la lava detras."""
    z = me(1.75, 8.6, (t / d) ** 1.05); p = _sube(E, t, 3., 18 / d, z); E.lava_en(z, t, 1., 1.)
    E.punto.data.energy = 420; E.punto.data.color = lin((255, 122, 32)); E.punto.location = (0, -1, -HO + z + 1.2); foco(E.k1, (p.x * .3, -8, p.z + 3), p, 330, (190, 210, 255), 2); foco(E.k2, (p.x * .3, -1.5, p.z + 5), p, 160, (170, 200, 255), 2); lunar(E, 1.)
    E.mira(Vector((p.x * .25, min(p.y - 3.8, -1.2), p.z + .85)) + temblor(t, .035), Vector((p.x * .8, p.y, p.z + .45)), 18, 4 * math.sin(t * 1.3))


def p17(E): base(E, 'lava', ('suelo', 'lava', 'estrellas', 'luna'), ('n', 's'), range(NF))
def m17(E, t, d):
    """El ultimo escalon es la costilla; se parte y el esqueleto le agarra la mano."""
    p, nn = camino(NF - 1); q, nq = camino(NF - 2); salto = d * .34; rompe = d * .66; z = 10.9 + .5 * t / d; E.lava_en(z, t, 1., 1.); n = E.n; s = E.s; a = q + nq * .42; b = p + nn * .45; u = su((t - salto + .3) / .3); h = .45 * math.sin(math.pi * max(0, min(1, (t - salto + .3) / .3))); pos = a.lerp(b, u) + Vector((0, 0, h + .08))
    cae = en(t, rompe, rompe + .16); n.en(*pos, me(-90, -8, u)); w = math.sin(t * 20); n.pose(braI=(me(70, 172, en(t, rompe - .12, rompe + .08)), me(30, 2, cae)), braD=(70 + 30 * w * cae, 30), musI=(10 + 24 * w * cae, 6), musD=(-10 - 24 * w * cae, 6), cab=(-34, 0)); n.cara(susto=1, boca=.7)
    ag = en(t, rompe - .22, rompe + .02); s.en(R + .75, p.y - .05, 0, 180); s.lleva(''); s.pose(braD=(me(40, 104, ag), 0), antD=(me(30, 0, ag), 0), braI=(20, 20), antI=(20, 0), tor=(me(24, 62, ag), 0), cab=(me(10, -34, ag), 0), musI=(66, 4), panI=(-84, 0), musD=(20, 4), panD=(-100, 0), alto=-6.2); s.cara(susto=.6, pena=.5)
    bpy.context.view_layer.update(); n.raiz.location += (s.manoD.matrix_world.translation - n.manoI.matrix_world.translation) * cae          # queda colgado de su mano
    if t > rompe: qq = t - rompe; E.hue.location = p + Vector((-.3 - .5 * qq, 0, -.1 - 5 * qq * qq)); E.hue.rotation_euler = (qq * 3, .6 + qq * 5, 0)
    else: E.clava(NF - 1, .7 * math.sin((t - salto) * 34) * math.exp(-(t - salto) * 5) if t > salto else 0)
    for k, o in enumerate(E.fl): o.hide_render = camino(k)[0].z < -HO + z
    E.lasca[0].c.o.location = p; E.lasca[0].c.o.rotation_euler = (0, 0, math.pi); E.lasca[0].en(t - rompe)
    foco(E.k1, (.8, -2.8, -HO + z + .3), (4, p.y, 0), 260, (255, 128, 44), 3.); foco(E.k2, (1.2, p.y + 3, 3.6), (4.4, p.y, .2), 420, (170, 200, 255), 1.6); g = golpe(t, rompe, .4); r = temblor(t, .10 * g); k = t / d; E.mira(Vector((me(1.7, 2.0, k), p.y + me(1.9, 1.5, k), me(.35, .75, k))) + r, Vector((4.0, p.y + .1, me(-.15, .22, k))) + r, 15, me(5, -4, k)); E.astro(E.luna, -18, 30)


SEN = Vector((5.6, -.55, 0)); SEE = Vector((5.6, .62, 0))       # donde se sientan
def p18(E): base(E, 'noche', ('suelo', 'solp', 'nubes', 'fuego'), ('n', 's'), range(NF))
def m18(E, t, d):
    """Sale el sol y el esqueleto empieza a arder."""
    k = en(t, 0, d * .5); a = d * .56; ambiente(E, 'noche', 'alba', k); f = en(t, a, a + .3); s, n = E.s, E.n; s.en(*SEE, 0); n.en(*SEN, 0); w = math.sin(t * 28) * f; s.lleva('')
    s.pose(braI=(me(20, 60, f) + 14 * w, 20), antI=(me(20, 70, f), 0, 20), braD=(me(20, 50, f) - 14 * w, 20), antD=(me(20, 80, f), 0, 20), tor=(me(4, 16, f), 6 * w), cab=(me(-4, 24, f) + 3 * w, 8 * w), musI=(6, 4), musD=(-6, 4)); s.cara(susto=.3 + .7 * f, pena=f)
    n.pose(braI=(14 + 50 * f, 10), braD=(14 + 20 * f, 10), cab=(-6, 44 * en(t, a + .1, a + .35))); n.cara(susto=.2 + .8 * f, boca=.7 * f, mira=(f, .4))
    E.fuego.location = s.raiz.location; E.fuego.scale = (max(.01, f), max(.01, f), max(.01, f) * 1.35); E.llama.en(t); E.humo.s.o.location = s.raiz.location; E.punto.location = s.raiz.location + Vector((.5, -.3, 1.3)); E.punto.data.energy = 130 * f * (1 + .2 * w); E.punto.data.color = lin((255, 140, 40))
    foco(E.k1, (9.6, -2.6, 2.4), (5.6, 0, 1.2), 160 + 240 * k, (255, 206, 160), 2.4); q = t / d; E.mira((me(9.3, 8.8, q), me(-.95, -.60, q), me(1.05, 1.2, q)), (5.5, me(.06, .24, q), me(1.12, 1.22, q)), 20, 0); E.solp.hide_render = False; E.astro(E.solp, 178, 30)


def p19(E): base(E, 'alba', ('suelo', 'nubes', 'fuego', 'cl'), ('n', 's'), range(NF))
def m19(E, t, d):
    """Se quita el casco y se lo pone: el fuego se apaga."""
    s, n = E.s, E.n; a = d * .50; b = d * .74; sg = SEN + Vector((.05, .28, 0)); n.en(sg.x, sg.y, .55 * math.sin(math.pi * max(0, min(1, (t - b + .34) / .5))), 78); s.en(*SEE, me(-6, -40, en(t, .3, .8))); s.lleva('')
    f = 1 - en(t, b, b + .22); w = math.sin(t * 28) * f; s.pose(braI=(30 + 14 * w, 16), antI=(50 * f + 10, 0, 20), braD=(30 - 14 * w, 16), antD=(50 * f + 10, 0, 20), tor=(me(4, 26, en(t, .3, b)) * me(1, .4, en(t, b + .2, d)), 0), cab=(me(14, 26, en(t, .3, b)), 6 * w), musI=(me(6, 40, en(t, .3, .9)), 4), panI=(me(0, -60, en(t, .3, .9)), 0), musD=(-10, 4), panD=(me(0, -50, en(t, .3, .9)), 0), alto=-4. * en(t, .3, .9)); s.cara(susto=.5 * f + .25, pena=.9 * f, parp=.8 * en(t, b + .05, b + .15) * (1 - en(t, b + .5, b + .62)))
    qu = en(t, a - .28, a); po = en(t, b - .30, b); al = me(150, 120, qu); n.pose(braI=(me(20, 182, en(t, a - .6, a - .3)) - 18 * po, 10), braD=(me(20, 182, en(t, a - .6, a - .3)) - 18 * po, 10), cab=(-16, 0)); n.cara(susto=.3, enfado=.35 * (1 - po), boca=.0); bpy.context.view_layer.update()
    ca = n.j['cab'].matrix_world @ Vector((0, 0, .38)); cb = s.j['cab'].matrix_world @ Vector((0, 0, .25)); arr = (n.manoI.matrix_world.translation + n.manoD.matrix_world.translation) / 2 + Vector((-.02, -.06, .16)); c = ca.lerp(arr, qu).lerp(cb + Vector((0, 0, .5 * (1 - po))), po); q = t - b; puesto = q >= 0; E.cn.hide_render = t > a - .30; E.clm.hide_render = t <= a - .30 or puesto; s.casco.hide_render = not puesto; E.cl.location = c; e = me(.62 * 1.25, 1., po); E.cl.scale = (e, e, e); E.cl.rotation_euler = (0, 0, me(math.radians(78), math.radians(-40), po))
    E.fuego.location = s.raiz.location; E.fuego.scale = (max(.01, f),) * 2 + (max(.01, f) * 1.2,); E.llama.en(t); E.fuegom.hide_render = f < .03; E.humo.s.o.location = s.raiz.location; E.humo.en(E.cam, q); E.punto.location = s.raiz.location + Vector((.5, -.3, 1.3)); E.punto.data.energy = 130 * f * (1 + .2 * w); E.punto.data.color = lin((255, 140, 40))
    foco(E.k1, (9.4, -2.4, 2.4), (5.6, .2, 1.2), 380, (255, 214, 176), 2.4); foco(E.k2, (3.4, 2.6, 3), (5.6, .2, 1.2), 260, (170, 196, 255), 2); g = golpe(t, b, .3); k = t / d; r = temblor(t, .03 * g); E.mira(Vector((me(8.7, 7.9, k), me(-.9, -.55, k), me(1.25, 1.35, k))) + r, Vector((5.6, .22, me(.98, 1.12, k))) + r, 21, 2)


def p20(E): base(E, 'ocaso', ('corte', 'lava', 'nubes'), ('n', 's'), range(NF - 1), casco='s')
def m20(E, t, d):
    """Sentados al borde. La camara se aleja y se ve la escalera entera."""
    s, n = E.s, E.n; w = math.sin(t * 2.2); s.en(.62, 4.35, -.72, -90); n.en(-.55, 4.28, -.42, -90); s.lleva('', casco=True); s.pose(musI=(86, 4), panI=(-84 + 14 * w, 0), musD=(86, 4), panD=(-84 - 14 * w, 0), braI=(6, 10), braD=(-14, 14), antI=(14, 0), antD=(10, 0), cab=(4, -30 * en(t, d * .16, d * .28), 0), tor=(-2, 0)); s.cara(pena=.35, parp=float(abs(t - d * .12) < .07) + .5 * en(t, d * .3, d * .36))
    n.pose(musI=(88, 4), musD=(88, 4), braI=(10, 14), braD=(6, 10), cab=(2, 34 * en(t, d * .18, d * .3), -8 * en(t, d * .3, d * .42)), tor=(-2, 0)); n.cara(susto=.12, parp=.35 * en(t, d * .3, d * .4), mira=(.6 * en(t, d * .16, d * .22), 0)); E.nubes.location.x = 5 * t
    foco(E.k1, (-2.2, -2.6, 3.4), (0, 4.3, .5), 420, (255, 214, 170), 3); foco(E.k3, (1, -13, 1.5), (0, 0, -8), 2600, (255, 214, 184), 7); k = su((t - d * .22) / (d * .62)); E.mira(mv((.05, 1.25, .75), (.30, -16.0, -3.7), k), mv((.05, 4.3, .55), (.35, 0, -5.0), k), me(17, 20., k), 0); q = t - d * .62 - .025 * np.arange(NF); w = np.where(q < 0, 0, .36 + .8 * np.exp(-np.maximum(q, 0) * 6)); w[-1] = 0; E.enciende(w); E.lava_en(.3, t, .5, .5)


PLANOS = {'p%02d' % k: (globals()['p%02d' % k], globals()['m%02d' % k]) for k in range(1, 21)}
