"""Diferencial de coche en corte: pinon, corona, satelites y planetarios; en las curvas cada rueda gira a su velocidad."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, rueda_dentada

RC, RS, RP = 1.0, 0.22, 0.3     # radios de corona, satelites y planetarios


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El diferencial cerrado con los dos palieres y las ruedas.',
        'por_dentro': 'La carcasa se abre y se ven la corona, el pinon y los satelites.',
        'funciona': 'En recta: el pinon mueve la corona y las dos ruedas giran igual; los satelites no giran sobre si mismos.',
        'curva': 'En curva: la rueda de fuera gira mas deprisa y los satelites empiezan a girar.',
        'atascada': 'Una rueda atascada: la otra gira el doble (por eso un coche se queda patinando).',
        'pinon_corona': 'Primer plano del pinon empujando los dientes de la corona.',
        'satelites': 'Primer plano de los satelites dentro de la caja.',
        'despiece': 'Corona, satelites, planetarios y palieres se separan.',
        'de_cerca': 'Primer plano del centro del diferencial.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'pinon_dif': 'el pinon de ataque (viene del motor)',
        'corona': 'la corona (rueda grande que mueve todo)',
        'satelite': 'un satelite (los engranajes pequenos que se ajustan en las curvas)',
        'planetario_izq': 'el planetario izquierdo (mueve la rueda izquierda)',
        'palier_izq': 'el palier (eje) de la rueda izquierda',
        'rueda_dif_izq': 'la rueda izquierda',
        'rueda_dif_der': 'la rueda derecha',
        'caja_dif': 'la carcasa del diferencial',
    }
    CENTRO = (0, 0, 0)
    TAM = 2.2

    def construir(self, opc):
        M = self.M
        self.carcasa(tubo('caja_dif', 1.35, 1.27, 1.6, (0.15, 0, 0), M['acero_o'], rot=(0, math.pi / 2, 0), fondo=True, tapa=True))
        self.portador = vacio('portador', (0, 0, 0))
        co = cil('corona', RC, 0.12, (0.62, 0, 0), (0, math.pi / 2, 0), M['laton'], 96)
        co.parent = self.portador
        for k in range(36):
            a = 2 * math.pi * k / 36
            d = caja(f'diente_co{k}', -0.07, 0.07, -0.05, 0.05, -0.06, 0.06, M['laton'])
            d.location = (0.49, 0.85 * math.cos(a), 0.85 * math.sin(a))
            d.rotation_euler = (a, 0, 0)
            d.parent = self.portador
        jaula = tubo('jaula', 0.62, 0.56, 0.9, (0, 0, 0), M['acero'], rot=(0, math.pi / 2, 0))
        jaula.parent = self.portador
        self.carcasa(jaula)
        cruz = cil('cruceta', 0.05, 1.1, (0, 0, 0), m=M['acero'])
        cruz.parent = self.portador
        self.sats = []
        for s in (1, -1):
            piv = vacio('sat_piv', (0, 0, s * 0.36))
            piv.parent = self.portador
            g = rueda_dentada('satelite' if s > 0 else 'satelite2', RS, 10, 0.12, M['acero_o'])
            g.parent = piv
            self.sats.append(piv)
        self.planet, self.ruedas = [], []
        for s, nombre in ((-1, 'izq'), (1, 'der')):
            piv = vacio(f'eje_{nombre}', (0, 0, 0))
            g = rueda_dentada(f'planetario_{nombre}', RP, 12, 0.12, M['acero'], eje='X')
            g.location = (s * 0.36, 0, 0)
            g.parent = piv
            cil(f'palier_{nombre}', 0.08, 2.6, (s * 1.6, 0, 0), (0, math.pi / 2, 0), M['acero']).parent = piv
            r = cil(f'rueda_dif_{nombre}', 0.9, 0.5, (s * 3.1, 0, 0), (0, math.pi / 2, 0), M['goma'], 64)
            r.parent = piv
            cil(f'llanta_dif_{nombre}', 0.5, 0.52, (s * 3.1, 0, 0), (0, math.pi / 2, 0), M['aluminio'], 32).parent = piv
            caja(f'marca_{nombre}', s * 3.1 - 0.27, s * 3.1 + 0.27, -0.06, 0.06, 0.2, 0.48, M['amarillo']).parent = piv
            self.planet.append(piv)
        self.pinon = vacio('pinon_piv', (0.49 - 0.07 - 0.3, -0.85, 0))
        pi = rueda_dentada('pinon_dif', 0.3, 9, 0.2, M['acero_o'], eje='Y')
        pi.parent = self.pinon
        cil('cardan', 0.09, 2.2, (0, -1.2, 0), (math.pi / 2, 0, 0), M['acero']).parent = self.pinon
        for o, dd in ((self.pinon, (0, -1.4, 0)), (self.planet[0], (-1.0, 0, 0)), (self.planet[1], (1.0, 0, 0)),
                      (self.sats[0], (0, 0, 0.7)), (self.sats[1], (0, 0, -0.7))):
            self.separa(o, dd)
        self.tc = self.dl = 0.0

    def animar(self, a, p, t, f):
        w = 0.8 if a in ('general', 'lejos') else 1.6        # vueltas de la corona (rad/s)
        if a == 'curva':
            dif = 0.5 * suave(p * 2)
        elif a == 'atascada':
            dif = -1.0
        else:
            dif = 0.0
        self.tc += w / FPS
        self.dl += dif * w / FPS
        izq = self.tc + self.dl if a != 'atascada' else 0.0
        der = self.tc - self.dl if a != 'atascada' else 2 * self.tc
        sat = (der - self.tc) * RP / RS if a == 'atascada' else self.dl * RP / RS
        self.portador.rotation_euler = (self.tc, 0, 0)
        clave(self.portador, 'rotation_euler', f)
        for piv, ang in zip(self.planet, (izq, der)):
            piv.rotation_euler = (ang, 0, 0)
            clave(piv, 'rotation_euler', f)
        for k, piv in enumerate(self.sats):
            piv.rotation_euler = (0, 0, sat * (1 if k == 0 else -1))
            clave(piv, 'rotation_euler', f)
        self.pinon.rotation_euler = (0, -self.tc * 0.85 / 0.3, 0)
        clave(self.pinon, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a == 'pinon_corona':
            return lerp(V(-1.3, -2.6, 1.1), V(-1.0, -2.2, 0.9), q), V(0.3, -0.7, 0), 45
        if a == 'satelites':
            return lerp(V(-1.2, -3.0, 1.2), V(-1.0, -2.7, 1.0), q), V(0, 0, 0), 45
        if a == 'despiece':
            return lerp(V(-3.0, -7.0, 2.6), V(-3.4, -8.0, 3.0), q), V(0, -0.3, 0), 40
        if a in ('curva', 'atascada', 'funciona'):
            return lerp(V(-2.5, -8.0, 3.6), V(-2.2, -7.4, 3.2), q), V(0, 0, 0), 40
        return None
