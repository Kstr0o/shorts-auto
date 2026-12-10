"""Doble helice de ADN: dos cintas de cristal con peldanos de cuatro colores (A, T, C, G) que gira, se abre y muta."""
import bpy, math
from comun import *

PARES = 40
PASO = 0.18          # altura entre peldanos
RADIO = 0.9
GIRO = 0.6           # radianes entre peldanos
COLORES = {'A': (0.95, 0.25, 0.2), 'T': (0.2, 0.55, 1.0), 'C': (0.25, 0.85, 0.35), 'G': (1.0, 0.8, 0.15)}
PAREJA = {'A': 'T', 'T': 'A', 'C': 'G', 'G': 'C'}


class Mecanismo:
    ACCIONES = {
        'general': 'La helice entera girando despacio, en diagonal.',
        'de_cerca': 'Primer plano de unos peldanos: las bases de colores encajando por parejas.',
        'gira': 'Camara que sube en espiral a lo largo de la helice.',
        'se_abre': 'La cremallera se abre: las dos cintas se separan desde abajo (copia, division).',
        'mutacion': 'Un peldano cambia de color y brilla en rojo (un error en el codigo).',
        'lejos': 'La camara se aleja y la helice queda como un hilo brillante.',
    }

    def __init__(self, opc):
        mundo()
        CINTA = mat('cinta', (0.75, 0.85, 1.0), 0.1, 0.08, (0.3, 0.5, 1), 0.6, vidrio=0.6)
        mats = {k: mat('base_' + k, c, 0, 0.25, c, 0.4) for k, c in COLORES.items()}
        self.piv = vacio('adn')
        seq = 'ATCGGATCCTAGCATGCATTAGCCGATCGTAGCTAGGCAT'
        self.lados = [[], []]
        for i in range(PARES):
            a, z = i * GIRO, (i - PARES / 2) * PASO
            b1 = seq[i % len(seq)]
            for lado, base in ((0, b1), (1, PAREJA[b1])):
                ang = a + math.pi * lado
                d = V(math.cos(ang), math.sin(ang), 0)
                piv = vacio(f'lado{lado}_{i}', (0, 0, z))
                piv.parent = self.piv
                nodo = esfera('nodo', 0.11, d * RADIO + V(0, 0, z), CINTA, 24)
                peldano = cil('base', 0.06, RADIO * 0.95, d * RADIO * 0.5 + V(0, 0, z), (0, math.pi / 2, ang), mats[base], 16)
                for o in (nodo, peldano):
                    o.parent = piv
                    o.location -= V(0, 0, z)
                self.lados[lado].append(piv)
        # cintas: tubos por los nodos de cada lado
        for lado in (0, 1):
            pts = [(RADIO * math.cos(i * GIRO + math.pi * lado), RADIO * math.sin(i * GIRO + math.pi * lado), (i - PARES / 2) * PASO)
                   for i in range(PARES)]
            curva(f'cinta{lado}', pts, 0.06, CINTA).parent = self.piv
            self.cintas = getattr(self, 'cintas', []) + [bpy.data.objects[f'cinta{lado}']]
        # el peldano que muta lleva su propio material para poder encenderlo
        self.mut = [o for o in self.lados[0][PARES // 2 + 3].children if o.name.startswith('base')][0]
        self.MUT = self.mut.data.materials[0].copy()
        self.mut.data = self.mut.data.copy()
        poner(self.mut, self.MUT)
        self.mut_color = tuple(self.MUT.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value)[:3]
        self.piv.rotation_euler = (math.radians(-12), math.radians(25), 0)
        estudio((0, 0, 0), 8)
        self.giro = 0.0

    def fotograma(self, b3d, p, t, f):
        a = b3d['accion']
        q = suave(p)
        self.giro += 0.35 / FPS
        self.piv.rotation_euler[2] = self.giro
        clave(self.piv, 'rotation_euler', f)
        # abrir: cada lado se separa hacia fuera, empezando por abajo
        for i in range(PARES):
            abre = suave(q * 2.2 - i / PARES * 1.2) if a == 'se_abre' else 0.0
            for lado in (0, 1):
                ang = i * GIRO + math.pi * lado
                o = self.lados[lado][i]
                o.location = V(math.cos(ang), math.sin(ang), 0) * 0.9 * abre + V(0, 0, (i - PARES / 2) * PASO)
                clave(o, 'location', f)
        for c in self.cintas:
            c.hide_render = a == 'se_abre'
            c.keyframe_insert('hide_render', frame=f)
        mut = a == 'mutacion' and p > 0.3
        brillo(self.MUT, (1, 0.05, 0.05) if mut else self.mut_color, 12 * suave((p - 0.3) / 0.3) if mut else 0.4, f)
        lens = 50
        if a == 'general':
            c, m = lerp(V(-4, -9, 2.5), V(-2.5, -9.5, 1.2), q), V(0, 0, 0)
        elif a == 'de_cerca':
            c, m = lerp(V(1.6, -3.2, 0.9), V(1.0, -2.6, 0.5), q), V(0, 0, 0.4)
            lens = 55
        elif a == 'gira':
            ang = lerp(-0.6, 1.4, q)
            c, m = V(math.sin(ang) * 5, -math.cos(ang) * 5, lerp(-2.5, 2.5, q)), V(0, 0, lerp(-1.5, 1.5, q))
        elif a == 'se_abre':
            c, m = lerp(V(-2, -10, 0.5), V(-1, -9, 0), q), V(0, 0, -0.3)
        elif a == 'mutacion':
            c, m = lerp(V(2.5, -5, 2), V(1.2, -3.4, 1.1), q), V(0, 0, 0.6)
        else:   # lejos
            c, m = lerp(V(-2, -8, 1), V(-6, -24, 4), q), V(0, 0, 0)
        return c, m, lens
