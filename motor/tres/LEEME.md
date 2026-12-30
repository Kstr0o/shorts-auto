# Motor 3D de los largos

Decorados con profundidad real, monigote del canal con volumen y cámara que se mueve en cada plano. three.js pintado con
Chromium sin tarjeta gráfica (swiftshader): funciona en GitHub Actions, sin IA y sin modelos descargados.
**Estado: piloto.** Voz, música y efectos del canal, formato horizontal y vertical. El lote semanal lo usa solo para los
vídeos que tienen guion en `largos3d/` (ver `largos3d/LEEME.md` y la sección «Motor 3D» de `lote/README.md`).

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
- `decorados.js`: sitios de historias: `ciudad`, `dormitorio`, `oficina`, `cocina`, `puente`, `salon`, `calle`, `cafeteria`,
  `hospital`, `tienda`, `clase`, `laboratorio`, `parque`.
- `batallas.js`: sitios de batalla con ejércitos: `llanura`, `muralla`, `desfiladero`, `playa`, `plaza`.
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

- `reparto`: los personajes del largo. `color` (ropa), `halo` (el aro de la cabeza), `pelo` (`corto`, `coleta`, `sombrero`,
  y desde el 10/12 `largo`, `rizos`, `mono`, `cresta`, `gorra`, `gorro`), `peloColor`, `gabardina`, `corbata` (color), `k` (tamaño).
  Complementos (10/12, cada uno con su color): `gafas`, `barba`, `mochila`, `delantal`, `casco` (de obra).
- `sitio`: un decorado de la biblioteca o del archivo propio del largo. El decorado es solo el sitio.
- `hora`: `dia`, `tarde`, `noche`. `animo`: `neutro`, `alegre`, `calido`, `tension`, `misterio`, `triste`. Lo decide la
  historia: oscuro solo en tensión o misterio. El mismo sitio puede salir con luces distintas.
- `texto`: la frase. La escena dura lo que dura su frase en la voz (sin voz, lo que tarda en leerse; `dur` la fija a mano).
- `quien`: quién sale y qué hace, **literal a la frase**. `en` es una marca del sitio (`cama`, `mesa`, `farola`...; la lista
  sale en el aviso si te equivocas) o `[x, z, giro]`. `pose`: quieto, sentado, telefono, movil, andar, correr, senalar,
  arriba, susto, pensar, cruzado, caido, abrazo, saludar, teclear, llevar. `objeto` en la mano: movil, telefono, taza, papel,
  carta, llave, billetes, maleta, caja, linterna, y desde el 10/12 tarjeta, bolsa, hamburguesa, trofeo, libro, regalo. `e`: normal, feliz, preocupado, miedo, triste, serio, mueca.
  Además `mano: "izq"`, `cabeza: [giro, inclinación]`, `mira: [x, y]`, `vel` (m/s al andar) y `fx: "ondas"`.
- `planos`: opcional. `cam` es un encuadre general del sitio (`general`, `aerea`...), uno automático que sigue al personaje
  (`cara:ID` primer plano, `medio:ID` cuerpo entero, `dos:A,B` los dos a la vez) o `{de, a, mira, fov}`. Si falta, el motor
  alterna general, cara y medio cada 2-3 s sin repetir. `peso` reparte el tiempo.
- Opciones propias de un sitio van en la escena (por ejemplo `rojo` en la oficina).
- `"formato": "vertical"` en el guion pinta 1080x1920 para Shorts: subtítulos de 3 palabras (altura con `sub_y`, 1400 por
  defecto; 330 para ponerlos arriba) y la cámara se abre sola. Los mismos sitios, marcas y cámaras valen para los dos formatos.
- Para subirlo el guion lleva además `titulo`, `descripcion` y `tags`. Un Short diario en dos idiomas va en un solo archivo
  con `texto`, `titulo`, `descripcion` y `tags` como `{"es": ..., "en": ...}`.

## Sitios, cámaras y marcas

