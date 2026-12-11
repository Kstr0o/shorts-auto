"""Asteroide de roca que viaja por el espacio hacia la Tierra, entra ardiendo en la atmosfera y choca con un destello."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'La roca enorme girando despacio en el espacio.',
        'de_cerca': 'Primer plano de la superficie con crateres.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja: la roca es un punto.',
        'viaja': 'El asteroide avanza hacia la Tierra, que se ve al fondo.',
        'entra': 'Entra en la atmosfera envuelto en fuego, con estela.',
        'choque': 'Choca contra la Tierra: destello enorme y onda de luz.',
        'desvia': 'Una nave pequena lo empuja y el asteroide cambia de rumbo.',
    }
    TAM = 2.0
    GIRO = 0.0
    FONDO = False

    def construir(self, opc):
        random.seed(17)
        estrellas()
        ROCA = ruido('roca', (0.12, 0.1, 0.09), (0.35, 0.31, 0.27), 3, 0, 0.9, bultos=1.0)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.5)
        self.ast = bpy.context.object
        self.ast.scale = (1.3, 1, 0.85)
        d = self.ast.modifiers.new('d', 'DISPLACE')
        tx = bpy.data.textures.new('crateres', 'VORONOI')
        tx.noise_scale = 0.5
        d.texture, d.strength = tx, -0.4
        d2 = self.ast.modifiers.new('d2', 'DISPLACE')
        tx2 = bpy.data.textures.new('bultos', 'CLOUDS')
        tx2.noise_scale = 0.4
        d2.texture, d2.strength = tx2, 0.35
        liso(poner(self.ast, ROCA))
        self.ast.parent = self.piv
        self.FUEGO = mat('fuego', (1, 0.5, 0.1), 0, 0.5, (1, 0.45, 0.1), 0, alfa=0.7)
        self.capa = esfera('fuego', 1.9, (0, 0, 0), self.FUEGO, 32)
        self.capa.scale = (1, 2.6, 1)
        self.capa.parent = self.piv
        self.tierra = esfera('tierra', 9, (0, 40, -4), ruido('tierra', (0.03, 0.12, 0.45), (0.15, 0.35, 0.12), 2.5, 0, 0.5), 96)
        esfera('atm', 9.3, (0, 40, -4), mat('atm', (0.3, 0.6, 1), 0, 0.5, (0.3, 0.6, 1), 0.8, alfa=0.12), 64)
        self.FLASH = mat('flash', (1, 1, 1), 0, 0.5, (1, 0.9, 0.7), 0)
        self.flash = esfera('flash', 1, (0, 31.5, -2), self.FLASH, 32)
        self.nave = vacio('nave', (0, 0, -60))
        cil('nave_c', 0.2, 0.8, (0, 0, 0), (0, math.pi / 2, 0), mat('nave', (0.8, 0.8, 0.85), 1, 0.2)).parent = self.nave
        luz('sol', 'SUN', (0, 0, 0), 4, (1, 0.96, 0.9), mira=(1, 0.6, -0.3))
        self.t0 = 0.0

    def animar(self, a, p, t, f):
        q = suave(p)
        self.t0 += 1 / FPS
        self.ast.rotation_euler = (self.t0 * 0.3, self.t0 * 0.2, 0)
        clave(self.ast, 'rotation_euler', f)
        pos = {'viaja': lerp(V(0, 0, 0), V(0, 12, 0), q), 'entra': lerp(V(0, 22, 0), V(0, 28, -1), q),
               'choque': V(0, 31, -2), 'desvia': V(lerp(0, 6, q * q), lerp(0, 6, q), 0)}.get(a, V(0, 0, 0))
        self.piv.location = pos
        clave(self.piv, 'location', f)
        self.capa.hide_render = a != 'entra'
        self.capa.keyframe_insert('hide_render', frame=f)
        brillo(self.FUEGO, (1, 0.45, 0.1), 12 if a == 'entra' else 0, f)
        self.ast.hide_render = a == 'choque' and p > 0.2
        self.ast.keyframe_insert('hide_render', frame=f)
        fl = math.exp(-((p - 0.25) / 0.12) ** 2) if a == 'choque' else 0.0
        k = (0.3 + 6 * suave(p / 0.25)) if a == 'choque' else 0.01      # la bola de luz crece y se queda
        self.flash.scale = (k, k, k)
        clave(self.flash, 'scale', f)
        brillo(self.FLASH, (1, 0.9, 0.7), 60 * fl, f)
        self.nave.location = V(lerp(-4, -1.8, min(1, p * 3)), 0, 0) + pos if a == 'desvia' else V(0, 0, -60)
        clave(self.nave, 'location', f)

    def plano(self, a, p, q, t):
        c = V(*self.piv.location)
        if a == 'viaja':
            return c + V(-3.5, -7, 1.5), c + V(0, 6, 0), 35
        if a in ('entra', 'choque'):
            return V(-9, 14, 4), V(0, 29, -1.5), 35
        if a == 'desvia':
            return c + V(-2, -9, 2), c, 40
        return None
