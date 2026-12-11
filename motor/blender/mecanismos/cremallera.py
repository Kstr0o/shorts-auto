"""Cremallera de dientes metalicos en vertical: dos cintas, dientes que se enganchan al paso del cursor y el cursor por dentro."""
import bpy, math
from comun import *

N, P = 34, 0.24          # dientes por lado y paso entre dientes del mismo lado
Z0 = -N * P / 2          # el primer diente (abajo)
K, ABRE = 0.32, 1.5      # cuanto se separan las cintas por encima del cursor (pendiente y tope)
ZC = (-2.6, 2.4)         # recorrido del cursor


class Mecanismo:
    ACCIONES = {
        'general': 'La cremallera medio abierta, de tres cuartos, girando despacio (plano de apertura y de cierre en bucle).',
        'cierra': 'El cursor sube y los dientes se van enganchando por debajo; la camara lo sigue.',
        'abre': 'El cursor baja y los dientes se separan por encima.',
        'dientes': 'Primerisimo plano de los dientes ya cerrados: cada gancho dentro del hueco del de enfrente.',
        'por_dentro': 'Desaparece la tapa del cursor y se ve la cuna que separa y las paredes que juntan los dientes.',
        'tirar': 'Las cintas tiran hacia los lados por debajo del cursor: tiemblan pero los dientes no se sueltan.',
        'lejos': 'La camara se aleja y se ve la cremallera entera.',
    }
    # piezas a las que puede apuntar un rotulo "llamada" (nombre del objeto en Blender: que es)
    PIEZAS = {
        'tapa': 'la tapa delantera del cursor (la pieza que sube y baja)',
        'cuna': 'la cuna en forma de Y dentro del cursor, que separa los dientes al abrir',
        'tirador': 'el tirador que se agarra con los dedos',
        'dI10': 'un diente de la izquierda en la parte cerrada (dI00..dI33 de abajo a arriba)',
        'dD10': 'un diente de la derecha en la parte cerrada (dD00..dD33)',
        'dI07': 'el diente de la izquierda que queda en el centro del plano "dientes" (cursor en 0)',
        'dD07': 'el diente de la derecha que queda en el centro del plano "dientes" (cursor en 0)',
        'dI30': 'un diente de la izquierda en la parte abierta',
        'cI10': 'la cinta de tela de la izquierda',
    }

    def __init__(self, opc):
        mundo()
        LATON = mat('laton', (0.83, 0.58, 0.22), 1, 0.25)
        ACERO = mat('acero', (0.78, 0.8, 0.84), 1, 0.2)
        ACERO_O = mat('acero_oscuro', (0.36, 0.38, 0.43), 1, 0.38)
        TELA = mat('tela', (0.04, 0.04, 0.045), 0, 0.9)
        ROJO = mat('rojo', (0.8, 0.08, 0.06), 0.3, 0.35)
        self.zc = opc.get('cursor', 0.0)
        self.dientes = []        # (objeto, cinta, lado, z)
        for lado, nombre in ((-1, 'I'), (1, 'D')):
            for i in range(N):
                z = Z0 + i * P + (P / 2 if lado > 0 else 0)
                d = biselar(caja(f'd{nombre}{i:02d}', -0.22, 0.22, -0.09, 0.09, -0.055, 0.055, LATON), 0.025)
                gancho = esfera(f'g{nombre}{i:02d}', 0.06, (0.12, 0, 0.05), LATON, 24)
                gancho.scale = (1, 1, 0.6)
                gancho.parent = d
                if lado > 0:
                    gancho.location.x = -0.12
                cinta = caja(f'c{nombre}{i:02d}', -0.5, 0.5, -0.025, 0.025, -P / 2 - 0.004, P / 2 + 0.004, TELA)
                self.dientes.append((d, cinta, lado, z))
        self._cursor(ACERO, ACERO_O, ROJO)
        estudio((0, 0, 0), 9)
        self.giro = 0.0

    def _cursor(self, ACERO, ACERO_O, ROJO):
        self.cursor = vacio('cursor')
        alto = 1.0
        for y, nombre in ((-0.17, 'tapa'), (0.17, 'fondo')):
            o = biselar(extruir(nombre, [(-0.48, -alto / 2), (0.48, -alto / 2), (0.85, alto / 2), (-0.85, alto / 2)], 0.06, ACERO), 0.02)
            o.location.y = y
            o.parent = self.cursor
            if nombre == 'tapa':
                self.tapa = o
        cuna = biselar(extruir('cuna', [(0, 0.02), (0.16, 0.25), (0.16, alto / 2), (-0.16, alto / 2), (-0.16, 0.25)], 0.3, ACERO_O), 0.01)
        cuna.parent = self.cursor
        for lado in (-1, 1):
            caja('pared', lado * 0.5, lado * 0.62, -0.17, 0.17, -alto / 2, 0.1, ACERO_O).parent = self.cursor
        tir = biselar(caja('tirador', -0.14, 0.14, -0.34, -0.26, -1.25, -0.1, ROJO), 0.04)
        restar(tir, [caja('c', -0.07, 0.07, -1, 1, -1.1, -0.85)])
        tir.parent = self.cursor

    def _abierto(self, z, zc):
        """Cuanto se separa del centro cada lado a la altura z con el cursor en zc."""
        return min(ABRE, max(0.0, K * (z - zc + 0.25)))

    def fotograma(self, b3d, p, t, f):
        a = b3d['accion']
        q = suave(p)
        tirar = 0.0
        if a == 'cierra':
            self.zc = lerp(b3d.get('desde', ZC[0]), b3d.get('hasta', ZC[1]), q)
        elif a == 'abre':
            self.zc = lerp(b3d.get('desde', ZC[1]), b3d.get('hasta', ZC[0]), q)
        elif a == 'por_dentro':
            self.zc = lerp(b3d.get('desde', -0.4), b3d.get('hasta', 0.4), q)
        elif a == 'tirar':
            tirar = 0.035 * abs(math.sin(t * 9)) * math.sin(math.pi * p)
        elif 'cursor' in b3d:
            self.zc = b3d['cursor']
        self.cursor.location = (0, 0, self.zc)
        clave(self.cursor, 'location', f)
        self.tapa.hide_render = a == 'por_dentro' and p > 0.12
        self.tapa.keyframe_insert('hide_render', frame=f)
        for d, cinta, lado, z in self.dientes:
            ab = self._abierto(z, self.zc)
            x = lado * (0.1 + ab + (tirar if z < self.zc - 0.6 else 0))
            ang = -lado * math.atan(K) if ab > 0 and ab < ABRE else 0.0
            d.location = (x, 0, z)
            d.rotation_euler = (0, ang * 0.5, 0)
            cinta.location = (x + lado * 0.68, 0, z)
            cinta.rotation_euler = (0, ang, 0)
            for o in (d, cinta):
                clave(o, 'location', f)
                clave(o, 'rotation_euler', f)
        self.giro = 0.25 * math.sin(t * 0.4)
        lens = 50
        if a == 'general':
            c, m = V(math.sin(self.giro - 0.5) * 8, -math.cos(self.giro - 0.5) * 8, 1.5), V(0, 0, 0.3)
        elif a in ('cierra', 'abre'):
            c, m = V(2.2, -5.5, self.zc + 1.2), V(0, 0, self.zc + 0.2)
        elif a == 'dientes':
            zz = self.zc - 2.4
            c, m = lerp(V(1.4, -2.8, zz + 0.6), V(0.9, -2.4, zz + 0.3), q), V(0, 0, zz)
            lens = 60
        elif a == 'por_dentro':
            c, m = lerp(V(1.4, -3.2, self.zc + 1.0), V(0.5, -2.6, self.zc + 0.5), q), V(0, 0, self.zc + 0.1)
            lens = 55
        elif a == 'tirar':
            c, m = lerp(V(-1.5, -4.2, self.zc - 1.6), V(-0.8, -3.8, self.zc - 1.3), q), V(0, 0, self.zc - 1.5)
        else:   # lejos
            c, m = lerp(V(1.5, -7, 0.8), V(3, -15, 2), q), V(0, 0, 0)
        return c, m, lens
