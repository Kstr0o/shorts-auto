"""Aspiradora ciclonica en corte: el motor hace girar un ventilador que saca el aire por arriba; el aire entra por el
tubo, gira en el ciclon y la suciedad, mas pesada, sale despedida contra la pared y cae al deposito."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, cono, helice, Flujo


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La aspiradora de mano entera.',
        'por_dentro': 'Se abre por la mitad: ciclon, filtro, ventilador y motor.',
        'funciona': 'El aire entra con polvo, gira y sale limpio por arriba.',
        'ciclon': 'Primer plano del remolino: el polvo sale hacia la pared y cae.',
        'motor': 'El motor y el ventilador girando muy rapido.',
        'filtro': 'Primer plano del filtro que para lo mas fino.',
        'deposito': 'El polvo se acumula abajo, en el deposito.',
        'despiece': 'Deposito, ciclon, filtro, ventilador y motor se separan.',
        'de_cerca': 'Primer plano del aire girando.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'ciclon_a': 'el ciclon (hace girar el aire)',
        'deposito_a': 'el deposito del polvo',
        'filtro_a': 'el filtro',
        'ventilador_a': 'el ventilador (crea la succion)',
        'motor_a': 'el motor',
        'tubo_a': 'el tubo de entrada',
        'polvo0': 'el polvo',
    }
    CENTRO = (0.3, 0, 1.6)
    TAM = 2.4
    ALEJA = 1.1

    def construir(self, opc):
        M = self.M
        TRANS = mat('trans_a', (0.75, 0.8, 0.85), 0, 0.1, alfa=0.35)
        MOR = mat('morado_a', (0.35, 0.12, 0.55), 0.2, 0.35)
        cic = self.carcasa(tubo('ciclon_a', 0.7, 0.65, 1.8, (0, 0, 1.4), TRANS, fondo=False))
        dep = self.carcasa(tubo('deposito_a', 0.7, 0.65, 0.7, (0, 0, 0.15), TRANS, fondo=True))
        co = cono('cono_a', 0.62, 0.2, 0.9, (0, 0, 1.0), m=TRANS)
        restar(co, [cono('hueco_a', 0.57, 0.15, 1.0, (0, 0, 1.0))])
        self.carcasa(co)
        fil = self.carcasa(tubo('filtro_a', 0.5, 0.42, 0.35, (0, 0, 2.5), mat('filtro', (0.85, 0.85, 0.8), 0, 0.9), tapa=True))
        mot = self.carcasa(tubo('carcasa_motor', 0.72, 0.66, 1.0, (0, 0, 3.2), MOR, tapa=True))
        self.carcasa(caja('mango_a', 0.7, 1.6, -0.18, 0.18, 2.6, 3.5, MOR))
        tub = self.carcasa(tubo('tubo_a', 0.2, 0.15, 2.2, (0, 0, 0), M['plastico'], rot=(0, math.pi / 2 - 0.35, 0)))
        tub.location = (-1.6, 0, 1.2)
        self.ven = helice('ventilador_a', 9, 0.1, 0.55, 0.22, 0.03, 0.8, M['blanco'], 'Z')
        self.ven.location = (0, 0, 2.95)
        self.mot = cil('motor_a', 0.32, 0.5, (0, 0, 3.4), m=M['acero_o'])
        bobina = cil('bobina_a', 0.34, 0.25, (0, 0, 3.4), m=M['cobre'])
        POL = mat('polvo', (0.35, 0.28, 0.2), 0, 0.9)
        self.pila = cono('pila_polvo', 0.6, 0.15, 0.3, (0, 0, 0), m=POL)
        self.pila.location = (0, 0, -0.1)
        # el polvo: entra, gira pegado a la pared y cae
        pts = [(-2.6, 0, 0.8), (-0.7, 0, 1.6)]
        for i in range(30):
            a = math.pi + i * 0.7
            r = 0.6 - 0.25 * i / 30
            pts.append((r * math.cos(a), r * math.sin(a), 1.6 - 1.4 * i / 30))
        pts.append((0, 0, 0.0))
        self.polvo = Flujo('polvo', pts, 18, POL, 0.045)
        pa = [(-2.6, 0.08, 0.85), (-0.7, 0.1, 1.7)]
        for i in range(14):
            a = math.pi + i * 0.7
            pa.append((0.55 * math.cos(a), 0.55 * math.sin(a), 1.7 - 0.5 * i / 14))
        pa += [(0, 0, 1.4), (0, 0, 2.5), (0, 0, 3.0), (0.6, 0, 3.5), (1.2, 0, 4.0)]
        self.aire = Flujo('aire_a', pa, 16, M['aire'], 0.04)
        self.separa(dep, (0, 0, -1.0))
        self.separa(fil, (0, 0, 0.9))
        self.separa(self.ven, (0, 0, 1.6))
        self.separa(mot, (0, 0, 2.4))
        self.separa(self.mot, (0, 0, 2.3))
        self.separa(bobina, (0, 0, 2.3))
        self.separa(tub, (-1.0, 0, 0))

    def animar(self, a, p, t, f):
        on = a not in ('general', 'lejos', 'despiece')
        self.ven.rotation_euler = (0, 0, t * 25 if on else 0)
        clave(self.ven, 'rotation_euler', f)
        lleno = 0.4 + 0.6 * suave(p) if a in ('deposito', 'funciona') else 0.6
        self.pila.scale = (lleno, lleno, lleno)
        clave(self.pila, 'scale', f)
        self.polvo.mover(t, f, 0.3, on and a != 'motor')
        self.aire.mover(t, f, 0.35, on)

    def plano(self, a, p, q, t):
        if a in ('ciclon', 'de_cerca'):
            return lerp(V(-1.4, -3.6, 2.2), V(-1.2, -3.2, 2.0), q), V(0, 0, 1.2), 45
        if a == 'motor':
            return lerp(V(1.6, -3.4, 4.0), V(1.4, -3.0, 3.8), q), V(0, 0, 3.1), 45
        if a == 'filtro':
            return lerp(V(-1.2, -3.0, 3.2), V(-1.0, -2.6, 3.0), q), V(0, 0, 2.5), 45
        if a == 'deposito':
            return lerp(V(1.2, -3.4, 0.6), V(1.0, -3.0, 0.4), q), V(0, 0, 0.2), 45
        return None
