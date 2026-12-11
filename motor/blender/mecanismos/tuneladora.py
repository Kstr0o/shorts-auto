"""Tuneladora (TBM): una rueda de corte gigante gira contra la roca y la rompe con discos de acero; la tierra entra por la
cabeza y un tornillo sin fin la saca hacia una cinta. Detras, unos gatos hidraulicos empujan la maquina contra los anillos
de hormigon que ella misma va colocando: el tunel sale ya forrado."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, Flujo

R = 1.5                 # radio del tunel
XF = 2.0                # frente de excavacion
N_ANILLOS = 6


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El terreno con la tuneladora escondida dentro.',
        'por_dentro': 'El terreno se abre por la mitad y aparece la maquina en su tunel.',
        'funciona': 'La rueda gira, la tierra sale por el tornillo y se coloca un anillo nuevo.',
        'cabeza': 'Primer plano de la rueda de corte girando contra la roca.',
        'tornillo': 'La tierra sube por el tornillo sin fin y cae a la cinta.',
        'anillos': 'El brazo coloca un anillo de hormigon detras de la maquina.',
        'gatos': 'Los gatos hidraulicos empujan contra el ultimo anillo.',
        'despiece': 'Rueda, escudo, tornillo, gatos y anillos se separan.',
        'de_cerca': 'Primer plano de los discos de corte.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'terreno_t': 'el terreno',
        'cabeza_t': 'la rueda de corte',
        'disco_t': 'un disco de corte',
        'escudo_t': 'el escudo de acero',
        'tornillo_t': 'el tornillo sin fin',
        'cinta_t': 'la cinta que saca la tierra',
        'gato_t': 'un gato hidraulico',
        'anillo_t': 'un anillo de hormigon',
    }
    CENTRO = (0, 0, 0)
    TAM = 3.4
    CERCA = 0.9
    CERRADAS = ('general',)

    def construir(self, opc):
        M = self.M
        TIE = ruido('tierra_t', (0.36, 0.26, 0.17), (0.5, 0.38, 0.25), 6, rug=0.95)
        HOR = ruido('hormigon_t', (0.6, 0.6, 0.57), (0.72, 0.71, 0.68), 9, rug=0.9)
        ter = caja('terreno_t', -9, 6, -3.5, 3.5, -3.5, 3.0, TIE)
        hueco = cil('h', R + 0.05, 11 + XF, (0, 0, 0), (0, math.pi / 2, 0))
        hueco.location = ((-9.5 + XF) / 2, 0, 0)
        restar(ter, [hueco])
        caja('cesped_t', -9, 6, -3.5, 3.5, 3.0, 3.1, mat('cesped_t', (0.25, 0.5, 0.2), 0, 0.9))
        self.separa(self.carcasa(ter), (0, 0, 0))
        esc = self.carcasa(tubo('escudo_t', R, R - 0.08, 3.4, (XF - 1.9, 0, 0), M['amarillo'], rot=(0, math.pi / 2, 0)))
        self.separa(esc, (0, 0, 2.2))
        self.cab = vacio('cabeza_piv', (XF - 0.15, 0, 0))
        cil('cabeza_t', R - 0.05, 0.2, (0, 0, 0), (0, math.pi / 2, 0), M['acero_o']).parent = self.cab
        for i in range(6):
            a = i * math.pi / 3
            ra = caja(f'radio_t{i}', -0.15, 0.15, -0.12, 0.12, 0, R - 0.1, M['amarillo'])
            ra.parent = self.cab
            ra.location = (0.12, 0, 0)
            ra.rotation_euler = (a, 0, 0)
            for j, rr in enumerate((0.45, 0.85, 1.25)):
                d = cil('disco_t' if (i, j) == (0, 2) else f'disco_t{i}{j}', 0.13, 0.05, (0, 0, 0), (0, 0, 0), M['acero'])
                d.parent = self.cab
                d.location = (0.25, -math.sin(a) * rr, math.cos(a) * rr)
                d.rotation_euler = (a + math.pi / 2, 0, 0)
        self.separa(self.cab, (2.0, 0, 0))
        self.tor = vacio('tornillo_piv', (0, 0, 0))
        cil('tornillo_t', 0.25, 4.2, (0, 0, 0), (0, math.pi / 2 - 0.25, 0), mat('tornillo_t', (0.7, 0.5, 0.1), 0.6, 0.35)).parent = self.tor
        self.tor.location = (XF - 2.5, 0, -0.6)
        self.separa(self.tor, (0, -2.5, 0))
        caja('cinta_t', -9, XF - 4.3, -0.35, 0.35, -0.3, -0.2, M['goma'])
        self.tierra = Flujo('terron_t', [(XF - 0.6, 0, -0.95), (XF - 4.5, 0, -0.1), (XF - 4.6, 0, -0.1), (-9, 0, -0.1)], 26, TIE, 0.11)
        self.gatos = []
        for i in range(8):
            a = i * math.pi / 4 + math.pi / 8
            y, z = -math.sin(a) * (R - 0.25), math.cos(a) * (R - 0.25)
            g = vacio(f'gato_piv{i}', (XF - 3.4, y, z))
            cil('gato_t' if i == 0 else f'gato_t{i}', 0.07, 1.0, (-0.5, 0, 0), (0, math.pi / 2, 0), M['acero']).parent = g
            cil(f'cuerpo_gato{i}', 0.11, 0.8, (0.35, 0, 0), (0, math.pi / 2, 0), M['rojo']).parent = g
            self.gatos.append(g)
            self.separa(g, (-0.6, 0, 0))
        self.anillos = []
        for i in range(N_ANILLOS + 1):
            an = tubo('anillo_t' if i == 0 else f'anillo_t{i}', R, R - 0.18, 0.55, (XF - 4.3 - 0.58 * i, 0, 0), HOR, rot=(0, math.pi / 2, 0))
            for k in range(6):        # juntas entre dovelas
                a = k * math.pi / 3
                caja(f'junta_t{i}{k}', -0.28, 0.28, -0.015, 0.015, R - 0.19, R + 0.005, M['negro']).parent = an
                an.children[-1].rotation_euler = (a, 0, 0)
            self.anillos.append(an)
        self.separa(self.anillos[0], (-1.2, 0, -2.0))
        self.nuevo = self.anillos[0]
        self.nuevo_pos = V(*self.nuevo.location)

    def animar(self, a, p, t, f):
        gira = a in ('funciona', 'cabeza', 'de_cerca', 'tornillo', 'por_dentro', 'gatos', 'anillos')
        self.cab.rotation_euler = (t * 0.9 if gira else 0, 0, 0)
        clave(self.cab, 'rotation_euler', f)
        self.tierra.mover(t, f, 0.12, a in ('funciona', 'tornillo', 'cabeza', 'por_dentro'))
        emp = suave(p) if a in ('gatos', 'funciona') else 0.0
        for g in self.gatos:
            g.scale = (1 + 0.5 * emp, 1, 1)
            clave(g, 'scale', f)
        if a in ('anillos', 'funciona'):     # el anillo nuevo llega desde abajo y se encaja
            k = suave((p - 0.2) / 0.6)
            self.nuevo.location = self.nuevo_pos + V(0, 0, -1.2 * (1 - k))
            self.nuevo.scale = (1, max(0.01, k), max(0.01, k))
        else:
            self.nuevo.location = self.nuevo_pos
            self.nuevo.scale = (1, 1, 1)
        clave(self.nuevo, 'location', f)
        clave(self.nuevo, 'scale', f)

    def plano(self, a, p, q, t):
        if a in ('cabeza', 'de_cerca'):
            return lerp(V(XF + 3.6, -2.6, 1.2), V(XF + 3.0, -2.2, 1.0), q), V(XF, 0, 0), 45
        if a == 'tornillo':
            return lerp(V(XF - 2.0, -7.0, 1.8), V(XF - 2.4, -6.2, 1.5), q), V(XF - 2.6, 0, -0.5), 45
        if a == 'general':
            return lerp(V(-17.0, -10.0, 6.5), V(-15.5, -9.0, 5.8), q), V(-5.0, 0, 0.5), 45
        if a in ('anillos', 'gatos'):
            return lerp(V(XF - 2.0, -5.0, 1.4), V(XF - 2.6, -4.4, 1.2), q), V(XF - 4.0, 0, 0), 45
        return None
