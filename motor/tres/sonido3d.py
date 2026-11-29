"""Musica y efectos de los largos 3D, generados aqui (sin licencias ni descargas).

La musica la decide el sentimiento de cada escena (`animo`), igual que la luz: cambia de modo, de tempo y de capas, y se
aparta cuando habla la voz. Efectos, pocos y espaciados (norma del canal): un barrido suave solo al cambiar de sitio o de
hora y un golpe grave al entrar en tension o misterio, nunca dos en menos de 4 s. Una escena puede pedir
`"sfx": "golpe" | "pop"` o `"silencio": true` (la musica calla antes de una revelacion).
"""
import json
import os
import wave

import numpy as np

MENOR = [(0, 3, 7), (8, 12, 15), (3, 7, 10), (10, 14, 17)]       # i - VI - III - VII
MAYOR = [(0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12)]        # I - V - vi - IV
# raiz en Hz, progresion, segundos por acorde, y cuanto pesa cada capa
ANIMOS = {
    'neutro':   dict(raiz=110.0, prog=MENOR, compas=2.6, pad=0.55, pulso=0.0, arpegio=0.0, campana=0.0, grave=0.0, k=0.8),
    'alegre':   dict(raiz=130.81, prog=MAYOR, compas=2.14, pad=0.45, pulso=0.22, arpegio=0.26, campana=0.0, grave=0.0, k=1.0),
    'calido':   dict(raiz=116.54, prog=MAYOR, compas=2.86, pad=0.6, pulso=0.0, arpegio=0.14, campana=0.0, grave=0.0, k=0.9),
    'tension':  dict(raiz=98.0, prog=MENOR, compas=2.5, pad=0.35, pulso=0.5, arpegio=0.0, campana=0.0, grave=0.5, k=1.0),
    'misterio': dict(raiz=103.83, prog=MENOR, compas=3.2, pad=0.5, pulso=0.0, arpegio=0.0, campana=0.2, grave=0.25, k=0.9),
    'triste':   dict(raiz=92.5, prog=MENOR, compas=3.6, pad=0.6, pulso=0.0, arpegio=0.0, campana=0.12, grave=0.0, k=0.8),
}


def _nota(f, n, sr, fase=0.0):
    return np.sin(2 * np.pi * f * np.arange(n) / sr + fase).astype(np.float32)


def _env(n, ataque, caida):
    e = np.ones(n, dtype=np.float32)
    a, c = min(n, int(ataque)), min(n, int(caida))
    if a:
        e[:a] = np.linspace(0, 1, a)
    if c:
        e[n - c:] *= np.linspace(1, 0, c)
    return e


def _golpecito(f, dur, caida, sr):
    m = int(dur * sr)
    return _nota(f, m, sr) * np.exp(-np.arange(m) / (caida * sr)).astype(np.float32)


def _pon(out, i0, x, k=1.0):
    m = min(len(x), len(out) - i0)
    if i0 >= 0 and m > 0:
        out[i0:i0 + m] += k * x[:m]


def musica_tramo(animo, dur, sr, semilla=0):
    """Cama musical de un tramo con un solo sentimiento."""
    p = ANIMOS.get(animo, ANIMOS['neutro'])
    rng = np.random.default_rng(semilla)
    n = int(dur * sr)
    out = np.zeros(n, dtype=np.float32)
    t, j = 0.0, 0
    while t < dur - 0.05:
        ac = p['prog'][j % 4]
        i0, ln = int(t * sr), int(min(p['compas'], dur - t) * sr)
        raiz = p['raiz']
        pad = sum(_nota(raiz * 2 ** (st / 12), ln, sr, rng.random() * 6) for st in ac) / 3
        pad += 0.5 * _nota(raiz / 2 * 2 ** (ac[0] / 12), ln, sr)
        trozo = p['pad'] * pad * _env(ln, 0.3 * sr, 0.45 * sr)
        if p['grave']:                                              # nota grave que tiembla despacio: inquieta sin sonar fuerte
            tr = 0.75 + 0.25 * np.sin(2 * np.pi * 5.5 * np.arange(ln) / sr)
            trozo += p['grave'] * 0.5 * (_nota(raiz / 2, ln, sr) + 0.5 * _nota(raiz / 2 * 2 ** (1 / 12), ln, sr)) * tr * _env(ln, 0.4 * sr, 0.4 * sr)
        if p['pulso']:
            doble = animo == 'tension'                              # latido de corazon: dos golpes juntos por tiempo
            for q in range(4):
                p0 = int(q * p['compas'] / 4 * sr)
                _pon(trozo, p0, _golpecito(55.0, 0.2, 0.05, sr), p['pulso'])
                if doble:
                    _pon(trozo, p0 + int(0.2 * sr), _golpecito(50.0, 0.18, 0.045, sr), p['pulso'] * 0.6)
        if p['arpegio']:
            pasos = 8 if animo == 'alegre' else 4
            for q in range(pasos):
                f = raiz * 4 * 2 ** (ac[(q * 2 if animo == 'alegre' else q) % 3] / 12)
                _pon(trozo, int(q * p['compas'] / pasos * sr), _golpecito(f, 0.3, 0.09, sr), p['arpegio'])
        if p['campana'] and j % 2 == 0:                             # una nota aguda suelta de vez en cuando
            f = raiz * 8 * 2 ** (ac[int(rng.integers(0, 3))] / 12)
            _pon(trozo, int(rng.uniform(0.2, 0.6) * ln), _golpecito(f, 1.6, 0.5, sr) + 0.4 * _golpecito(f * 2.01, 1.6, 0.3, sr), p['campana'])
        _pon(out, i0, trozo)
        t += p['compas']
        j += 1
    return out / (np.abs(out).max() or 1) * p['k']


