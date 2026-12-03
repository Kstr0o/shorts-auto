---
name: shorts-auto
description: Generar, revisar y arreglar los Shorts de shorts-auto (Historias Sin Blanca / Broke Toons y El Laboratorio del Y Si / The Mad Maybe Lab), sobre todo la voz en espanol (pronunciacion, erres dobles, palabras inventadas) y la sincronia de los subtitulos. Usar al escribir episodios nuevos, al tocar el diccionario de pronunciacion o cuando un video suene o se vea mal.
---

# shorts-auto

Motor en Python que dibuja escenas SVG, pone voz, subtitulos palabra a palabra y sube a YouTube desde
GitHub Actions. Esta skill explica como funciona la voz y los subtitulos y como arreglarlos **sin
reescribir el motor**: lo que ya hace `motor/voz.py` se usa tal cual.

## Mapa rapido

| Pieza | Donde |
|---|---|
| Guiones (JSON bilingue, `ep###` Toni, `ysi###` "Y si") | `episodios/` |
| Voz, comprobacion con whisper, diccionario, cifras en letra | `motor/voz.py` |
| Dibujo, subtitulos y montaje | `motor/render.py` |
| Diccionario de pronunciacion (sin tocar codigo) | `motor/pronunciacion.json` |
| Prueba a oido de reescrituras | `motor/probar_pronuncia.py` + workflow "Probar pronunciacion" |
| Publicacion diaria / pruebas de render | `.github/workflows/publicar.yml` |

## Como sale la voz (ya implementado, no duplicar)

- **Espanol**: Chatterbox multilingue en CPU (unos 10 min por video), timbre fijo con `assets/voz/ref_es.wav`.
  Mj la aprobo tal como sale el 2026-11-12. **Ingles**: tambien con Chatterbox (cifras y dolares en letra),
  pendiente de su OK. edge-tts y Piper quedan de reserva.
- El texto se junta en **tramos de ~120 letras**. Cada tramo pasa por `_hablado()` (diccionario + cifras,
  euros y porcentajes en letra), se genera y se **escucha con faster-whisper** (`small`, int8).
- `_generar_tramo()` compara lo oido con el texto original y con su lectura (`difflib`, sin tildes ni signos via `_norm`). Si el
  parecido baja de 0.93 lo **repite hasta 3 veces** con otra semilla y se queda con la mejor toma. Si al
  final dice 2 o mas palabras que no estan en el texto, **corta ahi** (palabras inventadas).
- Los **subtitulos usan los tiempos reales de whisper**: `alinear()` reparte las marcas entre escenas y,
  si no casa, reparte cada tramo por longitud de palabra. El subtitulo muestra siempre la palabra del
  guion, no la reescrita.

## Arreglar una palabra mal dicha

1. Mira el log del run (`tramo N intento K: parecido 0.xx` y `whisper oyo: ...`) para ver que palabra patina.
2. Anadela a `motor/pronunciacion.json` en `"_es_pendiente_de_probar"`: `"palabra": "como se lee"`. Pruebala
   con el workflow **Probar pronunciacion** y solo si suena mejor pasala a `"es"` (o `"en"`). La voz ya esta
   aprobada sin diccionario: nunca actives varias lecturas sin probar a la vez. Se aplica como palabra
   completa, sin distinguir mayusculas, y admite expresiones de varias palabras (`"low cost"`).
3. Reglas para escribir la lectura: anglicismos como suenan en Espana (`youtube` -> `yutub`,
   `whatsapp` -> `guasap`), letras alargadas a como mucho dos (`tíooo` -> `tíoo`), palabras pegadas
   separadas (`findemes` -> `fin de mes`). Nada de cifras ni simbolos: ya los pasa a letra `_hablado()`.

## Erres dobles (experimental)

Chatterbox a veces suaviza la `rr` y la `r` inicial, y whisper **no lo detecta** (transcribe "perro"
igual), asi que esto solo se decide a oido:

1. Las reescrituras candidatas viven en `"_es_rr_experimental"` de `motor/pronunciacion.json`.
   **Estan inactivas**, igual que `"_es_pendiente_de_probar"`: el motor solo aplica `"es"` y `"en"`.
2. Lanza en GitHub Actions el workflow **Probar pronunciacion** (vacio = las dos listas, o `perro,error`).
   Deja en la rama `pronuncia` el video `pronuncia_es.mp4` con cada frase en dos tomas: **A normal** y
   **B reforzada**, y `pronuncia_es.json` con lo que oyo whisper en cada toma.
3. El usuario escucha y dice cuales B suenan mejor. Solo esas se mueven a `"es"`. Si una B hace que
   whisper oiga otra palabra o patine, se descarta aunque suene mas fuerte.

## Escribir un episodio nuevo

- **Originalidad primero (obligatorio, 22/11):** antes de escribir, el tema/angulo pasa por `originalidad.yml`
  (ver `lote/README.md`, seccion Originalidad). Solo se escriben los "unico"; los "cubierto" cambian de angulo dentro del
  mismo nicho y se comprueban otra vez. Cada json lleva `"originalidad"`: una frase con lo que lo hace distinto.

- Frases cortas y completas (el tramo de 120 letras corta mejor entre frases). Nada de parentesis.
- **Gancho en el segundo 0 (obligatorio, 19/11):** la primera frase y la primera toma plantean ya la
  pregunta, el choque o el riesgo. Nada de presentaciones, saludos ni contexto antes del gancho. En los
  primeros 1-3 s tiene que haber movimiento de camara, zoom o efecto de sonido. Prioridad en Historias Sin
  Blanca (su % visto va por detras del resto).
