"""Voz y montaje de los Shorts con imagen de Blender, con el mismo render.py de siempre (voz, musica, subtitulos, carteles).

    python3 motor/blender/montar.py voz   episodios/ysiNNN.json en voz/          -> voz/voz.json + voz/continuo.wav
    python3 motor/blender/montar.py video episodios/ysiNNN.json en voz/ fr/ salida/  -> salida/ysiNNN_en.mp4 (+ .json)

"voz" narra como siempre y guarda la locucion y el inicio y fin de cada escena (pintar.py los usa para la imagen).
"video" vuelve a usar esa misma locucion, pone de fondo los fotogramas de Blender (fr/f_0000.jpg...) y encima solo los
rotulos del guion (cartel, chip, contador, texto) y los subtitulos.
"""
import io, json, math, os, shutil, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RAIZ, 'motor'))
import cairosvg
import lab, render, voz
from PIL import Image

ROTULOS = ('cartel', 'chip', 'contador', 'texto', 'llamada', 'capitulo')
POS = {}   # pos.json de pintar.py: {pieza: [[x, y] o None por fotograma]}
COLOR = {'acento': lab.col('turquesa'), 'tarjeta': '#0c1838', 'borde': '#0a1230', 'sub': 'gris'}   # estilo rayos X (three.js): ambar
RAYOSX = {'acento': '#ffb22e', 'tarjeta': '#120d08', 'borde': '#140e08', 'sub': '#ffb22e'}


def llamada(c, p, n, idioma):
    """Rotulo de una pieza: punto sobre la pieza (sigue a la camara), linea y tarjeta con nombre y una linea de explicacion."""
    lista = POS.get(c['pieza']) or []
    xy = lista[min(n, len(lista) - 1)] if lista else None
    if xy is None:
        return ''
    k = lab.suave((p - c.get('en', 0)) / 0.08)               # la linea se dibuja en ~0,08 de la escena
    px, py = xy[0] + c.get('dx', 0), xy[1] + c.get('dy', 0)   # dx/dy: correr el punto (p. ej. al borde de un cristal)
    der = c.get('lado', 'der') == 'der'
    y = c.get('y', 520)
    tam, sub = c.get('tam', 54), c.get('sub', '')
    an = max(lab._ancho(c['texto'], tam), lab._ancho(sub, tam * 0.58)) + 64
    al = tam * (2.05 if sub else 1.4)
    x0 = 1020 - an if der else 60
    bx, by = (x0 if der else x0 + an), y                       # donde la linea toca la tarjeta
    ex, ey = bx + (px - bx) * k, by + (py - by) * k
    r = 9 + 3 * math.sin(n / 6)
    s = (f'<line x1="{bx:.0f}" y1="{by:.0f}" x2="{ex:.0f}" y2="{ey:.0f}" stroke="#ffffff" stroke-width="4" opacity="0.9"/>'
         f'<line x1="{bx:.0f}" y1="{by:.0f}" x2="{ex:.0f}" y2="{ey:.0f}" stroke="{COLOR["acento"]}" stroke-width="2"/>')
    if k > 0.98:
        s += (f'<circle cx="{px}" cy="{py}" r="{r + 10:.1f}" fill="none" stroke="{COLOR["acento"]}" stroke-width="4" opacity="0.8"/>'
              f'<circle cx="{px}" cy="{py}" r="{r - 2:.1f}" fill="#ffffff"/>')
    s += (f'<g opacity="{min(1, k * 1.6):.2f}"><rect x="{x0:.0f}" y="{y - al / 2:.0f}" width="{an:.0f}" height="{al:.0f}" rx="22" '
          f'fill="{COLOR["tarjeta"]}" fill-opacity="0.88" stroke="{COLOR["acento"]}" stroke-width="4"/>')
    ty = y - al / 2 + tam * 1.05
    s += lab._txt(x0 + 32, ty, c['texto'], tam, 'blanco', ancla='start')
    if sub:
        s += lab._txt(x0 + 32, ty + tam * 0.78, sub, tam * 0.58, COLOR['sub'], ancla='start', peso=600)
    return s + '</g>'


def capitulo(c, p, n, idioma):
    """Arriba: una barra por paso (las hechas en turquesa) y el nombre del paso."""
    de, i = c.get('de', 5), c['n']
    ancho, hueco, y = 120, 14, c.get('y', 150)
    x = 540 - (de * ancho + (de - 1) * hueco) / 2
    s = ''
    for j in range(1, de + 1):
        llena = ancho * (1 if j < i else lab.suave(p / 0.15) if j == i else 0)
        s += f'<rect x="{x:.0f}" y="{y}" width="{ancho}" height="12" rx="6" fill="#ffffff" fill-opacity="0.25"/>'
        if llena:
            s += f'<rect x="{x:.0f}" y="{y}" width="{llena:.0f}" height="12" rx="6" fill="{COLOR["acento"]}"/>'
        x += ancho + hueco
    return s + lab._txt(540, y + 78, f'{i} · {c["texto"]}', c.get('tam', 52), 'blanco', borde=COLOR['borde'])
