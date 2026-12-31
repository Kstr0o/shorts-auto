# Que toma de voz va en cada frase, los silencios y lo que dice el marcador en cada momento
TOMA = dict(narrador='guion_narrador_000', hombre='guion_hombre_010', mujer='guion_mujer_101'); VEL = dict(narrador=1.06, hombre=1.0, mujer=1.0)
HUECO = [.06, .10, .30, .10, .50, .30, .25, .70, .35, .75, .75, .45, .70, .30, .45, .70, .55, .60, .75, .50, 1.55, .85]       # silencio antes de cada frase: los largos son para el chiste
SUELTA = {18: 'guion_narrador_002'}       # frase -> otra toma
VEL_F = {}       # frase -> otra velocidad
FIJA = {19: 31.52}
def marcador(T, B):       # (izquierda, derecha, tantos, tantos, color izquierda, color derecha, desde que segundo)
    a, b, c, d, e, f = T[6]['ini'] + .18, T[11]['ini'] + .18, T[16]['ini'] + .18, B['p21'][0], T[20]['ini'] + .18, B['p23'][0]; M = ('HOMBRES', 'MUJERES'); K = ((28, 98, 240), (225, 35, 115)); A = ('TODOS', 'CUCARACHA'); Q = ((235, 110, 30), (120, 62, 24)); return [(*M, '0', '0', *K, 0), (*M, '0', '1', *K, a), (*M, '1', '1', *K, b), (*M, '1', '2', *K, c), (*A, '0', '0', *Q, d), (*A, '0', '1', *Q, e), (*M, '0', '0', *K, f)]