| Sitio | Cámaras | Marcas | Opciones |
|---|---|---|---|
| `ciudad` | aerea, ventana | (sin personajes) | |
| `dormitorio` | general, ventana | cama, pie, puerta, ventana | |
| `oficina` | general, mesa, despacho | despacho, mesa, pasillo, entrada | `rojo` |
| `cocina` | general, mesa | silla1, silla2, encimera, puerta | |
| `puente` | general, lejos, aerea | farola, acera, centro, lejos | |
| `salon` | general, sofa, tele | sofa, sofa2, tele, centro, puerta, ventana | `tele: false` |
| `calle` | general, acera, alta | acera, parada, escaparate, paso, lejos | `trafico: false` |
| `cafeteria` | general, mesa, barra | mesa1, mesa2, sola, barra, camarero, puerta | |
| `hospital` | general, cama, puerta | cama, silla, pie, puerta, ventana | |
| `tienda` | general, caja, pasillo | caja, cliente, cola, pasillo, estante, entrada | |
| `clase` | general, pizarra, pupitres | pizarra, profe, pupitre, pupitre2, fondo, puerta | |
| `laboratorio` | general, mesa, pantalla | mesa, delante, pantalla, pizarra, taburete | `pantalla: "#color"` |
| `parque` | general, camino, alta | banco, banco2, camino, arbol, fuente | |
| `bano` | general, espejo, ducha | lavabo, espejo, ducha, puerta, centro | |
| `metro` | general, anden, vias | borde, banco, banco2, columna, lejos | `tren: false \| "parado"` |
| `azotea` | general, borde, alta | borde, sofa, puerta, centro, deposito | |
| `bosque` | general, camino, bajo | camino, tronco, tocon, lejos, claro | (luciérnagas solas) |
| `costa` | general, mar, palmera | toalla, sombrilla, orilla, arena, palmera | (olas solas) |
| `coche` | general, conductor, carretera | conductor, copiloto | `parado: true`, `vel` |
| `ascensor` | general, techo, botones | centro, fondo, botones, esquina | `planta`, `sube` (plantas/s) |
| `gimnasio` | general, cinta, pesas | cinta, cinta2, banco, espejo, centro | |
| `aeropuerto` | general, pista, panel | asiento, asiento2, cristal, panel, maleta | `avion: "quieto"` |
| `biblioteca` | general, mesa, pasillo | mesa, mesa2, frente, estante, pasillo | |
| `fiesta` | general, dj, pista | pista, pista2, pista3, dj, barra | (pista y focos se mueven solos) |
| `desierto` | general, horizonte, bajo | centro, cactus, lejos, roca | |
| `nieve` | general, cabana, montana | centro, cabana, muneco, lejos | |
| `espacio` | general, planeta, lado | borde, centro, pared, flota | |
| `callejon` | general, alta, fondo | centro, contenedor, cajas, fondo, pared | |
| `pasillo` | general, taquilla, fondo | centro, taquilla, taquilla2, fondo, lejos | |
| `sotano` | general, escalera, cajas | centro, cajas, caldera, escalera | `apagon: true` |
| `interrogatorio` | general, espejo, mesa | silla, frente, espejo, puerta | |
| `campamento` | general, fuego, tienda | tronco, tronco2, tienda, lejos | (fuego se mueve solo) |
| `banco` | general, ventanilla, cola | ventanilla, cajero, cola, cola2, caja_fuerte, entrada |  |
| `empeno` | general, mostrador, estantes | cliente, dueno, estante, puerta |  |
| `lavanderia` | general, maquinas, banco | lavadora, banco, centro, puerta |  |
| `supermercado` | general, pasillo, caja | pasillo, carro, caja, cajera, estante |  |
| `autobus` | general, ventana, asiento | asiento, asiento2, pie, barra | `parado: true` |
| `cocina_rest` | general, fogones, pase | fogon, fogon2, pase, camarero, puerta |  |
| `restaurante` | general, mesa, sala | mesa, mesa2, camarero, sola, puerta |  |
| `fabrica` | general, cinta, alta | cinta, cinta2, maquina, jefe, taquillas | `parada: true` |
| `obra` | general, andamio, grua | centro, ladrillos, andamio, caseta, lejos |  |
| `almacen` | general, pasillo, alta | pasillo, pasillo2, toro, cajas | `toro: false` |
| `call_center` | general, puesto, fila | puesto, puesto2, jefe, pasillo |  |
| `jefe` | general, mesa, jefe | jefe, silla, silla2, ventana, puerta |  |
| `juzgado` | general, juez, acusado | juez, acusado, abogado, testigo, publico |  |
| `cuartucho` | general, colchon, ventana | colchon, caja, centro, ventana | `parpadeo: true` |
| `caravana` | general, mesa, cocina | cocina, mesa, sofa, centro |  |
| `mansion` | general, sofa, lampara | sofa, sofa2, centro, ventana, puerta |  |
| `piscina` | general, tumbona, casa | tumbona, tumbona2, borde, agua, sombrilla |  |
| `gasolinera` | general, surtidor, tienda | surtidor, coche, tienda, centro |  |
| `hamburgueseria` | general, mostrador, mesa | cliente, cajero, plancha, mesa, puerta |  |
| `cajero` | general, pantalla, calle | cajero, espera, farola, acera |  |
| `plato_tv` | general, atril, publico | atril, atril2, presentador, publico |  |
| `consulta` | general, mesa, camilla | medico, paciente, camilla, radiografia |  |
| `granja` | general, granero, campo | camino, granero, valla, tractor, lejos |  |
| `puerto` | general, muelle, mar | muelle, bolardo, contenedor, borde |  |
| `cementerio` | general, tumba, lejos | tumba, lado, camino, panteon |  |
| `feria` | general, caseta, noria | centro, caseta, caseta2, noria, lejos | `noria: false` |
| `graduacion` | general, atril, publico | atril, escenario, escenario2, publico, pasillo | `gorros: true` |
| `carcel` | general, barrotes, cama | cama, barrotes, fuera, rincon |  |
| `selva` | general, bajo, charca | camino, lejos, charca, tronco |  |
| `fondo_mar` | general, arrecife, arriba | centro, flota, roca, lejos |  |

