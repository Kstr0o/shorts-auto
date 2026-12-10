"""Cabeza del rotor de un helicoptero: el plato oscilante sube, baja o se inclina con tres servos; unas bielas llevan ese
movimiento a las palas y cambian su angulo. Todas a la vez = subir o bajar; cada una en su momento de la vuelta =
inclinarse y avanzar. El rotor de cola evita que el helicoptero gire sobre si mismo."""
import math, bpy
from comun import *
from mecanismos._maqueta import Maqueta, anillo, rueda_dentada, tubo, helice

ZM = 2.4                   # altura de la cabeza del rotor
PALAS = 3


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El helicoptero entero con el rotor parado.',
        'por_dentro': 'El fuselaje se abre: motor, caja de engranajes y mastil.',
        'funciona': 'Arranca el rotor, sube el plato y el helicoptero despega.',
        'colectivo': 'El plato sube y todas las palas cogen mas angulo a la vez.',
        'ciclico': 'El plato se inclina y cada pala cambia de angulo en cada vuelta.',
        'plato': 'Primer plano del plato oscilante y las bielas.',
        'cola': 'El rotor de cola empuja de lado para que no gire.',
        'despiece': 'Palas, plato, mastil, caja de engranajes y fuselaje se separan.',
        'de_cerca': 'Primer plano de una pala cambiando de angulo.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'pala0': 'la pala',
        'plato_fijo': 'el plato oscilante (parte fija)',
        'plato_movil': 'el plato oscilante (parte que gira)',
        'servo0': 'el servo (mueve el plato)',
        'mastil': 'el mastil',
        'caja_engranajes': 'la caja de engranajes',
        'rotor_cola': 'el rotor de cola',
        'fuselaje_h': 'el fuselaje',
    }
    CENTRO = (0.4, 0, 1.8)
    TAM = 3.2

    def construir(self, opc):
        M = self.M
        AM = mat('amarillo_h', (0.95, 0.7, 0.1), 0.2, 0.35)
        self.heli = vacio('heli_piv', (0, 0, 0))
        fus = esfera('fuselaje_h', 1.0, (0, 0, 0), AM, 48)
        restar(fus, [esfera('hueco_h', 0.94, (0, 0, 0), None, 48)])
        fus.scale = (1.5, 0.85, 0.9)
        fus.location = (0, 0, 1.0)
        self.carcasa(fus)
        cola = caja('cola_h', 1.2, 4.2, -0.12, 0.12, 1.1, 1.35, AM)
        caja('patin_h', -1.2, 1.2, -0.7, -0.6, 0.0, 0.06, M['negro'])
        caja('patin_h2', -1.2, 1.2, 0.6, 0.7, 0.0, 0.06, M['negro'])
        cil('motor_h', 0.3, 0.8, (0, 0, 0), (0, math.pi / 2, 0), M['acero_o']).location = (0.4, 0.1, 1.2)
        cj = rueda_dentada('caja_engranajes', 0.35, 20, 0.1, M['laton'], 'Z')
        cj.location = (0, 0.1, 1.55)
        self.cj = cj
        self.mas = vacio('mastil_piv', (0, 0, 0))
        cil('mastil', 0.07, ZM - 1.2, (0, 0, (ZM + 1.2) / 2), m=M['acero']).parent = self.mas
        self.palas = []
        for k in range(PALAS):
            az = vacio(f'pala_az{k}', (0, 0, ZM))
            az.rotation_euler = (0, 0, 2 * math.pi * k / PALAS)
            az.parent = self.mas
            pv = vacio(f'pala_paso{k}', (0, 0, 0))
            pv.parent = az
            caja(f'pala{k}', 0.25, 3.0, -0.14, 0.14, -0.025, 0.025, M['negro']).parent = pv
            caja(f'cuerno{k}', 0.15, 0.3, -0.3, -0.14, -0.02, 0.02, M['acero']).parent = pv
            self.palas.append((az, pv, k))
        cil('cubo_h', 0.18, 0.15, (0, 0, ZM), m=M['acero_o']).parent = self.mas
        self.pf = anillo('plato_fijo', 0.32, 0.04, (0, 0, ZM - 0.6), M['acero_o'])
        self.pm = anillo('plato_movil', 0.32, 0.035, (0, 0, ZM - 0.52), M['acero'])
        self.bielas = [caja(f'biela_h{k}', -0.015, 0.015, -0.015, 0.015, 0, 1, M['acero']) for k in range(PALAS)]
        self.servos = []
        for k in range(3):
            a = 2 * math.pi * k / 3 + math.pi / 6
            caja(f'servo{k}', -0.06, 0.06, -0.06, 0.06, -0.08, 0.08, M['negro']).location = (0.55 * math.cos(a), 0.55 * math.sin(a), 1.75)
            self.servos.append((caja(f'varilla_s{k}', -0.012, 0.012, -0.012, 0.012, 0, 1, M['acero']), a))
        self.tr = helice('rotor_cola', 2, 0.03, 0.45, 0.09, 0.015, 0.3, M['negro'], 'Y')
        self.tr.location = (4.1, -0.2, 1.25)
        for o in [fus, cola, self.tr, self.mas, self.pf, self.pm, cj] + [bpy.data.objects[n] for n in ('patin_h', 'patin_h2', 'motor_h')] + self.bielas + [s for s, _ in self.servos] + [bpy.data.objects[f'servo{k}'] for k in range(3)]:
            o.parent = self.heli
        for o, d in ((self.mas, (0, 0, 1.4)), (self.pf, (0, 0, 0.6)), (self.pm, (0, 0, 0.9)), (cj, (0, -1.2, 0)), (fus, (0, 1.6, -0.4))):
            self.separa(o, d)

    def mandos(self, a, p):
        """(vueltas del rotor por segundo, colectivo 0..1, ciclico 0..1, altura)"""
        if a == 'funciona':
            return 1.2 * suave(p * 3), suave((p - 0.4) * 3), 0.0, 1.5 * suave((p - 0.5) * 2) ** 2
        if a == 'colectivo':
            return 1.2, suave(p), 0.0, 0.0
        if a in ('ciclico', 'de_cerca'):
            return 0.5, 0.4, suave(p * 2), 0.0
        if a in ('plato', 'cola', 'por_dentro'):
            return 0.6, 0.5, 0.5, 0.0
        return 0.0, 0.0, 0.0, 0.0

    def animar(self, a, p, t, f):
        w, col, cic, z = self.mandos(a, p)
        self.heli.location = (0, 0, z)
        clave(self.heli, 'location', f)
        psi = 2 * math.pi * w * t
        self.mas.rotation_euler = (0, 0, psi)
        clave(self.mas, 'rotation_euler', f)
        self.cj.rotation_euler = (0, 0, psi)
        clave(self.cj, 'rotation_euler', f)
        tilt = 0.18 * cic
        zp = ZM - 0.6 + 0.2 * col
        for o, dz in ((self.pf, 0.0), (self.pm, 0.08)):
            o.location = (0, 0, zp + dz)
            o.rotation_euler = (0, tilt, 0)
            clave(o, 'location', f)
            clave(o, 'rotation_euler', f)
        for (az, pv, k), b in zip(self.palas, self.bielas):
            ang = psi + 2 * math.pi * k / PALAS
            paso = 0.05 + 0.25 * col + 0.2 * cic * math.cos(ang)
            pv.rotation_euler = (paso, 0, 0)
            clave(pv, 'rotation_euler', f)
            x, y = 0.3 * math.cos(ang - 0.4), 0.3 * math.sin(ang - 0.4)
            zb = zp + 0.08 - tilt * x
            b.location = (x, y, zb)
            b.scale = (1, 1, ZM - 0.05 - zb)
            clave(b, 'location', f)
            clave(b, 'scale', f)
        for s, a_ in self.servos:
            x, y = 0.32 * math.cos(a_), 0.32 * math.sin(a_)
            s.location = (x, y, 1.75)
            s.scale = (1, 1, max(0.05, zp - tilt * x - 1.75))
            clave(s, 'location', f)
            clave(s, 'scale', f)
        self.tr.rotation_euler = (0, 2 * math.pi * w * t * 4, 0)
        clave(self.tr, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a == 'plato':
            return lerp(V(1.6, -2.6, 2.8), V(1.4, -2.2, 2.6), q), V(0, 0, ZM - 0.4), 45
        if a == 'cola':
            return lerp(V(5.2, -3.0, 2.0), V(4.8, -2.6, 1.8), q), V(3.8, 0, 1.25), 45
        if a == 'de_cerca':
            return lerp(V(2.4, -3.2, 3.2), V(2.1, -2.8, 3.0), q), V(1.0, 0, ZM), 45
        return None
