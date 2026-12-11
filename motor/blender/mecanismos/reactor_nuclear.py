"""Central nuclear de agua a presion: en el nucleo el uranio se parte y calienta el agua del circuito primario; ese agua
caliente hierve el agua de otro circuito en el generador de vapor, y el vapor mueve la turbina y el generador. Las barras
de control bajan para frenar la reaccion."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, cono, helice, Flujo

V0 = (-1.6, 0, 1.2)        # vasija
G = (0.6, 0, 1.8)          # generador de vapor
TU = (3.4, 0, 1.4)         # turbina


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La central: edificio de contencion, turbina y torre de refrigeracion.',
        'por_dentro': 'La cupula se abre y se ven la vasija y el generador de vapor.',
        'funciona': 'El nucleo calienta el agua, sale vapor y gira la turbina.',
        'nucleo': 'Primer plano del nucleo con las barras de uranio brillando.',
        'barras': 'Las barras de control bajan y el nucleo se apaga.',
        'vapor': 'El agua caliente del primario hierve el agua del secundario.',
        'turbina': 'El vapor gira la turbina y el generador.',
        'despiece': 'Cupula, vasija, barras y generador de vapor se separan.',
        'de_cerca': 'Primer plano de los dos circuitos que nunca se mezclan.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'contencion': 'el edificio de contencion',
        'vasija': 'la vasija del reactor',
        'combustible0': 'las barras de combustible (uranio)',
        'barra_control0': 'las barras de control',
        'gen_vapor': 'el generador de vapor',
        'turbina_n': 'la turbina',
        'torre_n': 'la torre de refrigeracion',
        'bomba_n': 'la bomba del primario',
    }
    CENTRO = (0.6, 0, 1.8)
    TAM = 4.4
    ALEJA = 1.1

    def construir(self, opc):
        M = self.M
        HOR = ruido('hormigon_n', (0.6, 0.6, 0.58), (0.72, 0.71, 0.68), 8, rug=0.9)
        cont = self.carcasa(tubo('contencion', 2.6, 2.45, 3.6, (-0.4, 0, 1.8), HOR, fondo=True))
        cup = esfera('cupula_n', 2.6, (0, 0, 0), HOR, 48)
        restar(cup, [caja('mitad', -3, 3, -3, 3, -3, 0), esfera('hueco_c', 2.45, (0, 0, 0), None, 48)])
        cup.location = (-0.4, 0, 3.6)
        self.carcasa(cup)
        vas = self.carcasa(tubo('vasija', 0.75, 0.66, 2.4, V0, M['acero'], fondo=True, tapa=True))
        self.AZ = mat('cherenkov', (0.3, 0.6, 1.0), 0, 0.3, (0.25, 0.55, 1.0), 0.9)
        for i in range(5):
            for j in range(2):
                x = V0[0] - 0.4 + i * 0.2
                cil(f'combustible{i * 2 + j}', 0.05, 1.0, (x, 0.15 + j * 0.2, V0[2] - 0.4), m=self.AZ)
        self.barras = vacio('barras_piv', (0, 0, 0))
        for i in range(4):
            cil(f'barra_control{i}', 0.035, 1.6, (V0[0] - 0.3 + i * 0.2, 0.25, V0[2] + 0.4), m=M['negro']).parent = self.barras
        gv = self.carcasa(tubo('gen_vapor', 0.55, 0.48, 2.8, G, M['acero'], fondo=True, tapa=True))
        for k in range(6):
            curva(f'tubo_u{k}', [(G[0] - 0.25 + k * 0.1, 0.1, G[2] - 1.0), (G[0] - 0.25 + k * 0.1, 0.1, G[2] + 0.4 - k * 0.04)], 0.025, M['cobre'], False)
        self.bomba = helice('bomba_n', 5, 0.03, 0.18, 0.1, 0.02, 0.8, M['amarillo'], 'X')
        self.bomba.location = (-0.4, 0, 0.35)
        ROJO = mat('primario', (0.9, 0.15, 0.05), 0, 0.4, (1, 0.2, 0.05), 0.6)
        BLA = mat('vapor_n', (0.9, 0.92, 0.95), 0, 0.4, (0.9, 0.92, 1), 0.45)
        prim = [(V0[0], 0, V0[2] + 0.9), (V0[0] + 0.9, 0, 2.6), (G[0], 0, G[2] + 0.6), (G[0], 0, G[2] - 1.0), (G[0] - 0.3, 0, 0.35), (-0.4, 0, 0.35), (V0[0] + 0.8, 0, 0.35), (V0[0], 0, V0[2] - 1.0)]
        curva('primario_tubo', prim, 0.1, M['acero_o'], False)
        self.f1 = Flujo('prim', prim, 18, ROJO, 0.07, True)
        sec = [(G[0], 0, G[2] + 1.3), (G[0], 0, 3.6), (TU[0] - 1.0, 0, 3.6), (TU[0] - 1.0, 0, TU[2]), (TU[0] + 1.0, 0, TU[2]), (TU[0] + 1.0, 0, 0.2), (G[0] + 0.6, 0, 0.2), (G[0] + 0.6, 0, G[2] - 0.8)]
        curva('secundario_tubo', sec, 0.08, M['aluminio'], False)
        self.f2 = Flujo('sec', sec, 18, BLA, 0.07)
        caja('sala_t', TU[0] - 1.4, TU[0] + 3.0, -1.0, 1.0, 0, 0.3, HOR)
        self.tur = vacio('turbina_piv', TU)
        tc = cono('turbina_n', 0.35, 0.7, 1.6, (0, 0, 0), (0, math.pi / 2, 0), M['acero'])
        tc.parent = self.tur
        helice('alabes_n', 12, 0.3, 0.75, 0.12, 0.02, 0.9, M['laton'], 'X').parent = self.tur
        cil('generador_n', 0.6, 1.2, (TU[0] + 2.0, 0, TU[2]), (0, math.pi / 2, 0), M['verde'])
        cono('torre_n', 1.4, 0.9, 3.4, (7.0, 2.0, 1.7), m=HOR)
        self.humo = Flujo('humo', [(7.0, 2.0, 3.5), (7.2, 2.0, 5.0), (7.6, 2.0, 6.4)], 6, BLA, 0.35)
        for o, d in ((cont, (0, 2.6, 0)), (cup, (0, 0, 2.8)), (vas, (0, -0.6, 0)), (self.barras, (0, 0, 1.6)), (gv, (0, -1.0, 0.8))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        if a == 'barras':
            baja = suave(p * 1.5)
        else:
            baja = 1.0 if a in ('general', 'lejos', 'despiece') else 0.0
        self.barras.location = (0, 0, -0.75 * baja)
        clave(self.barras, 'location', f)
        brillo(self.AZ, (0.25, 0.55, 1.0), 0.9 * (1 - baja), f)
        on = baja < 0.5
        self.tur.rotation_euler = (t * 8 if on else 0, 0, 0)
        clave(self.tur, 'rotation_euler', f)
        self.bomba.rotation_euler = (t * 12, 0, 0)
        clave(self.bomba, 'rotation_euler', f)
        self.f1.mover(t, f, 0.12, a != 'despiece')
        self.f2.mover(t, f, 0.15, on and a != 'despiece')
        self.humo.mover(t, f, 0.3, on)

    def plano(self, a, p, q, t):
        if a in ('nucleo', 'barras'):
            return lerp(V(-0.6, -3.8, 2.6), V(-0.8, -3.4, 2.4), q), V(V0[0], 0, V0[2]), 45
        if a in ('vapor', 'de_cerca'):
            return lerp(V(1.8, -4.0, 2.8), V(1.6, -3.6, 2.6), q), V(G[0], 0, G[2]), 45
        if a == 'turbina':
            return lerp(V(5.2, -4.0, 2.6), V(4.8, -3.6, 2.4), q), V(TU[0] + 0.8, 0, TU[2]), 45
        return None
