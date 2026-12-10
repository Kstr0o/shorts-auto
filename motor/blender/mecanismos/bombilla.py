"""Bombilla de filamento de cristal: casquillo de rosca, varillas y filamento en espiral que se enciende (y se funde)."""
import bpy, bmesh, math
from comun import *

Z_FIL = 1.55     # altura del filamento


class Mecanismo:
    ACCIONES = {
        'apagada': 'La bombilla apagada girando despacio sobre el fondo del canal.',
        'enciende': 'El filamento pasa de rojo apagado a blanco y la bombilla ilumina todo.',
        'filamento': 'Primer plano del filamento encendido: la espiral brillando dentro del cristal.',
        'calor': 'Filamento al rojo, brillo naranja que late (calor, resistencia).',
        'se_funde': 'Destello fuerte, el filamento se parte y la bombilla se apaga.',
        'rota': 'La bombilla fundida y apagada, con el filamento partido (despues de se_funde).',
    }

    # piezas a las que puede apuntar un rotulo "llamada" (nombre del objeto en Blender: que es)
    PIEZAS = {
        'fil': 'el filamento de tungsteno (la espiral)',
        'cristal': 'la ampolla de cristal (sin aire dentro)',
        'varilla': 'las varillas que llevan la corriente al filamento',
        'rosca': 'el casquillo de rosca',
        'contacto': 'el contacto de abajo, por donde entra la corriente',
    }

    def __init__(self, opc):
        mundo()
        VIDRIO = mat('vidrio', (0.95, 0.97, 1.0), 0, 0.03, vidrio=1.0, alfa=0.22)
        ALU = mat('aluminio', (0.8, 0.8, 0.82), 1, 0.3)
        NEGRO = mat('negro', (0.02, 0.02, 0.02), 0, 0.5)
        COBRE = mat('cobre', (0.75, 0.42, 0.25), 1, 0.25)
        self.FIL = mat('filamento', (0.1, 0.08, 0.05), 1, 0.4, (1, 0.5, 0.15), 0)
        self.pivote = vacio('pivote')
        # cristal: perfil de bombilla girado (lathe)
        perfil = [(0.42, 0.55), (0.45, 0.75), (0.62, 1.05), (0.88, 1.4), (0.98, 1.7), (0.95, 2.0), (0.8, 2.3), (0.5, 2.52), (0.0, 2.6)]
        bm = bmesh.new()
        prev = None
        anillos = []
        for rr, z in perfil:
            anillo = [bm.verts.new((rr * math.cos(2 * math.pi * k / 64), rr * math.sin(2 * math.pi * k / 64), z)) for k in range(64)]
            anillos.append(anillo)
        for a, b in zip(anillos, anillos[1:]):
            for k in range(64):
                bm.faces.new((a[k], a[(k + 1) % 64], b[(k + 1) % 64], b[k]))
        md = bmesh.ops.solidify if hasattr(bmesh.ops, 'solidify') else None
        if md:
            md(bm, geom=bm.faces[:], thickness=0.02)
        cristal = liso(malla('cristal', bm, VIDRIO))
        cristal.parent = self.pivote
        # casquillo de rosca
        for i in range(7):
            cil('rosca', 0.45 if i % 2 == 0 else 0.42, 0.08, (0, 0, 0.5 - i * 0.075), m=ALU, v=64).parent = self.pivote
        cil('aislante', 0.3, 0.1, (0, 0, -0.03), m=NEGRO).parent = self.pivote
        cil('contacto', 0.12, 0.06, (0, 0, -0.1), m=COBRE).parent = self.pivote
        # pie de vidrio y varillas
        cil('pie', 0.08, 0.4, (0, 0, 0.75), m=VIDRIO).parent = self.pivote
        for x in (-0.28, 0.28):
            cu = bpy.data.curves.new('varilla', 'CURVE')
            cu.dimensions = '3D'
            sp = cu.splines.new('POLY')
            sp.points.add(2)
            for j, co in enumerate(((x * 0.3, 0, 1.0), (x, 0, 1.25), (x, 0, Z_FIL))):
                sp.points[j].co = (*co, 1)
            cu.bevel_depth = 0.012
            o = enlazar(bpy.data.objects.new('varilla', cu))
            o.data.materials.append(COBRE)
            o.parent = self.pivote
        # filamento: espiral entre las varillas, en dos mitades (para partirlo)
        self.mitades = []
        for lado in (-1, 1):
            cu = bpy.data.curves.new('fil', 'CURVE')
            cu.dimensions = '3D'
            sp = cu.splines.new('POLY')
            pts = 120
            sp.points.add(pts - 1)
            for j in range(pts):
                u = j / (pts - 1)
                x = lado * 0.28 * (1 - u) + lado * 0.004
                a = u * 14 * math.pi
                sp.points[j].co = (x, 0.035 * math.cos(a), Z_FIL + 0.035 * math.sin(a), 1)
            cu.bevel_depth = 0.008
            o = enlazar(bpy.data.objects.new('fil', cu))
            o.data.materials.append(self.FIL)
            o.parent = self.pivote
            self.mitades.append(o)
        self.luz = luz('luz_fil', 'POINT', (0, 0, Z_FIL), 0, (1, 0.7, 0.4))
        self.luz.data.shadow_soft_size = 0.05
        self.luz.parent = self.pivote
        estudio((0, 0, 1.2), 7)
        self.giro = 0.0

    def fotograma(self, b3d, p, t, f):
        a = b3d['accion']
        q = suave(p)
        self.giro += 0.25 / FPS
        self.pivote.rotation_euler = (0, 0, self.giro)
        clave(self.pivote, 'rotation_euler', f)
        fuerza, color, rota = 0.0, (1, 0.5, 0.15), False
        if a == 'enciende':
            k = suave((p - 0.15) / 0.5)
            fuerza, color = 60 * k, (1, 0.45 + 0.4 * k, 0.15 + 0.55 * k)
        elif a == 'filamento':
            fuerza, color = 60, (1, 0.85, 0.7)
        elif a == 'calor':
            fuerza, color = 14 + 6 * math.sin(t * 6), (1, 0.32, 0.06)
        elif a == 'se_funde':
            if p < 0.35:
                fuerza, color = 60, (1, 0.85, 0.7)
            elif p < 0.45:
                fuerza, color = 300, (1, 0.95, 0.9)
            else:
                rota = True
        elif a == 'rota':
            rota = True
        brillo(self.FIL, color, fuerza, f)
        self.luz.data.energy = fuerza * 4
        self.luz.data.color = color
        self.luz.data.keyframe_insert('energy', frame=f)
        self.luz.data.keyframe_insert('color', frame=f)
        for lado, o in zip((-1, 1), self.mitades):
            o.location = (lado * 0.05 if rota else 0, 0, -0.07 if rota else 0)
            clave(o, 'location', f)
        lens = 50
        if a in ('apagada', 'rota'):
            c, m = lerp(V(-2, -7, 2.4), V(-1, -6.4, 1.8), q), V(0, 0, 1.25)
        elif a == 'enciende':
            c, m = lerp(V(1.5, -6.5, 1.6), V(0.8, -5.6, 1.5), q), V(0, 0, 1.3)
        elif a == 'filamento':
            c, m = lerp(V(0.6, -2.6, Z_FIL + 0.3), V(0.3, -2.1, Z_FIL + 0.1), q), V(0, 0, Z_FIL)
            lens = 70
        elif a == 'calor':
            c, m = lerp(V(-1.2, -3.2, Z_FIL), V(-0.6, -2.8, Z_FIL + 0.2), q), V(0, 0, Z_FIL)
            lens = 60
        else:   # se_funde
            c, m = lerp(V(0.4, -3.0, Z_FIL + 0.2), V(0.2, -3.6, Z_FIL), q), V(0, 0, Z_FIL)
            lens = 60
        return c, m, lens
