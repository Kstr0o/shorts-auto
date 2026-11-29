# Motor 3D de los largos (muestra)

Decorados con profundidad real, monigote del canal con volumen y cámara que se mueve en cada plano. three.js pintado con
Chromium sin tarjeta gráfica (swiftshader): funciona en GitHub Actions, sin IA y sin modelos descargados.

    cd motor/tres && npm i
    node render3d.js /tmp/hoja hoja 1.5,6.5,13,20,27     # fotogramas sueltos para revisar
    node render3d.js /tmp/fr 30                          # toda la muestra a 30 fps
    ffmpeg -framerate 30 -i /tmp/fr/f_%05d.jpg -vf "noise=alls=3:allf=t,format=yuv420p" -crf 24 muestra.mp4

Coste medido (4 núcleos, 1080p): unos 0,46 s por fotograma, es decir, unos 14 s de render por segundo de vídeo.

Es una muestra: el montaje (`PLANOS`, `FRASES`) está escrito dentro de `escena.html`. Todavía no lee guiones ni lleva voz,
y el lote no lo usa.

## Luz según la historia

Cada plano lleva `hora` (`dia`, `tarde`, `noche`) y `animo` (`neutro`, `alegre`, `calido`, `tension`, `misterio`, `triste`).
La hora cambia el cielo, el sol, lo que se ve por las ventanas y cuánto pesan lámparas y pantallas; el ánimo sube o baja
la luz, tiñe la imagen, cambia la saturación y cierra o abre la viñeta. El mismo decorado sirve para un recuerdo feliz de
día y para la escena tensa de noche (tablas `HORAS` y `ANIMOS` en `escena.html`).
