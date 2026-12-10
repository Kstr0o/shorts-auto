"""Virus con espigas (tipo corona): flota, ataca a una celula, se multiplica, los anticuerpos lo rodean y se rompe."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


def puntos_esfera(n):
    g = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - z * z)
        yield V(r * math.cos(g * i), r * math.sin(g * i), z)


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El virus flotando y girando, con sus espigas.',
        'de_cerca': 'Primer plano de la superficie y las espigas.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja: el virus es diminuto.',
        'ataca': 'El virus se acerca a una celula enorme y se pega a ella.',
        'multiplica': 'Aparecen copias del virus alrededor, cada vez mas.',
        'anticuerpos': 'Anticuerpos en forma de Y llegan y se le pegan por todos lados.',
        'muere': 'El virus se encoge, se apaga y se rompe en trozos.',
    }
    TAM = 1.6
    GIRO = 0.3

    def _virus(self, nombre):
        v = vacio(nombre)
        esfera(nombre + '_c', 1.0, (0, 0, 0), self.CAPA, 48).parent = v
        for d in puntos_esfera(48):
            c = cil('espiga', 0.04, 0.35, (0, 0, 0), m=self.ESP, v=8)
            c.location = d * 1.15
            c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
            c.parent = v
            b = esfera('punta', 0.09, d * 1.35, self.PUNTA, 12)
            b.parent = v
        return v

    def construir(self, opc):
        random.seed(5)
        self.CAPA = ruido('capa', (0.55, 0.6, 0.65), (0.75, 0.8, 0.85), 8, 0, 0.5, bultos=0.4)
        self.ESP = mat('espiga', (0.85, 0.15, 0.12), 0, 0.4)
        self.PUNTA = mat('punta', (0.95, 0.25, 0.15), 0, 0.3, (1, 0.2, 0.1), 1.0)
        ANTI = mat('anticuerpo', (0.95, 0.85, 0.3), 0.3, 0.3, (1, 0.8, 0.2), 0.5)
        CEL = ruido('celula', (0.25, 0.55, 0.45), (0.45, 0.75, 0.6), 4, 0, 0.3, bultos=0.3)
        self.v = self._virus('virus')
        self.v.parent = self.piv
        self.cel = esfera('celula', 5.0, (0, 9, 0), CEL, 96)
        self.copias = []
        for k in range(10):
            c = copia(self.v)
            c.parent = None
            a, r = k * 2.4, 3.2 + 0.4 * (k % 3)
            c.location = V(r * math.cos(a), 1.5 + r * math.sin(a), 1.5 * math.sin(k * 1.3))
            self.copias.append(c)
        self.anti = []
        for d in list(puntos_esfera(12)):
            y = vacio('anti')
            cil('tallo', 0.06, 0.5, (0, 0, 0.25), m=ANTI, v=12).parent = y
            for s in (-1, 1):
                b = cil('brazo', 0.05, 0.4, (0, 0, 0), m=ANTI, v=12)
                b.location = (s * 0.13, 0, 0.62)
                b.rotation_euler = (0, s * 0.6, 0)
                b.parent = y
            self.anti.append((y, d))

    def animar(self, a, p, t, f):
        q = suave(p)
        # el virus va hacia la celula en "ataca"
        self.piv.location = lerp(V(0, 0, 0), V(0, 3.4, 0), q) if a == 'ataca' else V(0, 0, 0)
        k = lerp(1, 0.25, q) if a == 'muere' else 1.0
        self.piv.scale = (k, k, k)
        clave(self.piv, 'location', f)
        clave(self.piv, 'scale', f)
        brillo(self.PUNTA, (1, 0.2, 0.1), 0 if a == 'muere' else 1.0, f)
        self.cel.hide_render = a != 'ataca'
        self.cel.keyframe_insert('hide_render', frame=f)
        for i, c in enumerate(self.copias):
            s = suave(q * 1.6 - i / 10) if a == 'multiplica' else 0.0
            c.scale = (s, s, s)
            c.rotation_euler = (t * 0.4 + i, t * 0.3, 0)
            clave(c, 'scale', f)
            clave(c, 'rotation_euler', f)
        for i, (y, d) in enumerate(self.anti):
            if a == 'anticuerpos':
                u = suave(q * 1.5 - i / 24)
                y.location = d * lerp(6.0, 1.45, u)
                y.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
            else:
                y.location = (0, 0, -60)
            clave(y, 'location', f)
            clave(y, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a == 'ataca':
            return lerp(V(-5, -6, 2), V(-6, -3.5, 1.6), q), lerp(V(0, 1, 0), V(0, 4, 0), q), 40
        if a == 'multiplica':
            return lerp(V(-2, -9, 2), V(-2.5, -12, 2.5), q), V(0, 1.2, 0), 40
        return None
