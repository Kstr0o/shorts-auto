"""Sacacorchos de alas: al girar la manivela, la espiral entra en el corcho y el eje baja; el eje tiene dientes que hacen
subir las dos alas. Al empujar las alas hacia abajo, los dientes suben el eje y el corcho sale de la botella."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, rueda_dentada, curva

ZB = 3.0                   # boca de la botella
RP = 0.22                  # radio de los pinones de las alas
BAJA = 0.9                 # cuanto entra la espiral


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El sacacorchos puesto sobre la botella, con las alas bajadas.',
        'por_dentro': 'El cuerpo y el cuello de la botella se abren por la mitad.',
        'funciona': 'Gira, la espiral entra, suben las alas; se bajan y sale el corcho.',
        'enrosca': 'La espiral entra en el corcho y las alas suben.',
        'alas': 'Primer plano: los dientes del eje mueven los engranajes de las alas.',
        'saca': 'Al bajar las alas, el eje sube y arrastra el corcho.',
        'despiece': 'Cuerpo, eje con espiral, alas y corcho se separan.',
        'de_cerca': 'Primer plano de la espiral dentro del corcho.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'cuerpo_s': 'el cuerpo (se apoya en la botella)',
        'eje_s': 'el eje con dientes (cremallera)',
        'espiral': 'la espiral (se clava en el corcho)',
        'ala_i': 'el ala',
        'manivela': 'la manivela',
        'corcho': 'el corcho',
        'botella': 'la botella',
    }
    CENTRO = (0, 0, 3.4)
    TAM = 2.6

    def construir(self, opc):
        M = self.M
        VID = mat('vidrio_b', (0.1, 0.35, 0.15), 0, 0.05, vidrio=0.8, alfa=0.5)
        bot = self.carcasa(tubo('botella', 0.75, 0.68, 2.0, (0, 0, 1.0), VID, fondo=True))
        cue_b = self.carcasa(tubo('cuello', 0.3, 0.24, 1.2, (0, 0, ZB - 0.6), VID))
        self.carcasa(tubo('hombro_b', 0.75, 0.3, 0.3, (0, 0, 2.15), VID))
        self.corcho = cil('corcho', 0.24, 0.8, (0, 0, 0), m=ruido('corcho_m', (0.65, 0.48, 0.3), (0.8, 0.62, 0.4), 25, rug=0.9))
        cue = self.carcasa(tubo('cuerpo_s', 0.36, 0.31, 1.2, (0, 0, ZB + 0.55), M['acero']))
        self.eje = vacio('eje_piv', (0, 0, 0))
        cil('eje_s', 0.08, 1.6, (0, 0, ZB + 1.35), m=M['acero']).parent = self.eje
        for k in range(10):
            caja(f'diente_e{k}', -0.12, 0.12, -0.04, 0.04, ZB + 0.75 + k * 0.1, ZB + 0.79 + k * 0.1, M['acero']).parent = self.eje
        pts = [(0.12 * math.cos(i * 0.5), 0.12 * math.sin(i * 0.5), ZB + 1.1 - 1.0 * i / 60) for i in range(61)]   # punta justo encima del corcho
        curva('espiral', pts, 0.025, M['acero'], False).parent = self.eje
        caja('manivela', -0.5, 0.5, -0.05, 0.05, ZB + 2.15, ZB + 2.25, M['negro']).parent = self.eje
        self.alas = []
        for s, n in ((-1, 'ala_i'), (1, 'ala_d')):
            piv = vacio(f'{n}_piv', (s * (RP + 0.1), 0, ZB + 1.05))
            rd = rueda_dentada(f'pinon_{n}', RP, 10, 0.12, M['acero'], 'Y')
            rd.parent = piv
            br = caja(n, 0, 1.3, -0.06, 0.06, -0.05, 0.05, M['acero'])
            br.parent = piv
            caja(f'punta_{n}', 1.2, 1.4, -0.09, 0.09, -0.08, 0.08, M['negro']).parent = piv
            self.alas.append((piv, s))
        for o, d in ((cue, (0, 1.0, 0)), (self.eje, (0, -0.8, 1.4)), (self.corcho, (0, 0, 0.0)), (bot, (0, 1.4, -0.6)), (cue_b, (0, 1.4, -0.6))):
            self.separa(o, d)

    def fases(self, a, p):
        """(cuanto ha bajado el eje 0..1, cuanto ha salido el corcho 0..1, vueltas)"""
        if a == 'enrosca':
            k = suave(p * 1.3)
            return k, 0.0, k
        if a == 'saca':
            k = suave(p * 1.3)
            return 1 - k, k, 1.0
        if a == 'funciona':
            if p < 0.5:
                k = suave(p * 2.2)
                return k, 0.0, k
            k = suave((p - 0.5) * 2.2)
            return 1 - k, k, 1.0
        if a in ('alas', 'de_cerca'):
            return 0.6 + 0.3 * math.sin(p * math.pi), 0.0, 0.6
        return 0.0, 0.0, 0.0

    def animar(self, a, p, t, f):
        baja, sale, vueltas = self.fases(a, p)
        self.eje.location = (0, 0, -BAJA * baja)
        self.eje.rotation_euler = (0, 0, -vueltas * 2 * math.pi * 3)
        clave(self.eje, 'location', f)
        clave(self.eje, 'rotation_euler', f)
        self.corcho.location = (0, 0, ZB - 0.4 + BAJA * sale)
        clave(self.corcho, 'location', f)
        e = -1.0 + 2.0 * baja                  # el eje baja: las alas suben (angulo sobre la horizontal)
        for piv, s in self.alas:
            piv.rotation_euler = (0, -e, math.pi if s < 0 else 0)
            clave(piv, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a == 'alas':
            return lerp(V(1.4, -2.8, ZB + 1.6), V(1.2, -2.4, ZB + 1.4), q), V(0, 0, ZB + 1.05), 45
        if a == 'de_cerca':
            return lerp(V(1.2, -2.6, ZB + 0.2), V(1.0, -2.2, ZB + 0.1), q), V(0, 0, ZB - 0.2), 45
        return None
