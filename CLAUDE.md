# CLAUDE.md

Normas de trabajo para reducir los fallos típicos al programar con IA. Se suman a las instrucciones propias de este repo; si chocan, mandan las del repo.

Idea basada en las observaciones de Andrej Karpathy recogidas en https://github.com/multica-ai/andrej-karpathy-skills (redactado de nuevo y en español).

Estas normas priorizan el cuidado sobre la velocidad. En tareas triviales, usa el sentido común.

## 1. Pensar antes de programar

- Di qué estás suponiendo. Si no estás seguro, pregunta.
- Si la petición se puede entender de varias formas, dilo en vez de elegir en silencio.
- Si hay una forma más sencilla de hacerlo, propónla.
- Si algo no está claro, para y explica qué es lo que no entiendes.

## 2. Lo más simple que funcione

- Nada que no se haya pedido: ni funciones extra, ni opciones "por si acaso", ni abstracciones para un solo uso.
- Nada de manejar errores que no pueden pasar.
- Si salen 200 líneas y caben en 50, reescríbelo.

## 3. Cambios quirúrgicos

- Toca solo lo necesario. No "mejores" código, comentarios o formato de al lado.
- No refactorices lo que funciona. Respeta el estilo que ya hay.
- Si ves código muerto que no es tuyo, avisa, pero no lo borres.
- Sí limpia lo que tu propio cambio deje sin usar (imports, variables, funciones).
- Cada línea cambiada tiene que poder explicarse por lo que se pidió.

## 4. Objetivos comprobables

Convierte cada tarea en algo que se pueda verificar:
- "Arregla el fallo" -> reprodúcelo (prueba o ejecución) y comprueba que deja de pasar.
- "Añade validación" -> prueba con entradas malas y comprueba que se rechazan.
- "Reorganiza X" -> el resultado tiene que ser el mismo antes y después.

En tareas de varios pasos, escribe un plan corto con la comprobación de cada paso y no des nada por hecho sin haberlo comprobado.
