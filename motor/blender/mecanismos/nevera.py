"""Nevera en corte: compresor, serpentin caliente de fuera, capilar y serpentin frio dentro; el gas lleva el calor de dentro afuera."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, Flujo


def zigzag(x, y0, y1, z0, z1, n, plano='YZ'):
    """Serpentin: tubo que va y viene n veces entre y0 e y1 subiendo de z0 a z1 (o en X si plano='XZ')."""
    pts = []
    for k in range(n + 1):
        z = lerp(z0, z1, k / n)
        a, b = (y0, y1) if k % 2 == 0 else (y1, y0)
        pts += [(x, a, z), (x, b, z)] if plano == 'YZ' else [(a, x, z), (b, x, z)]
    return pts


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La nevera cerrada, de tres cuartos.',
        'por_dentro': 'Se abre por delante: baldas, comida, y el circuito de tubos por fuera y por dentro.',
        'funciona': 'El gas da vueltas: frio (azul) dentro coge el calor de la comida y caliente (naranja) lo suelta fuera.',
        'compresor': 'Primer plano del compresor de abajo apretando el gas.',
        'condensador': 'El serpentin del lado, caliente: suelta el calor al aire de la cocina.',
        'evaporador': 'El serpentin de dentro, helado, con escarcha.',
        'puerta': 'Se abre la puerta y el aire frio cae hacia fuera por abajo.',
        'despiece': 'Puerta, baldas y circuito se separan.',
        'de_cerca': 'Primer plano del capilar (tubo finisimo) donde el gas se enfria de golpe.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'compresor_n': 'el compresor (aprieta el gas y lo calienta)',
        'condensador': 'el condensador (serpentin de fuera, suelta el calor)',
        'capilar': 'el capilar (tubo fino donde el gas se expande y se enfria)',
        'evaporador': 'el evaporador (serpentin de dentro, coge el calor)',
        'puerta_n': 'la puerta',
        'balda': 'una balda',
        'cuerpo_nevera': 'el cuerpo aislado de la nevera',
    }
    CENTRO = (0, 0, 1.8)
    ALEJA = 1.3
    TAM = 2.0
    CERRADAS = ('general', 'lejos', 'puerta')

    def construir(self, opc):
        M = self.M
        self.carcasa(caja_hueca('cuerpo_nevera', -1.0, 1.0, -0.9, 0.9, 0.5, 3.8, 0.1, M['blanco']))
        self.puerta = vacio('bisagra', (1.0, -0.95, 0))
        pu = caja('puerta_n', -2.0, 0, -0.08, 0.04, 0.5, 3.8, M['blanco'])
        pu.parent = self.puerta
        caja('tirador', -1.85, -1.75, -0.2, -0.08, 1.8, 2.8, M['aluminio']).parent = self.puerta
        self.carcasa(pu)
        caja('zocalo', -1.0, 1.0, -0.9, 0.9, 0, 0.5, M['acero_o'])
        for k, z in enumerate((1.3, 2.1, 2.75)):
            caja('balda' if k == 0 else f'balda{k}', -0.88, 0.88, -0.78, 0.78, z, z + 0.04, mat('cristal_b', (0.85, 0.9, 1), 0, 0.05, alfa=0.5))
        for x, z, c, s in ((-0.5, 0.65, 'rojo', 0.35), (0.3, 0.65, 'verde', 0.3), (-0.3, 1.34, 'amarillo', 0.3), (0.4, 1.34, 'azul', 0.25), (0, 2.14, 'rojo', 0.3)):
            caja(f'comida_{x}_{z}', x - s / 2, x + s / 2, -0.3, 0.3, z, z + s * 1.4, M[c])
        cil('compresor_n', 0.32, 0.4, (-0.55, 0.45, 0.25), m=M['negro'])
        HIELO = mat('hielo_n', (0.7, 0.85, 1), 0, 0.2, (0.5, 0.75, 1), 0.0)
        self.HIELO = HIELO
        cond = zigzag(-1.08, -0.7, 0.7, 0.7, 3.3, 9)
        evap = zigzag(0.72, -0.7, 0.7, 3.0, 3.6, 4, plano='XZ')
        curva('condensador', cond, 0.035, M['cobre'], liso_=False)
        curva('evaporador', evap, 0.04, HIELO, liso_=False)
        cap = [cond[-1], (-0.95, 0.75, 3.55), (-0.6, 0.72, 3.65), evap[0]]
        curva('capilar', cap, 0.015, M['cobre'], liso_=False)
        ret = [evap[-1], (0.85, 0.72, 3.65), (0.92, 0.82, 1.0), (0.3, 0.6, 0.3), (-0.55, 0.45, 0.45)]
        ida = [(-0.55, 0.45, 0.45), (-0.95, 0.6, 0.4), (-1.08, -0.7, 0.7)]
        curva('tubo_retorno', ret, 0.035, M['cobre'], liso_=False)
        curva('tubo_ida', ida, 0.035, M['cobre'], liso_=False)
        self.caliente = Flujo('gas_c', ida + cond[1:], 14, M['gas'], 0.05)
        self.frio = Flujo('gas_f', cap + evap[1:] + ret[1:], 14, M['aire'], 0.05)
        self.aire = Flujo('aire_cae', [(0, -0.6, 1.2), (0.2, -1.4, 0.6), (0.4, -2.2, 0.1)], 6, mat('aire_frio', (0.6, 0.8, 1), 0, 0.3, (0.6, 0.85, 1), 0.5, alfa=0.6), 0.09)
        self.separa(self.puerta, (-0.4, -1.6, 0))
        for o in [ob for ob in bpy.data.objects if ob.name.startswith('balda')]:
            self.separa(o, (0, -1.0, 0))

    def animar(self, a, p, t, f):
        abre = suave(p * 1.6) if a == 'puerta' else 0.0
        self.puerta.rotation_euler = (0, 0, -1.6 * abre)
        clave(self.puerta, 'rotation_euler', f)
        ver = a in ('funciona', 'compresor', 'condensador', 'evaporador', 'por_dentro', 'de_cerca', 'gira')
        self.caliente.mover(t, f, 0.12, ver)
        self.frio.mover(t, f, 0.12, ver)
        self.aire.mover(t, f, 0.5, a == 'puerta' and p > 0.3)
        brillo(self.HIELO, (0.5, 0.75, 1), 0.35 if a in ('evaporador', 'funciona') else 0.1, f)

    def plano(self, a, p, q, t):
        if a == 'compresor':
            return lerp(V(-2.4, -2.4, 1.0), V(-2.1, -2.0, 0.8), q), V(-0.55, 0.3, 0.3), 45
        if a == 'condensador':
            return lerp(V(-4.6, -2.6, 2.4), V(-4.2, -2.2, 2.2), q), V(-1.0, 0, 2.0), 40
        if a == 'evaporador':
            return lerp(V(-0.6, -2.6, 3.4), V(-0.4, -2.2, 3.3), q), V(0.0, 0.6, 3.3), 45
        if a == 'de_cerca':
            return lerp(V(-2.0, -1.6, 4.4), V(-1.8, -1.3, 4.2), q), V(-0.8, 0.7, 3.6), 45
        if a == 'puerta':
            return lerp(V(-2.2, -6.5, 2.4), V(-1.8, -6.0, 2.2), q), V(0.2, -0.5, 1.6), 40
        return None
