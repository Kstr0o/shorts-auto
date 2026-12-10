"""Paraguas en corte: corredera que sube por el baston, tirantes que empujan las varillas, tela que se abre y pestillo que lo sujeta."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, cono, Flujo

ZN = 5.0          # corona de arriba (donde nacen las varillas)
LV, LP, LT = 3.2, 1.4, 1.5      # largo de varilla, punto donde empuja el tirante, largo del tirante
N = 8
ABIERTO, CERRADO = math.radians(75), math.radians(5)


def geo(th):
    """(altura de la corredera, radio de las puntas, altura de las puntas) para una apertura th."""
    px, pz = LP * math.sin(th), ZN - LP * math.cos(th)
    zr = pz - math.sqrt(max(0.0, LT * LT - px * px))
    return zr, LV * math.sin(th), ZN - LV * math.cos(th)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El paraguas cerrado, de pie.',
        'por_dentro': 'La tela se corta por la mitad: varillas, tirantes y corredera.',
        'abre': 'La corredera sube por el baston, los tirantes empujan las varillas y la tela se abre.',
        'cierra': 'Se aprieta el pestillo, la corredera baja y todo se pliega.',
        'funciona': 'Se abre y se cierra.',
        'pestillo': 'Primer plano del pestillo: salta y sujeta la corredera arriba.',
        'tirantes': 'Primer plano de los tirantes empujando las varillas.',
        'lluvia': 'Abierto bajo la lluvia: las gotas resbalan por la tela y caen fuera.',
        'despiece': 'Tela, varillas, corredera y baston se separan.',
        'de_cerca': 'Primer plano de la corona donde se unen las varillas.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'tela': 'la tela',
        'varilla0': 'una varilla',
        'tirante0': 'un tirante (empuja la varilla)',
        'corredera': 'la corredera (sube y baja por el baston)',
        'pestillo': 'el pestillo (lo sujeta abierto)',
        'baston': 'el baston',
        'puno': 'el puno',
        'corona_p': 'la corona',
    }
    CENTRO = (0, 0, 3.4)
    TAM = 3.4
    CERCA = 0.8

    def construir(self, opc):
        M = self.M
        cil('baston', 0.07, ZN + 0.6, (0, 0, (ZN + 0.6) / 2), m=M['acero'])
        curva('puno', [(0, 0, 0.2), (0, 0, -0.4), (0.1, 0, -0.65), (0.35, 0, -0.7), (0.5, 0, -0.5)], 0.12, M['negro'])
        cil('corona_p', 0.16, 0.25, (0, 0, ZN), m=M['negro'])
        cono('punta_p', 0.07, 0.01, 0.4, (0, 0, ZN + 0.75), m=M['negro'])
        self.TELA = mat('tela_p', (0.8, 0.12, 0.15), 0, 0.7)
        self.tela = cono('tela', 1.0, 0.0, 1.0, (0, 0, ZN), m=self.TELA, v=N)
        self.carcasa(self.tela)
        self.cor = cil('corredera', 0.13, 0.35, (0, 0, 0), m=M['negro'])
        self.pes = cono('pestillo', 0.06, 0.0, 0.18, (0.09, 0, 0), (0, math.pi / 2, 0), M['amarillo'])
        self.var, self.tir = [], []
        for k in range(N):
            phi = 2 * math.pi * (k + 0.5) / N
            v = vacio(f'varilla_piv{k}', (0, 0, ZN))
            cil(f'varilla{k}', 0.025, LV, (0, 0, -LV / 2), m=M['acero_o'], v=8).parent = v
            esfera(f'puntera{k}', 0.05, (0, 0, -LV), M['negro'], 10).parent = v
            tp = vacio(f'tirante_piv{k}')
            cil(f'tirante{k}', 0.02, LT, (0, 0, LT / 2), m=M['acero'], v=8).parent = tp
            self.var.append((v, phi))
            self.tir.append((tp, phi))
        self.gotas = []
        zr, rt, zt = geo(ABIERTO)
        for k in range(10):
            a = k * 2.4
            r = 0.4 + (k % 4) * 0.6
            ps = [(r * math.cos(a), r * math.sin(a), 9), (r * math.cos(a), r * math.sin(a), ZN - (ZN - zt) * r / rt + 0.03),
                  (rt * math.cos(a), rt * math.sin(a), zt), ((rt + 0.15) * math.cos(a), (rt + 0.15) * math.sin(a), zt - 0.3),
                  ((rt + 0.25) * math.cos(a), (rt + 0.25) * math.sin(a), -0.5)]
            self.gotas.append(Flujo(f'gota_p{k}', ps, 1, M['aire'], 0.06))
        for o, d in ((self.tela, (0, 0, 1.6)), (self.cor, (0, -1.0, 0))):
            self.separa(o, d)

    def poner(self, th, pestillo):
        zr, rt, zt = geo(th)
        for v, phi in self.var:
            v.rotation_euler = (0, -th, phi)
        px, pz = LP * math.sin(th), ZN - LP * math.cos(th)
        alfa = math.atan2(px, pz - zr - 0.15)
        for tp, phi in self.tir:
            tp.location = (0, 0, zr + 0.15)
            tp.rotation_euler = (0, alfa, phi)
        self.cor.location = (0, 0, zr)
        self.tela.location = (0, 0, (ZN + zt) / 2 + 0.05)
        self.tela.scale = (max(0.08, rt), max(0.08, rt), max(0.05, ZN - zt))
        self.pes.location = (0.09 - 0.06 * pestillo, 0, geo(ABIERTO)[0] - 0.25)

    def animar(self, a, p, t, f):
        th, pes = CERRADO, 0.0
        if a in ('abre', 'tirantes', 'pestillo'):
            th = lerp(CERRADO, ABIERTO, suave(p * 1.3))
            pes = 1.0 if 0.45 < p * 1.3 < 0.95 else 0.0
        elif a == 'cierra':
            th = lerp(ABIERTO, CERRADO, suave((p - 0.25) * 1.5))
            pes = 1.0 if p < 0.45 else 0.0
        elif a == 'funciona':
            th = lerp(CERRADO, ABIERTO, math.sin(math.pi * p) ** 2)
        elif a in ('lluvia', 'por_dentro', 'de_cerca'):
            th = ABIERTO
        self.poner(th, pes)
        for o in [v for v, _ in self.var] + [tp for tp, _ in self.tir]:
            clave(o, 'location', f)
            clave(o, 'rotation_euler', f)
        for o in (self.cor, self.tela, self.pes):
            clave(o, 'location', f)
        clave(self.tela, 'scale', f)
        for k, g in enumerate(self.gotas):
            g.mover(t + k * 0.13, f, 0.45, a == 'lluvia')

    def plano(self, a, p, q, t):
        if a == 'pestillo':
            return lerp(V(1.4, -2.6, 4.4), V(1.2, -2.2, 4.2), q), V(0, 0, 3.8), 40
        if a == 'tirantes':
            return lerp(V(2.6, -4.4, 3.0), V(2.3, -3.9, 2.9), q), V(0.4, 0, 4.0), 40
        if a == 'de_cerca':
            return lerp(V(2.2, -3.8, 3.4), V(1.9, -3.3, 3.5), q), V(0, 0, ZN - 0.2), 40
        if a == 'lluvia':
            return lerp(V(-2.0, -9.0, 6.5), V(-1.6, -8.4, 6.0), q), V(0, 0, 3.6), 40
        return None
