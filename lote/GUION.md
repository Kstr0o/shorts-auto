# Como se escribe un guion (manda sobre todo lo demas de ESCRITURA)

> **Pedido del dueno 28/12:** guiones muchisimo mejores, el gancho es lo primero, la originalidad pesa poco y **da igual lo que gaste y lo que
> tarde: se prioriza el resultado**. Si algo de `README.md` sobre ganchos, estructura de frases o cierres choca con esto, vale esto.
> `README.md` sigue mandando en cantidades, duraciones, temas por canal, ids, formatos y comprobaciones tecnicas.

> **Stud Town** (repo roblox-videos): valen de aqui la idea, los 15 ganchos y la pasada de critico; estructura, voz y duracion, las de su `LOTE.md`.

## 0. Las dos metricas (pedido del dueno 30/12: "centrarnos en las dos metricas que hacen que los videos viralicen")

**Minimo: que se queden 85 de cada 100 y que vean el 95 %** (pedido del dueno 31/12; antes 80 y 90). Hoy se quedan 47-72 de cada 100 segun el canal y ven el 60-69 %. De los que empiezan, al final llegan 3 de cada
10; para esa meta tienen que llegar 8. Datos y como rehacerlos: `estudio-retencion/` (256 Shorts nuestros con su curva).

- **Se van entre el segundo 4 y el 10: en la segunda y la tercera frase.** Lo que pierde ahi casi siempre es salirse a un **caso ajeno** ("En 1954, en Alabama, una
  mujer...", "Le pasa a un hombre de..."): queda el 60 % de los que habia; si todo sigue pasandote a ti, el 65 %; con una **escalera**, el 75 %.
  Ningun caso ajeno antes del segundo 10 (`motor/guion.py` avisa). Si es bueno, va despues, en una frase.
- **LA ESCALERA: 7 de los 14 de cada Laboratorio** (`"formula": "escalera"`, 35-50 s: 100-150 palabras en ES, 110-160 en EN). Todo te pasa a TI y cada frase es un
  peldano peor: el segundo 1, el segundo 10, el dia 3; 8 cables, 7, 5, 1. Un **contador en pantalla desde el fotograma 0** que baja o sube con cada peldano. El ultimo
  peldano vuelve a la primera frase. Aqui si vale el planeta entero ("Alguien acaba de quitar el tapon del mar") si se cuenta con los pies de alguien en el suelo.
  Es aparte del tope de 3 de "el reloj". Los otros 7 siguen como en `README.md`. Modelos: `ysi346`-`ysi352`.
  Las escaleras eran 24 de 110 y vieron el 74 % de media (caso ajeno, 63 %); desde el 1/12 casi no se hacian.
- **El primer segundo es accion, no una postal.** Fotograma 0: una sola cosa enorme (media pantalla), clara, a mitad del golpe, y la frase dice lo que se ve. En ese
  segundo, camara torcida que se endereza y dos golpes. Nuestros Shorts de antes se movian 9 veces menos que el del golem de Minecraft (80 % se quedan).
  Como se hace en cada motor: `giro`, `golpes` y `fijo` en LabMotor; `"camara"` y `"mueve"` en Toni; `"zoom"`, `"giro"`, `"golpes"`, `"mueve"` y `"numero"` en el estilo plano de HSB.
- **Comprobarlo antes de lanzar el lote:** `python3 motor/arranque.py hoja.jpg ysi353 ep123 his040_s4_en ...` pinta el primer segundo de cada guion, sin voz, y avisa si
  esta casi quieto, oscuro o palido. Con aviso no se lanza. Y la hoja se mira: si no se entiende sin leer, se cambia el dibujo.
- **Broke Toons:** dos personas con ganas contrarias en el fotograma 0. Despues del gancho **no** se presenta a nadie ("That's Toni, day N" fuera de la voz): el dia va en el cartel del
  saldo. Modelos: `ep120`-`ep122`.
- **Historias Sin Blanca:** tres de los 4 Shorts del proximo largo ya estan escritos (`his040_s1` a `_s3`, 35-50 s, con cuenta atras visible). Falta el `_s4` (75-100 s, como siempre) y el largo.
- **Prueba, solo en 2 escaleras por Laboratorio (`"prueba": "bucle"`): la ultima frase se corta a medias y la completa la primera.** "Y sigues dentro del gato. Menos mal que..." / "Cada
  diez segundos encoges a la mitad." Se lee en voz alta seguido: si no encaja sola, no se fuerza. Sale de 3 Shorts de otro canal: pista, no prueba. Ya la llevan `ysi346` e `ysi351`.
- **Se juzga con 10 de cada tipo y a la misma edad.** Si las escaleras no pasan del 74 % visto o no ganan a las otras 7, se vuelve atras. Los guiones del 28/12 en adelante aun no tienen
  datos. Y ojo: mas % no asegura vistas (la relacion en nuestros canales es floja, 0,2-0,5).

## Por que los de antes no enganchaban (28/12, mirando nuestros guiones y sus curvas)

- **Los Y si eran la misma plantilla con el tema cambiado:** pregunta, "Mira lo que pasa en tu cerebro", siete frases de clase, "Se llama X".
- **La segunda frase soltaba contexto o cuentas** en vez de empeorar. En Toni ahi cae la mayor perdida del video casi siempre.
- **Los Shorts de HSB eran un anuncio del largo:** seis frases y sin final.
- **El gancho no se elegia:** casi todos llevaban `"nota": 0` y dos descartes. Y la nota de `ganchos.py` no sirve para elegir: a ganchos de Shorts
  con 5-16 millones de vistas les da FLOJO (38-48) y a una frase sin sentido llena de cifras, 74. **No se usa para elegir.**

## 1. La idea: si no pasa las tres, se tira

1. **Se cuenta en una frase a un amigo y pregunta "¿y que paso?"**. Si contesta "ah, vale", no es una idea, es un dato.
2. **Alguien pierde algo** ahora mismo: dinero, la cara delante de todos, a su padre, el control de su mano. En los Laboratorios ese alguien eres tu.
3. **Se ve.** Hay una imagen que no hace falta explicar (una mano mas grande que una puerta, un cuarto que se queda a oscuras).

Propon el doble de ideas de las que hacen falta y quedate con la mitad buena.

## 2. El gancho: lo primero y lo que mas tiempo se lleva

> **Pedido del dueno 2/1/2027:** "hay q mejorar muchisimo los ganchos para que el % de gente q se queda sea muchisimo mayor, en todos los q hagas ahora prioriza el gancho en todos
> y cada uno de ellos y que te lleve el tiempo que te lleve, el gancho es lo mas importante ahora mismo". **El guion no se empieza hasta tener el gancho y su dibujo.**

**La primera frase cuenta la situacion ENTERA: a quien le pasa, con que cosa que se ve, y que le cuesta o cuanto le queda.** No es una frase de intriga.

| Antes (intriga o anuncio) | Ahora (situacion entera) |
|---|---|
| "Hoy dejas de cortarte las uñas. Para siempre." | "Te pica la nariz, y tus uñas miden casi un metro." |
| "Your car just hit the water. You have one minute." | "You have sixty seconds to get out of this car. And you're calling your mom." |
| "The photo on our stairs shows who's coming home tonight." | "If you're not in our family photo, you don't come home." + "And my wife just faded out." |
| "There's a million dollars in your account. And a man from the bank is at your door." | "You have a million dollars until midnight." |

1. **Alguien pierde algo concreto dentro de la frase:** su cuerpo, su casa, su mujer, un minuto. Una amenaza sin decir cual ("deadly", "nunca... a medianoche", "algo raro"), un poder sin
   precio o un sitio curioso sin nadie en peligro no suman nada.
2. **Una cantidad que se ve crecer, moverse o acabarse** (centimetros, cables, palabras, decibelios, metros), con su numero en pantalla desde el fotograma 0.
3. **Dos personas, o una y la cosa.** Con alguien mirando, estorbando o sin enterarse (la playa entera, tu gato, el que sigue masticando) el lio se entiende solo.
4. **El fotograma 0 dibuja la primera frase al pie de la letra:** las caras grandes, de dia, con colores vivos y el numero a la vista. Nunca un sitio vacio, un objeto solo, una imagen
   oscura o una palida. Se entiende sin leer ni oir.
5. **La segunda frase te mete el problema encima ya** (antes del segundo 6): no explica la regla, la usa contra ti.
6. **Historias Sin Blanca y Stud Town: el golpe cae sobre una relacion.** En HSB, mejor la pareja que la madre, el perro o la casa. Modelos: `his040_s1` a `_s3`.
7. **El titulo cuenta la misma situacion**, no otra intriga.
8. **Fuera las ideas que no se ven:** reglas sobre sonidos sueltos, habitos, sentimientos u horarios.

**El Laboratorio, ademas:** en cada lote, 1 o 2 con una frase que ha dicho cualquier madre, llevada al limite con numeros de verdad. Modelo: `ysi352` ("Tu madre te llama a cenar. Y cada vez, grita el doble.").

De donde sale (2/1/2027, datos publicos, los titulos etiquetados sin ver sus vistas): 455 titulos de Shorts "con una regla" de 134 canales, cada uno contra lo normal de su canal. Decir lo que se pierde, x2,3 en la
primera mitad y x1,1 en la segunda; que una a dos personas, x3,1 y x1,3. O sea: **empujan en la misma direccion, pero poco; la idea pesa mas que la frase.** Un canal con el mismo formato en sus 91 videos:
los de pareja pasan de 300.000 vistas 8 de 18 veces; el resto, 2 de 73. Un canal de dibujo plano en espanol con frases de madre: 2,7 millones de mediana. Los 10 mas vistos, mirados fotograma a fotograma: los 10
dibujan la primera frase tal cual y 8 abren con dos personajes. Todo eso son **vistas**, no "se quedan" (ese dato de otros canales no es publico): la prueba buena es Studio.

El gancho son TRES cosas a la vez, y se escriben juntas:

| Pieza | Regla |
|---|---|
| **Voz** (primera frase) | 16 palabras como mucho **en toda la primera escena** (mejor 8-13). La entiende a la primera, de oido, alguien de 12 anos. Deja UNA pregunta abierta. |
| **Fotograma 0** | Lo mas raro del video, ya pasando y grande en pantalla. Si la frase habla de una mano gigante, se ve la mano gigante. |
| **Texto en pantalla** | 5 palabras como mucho y **distintas** de las que se oyen: lo que grita el personaje ("¿Esa mano es MÍA?"), nunca un resumen. |

**Pasos (en cada guion, sin saltarse ninguno):**
1. Escribe **15 ganchos** con al menos **5 palancas distintas** de la tabla. Los 5 primeros que salen suelen ser los de todo el mundo. Cambia QUIEN pierde y QUE pierde, no solo las palabras.
2. Tacha los que fallen una de estas: ¿se puede dibujar? ¿hay alguien en un lio? ¿queda una pregunta sin responder? ¿se entiende sin saber el
   titulo? ¿es de ESTE video y no valdria para otro?
3. A los 3 que queden, escribeles la **segunda frase**. Gana el que tenga la segunda frase que mas empeora las cosas.
4. **Dibuja el fotograma 0 antes de escribir el resto** y miralo con `motor/arranque.py`. Si sin leer no se sabe que pasa, cambia el dibujo; si no hay dibujo que lo cuente, cambia el gancho.
5. Apunta en el json `"gancho": {"formula": "<palanca>", "porque": "por que gana a los otros, en una frase", "pierde": "quien y que", "cantidad": "lo que crece, se mueve o se acaba",
   "fotograma0": "que se ve", "descartados": [9 o mas]}`. Si no sabes rellenar `pierde` o `cantidad`, el gancho no vale.

| Palanca (`formula`) | Que hace | Ejemplo |
|---|---|---|
| `te-esta-pasando` | Te mete en el peor segundo | "A car door catches your fingertip." |
| `imposible` | Dos cosas que no pueden ir juntas, y es verdad | "Te sangra la nariz y la sangre puede acabar saliendo por tus ojos." |
| `a-proposito` | Lo que crees un fallo lo hace alguien queriendo | "Tu cuerpo te congela los pies a propósito." |
| `regla-con-castigo` | Una regla del mundo y lo que cuesta | "In this world, if you grow too tall, you can't breathe." |
| `accion-absurda` | Alguien hace una locura y no se dice por que | "With a 40 below blizzard coming, he's kicking his only heater into the snow." |
| `herida` | Alguien de tu familia y algo que duele | "Your dad hasn't said your name in 12 years." |
| `reto` | Tienes que conseguir algo y ya te estan ganando | "Somebody just bought a candy bar from your machine with a metal washer." |
| `frase-fuera-de-sitio` | Alguien dice lo que nadie diria ahi | "Hey Juan, how do I fire someone?" |
| `pregunta-tuya` | "¿Y si...?" solo con algo de tu cuerpo o tu casa | "¿Y si te despertaras con la mano más grande que la puerta?" |

(Los ejemplos ajenos ensenan la forma. No se copian ni su tema ni su frase.)

- **Prohibido abrir con:** un dato o una cifra suelta (en nuestras curvas pierde 13-20 % en 3 segundos; algo tuyo, 2-9 %), una hora o un dia
  ("Day 9.", "At 3:07 a.m."), el planeta entero (salvo en una escalera, apartado 0), un nombre que nadie conoce, un saludo o la respuesta.
- En cada Laboratorio, **7 de los 14 como mucho** empiezan por "¿Y si...?" / "What if...?"; el resto usa otras palancas. En un mismo lote no hay dos
  ganchos con la misma forma seguidos.
- El gancho cumple lo que promete el titulo, pero no hace falta que repita sus palabras.

## 3. Lo que viene despues

- **Segunda frase: empeora.** Ni contexto, ni precio, ni "resulta que". Si se puede quitar y todo se entiende, se quita.
- **Cada frase es un "pero" o un "asi que"** de la anterior. Si entre dos frases solo cabe "y ademas", sobra una.
- **La explicacion va escondida en lo que pasa.** No "la presion baja y el aire se expande", sino "la burbuja hace lo que hace una bolsa de patatas en
  un avion: se hincha". Una comparacion con algo de casa por video, y buena.
- **Hacia la mitad, algo cambia de verdad:** el arreglo funciona y rompe otra cosa, el culpable era otro, el malo no era malo.
- **Lo que se planta, vuelve.** Un objeto de los primeros 10 segundos decide el final.
- **La respuesta de la primera frase no llega antes del ultimo cuarto.**
- **Ultima frase = el ultimo golpe:** una imagen o un chiste que da la vuelta al principio. Nunca una pregunta, un consejo, una moraleja, el nombre
  tecnico a secas ni "todo vuelve a la normalidad". Si el nombre tecnico tiene gracia, va antes del golpe.
- **Se oye, no se lee:** frases de 6 a 14 palabras con alguna de 2 o 3. Nada de "sin embargo", "dicho receptor", "debido a".
- **Verdad en los Laboratorios:** todo hecho se comprueba; lo dudoso se dice con naturalidad ("nadie ha encontrado que es"). La exageracion va en la
  forma de contarlo, nunca en el dato. El consejo de salud, en la descripcion.

**Frases muertas** (`motor/guion.py` las busca): "Mira lo que pasa en...", "Let's look inside...", "Se llama...", "It's called...", "Suele durar...",
"No es peligroso", "Se va solo", "Todavia no se sabe", "Did you know", "That's why...it's important", "So next time". Cuando la camara entra en el cuerpo, la
frase sigue contando la historia ("Follow that scratch, because it takes a wrong turn").

## 4. Que no salgan catorce iguales

Quitando las 7 escaleras de cada Laboratorio (apartado 0), los demas se reparten asi, **3 como mucho de cada una**, y nunca dos seguidas:
**la cuesta** (cada paso empeora el anterior) · **el culpable falso** (todo apunta a uno y es otro) · **el rebobinado** (se ve el final raro y se vuelve al
principio) · **el duelo** (tu contra alguien que se adapta) · **el reloj** (dia 1, dia 3, dia 14) · **el viaje** (sigues algo por dentro y se desvia).

Las 12-14 frases fijas del LabMotor (gancho, lo vive, corte, mecanismo, nombre) ya **no** son la plantilla: primero el guion entero y despues la
escena que lo dibuja, entrando y saliendo del cuerpo cuando la historia lo pida.

## 5. La pasada de critico (obligatoria, dos vueltas como minimo)

Se escriben **3 o 4 guiones seguidos como mucho**; luego se leen en frio, como quien esta en el sofa con el pulgar listo:
1. Marca la **primera frase donde deslizarias**. Esa se reescribe o se borra. Se repite hasta que no haya ninguna.
2. Tapa el final: ¿lo adivinas? Entonces cambialo.
3. Lee solo las primeras frases de todo el lote en lista. Si dos suenan igual, una se rehace.
4. Si un guion sigue siendo "correcto" tras dos vueltas, **se tira y se coge otra idea**. Correcto no vale.
5. `python3 motor/guion.py episodios/ysiNNN.json ... largos3d/hisNNN_sN_en.json ...` con todo el lote a la vez, hasta **0 avisos**. Solo caza fallos tontos: que
   pase no quiere decir que sea bueno.

Sin prisa y sin recortar pasos por gasto. Si no da tiempo a todo, se avisa de cuantos faltan; no se rellena con guiones flojos.

## 6. Modelos completos (el nivel minimo)

Los tres primeros no estan grabados: se pueden usar tal cual en el lote del 29/12 (con su comprobacion de siempre) y despues ya no se repiten.
`/` separa frases; las de 1 a 3 palabras pueden compartir escena con la de al lado.

### El Laboratorio, largo · palanca `imposible` · forma "rebobinado"
Fotograma 0: tu cara en el espejo con un ojo morado y el dedo senalando la frente. Texto: "¡Pero si fue la FRENTE!"
Titulo: "¿Por qué se te pone el ojo morado si te diste en la frente?"

> Te das en la frente con un armario, y a los dos días tienes el ojo morado. / Y al ojo no lo ha tocado nadie. / Rebobina hasta el golpe. /
> Estás agachado, te levantas, y la puerta del armario seguía abierta. / Clonc. / Te pasas la mano, y ahí está creciendo un huevo. /
> En la pierna, ese golpe sería un moratón plano. / Pero en la frente no hay sitio: está la piel, y debajo, hueso. / Y entre los dos se acaban de romper un montón
> de venitas. / La sangre sale, empuja hacia dentro y choca con el cráneo. / Así que empuja hacia el único lado que cede. / Hacia fuera. / Por eso parece que te va a
> salir un cuerno. / Te pones hielo, el cuerno baja, y te vas a dormir creyendo que has ganado. / Pero la sangre no se ha ido a ninguna parte. / Sigue ahí, suelta, debajo de la piel. /
> Y a la mañana siguiente haces lo peor que puedes hacer: ponerte de pie. / Porque desde la frente, todo es cuesta abajo. / Mientras desayunas, baja. Mientras estás en clase, baja. /
> Hasta que llega a la piel más fina de todo tu cuerpo: el párpado. / Y ahí se queda, y ahí se ve todo. / Primero morado. Luego verde. Luego amarillo. / No es que empeore: es tu cuerpo desmontando
> la sangre por piezas, y cada pieza es de un color. / Pero eso no lo sabe nadie en tu clase. / Todos quieren saber quién te ha pegado. / Y tú solo tienes la verdad: / ha sido un armario, hace dos días, y me dio en la frente.

(Descripcion: con un golpe fuerte, los dos ojos morados, vomitos o mucho sueno, al medico.)

### The Mad Maybe Lab, largo · palanca `reto` · forma "duelo"
Fotograma 0: una arandela entrando por la ranura y una chocolatina cayendo. Texto: "PAID: $0.00"
Titulo: "How Does a Vending Machine Know Your Coin Is Fake?"

> Somebody just bought a candy bar from your machine with a metal washer. / Same size as a quarter. It cost him two cents. / And he just texted his friends. /
> So you weigh every coin. A washer has a hole in it, so it's too light, and it drops right back out. / You win. / He comes back with a disc of steel. No hole. Perfect weight. / Free candy. /
> So you hide a magnet next to the slot. Steel sticks to it. A real quarter doesn't. / And now there's a steel disc stuck in your machine, and nobody can pay. / So you add a lever that wipes the magnet clean. That's
> what the coin return is for. / He's smiling. He has brass. / Magnets don't care about brass. / Except when brass is moving. / Roll any metal past a magnet and it slows down, like it's rolling
> through honey. / And every metal gets its own amount of honey. / So you build a ramp, a magnet, and a gap. / A real quarter slows down just enough, and falls in the box. / Brass comes in too fast, jumps the gap, and lands back in his hand. /
> For a week, nothing. / Then you open the box. Forty candy bars gone. One quarter. / It's a real quarter. / It's on a string. / So you put in a little gate that only opens one way. He pulls, and the string snaps. / And you keep
> the quarter. / So he brings a coin from another country. Same size. Same weight. Worth almost nothing. / And you're tired of ramps. / So you rip them out, and you put in two coils of wire with electricity running through them. / The coin rolls between them, and for a split
> second, its metal bends the signal. / A quarter bends it like a quarter. Nothing in his pocket does. / He tries eleven coins. Eleven coins come back. / He stands there for a while. / Then he takes out a real quarter, and he pays. /
> And the candy bar gets stuck.

### Historias Sin Blanca, Short entero · palanca `regla-con-castigo` + `herida`
Fotograma 0: el salon a oscuras con una sola lampara encendida y tu mirando a tu padre. Texto: "ONE LEFT."
Titulo: "Every Time My Dad Lies, a Light Goes Out"

> Every time my dad lies, a light in our house goes out. Tonight we're down to one. / Mom thinks it's the wiring. She's changed the same bulb nine times. / I'm the only one who's noticed when it happens. /
> The first one was the hallway. "I'll be at your game," Dad said. Click. / Then the kitchen. "I already ate." Click. / Then, "Work was great." And we lost the whole upstairs. / So I followed him. Eight in the morning. Suit. Briefcase. /
> He walked to the park, he sat on a bench, and he stayed there until six. / He came home and said he was tired. The porch went dark. / That was yesterday. / Now there's one light left. It's over my brother's bed. He's five, and he's scared of the dark. /
> And he looks up at Dad and says, "Are we going to be okay?" / Dad opens his mouth. / "Don't," I say. / Dad looks at me. Then he looks up at the bulb. / And I see it in his face. He knows. He's always known. / "I've been
> counting them too," he says. / And he sits down on the floor. "I lost my job in March. I'm scared. And I don't know if we're going to be okay." / Nothing happens. / And then the hallway comes on. / Then the kitchen. The stairs. The porch. Until the whole house is so bright the neighbors come out to look. / Mom's in
> the doorway. She heard everything. / She sits down next to him and takes his hand. "I'm not worried," she says. / Click. / And Dad and I both look at the lamp.

### Broke Toons · palanca `frase-fuera-de-sitio` · `episodios/ep107.json`
Dos personas que quieren cosas opuestas, alguien que manda y alguien que no deberia estar ahi. El chiste lo hace un dialogo corto, no el narrador.
Cada escena sube la mentira o el lio; la ultima frase remata con algo que ya habia salido.

### Antes y despues (`ysi306`, el mismo tema y el mismo dibujo)

| Antes | Despues |
|---|---|
| ¿Y si al despertarte con fiebre tu cuarto pareciera diminuto? | ¿Y si te despertaras con la mano más grande que la puerta? |
| Tienes fiebre y te despiertas en mitad de la noche. | Tienes fiebre, son las tres, y la pared se está alejando. |
| Mira lo que pasa en tu cerebro. | Cierras los ojos, los abres... y sigue igual. |
| Entonces calcula mal las distancias y los tamaños. | Coge una puerta normal, y le sale de casa de muñecas. |
| Suele durar unos minutos y se va solo. | Y justo cuando vas a gritar, la pared vuelve de golpe a su sitio. |
| Al bajar la fiebre, tu cuarto vuelve a su tamaño. | Por la mañana, por si acaso, mides la mano con la puerta. |