- **Cierre en bucle y pregunta en pantalla (obligatorio, 24/11, sustituye a la regla del 19/11):** la ultima frase
  hablada NO pide nada ("vota", "sigueme", "follow for part 2", "comment it"): cierra en bucle, preparando la primera
  frase. Medido el 24/11: ese cierre era la mayor caida del video. La pregunta honesta para comentar (eleccion A/B,
  "tu que harias"...) va escrita en pantalla con una capa `cartel` en una escena del medio y en el comentario fijado.
  Sigue prohibido el ragebait, el cebo enganoso, pedir likes a cambio de algo o polemica inventada.
  Duraciones y reglas por canal (Lab 30-35 s, MM pregunta en la primera frase, HSB 20-25 s sin partes,
  Toni 30-35 s): ver el recuadro del principio de `lote/README.md`.
- **Medir:** objetivo orientativo 80 % visto o mas en Shorts (mas de 100 % = lo ven otra vez). El informe
  de estadisticas marca con * los que quedan por debajo; al escribir el lote, mirar que tienen en comun.
- Cifras con numeros (`28`, `4 €`, `50 %`): el motor las lee en letra y el subtitulo las ensena en cifra.
- Antes de anadir anglicismos o nombres raros, mira si estan en el diccionario y si no, anadelos.
- **Ganchos (24/11):** 5 opciones con formulas distintas de `motor/ganchos.json`, puntuadas con
  `python3 motor/ganchos.py puntuar ganchos.txt`, y en el json `"gancho": {"formula": id, "nota": N}`
  (detalle en `lote/README.md`). Antes, mira `lote/nicho.md` (lo que despega en el nicho) y el apartado
  "Donde se va la gente" del informe diario (retencion por segundo y por formula). Todo en la nube, sin IA.
- **Titulo + cartel (24/11):** 10 titulos por guion con `python3 motor/titulos.py` (cartel distinto del titulo,
  60/40 caracteres, 1-2 hashtags, prueba de busqueda). Anzuelos de largos y revision semanal: ver `lote/README.md`.
  Los capitulos de los largos del Laboratorio se validan solos (0:00, al menos 3, 10 s cada uno).
  Comentarios: el informe diario los separa en preguntas, correcciones, elogios y cebo, y dice cual fijar; el estilo
  de las respuestas sigue siendo el de siempre (minusculas, cortas, sin "jaja"/"lol") y nunca contestar al cebo.
- **Prueba "lista que se completa" (04/12, solo Y si, 2 episodios por lote):** capa `lista` de `motor/lab.py`
  (`items` de 3-5 textos cortos, `hecho` = cuantos van marcados en esa escena, `marca` = cuando se marca el ultimo,
  `modo` "fila" si el dibujo necesita sitio, `tapar` para ensenar "???" en los que faltan, siempre `"fija": true`).
  Desde la primera escena se ven todas las casillas vacias y en cada escena se marca una: bucle abierto visual contra
  la caida del medio. Solo en guiones que de verdad son una escalera de 3-5 pasos (dia 1/dia 3/dia 7, fases, causas),
  nunca rellenando. Ponla en `y` 1480 (columna) o 1660 (fila) para no pisar el subtitulo (arriba) ni el `cartel`.
  Marca el episodio con `"prueba": "lista"` y en la revision semanal compara su % visto y su caida del medio con los
  Y si sin lista de la misma semana (mismo canal, misma duracion). Si tras 2 semanas no mejora, se deja de usar.
- En el portatil siguen las skills `yt-script`, `yt-package`, `yt-seo` y `yt-retention` (auditadas 24/11:
  solo texto y python sin red); en la nube se usan sus equivalentes de arriba. Nada se publica desde ellas.
- Skills de este repo (`.claude/skills/`, solo texto, revisadas el 2026-11-14, sin scripts ni red):
  `viral-youtube-shorts` (algoritmo de Shorts, VVSA, retencion, bucles, anti-patrones),
  `viral-short-form-ideas` (ideas), `viral-hooks` y `storytelling-hooks` (ganchos y las seis palancas),
  `viral-short-form` (guion), `viral-captions-and-ctas` (texto en pantalla y cierre),
  `viral-tiktok-content` (version TikTok), `what-if-story-scripts` (formula poder + coste oculto + alguien
  que lo paga, para la serie "Y si"; su entrevista previa se salta si el episodio ya esta definido) y
  `retention-audit` (leer la grafica de retencion de un video ya publicado). Sus cifras son orientativas,
  no datos oficiales de YouTube: manda lo que digan las estadisticas reales de los canales.

## Revisar un video ya generado (portatil)

Con la skill `ffmpeg-skill` (necesita FFmpeg 6.1+ en el PATH del portatil):
- `loudness.py` para medir el volumen (YouTube normaliza a -14 LUFS).
- `caption.py --transcribe --language es --write-srt` para sacar lo que se oye y compararlo con el guion.

## Reglas

- No tocar `motor/voz.py`, `motor/render.py` ni `publicar.yml` sin avisar al hilo del canal de Shorts,
  que trabaja en `main`. Haz `git pull` antes de cada commit.
- Todo es solo de este proyecto: nada de instalar skills ni configuraciones globales.
- Los canales van siempre en la cuenta personal de Google.

## Skills de guion y viralidad (bajo demanda)
Para ahorrar contexto no se cargan solas. Si hace falta escribir ganchos, guiones, captions o revisar retencion, leer el SKILL.md que toque en `.claude/skills-bajo-demanda/`: viral-hooks, viral-youtube-shorts, viral-short-form, viral-short-form-ideas, viral-tiktok-content, viral-captions-and-ctas, storytelling-hooks, retention-audit, what-if-story-scripts.
