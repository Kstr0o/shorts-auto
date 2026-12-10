"""Reloj de pared clasico: esfera blanca con numeros de rayas, agujas que giran (normal, deprisa, hacia atras) y se para."""
import bpy, math
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El reloj de frente con las agujas moviendose.',
        'de_cerca': 'Primer plano del centro y las agujas.',
        'gira': 'La camara da media vuelta: se ve el reloj de canto.',
        'lejos': 'Se aleja.',
        'deprisa': 'Las agujas dan vueltas a toda velocidad (pasan horas o anos).',
        'atras': 'Las agujas giran hacia atras (volver al pasado).',
        'parado': 'Las agujas quietas: el tiempo se ha parado.',
        'medianoche': 'Las agujas llegan a las 12 y el reloj brilla.',
    }
    TAM = 1.5
    GIRO = 0.0

    def construir(self, opc):
        MARCO = mat('marco', (0.75, 0.55, 0.2), 1, 0.25)
        CARA = mat('cara', (0.95, 0.94, 0.9), 0, 0.4)
        NEGRO = mat('negro', (0.03, 0.03, 0.03), 0, 0.4)
        ROJO = mat('rojo', (0.8, 0.05, 0.05), 0, 0.3)
        self.CRIST = mat('cristal', (1, 1, 1), 0, 0.02, (1, 0.9, 0.6), 0, vidrio=1.0, alfa=0.2)
        bpy.ops.mesh.primitive_torus_add(major_radius=1.45, minor_radius=0.12, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0), major_segments=96)
        poner(bpy.context.object, MARCO)
        cil('cara', 1.42, 0.06, (0, 0.04, 0), (math.pi / 2, 0, 0), CARA, 96)
        cil('cristal', 1.42, 0.02, (0, -0.12, 0), (math.pi / 2, 0, 0), self.CRIST, 96)
        for k in range(60):
            a = k * math.pi / 30
            largo, ancho = (0.18, 0.04) if k % 5 == 0 else (0.07, 0.015)
            m = caja('marca', -ancho / 2, ancho / 2, -0.01, 0.01, 1.25 - largo, 1.25, NEGRO)
            m.rotation_euler = (0, a, 0)
        self.agujas = []
        for nombre, largo, ancho, y, mt in (('horas', 0.75, 0.07, -0.02, NEGRO), ('minutos', 1.1, 0.05, -0.04, NEGRO), ('segundos', 1.2, 0.015, -0.06, ROJO)):
            ag = caja(nombre, -ancho / 2, ancho / 2, y - 0.01, y + 0.01, -0.15, largo, mt)
            self.agujas.append(ag)
        cil('eje', 0.07, 0.15, (0, -0.06, 0), (math.pi / 2, 0, 0), MARCO, 32)
        self.seg = 10 * 3600 + 8 * 60 + 15

    def animar(self, a, p, t, f):
        q = suave(p)
        vel = {'deprisa': 3600, 'atras': -1200, 'parado': 0}.get(a, 1)
        if a == 'medianoche':
            obj = 12 * 3600 + 0.0
            self.seg = lerp(self.seg, obj if self.seg < obj else self.seg, 0.08)
        else:
            self.seg += vel / FPS
        s = self.seg
        for ag, ang in zip(self.agujas, (s / 43200 * 2 * math.pi, s / 3600 * 2 * math.pi, s / 60 * 2 * math.pi)):
            ag.rotation_euler = (0, ang, 0)
            clave(ag, 'rotation_euler', f)
        brillo(self.CRIST, (1, 0.9, 0.6), 1.5 * q if a == 'medianoche' else 0, f)

    def plano(self, a, p, q, t):
        if a == 'gira':
            ang = lerp(-1.3, 1.3, q)
            return V(math.sin(ang) * 6, -math.cos(ang) * 6, 0.4), V(0, 0, 0), 50
        return None
