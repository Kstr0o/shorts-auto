# Que toma de voz va en cada frase, los silencios y lo que dice el marcador en cada momento
TOMA = dict(narrador='guion_narrador_001', paisano='guion_paisano_000', urbano='guion_urbano_002', vecina='guion_vecina_101'); VEL = dict(narrador=1.06, paisano=1.0, urbano=1.0, vecina=1.0)
HUECO = [.06, .10, .30, .15, .35, .35, .55, .30, .60, .15, .30, .85, .50, .70, .15, 1.30, .35, .55, .20, 1.75, .70]       # silencio antes de cada frase: los largos son para el chiste
SUELTA = {1: 'guion_narrador_102'}       # frase -> otra toma
VEL_F = {}       # frase -> otra velocidad
FIJA = {}
def marcador(T, B):       # (izquierda, derecha, tantos, tantos, color izquierda, color derecha, desde que segundo)
    a, b, c, d, e, f = T[7]['ini'] + .18, T[12]['ini'] + .18, T[16]['ini'] + .18, B['p18'][0], T[19]['ini'] + .18, B['p22'][0]; M = ('PUEBLO', 'CIUDAD'); K = ((20, 125, 50), (45, 75, 190)); A = ('TODOS', 'PALOMA'); Q = ((240, 130, 10), (80, 95, 125)); return [(*M, '0', '0', *K, 0), (*M, '1', '0', *K, a), (*M, '1', '1', *K, b), (*M, '2', '1', *K, c), (*A, '0', '0', *Q, d), (*A, '0', '1', *Q, e), (*M, '0', '0', *K, f)]
