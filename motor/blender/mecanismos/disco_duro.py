"""Disco duro por dentro: platos de espejo que giran, brazo con el cabezal que vuela sobre ellos, motor e iman del brazo."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, tubo, girar_alrededor

ZP = 0.15          # altura del plato de arriba
BRAZO = (1.55, 1.25)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El disco duro cerrado, con su tapa y la placa.',
        'por_dentro': 'La caja se abre: platos de espejo y el brazo encima.',
        'funciona': 'Los platos giran a toda velocidad y el brazo salta de una pista a otra leyendo datos.',
        'busca': 'El brazo barre el plato de dentro afuera buscando un archivo.',
        'cabezal': 'Primerisimo plano del cabezal volando a un pelo del plato.',
        'lee': 'El cabezal lee: la pista se ilumina bajo el y salen datos por el cable.',
        'aparca': 'Se apaga: el brazo se va a su rampa fuera del plato y el plato se para.',
        'despiece': 'Tapa, platos, brazo e iman se separan.',
        'de_cerca': 'Primer plano del brazo y el iman.',
        'arriba': 'Vista desde arriba del plato y el brazo.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'plato': 'el plato magnetico (donde se guardan los datos)',
        'brazo_hdd': 'el brazo actuador',
        'cabezal_hdd': 'el cabezal de lectura y escritura',
        'bobina_hdd': 'la bobina que mueve el brazo',
        'iman_hdd': 'el iman del brazo',
        'eje_hdd': 'el motor del eje',
        'caja_hdd': 'la caja de aluminio',
        'pista': 'la pista que se esta leyendo',
    }
    CENTRO = (0.3, 0.3, 0)
    ALEJA = 1.5
    TAM = 1.9

    def construir(self, opc):
        M = self.M
        self.carcasa(caja_hueca('caja_hdd', -1.9, 2.6, -1.9, 2.5, -0.35, 0.55, 0.08, M['aluminio'], abierta_arriba=True))
        self.tapa = caja('tapa_hdd', -1.9, 2.6, -1.9, 2.5, 0.47, 0.55, M['aluminio'])     # solo con el disco cerrado
        ESPEJO = mat('espejo', (0.9, 0.9, 0.95), 1, 0.05)
        self.disco = vacio('platos', (0, 0, 0))
        for k, z in enumerate((ZP, ZP - 0.28)):
            p = cil('plato' if k == 0 else f'plato{k}', 1.6, 0.04, (0, 0, z), m=ESPEJO, v=128)
            p.parent = self.disco
        for k in range(12):                              # reflejos para que se vea el giro
            r = caja(f'reflejo{k}', 0.3, 1.55, -0.004, 0.004, ZP + 0.02, ZP + 0.022, M['acero_o'])
            girar_alrededor(r, 'Z', k * math.pi / 6).parent = self.disco
        cil('eje_hdd', 0.3, 0.5, (0, 0, ZP), m=M['acero']).parent = self.disco
        self.PISTA = mat('pista_m', (0.2, 0.6, 1), 0, 0.2, (0.2, 0.7, 1), 0)
        self.pista = tubo('pista', 1.0, 0.97, 0.005, (0, 0, ZP + 0.024), self.PISTA, v=128)
        self.brazo = vacio('brazo_piv', (BRAZO[0], BRAZO[1], ZP + 0.06))
        ba = extruir('brazo_hdd', [(0, -0.1), (0, 0.1), (-1.9, 0.04), (-1.9, -0.04)], 0.03, M['acero'])
        ba.rotation_euler = (math.pi / 2, 0, 0)                      # de canto a plano
        ba.parent = self.brazo
        cab = caja('cabezal_hdd', -1.98, -1.84, -0.05, 0.05, -0.05, 0.0, M['negro'])
        cab.parent = self.brazo
        bo = caja('bobina_hdd', 0.0, 0.55, -0.25, 0.25, -0.03, 0.03, M['cobre'])
        bo.parent = self.brazo
        cil('pivote_hdd', 0.13, 0.5, (0, 0, -0.1), m=M['acero_o']).parent = self.brazo
        im = caja('iman_hdd', BRAZO[0] - 0.05, BRAZO[0] + 0.75, BRAZO[1] - 0.45, BRAZO[1] + 0.45, ZP + 0.12, ZP + 0.2, M['acero_o'])
        caja('rampa', 1.55, 1.75, -0.4, -0.15, ZP - 0.05, ZP + 0.12, M['negro'])
        caja('placa_hdd', -1.9, 2.6, -1.9, 2.5, -0.47, -0.37, M['verde'])
        self.DATOS = mat('datos_m', (0.2, 1, 0.5), 0, 0.3, (0.2, 1, 0.5), 0.9)
        self.datos = [esfera(f'bit{k}', 0.04, (0, 0, -60), self.DATOS, 12) for k in range(6)]
        for o, d in ((self._carcasas[0], (0, 0, -1.4)), (self.disco, (0, 0, 0.9)), (self.brazo, (0.6, 0, 1.6)), (im, (0, 0, 2.3))):
            self.separa(o, d)
        self.ang, self.w = 0.0, 0.0

    def animar(self, a, p, t, f):
        self.tapa.location = (0, 0, 0 if a in self.CERRADAS else -60)
        clave(self.tapa, 'location', f)
        on = not (a == 'aparca' and p > 0.4) and a not in ('general', 'lejos')
        self.w += ((25.0 if on else 0.0) - self.w) * (0.1 if on else 0.05)
        self.ang += self.w / FPS
        self.disco.rotation_euler = (0, 0, self.ang)
        clave(self.disco, 'rotation_euler', f)
        if a == 'busca':
            ang = lerp(-0.15, 0.45, 0.5 + 0.5 * math.sin(t * 2.2))
        elif a == 'funciona':
            ang = [0.05, 0.35, 0.18, 0.42, -0.1][int(t * 2.5) % 5]
        elif a == 'aparca':
            ang = lerp(0.2, -0.72, suave(p * 2))
        elif a in ('general', 'lejos'):
            ang = -0.72
        else:
            ang = 0.2
        self.brazo.rotation_euler = (0, 0, ang)
        clave(self.brazo, 'rotation_euler', f)
        cab = V(BRAZO[0], BRAZO[1], 0) + V(-1.91 * math.cos(ang), -1.91 * math.sin(ang), 0)
        r = cab.length
        self.pista.scale = (r / 0.985, r / 0.985, 1)
        clave(self.pista, 'scale', f)
        lee = a in ('lee', 'cabezal', 'funciona')
        brillo(self.PISTA, (0.2, 0.7, 1), 0.8 if lee else 0.0, f)
        for k, b in enumerate(self.datos):
            u = (t * 1.5 + k / 6) % 1.0
            b.location = (cab + (V(BRAZO[0], BRAZO[1], 0) - cab) * u + V(0, 0, ZP + 0.1)) if lee else V(0, 0, -60)
            clave(b, 'location', f)

    def plano(self, a, p, q, t):
        if a == 'cabezal':
            return lerp(V(-1.2, -1.2, ZP + 0.35), V(-1.0, -1.0, ZP + 0.25), q), V(-0.3, 0.0, ZP), 50
        if a == 'arriba':
            return lerp(V(0.4, -0.6, 7.5), V(0.4, -0.4, 6.5), q), V(0.4, 0.3, 0), 40
        if a == 'de_cerca':
            return lerp(V(0.4, -1.2, 1.6), V(0.6, -0.9, 1.3), q), V(1.6, 1.1, ZP), 45
        return None
