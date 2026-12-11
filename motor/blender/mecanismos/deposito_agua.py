"""Deposito elevado (torre de agua): de noche, cuando la luz es barata y casi nadie gasta, una bomba sube el agua al
deposito. De dia baja sola por la tuberia hasta las casas: la altura le da la presion (cada 10 m de altura, 1 bar), asi que
el grifo funciona aunque la bomba este apagada, y el deposito guarda reserva para picos de consumo y para los bomberos."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, caja_hueca, Flujo

XD = -2.5            # torre
ZT0, ZT1 = 5.2, 6.8  # fondo y techo del deposito
RT = 1.3
XC = 3.0             # casa


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La torre de agua junto a una casa, con la tuberia enterrada.',
        'por_dentro': 'El deposito y la casa se abren y se ve el agua dentro.',
        'funciona': 'De noche la bomba llena el deposito; de dia el agua baja sola al grifo.',
        'bombea': 'La bomba sube el agua por la columna y el nivel sube.',
        'baja': 'El agua baja por la tuberia y sale por el grifo de la casa.',
        'presion': 'Primer plano del manometro de la casa marcando la presion.',
        'deposito': 'Primer plano del deposito lleno en lo alto.',
        'despiece': 'Deposito, columna, bomba, tuberia y casa se separan.',
        'de_cerca': 'Primer plano del grifo con el chorro.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'deposito_d': 'el deposito',
        'agua_d': 'el agua guardada',
        'columna_d': 'la columna que lo sube',
        'bomba_d': 'la bomba',
        'tuberia_d': 'la tuberia enterrada',
        'casa_d': 'la casa',
        'grifo_d': 'el grifo',
        'manometro_d': 'el manometro (presion)',
    }
    CENTRO = (0, 0, 2.6)
    TAM = 4.2
    CERCA = 0.8

    def construir(self, opc):
        M = self.M
        HOR = ruido('hormigon_d', (0.6, 0.6, 0.57), (0.74, 0.73, 0.7), 9, rug=0.9)
        TIE = ruido('tierra_d', (0.36, 0.26, 0.17), (0.5, 0.38, 0.25), 6, rug=0.95)
        caja('cesped_d', -8, 8, -5, 5, -0.05, 0.0, mat('cesped_d', (0.3, 0.55, 0.22), 0, 0.9))
        caja('subsuelo_d', -8, 8, -5, 5, -1.2, -0.05, TIE)
        dep = self.carcasa(tubo('deposito_d', RT, RT - 0.08, ZT1 - ZT0, (XD, 0, (ZT0 + ZT1) / 2), M['blanco'], fondo=True, tapa=True))
        self.separa(dep, (0, 0, 1.4))
        cil('techo_d', RT + 0.1, 0.15, (XD, 0, ZT1 + 0.05), m=M['azul'])
        self.agua = cil('agua_d', RT - 0.1, 1.0, (0, 0, 0.5), m=M['agua'])
        self.agua.location = (XD, 0, ZT0 + 0.08)
        col = self.carcasa(tubo('columna_d', 0.45, 0.38, ZT0, (XD, 0, ZT0 / 2), HOR))
        self.separa(col, (-1.2, 0, 0))
        cil('tubo_sube_d', 0.1, ZT0, (XD + 0.15, 0, ZT0 / 2), m=M['acero_o'])
        cil('tubo_baja_d', 0.1, ZT0 + 1.0, (XD - 0.15, 0, ZT0 / 2 - 0.5), m=M['acero_o'])
        self.bomba = cil('bomba_d', 0.3, 0.5, (XD + 1.0, 0, 0.25), m=M['rojo'])
        self.separa(self.bomba, (0.6, -1.0, 0))
        curva('tuberia_d', [(XD - 0.15, 0, -0.5), (XC - 0.6, 0, -0.5), (XC - 0.6, 0, 0.9), (XC + 0.2, 0, 0.9)], 0.1, M['acero_o'], False)
        casa = self.carcasa(caja_hueca('casa_d', XC - 1.2, XC + 1.2, -1.0, 1.0, 0, 2.0, 0.1, mat('fachada_d', (0.9, 0.82, 0.68), 0, 0.8)))
        tej = extruir('tejado_d', [(XC - 1.4, 2.0), (XC + 1.4, 2.0), (XC, 3.0)], 2.2, M['rojo'])
        self.separa(casa, (1.2, 0, 0))
        self.separa(tej, (1.2, 0, 1.0))
        caja('grifo_d', XC + 0.15, XC + 0.45, -0.06, 0.06, 0.85, 0.95, M['acero'])
        caja('fregadero_d', XC - 0.1, XC + 0.9, -0.4, 0.4, 0.5, 0.6, M['acero'])
        cil('manometro_d', 0.18, 0.06, (XC - 0.6, -0.12, 1.25), (math.pi / 2, 0, 0), M['blanco'])
        self.aguja = caja('aguja_d', -0.01, 0.01, -0.005, 0.005, 0, 0.14, M['rojo'])
        self.aguja.location = (XC - 0.6, -0.16, 1.25)
        self.sube = Flujo('sube_d', [(XD + 1.0, 0, 0.3), (XD + 0.15, 0, 0.3), (XD + 0.15, 0, ZT0 + 0.3)], 14, M['aire'], 0.08)
        self.baja = Flujo('baja_d', [(XD - 0.15, 0, ZT0 + 0.1), (XD - 0.15, 0, -0.5), (XC - 0.6, 0, -0.5), (XC - 0.6, 0, 0.9), (XC + 0.4, 0, 0.9), (XC + 0.4, 0, 0.6)], 26, M['aire'], 0.08)
        self.chorro = Flujo('chorro_d', [(XC + 0.4, 0, 0.85), (XC + 0.4, 0, 0.6)], 6, M['agua'], 0.05)
        self.luna = esfera('luna_d', 0.5, (0, 0, -60), mat('luna_d', (0.9, 0.9, 1), 0, 0.5, (0.8, 0.85, 1), 3.0))
        self.sol = esfera('sol_d', 0.6, (0, 0, -60), mat('sol_d', (1, 0.7, 0.2), 0, 0.5, (1, 0.6, 0.15), 6.0))

    def fase(self, a, p):
        """(llenando, gastando, nivel 0..1)"""
        if a == 'funciona':
            return (p < 0.5, p >= 0.5, lerp(0.3, 0.95, suave(p * 2)) if p < 0.5 else lerp(0.95, 0.6, suave((p - 0.5) * 2)))
        if a == 'bombea':
            return True, False, lerp(0.3, 0.95, suave(p))
        if a in ('baja', 'presion', 'de_cerca'):
            return False, True, lerp(0.9, 0.75, p)
        return False, False, 0.85

    def animar(self, a, p, t, f):
        llena, gasta, nivel = self.fase(a, p)
        self.agua.scale = (1, 1, (ZT1 - ZT0 - 0.16) * nivel)
        clave(self.agua, 'scale', f)
        self.sube.mover(t, f, 0.3, llena)
        self.baja.mover(t, f, 0.25, gasta)
        self.chorro.mover(t, f, 1.2, gasta)
        self.bomba.rotation_euler = (0, 0, t * 6 if llena else 0)
        clave(self.bomba, 'rotation_euler', f)
        self.aguja.rotation_euler = (0, lerp(0.8, -0.8, nivel) if gasta or a == 'por_dentro' else 0.8, 0)
        clave(self.aguja, 'rotation_euler', f)
        self.luna.location = (-6, 4, 7.5) if llena else (0, 0, -60)
        self.sol.location = (5, 4, 7.5) if gasta else (0, 0, -60)
        clave(self.luna, 'location', f)
        clave(self.sol, 'location', f)

    def plano(self, a, p, q, t):
        if a in ('presion', 'de_cerca'):
            return lerp(V(XC + 0.6, -3.6, 1.6), V(XC + 0.4, -3.0, 1.4), q), V(XC, 0, 1.0), 45
        if a == 'deposito':
            return lerp(V(XD + 3.0, -5.0, ZT1 + 1.6), V(XD + 2.4, -4.2, ZT1 + 1.2), q), V(XD, 0, ZT0 + 0.6), 45
        if a == 'bombea':
            return lerp(V(XD + 4.0, -7.5, 3.0), V(XD + 3.4, -6.6, 3.6), q), V(XD, 0, 3.0), 45
        return None
