"""Tecla mecanica de un teclado en corte: al pulsar, el vastago baja, comprime el muelle y deja que las dos laminas de
metal se toquen; se cierra el circuito, el chip lee que tecla es y la letra sale en la pantalla."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, muelle, Flujo

RECORRIDO = 0.4


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'Una tecla grande sobre su placa, junto a una pantalla.',
        'por_dentro': 'La tecla se abre por la mitad: vastago, muelle y laminas.',
        'funciona': 'Se pulsa, se cierra el contacto y la letra aparece.',
        'pulsa': 'El vastago baja y comprime el muelle.',
        'contacto': 'Primer plano de las dos laminas tocandose.',
        'senal': 'La senal corre por la placa hasta el chip y la pantalla.',
        'suelta': 'Al soltar, el muelle devuelve la tecla arriba y el contacto se abre.',
        'despiece': 'Tecla, vastago, muelle, carcasa y placa se separan.',
        'de_cerca': 'Primer plano del muelle.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'tecla_k': 'la tecla',
        'vastago': 'el vastago',
        'muelle_k': 'el muelle (devuelve la tecla)',
        'lamina_fija': 'la lamina fija',
        'lamina_movil': 'la lamina movil',
        'placa_k': 'la placa de circuito',
        'chip_k': 'el chip (lee la tecla)',
        'pantalla_k': 'la pantalla',
    }
    CENTRO = (0.8, 0, 1.0)
    TAM = 2.4

    def construir(self, opc):
        M = self.M
        caja('placa_k', -1.6, 3.6, -1.2, 1.2, -0.12, 0, M['verde'])
        for k, (x0, x1) in enumerate(((0.2, 1.4), (1.4, 1.5))):
            caja(f'pista{k}', x0, x1, -0.05, 0.05, 0, 0.012, M['cobre'])
        caja('pista2', 1.45, 1.55, -0.05, 1.0, 0, 0.012, M['cobre'])
        chip = caja('chip_k', 1.2, 1.9, 0.7, 1.2, 0, 0.12, M['negro'])
        cuerpo = self.carcasa(caja_hueca('carcasa_k', -0.7, 0.7, -0.7, 0.7, 0, 0.9, 0.06, mat('gris_k', (0.2, 0.2, 0.22), 0, 0.4), abierta_arriba=True))
        self.mov = vacio('tecla_piv', (0, 0, 0))
        tec = self.carcasa(caja_hueca('tecla_k', -0.95, 0.95, -0.95, 0.95, 1.05, 1.55, 0.07, M['blanco']))
        tec.parent = self.mov
        vas = caja('vastago', -0.12, 0.12, -0.12, 0.12, 0.35, 1.1, mat('rojo_k', (0.8, 0.1, 0.1), 0, 0.4))
        vas.parent = self.mov
        caja('leva_k', 0.12, 0.3, -0.06, 0.06, 0.4, 0.55, mat('rojo_k2', (0.8, 0.1, 0.1), 0, 0.4)).parent = self.mov
        self.mu = muelle('muelle_k', 0.2, 0.75, 6, 0.025, M['acero'])
        self.mu.location = (0, 0, 0.06)
        caja('lamina_fija', 0.5, 0.54, -0.1, 0.1, 0.06, 0.75, M['laton'])
        self.lam = vacio('lamina_piv', (0.4, 0, 0.06))
        caja('lamina_movil', -0.02, 0.02, -0.1, 0.1, 0, 0.65, M['laton']).parent = self.lam
        self.PAN = mat('pantalla_m', (0.05, 0.05, 0.08), 0, 0.2, (0.2, 0.9, 0.5), 0.0)
        caja('marco_pant', 2.2, 3.5, 0.2, 0.4, 0, 1.4, M['negro'])
        caja('pantalla_k', 2.3, 3.4, 0.18, 0.2, 0.15, 1.3, self.PAN)
        # la letra: dos patas y una barra en la pantalla
        LET = mat('letra', (1, 1, 1), 0, 0.3, (1, 1, 1), 0.9)
        self.letra = vacio('letra_piv', (2.85, 0.15, 0.75))
        for nombre, rot, dx in (('letra_a', 0.35, -0.12), ('letra_b', -0.35, 0.12)):
            l = caja(nombre, -0.03, 0.03, -0.005, 0.005, -0.3, 0.3, LET)
            l.rotation_euler = (0, rot, 0)
            l.location = (dx, 0, 0)
            l.parent = self.letra
        caja('letra_c', -0.12, 0.12, -0.005, 0.005, -0.08, -0.03, LET).parent = self.letra
        CHI = mat('senal_k', (1, 0.9, 0.3), 0, 0.3, (1, 0.85, 0.2), 0.9)
        self.senal = Flujo('senal', [(0.52, 0, 0.05), (1.45, 0, 0.03), (1.5, 0.9, 0.03), (1.9, 0.95, 0.1), (2.3, 0.6, 0.2), (2.85, 0.2, 0.75)], 8, CHI, 0.04)
        for o, d in ((self.mov, (0, 0, 1.8)), (vas, (0, -0.8, 0.6)), (self.mu, (0, -1.4, 0.3)), (cuerpo, (0, 1.5, 0)), (chip, (0, 0.6, 0.4))):
            self.separa(o, d)

    def baja(self, a, p):
        if a == 'pulsa':
            return suave(p * 1.5)
        if a == 'suelta':
            return 1 - suave(p * 1.5)
        if a in ('funciona', 'senal'):
            return math.sin(math.pi * min(1.0, p * 1.6)) ** 0.5 if a == 'funciona' else 1.0
        if a in ('contacto', 'de_cerca', 'por_dentro'):
            return 0.5 + 0.5 * math.sin(p * 2 * math.pi * 2)
        return 0.0

    def animar(self, a, p, t, f):
        b = self.baja(a, p)
        self.mov.location = (0, 0, -RECORRIDO * b)
        clave(self.mov, 'location', f)
        self.mu.scale = (1, 1, (0.75 - RECORRIDO * b) / 0.75)
        clave(self.mu, 'scale', f)
        toca = b > 0.5
        self.lam.rotation_euler = (0, 0.12 if toca else -0.05, 0)
        clave(self.lam, 'rotation_euler', f)
        self.senal.mover(t, f, 0.8, toca)
        luz = 0.9 if toca or (a == 'funciona' and p > 0.3) else 0.0
        brillo(self.PAN, (0.2, 0.9, 0.5), 0.25 if luz else 0.05, f)
        self.letra.scale = (1, 1, 1) if luz else (0.001, 0.001, 0.001)
        clave(self.letra, 'scale', f)

    def plano(self, a, p, q, t):
        if a in ('contacto', 'pulsa', 'suelta'):
            return lerp(V(1.6, -2.6, 1.0), V(1.4, -2.2, 0.9), q), V(0.3, 0, 0.5), 45
        if a == 'senal':
            return lerp(V(1.6, -4.4, 2.6), V(1.6, -4.0, 2.4), q), V(1.6, 0.4, 0.5), 45
        if a == 'de_cerca':
            return lerp(V(-1.4, -2.6, 1.2), V(-1.2, -2.2, 1.0), q), V(0, 0, 0.5), 45
        return None
