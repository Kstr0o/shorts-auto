# Los planos de la muestra. Cada uno: (nombre, escenario, inicio, fin, funcion(t, d)) con t en segundos desde que empieza el plano. Los tiempos salen de la voz.
import json, os, sys
from base import *
import a as A, b as S, c as C
AQ = os.path.dirname(os.path.abspath(__file__)); FPS = 24
T = json.load(open(AQ + '/tiempos.json'))                       # por frase: ini, fin y palabras
ini = lambda k: T[k]['ini']
def pal(k, w, n=0):      # segundo en que empieza la palabra w (la n-esima) de la frase k
    q = [p for p in T[k]['pal'] if ''.join(c for c in p[2].lower() if c.isalnum()) == w]; return q[n][0]
v3 = lambda a, b, t: tuple(lerp(np.array(a, float), np.array(b, float), float(t)))
suave = lambda t, d, a=0., b=1.: float(ss(a, b, t / d))
_mem = {}
def quita(*ns):
    for n in ns:
        for o in [o for o in D.objects if o.name.startswith(n)]: D.objects.remove(o)

# ---------- fuera ----------
APR = lambda t: .62 + .38 * float(ss(0, 3.5, t)) + .03 * math.sin(t * 5)
def hilo(t):
    """La misma pasta para los dos primeros planos (se simula una vez, con 1,4 s de ventaja para que en el fotograma 0 ya este saliendo)."""
    if 'hilo' not in _mem:
        N = int((ini(1) + 1.7) * FPS); hs = {}
        def hf(f):
            k = f // 12
            if k not in hs: h = A.piel_en(apr=APR(max(k * .5 - 1.4, 0)), mats=A.pon_dedos(APR(max(k * .5 - 1.4, 0))))[0]; hs[k] = (h, float(A.muestra(h, 0., 0.)[0]) + .05)
            return hs[k]
        _mem['hilo'] = A.cuerda(N, lambda f: .55 + .034 * f, hf, r=.062, paso=.036)
    return _mem['hilo'][min(int(round((t + 1.4) * FPS)), len(_mem['hilo']) - 1)]
def aprieta(M, t):
    m = A.pon_dedos(APR(t)); h, hu = A.piel_en(apr=APR(t), mats=m); A.pinta_piel(M, h, hu, rojo=.55 + .25 * float(ss(0, 4, t))); A.pinta_dedos(M, m); V, F, at = A.tubo(*hilo(t), r=.062); malla('pasta', V, F, M['pasta'], at)
def p_aprieta(M, t, d): aprieta(M, t); u = suave(t, d); camara(v3((.55, -6.9, 5.3), (.35, -5.6, 4.1), u), (0, .10, .62), 78, (0, -.05, .55), 3.5)
def p_pasta(M, t, d): aprieta(M, t + p_pasta.t0); u = t / d; camara(v3((.75, -4.3, 1.55), (.25, -3.7, 1.35), u), (0, 0, .60), 88, (0, -.10, .62), 3.2)
def gasa(M, x, z=0.):
    n1, n2 = 60, 90; t = np.linspace(0, np.pi, n1); a = np.linspace(0, 2 * np.pi, n2, endpoint=False); T_, A_ = np.meshgrid(t, a, indexing='ij'); e = lambda v, n: np.sign(v) * np.abs(v) ** n
    X = 1.15 * e(np.sin(T_), .5) * e(np.cos(A_), .35); Y = .95 * e(np.sin(T_), .5) * e(np.sin(A_), .35); Z = .17 * e(np.cos(T_), .6) + .02 * np.sin(4 * X + 2 * Y) + .015 * np.sin(9 * Y - 3 * X); P = np.stack([X, Y, Z], -1); h = A.base(X + x, Y) + .30 * np.exp(-((X + x) ** 2 + Y ** 2) / .9) * gasa.b
    if 'gasa' not in D.materials:
        s = Nodos('gasa'); p = s.attr('p0').outputs[1]; w = [s.n('ShaderNodeTexWave', {'Vector': p, 'Scale': 9., 'Distortion': .6}, bands_direction=k).outputs[1] for k in 'XY']; k = s.mat('MULTIPLY', w[0], w[1]); s.fin(Base_Color=s.mezcla(k, (.90, .89, .86), (.72, .71, .68)), Roughness=.85, Subsurface_Weight=.5, Subsurface_Radius=(.05, .05, .05), Subsurface_Scale=1., Normal=s.relieve(s.mat('SUBTRACT', 1., k), .9, .03))
    malla('gasa', np.stack([X + x, Y, Z + h + .19 + z], -1), rejilla(n1, n2, True), D.materials['gasa'], dict(p0=P.reshape(-1, 3)))
