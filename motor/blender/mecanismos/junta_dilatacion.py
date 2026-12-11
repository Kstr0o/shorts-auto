"""Junta de dilatacion de un puente: el acero y el hormigon crecen con el calor y encogen con el frio. Entre dos tramos se
deja un hueco cubierto por dos peines de acero cuyos dientes se meten unos entre otros: con calor los tramos se acercan y
los dientes se cruzan mas; con frio se separan, pero siempre queda suelo bajo las ruedas. Debajo, los tramos apoyan en
rodillos que les dejan deslizar sin empujar la pila."""
import math
from comun import *
from mecanismos._maqueta import Maqueta

Z = 2.0                 # altura de la calzada
DX = 0.35               # lo que se mueve cada tramo (exagerado para que se vea)
N_DIENTES = 8


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'Dos tramos de puente sobre una pila, con la junta de peine en medio.',
        'por_dentro': 'Se ven los rodillos de apoyo bajo los tramos.',
        'funciona': 'Llega el calor y los tramos se acercan; llega el frio y se separan.',
        'calor': 'Sale el sol, los tramos crecen y los dientes se cruzan mas.',
        'frio': 'Hace frio, los tramos encogen y el hueco se abre.',
        'dientes': 'Primer plano de los peines de acero desde arriba.',
        'apoyo': 'Primer plano de los rodillos sobre la pila.',
        'coche': 'Un coche pasa por encima de la junta sin notar el hueco.',
        'despiece': 'Tramos, peines, rodillos y pila se separan.',
        'de_cerca': 'Primer plano de la junta.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'tramo_a': 'un tramo del puente',
        'tramo_b': 'el otro tramo',
        'peine_a': 'el peine de acero',
        'peine_b': 'el otro peine',
        'pila_j': 'la pila',
        'rodillo_j': 'los rodillos de apoyo',
        'coche_j': 'el coche',
    }
    CENTRO = (0, 0, 1.4)
    TAM = 3.6
    CERCA = 0.9

    def construir(self, opc):
        M = self.M
        HOR = ruido('hormigon_j', (0.55, 0.55, 0.52), (0.7, 0.69, 0.66), 8, rug=0.9)
        ASF = mat('asfalto_j', (0.08, 0.08, 0.09), 0, 0.85)
        caja('rio_j', -14, 14, -7, 7, -0.6, -0.1, M['agua'])
        self.pila = self.carcasa(caja('pila_j', -0.8, 0.8, -1.4, 1.4, -0.6, Z - 0.7, HOR))
        self.tramos, self.rodillos = [], []
        for s, k in ((-1, 'a'), (1, 'b')):
            t = vacio(f'tramo_piv_{k}', (0, 0, 0))
            x0, x1 = sorted((s * 0.25, s * 9.0))
            caja(f'tramo_{k}', x0, x1, -1.3, 1.3, Z - 0.6, Z - 0.05, HOR).parent = t
            caja(f'asfalto_{k}', x0, x1, -1.3, 1.3, Z - 0.05, Z, ASF).parent = t
            for y in (-1.3, 1.25):
                caja(f'pretil_{k}{y}', x0, x1, y, y + 0.05, Z, Z + 0.2, M['blanco']).parent = t
            caja(f'raya_{k}', x0, x1, -0.03, 0.03, Z, Z + 0.005, M['amarillo']).parent = t
            # peine: placa sobre el borde y dientes que salen hacia el otro tramo
            caja(f'peine_{k}', s * 0.25, s * 0.6, -1.25, 1.25, Z - 0.02, Z + 0.03, M['acero']).parent = t
            paso = 2.5 / (2 * N_DIENTES)
            for i in range(N_DIENTES):
                y = -1.25 + paso * (2 * i + (0.5 if s < 0 else 1.5))
                d0, d1 = sorted((s * 0.25, -s * 0.45))
                caja(f'diente_{k}{i}', d0, d1, y - paso * 0.42, y + paso * 0.42, Z - 0.02, Z + 0.03, M['acero']).parent = t
            # rodillos bajo el borde, sobre la pila
            for j in range(3):
                nombre = 'rodillo_j' if (k, j) == ('a', 0) else f'rodillo_{k}{j}'
                r = cil(nombre, 0.12, 2.2, (s * (0.35 + j * 0.15), 0, Z - 0.72), (math.pi / 2, 0, 0), M['laton'])
                self.rodillos.append((r, s))
            self.tramos.append((t, s))
            self.separa(t, (s * 1.0, 0, 1.0))
        caja('placa_apoyo', -0.75, 0.75, -1.2, 1.2, Z - 0.86, Z - 0.84, M['acero_o'])
        self.coche = vacio('coche_piv', (0, 0, -60))
        caja('coche_j', -0.8, 0.8, -0.38, 0.38, 0.12, 0.55, M['rojo']).parent = self.coche
        caja('techo_cj', -0.4, 0.4, -0.34, 0.34, 0.55, 0.85, M['vidrio']).parent = self.coche
        for x in (-0.5, 0.5):
            for y in (-0.38, 0.38):
                cil(f'rueda_cj{x}{y}', 0.15, 0.1, (x, y, 0.15), (math.pi / 2, 0, 0), M['goma']).parent = self.coche
        self.sol = esfera('sol_j', 0.9, (0, 0, -60), mat('sol_j', (1, 0.7, 0.2), 0, 0.5, (1, 0.6, 0.15), 6.0))
        self.nieve = [esfera(f'copo_j{i}', 0.06, (0, 0, -60), M['blanco'], 8) for i in range(40)]
        self.separa(self.pila, (0, 0, -1.2))

    def dilata(self, a, p):
        """-1 frio (hueco abierto) .. 1 calor (dientes cruzados)"""
        if a == 'funciona':
            return math.sin(p * 2 * math.pi)
        if a == 'calor':
            return suave(p)
        if a == 'frio':
            return -suave(p)
        return 0.0

    def animar(self, a, p, t, f):
        u = self.dilata(a, p)
        for tr, s in self.tramos:
            tr.location = (-s * DX * u, 0, 0)
            clave(tr, 'location', f)
        for r, s in self.rodillos:
            r.delta_location = (-s * DX * u * 0.5, 0, 0)
            r.rotation_euler = (0, s * DX * u / 0.12 * 0.5, 0)       # cil ya viene tumbado
            clave(r, 'delta_location', f)
            clave(r, 'rotation_euler', f)
        calor = a == 'calor' or (a == 'funciona' and u > 0.2)
        self.sol.location = (-1.5, 6, 5.5) if calor else (0, 0, -60)
        clave(self.sol, 'location', f)
        frio = a == 'frio' or (a == 'funciona' and u < -0.2)
        for i, c in enumerate(self.nieve):
            if frio:
                x, y = ((i * 37) % 80) / 10 - 4, ((i * 53) % 40) / 10 - 2
                c.location = (x, y, Z + 4 - ((t * 0.8 + i * 0.13) % 4))
            else:
                c.location = (0, 0, -60)
            clave(c, 'location', f)
        if a == 'coche':
            self.coche.location = (lerp(-7, 7, p), -0.6, Z)
        else:
            self.coche.location = (0, 0, -60)
        clave(self.coche, 'location', f)

    def plano(self, a, p, q, t):
        if a == 'dientes':
            return lerp(V(0.4, -1.6, Z + 3.2), V(0.3, -1.2, Z + 2.6), q), V(0, 0, Z), 45
        if a in ('apoyo', 'por_dentro'):
            return lerp(V(2.0, -5.2, Z - 0.6), V(1.6, -4.4, Z - 0.7), q), V(0, 0, Z - 0.8), 45
        if a == 'de_cerca':
            return lerp(V(1.6, -3.6, Z + 1.4), V(1.2, -3.0, Z + 1.1), q), V(0, 0, Z), 45
        if a == 'coche':
            return lerp(V(-2.0, -5.5, Z + 3.5), V(2.0, -5.5, Z + 3.5), q), V(lerp(-3, 3, q), 0, Z), 45
        if a == 'general':
            return lerp(V(-3.8, -7.0, Z + 4.2), V(-3.0, -6.2, Z + 3.6), q), V(0, 0, Z - 0.4), 45
        return None
