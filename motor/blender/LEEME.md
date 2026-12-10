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
| `planeta` | la Tierra, la Luna, el espacio (y si... sin océanos, Luna más cerca, planeta helado) | general, de_cerca, luna, luna_cerca, alejarse, noche, acercarse; opciones `oceanos`, `luna_dist`, `hielo` |
| `adn` | genes, herencia, clones, mutaciones | general, de_cerca, gira, se_abre, mutacion, lejos |
| `agujero_negro` | agujeros negros, gravedad, caer al espacio | general, de_cerca, gira, lejos, cae, horizonte, crece |
| `asteroide` | meteoritos, dinosaurios, impactos, defensa planetaria | general, de_cerca, gira, lejos, viaja, entra, choque, desvia |
| `atomo` | atomos, energia nuclear, de que esta hecho todo, el vacio | general, nucleo, electrones, excitado, se_parte, vacio |
| `bateria` | pilas, cargar el movil, baterias que se hinchan, energia | general, de_cerca, gira, lejos, carga, descarga, vacia, chispa, hinchada |
| `celula` | celulas, cuerpo humano por dentro, division, energia del cuerpo | general, de_cerca, gira, lejos, mitocondria, divide, nucleo |
| `chip` | ordenadores, procesadores, datos, calor de los aparatos | general, de_cerca, gira, lejos, arriba, datos, calor, dentro |
| `cohete` | viajes espaciales, despegues, fases del cohete | general, de_cerca, gira, lejos, bajo, motores, despega, sube, separa |
| `corazon` | latidos, ejercicio, sustos, la sangre | late, rapido, parado, de_cerca, sangre, electro, lejos |
| `dado` | azar, probabilidad, apuestas, suerte | general, de_cerca, gira, lejos, lanza, canto, muchos, lento |
| `diamante` | diamantes, presion, brillo, valor | general, de_cerca, gira, lejos, arcoiris, carbon, cae |
| `diente` | dientes, caries, dolor de muelas, esmalte | general, de_cerca, gira, lejos, corte, caries, dolor, brilla |
| `hielo` | derretir y congelar, agua, temperatura | general, de_cerca, gira, lejos, derrite, congela, charco, gotea |
| `hucha` | ahorrar, gastar, romper la hucha (canales de dinero) | general, de_cerca, gira, lejos, ahorra, agita, rompe, vacia |
| `iceberg` | icebergs, Titanic, deshielo, lo que no se ve | general, de_cerca, gira, lejos, debajo, derrite, parte, barco |
| `iman` | imanes, magnetismo, brujulas, atraer y repeler | general, de_cerca, gira, lejos, atrae, campo, repele |
| `monedas` | dinero, interes compuesto, inflacion, perderlo todo | general, de_cerca, gira, lejos, crece, encoge, llueven, una, cero |
| `movil` | moviles, notificaciones, bateria, pantallas rotas | general, de_cerca, gira, lejos, apagado, enciende, notificaciones, bateria, roto, vibra |
| `neurona` | el cerebro, nervios, pensar, reflejos | general, de_cerca, gira, lejos, senal, sinapsis, apagada, red |
| `ojo` | la vista, pupilas, parpadear, ceguera | general, de_cerca, gira, lejos, dilata, contrae, parpadea, mira, cerrado |
| `pulmones` | respirar, aguantar la respiracion, humo, altura | general, de_cerca, gira, lejos, respira, jadeo, humo, alveolos, aguanta |
| `reloj` | el tiempo, llegar tarde, parar el tiempo, medianoche | general, de_cerca, gira, lejos, deprisa, atras, parado, medianoche |
| `reloj_arena` | tiempo que se acaba, cuentas atras, esperar | general, de_cerca, gira, lejos, cae, vuelta, acaba, parado |
| `satelite` | satelites, GPS, senales, basura espacial | general, de_cerca, gira, lejos, paneles, senal, orbita, cae |
| `sistema_solar` | planetas, orbitas, alineaciones, escala del espacio | general, de_cerca, gira, lejos, arriba, tierra, saturno, jupiter, alineados, rapido |
| `sol` | el Sol, llamaradas, que pasaria si se apaga o crece | general, de_cerca, gira, lejos, llamarada, manchas, tierra, apaga, gigante |
| `tormenta` | rayos, truenos, lluvia, electricidad del cielo | general, de_cerca, gira, lejos, lluvia, rayo, relampagos, calma |
| `tornado` | tornados, viento, desastres | general, de_cerca, gira, lejos, bajo, se_forma, arrastra, escombros |
| `virus` | virus, contagios, defensas del cuerpo, vacunas | general, de_cerca, gira, lejos, ataca, multiplica, anticuerpos, muere |
| `volcan` | volcanes, erupciones, lava | general, de_cerca, gira, lejos, arriba, dormido, humea, erupcion, lava |

Biblioteca ampliada el 10/12 (30 temas nuevos). Casi todos heredan de `mecanismos/_base.py`, que les da las cámaras de
siempre: `general`, `de_cerca`, `gira`, `lejos`, `arriba`, `bajo` (y un ángulo propio para cada acción sin plano propio).
Fotos de muestra de cada acción: `blender -b -P motor/blender/muestras.py -- salida/ [mecanismo ...]` (360 px, rápido).

**Paleta del fondo** (`"blender": {"mecanismo": "...", "paleta": "lab"}`): `lab` azul de El Laboratorio (la de siempre),
`arctic` azul hielo para The Mad Maybe Lab, `ember` marrón y naranja para Historias Sin Blanca. Solo cambia el fondo y las
luces de estudio; los mecanismos con cielo propio (espacio, tormenta, tornado, iceberg...) no la usan.

Una escena puede repetir acción. El cierre en bucle se hace con la misma acción del principio (o `puerta_cerca` en la
cerradura, que termina en el plano del arranque).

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
