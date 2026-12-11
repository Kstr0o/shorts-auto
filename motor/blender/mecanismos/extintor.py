"""Extintor de polvo en corte: dentro hay polvo y gas a presion. Al quitar el pasador y apretar la palanca, el vastago
abre la valvula; la presion empuja el polvo por el tubo sifon desde el fondo y sale por la manguera."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, cono, Flujo

ZV = 3.25                  # altura de la valvula


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El extintor rojo, de pie, con su manguera.',
        'por_dentro': 'Se abre por la mitad: polvo, gas a presion y tubo sifon.',
        'funciona': 'Pasador fuera, palanca apretada y sale el chorro de polvo.',
        'pasador': 'Se quita el pasador que bloquea la palanca.',
        'aprieta': 'La palanca baja el vastago y abre la valvula.',
        'sale': 'El polvo sube por el tubo sifon y sale por la boquilla.',
        'manometro': 'Primer plano del manometro: la aguja en verde = cargado.',
        'despiece': 'Cuerpo, cabeza, tubo sifon y manguera se separan.',
        'de_cerca': 'Primer plano de la valvula abriendose.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'cuerpo_ex': 'el cuerpo (polvo y gas a presion)',
        'polvo_ex': 'el polvo',
        'sifon': 'el tubo sifon',
        'palanca_ex': 'la palanca',
        'pasador_ex': 'el pasador de seguridad',
        'manometro_ex': 'el manometro',
        'manguera': 'la manguera',
        'vastago_ex': 'el vastago de la valvula',
    }
    CENTRO = (0.3, 0, 1.7)
    TAM = 2.4

    def construir(self, opc):
        M = self.M
        ROJO = mat('rojo_ex', (0.8, 0.05, 0.03), 0.3, 0.3)
        cue = self.carcasa(tubo('cuerpo_ex', 0.65, 0.6, 2.9, (0, 0, 1.45), ROJO, fondo=True, tapa=True))
        self.pol = cil('polvo_ex', 0.58, 1.0, (0, 0, 0.5), m=mat('polvo_ex', (0.95, 0.92, 0.75), 0, 0.9))
        self.pol.location = (0, 0, 0.06)
        cil('sifon', 0.05, 2.9, (0, 0.15, 1.55), m=M['plastico'])
        cab = self.carcasa(tubo('cabeza_ex', 0.22, 0.17, 0.5, (0, 0, ZV), M['laton'], tapa=True))
        self.vas = cil('vastago_ex', 0.05, 0.6, (0, 0, 0), m=M['acero'])
        self.vas.location = (0, 0, ZV + 0.05)
        caja('asa_ex', -0.9, 0.1, -0.08, 0.08, ZV + 0.22, ZV + 0.3, M['negro'])
        self.pal = vacio('palanca_piv', (0.15, 0, ZV + 0.6))
        caja('palanca_ex', -1.0, 0, -0.09, 0.09, -0.04, 0.04, M['negro']).parent = self.pal
        self.pas = caja('pasador_ex', -0.03, 0.03, -0.35, 0.35, -0.03, 0.03, M['amarillo'])
        self.pas.location = (-0.15, 0, ZV + 0.45)
        anillo_ = cil('argolla', 0.12, 0.02, (0, 0, 0), (math.pi / 2, 0, 0), M['amarillo'])
        anillo_.parent = self.pas
        anillo_.location = (0, -0.45, 0)
        man = cil('manometro_ex', 0.18, 0.08, (0, 0, 0), (math.pi / 2, 0, 0), M['blanco'])
        man.location = (0.35, -0.25, ZV + 0.05)
        caja('verde_man', -0.12, 0.12, -0.005, 0.005, 0.02, 0.1, M['verde']).location = (0.35, -0.3, ZV + 0.05)
        aguja = caja('aguja_man', -0.01, 0.01, -0.005, 0.005, 0, 0.14, M['negro'])
        aguja.location = (0.35, -0.31, ZV + 0.05)
        aguja.rotation_euler = (0, 0.25, 0)
        curva('manguera', [(0.22, 0, ZV), (0.6, 0, ZV - 0.3), (0.95, 0, 2.6), (1.0, 0, 1.6), (1.2, 0, 1.2)], 0.06, M['negro'])
        self.boq = cono('boquilla_ex', 0.1, 0.06, 0.4, (1.25, 0, 1.0), (0, 0, 0), M['negro'])
        GAS = mat('gas_ex', (0.6, 0.8, 1.0), 0, 0.2, (0.5, 0.7, 1.0), 0.4)
        self.gas = Flujo('presion', [(-0.4, 0.2, 2.6), (0.35, 0.2, 2.8), (0.35, 0.2, 1.4), (-0.4, 0.2, 1.4)], 8, GAS, 0.05, True)
        POL = mat('chorro_ex', (0.95, 0.93, 0.8), 0, 0.9)
        self.chorro = Flujo('chorro', [(0, 0.15, 0.15), (0, 0.15, ZV), (0.22, 0, ZV), (0.6, 0, ZV - 0.3), (0.95, 0, 2.6), (1.0, 0, 1.6), (1.2, 0, 1.2), (1.3, 0, 0.8), (2.6, 0, 0.1)], 22, POL, 0.07)
        for o, d in ((cue, (0, 1.4, 0)), (cab, (0, 0, 0.8)), (self.pal, (0, 0, 1.2)), (self.vas, (0, -0.7, 0.9)), (self.pas, (0, -1.0, 0.6))):
            self.separa(o, d)

    def fases(self, a, p):
        """(pasador fuera 0..1, palanca 0..1, chorro)"""
        if a == 'pasador':
            return suave(p * 1.4), 0.0, False
        if a == 'aprieta':
            return 1.0, suave(p * 1.4), p > 0.6
        if a in ('sale', 'de_cerca'):
            return 1.0, 1.0, True
        if a == 'funciona':
            return suave(p * 4), suave((p - 0.3) * 4), p > 0.45
        return 0.0, 0.0, False

    def animar(self, a, p, t, f):
        fuera, pal, sale = self.fases(a, p)
        self.pas.location = (-0.15, -1.2 * fuera, ZV + 0.45 + 0.4 * fuera)
        clave(self.pas, 'location', f)
        self.pal.rotation_euler = (0, -0.28 * pal, 0)
        clave(self.pal, 'rotation_euler', f)
        self.vas.location = (0, 0, ZV + 0.05 - 0.12 * pal)
        clave(self.vas, 'location', f)
        nivel = 1.8 - (0.6 * suave(p) if sale and a in ('sale', 'funciona') else 0.0)
        self.pol.scale = (1, 1, nivel)
        clave(self.pol, 'scale', f)
        self.gas.mover(t, f, 0.3, a not in ('general', 'lejos', 'despiece'))
        self.chorro.mover(t, f, 0.6, sale)

    def plano(self, a, p, q, t):
        if a == 'manometro':
            return lerp(V(1.0, -2.6, ZV + 0.4), V(0.8, -2.2, ZV + 0.3), q), V(0.35, -0.25, ZV + 0.05), 40
        if a in ('pasador', 'aprieta', 'de_cerca'):
            return lerp(V(1.6, -2.8, ZV + 1.0), V(1.4, -2.4, ZV + 0.8), q), V(0, 0, ZV + 0.3), 45
        if a == 'sale':
            return lerp(V(3.0, -5.0, 2.4), V(2.6, -4.4, 2.2), q), V(1.0, 0, 1.6), 45
        return None
