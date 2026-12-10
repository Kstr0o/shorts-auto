"""Tecla de un piano de cola en corte: la tecla es una palanca; al bajarla, su otro extremo empuja el mecanismo que lanza
el martillo contra la cuerda, a la vez que levanta el apagador. El martillo rebota y la cuerda sigue sonando."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, anillo

TH = 0.09                  # giro maximo de la tecla
ZC = 1.55                  # altura de la cuerda
HP = (1.7, 0, 0.95)        # eje del martillo


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El piano cerrado con una tecla a la vista.',
        'por_dentro': 'La caja se abre: tecla, martillo, cuerda y apagador.',
        'funciona': 'Se pulsa la tecla, el martillo golpea y la cuerda suena.',
        'pulsa': 'La tecla baja como un balancin y su otro extremo sube.',
        'martillo': 'Primer plano del martillo lanzado contra la cuerda.',
        'apagador': 'El apagador se levanta para dejar vibrar la cuerda.',
        'cuerda': 'La cuerda vibra y sale el sonido.',
        'despiece': 'Tecla, martillo, apagador y cuerda se separan.',
        'de_cerca': 'Primer plano del fieltro del martillo.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'tecla_p': 'la tecla (una palanca)',
        'balancin': 'el punto de apoyo',
        'martillo_p': 'el martillo con fieltro',
        'cuerda_p': 'la cuerda',
        'apagador': 'el apagador',
        'caja_p': 'la caja del piano',
    }
    CENTRO = (0.8, 0, 1.0)
    TAM = 2.8

    def construir(self, opc):
        M = self.M
        NEG = mat('laca', (0.02, 0.02, 0.025), 0.1, 0.15)
        MAD = mat('madera_p', (0.6, 0.45, 0.28), 0, 0.5)
        FIE = mat('fieltro', (0.85, 0.82, 0.7), 0, 0.9)
        cj = self.carcasa(caja_hueca('caja_p', -1.2, 4.4, -0.8, 0.8, 0.2, 2.1, 0.08, NEG))
        caja('balancin', -0.06, 0.06, -0.3, 0.3, 0.2, 0.5, MAD)
        self.tec = vacio('tecla_piv', (0, 0, 0.55))
        caja('tecla_p', -2.2, 1.4, -0.22, 0.22, -0.05, 0.08, MAD).parent = self.tec
        caja('marfil', -2.2, -0.8, -0.23, 0.23, 0.08, 0.14, M['blanco']).parent = self.tec
        caja('piloto', 1.2, 1.3, -0.05, 0.05, 0.08, 0.32, MAD).parent = self.tec
        self.mar = vacio('martillo_piv', HP)
        caja('mango_p', -1.15, 0, -0.03, 0.03, -0.03, 0.03, MAD).parent = self.mar
        cil('martillo_p', 0.13, 0.12, (-1.15, 0, 0.12), (math.pi / 2, 0, 0), FIE).parent = self.mar
        caja('cabeza_m', -1.2, -1.1, -0.06, 0.06, 0, 0.08, MAD).parent = self.mar
        self.cue = cil('cuerda_p', 0.015, 5.0, (0, 0, 0), (0, math.pi / 2, 0), M['acero'])
        self.cue.location = (1.8, 0, ZC)
        self.apa = caja('apagador', 0.9, 1.2, -0.12, 0.12, ZC + 0.02, ZC + 0.25, FIE)
        cil('clavija', 0.05, 0.4, (4.2, 0, ZC), m=M['acero'])
        self.ondas = [anillo(f'onda{k}', 0.5, 0.015, (0, 0, 0), mat(f'onda_m{k}', (0.9, 0.9, 1.0), 0, 0.3, (0.6, 0.8, 1.0), 0.7), (math.pi / 2, 0, 0)) for k in range(3)]
        for o, d in ((cj, (0, 1.6, 0)), (self.tec, (0, -1.2, -0.3)), (self.mar, (0, -0.8, 0.5)), (self.apa, (0, 0, 0.9)), (self.cue, (0, 0, 1.4))):
            self.separa(o, d)

    def fases(self, a, p):
        """(tecla 0..1, martillo 0..1, vibracion 0..1)"""
        if a in ('funciona', 'martillo', 'de_cerca'):
            k = suave(p * 4)
            golpe = k if p < 0.28 else 0.75
            return k if p < 0.7 else 1 - suave((p - 0.7) * 4), golpe if p < 0.7 else 1 - suave((p - 0.7) * 4), (1.0 if p > 0.25 else 0.0) * max(0.0, 1 - (p - 0.25) * 0.8)
        if a == 'pulsa':
            k = suave(p * 1.5)
            return k, 0.75 * k, 0.0
        if a in ('apagador', 'cuerda'):
            return 1.0, 0.75, 1.0
        return 0.0, 0.0, 0.0

    def animar(self, a, p, t, f):
        k, m, vib = self.fases(a, p)
        self.tec.rotation_euler = (0, -TH * k, 0)          # baja la parte de delante (x negativa)
        clave(self.tec, 'rotation_euler', f)
        self.mar.rotation_euler = (0, 0.34 * m, 0)
        clave(self.mar, 'rotation_euler', f)
        self.apa.location = (0, 0, 0.35 * k)
        clave(self.apa, 'location', f)
        self.cue.scale = (1, 1 + 2.5 * vib * abs(math.sin(t * 40)), 1 + 2.5 * vib * abs(math.sin(t * 40 + 1)))
        clave(self.cue, 'scale', f)
        for j, o in enumerate(self.ondas):
            u = (t * 0.8 + j / 3) % 1.0
            r = 0.3 + 2.0 * u
            o.location = (0.55, 0, ZC + 0.6) if vib > 0.05 else (0, 0, -60)
            o.scale = (r, r, r)
            clave(o, 'location', f)
            clave(o, 'scale', f)

    def plano(self, a, p, q, t):
        if a in ('martillo', 'de_cerca'):
            return lerp(V(1.4, -2.6, 1.8), V(1.2, -2.2, 1.6), q), V(0.6, 0, 1.25), 45
        if a == 'apagador':
            return lerp(V(2.0, -2.6, 2.4), V(1.8, -2.2, 2.2), q), V(1.0, 0, ZC + 0.1), 45
        if a == 'pulsa':
            return lerp(V(-0.6, -4.0, 1.6), V(-0.4, -3.6, 1.4), q), V(-0.2, 0, 0.6), 45
        return None
