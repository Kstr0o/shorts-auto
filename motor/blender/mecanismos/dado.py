"""Dados rojos de casino sobre tapete verde: se lanzan, ruedan y caen; uno se queda de canto. Para probabilidad y azar."""
import bpy, math, random
from comun import *
from mecanismos._base import Base

PUNTOS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (-1, 1), (1, -1), (1, 1)],
          5: [(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}


class Mecanismo(Base):
    ACCIONES = {
        'general': 'Dos dados quietos sobre el tapete.',
        'de_cerca': 'Primer plano de un dado con sus puntos.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja: la mesa de juego.',
        'lanza': 'Los dados salen volando, ruedan y se paran.',
        'canto': 'Un dado se queda de canto, en equilibrio imposible.',
        'muchos': 'Llueven decenas de dados sobre la mesa.',
        'lento': 'Un dado gira en el aire a camara lenta.',
    }
    CENTRO = (0, 0, 0.4)
    TAM = 1.5
    GIRO = 0.0

    def _dado(self, nombre):
        d = biselar(caja(nombre, -0.4, 0.4, -0.4, 0.4, -0.4, 0.4, self.ROJO), 0.08, 4)
        # caras: 1 arriba, 6 abajo, 2 delante, 5 detras, 3 derecha, 4 izquierda
        caras = {1: (V(0, 0, 1), V(1, 0, 0), V(0, 1, 0)), 6: (V(0, 0, -1), V(1, 0, 0), V(0, 1, 0)),
                 2: (V(0, -1, 0), V(1, 0, 0), V(0, 0, 1)), 5: (V(0, 1, 0), V(1, 0, 0), V(0, 0, 1)),
                 3: (V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)), 4: (V(-1, 0, 0), V(0, 1, 0), V(0, 0, 1))}
        for n, (nor, u, v) in caras.items():
            for a, b in PUNTOS[n]:
                pt = esfera('punto', 0.065, nor * 0.4 + u * a * 0.2 + v * b * 0.2, self.BLANCO, 12)
                pt.scale = tuple(1 - 0.6 * abs(c) for c in nor)
                pt.parent = d
        return d

    def construir(self, opc):
        random.seed(31)
        self.ROJO = mat('dado', (0.75, 0.03, 0.03), 0, 0.15, vidrio=0.3)
        self.BLANCO = mat('punto', (0.95, 0.95, 0.95), 0, 0.3)
        caja('tapete', -10, 10, -10, 10, -0.1, 0, ruido('tapete', (0.02, 0.25, 0.1), (0.03, 0.32, 0.13), 40, 0, 0.9))
        self.d1, self.d2 = self._dado('dado1'), self._dado('dado2')
        self.muchos = []
        for i in range(24):
            c = copia(self.d1)
            self.muchos.append((c, V(random.uniform(-2.5, 2.5), random.uniform(-1, 3), 0.4), random.uniform(0, 0.5),
                                V(random.uniform(0, 6), random.uniform(0, 6), random.uniform(0, 6))))

    def animar(self, a, p, t, f):
        q = suave(p)
        for d, x0, rot_fin in ((self.d1, -0.6, (0, 0, 0.3)), (self.d2, 0.6, (math.pi / 2, 0, -0.4))):
            if a == 'lanza':
                u = min(1, p / 0.7)
                bote = abs(math.sin(u * math.pi * 3)) * (1 - u) * 1.6
                d.location = (lerp(x0 - 3, x0, u), lerp(-2, 0, u), 0.4 + bote)
                d.rotation_euler = tuple(lerp(r + 9, r, suave(u)) for r in rot_fin)
            elif a == 'lento':
                d.location = (x0, 0, 1.4) if d is self.d1 else (x0, 0, -20)
                d.rotation_euler = (t * 0.7, t * 0.5, t * 0.3)
            elif a == 'canto' and d is self.d1:
                d.location = (x0, 0, 0.4 * math.sqrt(2) - 0.03)
                d.rotation_euler = (0, math.pi / 4 + 0.02 * math.sin(t * 3), 0.3)
            else:
                d.location = (x0, 0, 0.4)
                d.rotation_euler = rot_fin
            clave(d, 'location', f)
            clave(d, 'rotation_euler', f)
        for c, fin, ret, rot in self.muchos:
            if a == 'muchos':
                u = suave((p - ret) / 0.4)
                c.location = fin + V(0, 0, 6 * (1 - u))
                c.rotation_euler = tuple(r * (1 - u) for r in rot)
            else:
                c.location = (0, 0, -30)
            clave(c, 'location', f)
            clave(c, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a == 'canto':
            return lerp(V(-1.8, -3.2, 1.2), V(-1.4, -2.6, 0.9), q), V(-0.6, 0, 0.5), 50
        if a == 'lento':
            return lerp(V(-1.4, -3.4, 1.8), V(-1.0, -2.8, 1.6), q), V(-0.6, 0, 1.4), 50
        if a == 'muchos':
            return lerp(V(-3, -9, 5), V(-2, -8, 4), q), V(0, 1, 0.3), 40
        return None
