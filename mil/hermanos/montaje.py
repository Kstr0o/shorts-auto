# Que toma de voz va en cada frase, los silencios y lo que dice el marcador en cada momento
TOMA = dict(narrador='narrador_202', pequeno='pequeno_210', mayor='mayor_011', papa='papa_101'); VEL = dict(narrador=1.06, pequeno=1.0, mayor=1.0, papa=1.08)
HUECO = [.06, .10, .12, .08, .12, .14, .36, .34, .42, .45, 1.45, .30, .42, .10, .90, 1.35, .20, .55, .80, .14]       # silencio antes de cada frase: los largos son para el chiste
SUELTA = {2: 'caso1_r1_narrador_100', 3: 'caso1_r1_pequeno_100', 4: 'caso1_r1_narrador_100', 5: 'caso1_r1_narrador_100', 6: 'caso1_r1_mayor_000'}       # frase -> otra toma
VEL_F = {6: 1.12}       # frase -> otra velocidad
FIJA = {7: 11.198}       # frase -> segundo exacto en que empieza: desde aqui todo sigue donde estaba
def marcador(T, B):       # (izquierda, derecha, tantos, tantos, color, color o None = azul y amarillo, desde que segundo)
    a, b, c, d = T[7]['ini'] + .18, T[11]['ini'] + .18, T[16]['ini'], B['p25'][0]; M = ('MAYORES', 'PEQUEÑOS'); return [(*M, '0', '0', None, None, 0), (*M, '1', '0', None, None, a), (*M, '1', '1', None, None, b), ('TODOS', 'PAPÁ', '2000', '1', (235, 110, 30), (30, 140, 60), c), (*M, '0', '0', None, None, d)]
