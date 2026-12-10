"""Motor electrico de corriente continua en corte: imanes, bobinas que giran, colector, escobillas y la corriente que circula."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, Flujo, girar_alrededor

GX = math.pi / 2


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El motor cerrado con su eje y los dos cables, girando.',
        'por_dentro': 'La carcasa se abre por delante: imanes, bobinas y colector.',
        'funciona': 'La corriente (amarilla) entra por las escobillas, las bobinas se vuelven imanes y el rotor gira.',
        'iman': 'Los dos imanes fijos: norte rojo y sur azul.',
        'bobina': 'Primer plano de las bobinas de cobre, que se encienden cuando pasa la corriente.',
        'escobillas': 'Primer plano del colector y las escobillas de carbon rozando.',
        'al_reves': 'Se dan la vuelta los cables y el motor gira hacia el otro lado.',
        'rapido': 'Mas voltaje: el motor gira mucho mas deprisa.',
        'despiece': 'Carcasa, imanes, rotor y escobillas se separan.',
        'de_cerca': 'Primer plano del rotor girando entre los imanes.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'iman_n': 'el iman norte (fijo)',
        'iman_s': 'el iman sur (fijo)',
        'bobinas': 'las bobinas de cobre del rotor',
        'nucleo_rotor': 'el nucleo de hierro del rotor',
        'colector': 'el colector (anillo partido que cambia el sentido de la corriente)',
        'escobilla': 'una escobilla de carbon',
        'eje_motor_e': 'el eje que sale del motor',
        'carcasa_motor': 'la carcasa',
    }
    CENTRO = (0.3, 0, 0)
    TAM = 1.6

    def construir(self, opc):
        M = self.M
        self.carcasa(tubo('carcasa_motor', 1.15, 1.05, 2.0, (0, 0, 0), M['acero_o'], rot=(0, GX, 0), fondo=True, tapa=True))
        for nombre, s, m in (('iman_n', 1, M['rojo']), ('iman_s', -1, M['azul'])):
            im = tubo(nombre, 1.04, 0.78, 1.5, (0, 0, 0), m, rot=(0, GX, 0))
            restar(im, [caja('h', -2, 2, -2, 2, min(-s * 2, s * 0.35), max(-s * 2, s * 0.35))])
            self.separa(im, (0, 0, s * 1.4))
        self.rotor = vacio('rotor_e', (0, 0, 0))
        cil('eje_motor_e', 0.08, 3.6, (0.3, 0, 0), (0, GX, 0), M['acero']).parent = self.rotor
        nu = cil('nucleo_rotor', 0.25, 1.3, (0, 0, 0), (0, GX, 0), M['acero_o'])
        nu.parent = self.rotor
        self.BOB = mat('bobina_m', (0.85, 0.42, 0.25), 1, 0.3, (1, 0.6, 0.1), 0)
        for k in range(3):
            a = 2 * math.pi * k / 3
            for o in (caja(f'polo{k}', -0.6, 0.6, -0.12, 0.12, 0, 0.7, M['acero_o']),
                      caja('bobinas' if k == 0 else f'bobina{k}', -0.5, 0.5, -0.2, 0.2, 0.15, 0.55, self.BOB),
                      caja(f'zapata{k}', -0.62, 0.62, -0.34, 0.34, 0.68, 0.74, M['acero_o'])):
                girar_alrededor(o, 'X', a).parent = self.rotor
        tubo('colector', 0.2, 0.08, 0.3, (-1.3, 0, 0), M['cobre'], rot=(0, GX, 0)).parent = self.rotor
        for k in range(3):                       # separadores aislantes entre las tres laminas del colector
            sep = caja(f'aislante{k}', -1.46, -1.14, -0.02, 0.02, 0.06, 0.21, M['negro'])
            girar_alrededor(sep, 'X', 2 * math.pi * k / 3).parent = self.rotor
        for s in (1, -1):
            e = caja('escobilla' if s > 0 else 'escobilla2', -1.4, -1.2, -0.08, 0.08, min(s * 0.2, s * 0.6), max(s * 0.2, s * 0.6), mat('carbon', (0.05, 0.05, 0.05), 0, 0.7))
            self.separa(e, (-1.0, 0, s * 0.9))
        self.CORR = mat('corriente_m', (1, 0.8, 0.1), 0, 0.3, (1, 0.75, 0.1), 0.9)
        self.cables = []
        for s, m in ((1, M['rojo']), (-1, M['negro'])):
            curva(f'cable{s}', [(-1.3, 0, s * 0.6), (-1.6, 0, s * 1.0), (-2.6, 0, s * 1.2)], 0.05, m)
            self.cables.append(Flujo(f'electron{s}', [(-2.6, 0, s * 1.2), (-1.6, 0, s * 1.0), (-1.3, 0, s * 0.6), (-1.3, 0, s * 0.2)][::s], 5, self.CORR, 0.05))
        self.separa(self.rotor, (0.0, -1.8, 0))
        self.ang = 0.0

    def animar(self, a, p, t, f):
        w = {'rapido': 14, 'al_reves': -5, 'general': 3, 'lejos': 3, 'despiece': 0.5}.get(a, 5)
        self.ang += w / FPS
        self.rotor.rotation_euler = (self.ang, 0, 0)
        clave(self.rotor, 'rotation_euler', f)
        ver = a not in ('general', 'lejos', 'despiece', 'iman')
        for c in self.cables:
            c.mover(t, f, 0.5 * (1 if w > 0 else -1), ver)
        brillo(self.BOB, (1, 0.6, 0.1), (0.35 + 0.25 * math.sin(t * 12)) if a in ('bobina', 'funciona') else 0.0, f)

    def plano(self, a, p, q, t):
        if a == 'escobillas':
            return lerp(V(-2.6, -1.8, 1.0), V(-2.3, -1.5, 0.8), q), V(-1.3, 0, 0.1), 45
        if a in ('bobina', 'de_cerca'):
            return lerp(V(1.0, -4.2, 2.0), V(0.8, -3.6, 1.7), q), V(0, 0, 0.1), 40
        if a == 'iman':
            return lerp(V(2.5, -5.2, 2.6), V(2.1, -4.6, 2.2), q), V(0, 0, 0), 40
        return None
