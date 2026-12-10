"""Central hidroelectrica en una presa: el agua del embalse baja por la tuberia forzada, gana velocidad, hace girar la
turbina y el eje mueve el generador, que convierte ese giro en electricidad."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, caja_hueca, helice, anillo, Flujo

T = (3.4, 0, 0.6)          # turbina


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La presa con el embalse lleno y la central al pie.',
        'por_dentro': 'La presa y la central se abren por la mitad.',
        'funciona': 'El agua baja por la tuberia, gira la turbina y salen chispas de corriente.',
        'tuberia': 'El agua baja por la tuberia forzada cada vez mas rapido.',
        'turbina': 'Primer plano de la turbina girando con el agua.',
        'generador': 'El eje gira el iman dentro de las bobinas del generador.',
        'compuerta': 'La compuerta de toma se abre y deja pasar el agua.',
        'despiece': 'Presa, tuberia, turbina y generador se separan.',
        'de_cerca': 'Primer plano del agua saliendo al rio.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'muro_presa': 'el muro de la presa',
        'embalse': 'el embalse',
        'tuberia_forzada': 'la tuberia forzada',
        'turbina_p': 'la turbina',
        'generador_p': 'el generador',
        'compuerta_p': 'la compuerta de toma',
        'central': 'la central',
        'torre_p': 'la linea electrica',
    }
    CENTRO = (1.2, 0, 1.8)
    TAM = 4.6
    ALEJA = 1.1

    def construir(self, opc):
        M = self.M
        HOR = ruido('hormigon_p', (0.55, 0.55, 0.52), (0.7, 0.69, 0.66), 8, rug=0.9)
        muro = self.carcasa(extruir('muro_presa', [(-0.8, 0), (1.8, 0), (0.3, 4.2), (-0.6, 4.2)], 6.0, HOR))
        caja('embalse', -9, -0.72, -3, 3, -0.2, 3.7, M['agua'])
        caja('rio_p', 1.8, 9, -2, 2, -0.3, 0.25, M['agua'])
        caja('suelo_p', -9, 9, -4, 4, -0.5, -0.3, mat('tierra_p', (0.3, 0.25, 0.18), 0, 0.9))
        cen = self.carcasa(caja_hueca('central', 2.0, 4.8, -1.4, 1.4, -0.3, 2.6, 0.1, HOR))
        self.carcasa(caja('tejado_p', 1.9, 4.9, -1.5, 1.5, 2.6, 2.8, M['rojo']))
        curva('tuberia_forzada', [(-0.75, 0, 2.4), (0.0, 0, 2.2), (2.0, 0, 0.7), (2.8, 0, 0.6), (T[0] - 0.5, 0, T[2])], 0.32, M['acero_o'], False)
        self.comp = caja('compuerta_p', -0.85, -0.7, -0.5, 0.5, 1.9, 2.9, M['amarillo'])
        anillo('caracol', 0.7, 0.22, T, M['acero_o'])
        self.tur = helice('turbina_p', 12, 0.12, 0.55, 0.25, 0.04, 0.9, M['laton'], 'Z')
        self.tur.location = T
        self.eje = cil('eje_p', 0.08, 1.6, (0, 0, 0.8), m=M['acero'])
        self.eje.location = T
        gen = self.carcasa(tubo('generador_p', 0.62, 0.5, 0.7, (T[0], 0, T[2] + 1.45), M['acero_o'], tapa=True))
        self.rot = cil('rotor_p', 0.42, 0.72, (0, 0, 0), m=M['cobre'])
        self.rot.location = (T[0], 0, T[2] + 1.45)
        caja('polo_p', -0.08, 0.08, -0.44, 0.44, -0.3, 0.3, M['rojo']).parent = self.rot
        curva('aspirador', [(T[0], 0, T[2] - 0.2), (T[0], 0, 0.0), (T[0] + 1.6, 0, 0.0)], 0.25, M['acero_o'], False)
        cil('torre_p', 0.08, 4.0, (6.4, 1.2, 1.7), m=M['acero'])
        caja('cruceta_p', 5.6, 7.2, 1.15, 1.25, 3.5, 3.6, M['acero'])
        curva('cable_p', [(T[0] + 0.6, 0, T[2] + 1.6), (4.8, 0.5, 2.4), (6.4, 1.2, 3.55)], 0.03, M['negro'])
        CHI = mat('chispa_p', (1, 0.9, 0.3), 0, 0.3, (1, 0.85, 0.2), 0.9)
        self.cor = Flujo('corriente_p', [(T[0] + 0.6, 0, T[2] + 1.6), (4.8, 0.5, 2.4), (6.4, 1.2, 3.55), (8.5, 1.2, 3.55)], 10, CHI, 0.05)
        self.agua = Flujo('agua_p', [(-3.0, 0, 2.6), (-0.75, 0, 2.4), (0.0, 0, 2.2), (2.0, 0, 0.7), (2.8, 0, 0.6), (T[0], 0, T[2]), (T[0], 0, 0.0), (T[0] + 1.6, 0, 0.0), (7.0, 0, 0.15)], 24, M['aire'], 0.09)
        for o, d in ((cen, (0, 2.0, 0)), (muro, (0, 2.4, 0)), (self.tur, (0, -1.6, -0.4)), (self.rot, (0, -1.4, 1.2)), (gen, (0, 1.2, 1.4)), (self.comp, (0, -1.2, 1.0))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        abierta = suave(p * 2) if a == 'compuerta' else (0.0 if a in ('general', 'lejos', 'despiece') else 1.0)
        self.comp.location = (0, 0, 1.0 * abierta)
        clave(self.comp, 'location', f)
        w = t * 6 * abierta
        for o in (self.tur, self.eje, self.rot):
            o.rotation_euler = (0, 0, w)
            clave(o, 'rotation_euler', f)
        self.agua.mover(t, f, 0.25, abierta > 0.3)
        self.cor.mover(t, f, 0.5, abierta > 0.6 and a not in ('tuberia', 'compuerta'))

    def plano(self, a, p, q, t):
        if a == 'turbina':
            return lerp(V(5.0, -3.4, 2.0), V(4.6, -3.0, 1.8), q), V(T[0], 0, T[2] + 0.2), 45
        if a == 'generador':
            return lerp(V(5.0, -3.4, 3.4), V(4.6, -3.0, 3.2), q), V(T[0], 0, T[2] + 1.4), 45
        if a == 'compuerta':
            return lerp(V(-3.0, -4.4, 4.4), V(-2.6, -4.0, 4.2), q), V(-0.7, 0, 2.4), 45
        if a == 'tuberia':
            return lerp(V(0.2, -6.0, 3.4), V(0.4, -5.4, 3.0), q), V(1.0, 0, 1.4), 45
        if a == 'de_cerca':
            return lerp(V(6.4, -4.0, 1.6), V(6.0, -3.6, 1.4), q), V(4.6, 0, 0.2), 45
        return None
