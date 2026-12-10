"""Secador de pelo en corte: el motor hace girar un ventilador que aspira aire por detras y lo empuja a traves de una
resistencia en espiral; el aire sale caliente por la boquilla."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, cono, helice, muelle, Flujo


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El secador entero, de lado.',
        'por_dentro': 'Se abre por la mitad: ventilador, motor y resistencia.',
        'funciona': 'Entra aire frio por detras y sale caliente por delante.',
        'ventilador': 'Primer plano del ventilador girando.',
        'resistencia': 'La resistencia en espiral se pone al rojo.',
        'aire': 'El aire azul se vuelve naranja al pasar por la resistencia.',
        'despiece': 'Carcasa, ventilador, motor y resistencia se separan.',
        'de_cerca': 'Primer plano de la espiral caliente.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'ventilador_s': 'el ventilador (aspira el aire)',
        'motor_s': 'el motor',
        'resistencia_s': 'la resistencia (calienta el aire)',
        'boquilla': 'la boquilla',
        'rejilla_s': 'la rejilla de entrada',
        'mango': 'el mango con el interruptor',
    }
    CENTRO = (0.2, 0, 0.3)
    TAM = 2.4
    ALEJA = 1.1

    def construir(self, opc):
        M = self.M
        ROSA = mat('rosa_s', (0.75, 0.2, 0.35), 0.1, 0.35)
        cue = self.carcasa(tubo('cuerpo_s', 0.62, 0.56, 3.0, (0, 0, 0), ROSA, rot=(0, math.pi / 2, 0)))
        cue.location = (0.3, 0, 0.9)
        boq = self.carcasa(cono('boquilla', 0.6, 0.4, 0.7, (2.15, 0, 0.9), (0, math.pi / 2, 0), ROSA))
        self.carcasa(caja('mango', -0.95, -0.35, -0.22, 0.22, -1.6, 0.5, ROSA))
        cil('interruptor', 0.08, 0.1, (-0.95, 0, -0.3), (0, math.pi / 2, 0), M['negro'])
        rej = self.carcasa(cil('rejilla_s', 0.6, 0.05, (-1.2, 0, 0.9), (0, math.pi / 2, 0), M['negro']))
        self.mot = cil('motor_s', 0.25, 0.55, (0, 0, 0), (0, math.pi / 2, 0), M['acero_o'])
        self.mot.location = (-0.45, 0, 0.9)
        self.ven = helice('ventilador_s', 6, 0.08, 0.52, 0.22, 0.03, 0.7, M['blanco'], 'X')
        self.ven.location = (-0.95, 0, 0.9)
        self.R = mat('res_s', (0.4, 0.2, 0.1), 0.4, 0.4, (1, 0.3, 0.04), 0.0)
        res = muelle('resistencia_s', 0.42, 1.5, 14, 0.02, self.R)
        res.rotation_euler = (0, math.pi / 2, 0)
        res.location = (0.1, 0, 0.9)
        caja('mica_s', 0.1, 1.6, -0.4, 0.4, 0.89, 0.91, mat('mica_s', (0.8, 0.75, 0.6), 0, 0.5))
        self.frio = Flujo('frio', [(-1.8, 0, 0.9), (-1.0, 0, 0.9), (0.1, 0, 0.9)], 10, M['aire'], 0.05)
        self.cal = Flujo('caliente', [(0.1, 0, 0.9), (1.8, 0, 0.9), (3.4, 0, 0.9)], 10, M['gas'], 0.05)
        self.frio2 = Flujo('frio2', [(-1.8, 0.25, 1.15), (-1.0, 0.25, 1.15), (0.1, 0.25, 1.15)], 8, M['aire'], 0.04)
        self.cal2 = Flujo('caliente2', [(0.1, 0.25, 1.15), (1.8, 0.2, 1.1), (3.4, 0.3, 1.2)], 8, M['gas'], 0.04)
        self.separa(cue, (0, 1.6, 0))
        self.separa(boq, (1.2, 0, 0))
        self.separa(rej, (-1.4, 0, 0))
        self.separa(self.ven, (-0.9, 0, 0.8))
        self.separa(self.mot, (-0.4, 0, 1.4))
        self.separa(res, (0.4, -1.0, 0.6))

    def animar(self, a, p, t, f):
        on = a not in ('general', 'lejos', 'despiece')
        self.ven.rotation_euler = (t * 14 if on else 0, 0, 0)
        clave(self.ven, 'rotation_euler', f)
        calor = suave(p * 2) if a == 'resistencia' else (1.0 if on else 0.0)
        brillo(self.R, (1, 0.3, 0.04), 0.85 * calor, f)
        for fl in (self.frio, self.cal, self.frio2, self.cal2):
            fl.mover(t, f, 0.5, on and a != 'ventilador')

    def plano(self, a, p, q, t):
        if a == 'ventilador':
            return lerp(V(-2.8, -2.6, 1.6), V(-2.4, -2.2, 1.4), q), V(-0.9, 0, 0.9), 45
        if a in ('de_cerca', 'resistencia'):
            return lerp(V(1.4, -3.0, 1.8), V(1.2, -2.6, 1.6), q), V(0.8, 0, 0.9), 45
        return None
