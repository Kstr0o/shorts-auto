"""Diamante tallado gigante que gira y refracta la luz en arcoiris; tambien se ve como sale del carbon a presion."""
import bpy, bmesh, math
from comun import *
from mecanismos._base import Base


def gema(nombre, m, n=16):
    bm = bmesh.new()
    mesa = [bm.verts.new((0.55 * math.cos(2 * math.pi * k / n), 0.55 * math.sin(2 * math.pi * k / n), 0.35)) for k in range(n)]
    cint = [bm.verts.new((1.0 * math.cos(2 * math.pi * (k + 0.5) / n), 1.0 * math.sin(2 * math.pi * (k + 0.5) / n), 0.0)) for k in range(n)]
    punta = bm.verts.new((0, 0, -1.05))
    bm.faces.new(mesa)
    for k in range(n):
        bm.faces.new((mesa[k], cint[k], mesa[(k + 1) % n]))
        bm.faces.new((cint[k], cint[(k + 1) % n], mesa[(k + 1) % n]))
        bm.faces.new((cint[k], punta, cint[(k + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return malla(nombre, bm, m)


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El diamante girando y brillando.',
        'de_cerca': 'Primer plano de las caras talladas.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja.',
        'arcoiris': 'Rayos de luz de colores salen del diamante.',
        'carbon': 'Un trozo de carbon negro se aprieta y se convierte en diamante.',
        'cae': 'El diamante cae y se clava de punta en la mesa.',
    }
    CENTRO = (0, 0, 1.2)
    TAM = 1.5
    GIRO = 0.4

    def construir(self, opc):
        CRIST = mat('diamante', (1, 1, 1), 0, 0.0, vidrio=1.0)
        b = CRIST.node_tree.nodes['Principled BSDF']
        b.inputs['IOR'].default_value = 2.42
        if 'Dispersion' in b.inputs:
            b.inputs['Dispersion'].default_value = 0.6
        CARBON = ruido('carbon', (0.02, 0.02, 0.02), (0.08, 0.08, 0.08), 6, 0.2, 0.7, bultos=1.0)
        caja('mesa', -8, 8, -8, 8, -0.1, 0, mat('terciopelo', (0.05, 0.02, 0.08), 0, 0.9))
        self.gema = gema('gema', CRIST)
        self.gema.parent = self.piv
        self.piv.location = (0, 0, 1.2)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0)
        self.carbon = bpy.context.object
        d = self.carbon.modifiers.new('d', 'DISPLACE')
        tx = bpy.data.textures.new('t', 'CLOUDS')
        d.texture, d.strength = tx, 0.4
        poner(self.carbon, CARBON).parent = self.piv
        self.rayos = []
        for k, col in enumerate(((1, 0.2, 0.2), (1, 0.6, 0.1), (1, 1, 0.2), (0.2, 1, 0.3), (0.2, 0.5, 1), (0.6, 0.2, 1))):
            m = mat(f'rayo{k}', col, 0, 0.5, col, 0, alfa=0.6)
            r = cil('rayo', 0.03, 3, (0, 0, 1.5), m=m, v=8)
            r.rotation_euler = (math.radians(70), 0, k * 1.05)
            r.parent = self.piv
            self.rayos.append(m)
        luz('foco', 'SPOT', (0, -1, 6), 3000, (1, 1, 1), mira=(0, 0, 1.2)).data.spot_size = 0.5

    def animar(self, a, p, t, f):
        q = suave(p)
        conv = q if a == 'carbon' else 1.0
        self.carbon.scale = (max(0.01, (1 - conv) * 1.1),) * 3
        self.gema.scale = (max(0.01, conv),) * 3
        clave(self.carbon, 'scale', f)
        clave(self.gema, 'scale', f)
        for m in self.rayos:
            col = tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3]
            brillo(m, col, 15 * q if a == 'arcoiris' else 0, f)
        self.piv.location = (0, 0, lerp(4, 1.05, q ** 2)) if a == 'cae' else (0, 0, 1.2)
        self.piv.rotation_euler[0] = math.pi if a == 'cae' else 0
        clave(self.piv, 'location', f)
        clave(self.piv, 'rotation_euler', f, 0)
