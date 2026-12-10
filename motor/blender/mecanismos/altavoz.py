"""Altavoz en corte: iman, bobina movil, cono de carton, suspension y las ondas de sonido que salen al vibrar."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, cono, anillo

GX = math.pi / 2


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El altavoz de tres cuartos, vibrando con la musica.',
        'por_dentro': 'Se abre por la mitad: iman, bobina y cono.',
        'funciona': 'Llega la senal, la bobina empuja y tira del cono y salen ondas de sonido.',
        'bobina': 'Primer plano de la bobina dentro del hueco del iman, moviendose adelante y atras.',
        'grave': 'Un bajo: el cono se mueve mucho y despacio, ondas grandes.',
        'agudo': 'Un agudo: el cono tiembla deprisa y poco, ondas pequenas y juntas.',
        'iman': 'El iman y la pieza polar (lo que no se mueve).',
        'despiece': 'Cono, bobina, arana e iman se separan.',
        'de_cerca': 'Primer plano del cono y la suspension.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'cono_alt': 'el cono (empuja el aire)',
        'bobina_movil': 'la bobina movil (por ella pasa la senal)',
        'iman_alt': 'el iman permanente',
        'polo': 'la pieza polar (centro del iman)',
        'suspension': 'la suspension de goma del borde',
        'arana': 'la arana (centra la bobina)',
        'chasis': 'el chasis',
        'ondas': 'las ondas de sonido',
    }
    CENTRO = (-0.3, 0, 0)
    ALEJA = 1.5
    TAM = 1.7
    CERCA = 2.2

    def construir(self, opc):
        M = self.M
        self.carcasa(tubo('iman_alt', 1.0, 0.5, 0.5, (0.9, 0, 0), mat('ferrita', (0.12, 0.12, 0.13), 0.3, 0.6), rot=(0, GX, 0)))
        self.carcasa(tubo('placa', 1.0, 0.42, 0.12, (0.6, 0, 0), M['acero_o'], rot=(0, GX, 0)))
        self.carcasa(cil('polo', 0.34, 0.9, (0.85, 0, 0), (0, GX, 0), M['acero']))
        ch = cono('chasis', 0.95, 1.85, 1.4, (-0.15, 0, 0), (0, -GX, 0), M['acero_o'])
        restar(ch, [cono('h', 0.88, 1.78, 1.5, (-0.2, 0, 0), (0, -GX, 0))])
        self.carcasa(ch)
        self.movil = vacio('movil', (0, 0, 0))
        co = cono('cono_alt', 0.42, 1.55, 1.1, (-0.2, 0, 0), (0, -GX, 0), mat('carton', (0.08, 0.08, 0.09), 0, 0.85))
        restar(co, [cono('h', 0.38, 1.51, 1.12, (-0.24, 0, 0), (0, -GX, 0))])
        self.carcasa(co)
        co.parent = self.movil
        bo = tubo('bobina_movil', 0.4, 0.36, 0.6, (0.55, 0, 0), M['cobre'], rot=(0, GX, 0))
        self.carcasa(bo)
        bo.parent = self.movil
        cap = esfera('tapa_polvo', 0.42, (0.3, 0, 0), M['negro'], 32)
        cap.scale = (0.4, 1, 1)
        cap.parent = self.movil
        self.carcasa(anillo('suspension', 1.6, 0.1, (-0.75, 0, 0), M['goma'], (0, GX, 0)))
        ar = tubo('arana', 0.95, 0.42, 0.04, (0.25, 0, 0), mat('tela_ar', (0.7, 0.6, 0.4), 0, 0.9), rot=(0, GX, 0))
        self.carcasa(ar)
        self.ONDA = mat('onda_m', (0.3, 0.7, 1), 0, 0.3, (0.3, 0.7, 1), 0.6, alfa=0.5)
        self.ondas = [anillo('ondas' if k == 0 else f'onda{k}', 1.0, 0.025, (-1.2, 0, 0), self.ONDA, (0, GX, 0)) for k in range(4)]
        for o, d in ((self.movil, (-1.6, 0, 0)), (bo, (-0.8, 0, 0)), (ar, (-0.4, 0, 0)), (self._carcasas[0], (1.2, 0, 0)),
                     (self._carcasas[2], (1.9, 0, 0))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        if a == 'grave':
            fr, amp = 3.0, 0.12
        elif a == 'agudo':
            fr, amp = 25.0, 0.02
        elif a in ('general', 'lejos', 'despiece', 'iman'):
            fr, amp = 6.0, 0.03
        else:
            fr, amp = 6.0, 0.07 * (1 + 0.5 * math.sin(t * 1.3))
        x = amp * math.sin(t * fr)
        self.movil.location = (x, 0, 0)
        clave(self.movil, 'location', f)
        separa = {'grave': 1.2, 'agudo': 0.35}.get(a, 0.7)
        ver = a not in ('general', 'lejos', 'despiece', 'iman', 'bobina')
        for k, o in enumerate(self.ondas):
            u = (t * fr / (2 * math.pi) * separa * 0.5 + k / 4) % 1.0
            o.location = (-1.2 - u * 3.5, 0, 0) if ver else (0, 0, -60)
            s = 1 + u * 1.5
            o.scale = (s, s, s)
            clave(o, 'location', f)
            clave(o, 'scale', f)
        brillo(self.ONDA, (0.3, 0.7, 1), 0.6, f)

    def plano(self, a, p, q, t):
        if a == 'bobina':
            return lerp(V(0.2, -1.8, 0.9), V(0.3, -1.5, 0.7), q), V(0.6, 0, 0.3), 45
        if a == 'iman':
            return lerp(V(1.8, -2.6, 1.3), V(1.6, -2.2, 1.1), q), V(0.8, 0, 0), 45
        if a in ('funciona', 'grave', 'agudo'):
            return lerp(V(-3.4, -5.2, 1.6), V(-3.2, -4.8, 1.4), q), V(-1.6, 0, 0), 40
        return None
