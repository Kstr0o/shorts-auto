# Muestra de un minuto: el pueblo que se mueve un bloque cada noche

Animación larga con estética de bloques. Mundo, texturas, personajes y efectos de sonido hechos con código propio: no usa archivos, sonidos ni logotipos de Mojang.

| Archivo | Qué hace |
|---|---|
| `bloques.py` | texturas de 16 px y mallas de bloques |
| `escena.py` | pueblo, acantilado, personajes, gigante, mar y cielo |
| `planos.py` | frases de la voz y los 13 planos con sus cámaras |
| `render.py` | saca las imágenes (o un clip por plano) |
| `sonido.py` | efectos, música y voz en un solo wav |
| `montar.py` | une los clips con el sonido |
| `musica/` | dos temas propios |

## Pasos

1. **Voz.** Grabar las 18 frases de `FRASES` (`planos.py`) en inglés, con contexto, varias tomas y comprobadas con Whisper. Guardar `voz.wav` y `tiempos.json`: lista de 18 parejas `[inicio, fin]` en segundos. Los planos se ajustan solos a esos tiempos.
2. **Medir.** `python render.py --salida prueba --voz tiempos.json --gpu --planos p01,p08,p13 --en 0.5`: da los segundos por imagen.
3. **Render.** `python render.py --salida clips --voz tiempos.json --gpu --clip RUTA_FFMPEG`. Cada plano terminado se guarda en `clips/pNN.mp4` (casi sin pérdida), se comprueba que tiene todas sus imágenes y entonces se borran esas imágenes. Si se corta, al relanzarlo sigue por donde iba. Con menos de 0,6 GB libres espera en vez de fallar (`--libre`).
   Para dos procesos a la vez, repartir los planos con `--planos`; nunca el mismo plano en dos procesos.
4. **Sonido.** `python sonido.py clips/guion.json mezcla.wav --voz voz.wav`
5. **Montaje.** `python montar.py clips mezcla.wav muestra-minecraft.mp4 RUTA_FFMPEG`
6. **Revisar** el vídeo entero: voz con Whisper, cortes, primer fotograma y que ningún plano quede oscuro o tapado.
