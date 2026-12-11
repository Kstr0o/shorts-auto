"""Iman de herradura rojo y plateado: atrae bolitas de hierro, las limaduras dibujan el campo y otro iman se repele."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El iman de herradura con bolitas de hierro delante.',
        'de_cerca': 'Primer plano de los polos plateados.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja.',
        'atrae': 'Las bolitas de hierro salen disparadas y se pegan a los polos.',
        'campo': 'Lineas de luz azul aparecen entre los polos (el campo magnetico).',
        'repele': 'Un segundo iman se acerca y sale empujado hacia atras.',
    }
    CENTRO = (0, 0, 1.0)
    TAM = 1.6
    GIRO = 0.0

    def construir(self, opc):
        random.seed(8)
        ROJO = mat('rojo', (0.75, 0.05, 0.04), 0.1, 0.3)
        PLATA = mat('plata', (0.85, 0.85, 0.88), 1, 0.15)
        HIERRO = mat('hierro', (0.3, 0.3, 0.32), 1, 0.35)
        self.CAMPO = mat('campo', (0.3, 0.7, 1), 0, 0.3, (0.3, 0.7, 1), 0)
        MESA = mat('mesa', (0.2, 0.22, 0.26), 0, 0.6)
        caja('mesa', -6, 6, -6, 6, -0.1, 0, MESA)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.75, minor_radius=0.28, location=(0, 0, 1.6), rotation=(math.pi / 2, 0, 0), major_segments=64)
        arco = bpy.context.object
        corte = caja('c', -2, 2, -2, 2, 0, 1.6)
        restar(arco, [corte])
        poner(arco, ROJO)
        for s in (-1, 1):
            cil('pata', 0.28, 0.9, (s * 0.75, 0, 1.15), m=ROJO, v=48)
            cil('polo', 0.285, 0.35, (s * 0.75, 0, 0.55), m=PLATA, v=48)
        self.bolas = []
        for i in range(14):
            ini = V(random.uniform(-1.5, 1.5), random.uniform(-2.2, -1.0), 0.12)
            s = -1 if ini.x < 0 else 1
            fin = V(s * 0.75 + random.uniform(-0.2, 0.2), random.uniform(-0.25, 0.25), 0.3 + random.uniform(-0.05, 0.05))
            self.bolas.append((esfera('bola', 0.11, ini, HIERRO, 24), ini, fin, random.uniform(0, 0.4)))
        self.lineas = []
        for k in range(7):
            h = 0.15 + 0.22 * k
            pts = [(-0.75, 0, 0.38)] + [(-0.75 * math.cos(math.pi * j / 10), 0, 0.38 - h * math.sin(math.pi * j / 10)) for j in range(1, 10)] + [(0.75, 0, 0.38)]
            l = curva('campo', pts, 0.012, self.CAMPO)
            l.rotation_euler = (math.radians(-60 + 20 * k), 0, 0)
            l.location = (0, 0, 0.38)
            l.data.bevel_factor_mapping_end = 'SPLINE'
            self.lineas.append(l)
        self.otro = vacio('otro', (3, 0, 0))
        b = caja('otro_r', -0.5, 0.5, -0.25, 0.25, 0, 0.5, ROJO)
        b.location = (-0.5, 0, 0)
        b.parent = self.otro
        a = caja('otro_a', 0.5, 1.5, -0.25, 0.25, 0, 0.5, mat('azul', (0.05, 0.15, 0.7), 0.1, 0.3))
        a.location = (-0.5, 0, 0)
        a.parent = self.otro

    def animar(self, a, p, t, f):
        q = suave(p)
        for b, ini, fin, ret in self.bolas:
            u = suave((p - ret) / 0.35) if a == 'atrae' else 0.0
            b.location = lerp(ini, fin, u * u)
            clave(b, 'location', f)
        brillo(self.CAMPO, (0.3, 0.7, 1), 6 if a == 'campo' else 0, f)
        for i, l in enumerate(self.lineas):
            l.data.bevel_factor_end = suave(q * 1.5 - i * 0.07) if a == 'campo' else 0.0
            l.data.keyframe_insert('bevel_factor_end', frame=f)
        if a == 'repele':
            self.otro.location = (2.2 - 0.8 * math.sin(math.pi * min(p * 2, 1)) + 2.0 * suave((p - 0.45) / 0.5), -0.3, 0)
        else:
            self.otro.location = (0, 0, -50)
        clave(self.otro, 'location', f)

    def plano(self, a, p, q, t):
        if a == 'repele':
            return lerp(V(1.5, -7, 2.5), V(2.2, -7.5, 2.2), q), V(1.6, 0, 0.6), 40
        if a == 'de_cerca':
            return lerp(V(1.6, -2.4, 1.1), V(1.3, -2.0, 0.9), q), V(0.75, 0, 0.6), 50
        if a == 'atrae':
            return lerp(V(-1.5, -5.5, 2.2), V(-1, -5, 1.8), q), V(0, -0.8, 0.5), 45
        return None
