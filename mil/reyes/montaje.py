# Que toma de voz va en cada frase, los silencios y lo que dice el marcador en cada momento
TOMA = dict(narrador='guion_narrador_202', papanoel='guion_papanoel_100g', rey='guion_rey_210', abuela='guion_abuela_212'); VEL = dict(narrador=1.06, papanoel=1.0, rey=1.0, abuela=1.18)
HUECO = [.06, .10, .30, .10, .75, .30, .20, .70, .55, .80, .75, .50, .75, .30, 1.20, .45, .60, .35, .35, 1.00, .75]       # silencio antes de cada frase: los largos son para el chiste
SUELTA = {0: 'guion_narrador_001', 13: 'guion_narrador_101', 18: 'guion_abuela_011'}       # frase -> otra toma
VEL_F = {18: 1.04}       # frase -> otra velocidad
FIJA = {}
def marcador(T, B):       # (izquierda, derecha, tantos, tantos, color izquierda, color derecha, desde que segundo)
    a, b, c, d, e = T[6]['ini'] + .18, T[11]['ini'] + .18, T[17]['ini'], T[19]['ini'] + .18, B['p25'][0]; M = ('PAPÁ NOEL', 'REYES'); K = ((225, 25, 30), (110, 40, 200)); A = ('TODOS', 'ABUELAS'); Q = ((235, 110, 30), (220, 45, 130)); return [(*M, '0', '0', *K, 0), (*M, '1', '0', *K, a), (*M, '1', '1', *K, b), (*A, '0', '0', *Q, c), (*A, '0', '1', *Q, d), (*M, '0', '0', *K, e)]
