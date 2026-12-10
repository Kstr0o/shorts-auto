"""Cohete blanco de varias fases en su plataforma: enciende motores, despega con fuego y humo, sube y suelta la primera fase."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El cohete en la plataforma, de tres cuartos.',
        'de_cerca': 'Primer plano de la punta y la bandera de la mision.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja: el cohete pequeno en la plataforma.',
        'bajo': 'Desde abajo, el cohete enorme hacia el cielo.',
        'motores': 'Primer plano de los motores encendiendose con humo.',
        'despega': 'Fuego, humo y el cohete se levanta de la plataforma.',
        'sube': 'La camara sigue al cohete subiendo rapido con su llama.',
        'separa': 'La primera fase se suelta y cae; la segunda sigue subiendo.',
    }
    CENTRO = (0, 0, 4.0)
    TAM = 3.0
    GIRO = 0.0

    def construir(self, opc):
        random.seed(6)
        BLANCO = mat('blanco', (0.92, 0.92, 0.9), 0.1, 0.3)
        NEGRO = mat('negro', (0.05, 0.05, 0.06), 0.5, 0.4)
        ROJO = mat('rojo', (0.75, 0.08, 0.06), 0, 0.35)
        METAL = mat('metal', (0.5, 0.5, 0.52), 1, 0.3)
        self.FUEGO = mat('fuego', (1, 0.6, 0.2), 0, 0.5, (1, 0.55, 0.15), 0)
        HUMO = mat('humo', (0.75, 0.73, 0.7), 0, 1.0, alfa=0.6)
        SUELO = mat('cemento', (0.35, 0.35, 0.36), 0, 0.8)
        caja('suelo', -50, 50, -50, 50, -0.2, 0, SUELO)
        caja('plataforma', -2, 2, -2, 2, 0, 0.8, METAL)
        torre = caja('torre', 1.6, 2.2, 0.8, 1.4, 0.8, 9.5, METAL)
        self.f1, self.f2 = vacio('fase1', (0, 0, 0)), vacio('fase2', (0, 0, 0))
        for o in (cil('cuerpo1', 0.6, 4.0, (0, 0, 3.0), m=BLANCO, v=48), cil('banda', 0.61, 0.3, (0, 0, 4.6), m=NEGRO, v=48)):
            o.parent = self.f1
        for k in range(4):
            a = k * math.pi / 2
            al = extruir('aleta', [(0.55, 1.0), (1.3, 0.9), (1.3, 1.3), (0.55, 2.4)], 0.06, ROJO)
            al.rotation_euler = (0, 0, a)
            al.parent = self.f1
            bpy.ops.mesh.primitive_cone_add(radius1=0.2, radius2=0.12, depth=0.4, location=(0.28 * math.cos(a + 0.78), 0.28 * math.sin(a + 0.78), 0.85))
            poner(bpy.context.object, METAL).parent = self.f1
        for o in (cil('cuerpo2', 0.55, 3.0, (0, 0, 6.5), m=BLANCO, v=48), cil('banda2', 0.56, 0.2, (0, 0, 7.6), m=ROJO, v=48)):
            o.parent = self.f2
        bpy.ops.mesh.primitive_cone_add(radius1=0.55, radius2=0.0, depth=1.6, location=(0, 0, 8.8), vertices=48)
        liso(poner(bpy.context.object, BLANCO)).parent = self.f2
        self.llamas = []
        for fase, z in ((self.f1, 0.55), (self.f2, 4.9)):
            bpy.ops.mesh.primitive_cone_add(radius1=0.5, radius2=0.1, depth=2.5, location=(0, 0, 0), rotation=(math.pi, 0, 0), vertices=32)
            ll = liso(poner(bpy.context.object, self.FUEGO))
            ll.location = (0, 0, z - 1.25)
            ll.parent = fase
            self.llamas.append(ll)
        self.luz_f = luz('luz_fuego', 'POINT', (0, -1, 0.3), 0, (1, 0.55, 0.2))
        self.humo = [(esfera('humo', 1.0, (0, 0, -60), HUMO, 16), random.uniform(0, 1), random.uniform(0, 6.3)) for i in range(30)]

    def animar(self, a, p, t, f):
        q = suave(p)
        z = {'despega': 4 * suave((p - 0.35) / 0.65) ** 2, 'sube': lerp(8, 40, q), 'separa': 45 + 10 * q}.get(a, 0.0)
        enc = a in ('motores', 'despega', 'sube', 'separa')
        for fase in (self.f1, self.f2):
            fase.location = (0, 0, z)
            clave(fase, 'location', f)
        if a == 'separa':
            self.f1.location = (0.8 * q, 0, z - 3 * q * q - 0.5 * q)
            self.f1.rotation_euler = (0, 0.6 * q, 0)
        else:
            self.f1.rotation_euler = (0, 0, 0)
        clave(self.f1, 'location', f)
        clave(self.f1, 'rotation_euler', f)
        parp = 0.85 + 0.15 * math.sin(t * 50)
        self.llamas[0].scale = (parp, parp, (1.0 if enc and a != 'separa' else 0.01) * (1.3 if a in ('despega', 'sube') else 0.8))
        self.llamas[1].scale = (parp, parp, 1.0 if a == 'separa' and p > 0.2 else 0.01)
        for ll in self.llamas:
            clave(ll, 'scale', f)
        brillo(self.FUEGO, (1, 0.55, 0.15), 40 * parp if enc else 0, f)
        self.luz_f.location = (0, -1, z + 0.3)
        self.luz_f.data.energy = 4000 * parp if enc else 0
        clave(self.luz_f, 'location', f)
        self.luz_f.data.keyframe_insert('energy', frame=f)
        for h, fase, ang in self.humo:
            if a in ('motores', 'despega'):
                u = (t * 0.5 + fase) % 1.0
                h.location = (math.cos(ang) * (0.8 + u * 4.5), math.sin(ang) * (0.8 + u * 4.5), 0.6 + u * 1.5)
                s = 0.5 + u * 1.8
            else:
                h.location, s = (0, 0, -60), 0.1
            h.scale = (s, s, s)
            clave(h, 'location', f)
            clave(h, 'scale', f)

    def plano(self, a, p, q, t):
        z = self.f2.location.z
        if a == 'motores':
            return lerp(V(7, -13, 2.2), V(6, -11.5, 1.8), q), V(0, 0, 1.6), 35
        if a == 'despega':
            return V(-7, -16, 3), V(0, 0, 4 + z * 0.6), 35
        if a in ('sube', 'separa'):
            return V(3, -10, z + 2), V(0, 0, z + 4.5), 40
        if a == 'de_cerca':
            return lerp(V(1.2, -3.2, 8.6), V(0.8, -2.6, 8.2), q), V(0, 0, 8.0), 50
        return None
