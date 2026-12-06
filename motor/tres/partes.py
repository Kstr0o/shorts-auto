"""Serie por partes: corta un largo 3D ya montado en Shorts verticales de menos de 3 min (prueba de HSB desde el 8/12).

    python3 motor/tres/partes.py salida/his031_en.mp4      -> salida/his031_p1_en.mp4 (+ .json), _p2_, ... con el guion de _trabajo

Lo llama `montar3d.py unir` cuando el guion lleva "partes": true. Cada parte junta capitulos enteros (los cortes caen donde el
guion cambia de "capitulo") sin pasar de MAX_S segundos. Diseno: fondo con textura, titulo fijo arriba, el video apaisado en una
ventana en medio y debajo "Part N" y la palabra que se dice, grande y de colores (el subtitulo del largo queda fuera del recorte).
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
TRABAJO = os.path.join(AQUI, '_trabajo')
FUENTES = os.path.join(AQUI, '..', '..', 'assets', 'fuentes')
MAX_S = 175          # YouTube acepta Shorts de hasta 3 min; margen para que ninguno pase
MAX_PARTES = 4       # lote.py reserva 4 huecos por serie (las horas de los anzuelos de HSB)
W, H = 1080, 1920
VENTANA_Y = 620      # arriba de la ventana; el recorte 1600x880 del 1920x1080 queda en 1080x594 (sin el subtitulo del largo)
COLORES = ['&H004DE1FF', '&H0057E86B', '&H00F5E04D', '&H00FFFFFF']   # amarillo, verde, cian, blanco (ASS va en BGR)


def tiempos(g):
    """[(ini, fin, escena)] en el orden del video: cada escena dura su `dur` (lo mismo que hace escena.html)."""
    t, out = 0.0, []
    for e in g['escenas']:
        d = e.get('dur') or max(1.8, len(e.get('texto', '').split()) * 0.34 + 0.5)
        out.append((t, t + d, e))
        t += d
    return out


def agrupar(tl):
    """Cortes en los cambios de capitulo; las partes juntan capitulos enteros sin pasar de MAX_S."""
    caps = []
    for ini, fin, e in tl:
        if e.get('capitulo') or not caps:
            caps.append([ini, fin])
        caps[-1][1] = fin
    trozos = []                 # un capitulo demasiado largo se parte por escenas
    for ini, fin in caps:
        if fin - ini <= MAX_S:
            trozos.append([ini, fin])
            continue
        a = ini
        for i0, f0, _ in tl:
            if i0 >= ini and f0 <= fin and f0 - a > MAX_S and i0 > a:
                trozos.append([a, i0])
                a = i0
        trozos.append([a, fin])
    partes = []
    for ini, fin in trozos:
        if partes and fin - partes[-1][0] <= MAX_S:
            partes[-1][1] = fin
        else:
            partes.append([ini, fin])
    return partes


def fondo(ruta):
    """Textura propia de piedra calida (ruido por capas en relieve), sin fotos de nadie."""
    rng = np.random.default_rng(7)
    img = np.zeros((H, W))
    for k, paso in enumerate((240, 120, 60, 24, 10, 4)):
        n = rng.random((H // paso + 2, W // paso + 2))
        img += np.asarray(Image.fromarray((n * 255).astype('uint8')).resize((W + 2 * paso, H + 2 * paso), Image.BICUBIC),
                          dtype=float)[paso:paso + H, paso:paso + W] / 255 * (0.75 ** k)
    img = (img - img.min()) / (img.max() - img.min())
    rel = np.asarray(Image.fromarray((img * 255).astype('uint8')).filter(ImageFilter.EMBOSS), dtype=float) / 255
    tono = 0.45 + 0.55 * img + 1.6 * (rel - 0.5)          # relieve marcado: luz arriba a la izquierda, sombra abajo
    base = np.array([150, 104, 72]) * np.clip(tono, 0.15, 1.5)[..., None]
    yy, xx = np.mgrid[0:H, 0:W]
    vin = 1 - 0.5 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2.2
    Image.fromarray(np.clip(base * vin[..., None], 0, 255).astype('uint8')).save(ruta)


def _ass_t(s):
    s = max(0.0, s)
    return f'{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}'


def _lineas(titulo, maxc=24):
    out, cur = [], ''
    for p in titulo.split():
        if cur and len(cur) + 1 + len(p) > maxc:
            out.append(cur)
            cur = p
        else:
            cur = (cur + ' ' + p).strip()
    out.append(cur)
    return out[:4]


def ass(ruta, titulo, n, ini, fin, tl):
    dur = fin - ini
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Titulo,Baloo 2 ExtraBold,84,&H004DE1FF,&H004DE1FF,&H00140608,&H64000000,0,0,0,0,100,100,0,0,1,8,4,5,40,40,0,1
Style: Parte,Baloo 2 ExtraBold,84,&H00140608,&H00140608,&H00FFFFFF,&H64000000,0,0,0,0,100,100,0,0,3,10,0,5,0,0,0,1
Style: Palabra,Baloo 2 ExtraBold,160,&H00FFFFFF,&H00FFFFFF,&H00140608,&H64000000,0,0,0,0,100,100,0,0,1,11,4,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = [f'Dialogue: 0,{_ass_t(0)},{_ass_t(dur)},Titulo,,0,0,0,,{{\\pos({W // 2},440)}}' + '\\N'.join(_lineas(titulo)),
          f'Dialogue: 0,{_ass_t(0)},{_ass_t(dur)},Parte,,0,0,0,,{{\\pos({W // 2},1300)}}Part {n}']
    pal = []
    for i0, _, e in tl:
        for w in e.get('palabras') or []:
            a, b = i0 + w[1] - ini, i0 + w[2] - ini
            if b > 0 and a < dur:
                pal.append([w[0], a, b])
    for k, (p, a, b) in enumerate(pal):
        sig = pal[k + 1][1] if k + 1 < len(pal) else b + 0.4
        b = max(b, min(sig, a + 0.6))      # la palabra se queda hasta la siguiente (sin parpadeos en pausas cortas)
        c = COLORES[k % len(COLORES)]
        fs = int(160 * min(1, 10 / max(1, len(p))))   # las palabras largas se encogen para caber en 1080
        txt = p.strip('"“”').replace('{', '').replace('}', '')
        ev.append(f'Dialogue: 1,{_ass_t(a)},{_ass_t(b)},Palabra,,0,0,0,,'
                  f'{{\\pos({W // 2},1440)\\fs{fs}\\1c{c}\\fscx118\\fscy118\\t(0,90,\\fscx100\\fscy100)}}{txt}')
    with open(ruta, 'w', encoding='utf-8') as f:
        f.write(cab + '\n'.join(ev) + '\n')


def cortar(largo_mp4, g=None):
    if g is None:
        with open(os.path.join(TRABAJO, 'guion.json'), encoding='utf-8') as f:
            g = json.load(f)
    tl = tiempos(g)
    partes = agrupar(tl)
    if len(partes) > MAX_PARTES:
        print(f'AVISO: salen {len(partes)} partes y el lote solo programa {MAX_PARTES}; las ultimas no se suben')
    base, _, idi = os.path.basename(largo_mp4)[:-4].rpartition('_')
    carpeta = os.path.dirname(os.path.abspath(largo_mp4))
    png = os.path.join(TRABAJO, 'fondo_partes.png')
    fondo(png)
    titulo = g.get('titulo_partes') or g['titulo']
    hechas = []
    for n, (ini, fin) in enumerate(partes, 1):
        sid = f'{base}_p{n}_{idi}'
        sub = os.path.join(TRABAJO, f'{sid}.ass')
        ass(sub, titulo, n, ini, fin, tl)
        filtro = (f'[0:v]crop=1600:880:40:0,scale=1080:594,setsar=1[v];'
                  f'[1:v][v]overlay=0:{VENTANA_Y}:shortest=1,ass={sub}:fontsdir={FUENTES},format=yuv420p[o]')
        sal = os.path.join(carpeta, sid + '.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ini:.3f}', '-to', f'{fin:.3f}', '-i', largo_mp4,
                        '-loop', '1', '-framerate', '30', '-i', png, '-filter_complex', filtro, '-map', '[o]', '-map', '0:a',
                        '-r', '30', '-c:v', 'libx264', '-crf', '21', '-preset', 'medium', '-c:a', 'aac', '-b:a', '160k',
                        '-t', f'{fin - ini:.3f}', '-movflags', '+faststart', sal], check=True)
        tit = f'{titulo} (Part {n})'
        if len(tit) > 100:
            tit = f'{titulo[:100 - len(f" (Part {n})") - 1].rstrip()}… (Part {n})'
        desc = f'Part {n} of {len(partes)}. Full story: {{enlace_largo}}\n\n' + g.get('descripcion', '')
        with open(sal[:-4] + '.json', 'w', encoding='utf-8') as f:
            json.dump({'titulo': tit, 'descripcion': desc, 'tags': g.get('tags', []), 'formato': 'vertical',
                       'idioma': g.get('idioma', idi), 'voz': 'motor 3D'}, f, ensure_ascii=False, indent=1)
        hechas.append((sid, round(fin - ini, 1)))
    print('partes:', hechas)
    return hechas


if __name__ == '__main__':
    cortar(sys.argv[1])
