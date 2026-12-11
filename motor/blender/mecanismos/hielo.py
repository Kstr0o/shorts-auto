"""Cubito de hielo en un plato: se derrite en un charco, o el agua se congela en cubito. Cristal con burbujas dentro."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El cubito de hielo sobre el plato, brillando.',
        'de_cerca': 'Primer plano del hielo con sus burbujas dentro.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja.',
        'derrite': 'El cubito se hace pequeno y crece el charco de agua.',
        'congela': 'Del charco sale el cubito, que crece hasta quedar entero.',
        'charco': 'Solo queda el charco de agua (ya derretido).',
        'gotea': 'Caen gotas del cubito al charco.',
    }
    CENTRO = (0, 0, 0.6)
    TAM = 1.4
    GIRO = 0.2

    def construir(self, opc):
        random.seed(3)
        HIELO = mat('hielo', (0.85, 0.95, 1.0), 0, 0.08, vidrio=1.0)
        HIELO.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.31
        AGUA = mat('agua', (0.55, 0.7, 0.85), 0, 0.03)
        PLATO = mat('plato', (0.92, 0.92, 0.9), 0, 0.2)
        BURB = mat('burbuja', (1, 1, 1), 0, 0.1, alfa=0.5)
        p = cil('plato', 1.6, 0.08, (0, 0, -0.04), m=PLATO, v=96)
        biselar(p, 0.03, 3)
        self.cubo = vacio('cubo', (0, 0, 0))
        self.cubo.parent = self.piv
        c = caja('hielo', -0.55, 0.55, -0.55, 0.55, 0, 1.1, HIELO)
        biselar(c, 0.12, 5)
        c.parent = self.cubo
        for i in range(18):
            esfera('burb', random.uniform(0.015, 0.04), (random.uniform(-.35, .35), random.uniform(-.35, .35), random.uniform(.2, .9)), BURB, 12).parent = self.cubo
        self.charco = cil('charco', 1.0, 0.02, (0, 0, 0), m=AGUA, v=96)
        self.charco.location = (0, 0, 0.01)
        self.gota = esfera('gota', 0.05, (0, 0, -50), AGUA, 16)

    def animar(self, a, p, t, f):
        q = suave(p)
        k = {'derrite': 1 - 0.9 * q, 'congela': 0.1 + 0.9 * q, 'charco': 0.0}.get(a, 1.0)
        self.cubo.scale = (max(0.02, k ** 0.5), max(0.02, k ** 0.5), max(0.02, k))
        clave(self.cubo, 'scale', f)
        c = {'derrite': 0.3 + 0.9 * q, 'congela': 1.2 - 0.9 * q, 'charco': 1.25, 'gotea': 0.45}.get(a, 0.15)
        self.charco.scale = (c, c, 1)
        clave(self.charco, 'scale', f)
        if a == 'gotea':
            u = (t * 1.1) % 1.0
            self.gota.location = (0.56, -0.2, 0.5 * (1 - u * u))
        else:
            self.gota.location = (0, 0, -50)
        clave(self.gota, 'location', f)
