"""Puente colgante: el tablero no se apoya en el rio, cuelga de pendolas verticales; las pendolas tiran de dos cables
enormes que pasan por lo alto de las torres y acaban enterrados en dos bloques de anclaje. El peso de un camion baja por las
pendolas, sube por el cable hasta las torres (que lo llevan al suelo) y el resto lo aguantan los anclajes."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, Flujo

XT, ZT = 4.5, 6.0          # torres en x = +-XT, altura de su cabeza
XA, ZA = 10.0, 0.6         # anclajes
ZD = 1.6                   # tablero
ZC = 2.1                   # punto mas bajo del cable (centro)
YC = 1.15                  # cables a y = +-YC


def z_cable(x):
    x = abs(x)
    if x <= XT:
        return ZC + (ZT - ZC) * (x / XT) ** 2
    return ZT + (ZA - ZT) * (x - XT) / (XA - XT)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El puente entero sobre el rio, con sus dos torres.',
        'por_dentro': 'El bloque de anclaje se abre y se ve el cable abierto en hilos.',
        'funciona': 'Pasa un camion; su peso sube por las pendolas y el cable hasta torres y anclajes.',
        'cable': 'Primer plano del cable principal en lo alto de una torre.',
        'pendolas': 'Primer plano de las pendolas que sujetan el tablero.',
        'torres': 'Desde abajo, la torre enorme con el cable encima.',
        'anclaje': 'El cable baja y se mete en el bloque de anclaje.',
        'despiece': 'Tablero, pendolas, cables, torres y anclajes se separan.',
        'de_cerca': 'Primer plano del tablero colgando.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'torre_c': 'la torre',
        'cable_c': 'el cable principal',
        'pendola_c': 'una pendola',
        'anclaje_c': 'el bloque de anclaje',
        'tablero_c': 'el tablero',
        'camion_c': 'el camion',
    }
    CENTRO = (0, 0, 2.8)
    TAM = 6.5
    CERCA = 0.7

    def construir(self, opc):
        M = self.M
        HOR = ruido('hormigon_c', (0.55, 0.55, 0.52), (0.7, 0.69, 0.66), 8, rug=0.9)
        caja('rio_c', -16, 16, -9, 9, -0.6, -0.1, M['agua'])
        for s in (-1, 1):
            caja(f'orilla_c{s}', s * 8.5 - 4.5, s * 8.5 + 4.5, -6, 6, -0.6, 0.4, mat(f'tierra_c{s}', (0.32, 0.45, 0.22), 0, 0.9))
        self.tablero = vacio('tablero_piv', (0, 0, 0))
        caja('tablero_c', -XA, XA, -YC + 0.1, YC - 0.1, ZD - 0.25, ZD, M['rojo']).parent = self.tablero
        caja('calzada_c', -XA, XA, -YC + 0.15, YC - 0.15, ZD, ZD + 0.02, mat('asfalto_c', (0.08, 0.08, 0.09), 0, 0.85)).parent = self.tablero
        nombre_t = 'torre_c'
        for s in (-1, 1):
            g = vacio(f'torre_piv{s}', (0, 0, 0))
            for y in (-YC, YC):
                caja(nombre_t, s * XT - 0.2, s * XT + 0.2, y - 0.2, y + 0.2, 0, ZT + 0.3, M['rojo']).parent = g
                nombre_t = f'pata_c{s}{y}'
            for z in (ZD - 0.4, ZT - 1.0, ZT + 0.1):
                caja(f'viga_c{s}{z}', s * XT - 0.15, s * XT + 0.15, -YC, YC, z, z + 0.25, M['rojo']).parent = g
            caja(f'pila_c{s}', s * XT - 0.6, s * XT + 0.6, -YC - 0.5, YC + 0.5, -0.6, 0.0, HOR)
            an = caja_hueca('anclaje_c' if s < 0 else 'anclaje_c2', s * XA - 1.3, s * XA + 1.3, -YC - 0.9, YC + 0.9, -0.4, 1.4, 0.12, HOR)
            self.carcasa(an)
            self.separa(g, (s * 1.0, 0, 0.8))
            self.separa(an, (s * 2.0, 0, 0))
            for y in (-YC, YC):        # hilos del cable abiertos en abanico dentro del anclaje
                for i in range(5):
                    curva(f'hilo_c{s}{y}{i}', [(s * (XA - 1.2), y, ZA + 0.4), (s * (XA + 0.9), y + (i - 2) * 0.12, 0.1 + i * 0.12)], 0.025, M['acero'], False)
        self.cables = vacio('cables_piv', (0, 0, 0))
        nombre_cab = 'cable_c'
        for y in (-YC, YC):
            pts = [(x / 4, y, z_cable(x / 4)) for x in range(int(-XA * 4), int(XA * 4) + 1)]
            curva(nombre_cab, pts, 0.09, M['acero'], True).parent = self.cables
            nombre_cab = 'cable_c2'
        self.cables.location = (0, 0, 0)
        self.separa(self.cables, (0, 0, 1.6))
        nombre_p = 'pendola_c'
        for i in range(-16, 17):
            x = i * 0.5
            if abs(abs(x) - XT) < 0.3:
                continue
            for y in (-YC, YC):
                if abs(x) < XA - 1.6:
                    z1 = z_cable(x)
                    caja(nombre_p, x - 0.025, x + 0.025, y - 0.025, y + 0.025, ZD, z1, M['acero_o']).parent = self.cables
                    nombre_p = f'pendola_c{i}{y}'
        self.separa(self.tablero, (0, 0, -1.0))
        self.camion = vacio('camion_piv', (0, 0, -60))
        caja('camion_c', -0.9, 0.5, -0.32, 0.32, 0.1, 0.8, M['amarillo']).parent = self.camion
        caja('cabina_cc', 0.5, 0.95, -0.3, 0.3, 0.1, 0.6, M['blanco']).parent = self.camion
        # fuerza: bolitas rojas que suben de la pendola al cable y corren hacia torre y anclaje
        self.fuerza = [Flujo(f'fuerza_c{k}', [(0, -YC, ZD), (0, -YC, ZC), (s * XT, -YC, ZT), (s * XA, -YC, ZA)], 10, M['gas'], 0.11)
                       for k, s in enumerate((-1, 1))]

    def animar(self, a, p, t, f):
        pasa = a == 'funciona'
        x = lerp(-XA + 1, XA - 1, p) if pasa else None
        self.camion.location = (x, -0.4, ZD) if pasa else (0, 0, -60)
        clave(self.camion, 'location', f)
        hunde = 0.12 * math.exp(-((x or 0) / 4) ** 2) if pasa else 0.0     # el centro baja un poco al pasar el peso
        self.tablero.location = (0, 0, -hunde)
        self.cables.location = (0, 0, -hunde)
        clave(self.tablero, 'location', f)
        clave(self.cables, 'location', f)
        for fl in self.fuerza:
            fl.mover(t, f, 0.35, pasa and p > 0.15)

    def plano(self, a, p, q, t):
        if a == 'cable':
            return lerp(V(XT + 2.6, -4.0, ZT + 1.6), V(XT + 2.0, -3.4, ZT + 1.2), q), V(XT, 0, ZT), 45
        if a in ('pendolas', 'de_cerca'):
            return lerp(V(-1.0, -5.0, ZD + 0.6), V(-0.6, -4.2, ZD + 0.8), q), V(1.0, 0, ZD + 1.0), 40
        if a == 'torres':
            return lerp(V(XT + 3.0, -4.6, 0.3), V(XT + 2.6, -4.0, 0.4), q), V(XT, 0, ZT - 1.0), 32
        if a in ('anclaje', 'por_dentro'):
            return lerp(V(-XA + 4.0, -6.0, 3.2), V(-XA + 3.2, -5.0, 2.6), q), V(-XA, 0, 0.8), 45
        if a == 'funciona':
            return lerp(V(-6.0, -14.0, 6.0), V(-4.0, -13.0, 5.4), q), V(0, 0, 2.6), 45
        return None
