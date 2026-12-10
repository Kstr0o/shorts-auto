"""Transformador en corte: nucleo de chapas de hierro, bobina de pocas vueltas y bobina de muchas, campo magnetico que late."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, muelle, Flujo


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El transformador en su caja, con los cables de entrada y salida.',
        'por_dentro': 'La caja se abre por delante: el nucleo de hierro con dos bobinas.',
        'funciona': 'La corriente que va y viene entra por la izquierda, el nucleo se llena de campo y sale corriente por la derecha.',
        'campo': 'El campo magnetico (lineas azules) recorre el nucleo y cambia de sentido.',
        'primario': 'Primer plano de la bobina de entrada: pocas vueltas.',
        'secundario': 'Primer plano de la bobina de salida: muchas vueltas, mas voltaje.',
        'bombilla': 'A la salida se enciende una bombilla.',
        'chapas': 'Primer plano del nucleo: muchas chapas finas pegadas.',
        'despiece': 'Caja, bobinas y nucleo se separan.',
        'de_cerca': 'Primer plano del centro del nucleo.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'nucleo': 'el nucleo de chapas de hierro',
        'primario': 'la bobina primaria (entrada, pocas vueltas)',
        'secundario': 'la bobina secundaria (salida, muchas vueltas)',
        'campo_mag': 'el campo magnetico dentro del nucleo',
        'caja_trafo': 'la caja',
        'bombilla_t': 'la bombilla de la salida',
    }
    CENTRO = (0, 0, 0)
    ALEJA = 1.5
    TAM = 1.9

    def construir(self, opc):
        M = self.M
        self.carcasa(caja_hueca('caja_trafo', -2.0, 2.0, -0.9, 0.9, -1.7, 1.7, 0.07, M['acero_o']))
        HIERRO = mat('hierro', (0.38, 0.4, 0.44), 0.9, 0.5)
        nu = caja('nucleo', -1.5, 1.5, -0.35, 0.35, -1.3, 1.3, HIERRO)
        restar(nu, [caja('h', -0.95, 0.95, -1, 1, -0.75, 0.75)])
        for k in range(1, 9):                           # rayitas de las chapas
            caja(f'chapa{k}', -1.52, 1.52, -0.35 + k * 0.078 - 0.004, -0.35 + k * 0.078 + 0.004, -1.32, 1.32, M['negro'])
        self.prim = muelle('primario', 0.5, 1.2, 5, 0.07, M['cobre'])
        self.prim.location = (-1.22, 0, -0.6)
        self.sec = muelle('secundario', 0.5, 1.2, 14, 0.035, M['cobre'])
        self.sec.location = (1.22, 0, -0.6)
        self.CAMPO = mat('campo_m', (0.1, 0.4, 1), 0, 0.3, (0.15, 0.5, 1), 0.0)
        self.campo = []
        for k in range(3):
            d = 0.06 + k * 0.12
            pts = [(-1.22, -0.38 - 0.02, 0), (-1.22, -0.38, 1.02 - d), (1.22, -0.38, 1.02 - d), (1.22, -0.38, -1.02 + d),
                   (-1.22, -0.38, -1.02 + d), (-1.22, -0.38, 0)]
            c = curva('campo_mag' if k == 0 else f'campo{k}', pts, 0.025, self.CAMPO, liso_=False)
            self.campo.append(c)
        self.CORR = mat('corr_t', (1, 0.8, 0.1), 0, 0.3, (1, 0.75, 0.1), 0.9)
        curva('cable_in', [(-1.22, 0.5, 0.62), (-2.0, 0.6, 1.0), (-3.0, 0.6, 1.0)], 0.05, M['rojo'])
        curva('cable_out', [(1.22, 0.5, 0.62), (2.0, 0.6, 1.0), (2.7, 0.6, 1.4)], 0.05, M['rojo'])
        self.ein = Flujo('e_in', [(-3.0, 0.6, 1.0), (-2.0, 0.6, 1.0), (-1.22, 0.5, 0.62)], 5, self.CORR, 0.05)
        self.eout = Flujo('e_out', [(1.22, 0.5, 0.62), (2.0, 0.6, 1.0), (2.7, 0.6, 1.4)], 5, self.CORR, 0.05)
        self.LUZ = mat('bombilla_l', (1, 0.95, 0.8), 0, 0.2, (1, 0.8, 0.4), 0, alfa=0.6)
        esfera('bombilla_t', 0.3, (2.85, 0.6, 1.75), self.LUZ, 32)
        cil('casquillo_t', 0.15, 0.25, (2.75, 0.6, 1.5), m=M['aluminio'])
        for o, d in ((self._carcasas[0], (0, 2.0, 0)), (self.prim, (-1.2, -1.0, 0)), (self.sec, (1.2, -1.0, 0))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        on = a not in ('general', 'lejos', 'despiece', 'chapas')
        ca = math.sin(t * 8)                              # corriente alterna: va y viene
        fz = abs(ca) * 0.9 if on and a != 'primario' else (0.25 * abs(ca) if on else 0)
        brillo(self.CAMPO, (0.15, 0.5, 1) if ca > 0 else (0.5, 0.2, 1), fz, f)
        for fl in (self.ein, self.eout):
            fl.mover(math.sin(t * 2) * 0.6, f, 1.0, on)
        brillo(self.LUZ, (1, 0.8, 0.4), 0.9 if on and a in ('bombilla', 'funciona', 'secundario') else 0.0, f)

    def plano(self, a, p, q, t):
        if a == 'primario':
            return lerp(V(-2.2, -2.4, 0.7), V(-1.9, -2.0, 0.5), q), V(-1.22, 0, 0), 45
        if a == 'secundario':
            return lerp(V(2.2, -2.4, 0.7), V(1.9, -2.0, 0.5), q), V(1.22, 0, 0), 45
        if a == 'bombilla':
            return lerp(V(4.2, -3.6, 2.4), V(3.8, -3.2, 2.2), q), V(2.4, 0.4, 1.2), 45
        if a == 'chapas':
            return lerp(V(0.4, -1.6, 1.8), V(0.3, -1.3, 1.5), q), V(0, -0.3, 1.0), 50
        return None
