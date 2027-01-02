# Que toma de voz va en cada frase, los silencios y lo que dice el marcador en cada momento
TOMA = dict(narrador='guion_narrador_201', suegra='guion_suegra_111', yerno='guion_yerno_111', hija='guion_hija_011'); VEL = dict(narrador=1.06, suegra=1.0, yerno=1.0, hija=1.0)
HUECO = [.06, .10, .30, .20, .55, .35, .50, .95, .80, .50, .40, .85, .45, .50, .65, .40, .45, .58]       # silencio antes de cada frase: los largos son para el chiste
SUELTA = {10: 'guion_suegra_011', 12: 'guion_narrador_101', 15: 'guion_suegra_012'}       # frase -> otra toma
VEL_F = {}       # frase -> otra velocidad
FIJA = {}
def marcador(T, B):       # (izquierda, derecha, tantos, tantos, color izquierda, color derecha, desde que segundo)
    a, b, c, d, e, f = T[5]['ini'] + .18, T[8]['ini'] + .18, T[12]['ini'] + .18, B['p14'][0], T[16]['ini'] + .18, B['p20'][0]; M = ('SUEGRAS', 'YERNOS'); K = ((205, 35, 120), (30, 105, 220)); A = ('TODOS', 'LA HIJA'); Q = ((110, 60, 170), (240, 150, 15)); return [(*M, '0', '0', *K, 0), (*M, '1', '0', *K, a), (*M, '1', '1', *K, b), (*M, '2', '1', *K, c), (*A, '0', '0', *Q, d), (*A, '0', '1', *Q, e), (*M, '0', '0', *K, f)]
GANCHO = {0: ('¡UY! HAS', 'ENGORDADO'), 1: ('PUES ANDA', 'QUE USTED')}       # frases del principio que salen en grande
