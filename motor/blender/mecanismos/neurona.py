"""Neurona: cuerpo con dendritas, axon con vaina de mielina y botones al final; la senal electrica viaja por el axon
y salta a la neurona siguiente. Alrededor, otras neuronas mas apagadas (la red)."""
import bpy, math, random
from comun import *
from mecanismos._base import Base

AXON = [V(0.6, 0, 0), V(2.0, 0.2, -0.4), V(3.6, -0.1, -0.2), V(5.2, 0.1, 0.3), V(6.4, 0, 0.1)]


class Mecanismo(Base):
    ACCIONES = {
        'general': 'La neurona entera de tres cuartos, con su axon y la siguiente al fondo.',
        'de_cerca': 'Primer plano del cuerpo de la neurona y sus ramas.',
        'gira': 'La camara da media vuelta alrededor.',
        'lejos': 'Se aleja y aparece la red: muchas neuronas conectadas.',
        'senal': 'Un pulso de luz azul recorre el axon de principio a fin (un impulso nervioso).',
        'sinapsis': 'Primer plano del final del axon: chispitas saltan el hueco hasta la otra neurona.',
        'apagada': 'Todo quieto y oscuro, sin senales (neurona dormida o muerta).',
        'red': 'Plano abierto de la red con pulsos saltando entre varias neuronas.',
    }
    CENTRO = (3.0, 0, 0)
    TAM = 2.6
    GIRO = 0.0

    def _neurona(self, nombre, loc, piel, rama, escala=1.0):
        random.seed(hash(nombre) % 1000)
        n = vacio(nombre, loc)
        s = esfera(nombre + '_soma', 0.6, (0, 0, 0), piel, 48)
        s.scale = (1.1, 0.9, 0.85)
        s.parent = n
        for k in range(7):
            d = V(random.uniform(-1, -0.1), random.uniform(-1, 1), random.uniform(-1, 1)).normalized()
            pts = [tuple(d * 0.5), tuple(d * 1.3 + V(0, random.uniform(-.3, .3), .2)), tuple(d * 2.1 + V(0, random.uniform(-.5, .5), random.uniform(-.5, .5)))]
            curva(nombre + f'_dend{k}', pts, 0.09, rama).parent = n
        n.scale = (escala,) * 3
        return n

    def construir(self, opc):
        self.PIEL = ruido('soma', (0.35, 0.1, 0.5), (0.7, 0.3, 0.75), 5, 0, 0.4, (0.6, 0.3, 1), 0.3, bultos=0.2)
        RAMA = mat('rama', (0.45, 0.2, 0.6), 0, 0.4, (0.6, 0.3, 1), 0.5)
        MIEL = mat('mielina', (0.95, 0.9, 0.8), 0, 0.3)
        self.PULSO = mat('pulso', (0.4, 0.8, 1), 0, 0.2, (0.3, 0.8, 1), 30)
        TENUE = mat('tenue', (0.3, 0.2, 0.4), 0, 0.5, (0.5, 0.3, 1), 0.4)
        self._neurona('n1', (0, 0, 0), self.PIEL, RAMA)
        curva('axon', [tuple(p) for p in AXON], 0.12, RAMA)
        for i in range(1, 8):
            u = i / 8.5
            pos = self._ruta(u)
            dirc = (self._ruta(u + 0.01) - pos).normalized()
            c = cil('mielina', 0.2, 0.55, (0, 0, 0), (0, 0, 0), MIEL, 24)
            c.location = pos
            c.rotation_euler = dirc.to_track_quat('Z', 'Y').to_euler()
            liso(c)
        for k in range(4):
            esfera('boton', 0.13, AXON[-1] + V(0.2, 0.3 * math.cos(k * 1.6), 0.3 * math.sin(k * 1.6)), RAMA, 24)
        self._neurona('n2', (7.8, 0.3, 0.2), self.PIEL, RAMA)
        bpy.data.objects['n2'].rotation_euler = (0, 0, math.pi)
        # la red: neuronas tenues alrededor
        random.seed(3)
        for k in range(10):
            ang = k / 10 * 2 * math.pi
            self._neurona(f'red{k}', (3 + 10 * math.cos(ang), 6 + 5 * math.sin(ang), random.uniform(-4, 4)), TENUE, TENUE, 0.9)
        self.pulso = esfera('pulso', 0.2, (0, 0, -50), self.PULSO, 24)
        self.luz_p = luz('luz_pulso', 'POINT', (0, 0, -50), 0, (0.3, 0.8, 1))
        self.chispas = [esfera(f'ch{i}', 0.06, (0, 0, -50), self.PULSO, 12) for i in range(8)]

    def _ruta(self, u):
        u = max(0.0, min(0.999, u)) * (len(AXON) - 1)
        i = int(u)
        return lerp(AXON[i], AXON[i + 1], u - i)

    def animar(self, a, p, t, f):
        vivo = a not in ('apagada',)
        if a in ('senal', 'red', 'general', 'lejos', 'gira'):
            pos = self._ruta((t * 0.6) % 1.2)
        else:
            pos = V(0, 0, -50)
        self.pulso.location = pos
        self.luz_p.location = pos
        self.luz_p.data.energy = 80 if vivo and pos.z > -10 else 0
        clave(self.pulso, 'location', f)
        clave(self.luz_p, 'location', f)
        self.luz_p.data.keyframe_insert('energy', frame=f)
        brillo(self.PIEL, (0.6, 0.3, 1), 0.4 if vivo else 0.0, f)
        for i, c in enumerate(self.chispas):
            if a == 'sinapsis':
                u = (t * 1.2 + i / len(self.chispas)) % 1.0
                c.location = AXON[-1] + V(0.3 + 0.9 * u, 0.25 * math.sin(i * 2.3), 0.25 * math.cos(i * 1.7))
            else:
                c.location = (0, 0, -50)
            clave(c, 'location', f)

    def plano(self, a, p, q, t):
        if a == 'senal':
            pos = self._ruta((t * 0.6) % 1.2)
            return lerp(V(0.5, -5.5, 2), V(4, -5.5, 1.5), q), lerp(V(1.5, 0, 0), V(5, 0, 0), q), 45
        if a == 'sinapsis':
            return lerp(V(6.4, -2.6, 0.9), V(6.8, -2.0, 0.6), q), V(7.0, 0.1, 0.15), 55
        if a == 'red':
            return lerp(V(3, -16, 6), V(3, -20, 8), q), V(3, 3, 0), 40
        if a == 'de_cerca':
            return lerp(V(-1.2, -2.8, 1.0), V(-0.8, -2.2, 0.6), q), V(0, 0, 0), 55
        return None
