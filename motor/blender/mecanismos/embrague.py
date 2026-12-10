"""Embrague de coche en corte: volante del motor, disco de friccion, plato de presion, muelle de diafragma y cojinete."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, cono

GX = math.pi / 2


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La campana del embrague cerrada, con el motor girando.',
        'por_dentro': 'La campana se abre por delante y se ven los discos apretados.',
        'funciona': 'Se pisa y se suelta el pedal: los discos se separan y la caja de cambios se para; luego se juntan otra vez.',
        'pisar': 'Se pisa el pedal: el cojinete empuja el diafragma, el plato se aparta y el disco queda suelto.',
        'soltar': 'Se suelta el pedal poco a poco: el disco roza, coge velocidad y acaba girando con el motor.',
        'friccion': 'Primer plano del disco de friccion entre el volante y el plato.',
        'despiece': 'Volante, disco, plato, diafragma y cojinete se separan a lo largo del eje.',
        'de_cerca': 'Primer plano del diafragma y el cojinete.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'volante_motor': 'el volante del motor (siempre gira con el motor)',
        'disco_emb': 'el disco de embrague (con material de friccion; va a la caja de cambios)',
        'plato': 'el plato de presion (aprieta el disco contra el volante)',
        'diafragma': 'el muelle de diafragma',
        'cojinete': 'el cojinete de empuje (lo mueve el pedal)',
        'eje_caja': 'el eje que entra en la caja de cambios',
        'campana': 'la campana del embrague',
    }
    CENTRO = (0, 0, 0)
    TAM = 1.8

    def construir(self, opc):
        M = self.M
        self.carcasa(cono('campana', 1.55, 1.2, 2.2, (0.2, 0, 0), (0, GX, 0), M['aluminio']))
        restar(self._carcasas[0], [cono('h', 1.47, 1.12, 2.3, (0.2, 0, 0), (0, GX, 0))])
        self.motor = vacio('lado_motor', (0, 0, 0))
        vo = cil('volante_motor', 1.25, 0.22, (-0.8, 0, 0), (0, GX, 0), M['acero_o'], 96)
        vo.parent = self.motor
        cil('cig_emb', 0.18, 1.2, (-1.4, 0, 0), (0, GX, 0), M['acero']).parent = self.motor
        caja('marca_motor', -0.92, -0.68, -0.08, 0.08, 0.9, 1.2, M['amarillo']).parent = self.motor
        self.plato_g = vacio('plato_g', (0, 0, 0))           # plato, diafragma y tapa giran con el motor y se desplazan
        pl = tubo('plato', 1.1, 0.45, 0.18, (0, 0, 0), M['acero'], rot=(0, GX, 0))
        pl.parent = self.plato_g
        dia = cono('diafragma', 1.0, 0.35, 0.3, (0.32, 0, 0), (0, GX, 0), M['azul'])
        restar(dia, [cil('h', 0.3, 1, (0.32, 0, 0), (0, GX, 0))])
        dia.parent = self.plato_g
        self.caja = vacio('lado_caja', (0, 0, 0))
        de = cil('disco_emb', 1.05, 0.1, (-0.52, 0, 0), (0, GX, 0), M['acero'], 96)
        de.parent = self.caja
        for s in (-1, 1):
            cil(f'forro{s}', 1.05, 0.04, (-0.52 + s * 0.07, 0, 0), (0, GX, 0), mat('forro', (0.35, 0.22, 0.12), 0, 0.9), 96).parent = self.caja
        cil('eje_caja', 0.14, 2.6, (0.9, 0, 0), (0, GX, 0), M['acero']).parent = self.caja
        caja('marca_caja', 0.9, 1.1, -0.06, 0.06, 0.12, 0.3, M['amarillo']).parent = self.caja
        self.coj = tubo('cojinete', 0.36, 0.17, 0.22, (0.75, 0, 0), M['acero_o'], rot=(0, GX, 0))
        for o, dd in ((self.motor, (-1.1, 0, 0)), (self.caja, (-0.2, 0, -1.8)), (self.plato_g, (0.9, 0, 0)), (self.coj, (1.8, 0, 0))):
            self.separa(o, dd)
        self.am = self.ac = 0.0
        self.wc = 5.0

    def animar(self, a, p, t, f):
        if a == 'pisar':
            pie = suave(p * 2)
        elif a == 'soltar':
            pie = 1 - suave(p * 1.2)
        elif a == 'funciona':
            pie = suave(min(1, max(0, (p - 0.15) * 5))) * (1 - suave(min(1, max(0, (p - 0.6) * 4))))
        else:
            pie = 0.0
        self.am += 5.0 / FPS
        agarre = 1 - pie                                     # 1 = disco apretado, gira con el motor
        self.wc += (5.0 * agarre - self.wc) * (0.03 + 0.15 * agarre)     # suelto: se va parando; apretado: va con el motor
        self.ac += self.wc / FPS
        self.motor.rotation_euler = (self.am, 0, 0)
        self.plato_g.rotation_euler = (self.am, 0, 0)
        self.plato_g.location = (-0.33 + 0.16 * pie, 0, 0)
        self.caja.rotation_euler = (self.ac, 0, 0)
        self.coj.location = (0.75 - 0.25 * pie, 0, 0)
        for o in (self.motor, self.plato_g, self.caja):
            clave(o, 'rotation_euler', f)
        clave(self.plato_g, 'location', f)
        clave(self.coj, 'location', f)

    def plano(self, a, p, q, t):
        if a == 'friccion':
            return lerp(V(-2.1, -3.1, 1.7), V(-1.9, -2.8, 1.5), q), V(-0.5, 0, 0.4), 45
        if a == 'de_cerca':
            return lerp(V(2.1, -3.1, 1.3), V(1.9, -2.8, 1.1), q), V(0.3, 0, 0), 45
        if a == 'despiece':
            return lerp(V(-2.5, -6.5, 2.2), V(-2.9, -7.5, 2.6), q), V(0.2, 0, -0.4), 40
        return None
