"""Tornado: embudo gris que gira sobre un campo, levanta escombros y arrastra una casa de madera."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El tornado girando en el campo con la casa cerca.',
        'de_cerca': 'Primer plano de la base, donde gira el polvo.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja: el embudo enorme bajo el cielo.',
        'bajo': 'Desde el suelo mirando arriba: el embudo es gigante.',
        'se_forma': 'El embudo baja desde el cielo hasta tocar el suelo.',
        'arrastra': 'La casa se levanta, gira y sale volando hacia el tornado.',
        'escombros': 'Trozos de madera y polvo dando vueltas alrededor.',
    }
    CENTRO = (0, 0, 3.0)
    TAM = 3.0
    GIRO = 0.0
    FONDO = False        # cielo de tormenta propio

    def construir(self, opc):
        random.seed(11)
        mundo((0.15, 0.17, 0.2), 0.8)
        luz('sol', 'SUN', (0, 0, 10), 2.5, (0.85, 0.9, 1.0), mira=(0.4, 1, -1))
        luz('relleno', 'AREA', (-8, -10, 4), 2500, (1, 0.85, 0.7), 8, (0, 0, 2))
        NUBE = ruido('embudo', (0.2, 0.21, 0.23), (0.5, 0.5, 0.52), 6, 0, 0.9, bultos=0.5)
        NUBE.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.7
        HIERBA = ruido('hierba', (0.12, 0.22, 0.06), (0.25, 0.35, 0.1), 2, 0, 0.9)
        MADERA = mat('madera', (0.45, 0.28, 0.14), 0, 0.7)
        TEJA = mat('teja', (0.5, 0.1, 0.08), 0, 0.6)
        caja('suelo', -60, 60, -60, 60, -0.2, 0, HIERBA)
        self.emb = vacio('embudo')
        self.capas = []
        for k in range(18):        # anillos de nube apilados que giran: el embudo
            z = 0.2 + k * 0.4
            bpy.ops.mesh.primitive_torus_add(major_radius=0.35 + 0.035 * z ** 2, minor_radius=0.18 + 0.05 * z, major_segments=40, minor_segments=10)
            c = bpy.context.object
            c.location = (0.25 * math.sin(z * 0.6), 0, z)
            d = c.modifiers.new('d', 'DISPLACE')
            tx = bpy.data.textures.new('tx', 'CLOUDS')
            tx.noise_scale = 0.4
            d.texture, d.strength = tx, 0.25
            liso(poner(c, NUBE))
            c.parent = self.emb
            self.capas.append(c)
        caja('nubes', -60, 60, -10, 60, 7.4, 8, NUBE)
        self.casa = vacio('casa', (4.5, 1.5, 0))
        caja('paredes', -0.8, 0.8, -0.7, 0.7, 0, 1.2, MADERA).parent = self.casa
        techo = extruir('techo', [(-1.0, 1.2), (1.0, 1.2), (0, 2.0)], 1.6, TEJA)
        techo.parent = self.casa
        self.restos = []
        for i in range(30):
            r = caja('resto', -0.12, 0.12, -0.04, 0.04, -0.2, 0.2, MADERA)
            self.restos.append((r, random.uniform(0.8, 3.0), random.uniform(0.2, 5.5), random.uniform(0, 6.3)))
        self.ang = 0.0

    def animar(self, a, p, t, f):
        q = suave(p)
        self.ang += 2.5 / FPS
        for k, c in enumerate(self.capas):
            c.rotation_euler = (0, 0, self.ang * (1 + 0.05 * k))
            clave(c, 'rotation_euler', f)
        baja = q if a == 'se_forma' else 1.0
        self.emb.scale = (1, 1, max(0.02, baja))
        self.emb.location = (0, 0, 7.2 * (1 - baja))
        clave(self.emb, 'scale', f)
        clave(self.emb, 'location', f)
        if a == 'arrastra':
            u = q
            ang = u * 4
            self.casa.location = (4.5 * (1 - u) * math.cos(ang), 1.5 * (1 - u) + 4.5 * (1 - u) * math.sin(ang) * 0.3, 5 * u)
            self.casa.rotation_euler = (u * 2, u * 3, u * 6)
        else:
            self.casa.location, self.casa.rotation_euler = (4.5, 1.5, 0), (0, 0, 0.3)
        clave(self.casa, 'location', f)
        clave(self.casa, 'rotation_euler', f)
        for r, rad, z, fase in self.restos:
            on = a in ('escombros', 'arrastra', 'general', 'de_cerca', 'gira', 'bajo')
            w = self.ang * (3.0 / rad) + fase
            r.location = (rad * (1 + z / 4) * math.cos(w), rad * (1 + z / 4) * math.sin(w), z) if on else (0, 0, -50)
            r.rotation_euler = (w * 2, w, 0)
            clave(r, 'location', f)
            clave(r, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a == 'arrastra':
            return lerp(V(9, -12, 2), V(7, -14, 4), q), lerp(V(4, 1.5, 1), V(1, 0.5, 4), q), 35
        if a == 'de_cerca':
            return lerp(V(2.5, -6, 0.8), V(1.8, -5, 0.6), q), V(0, 0, 0.8), 45
        if a == 'lejos':
            return lerp(V(-4, -16, 2.5), V(-8, -32, 3.5), q), V(0, 0, 3.5), 35
        if a == 'bajo':                                   # a ras de suelo mirando hacia arriba (la de Base quedaria bajo tierra)
            return lerp(V(3, -9, 0.4), V(2.4, -8, 0.35), q), V(0, 0, 5), 28
        if a == 'se_forma':
            return V(-4, -16, 2.5), V(0, 0, 3.5), 35
        return None
