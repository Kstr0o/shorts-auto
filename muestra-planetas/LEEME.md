# Muestra "el planeta que no giraba" (unos 80 s, 1080p a 24)

Un planeta que no gira: media cara quemada, media a oscuras y vida solo en la franja del medio. Los animales llevan en el lomo un abanico
que come luz y nunca dejan de mirar al sol. Entonces el planeta empieza a girar.

- `planos.py` guion (`FRASES`), tiempos y los 16 planos. `escena.py` cielo, luz, pieles, plantas, mar. `animal.py` esqueleto y pasos.
- `datos/` animales, montanas y mapas del planeta ya hechos. Se rehacen con `gen/` (numpy, numba, scikit-image, pillow).
- Todo esta hecho por codigo: ni modelos, ni texturas, ni videos de nadie. La musica es propia.

## Pasos
1. **Voz**: las 17 frases de `FRASES`, voz de documental tranquila, con final que baja. `voz.wav` (48 kHz, con los silencios puestos) y `tiempos.json` = `[[inicio, fin], ...]`.
   Huecos despues de cada frase: `PAUSA`. La frase 0 empieza en 0,35 s. El hueco despues de "Then they ran out of land." tiene que quedar largo: ahi se va la luz.
2. **Medir**: `python render.py --salida medida --planos p01,p09,p16 --en 0.5 --png --muestras 128 --gpu --voz tiempos.json`
3. **Render**: `python render.py --salida clips --muestras N --gpu --voz tiempos.json --clip RUTA_FFMPEG`. Se puede parar y seguir: salta lo que ya esta.
4. **Sonido**: `python sonido.py clips/guion.json mezcla.wav --voz voz.wav`
5. **Montaje**: `python montar.py clips mezcla.wav muestra-planeta.mp4 RUTA_FFMPEG` (anade los rotulos YEAR, SPIN, DAY y NIGHT 1).

## Que mirar al revisar
- p02: el brillo del sol en el ojo. p08: la sombra sube por los cuerpos. p09 y p10: que los pies no patinen y que el polvo no salga en manchas negras
  (si pasa, subir `transparent_max_bounces` en `render.py`). p11: el sol toca el agua y los abanicos se cierran. p16: acaban de espaldas, con el abanico abierto hacia los faroles, como en p01.
- Parpadeo del limpiador de ruido en la hierba y en las escenas de noche: si se ve, subir muestras solo en ese plano.
