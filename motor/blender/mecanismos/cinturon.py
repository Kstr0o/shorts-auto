"""Enrollador del cinturon de seguridad: un muelle en espiral recoge la cinta; si tiras despacio el carrete gira libre,
pero en un frenazo un pendulo se inclina, levanta el trinquete y este engancha la rueda dentada: la cinta se bloquea."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, rueda_dentada, curva

C = (0, 0, 1.0)            # eje del carrete


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El enrollador cerrado con la cinta saliendo hacia arriba.',
        'por_dentro': 'La caja se abre: carrete, muelle, rueda dentada y pendulo.',
        'funciona': 'Se tira despacio y sale; un frenazo y se bloquea.',
        'tira': 'Al tirar despacio, el carrete gira y la cinta sale.',
        'frenazo': 'El pendulo se balancea, el trinquete sube y engancha la rueda.',
        'recoge': 'Al soltar, el muelle en espiral recoge la cinta.',
        'trinquete': 'Primer plano del trinquete enganchando un diente.',
        'despiece': 'Caja, carrete, muelle, rueda y pendulo se separan.',
        'de_cerca': 'Primer plano del muelle en espiral.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'carrete': 'el carrete con la cinta enrollada',
        'cinta': 'la cinta',
        'muelle_espiral': 'el muelle en espiral (recoge la cinta)',
        'rueda_bloqueo': 'la rueda dentada de bloqueo',
        'trinquete_c': 'el trinquete (engancha la rueda)',
        'pendulo_c': 'el pendulo (nota el frenazo)',
        'caja_c': 'la caja',
    }
    CENTRO = (0.2, 0, 1.0)
    TAM = 2.0

    def construir(self, opc):
        M = self.M
        NEG = mat('negro_c', (0.08, 0.08, 0.09), 0, 0.5)
        CIN = mat('cinta_m', (0.12, 0.14, 0.2), 0, 0.7)
        caja_ = self.carcasa(caja_hueca('caja_c', -1.0, 1.5, -0.7, 0.7, 0, 2.0, 0.06, NEG))
        self.car = vacio('carrete_piv', C)
        car = cil('carrete', 0.25, 0.9, (0, 0, 0), (math.pi / 2, 0, 0), M['acero'])
        car.parent = self.car
        self.rollo = cil('rollo', 0.55, 0.8, (0, 0, 0), (math.pi / 2, 0, 0), CIN)
        self.rollo.location = C
        for k in range(4):
            caja(f'marca_c{k}', 0.2, 0.26, -0.47, -0.45, -0.03, 0.03, M['blanco']).parent = self.car
        self.cinta = caja('cinta', -0.02, 0.02, -0.38, 0.38, 0, 1.0, CIN)
        self.rb = rueda_dentada('rueda_bloqueo', 0.45, 18, 0.06, M['acero'], 'Y', 0.1)
        self.rb.location = (0, -0.5, 0)
        self.rb.parent = self.car
        esp = curva('muelle_espiral', [((0.05 + 0.4 * i / 120) * math.cos(i * 0.32), 0.5, (0.05 + 0.4 * i / 120) * math.sin(i * 0.32)) for i in range(121)], 0.012, M['acero'], False)
        esp.location = C
        self.esp = esp
        self.tri = vacio('trinquete_piv', (0.75, -0.5, 0.5))
        caja('trinquete_c', -0.45, 0.0, -0.04, 0.04, -0.04, 0.06, M['laton']).parent = self.tri
        self.pen = vacio('pendulo_piv', (0.9, -0.5, 0.25))
        caja('varilla_c', -0.02, 0.02, -0.02, 0.02, -0.18, 0, M['acero']).parent = self.pen
        esfera('pendulo_c', 0.08, (0, 0, -0.22), M['acero_o'], 24).parent = self.pen
        for o, d in ((caja_, (0, 1.6, 0)), (self.rb, (0, -0.7, 0)), (esp, (0, 1.0, 0)), (self.tri, (0.4, -0.8, -0.3)), (self.pen, (0.6, -1.0, -0.5))):
            self.separa(o, d)

    def estado(self, a, p):
        """(giro del carrete, inclinacion del pendulo, trinquete arriba 0..1)"""
        if a == 'tira':
            return 3.0 * p, 0.0, 0.0
        if a == 'recoge':
            return 3.0 * (1 - p), 0.0, 0.0
        if a in ('frenazo', 'trinquete'):
            k = suave((p - 0.2) * 3)
            return 1.6 + 0.35 * k, 0.5 * k, k
        if a == 'funciona':
            if p < 0.55:
                return 3.0 * p / 0.55 * 0.6, 0.0, 0.0
            k = suave((p - 0.6) * 5)
            return 1.8 + 0.3 * k, 0.5 * k, k
        if a in ('de_cerca', 'por_dentro'):
            return 0.5 * math.sin(p * 4), 0.0, 0.0
        return 0.0, 0.0, 0.0

    def animar(self, a, p, t, f):
        g, inc, up = self.estado(a, p)
        self.car.rotation_euler = (0, -g, 0)
        clave(self.car, 'rotation_euler', f)
        sale = g * 0.4
        r = 0.55 - 0.08 * min(1.0, sale / 1.2)
        self.rollo.scale = (r / 0.55, 1, r / 0.55)
        clave(self.rollo, 'scale', f)
        self.cinta.location = (r - 0.02, 0, C[2])
        self.cinta.scale = (1, 1, 1.0 + sale)
        clave(self.cinta, 'location', f)
        clave(self.cinta, 'scale', f)
        self.esp.rotation_euler = (0, -g * 0.3, 0)
        clave(self.esp, 'rotation_euler', f)
        self.pen.rotation_euler = (0, -inc, 0)
        clave(self.pen, 'rotation_euler', f)
        self.tri.rotation_euler = (0, 0.6 * up, 0)
        clave(self.tri, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a in ('trinquete', 'frenazo'):
            return lerp(V(1.8, -3.0, 1.0), V(1.6, -2.6, 0.9), q), V(0.5, -0.5, 0.6), 45
        if a == 'de_cerca':
            return lerp(V(-0.6, -2.2, 1.6), V(-0.4, -1.8, 1.4), q), V(0, 0.3, 1.0), 45
        return None
