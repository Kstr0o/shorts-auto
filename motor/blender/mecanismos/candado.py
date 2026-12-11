"""Candado de llave en corte: unos pernos partidos en dos bloquean el cilindro; la llave correcta los empuja justo hasta
la linea de corte, el cilindro gira, la leva suelta los cerrojos y el muelle hace saltar el arco."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, muelle

RC = 0.3                   # radio del cilindro (linea de corte en x = RC)
ZP = (0.35, 0.55, 0.75, 0.95)
LK = (0.19, 0.23, 0.17, 0.21)          # largo de cada perno de llave
DIENTE = tuple(RC - 0.03 - l for l in LK)   # la llave correcta deja cada perno justo en la linea de corte
LC = 0.25                                # largo de los contrapernos
SUBE = 0.55


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El candado cerrado con la llave al lado.',
        'por_dentro': 'Se abre por la mitad: cilindro, pernos, leva y cerrojos.',
        'funciona': 'Entra la llave, gira, y el arco salta.',
        'llave': 'La llave entra y empuja cada perno hasta la linea de corte.',
        'pernos': 'Primer plano de los pernos alineados en la linea de corte.',
        'gira_llave': 'El cilindro gira y la leva suelta los cerrojos.',
        'abre': 'El muelle empuja el arco hacia arriba.',
        'cierra': 'Al bajar el arco, los cerrojos vuelven a encajar.',
        'despiece': 'Cuerpo, arco, cilindro, pernos y cerrojos se separan.',
        'de_cerca': 'Primer plano de un cerrojo saliendo de la muesca del arco.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'cuerpo_c': 'el cuerpo',
        'arco': 'el arco',
        'cilindro_c': 'el cilindro (gira con la llave correcta)',
        'perno_llave0': 'el perno de llave',
        'perno_cont0': 'el contraperno (con su muelle)',
        'leva_c': 'la leva',
        'cerrojo_i': 'el cerrojo',
        'llave_c': 'la llave',
    }
    CENTRO = (0.1, 0, 1.3)
    TAM = 2.4

    def construir(self, opc):
        M = self.M
        cue = self.carcasa(caja_hueca('cuerpo_c', -1.0, 1.0, -0.45, 0.45, 0, 1.9, 0.1, M['laton']))
        self.cil = vacio('cilindro_piv', (0, 0, 0))
        self.carcasa(cil('cilindro_c', RC, 1.0, (0, 0, 0.62), m=mat('laton2', (0.9, 0.7, 0.3), 1, 0.25))).parent = self.cil
        self.leva = caja('leva_c', -0.08, 0.08, -0.3, 0.3, 1.14, 1.24, M['acero'])
        self.leva.parent = self.cil
        self.pernos = []
        for k, z in enumerate(ZP):
            pl = caja(f'perno_llave{k}', 0, LK[k], -0.05, 0.05, -0.05, 0.05, M['laton'])
            pl.parent = self.cil                   # gira con el cilindro
            pc = caja(f'perno_cont{k}', 0, LC, -0.05, 0.05, -0.05, 0.05, M['acero'])
            mu = muelle(f'muelle_c{k}', 0.04, 0.3, 5, 0.008, M['acero'])
            mu.rotation_euler = (0, math.pi / 2, 0)
            self.pernos.append((pl, pc, mu, z, k))
        self.llave = vacio('llave_piv', (0, 0, 0))
        caja('llave_c', -0.03, 0.03, -0.1, 0.1, -1.2, 0, M['acero']).parent = self.llave
        for k, z in enumerate(ZP):
            d = caja(f'diente_ll{k}', 0.03, 0.03 + DIENTE[k], -0.1, 0.1, -0.06, 0.06, M['acero'])
            d.location = (0, 0, z - 1.15)
            d.parent = self.llave
        cil('cabeza_ll', 0.35, 0.06, (0, 0, -1.5), (math.pi / 2, 0, 0), M['acero']).parent = self.llave
        self.arco = vacio('arco_piv', (0, 0, 0))
        pts = [(-0.6, 0, 1.0), (-0.6, 0, 2.5)] + [(-0.6 * math.cos(a), 0, 2.5 + 0.6 * math.sin(a)) for a in (math.pi * i / 12 for i in range(1, 12))] + [(0.6, 0, 2.5), (0.6, 0, 1.4)]
        curva('arco', pts, 0.13, M['acero'], False).parent = self.arco
        self.muelle_a = muelle('muelle_arco', 0.1, 0.5, 6, 0.015, M['acero'])
        self.muelle_a.location = (-0.6, 0, 0.12)            # empuja la pata larga del arco (que acaba en z = 1.0)
        self.cerrojos = []
        for s, n in ((-1, 'cerrojo_i'), (1, 'cerrojo_d')):
            c = caja(n, -0.12, 0.12, -0.1, 0.1, 1.55, 1.7, M['acero_o'])
            self.cerrojos.append((c, s))
        for o, d in ((cue, (0, 1.6, 0)), (self.arco, (0, 0, 1.2)), (self.cil, (0, -1.0, -0.3)), (self.llave, (0, -0.6, -0.8))):
            self.separa(o, d)

    def fases(self, a, p):
        """(llave dentro 0..1, giro 0..1, arco arriba 0..1)"""
        if a == 'funciona':
            return suave(p * 3), suave((p - 0.35) * 4), suave((p - 0.6) * 4)
        if a in ('llave', 'pernos'):
            return suave(p * 1.4) if a == 'llave' else 1.0, 0.0, 0.0
        if a in ('gira_llave', 'de_cerca'):
            return 1.0, suave(p * 1.4), 0.0
        if a == 'abre':
            return 1.0, 1.0, suave(p * 2)
        if a == 'cierra':
            return 1.0, 1.0 - suave((p - 0.5) * 3), 1 - suave(p * 2)
        if a == 'por_dentro':
            return 0.0, 0.0, 0.0
        return 0.0, 0.0, 0.0

    def animar(self, a, p, t, f):
        dentro, giro, arriba = self.fases(a, p)
        self.llave.location = (0, 0, lerp(-1.2, 1.15, dentro))
        self.llave.rotation_euler = (0, 0, giro * math.pi / 2)
        self.cil.rotation_euler = (0, 0, giro * math.pi / 2)
        for o in (self.llave, self.cil):
            clave(o, 'location', f)
            clave(o, 'rotation_euler', f)
        for pl, pc, mu, z, k in self.pernos:
            x0 = -0.03 + (0.06 + DIENTE[k]) * dentro         # punta izquierda del perno de llave
            pl.location = (x0, 0, z)
            xc = x0 + LK[k]                                   # con la llave correcta, xc = RC (linea de corte)
            pc.location = (xc, 0, z)
            mu.location = (xc + LC, 0, z)
            mu.scale = (1, 1, max(0.2, (0.9 - xc - LC) / 0.3))
            for o in (pl, pc, mu):
                clave(o, 'location', f)
            clave(mu, 'scale', f)
        for c, s in self.cerrojos:
            c.location = (s * (0.5 - 0.22 * giro), 0, 0)
            clave(c, 'location', f)
        self.arco.location = (0, 0, SUBE * arriba)
        clave(self.arco, 'location', f)
        self.muelle_a.scale = (1, 1, (0.88 + SUBE * arriba) / 0.5)
        clave(self.muelle_a, 'scale', f)

    def plano(self, a, p, q, t):
        if a in ('pernos', 'llave'):
            return lerp(V(1.2, -2.6, 0.9), V(1.0, -2.2, 0.8), q), V(0.25, 0, 0.65), 45
        if a == 'de_cerca':
            return lerp(V(1.8, -2.6, 2.2), V(1.6, -2.2, 2.0), q), V(0.5, 0, 1.6), 45
        if a == 'abre':
            return lerp(V(1.6, -5.2, 2.6), V(1.4, -4.6, 2.4), q), V(0, 0, 1.8), 45
        return None
