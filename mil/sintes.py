# Instrumentos, efectos y mezcla de todos los episodios, hechos aqui (sin muestras de nadie). Cada episodio pone lo suyo en su sonido.py y acaba con mezcla().
import json, os, numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); CASO = os.environ.get('MIL') or open(AQ + '/caso.txt').read().strip(); DC = f'{AQ}/{CASO}'; V = DC + '/voz/'; T = json.load(open(V + 'tiempos.json', encoding='utf-8')); B = json.load(open(V + 'planos.json')); R = 48000; rng = np.random.default_rng(11)
I = lambda k: T[k]['ini']; F = lambda k: T[k]['fin']; W = lambda k, n: T[k]['pal'][n][0]; A = lambda p: B[p][0]; Z = lambda p: B[p][1]; FIN = max(b for a, b in B.values()); N = int(FIN*R); BUS = {k: np.zeros((N, 2)) for k in ('voz', 'musica', 'efectos')}
def fil(x, a=None, b=None, p=2):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1/R) + 1e-9; g = np.ones_like(f)
    if a: g /= np.sqrt(1 + (a/f)**(2*p))
    if b: g /= np.sqrt(1 + (f/b)**(2*p))
    return np.fft.irfft(X*(g[:, None] if x.ndim > 1 else g), len(x), axis=0)
def pon(t, x, db=0., pan=0., bus='efectos'):
    M = BUS[bus]; i = int(t*R); x = np.asarray(x); pan = np.clip(pan, -1, 1); x = np.stack([x*np.cos((pan+1)*np.pi/4), x*np.sin((pan+1)*np.pi/4)], 1)*1.414 if x.ndim == 1 else x; a, b = max(0, i), min(N, i+len(x))
    if b > a: M[a:b] += x[a-i:b-i]*10**(db/20)
