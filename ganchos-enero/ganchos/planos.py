# Aperturas: p01..pNN, dos segundos cada una. Sin voz: se tienen que entender solas.
import bpy, math, random, numpy as np
from mathutils import Vector
import ganchos, comun
from comun import *
from ganchos import Q, rad, OFF, tiende
NOM = {}; ENTRA, PLANOS, NP = [], {}, 0; FRASES = []; PAUSA = []
construir = ganchos.Banco
CAL, FRI = (255, 232, 200), (196, 220, 255)
def tiempos(voz=None): return [(.1 + 2 * k, 2 + 2 * k) for k in range(NP)]
def cortes(T): return [('p%02d' % (k + 1), 60 * k, 60 * k + 60) for k in range(NP)]
def plano(nom, amb, ver, gente):
    def h(m):
        global NP; NP += 1; NOM['p%02d' % NP] = nom; FRASES.append(nom)
        PLANOS['p%02d' % NP] = (lambda E: E.base(amb, ver, gente), lambda E, t, d: (m(E, t, d), m(E, t, d))); return m
    return h
def luz3(E, c, k=1., e=1., a=CAL, b=FRI, h=1.2):
    x, y, z = c; P = lambda dx, dy, dz: (x + dx * e, y + dy * e, z + dz * e); q = k * e * e; foco(E.k1, P(3.0, 2.4, 3.6), P(0, 0, h), 190 * q, a, 1.6 * e); foco(E.k2, P(2.6, -2.8, 2.4), P(0, 0, h), 90 * q, b, 2. * e); foco(E.k3, P(-3.0, .8, 4.2), P(0, 0, h + .4), 170 * q, b, 1.2 * e)


# ---------- 1. el abuelo lleva cuarenta anos cayendo ----------
def _cae(E, t, T=.74, z1=5.4, t0=.30):
    """El abuelo cae dentro del pozo y vuelve a salir por arriba. Devuelve la altura."""
    u = ((t + t0) % T) / T; z = z1 - (z1 + 2.4) * (.45 * u + .55 * u * u); a = E.a; w = math.sin(t * 21); a.en(0, 0, 0, 0); a.raiz.location = (.0, .0, z); a.raiz.rotation_euler = (0, 0, rad(-14)); a.pose(cuerpo=155, braI=(150 + 12 * w, 34), antI=18, braD=(150 - 12 * w, 34), antD=18, musI=(22 * w, 14), musD=(-22 * w, 14), cab=(-34, 0)); a.cara(boca=.8, parp=.0, susto=.2); return z, u
@plano('abuelo A', 'vivo', ('aldea', 'pozo', 'taza'), 'abs')
def m(E, t, d):
    z, u = _cae(E, t); b = E.b; b.en(.25, 1.50, 0, -62); k = su(1 - min(1, abs(z - 1.6) / 2.5)); b.pose(braI=(96 + 20 * k, 10), antI=14, braD=(96 + 20 * k, 10), antD=14, cab=(-20 * (1 - k), 0)); b.cara(boca=.3, parp=.15); h = E.mano(b); E.grupos['taza'].location = h + Vector((.0, -.12, .10)); s = E.s; s.en(.75, -1.42, 0, 24); w = math.sin(t * 13); s.pose(braD=(165, 16 + 22 * w), antD=8, braI=(0, 6), cab=(-14, 0)); s.cara(boca=.7)
    luz3(E, (.5, 0, 0), 1., 1.5, h=2.4); q = su(t / d); E.mira((me(6.9, 6.4, q), me(.7, .2, q), me(3.2, 3.4, q)), (0, .05, me(1.75, 1.72, q)), 24, me(-2, 1, q))
