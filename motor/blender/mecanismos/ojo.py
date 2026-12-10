"""Ojo humano: globo blanco con venitas, iris de color con relieve, pupila que se abre y se cierra, cornea de cristal
y parpados que parpadean. Opcion: "iris" (color, por defecto marron verdoso)."""
import bpy, bmesh, math
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El ojo de frente, un poco girado, mirando a camara.',
        'de_cerca': 'Primerisimo plano del iris y la pupila.',
        'gira': 'La camara da media vuelta: se ve que es una bola.',
        'lejos': 'Se aleja y el ojo queda pequeno.',
        'dilata': 'La pupila se abre mucho (oscuridad, miedo, sorpresa).',
        'contrae': 'La pupila se cierra a un puntito (luz fuerte).',
        'parpadea': 'Los parpados se cierran y se abren.',
        'mira': 'El ojo mira a un lado y al otro.',
        'cerrado': 'El ojo cerrado (dormir).',
    }
    CENTRO = (0, 0, 0)
    TAM = 1.4
    GIRO = 0.0

    def construir(self, opc):
        iris = opc.get('iris', (0.35, 0.3, 0.12))
        BLANCO = ruido('esclera', (0.96, 0.95, 0.93), (0.93, 0.8, 0.78), 9, 0, 0.25)
        IRIS = ruido('iris', tuple(c * 0.5 for c in iris), tuple(min(1, c * 1.6) for c in iris), 30, 0, 0.3, bultos=0.6)
        NEGRO = mat('pupila', (0.0, 0.0, 0.0), 0, 0.1)
        CORNEA = mat('cornea', (1, 1, 1), 0, 0.0, vidrio=1.0, alfa=0.15)
        PIEL = ruido('piel', (0.75, 0.5, 0.4), (0.85, 0.6, 0.5), 12, 0, 0.5, bultos=0.1)
        self.globo = vacio('globo')
        self.globo.parent = self.piv
        esfera('esclera', 1.0, (0, 0, 0), BLANCO, 64).parent = self.globo
        ir = cil('iris', 0.45, 0.02, (0, -0.985, 0), (math.pi / 2, 0, 0), IRIS, 64)
        ir.parent = self.globo
        self.pupila = cil('pupila', 0.18, 0.03, (0, -1.0, 0), (math.pi / 2, 0, 0), NEGRO, 48)
        self.pupila.parent = self.globo
        c = esfera('cornea', 0.55, (0, -0.72, 0), CORNEA, 48)
        c.scale = (1, 0.65, 1)
        c.parent = self.globo
        # parpados: dos casquetes que giran sobre el eje X
        self.parp = []
        for s in (1, -1):
            pv = vacio('parpado', (0, 0, 0))
            pv.parent = self.piv
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=1.06)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z * s < 0.02], context='VERTS')
            o = liso(malla('parpado', bm, PIEL))
            o.modifiers.new('g', 'SOLIDIFY').thickness = 0.05
            o.parent = pv
            self.parp.append((pv, s))

    def animar(self, a, p, t, f):
        q = suave(p)
        pup = {'dilata': lerp(1.0, 2.1, q), 'contrae': lerp(1.0, 0.35, q)}.get(a, 1.0)
        self.pupila.scale = (pup, 1, pup)
        clave(self.pupila, 'scale', f)
        mira = math.sin(t * 2.2) * 0.45 if a == 'mira' else 0.0
        self.globo.rotation_euler = (0, 0, mira)
        clave(self.globo, 'rotation_euler', f)
        cierre = 1.0 if a == 'cerrado' else (math.sin(math.pi * min(1, p / 0.35)) if a == 'parpadea' else 0.0)
        for pv, s in self.parp:
            pv.rotation_euler = (-s * 1.1 * (1 - cierre), 0, 0)     # abierto: el parpado se va hacia atras
            clave(pv, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a in ('dilata', 'contrae'):
            return lerp(V(0.2, -3.2, 0.2), V(0.1, -2.3, 0.1), q), V(0, -0.9, 0), 55
        if a in ('parpadea', 'mira', 'cerrado'):
            return lerp(V(-0.6, -4.2, 0.5), V(-0.4, -3.8, 0.3), q), V(0, 0, 0), 50
        return None
