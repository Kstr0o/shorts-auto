# Acabado propio de la historia del esqueleto para montar.py. Colores en BGR; DUR = duracion de cada plano; G['frases'] = [inicio, fin, texto].
NUM = []
# destellos: (plano, segundo, fuerza, color BGR, caida)
FL = [('p01', .84, .55, (1., 1., 1.), .07), ('p01', 2.35, .22, (.8, .92, 1.), .08), ('p08', DUR['p08'] * .36, .45, (.35, .62, 1.), .16), ('p11', DUR['p11'] * .60, .30, (1., 1., 1.), .08), ('p14', DUR['p14'] - 1.45, .30, (.62, .9, 1.), .22), ('p17', DUR['p17'] * .66, .35, (1., 1., 1.), .08), ('p18', DUR['p18'] * .56, .35, (.45, .75, 1.), .14), ('p19', DUR['p19'] * .74, .30, (1., 1., .8), .16)]
# planos oscuros que se aclaran para que se lean en el movil (exponente: menos de 1 aclara)
LUZ = dict(p01=.85, p03=.74, p04=.80, p05=.80, p06=.88, p07=.90, p09=.80, p10=.88, p11=.88, p12=.82, p13=.88, p15=.86)
# avisos de logro: (plano, segundo, duracion, titulo, texto, icono, color del titulo)
LOGROS = [('p07', .20, DUR['p07'] - .25, 'Advancement Made!', 'Worst Shot Ever', 'item/arrow', (0, 1., 1.)), ('p20', G['frases'][-1][1] - .30 - INI['p20'], 9, 'Challenge Complete!', 'Never Missed Once', 'item/arrow', (1., .53, 1.))]
HONDO = (); SUAVE = ('p02', 'p19'); ACERCA = 0
