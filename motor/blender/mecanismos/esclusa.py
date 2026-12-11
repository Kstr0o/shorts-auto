"""Esclusa de un canal: el barco entra por abajo, se cierra la compuerta, el agua de arriba llena la camara por un conducto
y el barco sube como en un ascensor; luego se abre la compuerta de arriba y sigue su camino."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, Flujo

BAJO, ALTO = 0.6, 1.8
XG = 3.0                      # compuertas en x = -XG y x = XG


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La esclusa vista desde fuera, con un barco esperando abajo.',
        'por_dentro': 'El muro de delante se abre y se ven los niveles del agua.',
        'funciona': 'El barco entra, la camara se llena, sube y sale por arriba.',
        'entra': 'El barco entra en la camara y se cierra la compuerta de abajo.',
        'llena': 'El agua de arriba entra por el conducto y el barco sube.',
        'sale': 'Se abre la compuerta de arriba y el barco sale.',
        'compuerta': 'Primer plano de una compuerta subiendo.',
        'despiece': 'Muros, compuertas y barco se separan.',
        'de_cerca': 'Primer plano del agua entrando por el conducto.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'camara_e': 'la camara de la esclusa',
        'compuerta_baja': 'la compuerta de abajo',
        'compuerta_alta': 'la compuerta de arriba',
        'agua_camara': 'el agua de la camara',
        'conducto': 'el conducto que llena la camara',
        'barco': 'el barco',
        'valvula_e': 'la valvula del conducto',
    }
    CENTRO = (0, 0, 1.2)
    TAM = 4.6

    def construir(self, opc):
        M = self.M
        HOR = ruido('hormigon', (0.55, 0.55, 0.52), (0.68, 0.67, 0.64), 8, rug=0.9)
        delante = self.carcasa(caja('muro_delante', -XG, XG, -1.6, -1.2, 0, 2.5, HOR))
        caja('camara_e', -XG, XG, 1.2, 1.6, 0, 2.5, HOR)
        caja('suelo_e', -9, 9, -1.6, 1.6, -0.4, 0, HOR)
        for s in (-1, 1):
            caja(f'muro_bajo{s}', -9, -XG, s * 1.2, s * 1.6, 0, BAJO + 0.4, HOR)
            caja(f'muro_alto{s}', XG, 9, s * 1.2, s * 1.6, 0, ALTO + 0.4, HOR)
        caja('escalon', XG - 0.1, XG + 0.3, -1.2, 1.2, 0, ALTO - 0.9, HOR)
        caja('agua_baja', -9, -XG - 0.1, -1.2, 1.2, 0, BAJO, M['agua'])
        caja('agua_alta', XG + 0.1, 9, -1.2, 1.2, 0, ALTO, M['agua'])
        self.agua = caja('agua_camara', -XG + 0.1, XG - 0.1, -1.2, 1.2, 0, 1, M['agua'])
        self.cb = caja('compuerta_baja', -XG - 0.1, -XG + 0.1, -1.25, 1.25, 0, 2.6, M['rojo'])
        self.ca = caja('compuerta_alta', XG - 0.1, XG + 0.1, -1.25, 1.25, 0, 2.6, M['rojo'])
        for x in (-XG, XG):
            caja(f'portico{x}', x - 0.2, x + 0.2, -1.6, 1.6, 5.0, 5.4, M['amarillo'])
            for s in (-1, 1):
                caja(f'pilar{x}{s}', x - 0.2, x + 0.2, s * 1.4 - 0.2, s * 1.4 + 0.2, 2.5, 5.0, M['amarillo'])
        curva('conducto', [(XG + 1.5, 0.9, ALTO - 0.6), (XG + 1.0, 0.9, 0.2), (0, 0.9, 0.2), (-1.0, 0.9, 0.2), (-1.0, 0.9, 0.35)], 0.16, M['acero_o'], False)
        self.val = cil('valvula_e', 0.3, 0.08, (0, 0, 0), (0, math.pi / 2, 0), M['azul'])
        self.val.location = (XG + 1.2, 0.9, 0.9)
        self.barco = vacio('barco_piv', (-6, 0, BAJO))
        caja('barco', -1.2, 1.2, -0.55, 0.55, -0.2, 0.35, M['blanco']).parent = self.barco
        caja('cabina_b', -0.7, 0.3, -0.4, 0.4, 0.35, 0.95, M['azul']).parent = self.barco
        caja('franja_b', -1.21, 1.21, -0.56, 0.56, 0.1, 0.2, M['rojo']).parent = self.barco
        self.chorro = Flujo('chorro_e', [(XG + 1.5, 0.9, ALTO - 0.6), (XG + 1.0, 0.9, 0.2), (0, 0.9, 0.2), (-1.0, 0.9, 0.2), (-1.0, 0.9, 1.0)], 16, M['aire'], 0.07)
        self.separa(delante, (0, -2.0, 0))
        self.separa(self.barco, (0, 0, 2.0))
        self.separa(self.cb, (-0.8, 0, 1.0))
        self.separa(self.ca, (0.8, 0, 1.0))

    def estado(self, a, p):
        """(x del barco, nivel, compuerta baja abierta 0..1, alta 0..1, llenando)"""
        if a == 'funciona':
            if p < 0.2:
                return lerp(-6, 0, suave(p * 5)), BAJO, 1.0, 0.0, False
            if p < 0.3:
                return 0, BAJO, 1 - suave((p - 0.2) * 10), 0.0, False
            if p < 0.6:
                return 0, lerp(BAJO, ALTO, suave((p - 0.3) / 0.3)), 0.0, 0.0, True
            if p < 0.7:
                return 0, ALTO, 0.0, suave((p - 0.6) * 10), False
            return lerp(0, 6, suave((p - 0.7) / 0.3)), ALTO, 0.0, 1.0, False
        if a == 'entra':
            return lerp(-6, 0, suave(p * 1.5)), BAJO, 1 - suave((p - 0.7) * 4), 0.0, False
        if a in ('llena', 'de_cerca', 'por_dentro'):
            return 0, lerp(BAJO, ALTO, suave(p)) if a == 'llena' else (BAJO + ALTO) / 2, 0.0, 0.0, True
        if a == 'sale':
            return lerp(0, 6, suave((p - 0.3) / 0.7)), ALTO, 0.0, suave(p * 3), False
        if a == 'compuerta':
            return -6, BAJO, 0.0, suave(p), False
        return -6, BAJO, 1.0, 0.0, False

    def animar(self, a, p, t, f):
        x, nivel, ab, aa, llenando = self.estado(a, p)
        self.agua.scale = (1, 1, nivel)
        clave(self.agua, 'scale', f)
        self.barco.location = (x, 0, (nivel if -XG < x < XG else (BAJO if x <= -XG else ALTO)) + 0.05 * math.sin(t * 2))
        clave(self.barco, 'location', f)
        self.cb.location = (0, 0, 2.4 * ab)
        self.ca.location = (0, 0, 2.4 * aa)
        clave(self.cb, 'location', f)
        clave(self.ca, 'location', f)
        self.val.rotation_euler = (math.pi / 2 * (1 if llenando else 0), 0, 0)
        clave(self.val, 'rotation_euler', f)
        self.chorro.mover(t, f, 0.4, llenando)

    def plano(self, a, p, q, t):
        if a == 'compuerta':
            return lerp(V(XG + 4.0, -7.4, 4.0), V(XG + 3.4, -6.6, 3.6), q), V(XG, 0, 1.8), 45
        if a == 'de_cerca':
            return lerp(V(1.4, -4.4, 1.6), V(1.2, -4.0, 1.4), q), V(-0.6, 0.6, 0.5), 45
        return None
