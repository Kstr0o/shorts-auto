# Que toma de voz va en cada frase, los silencios y lo que dice el marcador en cada momento
TOMA = dict(narrador='guion_narrador_201', zombi='guion_zombi_000', fantasma='guion_fantasma_000', madre='guion_madre_000'); VEL = dict(narrador=1.06, zombi=1.0, fantasma=1.0, madre=1.0)
HUECO = [.06, .10, .30, .15, .55, 1.10, .35, .40, .80, 1.05, .35, .50, .55, .55, 1.25, .45, .85, .40, .45]       # silencio antes de cada frase: los largos son para el chiste
SUELTA = {}       # frase -> otra toma
VEL_F = {}       # frase -> otra velocidad
FIJA = {}
def marcador(T, B):       # (izquierda, derecha, tantos, tantos, color izquierda, color derecha, desde que segundo)
    a, b, c, d, e, f = T[6]['ini'] + .18, T[10]['ini'] + .18, T[14]['ini'] + .18, B['p17'][0], T[17]['ini'] + .18, B['p20'][0]; M = ('ZOMBIS', 'FANTASMAS'); K = ((52, 150, 50), (112, 104, 225)); A = ('TODOS', 'TU MADRE'); Q = ((80, 70, 120), (225, 40, 100)); return [(*M, '0', '0', *K, 0), (*M, '0', '1', *K, a), (*M, '1', '1', *K, b), (*M, '1', '2', *K, c), (*A, '0', '0', *Q, d), (*A, '0', '1', *Q, e), (*M, '0', '0', *K, f)]
