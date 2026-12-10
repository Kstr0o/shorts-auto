"""Reloj de arena de cristal y madera: la arena cae de arriba abajo, se le da la vuelta, se para o se acaba."""
import bpy, bmesh, math
from comun import *
from mecanismos._base import Base


def bulbo(nombre, m, abajo):
    """Medio reloj (un bulbo) por revolucion: ancho en el extremo y estrecho en el cuello (z=0)."""
    bm = bmesh.new()
    perfil = [(0.06, 0.0), (0.2, 0.12), (0.5, 0.4), (0.68, 0.8), (0.7, 1.1), (0.6, 1.35), (0.0, 1.4)]
    anillos = []
    for r, z in perfil:
        anillos.append([bm.verts.new((r * math.cos(2 * math.pi * k / 48), r * math.sin(2 * math.pi * k / 48), -z if abajo else z)) for k in range(48)])
    for a, b in zip(anillos, anillos[1:]):
        for k in range(48):
            bm.faces.new((a[k], a[(k + 1) % 48], b[(k + 1) % 48], b[k]) if not abajo else (b[k], b[(k + 1) % 48], a[(k + 1) % 48], a[k]))
    return liso(malla(nombre, bm, m))


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El reloj de arena con la arena cayendo.',
        'de_cerca': 'Primer plano del cuello por donde cae el chorrito.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja.',
        'cae': 'La arena de arriba baja y el monton de abajo crece.',
        'vuelta': 'El reloj da la vuelta entero y empieza otra vez.',
        'acaba': 'Cae el ultimo grano: arriba vacio, abajo lleno.',
        'parado': 'La arena se queda quieta en el aire (el tiempo se para).',
    }
    CENTRO = (0, 0, 0)
    TAM = 1.4
    GIRO = 0.1

    def construir(self, opc):
        CRIST = mat('cristal', (0.95, 0.97, 1), 0, 0.02, vidrio=1.0, alfa=0.25)
        MADERA = ruido('madera', (0.3, 0.15, 0.06), (0.5, 0.28, 0.12), 12, 0, 0.5)
        ARENA = ruido('arena', (0.85, 0.65, 0.35), (0.95, 0.8, 0.5), 30, 0, 0.8)
        self.rel = vacio('reloj')
        self.rel.parent = self.piv
        for abajo in (False, True):
            bulbo('bulbo', CRIST, abajo).parent = self.rel
        for z in (-1.5, 1.5):
            biselar(cil('tapa', 0.85, 0.18, (0, 0, z), m=MADERA, v=64), 0.03).parent = self.rel
        for k in range(3):
            a = k * 2 * math.pi / 3
            cil('columna', 0.05, 3.0, (0.78 * math.cos(a), 0.78 * math.sin(a), 0), m=MADERA, v=16).parent = self.rel
        # arena: arriba un cono invertido que encoge, abajo un monton que crece, y el chorro
        bpy.ops.mesh.primitive_cone_add(radius1=0.03, radius2=0.62, depth=0.9, vertices=48, location=(0, 0, 0))
        self.arriba = poner(bpy.context.object, ARENA)
        self.arriba.parent = self.rel
        bpy.ops.mesh.primitive_cone_add(radius1=0.66, radius2=0.03, depth=0.8, vertices=48, location=(0, 0, 0))
        self.abajo = poner(bpy.context.object, ARENA)
        self.abajo.parent = self.rel
        self.chorro = cil('chorro', 0.025, 1.2, (0, 0, 0), m=ARENA, v=12)
        self.chorro.location = (0, 0, -0.6)
        self.chorro.parent = self.rel
        self.nivel = 0.6

    def animar(self, a, p, t, f):
        q = suave(p)
        if a == 'cae':
            self.nivel = lerp(0.85, 0.25, q)
        elif a == 'acaba':
            self.nivel = lerp(0.2, 0.0, q)
        elif a == 'vuelta':
            self.nivel = 0.95 if p > 0.5 else 0.05
        n = self.nivel
        self.arriba.scale = (max(0.02, n ** 0.5),) * 2 + (max(0.02, n),)
        self.arriba.location = (0, 0, 0.12 + 0.45 * n)
        self.abajo.scale = (max(0.02, (1 - n) ** 0.5),) * 2 + (max(0.02, 1 - n),)
        self.abajo.location = (0, 0, -1.4 + 0.4 * (1 - n))
        for o in (self.arriba, self.abajo):
            clave(o, 'scale', f)
            clave(o, 'location', f)
        self.chorro.hide_render = n <= 0.01 or (a == 'vuelta' and 0.2 < p < 0.6)
        self.chorro.keyframe_insert('hide_render', frame=f)
        self.rel.rotation_euler = (0, math.pi * suave((p - 0.15) / 0.5) if a == 'vuelta' else 0, 0)
        if a == 'vuelta' and p > 0.65:
            self.rel.rotation_euler = (0, 0, 0)       # ya dado la vuelta: se ve igual que al principio
        clave(self.rel, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a in ('de_cerca', 'parado'):
            return lerp(V(0.6, -2.6, 0.3), V(0.4, -2.0, 0.1), q), V(0, 0, -0.2), 55
        return None
