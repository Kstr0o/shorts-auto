"""Fallos tontos de un lote de guiones ANTES de darlo por bueno (reglas de lote/GUION.md). Sin IA.

Uso: python3 motor/guion.py episodios/ysi306.json episodios/ep107.json largos3d/his035_s1_en.json ...
Se pasan todos los guiones del lote a la vez: tambien mira si se repiten entre ellos. Sale con 1 si hay avisos.
Que pase no quiere decir que el guion sea bueno: eso lo decide la pasada de critico de GUION.md.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ganchos import palabras  # noqa: E402
import sonido  # noqa: E402

MAX_GANCHO = 16
MIN_DESCARTADOS = 9
MUERTAS = re.compile(
    r"(\bmira (lo que pasa|dentro)|\bvamos a ver|(^|[.!?] )(y |esto )?se llama\b|\bsuele durar|\bse va sol[oa]\b|\bno es peligros|"
    r"\btodav[ií]a no se sabe|\ben resumen\b|\bas[ií] que ya sabes|\bsab[ií]as que|"
    r"\blet'?s (look|see|go inside)|(^|[.!?] )(and |so )?(it'?s|this is) called\b|\busually lasts|\bgoes away on its own|"
    r"\b(it'?s|it is) (harmless|not dangerous)|\bso next time\b|\bdid you know|\bin short\b|\bthere'?s a reason)", re.I)
# amenaza sin decir cual es: no suma nada (2/1/2027, 455 titulos de 134 canales)
VAGO = re.compile(r"\b(deadly|dangerous|terrible|horrible|mortal(es)?|peligros[oa]s?|algo (raro|extra[nñ]o)|something (weird|strange|bad|happens))\b", re.I)
PIDE = re.compile(r"\b(vota|s[ií]gueme|suscr[ií]bete|comenta|m[aá]ndaselo|follow|subscribe|vote|comment|part (two|2))\b", re.I)
# "le paso a otro" en las frases 2 o 3 (30/12, 110 Shorts nuestros): del segundo 3 al 10 se queda el 60 %; en las escaleras, el 75 %
CASO = re.compile(r"\b(1[89]|20)\d\d\b|\bmil novecientos|\bdos mil\b|\b(en|a) (un|una) (hombre|mujer|pueblo|chic[oa]|niñ[oa])\b|\b(le|les) pas[aó]\b|\bpas[oó] de verdad|"
                  r"\bit happened to|\bin (nineteen|two thousand|twenty)\b|\ba (man|woman|girl|boy|town) (in|from)\b", re.I)
# palabras del guion entero (duraciones de "UNA FORMULA POR CANAL" del README, con el ritmo real de cada voz)
LARGO = {'ysi_es_larga': (220, 265), 'ysi_en_larga': (270, 400), 'ysi_es_corta': (90, 140), 'ysi_en_corta': (90, 140),
         'ysi_es_escalera': (100, 150), 'ysi_en_escalera': (110, 160),
         'ep': (75, 125), 'his': (220, 290), 'his_escalera': (110, 160), 'his_largo': (1400, 1750)}


def leer(ruta):
    """(id, clase de LARGO, idioma, [frases], json)"""
    d = json.load(open(ruta, encoding='utf-8'))
    gid = os.path.splitext(os.path.basename(ruta))[0]
    idi = (d.get('idiomas') or [d.get('idioma', 'en')])[0]
    fr = [e['texto'].get(idi, '') if isinstance(e['texto'], dict) else e['texto'] for e in d['escenas']]
    clase = 'ep' if gid.startswith('ep') else (('his_escalera' if d.get('formula') == 'escalera' else 'his') if '_s' in gid else 'his_largo') if gid.startswith('his') else f'ysi_{idi}_{d.get("formula", "corta")}'
    return gid, clase, idi, [f.strip() for f in fr if f.strip()], d


def revisar(clase, fr, d):
    av = []
    g = d.get('gancho') or {}
    if len(g.get('descartados') or []) < MIN_DESCARTADOS:
        av.append(f'gancho: {len(g.get("descartados") or [])} descartados, minimo {MIN_DESCARTADOS} (escribe 15 y elige)')
    if not g.get('porque'):
        av.append('gancho: falta "porque" (por que gana a los otros)')
    av += [f'gancho: falta "{k}" (GUION.md, apartado 2)' for k in ('pierde', 'cantidad', 'fotograma0') if not g.get(k)]
    n = len(palabras(fr[0]))
    if n > MAX_GANCHO and clase != 'his_largo':
        av.append(f'gancho de {n} palabras, maximo {MAX_GANCHO}: {fr[0]}')
    if VAGO.search(fr[0]):
        av.append(f'gancho con una amenaza vaga, di que se pierde: {fr[0]}')
    av += [f'frase muerta: {f}' for f in fr if MUERTAS.search(f)]
    if fr[-1].endswith('?') or PIDE.search(fr[-1]):
        av.append(f'acaba en pregunta o peticion, no en golpe: {fr[-1]}')
    if clase.startswith('ysi'):
        av += [f'caso ajeno antes del segundo 10 (que siga pasandote a ti; el caso, al final): {f}' for f in fr[1:3] if CASO.search(f)]
    if clase == 'ep':
        memes, fx = [e['meme'] for e in d['escenas'] if e.get('meme')], [e['sfx'] for e in d['escenas'] if e.get('sfx')]
        av += [f'no existe: {x}' for x in memes if x not in sonido.MEMES] + [f'no existe: {x}' for x in fx if x not in sonido.EFECTOS_DUENO]
        if len(memes) > 1 or len(fx) > 2:
            av.append(f'{len(memes)} memes y {len(fx)} efectos: 1 y 2 como mucho')
    if d.get('musica') and d['musica'] not in sonido.ANIMOS:
        av.append(f'musica desconocida: {d["musica"]}')
    lo, hi = LARGO[clase]
    total = len(' '.join(fr).split())
    if not lo <= total <= hi:
        av.append(f'{total} palabras; para {clase} van de {lo} a {hi}')
    return av


def entre_ellos(guiones):
    """arranques de frase repetidos en 3 guiones o mas, y demasiados "¿Y si...?" en un canal"""
    av, veces = [], {}
    for gid, _, _, fr, _ in guiones:
        for a in {' '.join(palabras(f)[:4]) for f in fr if len(palabras(f)) > 3}:
            veces.setdefault(a, []).append(gid)
    av += [f'"{a}..." en {len(ids)} guiones: {", ".join(ids)}' for a, ids in veces.items() if len(ids) > 2]
    for idi, y_si in (('es', '¿y si'), ('en', 'what if')):
        ysi = [fr[0].lower().startswith(y_si) for _, c, i, fr, _ in guiones if c.startswith('ysi') and i == idi]
        if len(ysi) > 7 and sum(ysi) > len(ysi) / 2:
            av.append(f'{sum(ysi)} de {len(ysi)} Y si en {idi} empiezan por "{y_si}": la mitad como mucho')
    return av


if __name__ == '__main__':
    if not sys.argv[1:]:
        sys.exit(__doc__)
    guiones = [leer(r) for r in sys.argv[1:]]
    total = 0
    for gid, clase, _, fr, d in guiones:
        av = revisar(clase, fr, d)
        total += len(av)
        print(f'{gid}: {"bien" if not av else ""}' + ''.join(f'\n  - {a}' for a in av))
    av = entre_ellos(guiones)
    total += len(av)
    print(''.join(f'  - lote: {a}\n' for a in av) + f'{total} avisos')
    sys.exit(1 if total else 0)
