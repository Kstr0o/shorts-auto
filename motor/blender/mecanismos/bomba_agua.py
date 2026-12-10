"""Bomba centrifuga en corte: el agua entra por el centro, el rodete la lanza hacia fuera y la voluta la lleva a la salida."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, helice, Flujo

RV = 1.35         # radio de la voluta
ZS = 3.6          # altura del deposito de arriba


def espiral(fase):
    pts = [(0.25 * math.cos(fase), -1.6, 0.25 * math.sin(fase)), (0.15 * math.cos(fase), -0.1, 0.15 * math.sin(fase))]
    for k in range(1, 15):
        u = k / 14
        a = fase - u * 1.6 * math.pi
        r = 0.2 + u * (RV - 0.4)
        pts.append((r * math.cos(a), 0.05, r * math.sin(a)))
    a = fase - 1.6 * math.pi
    pts += [(RV - 0.2, 0.05, 0.4), (RV - 0.2, 0.05, 1.6), (RV - 0.2, 0.05, ZS), (RV - 0.6, 0.05, ZS + 0.4)]
    return pts


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La bomba con su motor, el tubo de entrada y el de salida.',
        'por_dentro': 'La voluta se abre: el rodete con sus palas.',
        'funciona': 'El rodete gira, el agua entra por el centro y sale disparada por arriba.',
        'rodete': 'Primer plano del rodete girando muy rapido.',
        'espiral': 'El agua da vueltas por la voluta, cada vez mas ancha, hasta la salida.',
        'entrada': 'El agua entra por el centro del rodete.',
        'salida': 'El agua sube por el tubo de salida hasta el deposito.',
        'despiece': 'Voluta, rodete, eje y motor se separan.',
        'de_cerca': 'Primer plano de las palas lanzando el agua hacia fuera.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'voluta': 'la voluta (la caja en espiral)',
        'rodete': 'el rodete (gira y lanza el agua)',
        'eje_b': 'el eje del motor',
        'motor_b': 'el motor',
        'entrada_b': 'el tubo de entrada',
        'salida_b': 'el tubo de salida',
        'deposito_b': 'el deposito',
        'agua00': 'el agua',
    }
    CENTRO = (0.4, 0, 1.0)
    TAM = 3.0
    ALEJA = 1.35

    def construir(self, opc):
        M = self.M
        vo = tubo('voluta', RV, RV - 0.1, 0.6, (0, 0, 0), M['azul'], rot=(math.pi / 2, 0, 0), fondo=True, tapa=True)
        restar(vo, [cil('h', 0.3, 1, (0, -0.5, 0), rot=(math.pi / 2, 0, 0))])
        self.carcasa(vo)
        self.carcasa(tubo('entrada_b', 0.32, 0.26, 1.6, (0, -1.1, 0), M['acero'], rot=(math.pi / 2, 0, 0)))
        self.carcasa(tubo('salida_b', 0.25, 0.19, ZS - 0.5, (RV - 0.2, 0, 0.5 + (ZS - 0.5) / 2), M['acero']))
        self.carcasa(tubo('deposito_b', 0.9, 0.85, 1.2, (RV - 0.2, 0, ZS + 0.5), M['vidrio'], fondo=True))
        self.agua_dep = cil('agua_dep', 0.84, 1.0, (0, 0, 0), m=M['agua'])
        self.rod = vacio('rodete_piv')
        helice('rodete', 7, 0.22, RV - 0.2, 0.42, 0.05, 0.0, M['laton'], eje='Y').parent = self.rod
        cil('disco_rodete', RV - 0.18, 0.05, (0, 0.23, 0), rot=(math.pi / 2, 0, 0), m=M['laton']).parent = self.rod
        cil('eje_b', 0.08, 2.0, (0, 1.2, 0), rot=(math.pi / 2, 0, 0), m=M['acero']).parent = self.rod
        caja('raya_eje', -0.09, 0.09, 1.6, 1.9, 0.06, 0.1, M['amarillo']).parent = self.rod
        cil('motor_b', 0.7, 1.4, (0, 2.6, 0), rot=(math.pi / 2, 0, 0), m=M['acero_o'])
        caja('pata_b', -0.8, 0.8, -0.5, 3.4, -RV - 0.3, -0.7, M['negro'])
        self.flujos = [Flujo(f'agua{k}' if k else 'agua0', espiral(k * 2 * math.pi / 3), 14, M['aire'], 0.06) for k in range(3)]
        self.ang = 0.0
        for o, d in ((vo, (0, -1.6, 0)), (self.rod, (0, -0.8, 1.6)), (bpy.data.objects['motor_b'], (0, 1.4, 0))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        on = a not in ('general', 'lejos', 'despiece')
        self.ang += (9.0 if on else 0) / FPS
        self.rod.rotation_euler = (0, self.ang, 0)
        clave(self.rod, 'rotation_euler', f)
        for fl in self.flujos:
            fl.mover(t, f, 0.25, on and a != 'rodete')
        nivel = 0.3 + (0.7 * suave(p) if a in ('salida', 'funciona') else 0.3)
        self.agua_dep.location = (RV - 0.2, 0.0, ZS - 0.05 + nivel / 2)
        self.agua_dep.scale = (1, 1, nivel)
        clave(self.agua_dep, 'location', f)
        clave(self.agua_dep, 'scale', f)

    def plano(self, a, p, q, t):
        if a in ('rodete', 'de_cerca', 'espiral'):
            return lerp(V(1.2, -4.8, 1.0), V(1.0, -4.2, 0.8), q), V(0.1, 0, 0), 40
        if a == 'entrada':
            return lerp(V(-2.8, -4.4, 1.0), V(-2.4, -3.9, 0.8), q), V(0, -0.8, 0), 40
        if a == 'salida':
            return lerp(V(3.8, -6.0, 3.0), V(3.4, -5.4, 2.8), q), V(1.0, 0, 2.6), 40
        return None
