"""Base comun de los mecanismos nuevos: camaras de siempre y giro suave, para que cada tema solo construya y anime lo suyo.

Un mecanismo hereda de Base, pone CENTRO (donde mira la camara) y TAM (radio aproximado del objeto) y escribe:
  construir(opc)            las piezas (una sola vez)
  animar(a, p, t, f)        lo que se mueve en cada fotograma segun la accion (opcional)
  plano(a, p, q, t)         camara propia de una accion: (cam, mira, lente) o None para usar la de siempre (opcional)
Camaras de siempre (valen en todos): general, de_cerca, gira, lejos, arriba, bajo. Cualquier otra accion sin plano propio
usa un acercamiento lento desde un angulo que depende del nombre de la accion (asi dos acciones seguidas no se ven igual).
ACCIONES se escribe entero en cada mecanismo (validar.py lo lee sin abrir Blender).
"""
import math
from comun import *

CAMARAS = {
    'general': 'Plano de tres cuartos con todo dentro.',
    'de_cerca': 'Primer plano del detalle principal.',
    'gira': 'La camara da media vuelta alrededor.',
    'lejos': 'La camara se aleja y el objeto queda pequeno.',
    'arriba': 'Vista desde arriba (cenital) bajando un poco.',
    'bajo': 'Desde abajo, que se vea enorme.',
}


class Base:
    CENTRO = (0, 0, 0)
    TAM = 2.0
    GIRO = 0.15          # radianes por segundo del pivote (0 = quieto)
    FONDO = True         # luz de estudio y fondo del canal (False si el mecanismo pone su propio mundo)

    def __init__(self, opc):
        self.opc = opc
        self.piv = vacio('pivote', self.CENTRO)
        if self.FONDO:
            mundo()
        self.construir(opc)
        if self.FONDO:
            estudio(self.CENTRO, max(6, self.TAM * 3.2))
        self.giro = 0.0

    def construir(self, opc):
        pass

    def animar(self, a, p, t, f):
        pass

    def plano(self, a, p, q, t):
        return None

    def fotograma(self, b3d, p, t, f):
        a = b3d['accion']
        q = suave(p)
        if self.GIRO:
            self.giro += self.GIRO / FPS
            self.piv.rotation_euler[2] = self.giro
            clave(self.piv, 'rotation_euler', f, 2)
        self.animar(a, p, t, f)
        return self.plano(a, p, q, t) or self.camara(a, p, q)

    def camara(self, a, p, q):
        C, R = V(*self.CENTRO), self.TAM
        if a == 'general':
            return lerp(C + V(-1.6, -4.6, 1.5) * R, C + V(-0.9, -4.3, 0.9) * R, q), C, 50
        if a == 'de_cerca':
            return lerp(C + V(0.5, -2.0, 0.5) * R, C + V(0.3, -1.6, 0.3) * R, q), C, 60
        if a == 'gira':
            ang = lerp(-1.2, 1.2, q)
            return C + V(math.sin(ang) * 4.2, -math.cos(ang) * 4.2, 1.0) * R, C, 50
        if a == 'lejos':
            return lerp(C + V(-0.8, -4.2, 1.0) * R, C + V(-2.5, -13, 3.5) * R, q), C, 50
        if a == 'arriba':
            return lerp(C + V(0.2, -0.8, 5.0) * R, C + V(0.1, -0.6, 4.0) * R, q), C, 50
        if a == 'bajo':
            return lerp(C + V(1.2, -3.2, -1.4) * R, C + V(0.8, -2.8, -1.1) * R, q), C + V(0, 0, 0.3) * R, 35
        h = sum(map(ord, a)) % 5                         # angulo propio de cada accion
        ang = (-0.7, -0.35, 0.0, 0.35, 0.7)[h]
        alto = (0.6, 1.2, 0.3, 0.9, 1.5)[h]
        d = lerp(4.4, 3.6, q)
        return C + V(math.sin(ang) * d, -math.cos(ang) * d, alto) * R, C, 50
