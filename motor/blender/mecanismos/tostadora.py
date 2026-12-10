"""Tostadora en corte: al bajar la palanca el carro baja el pan, un electroiman lo sujeta, las resistencias se ponen al
rojo y cuando acaba el tiempo el iman suelta y el muelle hace saltar las tostadas."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, muelle, curva

ARRIBA, ABAJO = 0.75, 0.0


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La tostadora cerrada con el pan asomando.',
        'por_dentro': 'Se abre por la mitad: resistencias, carro, muelle e iman.',
        'funciona': 'Baja la palanca, se tuesta el pan y salta.',
        'baja': 'La palanca baja el carro y el iman lo engancha.',
        'calienta': 'Las resistencias se ponen al rojo a los dos lados del pan.',
        'salta': 'El iman suelta el carro y el muelle lanza las tostadas.',
        'electroiman': 'Primer plano del electroiman sujetando el carro.',
        'despiece': 'Carcasa, resistencias, carro y pan se separan.',
        'de_cerca': 'Primer plano de una resistencia al rojo.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'pan_a': 'la rebanada de pan',
        'resistencia_a': 'la resistencia (hilo que se pone al rojo)',
        'carro': 'el carro (lleva el pan)',
        'palanca': 'la palanca',
        'muelle_t': 'el muelle (sube el carro)',
        'electroiman': 'el electroiman (sujeta el carro abajo)',
        'cuerpo_t': 'la carcasa',
    }
    CENTRO = (0, 0, 1.0)
    TAM = 2.2
    ALEJA = 1.35

    def construir(self, opc):
        M = self.M
        cu = self.carcasa(caja_hueca('cuerpo_t', -1.5, 1.5, -0.85, 0.85, 0, 2.0, 0.07, M['rojo']))
        for y in (-0.3, 0.3):
            ra = caja(f'ranura{y}', -1.0, 1.0, y - 0.1, y + 0.1, 1.9, 2.1)
            restar(cu, [ra])
        self.R = mat('resist', (0.3, 0.1, 0.05), 0.3, 0.4, (1, 0.25, 0.03), 0.0)
        self.res = []
        for j, y in ((1, 0.0), (2, 0.58)):          # la de delante no: tapaba el pan en el corte
            caja(f'mica{j}', -1.1, 1.1, y - 0.01, y + 0.01, 0.2, 1.6, mat('mica', (0.8, 0.75, 0.6), 0, 0.5))
            pts = [(-1.0 + 2.0 * i / 16, y - 0.03, 0.3 if i % 2 else 1.5) for i in range(17)]
            self.res.append(curva('resistencia_a' if j == 1 else f'resistencia{j}', pts, 0.018, self.R, False))
        self.carro = vacio('carro_piv', (0, 0, ARRIBA))
        caja('carro', -1.1, 1.3, -0.6, 0.6, 0.1, 0.16, M['acero']).parent = self.carro
        PAN = ruido('pan', (0.85, 0.6, 0.3), (0.95, 0.82, 0.55), 12, rug=0.9)
        self.panes = []
        for y, n in ((-0.3, 'pan_b'), (0.3, 'pan_a')):
            pn = self.carcasa(caja(n, -0.95, 0.95, y - 0.08, y + 0.08, 0.16, 1.85, PAN))   # cortado: se ve la resistencia
            pn.parent = self.carro
            self.panes.append(pn)
        caja('guia', 1.25, 1.35, -0.06, 0.06, 0.1, 1.9, M['acero_o'])
        caja('palanca', 1.3, 1.85, -0.12, 0.12, 0.08, 0.22, M['negro']).parent = self.carro
        self.mu = muelle('muelle_t', 0.07, 1.0, 9, 0.012, M['acero'])
        self.mu.location = (1.2, 0.35, 0.16)
        cil('electroiman', 0.13, 0.25, (1.2, -0.35, 0.03), m=M['acero_o'])
        cil('bobina_t', 0.15, 0.15, (1.2, -0.35, 0.05), m=M['cobre'])
        self.separa(cu, (0, 1.8, 0.3))
        self.separa(self.carro, (0, -0.5, 1.6))
        for j, r in enumerate(self.res):
            self.separa(r, (0, j * 0.6, 0.6))

    def estado(self, a, p):
        """(altura del carro 0..1, calor 0..1)"""
        if a == 'baja':
            return 1 - suave(p * 1.6), suave((p - 0.6) * 3) * 0.5
        if a == 'calienta':
            return 0.0, suave(p * 2)
        if a == 'salta':
            u = max(0.0, p - 0.3) * 6
            return min(1.0, u * u), 1 - suave(p * 3)
        if a == 'funciona':
            if p < 0.2:
                return 1 - suave(p * 5), 0.0
            if p < 0.75:
                return 0.0, suave((p - 0.2) * 5)
            u = (p - 0.75) * 10
            return min(1.0, u * u), 0.0
        if a in ('electroiman', 'de_cerca', 'por_dentro'):
            return 0.0, 1.0
        return 1.0, 0.0

    def animar(self, a, p, t, f):
        h, calor = self.estado(a, p)
        z = ABAJO + (ARRIBA - ABAJO) * h
        self.carro.location = (0, 0, z)
        clave(self.carro, 'location', f)
        self.mu.location = (1.2, 0.35, z + 0.16)              # tira del carro hacia arriba
        self.mu.scale = (1, 1, 1.75 - z - 0.16)
        clave(self.mu, 'location', f)
        clave(self.mu, 'scale', f)
        brillo(self.R, (1, 0.25, 0.03), 0.9 * calor, f)

    def plano(self, a, p, q, t):
        if a == 'electroiman':
            return lerp(V(3.0, -2.4, 1.0), V(2.6, -2.0, 0.8), q), V(1.2, -0.3, 0.2), 35
        if a in ('de_cerca', 'calienta'):
            return lerp(V(-1.4, -3.2, 1.6), V(-1.1, -2.8, 1.4), q), V(-0.2, 0, 0.9), 28
        return None