def p_gasa(M, t, d):
    u = t / d; x = lerp(3.0, -4.6, float(ss(.0, .80, u))); limpio = x < .15; al = .30 if not limpio else .07; gasa.b = 1. if not limpio else .25; h, hu = A.piel_en(alto=al, crater_=1.) if 0 else A.piel_en(alto=al); A.pinta_piel(M, h, 0., rojo=.95); quita('dedo1', 'una1')
    if limpio: quita('pasta')
    else: V, F, at = A.tubo(*hilo(ini(1)), r=.062); V = V - [0, 0, .10]; malla('pasta', V, F, M['pasta'], at)
    gasa(M, x); from mathutils import Matrix; m = Matrix.Translation((x + .15, -.1, .62)) @ Matrix.Rotation(math.radians(-16), 4, 'Z') @ Matrix.Rotation(math.radians(-24), 4, 'Y') @ Matrix.Translation((-.6, 0, .50)); A.pinta_dedos(M, [m]); camara(v3((.3, -6.2, 4.6), (.2, -5.8, 4.2), u), (0, .05, .15), 78, (0, 0, .15), 5.)
def p_meses(M, t, d):
    quita('dedo', 'una', 'gasa', 'pasta'); u = suave(t, d, .05, .85); h, _ = A.piel_en(alto=lerp(.06, .40, u)); A.pinta_piel(M, h, 0., rojo=lerp(.95, .30, float(ss(0, .35, t / d))) + .35 * float(ss(.6, 1, t / d)), tapon=float(ss(.35, .9, t / d)))
    f = t / d * 3 * 2 * np.pi; k = D.objects['key']; k.location = (5 * math.sin(f - .8), 5.0, 2.2 + 3.4 * max(math.cos(f - .2), -.25)); k.rotation_euler = (-Vector(k.location)).to_track_quat('-Z', 'Y').to_euler(); k.data.energy = 60 + 420 * max(math.cos(f - .2), 0) ** .7 * (1 - float(ss(.9, 1, t / d))) + 420 * float(ss(.9, 1, t / d)); D.objects['fill'].data.energy = 40 + 90 * max(math.cos(f), float(ss(.9, 1, t / d)))
    camara(v3((2.2, -6.6, 2.4), (1.4, -5.6, 2.0), t / d), (0, .1, .12), 80, (0, 0, .3), 4.)
def p_punto(M, t, d):
    k = D.objects['key']; k.location = (-4, 5, 6); k.rotation_euler = (-Vector(k.location)).to_track_quat('-Z', 'Y').to_euler(); k.data.energy = 420; D.objects['fill'].data.energy = 130; quita('dedo', 'una', 'gasa', 'pasta'); h, _ = A.piel_en(alto=.40); A.pinta_piel(M, h, 0., rojo=.65, tapon=1.); camara(v3((.9, -4.6, 3.6), (.15, -1.75, 1.75), suave(t, d)), (0, 0, .36), 80, (0, 0, .36), 4.)

# ---------- cortada ----------
def p_abre(M, t, d):
    u = float(ss(.10, .85, t / d)); B = S.Bloque(); S.piel_frente(M, B, float(ss(.12, .70, t / d))); S.pinta(M, B); S.vasos(M, B); e = lerp(math.radians(52), math.radians(13), u); r = lerp(6.6, 9.2, u); camara((lerp(.3, 1.3, u), -r * math.cos(e), r * math.sin(e) + lerp(.2, -.9, u)), v3((0, 0, .1), (0, 0, -1.0), u), 58, None, 5.)