@plano('abuelo B', 'vivo', ('aldea', 'pozo'), 'abs')
def m(E, t, d):
    """Cayendo con el: la cara del abuelo y, debajo, el pueblo y el pozo que se acerca."""
    T = .9; u = ((t + .25) % T) / T; z = 24 - 24.5 * (.5 * u + .5 * u * u); a = E.a; w = math.sin(t * 23); a.raiz.rotation_euler = (0, 0, rad(6 * math.sin(t * 4))); a.raiz.location = (1.0, 0, z); a.pose(cuerpo=-84, braI=(20, 86 + 8 * w), antI=10, braD=(20, 86 - 8 * w), antD=10, musI=(24 + 12 * w, 20), musD=(24 - 12 * w, 20), cab=(10, 0)); a.cara(boca=.8, susto=.1)
    E.b.en(.25, 1.50, 0, -62); E.b.pose(braI=(150, 10 + 10 * w), braD=(150, 10 - 10 * w), cab=(-40, 0)); E.s.en(.75, -1.42, 0, 24); E.s.pose(braD=(165, 16 + 22 * w), cab=(-40, 0)); foco(E.k1, (1.5, 2, z + 3.2), (0, 0, z + .5), 170, CAL, 1.5); foco(E.k2, (1.2, -2.4, z + 2.5), (0, 0, z + .5), 80, FRI, 1.5); E.mira((1.3, .15 + .05 * w, z + 3.3), (.25, 0, z + .5), 20, 5 * math.sin(t * 5))

# ---------- 2. las madres crecen cuando se enfadan ----------
@plano('madre A', 'vivo', ('pueblo', 'jarron'), 'msf')
def m(E, t, d):
    o = OFF['pueblo']; k = 3.9 + 1.4 * sal((t - .22) / .16) + 2.0 * sal((t - .85) / .16); v = E.m; v.raiz.scale = (k,) * 3; w = math.sin(t * 24); v.en(-5.2 - .62 * k, o + .1, 0, 0); v.pose(braI=(8, 50), antI=86, braD=(me(60, 112, en(t, .0, .25)), 6), antD=10 + 6 * w, tor=(12, 0), cab=(26, 0, 3 * w)); v.cara(enfado=1, boca=.55 + .4 * abs(math.sin(t * 12)))
    s = E.s; s.en(1.0, o - .1, .04 * abs(w), 0); s.pose(braI=(52, 34), antI=40, braD=(52, 34), antD=40, tor=(-4, 0), cab=(-4 + 2 * w, 0), musI=(0, 4), musD=(0, 4)); s.cara(susto=1, pena=.8, boca=.35); J = E.grupos['jarron']; J.location = (0, 0, 0); hi, hd = E.mano(s, 'I'), E.mano(s, 'D'); [setattr(a, 'location', p + Vector((.02, 0, -.10))) for a, p in zip(E.jr, (hd, hi))]; [setattr(a, 'rotation_euler', (rad(g), 0, 0)) for a, g in zip(E.jr, (24, -24))]
    f = E.f; f.en(-3.4, o + 2.7, 0, 150); f.pose(braI=(150, 20 + 10 * w), braD=(150, 20 - 10 * w), cab=(-40, 0)); luz3(E, (1, o, 0), 1., 1., h=1.4); foco(E.k4, (4, o + 3, 8), (-6, o, 7), 3600, CAL, 4); q = su(t / d); E.mira((me(4.9, 5.5, q), o + me(.7, .2, q), me(.95, .75, q)), (-1, o + .0, me(2.5, 3.5, q)), 19, me(-3, 2, q))
@plano('madre B', 'vivo', ('pueblo',), 'msfp')
def m(E, t, d):
    """Desde detras del nino: la madre asoma por encima de las casas y se agacha hacia el."""
    o = OFF['pueblo']; k = 7.; v = E.m; v.raiz.scale = (k,) * 3; w = math.sin(t * 20); q = en(t, 0, 1.2); v.en(-15.5, o, 0, 0); v.pose(tor=(me(4, 34, q), 0), braI=(me(20, 70, q), 30), antI=60, braD=(me(20, 70, q), 30), antD=60, cab=(me(10, -6, q), 0, 2 * w)); v.cara(enfado=1, boca=.3 + .5 * (math.sin(t * 9) > 0))
    s = E.s; s.en(.6, o - .1, 0, 180); s.pose(braI=(0, 18), antI=30, braD=(0, 18), antD=30, cab=(-34, 0), musI=(2 * w, 2), musD=(-2 * w, 2)); foco(E.k4, (8, o + 8, 14), (-10, o, 10), 5200, CAL, 5); luz3(E, (.6, o, 0), .8, 1., h=1.4); u = su(t / d); E.mira((me(5.4, 4.4, u), o + me(.9, .3, u), .7), (-5, o, me(4.9, 4.6, u)), 20, me(-3, 2, u))

