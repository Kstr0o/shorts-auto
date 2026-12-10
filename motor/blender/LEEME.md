# Shorts en Blender (biblioteca de mecanismos)

Imagen 3D de verdad (metal, cristal, luz, sombras) para los Y si de los dos Laboratorios. Pedido del dueño el 8/12: "mil veces
mejor el 3D". La voz, la música, los subtítulos y los rótulos son los de siempre (`render.py`); solo cambia la imagen.

Se pinta en GitHub con Cycles en CPU, repartido en 20 máquinas (`.github/workflows/blender3d.yml`). Medido el 8/12: unos 47 s
por fotograma con 32 muestras, es decir, 35-40 min por Short de 30 s. Si Blender falla, el episodio sale con el render 2D.

## Cómo se escribe un episodio en Blender

Un Y si normal (mismo formato, mismas reglas de `lote/README.md`: gancho, cierre en bucle, `idiomas` de un solo idioma)
con dos cosas más:

```json
{"n": 130, "serie": "ysi", "idiomas": ["en"], "blender": {"mecanismo": "cerradura"},
 "escenas": [
  {"fondo": "lab", "b3d": {"accion": "puerta"},
   "capas": [{"t": "escenario", "lugar": "calle", "hora": "tarde"}, ...,
             {"t": "cartel", "texto": {"en": "ONLY YOURS?"}, "y": 590, "tam": 80, "fija": true}],
   "texto": {"en": "Why does your key only open your own door?"}, ...}]}
```

- `blender.mecanismo`: uno de la lista de abajo. Opciones del mecanismo van en el mismo objeto (`"oceanos": false`...).
- `b3d.accion` en CADA escena: qué se ve en esa frase. Igual que el `dibujo`: literal a lo que dice la frase.
- `capas` se escriben igual que siempre: son el plan B en 2D si Blender falla. Encima de la imagen 3D solo se ponen los
  rótulos (`cartel`, `chip`, `contador`, `texto`), así que los datos y la pregunta del medio siguen saliendo.
- Elegir el tema PARA el mecanismo: un "Why...?" de llaves con `cerradura`, de bicis o relojes con `engranajes`, etc.
  Si el tema necesita un mecanismo que no existe, se escribe uno nuevo en `mecanismos/` (y se prueba, ver abajo) o el
  episodio va en 2D.
- Comprobar: `python3 motor/blender/validar.py episodios/ysiNNN.json` (sin Blender) hasta `OK`.
- Como mucho 12 episodios en Blender por lote (20 trozos x 12 = 240 de los 256 trabajos que deja GitHub), al final de la cola de su idioma.

## Mecanismos

`python3 motor/blender/validar.py` lista todos con sus acciones. Hoy:

| Mecanismo | Para temas de | Acciones |
|---|---|---|
| `cerradura` | llaves, cerraduras, seguridad, combinaciones | puerta, puerta_cerca, por_dentro, bloqueado, entra_llave, gira, llave_mala, muchas_llaves |
| `engranajes` | marchas de la bici, cajas de cambios, relojes, fuerza contra velocidad | general, grande, pequeno, dientes, parado, rapido (`vel`), lejos |
| `bombilla` | luz, electricidad, resistencia, calor, por qué se funden | apagada, enciende, filamento, calor, se_funde, rota |
| `cremallera` | cremalleras, ganchos, cosas que encajan | general, cierra, abre (`desde`/`hasta`), dientes, por_dentro, tirar, lejos; opcion `cursor` |
| `planeta` | la Tierra, la Luna, el espacio (y si... sin océanos, Luna más cerca, planeta helado) | general, de_cerca, luna, luna_cerca, alejarse, noche, acercarse; opciones `oceanos`, `luna_dist`, `hielo` |

Una escena puede repetir acción. El cierre en bucle se hace con la misma acción del principio (o `puerta_cerca` en la
cerradura, que termina en el plano del arranque).

## Rotulos de explicador (`llamada` y `capitulo`)

Para los Shorts "como funciona por dentro" (serie `cut`, episodios `cutNNN`) hay dos rotulos mas en `capas`:

- `{"t": "llamada", "pieza": "kp2", "texto": {"en": "Key pin"}, "sub": {"en": "a different length each"}, "lado": "izq", "y": 1300, "en": 0.1}`:
  tarjeta a un lado (`izq`/`der`, a la altura `y`) con una linea hasta la pieza, que la sigue aunque se mueva la camara.
  `pieza` es una de las `PIEZAS` del mecanismo (`validar.py` las lista); `dx`/`dy` corren el punto en pixeles.
  `pintar.py` guarda donde cae cada pieza en pantalla en `pos.json` (solo el primer trozo) y `montar.py` la dibuja.
- `{"t": "capitulo", "n": 2, "de": 5, "texto": {"en": "PIN STACKS"}}`: barras de progreso arriba y el nombre del paso.

Los subtitulos van abajo (`"y_sub": 1560` en cada escena) para no pisar los capitulos.

## Probar en local

    blender -b -P motor/blender/pintar.py -- episodios/ysiNNN.json voz.json salida/     # HOJA=2,8,15 solo esos segundos
    python3 motor/blender/montar.py voz episodios/ysiNNN.json en voz/
    python3 motor/blender/montar.py video episodios/ysiNNN.json en voz/ salida/ final/

Sin `MOTOR3D=cycles` pinta con EEVEE (rápido con tarjeta gráfica, para revisar). En GitHub, a mano: `workflow_dispatch` de
"Shorts en Blender" con los ids, o una rama `claude/**` que toque `motor/blender/render.txt`.

## Archivos

- `comun.py`: materiales, piezas, luces de estudio del canal, cámara.
- `pintar.py`: lee el episodio y los tiempos de la voz y pinta los fotogramas (todos o un `TROZO=i/n`).
- `montar.py`: `voz` (narra y guarda tiempos) y `video` (fotogramas + rótulos + subtítulos + audio) con el `render.py` de siempre.
- `mecanismos/*.py`: una clase `Mecanismo` con `ACCIONES` y `fotograma(b3d, p, t, f)` que devuelve cámara, punto al que mira y lente.
- `validar.py`: comprueba los episodios sin Blender.