ej = lambda d: np.arange(int(d*R))/R; ruido = lambda d: rng.standard_normal(int(d*R)); env = lambda t, a, k: np.minimum(1, t/a)*np.exp(-t*k); nota = lambda m: 440*2**((m-69)/12)
def borde(x, a=.02, b=.05): n, m = int(a*R), int(b*R); x = np.array(x, float); s = (slice(None), None) if x.ndim > 1 else slice(None); x[:n] *= np.linspace(0, 1, n)[s]; x[-m:] *= np.linspace(1, 0, m)[s]; return x
def eco(x, d, dec, br=5000): t = ej(d); h = fil(ruido(d), 250, br)*np.exp(-t*dec); h /= np.sqrt((h**2).sum()); n = len(x)+len(h); return np.fft.irfft(np.fft.rfft(x, n)*np.fft.rfft(h, n), n)
def lee(n): a, sr = sf.read(V + n + '.flac'); a = np.interp(np.arange(0, len(a), sr/R), np.arange(len(a)), a); z = np.where(np.abs(a) > .03)[0]; return a[z[0]:z[-1]]
def tono(x, k): return np.interp(np.arange(0, len(x)-1, k), np.arange(len(x)), x)       # mas agudo y rapido (k > 1) o mas grave
# ---------- voces
v, _ = sf.read(V + 'voz.flac'); v = np.pad(v, (0, max(0, N-len(v))))[:N]; pon(0, v, 0, 0, 'voz')
def masa(nombres, d, n, sube=.05, baja=.25, k=(.86, 1.22), mono=False):       # muchas voces a la vez a partir de unas pocas
    X = [lee(q) for q in nombres]; X = [x/np.sqrt((x[np.abs(x) > .02]**2).mean()) for x in X]; m = int(d*R); O = np.zeros((m, 2))
    for i in range(n):
        x = tono(X[i % len(X)], rng.uniform(*k)); l = min(len(x), int(rng.uniform(.5, 1.6)*R)); s = rng.integers(0, max(1, len(x)-l)); x = borde(x[s:s+l], .03, .12); p = rng.uniform(-.9, .9); g = rng.uniform(.35, 1.)
        a = rng.integers(-l//2, m) if i > n//3 else rng.integers(0, max(1, int(.06*R))); j0, j1 = max(0, a), min(m, a+l)
        if j1 > j0: O[j0:j1] += np.outer(x[j0-a:j1-a]*g, (np.cos((p+1)*np.pi/4), np.sin((p+1)*np.pi/4)))
    O = O/np.sqrt((O**2).mean())*.1; r = np.stack([eco(O[:, c], .7, 6)[:m] for c in (0, 1)], 1); return borde(O*.8 + r*.45, sube, baja)
# ---------- efectos
def golpe(f, d, k, ru=.5, br=1800): t = ej(d); x = np.sin(2*np.pi*(f*t + f*.6*(1-np.exp(-t*30))/30))*np.exp(-t*k) + ru*fil(ruido(d), 120, br)*env(t, .001, k*3.2); return np.tanh(x*1.6)
def aire(d, a, b, sube=.5): t = ej(d)/d; x = fil(ruido(d), a, b); return x/x.std()*.2*np.where(t < sube, (t/sube)**2, ((1-t)/(1-sube))**1.5)
def muelle(f=300, d=.4, k=9): t = ej(d); return np.sin(2*np.pi*(f*t + 28*np.sin(2*np.pi*13*t)*np.exp(-t*6)/13))*np.exp(-t*k)*.6
def pop(f=520, d=.09): t = ej(d); return np.sin(2*np.pi*(f*t + f*3.2*t*t/d*.5))*env(t, .003, 26)
def plaf(): return fil(ruido(.22), 200, 2600)*env(ej(.22), .002, 22)*.9 + golpe(130, .22, 22, .2)
def crujido(d=.16): x = np.zeros(int(d*R)); [x.__setitem__(slice(i, i+240), x[i:i+240] + rng.uniform(.3, 1)*rng.standard_normal(240)*np.exp(-np.arange(240)/50)) for i in rng.integers(0, len(x)-240, 26)]; return fil(x, 900, 7000)*np.linspace(1, .3, len(x))
def tecla(): return fil(ruido(.03), 1500, 6500)*env(ej(.03), .0008, 200)
def trueno(d, a=30, b=170): x = fil(ruido(d), a, b); return x/x.std()*.25
def goma(d=.3, f=420): t = ej(d); s = np.sin(2*np.pi*np.cumsum(f + 90*np.sin(2*np.pi*7*t) + 160*t)/R); return fil(np.tanh(3*s)*.3 + .1*ruido(d), 300, 2600)*np.sin(np.pi*t/d)**1.5
grillo = lambda: np.concatenate([np.sin(2*np.pi*4300*ej(.022))*np.sin(np.pi*ej(.022)/.022) if i % 2 == 0 else np.zeros(int(.016*R)) for i in range(7)])
# ---------- instrumentos y secuenciador
def marimba(m, d=.5): f = nota(m); t = ej(d); return (np.sin(2*np.pi*f*t)*np.exp(-t*8) + .35*np.sin(2*np.pi*4*f*t)*np.exp(-t*26) + .12*np.sin(2*np.pi*10*f*t)*np.exp(-t*60))*np.minimum(1, t/.002)
def pizz(m, d=.4): f = nota(m); t = ej(d); return fil(sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(7+4*h))/h for h in range(1, 7)), 60, 4200)*np.minimum(1, t/.003)
def sierra(m, d, br=1400, de=.004): f = nota(m); t = ej(d); return borde(fil(sum(2*((f*(1+q)*t + rng.random()) % 1) - 1 for q in (-de, 0, de))/3, 40, br), min(.02, d/4), min(.08, d/3))
def metal(m, d, br=2600): x = sierra(m, d, br, .006); t = ej(d); return x*(np.minimum(1, t/.03)*(.75 + .25*np.exp(-t*6)))
def cuerdas(ms, d, br=1500): x = np.stack([sum(sierra(m, d, br, .005 + .001*c) for m in ms)/len(ms) for c in (0, 1)], 1); return borde(x, min(.12, d/3), min(.25, d/3))
def coro(ms, d): t = ej(d); x = sum(sum(np.sin(2*np.pi*nota(m)*h*t*(1 + q) + 2.5*np.sin(2*np.pi*5.2*t + q*900)*.12*h + rng.random()*6)*g for h, g in ((1, 1), (2, .55), (3, .32), (4, .1))) for m in ms for q in (-.003, .003)); return borde(x/len(ms)/3, .10, .35)
bombo = lambda: golpe(54, .28, 13, .25, 1200); caja_ = lambda: fil(ruido(.18), 350, 7500)*env(ej(.18), .001, 24)*.8 + golpe(185, .18, 28, .1)*.5; plato = lambda k=70: fil(ruido(.07), 6500, 15000)*env(ej(.07), .001, k); palma = lambda: sum(np.pad(fil(ruido(.09), 900, 4200)*env(ej(.09), .001, 45), (round(o*R), round((.03-o)*R))) for o in (0, .012, .024))*.6; timbal = lambda f=72: golpe(f, .5, 7, .35, 900)
def sec(t0, t1, paso, pistas, db=0.):       # pistas: (funcion(nota) -> sonido, lista de notas o None, volumen, pan)
    for g, L, vol, pan in pistas:
        i = 0
        while t0 + i*paso < t1 - .02:
            m = L[i % len(L)]
            if m is not None: x = np.asarray(g(m) if m is not True else g()); l = int((t1 - t0 - i*paso)*R); pon(t0 + i*paso, borde(x[:l], .001, .02) if len(x) > l > 2000 else x[:max(l, 0)], db + vol, pan, 'musica')
            i += 1