# ---------- 3. los peces pescan ----------
def _pez(E, t, x, y, z, g, esc=3.4): z_ = E.z; z_.raiz.scale = (esc,) * 3; z_.en(x, y, z + .10 * math.sin(t * 3), g); z_.pose(ala=20 + 30 * math.sin(t * 9), cab=(4 * math.sin(t * 2.2), 0, 0)); return z_
@plano('peces A', 'vivo', ('lago', 'diamante', 'vara', 'hilo'), 'zp')
def m(E, t, d):
    """Un vecino por los aires, colgado del anzuelo con el diamante en la mano; el pez globo, feliz, recoge."""
    o = OFF['lago']; z = _pez(E, t, -1.9, o - .74, .02, 10, 2.9); k = su(t / d); w = math.sin(t * 25); a = 9 * math.sin(t * 5.2); y0 = o + .95; top = 4.0 + .10 * math.sin(t * 9)
    bp, pu = Vector((-.95, o - .05, .85)), Vector((-.9, y0, top)); tiende(E.vara, [bp.lerp(pu, i / 10) + Vector((0, -.55 * math.sin(math.pi * (i / 10) ** 1.0) * .8, .45 * math.sin(math.pi * i / 10))) for i in range(11)])
    f = E.p; pie = pu + Vector((0, .75 * math.sin(rad(a)), -.75)); f.raiz.location = pie; f.raiz.rotation_euler = (rad(180 + a), 0, rad(8)); f.pose(braI=(150 + 24 * w, 26), antI=14, braD=(118, 10), antD=10, musI=(4, 3), musD=(58 + 14 * w, 26), cab=(-10 + 4 * w, 10 * math.sin(t * 7))); f.cara(susto=1, boca=1); tiende(E.hilo, [pu.lerp(pie, i / 14) for i in range(15)]); h = E.mano(f); E.dia.location = h + Vector((.12, -.02, -.16)); E.dia.scale = (.8,) * 3
    luz3(E, (-1, o, 0), 1., 1.4, h=2.2); q = k; E.mira((me(4.9, 4.4, q), o + me(.5, .1, q), me(1.9, 2.0, q)), (-1.2, o + .20, me(1.72, 1.78, q)), 24, me(2, -2, q))
@plano('peces B', 'vivo', ('lago', 'diamante', 'hilo'), 'zs')
def m(E, t, d):
    """Un diamante con un hilo; vas a cogerlo; detras, dos ojos en el agua. Tiron."""
    o = OFF['lago']; k = en(t, .0, .55); y = sal((t - .62) / .5) if t > .62 else 0.; s = E.s; w = math.sin(t * 24); _pez(E, t, -5.6, o + .5, -2.0 + 1.5 * en(t, .5, .9), -4)
    if t < .62: s.en(.0, o - .9 + .25 * k, 0, 24); s.pose(braI=(me(40, 84, k), -12), antI=me(30, 6, k), braD=(me(40, 84, k), -4), antD=me(30, 6, k), tor=(16 * k, 0), cab=(4, 10)); s.cara(boca=.7, susto=.35); D = Vector((.75, o - .05, 1.25 + .05 * math.sin(t * 6)))
    else: s.raiz.location = (-.2 - 4.4 * y, o - .5 + .7 * y, .5 + 2.2 * math.sin(math.pi * min(1, y * .9))); s.raiz.rotation_euler = (0, 0, rad(24)); s.pose(cuerpo=-60 * y, braI=(120, 4), braD=(120, -4), musI=(40 * w, 10), musD=(-40 * w, 10), cab=(-10, 0)); s.cara(susto=1, boca=1); D = E.mano(s) + Vector((0, .1, .1))
    E.dia.location = D; E.dia.scale = (1.0,) * 3; g = Vector((-5.2, o + .5, .9)); tiende(E.hilo, [D.lerp(g, i / 14) + Vector((0, 0, .5 * math.sin(math.pi * i / 14) * (t < .62))) for i in range(15)]); luz3(E, (0, o, 0), 1.1, 1.1, h=1.3); q = su(t / d); E.mira((me(4.2, 3.9, q), o + me(.6, .3, q), 1.5), (-.4, o - .35, 1.42), 24, me(-3, 2, q))

