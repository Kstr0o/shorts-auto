"""Puente levadizo basculante: cada tablero gira sobre un eje en su pila; detras del eje, dentro de la pila, un contrapeso
casi igual de pesado equilibra el tablero, asi un motor pequeno basta para levantarlo."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, rueda_dentada

XP, ZP = 2.4, 1.6            # ejes de giro de los tableros (x = -XP y x = XP)
ANG = math.radians(72)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El puente cerrado sobre el rio.',
        'por_dentro': 'Las pilas se abren y se ven los contrapesos.',
        'funciona': 'Los dos tableros suben, pasa un barco y bajan.',
        'sube': 'Los tableros giran hacia arriba mientras el contrapeso baja.',
        'contrapeso': 'Primer plano del contrapeso dentro de la pila.',
        'motor': 'Primer plano del pinon que empuja el sector dentado.',
        'barco': 'Un barco alto pasa por el hueco.',
        'despiece': 'Tableros, contrapesos y pilas se separan.',
        'de_cerca': 'Primer plano del eje de giro.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'tablero_i': 'el tablero (la parte que se levanta)',
        'contrapeso_i': 'el contrapeso',
        'eje_i': 'el eje de giro',
        'pila_i': 'la pila',
        'sector_i': 'el sector dentado',
        'pinon_i': 'el pinon del motor',
        'barco_p': 'el barco',
    }
    CENTRO = (0, 0, 1.8)
    TAM = 4.6

    def construir(self, opc):
        M = self.M
        HOR = ruido('piedra_p', (0.5, 0.46, 0.4), (0.62, 0.58, 0.52), 7, rug=0.9)
        caja('rio_p', -12, 12, -6, 6, -0.6, -0.1, M['agua'])
        self.hojas, self.pinones = [], []
        for s, lado in ((-1, 'i'), (1, 'd')):
            pila = self.carcasa(caja_hueca(f'pila_{lado}', s * XP + (-2.4 if s < 0 else 0.2), s * XP + (-0.2 if s < 0 else 2.4), -1.4, 1.4, -0.6, ZP + 0.4, 0.15, HOR))
            caja(f'calzada_{lado}', s * XP + (-6 if s < 0 else 0.2), s * XP + (-0.2 if s < 0 else 6), -1.2, 1.2, ZP + 0.2, ZP + 0.4, M['acero_o'])
            cil(f'eje_{lado}', 0.15, 3.0, (s * XP, 0, ZP), (math.pi / 2, 0, 0), M['acero'])
            h = vacio(f'hoja_{lado}', (s * XP, 0, ZP))
            # el tablero sale hacia el centro (-s) y el contrapeso hacia dentro de la pila (+s)
            x0, x1 = sorted((0, -s * (XP - 0.03)))
            caja(f'tablero_{lado}', x0, x1, -1.2, 1.2, 0.2, 0.4, M['rojo']).parent = h
            caja(f'baranda_{lado}', x0, x1, -1.25, -1.15, 0.4, 0.9, M['blanco']).parent = h
            caja(f'baranda2_{lado}', x0, x1, 1.15, 1.25, 0.4, 0.9, M['blanco']).parent = h
            c0, c1 = sorted((s * 0.6, s * 1.8))          # detras del eje: al subir el tablero baja al foso
            caja(f'contrapeso_{lado}', c0, c1, -1.0, 1.0, -0.5, 0.1, M['acero_o']).parent = h
            b0, b1 = sorted((0, s * 0.6))
            caja(f'brazo_{lado}', b0, b1, -0.3, 0.3, -0.15, 0.15, M['acero_o']).parent = h
            sec = rueda_dentada(f'sector_{lado}', 1.0, 30, 0.12, M['laton'], 'Y')
            sec.location = (0, 0.9, 0)
            sec.parent = h
            pin = rueda_dentada(f'pinon_{lado}', 0.3, 9, 0.12, M['acero'], 'Y')
            pin.location = (s * XP, 0.9, ZP - 1.3)
            self.pinones.append(pin)
            self.hojas.append((h, s))
            self.separa(pila, (s * 1.2, 1.2, 0))
            self.separa(h, (s * 0.6, -1.0, 1.0))
        self.barco = vacio('barco_pp', (0, -8, 0))
        caja('barco_p', -0.7, 0.7, -1.4, 1.4, -0.2, 0.4, M['blanco']).parent = self.barco
        cil('mastil_p', 0.06, 4.2, (0, 0, 2.4), m=M['acero']).parent = self.barco
        caja('vela_p', -0.02, 0.02, -0.1, 1.2, 1.0, 4.0, M['blanco']).parent = self.barco

    def apertura(self, a, p):
        if a == 'funciona':
            return suave(p * 3) if p < 0.4 else (1.0 if p < 0.7 else 1 - suave((p - 0.7) * 3.3))
        if a in ('sube', 'contrapeso', 'motor'):
            return suave(p)
        if a in ('barco', 'por_dentro', 'de_cerca'):
            return 1.0
        return 0.0

    def animar(self, a, p, t, f):
        u = self.apertura(a, p)
        for h, s in self.hojas:
            h.rotation_euler = (0, s * ANG * u, 0)
            clave(h, 'rotation_euler', f)
        for pin, (h, s) in zip(self.pinones, self.hojas):
            pin.rotation_euler = (0, -s * ANG * u * 1.0 / 0.3, 0)
            clave(pin, 'rotation_euler', f)
        if a in ('funciona', 'barco'):
            y = lerp(-8, 8, (p - 0.3) / 0.45) if a == 'funciona' else lerp(-6, 6, p)
        else:
            y = None
        self.barco.location = (0, y, -0.1) if y is not None else (0, 0, -60)     # fuera de cuadro si no pasa
        clave(self.barco, 'location', f)

    def plano(self, a, p, q, t):
        if a in ('contrapeso', 'de_cerca'):
            return lerp(V(-1.0, -5.0, 1.8), V(-1.2, -4.4, 1.6), q), V(-XP - 0.8, 0, ZP - 0.6), 45
        if a == 'motor':
            return lerp(V(-0.8, -4.0, 0.8), V(-1.0, -3.6, 0.6), q), V(-XP, 0.9, ZP - 0.9), 45
        if a == 'barco':
            return lerp(V(5.0, -9.0, 5.0), V(4.4, -8.0, 4.4), q), V(0, 0, 2.0), 45
        return None
