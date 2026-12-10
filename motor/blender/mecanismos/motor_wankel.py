"""Motor rotativo Wankel: un rotor triangular gira dentro de una carcasa con forma de ocho achatado; entre el rotor y la
pared quedan tres camaras que cambian de tamano y hacen a la vez admision, compresion, explosion y escape. No hay
pistones que suban y bajen: el rotor mueve directamente el eje excentrico."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, rueda_dentada, Flujo

R, E = 1.2, 0.2            # radio generador y excentricidad
ANCHO = 0.6


def epitrocoide(r, n=96):
    return [(E * math.cos(3 * a) + r * math.cos(a), E * math.sin(3 * a) + r * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))]


def rotor_pts(n=20):
    pts = []
    for k in range(3):
        a0, a1 = 2 * math.pi * k / 3, 2 * math.pi * (k + 1) / 3
        p0, p1 = V(R * math.cos(a0), 0, R * math.sin(a0)), V(R * math.cos(a1), 0, R * math.sin(a1))
        mid = (a0 + a1) / 2
        for i in range(n):
            u = i / n
            q = p0.lerp(p1, u) + V(math.cos(mid), 0, math.sin(mid)) * (0.16 * R * math.sin(math.pi * u))
            pts.append((q.x - 0.0, q.z))
    return [(x * 0.97, z * 0.97) for x, z in pts]


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El motor rotativo con su tapa y el eje saliendo.',
        'por_dentro': 'La tapa se abre: rotor triangular, carcasa y bujias.',
        'funciona': 'El rotor gira y sus tres caras hacen los cuatro tiempos.',
        'admision': 'Una camara crece y entra la mezcla.',
        'compresion': 'La camara se hace pequena y aprieta la mezcla.',
        'explosion': 'Las bujias saltan, la mezcla arde y empuja el rotor.',
        'escape': 'La camara llega a la salida y echa los gases.',
        'rotor': 'Primer plano del engranaje del rotor alrededor del pinon fijo.',
        'despiece': 'Tapa, rotor, eje y carcasa se separan.',
        'de_cerca': 'Primer plano de un vertice del rotor rozando la pared.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'carcasa_w': 'la carcasa (forma de ocho achatado)',
        'rotor_w': 'el rotor triangular',
        'eje_excentrico': 'el eje excentrico',
        'bujia0': 'la bujia',
        'pinon_fijo': 'el pinon fijo',
        'corona_rotor': 'el engranaje del rotor',
        'tapa_w': 'la tapa',
    }
    CENTRO = (0, 0, 0)
    TAM = 2.2
    ALEJA = 1.2

    def construir(self, opc):
        M = self.M
        car = extruir('carcasa_w', epitrocoide(R + 0.28), ANCHO, M['acero_o'])
        restar(car, [extruir('hueco_w', epitrocoide(R + 0.02), ANCHO + 0.2)])
        tapa = self.carcasa(caja('tapa_w', -1.8, 1.8, -ANCHO / 2 - 0.12, -ANCHO / 2, -1.5, 1.5, M['aluminio']))
        caja('tapa_atras', -1.8, 1.8, ANCHO / 2, ANCHO / 2 + 0.12, -1.5, 1.5, M['aluminio'])
        self.rot = vacio('rotor_piv', (0, 0, 0))
        rt = extruir('rotor_w', rotor_pts(), ANCHO - 0.04, mat('rotor_m', (0.55, 0.57, 0.6), 0.8, 0.3))
        restar(rt, [cil('agujero_r', 0.42, 1.0, (0, 0, 0), (math.pi / 2, 0, 0))])
        rt.parent = self.rot
        cor = rueda_dentada('corona_rotor', 0.42, 30, 0.2, M['laton'], 'Y')
        cor.location = (0, 0.1, 0)
        cor.parent = self.rot
        pin = rueda_dentada('pinon_fijo', 0.26, 20, 0.22, M['acero'], 'Y')
        pin.location = (0, 0.1, 0)
        self.eje = vacio('eje_piv', (0, 0, 0))
        cil('eje_excentrico', 0.1, 2.4, (0, 0.6, 0), (math.pi / 2, 0, 0), M['acero']).parent = self.eje
        lob = cil('lobulo', 0.3, 0.3, (0, 0, 0), (math.pi / 2, 0, 0), M['cobre'])
        lob.location = (E, -0.05, 0)
        lob.parent = self.eje
        for k, x in enumerate((1.25, 1.42)):
            cil(f'bujia{k}', 0.06, 0.5, (0, 0, 0), (0, 0.3 + 0.25 * k, 0), M['blanco']).location = (x, 0, 0.35 - 0.3 * k)
        self.chispa = esfera('chispa_w', 0.14, (1.15, -0.1, 0.0), mat('chispa_w', (0.6, 0.8, 1), 0, 0.2, (0.6, 0.8, 1), 0.95), 16)
        self.fuego = esfera('fuego_w', 0.4, (0.9, 0, 0.0), M['fuego'], 24)
        curva('admision_w', [(-2.6, 0, -1.0), (-1.6, 0, -0.9), (-1.2, 0, -0.5)], 0.14, M['plastico'])
        curva('escape_w', [(-1.2, 0, 0.5), (-1.6, 0, 0.9), (-2.6, 0, 1.0)], 0.14, M['acero_o'])
        AZ = mat('mezcla_w', (0.3, 0.6, 1.0), 0, 0.3, (0.3, 0.6, 1), 0.6)
        self.adm = Flujo('mezcla', [(-2.6, -0.05, -1.0), (-1.6, -0.05, -0.9), (-1.0, -0.05, -0.6), (-0.4, -0.05, -1.0)], 8, AZ, 0.06)
        self.esc = Flujo('humo_w', [(-0.4, -0.05, 1.0), (-1.0, -0.05, 0.6), (-1.6, -0.05, 0.9), (-2.6, -0.05, 1.0)], 8, M['gas'], 0.06)
        for o, d in ((tapa, (0, -1.6, 0)), (self.rot, (0, -0.9, 0)), (self.eje, (0, 1.6, 0)), (car, (0, 0.6, 0))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        on = a not in ('general', 'lejos', 'despiece')
        vel = {'admision': 1.2, 'compresion': 1.2, 'explosion': 1.2, 'escape': 1.2}.get(a, 3.0)
        b = t * vel if on else 0.0
        fase = {'admision': 0.0, 'compresion': 2.2, 'explosion': 4.4, 'escape': 6.6}.get(a, 0.0)
        b += fase
        self.eje.rotation_euler = (0, -b, 0)
        clave(self.eje, 'rotation_euler', f)
        self.rot.location = (E * math.cos(b), 0, E * math.sin(b))
        self.rot.rotation_euler = (0, -b / 3, 0)
        clave(self.rot, 'location', f)
        clave(self.rot, 'rotation_euler', f)
        salta = on and math.cos(b) > 0.93
        self.chispa.scale = (1, 1, 1) if salta else (0.01, 0.01, 0.01)
        k = max(0.01, math.cos(b - 0.5)) if on and math.cos(b - 0.5) > 0.6 else 0.01
        self.fuego.scale = (k, 0.3, k)
        clave(self.chispa, 'scale', f)
        clave(self.fuego, 'scale', f)
        self.adm.mover(t, f, 0.5, on and a in ('funciona', 'admision', 'por_dentro'))
        self.esc.mover(t, f, 0.5, on and a in ('funciona', 'escape', 'por_dentro'))

    def plano(self, a, p, q, t):
        if a == 'rotor':
            return lerp(V(1.2, -5.0, 1.2), V(1.0, -4.4, 1.0), q), V(0, 0, 0), 45
        if a == 'de_cerca':
            return lerp(V(3.2, -5.6, 2.5), V(2.8, -4.8, 2.1), q), V(1.2, 0, 0.3), 45
        if a in ('explosion', 'compresion'):
            return lerp(V(3.2, -6.6, 0.9), V(2.8, -6.0, 0.8), q), V(0.8, 0, 0), 45
        if a in ('admision', 'escape'):
            return lerp(V(-3.4, -6.6, 0.9), V(-3.0, -6.0, 0.8), q), V(-1.0, 0, 0), 45
        return None