SINTES = ('sintetizar_continuo', 'sintetizar_qwen', 'sintetizar_supertonic', 'sintetizar_chatter')


class _Parar(Exception):
    pass


def modo_voz(ep, idi, d):
    os.makedirs(d, exist_ok=True)
    guardado = {}

    def envolver(nombre):
        orig = getattr(voz, nombre)

        def f(textos, idioma, wav_out, *a):
            r = orig(textos, idioma, wav_out, *a)
            shutil.copy(wav_out, os.path.join(d, 'continuo.wav'))
            guardado.update(sinte=nombre, dur=r[0], por_escena=r[1], extra=list(a))
            return r
        return f
    for n in SINTES:
        setattr(voz, n, envolver(n))

    class SinVideo:   # corta render.py justo despues del audio: la imagen la pone Blender
        @staticmethod
        def Popen(*a, **k):
            raise _Parar()
        run = staticmethod(render.subprocess.run)
        PIPE = render.subprocess.PIPE
    render.subprocess = SinVideo
    try:
        render.render(ep, os.path.join(d, 'tmp'), idi)
    except _Parar:
        pass
    if 'por_escena' not in guardado:
        sys.exit('voz: render.py no uso narracion continua; este episodio no puede ir en Blender')
    pe = guardado['por_escena']
    cortes = [0.0] + [(a[-1]['fin'] + b[0]['ini']) / 2 for a, b in zip(pe, pe[1:])] + [guardado['dur'] + render.COLA]
    guardado['escenas'] = [{'ini': a, 'fin': b} for a, b in zip(cortes, cortes[1:])]
    json.dump(guardado, open(os.path.join(d, 'voz.json'), 'w'), indent=1)
    print('voz', guardado['sinte'], round(cortes[-1], 1), 's')


def modo_video(ep, idi, d, fr, salida):
    g = json.load(open(os.path.join(d, 'voz.json')))
    if json.load(open(ep, encoding='utf-8')).get('blender', {}).get('estilo') == 'rayosx':
        COLOR.update(RAYOSX)

    def repetir(textos, idioma, wav_out, *a):
        shutil.copy(os.path.join(d, 'continuo.wav'), wav_out)
        return g['dur'], g['por_escena']
    for n in SINTES:
        setattr(voz, n, repetir)
    motor = {'sintetizar_continuo': 'edge', 'sintetizar_qwen': 'qwen', 'sintetizar_supertonic': 'supertonic',
             'sintetizar_chatter': 'chatter'}[g['sinte']]
    voz.opciones = lambda idioma: [(motor, (g['extra'] or [None])[0] if motor == 'edge' else None)]

    # la escena que pinta render.py se sustituye por el fotograma de Blender + los rotulos del guion
    inis = [e['ini'] for e in g['escenas']]
    orden = {}

    def fotograma(esc, tl, dur, idioma='es'):
        k = orden.setdefault(id(esc), len(orden))
        n = int(round((inis[k] + tl) * render.FPS))
        p = tl / max(dur, 1e-6)
        s = ''
        for c in esc['capas']:
            if c['t'] in ROTULOS and p >= c.get('en', 0) and p < c.get('sale', 2):
                cv = {kk: lab.valor(v, p) for kk, v in c.items()}
                s += (llamada(cv, p, n, idioma) if c['t'] == 'llamada' else capitulo(cv, p, n, idioma) if c['t'] == 'capitulo'
                      else lab.PIEZAS[c['t']](cv, p, tl, idioma))
        return f'B3D:{n}|<svg xmlns="http://www.w3.org/2000/svg" width="{lab.W}" height="{lab.H}">{s}</svg>'
    lab.fotograma = fotograma

    class Pintor:
        @staticmethod
        def svg2png(bytestring=None, **k):
            txt = bytestring.decode('utf-8')
            if not txt.startswith('B3D:'):
                return cairosvg.svg2png(bytestring=bytestring, **k)
            n, svg = txt[4:].split('|', 1)
            ruta = os.path.join(fr, f'f_{min(int(n), _ultimo):04d}.jpg')
            img = Image.open(ruta).convert('RGBA')
            encima = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), **k))).convert('RGBA')
            img.alpha_composite(encima)
            b = io.BytesIO()
            img.convert('RGB').save(b, 'PNG', compress_level=1)
            return b.getvalue()
    render.cairosvg = Pintor
    render.render(ep, salida, idi)


if __name__ == '__main__':
    modo, ep, idi = sys.argv[1:4]
    if modo == 'voz':
        modo_voz(ep, idi, sys.argv[4])
    else:
        fr = sys.argv[5]
        _ultimo = max(int(f[2:6]) for f in os.listdir(fr) if f.startswith('f_'))
        if os.path.exists(os.path.join(fr, 'pos.json')):
            POS.update(json.load(open(os.path.join(fr, 'pos.json'))))
        modo_video(ep, idi, sys.argv[4], fr, sys.argv[6])