def p_bolsa(M, t, d):
    quita('frente'); B = S.Bloque(); w = pal(4, 'bolsa') - ini(4); q = pal(4, 'agujero') - ini(4); z = float(ss(q - 1.2, q + .6, t)); p = float(ss(pal(4, 'puntito') - ini(4) - .5, d, t)); S.pinta(M, B, luz=float(ss(w - .25, w + .35, t)) * (1 - .75 * float(ss(w + 1.6, w + 2.8, t)))); S.vasos(M, B)
    an = lerp(.42, -.16, float(ss(-.15, 1.05, t / d))); r = lerp(lerp(9.2, 7.6, float(ss(0, q - 1.2, t))), 3.4, z); el = lerp(.12, .36, z) + .30 * p; camara((r * math.sin(an), -r * math.cos(an) * math.cos(el), lerp(-1.0, .15, z) + r * math.sin(el)), v3((0, 0, -1.0), (0, 0, .12), z), 58, None if z < .5 else (0, 0, .2), 5.)
def p_cebolla(M, t, d):
    quita('frente')
    u = float(ss(-.05, 1.02, t / d)); B = S.Bloque(rc=lerp(.26, 1.0, u)); S.pinta(M, B, luz=.10); S.vasos(M, B); camara(v3((.5, -5.6, -.2), (.9, -8.2, .9), u), v3((0, 0, -1.15), (0, 0, -.95), u), 60, (0, 0, -1.1), 5.)
def dedos_corte(M, apr, ab=0.):
    m = A.pon_dedos(apr, ab); from mathutils import Matrix; A.pinta_dedos(M, [Matrix.Translation((.10 * (1 if i else -1), .55, .06 - .26 * apr)) @ q for i, q in enumerate(m)])
def hilo2(t, t0):
    if 'hilo2' not in _mem:
        N = int(5.5 * FPS); B = S.Bloque(rc=.92, apr=.8, est=.5); h = S.suelo(B); z0 = float(A.muestra(h, 0., 0.)[0]) + .02; _mem['hilo2'] = A.cuerda(N, lambda f: .046 * f, lambda f: (h, z0), semilla=6, r=.068, paso=.040)
    return _mem['hilo2'][int(np.clip(round((t - t0) * FPS), 0, len(_mem['hilo2']) - 1))]
def p_dentro(M, t, d):
    quita('frente')
    q = pal(9, 'sale') - ini(9) - .3; a = float(ss(.9, q, t)); u = float(ss(q, d, t)); B = S.Bloque(rc=lerp(.98, .90, u), apr=.85 * a, est=.75 * a * (1 - .3 * u)); S.pinta(M, B, relleno=lerp(1., .55, u), tapon=1 - float(ss(q - .2, q + .1, t))); S.vasos(M, B); dedos_corte(M, a, 1 - float(ss(-.2, 1.0, t)))
    if t > q + .15: V = A.tubo(*hilo2(t, q), r=.068); V and malla('pasta2', V[0], V[1], M['pasta'], V[2])
    camara(v3((-.7, -8.9, 1.5), (-.3, -7.9, 1.1), t / d), (0, 0, -.78), 60, (0, 0, -.9), 5.6)
