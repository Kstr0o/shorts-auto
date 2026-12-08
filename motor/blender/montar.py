"""Voz y montaje de los Shorts con imagen de Blender, con el mismo render.py de siempre (voz, musica, subtitulos, carteles).

    python3 motor/blender/montar.py voz   episodios/ysiNNN.json en voz/          -> voz/voz.json + voz/continuo.wav
    python3 motor/blender/montar.py video episodios/ysiNNN.json en voz/ fr/ salida/  -> salida/ysiNNN_en.mp4 (+ .json)

"voz" narra como siempre y guarda la locucion y el inicio y fin de cada escena (pintar.py los usa para la imagen).
"video" vuelve a usar esa misma locucion, pone de fondo los fotogramas de Blender (fr/f_0000.jpg...) y encima los
rotulos del guion (cartel, chip, contador, texto) y los subtitulos. Con el mecanismo "auto" va encima todo lo que no se
pinta en 3D (todas las capas menos EN_3D), con la misma camara que en el 2D.
"""
import io, json, os, shutil, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RAIZ, 'motor'))
import cairosvg
import lab, render, voz
import pegatinas
from PIL import Image

ROTULOS = ('cartel', 'chip', 'contador', 'texto')
EN_3D = ('escenario', 'prota', 'objeto', 'persona', 'gente')     # las que pinta mecanismos/auto.py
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
    pegatinas.hacer(json.load(open(ep, encoding='utf-8')), os.path.join(d, 'emojis'))
    print('voz', guardado['sinte'], round(cortes[-1], 1), 's')


def modo_video(ep, idi, d, fr, salida):
    g = json.load(open(os.path.join(d, 'voz.json')))

    def repetir(textos, idioma, wav_out, *a):
        shutil.copy(os.path.join(d, 'continuo.wav'), wav_out)
        return g['dur'], g['por_escena']
    for n in SINTES:
        setattr(voz, n, repetir)
    motor = {'sintetizar_continuo': 'edge', 'sintetizar_qwen': 'qwen', 'sintetizar_supertonic': 'supertonic',
             'sintetizar_chatter': 'chatter'}[g['sinte']]
    voz.opciones = lambda idioma: [(motor, (g['extra'] or [None])[0] if motor == 'edge' else None)]

    # la escena que pinta render.py se sustituye por el fotograma de Blender + lo que va encima, dibujado como en el 2D
    inis = [e['ini'] for e in g['escenas']]
    orden = {}
    auto = json.load(open(ep, encoding='utf-8')).get('blender', {}).get('mecanismo') == 'auto'
    dibujar = lab.fotograma
    lab.cielo = lambda tipo, t: ''     # sin fondo: debajo va la imagen de Blender

    def fotograma(esc, tl, dur, idioma='es'):
        k = orden.setdefault(id(esc), len(orden))
        n = int(round((inis[k] + tl) * render.FPS))
        if auto:
            encima = dict(esc, capas=[c for c in esc['capas'] if c['t'] not in EN_3D])
        else:
            encima = {'capas': [c for c in esc['capas'] if c['t'] in ROTULOS]}
        return f'B3D:{n}|' + dibujar(encima, tl, dur, idioma)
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
            if img.size != (lab.W, lab.H):     # pintado a menos resolucion (PORCIENTO en pintar.py) para ir mas rapido
                img = img.resize((lab.W, lab.H), Image.LANCZOS)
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
        modo_video(ep, idi, sys.argv[4], fr, sys.argv[6])
