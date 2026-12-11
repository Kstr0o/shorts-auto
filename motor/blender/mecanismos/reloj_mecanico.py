"""Reloj de pendulo en corte: el pendulo balancea el ancla, el ancla suelta la rueda de escape diente a diente y los
engranajes reducen ese tic-tac hasta las agujas."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, caja_hueca, rueda_dentada, curva

T = 1.6            # periodo del pendulo (s)
E = (0, 0.15, 0.6)      # eje de la rueda de escape
I = (0.6, 0.0, 0.0)     # eje de la rueda intermedia
C = (0, -0.15, -0.45)   # eje de la rueda de centro (agujas)
P = (0, 0.4, 1.25)      # eje del ancla y del pendulo


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El reloj de pared cerrado, con la esfera y el pendulo.',
        'por_dentro': 'La caja se abre por la mitad: pendulo, ancla y engranajes.',
        'funciona': 'Tic-tac: el pendulo va y viene y la rueda de escape avanza a saltos.',
        'escape': 'Primer plano del ancla soltando un diente cada medio vaiven.',
        'pendulo': 'El pendulo marca el ritmo: siempre tarda lo mismo en ir y volver.',
        'engranajes': 'Primer plano de los engranajes que reducen el giro.',
        'agujas': 'Con el reloj cerrado, las agujas corren a camara rapida.',
        'despiece': 'Caja, esfera, engranajes, ancla y pendulo se separan.',
        'de_cerca': 'Primer plano de la rueda de escape.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'pendulo': 'el pendulo (marca el ritmo)',
        'ancla': 'el ancla (deja pasar un diente cada vez)',
        'rueda_escape': 'la rueda de escape',
        'rueda_intermedia': 'la rueda intermedia',
        'rueda_centro': 'la rueda de centro (mueve las agujas)',
        'barrilete': 'el barrilete con el muelle real (da la fuerza)',
        'esfera_reloj': 'la esfera',
        'caja_reloj': 'la caja',
    }
    CERRADAS = ('general', 'lejos', 'agujas')
    CENTRO = (0, 0, -0.3)
    TAM = 2.2
    ALEJA = 1.2

    def construir(self, opc):
        M = self.M
        MAD = mat('madera_r', (0.32, 0.16, 0.07), 0, 0.5)
        caja_ = self.carcasa(caja_hueca('caja_reloj', -1.25, 1.25, -0.7, 0.75, -2.7, 1.95, 0.08, MAD))
        esf = self.carcasa(cil('esfera_reloj', 1.0, 0.04, (0, 0, 0), (math.pi / 2, 0, 0), M['blanco']))
        esf.location = (0, -0.74, -0.45)
        for k in range(12):
            a = 2 * math.pi * k / 12
            mk = self.carcasa(caja(f'marca{k}', -0.03, 0.03, -0.01, 0.01, 0.78, 0.92, M['negro']))
            mk.rotation_euler = (0, a, 0)
            mk.location = (0, -0.77, -0.45)
        self.min = self.carcasa(caja('aguja_minutos', -0.03, 0.03, -0.015, 0.015, -0.1, 0.85, M['negro']))
        self.hor = self.carcasa(caja('aguja_horas', -0.045, 0.045, -0.015, 0.015, -0.08, 0.55, M['negro']))
        self.min.location, self.hor.location = (0, -0.8, -0.45), (0, -0.78, -0.45)
        self.esc = rueda_dentada('rueda_escape', 0.45, 30, 0.07, M['laton'], 'Y', 0.09)
        self.pin1 = rueda_dentada('pinon_escape', 0.16, 8, 0.07, M['acero'], 'Y')
        self.int = rueda_dentada('rueda_intermedia', 0.69, 42, 0.07, M['laton'], 'Y')
        self.pin2 = rueda_dentada('pinon_inter', 0.16, 8, 0.07, M['acero'], 'Y')
        self.cen = rueda_dentada('rueda_centro', 0.59, 36, 0.07, M['laton'], 'Y')
        self.esc.location, self.pin1.location = E, (E[0], 0.0, E[2])
        self.int.location, self.pin2.location = I, (I[0], -0.15, I[2])
        self.cen.location = C
        for nombre, (x, y, z) in (('eje_e', E), ('eje_i', I), ('eje_c', C)):
            cil(nombre, 0.035, 0.9, (0, 0, 0), (math.pi / 2, 0, 0), M['acero']).location = (x, 0.15, z)
        caja('platina', -1.1, 1.1, 0.55, 0.62, -1.0, 1.6, M['laton'])
        # barrilete con el muelle real en espiral
        self.bar = tubo('barrilete', 0.42, 0.38, 0.2, (0, 0, 0), M['laton'], rot=(math.pi / 2, 0, 0), fondo=True)
        self.bar.location = (-0.7, 0.3, 0.55)
        self.muelle_r = curva('muelle_real', [(0.36 * (0.15 + 0.85 * i / 80) * math.cos(i * 0.4), 0, 0.36 * (0.15 + 0.85 * i / 80) * math.sin(i * 0.4)) for i in range(81)], 0.012, M['acero'], False)
        self.muelle_r.parent = self.bar
        # ancla y pendulo cuelgan del mismo eje
        self.anc = vacio('ancla_piv', P)
        for nombre, x0, x1, z0, z1 in (('ancla', -0.5, 0.5, -0.36, -0.28), ('ancla_tallo', -0.04, 0.04, -0.36, 0.05),
                                       ('paleta_i', -0.5, -0.42, -0.62, -0.3), ('paleta_d', 0.42, 0.5, -0.62, -0.3)):
            caja(nombre, x0, x1, -0.05, 0.05, z0, z1, M['acero_o']).parent = self.anc
        self.anc.location = (P[0], 0.15, P[2])
        self.pen = vacio('pendulo_piv', P)
        caja('varilla', -0.025, 0.025, -0.02, 0.02, -2.9, 0, M['laton']).parent = self.pen
        cil('pendulo', 0.34, 0.08, (0, 0, -2.95), (math.pi / 2, 0, 0), M['laton']).parent = self.pen
        self.separa(caja_, (0, 1.6, 0))
        self.separa(esf, (0, -1.4, 0))
        self.separa(self.min, (0, -1.6, 0))
        self.separa(self.hor, (0, -1.5, 0))
        self.separa(self.pen, (0, -0.4, -1.0))
        self.separa(self.anc, (0, -0.6, 0.7))
        self.separa(self.bar, (-0.9, 0, 0.4))

    def animar(self, a, p, t, f):
        th = 0.0 if a in ('general', 'lejos') else 0.22 * math.sin(2 * math.pi * t / T)
        self.pen.rotation_euler = (0, th, 0)
        clave(self.pen, 'rotation_euler', f)
        self.anc.rotation_euler = (0, th * 0.5, 0)
        clave(self.anc, 'rotation_euler', f)
        medio = T / 2
        n = math.floor(t / medio)
        salto = suave(min(1.0, (t / medio - n) * 6))
        ae = -(2 * math.pi / 30) * (n + salto)
        ai = -ae * 8 / 42
        ac = -ai * 8 / 36
        for o, ang in ((self.esc, ae), (self.pin1, ae), (self.int, ai), (self.pin2, ai), (self.cen, ac), (self.bar, ac * 0.25)):
            o.rotation_euler = (0, ang, 0)
            clave(o, 'rotation_euler', f)
        rapido = 2 * math.pi * t / 4 if a == 'agujas' else ac
        self.min.rotation_euler = (0, rapido, 0)
        self.hor.rotation_euler = (0, rapido / 12 + 1.3, 0)
        clave(self.min, 'rotation_euler', f)
        clave(self.hor, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a in ('escape', 'de_cerca'):
            return lerp(V(0.9, -3.0, 1.4), V(0.7, -2.6, 1.2), q), V(0, 0.1, 0.8), 45
        if a == 'engranajes':
            return lerp(V(1.8, -3.2, 0.6), V(1.5, -2.8, 0.4), q), V(0.2, 0, 0.1), 45
        if a == 'pendulo':
            return lerp(V(-1.6, -5.5, -0.6), V(-1.3, -5.0, -0.8), q), V(0, 0.3, -0.6), 45
        if a == 'agujas':
            return lerp(V(0.9, -6.4, 0.2), V(0.7, -5.8, 0.0), q), V(0, -0.7, -0.45), 40
        return None
