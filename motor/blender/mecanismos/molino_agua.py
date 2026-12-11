"""Molino de agua: el agua cae sobre los cangilones de la rueda y la hace girar; dentro del molino unos engranajes pasan
el giro a un eje vertical que mueve la piedra de arriba y muele el grano contra la de abajo."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, anillo, rueda_dentada, cono, Flujo

R = 1.6                     # radio de la rueda
ZR = 1.9                    # altura del eje
YH = 1.6                    # la casa empieza aqui (eje Y)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El molino de piedra con la rueda de agua al lado.',
        'por_dentro': 'La casa se abre: engranajes y piedras de moler.',
        'funciona': 'El agua mueve la rueda y la piedra muele el grano.',
        'rueda': 'El agua cae en los cangilones y su peso hace girar la rueda.',
        'engranajes': 'Primer plano de los engranajes que cambian el giro de horizontal a vertical.',
        'piedras': 'La piedra de arriba gira sobre la de abajo y sale harina.',
        'despiece': 'Rueda, engranajes, eje y piedras se separan.',
        'de_cerca': 'Primer plano del agua cayendo.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'rueda_agua': 'la rueda hidraulica',
        'canal_m': 'el canal que trae el agua',
        'rueda_foso': 'la rueda dentada grande',
        'linterna': 'el pinon (pasa el giro al eje vertical)',
        'piedra_volandera': 'la piedra que gira',
        'piedra_fija': 'la piedra fija',
        'tolva': 'la tolva del grano',
    }
    CENTRO = (0, 1.4, 2.4)
    TAM = 3.8
    ALEJA = 1.1

    def construir(self, opc):
        M = self.M
        MAD = mat('madera_m', (0.35, 0.2, 0.1), 0, 0.6)
        PIE = ruido('piedra_m', (0.45, 0.43, 0.4), (0.6, 0.58, 0.55), 6, rug=0.9)
        casa = self.carcasa(caja_hueca('casa_m', -1.8, 1.8, YH - 0.5, YH + 2.6, 0, 6.0, 0.12, PIE))
        restar(casa, [caja('hueco_eje', -0.3, 0.3, YH - 0.7, YH - 0.2, ZR - 0.3, ZR + 0.3)])
        self.rue = vacio('rueda_piv', (0, 0, ZR))
        for y in (-0.4, 0.4):
            anillo('rueda_agua' if y < 0 else 'aro_m2', R, 0.06, (0, y, 0), MAD, (math.pi / 2, 0, 0)).parent = self.rue
        for k in range(16):
            a = 2 * math.pi * k / 16
            c = caja(f'cangilon{k}', R - 0.45, R, -0.42, 0.42, -0.03, 0.03, MAD)
            c.rotation_euler = (0, a, 0)
            c.parent = self.rue
            if k % 2 == 0:
                r = caja(f'radio_m{k}', 0, R, -0.05, 0.05, -0.04, 0.04, MAD)
                r.rotation_euler = (0, a, 0)
                r.parent = self.rue
        cil('eje_m', 0.1, YH + 1.4, (0, (YH + 1.4) / 2 - 0.5, 0), (math.pi / 2, 0, 0), M['acero_o']).parent = self.rue
        self.fos = rueda_dentada('rueda_foso', 1.0, 28, 0.15, MAD, 'Y')
        self.fos.location = (0, YH + 0.4, ZR)
        self.lin = rueda_dentada('linterna', 0.4, 10, 0.15, MAD, 'Z')
        self.lin.location = (0, YH + 0.4 + 0.42, ZR + 1.05)
        self.vert = vacio('eje_vert', (0, YH + 0.82, 0))
        cil('eje_vertical', 0.08, 1.6, (0, 0, ZR + 1.8), m=M['acero_o']).parent = self.vert
        cil('piedra_fija', 0.95, 0.3, (0, YH + 0.82, ZR + 2.45), m=PIE)
        self.vol = cil('piedra_volandera', 0.95, 0.3, (0, 0, 0), m=PIE)
        self.vol.location = (0, YH + 0.82, ZR + 2.78)
        caja('marca_piedra', 0.2, 0.9, -0.05, 0.05, 0.15, 0.17, M['negro']).parent = self.vol
        cono('tolva', 0.12, 0.6, 0.7, (0, YH + 0.82, ZR + 3.5), m=MAD)
        caja_hueca('canal_m', -3.6, -0.3, -0.45, 0.45, ZR + R + 0.1, ZR + R + 0.4, 0.05, MAD, abierta_arriba=True)
        caja('rio', -6, 6, -3, 1.0, -0.2, 0.0, M['agua'])
        self.agua = Flujo('agua_m', [(-3.6, 0, ZR + R + 0.25), (-0.4, 0, ZR + R + 0.25), (0.3, 0, ZR + R - 0.1), (1.4, 0, ZR + 0.8), (1.7, 0, ZR - 0.4), (1.0, 0, ZR - 1.5), (0.5, 0, 0.0)], 18, M['aire'], 0.08)
        HAR = mat('harina', (0.95, 0.93, 0.88), 0, 0.9)
        self.harina = Flujo('harina', [(0.9, YH + 0.82, ZR + 2.5), (1.2, YH + 0.82, ZR + 2.3), (1.25, YH + 0.82, ZR + 1.3)], 8, HAR, 0.045)
        for o, d in ((casa, (0, 2.0, 0)), (self.rue, (0, -1.4, 0)), (self.fos, (0, 0, -0.8)), (self.lin, (0, 0, 0.7)),
                     (self.vol, (0, 0, 1.6)), (self.vert, (0, 0, 0.3))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        on = a not in ('general', 'lejos', 'despiece')
        w = t * 0.8 if on else 0.0
        self.rue.rotation_euler = (0, w, 0)
        self.fos.rotation_euler = (0, w, 0)
        g = w * 28 / 10
        self.lin.rotation_euler = (0, 0, g)
        self.vert.rotation_euler = (0, 0, g)
        self.vol.rotation_euler = (0, 0, g)
        for o in (self.rue, self.fos, self.lin, self.vert, self.vol):
            clave(o, 'rotation_euler', f)
        self.agua.mover(t, f, 0.4, a != 'despiece')
        self.harina.mover(t, f, 0.5, on and a != 'rueda')

    def plano(self, a, p, q, t):
        if a in ('de_cerca', 'rueda'):
            return lerp(V(2.6, -5.0, 3.4), V(2.2, -4.4, 3.2), q), V(0.4, 0, ZR + 0.6), 45
        if a == 'engranajes':
            return lerp(V(2.2, -2.4, ZR + 1.6), V(1.9, -2.0, ZR + 1.4), q), V(0, YH + 0.5, ZR + 0.7), 45
        if a == 'piedras':
            return lerp(V(2.4, -2.0, ZR + 3.6), V(2.0, -1.6, ZR + 3.4), q), V(0, YH + 0.8, ZR + 2.6), 45
        return None
