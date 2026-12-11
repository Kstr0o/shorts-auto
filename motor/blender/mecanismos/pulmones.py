"""Pulmones con traquea y bronquios: respiran (se inflan y desinflan), se llenan de humo o se ven los alveolos.
Opcion: "rpm" (respiraciones por minuto, 14)."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'Los dos pulmones con la traquea, respirando despacio.',
        'de_cerca': 'Primer plano de la superficie rosada del pulmon.',
        'gira': 'La camara da media vuelta alrededor.',
        'lejos': 'Se aleja y quedan pequenos en el centro.',
        'respira': 'Inspiracion profunda: se hinchan mucho y vuelven.',
        'jadeo': 'Respiran muy deprisa (correr, ahogo).',
        'humo': 'Se van oscureciendo con manchas grises (tabaco, contaminacion).',
        'alveolos': 'Zoom a un racimo de bolitas (alveolos) donde entra el aire.',
        'aguanta': 'Se quedan hinchados y quietos (aguantar la respiracion).',
    }
    CENTRO = (0, 0, 0.6)
    TAM = 2.4
    GIRO = 0.08

    def construir(self, opc):
        self.rpm = opc.get('rpm', 14)
        self.PIEL = ruido('pulmon', (0.85, 0.42, 0.45), (0.95, 0.62, 0.6), 7, 0, 0.45, bultos=0.3)
        TUBO = mat('traquea', (0.9, 0.78, 0.7), 0, 0.35)
        self.lobs = []
        for s in (-1, 1):
            o = esfera('pulmon', 1.0, (s * 0.95, 0, 0), self.PIEL, 64)
            o.scale = (0.85, 0.65, 1.5)
            bpy.ops.object.transform_apply(location=False, scale=True)
            d = o.modifiers.new('d', 'DISPLACE')
            tx = bpy.data.textures.new('tx', 'CLOUDS')
            tx.noise_scale = 0.6
            d.texture, d.strength = tx, 0.12
            o.parent = self.piv
            piv = vacio('lob', (s * 0.95, 0, 0))
            piv.parent = self.piv
            o.parent = piv
            o.location = (0, 0, 0)
            self.lobs.append(piv)
        cil('traquea', 0.22, 1.4, (0, 0, 2.0), m=TUBO).parent = self.piv
        for z in [1.45 + 0.17 * k for k in range(7)]:
            bpy.ops.mesh.primitive_torus_add(major_radius=0.23, minor_radius=0.035, location=(0, 0, z))
            poner(bpy.context.object, TUBO).parent = self.piv
        for s in (-1, 1):
            curva('bronquio', [(0, 0, 1.4), (s * 0.35, -0.05, 1.15), (s * 0.7, -0.1, 0.8)], 0.15, TUBO).parent = self.piv
        self.HUMO = self.PIEL
        # racimo de alveolos (lejos de la camara general, se ve en su accion)
        random.seed(2)
        AL = mat('alveolo', (0.95, 0.5, 0.55), 0, 0.3, vidrio=0.2)
        for i in range(40):
            d = V(random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1)).normalized() * random.uniform(0.1, 0.45)
            esfera('alv', 0.14, V(8, 0, 0) + d, AL, 24)
        curva('alv_tubo', [(8, 0, 0), (8, 0, 0.8), (8.1, 0, 1.6)], 0.06, AL)

    def animar(self, a, p, t, f):
        rpm = {'jadeo': 45, 'respira': 8, 'aguanta': 0}.get(a, self.rpm)
        self.fase = getattr(self, 'fase', 0.0) + rpm / 60 / FPS
        inf = 0.5 - 0.5 * math.cos(2 * math.pi * self.fase)
        amp = 0.18 if a == 'respira' else 0.09
        k = 1 + (amp if a == 'aguanta' else amp * inf)
        for o in self.lobs:
            o.scale = (k, k, 1 + 0.6 * (k - 1))
            clave(o, 'scale', f)
        b = self.PIEL.node_tree.nodes['Principled BSDF']
        osc = 1 - 0.8 * suave(p) if a == 'humo' else 1.0
        b.inputs['Roughness'].default_value = 0.45 + 0.4 * (1 - osc)
        b.inputs['Roughness'].keyframe_insert('default_value', frame=f)
        cr = [n for n in self.PIEL.node_tree.nodes if n.type == 'VALTORGB'][0]
        for e, base in zip(cr.color_ramp.elements, ((0.85, 0.42, 0.45), (0.95, 0.62, 0.6))):
            e.color = (*[c * osc + 0.08 * (1 - osc) for c in base], 1)
            e.keyframe_insert('color', frame=f) if hasattr(e, 'keyframe_insert') else None

    def plano(self, a, p, q, t):
        if a == 'alveolos':
            return lerp(V(8.6, -2.4, 0.6), V(8.3, -1.6, 0.3), q), V(8, 0, 0.1), 55
        return None
