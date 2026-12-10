"""Iceberg en el mar: la punta blanca fuera y la parte enorme bajo el agua (se ve cortando el agua), se derrite o se parte."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El iceberg flotando, con el agua a media pantalla.',
        'de_cerca': 'Primer plano del hielo de la punta.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja: el iceberg en el oceano.',
        'debajo': 'La camara baja bajo el agua: la parte escondida es enorme.',
        'derrite': 'El iceberg se hace mas pequeno poco a poco.',
        'parte': 'Un trozo grande se desprende y cae al agua.',
        'barco': 'Un barquito pasa al lado: se ve lo grande que es.',
    }
    CENTRO = (0, 0, 0)
    TAM = 3.0
    GIRO = 0.0
    FONDO = False

    def construir(self, opc):
        random.seed(61)
        mundo((0.45, 0.6, 0.8), 1.0)
        luz('sol', 'SUN', (0, 0, 10), 4, (1, 0.97, 0.92), mira=(0.5, 1, -0.7))
        HIELO = ruido('hielo', (0.75, 0.88, 0.95), (0.95, 0.98, 1.0), 3, 0, 0.35, bultos=0.6)
        AGUA = mat('mar', (0.02, 0.15, 0.25), 0, 0.05, alfa=0.55)
        self.ice = vacio('iceberg')
        partes = []
        for sx, sz, loc in ((1.6, 1.4, (0, 0, 0.6)), (3.5, 4.5, (0, 0.5, -3.5)), (2.2, 2.5, (1.5, 0, -1.5))):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=loc)
            o = bpy.context.object
            o.scale = (sx, sx * 0.9, sz)
            d = o.modifiers.new('d', 'DISPLACE')
            tx = bpy.data.textures.new('t', 'VORONOI')
            tx.noise_scale = 0.8
            d.texture, d.strength = tx, 0.6
            poner(o, HIELO).parent = self.ice
            partes.append(o)
        self.trozo = partes[2]
        bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
        poner(bpy.context.object, AGUA)
        caja('fondo_mar', -100, 100, -100, 100, -30, -29, mat('abismo', (0.0, 0.03, 0.06), 0, 1))
        self.barco = vacio('barco', (0, 0, -60))
        caja('casco', -0.25, 0.25, -0.08, 0.08, -0.05, 0.12, mat('casco', (0.8, 0.1, 0.1), 0, 0.4)).parent = self.barco

    def animar(self, a, p, t, f):
        q = suave(p)
        k = lerp(1, 0.55, q) if a == 'derrite' else 1.0
        self.ice.scale = (k, k, k)
        self.ice.location = (0, 0, 0.05 * math.sin(t * 0.8))
        clave(self.ice, 'scale', f)
        clave(self.ice, 'location', f)
        if a == 'parte':
            u = suave((p - 0.2) / 0.6)
            self.trozo.location = (1.5 + 1.8 * u, -0.3 * u, -1.5 - 0.8 * u)
            self.trozo.rotation_euler = (0, 0.9 * u, 0)
        else:
            self.trozo.location, self.trozo.rotation_euler = (1.5, 0, -1.5), (0, 0, 0)
        clave(self.trozo, 'location', f)
        clave(self.trozo, 'rotation_euler', f)
        self.barco.location = (lerp(-6, 6, p), -3.5, 0) if a == 'barco' else (0, 0, -60)
        clave(self.barco, 'location', f)

    def plano(self, a, p, q, t):
        if a == 'debajo':
            return lerp(V(-2, -14, 1.5), V(-2, -16, -5), q), lerp(V(0, 0, 0.5), V(0, 0, -3), q), 35
        if a == 'general':
            return lerp(V(-5, -13, 1.2), V(-4, -12.5, 0.8), q), V(0, 0, 0.3), 40
        if a == 'barco':
            return V(-1, -11, 0.8), V(0, 0, 0.8), 40
        return None
