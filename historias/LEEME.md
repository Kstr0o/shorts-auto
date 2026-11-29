# Largos de Historias Sin Blanca (estudio de animación privado)

> **Originalidad (obligatorio):** antes de escribir un largo nuevo, su tema pasa por `originalidad.yml` con su id base; `lote.py` no lo planifica si no sale "unico" (ver `lote/README.md`).

El lote semanal (`lote_semanal.yml`, miércoles 06:00 Madrid) los renderiza solo con el estudio de animación, que vive en el
repo **privado** `estudio-animacion` (no tiene licencia para publicarse: aquí solo van los guiones). 16:9 1080p 24 fps,
inglés, voz **Supertonic M1** (la del canal), subtítulos palabra a palabra, música y efectos generados.

## Qué escribir cada semana

Cada semana van **dos** historias (lunes y viernes). Para cada una, con id `hisNNN` (seguir la numeración; el primer automático es `his008`):

- `historias/hisNNN_en.json`: el largo (`"formato": "16:9"`, `"formato_yt": "largo"`). **2.200-2.500 palabras** (con M1,
  1.389 palabras dieron 8:50, unas 157 por minuto: 2.350 son unos 15 min). Antes, las reglas de ritmo y variedad de `lote/README.md`
  y `python3 motor/ritmo.py` con 0 avisos.
- `historias/hisNNN_s1_en.json`, `_s2_`, `_s3_`: 3 Shorts anzuelo (`"formato": "9:16"`, `"formato_yt": "short"`, 20-30 s,
  55-75 palabras, autoconclusivos y sin "Part N"; ver `lote/README.md`), cada uno con un momento fuerte del largo, que acaba con plano `outro` (`l1: "FULL STORY"`, `l2: "ON THE CHANNEL"`)
  y `{enlace_largo}` en la descripción.
  **Desde el 25/11 los anzuelos también van por escenas** (pedido del dueño): 1-3 `escena` con su `rotulo`, planos `{"t": "escena"}`
  (en vertical el montaje corta igual cada 2-3 s), el `marcador` que cambie al menos una vez y un `inserto` o `cartel` en el momento fuerte.
  Sitio de verdad desde el primer segundo: la primera línea ya abre en su `escena`.
- `historias/hisNNN.js` (**obligatorio desde el 24/11**): **3-5 planos nuevos** para esta historia (escenarios o personajes que la
  biblioteca no tiene), para que no se repitan siempre los mismos sitios. Mismo formato que la biblioteca: `import` de
  `/engine/core.js`, `/engine/rig2d.js`, `/engine/fx2d.js`, `/engine/ui2d.js` y `../cast.js`; registrar con un ayudante `function reg2(id, draw) { registerShot(id, { draw }); }` y `reg2('id', (g, t, info) => {...})`
  (el validador y el estudio solo reconocen los planos registrados con `reg(` o `reg2(`; con `registerShot(` directo salen como desconocidos).
  Si no estás seguro de que funcione, mejor no lo uses: un error de JavaScript tira el render de esa semana.
- Añadir `"hisNNN"` a `lote/cola_largos.json`.

El lote las programa el **lunes y el viernes a las 17:00** (Madrid) y los anzuelos **después**: ese día a las 20:00 y los dos días siguientes a las 17:00.
Validar antes: `python3 motor/historia.py historias/hisNNN_*.json`.

> **Dibujos literales (desde el lote del 1/12, pedido del dueno):** cada `escena`, plano e `inserto` ensena lo que dice su linea
> (quien, que hace, con que objeto, que le pasa). Ver "DIBUJOS QUE CUENTAN LO QUE DICE LA FRASE" en `lote/README.md`.

## Estilo del canal

Inglés de EE. UU., segunda persona ("you"), premisa de un giro imposible (bucle temporal, solo tú tienes un poder,
apocalíptico, misterio), días numerados o cuenta atrás, gancho en la primera línea (empezar por el momento más tenso y
volver atrás), giro final y pregunta a los comentarios. Historias propias: nada copiado de otros canales ni personas reales.

## Formato del guion

```json
{
 "id": "his008_en", "formato": "16:9", "formato_yt": "largo", "idioma": "en",
 "titulo": "...", "descripcion": "...\n\n{capitulos}\n\n...", "tags": ["story", "animation"],
 "hud": "DAY",
 "reparto": {"YOU": {"top": "hoodie", "color": "#37c8b4", "head": "none"}, "LENA": {"top": "trench", "color": "#c8504a", "head": "ponytail", "headColor": "#3a2014"}},
 "pronuncia": {"3:07": "three oh seven"},
 "musica": [[0, "tension", 0.6], [6, "mystery", 0.5]],
 "lineas": [
  {"texto": "Forty seconds. That's all you have left.", "capitulo": "Intro", "dia": 7,
   "planos": [{"t": "countdown", "from": 40, "caption": "SECONDS LEFT"}]}
 ]
}
```

