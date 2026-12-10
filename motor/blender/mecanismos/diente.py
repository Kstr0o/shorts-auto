"""Muela por dentro: esmalte, dentina, pulpa roja con nervio y raices metidas en la encia. Puede picarse (caries) o brillar."""
import bpy, math
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'La muela de tres cuartos sobre la encia.',
        'de_cerca': 'Primer plano de la corona blanca.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja.',
        'corte': 'La muela se abre por la mitad y se ven las capas y el nervio rojo.',
        'caries': 'Aparece una mancha negra que crece en la corona.',
        'dolor': 'El nervio brilla rojo y late (dolor de muelas).',
        'brilla': 'La muela limpia y reluciente, con un destello.',
    }
    CENTRO = (0, 0, 0.6)
    TAM = 1.5
    GIRO = 0.2

    def construir(self, opc):
        ESMALTE = mat('esmalte', (0.95, 0.93, 0.86), 0, 0.15)
        DENTINA = mat('dentina', (0.9, 0.8, 0.55), 0, 0.4)
        self.PULPA = mat('pulpa', (0.7, 0.08, 0.08), 0, 0.4, (1, 0.1, 0.05), 0)
        ENCIA = ruido('encia', (0.75, 0.3, 0.35), (0.85, 0.42, 0.45), 6, 0, 0.35, bultos=0.2)
        self.CARIES = mat('caries', (0.04, 0.03, 0.02), 0, 0.8)
        self.mitades = []
        for s in (-1, 1):
            m = vacio('mitad')
            m.parent = self.piv
            corona = esfera('corona', 0.85, (0, 0, 1.0), ESMALTE, 64)
            corona.scale = (1, 0.9, 0.75)
            for k in range(4):
                esfera('cuspide', 0.32, (0.35 * math.cos(k * 1.57 + 0.78), 0.32 * math.sin(k * 1.57 + 0.78), 1.5), ESMALTE, 32).parent = m
            corona.parent = m
            for k, x in enumerate((-0.38, 0.38)):
                bpy.ops.mesh.primitive_cone_add(radius1=0.18, radius2=0.33, depth=1.5, location=(x, 0, 0.0))
                liso(poner(bpy.context.object, DENTINA)).parent = m
            esfera('dentina_in', 0.6, (0, 0, 1.0), DENTINA, 48).parent = m
            pul = esfera('pulpa', 0.3, (0, 0, 0.95), self.PULPA, 32)
            pul.scale = (1, 0.8, 1.2)
            pul.parent = m
            for x in (-0.33, 0.33):
                curva('nervio', [(x * 0.3, 0, 0.8), (x, 0, 0.2), (x, 0, -0.7)], 0.06, self.PULPA).parent = m
            # corte: un bloque del lado contrario recorta cada pieza de esta mitad
            cortador = caja('c', -2, 2, -2 if s > 0 else 0, 0 if s > 0 else 2, -2, 3)
            cortador.parent = m
            for o in m.children:
                if o.type == 'MESH' and o is not cortador:
                    md = o.modifiers.new('corte', 'BOOLEAN')
                    md.operation, md.object = 'DIFFERENCE', cortador
            cortador.hide_render = True
            self.mitades.append((m, s))
        e = cil('encia', 1.5, 0.9, (0, 0, -0.35), m=ENCIA)
        biselar(e, 0.3, 4)
        self.mancha = esfera('mancha', 0.3, (0.25, -0.55, 1.35), self.CARIES, 32)
        self.mancha.parent = self.piv
        self.destello = esfera('destello', 0.06, (-0.5, -0.7, 1.4), mat('dest', (1, 1, 1), 0, 0.2, (1, 1, 1), 0), 16)
        self.DEST = self.destello.data.materials[0]

    def animar(self, a, p, t, f):
        q = suave(p)
        ab = q if a == 'corte' else 0.0
        for m, s in self.mitades:
            m.location = (0, s * 0.9 * ab, 0)
            clave(m, 'location', f)
        k = lerp(0.05, 1.0, q) if a == 'caries' else 0.01
        self.mancha.scale = (k, k * 0.5, k * 0.6)
        clave(self.mancha, 'scale', f)
        late = 0.5 + 0.5 * math.sin(t * 8)
        brillo(self.PULPA, (1, 0.1, 0.05), 6 * late if a == 'dolor' else (0.5 if a == 'corte' else 0), f)
        brillo(self.DEST, (1, 1, 1), 200 * math.sin(math.pi * q) if a == 'brilla' else 0, f)

    def plano(self, a, p, q, t):
        if a == 'corte':
            return lerp(V(3.8, -4.2, 1.5), V(4.2, -2.8, 1.0), q), V(0, 0, 0.6), 45
        if a == 'caries':
            return lerp(V(0.8, -2.8, 2.4), V(0.5, -2.1, 1.9), q), V(0.2, -0.4, 1.2), 55
        return None
