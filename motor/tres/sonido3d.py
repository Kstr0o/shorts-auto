"""Musica y efectos de los largos 3D con la biblioteca de sonido del canal (motor/sonido.py, reglas en lote/sonido.md).

Aqui solo se decide donde va cada cosa a partir del guion:
- la musica sigue el sentimiento de cada escena (`animo`), igual que la luz; una escena puede pedir otra con `"musica"`;
- efectos solo donde pasa algo y espaciados (nunca dos en menos de 4 s): barrido al cambiar de sitio o de hora y golpe al
  entrar en tension o misterio; `"sfx": "golpe" | "pop"` los pide a mano y `"silencio": true` calla la musica antes de
  una revelacion.
"""
import json
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sonido  # noqa: E402

DE_ANIMO = {'neutro': 'curioso', 'alegre': 'jugueton', 'calido': 'calido', 'tension': 'tension', 'misterio': 'misterio', 'triste': 'triste',
            'asombro': 'asombro', 'fiesta': 'animado', 'frio': 'calma', 'terror': 'tension', 'epico': 'epico', 'sueno': 'calma', 'alerta': 'tension'}
OSCUROS = ('tension', 'misterio', 'terror', 'alerta')
HUECO = 4.0


def plan(escenas):
    """Del guion (con `dur` por escena) a los tiempos de musica y efectos."""
    tramos, barridos, golpes, pops, silencios = [], [], [], [], []
    t, ultimo, ant = 0.0, -99.0, None
    for e in escenas:
        animo = e.get('musica') or DE_ANIMO.get(e.get('animo', 'neutro'), 'curioso')
        if animo not in sonido.ANIMOS:
            raise SystemExit(f'musica desconocida: {animo} (vale {", ".join(sonido.ANIMOS)})')
        if not tramos or tramos[-1][1] != animo:
            tramos.append((round(t, 2), animo))
        cambia = ant is not None and (e.get('sitio'), e.get('hora')) != (ant.get('sitio'), ant.get('hora'))
        entra = ant is not None and e.get('animo') in OSCUROS and ant.get('animo') not in OSCUROS
        if e.get('silencio'):
            silencios.append(t)
        if e.get('sfx') == 'pop' or (not e.get('sfx') and (e.get('panel') or e.get('simbolo'))):   # el panel y los simbolos saltan con un pop
            pops.append(round(t, 2))
        elif e.get('sfx') == 'golpe' or (entra and t - ultimo >= HUECO):
            golpes.append(round(t, 2))
            ultimo = t
        elif cambia and t - ultimo >= HUECO:
            barridos.append(round(t, 2))
            ultimo = t
        ant = e
        t += e['dur']
    return dict(tramos=tramos, barridos=barridos, golpes=golpes, pops=pops, silencios=silencios, total=t)


def mezclar(trabajo):
    """voz.wav (si existe) + musica + efectos -> mezcla.wav. Misma mezcla que los largos del Laboratorio."""
    with open(os.path.join(trabajo, 'guion.json'), encoding='utf-8') as f:
        g = json.load(f)
    p = plan(g['escenas'])
    total = p['total']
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
    sem = sonido.semilla(g.get('id', ''))
    mus = sonido.musica(total, sr, p['tramos'], sem)[:n]
    mus = np.pad(mus, (0, n - len(mus)))
    with open(os.path.join(trabajo, 'musica.json'), 'w') as f:
        json.dump(sonido.USADAS, f)
    ancho = int(0.3 * sr)
    ven = np.convolve(np.abs(voz), np.ones(ancho) / ancho, mode='same')
    duck = 1.0 - 0.55 * np.clip(ven / (ven.max() or 1) * 4, 0, 1)
    for c in p['silencios']:
        duck[int(max(0, c - 1.2) * sr):int(min(total, c + 0.6) * sr)] = 0.0
    fx = sonido.efectos(total, sr, p['barridos'], p['golpes'], sem + 1, p['pops'])[:n]
    fx = np.pad(fx, (0, n - len(fx)))
    # musica 20 dB por debajo de la voz (medida solo donde se habla) y aun mas baja mientras suena la voz
    hablada = voz[np.abs(voz) > 0.02]
    nivel = float(np.sqrt(np.mean(hablada ** 2))) if len(hablada) > sr else 0.1
    mezcla = voz + nivel * 10 ** (-20 / 20) / 0.2 * 2.2 * mus * duck + 0.09 * fx
    mezcla = np.clip(mezcla / max(1.0, np.abs(mezcla).max() / 0.95), -1, 1)
    with wave.open(os.path.join(trabajo, 'mezcla.wav'), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((mezcla * 32767).astype(np.int16).tobytes())
    print('sonido:', f'{total:.1f} s', {k: v for k, v in p.items() if k != 'total'}, sonido.USADAS, flush=True)
    return p
