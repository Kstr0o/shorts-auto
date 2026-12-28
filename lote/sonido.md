# Biblioteca de sonido (28/11)

Pedido del dueño: "siempre usas la misma música de tensión; deberíamos tener una amplia gama de sonidos de fondo, efectos y música".

## Licencia de cada pista

**Todo el sonido de los canales se sintetiza con nuestro propio código** (ondas, ruido filtrado y envolventes con numpy). No hay
ni una muestra, bucle ni pista descargada o de terceros: no existen archivos de audio en el repo. Por eso:

- Autoría y derechos: 100 % nuestros (obra original generada por código propio). No hay licencia de terceros que cumplir ni atribución.
- Content ID: no puede haber coincidencias, porque ninguna pista existe fuera de nuestros vídeos.
- Monetización: sin restricciones. Peso en el repo: 0 MB (solo código).

Excepción (28/12, decisión del dueño): sus canciones, efectos y memes. Son de otros autores, así que **no se suben nunca a este repo**.

## Canciones, efectos y memes del dueño (28/12)

Viven en el repo privado `estudio-animacion`, carpeta `material/` (`catalogo.json` dice qué canción es cada número y en qué ánimos entra).
Los workflows la leen con `ESTUDIO_TOKEN` y la pasan en `MUSICA_DIR`; sin ella suena la música sintetizada de siempre.

- Cada ánimo tiene varias canciones (casi todos 3 o 4) y rotan con el número del vídeo. Una por Short; en un largo, bloques de 1 minuto o más.
- El `.json` que acompaña a cada vídeo lleva `"musica": ["m05"]`. Si YouTube reclama una, `"baja": true` en el catálogo y no vuelve a sonar.
- Ojo: un Short de más de 1 minuto con una reclamación activa se bloquea en todo el mundo
  (https://support.google.com/youtube/answer/15424877). El dueño lo sabe y ha elegido usarlas todas y mirar qué pasa.

## Cómo se elige (sin repetir)

Cada vídeo tiene un número que sale de su id (`lab005` → 40, `lab005_s2` → 42, `his013` → 104). Con ese número:

- la **música** de cada ánimo empieza en una versión distinta en cada vídeo, y cada tramo del mismo ánimo dentro del vídeo usa la siguiente;
  además se transporta de tono;
- los **efectos** rotan dentro de su familia (nunca el mismo dos veces seguidas) y cada uno suena con un tono algo distinto;
- el **ambiente** de cada sitio se elige entre varios y se mantiene todo el vídeo.

No hay azar de verdad ni memoria guardada: el mismo guion da siempre el mismo sonido y dos vídeos seguidos nunca empiezan igual.
Funciona en GitHub Actions sin IA.

## Reglas de mezcla (29/11, sacadas de cómo sonorizan los canales grandes de vídeo narrado)

- La voz manda: la música va unos 20 dB por debajo mientras se habla y sube sola en las pausas; además lleva un hueco en la zona
  de la voz (1,2-3,5 kHz) para que se entienda sin bajarla más.
- El vídeo arranca con la música ya arriba (gancho), sin subida lenta.
- La música cambia cuando cambia la emoción, no por reloj; y dentro de un tramo largo entran y salen instrumentos cada 20-40 s
  para que no sea un bucle idéntico.
- Silencio justo antes de la revelación (0,7 s) y vuelve con el golpe: carteles en Historias, `"silencio": true` en el Laboratorio.
- Efectos solo donde pasa algo (cambio de sitio, cifra, objeto, revelación), no en cada corte; nunca el mismo dos veces seguidas
  y cada uno con otro tono. Los sonidos de dibujos animados (boing, scratch) solo si el guion los pide.
- El ambiente de un sitio suena bajo y continuo mientras dure el sitio, sin cortarse en cada plano.

## Laboratorio del Y Si: largos y sus anzuelos (`motor/sonido.py`)

| Ánimo | Versiones | Sale del ambiente | Para qué |
|---|---|---|---|
| curioso | 5 | noche | explicar, plantear la pregunta |
| jugueton | 5 | alegre | humor, comparaciones absurdas |
| animado | 4 | fiesta | cuando algo sale bien, listas rápidas |
| calido | 4 | calido | emocionar |
| calma | 4 | fresco | respiro entre capítulos |
| asombro | 3 | (con `"musica"`) | la gran revelación |
| misterio | 5 | misterio | intriga |
| tension | 6 | tension | peligro |
| epico | 3 | (con `"musica"`) | capítulo final |
| triste | 3 | (con `"musica"`) | pérdida |

42 versiones de música. Instrumentos: colchón, cuerdas con trémolo, zumbido grave, piano, piano grave, marimba, pizzicato, punteo,
arpegio, bajo, pulso, campana, bombo, palmas, aro, shaker, latido y reloj.

Efectos: 5 barridos de cambio de escena (sube, corto, aire, baja, doble), 6 golpes de capítulo (grave, caída, tambor, aspira, piano,
campana) y 7 toques para textos y cifras (pop, burbuja, madera, clic, gota, dos notas, ding). Cada vídeo usa una paleta de 2 + 2 + 3.

Escuchar todas: `python3 motor/sonido.py muestra todas.wav`.

## Historias Sin Blanca: largos y sus anzuelos (estudio privado)

- Música: 14 moods (tension, suspense, mystery, dark, sad, warm, calm, hopeful, wonder, curious, playful, action, epic, triumph)
  con 3-6 versiones cada uno: **51 versiones** (antes 1 por mood, y los guiones solo usaban 4 moods).
- 77 sonidos: barridos (5), golpes y revelaciones (8), subidas (4), toques de interfaz (7), avisos y móvil (6), dinero (2), casa y
  oficina (teclado, papel, puerta, llamar, obturador, alarma, escáner), humor (scratch, boing, silbato que baja, ta-da), y 14 ambientes
  (habitación, cocina con reloj, oficina, cafetería con tazas, clase, calle con coches, tienda, parque con pájaros, atardecer, grillos
  de noche, lluvia, lluvia en la ventana, viento, zumbido).
- Cada sitio de una `escena` tiene 2-3 ambientes posibles (y otros de noche); cada `inserto` suena a su objeto; el guion puede pedir
  un sonido concreto con `"sfx"` (lista en `historias/LEEME.md`).

## Shorts diarios (Broke Toons, Mad Maybe Lab y Laboratorio, `motor/render.py`)

Desde el 29/11 llevan cama de música y barridos flojos en los cambios de escena, con la misma biblioteca (`sonido.mezclar_short`).
El ánimo sale del campo `"musica"` del episodio (`curioso`, `jugueton`, `animado`, `calido`, `calma`, `asombro`, `misterio`, `tension`,
`epico`, `triste`) o, si no está, del `tono_voz` (misterio → misterio, humor → juguetón, energia → animado, drama → tensión); sin nada,
los «Y si» van en `curioso` y las historias en `jugueton`. `"musica": false` deja el episodio solo con voz. A partir de la mitad entra
otra versión del mismo ánimo. Lo ya renderizado no cambia.
