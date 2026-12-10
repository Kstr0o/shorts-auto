"""Grua torre: mastil de celosia, pluma con carro, contrapeso y cabrestante; sube una carga, la lleva y gira."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, girar_alrededor

ZJ = 8.0          # altura de la pluma
XC = (-3.4, -1.2)  # contrapluma


def celosia(nombre, x0, x1, z0, z1, ancho, m, vert=False):
    """Viga de celosia: 4 largueros y zigzag en las 4 caras (a lo largo de X o de Z)."""
    h = ancho / 2
    n = max(2, int(abs((z1 - z0) if vert else (x1 - x0)) / ancho))
    for i, (a, b) in enumerate(((-h, -h), (-h, h), (h, h), (h, -h))):
        if vert:
            cil(f'{nombre}_l{i}', 0.04, z1 - z0, (a, b, (z0 + z1) / 2), m=m, v=8)
        else:
            cil(f'{nombre}_l{i}', 0.035, x1 - x0, ((x0 + x1) / 2, a, z0 + h + b), rot=(0, math.pi / 2, 0), m=m, v=8)
    caras = ((-h, -h, h, -h), (h, -h, h, h), (h, h, -h, h), (-h, h, -h, -h))
    for i, (a0, b0, a1, b1) in enumerate(caras):
        pts = []
        for k in range(n + 1):
            u = k / n
            s = k % 2
            if vert:
                pts.append((a0 if s else a1, b0 if s else b1, z0 + u * (z1 - z0)))
            else:
                pts.append((x0 + u * (x1 - x0), a0 if s else a1, z0 + h + (b0 if s else b1)))
        curva(f'{nombre}_z{i}', pts, 0.02, m, liso_=False)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La grua torre entera, quieta, con la carga en el suelo.',
        'por_dentro': 'La caseta de la maquinaria se abre: motor y tambor del cable.',
        'sube': 'El tambor enrolla el cable y la carga sube.',
        'carro': 'El carro corre por la pluma y lleva la carga hacia fuera.',
        'gira_grua': 'Toda la parte de arriba gira sobre el mastil.',
        'funciona': 'Sube la carga, la lleva con el carro y gira.',
        'contrapeso': 'Primer plano del contrapeso que equilibra la pluma.',
        'tambor': 'Primer plano del tambor enrollando el cable.',
        'gancho': 'Primer plano del gancho con la carga.',
        'despiece': 'Pluma, contrapeso, caseta y carro se separan.',
        'de_cerca': 'Primer plano de la cabina y la corona de giro.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'mastil_l0': 'el mastil de celosia',
        'pluma_l0': 'la pluma (el brazo largo)',
        'contrapeso': 'el contrapeso de hormigon',
        'carro': 'el carro (corre por la pluma)',
        'gancho': 'el gancho',
        'tambor': 'el tambor del cable (cabrestante)',
        'caseta': 'la caseta de la maquinaria',
        'cabina': 'la cabina del gruista',
        'corona': 'la corona de giro',
        'carga': 'la carga',
    }
    CENTRO = (2.5, 0, 5.0)
    TAM = 6.5

    def construir(self, opc):
        M = self.M
        caja('suelo_g', -12, 14, -10, 12, -0.1, 0, mat('tierra', (0.45, 0.38, 0.3), 0, 0.9))
        caja('zapata_g', -1.2, 1.2, -1.2, 1.2, 0, 0.4, mat('hormigon', (0.6, 0.6, 0.58), 0, 0.85))
        celosia('mastil', 0, 0, 0.4, ZJ - 0.5, 0.9, M['amarillo'], vert=True)
        self.parte_alta = vacio('giro_piv', (0, 0, 0))
        hijos = []
        hijos.append(cil('corona', 0.75, 0.3, (0, 0, ZJ - 0.35), m=M['acero_o']))
        celosia('pluma', 0.4, 9.0, ZJ, ZJ + 0.7, 0.7, M['amarillo'])
        celosia('contrapluma', XC[0], -0.4, ZJ, ZJ + 0.7, 0.7, M['amarillo'])
        hijos += [o for o in bpy.data.objects if o.name.startswith(('pluma_', 'contrapluma_'))]
        hijos.append(cil('torre_punta', 0.12, 2.6, (0, 0, ZJ + 1.3), m=M['amarillo']))
        hijos.append(curva('tirante1', [(0, 0, ZJ + 2.6), (6.5, 0, ZJ + 0.7)], 0.025, M['acero']))
        hijos.append(curva('tirante2', [(0, 0, ZJ + 2.6), (XC[0] + 0.3, 0, ZJ + 0.7)], 0.025, M['acero']))
        self.CP = mat('hormigon_cp', (0.55, 0.55, 0.53), 0, 0.85)
        cp = caja('contrapeso', XC[0] - 0.1, XC[0] + 1.1, -0.5, 0.5, ZJ - 1.4, ZJ + 0.1, self.CP)
        hijos.append(cp)
        cs = caja_hueca('caseta', XC[1] - 1.0, XC[1] + 0.6, -0.55, 0.55, ZJ + 0.7, ZJ + 1.7, 0.05, M['blanco'])
        self.carcasa(cs)
        hijos.append(cs)
        self.tambor = vacio('tambor_piv', (XC[1] - 0.2, 0, ZJ + 1.15))
        tb = cil('tambor', 0.3, 0.7, (0, 0, 0), rot=(math.pi / 2, 0, 0), m=M['acero_o'])
        tb.parent = self.tambor
        for k in range(4):
            r = caja(f'raya{k}', 0.28, 0.32, -0.36, 0.36, -0.03, 0.03, M['amarillo'])
            girar_alrededor(r, 'Y', k * math.pi / 2)
            r.parent = self.tambor
        cil('motor_g', 0.25, 0.5, (XC[1] + 0.25, 0, ZJ + 1.05), rot=(0, math.pi / 2, 0), m=M['azul'])
        hijos += [self.tambor, bpy.data.objects['motor_g']]
        cab = caja('cabina', 0.45, 1.4, -1.25, -0.45, ZJ - 0.9, ZJ + 0.1, M['blanco'])
        vid = caja('cabina_vidrio', 1.38, 1.42, -1.2, -0.5, ZJ - 0.75, ZJ - 0.05, M['vidrio'])
        hijos += [cab, vid]
        self.carro = vacio('carro_piv', (5.0, 0, 0))
        cr = caja('carro', -0.4, 0.4, -0.45, 0.45, ZJ - 0.25, ZJ, M['rojo'])
        cr.parent = self.carro
        self.cable = vacio('cable_piv', (0, 0, ZJ - 0.25))
        self.cable.parent = self.carro
        cil('cable', 0.025, 1.0, (0, 0, -0.5), m=M['acero']).parent = self.cable
        self.gancho = vacio('gancho_piv', (0, 0, 2))
        self.gancho.parent = self.carro
        caja('aparejo', -0.22, 0.22, -0.15, 0.15, 0, 0.35, M['amarillo']).parent = self.gancho
        gh = curva('gancho', [(0, 0, 0), (0, 0, -0.3), (0.12, 0, -0.42), (0.2, 0, -0.3)], 0.04, M['acero_o'], liso_=False)
        gh.parent = self.gancho
        for s in (-1, 1):
            curva(f'eslinga{s}', [(0, 0, -0.35), (s * 0.55, 0, -1.25)], 0.015, M['negro'], liso_=False).parent = self.gancho
        carga = caja('carga', -0.65, 0.65, -0.5, 0.5, -1.95, -1.25, mat('palet', (0.75, 0.5, 0.25), 0, 0.7))
        carga.parent = self.gancho
        hijos.append(self.carro)
        for o in hijos:
            o.parent = self.parte_alta
        for o, d in ((cp, (-1.5, 0, 0)), (cs, (0, -1.6, 0.8)), (self.carro, (0, -1.6, 0)),
                     (bpy.data.objects['pluma_l0'], (0, 0, 1.5))):
            self.separa(o, d)
        for o in bpy.data.objects:
            if o.name.startswith('pluma_') and o.name != 'pluma_l0':
                self.separa(o, (0, 0, 1.5))

    def animar(self, a, p, t, f):
        x, L, g = 5.0, ZJ - 0.25 - 1.95, 0.0          # carro, largo de cable (carga en el suelo), giro
        if a in ('sube', 'tambor', 'gancho'):
            L = lerp(ZJ - 2.2, 2.5, suave(p * 1.2))
        elif a == 'carro':
            L, x = 2.5, lerp(3.0, 8.0, suave(p * 1.2))
        elif a == 'gira_grua':
            L, g = 2.5, lerp(0, 1.6, suave(p))
        elif a == 'funciona':
            L = lerp(ZJ - 2.2, 2.5, suave(p * 3))
            x = lerp(5.0, 8.0, suave(p * 3 - 1))
            g = lerp(0, 1.2, suave(p * 3 - 2))
        elif a in ('por_dentro', 'de_cerca', 'contrapeso'):
            L = 2.5 + math.sin(t) * 0.4
        self.carro.location = (x, 0, 0)
        clave(self.carro, 'location', f)
        self.cable.scale = (1, 1, L)
        clave(self.cable, 'scale', f)
        self.gancho.location = (0, 0, ZJ - 0.25 - L)
        clave(self.gancho, 'location', f)
        self.parte_alta.rotation_euler = (0, 0, g)
        clave(self.parte_alta, 'rotation_euler', f)
        self.tambor.rotation_euler = (0, -L * 3.2, 0)
        clave(self.tambor, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a == 'tambor' or a == 'por_dentro':
            return lerp(V(-0.2, -4.4, ZJ + 2.4), V(-0.4, -3.8, ZJ + 2.1), q), V(XC[1] - 0.2, 0, ZJ + 1.1), 40
        if a == 'contrapeso':
            return lerp(V(1.5, -9.0, ZJ + 2.5), V(1.0, -8.2, ZJ + 2.1), q), V(XC[0] + 0.8, 0, ZJ - 0.3), 40
        if a == 'gancho':
            z = ZJ - 0.25 - lerp(ZJ - 2.2, 2.5, suave(p * 1.2))
            return V(3.0, -5.5, z + 1.0), V(5.0, 0, z - 0.8), 40
        if a == 'de_cerca':
            return lerp(V(4.6, -8.4, ZJ + 1.6), V(4.0, -7.6, ZJ + 1.3), q), V(0.6, 0, ZJ - 0.3), 40
        if a == 'carro':
            return lerp(V(2.0, -12, ZJ - 1.0), V(3.0, -11, ZJ - 1.5), q), V(5.5, 0, ZJ - 2.0), 40
        return None
