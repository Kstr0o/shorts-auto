# Arranques nuevos (1 a 6 de enero)

Cada carpeta sustituye los archivos del mismo nombre en `historia-<nombre>/` del motor. Se renderizan solo los planos cambiados; los demás clips limpios (`short-<nombre>/clips/pNN.mp4`) se reutilizan.

| historia | planos a renderizar | voz | plan de `empalma.py` |
|---|---|---|---|
| esqueleto | p01 | gancho nuevo | desde p07, frase_desde 6, planos [p01], pausas [.35], orden p07, p02, p08 … p20 (salen p03, p04, p05 y p06), recorta 24 |
| herobrine | p01 | gancho nuevo | desde p02, frase_desde 1, planos [p01], pausas [.20] |
| enderman | p01, p02 | gancho nuevo | desde p03, frase_desde 2, planos [p01, p02], pausas [.18, .22] |
| hielo | p01, p16 | la de siempre | no hace falta |
| perro | p01, p16 | la de siempre | no hace falta |

En esqueleto, la frase 0 son las dos del gancho seguidas, en un solo wav. En todas, copiar `voz.wav`, `palabras.json`, `tiempos.json`, `guion.json` y `gancho.json` a `historia-<nombre>/voz/` antes de renderizar: `planos.py` toma de ahí la duración exacta de cada plano.

Montaje con `montar.py` de esta carpeta y `letra.ttf` dentro de la carpeta de la historia.