_ = None; X = True; NEG = 60/138       # negra
# ---------- lo que se repite en todos los duelos
def campana(m, d=1.4): f = nota(m); t = ej(d); return sum(g*np.sin(2*np.pi*f*h*t)*np.exp(-t*k) for h, g, k in ((1, 1, 2.2), (2.0, .6, 3), (2.76, .45, 4), (5.4, .25, 7), (8.9, .12, 12)))*np.minimum(1, t/.002)*.5
def cae(d, a=1500, b=420): t = ej(d); return np.sin(2*np.pi*np.cumsum(a + (b - a)*(t/d)**1.3)/R)*np.sin(np.pi*np.minimum(1, t/d*1.02 + .02))**.4*.5       # silbido de algo que cae
def triunfo(t, tono_=0):
    for q, d, ms in ((0, .13, (60, 64, 67)), (.15, .13, (60, 64, 67)), (.30, .62, (65, 69, 72))): [pon(t + q, metal(m + tono_, d + .08, 3200), -17, p, 'musica') for m, p in zip(ms, (-.4, 0, .4))]; pon(t + q, bombo(), -9, 0, 'musica'); pon(t + q, caja_(), -15, 0, 'musica')
def confeti(t): pon(t, pop(300, .12), -5); pon(t, fil(ruido(.3), 1500, 9000)*env(ej(.3), .001, 14), -14)
def pasos(a, b, n, db=-18): [pon(rng.uniform(a, b), fil(golpe(rng.uniform(90, 170), .07, 55, .9, 2600), 90), db, rng.uniform(-.9, .9)) for _k in range(int((b-a)*n))]
def gritos(q, g): return [n for n in (f'guion_{q}_g{g}_{k}' for k in ('00', '01', '10', '11', '20', '21')) if os.path.exists(V + n + '.flac')]
def mezcla():       # la musica y el griterio se apartan de principio a fin de cada frase, y los finales flojos de la voz se levantan
    g = np.zeros(N)
    for f in T: g[max(0, int((f['ini'] - .06)*R)):int((f['fin'] + .03)*R)] = 1.
    g = np.convolve(g, np.ones(2400)/2400, 'same')[:, None]; e = np.sqrt(np.convolve(v**2, np.ones(2400)/2400, 'same')); k = np.where(e > .006, np.clip((.09/np.maximum(e, .006))**.55, 1, 2.6), 1.); k = np.convolve(k, np.ones(2400)/2400, 'same')[:, None]; vo = BUS['voz']*k; r = np.stack([eco(vo[:, 0], .35, 14)[:N]]*2, 1); vz = fil(vo, 85, None); M = vz*1.25 + r*.05 + BUS['musica']*.85*(1 - .70*g) + BUS['efectos']*.72*(1 - .90*g); pico = np.abs(M).max(); M = np.tanh(M*1.35)/1.12; k = int(.003*R); M[:k] *= np.linspace(.3, 1, k)[:, None]; M[-k:] *= np.linspace(1, .3, k)[:, None]
    sf.write(V + 'mezcla.flac', M, R); print('mezcla', round(FIN, 2), 's, pico antes', round(pico, 2))
