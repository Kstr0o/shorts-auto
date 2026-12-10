"""Dron de cuatro helices: dos giran en un sentido y dos en el otro para que no gire sobre si mismo; para subir, todas
giran mas; para avanzar, las de atras giran mas y el dron se inclina; para girar, un par gira mas que el otro."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, helice, tubo, Flujo

BRAZO = 1.5
MOTORES = [(BRAZO * math.cos(a), BRAZO * math.sin(a)) for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4)]
SENTIDO = (1, -1, 1, -1)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El dron quieto en el suelo.',
        'por_dentro': 'El cuerpo se abre: bateria, placa de control y variadores.',
        'funciona': 'Arrancan las helices y el dron despega.',
        'sube': 'Las cuatro helices giran mas rapido y el dron sube.',
        'avanza': 'Las de atras giran mas, el dron se inclina y avanza.',
        'rota': 'Un par de helices gira mas que el otro y el dron gira sobre si mismo.',
        'helices': 'Primer plano: dos giran a un lado y dos al otro.',
        'despiece': 'Tapa, bateria, placa, brazos y helices se separan.',
        'de_cerca': 'Primer plano de un motor con su helice.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'cuerpo_d': 'el cuerpo',
        'bateria_d': 'la bateria',
        'placa_d': 'la placa de control (el cerebro)',
        'variador0': 'el variador (controla un motor)',
        'motor_d0': 'el motor',
        'helice_d0': 'la helice',
        'camara_d': 'la camara',
    }
    CENTRO = (0, 0, 1.2)
    TAM = 2.6

    def construir(self, opc):
        M = self.M
        GRIS = mat('gris_d', (0.25, 0.27, 0.3), 0.2, 0.4)
        self.dr = vacio('dron_piv', (0, 0, 0.35))
        cu = self.carcasa(caja_hueca('cuerpo_d', -0.55, 0.55, -0.4, 0.4, -0.15, 0.25, 0.04, GRIS))
        cu.parent = self.dr
        bat = caja('bateria_d', -0.4, 0.4, 0.0, 0.3, -0.1, 0.1, M['amarillo'])
        pla = caja('placa_d', -0.3, 0.3, -0.2, 0.2, 0.12, 0.15, M['verde'])
        for o in (bat, pla):
            o.parent = self.dr
        cam = cil('camara_d', 0.12, 0.15, (0, 0, 0), (0, math.pi / 2, 0), M['negro'])
        cam.location = (0.6, 0, -0.05)
        cam.parent = self.dr
        self.helices, self.partes = [], [(cu, (0, 0, 0.8)), (bat, (0, 0.8, 0.3)), (pla, (0, 0, 1.3))]
        for k, (x, y) in enumerate(MOTORES):
            br = caja(f'brazo_d{k}', 0, BRAZO, -0.05, 0.05, -0.04, 0.04, GRIS)
            br.rotation_euler = (0, 0, math.atan2(y, x))
            br.parent = self.dr
            caja(f'variador{k}', 0.25 * x - 0.06, 0.25 * x + 0.06, 0.25 * y - 0.06, 0.25 * y + 0.06, 0.06, 0.1, M['azul']).parent = self.dr
            mo = cil(f'motor_d{k}', 0.1, 0.16, (0, 0, 0), m=M['acero_o'])
            mo.location = (x, y, 0.1)
            mo.parent = self.dr
            h = helice(f'helice_d{k}', 2, 0.05, 0.55, 0.1, 0.012, 0.25 * SENTIDO[k], M['negro'] if k < 2 else M['rojo'], 'Z')
            h.location = (x, y, 0.22)
            h.parent = self.dr
            self.helices.append(h)
            pata = caja(f'pata_d{k}', -0.02, 0.02, -0.02, 0.02, -0.35, 0, GRIS)
            pata.location = (x * 0.4, y * 0.4, -0.15)
            pata.parent = self.dr
            self.partes += [(h, (x * 0.3, y * 0.3, 0.9)), (mo, (x * 0.3, y * 0.3, 0.5))]
        for o, d in self.partes:
            self.separa(o, d)
        caja('suelo_d', -6, 6, -6, 6, -0.02, 0.0, mat('suelo_dm', (0.3, 0.35, 0.3), 0, 0.9))
        self.aire = [Flujo(f'aire_d{k}_', [(x, y, 0.1), (x, y, -1.5)], 4, M['aire'], 0.04) for k, (x, y) in enumerate(MOTORES)]
        for fl in self.aire:                      # el aire va con el dron (camino en coordenadas del dron)
            for b in fl.bolas:
                b.parent = self.dr

    def animar(self, a, p, t, f):
        vel = [0.0] * 4
        z, incl, yaw = 0.35, 0.0, 0.0
        if a in ('funciona', 'sube', 'avanza', 'rota', 'helices', 'de_cerca', 'por_dentro'):
            vel = [1.0] * 4
        if a == 'funciona':
            z = 0.35 + 1.4 * suave((p - 0.3) / 0.7)
        elif a == 'sube':
            vel = [1.4] * 4
            z = 1.0 + 1.0 * suave(p)
        elif a == 'avanza':
            vel = [1.0, 1.3, 1.3, 1.0]           # atras = x negativa
            z, incl = 1.4, 0.25 * suave(p * 2)
        elif a == 'rota':
            vel = [1.3, 0.8, 1.3, 0.8]
            z, yaw = 1.4, 1.6 * suave(p)
        elif a in ('helices', 'de_cerca', 'por_dentro'):
            z = 1.2
        x = 1.5 * suave(p) ** 2 if a == 'avanza' else 0.0
        self.dr.location = (x, 0, z)
        self.dr.rotation_euler = (0, incl, yaw)
        clave(self.dr, 'location', f)
        clave(self.dr, 'rotation_euler', f)
        for k, h in enumerate(self.helices):
            h.rotation_euler = (0, 0, SENTIDO[k] * vel[k] * t * 30)
            clave(h, 'rotation_euler', f)
        for k, fl in enumerate(self.aire):
            fl.mover(t, f, 0.6 * vel[k], vel[k] > 0 and a not in ('helices', 'de_cerca'))

    def plano(self, a, p, q, t):
        if a == 'helices':
            return lerp(V(0.8, -3.2, 4.4), V(0.6, -2.8, 4.0), q), V(0, 0, 1.2), 45
        if a == 'de_cerca':
            return lerp(V(2.4, -2.6, 1.9), V(2.1, -2.2, 1.8), q), V(MOTORES[3][0], MOTORES[3][1], 1.4), 45
        return None
