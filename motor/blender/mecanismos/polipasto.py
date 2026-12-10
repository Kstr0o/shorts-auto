"""Polipasto: dos bloques de poleas y una cuerda con 4 tramos; tiras 4 metros y la carga sube 1, con la cuarta parte de fuerza."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, anillo, cono

ZT = 6.0                                  # eje de las poleas de arriba
R = 0.15                                  # radio de las poleas
XS = (-0.45, -0.15, 0.15, 0.45, 0.75)     # tramos de cuerda (el ultimo es el que se tira)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El polipasto colgado de una viga con un bloque pesado abajo.',
        'por_dentro': 'Las cajas de las poleas se abren: dos poleas arriba y dos abajo.',
        'tira': 'Se tira de la cuerda: la mano baja mucho y la carga sube poco.',
        'tramos': 'Los 4 tramos que sujetan la carga se iluminan: cada uno aguanta un cuarto.',
        'fuerza': 'Flechas: la carga pesa 4 y la mano solo tira con 1.',
        'funciona': 'Tirones seguidos: la carga sube hasta arriba.',
        'poleas': 'Primer plano de las poleas girando.',
        'despiece': 'Los bloques de poleas y la carga se separan.',
        'de_cerca': 'Primer plano del bloque de abajo con el gancho.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'bloque_arriba': 'el bloque fijo (cuelga de la viga)',
        'bloque_abajo': 'el bloque movil (sube con la carga)',
        'polea_a0': 'una polea',
        'tramo1': 'un tramo de cuerda (aguanta un cuarto)',
        'tramo_tiro': 'el tramo del que se tira',
        'carga_p': 'la carga',
        'viga_p': 'la viga',
        'mango_p': 'el tirador',
    }
    CENTRO = (0.15, 0, 3.4)
    TAM = 3.0

    def construir(self, opc):
        M = self.M
        caja('viga_p', -2.5, 2.5, -0.3, 0.3, ZT + 0.75, ZT + 1.15, M['amarillo'])
        caja('suelo_p', -6, 6, -6, 6, -0.1, 0, mat('suelo_pp', (0.5, 0.5, 0.52), 0, 0.8))
        cil('enganche', 0.04, 0.4, (0.15, 0, ZT + 0.55), m=M['acero'])
        self.carcasa(caja_hueca('bloque_arriba', -0.55, 0.85, -0.16, 0.16, ZT - 0.25, ZT + 0.35, 0.04, M['rojo']))
        self.CU = mat('cuerda', (0.85, 0.75, 0.45), 0, 0.8, (1, 0.8, 0.3), 0.0)
        self.poleas = []
        for k, x in enumerate((0.0, 0.6)):
            pa = vacio(f'polea_a{k}_piv', (x, 0, ZT))
            cil(f'polea_a{k}', R, 0.1, (0, 0, 0), rot=(math.pi / 2, 0, 0), m=M['acero_o']).parent = pa
            caja(f'radio_a{k}', -R * 0.9, R * 0.9, -0.06, 0.06, -0.02, 0.02, M['amarillo']).parent = pa
            self.poleas.append((pa, 1))
        self.mov = vacio('bloque_mov', (0, 0, 2.0))
        bl = caja_hueca('bloque_abajo', -0.55, 0.55, -0.16, 0.16, -0.25, 0.35, 0.04, M['rojo'])
        bl.parent = self.mov
        self.carcasa(bl)
        for k, x in enumerate((-0.3, 0.3)):
            pb = vacio(f'polea_b{k}_piv', (x, 0, 0))
            pb.parent = self.mov
            cil(f'polea_b{k}', R, 0.1, (0, 0, 0), rot=(math.pi / 2, 0, 0), m=M['acero_o']).parent = pb
            caja(f'radio_b{k}', -R * 0.9, R * 0.9, -0.06, 0.06, -0.02, 0.02, M['amarillo']).parent = pb
            self.poleas.append((pb, -1))
        g = curva('gancho_p', [(0, 0, -0.25), (0, 0, -0.55), (0.14, 0, -0.68), (0.24, 0, -0.55)], 0.04, M['acero_o'], liso_=False)
        g.parent = self.mov
        carga = caja('carga_p', -0.6, 0.6, -0.6, 0.6, -1.95, -0.75, mat('piedra', (0.5, 0.5, 0.55), 0, 0.7))
        carga.parent = self.mov
        anillo('argolla', 0.12, 0.03, (0.12, 0, -0.68), M['acero'], (math.pi / 2, 0, 0)).parent = self.mov
        self.tramos = [cil(f'tramo{i + 1}' if i < 4 else 'tramo_tiro', 0.025, 1.0, (0, 0, 0), m=self.CU, v=12) for i, x in enumerate(XS)]
        self.mano = caja('mango_p', XS[4] - 0.12, XS[4] + 0.12, -0.12, 0.12, -0.3, 0, M['goma'])
        self.F = mat('flecha_p', (1, 0.3, 0.1), 0, 0.4, (1, 0.35, 0.1), 0.8)
        self.fl_c = cono('flecha_carga', 0.35, 0, 0.7, (-1.3, 0, 0), (math.pi, 0, 0), self.F)
        self.fl_m = cono('flecha_mano', 0.12, 0, 0.3, (XS[4] + 0.5, 0, 0), (math.pi, 0, 0), self.F)
        for o, d in ((self.mov, (0, 0, -1.2)), (bpy.data.objects['bloque_arriba'], (0, 0, 0.6))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        zb = 2.0                                     # altura del bloque de abajo
        if a in ('tira', 'fuerza', 'poleas'):
            zb = 2.0 + 0.7 * suave(p * 1.2)
        elif a == 'funciona':
            n = p * 4
            zb = 2.0 + 0.6 * (int(n) + suave((n % 1) * 1.6))
        elif a == 'tramos':
            zb = 2.0 + 0.3 * math.sin(t * 0.8) ** 2
        subida = zb - 2.0
        self.mov.location = (0, 0, zb)
        clave(self.mov, 'location', f)
        for i, tr in enumerate(self.tramos[:4]):
            tr.location = (XS[i], 0, (ZT + zb) / 2)
            tr.scale = (1, 1, ZT - zb)
        zm = 0.6 + (3.999 - 4 * subida) % 4.0          # la mano baja 4 veces lo que sube la carga (y vuelve a agarrar)
        tr = self.tramos[4]
        tr.location, tr.scale = (XS[4], 0, (ZT + zm) / 2), (1, 1, ZT - zm)
        self.mano.location = (0, 0, zm)
        for o in self.tramos:
            clave(o, 'location', f)
            clave(o, 'scale', f)
        clave(self.mano, 'location', f)
        for pa, s in self.poleas:
            pa.rotation_euler = (0, s * subida * 2 / R, 0)
            clave(pa, 'rotation_euler', f)
        brillo(self.CU, (1, 0.8, 0.3), 0.9 * (0.5 + 0.5 * math.sin(t * 4)) if a == 'tramos' else 0.0, f)
        ver = a == 'fuerza'
        self.fl_c.location = (-1.3, 0, zb - 1.3)
        self.fl_c.scale = (1, 1, 1) if ver else (0.01, 0.01, 0.01)
        self.fl_m.location = (XS[4] + 0.45, 0, zm - 0.2)
        self.fl_m.scale = (1, 1, 1) if ver else (0.01, 0.01, 0.01)
        for o in (self.fl_c, self.fl_m):
            clave(o, 'location', f)
            clave(o, 'scale', f)

    def plano(self, a, p, q, t):
        if a == 'poleas':
            return lerp(V(1.6, -3.4, ZT + 0.3), V(1.4, -3.0, ZT + 0.1), q), V(0.15, 0, ZT - 0.1), 40
        if a == 'de_cerca':
            return lerp(V(1.4, -3.6, 2.6), V(1.2, -3.2, 2.4), q), V(0, 0, 1.6), 40
        return None
