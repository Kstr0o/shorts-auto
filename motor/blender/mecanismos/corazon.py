"""Corazon humano brillante (estilo anatomico simplificado): late, se acelera, se para, y la sangre corre por la aorta.
Opcion del mecanismo: "lpm" (latidos por minuto de base, 70)."""
import bpy, math
from comun import *


class Mecanismo:
    ACCIONES = {
        'late': 'El corazon latiendo tranquilo, de tres cuartos, con las arterias encima.',
        'rapido': 'Late muy deprisa (susto, ejercicio, cafe); la camara tiembla un poco.',
        'parado': 'Se queda quieto y se apaga el brillo (paro, sin latido).',
        'de_cerca': 'Primer plano de la superficie con las venas que palpitan.',
        'sangre': 'Bolitas rojas de sangre saliendo por la aorta y dando la vuelta.',
        'electro': 'Una chispa azul recorre el corazon de arriba abajo en cada latido (la senal electrica).',
        'lejos': 'La camara se aleja y el corazon queda pequeno, latiendo solo en el fondo.',
    }

    def __init__(self, opc):
        mundo()
        self.lpm = opc.get('lpm', 70)
        self.PIEL = ruido('musculo', (0.22, 0.01, 0.02), (0.5, 0.04, 0.04), 6, 0, 0.35, bultos=0.25)
        VENA = mat('vena', (0.04, 0.08, 0.4), 0, 0.3)
        ARTERIA = mat('arteria', (0.55, 0.04, 0.03), 0, 0.3)
        self.ROJA = mat('sangre', (0.7, 0.02, 0.02), 0, 0.2, (1, 0.05, 0.03), 1.5)
        self.CHISPA = mat('chispa', (0.5, 0.8, 1), 0, 0.2, (0.4, 0.8, 1), 0)
        self.piv = vacio('corazon')
        # cuerpo: dos bolas arriba y una punta abajo, fundidas con remesh
        partes = [esfera('a', 0.95, (-0.45, 0, 0.35)), esfera('b', 0.9, (0.5, 0, 0.3)),
                  esfera('c', 0.85, (0.05, 0, -0.55))]
        bpy.ops.mesh.primitive_cone_add(radius1=0.9, depth=1.4, location=(0.1, 0, -1.0), rotation=(math.pi, 0, 0.2))
        partes.append(bpy.context.object)
        for o in partes[1:]:
            md = partes[0].modifiers.new('u', 'BOOLEAN')
            md.operation, md.object, md.solver = 'UNION', o, 'EXACT'
        bpy.context.view_layer.objects.active = partes[0]
        for md in list(partes[0].modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
        for o in partes[1:]:
            bpy.data.objects.remove(o)
        cuerpo = partes[0]
        rm = cuerpo.modifiers.new('rm', 'REMESH')
        rm.mode, rm.voxel_size = 'VOXEL', 0.08
        bpy.ops.object.modifier_apply(modifier='rm')
        sm = cuerpo.modifiers.new('sm', 'SMOOTH')
        sm.iterations, sm.factor = 12, 0.8
        bpy.ops.object.modifier_apply(modifier='sm')
        liso(poner(cuerpo, self.PIEL))
        cuerpo.rotation_euler = (0, math.radians(-18), 0)
        cuerpo.parent = self.piv
        self.cuerpo = cuerpo
        # aorta (arco), pulmonar y cava
        self.aorta = curva('aorta', [(0.1, 0, 0.9), (0.1, 0.1, 1.8), (-0.6, 0.2, 2.2), (-1.2, 0.3, 1.6), (-1.25, 0.4, 0.6)], 0.28, ARTERIA)
        curva('pulmonar', [(-0.3, -0.3, 0.8), (-0.4, -0.35, 1.5), (0.6, -0.1, 1.9), (1.2, 0.1, 1.7)], 0.22, VENA)
        curva('cava', [(0.9, 0.2, 0.7), (1.0, 0.3, 1.6), (1.0, 0.35, 2.4)], 0.2, VENA)
        for o in ('aorta', 'pulmonar', 'cava'):
            bpy.data.objects[o].parent = self.piv
        # venas de la superficie (coronarias)
        for k, pts in enumerate(([(-0.2, -0.85, 0.6), (-0.1, -0.95, 0.0), (0.1, -0.8, -0.8), (0.15, -0.4, -1.5)],
                                 [(0.4, -0.8, 0.5), (0.7, -0.7, -0.2), (0.6, -0.5, -0.9)])):
            v = curva(f'coronaria{k}', pts, 0.045, VENA)
            sw = v.modifiers.new('pegar', 'SHRINKWRAP')      # pegada a la superficie del corazon
            sw.target, sw.offset = cuerpo, 0.03
            v.parent = self.piv
        # gotas de sangre que recorren la aorta
        self.gotas = [esfera(f'gota{i}', 0.13, (0, 0, -50), self.ROJA, 16) for i in range(20)]
        self.chispa = esfera('chispa', 0.12, (0, -0.9, 1), self.CHISPA, 16)
        self.luz_chispa = luz('luz_chispa', 'POINT', (0, -1, 0), 0, (0.4, 0.8, 1))
        estudio((0, 0, 0.3), 7)
        self.fase = 0.0
        self.ruta = [V(0.1, 0, 0.9), V(0.1, 0.1, 1.8), V(-0.6, 0.2, 2.2), V(-1.2, 0.3, 1.6), V(-1.25, 0.4, 0.6), V(-1.25, 0.4, -1.5)]

    def _en_ruta(self, u):
        u = max(0.0, min(0.999, u)) * (len(self.ruta) - 1)
        i = int(u)
        return lerp(self.ruta[i], self.ruta[i + 1], u - i)

    def fotograma(self, b3d, p, t, f):
        a = b3d['accion']
        q = suave(p)
        lpm = {'rapido': 160, 'parado': 0}.get(a, self.lpm)
        self.fase += lpm / 60 / FPS
        x = self.fase % 1.0
        latido = math.exp(-((x - 0.1) / 0.06) ** 2) + 0.6 * math.exp(-((x - 0.3) / 0.07) ** 2)
        k = 1 + 0.07 * latido
        self.cuerpo.scale = (k, k, 1 + 0.05 * latido)
        clave(self.cuerpo, 'scale', f)
        self.piv.rotation_euler = (0, 0, 0.25 * math.sin(t * 0.3))
        clave(self.piv, 'rotation_euler', f)
        brillo(self.PIEL, (1, 0.1, 0.08), 0.0 if a == 'parado' else 0.15 * latido, f)
        for i, g in enumerate(self.gotas):
            if a == 'sangre':
                g.location = self._en_ruta(((self.fase * 0.5 + i / len(self.gotas)) % 1.0))
            else:
                g.location = (0, 0, -50)
            clave(g, 'location', f)
        on = a == 'electro'
        self.chispa.location = lerp(V(-0.4, -0.95, 0.9), V(0.15, -0.6, -1.4), x) if on else V(0, 0, -50)
        brillo(self.CHISPA, (0.4, 0.8, 1), 40 if on else 0, f)
        self.luz_chispa.location = self.chispa.location + V(0, -0.3, 0)
        self.luz_chispa.data.energy = 60 if on else 0
        clave(self.chispa, 'location', f)
        clave(self.luz_chispa, 'location', f)
        self.luz_chispa.data.keyframe_insert('energy', frame=f)
        lens = 50
        if a in ('late', 'electro', 'parado'):
            c, m = lerp(V(-3.5, -9, 2.0), V(-2.2, -8.5, 1.4), q), V(0, 0, 0.5)
        elif a == 'rapido':
            temb = V(math.sin(t * 37), 0, math.cos(t * 41)) * 0.05
            c, m = lerp(V(3, -8, 1.0), V(2, -7.5, 0.8), q) + temb, V(0, 0, 0.5)
        elif a == 'de_cerca':
            c, m = lerp(V(0.9, -2.6, 0.3), V(0.5, -2.2, -0.1), q), V(0.2, -0.6, -0.2)
            lens = 60
        elif a == 'sangre':
            c, m = lerp(V(-6.5, -5, 2.8), V(-5.5, -6.5, 2.0), q), V(-0.6, 0.2, 0.8)
        else:   # lejos
            c, m = lerp(V(-1.5, -7, 1.0), V(-3, -16, 2.5), q), V(0, 0, 0.2)
        return c, m, lens
