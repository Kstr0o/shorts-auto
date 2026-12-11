"""Motor cohete de combustible liquido: una turbobomba empuja el combustible y el oxigeno liquido desde los depositos a la
camara de combustion; alli arden y los gases salen por la tobera a muchisima velocidad, y eso empuja el cohete hacia arriba."""
import math, bpy
from comun import *
from mecanismos._maqueta import Maqueta, tubo, cono, helice, Flujo

ZC = 0.0                   # techo de la camara de combustion


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La parte de abajo del cohete con su motor.',
        'por_dentro': 'Se abre por la mitad: depositos, turbobomba, camara y tobera.',
        'funciona': 'El combustible y el oxigeno bajan, arden y sale la llama.',
        'depositos': 'El deposito de combustible y el de oxigeno liquido.',
        'turbobomba': 'Primer plano de la turbobomba girando muy deprisa.',
        'camara': 'En la camara se juntan los dos liquidos y arden.',
        'tobera': 'La tobera ensancha los gases y los acelera.',
        'empuje': 'La llama empuja hacia abajo y el cohete sube.',
        'despiece': 'Depositos, turbobomba, camara y tobera se separan.',
        'de_cerca': 'Primer plano del inyector.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'deposito_comb': 'el deposito de combustible',
        'deposito_oxi': 'el deposito de oxigeno liquido',
        'turbobomba': 'la turbobomba',
        'inyector': 'el inyector (mezcla los dos)',
        'camara_comb': 'la camara de combustion',
        'tobera': 'la tobera',
        'llama_c': 'la llama',
    }
    CENTRO = (0, 0, 1.2)
    TAM = 3.4

    def construir(self, opc):
        M = self.M
        BLANCO = mat('blanco_c', (0.9, 0.9, 0.9), 0.1, 0.3)
        self.cohete = vacio('cohete_piv', (0, 0, 0))
        self.vuela = []
        cuerpo = self.carcasa(tubo('fuselaje', 1.2, 1.12, 5.2, (0, 0, 4.0), BLANCO))
        dc = self.carcasa(tubo('deposito_comb', 1.0, 0.94, 1.6, (0, 0, 5.4), mat('comb', (0.9, 0.45, 0.1), 0.2, 0.4), fondo=True, tapa=True))
        do = self.carcasa(tubo('deposito_oxi', 1.0, 0.94, 1.6, (0, 0, 3.5), mat('oxi', (0.3, 0.55, 0.9), 0.2, 0.4), fondo=True, tapa=True))
        caja('liquido_comb', -0.9, 0.9, 0, 0.9, 4.7, 5.9, mat('comb_l', (0.95, 0.55, 0.15), 0, 0.2, alfa=0.8))
        caja('liquido_oxi', -0.9, 0.9, 0, 0.9, 2.8, 4.0, mat('oxi_l', (0.55, 0.75, 1.0), 0, 0.1, alfa=0.8))
        self.tb = vacio('turbobomba_piv', (0.55, 0, 2.0))
        cil('turbobomba', 0.28, 0.5, (0, 0, 0), m=M['acero_o']).parent = self.tb
        self.rod = helice('rodete_c', 8, 0.05, 0.25, 0.1, 0.02, 0.8, M['laton'], 'Z')
        self.rod.location = (0.55, 0, 2.3)
        inj = cil('inyector', 0.55, 0.12, (0, 0, ZC + 1.55), m=M['laton'])
        cam = self.carcasa(tubo('camara_comb', 0.55, 0.48, 1.0, (0, 0, ZC + 1.0), M['cobre'], tapa=False))
        tob = self.carcasa(cono('tobera', 1.1, 0.45, 1.6, (0, 0, ZC - 0.3), m=M['acero_o']))
        restar(tob, [cono('hueco_t', 1.04, 0.4, 1.7, (0, 0, ZC - 0.3))])
        curva('linea_comb', [(0, 0, 4.7), (0.4, 0, 4.4), (0.55, 0, 2.6), (0.35, 0, ZC + 1.7)], 0.07, mat('lc', (0.9, 0.45, 0.1), 0.3, 0.4), False)
        curva('linea_oxi', [(0, 0.3, 2.8), (-0.4, 0.3, 2.4), (-0.4, 0.3, ZC + 1.7)], 0.07, mat('lo', (0.3, 0.55, 0.9), 0.3, 0.4), False)
        LL = mat('llama_cohete', (1, 0.55, 0.12), 0, 0.5, (1, 0.5, 0.08), 0.95, alfa=0.65)    # mas viva que el fuego comun
        self.llama = cono('llama_c', 0.95, 0.2, 3.0, (0, 0, 0), (math.pi, 0, 0), LL)
        self.llama.location = (0, 0, ZC - 2.6)
        for o in (cuerpo, dc, do, inj, cam, tob, self.tb, self.rod, self.llama):
            o.parent = self.cohete
        for nombre in ('liquido_comb', 'liquido_oxi', 'linea_comb', 'linea_oxi'):
            bpy.data.objects[nombre].parent = self.cohete
        NAR = mat('gota_c', (1, 0.5, 0.1), 0, 0.3, (1, 0.5, 0.1), 0.6)
        AZ = mat('gota_o', (0.3, 0.6, 1.0), 0, 0.3, (0.3, 0.6, 1.0), 0.6)
        self.fc = Flujo('fluye_c', [(0, 0.05, 4.7), (0.4, 0.05, 4.4), (0.55, 0.05, 2.6), (0.35, 0.05, ZC + 1.7), (0.1, 0.05, ZC + 1.3)], 10, NAR, 0.06)
        self.fo = Flujo('fluye_o', [(0, 0.35, 2.8), (-0.4, 0.35, 2.4), (-0.4, 0.35, ZC + 1.7), (-0.1, 0.35, ZC + 1.3)], 8, AZ, 0.06)
        self.gas = Flujo('gas_c', [(0, 0.1, ZC + 1.2), (0, 0.1, ZC + 0.5), (0, 0.1, ZC - 1.1), (0, 0.1, ZC - 3.0)], 14, M['gas'], 0.09)
        for o, d in ((dc, (0, 0, 2.2)), (do, (0, 0, 1.2)), (self.tb, (1.2, 0, 0)), (inj, (0, 0, 0.4)), (cam, (0, 0, -0.4)), (tob, (0, 0, -1.4)), (cuerpo, (0, 2.0, 0))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        on = a not in ('general', 'lejos', 'despiece', 'depositos')
        k = (1 + 0.1 * math.sin(t * 31)) if on else 0.01
        self.llama.scale = (k, k, k * (1 + 0.15 * math.sin(t * 13)))
        clave(self.llama, 'scale', f)
        self.rod.rotation_euler = (0, 0, t * 40 if on else 0)
        clave(self.rod, 'rotation_euler', f)
        sube = 2.5 * suave(p) ** 2 if a == 'empuje' else 0.0
        self.cohete.location = (0, 0, sube)
        clave(self.cohete, 'location', f)
        for fl, v in ((self.fc, 0.5), (self.fo, 0.5)):
            fl.mover(t, f, v, on and a != 'empuje')
        self.gas.mover(t, f, 1.2, on and a != 'empuje')

    def plano(self, a, p, q, t):
        if a == 'turbobomba':
            return lerp(V(2.4, -2.6, 2.8), V(2.0, -2.2, 2.6), q), V(0.5, 0, 2.1), 45
        if a in ('camara', 'de_cerca'):
            return lerp(V(1.6, -3.0, 2.0), V(1.4, -2.6, 1.8), q), V(0, 0, ZC + 1.2), 45
        if a == 'tobera':
            return lerp(V(2.0, -3.6, -0.6), V(1.8, -3.2, -0.8), q), V(0, 0, ZC - 0.6), 45
        if a == 'depositos':
            return lerp(V(2.4, -5.0, 5.4), V(2.0, -4.6, 5.0), q), V(0, 0, 4.4), 45
        if a == 'empuje':
            return lerp(V(3.0, -8.0, 1.0), V(3.0, -8.0, 2.0), q), V(0, 0, 1.6 + 2.5 * suave(p) ** 2), 45
        return None
