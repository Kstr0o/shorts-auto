"""Motor de coche de cuatro tiempos en corte: piston, biela, ciguenal, valvulas, bujia y la mezcla que explota."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, caja_hueca

R_CIG, L_BIELA, Z_CIG = 0.45, 1.5, -0.9     # radio de la manivela, largo de la biela, altura del ciguenal
Z_CULATA = 2.0                               # cara de abajo de la culata (techo de la camara)
TIEMPOS = {'admision': 0, 'compresion': 1, 'explosion': 2, 'escape': 3}


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El motor cerrado de tres cuartos, en marcha lenta.',
        'por_dentro': 'La carcasa se abre por delante y se ve el piston, la biela y el ciguenal.',
        'funciona': 'Los cuatro tiempos seguidos en corte: admision, compresion, explosion y escape.',
        'admision': 'Se abre la valvula de la izquierda, el piston baja y entra mezcla azul.',
        'compresion': 'Valvulas cerradas, el piston sube y aprieta la mezcla.',
        'explosion': 'La bujia salta, la mezcla explota en naranja y empuja el piston hacia abajo.',
        'escape': 'Se abre la valvula de la derecha y el piston sube echando el gas quemado gris.',
        'rapido': 'El motor acelerado, el ciguenal gira deprisa.',
        'despiece': 'Las piezas se separan: culata y valvulas arriba, piston y biela en medio, ciguenal abajo.',
        'de_cerca': 'Primer plano de la camara de combustion y la bujia.',
        'gira': 'La camara da media vuelta alrededor del motor abierto.',
        'lejos': 'La camara se aleja con el motor en marcha.',
    }
    PIEZAS = {
        'piston': 'el piston (sube y baja dentro del cilindro)',
        'biela': 'la biela (une el piston con el ciguenal)',
        'ciguenal': 'el ciguenal (convierte el sube y baja en giro)',
        'valvula_adm': 'la valvula de admision (deja entrar aire y gasolina)',
        'valvula_esc': 'la valvula de escape (deja salir el gas quemado)',
        'bujia': 'la bujia (hace la chispa)',
        'mezcla': 'la mezcla de aire y gasolina dentro del cilindro',
        'cilindro': 'el bloque del cilindro',
        'culata': 'la culata (la tapa de arriba del cilindro)',
        'volante': 'el volante de inercia (sigue girando entre explosiones)',
    }
    CENTRO = (0, 0, 0.5)
    TAM = 2.3

    def construir(self, opc):
        M = self.M
        self.carcasa(tubo('cilindro', 0.78, 0.62, 2.4, (0, 0, 0.8), M['aluminio'], fondo=False))
        for k in range(5):                                  # aletas de refrigeracion
            self.carcasa(tubo(f'aleta{k}', 1.05, 0.77, 0.07, (0, 0, 0.35 + k * 0.32), M['aluminio']))
        cul = caja_hueca('culata', -0.95, 0.95, -0.85, 0.85, Z_CULATA, 2.75, 0.1, M['acero_o'])
        self.carcasa(cul)
        carter = caja_hueca('carter', -1.3, 1.3, -0.9, 0.9, -2.0, -0.4, 0.08, M['acero_o'], abierta_arriba=True)
        self.carcasa(carter)
        self.separa(cul, (0, 0, 1.4))
        self.separa(carter, (0, 0, -0.6))
        # piston con aros
        self.piston = cil('piston', 0.6, 0.75, (0, 0, 0), m=M['acero'])
        for k in range(3):
            a = cil(f'aro{k}', 0.605, 0.04, (0, 0, 0.25 - k * 0.12), m=M['acero_o'])
            a.parent = self.piston
        self.separa(self.piston, (0, -0.6, 0.6))
        self.biela = caja('biela', -0.09, 0.09, -0.07, 0.07, -L_BIELA / 2, L_BIELA / 2, M['acero'])
        self.separa(self.biela, (0, -1.1, 0.1))
        # ciguenal: eje hacia la camara (Y), brazo y muneca
        self.ciguenal = vacio('ciguenal_piv', (0, 0, Z_CIG))
        eje = cil('ciguenal', 0.16, 2.2, (0, 0, 0), (math.pi / 2, 0, 0), M['acero_o'])
        eje.parent = self.ciguenal
        for y in (-0.22, 0.22):
            b = caja('brazo', -0.25, 0.25, y - 0.06, y + 0.06, -0.35, R_CIG + 0.15, M['acero_o'])
            b.parent = self.ciguenal
        mu = cil('muneca', 0.12, 0.5, (0, 0, R_CIG), (math.pi / 2, 0, 0), M['acero'])
        mu.parent = self.ciguenal
        vol = cil('volante', 0.9, 0.16, (0, 0.95, 0), (math.pi / 2, 0, 0), M['acero_o'], 64)
        vol.parent = self.ciguenal
        self.separa(self.ciguenal, (0, 0, -1.2))
        # valvulas y bujia
        self.valvulas = []
        for nombre, x in (('valvula_adm', -0.32), ('valvula_esc', 0.32)):
            v = vacio(nombre + '_piv', (x, 0, Z_CULATA))
            cab = cil(nombre, 0.2, 0.06, (0, 0, -0.03), m=M['acero'])
            cab.parent = v
            vas = cil(nombre + '_vastago', 0.04, 1.0, (0, 0, 0.5), m=M['acero'])
            vas.parent = v
            self.valvulas.append(v)
            self.separa(v, (x * 1.5, 0, 2.2))
        bu = vacio('bujia_piv', (0, 0, Z_CULATA))
        cil('bujia', 0.08, 0.5, (0, 0, 0.5), m=M['blanco']).parent = bu
        cil('bujia_rosca', 0.1, 0.3, (0, 0, 0.12), m=M['acero_o']).parent = bu
        self.separa(bu, (0, 0, 2.6))
        self.chispa = esfera('chispa', 0.07, (0, 0, Z_CULATA - 0.08), mat('chispa', (0.6, 0.8, 1), 0, 0.3, (0.6, 0.85, 1), 0.95), 16)
        self.chispa.parent = bu
        # gas dentro del cilindro: cilindro de altura 1 que se estira entre piston y culata
        self.GAS = mat('gas', (0.02, 0.03, 0.05), 0, 0.3, (0.3, 0.55, 1), 0.6, alfa=0.6)   # base oscura: manda el color de la luz
        self.mezcla = cil('mezcla', 0.6, 1.0, (0, 0, 0), m=self.GAS)
        self.th = 0.0

    def _angulo(self, a, p, t):
        if a in TIEMPOS:                                   # medio giro por tiempo, a camara lenta
            return math.pi * (TIEMPOS[a] + p)
        vel = {'rapido': 14, 'general': 2.5, 'lejos': 2.5}.get(a, 4)
        self.th += vel / FPS
        return self.th

    def animar(self, a, p, t, f):
        th = self._angulo(a, p, t)
        fi = th % (4 * math.pi)
        px, pz = R_CIG * math.sin(th), Z_CIG + R_CIG * math.cos(th)
        zp = pz + math.sqrt(L_BIELA ** 2 - px ** 2)         # bulon del piston
        self.ciguenal.rotation_euler = (0, th, 0)
        clave(self.ciguenal, 'rotation_euler', f)
        self.piston.location = (0, 0, zp + 0.15)
        clave(self.piston, 'location', f)
        self.biela.location = (px / 2, 0, (pz + zp) / 2)
        self.biela.rotation_euler = (0, math.atan2(-px, zp - pz), 0)
        clave(self.biela, 'location', f)
        clave(self.biela, 'rotation_euler', f)
        techo = zp + 0.15 + 0.375
        self.mezcla.location = (0, 0, (techo + Z_CULATA) / 2)
        self.mezcla.scale = (1, 1, max(0.01, Z_CULATA - techo))
        clave(self.mezcla, 'location', f)
        clave(self.mezcla, 'scale', f)
        tiempo = int(fi // math.pi)
        u = fi / math.pi - tiempo
        for i, v in enumerate(self.valvulas):
            abre = (tiempo == 0 and i == 0) or (tiempo == 3 and i == 1)
            v.location.z = Z_CULATA - (0.22 * math.sin(math.pi * u) if abre else 0)
            clave(v, 'location', f)
        col, fz = [((0.3, 0.55, 1), 0.6), ((0.2, 0.4, 1), 0.85), ((1, 0.42, 0.06), lerp(0.95, 0.4, u)),
                   ((0.35, 0.35, 0.37), 0.25)][tiempo]
        brillo(self.GAS, col, fz, f)
        self.chispa.scale = (1, 1, 1) if tiempo == 2 and u < 0.12 else (0.01, 0.01, 0.01)
        clave(self.chispa, 'scale', f)

    def plano(self, a, p, q, t):
        if a == 'de_cerca':
            return lerp(V(-1.6, -3.4, 2.6), V(-1.1, -2.8, 2.3), q), V(0, 0, 1.8), 50
        if a in TIEMPOS:
            return lerp(V(-2.4, -7.6, 1.8), V(-2.0, -7.0, 1.5), q), V(0, 0, 0.6), 50
        if a == 'despiece':
            return lerp(V(-2.6, -8.5, 2.2), V(-3.2, -10, 2.6), q), V(0, 0, 0.8), 50
        return None
