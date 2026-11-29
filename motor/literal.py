"""Comprueba (sin IA) que cada escena de un Short 'Y si' DIBUJA lo que dice su frase (pedido del dueno 29/11).

Uso: python3 motor/literal.py episodios/ysiNNN.json [...]
Avisa cuando:
  - la escena no trae "dibujo" (una linea con lo que se ve: quien, que hace, con que objeto y que consecuencia);
  - la escena no pasa en ningun sitio (falta la capa "escenario" y se queda el fondo azul liso);
  - la escena solo tiene decorado o rotulos (mesa, sirena, cartel, chip, texto...) y nada que haga la accion;
  - la frase nombra algo concreto (mano, fuego, sarten, comer, tobillo...) y la escena no tiene nada que lo muestre.
Sale con codigo 1 si hay avisos.
"""
import json
import re
import sys
import unicodedata

DECORADO= {'mesa', 'sirena', 'hud', 'cartel', 'texto', 'chip', 'polvo', 'lluvia', 'ciudad', 'cuadricula', 'luces', 'bocadillo',
           'interrogacion', 'cruz', 'flecha', 'encuesta', 'suelo', 'nube', 'muro'}

# piezas que ya son un sitio completo (o un fondo propio del tema: espacio, mar, mapa tecnico...)
SITIOS= {'escenario', 'planeta', 'sol', 'mar', 'paisaje', 'sala', 'celda', 'ciudad', 'cuadricula', 'carretera', 'calzada', 'luna'}

# palabra de la frase -> alguna de estas cosas tiene que estar en la escena (tipo de pieza, pose 'brazo', 'herida' o emoji de 'objeto'/'lleva')
PISTAS= [
    (r'\bmano', {'herida:mano', 'brazo:mira_mano', 'brazo:agarra', 'brazo:frente', 'brazo:saluda', 'brazo:apunta'}),
    (r'fuego|quema|llama|incendi|\bfire|burn|flame', {'fuego', 'cocina', 'herida:mano', '🔥'}),
    (r'sart[eé]n|cocina|fog[oó]n|\bpan\b|stove', {'cocina', '🍳'}),
    (r'ampolla|blister', {'herida:mano'}),
    (r'tobillo|pierna|cojea|ankle|\bleg\b|limp', {'herida:tobillo', '🦴'}),
    (r'lengua|tongue', {'herida:lengua'}),
    (r'com(e|es|er|iendo)\b|desayun|cena|mastic|\beat|breakfast|chew', {'brazo:boca', 'lleva', 'objeto'}),
    (r'huel|\bolor|olfato|\bsmell', {'olor'}),
    (r'nervio|se[nñ]al|nerve|signal', {'senal'}),
    (r'cerebro|brain', {'cuerpo', '🧠'}),
    (r'coraz[oó]n|heart', {'cuerpo', '❤️', '🫀'}),
    (r'dolor|duele|pain|hurt', {'golpe', 'herida:mano', 'herida:tobillo', 'herida:lengua', 'brazo:cabeza', 'brazo:tripa', 'senal'}),
    (r'm[oó]vil|tel[eé]fono|\bphone', {'movil', 'movilcara', '📱'}),
    (r'agua|beb[eo]|water|drink', {'vaso', 'gota', 'mar', '💧', '🥤'}),
    (r'dorm|sue[nñ]o|sleep', {'💤', '🛏️', 'luna'}),
]


def _norm(s):
    return ''.join(ch for ch in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(ch) != 'Mn')


def _txt(v, idi):
    return v.get(idi, '') if isinstance(v, dict) else str(v or '')


def _cosas(capas):
    s= set()
    for c in capas:
        t= c.get('t')
        s.add(t)
        for k in ('brazo', 'herida'):
            if c.get(k):
                s.add(f'{k}:{c[k]}')
        if c.get('lleva'):
            s.update({'lleva', str(c['lleva'])})
        if t == 'objeto':
            s.add(str(c.get('e', c.get('texto', ''))))
        if t == 'cuerpo':
            s.update(c.get('organos', []))
    return s


def avisos(ep):
    out= []
    for i, esc in enumerate(ep.get('escenas', [])):
        capas= esc.get('capas', [])
        cosas= _cosas(capas)
        frase= _txt(esc.get('texto', ''), 'es') + ' ' + _txt(esc.get('texto', ''), 'en')
        if not str(esc.get('dibujo', '')).strip():
            out.append(f'escena {i + 1}: falta "dibujo" (que se ve: quien, que hace, con que, que le pasa)')
        if not (cosas & SITIOS):
            out.append(f'escena {i + 1}: falta el sitio (primera capa {{"t": "escenario", "lugar": ..., "hora": ...}}); nada de fondo azul liso')
        if not (cosas - DECORADO - {'escenario'}):
            out.append(f'escena {i + 1}: solo decorado/rotulos ({", ".join(sorted(cosas))}); dibuja la accion de la frase')
        fn= _norm(frase)
        for pat, quiere in PISTAS:
            if re.search(_norm(pat), fn) and not (cosas & quiere):
                palabra= re.search(_norm(pat), fn).group(0)
                out.append(f'escena {i + 1}: la frase dice "{palabra}" y no se ve (pon algo de: {", ".join(sorted(quiere))})')
    return out


if __name__ == '__main__':
    total= 0
    for ruta in sys.argv[1:]:
        ep= json.load(open(ruta, encoding='utf-8'))
        if 'escenas' not in ep:
            print(f'{ruta}: sin "escenas" (no es un Short del estilo lab): se salta')
            continue
        av= avisos(ep)
        total+= len(av)
        print(f'{ruta}: {"OK, cada escena dibuja su frase" if not av else f"{len(av)} avisos"}')
        for a in av:
            print('  - ' + a)
    sys.exit(1 if total else 0)
