# LabMotor: motor de los shorts del Laboratorio (formato aprobado 19/12)

Dibujo 2D vectorial (PIL), 9:16, 1080x1920 a 30 fps. Mundo de 540x960 con cámara (zoom en vez de cortes),
personaje fijo por partes, rótulos-píldora que siguen al objeto, anillos amarillos, subtítulos cortos.

## Archivos
- `base.py`: el motor común. Cámara (`camset`), primitivas (`oval`, `rect`, `tube`, `curve`, `body`, `arrow`, `bolt`, `ring`, `zzz`),
  textos (`title`, `hook`, `tag`, `card`), fondos (`painted`, `dark`, `background`), el personaje (`person`),
  los tiempos (`load`, `phase`, `wt`, `at`), los subtítulos, la mezcla de efectos y el montaje con loudnorm -14 LUFS.
- `lab.py`: `python lab.py escenas/<tema>.py <carpeta> <es|en> [grid]`. Sin `grid` renderiza `<Tema>-<LANG>-final.mp4` en la carpeta.
- `escenas/pie.py`, `escenas/pomo.py`: los dos vídeos de prueba aprobados, ya sobre el motor común (salida comprobada igual que los originales).
- `fondos/estallido.png`: hoja de fondos pintados (salón y neuronas) de las dos pruebas.
- `fondos/lab/`: **biblioteca de 260 fondos pintados** (1080x1920, sin personas ni texto). `fondos/lab/catalogo.json` da por cada uno
  `id`, `tipo` y `tema`, y `luz` (brillo medio de 0 a 255, para saber si es de día o de noche).
  - `escenario` (224): vida diaria (casa, ciudad, colegio, hospital, tiendas, transporte, deporte y naturaleza, además de espacio e industria). Tienen el suelo libre en el tercio de abajo para el personaje.
  - `interior` (36, números 45-60 y 241-260): fondos oscuros con el centro vacío, para la parte del mecanismo "por dentro".
  - En una escena: `ROOM = fondo('68-salon-chimenea')` y `INSIDE = fondo('45-interior-neuronas')`, con `oscurecer=.3` si las piezas no resaltan.
    Cuantos más fondos distintos, mejor: no repitas el mismo escenario dos días seguidos en el mismo canal.

## Qué necesita la carpeta de un vídeo
- `voz.wav`: la toma elegida (ES: voz clonada Qwen3-TTS, 3 tomas del guion entero; EN: Qwen clonada de maqueta realista). Nunca estirar el audio ES.
- `frases.json`: `{"duracion": s, "frases": [{"ini": s, "fin": s}, ...]}`, una entrada por frase del guion.
- `palabras.json`: `[[frase, palabra, ini, fin], ...]` de Whisper alineado al guion (`palabras.py`).

## Contrato de una escena (`escenas/<tema>.py`)
```python
from base import *
TX = {'es': {...}, 'en': {...}}[LANG]      # todos los textos en pantalla, por idioma
def frame(t) -> PIL.Image                  # 1080x1920 RGB; los subtítulos los pone el motor
def sonidos(note, zap, rng)                # efectos: note(inicio, dur, vol, f0, f1, decay, noise)
```
Fondos: `fondo('<id>')` de `fondos/lab/catalogo.json`. Elige un escenario que pegue con la pregunta y un interior que pegue con el mecanismo.
`i, u, p = phase(t)` da la frase actual, el avance dentro de ella y la posición continua.
Estructura del guion: la de `lote/GUION.md` (desde el 28/12 no hay plantilla fija de 12 frases). Primero el guion entero; después la escena
que lo dibuja frase a frase, entrando y saliendo del cuerpo cuando la historia lo pida. El nombre técnico, si sale, aparece cuando se dice
(`wt(n, -1)`) y antes del último golpe. Nada de vuelta tranquila, resumen ni consejo (el de salud va en la descripción).
El dibujo de la frase 0 enseña LO QUE DICE el gancho, grande y raro (la mano gigante de `ysi306`, la moneda en el agua de `ysi308`).

**Fotograma 0 = el problema.** Si la escena empieza con el personaje sin que le pase nada, define `ARRANQUE`: un segundo dentro de la
frase 2 en el que ya se ve el problema (`ARRANQUE = at(2, .5)`). Mientras se dice el gancho, el vídeo enseña la frase 2 desde ese
momento con el texto del gancho encima (`TX['hook']`). La primera casilla de la hoja es el fotograma 0: míralo.

**El primer segundo se mueve** (30/12, modelos `ysi346` y `ysi349`): `plano(..., giro=(-6, 2), golpes=(.16, 1.1))` tuerce la cámara y la endereza, y da un temblor en
cada segundo de `golpes`. Lo que no debe torcerse (contadores) va dentro de `fijo(fn)`. Se comprueba con `python3 motor/arranque.py hoja.jpg ysiNNN`.

**Quitar una frase sin tocar la escena:** pon su texto a `""` en el episodio. No se dice ni se ve y las demás conservan su número.
La frase 0 no se puede quitar.

## Plan para el lote semanal (shorts-auto)
1. La sesión semanal de guiones escribe por cada vídeo del Laboratorio: `guion.txt` ES y EN, y `escenas/<tema>.py` siguiendo este contrato.
2. Actions: voz (Qwen ES/EN en CPU), Whisper (`palabras.py`) y elección de toma por fidelidad y pausas, `lab.py grid` para la hoja de revisión, render y subida como ahora.
3. Si Whisper no da similitud 1.0 o una escena falla, ese vídeo no entra en el lote y queda avisado.

## En la nube (shorts-auto)
- `montar.py <ysiNNN_es> <salida>`: guion desde `escenas[].texto` del episodio, voz clonada en CPU (3 tomas del guion entero; EN con
  `en_ref.wav` y frenada 9 %), `palabras.py`, `frases.json`, hoja (`<video>_hoja.jpg`), video y metadatos para la subida.
  `--seco` hace solo la hoja con tiempos repartidos por letras, sin voz.
- `.github/workflows/labmotor.yml`: un video por maquina; lo llama el lote con `lote/render_lab.json`. Para probar, poner ids en
  `prueba.txt` y hacer push a una rama `claude/...`: deja mp4 y hoja en la rama `pruebas-lab`.
