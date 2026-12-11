"""Maquina de vapor en corte: el fuego hierve el agua de la caldera, el vapor entra por la corredera a un lado del piston y
lo empuja; la biela convierte el vaiven en giro del volante, que a la vez mueve la corredera."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, caja_hueca, anillo, cono, Flujo, curva

XC, ZC, RC, L = 3.2, 0.9, 0.45, 1.7       # eje del volante, radio de la manivela y largo de la biela
VARILLA = 1.5


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La maquina entera: caldera, cilindro y volante.',
        'por_dentro': 'Caldera, cilindro y corredera se abren por la mitad.',
        'funciona': 'El vapor empuja el piston a un lado y al otro y el volante gira.',
        'caldera': 'El fuego hace hervir el agua y el vapor sale por arriba.',
        'piston': 'Primer plano del piston empujado por el vapor.',
        'valvula': 'Primer plano de la corredera, que manda el vapor a un lado o al otro.',
        'volante': 'La biela hace girar el volante.',
        'despiece': 'Caldera, cilindro, piston, biela y volante se separan.',
        'de_cerca': 'Primer plano de la cruceta y la biela.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'caldera': 'la caldera (agua hirviendo)',
        'fuego_v': 'el fuego',
        'cilindro_v': 'el cilindro',
        'piston_v': 'el piston',
        'corredera': 'la corredera (reparte el vapor)',
        'biela_v': 'la biela',
        'volante': 'el volante de inercia',
        'cruceta': 'la cruceta',
    }
    CENTRO = (0.6, 0, 1.2)
    TAM = 4.2
    ALEJA = 1.1

    def construir(self, opc):
        M = self.M
        HIERRO = mat('hierro_v', (0.12, 0.13, 0.14), 0.7, 0.5)
        VERDE = mat('verde_v', (0.08, 0.3, 0.16), 0.3, 0.4)
        cal = self.carcasa(tubo('caldera', 0.8, 0.74, 2.2, (0, 0, 0), VERDE, rot=(0, math.pi / 2, 0), fondo=True, tapa=True))
        cal.location = (-2.8, 0, 1.4)
        self.carcasa(caja_hueca('hogar', -3.8, -1.8, -0.7, 0.7, 0, 0.6, 0.06, HIERRO))
        cil('chimenea_v', 0.2, 2.0, (-3.4, 0, 2.9), m=HIERRO)
        caja('agua_cal', -3.8, -1.8, 0, 0.5, 0.9, 1.45, M['agua'])
        self.llama = cono('fuego_v', 0.6, 0.1, 0.5, (0, 0, 0), m=M['fuego'])
        self.llama.location = (-2.8, 0, 0.3)
        cil_ = self.carcasa(tubo('cilindro_v', 0.5, 0.45, 1.5, (0, 0, 0), HIERRO, rot=(0, math.pi / 2, 0), fondo=True, tapa=True))
        cil_.location = (0, 0, ZC)
        cam = self.carcasa(caja_hueca('caja_vapor', -0.6, 0.6, -0.3, 0.3, ZC + 0.5, ZC + 0.95, 0.05, HIERRO))
        curva('tubo_vapor', [(-2.8, 0, 2.2), (-2.0, 0, 2.6), (0, 0, 2.6), (0, 0, ZC + 0.95)], 0.1, M['laton'])
        self.cor = caja('corredera', -0.3, 0.3, -0.2, 0.2, ZC + 0.55, ZC + 0.7, M['laton'])
        caja('bancada', -0.8, 4.0, -0.6, 0.6, -0.1, 0.2, HIERRO)
        caja('guia_v', 0.9, 2.2, -0.15, 0.15, ZC - 0.22, ZC - 0.17, M['acero'])
        self.pis = vacio('piston_piv', (0, 0, ZC))
        cil('piston_v', 0.43, 0.18, (0, 0, 0), (0, math.pi / 2, 0), M['acero']).parent = self.pis
        caja('varilla_v', 0, VARILLA, -0.04, 0.04, -0.04, 0.04, M['acero']).parent = self.pis
        caja('cruceta', VARILLA - 0.15, VARILLA + 0.15, -0.12, 0.12, -0.15, 0.15, M['laton']).parent = self.pis
        self.bie = caja('biela_v', -L / 2, L / 2, -0.06, 0.06, -0.08, 0.08, M['acero'])
        self.vol = vacio('volante_piv', (XC, 0, ZC))
        anillo('volante', 1.3, 0.12, (0, 0.45, 0), HIERRO, (math.pi / 2, 0, 0)).parent = self.vol
        for k in range(6):
            r = caja(f'radio_v{k}', 0, 1.25, 0.4, 0.5, -0.05, 0.05, HIERRO)
            r.rotation_euler = (0, k * math.pi / 3, 0)
            r.parent = self.vol
        cil('cubo_v', 0.15, 1.2, (0, 0.2, 0), (math.pi / 2, 0, 0), M['acero']).parent = self.vol
        caja('manivela_v', 0, RC, -0.08, 0.08, -0.1, 0.1, M['acero']).parent = self.vol
        cil('munon', 0.06, 0.3, (RC, 0, 0), (math.pi / 2, 0, 0), M['acero']).parent = self.vol
        VAP = mat('vapor_v', (0.9, 0.9, 0.95), 0, 0.4, (0.9, 0.92, 1), 0.45)
        self.vapor = Flujo('vap_v', [(-2.8, 0, 1.6), (-2.8, 0, 2.2), (-2.0, 0, 2.6), (0, 0, 2.6), (0, 0, ZC + 0.8)], 12, VAP, 0.07)
        self.empuje = Flujo('emp_v', [(-0.2, 0, ZC + 0.6), (-0.6, 0, ZC + 0.35), (-0.6, 0, ZC)], 5, VAP, 0.07)
        for o, d in ((cal, (-0.6, 1.0, 0.6)), (cil_, (0, 1.4, 0)), (cam, (0, 1.2, 1.0)), (self.pis, (0, -1.0, 0)),
                     (self.bie, (0, -1.4, 0.3)), (self.vol, (1.0, 0.6, 0)), (self.cor, (0, -0.8, 1.2))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        on = a not in ('general', 'lejos', 'despiece')
        ph = t * 3.2 if on else 0.6
        px, pz = XC + RC * math.cos(ph), ZC - RC * math.sin(ph)
        xh = px - math.sqrt(L * L - (pz - ZC) ** 2)
        self.pis.location = (xh - VARILLA, 0, ZC)
        clave(self.pis, 'location', f)
        self.vol.rotation_euler = (0, ph, 0)
        clave(self.vol, 'rotation_euler', f)
        self.bie.location = ((xh + px) / 2, 0, (ZC + pz) / 2)
        self.bie.rotation_euler = (0, math.atan2(-(pz - ZC), px - xh), 0)
        clave(self.bie, 'location', f)
        clave(self.bie, 'rotation_euler', f)
        self.cor.location = (0.18 * math.sin(ph), 0, 0)
        clave(self.cor, 'location', f)
        k = 1 + 0.15 * math.sin(t * 15) if a != 'despiece' else 0.01
        self.llama.scale = (k, k, k)
        clave(self.llama, 'scale', f)
        self.vapor.mover(t, f, 0.4, on)
        self.empuje.mover(t, f, 0.6, on and math.sin(ph) > 0)

    def plano(self, a, p, q, t):
        if a == 'caldera':
            return lerp(V(-2.0, -5.0, 2.4), V(-2.2, -4.4, 2.2), q), V(-2.8, 0, 1.3), 45
        if a == 'piston':
            return lerp(V(0.9, -3.6, 1.8), V(0.7, -3.2, 1.6), q), V(0, 0, ZC), 45
        if a == 'valvula':
            return lerp(V(-0.9, -3.2, 2.6), V(-0.7, -2.8, 2.4), q), V(0, 0, ZC + 0.6), 45
        if a in ('de_cerca', 'volante'):
            return lerp(V(3.6, -5.0, 1.8), V(3.2, -4.4, 1.6), q), V(2.4, 0, ZC), 45
        return None