- `lineas`: un párrafo de narración cada una (1-3 frases). Cada frase va a un plano: los `planos` de la línea se reparten
  entre sus frases en orden (si sobran frases, se repiten con otra cámara). Cambiar de plano cada 2-4 s (**6 s como mucho**). `face` como mucho el 25 % de los planos y nunca 3 seguidos:
  cuando habla otro personaje, ensena SU reaccion o un sitio, no siempre la cara del protagonista.
- `lugar`: en la línea, el sitio dibujado detrás de los primeros planos (`face`) desde esa línea: `casa`, `clase`, `oficina`, `playa`,
  `cielo`, `parque`, `ciudad` o `ninguno` (fondo oscuro de siempre). Varíalo con la historia: sitios luminosos en los momentos alegres o graciosos,
  el fondo oscuro solo en tensión o misterio.
- `habla`: en la línea, el personaje que dice esa frase (`"habla": "lena"`): sus planos `face` salen con su cara y la boca moviéndose.
  Úsalo en cada frase entre comillas de otro personaje (es lo que da vida a los diálogos).
- `dia`: número que sale arriba a la izquierda (`hud` + número; sin `dia` no sale). Al cambiar de día hay fundido.
- `capitulo`: donde empieza cada capítulo (salen en la descripción en `{capitulos}`).
- `musica`: `[línea donde empieza, mood, intensidad 0-1]`. Elige el mood por lo que pasa en ese tramo, **no siempre tension y mystery**:
  peligro o cuenta atrás `tension`, algo raro que aún no se entiende `mystery`, silencio antes del susto `suspense`, lo peor `dark`,
  pérdida `sad`, familia o un gesto bueno `warm`, respiro `calm`, sale bien `hopeful`, descubrimiento `wonder`, pista o plan `curious`,
  humor `playful`, persecución o prisa `action`, el gran momento `epic`, victoria `triumph`. Un largo usa **al menos 6 moods distintos**
  y no repite el mismo en dos tramos seguidos. Cada mood tiene 3-6 versiones (otra tonalidad, tempo e instrumentos) que rotan solas
  de un vídeo a otro y de un tramo a otro: no hay que elegirlas. Catálogo en `lote/sonido.md`.
- `sfx` en un plano (`{"t": "escena", "sfx": "knock"}`): un sonido concreto que la frase nombra (llaman a la puerta, llega un mensaje,
  suena la caja). Vale: knock, door, notif, chime, phonebuzz, phonering, typing, paper, cash, coin, shutter, alarmbeep, scanbeep, clock,
  heartbeat, thunder, carpass, footstep, cheer, applause, whistle, success, error, tada, scratch, boing, slidedown, sigh, drone, riser,
  reverse, swell, impact, subdrop, thud, braam, stab, pianohit, stinger, shimmer, powerup, glitch, flash, freeze, slowmo, whoosh, swoosh,
  pop, ding. Uno cada 20-40 s como mucho. Los barridos, golpes de cartel, sonidos de los `inserto` (el móvil suena a móvil, la factura a
  papel, los billetes a caja) y el ambiente de cada sitio los pone el montaje solo y también van variando.
- `reparto`: ropa y colores de los personajes. Las claves son fijas: `YOU` (protagonista), `LENA` (segundo personaje:
  puede ser cualquiera), `MOM`, `DAD`, `BARISTA`, `BOSS`, `WORKER`. En las `escena` vale además cualquier clave nueva
  (`LANDLORD`, `RYAN`...) con su ropa. Ropa: `top` hoodie, trench, tshirt, suit; `head` none,
  ponytail, bun, cap.
- `pronuncia`: cómo leer horas, siglas o nombres raros (también ayuda a sincronizar los subtítulos).
- Parámetros comunes de todos los planos: `v` (0-3, otra cámara o variante), `caption` (rótulo grande), `capColor`.

## Escenas montadas (desde el 25/11: la base de los largos)

Cada momento de la historia pasa en un **sitio de verdad** con los personajes dentro, rodado desde varios encuadres como una serie:
primero el sitio entero, luego más cerca de los que hablan, primer plano con el fondo desenfocado y por encima del hombro del que escucha.
Así lo hacen los vídeos de animación que más retienen (un corte cada ~2 s, pero sin cambiar de sitio a cada rato).

- `escena` (en la línea, se mantiene hasta que otra línea la cambie; `"ninguno"` la quita):
  `{"sitio": "cafeteria", "quien": ["you", "barista"], "hora": "dia", "extras": 4, "rotulo": "THE CAFE · 7:58 A.M.", "etiquetas": {"barista": "THE MANAGER"}}`
  - `sitio`: `casa`, `dormitorio`, `cocina`, `oficina`, `cafeteria`, `clase`, `pasillo`, `calle`, `tienda`, `parque`, `atardecer`, `banco`.
  - `quien`: 1-3 personajes del reparto que están en el sitio (en minúsculas; vale cualquier clave del `reparto`, también nuevas como `LANDLORD`).
  - `hora`: `dia`, `tarde` o `noche` (luces encendidas, ventanas oscuras, farolas).
  - `extras`: 0-6 personas de fondo (cafetería, oficina, pasillo, calle: que el sitio esté vivo).
  - `rotulo`: sitio y hora arriba a la izquierda al entrar ("MAIN STREET · 11:40 P.M.", "THAT NIGHT", "3 DAYS LATER").
  - `etiquetas`: rótulo que presenta a un personaje la primera vez que sale ("THE LANDLORD", "HE NEVER ASKED").
  - `poses` (opcional): `{"you": "sad"}` fija la pose de alguien (stand, crossArms, think, shrug, facepalm, sad, cheer, phone...).
