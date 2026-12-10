"""Bascula de bano mecanica: al subirte, la tapa baja y empuja unas palancas que reparten el peso y lo reducen; las
palancas estiran un muelle y tiran de una cremallera que hace girar el pinon del disco con los numeros."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, muelle, rueda_dentada

BAJA = 0.12                # cuanto baja la tapa con el peso


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La bascula en el suelo, con el disco de numeros en la ventanita.',
        'por_dentro': 'Se abre por la mitad: palancas, muelle, cremallera y disco.',
        'funciona': 'Cae un peso encima, la tapa baja y el disco gira hasta el numero.',
        'pesa': 'Cae el peso y la tapa baja un poquito.',
        'palancas': 'Las palancas en forma de V juntan la fuerza en el centro.',
        'muelle': 'El muelle se estira: cuanto mas peso, mas se estira.',
        'disco': 'La cremallera gira el pinon y el disco se para en el numero.',
        'despiece': 'Tapa, palancas, muelle y disco se separan.',
        'de_cerca': 'Primer plano de la cremallera y el pinon.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'tapa_b': 'la tapa (donde te subes)',
        'palanca_b0': 'la palanca',
        'muelle_b': 'el muelle',
        'cremallera': 'la cremallera',
        'pinon_b': 'el pinon',
        'disco_b': 'el disco con los numeros',
        'peso_b': 'el peso',
    }
    CENTRO = (0, 0, 0.5)
    TAM = 2.4

    def construir(self, opc):
        M = self.M
        caja_hueca('base_b', -1.4, 1.4, -1.4, 1.4, 0, 0.5, 0.05, M['blanco'], abierta_arriba=True)
        self.tapa = vacio('tapa_piv', (0, 0, 0))
        t = self.carcasa(caja_hueca('tapa_b', -1.45, 1.45, -1.45, 1.45, 0.45, 0.62, 0.04, mat('gris_b', (0.6, 0.62, 0.66), 0.2, 0.4)))
        t.parent = self.tapa
        restar(t, [caja('ventana', -0.3, 0.3, -1.3, -0.9, 0.5, 0.7)])
        self.pal = []
        for k, (x, y) in enumerate(((-1.2, -1.2), (1.2, -1.2), (-1.2, 1.2), (1.2, 1.2))):
            piv = vacio(f'palanca_piv{k}', (x, y, 0.15))
            L = math.hypot(x, y) - 0.15
            p_ = caja(f'palanca_b{k}', 0, L, -0.05, 0.05, -0.03, 0.03, M['acero'])
            p_.rotation_euler = (0, 0, math.atan2(-y, -x))
            p_.parent = piv
            self.pal.append((piv, math.atan2(-y, -x)))
        caja('placa_b', -0.2, 0.2, -0.2, 0.2, 0.12, 0.16, M['acero_o'])
        self.mu = muelle('muelle_b', 0.06, 0.6, 8, 0.012, M['acero'])
        self.mu.rotation_euler = (0, math.pi / 2, 0)
        self.mu.location = (0.25, 0, 0.14)
        self.cre = caja('cremallera', -0.2, 0.9, -0.49, -0.43, 0.26, 0.32, M['laton'])
        for k in range(11):
            caja(f'diente_c{k}', -0.15 + k * 0.1, -0.11 + k * 0.1, -0.53, -0.49, 0.26, 0.32, M['laton']).parent = self.cre
        caja('tirante_b', 0.85, 0.9, -0.46, 0.0, 0.27, 0.31, M['acero']).parent = self.cre
        self.pin = rueda_dentada('pinon_b', 0.08, 10, 0.08, M['acero'], 'Z')
        self.pin.location = (0, -0.6, 0.29)
        self.disco = vacio('disco_piv', (0, -0.6, 0.38))
        cil('disco_b', 0.55, 0.03, (0, 0, 0), (0, 0, 0), M['blanco']).parent = self.disco
        for k in range(24):
            m = caja(f'raya_b{k}', 0.42, 0.53 if k % 4 == 0 else 0.48, -0.008, 0.008, 0.016, 0.02, M['negro'])
            m.rotation_euler = (0, 0, 2 * math.pi * k / 24)
            m.parent = self.disco
        caja('aguja_b', -0.01, 0.01, -0.62, -0.4, 0.42, 0.44, M['rojo']).parent = self.tapa
        self.peso = caja('peso_b', -0.5, 0.5, -0.5, 0.5, 0, 0.8, mat('pesa_b', (0.15, 0.15, 0.17), 0.6, 0.4))
        for o, d in ((self.tapa, (0, 0, 1.2)), (self.mu, (0, -0.8, 0.4)), (self.cre, (0, -0.8, 0.6)), (self.disco, (0, -0.6, 1.0)), (self.peso, (0, 0, 1.6))):
            self.separa(o, d)

    def carga(self, a, p):
        """(altura del peso sobre la tapa, carga 0..1)"""
        if a in ('pesa', 'funciona'):
            u = min(1.0, p * 2.5)
            caida = 3.0 * (1 - u * u)
            return caida, 0.0 if caida > 0.01 else suave((p - 0.4) * 2.5)
        if a in ('palancas', 'muelle', 'disco', 'de_cerca', 'por_dentro'):
            return 0.0, suave(p * 1.5)
        return 60.0, 0.0

    def animar(self, a, p, t, f):
        h, c = self.carga(a, p)
        self.tapa.location = (0, 0, -BAJA * c)
        clave(self.tapa, 'location', f)
        self.peso.location = (0, 0, 0.62 - BAJA * c + h)
        clave(self.peso, 'location', f)
        for piv, ang in self.pal:
            piv.rotation_euler = inclina(ang, 0.07 * c)
            clave(piv, 'rotation_euler', f)
        self.mu.scale = (1, 1, 1 + 0.6 * c)
        clave(self.mu, 'scale', f)
        self.cre.location = (-0.35 * c, 0, 0)
        clave(self.cre, 'location', f)
        g = 0.35 * c / 0.08
        self.pin.rotation_euler = (0, 0, g)
        self.disco.rotation_euler = (0, 0, g)
        clave(self.pin, 'rotation_euler', f)
        clave(self.disco, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a in ('disco', 'de_cerca'):
            return lerp(V(0.6, -3.0, 1.4), V(0.5, -2.6, 1.2), q), V(0, -0.5, 0.35), 45
        if a == 'palancas':
            return lerp(V(0.4, -1.6, 4.4), V(0.3, -1.4, 4.0), q), V(0, 0, 0.2), 45
        if a == 'muelle':
            return lerp(V(1.4, -2.6, 1.4), V(1.2, -2.2, 1.2), q), V(0.5, 0, 0.2), 45
        return None


def inclina(ang, k):
    """la palanca baja su punta (hacia el centro) un angulo k: giro alrededor del eje horizontal perpendicular a ella"""
    from mathutils import Matrix
    R = Matrix.Rotation(k, 3, V(-math.sin(ang), math.cos(ang), 0))
    return R.to_euler()
