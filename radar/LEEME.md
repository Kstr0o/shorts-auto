# Radar de tendencias

Encuentra formatos de Short que están naciendo, antes de que se llenen. No adivina el futuro: ve lo que ya ha empezado a despegar en canales pequeños.

## Qué hace

- `radar.py barrer`: cada día mira lo más visto de los últimos 5 días en 6 categorías y 4 idiomas, sin palabras clave. Se queda con los canales pequeños y avisa de los que hacen 3 o más Shorts de 1 M en 21 días. Lo ejecuta `radar.yml` y el resultado va a la rama `radar` (`hoy.md`).
- `formatos.json`: formatos vigilados. Cuenta cuántos canales distintos aciertan cada semana y dice la fase: semilla, SUBIENDO, lleno o CAYENDO.
- `radar.py hoja`: portadas de los vídeos que se le pidan.
- Claude lee `hoy.md`, junta los canales que hacen lo mismo aunque el título o el idioma sean distintos y decide si merece un aviso.

## Regla del aviso

1. Tres canales distintos, al menos uno nuevo, con Shorts de 1 M del mismo formato en 21 días.
2. Los canales que lo hacen repiten el acierto (mirar cuántos de sus Shorts llegan a 1 M, no solo el mejor).
3. Fase SUBIENDO y menos de 15 canales, o ya funciona en otro idioma y en inglés o español casi no está.
4. Lo podemos hacer nosotros con lo que hay (dibujo plano, LabMotor, Blender, bloques).

## Con qué se probó (30/12/2026)

12 semanas, 84 búsquedas, unos 202.000 Shorts con los datos de los estudios anteriores.

- «X se convierte en Y secreto»: primer éxito el 16/10, la regla salta el 2/11 con 3 canales, el pico es la semana del 23/11 y a mediados de diciembre ya cae. La ola dura unas 9 semanas y el aviso llega 3 semanas antes del pico.
- Solo con frases repetidas en los títulos, sin nadie que las lea, acierta 1 de cada 4 (29 de 124). Por eso la última criba la hace Claude.

## Cuota

35 búsquedas al día de las 100 del cubo de YouTube, que comparte con `originalidad.py` y `nicho.py`. Los martes no busca, para dejárselas a los guiones.
