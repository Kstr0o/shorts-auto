"""Caja de cambios manual en corte: eje de entrada, eje intermedio, engranajes locos en el eje de salida y collarines que eligen la marcha."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, rueda_dentada, tubo

ZS, ZI = 1.2, 0.0          # eje de salida (y de entrada) y eje intermedio
# (x, radio en el intermedio, radio en el de salida): primera, segunda, tercera
MARCHAS = [(1.4, 0.45, 0.75), (0.4, 0.6, 0.6), (-0.6, 0.75, 0.45)]
XE = -1.8                  # engranaje de entrada


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La caja de cambios cerrada, con el eje de entrada y el de salida.',
        'por_dentro': 'La caja se abre: dos ejes llenos de engranajes.',
        'punto_muerto': 'Punto muerto: todo gira menos el eje de salida.',
        'primera': 'El collarin engancha la primera: rueda grande, el eje de salida gira despacio y con fuerza.',
        'segunda': 'Segunda: ruedas iguales, gira mas rapido.',
        'tercera': 'Tercera: rueda pequena, el eje de salida gira tan rapido como el motor.',
        'funciona': 'Se pasa de primera a segunda y a tercera.',
        'horquilla': 'Primer plano de la horquilla empujando el collarin.',
        'engranajes': 'Primer plano de los dientes engranando.',
        'despiece': 'Caja, ejes, engranajes y horquillas se separan.',
        'de_cerca': 'Primer plano del collarin enganchando un engranaje.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'eje_entrada': 'el eje de entrada (viene del motor)',
        'eje_intermedio': 'el eje intermedio',
        'eje_salida': 'el eje de salida (va a las ruedas)',
        'salida0': 'el engranaje de primera',
        'salida1': 'el engranaje de segunda',
        'salida2': 'el engranaje de tercera',
        'collarin_a': 'el collarin (engancha la marcha)',
        'horquilla_a': 'la horquilla (la mueve la palanca)',
        'caja_cc': 'la caja',
    }
    CENTRO = (0.0, 0, 0.6)
    TAM = 2.8
    ALEJA = 1.7

    def construir(self, opc):
        M = self.M
        self.carcasa(caja_hueca('caja_cc', -2.7, 2.5, -1.1, 1.1, -1.0, 2.2, 0.07, M['aluminio']))
        self.ent = vacio('entrada_piv', (0, 0, ZS))
        cil('eje_entrada', 0.12, 1.8, (-2.9 + 0.9 - 0.2, 0, 0), rot=(0, math.pi / 2, 0), m=M['acero']).parent = self.ent
        ge = rueda_dentada('engranaje_entrada', 0.45, 14, 0.3, M['acero_o'], eje='X')
        ge.location = (XE, 0, 0)
        ge.parent = self.ent
        self.inter = vacio('intermedio_piv', (0, 0, ZI))
        cil('eje_intermedio', 0.12, 4.2, (0, 0, 0), rot=(0, math.pi / 2, 0), m=M['acero']).parent = self.inter
        gi = rueda_dentada('intermedio_e', 0.75, 22, 0.3, M['acero_o'], eje='X')
        gi.location = (XE, 0, 0)
        gi.parent = self.inter
        self.sal = vacio('salida_piv', (0, 0, ZS))
        cil('eje_salida', 0.12, 4.2, (0.95, 0, 0), rot=(0, math.pi / 2, 0), m=M['acero']).parent = self.sal
        caja('marca_salida', 2.6, 3.0, -0.14, 0.14, 0.1, 0.16, M['amarillo']).parent = self.sal
        self.locos = []
        COL = (M['rojo'], M['verde'], M['azul'])
        for i, (x, rc, rs) in enumerate(MARCHAS):
            g = rueda_dentada(f'inter{i}', rc, max(12, int(rc * 30)), 0.3, M['acero_o'], eje='X')
            g.location = (x, 0, 0)
            g.parent = self.inter
            pv = vacio(f'salida_piv{i}', (x, 0, ZS))
            gs = rueda_dentada(f'salida{i}', rs, max(12, int(rs * 30)), 0.3, COL[i], eje='X')
            gs.parent = pv
            self.locos.append((pv, rc / rs))
        self.cols = []
        for nombre, x in (('collarin_a', 0.9), ('collarin_b', -1.1)):
            c = vacio(f'{nombre}_piv', (x, 0, ZS))
            tubo(nombre, 0.3, 0.13, 0.28, (0, 0, 0), M['amarillo'], rot=(0, math.pi / 2, 0)).parent = c
            hq = caja(nombre.replace('collarin', 'horquilla'), -0.05, 0.05, -0.08, 0.08, 0.3, 1.05, M['acero_o'])
            hq.parent = c
            self.cols.append(c)
        cil('varilla_h', 0.05, 3.0, (-0.1, 0, ZS + 1.05), rot=(0, math.pi / 2, 0), m=M['acero'])
        self.ang_e, self.ang_s = 0.0, 0.0
        for o, d in ((self._carcasas[0], (0, 2.4, 0)), (self.inter, (0, 0, -1.3)), (self.cols[0], (0, -1.2, 0.8)), (self.cols[1], (0, -1.2, 0.8))):
            self.separa(o, d)

    def marcha(self, a, p):
        """(marcha elegida 0 = punto muerto, 1, 2, 3; cuanto ha entrado el collarin 0-1)."""
        if a in ('primera', 'segunda', 'tercera', 'horquilla', 'de_cerca'):
            m = {'primera': 1, 'segunda': 2, 'tercera': 3}.get(a, 1)
            return m, suave((p - 0.15) / 0.35)
        if a == 'funciona':
            k = min(2, int(p * 3))
            u = p * 3 - k
            return k + 1, suave(u / 0.3)
        return 0, 0.0

    def animar(self, a, p, t, f):
        w = 0.0 if a in ('general', 'lejos', 'despiece') else 4.0
        m, k = self.marcha(a, p)
        self.ang_e += w / FPS
        self.ang_i = -self.ang_e * 0.45 / 0.75
        locos = []
        for i, (pv, rel) in enumerate(self.locos):
            locos.append(-self.ang_i * rel)
            pv.rotation_euler = (locos[-1], 0, 0)
            clave(pv, 'rotation_euler', f)
        if m and k > 0.95:                               # enganchada: el eje de salida gira con su engranaje
            self.ang_s += 0.6 * w * self.locos[m - 1][1] / FPS
        self.ent.rotation_euler = (self.ang_e, 0, 0)
        self.inter.rotation_euler = (self.ang_i, 0, 0)
        self.sal.rotation_euler = (self.ang_s, 0, 0)
        for o in (self.ent, self.inter, self.sal):
            clave(o, 'rotation_euler', f)
        da = 0.3 * k if m == 1 else (-0.3 * k if m == 2 else 0.0)
        db = 0.3 * k if m == 3 else 0.0
        self.cols[0].location = (0.9 + da, 0, ZS)
        self.cols[1].location = (-1.1 + db, 0, ZS)
        for c in self.cols:
            c.rotation_euler = (self.ang_s, 0, 0)
            clave(c, 'location', f)
            clave(c, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a in ('horquilla', 'de_cerca'):
            return lerp(V(2.0, -3.6, 2.6), V(1.8, -3.2, 2.4), q), V(0.9, 0, ZS + 0.3), 40
        if a == 'engranajes':
            return lerp(V(-1.4, -3.6, 1.2), V(-1.2, -3.2, 1.0), q), V(-0.6, 0, 0.6), 40
        return None
