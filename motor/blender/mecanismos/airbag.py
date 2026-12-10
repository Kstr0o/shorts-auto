"""Airbag del volante: en un choque el sensor nota el frenazo brusco y manda una senal; el inflador quema una pastilla
que suelta gas de golpe, la bolsa rompe la tapa y se llena en milesimas de segundo, y luego se vacia por unos agujeros."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, anillo, caja_hueca, Flujo

H = (0, 0, 1.6)            # centro del volante
INC = math.radians(25)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El volante con la tapa del airbag cerrada.',
        'por_dentro': 'El volante se abre: bolsa doblada e inflador.',
        'funciona': 'Choque: senal, gas, la bolsa se llena y luego se vacia.',
        'sensor': 'Primer plano del sensor: una bola que se mueve con el frenazo.',
        'inflador': 'El inflador quema la pastilla y suelta gas.',
        'infla': 'La bolsa rompe la tapa y se llena.',
        'desinfla': 'La bolsa se vacia por los agujeros de atras.',
        'despiece': 'Tapa, bolsa, inflador y volante se separan.',
        'de_cerca': 'Primer plano de la tapa abriendose.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'volante_a': 'el volante',
        'tapa_a': 'la tapa (se rompe por una linea)',
        'bolsa_aire': 'la bolsa',
        'inflador': 'el inflador',
        'sensor_a': 'el sensor de choque',
        'bola_sensor': 'la bola del sensor',
        'cable_a': 'el cable de la senal',
    }
    CENTRO = (0.6, 0, 1.4)
    TAM = 2.6

    def construir(self, opc):
        M = self.M
        GR = mat('gris_a', (0.12, 0.12, 0.13), 0, 0.5)
        self.vol = vacio('volante_piv', H)
        self.vol.rotation_euler = (0, -math.pi / 2 + INC, 0)          # el volante mira hacia -x (al conductor)
        anillo('volante_a', 1.1, 0.1, (0, 0, 0), GR).parent = self.vol
        for k in range(3):
            r = caja(f'radio_a{k}', 0, 1.05, -0.07, 0.07, -0.04, 0.04, GR)
            r.rotation_euler = (0, 0, math.pi / 2 + k * 2 * math.pi / 3)
            r.parent = self.vol
        cubo = self.carcasa(tubo('cubo_a', 0.48, 0.43, 0.4, (0, 0, -0.05), GR, fondo=True))
        cubo.parent = self.vol
        self.tapas = []
        for s in (-1, 1):
            tp = vacio(f'tapa_piv{s}', (0, s * 0.45, 0.17))
            tp.parent = self.vol
            t_ = caja('tapa_a' if s < 0 else 'tapa_a2', -0.45, 0.45, -0.45 * (s > 0), 0.45 * (s < 0), 0, 0.05, GR)
            t_.location = (0, 0, 0)
            t_.parent = tp
            self.tapas.append((tp, s))
        self.inf = cil('inflador', 0.25, 0.14, (0, 0, -0.12), m=M['acero'])
        self.inf.parent = self.vol
        self.pliegue = caja('bolsa_doblada', -0.35, 0.35, -0.35, 0.35, -0.04, 0.14, mat('tela', (0.9, 0.9, 0.88), 0, 0.8))
        self.pliegue.parent = self.vol
        self.bolsa = esfera('bolsa_aire', 1.0, (0, 0, 0), mat('tela2', (0.92, 0.92, 0.9), 0, 0.75), 48)
        self.bolsa.parent = self.vol
        self.bolsa.location = (0, 0, 0.2)
        caja('columna', 0.3, 2.2, -0.15, 0.15, 1.05, 1.25, GR)
        # sensor en el frontal: una bola en un tubo con un muelle
        sen = self.carcasa(caja_hueca('sensor_a', 2.4, 3.2, -0.3, 0.3, 0.4, 0.8, 0.04, M['azul']))
        self.bola = esfera('bola_sensor', 0.12, (2.65, 0, 0.6), M['acero'], 24)
        caja('contacto_s', 2.48, 2.52, -0.1, 0.1, 0.48, 0.72, M['laton'])
        curva('cable_a', [(2.45, 0, 0.6), (2.0, 0, 0.9), (1.2, 0, 1.15), (0.2, 0, 1.4)], 0.025, M['rojo'], False)
        CHI = mat('chispa_a', (1, 0.9, 0.3), 0, 0.3, (1, 0.85, 0.2), 0.9)
        self.senal = Flujo('senal_a', [(2.45, 0, 0.6), (2.0, 0, 0.9), (1.2, 0, 1.15), (0.2, 0, 1.4)], 6, CHI, 0.04)
        self.gas = Flujo('gas_a', [(0.25, 0, 1.6), (-0.3, 0, 1.7), (-0.8, 0.0, 2.0)], 8, M['gas'], 0.07)
        for o, d in ((self.tapas[0][0], (0, 0, 0.8)), (self.tapas[1][0], (0, 0, 0.8)), (self.pliegue, (0, 0, 1.4)), (self.inf, (0, 0, 2.0)), (cubo, (0, 0, -0.6)), (sen, (0, 1.2, 0))):
            self.separa(o, d)

    def fases(self, a, p):
        """(choque 0..1 para la bola, senal, gas, bolsa 0..1)"""
        if a == 'funciona':
            return suave(p * 6), 0.12 < p < 0.3, 0.2 < p < 0.45, (suave((p - 0.25) * 5) if p < 0.6 else 1 - 0.6 * suave((p - 0.6) * 2.5))
        if a == 'sensor':
            return suave((p - 0.3) * 4), p > 0.55, False, 0.0
        if a == 'inflador':
            return 1.0, False, True, 0.15 * suave(p)
        if a in ('infla', 'de_cerca'):
            return 1.0, False, p < 0.7, suave(p * 1.4)
        if a == 'desinfla':
            return 1.0, False, False, 1 - 0.7 * suave(p)
        if a == 'por_dentro':
            return 0.0, False, False, 0.0
        return 0.0, False, False, 0.0

    def animar(self, a, p, t, f):
        ch, sen, gas, b = self.fases(a, p)
        self.bola.location = (2.65 - 0.12 * ch, 0, 0.6)
        clave(self.bola, 'location', f)
        k = max(0.02, b)
        self.bolsa.scale = (k * 1.0, k * 1.0, k * 0.75)
        self.bolsa.location = (0, 0, 0.2 + 0.7 * k)
        clave(self.bolsa, 'scale', f)
        clave(self.bolsa, 'location', f)
        self.pliegue.scale = (1, 1, 1) if b < 0.05 else (0.01, 0.01, 0.01)
        clave(self.pliegue, 'scale', f)
        for tp, s in self.tapas:
            tp.rotation_euler = (s * -1.6 * min(1.0, b * 4), 0, 0)
            clave(tp, 'rotation_euler', f)
        self.senal.mover(t, f, 1.5, sen)
        self.gas.mover(t, f, 1.2, gas)

    def plano(self, a, p, q, t):
        if a == 'sensor':
            return lerp(V(3.6, -2.0, 1.4), V(3.3, -1.7, 1.2), q), V(2.8, 0, 0.6), 45
        if a in ('inflador', 'de_cerca'):
            return lerp(V(-1.8, -2.8, 2.4), V(-1.5, -2.4, 2.2), q), V(-0.1, 0, 1.6), 45
        if a in ('funciona', 'infla', 'desinfla'):
            return lerp(V(-2.6, -5.0, 2.8), V(-2.2, -4.4, 2.5), q), V(-0.2, 0, 1.6), 45
        return None