Los 19 de `bano` a `campamento` están en `decorados2.js` (6/12) y los 30 de `banco` a `fondo_mar` en `decorados3.js` (10/12:
dinero y trabajo para HSB, sitios de historias y unos cuantos raros para los Y si).

## Estilo plano (2D dibujado con código, 15/12)

Con `"estilo": "plano"` en el guion, el mismo guion se pinta en 2D plano (personajes de cabeza blanca con contorno negro y escenarios
dibujados con código, sin IA) en vez de en 3D: `plano/personaje.js` (personaje, 16 poses, 9 caras, 16 objetos, pelo, barba, gafas...),
`plano/sitios.js` (escenarios con las mismas marcas y cámaras que en 3D) y `plano/plano.js` (cámara, luz y hora). Rótulos, panel,
etiquetas, símbolos, clima y transiciones son los de siempre. Va unas 10 veces más rápido que el 3D.

Sitios con versión plana: `dormitorio`, `salon`, `cocina`, `calle`, `hospital`, `cafeteria`, `oficina`, `puente`, `pasillo`,
`interrogatorio`, `azotea`, `sotano`, `metro`, `biblioteca`, `tienda`, `aeropuerto`, `parque`, `fiesta`, `callejon`, `coche`,
`ascensor`, `laboratorio`, `campamento`, `clase`, `bano`, `gimnasio`, `ciudad`, `pasillo_casa`. Otro sitio da error al validar. No admite decorados
propios (`<id>.js`) ni `tropas`. Norma: nada (símbolos, etiquetas, cascos, manos) tapa caras ni cuerpos; revisar de cerca antes de entregar.
Los Shorts verticales (`his037_s*`, `his038_s*`) tambien van en plano. Para lo que cuentan (29/12):
- Opciones de sitio: `pasillo_casa` (`fotos` 0-5 en la pared con `foto_pose`, `foto_cara` y `foto_objeto` de la abuela, `vuelta` = foto de
  espaldas, `rota`, `escalones` = escalera mas larga, `sofa: [x0, x1, t0, t1]` = sofa que se mueve por el suelo), `calle` (`coche: [x, y]` = coche con las ruedas pinchadas), `dormitorio` (`pared` = color, `cuna`), `cocina` (`mesa=no`).