def musica(escenas, total, sr, semilla=0):
    """Une los tramos (escenas seguidas con el mismo sentimiento) con un fundido de medio segundo."""
    n = int(total * sr)
    out = np.zeros(n, dtype=np.float32)
    tramos, t = [], 0.0
    for e in escenas:
        a = e.get('animo', 'neutro')
        if tramos and tramos[-1][0] == a:
            tramos[-1][2] = t + e['dur']
        else:
            tramos.append([a, t, t + e['dur']])
        t += e['dur']
    f = 0.5
    for k, (a, ini, fin) in enumerate(tramos):
        ini2, fin2 = max(0.0, ini - f / 2), min(total, fin + f / 2)
        x = musica_tramo(a, fin2 - ini2, sr, semilla + k)
        x *= _env(len(x), f * sr, f * sr)
        _pon(out, int(ini2 * sr), x)
    return out


def efectos(escenas, total, sr, semilla=1):
    """Pocos y espaciados: barrido al cambiar de sitio u hora, golpe grave al entrar en tension o misterio."""
    rng = np.random.default_rng(semilla)
    out = np.zeros(int(total * sr), dtype=np.float32)
    lw = int(0.5 * sr)
    ruido, k = rng.standard_normal(lw).astype(np.float32), np.linspace(0.01, 0.2, lw)
    woosh, y = np.zeros(lw, dtype=np.float32), 0.0
    for i in range(lw):
        y += k[i] * (ruido[i] - y)
        woosh[i] = y
    woosh *= np.sin(np.linspace(0, np.pi, lw)) ** 2
    woosh /= np.abs(woosh).max() or 1
    golpe = _golpecito(46.0, 0.9, 0.22, sr)
    pop = _golpecito(880.0, 0.09, 0.02, sr)
    t, ultimo, ant = 0.0, -99.0, None
    puestos = []
    for e in escenas:
        pedido = e.get('sfx')
        oscuro = e.get('animo') in ('tension', 'misterio')
        cambia = ant is not None and (e.get('sitio'), e.get('hora')) != (ant.get('sitio'), ant.get('hora'))
        entra = ant is not None and oscuro and ant.get('animo') not in ('tension', 'misterio')
        if pedido == 'pop':
            _pon(out, int(t * sr), pop, 0.4)
            puestos.append((round(t, 2), 'pop'))
        elif pedido == 'golpe' or (entra and t - ultimo >= 4):
            _pon(out, int(t * sr), golpe, 0.9)
            ultimo = t
            puestos.append((round(t, 2), 'golpe'))
        elif cambia and t - ultimo >= 4:
            _pon(out, int(max(0, t - 0.25) * sr), woosh, 0.45)
            ultimo = t
            puestos.append((round(t, 2), 'barrido'))
        ant = e
        t += e['dur']
    return out, puestos


def mezclar(trabajo):
    """voz.wav (si existe) + musica + efectos -> mezcla.wav, con los tiempos de guion.json."""
    with open(os.path.join(trabajo, 'guion.json'), encoding='utf-8') as f:
        g = json.load(f)
    esc = g['escenas']
    total = sum(e['dur'] for e in esc)
    ruta = os.path.join(trabajo, 'voz.wav')
    sr, voz = 44100, np.zeros(0, dtype=np.float32)
    if os.path.exists(ruta):
        with wave.open(ruta, 'rb') as w:
            sr = w.getframerate()
            voz = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32767
            if w.getnchannels() == 2:
                voz = voz.reshape(-1, 2).mean(axis=1)
    n = int(total * sr)
    voz = np.pad(voz, (0, max(0, n - len(voz))))[:n]
    mus = musica(esc, total, sr, semilla=sum(map(ord, g.get('id', ''))) % 97)
    ancho = int(0.3 * sr)
    ven = np.convolve(np.abs(voz), np.ones(ancho) / ancho, mode='same')
    duck = 1.0 - 0.55 * np.clip(ven / (ven.max() or 1) * 4, 0, 1)
    t = 0.0
    for e in esc:                                                   # silencio antes de una revelacion
        if e.get('silencio'):
            a, b = int(max(0, t - 1.2) * sr), int(min(total, t + 0.6) * sr)
            duck[a:b] = 0.0
        t += e['dur']
    fx, puestos = efectos(esc, total, sr)
    con_voz = bool(np.abs(voz).max() > 0)
    mezcla = voz + (0.10 if con_voz else 0.3) * mus * duck + 0.08 * fx
    mezcla = np.clip(mezcla / max(1.0, np.abs(mezcla).max() / 0.95), -1, 1)
    with wave.open(os.path.join(trabajo, 'mezcla.wav'), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((mezcla * 32767).astype(np.int16).tobytes())
    print('sonido:', f'{total:.1f} s,', 'efectos', puestos, flush=True)
    return puestos