- En esas líneas los planos son `{"t": "escena"}`: el montaje corta solo cada 2-3 s y va alternando encuadres
  (general → medio → primer plano → hombro...). La línea con `habla` saca a ese personaje hablando (boca con la voz).
  Se puede forzar uno con `"encuadre": "general" | "medio" | "primer" | "hombro"` y el gesto con `e` / `e2`.
- `marcador` (en la línea, se mantiene): contador arriba a la derecha que cambia con la historia ("RENT DUE: 3 DAYS", "SAVINGS: $340").
  Es el "ding" de los vídeos de referencia: que el espectador vea subir o bajar la apuesta cada 30-60 s.
- Entre escenas, detalles con `inserto` y datos que pegan con `cartel` (tabla de abajo).
- **Cómo escribir para esto:** cada escena es un sitio + 3-8 líneas con diálogo corto entre 2-3 personajes (frases entre comillas con
  `habla`), una pizca de humor cada ~40 s, y se cambia de sitio cada 30-90 s. 8-12 sitios distintos por largo, con horas distintas.
  Acaba con una pregunta directa al espectador ("Would you have forgiven him?").

## Planos de la biblioteca

| plano | qué es | parámetros |
|---|---|---|
| `escena` | sitio completo con personajes y varios encuadres (ver arriba) | `encuadre`, `e`, `e2`, `caption`; el resto sale de `escena` |
| `inserto` | detalle: una mano con el objeto que importa y el sitio borroso detrás | `obj` (movil, factura, carta, billetes, reloj, llaves), `text` (líneas con `|`; en factura, el importe), `from` (móvil), `titulo`, `sello` (factura), `hora_reloj` ("3:07") |
| `cartel` | cifra o palabra enorme a pantalla completa | `l1` (texto pequeño arriba), `l2` (la cifra), `l3` (debajo), `color` |
| `title` | portada con reloj y lluvia | `l1`, `l2` (dos líneas de título) |
| `countdown` | número grande que baja | `from`, `rate`, `caption` |
| `reset` | destello de rebobinado | `caption`, `loop` |
| `face` | primer plano de cara (parpadea y mueve la mirada solo) | `e` (neutral, happy, sad, angry, scared, shocked, confused, thinking, determined, worried, smirk, smile, cry), `e2` (gesto al que cambia a mitad: reaccion), `who` (lena, mom, dad, boss, barista, worker), `habla` (true: mueve la boca con la voz). No usar `bg` ni `glow` con textos o true: rompen el plano |
| `alarm` | despertador digital | `time`, `ring`, `night`, `blink`, `color` |
| `phone` | móvil en mano | `screen` (date, msg, news, call), `big`, `text` (líneas con `|`), `from`, `hot` |
| `call` | pantalla partida tú / madre | `e`, `momE` |
| `rules` | libreta con lista | `titulo`, `lista` (hasta 4 frases), `n` (cuántas se ven, 0-3) |
| `notes` | tablero de pistas | `items` (hasta 6 textos cortos) |
| `cup` | vaso con nombre mal escrito | `name` |
| `lottery` | boleto de lotería | `win`, `gone`, `numeros`, `premio`, `cabecera` |
| `arm` | brazo con texto escrito | `text` (con `|`), `clean` |
| `brass` | reloj de latón | `tick`, `hand`, `scratch` |
| `memory` | recuerdo con padre e hijo | `blur` |
| `montage` | escenas rápidas | `kind` (restaurant, boss, guitar, echo) |
| `night` | exterior de noche | `place` (room, parking, highway), `time` |
| `sunset` | atardecer | `pose` (sit, stand), `e` |
| `bus` | parada de autobús con lluvia | `run`, `pose`, `e`, `leave` |
| `cafe` | cafetería | `cup`, `lena`, `lenaE`, `e`, `pose` |
| `alley` | callejón | `lenaE`, `lenaFace`, `follow`, `e` |
| `shopext` | fachada de tienda | `flicker`, `who` |
| `outro` | cierre | `l1`, `l2` |
| `bed3d` | dormitorio 3D | `time`, `pose` (sit, lie), `night` |
| `street3d` | calle 3D con lluvia | `night`, `pose`, `bus`, `run`, `walk`, `who`, `both` |
| `shop3d` | tienda de relojes 3D | `who` (none, you, both), `chime` |

Ejemplo completo: `historias/his007_en.json` (el primer largo, "Every Night at 3:07 AM the World Resets").
