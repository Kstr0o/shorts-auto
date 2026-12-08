"""Dos engranajes que engranan: uno grande (36 dientes) y uno pequeno (12) encima. El pequeno da 3 vueltas por cada una del grande."""
import bpy, math
from comun import *

R, N = 2.0, 36          # grande
r, n = 2.0 / 3, 12      # pequeno (mismo modulo)
ZP = R + r              # el pequeno va encima


def perfil(radio, dientes):
    m = 2 * radio / dientes
    pts = []
    for i in range(dientes):
        a0 = 2 * math.pi * i / dientes
        paso = 2 * math.pi / dientes
        for fa, rr in ((0.0, radio - m), (0.1, radio - m), (0.22, radio + 0.8 * m), (0.48, radio + 0.8 * m), (0.6, radio - m)):
            a = a0 + fa * paso
            pts.append((rr * math.cos(a), rr * math.sin(a)))
    return pts


class Mecanismo:
    ACCIONES = {
        'general': 'Los dos engranajes girando despacio, vistos de tres cuartos.',
        'grande': 'Camara cerca del engranaje grande, que gira lento y con fuerza.',
        'pequeno': 'Camara cerca del pequeno, que gira tres veces mas rapido.',
        'dientes': 'Primerisimo plano del punto donde encajan los dientes.',
        'parado': 'Los dos quietos; la camara se mueve despacio alrededor.',
        'rapido': 'Los dos giran muy rapido (opcion "vel" para cuantas veces mas).',
        'lejos': 'La camara se aleja y se ven enteros con su soporte.',
    }

    def __init__(self, opc):
        mundo()
        self.vel = opc.get('vel', 1.0)
        LATON = mat('laton', (0.83, 0.58, 0.22), 1, 0.25)
        ACERO = mat('acero', (0.78, 0.8, 0.84), 1, 0.2)
        OSCURO = mat('oscuro', (0.05, 0.07, 0.12), 0.6, 0.55)
        ROJO = mat('rojo', (0.85, 0.1, 0.06), 0.2, 0.3, (1, 0.1, 0.05), 2)
        self.g = self._rueda('grande', R, N, 0.45, LATON, ROJO, (0, 0, 0))
        self.p = self._rueda('pequeno', r, n, 0.45, ACERO, ROJO, (0, 0, ZP))
        # placa de soporte detras y ejes
        biselar(caja('placa', -2.8, 2.8, 0.45, 0.65, -2.8, ZP + 1.2, OSCURO), 0.05)
        for z in (0, ZP):
            cil('eje', 0.16, 1.1, (0, 0.05, z), (math.radians(90), 0, 0), ACERO)
        estudio((0, 0, 1.2), 8)
        self.ang = 0.0

    def _rueda(self, nombre, radio, dientes, grosor, m, mmarca, loc):
        o = biselar(extruir(nombre, [(x, z) for x, z in perfil(radio, dientes)], grosor, m), 0.012, 2)
        # agujeros para aligerar (solo en el grande) y buje
        cortes = [cil('c', 0.15, 2, (0, 0, 0), (math.radians(90), 0, 0))]
        if radio > 1:
            cortes += [cil('c', 0.42, 2, (1.05 * math.cos(a), 0, 1.05 * math.sin(a)), (math.radians(90), 0, 0))
                       for a in [k * math.pi / 3 for k in range(6)]]
        restar(o, cortes)
        cil(nombre + '_buje', radio * 0.3, grosor + 0.1, (0, 0, 0), (math.radians(90), 0, 0), m).parent = o
        marca = cil(nombre + '_marca', 0.09, grosor + 0.02, (0, 0, radio * 0.72), (math.radians(90), 0, 0), mmarca)
        marca.parent = o
        o.location = loc
        return o

    def fotograma(self, b3d, p, t, f):
        a = b3d['accion']
        q = suave(p)
        v = {'parado': 0.0, 'rapido': b3d.get('vel', 4.0)}.get(a, 1.0) * self.vel * b3d.get('vel_extra', 1.0)
        self.ang += v * 0.6 / FPS                 # radianes por segundo del grande
        self.g.rotation_euler = (0, self.ang, 0)
        self.p.rotation_euler = (0, -self.ang * N / n + math.pi / n, 0)
        clave(self.g, 'rotation_euler', f)
        clave(self.p, 'rotation_euler', f)
        lens = 50
        if a == 'general':
            c, m = lerp(V(-5, -9, 4), V(-2.5, -10, 2.5), q), V(0, 0, 1.3)
        elif a == 'grande':
            c, m = lerp(V(2.5, -5.5, -0.8), V(1.2, -5.0, -0.3), q), V(0, 0, -0.2)
        elif a == 'pequeno':
            c, m = lerp(V(-1.6, -3.4, ZP + 0.9), V(-0.8, -3.0, ZP + 0.6), q), V(0, 0, ZP)
        elif a == 'dientes':
            c, m = lerp(V(1.3, -2.0, R + 0.2), V(0.7, -1.6, R + 0.05), q), V(0, 0, R)
            lens = 60
        elif a == 'parado':
            ang = lerp(-0.5, 0.4, q)
            c, m = V(math.sin(ang) * 9, -math.cos(ang) * 9, 2.2), V(0, 0, 1.3)
        elif a == 'rapido':
            c, m = lerp(V(3, -8, 0.5), V(2, -7.5, 1.5), q), V(0, 0, 1.3)
        else:   # lejos
            c, m = lerp(V(-1.5, -8, 1.8), V(-4, -18, 4), q), V(0, 0, 1.2)
        return c, m, lens
