"""Lavadora de carga frontal en corte: tambor con agujeros, ropa que da vueltas, agua, motor con correa y bomba de desague."""
import math, random
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, tubo, Flujo, girar_alrededor, muelle, anillo

GY = math.pi / 2
ZT = 1.9           # altura del eje del tambor


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La lavadora cerrada con su puerta redonda.',
        'por_dentro': 'Se abre por delante: el tambor con la ropa dentro.',
        'lava': 'El tambor gira despacio y las palas suben la ropa, que cae en el agua.',
        'centrifuga': 'Centrifugado: el tambor gira a toda velocidad y la ropa se pega a la pared.',
        'llena': 'Entra agua por arriba y sube el nivel dentro del tambor.',
        'desagua': 'La bomba saca el agua por la manguera y el nivel baja.',
        'motor': 'Primer plano del motor y la correa que mueve la polea grande.',
        'funciona': 'Un lavado entero en pocos segundos: llenar, lavar, desaguar y centrifugar.',
        'despiece': 'Carcasa, tambor, motor y bomba se separan.',
        'de_cerca': 'Primer plano de la ropa dando vueltas.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'tambor': 'el tambor con agujeros (gira con la ropa)',
        'cuba': 'la cuba (no gira, guarda el agua)',
        'pala': 'una pala del tambor (sube la ropa)',
        'motor_lav': 'el motor',
        'correa': 'la correa',
        'polea': 'la polea grande del tambor',
        'bomba': 'la bomba de desague',
        'muelle_lav': 'un muelle que cuelga la cuba',
        'agua_lav': 'el agua',
    }
    CENTRO = (0, 0, 1.8)
    ALEJA = 1.4
    TAM = 2.0

    def construir(self, opc):
        M = self.M
        self.carcasa(caja_hueca('carcasa_lav', -1.5, 1.5, -1.4, 1.4, 0, 3.7, 0.06, M['blanco']))
        # frente (solo se ve cerrada): ojo de buey y panel de mandos
        self.carcasa(anillo('puerta_l', 0.95, 0.12, (0, -1.45, ZT), M['aluminio'], (math.pi / 2, 0, 0)))
        ojo = self.carcasa(cil('ojo_buey', 0.85, 0.04, (0, 0, 0), (math.pi / 2, 0, 0), mat('cristal_l', (0.2, 0.25, 0.3), 0, 0.05, alfa=0.7)))
        ojo.location = (0, -1.43, ZT)
        self.carcasa(caja('panel_l', -1.5, 1.5, -1.46, -1.39, 3.15, 3.7, M['plastico']))
        mando = self.carcasa(cil('mando_l', 0.18, 0.1, (0, 0, 0), (math.pi / 2, 0, 0), M['aluminio']))
        mando.location = (0.9, -1.5, 3.42)
        self.carcasa(tubo('cuba', 1.25, 1.18, 2.0, (0, 0.1, ZT), M['plastico'], rot=(GY, 0, 0), tapa=True))
        self.tambor = vacio('tambor_piv', (0, 0.1, ZT))
        ta = tubo('tambor', 1.1, 1.05, 1.8, (0, 0, 0), M['acero'], rot=(GY, 0, 0), tapa=True)
        restar(ta, [cil(f'agujero{k}', 0.05, 3, (0, 0, 0), (0, GY, k * math.pi / 9)) for k in range(9)])
        self.carcasa(ta)
        ta.parent = self.tambor
        for k in range(3):
            pa = caja('pala' if k == 0 else f'pala{k}', -0.1, 0.1, -0.85, 0.85, 0.85, 1.05, M['plastico'])
            girar_alrededor(pa, 'Y', k * 2 * math.pi / 3).parent = self.tambor
            self.carcasa(pa)
        po = cil('polea', 0.9, 0.08, (0, 1.05, 0), (GY, 0, 0), M['aluminio'])
        po.parent = self.tambor
        for k in range(3):
            r = caja(f'radio_p{k}', -0.06, 0.06, 1.0, 1.1, 0, 0.85, M['aluminio'])
            girar_alrededor(r, 'Y', k * 2 * math.pi / 3).parent = self.tambor
        self.motor = vacio('motor_piv', (0.6, 1.15, 0.45))
        cil('motor_lav', 0.3, 0.6, (0, -0.2, 0), (GY, 0, 0), M['acero_o']).parent = self.motor
        cil('polea_m', 0.12, 0.1, (0, 0.1, 0), (GY, 0, 0), M['aluminio']).parent = self.motor
        # correa: de la polea chica a la grande
        pts = [(0.6 + 0.12 * math.cos(a), 1.25, 0.45 + 0.12 * math.sin(a)) for a in [i * 0.4 for i in range(-4, 5)]]
        pts += [(0.9 * math.cos(a), 1.25, ZT + 0.9 * math.sin(a)) for a in [math.pi * 0.25 + i * 0.25 for i in range(15)]]
        pts.append(pts[0])
        curva('correa', pts, 0.025, M['goma'], liso_=False)
        for x in (-0.9, 0.9):
            mu = muelle('muelle_lav' if x < 0 else 'muelle_lav2', 0.08, 0.6, 6, 0.015, M['acero'])
            mu.location = (x, 0.1, ZT + 1.2)
        cil('bomba', 0.22, 0.35, (-0.8, -0.2, 0.3), (0, GY, 0), M['negro'])
        curva('manguera', [(-0.8, -0.2, 0.3), (-1.3, 0.6, 0.3), (-1.4, 1.5, 1.2), (-1.6, 1.7, 2.6)], 0.07, M['goma'])
        self.AGUA = M['agua']
        self.agua = cil('agua_lav', 1.03, 1.7, (0, 0.1, ZT), (GY, 0, 0), self.AGUA, 64)
        self.nivel = caja('nivel_corte', -3, 3, -3, 3, 0, 6)          # lo que hay por encima del nivel no es agua
        self.nivel.hide_render = True
        md = self.agua.modifiers.new('nivel', 'BOOLEAN')
        md.operation, md.object, md.solver = 'DIFFERENCE', self.nivel, 'EXACT'
        self.carcasa(self.agua)
        self.ropa = []
        random.seed(3)
        cols = [mat(f'ropa{k}', c, 0, 0.9) for k, c in enumerate([(0.8, 0.1, 0.1), (0.1, 0.3, 0.8), (0.9, 0.8, 0.1), (0.1, 0.6, 0.2), (0.9, 0.9, 0.9)])]
        for k in range(10):
            r = esfera(f'prenda{k}', 0.22, (0, 0, -60), cols[k % 5], 16)
            r.scale = (1.3, 0.8, 0.6)
            self.ropa.append((r, random.uniform(-0.7, 0.7), random.uniform(0, 2 * math.pi), random.uniform(0.75, 0.95)))
        self.entra = Flujo('agua_entra', [(0.3, 0.4, 3.6), (0.3, 0.2, 3.0), (0.3, 0.1, ZT + 0.6)], 6, M['aire'], 0.06)
        self.sale = Flujo('agua_sale', [(-0.8, -0.2, 0.3), (-1.3, 0.6, 0.3), (-1.4, 1.5, 1.2), (-1.6, 1.7, 2.6)], 6, M['aire'], 0.06)
        for o, d in ((self._carcasas[0], (0, 1.8, 0)), (self.tambor, (0, -2.0, 0.3)), (self.motor, (1.0, 0, -0.5))):
            self.separa(o, d)
        self.ang = 0.0

    def _fase(self, a, p):
        if a == 'funciona':
            return ['llena', 'lava', 'desagua', 'centrifuga'][min(3, int(p * 4))], (p * 4) % 1.0
        return a, p

    def animar(self, a, p, t, f):
        fase, u = self._fase(a, p)
        w = {'centrifuga': 14.0, 'lava': 1.6, 'llena': 0.5, 'desagua': 0.5}.get(fase, 1.2)
        self.ang += w / FPS
        self.tambor.rotation_euler = (0, self.ang, 0)
        clave(self.tambor, 'rotation_euler', f)
        self.motor.rotation_euler = (0, self.ang * 7, 0)
        clave(self.motor, 'rotation_euler', f)
        nivel = {'llena': lerp(0.0, 0.55, suave(u)), 'desagua': lerp(0.55, 0.0, suave(u)), 'centrifuga': 0.0}.get(fase, 0.55)
        self.nivel.location = (0, 0, ZT - 1.04 + max(0.001, nivel * 1.04) - 3)
        clave(self.nivel, 'location', f)
        for k, (r, y, a0, rad) in enumerate(self.ropa):
            if fase == 'centrifuga':
                ang = a0 + self.ang
                pos = V(0.95 * math.sin(ang), y, ZT + 0.95 * math.cos(ang))
            else:                                       # sube con la pala y cae
                c = (self.ang * 0.5 + a0) % (2 * math.pi)
                sube = min(1.0, c / 3.0)
                ang = math.pi + sube * 2.2
                rr = rad if c < 3.0 else rad * (1 - (c - 3.0) / 3.3)
                pos = V(rr * math.sin(ang), y, ZT + rr * math.cos(ang) - (0 if c < 3.0 else 0.3 * (c - 3.0)))
            r.location = pos
            r.rotation_euler = (t * 2 + k, t * 1.5 + a0, 0)
            clave(r, 'location', f)
            clave(r, 'rotation_euler', f)
        self.entra.mover(t, f, 0.8, fase == 'llena')
        self.sale.mover(t, f, 0.8, fase == 'desagua')

    def plano(self, a, p, q, t):
        if a == 'motor':
            return lerp(V(1.9, -3.0, 0.5), V(1.7, -2.6, 0.5), q), V(0.4, 1.1, 0.6), 40
        if a == 'de_cerca':
            return lerp(V(-0.8, -2.8, 2.6), V(-0.6, -2.4, 2.4), q), V(0, 0.2, ZT - 0.3), 45
        return None
