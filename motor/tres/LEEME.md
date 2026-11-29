# Motor 3D de los largos

Decorados con profundidad real, monigote del canal con volumen y cámara que se mueve en cada plano. three.js pintado con
Chromium sin tarjeta gráfica (swiftshader): funciona en GitHub Actions, sin IA y sin modelos descargados.
**Estado: en pruebas.** Lee guiones propios (abajo), todavía sin voz ni sonido, y el lote no lo usa.

    cd motor/tres && npm i
    node render3d.js /tmp/val validar                    # un fotograma por plano; falla si hay avisos o errores
    node render3d.js /tmp/hoja hoja 1.5,6.5,13           # fotogramas sueltos
    node render3d.js /tmp/fr 30                          # todo el guion a 30 fps
    TROZO=2/4 node render3d.js /tmp/fr 30                # solo la segunda cuarta parte (para repartir en varias máquinas)
    GUION=ejemplo_extra.json EXTRA=ejemplo_extra.js node render3d.js /tmp/val validar
    ffmpeg -framerate 30 -i /tmp/fr/f_%05d.jpg -vf "noise=alls=3:allf=t,format=yuv420p" -crf 24 muestra.mp4

Coste medido (4 núcleos, 1080p): unos 0,46 s por fotograma, es decir, unos 14 s de render por segundo de vídeo.

## Archivos

- `piezas.js`: biblioteca (materiales planos, luces, luz por hora y sentimiento, ventanas, monigote, poses, caras).
- `decorados.js`: sitios de la biblioteca: `ciudad`, `dormitorio`, `oficina`, `cocina`, `puente`.
- `escena.html`: lee el guion, reparte los planos, mueve la cámara y pone subtítulos y el chip del día.
- `muestra.json`: guion de la muestra. `ejemplo_extra.js` + `ejemplo_extra.json`: un largo con un sitio propio (`parque`).

## Guion

```json
{"id": "his030", "idioma": "en", "tono_voz": "misterio", "hud": "DAY",
 "reparto": {"YOU": {"color": "#37c8b4", "halo": "#ff7a2e"},
             "MAN": {"color": "#3a2a2c", "halo": "#ff3d2e", "pelo": "sombrero", "gabardina": true, "k": 1.15}},
 "escenas": [
  {"sitio": "dormitorio", "hora": "noche", "animo": "tension", "dia": 6,
   "texto": "You can hear every one of them.",
   "quien": [{"id": "YOU", "en": "cama", "pose": "movil", "objeto": "movil", "e": "miedo", "fx": "ondas"}],
   "planos": [{"cam": "general", "peso": 2.2}, {"cam": "cara:YOU", "peso": 2}]}
]}
```

- `reparto`: los personajes del largo. `color` (ropa), `halo` (el aro de la cabeza), `pelo` (`corto`, `coleta`, `sombrero`),
  `peloColor`, `gabardina`, `corbata` (color), `k` (tamaño).
- `sitio`: un decorado de la biblioteca o del archivo propio del largo. El decorado es solo el sitio.
- `hora`: `dia`, `tarde`, `noche`. `animo`: `neutro`, `alegre`, `calido`, `tension`, `misterio`, `triste`. Lo decide la
  historia: oscuro solo en tensión o misterio. El mismo sitio puede salir con luces distintas.
- `texto`: la frase. La escena dura lo que dura su frase en la voz (sin voz, lo que tarda en leerse; `dur` la fija a mano).
- `quien`: quién sale y qué hace, **literal a la frase**. `en` es una marca del sitio (`cama`, `mesa`, `farola`...; la lista
  sale en el aviso si te equivocas) o `[x, z, giro]`. `pose`: quieto, sentado, telefono, movil, andar, correr, senalar,
  arriba, susto, pensar, cruzado, caido, abrazo, saludar, teclear, llevar. `objeto` en la mano: movil, telefono, taza, papel,
  carta, llave, billetes, maleta, caja, linterna. `e`: normal, feliz, preocupado, miedo, triste, serio, mueca.
  Además `mano: "izq"`, `cabeza: [giro, inclinación]`, `mira: [x, y]`, `vel` (m/s al andar) y `fx: "ondas"`.
- `planos`: opcional. `cam` es un encuadre general del sitio (`general`, `aerea`...), uno automático que sigue al personaje
  (`cara:ID` primer plano, `medio:ID` cuerpo entero, `dos:A,B` los dos a la vez) o `{de, a, mira, fov}`. Si falta, el motor
  alterna general, cara y medio cada 2-3 s sin repetir. `peso` reparte el tiempo.
- Opciones propias de un sitio van en la escena (por ejemplo `rojo` en la oficina).

## Decorados propios de un largo

Un archivo `.js` que exporta una función por sitio (ver `ejemplo_extra.js`, 25 líneas): recibe la biblioteca, monta el
sitio con piezas y deja `s.userData.camaras` (encuadres generales) y `s.userData.marcas` (dónde se colocan los personajes). Los colores van claros y neutros: la hora y el
sentimiento ponen la luz. Antes de darlo por bueno, `validar` tiene que salir sin avisos y hay que mirar los fotogramas.

## Voz, música y efectos

`montar3d.py voz largos3d/ID.json` narra con la voz del canal (Qwen; reserva Supertonic y edge), mide cada palabra y fija
la duración de cada escena. `sonido3d.py` usa la biblioteca de sonido del canal (`motor/sonido.py`, reglas en
`lote/sonido.md`): la música sigue el `animo` de cada escena (neutro → curioso, alegre → juguetón, cálido, tensión, misterio,
triste; `"musica"` en la escena pide otro: `asombro`, `epico`, `animado`, `calma`) y va 20 dB bajo la voz. Efectos solo
donde pasa algo y nunca dos en menos de 4 s: barrido al cambiar de sitio u hora y golpe al entrar en tensión o misterio.
Por escena se puede pedir `"sfx": "golpe" | "pop"` y `"silencio": true` (la música calla antes de una revelación).
`largo3d.yml` lo hace todo en GitHub: voz, validación, 12 trozos de imagen a la vez y unión; deja el mp4 en `pruebas3d`.
