"""Amortiguador de masa de un rascacielos: cerca de la azotea cuelga una bola de acero de cientos de toneladas. Cuando el
viento o un terremoto mueven el edificio hacia un lado, la bola, por inercia, se queda atras y tira hacia el otro; unos
pistones frenan su balanceo y convierten ese movimiento en calor, asi el edificio deja de oscilar mucho antes."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, Flujo

H = 10.0                 # altura del edificio
ZP = 9.2                 # punto de cuelgue de la bola
LC = 2.0                 # largo de los cables
W = 2.4                  # pulsaciones del balanceo (rad/s)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El rascacielos entero junto a otros mas bajos.',
        'por_dentro': 'La torre se abre por la mitad y aparece la bola colgando arriba.',
        'funciona': 'Sopla el viento, el edificio se balancea y la bola tira al reves hasta calmarlo.',
        'sin_bola': 'El mismo edificio sin amortiguador: se balancea mucho y no para.',
        'viento': 'El viento empuja la torre de lado.',
        'bola': 'Primer plano de la bola moviendose al reves que el edificio.',
        'pistones': 'Primer plano de los pistones que frenan la bola.',
        'despiece': 'Torre, plantas, bola, cables y pistones se separan.',
        'de_cerca': 'Primer plano de la bola de acero.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'torre_a': 'la torre',
        'bola_a': 'la bola de acero',
        'cable_a': 'los cables que la cuelgan',
        'piston_a': 'los pistones (amortiguadores)',
        'planta_a': 'una planta del edificio',
        'suelo_a': 'el suelo',
    }
    CENTRO = (0, 0, 5.2)
    TAM = 5.6
    CERCA = 0.6

    def construir(self, opc):
        M = self.M
        VID = mat('cristal_a', (0.35, 0.55, 0.75), 0.3, 0.15)
        caja('suelo_a', -12, 12, -8, 8, -0.3, 0, mat('suelo_a', (0.55, 0.57, 0.6), 0, 0.85))
        for i, (x, y, h) in enumerate(((-4.5, 2.5, 4.2), (4.0, 3.0, 5.6), (-3.8, -2.2, 2.8), (4.6, -1.8, 3.4))):
            caja(f'vecino_a{i}', x - 1.0, x + 1.0, y - 1.0, y + 1.0, 0, h, mat(f'vecino_a{i}', (0.7, 0.72, 0.76), 0, 0.7))
        self.edif = vacio('edif_piv', (0, 0, 0))
        torre = caja_hueca('torre_a', -1.2, 1.2, -1.2, 1.2, 0, H, 0.08, VID)
        torre.parent = self.edif
        self.carcasa(torre)
        for k in range(1, 10):
            if k in (7, 8):          # sala de la bola: sin forjados
                continue
            caja('planta_a' if k == 1 else f'planta_a{k}', -1.12, 1.12, -1.12, 1.12, k - 0.05, k + 0.03, M['blanco']).parent = self.edif
        caja('azotea_a', -1.25, 1.25, -1.25, 1.25, H, H + 0.15, M['acero_o']).parent = self.edif
        cil('antena_a', 0.04, 1.4, (0, 0, H + 0.8), m=M['acero']).parent = self.edif
        self.pend = vacio('pendulo_piv', (0, 0, ZP))
        self.pend.parent = self.edif
        self.bola = esfera('bola_a', 0.55, (0, 0, -LC), mat('bola_a', (0.85, 0.65, 0.15), 1, 0.25))
        self.bola.parent = self.pend
        for i, (cx, cy) in enumerate(((-0.3, -0.3), (0.3, -0.3), (-0.3, 0.3), (0.3, 0.3))):
            caja('cable_a' if i == 0 else f'cable_a{i}', cx - 0.02, cx + 0.02, cy - 0.02, cy + 0.02, -LC + 0.3, 0, M['acero']).parent = self.pend
        self.pistones, self.cuerpos = [], []
        for s in (-1, 1):            # pistones horizontales en x, del muro a la bola
            pc = cil('piston_a' if s < 0 else 'piston_a2', 0.09, 0.55, (s * 0.85, 0, ZP - LC), (0, math.pi / 2, 0), M['rojo'])
            pc.parent = self.edif
            self.cuerpos.append(pc)
            vs = cil(f'vastago_a{s}', 0.04, 0.5, (0, 0, 0), (0, math.pi / 2, 0), M['acero'])
            vs.parent = self.edif
            self.pistones.append((vs, s))
        self.viento = [Flujo(f'viento_a{k}', [(-9, -0.8 + 0.8 * k, 3 + 2.2 * k), (9, -0.8 + 0.8 * k, 3 + 2.2 * k)], 6, M['aire'], 0.09) for k in range(3)]
        self.separa(self.pend, (0, -3.0, 0.8))
        self.separa(torre, (0, 2.0, 0))
        self.calor = [esfera(f'calor_a{i}', 0.05, (0, 0, -60), M['gas'], 8) for i in range(10)]
        for c in self.calor:
            c.parent = self.edif

    def balanceo(self, a, p, t):
        """(angulo del edificio, angulo de la bola respecto al edificio)"""
        if a == 'sin_bola':
            return 0.06 * math.sin(W * t), 0.0
        if a in ('funciona', 'bola', 'pistones', 'de_cerca', 'por_dentro', 'viento'):
            amp = 0.06 * (math.exp(-2.2 * p) if a in ('funciona', 'bola') else 0.6)
            return amp * math.sin(W * t), -amp * 5.0 * math.sin(W * t)
        return 0.0, 0.0

    def animar(self, a, p, t, f):
        e, b = self.balanceo(a, p, t)
        self.edif.rotation_euler = (0, e, 0)
        clave(self.edif, 'rotation_euler', f)
        self.pend.rotation_euler = (0, b, 0)
        clave(self.pend, 'rotation_euler', f)
        k = 0.001 if a == 'sin_bola' else 1.0      # sin amortiguador: bola y pistones desaparecen
        self.pend.scale = (k, k, k)
        clave(self.pend, 'scale', f)
        for o in self.cuerpos:
            o.scale = (k, k, k)
            clave(o, 'scale', f)
        bx = math.sin(b) * LC                     # donde queda la bola (en el edificio)
        for vs, s in self.pistones:
            x_muro, x_bola = s * 1.1, bx + s * 0.55
            vs.location = ((x_muro + x_bola) / 2, 0, ZP - LC * math.cos(b))
            vs.scale = (k, k, k * max(0.1, abs(x_muro - x_bola) / 0.5))
            clave(vs, 'location', f)
            clave(vs, 'scale', f)
        for k, fl in enumerate(self.viento):
            fl.mover(t + k * 0.3, f, 0.25, a in ('viento', 'funciona', 'sin_bola'))
        frena = a in ('pistones', 'funciona') and abs(b) > 0.05
        for i, c in enumerate(self.calor):
            if frena:
                s = 1 if i % 2 else -1
                c.location = (s * (0.95 + 0.1 * math.sin(i + t * 9)), 0.1 * math.cos(i * 3 + t * 7), ZP - LC + 0.15 + ((t * 0.6 + i * 0.1) % 0.6))
            else:
                c.location = (0, 0, -60)
            clave(c, 'location', f)

    def plano(self, a, p, q, t):
        if a in ('bola', 'de_cerca'):
            return lerp(V(1.6, -4.6, ZP - 0.4), V(1.2, -3.8, ZP - 0.6), q), V(0, 0, ZP - LC + 0.3), 45
        if a == 'pistones':
            return lerp(V(2.4, -3.6, ZP - 1.0), V(2.0, -3.0, ZP - 1.2), q), V(0.8, 0, ZP - LC), 45
        if a == 'por_dentro':
            return lerp(V(-3.0, -12.0, 8.0), V(-2.4, -10.0, 8.6), q), V(0, 0, ZP - 1.4), 45
        return None
