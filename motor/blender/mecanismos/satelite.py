"""Satelite con paneles solares dorados y antena girando alrededor de la Tierra; despliega paneles, manda senal y cae."""
import bpy, math
from comun import *
from mecanismos._base import Base
from mecanismos.planeta import Mecanismo as Planeta


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El satelite con sus paneles y la Tierra debajo.',
        'de_cerca': 'Primer plano del cuerpo dorado y la antena.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja: la Tierra entera con el satelite en orbita.',
        'paneles': 'Los paneles solares se despliegan.',
        'senal': 'La antena manda ondas de luz hacia la Tierra.',
        'orbita': 'El satelite da vueltas alrededor del planeta (vista lejana).',
        'cae': 'El satelite pierde altura y se quema al entrar en la atmosfera.',
    }
    TAM = 1.8
    GIRO = 0.1
    FONDO = False

    def construir(self, opc):
        estrellas()
        ORO = mat('oro', (1.0, 0.72, 0.25), 1, 0.25)
        PANEL = mat('panel', (0.04, 0.08, 0.25), 0.6, 0.15)
        METAL = mat('metal', (0.8, 0.8, 0.82), 1, 0.2)
        self.ONDA = mat('onda', (0.4, 0.9, 1), 0, 0.3, (0.3, 0.9, 1), 0)
        biselar(caja('cuerpo', -0.5, 0.5, -0.5, 0.5, -0.6, 0.6, ORO), 0.04).parent = self.piv
        self.paneles = []
        for s in (-1, 1):
            pv = vacio('brazo', (s * 0.5, 0, 0))
            pv.parent = self.piv
            barra = cil('barra', 0.03, 0.6, (0, 0, 0), (0, math.pi / 2, 0), METAL)
            barra.location = (s * 0.3, 0, 0)
            barra.parent = pv
            pn = caja('panel', -0.9, 0.9, -0.02, 0.02, -0.5, 0.5, PANEL)
            pn.location = (s * 1.5, 0, 0)
            pn.parent = pv
            self.paneles.append((pv, s))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, location=(0, 0, 0))
        plato = bpy.context.object
        for v in plato.data.vertices:
            v.co.z = min(v.co.z, -0.2)
        poner(liso(plato), METAL)
        plato.location = (0, -0.4, 0.75)
        plato.rotation_euler = (math.radians(-60), 0, 0)
        plato.parent = self.piv
        # la Tierra de abajo con los materiales del planeta de siempre (oceanos, continentes, nubes y atmosfera)
        # (hechas al tamano del planeta, radio 2, y escaladas x15: sus texturas van en coordenadas del objeto)
        self.tierra = esfera('tierra', 2.0, (0, 0, -40), Planeta._mat_tierra(None, {}), 128)
        capas = [self.tierra, esfera('nubes', 2.0 * 1.012, (0, 0, -40), Planeta._mat_nubes(None), 128),
                 esfera('atm', 2.0 * 1.045, (0, 0, -40), Planeta._mat_atmos(None), 96)]
        for o in capas:
            o.scale = (15, 15, 15)
        self.ondas = []
        for k in range(4):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.02, location=(0, 0, -50))
            self.ondas.append(poner(bpy.context.object, self.ONDA))
        self.FUEGO = mat('fuego', (0.5, 0.1, 0.01), 0, 0.5, (1, 0.45, 0.1), 0, alfa=0.45)
        self.fuego = esfera('fuego', 1.2, (0, 0, 1.4), self.FUEGO, 24)   # estela encima: el satelite cae y se sigue viendo
        self.fuego.scale = (0.6, 0.6, 1.8)
        self.fuego.parent = self.piv
        luz('sol', 'SUN', (0, 0, 0), 4.5, (1, 0.96, 0.9), mira=(0.6, 0.8, -0.4))

    def animar(self, a, p, t, f):
        q = suave(p)
        ab = q if a == 'paneles' else 1.0
        for pv, s in self.paneles:
            pv.scale = (max(0.05, ab), 1, 1)
            clave(pv, 'scale', f)
        if a == 'orbita':
            ang = t * 0.5
            self.piv.location = (43 * math.sin(ang), 0, -40 + 43 * math.cos(ang))
        elif a == 'cae':
            self.piv.location = (0, 3 * q, -2.4 * q * q)
        else:
            self.piv.location = (0, 0, 0)
        clave(self.piv, 'location', f)
        brillo(self.FUEGO, (1, 0.3, 0.04), 0.9 * q if a == 'cae' else 0, f)
        self.fuego.hide_render = a != 'cae' or p < 0.3
        self.fuego.keyframe_insert('hide_render', frame=f)
        brillo(self.ONDA, (0.3, 0.9, 1), 8 if a == 'senal' else 0, f)
        for i, o in enumerate(self.ondas):
            u = (t * 0.8 + i / 4) % 1.0
            o.location = (0, -0.4, 0.5 - u * 3.5) if a == 'senal' else (0, 0, -50)
            o.scale = (1 + u * 2,) * 3
            clave(o, 'location', f)
            clave(o, 'scale', f)

    def plano(self, a, p, q, t):
        if a == 'orbita':
            return V(-20, -90, 10), V(0, 0, -40), 35
        if a == 'lejos':
            return lerp(V(-2, -7, 1.5), V(-10, -80, 8), q), V(0, 0, -14 * q), 35
        if a == 'senal':
            return lerp(V(-3, -5, 0.2), V(-2.5, -4.5, -0.3), q), V(0, 0, -1.2), 40
        return None
