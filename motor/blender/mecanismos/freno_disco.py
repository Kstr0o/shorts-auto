"""Freno de disco de coche en corte: disco que gira, pinza, pastillas, piston y liquido de frenos; el disco se pone al rojo."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, caja_hueca, Flujo, girar_alrededor

ZP = 1.15        # altura de la pinza (arriba del disco)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El freno entero de tres cuartos, con el disco girando.',
        'por_dentro': 'La pinza se abre por delante y se ven las pastillas y el piston.',
        'funciona': 'El disco gira, entra liquido, el piston empuja las pastillas y el disco se para; luego suelta.',
        'frena': 'Frenazo: las pastillas aprietan el disco y este se detiene.',
        'pastillas': 'Primer plano de las dos pastillas apretando el disco.',
        'piston': 'El piston empujado por el liquido de frenos (azul).',
        'calor': 'Frenazo largo: el disco se pone rojo de calor.',
        'despiece': 'La pinza, las pastillas, el piston y el disco se separan.',
        'de_cerca': 'Primer plano de la pinza sobre el disco.',
        'gira': 'La camara da media vuelta alrededor del freno.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'disco': 'el disco de freno (gira con la rueda)',
        'pinza': 'la pinza (abraza el disco)',
        'pastilla_ext': 'la pastilla de delante (material que roza)',
        'pastilla_int': 'la pastilla de detras',
        'piston_freno': 'el piston que empuja la pastilla',
        'latiguillo': 'el tubo del liquido de frenos',
        'buje': 'el buje (donde se atornilla la rueda)',
    }
    CENTRO = (0, 0, 0.3)
    ALEJA = 1.3
    TAM = 1.7

    def construir(self, opc):
        M = self.M
        self.DISCO = mat('disco_m', (0.55, 0.56, 0.58), 1, 0.35, (1, 0.2, 0.02), 0)
        self.rueda = vacio('rueda', (0, 0, 0))
        d = tubo('disco', 1.4, 0.55, 0.14, (0, 0, 0), self.DISCO, v=96, rot=(math.pi / 2, 0, 0))
        d.parent = self.rueda
        for k in range(18):                       # rayas para que se note el giro
            a = 2 * math.pi * k / 18
            r = caja(f'ranura{k}', -0.02, 0.02, -0.075, 0.075, 0.7, 1.3, M['acero_o'])
            girar_alrededor(r, 'Y', a).parent = self.rueda
        bu = cil('buje', 0.55, 0.5, (0, 0.25, 0), (math.pi / 2, 0, 0), M['acero_o'])
        bu.parent = self.rueda
        for k in range(5):
            a = 2 * math.pi * k / 5
            cil(f'esparrago{k}', 0.06, 0.35, (0.32 * math.cos(a), -0.15, 0.32 * math.sin(a)), (math.pi / 2, 0, 0), M['acero']).parent = self.rueda
        pz = caja_hueca('pinza', -0.55, 0.55, -0.5, 0.5, ZP - 0.45, ZP + 0.45, 0.09, M['rojo'])
        self.carcasa(pz)
        restar(pz, [caja('ranura_disco', -0.7, 0.7, -0.12, 0.12, ZP - 0.6, ZP - 0.1)])
        self.pext = caja('pastilla_ext', -0.4, 0.4, -0.05, 0.05, -0.225, 0.225, M['negro'])
        self.pint = caja('pastilla_int', -0.4, 0.4, -0.05, 0.05, -0.225, 0.225, M['negro'])
        for p, s in ((self.pext, -1), (self.pint, 1)):
            caja(p.name + '_placa', -0.42, 0.42, min(s * 0.05, s * 0.09), max(s * 0.05, s * 0.09), -0.245, 0.245, M['acero']).parent = p
        self.piston = cil('piston_freno', 0.24, 0.22, (0, 0, ZP - 0.15), (math.pi / 2, 0, 0), M['acero'])
        lat = curva('latiguillo', [(0.5, -0.35, ZP + 0.3), (1.1, -0.4, ZP + 0.6), (1.6, -0.2, ZP + 1.4)], 0.05, M['goma'])
        self.LIQ = mat('liquido', (0.2, 0.5, 1), 0, 0.3, (0.25, 0.55, 1), 0.7)
        self.liquido = Flujo('liq', [(1.6, -0.2, ZP + 1.4), (1.1, -0.4, ZP + 0.6), (0.5, -0.38, ZP + 0.3), (0.05, -0.38, ZP - 0.1)], 6, self.LIQ, 0.045)
        for o, dd in ((pz, (0, 0, 1.3)), (self.pext, (0, -1.0, 0.7)), (self.pint, (0, 1.0, 0.7)), (self.piston, (0, -1.6, 0.7)),
                      (self.rueda, (0, 0, -0.6)), (lat, (0.4, 0, 1.0))):
            self.separa(o, dd)
        self.ang, self.vel = 0.0, 6.0

    def animar(self, a, p, t, f):
        apriete = 0.0
        if a in ('frena', 'pastillas', 'calor', 'piston'):
            apriete = suave(p * 3)
        elif a == 'funciona':
            apriete = 1.0 if 0.3 < p < 0.75 else 0.0
        objetivo = 6.0 * (1 - apriete) if a != 'calor' else 6.0 * (1 - 0.7 * apriete)
        self.vel += (objetivo - self.vel) * 0.12
        self.ang += self.vel / FPS
        self.rueda.rotation_euler = (0, self.ang, 0)
        clave(self.rueda, 'rotation_euler', f)
        g = 0.06 * (1 - apriete)                       # hueco entre pastilla y disco
        self.pext.location = (0, -0.12 - g, ZP - 0.175)
        self.pint.location = (0, 0.12 + g, ZP - 0.175)
        self.piston.location = (0, -0.29 - g, ZP - 0.15)
        for o in (self.pext, self.pint, self.piston):
            clave(o, 'location', f)
        self.liquido.mover(t, f, 0.6, apriete > 0.2)
        rojo = suave(p * 1.3) if a == 'calor' else 0.0
        brillo(self.DISCO, (1, 0.18, 0.02), 0.9 * rojo, f)

    def plano(self, a, p, q, t):
        if a == 'pastillas':
            return lerp(V(-1.0, -1.9, ZP + 0.9), V(-0.7, -1.6, ZP + 0.7), q), V(0, 0, ZP - 0.2), 45
        if a == 'piston':
            return lerp(V(0.9, -1.8, ZP + 0.6), V(0.7, -1.5, ZP + 0.4), q), V(0, -0.3, ZP - 0.1), 45
        if a == 'despiece':
            return lerp(V(-3.5, -7.5, 2.6), V(-4.0, -8.5, 3.0), q), V(0, -0.3, 0.5), 40
        return None