- Una camara con `fijo: true` encuadra siempre lo mismo (fotos, cristal, espejo, escalera) y no sigue a los personajes.
- Personajes: `sombra: true` (solo la silueta), `reflejo: true` (dentro del espejo o del cristal), `piel` (color de la cara), `barriga: true` (embarazada). Objetos nuevos:
  `vigila` (vigilabebes), `bebe`, `venda`.
Para el primer segundo y las cuentas atrás (30/12, modelos `his040_s1` a `_s3`), solo en estilo plano:
- En un plano: `"zoom": [1.3, 1.45, 0.35]` (de, a, segundos; con `cara:ID` la cabeza queda grande y arriba, y se puede pasar de 1), `"giro": [-8, 2]` (grados) y
  `"golpes": [0.3, 1.1]` (temblores).
- En un personaje: `"mueve": [[t, dx, dy, grados, escala], ...]`, `"alfa": [[t, 0-1], ...]` (aparecer y borrarse), `"habla": 1`, y `"numero": [[0, 10], [1.2, 7]]` con
  `"numeroTxt"`: contador encima de la cabeza que salta en cada cambio. En `reparto`, `"perro": "#d9964a"` es un perro. Sitio `retrato`: la foto de familia, con ellos dentro.

Un sitio nuevo se añade en `plano/sitios.js` con `fondo`, `delante` (lo que tapa a los personajes, como una mesa), `marcas` y `camaras`.

## Luz, clima y animaciones encima (6/12, formato de series de HSB)

- `hora`: además de `dia`, `tarde` y `noche`, **`amanecer`** (rosa y dorado, sol bajo) y **`madrugada`** (hora azul).
- `animo`: además de los seis de siempre, **`asombro`** (violeta y cian), **`fiesta`** (magenta), **`frio`**, **`terror`** (verde
  oscuro, viñeta fuerte), **`epico`** (dorado), **`sueno`** (rosa suave) y **`alerta`** (rojo). Cada hora y ánimo trae su
  **contraluz** (recorta a los personajes del fondo). La música sigue al ánimo (asombro → asombro, fiesta → animado, épico → épico...).
- `"luz"` en la escena (se mueve alrededor del primer personaje): `parpadeo` (bombilla que falla), `tele`, `fuego`, `sirena`
  (rojo y azul), `fiesta` (tres focos de colores que giran), `foco` (un cenital solo para él, el resto a oscuras), `relampago`,
  `neon`, `velas`.
- `"clima"`: `lluvia`, `tormenta` (lluvia + relámpagos), `nieve`, `niebla`, `polvo`, `hojas`. En los interiores no llueve, ni nieva ni caen hojas (avisa `validar`); `tormenta` dentro solo trae los relámpagos por la ventana.
- Animaciones encima de la imagen:
  - `"panel": {"titulo": "Night", "de": 1, "a": 99, "extra": "Years ahead", "extra_de": 0, "extra_a": 990000, "extra_sufijo": "YRS",
    "insignia": "Tonight"}`: panel que salta en el centro y cuenta del `de` al `a` (con barra de progreso). Suena un pop.
  - `"etiquetas": ["Larger eyes", "Tall"]`: pastillas que entran una a una (lo que cambia, lo que se ve).
  - `"simbolo"` encima de la cabeza del primer personaje: `?`, `!`, `zzz`, `corazon`, `x`, `estrella`, `idea`, `sudor`,
    `enfado`, `musica`. `"burbuja": "texto corto"`: bocadillo de pensamiento. `"anillo": true`: aro que se va llenando alrededor de la cabeza.
  - `"transicion"` al entrar en la escena: `barrido`, `flash`, `negro`, `zoom` (golpe de cámara), `rebobinar` y `avance`
    (rayas de cinta + insignia REWIND / FAST FORWARD durante toda la escena: para saltos atrás y adelante en el tiempo).
