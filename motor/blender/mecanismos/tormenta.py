"""Tormenta: nube negra enorme sobre un arbol solitario; llueve, caen rayos con destello y el arbol se parte."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'La nube gris sobre el campo y el arbol, de noche.',
        'de_cerca': 'Primer plano de la nube, con su relieve.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja: la tormenta en el horizonte.',
        'lluvia': 'Llueve a cantaros desde la nube.',
        'rayo': 'Cae un rayo hasta el arbol con un destello blanco.',
        'relampagos': 'La nube se ilumina por dentro varias veces, sin rayo.',
        'calma': 'La nube se aclara, deja de llover y sale algo de luz.',
    }
    CENTRO = (0, 0, 3.0)
    TAM = 3.0
    GIRO = 0.0
    FONDO = False

    def construir(self, opc):
        random.seed(13)
        self.cielo = mundo((0.05, 0.065, 0.11), 1)
        self.NUBE = mat('nube', (0.5, 0.52, 0.58), 0, 1.0, (0.7, 0.75, 1), 0)
        HIERBA = ruido('hierba', (0.05, 0.1, 0.04), (0.12, 0.18, 0.06), 2, 0, 0.9)
        TRONCO = mat('tronco', (0.12, 0.07, 0.04), 0, 0.8)
        HOJAS = ruido('hojas', (0.04, 0.12, 0.04), (0.1, 0.25, 0.08), 6, 0, 0.7)
        self.RAYO = mat('rayo', (0.8, 0.85, 1), 0, 0.2, (0.7, 0.8, 1), 0)
        GOTA = mat('gota', (0.7, 0.8, 1), 0, 0.1, (0.5, 0.6, 0.9), 0.4)
        caja('suelo', -60, 60, -60, 60, -0.2, 0, HIERBA)
        for i in range(26):
            d = V(random.uniform(-4.5, 4.5), random.uniform(-1.2, 2.5), random.uniform(-0.4, 0.6))
            esfera('nube', random.uniform(1.0, 1.8), V(0, 1, 6.2) + d, self.NUBE, 24)
        self.arbol = vacio('arbol', (1.2, 0.5, 0))
        self.mitad = vacio('mitad', (0, 0, 0))
        self.mitad.parent = self.arbol
        cil('tronco', 0.18, 2.0, (0, 0, 1.0), m=TRONCO).parent = self.arbol
        for k in range(5):
            esfera('copa', random.uniform(0.6, 0.85), (random.uniform(-.5, .5), random.uniform(-.4, .4), 2.4 + random.uniform(0, .6)), HOJAS, 24).parent = self.mitad
        pts = [(0.2, 0.6, 5.3)]
        for k in range(1, 9):
            pts.append((pts[-1][0] + random.uniform(-0.45, 0.45) + 0.12, 0.55, 5.3 - k * 0.38))
        pts.append((1.2, 0.5, 2.9))
        self.rayo = curva('rayo', pts, 0.05, self.RAYO, liso_=False)
        self.luz_rayo = luz('luz_rayo', 'POINT', (0.8, 0.2, 4.5), 0, (0.75, 0.82, 1))
        self.luz_rayo.data.shadow_soft_size = 2
        self.luz_nube = luz('luz_nube', 'AREA', (0, 0.5, 4.2), 0, (0.7, 0.75, 1), 8, (0, 0.5, 9))
        luz('luna', 'SUN', (0, 0, 10), 1.6, (0.6, 0.7, 1), mira=(0.3, 1, -0.6))
        self.gotas = []
        for i in range(140):
            g = cil('gota', 0.012, 0.3, (0, 0, 0), m=GOTA, v=6)
            self.gotas.append((g, V(random.uniform(-5, 5), random.uniform(-2, 3), 0), random.uniform(0, 1)))

    def animar(self, a, p, t, f):
        q = suave(p)
        destello = 0.0
        if a == 'rayo':
            destello = (0.65 + 0.35 * math.sin(t * 47)) if 0.3 < p < 0.8 else 0.0     # el rayo parpadea mientras dura
        elif a == 'relampagos':
            destello = max(0, math.sin(t * 9) * math.sin(t * 2.3)) ** 6
        self.rayo.hide_render = a != 'rayo' or destello < 0.15
        self.rayo.keyframe_insert('hide_render', frame=f)
        brillo(self.RAYO, (0.7, 0.8, 1), 60 * destello, f)
        brillo(self.NUBE, (0.7, 0.75, 1), 3 * destello, f)
        self.luz_rayo.data.energy = 9000 * destello if a == 'rayo' else 0
        self.luz_nube.data.energy = 6000 * destello + (800 * q if a == 'calma' else 0)
        self.luz_rayo.data.keyframe_insert('energy', frame=f)
        self.luz_nube.data.keyframe_insert('energy', frame=f)
        roto = a == 'rayo' and p > 0.4
        self.mitad.rotation_euler = (0, 0.6 * suave((p - 0.4) / 0.4) if roto else 0, 0)
        clave(self.mitad, 'rotation_euler', f)
        llueve = a in ('lluvia', 'rayo', 'general', 'lejos')
        for g, d, fase in self.gotas:
            u = (t * 1.3 + fase) % 1.0
            g.location = (d + V(0, 0, 5.2 - u * 5.2)) if llueve else V(0, 0, -50)
            clave(g, 'location', f)

    def plano(self, a, p, q, t):
        if a == 'rayo':
            return lerp(V(-4, -9, 2.5), V(-3.5, -8.5, 2.2), q), V(0.8, 0.5, 3.2), 35
        if a == 'lluvia':
            return lerp(V(-1, -6, 1.5), V(-0.5, -5.2, 1.4), q), V(0.8, 0.5, 2.2), 40
        return None
