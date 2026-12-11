"""Escalera mecanica en corte: peldanos unidos por una cadena sin fin, ruedas dentadas arriba y abajo, motor y pasamanos."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, rueda_dentada, Flujo

XA, XB = -2.5, 2.5      # pie y cabeza de la rampa
ZT = 4.0                # altura de arriba
RR = 0.55               # radio de las ruedas dentadas
PASO = 1.0              # separacion de peldanos


def camino():
    pts = [(-4.6, 0, 0), (XA, 0, 0), (XB, 0, ZT), (4.6, 0, ZT)]
    for k in range(1, 8):                                     # media vuelta arriba
        a = math.pi / 2 - math.pi * k / 8
        pts.append((4.6 + RR * math.cos(a), 0, ZT - RR + RR * math.sin(a)))
    pts += [(4.6, 0, ZT - 2 * RR), (XB + 0.3, 0, ZT - 2 * RR), (XA + 0.3, 0, -2 * RR), (-4.6, 0, -2 * RR)]
    for k in range(1, 8):                                     # media vuelta abajo
        a = -math.pi / 2 - math.pi * k / 8
        pts.append((-4.6 + RR * math.cos(a), 0, -RR + RR * math.sin(a)))
    return pts


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La escalera mecanica entre dos pisos, con su cubierta.',
        'por_dentro': 'La cubierta se abre: la cadena de peldanos, las ruedas dentadas y el motor.',
        'sube': 'Los peldanos suben en escalera y una persona sube con ellos.',
        'peldanos': 'Arriba los peldanos se aplanan y se meten por debajo del suelo.',
        'vuelta': 'Por debajo los peldanos vuelven hacia abajo, en un lazo sin fin.',
        'motor': 'Primer plano del motor moviendo la rueda dentada de arriba.',
        'pasamanos': 'El pasamanos corre a la misma velocidad que los peldanos.',
        'funciona': 'Todo a la vez: motor, cadena, peldanos y pasamanos.',
        'despiece': 'Cubierta, peldanos, ruedas y motor se separan.',
        'de_cerca': 'Primer plano de un peldano con sus ranuras.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'peldano0': 'un peldano',
        'rueda_arriba': 'la rueda dentada de arriba (la mueve el motor)',
        'rueda_abajo': 'la rueda dentada de abajo',
        'motor_esc': 'el motor',
        'pasamanos': 'el pasamanos',
        'armazon': 'el armazon',
        'persona': 'una persona subiendo',
    }
    CENTRO = (0, 0, 2.0)
    TAM = 4.6
    ALEJA = 1.5

    def construir(self, opc):
        M = self.M
        PISO = mat('piso_esc', (0.6, 0.6, 0.62), 0.1, 0.6)
        caja('piso_bajo', -9, -4.0, -1.5, 1.5, -0.3, 0, PISO)
        caja('piso_alto', 4.0, 9, -1.5, 1.5, ZT - 0.3, ZT, PISO)
        ar = caja_hueca('armazon', -5.4, 5.4, -1.0, 1.0, -1.6, ZT + 0.2, 0.08, M['aluminio'])
        restar(ar, [caja('h', -5.5, 5.5, -0.9, 0.9, 0.0, ZT + 0.5)])
        self.carcasa(ar)
        self.ra = vacio('rueda_arriba_piv', (4.6, 0, ZT - RR))
        rueda_dentada('rueda_arriba', RR, 12, 0.15, M['acero_o'], eje='Y').parent = self.ra
        self.rb = vacio('rueda_abajo_piv', (-4.6, 0, -RR))
        rueda_dentada('rueda_abajo', RR, 12, 0.15, M['acero_o'], eje='Y').parent = self.rb
        cil('motor_esc', 0.4, 0.9, (3.4, 0.35, ZT - 1.5), rot=(math.pi / 2, 0, 0), m=M['azul'])
        self.pm = vacio('polea_motor', (3.4, 0, ZT - 1.5))
        rueda_dentada('pinon_motor', 0.25, 8, 0.1, M['acero'], eje='Y').parent = self.pm
        curva('cadena_motor', [(3.4, -0.1, ZT - 1.25), (4.6, -0.1, ZT - RR + 0.5), (4.6, -0.1, ZT - RR - 0.5), (3.4, -0.1, ZT - 1.75)], 0.03, M['negro'], liso_=False)
        self.pts = camino()
        f0 = Flujo('cad', self.pts, 1, M['negro'], 0.01, cerrado=True)
        self.total = f0.total
        self.ruta = f0
        self.n = int(self.total / PASO)
        self.peld = []
        PELD = mat('peld', (0.3, 0.3, 0.33), 0.8, 0.4)
        for i in range(self.n):
            pe = vacio(f'peldano_piv{i}')
            caja(f'peldano{i}', 0, 0.78, -0.85, 0.85, -0.08, 0, PELD).parent = pe
            caja(f'tabica{i}', -0.04, 0, -0.85, 0.85, -0.62, 0, PELD).parent = pe
            for k in range(5):
                caja(f'ranura{i}_{k}', 0.02, 0.76, -0.7 + k * 0.35 - 0.02, -0.7 + k * 0.35 + 0.02, 0.0, 0.012, M['amarillo']).parent = pe
            self.peld.append(pe)
        for s in (-1, 1):                                    # pasamanos encima de las barandillas de cristal
            y = s * 1.05
            pr = [(-4.6, y, 1.0), (XA, y, 1.0), (XB, y, ZT + 1.0), (4.6, y, ZT + 1.0)]
            curva('pasamanos' if s < 0 else 'pasamanos2', pr, 0.07, M['negro'], liso_=False)
            cr = caja(f'cristal{s}', XA - 2.0, XB + 2.0, y - 0.02, y + 0.02, 0.0, ZT + 0.95, M['vidrio'])
            restar(cr, [caja('h', XA - 3, XB + 3, y - 1, y + 1, ZT + 1.0, ZT + 8)])
        self.marcas = Flujo('marca_pas', [(-4.6, -1.12, 1.0), (XA, -1.12, 1.0), (XB, -1.12, ZT + 1.0), (4.6, -1.12, ZT + 1.0)], 8, M['amarillo'], 0.06)
        self.persona = vacio('persona_piv')
        cil('persona', 0.22, 1.1, (0.3, 0, 0.75), m=M['rojo']).parent = self.persona
        esfera('cabeza_p', 0.22, (0.3, 0, 1.55), mat('piel', (0.95, 0.75, 0.6), 0, 0.5), 24).parent = self.persona
        for y in (-0.12, 0.12):
            cil(f'pierna{y}', 0.08, 0.5, (0.3, y, 0.25), m=M['azul']).parent = self.persona
        self.d = 0.0
        for o, d in ((ar, (0, 2.6, 0)), (self.ra, (1.2, -1.2, 0.6)), (self.rb, (-1.2, -1.2, -0.6))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        v = 0.0 if a in ('general', 'lejos', 'despiece') else 0.8
        self.d += v / FPS
        for i, pe in enumerate(self.peld):
            pe.location = self.ruta.punto(self.d / self.total + i / self.n)
            clave(pe, 'location', f)
        ang = self.d / RR
        self.ra.rotation_euler = (0, ang, 0)
        self.rb.rotation_euler = (0, ang, 0)
        self.pm.rotation_euler = (0, ang * RR / 0.25, 0)
        for o in (self.ra, self.rb, self.pm):
            clave(o, 'rotation_euler', f)
        self.marcas.mover(self.d / self.marcas.total, f, 1.0, True)
        ver = a in ('sube', 'funciona', 'general', 'pasamanos')
        pos = self.ruta.punto(min(0.2, 0.02 + self.d / self.total)) if ver else V(0, 0, -60)
        self.persona.location = pos
        clave(self.persona, 'location', f)

    def plano(self, a, p, q, t):
        if a in ('peldanos', 'de_cerca'):
            return lerp(V(5.4, -4.2, ZT + 1.6), V(5.0, -3.6, ZT + 1.3), q), V(3.4, 0, ZT - 0.4), 40
        if a == 'motor':
            return lerp(V(5.6, -4.6, ZT + 0.2), V(5.2, -4.0, ZT), q), V(3.9, 0, ZT - 1.2), 40
        if a == 'vuelta':
            return lerp(V(-1.0, -8.0, -1.6), V(-0.6, -7.4, -1.4), q), V(-0.5, 0, 0.4), 40
        return None