# ---------- 4. la lava solo se mueve si no la miras ----------
@plano('lava A', 'vivo', ('lava', 'ola'), 's')
def m(E, t, d):
    """La ola de lava, quieta mientras la miras; cada vez que te giras hacia camara, esta un metro mas cerca."""
    o = OFF['lava']; E.lav.en(t * .0); s = E.s; w = math.sin(t * 26); sal_ = [(.0, -3.6), (.62, -2.5), (1.28, -1.5)]; x = [a for q, a in sal_ if t >= q][-1]; E.grupos['ola'].location = (x, o, 0)
    g = 120 * (en(t, .18, .30) - en(t, .52, .62) + en(t, .86, .96) - en(t, 1.18, 1.28)); s.en(.5, o, 0, 0); s.pose(braI=(18, 26), antI=40, braD=(18, 26), antD=40, tor=(-6, g * .25), cab=(-4 + w, g * .62)); s.cara(susto=1, boca=.5, pena=.4); luz3(E, (.5, o, 0), 1.1, 1., h=1.5); foco(E.k4, (x + 1.5, o, 5.), (.5, o, 1), 500, (255, 140, 50), 3); q = su(t / d); E.mira((me(4.9, 4.4, q), o + me(3.9, 3.4, q), me(1.1, 1.2, q)), (-.35, o + .1, me(2.15, 2.05, q)), 21, me(-2, 1, q))
@plano('lava B', 'vivo', ('lava', 'ola'), 'sfpv')
def m(E, t, d):
    """Todo el pueblo en fila, sin pestanear, mirando a camara (a la lava). Uno parpadea: fogonazo naranja."""
    o = OFF['lava']; w = math.sin(t * 27)
    for i, (n, x, y) in enumerate((('s', .6, 0), ('f', -.3, -1.2), ('p', -.2, 1.25), ('v', -1.5, .55))): q = E.gente[n]; q.en(x, o + y, 0, 0); q.pose(braI=(112, -18), antI=70, braD=(112, -18), antD=70, cab=(0, 1.5 * w, 0)); q.cara(susto=1, parp=0 if n != 'p' else en(t, .5, .8) * (1 - en(t, 1.0, 1.1)))
    l = 1 + 1.6 * en(t, .8, 1.1); foco(E.k1, (3.4, o - .6, .4), (0, o, 1.5), 420 * l, (255, 110, 20), 3.); foco(E.k3, (-3, o + 1, 4), (0, o, 1.5), 160, FRI, 1.5); q = su(t / d); E.mira((me(3.9, 3.2, q), o + me(-.3, .15, q), 1.5), (0, o + .05, 1.58), 24, me(2, -2, q))

# ---------- 5. solo es verano alrededor de una nina ----------
@plano('verano A', 'nieve', ('nieve',) + tuple('flv%d' % k for k in range(26)), 'nsfpbve')
def m(E, t, d):
    o = OFF['nieve']; n = E.nina; x = 1.1 - 1.3 * t; n.raiz.scale = (.72,) * 3; f = t * 11; y = .1 + .25 * math.sin(t * 1.5); n.en(x + 1, o + y, 0, 180 - 180); anda(n, f, 1., braI=(150, 24), braD=(150, 24), antI=8, antD=8); n.cara(boca=.6); x = 1. + .9 * t - 1.; n.en(x, o + y, .03 * abs(math.sin(f)), 0); E.verano(x, o + y, 2.35)
    for i, (k, a, r_) in enumerate((('s', 200, 1.75), ('f', 130, 1.7), ('p', 235, 1.9), ('b', 90, 2.0), ('v', 285, 2.1), ('e', 168, 2.3))): q = E.gente[k]; w = math.sin(t * 12 + i); px, py = x + r_ * math.cos(rad(a)), y + r_ * math.sin(rad(a)); q.en(px, o + py, 0, math.degrees(math.atan2(y - py, x - px))); anda(q, f + i, .7, braI=(80, -6), braD=(80, 6), antI=20, antD=20); q.cara(susto=.3, pena=.6, boca=.3)
    E.nevada(t, (x, o, 3.), (7, 7, 5), 4.); luz3(E, (x, o, 0), 1.2, 1.5, h=1.); q = su(t / d); E.mira((x + me(6.2, 5.6, q), o + me(-1.2, -.6, q), me(6.2, 5.6, q)), (x - .3, o + y, .5), 23, me(-3, 2, q))

