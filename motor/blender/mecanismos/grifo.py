"""Grifo de rosca en corte: maneta, husillo con rosca, zapata de goma y asiento; al girar sube la zapata y pasa el agua."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, muelle, Flujo

ZA = 0.0          # altura del asiento


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El grifo entero de tres cuartos, cerrado.',
        'por_dentro': 'El cuerpo se abre por la mitad: husillo, zapata y asiento.',
        'abre': 'La maneta gira, el husillo sube por su rosca y el agua empieza a pasar.',
        'cierra': 'La maneta gira al otro lado y la zapata baja hasta tapar el asiento.',
        'funciona': 'Se abre y se cierra: el chorro crece y se corta.',
        'gotea': 'La zapata gastada no cierra del todo: cae una gota y otra.',
        'zapata': 'Primer plano de la zapata de goma apretando el asiento.',
        'rosca': 'Primer plano de la rosca del husillo.',
        'despiece': 'Maneta, husillo, zapata y cuerpo se separan.',
        'de_cerca': 'Primer plano del agua pasando por el asiento.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'maneta': 'la maneta (lo que giras con la mano)',
        'husillo': 'el husillo con rosca (sube y baja al girar)',
        'zapata': 'la zapata de goma (tapa el paso del agua)',
        'asiento': 'el asiento (el agujero por donde pasa el agua)',
        'cuerpo_grifo': 'el cuerpo del grifo',
        'cano': 'el cano de salida',
        'chorro': 'el chorro de agua',
    }
    CENTRO = (0.4, 0, 0.6)
    ALEJA = 1.2
    TAM = 1.5

    def construir(self, opc):
        M = self.M
        CROMO = mat('cromo', (0.9, 0.9, 0.92), 1, 0.08)
        cu = tubo('cuerpo_grifo', 0.45, 0.35, 1.6, (0, 0, 0.3), CROMO, fondo=True)
        self.carcasa(cu)
        self.carcasa(tubo('entrada', 0.22, 0.16, 1.2, (0, 0, -1.0), CROMO))
        self.carcasa(tubo('asiento', 0.35, 0.12, 0.12, (0, 0, ZA - 0.06), M['laton']))
        ca = tubo('cano', 0.16, 0.11, 1.6, (1.15, 0, 0.75), CROMO, rot=(0, math.pi / 2 - 0.25, 0))
        self.carcasa(ca)
        self.carcasa(tubo('boca', 0.16, 0.11, 0.5, (1.95, 0, 0.35), CROMO))
        self.mov = vacio('husillo_piv', (0, 0, ZA))
        rosca = muelle('rosca', 0.11, 0.7, 9, 0.025, M['laton'])
        rosca.location = (0, 0, 0.5)
        rosca.parent = self.mov
        cil('husillo', 0.1, 1.6, (0, 0, 0.95), m=M['laton']).parent = self.mov
        cil('zapata', 0.2, 0.1, (0, 0, 0.05), m=M['goma']).parent = self.mov
        cil('porta_zapata', 0.15, 0.1, (0, 0, 0.15), m=M['laton']).parent = self.mov
        self.maneta = vacio('maneta_piv', (0, 0, 1.75))
        self.maneta.parent = self.mov
        cil('maneta_cubo', 0.18, 0.2, (0, 0, 0), m=CROMO).parent = self.maneta
        for k in range(4):
            br = caja(f'maneta_brazo{k}' if k else 'maneta', 0, 0.55, -0.05, 0.05, -0.04, 0.04, CROMO)
            br.rotation_euler = (0, 0, k * math.pi / 2)
            br.parent = self.maneta
        self.chorro = cil('chorro', 0.07, 1.4, (0, 0, 0), m=M['agua'])     # en el origen: se escala en su sitio
        self.chorro.location = (1.95, 0, -0.6)
        self.gota = esfera('gota', 0.07, (0, 0, -60), M['agua'], 16)
        self.agua = Flujo('agua_g', [(0, 0, -1.6), (0, 0, ZA + 0.05), (0, 0, ZA + 0.25), (0.5, 0, 0.45), (1.7, 0, 0.95), (1.95, 0, 0.6), (1.95, 0, 0.1)], 12, M['aire'], 0.05)
        for o, d in ((self.mov, (0, -1.4, 0.6)), (cu, (0, 1.2, 0))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        if a == 'abre':
            ab = suave(p * 1.4)
        elif a == 'cierra':
            ab = 1 - suave(p * 1.4)
        elif a == 'funciona':
            ab = math.sin(math.pi * p) ** 2
        elif a in ('de_cerca', 'por_dentro', 'rosca'):
            ab = 0.8
        else:
            ab = 0.0
        sube = 0.22 * ab
        self.mov.location = (0, 0, ZA + 0.02 + sube)
        clave(self.mov, 'location', f)
        self.mov.rotation_euler = (0, 0, ab * 4 * math.pi)
        clave(self.mov, 'rotation_euler', f)
        self.chorro.scale = (max(0.01, ab), max(0.01, ab), 1 if ab > 0.05 else 0.01)
        clave(self.chorro, 'scale', f)
        self.agua.mover(t, f, 0.3 + 0.5 * ab, ab > 0.05)
        if a == 'gotea':
            u = (t * 0.9) % 1.0
            self.gota.location = (1.95, 0, 0.12 - (0 if u < 0.6 else 4.0 * (u - 0.6) ** 2 * 6))
        else:
            self.gota.location = (0, 0, -60)
        clave(self.gota, 'location', f)

    def plano(self, a, p, q, t):
        if a in ('zapata', 'de_cerca'):
            return lerp(V(-0.9, -1.6, 0.6), V(-0.7, -1.3, 0.45), q), V(0, 0, ZA + 0.1), 45
        if a == 'rosca':
            return lerp(V(-0.9, -1.6, 1.4), V(-0.7, -1.3, 1.3), q), V(0, 0, 0.9), 45
        if a == 'gotea':
            return lerp(V(0.9, -2.6, 0.6), V(1.1, -2.2, 0.4), q), V(1.9, 0, -0.2), 45
        return None
