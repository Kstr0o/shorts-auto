"""Impresora 3D de filamento: bobina, engranaje que empuja el plastico, boquilla caliente y la pieza creciendo capa a capa."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, tubo, cono, rueda_dentada

CAPAS = 24
HC = 0.07          # alto de cada capa


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La impresora entera con una pieza a medio hacer.',
        'por_dentro': 'El cabezal se abre por delante: el plastico baja y se derrite en la boquilla.',
        'funciona': 'El cabezal va y viene, la cama se mueve y la pieza crece capa a capa.',
        'boquilla': 'Primerisimo plano de la boquilla al rojo dejando un hilo de plastico.',
        'capas': 'Primer plano de la pieza: se ven las capas una encima de otra.',
        'extrusor': 'El engranaje del extrusor tirando del filamento.',
        'bobina': 'La bobina de filamento girando mientras se gasta.',
        'despiece': 'Marco, cabezal, cama y bobina se separan.',
        'de_cerca': 'Primer plano del cabezal sobre la pieza.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'boquilla': 'la boquilla caliente (derrite el plastico)',
        'cabezal_3d': 'el cabezal (se mueve de lado a lado)',
        'cama': 'la cama caliente (se mueve adelante y atras)',
        'filamento': 'el filamento de plastico',
        'bobina_fil': 'la bobina de filamento',
        'extrusor': 'el engranaje que empuja el filamento',
        'pieza': 'la pieza que se esta imprimiendo',
        'marco': 'el marco',
    }
    CENTRO = (0, 0, 1.6)
    ALEJA = 1.35
    TAM = 2.0

    def construir(self, opc):
        M = self.M
        for x in (-1.8, 1.8):
            caja('marco' if x < 0 else 'marco2', x - 0.1, x + 0.1, -0.1, 0.1, 0, 3.6, M['negro'])
        caja('base_3d', -2.0, 2.0, -1.4, 1.4, -0.15, 0.1, M['negro'])
        caja('marco_arriba', -1.9, 1.9, -0.1, 0.1, 3.5, 3.7, M['negro'])
        self.cama = vacio('cama_piv', (0, 0, 0.4))
        caja('cama', -1.4, 1.4, -1.2, 1.2, -0.05, 0.05, mat('cristal_cama', (0.1, 0.1, 0.12), 0.3, 0.1)).parent = self.cama
        self.PLA = mat('pla', (0.9, 0.35, 0.08), 0, 0.45)
        self.capas = []
        for k in range(CAPAS):
            r = 0.55 + 0.18 * math.sin(k / CAPAS * math.pi * 1.5)     # un jarron
            c = tubo(f'capa{k}' if k else 'pieza', r, r - 0.12, HC * 0.92, (0, 0, 0.05 + HC * (k + 0.5)), self.PLA, v=48)
            c.parent = self.cama
            self.capas.append(c)
        self.eje_x = vacio('puente', (0, 0, 2.0))
        caja('barra_x', -1.8, 1.8, -0.06, 0.06, -0.04, 0.04, M['acero']).parent = self.eje_x
        caja('barra_x2', -1.8, 1.8, -0.06, 0.06, 0.16, 0.24, M['acero']).parent = self.eje_x
        self.cab = vacio('cabezal_piv', (0, -0.15, 0))
        self.cab.parent = self.eje_x
        ca = caja_hueca('cabezal_3d', -0.3, 0.3, -0.25, 0.25, -0.3, 0.45, 0.04, M['rojo'])
        self.carcasa(ca)
        ca.parent = self.cab
        self.BOQ = mat('boquilla_m', (0.83, 0.58, 0.22), 1, 0.25, (1, 0.25, 0.03), 0.0)
        bo = cono('boquilla', 0.09, 0.02, 0.18, (0, 0, -0.39), (math.pi, 0, 0), self.BOQ)
        bo.parent = self.cab
        caja('bloque_cal', -0.15, 0.15, -0.12, 0.12, -0.3, -0.12, M['aluminio']).parent = self.cab
        ex = rueda_dentada('extrusor', 0.12, 12, 0.1, M['laton'], eje='Y')
        ex.location = (0.11, 0, 0.25)
        ex.parent = self.cab
        self.ext = ex
        self.FIL = mat('filamento_m', (0.9, 0.35, 0.08), 0, 0.45, (1, 0.35, 0.05), 0)
        cil('filamento', 0.03, 0.85, (0, 0, 0.1), m=self.FIL).parent = self.cab
        self.hilo = cil('hilo', 0.025, 0.25, (0, 0, -0.55), m=self.PLA)
        self.hilo.parent = self.cab
        self.bobina = vacio('bobina_piv', (1.8, 0.45, 3.0))
        tubo('bobina_fil', 0.65, 0.2, 0.45, (0, 0, 0), self.PLA, rot=(0, math.pi / 2, 0)).parent = self.bobina
        for x in (-0.25, 0.25):
            cil(f'tapa_bob{x}', 0.75, 0.04, (x, 0, 0), (0, math.pi / 2, 0), M['negro']).parent = self.bobina
        curva('tubo_fil', [(1.8, 0.2, 2.6), (1.0, 0.0, 3.0), (0.2, -0.1, 2.8)], 0.03, mat('ptfe', (0.95, 0.95, 0.95), 0, 0.3, alfa=0.6))
        for o, d in ((self.cama, (0, -1.4, -0.4)), (self.eje_x, (0, -1.0, 1.0)), (self.bobina, (1.2, 0, 0.6))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        imprimiendo = a in ('funciona', 'boquilla', 'capas', 'de_cerca', 'por_dentro', 'extrusor', 'bobina', 'gira')
        hechas = int(CAPAS * (0.25 + 0.6 * p)) if a == 'funciona' else int(CAPAS * 0.6)
        if a in ('general', 'lejos', 'despiece'):
            hechas = int(CAPAS * 0.7)
        for k, c in enumerate(self.capas):
            s = 1.0 if k < hechas else 0.001
            c.scale = (s, s, s)
            clave(c, 'scale', f)
        zc = 0.4 + 0.05 + HC * hechas + 0.42 + 0.03
        ang = t * 2.2
        x = 0.6 * math.cos(ang) if imprimiendo else 0.0
        y = 0.6 * math.sin(ang) if imprimiendo else 0.0
        self.eje_x.location = (0, 0, zc)
        self.cab.location = (x, -0.15, 0)
        self.cama.location = (0, -y, 0.4)
        for o in (self.eje_x, self.cab, self.cama):
            clave(o, 'location', f)
        self.hilo.scale = (1, 1, 1 if imprimiendo else 0.001)
        clave(self.hilo, 'scale', f)
        self.ext.rotation_euler = (0, t * 3 if imprimiendo else 0, 0)
        clave(self.ext, 'rotation_euler', f)
        self.bobina.rotation_euler = (t * 0.4 if imprimiendo else 0, 0, 0)
        clave(self.bobina, 'rotation_euler', f)
        brillo(self.BOQ, (1, 0.25, 0.03), 0.6 if imprimiendo else 0.0, f)
        brillo(self.FIL, (1, 0.35, 0.05), 0.5 if a in ('por_dentro', 'boquilla') else 0.0, f)

    def plano(self, a, p, q, t):
        zc = 0.4 + 0.05 + HC * int(CAPAS * 0.6) + 0.45
        if a == 'boquilla':
            return lerp(V(-0.9, -1.4, zc + 0.1), V(-0.7, -1.1, zc), q), V(self.cab.location.x, -0.15, zc - 0.45), 50
        if a == 'capas':
            return lerp(V(-1.3, -2.0, 1.0), V(-1.1, -1.7, 0.9), q), V(0, 0, 0.9), 50
        if a == 'extrusor':
            return lerp(V(-0.6, -1.6, zc + 0.6), V(-0.5, -1.3, zc + 0.5), q), V(0, -0.15, zc + 0.15), 50
        if a == 'bobina':
            return lerp(V(0.2, -2.6, 3.8), V(0.4, -2.2, 3.6), q), V(1.6, 0.4, 3.0), 45
        if a in ('general', 'lejos', 'funciona'):
            return None if a != 'funciona' else (lerp(V(-2.4, -5.8, 3.0), V(-2.0, -5.2, 2.6), q), V(0, 0, 1.4), 45)
        return None