# ---------- 6. tu cuerda se mete en el mar ----------
@plano('cuerda A', 'vivo', ('lago', 'soga', 'surcos'), 's')
def m(E, t, d):
    """Boca abajo, clavando los dedos, te arrastran hacia el agua por una cuerda roja."""
    o = OFF['lago']; tir = [en(t, a, a + .22) for a in (.0, .55, 1.1, 1.65)]; x = 2.6 - .75 * sum(tir); w = math.sin(t * 24); s = E.s; s.en(x - 1.0, o, .14, 0); s.pose(cuerpo=88, braI=(168, 22 + 5 * w), antI=-4, braD=(168, 22 - 5 * w), antD=-4, cab=(-66, 4 * w), musI=(-6 + 16 * w, 10), musD=(-6 - 16 * w, 10)); s.raiz.location.z = -.40; s.cara(susto=1, boca=1); E.sur.location = (x + .55, o, 0); E.sur.scale = (4.2 - x, 1, 1); a = Vector((x - 1.0, o, .34)); g = Vector((-11, o + .6, .2 + .15 * w)); tiende(E.soga, [a.lerp(g, i / 22) + Vector((0, 0, .03 * math.sin(i * 1.3 + t * 40) * math.sin(math.pi * i / 22))) for i in range(23)]); E.nube_de((t * 1.8) % .55 + .05, (x - 1.2, o, .1), .6, .5)
    luz3(E, (x, o, 0), 1.1, 1., h=.5); q = su(t / d); E.mira((x + me(2.9, 2.5, q), o + me(2.9, 2.5, q), me(1.55, 1.4, q)), (x - .75, o - .02, me(.55, .5, q)), 20, me(-4, 2, q))

# ---------- 7. cada estornudo hace otro tu ----------
@plano('estornudo A', 'vivo', ('aldea',), ['s'] + ['c%d' % k for k in range(11)])
def m(E, t, d):
    L = [(0, 0), (-.2, 1.15), (-.2, -1.15), (-1.3, .55), (-1.3, -.6), (-1.5, 1.75), (-1.5, -1.8), (-2.7, 0), (-2.7, 1.15), (-2.7, -1.2), (-3.0, 2.3), (-3.0, -2.4)]; TS = (-.07, .52, 1.10); N = lambda: 1 if t < TS[0] else 3 if t < TS[1] else 7 if t < TS[2] else 12; n = N(); u = next((t - a for a in reversed(TS) if t >= a), 9.); pr = min([a - t for a in TS if a >= t] or [9.]); g = en(.28 - pr, 0, .26) if pr < .28 else 0.; k = golpe(u, 0, .22)
    for i, q in enumerate([E.s] + E.cl):
        if i >= n: q.en(0, 0, -60); continue
        nu = (1, 3, 7, 12)[(n > 1) + (n > 3) + (n > 7) - 1] if n > 1 else 0; e = sal(u / .16) if i >= nu and n > 1 else 1.; x, y = L[i]; x, y = x * e, y * e; z = 1.1 * math.sin(math.pi * min(1, u / .30)) * (i >= nu and n > 1); q.en(x, y, z, 0); q.raiz.scale = (max(.05, e),) * 3; q.pose(tor=(-16 * g + 34 * k, 0), cab=(-22 * g + 26 * k, 0), braI=(20 + 20 * g - 40 * k, 30), antI=50, braD=(20 + 20 * g - 40 * k, 30), antD=50); q.cara(parp=1. if g > .3 or k > .35 else 0., boca=max(g * .7, k), susto=.6 * (g < .2 and k < .3))
    E.nube_de(u + .05, (.75, 0, .95), .32, .5) if u < 1 else None; luz3(E, (0, 0, 0), 1.15, 1.2, h=1.5); q = su(t / d); E.mira((me(3.7, 5.2, q), me(.5, .2, q), me(1.6, 2.1, q)), (me(0, -.6, q), .0, me(1.62, 1.55, q)), 24, me(-2, 1, q))

