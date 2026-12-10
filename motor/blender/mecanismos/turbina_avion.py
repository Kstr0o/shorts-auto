"""Motor a reaccion de avion (turbofan) en corte: ventilador, compresor, camara de combustion, turbina y tobera."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, helice, cono, Flujo

GX = math.pi / 2          # rotacion para poner en el eje X lo que se construye en Z


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El motor entero de tres cuartos, con el ventilador girando.',
        'por_dentro': 'La gondola se abre por delante y aparece el nucleo del motor.',
        'funciona': 'En marcha: entra aire azul, se aprieta, arde en naranja y sale disparado por detras.',
        'ventilador': 'De frente al ventilador gigante, que gira y traga aire.',
        'compresor': 'Las filas de alabes del compresor, cada vez mas pequenas, apretando el aire.',
        'combustion': 'La camara de combustion: el aire apretado se mezcla con combustible y arde.',
        'turbina': 'El gas caliente hace girar la turbina, que mueve el ventilador por el eje.',
        'arranca': 'Arranque: el ventilador empieza parado y va cogiendo velocidad.',
        'despiece': 'Las piezas se separan a lo largo del eje.',
        'de_cerca': 'Primer plano de los alabes del compresor girando.',
        'gira': 'La camara da media vuelta alrededor del motor abierto.',
        'lejos': 'La camara se aleja con el motor en marcha.',
    }
    PIEZAS = {
        'ventilador': 'el ventilador de delante (mueve casi todo el aire)',
        'compresor': 'el compresor (aprieta el aire)',
        'camara_comb': 'la camara de combustion (donde arde el combustible)',
        'turbina': 'la turbina (la mueve el gas caliente)',
        'eje_motor': 'el eje que une turbina, compresor y ventilador',
        'tobera': 'la tobera de salida',
        'gondola': 'la carcasa exterior (gondola)',
        'nucleo': 'la carcasa del nucleo',
    }
    CENTRO = (0, 0, 0)
    TAM = 2.4
    ALEJA = 1.25

    def construir(self, opc):
        M = self.M
        self.carcasa(tubo('gondola', 1.45, 1.36, 4.2, (-0.9, 0, 0), M['aluminio'], rot=(0, GX, 0)))
        self.carcasa(tubo('nucleo', 0.82, 0.76, 4.4, (0.8, 0, 0), M['acero_o'], rot=(0, GX, 0)))
        self.rotor = vacio('rotor', (0, 0, 0))
        eje = cil('eje_motor', 0.1, 6.2, (0.4, 0, 0), (0, GX, 0), M['acero'])
        eje.parent = self.rotor
        fan = helice('ventilador', 18, 0.32, 1.33, 0.42, 0.03, 0.75, M['acero'], afilar=1.3)
        fan.location = (-2.6, 0, 0)
        fan.parent = self.rotor
        nariz = cono('nariz', 0.34, 0.02, 0.6, (-2.95, 0, 0), (0, -GX, 0), M['acero_o'])
        nariz.parent = self.rotor
        etapas = []
        for k in range(6):
            r = lerp(0.72, 0.5, k / 5)
            e = helice('compresor' if k == 0 else f'compresor{k}', 22, 0.28, r, 0.16, 0.02, 0.9, M['aluminio'])
            e.location = (-1.6 + k * 0.28, 0, 0)
            e.parent = self.rotor
            etapas.append(e)
        tambor = cono('tambor', 0.27, 0.36, 1.6, (-0.85, 0, 0), (0, GX, 0), M['acero_o'])
        tambor.parent = self.rotor
        for k in range(3):
            tu = helice('turbina' if k == 0 else f'turbina{k}', 26, 0.36, 0.72, 0.18, 0.025, 0.65, M['laton'], fase=k)
            tu.location = (1.55 + k * 0.32, 0, 0)
            tu.parent = self.rotor
        # camara de combustion: anillo con llamas
        cc = tubo('camara_comb', 0.66, 0.42, 0.9, (0.75, 0, 0), M['acero_o'], rot=(0, GX, 0))
        self.carcasa(cc)
        self.llamas = []
        for k in range(10):
            a = 2 * math.pi * k / 10
            l = cono(f'llama{k}', 0.07, 0.01, 0.5, (0.85, 0.55 * math.cos(a), 0.55 * math.sin(a)), (0, GX, 0), M['fuego'])
            self.llamas.append(l)
        to = cono('tobera', 0.8, 0.5, 0.9, (3.3, 0, 0), (0, GX, 0), M['acero_o'])
        self.carcasa(tubo('tobera_ext', 0.84, 0.78, 0.2, (2.9, 0, 0), M['acero_o'], rot=(0, GX, 0)))
        cola = cono('cola', 0.34, 0.05, 0.9, (3.2, 0, 0), (0, GX, 0), M['acero_o'])
        self.carcasa(to)
        # aire: el que pasa por fuera del nucleo (azul claro) y el del nucleo (azul que se vuelve naranja)
        AIRE, CALIENTE = M['aire'], M['gas']
        self.fuera = [Flujo(f'aire_f{j}', [(-4.2, 0, 1.08 * s), (-2.3, 0, 1.08 * s), (1.2, 0, 1.0 * s), (3.0, 0, 1.2 * s)], 6, AIRE, 0.035)
                      for j, s in enumerate((1, -1))]
        self.dentro = [Flujo(f'aire_d{j}', [(-4.2, 0, 0.5 * s), (-1.7, 0, 0.55 * s), (0.4, 0, 0.42 * s)], 5, AIRE, 0.035)
                       for j, s in enumerate((1, -1))]
        self.chorro = [Flujo(f'chorro{j}', [(1.2, 0, 0.5 * s), (2.6, 0, 0.5 * s), (4.6, 0, 0.3 * s)], 5, CALIENTE, 0.06)
                       for j, s in enumerate((1, -1))]
        self.separa(self.rotor, (0, -0.0, 0))
        for o, d in ((fan, (-1.6, 0, 0)), (nariz, (-2.1, 0, 0)), (cc, (0, -1.4, 0)), (to, (1.5, 0, 0)), (cola, (1.8, 0, 0))):
            self.separa(o, d)
        for k, e in enumerate(etapas):
            self.separa(e, (-0.9 + k * 0.08, 0, 0))
        self.ang = 0.0

    def animar(self, a, p, t, f):
        vel = {'arranca': lerp(0, 9, suave(p)), 'general': 5, 'lejos': 5, 'despiece': 1.5}.get(a, 7)
        self.ang += vel / FPS
        self.rotor.rotation_euler = (self.ang, 0, 0)
        clave(self.rotor, 'rotation_euler', f)
        encendido = a not in ('general', 'lejos', 'despiece', 'arranca') or p > 0.6
        for k, l in enumerate(self.llamas):
            s = (0.8 + 0.3 * math.sin(t * 23 + k * 1.7)) if encendido else 0.01
            l.scale = (s, s, s)
            clave(l, 'scale', f)
        ver = a in ('funciona', 'compresor', 'combustion', 'turbina', 'ventilador', 'por_dentro', 'de_cerca', 'gira')
        for fl in self.fuera:
            fl.mover(t, f, 0.35, ver)
        for fl in self.dentro:
            fl.mover(t, f, 0.45, ver)
        for fl in self.chorro:
            fl.mover(t, f, 0.7, ver and encendido)

    def plano(self, a, p, q, t):
        if a in ('general', 'por_dentro', 'funciona'):
            d = {'general': (-6.5, -7.5, 2.6), 'por_dentro': (-4.5, -7.5, 2.0), 'funciona': (-2.5, -8.0, 1.6)}[a]
            return lerp(V(*d), V(*d) * 0.92, q), V(0.2, 0, 0), 32
        if a == 'ventilador':
            return lerp(V(-7.5, -2.2, 0.6), V(-6.2, -1.8, 0.4), q), V(-2.6, 0, 0), 40
        if a == 'compresor':
            return lerp(V(-1.6, -3.4, 0.9), V(-1.0, -3.0, 0.7), q), V(-1.0, 0, 0), 40
        if a == 'combustion':
            return lerp(V(0.4, -3.2, 1.0), V(0.7, -2.7, 0.8), q), V(0.8, 0, 0), 40
        if a == 'turbina':
            return lerp(V(2.6, -3.2, 1.0), V(2.3, -2.8, 0.8), q), V(1.9, 0, 0), 40
        if a == 'de_cerca':
            return lerp(V(-1.2, -1.9, 0.5), V(-1.1, -1.6, 0.4), q), V(-1.2, 0, 0.3), 45
        if a == 'despiece':
            return lerp(V(-3.0, -10, 3.0), V(-3.4, -11.5, 3.4), q), V(0, 0, 0), 32
        return None
