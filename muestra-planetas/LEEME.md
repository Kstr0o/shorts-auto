# Muestra "el planeta que no giraba" (unos 85 s, 1080p a 24), con aspecto de simulador

Un planeta que no gira: media cara quemada, media a oscuras y vida solo en la franja del medio. Los animales llevan en el lomo un abanico
que come luz y nunca dejan de mirar al sol. Entonces se pulsa el boton y el planeta empieza a girar. Se sigue a una cria, Moth.
Imagen de videojuego: pocos poligonos, un color liso por cara, sombras nitidas y paneles con letra de pixeles.

- `planos.py` guion (`FRASES`), tiempos y los 16 planos. `escena.py` cielo, luz, colores, plantas, mar. `animal.py` esqueleto y pasos. `hud.py` paneles.
- `datos/` animales y montanas ya hechos. `gen/` los esculpe (`bicho.py`, `terreno.py`) y los pasa a pocos poligonos (`bajo.py`).
- Todo esta hecho por codigo: ni modelos, ni texturas, ni videos de nadie. La musica es propia. La version con imagen de documental esta en el commit d74cc76.

## Pasos
1. **Voz**: las 17 frases de `FRASES` (han cambiado las 3, 5, 7 y 17), voz cercana de quien cuenta su propia simulacion, con final que baja. `voz.wav` (48 kHz, con los silencios puestos) y `tiempos.json` = `[[inicio, fin], ...]`.
   Huecos despues de cada frase: `PAUSA`. La frase 0 empieza en 0,35 s. El hueco despues de "Then they ran out of land." tiene que quedar largo: ahi se va la luz.
   Con la voz ya grabada, mirar en que segundo se dice "One half burns" y "The other half" y poner en `CORTES3` (`planos.py`) esos dos momentos como fraccion del plano p03: ahi cambia de camara y salen los datos.
2. **Medir**: `python render.py --salida medida --planos p01,p09,p16 --en 0.5 --png --muestras 48 --gpu --voz tiempos.json`
3. **Render**: `python render.py --salida clips --muestras 48 --gpu --voz tiempos.json --clip RUTA_FFMPEG`. Se puede parar y seguir: salta lo que ya esta. No borrar `clips/moth.txt`: dice donde va el nombre de Moth.
4. **Sonido**: `python sonido.py clips/guion.json mezcla.wav --voz voz.wav`
5. **Montaje**: `python montar.py clips mezcla.wav muestra-planeta.mp4 RUTA_FFMPEG` (dibuja los paneles encima; necesita pillow).

## Que mirar al revisar
- p05, p08, p09, p11, p15, p16: el nombre MOTH va encima de la cria y el anillo la rodea. p02: el ojo parpadea una vez. p03: tres camaras, y en la cara a oscuras se ven puntitos de luz que nadie explica hasta p12. p07: el planeta arranca justo cuando el cursor pulsa.
- p09 y p10: que los pies no patinen. p11: el sol toca el agua y los abanicos se cierran. p16: acaban de espaldas, con el abanico abierto hacia los faroles, como en p01, y el contador llega a 240.
- Que los colores de las caras no parpadeen (hierba y noche). Si pasa, subir muestras solo en ese plano.