# ---------- 8. todo lo tuyo lo llevas en la cabeza ----------
@plano('cabeza A', 'vivo', ('pueblo', 'torre', 'florc'), 'psg')
def m(E, t, d):
    o = OFF['pueblo']; p = E.p; f = t * 7; a = 7 * math.sin(t * 3.2); p.en(-.6, o + .75 + .1 * math.sin(t * 3.2), .02 * abs(math.sin(f)), 0); p.pose(musI=(20 * math.sin(f), 6), musD=(-20 * math.sin(f), 6), braI=(160, 16), antI=10, braD=(160, 16), antD=10, tor=(0, 0, -a * .3), cab=(0, 0, a * .3)); p.cara(susto=.8, boca=.4, pena=.5); bpy.context.view_layer.update(); h = p.j['cab'].matrix_world @ Vector((0, 0, 10.5 * Q)); E.tor_.location = h; E.tor_.scale = (.86,) * 3
    for k, v in enumerate(E.pis): r_ = rad(-a * .22 * k); v.location = (0, .92 * sum(math.sin(rad(a * .20 * j)) for j in range(k)), .92 * k); v.rotation_euler = (rad(-a * .25 * k * .5), 0, rad((k * 37) % 20 - 10))
    s = E.s; s.en(1.1, o - 1.05, 0, 20); s.pose(braI=(0, 6), braD=(0, 6), cab=(-26, 18)); s.cara(susto=.3); bpy.context.view_layer.update(); E.flr.location = s.j['cab'].matrix_world @ Vector((0, 0, 8 * Q)); luz3(E, (0, o, 0), 1.1, 1.3, h=2.5); q = su(t / d); E.mira((me(6.9, 6.3, q), o + me(-.5, .2, q), .7), (-.4, o + .35, me(3.3, 3.6, q)), 19, me(-2, 2, q))
@plano('cabeza B', 'vivo', ('pueblo', 'torre'), 'phfv')
def m(E, t, d):
    """Tu padre corre de lado debajo de una torre que se le vence; tu, pequeno, saltas delante y no te mira."""
    o = OFF['pueblo']; p = E.p; B = 17 * math.sin(t * 3.1 + 1.1); y = .15 - .55 * math.sin(t * 3.1 + .4); f = t * 15; w = math.sin(f); p.en(-.5, o + y, .05 * abs(w), 0); p.pose(musI=(30 * w, 9), musD=(-30 * w, 9), braI=(164, 18), antI=8, braD=(164, 18), antD=8, cab=(-6, 0, B * .25)); p.cara(susto=1, boca=.7, pena=.6); bpy.context.view_layer.update(); h = p.j['cab'].matrix_world @ Vector((0, 0, 10.5 * Q)); E.tor_.location = h; E.tor_.scale = (.80,) * 3
    py = pz = 0.
    for k, v in enumerate(E.pis): a = rad(B * (k + .5) / 5.5); v.location = (.06 * math.sin(k * 1.9 + t * 9), -py, pz); v.rotation_euler = (a, 0, rad((k * 37) % 16 - 8)); py += .92 * math.sin(a); pz += .92 * math.cos(a)
    s = E.h; s.raiz.scale = (.62,) * 3; j = abs(math.sin(t * 8.5)); s.en(.95, o - .72, .34 * j, 128); s.pose(braI=(160, 14 + 20 * j), braD=(160, 14 + 20 * j), antI=6, antD=6, cab=(-30, -14), musI=(-20 * j, 6), musD=(16 * j, 6)); s.cara(boca=.8, susto=.2)
    for n, px, py, g in (('f', -4.2, 2.1, -30), ('v', -4.6, -2.0, 30)): q_ = E.gente[n]; q_.en(px, o + py, 0, g); q_.pose(braI=(150, 24), braD=(150, 24), cab=(-26, 0)); q_.cara(susto=1, boca=.8)
    luz3(E, (0, o, 0), 1.1, 1.3, h=2.); foco(E.k4, (4, o + 3, 6), (0, o, 5), 900, CAL, 3); q = su(t / d); E.mira((me(3.9, 3.5, q), o + me(.5, .1, q), me(.50, .55, q)), (-.5, o + .02, me(2.25, 2.35, q)), 14.5, me(-3, 3, q))
