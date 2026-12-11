"""Brazo robot industrial: cada articulacion tiene un motor con una reductora; el ordenador calcula cuanto girar cada una
para que la pinza llegue justo a la caja, la coja y la deje en otro sitio."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, caja_hueca, rueda_dentada, curva

ZH, L1, L2, MANO = 1.0, 1.6, 1.5, 0.45
COGE = (2.0, 0.0)           # (x, y) de la caja en la cinta
DEJA = (0.0, 2.0)           # (x, y) de la mesa
ZT = 0.62                   # techo de la caja


def ik(r, z):
    """angulos (hombro, codo, muneca) para llevar la punta de la pinza a (r, z) con la mano hacia abajo"""
    X, Z = r, z + MANO - ZH
    D = max(-1.0, min(1.0, (X * X + Z * Z - L1 * L1 - L2 * L2) / (2 * L1 * L2)))
    e = -math.atan2(math.sqrt(1 - D * D), D)
    t1 = math.atan2(Z, X) - math.atan2(L2 * math.sin(e), L1 + L2 * math.cos(e))
    a2 = math.pi / 2 - t1
    a3 = -(t1 + e) - a2
    return a2, a3, -(a2 + a3)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El brazo robot junto a la cinta y la mesa.',
        'por_dentro': 'El hombro y el brazo se abren: motores, reductora y correa.',
        'funciona': 'Coge la caja de la cinta, gira y la deja en la mesa.',
        'coge': 'La pinza baja, se cierra y levanta la caja.',
        'deja': 'El brazo gira la base y deja la caja en la mesa.',
        'reductora': 'Primer plano de la reductora del hombro: mucha fuerza y poco giro.',
        'pinza': 'Primer plano de la pinza cerrandose.',
        'despiece': 'Base, hombro, brazo, antebrazo y pinza se separan.',
        'de_cerca': 'Primer plano de la correa dentro del brazo.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'base_r': 'la base (gira todo el brazo)',
        'hombro_r': 'el hombro',
        'reductora_r': 'la reductora',
        'brazo_r': 'el brazo',
        'correa_r': 'la correa (lleva el giro al codo)',
        'antebrazo_r': 'el antebrazo',
        'pinza_r': 'la pinza',
        'caja_r': 'la caja',
    }
    CENTRO = (0.8, 0, 1.2)
    TAM = 3.0
    ALEJA = 1.1

    def construir(self, opc):
        M = self.M
        NAR = mat('naranja_r', (0.95, 0.4, 0.05), 0.2, 0.35)
        base = cil('base_r', 0.5, 0.4, (0, 0, 0.2), m=M['acero_o'])
        self.j1 = vacio('j1', (0, 0, 0))
        cil('torreta_r', 0.38, 0.6, (0, 0, 0.7), m=NAR).parent = self.j1
        hom = self.carcasa(tubo('hombro_r', 0.36, 0.3, 0.6, (0, 0, ZH), NAR, rot=(math.pi / 2, 0, 0), fondo=True, tapa=True))
        hom.parent = self.j1
        self.j2 = vacio('j2', (0, 0, ZH))
        self.j2.parent = self.j1
        red = rueda_dentada('reductora_r', 0.26, 24, 0.12, M['laton'], 'Y')
        red.parent = self.j2
        self.pin = rueda_dentada('pinon_r', 0.08, 8, 0.12, M['acero'], 'Y')
        self.pin.location = (0.0, 0, 0.34)
        self.pin.parent = self.j1
        bra = self.carcasa(caja_hueca('brazo_r', -0.2, 0.2, -0.22, 0.22, 0.25, L1 + 0.15, 0.04, NAR))
        bra.parent = self.j2
        cil('polea_a', 0.1, 0.1, (0, 0, 0.45), (math.pi / 2, 0, 0), M['acero']).parent = self.j2
        cil('polea_b', 0.1, 0.1, (0, 0, L1), (math.pi / 2, 0, 0), M['acero']).parent = self.j2
        correa = curva('correa_r', [(0.11, 0.06, 0.45), (0.11, 0.06, L1), (-0.11, 0.06, L1), (-0.11, 0.06, 0.45), (0.11, 0.06, 0.45)], 0.02, M['negro'], False)
        correa.parent = self.j2
        self.j3 = vacio('j3', (0, 0, L1))
        self.j3.parent = self.j2
        cil('codo_r', 0.24, 0.5, (0, 0, 0), (math.pi / 2, 0, 0), NAR).parent = self.j3
        caja('antebrazo_r', 0, L2, -0.15, 0.15, -0.15, 0.15, NAR).parent = self.j3
        self.j5 = vacio('j5', (L2, 0, 0))
        self.j5.parent = self.j3
        cil('muneca_r', 0.14, 0.34, (0, 0, 0), (math.pi / 2, 0, 0), M['acero_o']).parent = self.j5
        caja('pinza_r', -0.2, 0.2, -0.1, 0.1, -0.3, -0.12, M['acero_o']).parent = self.j5
        self.dedos = []
        for s in (-1, 1):
            d = caja(f'dedo_r{s}', -0.03, 0.03, -0.08, 0.08, -MANO, -0.28, M['acero'])
            d.parent = self.j5
            self.dedos.append((d, s))
        self.caja = caja('caja_r', -0.15, 0.15, -0.15, 0.15, -0.3, 0, mat('carton', (0.65, 0.45, 0.25), 0, 0.8))
        caja('cinta_r', 1.6, 2.4, -3.0, 1.0, 0, ZT - 0.3, M['negro'])
        caja('mesa_r', -0.5, 0.5, 1.5, 2.5, 0, ZT - 0.3, M['acero'])
        for o, d in ((self.j1, (0, 0, 0.6)), (hom, (0, -0.8, 0)), (bra, (0, -1.0, 0)), (self.j3, (0.4, 0, 0.6)), (self.j5, (0.5, 0, 0.4))):
            self.separa(o, d)

    def plan(self, a, p):
        """(yaw, r, z de la punta, cierre de la pinza, la caja va en la pinza)"""
        r0, rC = 1.4, math.hypot(*COGE)
        yC, yD = math.atan2(COGE[1], COGE[0]), math.atan2(DEJA[1], DEJA[0])
        alto, bajo = 1.5, ZT - 0.2
        pasos = [(0.0, (yC, r0, 2.0, 0)), (0.15, (yC, rC, alto, 0)), (0.25, (yC, rC, bajo, 0)), (0.32, (yC, rC, bajo, 1)),
                 (0.42, (yC, rC, alto, 1)), (0.62, (yD, rC, alto, 1)), (0.72, (yD, rC, bajo, 1)), (0.78, (yD, rC, bajo, 0)),
                 (0.9, (yD, rC, alto, 0)), (1.0, (yC, r0, 2.0, 0))]
        if a == 'coge':
            p = 0.1 + 0.35 * p
        elif a == 'deja':
            p = 0.42 + 0.4 * p
        elif a == 'pinza':
            p = 0.25 + 0.07 * suave(p * 1.5)
        elif a not in ('funciona',):
            p = 0.15 if a in ('reductora', 'de_cerca', 'por_dentro') else 0.0
        for (p0, s0), (p1, s1) in zip(pasos, pasos[1:]):
            if p <= p1:
                k = suave((p - p0) / (p1 - p0))
                y, r, z, g = (lerp(u, v, k) for u, v in zip(s0, s1))
                break
        lleva = 0.3 <= p <= 0.76
        return y, r, z, g, lleva, p

    def animar(self, a, p, t, f):
        y, r, z, g, lleva, pm = self.plan(a, p)
        a2, a3, a5 = ik(r, z)
        self.j1.rotation_euler = (0, 0, y)
        self.j2.rotation_euler = (0, a2, 0)
        self.j3.rotation_euler = (0, a3, 0)
        self.j5.rotation_euler = (0, a5, 0)
        self.pin.rotation_euler = (0, -a2 * 3, 0)
        for o in (self.j1, self.j2, self.j3, self.j5, self.pin):
            clave(o, 'rotation_euler', f)
        for d, s in self.dedos:
            d.location = (s * (0.24 - 0.06 * g), 0, 0)
            clave(d, 'location', f)
        if lleva:
            pos = (r * math.cos(y), r * math.sin(y), z + 0.2)
        else:
            pos = (*(COGE if pm < 0.5 else DEJA), ZT)
        self.caja.location = pos
        self.caja.rotation_euler = (0, 0, y if lleva else 0)
        clave(self.caja, 'location', f)
        clave(self.caja, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a == 'reductora':
            return lerp(V(1.6, -2.6, 1.6), V(1.4, -2.2, 1.4), q), V(0, 0, ZH), 45
        if a == 'pinza':
            return lerp(V(3.4, -2.2, 1.6), V(3.0, -1.8, 1.4), q), V(2.0, 0, 0.9), 45
        if a == 'de_cerca':
            return lerp(V(2.0, -2.8, 2.4), V(1.7, -2.4, 2.2), q), V(0.6, 0, 1.6), 45
        return None
