# Radar de tendencias

Encuentra formatos de Short que están naciendo, antes de que se llenen. No adivina el futuro: ve lo que ya ha empezado a despegar en canales pequeños.

## Qué hace

- `radar.py barrer`: cada día, sin palabras clave, mira lo más visto de los últimos 5 días (búsqueda) y la lista de lo más popular de 30 países. Las dos hacen falta: la búsqueda devuelve lo mundial aunque se le pida un idioma, y lo que solo pega en un país sale en la lista. Se queda con los canales pequeños y avisa de los que hacen 3 o más Shorts de 1 M en 21 días. Lo ejecuta `radar.yml` y el resultado va a la rama `radar` (`hoy.md`), que guarda un solo commit.
- `formatos.json`: formatos vigilados. Cuenta cuántos canales distintos aciertan cada semana y dice la fase: semilla, SUBIENDO, lleno o CAYENDO.
- `radar.py buscar`: quién más hace un formato en todo YouTube en los últimos 30 días. Una búsqueda por consulta.
- `radar.py hoja`: portadas de los vídeos que se le pidan.
- Claude lee `hoy.md`, junta los canales que hacen lo mismo aunque el título o el idioma sean distintos y decide si merece un aviso.

## Regla del aviso

Lo que se busca es algo nada explotado o, si ya lo hacen unos pocos, con muchísima oportunidad (pedido del 30/12/2026).

**Sin explotar.** Sale en «Aciertan casi siempre»:

1. Un canal nuevo o recién despertado con 6 de sus 10 últimos Shorts por encima de 1 M (mínimo 5 Shorts con 2 días o más).
2. Sus vídeos comparten un formato que se puede describir en una frase. No vale si el éxito es de una persona, una película, un famoso o un producto.
3. Comprobado con `buscar`, en inglés, en español y con otras palabras: como mucho otro canal lo repite con éxito.
4. Lo podemos hacer nosotros con lo que hay (dibujo plano, LabMotor, Blender, bloques).

**Poco explotado con mucha oportunidad.** Tres canales o más con el mismo formato, fase SUBIENDO y menos de 15. Es más seguro, porque ya no depende de un solo canal, pero ya lo copian: avisar si los que lo hacen repiten el acierto y con `buscar` se ve que en inglés o en español casi no está.

## Con qué se probó (30/12/2026)

12 semanas, 84 búsquedas, unos 202.000 Shorts con los datos de los estudios anteriores.

- «X se convierte en Y secreto»: primer éxito el 16/10, la regla salta el 2/11 con 3 canales, el pico es la semana del 23/11 y a mediados de diciembre ya cae. La ola dura unas 9 semanas y el aviso llega 3 semanas antes del pico.
- Los canales que aciertan 6 de cada 10 veces siguen acertando: en 5 fechas de corte (de 33 a 43 canales en cada una), entre el 53 % y el 64 % de sus Shorts de las 2 semanas siguientes pasaron de 1 M. Los que aciertan menos de 3 de cada 10, un 13 %. La muestra favorece a los canales que acabaron bien, así que la cifra real será algo menor; la diferencia es lo que importa.
- 31/12/2026, por qué los 10 últimos Shorts y no los de 28 días: un canal que cambia de formato a mitad de mes arrastra lo de antes. En 5 fechas pasadas acierta casi lo mismo después (51 % frente a 53 %) y ve un 25 % más de canales. Caso que lo destapó: @nichtauflegen (llamadas a emergencias, alemán), 6 de 10 con el formato nuevo y 6 de 29 en el mes.
- Con un solo canal, el éxito puede ser suyo y no del formato. Eso no se sabe hasta que alguien más lo prueba.
- Solo con frases repetidas en los títulos, sin nadie que las lea, acierta 1 de cada 4 (29 de 124). Por eso la última criba la hace Claude.

## Cuota

49 búsquedas al día de las 100 del cubo de YouTube, que comparte con `originalidad.py` y `nicho.py`. Los martes no busca, para dejárselas a los guiones; la lista por países sigue. Unidades: unas 3.000 de las 10.000 diarias (720 la lista y el resto mirar canales; vigila hasta 2.200, `max_canales`, y a los ya conocidos los mira un día sí y otro no). Solo un `barrer` por día de cuota; si se lanza otro, no hace nada: el 31/12/2026 y el 1/1/2027 dos barridos en un día dejaron sin cuota de lectura a todos los canales hasta las 09:00 del siguiente.
