# Voz inglesa (Qwen3-TTS 1.7B, Apache-2.0)

Elegida por el dueno el 23/11/2026. `misterio.wav` es la muestra original que le parecio "perfecta";
los otros tonos son esa misma voz clonada leyendo un texto de ese tono. `motor/voz.py` (Shorts) y el estudio
(largos HSB) clonan la referencia del tono del guion (`"tono_voz"`). Cada `.txt` es lo que dice su `.wav`.
Volver a la voz de antes: variable `VOZ_EN=supertonic` en el workflow.
Espanol (desde el 23/11, elegido por el dueno): la misma voz (`misterio.wav`) clonando solo el timbre (`x_vector_only_mode`),
sin acento del ingles. Se activa con `VOZ_ES=qwen`; si falla, Jorge (edge-tts) y luego Supertonic.
Subtitulos: tiempos reales por palabra con faster-whisper dentro de cada escena.

Desde el 29/11 (elegido por el dueno, la voz anterior sacaba acento mexicano): el espanol clona ENTERA `es_alvaro.wav`
(es-ES-AlvaroNeural leyendo `es_alvaro.txt`), con timbre y acento de Espana. Si falta ese archivo, vuelve a la de antes.

Desde el 18/12 (elegido por el dueno, "quiero esa voz para siempre"): el espanol clona ENTERA `es_voz.wav` (14 s, con su texto exacto en
`es_voz.txt`) y, en los Shorts de varias escenas, narra el guion entero de una vez (hasta 3 tomas, se queda la que Whisper oye mejor)
para que la entonacion sea la del audio aprobado. `VOZ_ES_SEGUIDA=0` vuelve a escena a escena. Sustituye a `es_alvaro.wav`.
