# Que toma de voz va en cada frase, los silencios y lo que dice el marcador en cada momento
TOMA = dict(narrador='guion_narrador_000', cachas='guion_cachas_001', vago='guion_vago_000'); VEL = dict(narrador=1.06, cachas=1.0, vago=1.0)
HUECO = [.06, .10, .30, .12, .35, .95, .25, .55, .45, .40, .75, .45, .55, .45, .75, .35, .50, .30, .60, 1.35, .75]       # silencio antes de cada frase: los largos son para el chiste
SUELTA = {3: 'guion_narrador_100', 6: 'guion_narrador_100', 11: 'guion_narrador_100'}       # frase -> otra toma
VEL_F = {}       # frase -> otra velocidad
FIJA = {}
def marcador(T, B):       # (izquierda, derecha, tantos, tantos, color izquierda, color derecha, desde que segundo)
    a, b, c, d, e, f = T[6]['ini'] + .18, T[10]['ini'] + .18, T[15]['ini'] + .18, B['p17'][0], T[19]['ini'] + .18, B['p21'][0]; M = ('GIMNASIO', 'SOFÁ'); K = ((215, 22, 22), (45, 80, 205)); A = ('PROPÓSITOS', 'SOFÁ'); Q = ((22, 140, 70), (45, 80, 205)); return [(*M, '0', '0', *K, 0), (*M, '1', '0', *K, a), (*M, '1', '1', *K, b), (*M, '1', '2', *K, c), (*A, '0', '0', *Q, d), (*A, '0', '1', *Q, e), (*M, '0', '0', *K, f)]
