# Que toma de voz va en cada frase, los silencios y lo que dice el marcador en cada momento
TOMA = dict(narrador='guion_narrador_201', perro='guion_perro_101', gato='guion_gato_100', humano='guion_humano_112', bebe='guion_bebe_010'); VEL = dict(narrador=1.06, perro=1.0, gato=1.0, humano=1.0, bebe=1.0)
HUECO = [.02, .04, .10, .72, .45, .50, .45, .75, 1.55, .65, .40, 1.35, .75, .45, .50, .55, .95, .45]       # silencio antes de cada frase: los largos son para el chiste
SUELTA = {**dict.fromkeys((0, 1, 3, 17), 'gancho_narrador_100'), 2: 'gancho_perro_000', 4: 'gancho_gato_200', 7: 'guion_perro_000'}       # frase -> otra toma
VEL_F = {0: 1.12, 1: 1.12, 2: 1.1, 3: 1.12}       # frase -> otra velocidad
FIJA = {}
GANCHO = {0: ('HAS DICHO', '«PASEO»'), 1: ('DELANTE DE', 'MIL PERROS')}       # frases del principio que salen en grande
def marcador(T, B):       # (izquierda, derecha, tantos, tantos, color izquierda, color derecha, desde que segundo)
    a, b, c, d, e, f = T[5]['ini'] + .18, T[9]['ini'] + .18, T[13]['ini'] + .18, B['p17'][0], T[16]['ini'] + .18, B['p20'][0]; M = ('PERROS', 'GATOS'); K = ((200, 105, 30), (80, 95, 135)); A = ('TODOS', 'EL BEBÉ'); Q = ((110, 60, 170), (240, 150, 15)); return [(*M, '0', '0', *K, 0), (*M, '1', '0', *K, a), (*M, '1', '1', *K, b), (*M, '1', '2', *K, c), (*A, '0', '0', *Q, d), (*A, '0', '1', *Q, e), (*M, '0', '0', *K, f)]
