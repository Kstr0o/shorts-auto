"""Direccion de cremallera de un coche: volante, columna, pinon, cremallera dentada, bieletas y las dos ruedas que giran."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, rueda_dentada, girar_alrededor

PASO = 0.2         # paso de los dientes de la cremallera
R_PIN = 0.32       # radio del pinon


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'Volante, columna, cremallera y ruedas de tres cuartos.',
        'por_dentro': 'La caja de la cremallera se abre y se ve el pinon engranado en la barra dentada.',
        'funciona': 'El volante gira a un lado y al otro y las ruedas le siguen.',
        'izquierda': 'Giro a la izquierda: el pinon empuja la cremallera y las ruedas apuntan a la izquierda.',
        'derecha': 'Giro a la derecha.',
        'pinon': 'Primer plano del pinon girando sobre los dientes de la cremallera.',
        'ruedas': 'Desde arriba y de frente: las dos ruedas giran a la vez.',
        'despiece': 'Volante, columna, pinon, cremallera y bieletas se separan.',
        'de_cerca': 'Primer plano de la caja de direccion.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'volante_dir': 'el volante',
        'columna': 'la columna de direccion',
        'pinon': 'el pinon (rueda dentada al final de la columna)',
        'cremallera_dir': 'la cremallera (barra dentada que va de lado a lado)',
        'bieleta_izq': 'la bieleta (une la cremallera con la rueda)',
        'rueda_izq': 'la rueda izquierda',
        'rueda_der': 'la rueda derecha',
        'caja_dir': 'la caja de la direccion',
    }
    CENTRO = (0, 0, 0.6)
    ALEJA = 1.35
    TAM = 2.7

    def construir(self, opc):
        M = self.M
        self.carcasa(tubo('caja_dir', 0.38, 0.32, 3.4, (0, 0, 0), M['aluminio'], rot=(0, math.pi / 2, 0)))
        self.crem = vacio('crem', (0, 0, 0))
        barra = caja('cremallera_dir', -2.0, 2.0, -0.12, 0.12, -0.2, 0.05, M['acero'])
        barra.parent = self.crem
        for k in range(-7, 8):
            caja(f'diente_c{k}', k * PASO - 0.06, k * PASO + 0.06, -0.12, 0.12, 0.05, 0.17, M['acero']).parent = self.crem
        self.pinon = rueda_dentada('pinon', R_PIN, 10, 0.24, M['acero_o'], eje='Y')
        self.pinon.location = (0, 0, 0.17 + R_PIN - 0.03)
        self.col = vacio('col_piv', (0, 0, 0.17 + R_PIN - 0.03))
        c = cil('columna', 0.07, 3.0, (0, -1.5, 0), (math.pi / 2, 0, 0), M['acero'])
        c.parent = self.col
        self.volante = vacio('volante_piv', (0, -3.0, 0))
        self.volante.parent = self.col
        aro = cil('volante_dir', 0.9, 0.1, (0, 0, 0), (math.pi / 2, 0, 0), M['goma'], 64)
        restar(aro, [cil('h', 0.78, 0.5, (0, 0, 0), (math.pi / 2, 0, 0), v=64)])
        aro.parent = self.volante
        for k in range(3):
            r = caja(f'radio{k}', -0.05, 0.05, -0.04, 0.04, 0, 0.8, M['goma'])
            girar_alrededor(r, 'Y', k * 2 * math.pi / 3 + math.pi).parent = self.volante
        self.col.rotation_euler = (-0.9, 0, 0)               # la columna sube hacia el conductor
        self.ruedas, self.bieletas = [], []
        for lado, nombre in ((-1, 'izq'), (1, 'der')):
            piv = vacio(f'mangueta_{nombre}', (lado * 2.8, 0.6, 0))
            rr = cil(f'rueda_{nombre}', 0.85, 0.55, (0, 0, 0), (0, math.pi / 2, 0), M['goma'], 64)
            rr.parent = piv
            ll = cil(f'llanta_{nombre}', 0.5, 0.57, (0, 0, 0), (0, math.pi / 2, 0), M['aluminio'], 32)
            ll.parent = piv
            brazo = caja(f'brazo_{nombre}', -lado * 0.05, -lado * 0.5, -0.06, 0.06, -0.06, 0.06, M['acero'])
            brazo.location = (0, -0.6, 0)
            brazo.parent = piv
            self.ruedas.append((piv, lado))
            b = caja(f'bieleta_{nombre}', -0.5, 0.5, -0.05, 0.05, -0.05, 0.05, M['acero'])
            self.bieletas.append((b, lado))
        for o, dd in ((self.col, (0, -0.8, 1.6)), (self.pinon, (0, 0, 0.9)), (self.crem, (0, 0, -0.9))):
            self.separa(o, dd)
        self.giro_v = 0.0

    def animar(self, a, p, t, f):
        if a == 'izquierda':
            g = -suave(p * 1.3)
        elif a == 'derecha':
            g = suave(p * 1.3)
        elif a in ('funciona', 'pinon', 'ruedas', 'de_cerca', 'gira', 'por_dentro'):
            g = math.sin(t * 1.6)
        else:
            g = 0.25 * math.sin(t * 0.8)
        giro = g * 2.4                       # vueltas del pinon en radianes
        x = -giro * R_PIN                     # la cremallera avanza lo que rueda el pinon
        self.crem.location = (x, 0, 0)
        clave(self.crem, 'location', f)
        self.pinon.rotation_euler = (0, giro, 0)
        clave(self.pinon, 'rotation_euler', f)
        self.volante.rotation_euler = (0, giro, 0)
        clave(self.volante, 'rotation_euler', f)
        ang = -x * 0.55
        for (piv, lado), (b, _) in zip(self.ruedas, self.bieletas):
            piv.rotation_euler = (0, 0, ang)
            clave(piv, 'rotation_euler', f)
            ext = V(lado * 2.0 + x, 0, 0)                               # punta de la cremallera
            m = V(*piv.location) + V(-lado * 0.5 * math.cos(ang) + 0.6 * math.sin(ang), -0.6 * math.cos(ang) - lado * 0.5 * math.sin(ang), 0)
            d = m - ext
            b.location = (ext + m) / 2
            b.rotation_euler = (0, 0, math.atan2(d.y, d.x))
            b.scale = (d.length, 1, 1)
            for prop in ('location', 'rotation_euler', 'scale'):
                clave(b, prop, f)

    def plano(self, a, p, q, t):
        if a == 'pinon':
            return lerp(V(-1.2, -1.9, 1.3), V(-0.9, -1.6, 1.0), q), V(0, 0, 0.3), 45
        if a == 'ruedas':
            return lerp(V(0.5, -6.5, 8.5), V(0.4, -6.0, 8.0), q), V(0, 0.2, 0), 40
        if a == 'general':
            return lerp(V(-6.5, -10.0, 5.2), V(-6.0, -9.4, 4.8), q), V(0, -0.4, 0.7), 40
        if a in ('izquierda', 'derecha', 'funciona', 'por_dentro'):
            return lerp(V(-5.2, -8.6, 4.4), V(-4.8, -8.0, 4.0), q), V(0, -0.4, 0.6), 40
        if a == 'de_cerca':
            return lerp(V(-3.8, -3.2, 1.7), V(-3.4, -2.8, 1.4), q), V(-2.2, 0.2, 0), 45
        return None
