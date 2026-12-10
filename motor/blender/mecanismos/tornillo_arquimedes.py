"""Tornillo de Arquimedes: un tornillo inclinado dentro de un tubo; al girar, cada vuelta de la rosca atrapa un poco de agua
abajo y la va subiendo, vuelta a vuelta, hasta que cae arriba."""
import math, bmesh
from comun import *
from mecanismos._maqueta import Maqueta, tubo, caja_hueca

LARGO, VUELTAS, R0, R1 = 4.6, 6, 0.12, 0.55
TH = math.radians(55)            # inclinacion del eje respecto a la vertical
BASE = (-1.6, 0, 0.2)


def helicoide(nombre, m):
    bm = bmesh.new()
    n = VUELTAS * 32
    prev = None
    for i in range(n + 1):
        a, z = 2 * math.pi * VUELTAS * i / n, LARGO * i / n
        v = (bm.verts.new((R0 * math.cos(a), R0 * math.sin(a), z)), bm.verts.new((R1 * math.cos(a), R1 * math.sin(a), z)))
        if prev:
            bm.faces.new((prev[0], prev[1], v[1], v[0]))
        prev = v
    o = malla(nombre, bm, m)
    s = o.modifiers.new('grosor', 'SOLIDIFY')
    s.thickness = 0.04
    return o


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El tornillo inclinado entre el agua de abajo y el canal de arriba.',
        'por_dentro': 'El tubo se abre por la mitad y se ve la rosca.',
        'funciona': 'Gira el tornillo y el agua sube y cae arriba.',
        'bolsas': 'Primer plano: cada vuelta lleva su bolsa de agua.',
        'sale_arriba': 'El agua sale por arriba al canal.',
        'abajo': 'La boca de abajo coge agua en cada vuelta.',
        'despiece': 'Tubo, tornillo y motor se separan.',
        'de_cerca': 'Primer plano de la rosca girando.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'rosca_a': 'la rosca en espiral',
        'eje_a': 'el eje',
        'tubo_t': 'el tubo',
        'bolsa0': 'una bolsa de agua',
        'motor_t': 'el motor (o la manivela)',
        'canal_t': 'el canal de arriba',
    }
    CENTRO = (0.4, 0, 1.5)
    TAM = 3.2

    def construir(self, opc):
        M = self.M
        MAD = mat('madera_t', (0.42, 0.25, 0.12), 0, 0.6)
        self.tor = vacio('tornillo_piv', BASE)
        self.tor.rotation_euler = (0, TH, 0)
        tb = self.carcasa(tubo('tubo_t', 0.64, 0.58, LARGO - 0.3, (0, 0, LARGO / 2 + 0.1), MAD))
        tb.parent = self.tor
        self.gir = vacio('giro_t', (0, 0, 0))
        self.gir.parent = self.tor
        helicoide('rosca_a', MAD).parent = self.gir
        cil('eje_a', R0, LARGO + 0.6, (0, 0, LARGO / 2), m=M['acero_o']).parent = self.gir
        mot = cil('motor_t', 0.3, 0.5, (0, 0, LARGO + 0.6), m=M['verde'])
        mot.parent = self.tor
        self.bolsas = []
        for k in range(VUELTAS):
            b = esfera(f'bolsa{k}', 0.3, (0, 0, 0), M['agua'], 24)
            b.scale = (0.9, 1.2, 0.55)
            b.parent = self.tor
            self.bolsas.append(b)
        caja('estanque', -4.5, 0.5, -2.0, 2.0, -0.6, 0.45, M['agua'])
        caja('fondo_e', -4.6, 0.6, -2.1, 2.1, -0.7, -0.6, mat('tierra', (0.25, 0.18, 0.12), 0, 0.9))
        tx, tz = BASE[0] + LARGO * math.sin(TH), BASE[2] + LARGO * math.cos(TH)
        caja_hueca('canal_t', tx + 0.2, tx + 3.0, -0.7, 0.7, tz - 1.1, tz - 0.6, 0.06, MAD, abierta_arriba=True)
        caja('agua_canal', tx + 0.26, tx + 2.94, -0.64, 0.64, tz - 1.04, tz - 0.75, M['agua'])
        caja('pilar_t', tx + 1.0, tx + 2.2, -0.5, 0.5, -0.6, tz - 1.1, mat('piedra_t', (0.5, 0.48, 0.45), 0, 0.8))
        self.chorro = [esfera(f'cae{k}', 0.08, (0, 0, -60), M['agua'], 12) for k in range(6)]
        self.fin = (tx + 0.25, tz - 0.2)
        self.separa(tb, (0, 1.4, 0))
        self.separa(mot, (0.8, 0, 0.6))

    def animar(self, a, p, t, f):
        on = a not in ('general', 'lejos', 'despiece')
        w = t * 2.4 if on else 0.0
        self.gir.rotation_euler = (0, 0, w)
        clave(self.gir, 'rotation_euler', f)
        paso = LARGO / VUELTAS
        u = (w / (2 * math.pi)) % 1.0
        for k, b in enumerate(self.bolsas):
            z = (k + u) * paso
            b.location = (0.33, 0, z) if z < LARGO - 0.1 else (0, 0, -80)
            clave(b, 'location', f)
        for k, c in enumerate(self.chorro):
            s = (t * 1.5 + k / 6) % 1.0
            c.location = (self.fin[0] + 0.3 * s, 0, self.fin[1] - 0.8 * s * s) if on else (0, 0, -60)
            clave(c, 'location', f)

    def plano(self, a, p, q, t):
        if a in ('bolsas', 'de_cerca'):
            return lerp(V(-1.2, -3.2, 2.6), V(-1.0, -2.8, 2.4), q), V(0.3, 0, 1.4), 45
        if a == 'sale_arriba':
            return lerp(V(3.6, -3.6, 4.0), V(3.2, -3.2, 3.8), q), V(2.4, 0, 2.6), 45
        if a == 'abajo':
            return lerp(V(-2.8, -3.4, 1.0), V(-2.4, -3.0, 0.8), q), V(-1.4, 0, 0.3), 45
        return None
