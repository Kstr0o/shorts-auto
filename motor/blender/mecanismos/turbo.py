"""Turbocompresor en corte: el gas de escape (naranja) mueve la turbina y por el eje el compresor mete aire (azul) a presion."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, helice, anillo, Flujo

GX = math.pi / 2


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El turbo entero: caracol caliente a la derecha y caracol frio a la izquierda.',
        'por_dentro': 'Los caracoles se abren por delante y aparecen las dos ruedas de alabes unidas por un eje.',
        'funciona': 'Entra gas de escape naranja, gira la turbina, el eje gira el compresor y sale aire azul apretado.',
        'turbina': 'Primer plano de la turbina en el caracol caliente, al rojo.',
        'compresor': 'Primer plano del compresor tragando aire.',
        'eje': 'El eje que une las dos ruedas, girando a toda velocidad.',
        'soplado': 'El turbo coge vueltas: las ruedas aceleran y el flujo de aire crece.',
        'despiece': 'Caracoles, ruedas y eje se separan.',
        'de_cerca': 'Primer plano de los alabes del compresor.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'rueda_turbina': 'la turbina (la mueve el gas de escape)',
        'rueda_compresor': 'el compresor (aprieta el aire que entra al motor)',
        'eje_turbo': 'el eje comun',
        'caracol_cal': 'el caracol caliente (lado de escape)',
        'caracol_frio': 'el caracol frio (lado de admision)',
        'cuerpo_central': 'el cuerpo central con los cojinetes y el aceite',
    }
    CENTRO = (0, 0, 0)
    TAM = 1.9
    ALEJA = 1.6

    def construir(self, opc):
        M = self.M
        self.CAL = mat('caliente', (0.5, 0.32, 0.25), 0.8, 0.45, (1, 0.25, 0.03), 0.35)
        for nombre, x, m in (('caracol_cal', 1.0, self.CAL), ('caracol_frio', -1.0, M['aluminio'])):
            self.carcasa(tubo(nombre, 0.72, 0.64, 0.7, (x, 0, 0), m, rot=(0, GX, 0), fondo=(x > 0), tapa=(x < 0)))
            vo = anillo(nombre + '_voluta', 0.95, 0.3, (x, 0, 0), m, (0, GX, 0))
            restar(vo, [anillo('h', 0.95, 0.24, (x, 0, 0), None, (0, GX, 0))])
            self.carcasa(vo)
        self.carcasa(tubo('cuerpo_central', 0.42, 0.2, 1.3, (0, 0, 0), M['acero_o'], rot=(0, GX, 0)))
        self.carcasa(tubo('entrada_aire', 0.5, 0.44, 0.9, (-1.75, 0, 0), M['aluminio'], rot=(0, GX, 0)))
        self.carcasa(tubo('salida_gas', 0.5, 0.44, 0.9, (1.75, 0, 0), self.CAL, rot=(0, GX, 0)))
        self.carcasa(tubo('tubo_escape', 0.28, 0.22, 1.4, (1.0, 0, -1.6), self.CAL))
        self.carcasa(tubo('tubo_aire', 0.28, 0.22, 1.4, (-1.0, 0, 1.6), M['aluminio']))
        self.rotor = vacio('rotor_turbo', (0, 0, 0))
        cil('eje_turbo', 0.07, 2.4, (0, 0, 0), (0, GX, 0), M['acero']).parent = self.rotor
        rt = helice('rueda_turbina', 11, 0.12, 0.58, 0.5, 0.03, 0.45, M['laton'])
        rt.location = (1.0, 0, 0)
        rt.parent = self.rotor
        rc = helice('rueda_compresor', 12, 0.12, 0.6, 0.55, 0.03, -0.5, M['aluminio'])
        rc.location = (-1.0, 0, 0)
        rc.parent = self.rotor
        AIRE, GAS = M['aire'], M['gas']
        self.aire = Flujo('aire', [(-3.2, 0, 0), (-1.25, 0, 0), (-1.0, 0, 0.8), (-1.0, 0, 2.6)], 8, AIRE, 0.06)
        self.gas = Flujo('gas', [(1.0, 0, -2.6), (1.0, 0, -0.8), (1.25, 0, 0), (3.2, 0, 0)], 8, GAS, 0.07)
        for o, dd in ((rt, (1.4, 0, 0)), (rc, (-1.4, 0, 0))):
            self.separa(o, dd)
        for o in self._carcasas:
            x = o.location.x
            self.separa(o, (x * 0.9, 0, 0.9 if x == 0 else 0))
        self.ang, self.w = 0.0, 6.0

    def animar(self, a, p, t, f):
        objetivo = lerp(1.0, 14.0, suave(p)) if a == 'soplado' else (4.0 if a in ('general', 'lejos', 'despiece') else 9.0)
        self.w += (objetivo - self.w) * 0.2
        self.ang += self.w / FPS
        self.rotor.rotation_euler = (self.ang, 0, 0)
        clave(self.rotor, 'rotation_euler', f)
        ver = a not in ('general', 'lejos', 'despiece')
        self.aire.mover(t, f, 0.08 * self.w / 4, ver)
        self.gas.mover(t, f, 0.08 * self.w / 4, ver)
        brillo(self.CAL, (1, 0.25, 0.03), 0.35 + (0.3 if a == 'turbina' else 0), f)

    def plano(self, a, p, q, t):
        if a == 'turbina':
            return lerp(V(3.4, -4.4, 1.6), V(3.0, -3.9, 1.3), q), V(1.0, 0, 0), 40
        if a in ('compresor', 'de_cerca'):
            return lerp(V(-3.6, -4.4, 1.6), V(-3.2, -3.9, 1.3), q), V(-1.0, 0, 0), 40
        if a == 'eje':
            return lerp(V(0, -4.2, 1.4), V(0.3, -3.7, 1.1), q), V(0, 0, 0), 40
        return None
