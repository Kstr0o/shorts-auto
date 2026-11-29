# Guiones del motor 3D

Aquí van los guiones que se hacen con el motor 3D (`motor/tres/`, formato completo en su LEEME):

- `hisNNN_en.json`, `labNNN_es.json`: un largo. `hisNNN_s1_en.json`...: sus Shorts anzuelo (con `"formato": "vertical"`).
- `epNNN.json`, `ysiNNN.json`: un Short diario en los dos idiomas (se renderiza como `epNNN_es` y `epNNN_en`).
- `hisNNN.js`: decorados propios de ese largo (opcional; valen también para sus anzuelos).

**Cómo entra en el lote semanal:** el id va en `lote/cola_largos.json` o `lote/cola_auto.json` como siempre. Si el guion de ese
vídeo está aquí, el lote lo hace en 3D; si no, lo hace con el motor de siempre. No hay que tocar nada más.

**Pruebas:** cambiar `render.txt` en una rama `claude/` lanza `largo3d.yml` y deja los mp4 en la rama `pruebas3d`. No sube nada.
