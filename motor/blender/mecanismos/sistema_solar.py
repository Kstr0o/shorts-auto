"""Sistema solar a escala de juguete: el Sol brillante y los ocho planetas en sus orbitas (Saturno con anillos)."""
import bpy, math
from comun import *
from mecanismos._base import Base

# nombre, radio de orbita, tamano, color, vueltas por segundo
PLANETAS = [('mercurio', 3.0, 0.12, (0.55, 0.5, 0.45), 0.9), ('venus', 3.9, 0.22, (0.9, 0.7, 0.4), 0.7),
            ('tierra', 4.9, 0.24, (0.15, 0.35, 0.8), 0.55), ('marte', 5.8, 0.16, (0.8, 0.3, 0.12), 0.45),
            ('jupiter', 7.6, 0.6, (0.8, 0.65, 0.5), 0.25), ('saturno', 9.4, 0.5, (0.9, 0.8, 0.55), 0.18),
            ('urano', 11.0, 0.34, (0.55, 0.85, 0.9), 0.12), ('neptuno', 12.4, 0.33, (0.2, 0.35, 0.9), 0.09)]


class Mecanismo(Base):
    ACCIONES = {
        'general': 'Todo el sistema solar de tres cuartos, con los planetas girando.',
        'de_cerca': 'Primer plano del Sol ardiendo.',
        'gira': 'La camara da media vuelta alrededor.',
        'lejos': 'Se aleja: el sistema solar es un disco pequeno.',
        'arriba': 'Vista desde arriba con todas las orbitas.',
        'tierra': 'La camara sigue a la Tierra en su orbita.',
        'saturno': 'Primer plano de Saturno y sus anillos.',
        'jupiter': 'Primer plano de Jupiter, el gigante.',
        'alineados': 'Los planetas se ponen en fila desde el Sol.',
        'rapido': 'Pasan los anos: los planetas dan vueltas muy deprisa.',
    }
    CENTRO = (0, 0, 0)
    TAM = 6.0
    GIRO = 0.0
    FONDO = False

    def construir(self, opc):
        estrellas()
        self.SOL = ruido('sol', (0.95, 0.22, 0.02), (1, 0.62, 0.12), 5, 0, 0.5, (1, 0.45, 0.08), 0.95, emis_ruido=True)
        esfera('sol', 1.6, (0, 0, 0), self.SOL, 64).visible_shadow = False   # si no, tapa la luz que lleva dentro
        l = luz('luz_sol', 'POINT', (0, 0, 0), 2000, (1, 0.92, 0.8))
        l.data.shadow_soft_size = 1.6
        ORB = mat('orbita', (0.5, 0.6, 0.8), 0, 0.5, (0.4, 0.5, 0.8), 0.5)
        self.pl = {}
        for nombre, r, tam, col, vel in PLANETAS:
            bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.008, major_segments=160, minor_segments=6)
            poner(bpy.context.object, ORB)
            o = esfera(nombre, tam, (r, 0, 0), ruido(nombre, col, tuple(min(1, c * 1.3) for c in col), 3 if nombre != 'jupiter' else 1.5, 0, 0.6), 48)
            if nombre == 'saturno':
                bpy.ops.mesh.primitive_circle_add(vertices=96, radius=tam * 2.2, fill_type='NGON', location=(0, 0, 0))
                an = bpy.context.object
                c2 = cil('hueco', tam * 1.3, 1, (0, 0, 0))
                an.modifiers.new('s', 'SOLIDIFY').thickness = 0.01
                restar(an, [c2])
                poner(an, mat('anillos', (0.85, 0.75, 0.55), 0, 0.5, alfa=0.8))
                an.rotation_euler = (0.45, 0.2, 0)
                an.parent = o
            self.pl[nombre] = (o, r, vel)
        self.t = 0.0

    def _pos(self, nombre):
        o, r, vel = self.pl[nombre]
        return V(*o.location)

    def animar(self, a, p, t, f):
        q = suave(p)
        self.t += (8 if a == 'rapido' else 1) / FPS
        for i, (nombre, (o, r, vel)) in enumerate(self.pl.items()):
            ang = self.t * vel * 0.5 + i * 1.7
            if a == 'alineados':
                ang = lerp(ang, 0.3, q)
            o.location = (r * math.cos(ang), r * math.sin(ang), 0)
            o.rotation_euler = (0, 0, self.t * 2)
            clave(o, 'location', f)
            clave(o, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a in ('tierra', 'saturno', 'jupiter'):
            pos = self._pos(a)
            tam = {'tierra': 0.24, 'saturno': 0.5, 'jupiter': 0.6}[a]
            d = pos.normalized()
            return pos - d * tam * 3 + V(0, 0, tam * 1.2) + V(-d.y, d.x, 0) * tam * lerp(4, 3, q), pos, 50
        if a == 'de_cerca':
            return lerp(V(-1.5, -5.5, 1.2), V(-1, -4.6, 0.8), q), V(0, 0, 0), 50
        if a == 'general':
            return lerp(V(-8, -26, 11), V(-5, -27, 8), q), V(0, 0, 0), 40
        return None
