"""Camara reflex en corte: la luz entra por el objetivo, el espejo la sube al pentaprisma y sale por el visor. Al disparar,
el diafragma se cierra, el espejo sube, la cortinilla se abre y la luz llega al sensor durante una fraccion de segundo."""
import math, bpy
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, tubo, Flujo

ZE = 0.7                   # altura del eje optico
H = (0.35, 0, 1.15)        # bisagra del espejo
XS = 0.62                  # sensor


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La camara de fotos reflex con su objetivo.',
        'por_dentro': 'El cuerpo se abre: espejo, pentaprisma, cortinilla y sensor.',
        'funciona': 'Mirando por el visor... y clic: la foto llega al sensor.',
        'visor': 'La luz rebota en el espejo, sube al prisma y sale por el visor.',
        'espejo': 'Al disparar, el espejo sube y deja pasar la luz.',
        'obturador': 'Primer plano de la cortinilla abriendose y cerrandose.',
        'diafragma': 'Las laminas del diafragma cierran el agujero de la luz.',
        'sensor': 'La luz llega al sensor y se forma la foto.',
        'despiece': 'Objetivo, cuerpo, espejo, prisma y sensor se separan.',
        'de_cerca': 'Primer plano del espejo a 45 grados.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'objetivo': 'el objetivo con sus lentes',
        'espejo_f': 'el espejo',
        'pentaprisma': 'el pentaprisma',
        'cortinilla': 'la cortinilla (obturador)',
        'sensor_f': 'el sensor',
        'diafragma0': 'el diafragma',
        'visor_f': 'el visor',
    }
    CENTRO = (-0.4, 0, 0.9)
    TAM = 2.6

    def construir(self, opc):
        M = self.M
        NEG = mat('negro_f', (0.03, 0.03, 0.035), 0.1, 0.5)
        cue = self.carcasa(caja_hueca('cuerpo_f', -0.75, 0.85, -0.6, 0.6, 0, 1.4, 0.06, NEG))
        restar(cue, [cil('montura', 0.5, 0.4, (-0.75, 0, ZE), (0, math.pi / 2, 0))])
        pri = self.carcasa(extruir('pentaprisma', [(-0.4, 1.4), (0.6, 1.4), (0.35, 2.0), (-0.15, 2.0)], 0.8, mat('prisma', (0.75, 0.85, 0.95), 0, 0.05, vidrio=0.6, alfa=0.45)))
        caja('tapa_prisma', -0.45, 0.65, -0.45, 0.45, 2.0, 2.08, NEG)
        visor = caja('visor_f', 0.85, 1.05, -0.2, 0.2, 1.55, 1.85, NEG)
        obj = self.carcasa(tubo('objetivo', 0.55, 0.5, 1.6, (0, 0, 0), NEG, rot=(0, math.pi / 2, 0)))
        obj.location = (-1.6, 0, ZE)
        lentes = []
        for k, (x, r) in enumerate(((-2.3, 0.48), (-1.9, 0.45), (-1.1, 0.42))):
            l = esfera(f'lente{k}', 1.0, (0, 0, 0), M['vidrio'], 32)
            l.scale = (0.08, r, r)
            l.location = (x, 0, ZE)
            lentes.append(l)
        self.laminas = []
        for k in range(6):
            pv = vacio(f'lamina_piv{k}', (-1.5, 0, ZE))
            pv.rotation_euler = (2 * math.pi * k / 6, 0, 0)
            lm = caja(f'diafragma{k}', -0.01, 0.01, -0.12, 0.12, 0.2, 0.5, mat('lamina', (0.12, 0.12, 0.13), 0.6, 0.4))
            lm.parent = pv
            self.laminas.append(lm)
        self.esp = vacio('espejo_piv', H)
        caja('espejo_f', -0.82, 0, -0.42, 0.42, -0.015, 0.015, mat('espejo_m', (0.95, 0.95, 0.97), 1, 0.02)).parent = self.esp
        self.esp.rotation_euler = (0, -math.pi / 4, 0)
        caja('sensor_f', XS, XS + 0.04, -0.4, 0.4, ZE - 0.3, ZE + 0.3, mat('sensor_m', (0.15, 0.1, 0.35), 0.6, 0.2))
        self.c1 = caja('cortinilla', XS - 0.06, XS - 0.04, -0.42, 0.42, 0, 0.36, M['negro'])
        self.c2 = caja('cortinilla2', XS - 0.09, XS - 0.07, -0.42, 0.42, 0, 0.36, M['negro'])
        self.SEN = bpy.data.objects['sensor_f'].active_material
        caja('boton_f', 0.2, 0.5, -0.4, -0.1, 1.4, 1.5, M['rojo'])
        # lo que se fotografia: un arbol pequeno
        cil('tronco_f', 0.06, 0.6, (-5.0, 0, 0.3), m=mat('tronco', (0.35, 0.2, 0.1), 0, 0.8))
        esfera('copa_f', 0.4, (-5.0, 0, 0.85), M['verde'], 24)
        LUZ = mat('rayo', (1, 0.95, 0.6), 0, 0.3, (1, 0.9, 0.5), 0.8)
        hx = H[0] - (H[2] - ZE)                       # donde la luz toca el espejo
        self.r_visor = Flujo('rayo_v', [(-5.0, 0, 0.8), (-2.5, 0, ZE), (hx, 0, ZE), (hx, 0, 1.6), (0.3, 0, 1.75), (1.6, 0, 1.75)], 16, LUZ, 0.045)
        self.r_foto = Flujo('rayo_f', [(-5.0, 0, 0.8), (-2.5, 0, ZE), (XS, 0, ZE)], 12, LUZ, 0.045)
        for o, d in ((obj, (-1.2, 0, 0)), (self.esp, (0, -1.0, 0)), (pri, (0, 0, 1.0)), (cue, (0, 1.4, 0))):
            self.separa(o, d)
        for l in lentes:
            self.separa(l, (-1.2, 0, 0))

    def fases(self, a, p):
        """(espejo arriba 0..1, cortinilla 1 abierta 0..1, cortinilla 2 cerrando 0..1, diafragma 0..1, mira por visor)"""
        if a == 'funciona':
            if p < 0.45:
                return 0.0, 0.0, 0.0, 0.0, True
            u = (p - 0.45) / 0.55
            esp = suave(u * 5) if u < 0.7 else 1 - suave((u - 0.7) * 4)
            return esp, suave((u - 0.2) * 6), suave((u - 0.45) * 6), suave(u * 6) * 0.6 if u < 0.7 else 0.0, False
        if a == 'espejo':
            return suave(p * 1.6), 0.0, 0.0, 0.0, p < 0.4
        if a == 'obturador':
            return 1.0, suave((p - 0.15) * 3), suave((p - 0.55) * 3), 0.0, False
        if a == 'diafragma':
            return 0.0, 0.0, 0.0, suave(p * 1.5), False
        if a == 'sensor':
            return 1.0, 1.0, 0.0, 0.3, False
        if a in ('visor', 'de_cerca', 'por_dentro'):
            return 0.0, 0.0, 0.0, 0.0, True
        return 0.0, 0.0, 0.0, 0.0, False

    def animar(self, a, p, t, f):
        esp, c1, c2, dia, mira = self.fases(a, p)
        self.esp.rotation_euler = (0, -math.pi / 4 * (1 - esp), 0)
        clave(self.esp, 'rotation_euler', f)
        self.c1.location = (0, 0, lerp(ZE - 0.18, ZE + 0.35, c1))
        self.c2.location = (0, 0, lerp(ZE + 0.35, ZE - 0.18, c2) if c1 > 0.5 else ZE + 0.35)
        clave(self.c1, 'location', f)
        clave(self.c2, 'location', f)
        for lm in self.laminas:
            lm.location = (0, 0, -0.25 * dia)
            clave(lm, 'location', f)
        expuesto = c1 > 0.5 and c2 < 0.5
        brillo(self.SEN, (1, 0.9, 0.6), 0.5 if expuesto else 0.0, f)
        self.r_visor.mover(t, f, 0.5, mira)
        self.r_foto.mover(t, f, 0.5, expuesto or (esp > 0.9 and a in ('espejo', 'sensor')))

    def plano(self, a, p, q, t):
        if a in ('obturador', 'sensor'):
            return lerp(V(2.0, -2.4, 1.2), V(1.8, -2.0, 1.0), q), V(XS, 0, ZE), 45
        if a == 'diafragma':
            return lerp(V(-3.8, -2.0, 1.4), V(-3.4, -1.8, 1.2), q), V(-1.5, 0, ZE), 45
        if a in ('espejo', 'de_cerca'):
            return lerp(V(0.6, -3.0, 1.4), V(0.5, -2.6, 1.2), q), V(0, 0, 0.9), 45
        if a == 'visor':
            return lerp(V(-1.0, -5.4, 2.0), V(-0.8, -5.0, 1.8), q), V(-0.6, 0, 1.2), 45
        return None