- `"partes": true` en un largo: además del largo salen sus partes verticales `<id>_pN_<idioma>` (ver `partes.py`).
| `llanura` | aerea, lado, frente, cenital | centro, colina, filaA, filaB | `suelo`: barro, arena, nieve |
| `muralla` | general, puerta, almena, aerea | puerta, almena, almena2, campo, dentro | `puerta: "abierta"`, `caballo: z`, `caballoVel` |
| `desfiladero` | general, aerea, paso, mar | muro, roca, paso, orilla | |
| `playa` | general, orilla, aerea | orilla, tienda, fuego, duna | `barcos: false` |
| `plaza` | general, aerea, puerta, centro | centro, puerta, esquina, entrada | |

## Batallas: ejércitos desde el guion

En los cinco sitios de batalla la escena puede llevar `tropas` (hasta 1.600 soldados en pantalla) y `flechas`:

```json
{"sitio": "llanura", "hora": "dia", "animo": "tension", "suelo": "barro",
 "texto": "El centro cede y los flancos se cierran.",
 "tropas": [{"n": 420, "filas": 7, "en": [0, 26, 3.14], "color": "#c8221f", "escudo": "#f4c233", "avanza": 1.5, "hasta": 14},
            {"n": 700, "filas": 10, "en": [0, -24, 0], "color": "#3d61a8", "curva": -8},
            {"n": 40, "filas": 2, "en": [-44, -10, 1.2], "color": "#3d61a8", "monta": true, "avanza": 5, "carga": true}],
 "flechas": {"de": [0, -26], "a": [0, 14], "n": 300, "ancho": 50},
 "planos": [{"cam": "aerea"}, {"cam": "lado"}, {"cam": "cenital"}]}
```

- `en`: `[x, z, giro]` del centro de la primera fila (giro 0 mira hacia la cámara, 3.14 hacia el fondo). `n` soldados en `filas`.
- `avanza` (m/s), `hasta` (metros y se paran), `espera` (segundos antes de arrancar). El tiempo empieza en cada escena: para
  seguir un avance en la escena siguiente, mueve `en`.
- `curva`: metros que se adelantan (+) o retrasan (−) los flancos: media luna, cuña, tenaza. `forma: "tortuga"`: escudos arriba.
- `monta: true` caballería, `carga: true` lanzas bajas, `caidos: 0.2` un 20 % en el suelo, `escudo: false`, `lanza: false`, `sep`.
- Los personajes con nombre (`quien`) se colocan con `en: [x, z, giro]` delante o dentro de la formación.

## Decorados propios de un largo

Un archivo `.js` que exporta una función por sitio (ver `ejemplo_extra.js`, 25 líneas): recibe la biblioteca, monta el
sitio con piezas y deja `s.userData.camaras` (encuadres generales) y `s.userData.marcas` (dónde se colocan los personajes). Los colores van claros y neutros: la hora y el
sentimiento ponen la luz. Antes de darlo por bueno, `validar` tiene que salir sin avisos y hay que mirar los fotogramas.

## Voz, música y efectos

`montar3d.py voz ID` narra con la voz del canal (Qwen; reserva Supertonic y edge), mide cada palabra y fija
la duración de cada escena. `sonido3d.py` usa la biblioteca de sonido del canal (`motor/sonido.py`, reglas en
`lote/sonido.md`): la música sigue el `animo` de cada escena (neutro → curioso, alegre → juguetón, cálido, tensión, misterio,
triste; `"musica"` en la escena pide otro: `asombro`, `epico`, `animado`, `calma`) y va 20 dB bajo la voz. Efectos solo
donde pasa algo y nunca dos en menos de 4 s: barrido al cambiar de sitio u hora y golpe al entrar en tensión o misterio.
Por escena se puede pedir `"sfx": "golpe" | "pop"` y `"silencio": true` (la música calla antes de una revelación).
`largo3d.yml` lo hace todo en GitHub: voz, validación, imagen en varias máquinas a la vez (12 un largo, 2 un Short) y unión.
En pruebas deja el mp4 en `pruebas3d`; llamado desde el lote semanal, entrega `video-ID` (mp4 + json) para subirlo.