def p_queda(M, t, d):
    quita('frente')
    e = pal(9, 'empieza') - pal(9, 'y'); a = 1 - float(ss(0, .8, t)); r = float(ss(e, d, t)); B = S.Bloque(rc=lerp(.90, .86, 1 - a) + .05 * r, apr=.85 * a, est=.5 * a); quita('pasta2'); S.pinta(M, B, relleno=lerp(.50, .30, float(ss(0, .8, t))) + .30 * r, tapon=.0, luz=.9 * float(ss(.3, .9, t)) * (1 - .7 * float(ss(e, d, t)))); S.vasos(M, B)
    if a > .01: dedos_corte(M, a, 1 - a)
    else: quita('dedo', 'una')
    import c as cel; g = np.random.default_rng(8); n = 70; th = g.uniform(.5, 2 * np.pi - .5, n); na = g.uniform(e - .4, d, n); k = np.clip((t - na) / 1.3, 0, 1); rr = B.rc * (.97 - .55 * k ** 1.2); P = np.stack([rr * np.sin(th), -.02 - .05 * g.uniform(0, 1, n), S.ZC + rr * np.cos(th) - .25 * k ** 2], -1); cel.escamas_sueltas(M, P, cel.Rot.from_rotvec(g.normal(0, 1, (n, 3)) * (1 + 1.5 * k[:, None])), g.uniform(.05, .09, n) * ss(0, .12, k) + 1e-4, 'nuevas', 'miga')
    camara(v3((.7, -7.0, .7), (.4, -5.6, .1), t / d), (0, 0, -1.05), 60, (0, 0, -1.1), 5.)
def p_revienta(M, t, d):
    quita('frente', 'pasta2')
    b = pal(10, 'revienta') - ini(10) + .36; h = pal(10, 'demasiado') - ini(10); a = float(ss(.2, h + .3, t)); pr = float(ss(h - .3, b, t)); r = float(ss(b, b + .22, t)); tt = max(t - b, 0) / max(d - b, .1); tem = .02 * pr * (1 - r) * math.sin(t * 60); quita('nuevas')
    B = S.Bloque(rc=1.0 - .10 * float(ss(b, b + .8, t)), apr=.55 * a + .50 * pr + tem, est=.35 * a - .15 * pr, pre=.24 * pr * (1 - .55 * r), rot=r * .8 + .2 * tt); S.pinta(M, B, relleno=1 - .45 * float(ss(b, b + 1.2, t)), rojo=.10 * pr + .90 * float(ss(b, d, t)) ** .8); S.vasos(M, B, tt); S.derrame(M, B, min(1., tt ** .55) if t > b else 0); dedos_corte(M, .75 * a + .35 * pr + tem, 1 - float(ss(-.4, .8, t)))
    s = .05 * math.exp(-max(t - b, 0) * 5) * (t > b); camara(tuple(np.array(v3((-.8, -8.4, 1.1), (1.0, -6.0, -.5), float(ss(h - .5, d, t)))) + [s * math.sin(t * 70), 0, s * math.cos(t * 83)]), v3((0, 0, -.75), (.55, 0, -1.35), float(ss(h - .5, b + .8, t))), 60, None, 5.)

# ---------- celulas ----------
def lluvia(M, t, cie, n, vel):
    """Escamas que se sueltan de la capa de arriba: con la tira plana se van hacia fuera, con el saco cerrado caen dentro."""
    g = np.random.default_rng(12); u = g.uniform(-1, 1, n) * (3.6 if cie < .5 else C.LAR / 2 - .4); y = g.uniform(0, .75, n); na = g.uniform(-3.2, 5.5, n); k = np.maximum(t - na, 0); P = C.dobla(u[:, None], y[:, None], np.full((n, 1), 1.02), cie)[:, 0]; P2 = C.dobla(u[:, None], y[:, None], np.full((n, 1), 2.02), cie)[:, 0]; N = P2 - P; N /= np.linalg.norm(N, axis=1, keepdims=True); s = vel * k * g.uniform(.6, 1.3, n)
    if cie > .5: s = 1.42 * (1 - np.exp(-s / 1.0)) * g.uniform(.55, 1., n)
    P = P + N * s[:, None] + .10 * np.sin(k[:, None] * [1.3, .7, 1.1] + g.uniform(0, 6, (n, 3))) * np.minimum(k, 1)[:, None] - [0, .10, 0]; b = C.Rot.from_rotvec(np.stack([0 * u, -np.arctan2(N[:, 0], N[:, 2]) * -1, 0 * u], -1)); C.escamas_sueltas(M, P, C.Rot.from_rotvec(g.normal(0, 1.6, (n, 3)) * np.minimum(k, 2.2)[:, None]) * b, g.uniform(.075, .135, n) * ss(0, .3, k) + 1e-4)
