"""Boli de clic en corte: pulsador, leva que gira un octavo en cada clic, muelle y recambio de tinta que sale y entra."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, muelle, rueda_dentada, cono, girar_alrededor

L = 6.0           # largo del boli (de z=0 a z=L)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El boli entero, de pie, con la punta escondida.',
        'por_dentro': 'El cuerpo se abre por la mitad: pulsador, leva, muelle y recambio.',
        'clic': 'Un clic: el pulsador baja, la leva gira y se queda enganchada; la punta sale.',
        'otro_clic': 'Otro clic: la leva gira otra vez, cae en la ranura y el muelle esconde la punta.',
        'funciona': 'Clic, clic, clic: la punta sale y entra.',
        'leva': 'Primer plano de la leva girando un octavo de vuelta.',
        'muelle': 'Primer plano del muelle apretandose.',
        'punta': 'Primer plano de la bolita de la punta.',
        'escribe': 'El boli escribe una linea sobre el papel.',
        'despiece': 'Todas las piezas se separan en fila.',
        'de_cerca': 'Primer plano del pulsador y la leva.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'cuerpo_boli': 'el cuerpo del boli',
        'pulsador': 'el pulsador',
        'leva': 'la leva que gira',
        'muelle_boli': 'el muelle',
        'recambio': 'el recambio de tinta',
        'tinta': 'la tinta',
        'punta_boli': 'la punta con la bolita',
        'clip': 'el clip',
    }
    CENTRO = (0, 0, 3.0)
    TAM = 3.4
    CERCA = 0.7
    ALEJA = 1.3

    def construir(self, opc):
        M = self.M
        self.papel = caja('papel', -3, 3, -2.5, 2.5, -0.04, 0, M['blanco'])
        self.boli = vacio('boli_piv', (0, 0, 0))
        def B(o):
            o.parent = self.boli
            return o
        AZ = mat('boli_azul', (0.15, 0.3, 0.85), 0, 0.25, alfa=0.85)
        cu = B(tubo('cuerpo_boli', 0.38, 0.3, L - 1.0, (0, 0, 1.0 + (L - 1.0) / 2), AZ))
        self.carcasa(cu)
        pu = B(cono('cono_boli', 0.38, 0.12, 1.0, (0, 0, 0.5), m=AZ))
        restar(pu, [cil('h', 0.125, 1.2, (0, 0, 0.5))])
        self.carcasa(pu)
        B(caja('clip', -0.06, 0.06, 0.38, 0.48, L - 2.2, L - 0.2, M['aluminio']))
        for k in range(4):                                  # nervios del cuerpo donde se engancha la leva
            n = B(caja(f'nervio{k}', 0.24, 0.31, -0.03, 0.03, L - 1.9, L - 1.5, M['plastico']))
            girar_alrededor(n, 'Z', k * math.pi / 2 + math.pi / 4)
        self.pul = B(vacio('pulsador_piv', (0, 0, L - 0.6)))
        cil('pulsador', 0.22, 1.6, (0, 0, 0.6), m=M['blanco']).parent = self.pul
        self.lev = B(vacio('leva_piv', (0, 0, L - 1.6)))
        lv = rueda_dentada('leva', 0.24, 8, 0.35, M['amarillo'])
        lv.parent = self.lev
        self.rec = B(vacio('recambio_piv', (0, 0, 0)))
        cil('recambio', 0.11, L - 2.2, (0, 0, 0.6 + (L - 2.2) / 2), m=mat('recambio_m', (0.9, 0.9, 0.92), 0, 0.2, alfa=0.7)).parent = self.rec
        cil('tinta', 0.08, 2.6, (0, 0, 0.6 + 1.4), m=mat('tinta', (0.05, 0.1, 0.6), 0, 0.2)).parent = self.rec
        cono('punta_boli', 0.11, 0.035, 0.45, (0, 0, 0.38), m=M['laton']).parent = self.rec
        esfera('bolita', 0.04, (0, 0, 0.15), M['acero'], 16).parent = self.rec
        cil('tope_muelle', 0.17, 0.08, (0, 0, 1.94), m=M['plastico']).parent = self.rec
        self.mu = muelle('muelle_boli', 0.15, 0.9, 8, 0.022, M['acero'])
        self.mu.location = (0, 0, 1.0)
        self.mu.parent = self.boli
        self.linea = caja('linea_tinta', 0, 1, -0.02, 0.02, 0.001, 0.006, mat('tinta_l', (0.05, 0.1, 0.6), 0, 0.3))
        self.linea.location = (-1.5, -0.1, 0)
        for i, (o, d) in enumerate(((self.pul, (0, 0, 2.2)), (self.lev, (0, 0, 1.4)), (self.rec, (0, -1.6, -0.6)),
                                    (self.mu, (0, -1.0, 0)), (cu, (1.4, 0, 0)))):
            self.separa(o, d)

    def estado(self, a, p, t):
        """(pulsador hundido 0-1, giro de la leva en octavos, punta fuera 0-1)."""
        def clic(u, fuera_antes):
            hund = math.sin(math.pi * min(1, max(0, u))) if 0 < u < 1 else 0.0
            gira = suave(u)
            fuera = (1 - fuera_antes) * suave((u - 0.35) / 0.3) + fuera_antes * (1 - suave((u - 0.55) / 0.3))
            return hund, gira, fuera
        if a in ('clic', 'leva', 'de_cerca'):
            h, g, fu = clic(p * 1.4, 0)
            return h, g, fu
        if a == 'otro_clic':
            h, g, fu = clic(p * 1.4, 1)
            return h, 1 + g, fu
        if a in ('funciona', 'muelle'):
            n = p * 4
            k = int(n)
            h, g, fu = clic((n % 1) * 1.3, k % 2)
            return h, k + g, fu
        if a in ('punta', 'escribe'):
            return 0, 1, 1
        return 0, 0, 0

    def animar(self, a, p, t, f):
        h, g, fu = self.estado(a, p, t)
        self.lev.rotation_euler = (0, 0, g * math.pi / 4)
        zr = -max(0.42 * fu, 0.5 * h)
        self.rec.location = (0, 0, zr)
        zl = L - 1.42 + zr                 # la leva va encima del recambio y el pulsador encima de la leva
        self.lev.location = (0, 0, zl)
        self.pul.location = (0, 0, zl + 0.375)
        self.mu.scale = (1, 1, (0.9 + zr) / 0.9)
        for o in (self.pul, self.lev, self.rec):
            clave(o, 'location', f)
        clave(self.lev, 'rotation_euler', f)
        clave(self.mu, 'scale', f)
        esc = a == 'escribe'
        k = suave(p * 1.2) if esc else 0
        self.boli.location = (-1.5 + 3.0 * k, 0, 0.62) if esc else (0, 0, 0.62)
        self.boli.rotation_euler = (0, -0.35, 0) if esc else (0, 0, 0)
        clave(self.boli, 'location', f)
        clave(self.boli, 'rotation_euler', f)
        self.linea.scale = (max(0.001, 3.0 * k) if esc else 0.001, 1, 1)
        self.linea.location = (-1.5 + 0.02 - 0.0, -0.1, 0) if esc else (0, 0, -60)
        clave(self.linea, 'scale', f)
        clave(self.linea, 'location', f)

    def plano(self, a, p, q, t):
        if a in ('leva', 'de_cerca'):
            return lerp(V(1.4, -2.8, L + 1.4), V(1.2, -2.4, L + 1.2), q), V(0, 0, L - 1.0), 40
        if a == 'muelle':
            return lerp(V(1.2, -3.0, 2.6), V(1.0, -2.6, 2.4), q), V(0, 0, 2.0), 40
        if a == 'punta':
            return lerp(V(1.0, -2.4, 0.9), V(0.8, -2.0, 0.8), q), V(0, 0, 0.2), 40
        if a == 'escribe':
            return lerp(V(-1.5, -6.5, 3.2), V(-1.0, -6.0, 2.8), q), V(0, 0, 1.6), 40
        return None
