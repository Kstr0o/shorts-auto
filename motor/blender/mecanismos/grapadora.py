"""Grapadora en corte: brazo con cargador de grapas, muelle que las empuja, cuchilla que baja una grapa y yunque que dobla sus patas."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, muelle

XB = -2.2         # bisagra
ZB = 0.75         # altura de la bisagra
XG = 2.05         # x de la grapa de delante (encima del yunque)
ZP = 0.42         # cara de arriba del papel


def grapa(nombre, piernas, doblada, m):
    pts = [(0, -0.26, -piernas), (0, -0.26, 0), (0, 0.26, 0), (0, 0.26, -piernas)]
    if doblada:
        pts = [(0, -0.06, -piernas - 0.02), (0, -0.26, -piernas), (0, -0.26, 0), (0, 0.26, 0), (0, 0.26, -piernas), (0, 0.06, -piernas - 0.02)]
    return curva(nombre, pts, 0.022, m, liso_=False)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La grapadora cerrada sobre unas hojas.',
        'por_dentro': 'Se abre por la mitad: tira de grapas, muelle y cuchilla.',
        'grapa': 'Se aprieta: la cuchilla empuja una grapa, atraviesa el papel y el yunque dobla las patas.',
        'funciona': 'Varios golpes: cada vez sale una grapa y el muelle adelanta la tira.',
        'cuchilla': 'Primer plano de la cuchilla bajando la grapa.',
        'yunque': 'Primer plano del yunque doblando las patas hacia dentro.',
        'muelle': 'El muelle empuja la tira de grapas hacia delante.',
        'despiece': 'Brazo, cargador, tira, muelle y base se separan.',
        'de_cerca': 'Primer plano del papel grapado.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'brazo_g': 'el brazo (lo que aprietas)',
        'cargador': 'el cargador',
        'tira_grapas': 'la tira de grapas pegadas',
        'muelle_g': 'el muelle que empuja la tira',
        'cuchilla': 'la cuchilla (empuja una grapa)',
        'yunque': 'el yunque (dobla las patas)',
        'grapa_sola': 'la grapa',
        'papel_g': 'las hojas de papel',
        'base_g': 'la base',
    }
    CENTRO = (0.3, 0, 0.6)
    TAM = 3.0
    ALEJA = 1.5

    def construir(self, opc):
        M = self.M
        caja('base_g', -2.6, 2.45, -0.55, 0.55, 0, 0.3, M['negro'])
        yu = caja('yunque', XG - 0.2, XG + 0.2, -0.35, 0.35, 0.28, 0.31, M['acero'])
        for s in (-1, 1):
            caja(f'surco{s}', XG - 0.05, XG + 0.05, s * 0.06, s * 0.27, 0.305, 0.312, M['acero_o'])
        self.carcasa(caja('papel_g', 0.9, 3.8, -1.3, 1.3, 0.3, ZP, M['blanco']))
        cil('bisagra', 0.12, 1.0, (XB, 0, ZB), rot=(math.pi / 2, 0, 0), m=M['acero'])
        caja('poste', XB - 0.3, XB + 0.1, -0.4, 0.4, 0.3, ZB, M['negro'])
        self.brazo = vacio('brazo_piv', (XB, 0, ZB))
        # todo lo del brazo en coordenadas locales (bisagra en el origen)
        br = caja_hueca('brazo_g', -0.25, XG - XB + 0.25, -0.5, 0.5, -0.25, 0.42, 0.05, M['rojo'])
        restar(br, [caja('h', -0.2, XG - XB + 0.2, -0.45, 0.45, -0.3, -0.2)])
        br.parent = self.brazo
        self.carcasa(br)
        ca = caja_hueca('cargador', 0.1, XG - XB + 0.12, -0.33, 0.33, -0.36, 0.02, 0.03, M['acero_o'])
        restar(ca, [caja('h', XG - XB - 0.05, XG - XB + 0.06, -0.3, 0.3, -0.4, -0.2)])
        ca.parent = self.brazo
        self.carcasa(ca)
        self.tira = vacio('tira_piv', (0, 0, 0))
        self.tira.parent = self.brazo
        ti = caja('tira_grapas', 1.6, XG - XB - 0.12, -0.27, 0.27, -0.33, -0.02, M['aluminio'])
        restar(ti, [caja('h', 1.5, XG - XB, -0.22, 0.22, -0.4, -0.06)])
        ti.parent = self.tira
        self.LARGO = XG - XB - 0.12 - 1.6
        caja('empujador', 1.45, 1.6, -0.25, 0.25, -0.3, -0.05, M['plastico']).parent = self.tira
        self.mu = muelle('muelle_g', 0.1, 1.2, 12, 0.018, M['acero'])
        self.mu.rotation_euler = (0, math.pi / 2, 0)
        self.mu.location = (0.25, 0, -0.18)
        self.mu.parent = self.brazo
        cu = caja('cuchilla', XG - XB - 0.04, XG - XB + 0.04, -0.27, 0.27, -0.05, 0.38, M['acero'])
        cu.parent = self.brazo
        self.g_recta = grapa('grapa_sola', 0.3, False, M['acero'])
        self.g_dobl = grapa('grapa_doblada', 0.12, True, M['acero'])
        for o, d in ((br, (0, 0, 1.2)), (self.tira, (0, -1.3, 0.4)), (self.mu, (0, -1.0, 0.8)), (cu, (0, 0, 0.8))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        golpes = 3 if a == 'funciona' else 1
        if a in ('grapa', 'cuchilla', 'yunque', 'funciona', 'de_cerca'):
            u = (p * 1.2 * golpes) % 1.0 if a == 'funciona' else min(1, p * 1.3)
            n = int(p * 1.2 * golpes) if a == 'funciona' else 0
            baja = math.sin(math.pi * min(1, u / 0.8)) if a == 'funciona' else suave(u)
        else:
            u, n, baja = 0, 0, 0
        if a == 'de_cerca':
            baja, u = 1 - suave(p * 1.5), 1
        ang = 0.22 * (1 - baja)
        self.brazo.rotation_euler = (0, -ang, 0)
        clave(self.brazo, 'rotation_euler', f)
        tira = 0.04 * n + (0.04 * suave((u - 0.6) / 0.3) if a == 'funciona' else 0)
        if a == 'muelle':
            tira = 0.25 * suave(p * 1.2)
        self.tira.location = (tira - (0.25 if a == 'muelle' else 0), 0, 0)
        clave(self.tira, 'location', f)
        self.mu.scale = (1, 1, 1.0 + tira * 0.6)
        clave(self.mu, 'scale', f)
        # la grapa de delante: baja con el brazo, atraviesa el papel y se dobla en el yunque
        zc = lerp(ZB - 0.02 + (XG - XB) * math.sin(ang), ZP + 0.02, suave(baja))
        vis = a in ('grapa', 'cuchilla', 'yunque', 'funciona', 'de_cerca', 'por_dentro')
        doblada = vis and baja > 0.92
        self.g_recta.location = (XG, 0, zc) if vis and not doblada else (0, 0, -60)
        self.g_dobl.location = (XG, 0, ZP + 0.02) if doblada else (0, 0, -60)
        clave(self.g_recta, 'location', f)
        clave(self.g_dobl, 'location', f)

    def plano(self, a, p, q, t):
        if a in ('cuchilla', 'yunque'):
            z = 0.35 if a == 'yunque' else 0.6
            return lerp(V(XG + 1.2, -2.6, z + 0.5), V(XG + 1.0, -2.2, z + 0.4), q), V(XG, 0, z), 40
        if a == 'de_cerca':
            return lerp(V(XG + 1.6, -2.4, 2.0), V(XG + 1.3, -2.0, 1.8), q), V(XG + 0.3, 0, ZP), 40
        if a == 'muelle':
            return lerp(V(-0.4, -3.6, 1.6), V(-0.3, -3.2, 1.4), q), V(-0.3, 0, ZB - 0.2), 40
        return None
