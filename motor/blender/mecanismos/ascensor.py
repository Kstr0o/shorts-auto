"""Ascensor en corte: cabina, contrapeso, cables sobre la polea del motor, guias y freno de seguridad."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, rueda_dentada

PISOS = 3
H = 3.2            # alto de cada piso
TOP = PISOS * H + 0.4


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El hueco del ascensor cerrado, de tres pisos, con la sala de maquinas arriba.',
        'por_dentro': 'El hueco se abre por delante: cabina, cables y contrapeso.',
        'sube': 'La polea del motor gira, la cabina sube y el contrapeso baja.',
        'baja': 'La cabina baja y el contrapeso sube.',
        'funciona': 'Viaje de un piso a otro con parada suave.',
        'polea': 'Primer plano del motor y la polea con los cables arriba del todo.',
        'contrapeso': 'El contrapeso bajando por su lado mientras sube la cabina.',
        'freno': 'El freno de seguridad muerde las guias y la cabina se para en seco.',
        'puertas': 'La cabina llega al piso y se abren las puertas.',
        'despiece': 'Cabina, contrapeso, polea y hueco se separan.',
        'de_cerca': 'Primer plano de la cabina subiendo por las guias.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'cabina': 'la cabina',
        'contrapeso': 'el contrapeso (pesa como la cabina medio llena)',
        'polea_asc': 'la polea de traccion',
        'motor_asc': 'el motor',
        'cables': 'los cables de acero',
        'guia': 'una guia (rail) por donde corre la cabina',
        'freno_seg': 'el freno de seguridad (paracaidas)',
        'hueco': 'el hueco del ascensor',
    }
    CENTRO = (0, 0, 5.0)
    ALEJA = 1.5
    TAM = 3.4

    def construir(self, opc):
        M = self.M
        self.carcasa(caja_hueca('hueco', -1.8, 2.6, -1.2, 1.2, 0, TOP + 1.4, 0.12, mat('hormigon', (0.55, 0.55, 0.52), 0, 0.9)))
        for k in range(1, PISOS):
            caja(f'forjado{k}', -2.4, -1.8, -1.2, 1.2, k * H - 0.15, k * H, M['plastico'])
        for x in (-1.4, 1.4):
            caja('guia' if x < 0 else 'guia2', x - 0.05, x + 0.05, -0.05, 0.05, 0, TOP, M['acero'])
        caja('guia_cp', 2.15, 2.25, 0.5, 0.6, 0, TOP, M['acero'])
        self.cab = vacio('cabina_piv', (0, 0, 0.1))
        c = caja_hueca('cabina', -1.3, 1.3, -0.9, 0.9, 0, 2.6, 0.06, mat('cabina_m', (0.75, 0.72, 0.65), 0.6, 0.35))
        restar(c, [caja('hueco_puerta', -0.6, 0.6, -1.0, -0.8, 0.06, 2.3)])
        c.parent = self.cab
        self.puertas = []
        for s in (-1, 1):
            pu = caja(f'puerta_cab{s}', 0, s * 0.6, -0.95, -0.9, 0.06, 2.3, M['aluminio']) if s > 0 else caja(f'puerta_cab{s}', -0.6, 0, -0.95, -0.9, 0.06, 2.3, M['aluminio'])
            pu.parent = self.cab
            self.puertas.append((pu, s))
        for x in (-1.3, 1.3):
            caja('freno_seg' if x < 0 else 'freno_seg2', x - 0.1 * (1 if x < 0 else -1) - 0.08, x - 0.1 * (1 if x < 0 else -1) + 0.08, -0.15, 0.15, -0.1, 0.25, M['rojo']).parent = self.cab
        luz('luz_cabina', 'POINT', (0, 0, 2.3), 40, (1, 0.9, 0.7)).parent = self.cab
        self.cp = vacio('contrapeso_piv', (2.2, 0.2, 0))
        caja('contrapeso', -0.2, 0.2, -0.55, 0.55, 0, 2.0, M['acero_o']).parent = self.cp
        for k in range(1, 8):
            caja(f'lingote{k}', -0.21, 0.21, -0.56, 0.56, k * 0.25 - 0.01, k * 0.25 + 0.01, M['negro']).parent = self.cp
        caja('sala_maquinas', -1.8, 2.6, -1.2, 1.2, TOP + 1.3, TOP + 1.45, mat('hormigon2', (0.5, 0.5, 0.48), 0, 0.9))
        self.polea = vacio('polea_piv', (1.1, 0.2, TOP + 0.6))
        rueda_dentada('polea_asc', 0.5, 24, 0.3, M['acero_o'], eje='Y', alto_diente=0.04).parent = self.polea
        caja('marca_polea', -0.05, 0.05, -0.16, 0.16, 0.3, 0.48, M['amarillo']).parent = self.polea
        cil('motor_asc', 0.4, 0.8, (1.1, 0.85, TOP + 0.6), (math.pi / 2, 0, 0), M['azul'])
        caja('bancada', 0.3, 2.0, -0.5, 1.3, TOP - 0.05, TOP + 0.05, M['acero_o'])
        self.CABLE = M['acero_o']
        self.cable_c = cil('cables', 0.03, 1.0, (0, 0, 0), m=self.CABLE)
        self.cable_p = cil('cable_cp', 0.03, 1.0, (0, 0, 0), m=self.CABLE)
        for o, d in ((self._carcasas[0], (0, 2.4, 0)), (self.cab, (-0.4, -2.2, 0)), (self.cp, (1.4, -1.6, 0)), (self.polea, (0, -1.4, 1.2))):
            self.separa(o, d)
        self.z = 0.1

    def animar(self, a, p, t, f):
        if a == 'sube':
            z = lerp(0.1, H + 0.1, suave(p * 1.2))
        elif a == 'baja':
            z = lerp(2 * H + 0.1, H + 0.1, suave(p * 1.2))
        elif a == 'funciona':
            z = lerp(0.1, 2 * H + 0.1, suave(p))
        elif a == 'contrapeso':
            z = lerp(0.1, 2 * H, suave(p))
        elif a == 'freno':
            z = H + 1.2 - 0.3 * suave(p * 4)
        elif a == 'puertas':
            z = H + 0.1
        else:
            z = H + 0.1 + 0.4 * math.sin(t * 0.8)
        self.cab.location = (0, 0, z)
        clave(self.cab, 'location', f)
        zc = TOP - 2.0 - z + 0.2                    # el contrapeso hace lo contrario
        self.cp.location = (2.2, 0.2, zc)
        clave(self.cp, 'location', f)
        self.polea.rotation_euler = (0, -z / 0.5, 0)
        clave(self.polea, 'rotation_euler', f)
        for cab, x, top, bot in ((self.cable_c, 0.6, TOP + 0.6, z + 2.6), (self.cable_p, 1.6, TOP + 0.6, zc + 2.0)):
            cab.location = (x, 0.2, (top + bot) / 2)
            cab.scale = (1, 1, max(0.01, top - bot))
            clave(cab, 'location', f)
            clave(cab, 'scale', f)
        abre = suave((p - 0.3) * 3) if a == 'puertas' else 0.0
        for pu, s in self.puertas:
            pu.location = (s * 0.6 * abre, 0, 0)
            clave(pu, 'location', f)

    def plano(self, a, p, q, t):
        if a == 'general':
            return lerp(V(-6.5, -15, 8.5), V(-6.0, -14, 8.0), q), V(0.3, 0, 5.4), 40
        if a == 'polea':
            return lerp(V(-1.2, -3.2, TOP + 1.6), V(-0.9, -2.8, TOP + 1.4), q), V(1.1, 0.3, TOP + 0.4), 40
        if a == 'contrapeso':
            return lerp(V(5.0, -6.0, 6.0), V(4.6, -5.5, 5.6), q), V(1.6, 0, 4.6), 40
        if a in ('freno', 'de_cerca'):
            return lerp(V(-3.4, -3.4, H + 2.8), V(-3.0, -3.0, H + 2.4), q), V(-1.0, 0, H + 1.2), 40
        if a == 'puertas':
            return lerp(V(-0.6, -5.5, H + 1.6), V(-0.4, -4.8, H + 1.4), q), V(0, 0, H + 1.2), 40
        return None
