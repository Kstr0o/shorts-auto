# Que toma de voz va en cada frase, los silencios y lo que dice el marcador en cada momento
TOMA = dict(narrador='guion_narrador_201', nino='guion_nino_202', rey='guion_rey_201'); VEL = dict(narrador=1.06, nino=1.0, rey=1.0)
HUECO = [.02, .04, .50, .98, .80, .50, .45, .50, 1.80, .45, .30, .40, .50, .50, .85, .55, .55]       # silencio antes de cada frase: los largos son para el chiste
SUELTA = {**dict.fromkeys((0, 1, 9, 16), 'gancho_narrador_202'), 2: 'gancho_rey_102', 3: 'guion_rey_002', 15: 'guion_narrador_101'}       # frase -> otra toma
VEL_F = {0: 1.08, 1: 1.12}       # frase -> otra velocidad
FIJA = {}
GANCHO = {0: ('NO', 'GRITES'), 1: ('HAY MIL NIÑOS', 'DURMIENDO')}       # frases del principio que salen en grande
def marcador(T, B):       # (izquierda, derecha, tantos, tantos, color izquierda, color derecha, desde que segundo)
    a, b, c, d, e, f = T[5]['ini'] + .18, T[8]['ini'] + .18, T[12]['ini'] + .18, B['p15'][0], T[15]['ini'] + .18, B['p18'][0]; M = ('NIÑOS', 'REYES'); K = ((240, 140, 10), (110, 45, 185)); A = ('TODOS', 'CAMELLOS'); Q = ((20, 120, 130), (165, 95, 40)); return [(*M, '0', '0', *K, 0), (*M, '1', '0', *K, a), (*M, '1', '1', *K, b), (*M, '2', '1', *K, c), (*A, '0', '0', *Q, d), (*A, '0', '1', *Q, e), (*M, '0', '0', *K, f)]
