"""Aerogenerador (molino de viento de luz) con la gondola en corte: palas, eje lento, multiplicadora, eje rapido y generador."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, tubo, helice, cono, rueda_dentada, Flujo

ZG = 8.4          # altura del eje
GY = math.pi / 2


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El aerogenerador entero, alto, con las palas girando.',
        'por_dentro': 'La gondola de arriba se abre por delante: eje, multiplicadora y generador.',
        'funciona': 'El viento mueve las palas, el eje lento entra en la multiplicadora y el generador gira deprisa.',
        'multiplicadora': 'Primer plano de los engranajes: la rueda grande lenta mueve la pequena rapida.',
        'generador': 'El generador girando y la corriente (amarilla) que baja por la torre.',
        'palas': 'Tormenta: las palas giran sobre si mismas para frenar y el rotor se para.',
        'orienta': 'La gondola gira sobre la torre para ponerse de cara al viento.',
        'despiece': 'Gondola, buje, palas, multiplicadora y generador se separan.',
        'de_cerca': 'Primer plano del buje y la raiz de las palas.',
        'gira': 'La camara da media vuelta alrededor de la gondola abierta.',
        'bajo': 'Desde el suelo: la torre y las palas enormes.',
        'lejos': 'La camara se aleja: el molino en el campo.',
    }
    PIEZAS = {
        'palas_eolica': 'las palas (el viento las empuja)',
        'buje': 'el buje (donde se sujetan las palas)',
        'eje_lento': 'el eje lento (gira como las palas)',
        'multiplicadora': 'la multiplicadora (engranajes que suben las vueltas)',
        'eje_rapido': 'el eje rapido',
        'generador': 'el generador (convierte el giro en electricidad)',
        'gondola': 'la gondola (la caja de arriba)',
        'torre': 'la torre',
    }
    CENTRO = (0, 0.7, ZG)
    TAM = 1.7
    FONDO = True

    def construir(self, opc):
        M = self.M
        cono('torre', 0.5, 0.28, ZG - 0.4, (0, 0.6, (ZG - 0.4) / 2), (0, 0, 0), M['blanco'])
        caja('suelo_eolico', -30, 30, -30, 30, -0.1, 0, mat('hierba', (0.2, 0.45, 0.15), 0, 0.9))
        self.cabeza = vacio('cabeza', (0, 0.6, 0))           # todo lo de arriba gira sobre la torre
        g = caja_hueca('gondola', -0.6, 0.6, -0.8, 2.6, ZG - 0.55, ZG + 0.6, 0.06, M['blanco'])
        self.carcasa(g)
        g.parent = self.cabeza
        self.rotor = vacio('rotor_eolico', (0, -1.25, ZG))
        self.rotor.parent = self.cabeza
        bu = cono('buje', 0.45, 0.08, 0.8, (0, -0.2, 0), (GY, 0, 0), M['blanco'])
        bu.parent = self.rotor
        self.palas = []
        for k in range(3):
            piv = vacio(f'raiz{k}', (0, 0, 0))
            piv.rotation_euler = (0, 2 * math.pi * k / 3, 0)
            piv.parent = self.rotor
            pa = helice('palas_eolica' if k == 0 else f'pala{k}', 1, 0.35, 4.6, 0.7, 0.1, 0.0, M['blanco'], eje='Y', afilar=0.3)
            pa.parent = piv
            self.palas.append(pa)
        lento = vacio('lento', (0, -0.4, ZG))
        lento.parent = self.cabeza
        cil('eje_lento', 0.12, 1.3, (0, 0.6, 0), (GY, 0, 0), M['acero']).parent = lento
        rg = rueda_dentada('multiplicadora', 0.42, 28, 0.16, M['laton'], eje='Y')
        rg.location = (0, 1.2, 0)
        rg.parent = lento
        rapido = vacio('rapido', (0, 0.8, ZG + 0.56))
        rapido.parent = self.cabeza
        rp = rueda_dentada('pinon_rapido', 0.16, 11, 0.16, M['acero_o'], eje='Y')
        rp.location = (0, 0, 0)
        rp.parent = rapido
        cil('eje_rapido', 0.06, 1.4, (0, 0.8, 0), (GY, 0, 0), M['acero']).parent = rapido
        rot = cil('rotor_gen', 0.26, 0.6, (0, 0.6, 0), (GY, 0, 0), M['cobre'])
        rot.parent = rapido
        gen = tubo('generador', 0.38, 0.3, 0.8, (0, 1.4 + 0.6, ZG + 0.56), M['acero_o'], rot=(GY, 0, 0))
        self.carcasa(gen)
        gen.parent = self.cabeza
        gen.location = (0, 1.4, ZG + 0.56)
        self.lento, self.rapido = lento, rapido
        LUZ = mat('corriente', (1, 0.8, 0.1), 0, 0.3, (1, 0.75, 0.1), 0.9)
        self.cable = Flujo('chispa_cable', [(0, 1.8, ZG + 0.2), (0, 0.6, ZG - 0.6), (0, 0.6, 0.2)], 10, LUZ, 0.06)
        self.viento = [Flujo(f'viento{j}', [(x, -6, z), (x, 4, z)], 3, self.M['aire'], 0.05) for j, (x, z) in
                       enumerate([(-2.5, ZG + 1.8), (2.4, ZG - 1.2), (-1.2, ZG - 2.8), (1.6, ZG + 3.0)])]
        for o, d in ((self.rotor, (0, -1.6, 0)), (g, (0, 0, 1.6)), (gen, (0, 1.2, 0.5)), (rg, (0, 0, -0.9))):
            self.separa(o, d)
        for pa in self.palas:
            self.separa(pa, (0, 0, 1.2))
        self.ang = self.w = 0.0

    def animar(self, a, p, t, f):
        objetivo = 0.0 if a == 'palas' and p > 0.35 else 1.2
        self.w += (objetivo - self.w) * 0.04
        self.ang += self.w / FPS
        self.rotor.rotation_euler = (0, self.ang, 0)
        self.lento.rotation_euler = (0, self.ang, 0)
        self.rapido.rotation_euler = (0, -self.ang * 0.42 / 0.16, 0)
        for o in (self.rotor, self.lento, self.rapido):
            clave(o, 'rotation_euler', f)
        paso = 1.35 * suave(p * 1.6) if a == 'palas' else 0.0
        for pa in self.palas:
            pa.rotation_euler = (0, 0, paso)
            clave(pa, 'rotation_euler', f)
        yaw = lerp(-0.9, 0, suave(p * 1.3)) if a == 'orienta' else 0.0
        self.cabeza.rotation_euler = (0, 0, yaw)
        clave(self.cabeza, 'rotation_euler', f)
        self.cable.mover(t, f, 0.5, a in ('generador', 'funciona'))
        for v in self.viento:
            v.mover(t, f, 0.6, a in ('funciona', 'general', 'orienta', 'palas', 'bajo'))

    def plano(self, a, p, q, t):
        if a == 'general':
            return lerp(V(-9, -17, 7.5), V(-8, -15.5, 7.2), q), V(0, 0, 6.0), 35
        if a == 'lejos':
            return lerp(V(-8, -15, 7), V(-22, -45, 9), q), V(0, 0, 5.5), 35
        if a == 'bajo':
            return lerp(V(-2.5, -5.5, 0.8), V(-2.2, -5.0, 0.7), q), V(0, 0, 8.0), 24
        if a == 'palas':
            return lerp(V(-5, -11, 9.5), V(-4.5, -10, 9.2), q), V(0, -1, ZG), 35
        if a == 'orienta':
            return lerp(V(-1, -7, 12.5), V(-1, -6.5, 12), q), V(0, 0.6, ZG), 35
        if a == 'despiece':
            return lerp(V(-5.0, -8.5, ZG + 2.4), V(-5.6, -9.5, ZG + 2.8), q), V(0, 0.4, ZG + 0.4), 40
        if a == 'multiplicadora':
            return lerp(V(-1.5, -1.2, ZG + 1.0), V(-1.2, -0.9, ZG + 0.8), q), V(0, 0.9, ZG + 0.2), 40
        if a == 'generador':
            return lerp(V(-2.0, -1.5, ZG + 1.4), V(-1.7, -1.2, ZG + 1.1), q), V(0, 1.4, ZG + 0.2), 40
        return None
