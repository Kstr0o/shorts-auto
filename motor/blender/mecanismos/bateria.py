"""Pila grande de cristal: se ve la carga verde por dentro subiendo y bajando, chispas en los polos y se hincha si se pasa."""
import bpy, math
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'La pila de pie, transparente, medio cargada.',
        'de_cerca': 'Primer plano del polo positivo.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja.',
        'carga': 'La barra verde sube hasta llenarse (cargando).',
        'descarga': 'La carga baja y pasa de verde a rojo.',
        'vacia': 'La pila vacia, con un brillo rojo al fondo.',
        'chispa': 'Saltan chispas entre los polos (cortocircuito).',
        'hinchada': 'La pila se hincha y humea (se ha pasado de carga).',
    }
    CENTRO = (0, 0, 1.6)
    TAM = 1.6
    GIRO = 0.15

    def construir(self, opc):
        CRIST = mat('cristal', (0.9, 0.95, 1), 0, 0.03, vidrio=1.0)
        METAL = mat('metal', (0.8, 0.8, 0.82), 1, 0.2)
        NEGRO = mat('negro', (0.05, 0.05, 0.06), 0.2, 0.4)
        self.CARGA = mat('carga', (0.2, 1, 0.3), 0, 0.2, (0.2, 1, 0.3), 4)
        self.CHISPA = mat('chispa', (0.8, 0.9, 1), 0, 0.2, (0.7, 0.85, 1), 0)
        self.cuerpo = vacio('pila', (0, 0, -self.CENTRO[2]))    # el pivote ya esta a la altura del centro: la pila queda de pie en el suelo
        self.cuerpo.parent = self.piv
        for o in (cil('cristal', 0.75, 3.0, (0, 0, 1.6), m=CRIST, v=64), cil('base', 0.76, 0.2, (0, 0, 0.1), m=METAL, v=64),
                  cil('tapa', 0.76, 0.2, (0, 0, 3.1), m=METAL, v=64), cil('polo', 0.22, 0.2, (0, 0, 3.3), m=METAL, v=48),
                  cil('aro', 0.77, 0.25, (0, 0, 2.6), m=NEGRO, v=64)):
            o.parent = self.cuerpo
        self.barra = cil('carga', 0.62, 1.0, (0, 0, 0), m=self.CARGA, v=48)
        self.barra.location = (0, 0, 0.2)
        self.barra.parent = self.cuerpo
        self.chispas = []
        for k in range(3):
            c = curva('chispa', [(0, 0, 3.4), (0.2, -0.1, 3.7), (0.45, 0.05, 3.55), (0.8, -0.05, 3.9), (1.1, 0, 3.4)], 0.015, self.CHISPA, liso_=False)
            c.rotation_euler = (0, 0, k * 2.1)
            self.chispas.append(c)
        self.humo = [esfera('humo', 0.3, (0, 0, -50), mat('humo', (0.5, 0.5, 0.5), 0, 1, alfa=0.5), 16) for i in range(8)]

    def animar(self, a, p, t, f):
        q = suave(p)
        nivel = {'carga': lerp(0.15, 1, q), 'descarga': lerp(1, 0.1, q), 'vacia': 0.05}.get(a, 0.55)
        self.barra.scale = (1, 1, max(0.02, nivel * 2.6))
        clave(self.barra, 'scale', f)
        col = (lerp(1, 0.2, nivel), lerp(0.15, 1, nivel), lerp(0.1, 0.3, nivel))
        brillo(self.CARGA, col, 4, f)
        on = a == 'chispa'
        for i, c in enumerate(self.chispas):
            c.hide_render = not on or math.sin(t * 31 + i * 2) < 0
            c.keyframe_insert('hide_render', frame=f)
        brillo(self.CHISPA, (0.7, 0.85, 1), 40 if on else 0, f)
        h = 1 + 0.25 * q if a == 'hinchada' else 1.0
        self.cuerpo.scale = (h, h, 1)
        clave(self.cuerpo, 'scale', f)
        for i, o in enumerate(self.humo):
            if a == 'hinchada':
                u = (t * 0.4 + i / 8) % 1
                o.location, s = (0.3 * math.sin(i), 0, 3.5 + u * 2.5), 0.4 + u
            else:
                o.location, s = (0, 0, -50), 0.1
            o.scale = (s, s, s)
            clave(o, 'location', f)
            clave(o, 'scale', f)

    def plano(self, a, p, q, t):
        if a == 'chispa' or a == 'de_cerca':
            return lerp(V(1.5, -3, 4.4), V(1.1, -2.4, 4.0), q), V(0, 0, 3.4), 50
        return None
