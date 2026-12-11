"""Olla a presion en corte: la tapa cierra hermetica con una goma; el vapor no puede salir, la presion sube y el agua
hierve a unos 120 grados en vez de 100, asi la comida se hace antes. La valvula deja escapar lo que sobra."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, anillo, Flujo


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La olla cerrada sobre el fuego.',
        'por_dentro': 'Se abre por la mitad: agua, comida, goma y valvulas.',
        'funciona': 'Hierve, sube la presion, salta el indicador y silba la valvula.',
        'cierre': 'La tapa gira y sus pestanas encajan bajo las del borde.',
        'hierve': 'El agua hierve y el vapor llena la olla.',
        'presion': 'La presion empuja y sube el indicador.',
        'valvula': 'Primer plano de la valvula soltando vapor.',
        'despiece': 'Tapa, goma, valvula y cuerpo se separan.',
        'de_cerca': 'Primer plano de la goma que cierra.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'cuerpo_o': 'el cuerpo de la olla',
        'tapa_o': 'la tapa',
        'goma_o': 'la goma (cierre hermetico)',
        'valvula_o': 'la valvula de trabajo',
        'indicador_o': 'el indicador de presion',
        'agua_o': 'el agua',
        'comida_o': 'la comida',
    }
    CENTRO = (0, 0, 1.2)
    TAM = 2.4

    def construir(self, opc):
        M = self.M
        cue = self.carcasa(tubo('cuerpo_o', 1.2, 1.14, 1.6, (0, 0, 0.8), M['acero'], fondo=True))
        for s in (-1, 1):
            caja(f'asa_o{s}', s * 1.2, s * 1.9, -0.12, 0.12, 1.4, 1.52, M['negro'])
        self.tapa = vacio('tapa_piv', (0, 0, 1.6))
        tp = self.carcasa(tubo('tapa_o', 1.25, 1.19, 0.25, (0, 0, 0.1), M['acero'], tapa=True))
        tp.parent = self.tapa
        goma = anillo('goma_o', 1.17, 0.04, (0, 0, 0.02), M['goma'])
        goma.parent = self.tapa
        caja('mango_o', 0, 1.8, -0.12, 0.12, 0.25, 0.4, M['negro']).parent = self.tapa
        for k in range(4):
            pe = caja(f'pestana_o{k}', 1.14, 1.3, -0.15, 0.15, -0.05, 0.02, M['acero'])
            pe.rotation_euler = (0, 0, k * math.pi / 2 + math.pi / 4)
            pe.parent = self.tapa
        cil('base_valvula', 0.08, 0.2, (0, 0, 0.32), m=M['acero_o']).parent = self.tapa
        self.val = cil('valvula_o', 0.13, 0.22, (0, 0, 0), m=M['acero_o'])
        self.val.location = (0, 0, 0.5)
        self.val.parent = self.tapa
        self.ind = cil('indicador_o', 0.05, 0.25, (0, 0, 0), m=M['rojo'])
        self.ind.location = (-0.6, 0, 0.2)
        self.ind.parent = self.tapa
        self.agua = cil('agua_o', 1.12, 1.0, (0, 0, 0.5), m=M['agua'])
        self.agua.location = (0, 0, 0.07)
        self.agua.scale = (1, 1, 0.7)
        for k, (x, y) in enumerate(((0.4, 0.3), (-0.3, 0.4), (0.1, 0.7))):
            esfera('comida_o' if k == 0 else f'comida_o{k}', 0.25, (x, y, 0.35), mat(f'patata{k}', (0.85, 0.7, 0.35), 0, 0.7), 24)
        self.llama = cil('fuego_o', 1.0, 0.15, (0, 0, 0), m=M['fuego'])
        self.llama.location = (0, 0, -0.25)
        cil('fogon_o', 1.3, 0.1, (0, 0, -0.38), m=M['acero_o'])
        VAP = mat('vapor_o', (0.9, 0.92, 0.95), 0, 0.4, (0.9, 0.92, 1), 0.45)
        self.burb = Flujo('burbuja_o', [(-0.6, 0.3, 0.1), (-0.6, 0.3, 0.75), (0.6, 0.3, 0.1), (0.6, 0.3, 0.75)], 10, VAP, 0.05)
        self.vapor = Flujo('vapor_dentro', [(-0.9, 0.2, 0.9), (0.0, 0.2, 1.5), (0.9, 0.2, 0.9), (0.0, 0.2, 1.2)], 8, VAP, 0.06, True)
        self.silbido = Flujo('silbido', [(0, 0, 2.15), (0.3, 0, 2.6), (0.8, 0, 3.3)], 8, VAP, 0.08)
        for o, d in ((self.tapa, (0, 0, 1.4)), (goma, (0, 0, 0.6)), (self.val, (0, 0, 0.8)), (cue, (0, 0, -0.4))):
            self.separa(o, d)

    def fases(self, a, p):
        """(giro de la tapa, hierve, presion 0..1, silba)"""
        if a == 'cierre':
            return 0.5 * (1 - suave(p * 1.3)), False, 0.0, False
        if a == 'hierve':
            return 0.0, True, 0.3 * p, False
        if a == 'presion':
            return 0.0, True, suave(p * 1.3), False
        if a in ('valvula', 'de_cerca'):
            return 0.0, True, 1.0, True
        if a == 'funciona':
            return 0.0, p > 0.1, suave((p - 0.2) * 2.5), p > 0.6
        if a == 'por_dentro':
            return 0.0, True, 0.5, False
        return 0.0, False, 0.0, False

    def animar(self, a, p, t, f):
        giro, hierve, pres, silba = self.fases(a, p)
        self.tapa.rotation_euler = (0, 0, giro)
        clave(self.tapa, 'rotation_euler', f)
        self.ind.location = (-0.6, 0, 0.2 + 0.18 * pres)
        clave(self.ind, 'location', f)
        self.val.location = (0, 0, 0.5 + (0.04 * abs(math.sin(t * 25)) if silba else 0.0))
        self.val.rotation_euler = (0, 0, t * 3 if silba else 0)
        clave(self.val, 'location', f)
        clave(self.val, 'rotation_euler', f)
        k = 1 + 0.08 * math.sin(t * 17) if a not in ('general', 'lejos', 'despiece', 'cierre') else 0.01
        self.llama.scale = (1, 1, k)
        clave(self.llama, 'scale', f)
        self.burb.mover(t, f, 0.8, hierve)
        self.vapor.mover(t, f, 0.25, hierve)
        self.silbido.mover(t, f, 1.0, silba)

    def plano(self, a, p, q, t):
        if a == 'valvula':
            return lerp(V(1.2, -2.6, 3.0), V(1.0, -2.2, 2.8), q), V(0, 0, 2.2), 45
        if a in ('cierre', 'de_cerca'):
            return lerp(V(2.4, -2.6, 2.4), V(2.1, -2.2, 2.2), q), V(1.0, 0, 1.6), 45
        if a == 'presion':
            return lerp(V(-1.6, -2.6, 2.6), V(-1.4, -2.2, 2.4), q), V(-0.6, 0, 1.9), 45
        return None
