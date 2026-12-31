# Que toma de voz va en cada frase, los silencios y lo que dice el marcador en cada momento
TOMA = dict(narrador='guion_narrador_102', madre='guion_madre_001', abuela='guion_abuela_000', nieto='guion_nieto_001'); VEL = dict(narrador=1.06, madre=1.0, abuela=1.0, nieto=1.0)
HUECO = [.06, .10, .30, .15, .40, .95, .25, .55, .40, .45, .80, .40, .55, .50, .35, .45, .55, .45, 1.35, .45, .70]       # silencio antes de cada frase: los largos son para el chiste
SUELTA = {0: 'guion_narrador_201', 4: 'guion_narrador_201', 18: 'guion_abuela_101'}       # frase -> otra toma
VEL_F = {}       # frase -> otra velocidad
FIJA = {}
def marcador(T, B):       # (izquierda, derecha, tantos, tantos, color izquierda, color derecha, desde que segundo)
    a, b, c, d, e, f = T[6]['ini'] + .18, T[11]['ini'] + .18, T[15]['ini'] + .18, B['p17'][0], T[19]['ini'] + .18, B['p22'][0]; M = ('MADRES', 'ABUELAS'); K = ((225, 25, 80), (110, 45, 190)); A = ('NIETO', 'JAMÓN'); Q = ((245, 150, 10), (150, 30, 20)); return [(*M, '0', '0', *K, 0), (*M, '0', '1', *K, a), (*M, '1', '1', *K, b), (*M, '1', '2', *K, c), (*A, '0', '0', *Q, d), (*A, '0', '1', *Q, e), (*M, '0', '0', *K, f)]