def p_tira(M, t, d):
    """Trozo de pared, se desenrosca (es la misma piel de fuera) y se vuelve a cerrar del reves."""
    w = pal(5, 'revés') - ini(5); q = pal(5, 'mismo') - ini(5) - .75; u = max(1 - float(ss(q, q + 1.5, t)), float(ss(w - 1.0, d + .15, t)) ** 1.1); e = float(ss(w - 1.3, d, t)); C.pinta_tira(M, u); quita('sueltas'); z = lerp(-.5, -C.RAD, u) + .42
    camara(v3((lerp(-1.9, -.9, t / d), -4.7, z + 1.1), (-1.0, -11.8, 1.6), e), v3((.1 + .4 * t / d, 0, z), (0, .2, .05), e), 58, None if e > .02 else (0, -.05, z), 3.5)
def p_fuera(M, t, d): C.pinta_tira(M, 0.); lluvia(M, t, 0., 620, .75); camara(v3((1.9, -5.0, .9), (1.2, -5.6, 1.15), t / d), (0, .1, .55), 55, (0, 0, .4), 3.5)
def p_hacia(M, t, d): C.pinta_tira(M, 1.); lluvia(M, t + .6, 1., 900, .95); camara(v3((.7, -10.2, 1.3), (.3, -8.0, .7), t / d), (0, .2, 0), 58, None)
def p_muerta(M, t, d):
    quita('celulas', 'corneo'); g = np.random.default_rng(21); n = 2600; s = g.uniform(-2.4, 2.4, n); a = g.uniform(0, 2 * np.pi, n); r = .62 * np.sqrt(g.uniform(0, 1, n)) * (1 + .15 * np.sin(s * 5)); e = float(ss(.10, 1.1, t / d)); P = np.stack([s, r * np.cos(a), .22 * np.sin(s * 1.6) + r * np.sin(a)], -1); V = P * [.55, 2.6, 2.6] + g.normal(0, .45, (n, 3)); P = P + V * (.03 + 1.05 * e ** 1.5)
    C.escamas_sueltas(M, P, C.Rot.from_rotvec(g.normal(0, 1.1, (n, 3)) * (1 + 1.6 * e)), g.uniform(.09, .17, n)); camara(v3((-1.6, -5.4, 1.3), (-.5, -3.7, .5), t / d), (0, 0, .05), 60, (0, -.6, 0), 3.2)

fin_ = T[10]['fin'] + .45
_c = [('aprieta', 'A', 0., p_aprieta), ('pasta', 'A', pal(0, 'una') - .05, p_pasta), ('gasa', 'A', ini(1) - .10, p_gasa), ('meses', 'A', ini(2) - .05, p_meses), ('punto', 'A', ini(3) - .10, p_punto), ('abre', 'B', pal(3, 'sigue') - .35, p_abre), ('bolsa', 'B', ini(4) - .05, p_bolsa), ('tira', 'C', ini(5) - .05, p_tira), ('fuera', 'C', ini(6) - .05, p_fuera),
      ('hacia', 'C', pal(6, 'esta') - .05, p_hacia), ('cebolla', 'B', ini(7) - .05, p_cebolla), ('muerta', 'C', ini(8) - .05, p_muerta), ('dentro', 'B', ini(9) - .05, p_dentro), ('queda', 'B', pal(9, 'y') - .05, p_queda), ('revienta', 'B', ini(10) - .05, p_revienta)]
PLANOS = [(n, e, round(i * FPS), round((_c[k + 1][2] if k + 1 < len(_c) else fin_) * FPS), f) for k, (n, e, i, f) in enumerate(_c)]
p_pasta.t0 = PLANOS[1][2] / FPS; TOTAL = PLANOS[-1][3]
