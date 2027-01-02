# Las dos metricas de nuestros Shorts (30/12)

`curvas.json`: 256 Shorts de 6 canales (100+ vistas, hasta 180 s) con vistas, vistas que se quedan, % visto y la curva de retencion en 100 puntos.
Se rehace con el workflow "Estudio de retencion (solo lectura)" (`curvas.py`).

- **Se quedan para mirar** = `engagedViews / views` (se queda corto cuando la gente lo ve mas de una vez; mejor `E / (V - E * (c0 - 1))`, con `c0` = primer punto de la curva. Es una estimacion: manda el "Vistos frente a deslizados" de Studio).
- **% visto** = `averageViewPercentage`. Es la media de la curva.
- La curva empieza por encima de 1 porque quien llega al final lo vuelve a empezar: inicio y final van juntos (0,92). Por eso subir los que llegan al final cuenta doble.

| Punto del video | 1 % | 10 % | 20 % | 35 % | 50 % | 80 % | 99 % |
|---|---|---|---|---|---|---|---|
| Mediana de los 256 | 1,28 | 1,14 | 0,89 | 0,66 | 0,54 | 0,42 | 0,30 |
| Los 25 mejores | 1,55 | 1,40 | 1,17 | 0,97 | 0,88 | 0,72 | 0,57 |

- La caida del 10 al 30 % del video (segundos 4 a 10) es la que decide el % visto (correlacion 0,79). La de los 3 primeros segundos, no (-0,21).
- Ninguno llega al 75 % de "se quedan"; 14 de 256 pasan del 90 % visto y 28 del 80 %.
- 110 Shorts de los Laboratorios segun su segunda y tercera frase (siguen ahi en el segundo 10, de los que habia en el 3 / % visto / se quedan):
  escalera 75 / 74 / 52 (24 videos); te pasa a ti 65 / 65 / 53 (34); explica 67 / 71 / 51 (12); caso ajeno 60 / 63 / 47 (40). Aguanta quitando fecha y duracion.
- Relacion con las vistas, dentro de cada canal: 0,3-0,5 con "se quedan" y 0-0,5 con % visto. Ayuda, no asegura.
