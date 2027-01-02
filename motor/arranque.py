#!/usr/bin/env python3
"""Pinta el primer segundo de cada guion y mide cuanto se mueve, ANTES de renderizar y sin voz.

  python3 motor/arranque.py hoja.jpg ysi346 ysi349 ep120 his040_s1_en

Una fila por guion: segundos 0 / 0,2 / 0,4 / 0,6 / 0,8 / 1. "Movimiento" = cambio medio de brillo entre imagenes cada 0,1 s
(estudio-retencion: nuestros Shorts de noviembre y diciembre 1,5; el del golem, 80 % se quedan, 14). Avisa si es menor de 4 o si el
fotograma 0 es oscuro o palido (GUION.md, apartado 2). No juzga la idea: la hoja hay que mirarla, y el fotograma 0 se tiene que entender sin leer ni oir nada.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = [i / 10 for i in range(11)]
MINIMO, OSCURO, PALIDO = 4, 60, 40


def toni(vid):
    sys.path.insert(0, os.path.join(RAIZ, 'motor'))
    import anima, fondos, render
    ep = render.loc(json.load(open(f'{RAIZ}/episodios/{vid}.json', encoding='utf-8')), 'en')
    fondos.IDIOMA = 'en'
    pre = anima.preparar(ep['escenas'][0])
    return [anima.fotograma(pre, t, 4.5, 0) for t in T]


def lab(vid, tmp):
    import importlib.util
    sys.path.insert(0, os.path.join(RAIZ, 'labmotor'))
    import base
    idioma = json.load(open(f'{RAIZ}/episodios/{vid}.json', encoding='utf-8'))['idiomas'][0].lower()
    subprocess.run([sys.executable, f'{RAIZ}/labmotor/montar.py', f'{vid}_{idioma}', tmp, '--seco'], check=True, stdout=subprocess.DEVNULL)
    base.load(f'{tmp}/{vid}_{idioma}', idioma)
    sp = importlib.util.spec_from_file_location(vid, f'{RAIZ}/labmotor/escenas/{vid}.py')
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return [m.frame(t) for t in T]


def tres(vid, tmp):
    g = json.load(open(f'{RAIZ}/largos3d/{vid}.json', encoding='utf-8'))
    copia = f'{RAIZ}/motor/tres/_arranque_{vid}.json'
    json.dump(dict(g, escenas=g['escenas'][:2]), open(copia, 'w', encoding='utf-8'))
    try:
        subprocess.run(['node', 'render3d.js', f'{tmp}/{vid}', 'hoja', ','.join(map(str, T))], cwd=f'{RAIZ}/motor/tres', check=True,
                       env=dict(os.environ, GUION=os.path.basename(copia)), stdout=subprocess.DEVNULL)
    finally:
        os.remove(copia)
    return [Image.open(f) for f in sorted(glob.glob(f'{tmp}/{vid}/t_*.jpg'))]


def color(f):
    """lo vivo que es el color (Hasler y Susstrunk): los fotogramas 0 de los 10 Shorts mas vistos que miramos van de 27 a 85"""
    r, g, b = np.moveaxis(np.asarray(f, np.float32), 2, 0)
    rg, yb = r - g, (r + g) / 2 - b
    return np.hypot(rg.std(), yb.std()) + .3 * np.hypot(rg.mean(), yb.mean())


def uno(vid):
    with tempfile.TemporaryDirectory() as tmp:
        F = toni(vid) if vid.startswith('ep') else lab(vid, tmp) if vid.startswith('ysi') else tres(vid, tmp)
        return [f.convert('RGB').resize((216, 384)) for f in F]


def main():
    salida, ids = sys.argv[1], sys.argv[2:]
    hoja, malos = Image.new('RGB', (6 * 216, len(ids) * 384)), 0
    with ProcessPoolExecutor(3, max_tasks_per_child=1) as ex:   # un proceso por guion: los motores guardan el idioma al cargarse
        for n, (vid, F) in enumerate(zip(ids, ex.map(uno, ids))):
            g = np.stack([np.asarray(f.convert('L').resize((108, 192)), np.float32) for f in F])
            mov, luz, viv = np.abs(np.diff(g, axis=0)).mean(), g[0].mean(), color(F[0])
            avisos = [a for a, mal in ((f'casi quieto (minimo {MINIMO})', mov < MINIMO), ('fotograma 0 oscuro', luz < OSCURO),
                                   (f'fotograma 0 palido (minimo {PALIDO})', viv < PALIDO)) if mal]
            malos += bool(avisos)
            print(f'{vid}: movimiento {mov:.1f}, luz {luz:.0f}, color {viv:.0f}', '| ' + ', '.join(avisos) if avisos else '', flush=True)
            for k in range(6):
                hoja.paste(F[2 * k], (k * 216, n * 384))
            ImageDraw.Draw(hoja).text((8, n * 384 + 8), f'{vid}  {mov:.1f}', fill=(255, 0, 0))
    hoja.save(salida, quality=88)
    print(f'{malos} de {len(ids)} con aviso. Mira {salida}')


if __name__ == '__main__':
    main()
