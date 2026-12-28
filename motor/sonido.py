"""Biblioteca de sonido del canal (28/11): musica de fondo por animo y efectos, todo sintetizado aqui con numpy.

28/12: si MUSICA_DIR apunta a las canciones del dueno (repo privado estudio-animacion, carpeta material), la musica sale de ellas;
sin esa carpeta suena la sintetizada de aqui. Lo demas no lleva ni una muestra ni una pista de terceros: cada sonido sale de las formulas de este archivo, asi que es nuestro al 100 %
(sin licencias que anotar, sin Content ID y sin archivos de audio que engorden el repo). El catalogo esta en lote/sonido.md.

  python3 motor/sonido.py                      lista de animos y versiones
  python3 motor/sonido.py muestra salida.wav   un trozo de cada version, seguidos (para escucharlas)

Variedad sin estado: la version de cada tramo sale de un numero del video (su id: lab005 -> 40, lab005_s2 -> 42, lab006 -> 48)
mas las veces que ese animo ha salido ya. Dos videos seguidos empiezan en otra version, dos tramos del mismo animo dentro de un
video no repiten, y volver a renderizar el mismo guion da exactamente el mismo sonido.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

# ---------------------------------------------------------------- piezas
def _onda(f, n, sr, arm=((1, 1.0),), fase=0.0):
    t= np.arange(n) / sr
    y= np.zeros(n, dtype=np.float32)
    for h, a in arm:
        if f * h < sr * 0.45:
            y+= a * np.sin(2 * np.pi * f * h * t + fase * h).astype(np.float32)
    return y


def _cae(n, sr, tau, ataque=0.004):
    t= np.arange(n) / sr
    return (np.minimum(1, t / ataque) * np.exp(-t / tau)).astype(np.float32)


def _banda(n, sr, lo, hi, rng):
    """Ruido solo entre lo y hi Hz (filtrado en frecuencia: sin scipy)."""
    esp= np.fft.rfft(rng.standard_normal(n))
    fr= np.fft.rfftfreq(n, 1 / sr)
    esp[(fr < lo) | (fr > min(hi, sr * 0.48))]= 0
    y= np.fft.irfft(esp, n).astype(np.float32)
    return y / (np.abs(y).max() or 1)


def _hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def _pon(dst, src, i0, g=1.0):
    if i0 < 0:
        src, i0= src[-i0:], 0
    m= min(len(src), len(dst) - i0)
    if m > 0:
        dst[i0:i0 + m]+= g * src[:m]


SUAVE= ((1, 1.0), (2, 0.25), (3, 0.08))
CALIDO= ((1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15), (5, 0.08))
MADERA= ((1, 1.0), (4, 0.3), (10, 0.06))
CAMPANA= ((1, 1.0), (2.76, 0.35), (5.4, 0.15))
CUERDA= ((1, 1.0), (2, 0.6), (3, 0.4), (4, 0.25), (5, 0.18), (6, 0.1), (7, 0.07))

# ---------------------------------------------------------------- versiones
# raiz (midi), acordes (semitonos sobre la raiz + 'm' menor / 'M' mayor), bpm, compases por acorde y capas.
def _v(raiz, prog, bpm, compases, *capas):
    return {'raiz': raiz, 'prog': [(int(p[:-1]), p[-1]) for p in prog.split()], 'bpm': bpm, 'compases': compases, 'capas': capas}


VERSIONES= {
    'curioso': [
        _v(55, '0M 2m 5M 7M', 104, 1, 'pizz', 'bajo', 'aro', 'marimba'),
        _v(48, '0M 9m 5M 7M', 96, 1, 'marimba', 'bajo', 'shaker'),
        _v(58, '0M 5M 2m 7M', 110, 1, 'punteo', 'bajo', 'aro'),
        _v(52, '0m 3M 10M 5M', 100, 1, 'pizz', 'pad', 'reloj'),
        _v(50, '0M 4m 5M 7M', 92, 1, 'piano', 'bajo', 'shaker'),
    ],
    'jugueton': [
        _v(48, '0M 9m 2m 7M', 112, 1, 'punteo', 'bajo', 'palmas', 'shaker'),
        _v(53, '0M 5M 7M 5M', 120, 1, 'pizz', 'bajo', 'aro', 'marimba'),
        _v(55, '0M 2m 7M 0M', 106, 1, 'marimba', 'bajo', 'palmas'),
        _v(50, '0M 7M 5M 7M', 126, 1, 'punteo', 'bajo', 'shaker', 'campana'),
        _v(58, '0M 9m 5M 7M', 100, 1, 'pizz', 'bajo', 'aro', 'campana'),
    ],
    'animado': [
        _v(50, '0M 7M 9m 5M', 118, 1, 'pad', 'bajo', 'bombo', 'palmas', 'arpegio'),
        _v(53, '5M 7M 0M 0M', 124, 1, 'punteo', 'bajo', 'bombo', 'shaker'),
        _v(57, '0M 5M 7M 9m', 112, 1, 'piano', 'bajo', 'bombo', 'palmas'),
        _v(48, '9m 5M 0M 7M', 128, 1, 'marimba', 'bajo', 'bombo', 'shaker', 'palmas'),
    ],
    'calido': [
        _v(53, '0M 9m 5M 7M', 72, 2, 'pad', 'piano'),
        _v(48, '0M 5M 0M 7M', 78, 2, 'marimba', 'pad', 'bajo'),
        _v(56, '5M 0M 9m 7M', 68, 2, 'cuerdas', 'piano', 'campana'),
        _v(50, '0M 4m 5M 0M', 74, 2, 'piano', 'bajo'),
    ],
    'calma': [
        _v(51, '0M 5M 9m 7M', 70, 2, 'pad', 'piano'),
        _v(55, '0M 9m 5M 0M', 64, 2, 'marimba', 'pad'),
        _v(48, '5M 0M 5M 7M', 60, 2, 'cuerdas', 'campana'),
        _v(53, '0M 7M 9m 5M', 66, 2, 'pad', 'arpegio'),
    ],
    'asombro': [
        _v(53, '0M 7M 9m 5M', 80, 2, 'pad', 'arpegio', 'campana'),
        _v(50, '0M 4m 5M 7M', 74, 2, 'pad', 'marimba', 'shaker'),
        _v(57, '5M 0M 9m 7M', 86, 2, 'cuerdas', 'piano', 'arpegio'),
    ],
    'misterio': [
        _v(50, '0m 8M 10M 0m', 72, 2, 'pad', 'pulso', 'campana'),
        _v(53, '0m 5m 8M 7M', 64, 2, 'pad', 'marimba', 'shaker'),
        _v(57, '0m 1M 0m 10m', 80, 2, 'zumbido', 'pianograve', 'campana', 'reloj'),
        _v(55, '0m 3M 8M 5m', 70, 2, 'cuerdas', 'pizz', 'campana'),
        _v(47, '0m 0m 8M 10M', 76, 1, 'pad', 'bajo', 'aro', 'marimba'),
    ],
    'tension': [
        _v(49, '0m 0m 8M 7M', 96, 1, 'pad', 'pulso', 'bombo'),
        _v(50, '0m 1M 0m 1M', 60, 2, 'zumbido', 'latido', 'campana'),
        _v(57, '0m 5m 0m 7M', 120, 1, 'reloj', 'pizz', 'bajo'),
        _v(52, '0m 8M 5m 7M', 108, 1, 'cuerdas', 'pulso', 'aro'),
        _v(54, '0m 0m 10M 8M', 80, 2, 'pianograve', 'pad', 'shaker'),
        _v(55, '0m 8M 3M 7M', 90, 1, 'bajo', 'zumbido', 'marimba', 'bombo'),
    ],
    'epico': [
        _v(48, '0m 8M 3M 10M', 100, 1, 'cuerdas', 'pulso', 'bombo', 'arpegio'),
        _v(50, '0m 10M 8M 7M', 92, 1, 'pad', 'bajo', 'bombo', 'palmas'),
        _v(53, '0m 3M 10M 5m', 110, 1, 'cuerdas', 'pizz', 'bombo', 'shaker'),
    ],
    'triste': [
        _v(57, '0m 8M 3M 10M', 66, 2, 'pad', 'piano'),
        _v(50, '0m 5m 10M 3M', 60, 2, 'pianograve', 'piano', 'cuerdas'),
        _v(54, '0m 8M 5m 7M', 70, 2, 'pad', 'marimba'),
    ],
}
# colores del Laboratorio (campo "ambiente" del guion) -> animo de la musica
DE_AMBIENTE= {'noche': 'curioso', 'alegre': 'jugueton', 'calido': 'calido', 'fiesta': 'animado', 'fresco': 'calma',
              'misterio': 'misterio', 'tension': 'tension'}
VERSIONES['siniestro']= VERSIONES['misterio']   # cancion antigua con voz que da mal rollo: solo escenas de terror con poca locucion
ANIMOS= list(VERSIONES)
TRANSPORTE= [0, -2, 2, -3, 3, 5]


def semilla(ident):
    """lab005_es -> 40, lab005_s2_es -> 42, lab006_es -> 48."""
    nums= [int(x) for x in re.findall(r'\d+', str(ident))]
    if not nums:
        return sum(map(ord, str(ident))) % 997
    return nums[0] * 8 + (nums[1] if len(nums) > 1 else 0)


def _golpe(tipo, sr, rng):
    if tipo == 'bombo':
        n= int(0.3 * sr)
        t= np.arange(n) / sr
        return (np.sin(2 * np.pi * np.cumsum(45 + 100 * np.exp(-t / 0.03)) / sr) * np.exp(-t / 0.16)).astype(np.float32)
    if tipo == 'latido':
        n= int(0.5 * sr)
        t= np.arange(n) / sr
        uno= np.sin(2 * np.pi * np.cumsum(38 + 40 * np.exp(-t / 0.03)) / sr) * np.exp(-t / 0.09)
        y= uno.copy()
        d= int(0.2 * sr)
        y[d:]+= 0.7 * uno[:n - d]
        return y.astype(np.float32)
    if tipo == 'shaker':
        n= int(0.08 * sr)
        return _banda(n, sr, 5000, 12000, rng) * _cae(n, sr, 0.025, 0.008) * 0.5
    if tipo == 'palmas':
        n= int(0.14 * sr)
        t= np.arange(n) / sr
        return _banda(n, sr, 900, 4000, rng) * (np.exp(-t / 0.012) + 0.5 * np.exp(-np.maximum(0, t - 0.012) / 0.05)).astype(np.float32) * 0.6
    if tipo == 'aro':
        n= int(0.08 * sr)
        return _onda(820, n, sr) * _cae(n, sr, 0.012, 0.001) * 0.6 + _banda(n, sr, 1500, 5000, rng) * _cae(n, sr, 0.004, 0.001) * 0.4
    if tipo in ('tic', 'tac'):
        n= int(0.05 * sr)
        return _onda(2300 if tipo == 'tic' else 1750, n, sr) * _cae(n, sr, 0.008, 0.001) * 0.4 + _banda(n, sr, 1500, 6000, rng) * _cae(n, sr, 0.005, 0.001) * 0.5
    return np.zeros(1, dtype=np.float32)


def _tramo(mood, dur, sr, sem, version, transporte=0):
    """Un tramo de musica de `dur` segundos en el animo y la version dados."""
    vs= VERSIONES.get(mood) or VERSIONES['curioso']
    V= vs[version % len(vs)]
    rng= np.random.default_rng(sem)
    n= int((dur + 2.5) * sr)
    out= np.zeros(n, dtype=np.float32)
    tiempo= 60 / V['bpm']
    largo= 4 * tiempo * V['compases']
    fijas, extra= set(V['capas'][:-1]), V['capas'][-1]      # la ultima capa entra y sale: un tramo largo no es un bucle identico
    orden= [int(x) for x in rng.permutation(4)]
    perc= {k: _golpe(k, sr, rng) for k in ('bombo', 'latido', 'shaker', 'palmas', 'aro', 'tic', 'tac')}
    raiz= V['raiz'] + transporte
    for ci, cs in enumerate(np.arange(0, dur, largo)):
        grado, tipo= V['prog'][ci % len(V['prog'])]
        tonos= [raiz + grado + x for x in ((0, 3, 7) if tipo == 'm' else (0, 4, 7))]
        bloque= ci // (len(V['prog']) * 2)                  # cada 8 acordes (~20-40 s) cambia lo que suena
        capas= fijas | ({extra} if bloque % 2 == 0 else set()) | ({'campana'} if bloque % 3 == 2 else set())
        cuatro= tonos + [tonos[0] + 12]
        i0= int(cs * sr)
        ln= int(min(largo + 1.2, dur + 2.0 - cs) * sr)
        if ln <= 0:
            break
        env= np.ones(ln, dtype=np.float32)
        a, c= min(ln // 2, int(min(1.0, largo * 0.3) * sr)), min(ln // 2, int(1.2 * sr))
        env[:a]= np.linspace(0, 1, a)
        env[ln - c:]*= np.linspace(1, 0, c)
        if 'pad' in capas:
            _pon(out, sum(_onda(_hz(m), ln, sr, SUAVE, rng.random() * 6) for m in cuatro) * env, i0, 0.11)
        if 'cuerdas' in capas:
            trem= 0.7 + 0.3 * np.sin(2 * np.pi * 6.5 * np.arange(ln) / sr)
            _pon(out, sum(_onda(_hz(m), ln, sr, CUERDA, rng.random() * 6) for m in tonos) * env * trem, i0, 0.05)
        if 'zumbido' in capas:
            _pon(out, (_onda(_hz(raiz - 12), ln, sr, CALIDO) + _onda(_hz(raiz - 5), ln, sr, CALIDO, 1.0)) * env, i0, 0.07)
        if 'pianograve' in capas:
            for at, m, v in ((0, tonos[0] - 12, 0.5), (2 * tiempo, tonos[2] - 12, 0.3)):
                k= int(3.5 * sr)
                _pon(out, _onda(_hz(m), k, sr, CALIDO) * _cae(k, sr, 1.3), i0 + int(at * sr), 0.3 * v)
        pasos= int(round(largo / (tiempo / 2)))
        for s in range(pasos):
            at= cs + s * tiempo / 2
            if at >= dur:
                break
            p0= int(at * sr)
            fuerte= s % 2 == 0
            if 'bajo' in capas and fuerte:
                k= int(tiempo * 0.95 * sr)
                m= [tonos[0], tonos[2], tonos[0] + 12, tonos[2]][(s // 2) % 4] - 24
                _pon(out, _onda(_hz(m), k, sr, CALIDO) * _cae(k, sr, 0.35), p0, 0.22)
            if 'pulso' in capas:
                k= int(tiempo * 0.5 * sr)
                _pon(out, _onda(_hz(tonos[0] - 12), k, sr, CALIDO) * _cae(k, sr, 0.12), p0, 0.16 if fuerte else 0.1)
            if 'arpegio' in capas:
                for q in range(2):
                    k= int(0.3 * sr)
                    _pon(out, _onda(_hz(cuatro[(s * 2 + q) % 4] + 12), k, sr, SUAVE) * _cae(k, sr, 0.12), p0 + int(q * tiempo / 4 * sr), 0.07)
            if 'marimba' in capas and (fuerte or orden[s % 4] < 2):
                k= int(0.5 * sr)
                _pon(out, _onda(_hz(cuatro[orden[s % 4]] + 12), k, sr, MADERA) * _cae(k, sr, 0.15, 0.002), p0, 0.16 if s % 4 == 0 else 0.11)
            if 'pizz' in capas and s % 4 != 3:
                k= int(0.25 * sr)
                _pon(out, _onda(_hz(cuatro[orden[(s + ci) % 4]] + (12 if s % 2 else 0)), k, sr, CALIDO) * _cae(k, sr, 0.07, 0.002), p0, 0.13 if fuerte else 0.09)
            if 'punteo' in capas:
                k= int(0.35 * sr)
                _pon(out, _onda(_hz([tonos[0], tonos[0] + 12, tonos[2], tonos[0] + 12][s % 4]), k, sr, CUERDA) * _cae(k, sr, 0.11, 0.002), p0, 0.08 if fuerte else 0.055)
            if 'shaker' in capas:
                _pon(out, perc['shaker'], p0, 0.12 if fuerte else 0.2)
        for b in range(int(round(largo / tiempo))):
            at= cs + b * tiempo
            if at >= dur:
                break
            p0= int(at * sr)
            if 'bombo' in capas and b % 2 == 0:
                _pon(out, perc['bombo'], p0, 0.4)
            if 'palmas' in capas and b % 2 == 1:
                _pon(out, perc['palmas'], p0, 0.16)
            if 'aro' in capas and b % 2 == 1:
                _pon(out, perc['aro'], p0, 0.16)
            if 'latido' in capas and b % 2 == 0:
                _pon(out, perc['latido'], p0, 0.5)
            if 'reloj' in capas:
                _pon(out, perc['tac' if b % 2 else 'tic'], p0, 0.14)
            if 'piano' in capas and rng.random() < (0.6 if b % 2 == 0 else 0.3):
                k= int(2.5 * sr)
                m= int(rng.choice(tonos)) + 12 + (12 if rng.random() < 0.3 else 0)
                _pon(out, _onda(_hz(m), k, sr, CALIDO) * _cae(k, sr, 0.7), p0, 0.09 + 0.05 * rng.random())
        if 'campana' in capas and rng.random() < 0.7:
            k= int(2.5 * sr)
            _pon(out, _onda(_hz(tonos[int(rng.integers(0, 3))] + 24), k, sr, CAMPANA) * _cae(k, sr, 0.8, 0.002), i0 + int(tiempo * int(rng.integers(0, 3)) * sr), 0.05)
    # eco corto para que no suene seco
    d= int(0.75 * tiempo * sr)
    if 0 < d < n:
        out[d:]+= 0.22 * out[:n - d].copy()
    return out


# ---------------------------------------------------------------- canciones y efectos del dueno (28/12)
DIR= os.environ.get('MUSICA_DIR', '')
CATALOGO= json.load(open(os.path.join(DIR, 'catalogo.json'), encoding='utf-8'))['musica'] if os.path.exists(os.path.join(DIR, 'catalogo.json')) else {}
EFECTOS_DUENO= ('bruh', 'caja', 'incomodo', 'fuera', 'nivel', 'foto')
MEMES= ('gato_triste', 'gato_habla', 'gato_agobiado', 'gato_pop', 'gato_mira', 'emo_risa', 'emo_facepalm', 'emo_sospecha', 'emo_trauma')
USADAS= []      # canciones del ultimo video (ids del catalogo privado), para saber cual quitar si YouTube reclama


def _leer(ruta, sr):
    r= subprocess.run(['ffmpeg', '-v', 'error', '-i', ruta, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32)


def _cancion(mood, dur, sr, sem, k):
    """Trozo de `dur` segundos de una cancion de ese animo (None = no hay). Con "baja": true en el catalogo no se usa."""
    ids= [i for i, c in CATALOGO.items() if mood in c['animos'] and not c.get('baja')]
    if not ids:
        return None
    ident= ids[(sem // 8 + sem % 8 + k) % len(ids)]
    if USADAS[-1:] == [ident]:                          # dos animos seguidos que caen en la misma cancion
        ident= ids[(ids.index(ident) + 1) % len(ids)]
    y= _leer(os.path.join(DIR, 'musica', ident + '.opus'), sr)
    USADAS.append(ident)
    n, f= int(dur * sr), int(sr)
    out= np.zeros(n, dtype=np.float32)
    bucle= y.copy()
    bucle[:f]*= np.linspace(0, 1, f)
    bucle[-f:]*= np.linspace(1, 0, f)
    for i0 in range(0, n, len(y) - f):                  # si el tramo es mas largo que la cancion, vuelve a empezar fundida
        _pon(out, bucle if i0 else np.concatenate([y[:f], bucle[f:]]), i0)
    return out


def _sin_popurri(tramos, total):
    """Con canciones de verdad: un video de menos de 3 min lleva una sola y un largo cambia como mucho cada minuto.
    Cada bloque lleva el animo que mas dura dentro de el."""
    bloques, dura, t0= [], {}, 0.0
    for (t, m), fin in zip(tramos, [t for t, _ in tramos[1:]] + [total]):
        dura[m]= dura.get(m, 0) + fin - t
        if fin == total or (total >= 180 and fin - t0 >= 60):
            m= max(dura, key=dura.get)
            if not bloques or bloques[-1][1] != m:
                bloques.append((t0, m))
            dura, t0= {}, fin
    return bloques


def musica(total, sr, tramos, sem=0):
    """Musica de todo el video. tramos: [(segundo donde empieza, animo)]; se funden entre si durante 1,5 s."""
    n= int(total * sr)
    out= np.zeros(n, dtype=np.float32)
    tramos= sorted((max(0.0, float(t)), m) for t, m in tramos if t < total) or [(0.0, 'curioso')]
    tramos[0]= (0.0, tramos[0][1])
    USADAS.clear()
    if CATALOGO:
        tramos= _sin_popurri(tramos, total)
    veces= {}
    for i, (t0, mood) in enumerate(tramos):
        t1= tramos[i + 1][0] if i + 1 < len(tramos) else total
        if t1 - t0 < 1.0:
            continue
        if mood not in VERSIONES:
            mood= 'curioso'
        k= veces.get(mood, 0)
        veces[mood]= k + 1
        y= _cancion(mood, t1 - t0 + 1.5, sr, sem, k)
        if y is None:
            y= _tramo(mood, t1 - t0 + 1.5, sr, sem * 131 + i, sem + k, TRANSPORTE[(sem // 3 + i) % len(TRANSPORTE)])
        y= y[:int((t1 - t0 + 1.5) * sr)]
        f= min(len(y) // 2, int(1.5 * sr))
        f0= f if i else int(0.2 * sr)                       # el video arranca con la musica ya arriba (gancho), sin subida lenta
        y[:f0]*= np.sin(np.linspace(0, np.pi / 2, f0)) ** 2
        y[len(y) - f:]*= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
        y/= (np.sqrt(np.mean(y ** 2)) or 1) * 8           # todos los tramos al mismo volumen medio
        _pon(out, y, int((t0 - (0.75 if i else 0)) * sr))
    # hueco en la zona de la voz (1,2-3,5 kHz, -5 dB): se entiende mejor sin tener que bajar mas la musica
    esp= np.fft.rfft(out)
    fr= np.fft.rfftfreq(len(out), 1 / sr)
    esp[(fr > 1200) & (fr < 3500)]*= 0.56
    out= np.fft.irfft(esp, len(out)).astype(np.float32)
    # volumen medio fijo (la mezcla la baja y la aparta de la voz); las canciones del dueno, 5 dB mas: quedan ~15 dB bajo la voz y se oyen
    out*= (0.36 if USADAS else 0.2) / (np.sqrt(np.mean(out ** 2)) or 1)
    return np.clip(out, -1.5, 1.5)


# ---------------------------------------------------------------- efectos
def _barrido(tipo, sr, rng, tono=1.0):
    """Barridos de aire para los cambios de escena: bandas de ruido que entran una detras de otra."""
    dur= {'sube': 0.34, 'baja': 0.42, 'corto': 0.16, 'aire': 0.5, 'doble': 0.4}[tipo]
    n= int(dur * sr)
    u= np.linspace(0, 1, n)
    bandas= [(250, 600), (600, 1400), (1400, 3200), (3200, 7000)]
    y= np.zeros(n, dtype=np.float32)
    for j, (lo, hi) in enumerate(bandas):
        c= {'sube': 0.2 + 0.2 * j, 'baja': 0.8 - 0.2 * j, 'corto': 0.35 + 0.1 * j, 'aire': 0.5, 'doble': 0.25 + 0.15 * j}[tipo]
        ancho= 0.22 if tipo != 'aire' else 0.3
        env= np.exp(-((u - c) / ancho) ** 2)
        if tipo == 'doble':
            env+= 0.7 * np.exp(-((u - c - 0.4) / 0.15) ** 2)
        if tipo == 'aire' and j in (0, 3):
            env*= 0.4
        y+= _banda(n, sr, lo * tono, hi * tono, rng) * env.astype(np.float32)
    y*= np.sin(np.pi * u) ** 0.8
    return y / (np.abs(y).max() or 1)


def _impacto(tipo, sr, rng, tono=1.0):
    """Golpes para el arranque de un capitulo."""
    if tipo == 'grave':
        n= int(0.6 * sr)
        return _onda(48 * tono, n, sr) * _cae(n, sr, 0.16)
    if tipo == 'caida':
        n= int(1.0 * sr)
        t= np.arange(n) / sr
        return (np.sin(2 * np.pi * np.cumsum((34 + 90 * np.exp(-t / 0.2)) * tono) / sr) * np.exp(-t / 0.4)).astype(np.float32)
    if tipo == 'tambor':
        n= int(0.7 * sr)
        y= np.zeros(n, dtype=np.float32)
        for at, g in ((0, 0.7), (0.16, 1.0)):
            k= int(0.4 * sr)
            _pon(y, _onda(70 * tono, k, sr, ((1, 1), (1.6, 0.4))) * _cae(k, sr, 0.12, 0.002) + _banda(k, sr, 200, 900, rng) * _cae(k, sr, 0.03, 0.002) * 0.4, int(at * sr), g)
        return y
    if tipo == 'piano':
        n= int(1.8 * sr)
        return sum(_onda(_hz(m) * tono, n, sr, CALIDO) for m in (28, 35, 40)) * _cae(n, sr, 0.7) / 3
    if tipo == 'campana':
        n= int(1.6 * sr)
        return (_onda(196 * tono, n, sr, CAMPANA) * _cae(n, sr, 0.6, 0.002) + _onda(49 * tono, n, sr) * _cae(n, sr, 0.25)) * 0.7
    n= int(0.9 * sr)                                                   # 'aspira': sube y golpea
    u= np.linspace(0, 1, n)
    y= _banda(n, sr, 2500, 9000, rng) * (u ** 3).astype(np.float32) * 0.5
    k= int(0.4 * sr)
    y2= np.zeros(n + k, dtype=np.float32)
    y2[:n]= y
    _pon(y2, _onda(52 * tono, k, sr) * _cae(k, sr, 0.14), n - int(0.02 * sr))
    return y2


def _toque(tipo, sr, rng, tono=1.0):
    """Toques cortos para cuando aparece un texto o una cifra."""
    if tipo == 'pop':
        n= int(0.09 * sr)
        return _onda(880 * tono, n, sr) * _cae(n, sr, 0.02, 0.001)
    if tipo == 'burbuja':
        n= int(0.14 * sr)
        t= np.arange(n) / sr
        return (np.sin(2 * np.pi * np.cumsum(260 * tono * (1 + 2.2 * (t / 0.14) ** 2)) / sr) * np.sin(np.pi * t / 0.14) ** 0.6 * np.exp(-t / 0.06)).astype(np.float32)
    if tipo == 'madera':
        n= int(0.16 * sr)
        return _onda(780 * tono, n, sr, ((1, 1), (2, 0.4))) * _cae(n, sr, 0.03, 0.001)
    if tipo == 'clic':
        n= int(0.05 * sr)
        return _banda(n, sr, 1500, 6000, rng) * _cae(n, sr, 0.004, 0.001) + _onda(1800 * tono, n, sr) * _cae(n, sr, 0.006, 0.001) * 0.5
    if tipo == 'gota':
        n= int(0.12 * sr)
        t= np.arange(n) / sr
        return (np.sin(2 * np.pi * np.cumsum(1500 * tono * np.exp(-t / 0.05) + 400) / sr) * np.exp(-t / 0.035)).astype(np.float32)
    if tipo == 'dos':                                                  # dos notas que suben (dato nuevo)
        n= int(0.4 * sr)
        y= np.zeros(n, dtype=np.float32)
        for j, m in enumerate((76, 81)):
            k= n - int(j * 0.11 * sr)
            _pon(y, _onda(_hz(m) * tono, k, sr, SUAVE) * _cae(k, sr, 0.14, 0.002), int(j * 0.11 * sr), 0.8)
        return y
    n= int(0.7 * sr)                                                   # 'ding'
    return _onda(1046 * tono, n, sr, CAMPANA) * _cae(n, sr, 0.3, 0.002) * 0.8


BARRIDOS= ['sube', 'corto', 'aire', 'baja', 'doble']
IMPACTOS= ['grave', 'caida', 'tambor', 'aspira', 'piano', 'campana']
TOQUES= ['pop', 'burbuja', 'madera', 'clic', 'gota', 'dos', 'ding']


def efectos(total, sr, cortes, capitulos, sem=1, pops=(), suaves=()):
    """Barrido en cada cambio de escena, golpe al empezar cada capitulo y toque cuando aparece un texto o una cifra.
    Cada video usa una "paleta" (2 barridos, 2 golpes y 3 toques de los de arriba, segun su numero) y los va alternando
    con otro tono cada vez: dentro de un video suena coherente y de un video a otro cambia."""
    rng= np.random.default_rng(sem)
    out= np.zeros(int(total * sr), dtype=np.float32)

    def paleta(lista, cuantos, salto):
        return [lista[(sem * salto + j * (len(lista) // cuantos or 1)) % len(lista)] for j in range(cuantos)]
    pb, pi, pt= paleta(BARRIDOS, 2, 1), paleta(IMPACTOS, 2, 1), paleta(TOQUES, 3, 1)
    # barrido fuerte solo donde cambia el sitio o el ambiente (cortes); en el resto de cambios de escena (suaves), uno flojo
    # cada dos: un efecto en cada corte cansa y deja de significar algo
    for k, c in enumerate(cortes):
        y= _barrido(pb[k % 2 if k % 5 else 0], sr, rng, 0.85 + 0.3 * rng.random())
        _pon(out, y, int(c * sr) - len(y) // 2, 0.5)
    for k, c in enumerate(suaves):
        if k % 2 == 0:
            y= _barrido('corto' if k % 4 else 'aire', sr, rng, 0.9 + 0.3 * rng.random())
            _pon(out, y, int(c * sr) - len(y) // 2, 0.22)
    for k, c in enumerate(capitulos):
        _pon(out, _impacto(pi[k % 2], sr, rng, 0.92 + 0.16 * rng.random()), int(c * sr), 0.9)
    ult= None
    for k, c in enumerate(sorted(pops)):
        tipo= pt[k % 3]
        if tipo == ult:
            tipo= pt[(k + 1) % 3]
        ult= tipo
        _pon(out, _toque(tipo, sr, rng, 0.9 + 0.25 * rng.random()), int(c * sr), 0.35)
    return out


# ---------------------------------------------------------------- mezcla para los Shorts
DE_TONO= {'misterio': 'misterio', 'humor': 'jugueton', 'energia': 'animado', 'drama': 'tension'}   # campo "tono_voz" del episodio


def mezclar_short(voz, sr, cortes, ident, animo='curioso', golpes=(), sube_db=0):
    """Voz de un Short + cama de musica + barridos flojos en los cambios de escena. Devuelve el audio mezclado.
    La voz manda: musica 20 dB por debajo mientras se habla. A partir del 55 % del video entra otra version del mismo animo
    (un Short de 40-60 s con un solo bucle se hace plano). cortes: segundos donde empieza cada escena (sin la primera).
    golpes: [(segundo, nombre)] de EFECTOS_DUENO. sube_db: dB de mas para las canciones del dueno."""
    n= len(voz)
    total= n / sr
    sem= semilla(ident)
    tramos= [(0.0, animo)]
    medio= [c for c in cortes if 0.5 * total < c < 0.75 * total]
    if total > 30 and medio:
        tramos.append((medio[0], animo))
    mus= musica(total, sr, tramos, sem)[:n]
    mus= np.pad(mus, (0, n - len(mus)))
    if USADAS:
        mus*= 10 ** (sube_db / 20)
    v= np.abs(voz)
    k= int(0.3 * sr)
    ven= np.convolve(v, np.ones(k) / k, mode='same')
    duck= 1.0 - 0.55 * np.clip(ven / (ven.max() or 1) * 4, 0, 1)
    hablada= voz[v > 0.02]
    nivel= float(np.sqrt(np.mean(hablada ** 2))) if len(hablada) > sr else 0.1
    fx= efectos(total, sr, [], [], sem + 1, (), cortes)[:n]
    fx= np.pad(fx, (0, n - len(fx)))
    for t, nombre in golpes:
        if CATALOGO:
            y= _leer(os.path.join(DIR, 'efectos', nombre + '.opus'), sr)
            _pon(fx, y / (np.abs(y).max() or 1), int(t * sr), 2.5)
    f= min(n, int(0.5 * sr))
    mus[n - f:]*= np.linspace(1, 0, f)
    mezcla= voz + nivel * 10 ** (-20 / 20) / 0.2 * 2.2 * mus * duck + nivel * 0.9 * fx
    return np.clip(mezcla / max(1.0, np.abs(mezcla).max() / 0.97), -1, 1).astype(np.float32)


# ---------------------------------------------------------------- escuchar
def _muestra(ruta, sr=32000, seg=7.0):
    import wave
    trozos= []
    for mood, vs in VERSIONES.items():
        for j in range(len(vs)):
            y= _tramo(mood, seg, sr, j, j)[:int(seg * sr)]
            f= int(0.4 * sr)
            y[:f]*= np.linspace(0, 1, f)
            y[-f:]*= np.linspace(1, 0, f)
            trozos.append(y / (np.abs(y).max() or 1) * 0.8)
            trozos.append(np.zeros(int(0.4 * sr), dtype=np.float32))
    a= np.concatenate(trozos)
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((a * 32767).astype(np.int16).tobytes())
    print(ruta, round(len(a) / sr), 's')


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'muestra':
        _muestra(sys.argv[2])
    else:
        for mood, vs in VERSIONES.items():
            for j, v in enumerate(vs):
                print(f'{mood:9s} v{j}  {v["bpm"]:3d} bpm  {" ".join(v["capas"])}')
        print(len(BARRIDOS), 'barridos:', *BARRIDOS, '|', len(IMPACTOS), 'golpes:', *IMPACTOS, '|', len(TOQUES), 'toques:', *TOQUES)
