# Lote semanal automatico

> **LOTE COMPLETO CADA MARTES (decision del dueno 24/11, manda sobre cualquier tope del prompt de la tarea).**
> Este README es la fuente de verdad del lote: cantidades, largos, originalidad y cuota. Si el prompt de la tarea dice otra cosa
> (por ejemplo "maximo 7 ysi y 7 ep" o "los largos de HSB no van en este flujo"), vale lo de aqui.
>
> **COMO SE ESCRIBE: `lote/GUION.md` (pedido del dueno 28/12: "que sean buenos guiones y que priorice el gancho lo maximo posible, da igual
> el uso y da igual el tiempo").** Leelo entero antes de la primera propuesta. Manda sobre cualquier regla de este archivo sobre ganchos,
> estructura de frases y cierres. Orden de prioridades: gancho, historia, y muy por detras la originalidad (solo no repetirnos).
> Sin topes de uso ni de tiempo: si hay que elegir entre acabar antes o reescribir, se reescribe.
>
> **LOS 4 CAMBIOS PARA TODOS LOS CANALES (pedido del dueno 22/12, manda sobre lo que diga mas abajo sobre arranque y final).**
> 1. **El fotograma 0 es el problema YA pasando**, no el momento de antes ni el personaje posando. Se mira el fotograma 0 de cada video.
> 2. **La primera frase mete al espectador dentro** ("You're returning an ugly sweater, and the lady who bought it is right behind you").
>    Nunca un nombre que nadie conoce. El nombre y el dia van despues.
> 3. **Nada quieto y nada que solo explique.** Cada frase tiene su plano con movimiento; si una frase solo aclara, aconseja o resume, se borra.
>    **El video acaba cuando acaba la historia:** sin pregunta final, sin consejo, sin moraleja y sin "vuelta a la calma".
> 4. **Un solo carril por canal.** En los Laboratorios: cosas que te pasan a ti, en tu cuerpo o en tu casa, que ya has vivido.
>
> | Canal | Como se aplica |
> |---|---|
> | Laboratorios (Y si) | `ARRANQUE` en la escena y final en el nombre o el ultimo golpe (ver `labmotor/README.md`). La primera frase es algo que te pasa a TI (en nuestras curvas pierde 2-9 %), nunca un dato (13-20 %); "¿Y si...?" en la mitad como mucho (`GUION.md`). El consejo de salud va en la descripcion, nunca se quita. |
> | Broke Toons (Toni) | Escena 0 = el sitio, las caras y el objeto de la escena donde se tuerce, contada con "you". Sin presentarlo: el dia va en el cartel (cambio 30/12, `GUION.md` apartado 0). Modelos: `ep120`, `ep121`, `ep122`. El fotograma 0 lleva ya el objeto. |
> | Historias Sin Blanca | Igual que hasta ahora ("you" y peligro desde el fotograma 0). La ultima frase es el ultimo golpe de la historia, no una pregunta. En los capitulos de los largos siguen valiendo los cortes a medias. |
> | Stud Town | `LOTE.md` de roblox-videos, apartado del 22/12. |
> | Ingenieria (PC del dueno) | Fotograma 0 = la maqueta fallando o a punto; primera frase en segunda persona con el objeto que tienes en casa; acaba en el remate. |
>
> **Que mirar:** en Studio, "Vistos frente a deslizados" (el primer segundo; la API no lo da) y el % medio visto. No hay un % magico: en
> nuestros Laboratorios pasar del 79 % no ha dado mas vistas. Comparar los Shorts desde el 24/12 con los de antes hacia el 7/1.
>
> **UNA FORMULA POR CANAL (OK del dueno 25/12, desde el lote del 29/12; manda sobre lo de mas abajo cuando choque).**
> Sale de comparar 52.751 Shorts de 515 canales virales, cada uno con los de su propio canal: los que multiplican por 10 sus vistas y se
> quedan arriba repiten UNA idea con variaciones y hacen los videos mas largos. Cambia la situacion en cada video, no la idea.
>
> | Canal | La idea de todos los guiones | Duracion | Dejar de hacer |
> |---|---|---|---|
> | El Laboratorio (es) | Que pasa dentro de TI con algo que ya te ha pasado (el chicle que te tragaste, la astilla que nunca salio, un chichon) | **7 escaleras de 35-50 s** (30/12, `GUION.md` apartado 0); 5 en 60-75 s (220-265 palabras, 20-24 escenas); 2 en 30-36 s | paises, clima, ciudades, aparatos electronicos, cerebro y dormir |
> | The Mad Maybe Lab (en) | Como hace su trabajo un aparato que usas cada dia, resuelto CON el espectador: solucion obvia, por que falla, arreglo, lo que rompe ese arreglo... y la solucion de verdad al final (como nota una maquina que tu moneda es falsa, por que se bloquean los carros del super) | **7 escaleras de 35-50 s** (30/12, `GUION.md` apartado 0); 5 en 75-120 s (270-400 palabras, 24-32 escenas); 2 en 30-36 s | traducir temas del Laboratorio, geografia, cerebro y dormir |
> | Historias Sin Blanca (en) | "I" ve u oye algo que nadie mas puede, y le toca a su familia (cuantas cenas te quedan con tu madre, una luz que se apaga con cada mentira de tu padre) | **75-100 s, historia ENTERA** (220-290 palabras) | las partes de los largos |
> | Broke Toons (en) | Toni en un trabajo o una entrevista, con una logica absurda que encaja; dos personajes y frases muy cortas | 30-45 s, nunca mas | empezar el titulo por "Day N of 100"; Navidad, Halloween y demas temporada |
> | Stud Town | `LOTE.md` de roblox-videos, apartado del 25/12 | | |
> | Ingenieria (PC del dueno) | Alguien quiere evitar un problema en su casa y cada arreglo rompe otra cosa (te roban los paquetes de la puerta, un armario que se convierte en cuarto secreto) | 75-100 s | datos tecnicos sin nadie a quien le pase algo |
>
> - **Los cortos de cada Laboratorio llevan la MISMA idea** que los largos: asi se compara solo la duracion. En el json,
>   `"formula": "larga"`, `"formula": "corta"` o `"formula": "escalera"`. Reparte los cortos por la semana, no todos juntos.
>   En el lote del 29/12 cuentan como cortos los que ya estaban escritos y sin planificar (ysi306 y ysi308 en ES, ysi314 y ysi315 en EN).
> - **Voz larga probada el 25/12** (run 51843457971): 237 palabras en ES salen en 64 s y 267 en EN en 72 s, con parecido 1,0 y 0,996 y 27-39 min de
>   maquina por video. Con 14 escenas, como en los cortos, cada dibujo se queda parado demasiado: por eso los largos llevan mas escenas.
> - **Alargar no es rellenar:** un solo problema que empeora. Cada frase o cambia la situacion o se borra; los datos, uno por escalon.
>   La respuesta de la primera frase no llega hasta el ultimo cuarto.
> - **Historias Sin Blanca, como se escribe:** los 4 largos siguen igual, pero **SIN `"partes": true`**. Cada largo lleva **4 Shorts**
>   `hisNNN_s1_en` ... `_s4_en` (`"formato": "vertical"`, el mismo `"estilo"` que su largo, sin "Part N"), que ocupan las 4 horas de siempre. Cada uno
>   es una historia completa con la idea de la tabla: UNA regla, alguien de la familia en juego, giro y final cerrado. **No hace falta que salgan de la trama del largo**;
>   pueden reusar sus sitios y su reparto. Ya no hay anzuelos de reserva: los 4 se publican.
>   `his035` ya estaba escrito con partes: quitarle `"partes": true` y cambiar sus 2 anzuelos por 4 Shorts de estos antes de planificarlo.
> - **Broke Toons, titulo:** primero la situacion y el dia al final, entre parentesis: "He Wants a Refund for the Sandwich He Ate (Day 112)".
>   En el video, el dia va en el cartel del saldo, no en la voz (30/12).
> - **Titulos del Mad Maybe Lab:** valen tambien "How a [thing] Knows [X]", "Why [thing] [does X]" y "Where Do [things] Go?".
> - **No repetirse sigue mandando:** misma idea no es mismo tema. Antes de escribir, buscar el mecanismo en `episodios/*.json`.
> - **Cuando se juzga:** con los 10 primeros juntos, nunca con uno. Si alguno pasa de 5.000 vistas o la mediana del canal se triplica, 10 variaciones mas
>   de esa premisa. Si todo sigue igual, se cambia la idea dentro del mismo nicho.
>
> **TITULOS CON PLANTILLA (pedido del dueno 25/12, desde el lote del 29/12).** Todos los titulos nuevos salen de una plantilla de
> la tabla de "Titulo y cartel" (mas abajo). Lo ya programado no se cambia.
>
> **TEMAS DISTINTOS EN CADA LABORATORIO (decision del dueno 2/12, desde el lote del martes 8/12).** Ya no se escribe un ysi en es + en: cada
> episodio ysi lleva `"idiomas": ["es"]` (solo El Laboratorio) o `"idiomas": ["en"]` (solo The Mad Maybe Lab), con solo ese idioma en
> `titulo`, `descripcion`, `tags` y `texto` de las escenas, y `config.json` reparte cada idioma en su propio hueco (`series.ysi.por_idioma`).
> Ningun tema compartido entre los dos canales: Mad Maybe Lab prioriza sus "Why...?" de ingenieria/objetos cotidianos y espacio.
> En `propuestas.json` de cada ysi pon `"idiomas"` y el `titulo` en LOS DOS idiomas (el del otro canal es la traduccion del tema): la
> comprobacion de originalidad lo compara tambien con los videos del otro canal y, si falta, lo deja en "incompleto" (no entra). Los ysi sin `idiomas` (antiguos, es + en)
> ya no entran en el plan. Lo ya subido no se toca.
>
> **ARRANQUE DEL LOTE (decision del dueno 16/12).** El lote ya no espera al cron del miercoles 06:00 (GitHub llego a retrasarlo casi 11 h).
> Como ULTIMO paso del martes, con todos los guiones ya en main: en este repo escribe la fecha del martes (`AAAA-MM-DD`) en
> `lote/disparo.txt`, haz commit y push a main; en Kstr0o/roblox-videos haz lo mismo con `disparo.txt` (ver su `LOTE.md`). Ese push
> arranca `lote_semanal.yml` y `lote.yml` al momento. Escribelo una sola vez: cada cambio de ese archivo lanza el lote entero.
> El cron del miercoles queda de reserva: si el disparo es de los ultimos 3 dias, no hace nada.
>
> **4NQ1N GAMES ENTRA EN EL LOTE (decision del dueno 8/12).** El mismo martes, despues de los guiones de aqui, se escriben
> las historias del canal 4NQ1n Games (Shorts de muñecos de bloques en ingles) en el repo **Kstr0o/roblox-videos**:
> **7 por semana** (1 al dia; pasa a 14 cuando el dueno lo diga). El procedimiento completo esta en `LOTE.md` de ese repo
> (skill de historias en `skill/`, lecciones en `lab/lessons.md`, cola en `cola.json`). Su render y su subida los hace
> el workflow `lote.yml` de roblox-videos, que arranca con el mismo disparo del martes que este lote. Nada de Roblox se
> promociona en los otros canales.
>
> **Objetivo: 2 Shorts al dia en cada uno de los 4 canales + 4 largos por semana.** Cada martes, de primeras, se escribe:
>
> | Que | Cuantos | Canal(es) | Donde |
> |---|---|---|---|
> | Y si en espanol (`ysiNNN`, `"idiomas": ["es"]`) | **14** | El Laboratorio del Y Si (es) | `episodios/` + `lote/cola_auto.json` |
> | Y si en ingles (`ysiNNN`, `"idiomas": ["en"]`) | **14** | The Mad Maybe Lab (en), con temas DISTINTOS a los del Laboratorio | `episodios/` + `lote/cola_auto.json` |
> | Toni "Day N" (`epNNN`, solo en) | **14** | Broke Toons | `episodios/` + `lote/cola_auto.json` |
> | Largos del Laboratorio (`labNNN_es`) | **2** (lunes y viernes 18:00) con **3 anzuelos** cada uno | Laboratorio | `largos/` + `lote/cola_largos.json` |
> | Largos de Historias Sin Blanca (`hisNNN_en`) | **4** (lunes, miercoles, viernes y domingo 17:00) con **4 Shorts de historia entera** cada uno (`_s1_` a `_s4_`), sin partes | Historias Sin Blanca | `historias/` + `lote/cola_largos.json` |
> | Shorts de ingenieria (`cutNNN`) | **0 en este lote** (ver INGENIERIA CON MAQUETAS REALISTAS DEL PC) | A Deeper Look Into Engineering e Ingenieria a Fondo | se hacen en el PC del dueno, fuera del lote |
>
> - Los Shorts de Historias Sin Blanca son los 4 `_sN_` de cada largo (historias enteras, ver UNA FORMULA POR CANAL) = 16 por semana = 2-3 al dia,
>   en las 4 horas de `lote/config.json` (`largos.his.anzuelos`).
> - El Laboratorio recibe 14 Y si + 6 anzuelos de sus largos (algun dia sale un tercero: esta bien).
> - Antes de elegir ids, mira la rama `listos` (`gh api repos/Kstr0o/shorts-auto/git/trees/listos`): ahi hay ids que no estan en `episodios/`.
>   La deuda y el dia de Toni siguen al ultimo `epNNN_en.json` de `listos`.
>
> **Originalidad con cuota (todo pasa por ella, sin excepcion):**
> - Propuestas: unas 1,4 por guion (~20 Y si, ~20 Toni, 3 Lab, 3 HSB). Cada Y si gasta 2 busquedas (es y en), el resto 1.
> - Tope por ejecucion de `originalidad.yml`: 30 busquedas (~3.000 unidades). Como mucho **3 ejecuciones el martes (~90 busquedas, ~9.000 unidades)**,
>   lanzadas una detras de otra (esperar a que acabe cada una y hacer `git pull`). Orden: primero largos y Toni (1 busqueda), luego Y si.
>   La cuota de la API se reinicia a las 09:00 Madrid: lo que se gaste el martes por la noche comparte dia con la subida del miercoles 06:00.
>   Si se acaba la cuota (sale `"parcial": true`), seguir la regla de siempre (1 busqueda web por tema y escribir).
> - Rondas: los "cubierto" cambian de angulo y se comprueban una segunda vez como mucho; si aun asi faltan guiones, se proponen temas NUEVOS
>   (no es una tercera ronda del mismo tema) hasta llegar a la cantidad, dentro del tope de ejecuciones.
> - Si no se llega a la cantidad con la cuota del dia, se dice en el resumen cuantos faltan y se completan al dia siguiente despues de las 09:00
>   (comprobacion, guiones, commit y una ejecucion de `lote_semanal.yml` con `hoy` = fecha del martes para que planifique y renderice lo nuevo).
> - Minutos de Actions: el repo es publico (no gastan); aun asi, una sola ejecucion extra de `lote_semanal.yml` como mucho.
>
> **Prompt de la tarea programada (lo cambia el dueno):** "Sigue lote/README.md como fuente de verdad (seccion LOTE COMPLETO CADA MARTES):
> cantidades, largos de Historias Sin Blanca, originalidad y cuota. Los guiones se escriben con lote/GUION.md: el gancho es lo primero.
> Sin topes propios de uso ni de tiempo."

> **TEMAS DE LOS LARGOS (OBLIGATORIO desde el lote del martes 1/12, decision del dueno 29/11).**
> Los temas de los largos ya estan elegidos y comprobados: estan en `lote/temas_largos.json`. No se proponen temas nuevos de largos
> mientras queden en esa lista; se coge el siguiente sin `"hecho": true` de cada lista, con SU id (ya sale "unico" en `lote/originalidad.json`,
> no hace falta volver a comprobarlo), y al escribirlo se marca `"hecho": true` en el mismo commit.
> - **Laboratorio = batallas y tacticas reales representadas tal cual** (lista `laboratorio_batallas`: tortuga romana, caballo de Troya,
>   Cannas, Agincourt, Cajamarca, Termopilas). El dueno quiere ver la accion dibujada (monigotes, casas, murallas, escenarios, tramos 3D)
>   y no mapas y cifras todo el rato. Se escriben SOLO si el motor de largos ya sabe dibujar batallas (formato documentado en `largos/LEEME.md`
>   o en el motor 3D de `motor/tres/` ya fusionado en main). Si aun no existe ese formato, ese martes los 2 largos del Laboratorio salen de
>   `laboratorio_reserva_mapas` (motor de mapas de siempre) para que el lunes y el viernes no queden vacios.
> - **Historias Sin Blanca = cambio de cuerpo con giro propio y premisas de la misma familia** (lista `historias`, en ese orden).
> - Sonido (dueno 29/11): efectos repetidos pocos y espaciados; muchas flechas o golpes seguidos cansan.
> - Cuando se acaben las listas, se vuelve a proponer temas como siempre, en el mismo estilo (batallas reales en el Laboratorio).

> **HISTORIAS SIN BLANCA: FORMATO DE SERIE POR PARTES Y MUCHA MAS VARIEDAD (OBLIGATORIO desde el lote del 8/12, decision del dueno 6/12).**
> El dueno estudio una serie de TikTok que le engancho entera (formato, no historia: nunca copiar tramas ni personajes de nadie y todo
> pasa por originalidad). Se aplica a los CUATRO largos de HSB de cada semana (3D, `largos3d/`):
> 1. **ANULADO desde el lote del 29/12 (OK del dueno 25/12: las partes se quedan en 17 vistas): los largos van sin `"partes": true`; siguen los 4 capitulos.**
>    Antes: **Partes en TODOS los largos HSB (decision del dueno 6/12 22:24; 4 largos por semana desde las 22:26):** los CUATRO largos HSB llevan `"partes": true` y
>    el lote corta cada largo en Shorts verticales `hisNNN_pN_en` (titulo arriba, el video en una ventana, "Part N" y la palabra dicha
>    en grande debajo) y los programa en las 4 horas de los anzuelos. Por eso cada largo tiene **exactamente 4 capitulos**
>    de ~2:15-2:45 (9-11 min en total, ~1.450-1.700 palabras). Ademas lleva **2 anzuelos de reserva** (`_s1_` y `_s2_`, autoconclusivos como siempre): solo se
>    suben si el largo sale con menos de 4 partes, en el hueco de la parte que falte.
>    Para que cada parte funcione sola: capitulos (`"capitulo"`) de **2:50 como mucho** (una parte nunca pasa de 2:55; si un
>    capitulo es mas largo se corta por escenas), la **primera frase de cada capitulo repite el gancho** en una frase (quien, que le
>    pasa, que esta en juego) y **cada capitulo acaba a medias** (pregunta o giro sin resolver). Esta excepcion anula, solo para estas
>    partes, el "Prohibido Part N" de mas abajo.
> 2. **Arranque por el final:** los primeros 15-25 s cuentan el momento mas fuerte de la historia (cerca del climax) y luego
>    "let's rewind to..." con `"transicion": "rebobinar"` y un `panel` que cuenta hacia atras hasta el dia/noche 1.
> 3. **Contador que salta:** cada salto de tiempo lleva `panel` (cuenta del valor anterior al nuevo) y, si pasan varios de golpe,
>    `"transicion": "avance"`. El chip del `hud` sigue arriba.
> 4. **Datos reales dentro de la ficcion:** 1-2 por capitulo ("and here's the crazy part: this is real..."), comprobados y explicados
>    con una escena literal (`etiquetas` con lo que cambia). Hacen creible la premisa imposible.
> 5. **Muchisimos sitios y ambientes:** hay 32 sitios de historia (los 13 de siempre + 19 nuevos: bano, metro, azotea, bosque, costa,
>    coche, ascensor, gimnasio, aeropuerto, biblioteca, fiesta, desierto, nieve, espacio, callejon, pasillo, sotano, interrogatorio,
>    campamento). Por largo: **al menos 14 sitios distintos**, **las 5 horas** si la historia lo permite (dia, tarde, noche, amanecer,
>    madrugada) y al menos 4, **6+ animos** de los 13, **4+ tipos de `luz`** y **3+ `clima`**. Cada parte/capitulo con sitios y
>    personajes secundarios nuevos; 1-2 personajes (el prota y un amigo fijo que reacciona) se repiten en todos.
> 6. **Animaciones del formato:** cada 20-40 s algo que salta encima: `simbolo` (?, !, zzz, corazon, idea...), `etiquetas`, `burbuja`,
>    `anillo`, `panel`, y `transicion` (barrido, flash, zoom) al cambiar de sitio. Formato completo en `motor/tres/LEEME.md`.
> 7. El monigote de siempre se queda (le gusta al dueno). Cierre igual que hasta ahora (ultimo giro o pregunta abierta, sin despedida).

> **LARGOS MAS LARGOS Y MUCHO MAS ENTRETENIDOS (OBLIGATORIO desde el lote del 24/11, decision del dueno).**
> Los largos pasan de ~11 a **14-16 min** (salvo HSB: 9-11 min en 4 partes, ver arriba) (mas horas de visualizacion por vista y mas anuncios), pero SOLO si son mucho mas
> entretenidos: mejores escenas, mas variadas, personajes con vida y cambios de ritmo constantes. Datos nuestros: el largo de HSB
> se vio al 26 % y el del Laboratorio al 45 %; lab002 cambiaba de escena cada 13 s de media (30 % tarjetas de texto) y his008
> tenia un 36 % de primeros planos de cara. Eso es lo que hay que romper. Mismo nicho siempre.
>
> **Orden de trabajo de cada largo:**
> 1. **Paquete primero:** antes del guion, titulo (10 opciones, `titulos.py`) y miniatura/portada (que se ve y que pone, 3-4 palabras).
>    Si ninguna combinacion convence (nota baja o no se entiende a tamano de movil), **se descarta la idea** y se coge otra propuesta.
>    Se apunta en el json: `"paquete": {"titulo": "...", "miniatura": "que se ve + texto"}`.
> 2. **Promesa:** antes del segundo 30 el narrador promete algo concreto que se vera al final ("al final veras que pais sobrevive",
>    "by the end you'll know who wrote the note"). Se cumple en el ultimo capitulo. Campo `"promesa"` en el json.
> 3. **Estructura en capitulos de 2-2,5 min** (6-7 en 15 min). Cada capitulo cierra con un **re-gancho** (pregunta abierta o giro a medias)
>    que se resuelve en el siguiente; a mitad del video un **giro grande** que cambia lo que el espectador creia; nada de resumenes ni relleno.
> 4. **Interrupciones de ritmo cada 20-40 s:** cambio de sitio, cifra que sorprende, contador, comparacion visual, efecto de sonido,
>    cambio de musica o de plano de camara. Nunca mas de 6 s (HSB) o 9 s (Laboratorio) en la misma escena.
> 5. **Variedad:** ningun tipo de escena mas del 25-28 % del video ni 3 veces seguido; HSB con al menos 16 planos distintos y
>    **3-5 planos nuevos** en `historias/hisNNN.js` (sitios o personajes que la biblioteca no tiene; 1 basta si el largo usa 8+ escenas montadas); Laboratorio con los 8 tipos de escena.
> 5b. **Fondos que acompanen la emocion (pedido del dueno 24/11):** nada de un solo color todo el video. Laboratorio: `"lugar"` (cielo, casa, clase,
>    parque, ciudad, laboratorio, espacio, playa) y `"ambiente"` (alegre, calido, fiesta, fresco, misterio, tension) segun el momento. HSB: escenarios
>    variados y `"lugar"` en los planos `face` (ver `historias/LEEME.md`); momentos alegres con sitios luminosos, no siempre la noche roja.
> 5d. **Sonido que acompane la emocion (pedido del dueno 28/11: "siempre usas la misma musica de tension"):** HSB: `"musica"` con
>    al menos 6 moods distintos por largo (tension, suspense, mystery, dark, sad, warm, calm, hopeful, wonder, curious, playful, action,
>    epic, triumph), sin repetir el mismo en dos tramos seguidos, y un `"sfx"` en el plano cuando la frase nombra un sonido (llaman a la
>    puerta, llega un mensaje). Laboratorio: `"ambiente"` variado (de el sale la musica) y `"musica": "asombro"` / `"epico"` en los picos.
>    **Shorts diarios:** `"musica"` en el episodio con el animo que pida el tema (curioso, jugueton, animado, calido, calma, asombro,
>    misterio, tension, epico, triste); no pongas siempre el mismo.
>    Las versiones de cada mood y los efectos rotan solos; no hay que elegirlos. Ver `lote/sonido.md`.
>    **Canciones del dueno (28/12: "usa todas las musicas de fondo"):** con ese mismo `"musica"` suena una de sus 21 canciones, y rotan
>    solas. **Pon `"musica"` en TODOS los episodios, tambien en los Y si del LabMotor**, pensando en la historia (un Y si inquietante:
>    misterio, no curioso). Una cancion por Short; en un largo cambia como mucho cada minuto. `"musica": false` si el video gana sin ella.
>    `siniestro` lleva voz cantada: solo una escena de miedo casi sin locucion.
>    **Efectos y memes suyos, solo en Broke Toons y con cuentagotas ("si implementas todo va a ser una mierda de video"):** en la escena,
>    `"sfx"` (suena al acabar la ultima palabra: bruh, caja, incomodo, fuera, nivel, foto) y `"meme"` (reaccion a toda pantalla con la
>    ultima frase, ~1 s: gato_triste, gato_habla, gato_agobiado, gato_pop, gato_mira, emo_risa, emo_facepalm, emo_sospecha, emo_trauma).
>    Tope por video: 1 meme y 2 efectos (lo mira `motor/guion.py`); por lote: meme en **4 de los 14** como mucho y sin repetir el mismo.
>    Solo si remata el chiste; nunca en la escena 0 ni en la ultima. Modelo: `ep107`.
> 5e. **Como lo hacen los canales grandes de video narrado (repaso 29/11):** (1) antes de cada dato, 1-2 frases de **que esta en juego**
>    (por que importa al protagonista o al espectador); el dato es el premio. (2) Como mucho **2 preguntas abiertas a la vez**, y cada una
>    se cierra en 3-5 min: nada de promesas que no se cumplen. (3) **Ningun nivel de energia dura mas de 3-4 min:** tras un tramo intenso
>    (1-2 min) va un respiro corto, y al reves; la musica y el sitio cambian con el. (4) Los primeros 30 s cumplen exactamente lo que
>    prometen titulo y miniatura. (5) **Guinos que vuelven:** un gesto, frase u objeto del personaje fijo (el Doc, el protagonista) que
>    reaparece 2-3 veces por video y de un video a otro.
> 5c. **Escenas de verdad (pedido del dueno 25/11, tras estudiar 5 videos de animacion que enganchan):** HSB se cuenta con
>    `escena` (sitio completo + personajes + hora + rotulo "SITIO · HORA") y planos `{"t": "escena"}`: el montaje corta cada 2-3 s
>    alternando general, medio, primer plano y hombro. 8-12 sitios distintos por largo (cambio cada 30-90 s), dialogos cortos con `habla`,
>    `etiquetas` para presentar personajes, un `marcador` que cambia cada 30-60 s (el "ding" de la apuesta), un `inserto` (movil, factura,
>    carta, billetes, reloj, llaves) cada ~1 min y `cartel` para las cifras fuertes. Laboratorio: `"rotulo"` (sitio · momento) en la frase
>    que abre cada capitulo y un `hud` que cambie cada 30-60 s (salta y suena al cambiar). Ver `historias/LEEME.md` y `largos/LEEME.md`.
> 6. **Personajes (HSB):** al menos 3 del reparto con nombre y un objetivo propio que choca con el del protagonista; sus frases se cuentan
>    con su reaccion en pantalla (cara, gesto o sitio distinto), no siempre la cara del protagonista.
> 7. **Picos al 25, 50 y 75 %** del video (la revelacion o cifra mas fuerte de cada tramo) y, cada 2-3 min, volver a la premisa
>    con una frase ("y todo esto, recuerda, porque..."). En el Laboratorio marca la frase de cada gran revelacion con
>    `"silencio": true` (la musica se corta justo antes: contraste). Nada de despedida: el video acaba en el ultimo giro o en una pregunta abierta.
> 8. **Comprobar:** `python3 motor/ritmo.py <largo>.json` (sin IA) y corregir hasta **0 avisos**; despues el `--validar` de siempre.
>    Si no puedes ejecutar python, aplica las mismas cifras a ojo.
>
> **Laboratorio: ideas de otro mercado (desde el 24/11).** `lote/nicho.md` trae ahora largos en ingles de canales pequenos marcados
> "(semilla)" y la columna vistas/subs (mas de 1 = el video gano por la idea). Se adapta la ESTRUCTURA al espanol (tipo de premisa,
> escala, orden de la revelacion), nunca el tema ni el titulo traducido; y pasa por originalidad en espanol como todo.

> **MEJORAS DEL ANALISIS DEL 24/11 (OBLIGATORIAS desde el lote del 24/11, aprobadas por el dueno).**
> Datos: los Shorts enganchan bien en el segundo 0 (pierden 1-20 %, sano) pero se van en el medio y en el FINAL.
> El cierre "vota / sigueme / follow for part 2" es la mayor caida del video en 8 de 15 curvas del Laboratorio y casi no da comentarios.
> Se miden en la revision del 30/11 (Broke Toons el 7/12). Nada de cambiar de nicho.
>
> **Para TODOS los Shorts (episodios, historias y anzuelos):**
> - Prohibido terminar con "vota el siguiente", "sigueme para el proximo", "follow for the next what if", "follow for part N",
>   "comment it" o cualquier peticion. La ultima frase hablada **cierra en bucle**: prepara o repite la idea de la primera,
>   de forma que al volver a empezar el video suene a continuacion.
> - La pregunta para comentar (si la hay) va **escrita en pantalla** con una capa `{"t": "cartel", "texto": "...", "y": 1540}`
>   en una escena del MEDIO (la 3 o la 4), no al final; y se repite en el comentario fijado. No se dice en voz.
>
> **Por canal:**
> - **El Laboratorio del Y Si:** 30-35 s (unas 80-95 palabras). Cierre en bucle, sin "vota/sigueme".
> - **The Mad Maybe Lab:** (la primera frase, desde el 28/12, segun `GUION.md`.) Abrir con un dato ("There is a 660 ton ball...", "30 days in total darkness...") pierde el 17-20 % en el gancho;
>   abrir con la pregunta, el 4-8 %. 30-35 s. Cierre en bucle.
> - **Historias Sin Blanca:** historias CERRADAS en un solo Short de **20-25 s** (premisa, giro y final que enlaza con el inicio).
>   (Desde el 29/12, 75-100 s: ver UNA FORMULA POR CANAL.) Prohibido "Part N", "Parte N" y series por partes en Shorts (las Part 1 se quedaron en 3-8 vistas y las ultimas partes en 31-37 % visto).
>   Bucles temporales, cuentas atras y poderes funcionan (938-1.143 vistas, 80-87 % visto los de 22-33 s).
>   Los anzuelos de los largos tambien son autoconclusivos (20-30 s) y mantienen su plano `outro` FULL STORY, que dura poco.
>   Los de HSB se cuentan por escenas como el largo (1-3 sitios con `rotulo`, `marcador` que cambia, un `inserto` o `cartel`); los del
>   Laboratorio llevan `rotulo` en la primera frase y un `hud` que cambie (salta y suena). Los Y si siguen con su estilo de infografia.
> - **Broke Toons:** Toni "Day N" en **30-35 s como mucho** (unas 75-90 palabras): se alargo a 46-54 s y se hundio (11-231 vistas).
>   La pregunta "what should Toni do next?" va como cartel en pantalla en la escena del medio y en el comentario fijado,
>   NO como frase final (era la mayor caida en 6 de 10 curvas). Seguir haciendo lo que proponen los comentarios: es lo que mejor funciona.

> **DIBUJOS QUE CUENTAN LO QUE DICE LA FRASE (OBLIGATORIO desde el lote del 1/12, pedido del dueno 29/11).**
> Cada escena dibuja LITERALMENTE lo que dice su frase: quien (el prota u otro personaje), que hace, con que objeto y que consecuencia.
> Nada de decorados genericos (una mesa, una sirena, un cartel solo). Si la frase lo cuenta, se ve.
> Ejemplo del dueno: "Apoyas la mano en la sarten. Te enteras al ver la ampolla" NO es una mesa: es el prota con la mano en la sarten
> al fuego (`cocina` + `prota` con `brazo: agarra`) y despues mirandose la mano quemada (`prota` con `brazo: mira_mano`, `herida: mano`,
> `cara: sorpresa`). "Te muerdes la lengua desayunando y sigues masticando" = prota comiendo (`brazo: boca`, `lleva: "🥪"`, `herida: lengua`).
> "Andas con un tobillo roto" = prota caminando (`x` animada) con `herida: tobillo`. Muestra completa: `muestras/lit045.json`.
>
> **Y SI CON EL LABMOTOR, FORMATO DEL PIE Y EL POMO (decision del dueno 20/12: "que los videos de los canales de laboratorio sean todos asi"):**
> TODOS los Y si de los dos Laboratorios (los 14 ES y los 14 EN) se hacen con el LabMotor (`labmotor/`, lee su `README.md` entero antes de
> escribir el primero). Para los Y si, este bloque manda sobre los de abajo (2D, motor 3D de los largos y Blender): ya no se escriben
> `largos3d/ysiNNN.json` ni `"blender"` para ellos. Ejemplos aprobados: `labmotor/ejemplos/pie.json` + `labmotor/escenas/pie.py` y `pomo`.
> - **Episodio** `episodios/ysiNNN.json`: `serie`, `idiomas` (`["es"]` o `["en"]`), `titulo`, `descripcion`, `tags`, `originalidad`, `gancho`
>   y `"labmotor": {"escena": "ysiNNN"}`. Cada entrada de `escenas` es UNA frase del guion (`{"texto": {"es": "..."}}`), escrita
>   segun `GUION.md` (primero el guion entero, despues la escena que lo dibuja; ya no hay plantilla fija de frases). Sin `capas`. Numeros escritos con letras, como se dicen.
>   28-43 s narrados (90-140 palabras; el 28/12, 137-141 palabras salieron en 40-43 s) en los `"formula": "corta"`; los `"larga"`, con las frases y palabras de UNA FORMULA POR CANAL.
> - **Escena** `labmotor/escenas/ysiNNN.py` con el contrato del README (`TX` con los textos de pantalla del idioma del video, `frame(t)`,
>   `sonidos(...)`), dibujando LITERAL lo que dice cada frase como en pie y pomo: el personaje en su sitio, corte al interior con camara
>   que se acerca, rotulos-pildora que siguen al objeto. Fondos pintados de la biblioteca `labmotor/fondos/lab/` (260, ver
>   `catalogo.json`): `fondo('<id>')` con un `escenario` que pegue con la pregunta y un `interior` que pegue con el mecanismo.
>   Varia los fondos: que no se repita el mismo escenario dos dias seguidos en el mismo canal. `estallido.png` y `dark()` siguen valiendo.
> - **Comprobar sin voz:** `python3 labmotor/montar.py ysiNNN_es /tmp/lab --seco` y MIRAR `/tmp/lab/ysiNNN_es/prev.jpg` (2 fotogramas por
>   frase): que cada frase ensene lo que dice, que nada se corte ni se tape con los subtitulos. Si la escena falla, se arregla antes del commit.
> - El lote hace la voz (clonada: `voz/qwen/es_voz.wav` en ES; `labmotor/voz/en_ref.wav` en EN, un 9 % mas lenta), 3 tomas con Whisper,
>   la hoja y el video en `labmotor.yml` (`lote/render_lab.json`). Si ninguna toma llega a 0,98 de parecido, ese video no sale y el resto sigue.
>   Las hojas de revision quedan 14 dias como artefacto `hoja-<video>` de la ejecucion del lote.
> - Originalidad, gancho y cuota igual que siempre. `literal.py` y `ritmo.py` no aplican a estos episodios (no tienen capas).
> - **RESERVA HECHA POR ADELANTADO (20/12, pedido del dueno: "dejar hechas muchisimas escenas").** Puede haber Y si del LabMotor ya
>   escritos, con la comprobacion hecha, en la cola y sin planificar. ANTES de proponer temas, cuenta cuantos hay por idioma:
>   ```
>   python3 -c "import json,os;c=json.load(open('lote/cola_auto.json'));ya={v['video'].rsplit('_',1)[0] for v in json.load(open('lote/plan.json'))['videos']};r={'es':0,'en':0}
>   for e in c:
>    f='episodios/'+e+'.json'
>    if e.startswith('ysi') and e not in ya and os.path.exists(f):
>     d=json.load(open(f))
>     if 'labmotor' in d: r[d['idiomas'][0]]+=1
>   print(r)"
>   ```
>   y escribe SOLO los que falten hasta 14 ES + 14 EN (si ya hay 7 ES, escribe 7 ES). Los de la reserva no vuelven a pasar por la
>   originalidad. Los que quedaban (ysi306, 308, 314 y 315) se reescribieron el 28/12 con `GUION.md`, igual que ep097, ep107, ep108 y ep109: salen tal cual. Reserva del 20/12 (completa, 14 + 14): ES ysi251, 268, 278, 279, 280, 288, 291, 292, 293, 294,
>   303, 304, 306, 308; EN ysi270, 273, 275, 282, 283, 285, 297, 298, 299, 301, 302, 311, 314, 315
>   (ysi263, 265 y 287 quitados: repetian ysi190, ysi157 y ysi134 de nuestros canales; `originalidad.py` no lo vio porque solo
>   compara titulos: antes de escribir, busca tambien el MECANISMO en `episodios/*.json`, en los dos idiomas).
>   Quemados (propuestos y no escritos, no reusar): ysi242-250, 252-267, 269, 271, 272, 274, 276, 277, 281, 284, 286, 287,
>   289, 290, 295, 296, 300, 305, 307, 309, 310, 312, 313, 316, 317.
>   Escritos el 29/12 y en cola: ysi318-329 (ES), ysi333-344 (EN), ep110-119. Escritos el 30/12 y SIN planificar, para el lote del 5/1 (cuentan dentro de sus 14): ysi346-348 (ES), ysi349-351 (EN) (solo ysi346 e ysi349 tienen ya la escena; las otras cuatro, por dibujar), ep120-122 (dias 99-101), his040_s1-_s3. Siguiente id libre: **ysi352**, **ep123** (dia 102, Toni empieza en +$889) e **his040** (el largo y su _s4) (ysi330-332 y ysi345 propuestos y no escritos, no reusar). La prueba `"prueba": "lista"` va en ysi268 (ES) y ysi301 (EN), lote del 22/12 (casillas: `lista()` en `labmotor/base.py`).
>
> **Y si (Laboratorio y Mad Maybe Lab):**
> - Cada escena lleva `"dibujo"`: una linea con lo que se ve ("El prota apoya la mano en la sarten y luego se mira la ampolla").
>   Primero se escribe el dibujo de la frase y despues las capas que lo hacen.
>   - **Cada escena en SU sitio (pedido del dueno 29/11: "no el fondo azul repetitivo").** La primera capa es
>     `{"t": "escenario", "lugar": "...", "hora": "dia|tarde|noche"}` con el sitio donde pasa la frase: `cocina`, `salon`, `dormitorio`, `bano`,
>     `calle`, `parque`, `playa`, `hospital`, `laboratorio`, `oficina`, `clase`. El suelo esta en y=1300 (pies del prota en 1330-1400).
>     Cambia de sitio cuando cambia lo que pasa (4 sitios distintos o mas por Short) y usa la hora para el paso del tiempo.
>     El fondo liso (`cielo`) solo vale si el tema ES ese fondo (espacio con `planeta`, fondo del `mar`, plano tecnico con `cuadricula`).
> - Piezas para la accion (en `motor/lab.py`):
>   - `prota` con poses `brazo`: `mira_mano`, `boca` (come o se tapa la boca), `cabeza`, `tripa`, `arriba` (los dos brazos), `agarra`
>     (coge algo delante), ademas de `abajo`, `saluda`, `taza`, `apunta`, `frente`; `herida`: `mano` (quemadura con ampollas), `tobillo`, `lengua`;
>     `suda`; `lleva`: un emoji en la mano ("📱", "🔑", "🍕"); `cara`: normal, sonrie, triste, sorpresa, miedo, seria.
>     Para que cambie de pose a mitad de frase, dos `prota` en el mismo sitio, uno con `"sale": 0.5` y otro con `"en": 0.5`.
>   - `objeto`: CUALQUIER cosa del guion como emoji grande (`"e": "🦴"`, `anim`: flota, bote, gira, late, tiembla, quieto). Si no hay pieza
>     dibujada para algo, va con `objeto`: no hay excusa para un decorado generico.
>   - `cocina` (fogon y sarten, `fuego`, `calor`, `dentro`), `fuego` (llamas), `golpe` (rayas de dolor; `tachado` = dolor que no llega),
>     `senal` (aviso nervioso que viaja y se corta con `corta`), `olor` (ondas de olor; `tachado`), y las de siempre (`cuerpo`, `persona`, `gente`...).
> - Los rotulos (`chip`, `cartel`, `hud`) acompanan al dibujo, nunca lo sustituyen. Los datos se ensenan con lo que miden
>   (`contador`, `barra`) y, si se puede, con el prota viviendolo al lado.
> - Comprobar: `python3 motor/literal.py episodios/ysiNNN.json` (sin IA) hasta **0 avisos**, igual que `ritmo.py`.
>
> **Y SI CON EL MOTOR 3D DE LOS LARGOS (decision del dueno 8/12, al ver la prueba: "me gusta mucho, hagamoslos asi"; desde el lote del 9/12):**
> **13/12: `lote.py plan` YA NO PLANIFICA ningun Y si sin `largos3d/ysiNNN.json` ni campo `"blender"`** (se queda en la cola con un aviso). Un Y si sin 3D no sale.
> TODOS los Y si de los dos Laboratorios que no vayan en Blender se escriben ademas en `largos3d/ysiNNN.json` (`motor/tres`, el motor de los
> largos HSB: monigotes con volumen, sitios 3D, luz segun el animo y camara que se mueve). Si ese archivo existe, el lote hace el video en 3D
> (`lote/render_3d.json`); el `episodios/ysiNNN.json` se sigue escribiendo igual (gancho, `literal.py`, `ritmo.py`, originalidad), pero el
> que se publica es el 3D. Muestras: `largos3d/ysi129.json` (con `ysi129.js`) y `largos3d/ysi153.json` (con `ysi153.js`).
> - **Formato:** el de `motor/tres/LEEME.md` con `"formato": "vertical"`, `"idiomas": ["es"]` o `["en"]`, el `titulo`, `descripcion`, `tags`,
>   `originalidad` y `gancho` del 2D, y cada `texto` como `{"es": "..."}` con LA MISMA frase que el 2D. Sin `hud`.
> - **Reparto:** `TU` (`{"color": "#37c8b4", "halo": "#ff7a2e"}`) es el prota ("tu"); `DOC` (bata blanca, `pelo: corto`) explica en el
>   `laboratorio` o el `hospital`; el resto, gente con otros colores.
> - **Cada escena:** cualquier sitio de la tabla del LEEME, `hora` y `animo` segun lo que pasa, y `quien` con pose, cara y objeto
>   LITERALES a la frase (igual que el `dibujo` del 2D). Los datos van sobre todo en `etiquetas` (2-4 pastillas cortas). El `panel`
>   (el recuadro con contador: `titulo`, `de`, `a`, `insignia`; un numero de 6-7 cifras va en `extra`/`extra_a` porque en el principal no
>   cabe) y los `simbolo` (`?`, `!`, `idea`...) NO en todos los Shorts (pedido del dueno 8/12): el recuadro solo en los que lo necesiten
>   (el numero es lo que cuenta el video). Los complementos visuales que ayuden a la retencion (simbolos, `burbuja`, `transicion`, `luz`,
>   `clima`, piezas propias en `ysiNNN.js`) se usan en cada video si ayudan de verdad, sin obligacion ("si quieres, pero no es obligatorio").
> - **Lo que el motor no tiene** (animales, lluvia de colores, un objeto gigante, el Sol en vertical...) va en `largos3d/ysiNNN.js`: un sitio
>   propio que envuelve uno de la biblioteca (`import {parque} from '../decorados.js'`), anade las piezas y las mueve en `mueve(t, o)` segun
>   opciones de la escena (`"abejas": "rama"`, `"cd": "oxido"`...); un objeto nuevo para la mano se anade con `OBJETOS.nombre = ...`
>   importando `OBJETOS` de `'../piezas.js'`. Ejemplos: `ysi111.js` (lluvia roja y esporas), `ysi129.js` (enjambre), `ysi140.js` (Sol
>   en vertical y Tierra), `ysi153.js` (CD gigante, oxido, capas y CD en la mano).
> - **Planos:** `cara:TU`, `medio:TU` y las camaras del sitio; ninguno en el que no se vea a nadie ni lo que dice la frase.
> - **Comprobar:** `validar` del motor sin avisos (bloque Motor 3D, abajo) y MIRAR los fotogramas de `motor/tres/_trabajo/val/`.
>
> **Y SI EN 3D CON BLENDER (decision del dueno 8/12, desde el lote del 8/12):** una parte de los Y si de los dos Laboratorios sale en 3D de verdad
> (metal, cristal, luz) pintado con Blender en GitHub. Como se escribe, todo en `motor/blender/LEEME.md`; lo minimo:
> - **Cuantos:** **hasta 12 por lote** (decision del dueno 8/12), repartidos entre LOS DOS canales (El Laboratorio y The Mad Maybe Lab, cada
>   uno con sus temas): todos los que encajen DE VERDAD en un mecanismo; ninguno forzado. El resto de Y si, con el motor 3D de los largos (bloque de arriba). Las cantidades del lote no cambian.
> - **Al FINAL de `lote/cola_auto.json`** (detras de los 2D de su idioma): asi cogen los ultimos dias de la semana y les da tiempo a pintarse
>   (cada uno ocupa 20 maquinas unos 40 min; se publican solos al acabar, sin retrasar el resto del lote).
> - **Solo temas que cuente un mecanismo de la biblioteca** (`python3 motor/blender/validar.py` los lista con sus acciones): `cerradura`
>   (como abre una llave, por que no abre otra, cuantas combinaciones), `engranajes` (fuerza contra velocidad, relojes, bicis, cajas de cambios),
>   `bombilla` (por que da luz, por que se funde, calor del filamento), `planeta` (la Tierra, la Luna, el dia y la noche, alejarse en el espacio).
>   Desde el 10/12 hay 30 mas (tabla con temas y acciones en `motor/blender/LEEME.md`): cuerpo (`corazon`, `pulmones`, `ojo`, `diente`,
>   `neurona`, `celula`, `adn`, `virus`), naturaleza (`volcan`, `tornado`, `tormenta`, `hielo`, `iceberg`, `iman`, `atomo`), espacio
>   (`sistema_solar`, `sol`, `agujero_negro`, `asteroide`, `cohete`, `satelite`), aparatos (`chip`, `bateria`, `movil`, `reloj`,
>   `reloj_arena`) y azar y dinero (`dado`, `monedas`, `hucha`, `diamante`). Con mas mecanismos, mas temas encajan: sigue sin forzar ninguno.
>   Las 61 maquetas de ingenieria (las que heredan de `_maqueta.py`: motor de coche, lavadora, grua...) son del canal de ingenieria y NO se
>   usan en los Y si.
>   El tema sigue pasando por la originalidad y la cuota como cualquier otro; si un tema no encaja en un mecanismo, va en 2D.
> - **Formato:** el episodio es un Y si normal (un solo idioma en `idiomas`, gancho, cierre en bucle, mismas reglas) mas
>   `"blender": {"mecanismo": "cerradura"}` en la raiz y, en CADA escena, `"b3d": "<accion>"` (o `{"accion": "...", ...opciones}`), que es lo que
>   se ve en 3D en esa frase. Las `capas` se escriben igual que siempre: son el **plan B en 2D** si Blender falla, y de ellas solo salen encima
>   del 3D los rotulos (`cartel`, `chip`, `contador`, `texto`), asi que la pregunta para comentar y los datos siguen en `cartel`/`contador`.
> - **Comprobar:** `python3 motor/blender/validar.py episodios/ysiNNN.json` sin errores, ademas de `literal.py` y `ritmo.py`.
>   `motor/lote.py plan` los manda solos a `blender3d.yml`; si alguno falla, sale en 2D con sus capas y el lote sigue.
>
> **INGENIERIA CON MAQUETAS REALISTAS DEL PC (decision del dueno 21/12, manda sobre todo lo de ingenieria de abajo, desde el lote del 22/12).**
> Los Shorts de los dos canales de ingenieria se hacen con las maquetas realistas renderizadas en el PC del dueno (Blender Cycles, RTX 5070),
> no con three.js rayos X ni con la tanda de Blender de Actions. Por eso el martes **no se escribe ningun `cutNNN`**, ni en ingles ni en espanol,
> no se gasta originalidad en temas de ingenieria y no se anade nada de ingenieria a `lote/cola_auto.json`. Lo ya programado no se toca.
> Esos videos se suben aparte con `cut_subir.yml` y solo con el OK escrito del dueno. Las reglas de abajo quedan como referencia del formato antiguo.
>
> **CANAL DE INGENIERIA EN EL LOTE (decision del dueno 11/12):** A Deeper Look Into Engineering (@DeeperLookEngineering, el antiguo canal de
> podcasts; token cifrado en la rama `podcasts-nube`) publica Shorts "como funciona X por dentro", pintados en Blender. Cada martes, **14**:
> - **Ids `cutNNN`** (sigue al ultimo de `episodios/`), `"serie": "cut"`, `"idiomas": ["en"]`, `"tono_voz": "misterio"`, `"musica": "calma"`,
>   `"subtitulos": "palabra"` y `"blender": {"mecanismo": "<maqueta>", "estilo": "barrio", "cielo": "dia"}` (estilo propio
>   del canal desde el 12/12: la maqueta sobre un terreno cortado con capas en un sitio con sentido para ella (`SITIO_DE` de
>   `motor/blender/barrio.py`; nunca una gran obra en un barrio), camara sin cortes y la pieza de la llamada
>   en naranja; `"cielo": "atardecer"` para variar; escenas con `"y_sub": 980`, subtitulo palabra a palabra en el centro). Solo las 61 maquetas de ingenieria (las de `_maqueta.py`, tabla en
>   `motor/blender/LEEME.md`) mas `cerradura`, `bombilla` y `cremallera`. **Una maqueta solo una vez** (mira las ya usadas en `episodios/cut*.json`).
> - **THREE.JS RAYOS X (decision del dueno 13/12, manda sobre lo de arriba):** si la maqueta ya esta portada a three.js
>   (hay `motor/tres/ingenieria/maquetas/<maqueta>.js`), el episodio lleva `"blender": {"mecanismo": "<maqueta>", "motor": "tres", "estilo": "rayosx"}`
>   (sin `cielo`) y escenas con `"y_sub": 1560`: carcasa en fantasma ambar, escenario de noche con sentido (`ESCENARIO` de la maqueta:
>   ciudad, campo, rio, mar, aeropuerto, via) y la pieza de la llamada en ambar.
>   **Un escenario distinto en cada video** (pedido del dueno 14/12, aprendido del canal de referencia: sus Shorts que despegan
>   ponen cada objeto en su sitio de verdad, y los dos que se quedaron en ~40 vistas iban sobre un fondo vacio): en `blender`,
>   `"escenario"` y `"hora"` (`noche` o `atardecer`) cambian los de la maqueta. Nunca el mismo escenario con la misma hora que el
>   Short anterior del canal (mira el ultimo `episodios/cut*.json` de ese idioma). Las piezas de coche (`freno_disco`, `diferencial`,
>   `amortiguador`, `motor_coche`) van en `"escenario": "taller"` (taller mecanico con banco, herramientas y elevador) o en
>   `ciudad`, alternando; las demas solo cambian la `hora` (sus escenarios usan otra `CAJA`). La version ES lleva los mismos. Se pinta con Chromium en `blender3d.yml` en unos minutos.
>   Las que aun no estan portadas siguen en Blender (barrio). Primero las portadas, y entre ellas **primero las de transporte y las maquinas
>   grandes con mucho mecanismo moviendose** (decision del dueno 14/12: sus favoritas son aerogenerador, tuneladora y reloj; pidio trenes,
>   vias, aviones y coche): `turbina_avion`, `tren_aterrizaje`, `cambio_agujas`, `freno_disco`, `diferencial`, `amortiguador`, `motor_coche`.
>   Maquetas nuevas en three.js (decision del dueno 14/12): **cada pieza de un color distinto** para distinguirla (nada todo blanco o ambar),
>   muy detalladas y con efectos (chispas, fluidos, humo, brillos, movimiento continuo); lo que cambia de una frase a otra (giros, agujas,
>   recogida) se calcula una vez para todo el guion (`integrar` de `base.js` o una tabla), nunca con estado entre fotogramas (el render va
>   en 20 maquinas y saltaria). El canal admite **como mucho ~8 subidas al dia** (14/12 YouTube corto con "exceeded the number of videos"). Comprobar las llamadas con `HOJA=<segundos> node motor/tres/ingenieria/pintar.js episodios/cutNNN.json voz.json sal/`
>   (voz.json de prueba: `{"escenas": [{"ini": 0, "fin": 5}, ...]}`) y mirar las hojas.
> - **Forma "problema y arreglo" (decision del dueno 12/12, desde el lote del 15/12; cut001-cut014 llevan la antigua y no se tocan):**
>   el espectador es quien lo disena: cada frase es un problema y su arreglo, y **lo que es solo se dice en la ULTIMA frase**.
>   ~115-125 palabras (~45 s, frases cortas, datos ciertos, nada inventado). Todas las escenas con `"y_sub": 1560` y `destacar` en
>   la palabra clave. En la raiz, `"nombre": {"en": "<lo que es>"}` (p. ej. "canal lock"), que `voz_pantalla.py` busca al final.
>   1. **Gancho = el problema (escena 0, accion `general`):** la maqueta entera desde el fotograma 0 y el reto en segunda persona,
>      sin decir que es ("Your boat has to climb a 20-metre wall of water."). **Siempre con una cifra concreta** en esa primera frase
>      (metros, piezas, grados, toneladas) y lo que pasa si falla (decision del dueno 13/12). `cartel` (y 330, tam 72, fija) con el reto en 2-5
>      palabras ("BOAT VS 20 M WALL"), nunca el nombre.
>   2. **3 o 4 arreglos** (`capitulo` n de 5 con el arreglo en 1-2 palabras en mayusculas: "SEAL IT", "FILL IT"): cada frase dice el
>      problema que queda y como se arregla ("But water leaks out, so you close a steel gate behind it."), con la accion de la maqueta
>      que ENSENA ese arreglo (nunca `general`, `por_dentro`, `gira`, `lejos` ni `despiece` en un paso) y UNA `llamada` a la pieza que
>      nombra esa misma frase (`pieza` de sus `PIEZAS`, `lado` izq/der, `y` 470 o 1300 alternando, `en` 0.2). El rotulo de la llamada
>      usa las mismas palabras que la voz.
>   3. **Dato de escala real** (capitulo 5): `contador` grande que sube (`"v": {"de": 0, "a": N}`, `suf` con la unidad, `pie` de 3-5
>      palabras) con una cifra verificable.
>   4. **Revelacion (ultima escena, sin capitulo, accion `funciona` o `general`):** por fin el nombre, con el detalle que reencuadra todo
>      ("You just built a canal lock, and the Panama Canal fills three of them for every ship."). Asi el final enlaza con el reto del principio.
>      **Remate con un giro de historia verificable** (quien lo invento, cuando, algo inesperado de su origen) en vez de repetir lo ya dicho
>      (decision del dueno 13/12).
> - **Todo lo que dice la voz pasa en pantalla en esa frase:** si dice que el agua entra, la accion es la del agua entrando; si
>   nombra una pieza, la llamada a esa pieza va en esa misma escena (ni antes ni despues).
> - **Temas (decision del dueno 11/12): primero las GRANDES OBRAS** (lo que mas le gusta: esclusas, presas que dan luz, juntas de
>   dilatacion de los puentes, puentes, tuneles, rascacielos, depositos de agua, gruas...). Cada semana **al menos 10 de los 14** salen de
>   las maquetas de obras: `puente_levadizo`, `tuneladora`, `deposito_agua`,
>   `amortiguador_masa`, `grua`, `aerogenerador`, `reactor_nuclear`, `ascensor`, `escalera_mecanica`, `molino_agua`, `tornillo_arquimedes`,
>   `excavadora`, `panel_solar`, `transformador`, `submarino`. El resto, objetos de casa o maquinas. Si se acaban las de obras, avisar
>   en el resumen para hacer maquetas nuevas (nunca repetir una ya usada).
> - **NUNCA temas del canal de referencia** (decision del dueno 13/12: que no parezca copia). Prohibidos:
>   cerradura, cremallera, termo, esclusa, presa o central hidroelectrica, central de bombeo (Dinorwig), junta de dilatacion, puente colgante,
>   barco de acero que flota, presa Hoover, altavoz, reloj mecanico, torre de Pisa, avion Comet, rascacielos Citicorp. Por eso las maquetas
>   `esclusa`, `presa`, `junta_dilatacion` y `puente_colgante` no se usan.
> - **Descripcion larga (decision del dueno 13/12):** 2-4 frases que explican el mecanismo con sus cifras, y al final 4-5 hashtags:
>   `#Shorts #Engineering #HowItWorks` + 2 del tema. **SIN ENLACES (decision del dueno 14/12, los dos canales):** nada de `Sources:` ni `http...`
>   (cree que YouTube ensena menos los Shorts con links); por si acaso, `motor/subir.py` los quita al subir en los canales de ingenieria.
> - **Titulo con un dato, una pieza o el reto**, sin el nombre (que no destripe la revelacion) o una plantilla de ingenieria de "Titulo y cartel" ("How X ACTUALLY Works" vale desde el 25/12). Ejemplos que
>   pasaron: ver `lote/originalidad.md`. El campo `originalidad` del json y el `angulo` de la propuesta dicen la pieza o el dato.
> - **Comprobar:** `validar.py` y `motor/blender/voz_pantalla.py` sin avisos, y que cada `llamada` caiga en pantalla: `MOTOR3D=cycles HOJA=<segundos> pintar.py` en local
>   (con `pip install bpy==5.3.1`) deja `pos.json`; si una pieza sale de la pantalla en esa accion, cambia de pieza o quita la llamada.
> - **Al FINAL de `lote/cola_auto.json`.** `config.json` (`series.cut`, `desde_dia` 3) los planifica de sabado a viernes y el lote los pinta
>   en su propia tanda de `blender3d.yml` (cada uno ocupa 20 maquinas 1-4 h); se suben solos al acabar.
>
> **CANAL DE INGENIERIA EN ESPANOL (decision del dueno 14/12): Ingenieria a Fondo (@IngenieriaAFondo3D), token cifrado en la rama
> `podcasts-nube` (`YT_TOKEN_PODCASTS_ES`).** Por cada `cutNNN` en ingles de la semana, escribe tambien su **version en espanol** como
> episodio aparte (siguiente id `cutNNN`, `"idiomas": ["es"]`): misma maqueta, mismas acciones `b3d`, mismas `pieza`, `lado`, `y` y tiempos,
> y todos los textos con la clave `es` en vez de `en` (`texto`, `destacar`, rotulos, `nombre`, `titulo`, `descripcion`, `tags`). Traduccion
> natural en espanol neutro (no literal), unidades metricas, cifras escritas como se leen, ~115-125 palabras, mismo gancho con cifra y mismo
> remate; la llamada usa las mismas palabras que dice la voz y el nombre solo sale en la ultima frase (`voz_pantalla.py` lo comprueba
> tambien en espanol). Descripcion sin enlaces ni `Fuentes:`, con `#Shorts #Ingenieria #ComoFunciona` + 2 del tema.
> Pasa por la originalidad como cualquier otro. Va en `lote/cola_auto.json` justo despues de su version en ingles; "una maqueta solo una vez"
> se cuenta por idioma. `config.json` (`series.cut`, `por_idioma`) lo pone en los huecos ES (18:00 y 21:00 Madrid, las mismas horas que el ingles).
>
> **Broke Toons (Toni):** cada escena con la pose, el sitio y el objeto de lo que pasa en la frase (Toni comiendo, pagando, mirando el movil
> con la factura...), no Toni de pie hablando delante de un fondo.
> **Historias Sin Blanca (largos y anzuelos):** la `escena` y sus personajes hacen lo que dice la linea; los `inserto` ensenan el objeto exacto
> del que se habla (la factura con su importe, el movil con el mensaje), y lo que no tenga plano va a `historias/hisNNN.js` como plano nuevo.
> **Largos y anzuelos del Laboratorio (mapas):** el tipo de escena (`v.tipo`) ensena lo que dice la frase (si compara tamanos, `compara`;
> si habla de gente, `cuadros`/`barras` de personas; si cuenta un viaje, `mapa` con `etiquetas` del recorrido), y el `doc` reacciona a lo que pasa.

> **LARGOS DEL LABORATORIO PAUSADOS HASTA QUE EL CANAL PASE DE UNOS 500 SUBS (decision del dueno 15/12, ampliando la del 1/12 que era hasta el 15/12): NO escribir ni anadir a `lote/cola_largos.json` largos `labNNN` ni sus anzuelos; el esfuerzo va a los Shorts del Laboratorio. Lo ya programado no se toca. Los largos de Historias Sin Blanca siguen igual. Lo que sigue de este bloque y del siguiente sobre largos del Laboratorio queda en suspenso hasta esa condicion.**
>
> **OBLIGATORIO CADA MARTES (decision del dueno 23/11):** la sesion de guiones escribe SIEMPRE, ademas de los Shorts, los **2 largos del Laboratorio**
> de la semana (viernes y lunes, 18:00, voz Jorge) con sus 3 anzuelos cada uno, y los anade a `lote/cola_largos.json`. Aunque el prompt de la tarea
> solo hable de episodios, esto forma parte de ella; los largos tambien pasan por la comprobacion de originalidad. Sin ellos el viernes sale vacio.
>
> **Para la sesion semanal de guiones (martes):** ademas de los Shorts, cada semana escribe **dos largos del Laboratorio del Y Si**
> (`largos/labNNN_es.json`, 1.850-2.100 palabras, 14-16 min) cada uno con sus **3 Shorts anzuelo** (`largos/labNNN_s1_es.json`, `_s2_`, `_s3_`)
> siguiendo `largos/LEEME.md`, valida con `python3 motor/largo_mapas.py --validar largos/labNNN_*.json` si puedes ejecutar python,
> y anade los dos ids (`"labNNN"`) a `lote/cola_largos.json`. Es parte de la tarea, no opcional.
> Igual con **CUATRO largos de Historias Sin Blanca** (ingles, ~1.450-1.700 palabras, 9-11 min) en **4 capitulos**, sin `"partes"`, y con **4 Shorts de historia entera** (`_s1_` a `_s4_`, ver UNA FORMULA POR CANAL) y, si hace falta, planos nuevos:
> `historias/hisNNN_en.json`, `historias/hisNNN_s1_en.json`... y `historias/hisNNN.js`, siguiendo `historias/LEEME.md`;
> valida con `python3 motor/historia.py historias/hisNNN_*.json` y anade los cuatro ids a `lote/cola_largos.json`.
>
> **ESTILO PLANO EN HSB (decision del dueno 15/12, desde el lote del 23/12; guiones del martes 22/12):** de los CUATRO largos HSB de cada
> semana, el 1.º y el 3.º que anadas a `lote/cola_largos.json` llevan `"estilo": "plano"` (dibujo 2D hecho con codigo, `motor/tres/plano/`);
> el 2.º y el 4.º siguen en 3D. Asi se alternan en el canal y se compara cual funciona mejor (vistas, % visto). Sus 4 Shorts
> llevan el MISMO `"estilo"` que su largo. Un largo plano usa SOLO los sitios de la tabla
> "Estilo plano" de `motor/tres/LEEME.md`, sin `largos3d/hisNNN.js` propio ni `tropas`; el resto del guion (reparto, marcas, camaras,
> poses, caras, objetos, luz, clima, panel, etiquetas, simbolos...) es igual que en 3D. Valida igual que los demas (`render3d.js ... validar`).

## Senales de los canales (antes de elegir temas, idea del dueno 23/11)

Lee el ultimo informe de estadisticas (`gh api "repos/Kstr0o/shorts-auto/contents/$(gh api 'repos/Kstr0o/shorts-auto/git/trees/datos' --jq '[.tree[].path|select(startswith("20"))]|max')/informe.md?ref=datos" -H "Accept: application/vnd.github.raw"`),
apartado **Senales de crecimiento** de cada canal:
- **Destacados** (3x o mas la mediana de vistas): esta semana escribe **al menos 2 guiones del mismo estilo** que cada destacado
  (mismo nicho, mismo formato y estructura, titulo con la misma forma). Distinto tema, eso si: tambien pasan la originalidad.
- **Terminos de busqueda**: lo que la gente escribio para encontrarnos; buenas pistas para temas y titulos.
- **Fuga** (apartado "Donde se va la gente"): mira en "Fuga de los ultimos" que parte se repite mas en cada canal y, en la pasada de critico, repasa
  esa parte en todos sus guiones nuevos (casi siempre, la segunda frase: que empeore, sin contexto).

## Lo que despega en el nicho (antes de elegir temas, desde el 24/11)

`nicho.yml` (martes 18:30 Madrid, sin IA) deja en `lote/nicho.md` de main los videos de NUESTRO nicho que han hecho 2 veces
o mas la mediana de su propio canal (Short con Short, largo con largo) y la formula de gancho de su titulo.
Leelo (`gh api "repos/Kstr0o/shorts-auto/contents/lote/nicho.md" -H "Accept: application/vnd.github.raw"`) y usa en la semana
las 2-3 formulas y duraciones que mas se repiten en cada canal. Se copia la FORMA, nunca el tema (los temas pasan por originalidad).
Las busquedas de cada canal estan en `lote/nicho.json` y siempre son de su mismo nicho.

## Ganchos y guion

Todo en `lote/GUION.md` (desde el 28/12): 15 ganchos por guion, como se elige, que va despues, frases prohibidas, pasada de critico y modelos
completos. Antes de dar el lote por escrito, `python3 motor/guion.py` con todos los guiones a la vez hasta 0 avisos.

## Titulo y cartel: 10 opciones, se quedan 2 (desde el 24/11)

Titulo y cartel de portada son una sola pieza. Por guion escribe **10 titulos** y pasalos por
`python3 motor/titulos.py titulos.txt --cartel "TEXTO DEL CARTEL" --busqueda "la busqueda de originalidad"`.
Quedate con el de mas nota que pase la prueba de busqueda. Reglas que comprueba: 60 caracteres (40 en movil), una cifra,
nombre o fecha, 2 palabras en mayusculas como mucho, el cartel NO repite palabras del titulo y tiene 3-4 palabras,
1-2 hashtags (sin contar #shorts) y las palabras de la busqueda en el titulo o en las 2 primeras lineas de la descripcion
(son lo unico que se lee). Con el guion ya escrito: `python3 motor/titulos.py guion episodios/xxx.json --busqueda "..."`.
Tags: pocos (hasta 15) y solo para desambiguar (grafias, nombres); nada de muros de tags.

### Plantillas de titulo por canal (desde el lote del 29/12)

Salen de una lista de 100 titulos de videos con mas de 1M de vistas (canales gigantes: son una forma probada, no una garantia).
Los 10 titulos de cada guion se escriben con las plantillas de su canal y se elige como siempre con `titulos.py`.

| Canal | Plantillas |
|---|---|
| El Laboratorio (es) | "¿Que pasa si [desastre]?", "¿Y si [lo impensable]?", "¿Puedes [accion normal] en [sitio raro]?", "Como sobrevivir a [algo mortal]", "Pasa algo raro cuando [haces X]", "Por que siempre [problema tuyo]", "Lo que todos creen mal sobre [X]" |
| The Mad Maybe Lab (en) | "What Happens If [disaster]?", "What If [the unthinkable]?", "Can You [normal action] In [weird thing]?", "How To Survive [deadly thing]", "Something Weird Happens When You [do X]", "Why You're Always [problem]", "What Everyone Gets Wrong About [X]" |
| Historias Sin Blanca (en) | "I Survived [time] In [place]", "I Spent [time] In [place]", "[Time] Stranded [in the middle of nowhere]", "I Got Hunted By [someone powerful]", "[$ amount] Every Day You Survive [place]", "Would You [scary thing] For [$ amount]?", "The [thing] Only Some People Can [see]". El largo se cuenta con "you": ahi "You Survived...", "You Spent..."; los anzuelos, con "I" |
| Broke Toons (en) | "[situacion] (Day N)", con el dia al final (25/12, UNA FORMULA POR CANAL); la situacion puede usar "[boring action] 1,000 times", "selling the world's [superlative] [thing]" o "[$ crazy price] [cheap thing]" |
| Ingenieria (PC del dueno) | "How [X] ACTUALLY Works", "Most People Don't Know How [X] Works", "Why Are [huge number] [objects] In [odd place]?", "The Hidden [detail] On [ordinary thing]", "This [thing] Shouldn't Exist (But It Does)"; en espanol, traducidas |

- **Repartir:** en los 14 de cada Laboratorio, "¿Y si...?" / "What If...?" en 7 como mucho y cualquier otra en 4 como mucho. En los
  4 largos de HSB, 4 plantillas distintas.
- **El video cumple el titulo:** el tiempo, el dinero o el sitio del titulo salen de verdad en el guion. En Laboratorios e ingenieria las
  cifras son reales. Si para encajar la plantilla hay que exagerar o mentir, se usa otra.
- La plantilla se elige ANTES de `originalidad.yml` (cambiar el titulo despues obliga a comprobarlo otra vez). La primera frase
  hablada sigue `GUION.md`: cumple lo que promete el titulo sin tener que repetirlo.
- No valen las de probar o comprar cosas de verdad ("I Bought...", "I Tested...", "I Have Proof"): nuestros videos son animados.

## Anzuelos y Shorts sacados de un largo (desde el 24/11)

Un anzuelo no es "el mejor momento": es un tramo que se entiende sin el resto del largo. Cada `_sN_` debe:
1. empezar con una frase completa NUEVA (la del largo da por sabido el contexto), elegida como en `GUION.md`;
2. tener un giro dentro (una afirmacion y algo que la complica o la demuestra) y acabar en una frase, no a medias;
3. llevar un cartel de los 2 primeros segundos con palabras distintas a las que se dicen;
4. cerrar en bucle: la ultima frase prepara la primera.

## Revision semanal de los lunes (auditoria y plan, desde el 24/11)

La revision termina en **UNA sola mejora** para la semana, no en una lista. Orden para encontrarla:
1. los ultimos 10 titulos de cada canal como lista (`titulos.py`): si todos tienen la misma forma, el problema es el formato;
2. los carteles a tamano de feed: si 3 no se leen, esa es la mejora y nada mas;
3. el gancho de los 3 ultimos (apartado "Donde se va la gente" y `ganchos.py`);
4. regularidad de subidas (constancia, no cantidad);
5. la forma de la retencion (perdida en el gancho, caidas, deslizamiento).
Escribe en `aprendizajes.md`: la mejora de la semana, 3 cosas que ya funcionan (concretas, para no romperlas) y que NO tocar
todavia y por que. Nunca cambiar de nicho.

## Titulos con lo que la gente busca

La comprobacion de originalidad apunta en `lote/originalidad.md` lo que **YouTube autocompleta** con la `busqueda` de cada propuesta.
Para los **largos** (Laboratorio e HSB) el titulo debe contener, si encaja, una de esas frases tal cual (el resto del titulo puede
anadir el gancho). En los Shorts es opcional. Si para ello el titulo cambia mucho, vuelve a pasar esa propuesta por la comprobacion
(cuenta como la segunda ronda). Pon en "busqueda" 2-4 palabras genericas del tema para que el autocompletado de ideas.

## Tono de la voz inglesa (desde el 23/11)

La voz en ingles es Qwen3-TTS (la elegida por el dueno) y cambia de tono segun el video. En cada guion nuevo (episodio, historia o largo)
pon `"tono_voz"`: `misterio` (intriga, historias raras), `energia` (curiosidad, ciencia, "y si..."), `humor` (situaciones graciosas, Toni)
o `drama` (emotivo, serio). Elige por el contenido, no por el canal. Si falta, se usa el de la serie (ep humor, how/ysi energia, his misterio).
El espanol no cambia (Jorge).

## Originalidad -> VIRALIDAD (cambio del dueno 20/12: "busquemos la viralidad a partir de ahora, no la originalidad"; "eso si, sin repetirnos")

Se eligen los temas que MAS PUEDEN VIRALIZAR, aunque haya videos parecidos en otros canales. Lo unico que no vale es repetirnos:
ni un tema ya publicado en nuestros canales, ni uno que ya este en nuestra cola o en `episodios/` (en los dos idiomas: ES y EN siguen
con temas distintos). La comprobacion se sigue lanzando igual (compara con lo nuestro y apunta el autocompletado), pero el veredicto
**cubierto ya NO bloquea**: `motor/lote.py` deja entrar **unico** y **cubierto**, y para **repetido**, **incompleto** o sin comprobacion.
Como `originalidad.py` solo compara titulos, busca ademas el MECANISMO del tema en `episodios/*.json` antes de escribir.
Para la viralidad mira `datos` (historial.csv): en los Y si, los casos raros del dia a dia que te pueden pasar (en clase, en la cama,
con el movil) retienen mas (decision del dueno 20/12 por tarjeta). Siempre dentro del mismo nicho de cada canal.

1. Escribe `propuestas.json` con mas temas de los que necesitas (unos 1,5 por guion): por cada uno
   `{"id": "ysi015", "serie": "ysi", "titulo": {"es": "...", "en": "..."}, "angulo": "que lo hace distinto",
   "busqueda": {"es": "3-6 palabras como lo buscaria alguien", "en": "..."}}`. Los largos e historias van por su id base (`lab003`, `his008`) y
   pueden llevar solo un idioma (`"titulo": "...", "idioma": "en"`).
2. Lanza la comprobacion en la nube (sin IA, solo API de YouTube):
   `B=$(gzip -9c propuestas.json | base64 -w0)` y
   `gh api -X POST repos/Kstr0o/shorts-auto/actions/workflows/originalidad.yml/dispatches -f ref=main -f "inputs[propuestas]=$B"`.
   A los ~2 min lee `lote/originalidad.md` de main (`gh api "repos/Kstr0o/shorts-auto/contents/lote/originalidad.md" -H "Accept: application/vnd.github.raw"`).
3. Veredictos: **unico** o **cubierto** = escribelo (cubierto solo dice que hay videos parecidos fuera; desde el 20/12 no importa).
   **repetido** = ya lo tenemos: descartalo. **incompleto** = falta el titulo del otro idioma: anadelo y vuelve a comprobar.
   Si la busqueda en YouTube falla (API o cuota), lo que no se parece a nada nuestro sale **unico** con `"parcial": true`: relanza una vez
   y, si sigue fallando, haz 1 busqueda web por tema para descartar los trillados y escribelo igual (nunca nos quedamos sin videos por la API).
4. No cambies mucho el titulo despues de comprobarlo (si cambia, `lote.py` pide comprobarlo otra vez).
   En el json del guion anade `"originalidad": "1 frase: que tiene este video que no tengan los parecidos"` (registro corto del porque).

Cuota: ~101 unidades por busqueda (una por idioma y propuesta); tope por ejecucion `ORIG_MAX_BUSQUEDAS` (30 = ~3.000 unidades).
Limites: compara titulos y palabras clave, no ve los videos ni TikTok/Instagram; una idea igual contada con otras palabras puede pasar.

Flujo (sin portatil, sin tokens salvo la sesion de guiones):

1. **Sesion de guiones (Claude, 1 vez por semana, antes del miercoles):** pasa la comprobacion de originalidad (arriba) y escribe los episodios nuevos en `episodios/`
   (completos en es y en: titulo, descripcion, tags y todas las escenas traducidas de verdad) y añade sus ids a `lote/cola_auto.json`.
2. **`lote_semanal.yml` (miercoles 06:00 Madrid, Actions):** `motor/lote.py plan` asigna huecos libres de la semana
   (consulta a YouTube lo ya programado y no lo toca), renderiza cada episodio en paralelo (ingles Qwen3-TTS por tono, espanol Jorge),
   deja los mp4 en la rama `listos` y sube con `publishAt` hasta el tope de cuota.
3. **`subir_plan.yml` (diario 09:30 Madrid):** sube lo que falte, tope `CUOTA_SUBIDAS_DIA` (variable del repo; 20 por defecto: 4 canales x 2 Shorts + largos. Limite real de la API: 100 al dia, 1 unidad por subida).

Largos: `lote.py plan` los coloca primero (config `largos`: HSB lunes, miercoles, viernes y domingo 17:00; Laboratorio lunes y viernes 18:00) y los anzuelos despues
(el mismo dia por la noche y los dos dias siguientes); `lote.py subir` no sube un anzuelo hasta que su largo esta subido y le pone el enlace.
Los mp4 de mas de 100 MB van a `listos` en trozos `.partNN` y se unen al subir.

Huecos y horas: `lote/config.json`. Estado: `lote/plan.json`. Un episodio con ingles incompleto se salta y se avisa en el log.

## Motor 3D (piloto desde el 29/11, decision del dueno: los lotes semanales pasan a 3D, Shorts y largos)

Decorados con profundidad, monigote con volumen y camara que se mueve (`motor/tres/`). **Un video se hace en 3D si su guion esta en
`largos3d/`**; si no, se hace con el motor de siempre. El id va en `lote/cola_largos.json` o `lote/cola_auto.json` igual que hasta ahora,
pasa por originalidad igual y todas las reglas de guion de este documento (ganchos, estructura, cierre en bucle, sonido) siguen valiendo.

- **Que escribir en 3D (pedido del dueno 29/11: "todo lo posible y asequible en 3D"):** por defecto **todo**: los largos de Historias Sin
  Blanca y del Laboratorio con sus anzuelos, y los Shorts diarios cuya historia pase en los sitios de la tabla. Se deja en el motor de
  siempre solo lo que no encaje: un video que necesite mas de 3-5 sitios propios, graficos que el 3D no tiene (mapas,
  planos tecnicos de "como funciona"; las cifras y contadores van con `panel` y `etiquetas`) o un guion que no consiga pasar `validar` sin avisos. Orden si falta tiempo: primero los largos,
  luego sus anzuelos, luego los Shorts diarios. En el resumen final di que videos van en 3D y cuales no y por que.
- **Formato:** `motor/tres/LEEME.md` (tabla de sitios, camaras y marcas). Largo: `largos3d/hisNNN_en.json` o `largos3d/labNNN_es.json`;
  anzuelos `largos3d/hisNNN_s1_en.json`... con `"formato": "vertical"`; Short diario `largos3d/epNNN.json` con los dos idiomas.
- **Sitios por canal:** Historias Sin Blanca y Broke Toons: dormitorio, salon, cocina, oficina, calle, cafeteria, tienda, hospital, clase,
  parque, puente, ciudad y los 19 nuevos (bano, metro, azotea, bosque, costa, coche, ascensor, gimnasio, aeropuerto, biblioteca, fiesta,
  desierto, nieve, espacio, callejon, pasillo, sotano, interrogatorio, campamento). Laboratorio y Mad Maybe: todos los de la tabla
  (los Y si, desde el 9/12; ver el bloque de los Y si) mas llanura, muralla, desfiladero, playa, plaza (con `tropas` y `flechas`). Si el largo pide un sitio que no hay, se escribe en `largos3d/<id>.js` (**3-5 sitios propios por largo como mucho**).
- **Cada escena:** `sitio`, `hora` (dia, tarde, noche, amanecer, madrugada) y `animo` (neutro, alegre, calido, tension, misterio, triste,
  asombro, fiesta, frio, terror, epico, sueno, alerta) **segun lo que pasa**; ademas `luz`, `clima` y animaciones (ver `motor/tres/LEEME.md`):
  oscuro solo en tension o misterio, y que cambien a lo largo del video (pedido del dueno). `quien` con pose, objeto y cara
  **literales a la frase**. Una frase por escena (6-9 s como mucho); 8-12 sitios distintos por largo.
- **Comprobar antes de dar el guion por bueno:** `cd motor/tres && npm i && VOZ3D=sin python3 montar3d.py voz <id> && python3 montar3d.py validar`
  tiene que acabar sin avisos (marcas, camaras, poses y sitios que no existen salen ahi), y hay que mirar los fotogramas de
  `motor/tres/_trabajo/val/`. Un guion con avisos no se renderiza.
