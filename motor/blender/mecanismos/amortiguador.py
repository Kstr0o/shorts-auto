"""Amortiguador con muelle (suspension de coche) en corte: muelle, vastago, piston con valvulas y aceite que pasa por ellas."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, muelle, anillo, Flujo


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El amortiguador entero con su muelle, de tres cuartos.',
        'por_dentro': 'El tubo se abre por delante: dentro hay aceite y un piston.',
        'funciona': 'Baches seguidos: se encoge y se estira, el aceite pasa por los agujeros del piston.',
        'bache': 'Un bache fuerte: se encoge de golpe y vuelve despacio, sin rebotar.',
        'muelle': 'Primer plano del muelle apretandose.',
        'aceite': 'El piston por dentro: el aceite (ambar) se cuela por los agujeritos y frena el movimiento.',
        'sin_aceite': 'Sin aceite el muelle rebota una y otra vez (por que hace falta el amortiguador).',
        'despiece': 'Muelle, vastago, piston y tubo se separan.',
        'de_cerca': 'Primer plano del piston dentro del aceite.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'muelle_s': 'el muelle (aguanta el peso del coche)',
        'vastago': 'el vastago (la barra que entra y sale)',
        'piston_amort': 'el piston con agujeros (valvulas)',
        'aceite': 'el aceite que frena el movimiento',
        'tubo_amort': 'el tubo del amortiguador',
        'copela': 'la copela de arriba (apoyo del muelle)',
    }
    CENTRO = (0, 0, 0.6)
    TAM = 2.0

    def construir(self, opc):
        M = self.M
        self.carcasa(tubo('tubo_amort', 0.42, 0.36, 2.6, (0, 0, -0.5), M['acero_o'], fondo=True, tapa=True))
        ACEITE = mat('aceite_m', (0.85, 0.5, 0.08), 0, 0.1, (0.9, 0.5, 0.06), 0.25, alfa=0.55)
        self.aceite = cil('aceite', 0.35, 2.45, (0, 0, -0.5), m=ACEITE)
        cil('ojo_abajo', 0.2, 0.3, (0, 0, -2.0), (math.pi / 2, 0, 0), M['acero'])
        cil('plato_abajo', 0.75, 0.08, (0, 0, -0.6), m=M['acero'])
        self.arriba = vacio('arriba', (0, 0, 2.6))           # lo que sube y baja: vastago, piston y copela
        v = cil('vastago', 0.1, 2.6, (0, 0, -1.3), m=M['acero'])
        v.parent = self.arriba
        pi = cil('piston_amort', 0.35, 0.22, (0, 0, -2.6), m=M['acero'])
        pi.parent = self.arriba
        restar(pi, [cil(f'agujero{k}', 0.05, 0.4, (0.2 * math.cos(k * 1.57), 0.2 * math.sin(k * 1.57), 0)) for k in range(4)])
        cop = cil('copela', 0.75, 0.08, (0, 0, -0.05), m=M['acero'])
        cop.parent = self.arriba
        cil('soporte', 0.3, 0.3, (0, 0, 0.15), m=M['goma']).parent = self.arriba
        self.muelle = muelle('muelle_s', 0.62, 3.1, 7, 0.06, M['rojo'])
        self.muelle.location = (0, 0, -0.56)
        self.burbujas = [Flujo(f'gota{j}', [(0.2 * math.cos(j * 3.14), 0.2 * math.sin(j * 3.14) - 0.0, 0.3), (0.2 * math.cos(j * 3.14), 0.2 * math.sin(j * 3.14), -0.3)], 3, ACEITE, 0.04)
                         for j in range(2)]
        for o, dd in ((self.arriba, (0, 0, 1.6)), (self.muelle, (0, -1.3, 0.3))):
            self.separa(o, dd)
        self.z, self.vz = 0.0, 0.0

    def animar(self, a, p, t, f):
        # el muelle con o sin aceite: muelle + rozamiento (mucho con aceite, casi nada sin el)
        if a == 'bache':
            fuerza = -6.0 if 0.25 < p < 0.3 else 0.0
        elif a in ('funciona', 'aceite', 'de_cerca', 'muelle'):
            fuerza = -3.0 * max(0, math.sin(t * 4)) ** 8
        elif a == 'sin_aceite':
            fuerza = -6.0 if p < 0.05 else 0.0
        else:
            fuerza = 0.0
        roce = 0.4 if a == 'sin_aceite' else 5.5
        self.vz += (fuerza * 8 - 30 * self.z - roce * self.vz) / FPS
        self.z = max(-0.7, min(0.5, self.z + self.vz / FPS))
        self.arriba.location = (0, 0, 2.6 + self.z)
        clave(self.arriba, 'location', f)
        alto = 2.6 + self.z - 0.05 - (-0.56)
        self.muelle.scale = (1, 1, alto / 3.1)
        clave(self.muelle, 'scale', f)
        ver = abs(self.vz) > 0.2 and a != 'sin_aceite'
        for j, b in enumerate(self.burbujas):
            b.pts = [V(0.2 * math.cos(j * 3.14), 0.2 * math.sin(j * 3.14), self.z + 0.25), V(0.2 * math.cos(j * 3.14), 0.2 * math.sin(j * 3.14), self.z - 0.25)]
            if self.vz < 0:
                b.pts.reverse()
            b.mover(t, f, 1.2, ver)

    def plano(self, a, p, q, t):
        if a in ('aceite', 'de_cerca'):
            return lerp(V(-1.7, -3.4, 0.9), V(-1.4, -3.0, 0.7), q), V(0, 0, 0.0), 45
        if a == 'muelle':
            return lerp(V(-1.4, -2.6, 1.6), V(-1.1, -2.3, 1.4), q), V(0, 0, 0.8), 45
        return None
