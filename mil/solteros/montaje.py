# Que toma de voz va en cada frase, los silencios y lo que dice el marcador en cada momento
TOMA = dict(narrador='guion_narrador_201', soltero='guion_soltero_010', novia='guion_novia_110', novio='guion_novio_002'); VEL = dict(narrador=1.06, soltero=1.0, novia=1.0, novio=1.0)
HUECO = [.06, .10, .30, .15, .60, .85, .35, .55, .35, .25, .35, 1.35, .60, .20, .75, .35, .45, .55, .75, .50, .65]       # silencio antes de cada frase: los largos son para el chiste
SUELTA = {}       # frase -> otra toma
VEL_F = {}       # frase -> otra velocidad
FIJA = {}
def marcador(T, B):       # (izquierda, derecha, tantos, tantos, color izquierda, color derecha, desde que segundo)
    a, b, c, d, e, f = T[5]['ini'] + .18, T[10]['ini'] + .18, T[15]['ini'] + .18, B['p19'][0], T[18]['ini'] + .18, B['p22'][0]; M = ('SOLTEROS', 'PAREJAS'); K = ((240, 120, 10), (225, 40, 100)); A = ('TODOS', 'PERRO'); Q = ((110, 60, 200), (150, 80, 25)); return [(*M, '0', '0', *K, 0), (*M, '0', '1', *K, a), (*M, '1', '1', *K, b), (*M, '2', '1', *K, c), (*A, '0', '0', *Q, d), (*A, '0', '1', *Q, e), (*M, '0', '0', *K, f)]
GANCHO = {0: ('TÚ, PONIENDO LA FUNDA DEL', 'EDREDÓN'), 1: ('Y OTROS', 'MIL SOLTEROS')}       # frases del principio que salen en grande
