"""Microchip sobre placa verde: patas doradas, pistas por las que corren pulsos de luz, el chip se calienta o se abre."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El chip negro sobre la placa con sus pistas doradas.',
        'de_cerca': 'Primer plano de las patas y las pistas.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja: la placa entera.',
        'arriba': 'Vista desde arriba de la placa.',
        'datos': 'Pulsos de luz azul corren por las pistas hacia el chip.',
        'calor': 'El chip se pone al rojo y brilla (se calienta).',
        'dentro': 'La tapa del chip sube y se ve el nucleo de silicio brillando dentro.',
    }
    CENTRO = (0, 0, 0.2)
    TAM = 1.8
    GIRO = 0.0

    def construir(self, opc):
        random.seed(21)
        PLACA = mat('placa', (0.02, 0.2, 0.08), 0, 0.35)
        ORO = mat('oro', (1, 0.72, 0.3), 1, 0.2)
        self.NEGRO = mat('encapsulado', (0.03, 0.03, 0.035), 0, 0.3, (1, 0.15, 0.02), 0)
        self.SILICIO = mat('silicio', (0.3, 0.35, 0.5), 1, 0.1, (0.3, 0.5, 1), 0)
        self.PULSO = mat('pulso', (0.3, 0.8, 1), 0, 0.2, (0.3, 0.8, 1), 25)
        biselar(caja('placa', -4, 4, -4, 4, -0.08, 0, PLACA), 0.02)
        self.tapa = biselar(caja('chip', -0.8, 0.8, -0.8, 0.8, 0, 0.22, self.NEGRO), 0.02)
        caja('nucleo', -0.45, 0.45, -0.45, 0.45, 0.0, 0.12, self.SILICIO)
        self.pistas = []
        for lado in range(4):
            rot = lado * math.pi / 2
            for k in range(8):
                u = -0.65 + k * 0.186
                pata = caja('pata', 0.8, 1.0, u - 0.03, u + 0.03, 0.0, 0.05, ORO)
                pata.rotation_euler = (0, 0, rot)
                largo = random.uniform(1.6, 3.0)
                pts = [(1.0, u, 0.006), (1.4, u, 0.006), (1.4 + 0.3, u + random.choice((-0.3, 0.3)), 0.006), (largo, u + random.choice((-0.3, 0.3)), 0.006)]
                pista = curva('pista', pts, 0.012, ORO, liso_=False)
                pista.rotation_euler = (0, 0, rot)
                pista.scale = (1, 1, 0.2)
                self.pistas.append((pts, rot, random.uniform(0, 1)))
        self.pulsos = [esfera('pulso', 0.035, (0, 0, -50), self.PULSO, 12) for i in range(len(self.pistas))]

    def animar(self, a, p, t, f):
        q = suave(p)
        self.tapa.location = (0, 0, 0.9 * q) if a == 'dentro' else (0, 0, 0)
        clave(self.tapa, 'location', f)
        brillo(self.NEGRO, (1, 0.15, 0.02), 3 * q if a == 'calor' else 0, f)
        brillo(self.SILICIO, (0.3, 0.5, 1), 6 if a == 'dentro' else 0, f)
        for pul, (pts, rot, fase) in zip(self.pulsos, self.pistas):
            if a in ('datos', 'general', 'arriba'):
                u = 1 - (t * 0.8 + fase) % 1.0
                k = u * (len(pts) - 1)
                i = min(int(k), len(pts) - 2)
                v = lerp(V(*pts[i]), V(*pts[i + 1]), k - i)
                c, s = math.cos(rot), math.sin(rot)
                pul.location = (v.x * c - v.y * s, v.x * s + v.y * c, 0.03)
            else:
                pul.location = (0, 0, -50)
            clave(pul, 'location', f)

    def plano(self, a, p, q, t):
        if a in ('datos', 'calor'):
            return lerp(V(-2.2, -5, 3.6), V(-1.8, -4.4, 3.0), q), V(0, 0, 0), 45
        if a == 'dentro':
            return lerp(V(1.5, -3.4, 2.6), V(1.2, -2.8, 2.0), q), V(0, 0, 0.2), 50
        return None
