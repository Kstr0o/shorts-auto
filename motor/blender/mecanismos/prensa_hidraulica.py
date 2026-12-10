"""Gato / prensa hidraulica en corte: piston pequeno con palanca, piston grande con un coche, aceite y valvulas de bola."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, cono, Flujo

XS, RS = -2.0, 0.25      # cilindro pequeno
XB, RB = 1.4, 0.9        # cilindro grande
Z0 = 0.4                 # fondo de los cilindros
CARRERA, LV, RP = 0.5, 1.0, 0.7        # recorrido del piston pequeno, vastago, brazo de palanca
ZP = Z0 + 1.6 + 0.12 + LV + RP * math.sin(0.15)


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El gato hidraulico con un coche encima, en reposo.',
        'por_dentro': 'Los cilindros se abren: aceite, dos pistones y el tubo que los une.',
        'empuja': 'La palanca baja el piston pequeno; el grande sube un poco con mucha fuerza.',
        'pascal': 'La presion empuja igual en todas partes: el piston grande tiene mas area y mas fuerza.',
        'bombea': 'Palancazo tras palancazo, el coche sube.',
        'funciona': 'Bombeo completo: el coche sube poco a poco.',
        'valvula': 'Primer plano de las valvulas de bola: dejan pasar el aceite en un solo sentido.',
        'baja': 'Se abre la valvula de vuelta y el coche baja despacio.',
        'piston_grande': 'Primer plano del piston grande subiendo.',
        'despiece': 'Pistones, cilindros y palanca se separan.',
        'de_cerca': 'Primer plano del piston pequeno y la palanca.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'piston_peq': 'el piston pequeno (poca fuerza, mucho recorrido)',
        'piston_gra': 'el piston grande (mucha fuerza, poco recorrido)',
        'aceite_peq': 'el aceite',
        'palanca': 'la palanca',
        'valvula1': 'la valvula de bola',
        'tubo_union': 'el tubo que une los cilindros',
        'deposito': 'el deposito de aceite',
        'coche_h': 'el coche',
    }
    CENTRO = (0.0, 0, 1.6)
    TAM = 3.0
    ALEJA = 1.25

    def construir(self, opc):
        M = self.M
        caja('base_h', -3.0, 2.8, -1.2, 1.2, 0, Z0 - 0.05, M['acero_o'])
        self.carcasa(tubo('cil_peq', RS + 0.08, RS, 2.2, (XS, 0, Z0 + 1.1), M['acero'], fondo=True))
        self.carcasa(tubo('cil_gra', RB + 0.1, RB, 1.6, (XB, 0, Z0 + 0.8), M['acero'], fondo=True))
        self.carcasa(tubo('deposito', 0.45, 0.4, 1.0, (XS - 0.75, 0, Z0 + 0.5), M['acero_o'], fondo=True))
        tu = cil('tubo_union', 0.12, XB - XS - RB - RS, ((XS + RS + XB - RB) / 2, 0, Z0 + 0.18), rot=(0, math.pi / 2, 0), m=M['acero'])
        self.carcasa(tu)
        A = mat('aceite_h', (0.9, 0.55, 0.05), 0, 0.15, (1, 0.6, 0.05), 0.3)
        self.ap = cil('aceite_peq', RS - 0.005, 1.0, (0, 0, 0), m=A)
        self.ag = cil('aceite_gra', RB - 0.005, 1.0, (0, 0, 0), m=A)
        cil('aceite_dep', 0.39, 0.6, (XS - 0.75, 0, Z0 + 0.35), m=A)
        cil('aceite_tubo', 0.1, XB - XS - RB - RS + 0.1, ((XS + RS + XB - RB) / 2, 0, Z0 + 0.18), rot=(0, math.pi / 2, 0), m=A)
        self.pp = vacio('piston_peq_piv', (XS, 0, 0))
        cil('piston_peq', RS - 0.01, 0.12, (0, 0, 0.06), m=M['rojo']).parent = self.pp
        cil('vastago_peq', 0.07, LV, (0, 0, 0.12 + LV / 2), m=M['acero']).parent = self.pp
        self.pg = vacio('piston_gra_piv', (XB, 0, 0))
        cil('piston_gra', RB - 0.01, 0.9, (0, 0, 0.45), m=M['rojo']).parent = self.pg
        cil('plato', 1.1, 0.08, (0, 0, 0.94), m=M['acero_o']).parent = self.pg
        co = vacio('coche_piv', (0, 0, 0.98))
        co.parent = self.pg
        caja('coche_h', -1.5, 1.5, -0.7, 0.7, 0.25, 0.75, M['azul']).parent = co
        caja('coche_techo', -0.8, 0.6, -0.62, 0.62, 0.75, 1.15, M['azul']).parent = co
        caja('coche_luna', 0.58, 0.62, -0.55, 0.55, 0.8, 1.1, M['vidrio']).parent = co
        for x in (-1.0, 1.0):
            for y in (-0.72, 0.72):
                cil(f'rueda_h{x}{y}', 0.25, 0.2, (x, y, 0.25), rot=(math.pi / 2, 0, 0), m=M['goma']).parent = co
        self.pal = vacio('palanca_piv', (XS - RP, 0, ZP))
        caja('palanca', 0, 2.4, -0.05, 0.05, -0.05, 0.05, M['negro']).parent = self.pal
        cil('mango', 0.08, 0.5, (2.4, 0, 0), rot=(0, math.pi / 2, 0), m=M['goma']).parent = self.pal
        cil('soporte_pal', 0.05, ZP - Z0, (XS - RP, 0, (ZP + Z0) / 2), m=M['acero_o'])
        self.v1 = esfera('valvula1', 0.09, (XS + RS + 0.2, 0, Z0 + 0.18), M['acero'], 24)
        self.v2 = esfera('valvula2', 0.09, (XS - 0.38, 0, Z0 + 0.18), M['acero'], 24)
        cil('canal_dep', 0.07, 0.45, (XS - 0.38, 0, Z0 + 0.18), rot=(0, math.pi / 2, 0), m=M['acero'])
        self.F = mat('presion', (1, 0.3, 0.1), 0, 0.4, (1, 0.35, 0.1), 0.8)
        self.flujo = Flujo('gota_h', [(XS, 0, Z0 + 0.8), (XS, 0, Z0 + 0.18), (XB - RB, 0, Z0 + 0.18), (XB, 0, Z0 + 0.3)], 8, self.F, 0.06)
        self.flechas = []
        for k, (x, z, ry) in enumerate(((XS, Z0 + 0.6, 0), (XB - 0.5, Z0 + 0.45, 0), (XB + 0.5, Z0 + 0.45, 0),
                                         (XS + 0.17, Z0 + 0.8, math.pi / 2), (XS - 0.17, Z0 + 0.8, -math.pi / 2))):
            fl = cono(f'flecha{k}', 0.09, 0, 0.22, (x, -0.3, z), (0, ry, 0), self.F)
            self.flechas.append(fl)
        for o, d in ((self.pp, (0, -1.2, 1.2)), (self.pg, (0, -1.4, 1.6)), (self.pal, (0, 0, 1.2))):
            self.separa(o, d)

    def estado(self, a, p, t):
        """(bajada del piston pequeno 0-1, subida acumulada del grande, flujo)."""
        if a in ('empuja', 'pascal'):
            k = suave(p * 1.3)
            return k, k * 0.25, k < 0.98
        if a in ('bombea', 'funciona', 'piston_grande', 'valvula'):
            n = 6 if a != 'valvula' else 2
            c = p * n
            ciclo = c % 1.0
            k = suave(ciclo * 2) if ciclo < 0.5 else 1 - suave((ciclo - 0.5) * 2)
            sube = (int(c) + min(1, ciclo * 2)) * 0.17
            return k, sube, ciclo < 0.5
        if a == 'baja':
            return 0.0, 0.9 * (1 - suave(p)), False
        return 0.0, 0.0, False

    def animar(self, a, p, t, f):
        k, sube, fl = self.estado(a, p, t)
        if a == 'baja':
            sube = 0.9 * (1 - suave(p))
        zs = Z0 + 1.6 - CARRERA * k                          # cara de abajo del piston pequeno
        zb = Z0 + 0.3 + sube
        self.pp.location = (XS, 0, zs)
        self.pg.location = (XB, 0, zb)
        self.ap.location, self.ap.scale = (XS, 0, (Z0 + zs) / 2), (1, 1, zs - Z0)
        self.ag.location, self.ag.scale = (XB, 0, (Z0 + zb) / 2), (1, 1, zb - Z0)
        self.pal.rotation_euler = (0, math.asin(min(1, (ZP - zs - 0.12 - LV) / RP)), 0)
        for o in (self.pp, self.pg, self.ap, self.ag):
            clave(o, 'location', f)
        for o in (self.ap, self.ag):
            clave(o, 'scale', f)
        clave(self.pal, 'rotation_euler', f)
        self.flujo.mover(t, f, 0.7, fl and a not in ('general', 'lejos', 'despiece'))
        self.v1.location = (XS + RS + 0.2 + (0.08 if fl else 0), 0, Z0 + 0.18)
        self.v2.location = (XS - 0.38 + (0.0 if fl else 0.08), 0, Z0 + 0.18)
        clave(self.v1, 'location', f)
        clave(self.v2, 'location', f)
        ver = a in ('pascal', 'empuja') and k > 0.05
        for fl_ in self.flechas:
            fl_.scale = (1, 1, 1) if ver else (0.01, 0.01, 0.01)
            clave(fl_, 'scale', f)

    def plano(self, a, p, q, t):
        if a == 'valvula':
            return lerp(V(-2.4, -3.0, 1.3), V(-2.2, -2.6, 1.1), q), V(-1.7, 0, Z0 + 0.2), 40
        if a == 'de_cerca':
            return lerp(V(-0.6, -4.6, 3.2), V(-0.8, -4.0, 2.9), q), V(-1.9, 0, 2.0), 40
        if a == 'piston_grande':
            return lerp(V(3.4, -4.4, 2.0), V(3.0, -3.9, 1.8), q), V(1.4, 0, 1.2), 40
        if a == 'pascal':
            return lerp(V(-0.4, -6.2, 1.8), V(-0.3, -5.6, 1.6), q), V(-0.2, 0, 0.9), 40
        return None
