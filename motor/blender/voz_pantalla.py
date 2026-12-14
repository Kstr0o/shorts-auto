"""Comprueba (sin IA ni Blender) que lo que dice la voz de un Short de ingenieria (cutNNN) pasa en pantalla en esa misma frase,
y que el nombre de la obra o del aparato sale al FINAL (forma "problema y arreglo", decision del dueno 12/12).

    python3 motor/blender/voz_pantalla.py episodios/cutNNN.json ...

Avisa cuando:
  - un paso (escena con `capitulo`) usa una accion que solo mueve la camara (general, por_dentro, gira, lejos, despiece):
    la frase cuenta algo que pasa, asi que en pantalla tiene que pasar (agua que entra, pieza que gira, barco que sube...);
  - una `llamada` senala una pieza que la voz no nombra en esa frase (el rotulo dice "Waveguide" y la frase no dice waveguide);
  - la voz presenta una pieza una o mas frases antes de la escena que la senala (la voz va por delante de la imagen);
  - falta `"nombre"` (lo que es, en ingles: "canal lock"), o el nombre sale antes de la ultima escena (en un texto o en el
    `cartel`), o la ultima frase no lo dice.
Solo se aplica entera a los cut con n >= 15 (cut001-cut014 llevan la forma antigua y no se tocan). Sale con codigo 1 si hay avisos.
"""
import json
import re
import sys

SOLO_CAMARA = {'general', 'por_dentro', 'gira', 'lejos', 'despiece'}
VACIAS = {'the', 'a', 'an', 'of', 'your', 'its', 'and', 'to', 'in', 'on',
          'los', 'las', 'del', 'una', 'tus', 'sus', 'con', 'por', 'que', 'para'}  # version en espanol (canal Ingenieria a Fondo)
IDI = 'en'  # idioma del episodio que se revisa (el primero de "idiomas")


def _txt(v, idi=None):
    return v.get(idi or IDI, '') if isinstance(v, dict) else str(v or '')


def _accion(e):
    b = e.get('b3d')
    return b if isinstance(b, str) else (b or {}).get('accion')


def _palabras(s):
    return [w for w in re.findall(r"[^\W_]+", s.lower()) if w not in VACIAS and len(w) > 2]


def _nombra(frase, rotulo):
    """La frase nombra el rotulo si dice todas sus palabras importantes (admite plural: wall/walls)."""
    f = set(_palabras(frase))
    f |= {w[:-1] for w in f if w.endswith('s')} | {w[:-2] for w in f if w.endswith('es')}  # plurales (walls, motores)
    ps = _palabras(rotulo)
    return bool(ps) and all(p in f or p.rstrip('s') in f for p in ps)


def revisar(ruta):
    global IDI
    ep = json.load(open(ruta, encoding='utf-8'))
    IDI = (ep.get('idiomas') or ['en'])[0]
    avisos = []
    if ep.get('serie') != 'cut':
        return [f'no es un Short de ingenieria (serie "{ep.get("serie")}")']
    nueva = int(ep.get('n', 0)) >= 15
    esc = ep['escenas']

    # rotulo de cada llamada -> escenas donde aparece
    rotulos = {}
    for i, e in enumerate(esc):
        for c in e.get('capas', []):
            if c.get('t') == 'llamada':
                rotulos.setdefault(_txt(c.get('texto')), set()).add(i)

    for i, e in enumerate(esc):
        frase = _txt(e.get('texto'))
        capas = e.get('capas', [])
        paso = any(c.get('t') == 'capitulo' for c in capas)
        if paso and _accion(e) in SOLO_CAMARA:
            avisos.append(f'escena {i + 1}: paso con accion "{_accion(e)}" (solo camara); usa la accion que ensena lo que dice la frase')
        for c in capas:
            if c.get('t') == 'llamada':
                r = _txt(c.get('texto'))
                if not _nombra(frase, r):
                    avisos.append(f'escena {i + 1}: la llamada "{r}" senala algo que la voz no dice en esta frase')

    # la voz va por delante: la pieza se nombra por primera vez antes de la escena que la senala
    for r, donde in rotulos.items():
        primera = next((i for i, e in enumerate(esc) if _nombra(_txt(e.get('texto')), r)), None)
        if primera is not None and primera < min(donde):
            avisos.append(f'escena {primera + 1}: la voz presenta "{r}" pero su llamada no sale hasta la escena {min(donde) + 1}')

    if nueva:
        nombre = _txt(ep.get('nombre'))
        if not nombre:
            avisos.append('falta "nombre" (lo que es, en ingles, p. ej. {"en": "canal lock"}); sale solo en la ultima frase')
        else:
            for i, e in enumerate(esc[:-1]):
                textos = [_txt(e.get('texto'))] + [_txt(c.get('texto')) for c in e.get('capas', []) if c.get('t') == 'cartel']
                if any(_nombra(t, nombre) for t in textos):
                    avisos.append(f'escena {i + 1}: dice "{nombre}" antes de tiempo (el nombre va en la ultima frase)')
            if not _nombra(_txt(esc[-1].get('texto')), nombre):
                avisos.append(f'la ultima escena no dice "{nombre}"')
    return avisos


if __name__ == '__main__':
    total = 0
    for ruta in sys.argv[1:]:
        for a in revisar(ruta):
            print(f'{ruta}: {a}')
            total += 1
    print('OK' if not total else f'{total} avisos')
    sys.exit(1 if total else 0)
