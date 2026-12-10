"""Hucha de cerdito rosa brillante: entran monedas por la ranura, se agita, se rompe en trozos y salen las monedas."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El cerdito hucha sobre la mesa, de tres cuartos.',
        'de_cerca': 'Primer plano de la cara del cerdito.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja.',
        'ahorra': 'Caen monedas una tras otra por la ranura.',
        'agita': 'La hucha tiembla (comprobar si tiene algo).',
        'rompe': 'La hucha estalla en trozos y salen monedas.',
        'vacia': 'Los trozos en la mesa y ninguna moneda (no habia nada).',
    }
    CENTRO = (0, 0, 0.9)
    TAM = 1.5
    GIRO = 0.0

    def construir(self, opc):
        random.seed(51)
        ROSA = mat('ceramica', (0.95, 0.45, 0.55), 0, 0.15)
        NEGRO = mat('ojo', (0.02, 0.02, 0.02), 0, 0.1)
        self.ORO = mat('oro', (1.0, 0.72, 0.22), 1, 0.18)
        caja('mesa', -8, 8, -8, 8, -0.1, 0, ruido('mesa', (0.3, 0.18, 0.1), (0.45, 0.28, 0.15), 6, 0, 0.5))
        self.cerdo = vacio('cerdo', (0, 0, 0))
        cuerpo = esfera('cuerpo', 1.0, (0, 0, 0.95), ROSA, 64)
        cuerpo.scale = (1, 1.25, 0.85)
        cuerpo.parent = self.cerdo
        hocico = cil('hocico', 0.3, 0.3, (0, 0, 0), (math.pi / 2, 0, 0), ROSA, 32)
        hocico.location = (0, -1.25, 1.0)
        hocico.parent = self.cerdo
        for x in (-0.1, 0.1):
            n = cil('nariz', 0.05, 0.1, (0, 0, 0), (math.pi / 2, 0, 0), NEGRO, 16)
            n.location = (x, -1.4, 1.0)
            n.parent = self.cerdo
        for x in (-0.35, 0.35):
            esfera('ojo', 0.07, (x, -0.98, 1.3), NEGRO, 16).parent = self.cerdo
            bpy.ops.mesh.primitive_cone_add(radius1=0.18, depth=0.3, location=(x * 1.3, -0.65, 1.75), rotation=(-0.5, 0, 0))
            poner(bpy.context.object, ROSA).parent = self.cerdo
        for x, y in ((-0.5, -0.6), (0.5, -0.6), (-0.5, 0.6), (0.5, 0.6)):
            cil('pata', 0.2, 0.4, (x, y, 0.2), m=ROSA, v=24).parent = self.cerdo
        caja('ranura', -0.04, 0.04, -0.3, 0.3, 1.75, 1.82, NEGRO).parent = self.cerdo
        # trozos para cuando se rompe
        self.trozos = []
        for i in range(24):
            tr = esfera('trozo', 0.25, (0, 0, 0), ROSA, 8)
            tr.scale = (1, 0.8, 0.2)
            d = V(random.uniform(-1, 1), random.uniform(-1.2, 1.2), random.uniform(0, 1)).normalized()
            self.trozos.append((tr, d, V(random.uniform(0, 6), random.uniform(0, 6), 0)))
        bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=0.06, vertices=40)
        base = poner(bpy.context.object, self.ORO)
        self.monedas = [(copia(base), random.uniform(0, 1), V(random.uniform(-1.6, 1.6), random.uniform(-1.6, 1.6), 0.03)) for i in range(12)]
        base.location = (0, 0, -40)

    def animar(self, a, p, t, f):
        q = suave(p)
        roto = a in ('rompe', 'vacia')
        self.cerdo.hide_render = roto and (a == 'vacia' or p > 0.2)
        self.cerdo.keyframe_insert('hide_render', frame=f)
        self.cerdo.location = (0.05 * math.sin(t * 40), 0, 0.03 * abs(math.sin(t * 20))) if a == 'agita' else (0, 0, 0)
        clave(self.cerdo, 'location', f)
        for tr, d, rot in self.trozos:
            if roto and (a == 'vacia' or p > 0.2):
                u = 1.0 if a == 'vacia' else suave((p - 0.2) / 0.5)
                pos = V(0, 0, 0.9) + d * 1.9 * u
                tr.location = (pos.x, pos.y, max(0.06, pos.z * (1 - u) + 0.06 * u))
                tr.rotation_euler = tuple(r * u for r in rot)
            else:
                tr.location = (0, 0, -40)
            clave(tr, 'location', f)
            clave(tr, 'rotation_euler', f)
        for i, (c, fase, fin) in enumerate(self.monedas):
            if a == 'ahorra':
                u = (t * 0.9 + fase) % 1.0
                c.location = (0, 0, 3.2 - 1.4 * u) if u < 0.95 else (0, 0, -40)
                c.rotation_euler = (math.pi / 2, 0, math.pi / 2)
            elif a == 'rompe' and p > 0.2:
                u = suave((p - 0.2) / 0.5)
                c.location = lerp(V(0, 0, 0.9), fin, u)
                c.rotation_euler = (0, 0, 0)
            else:
                c.location = (0, 0, -40)
            clave(c, 'location', f)
            clave(c, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a == 'de_cerca':
            return lerp(V(0.9, -3.6, 1.4), V(0.6, -3.0, 1.2), q), V(0, -1, 1.1), 50
        if a == 'ahorra':
            return lerp(V(-2, -4.2, 3.0), V(-1.5, -3.6, 2.6), q), V(0, 0, 1.9), 45
        if a in ('rompe', 'vacia'):
            return lerp(V(-2.5, -6, 3), V(-2, -5.5, 2.4), q), V(0, 0, 0.4), 40
        return None
