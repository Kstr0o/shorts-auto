"""Monedas de oro: pilas sobre una mesa oscura que crecen (interes compuesto), monedas que llueven, una que gira de canto
y pilas que se encogen (inflacion, gastar). Opcion: "pilas" (cuantas pilas, 5)."""
import bpy, math, random
from comun import *
from mecanismos._base import Base

GROSOR = 0.08


class Mecanismo(Base):
    ACCIONES = {
        'general': 'Pilas de monedas de oro brillando sobre la mesa.',
        'de_cerca': 'Primer plano del canto de las monedas.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja.',
        'crece': 'Las pilas crecen de izquierda a derecha, cada una mas que la anterior (ahorro, interes compuesto).',
        'encoge': 'Las pilas se hacen pequenas (gastar, inflacion, perder dinero).',
        'llueven': 'Caen monedas del cielo y rebotan sobre la mesa.',
        'una': 'Una sola moneda girando de canto sobre la mesa.',
        'cero': 'La mesa vacia: no queda ninguna moneda.',
    }
    CENTRO = (0, 0, 0.8)
    TAM = 1.7
    GIRO = 0.0

    def construir(self, opc):
        random.seed(41)
        self.ORO = mat('oro', (1.0, 0.72, 0.22), 1, 0.18)
        MESA = ruido('mesa', (0.04, 0.03, 0.025), (0.09, 0.06, 0.04), 3, 0, 0.45)
        caja('mesa', -8, 8, -8, 8, -0.1, 0, MESA)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.32, depth=GROSOR, vertices=48)
        base = bpy.context.object
        biselar(poner(base, self.ORO), 0.012, 2)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.27, minor_radius=0.012, location=(0, 0, GROSOR / 2))
        poner(bpy.context.object, self.ORO).parent = base
        self.base = base
        n = opc.get('pilas', 5)
        self.pilas = []
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.75
            pila = []
            for k in range(30):
                c = copia(base, (x + random.uniform(-0.02, 0.02), random.uniform(-0.02, 0.02), GROSOR / 2 + k * GROSOR))
                c.rotation_euler = (0, 0, random.uniform(0, 6.3))
                pila.append(c)
            self.pilas.append(pila)
        self.lluvia = []
        for i in range(30):
            c = copia(base, (0, 0, -40))
            self.lluvia.append((c, V(random.uniform(-2, 2), random.uniform(-1, 1.5), 0), random.uniform(0, 1), V(random.uniform(0, 9), random.uniform(0, 9), 0)))
        self.una = copia(base, (0, 0, -40))
        base.location = (0, 0, -40)

    def animar(self, a, p, t, f):
        q = suave(p)
        n = len(self.pilas)
        for i, pila in enumerate(self.pilas):
            alto = {'crece': lerp(2, 4 + int(26 * (1.5 ** i) / (1.5 ** (n - 1))), q),
                    'encoge': lerp(4 + 5 * i, 1, q), 'cero': 0, 'una': 0}.get(a, 6 + 4 * i)
            for k, c in enumerate(pila):
                vis = k < alto
                c.scale = (1, 1, 1) if vis else (0.001, 0.001, 0.001)
                clave(c, 'scale', f)
        for c, fin, fase, rot in self.lluvia:
            if a == 'llueven':
                u = (t * 0.7 + fase) % 1.0
                c.location = fin + V(0, 0, max(GROSOR / 2, 5 * (1 - u * 1.25)))
                c.rotation_euler = tuple(r * (1 - min(1, u * 1.25)) for r in rot)
            else:
                c.location = (0, 0, -40)
            clave(c, 'location', f)
            clave(c, 'rotation_euler', f)
        if a == 'una':
            self.una.location = (0, -0.5, 0.32)
            self.una.rotation_euler = (math.pi / 2 - 0.15 * q, 0, t * 9)
        else:
            self.una.location = (0, 0, -40)
        clave(self.una, 'location', f)
        clave(self.una, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a == 'una':
            return lerp(V(0.8, -2.6, 0.8), V(0.5, -2.1, 0.6), q), V(0, -0.5, 0.3), 55
        if a == 'crece':
            return lerp(V(-1.5, -7.5, 1.6), V(-1, -7, 2.2), q), V(0, 0, 1.0), 40
        return None
