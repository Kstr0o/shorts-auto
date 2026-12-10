"""Cafetera italiana (moka) en corte: el fuego calienta el agua de abajo, el vapor empuja el agua por el embudo, atraviesa
el cafe molido y sube por la chimenea hasta la jarra de arriba."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, cono, Flujo


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La cafetera cerrada sobre el fuego.',
        'por_dentro': 'Se abre por la mitad: deposito, embudo con cafe y jarra.',
        'funciona': 'El agua baja abajo y el cafe sube arriba.',
        'calienta': 'El fuego calienta el agua y aparece vapor encima.',
        'sube': 'El agua empujada sube por el embudo y atraviesa el cafe.',
        'chimenea': 'El cafe sale por la chimenea y cae en la jarra.',
        'valvula': 'Primer plano de la valvula de seguridad.',
        'despiece': 'Jarra, embudo y deposito se separan.',
        'de_cerca': 'Primer plano del cafe molido.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'deposito': 'el deposito de agua (abajo)',
        'embudo': 'el embudo con el cafe molido',
        'cafe_molido': 'el cafe molido',
        'jarra': 'la jarra (arriba, donde sale el cafe)',
        'chimenea': 'la chimenea',
        'valvula': 'la valvula de seguridad',
        'agua_dep': 'el agua',
        'llama': 'el fuego',
    }
    CENTRO = (0, 0, 1.6)
    TAM = 2.0
    ALEJA = 1.1

    def construir(self, opc):
        M = self.M
        CAFE = mat('cafe', (0.12, 0.05, 0.02), 0, 0.3)
        MOL = ruido('molido', (0.1, 0.05, 0.02), (0.22, 0.12, 0.05), 30, rug=0.9)
        dep = self.carcasa(tubo('deposito', 0.9, 0.84, 1.4, (0, 0, 0.7), M['aluminio'], v=8, fondo=True))
        jar = self.carcasa(tubo('jarra', 0.95, 0.89, 1.5, (0, 0, 2.35), M['aluminio'], v=8, fondo=True))
        tap = self.carcasa(cono('tapa_c', 0.95, 0.75, 0.25, (0, 0, 3.22), m=M['aluminio'], v=8))
        self.carcasa(caja('asa', 0.95, 1.55, -0.1, 0.1, 2.0, 2.9, M['negro']))
        emb = self.carcasa(cono('embudo', 0.1, 0.78, 0.45, (0, 0, 1.05), m=M['acero']))
        tub = self.carcasa(tubo('tubo_embudo', 0.09, 0.06, 1.0, (0, 0, 0.42), M['acero']))
        self.carcasa(tubo('chimenea', 0.11, 0.08, 0.9, (0, 0, 2.05), M['aluminio']))
        mol = cil('cafe_molido', 0.74, 0.28, (0, 0, 1.36), m=MOL)
        cil('filtro', 0.8, 0.03, (0, 0, 1.53), m=M['acero'])
        cil('valvula', 0.08, 0.2, (0, 0, 0), (0, math.pi / 2, 0), M['laton']).location = (0.95, 0.0, 1.05)
        self.agua = cil('agua_dep', 0.8, 1.0, (0, 0, 0.5), m=M['agua'])        # de 0 a 1: se escala desde el fondo
        self.agua.location = (0, 0, 0.08)
        self.cafe = cil('cafe_jarra', 0.85, 1.0, (0, 0, 0.5), m=CAFE)
        self.cafe.location = (0, 0, 1.66)
        self.llama = cono('llama', 0.75, 0.15, 0.5, (0, 0, -0.35), m=M['fuego'])
        cil('fogon', 1.1, 0.12, (0, 0, -0.65), m=M['acero_o'])
        self.vapor = Flujo('vapor', [(0.6, 0, 0.9), (0.5, 0.2, 1.15), (-0.5, 0.2, 1.15), (-0.6, 0, 0.9)], 8, mat('vap', (0.9, 0.9, 0.95), 0, 0.4, (0.9, 0.9, 1), 0.4), 0.06, True)
        self.sube = Flujo('sube', [(0, 0, 0.12), (0, 0, 0.9), (0, 0, 1.25), (0, 0, 1.55), (0, 0, 2.45), (0.3, 0, 2.6), (0.55, 0, 2.3), (0.6, 0, 1.75)], 14, CAFE, 0.06)
        for o, d in ((jar, (0, 0, 1.6)), (tap, (0, 0, 1.9)), (emb, (0, 0, 0.6)), (tub, (0, 0, 0.6)), (mol, (0, 0, 0.6)), (dep, (0, 0, -0.5))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        if a in ('funciona', 'sube', 'chimenea'):
            u = suave(p * 1.2) if a == 'funciona' else 0.55
        elif a == 'calienta':
            u = 0.0
        else:
            u = 0.25
        self.agua.scale = (1, 1, max(0.03, 0.85 * (1 - u)))
        self.cafe.scale = (1, 1, max(0.01, 0.75 * u))
        clave(self.agua, 'scale', f)
        clave(self.cafe, 'scale', f)
        fuego = a not in ('general', 'lejos', 'despiece')
        k = 1 + 0.12 * math.sin(t * 17) if fuego else 0.01
        self.llama.scale = (k, k, k)
        clave(self.llama, 'scale', f)
        self.vapor.mover(t, f, 0.5, fuego and a != 'despiece')
        self.sube.mover(t, f, 0.35, a in ('funciona', 'sube', 'chimenea', 'por_dentro'))

    def plano(self, a, p, q, t):
        if a == 'valvula':
            return lerp(V(2.8, -2.4, 1.4), V(2.4, -2.0, 1.2), q), V(0.95, 0, 1.05), 45
        if a in ('de_cerca', 'sube'):
            return lerp(V(-1.2, -3.4, 2.0), V(-1.0, -3.0, 1.8), q), V(0, 0, 1.3), 45
        if a == 'chimenea':
            return lerp(V(1.0, -3.6, 3.4), V(0.8, -3.2, 3.2), q), V(0, 0, 2.4), 45
        return None
