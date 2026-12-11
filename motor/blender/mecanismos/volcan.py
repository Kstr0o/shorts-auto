"""Volcan de roca con crater de lava: dormido, humea, entra en erupcion (bombas de lava y columna de humo) y la lava baja."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El volcan entero con el crater brillando un poco.',
        'de_cerca': 'Primer plano de la ladera de roca.',
        'gira': 'La camara da media vuelta alrededor de la montana.',
        'lejos': 'Se aleja: el volcan en medio del paisaje.',
        'arriba': 'Vista desde arriba del crater con la lava dentro.',
        'dormido': 'Apagado y frio, sin brillo ni humo.',
        'humea': 'Sale humo gris del crater, despacio.',
        'erupcion': 'Explota: bolas de lava salen disparadas, la luz naranja lo llena todo y sube la columna de humo.',
        'lava': 'Rios de lava bajan brillando por la ladera.',
    }
    CENTRO = (0, 0, 1.2)
    TAM = 3.0
    GIRO = 0.0

    def construir(self, opc):
        random.seed(9)
        ROCA = ruido('roca', (0.08, 0.06, 0.05), (0.25, 0.2, 0.17), 3, 0, 0.85, bultos=0.8)
        self.LAVA = mat('lava', (0.9, 0.25, 0.02), 0, 0.5, (1, 0.35, 0.05), 8)
        HUMO = mat('humo', (0.3, 0.29, 0.28), 0, 1.0, alfa=0.45)
        bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=4.0, radius2=0.8, depth=3.2, location=(0, 0, 1.6))
        v = bpy.context.object
        sub = v.modifiers.new('s', 'SUBSURF')
        sub.subdivision_type = 'SIMPLE'
        sub.levels = sub.render_levels = 5
        d = v.modifiers.new('d', 'DISPLACE')
        tx = bpy.data.textures.new('rocas', 'CLOUDS')
        tx.noise_scale = 0.5
        d.texture, d.strength = tx, 0.25
        poner(v, ROCA)
        cil('crater', 0.75, 0.1, (0, 0, 3.12), m=self.LAVA)
        caja('suelo', -40, 40, -40, 40, -0.2, 0, ROCA)
        self.luz_lava = luz('luz_lava', 'POINT', (0, 0, 3.6), 300, (1, 0.4, 0.1))
        self.luz_lava.data.shadow_soft_size = 0.8
        self.bombas = []
        for i in range(16):
            b = esfera('bomba', random.uniform(0.08, 0.18), (0, 0, -50), self.LAVA, 12)
            self.bombas.append((b, V(random.uniform(-1, 1), random.uniform(-1, 1), 0).normalized() * random.uniform(0.6, 1.6),
                                random.uniform(4, 7), random.uniform(0, 1)))
        self.humo = []
        for i in range(30):
            h = esfera('humo', 1.0, (0, 0, -50), HUMO, 16)
            self.humo.append((h, random.uniform(0, 1), random.uniform(-0.7, 0.7)))
        # rios de lava por la ladera
        self.rios = []
        for k in range(3):
            a = -1.9 + k * 0.5
            pts = [(0.8 * math.cos(a), 0.8 * math.sin(a), 3.1)]
            for j in range(1, 6):
                r = 0.8 + j * 0.62
                pts.append((r * math.cos(a + 0.1 * math.sin(j)), r * math.sin(a + 0.1 * math.sin(j)), 3.15 - j * 0.62 + 0.12))
            rio = curva('rio', pts, 0.07, self.LAVA)
            sw = rio.modifiers.new('pegar', 'SHRINKWRAP')
            sw.target, sw.offset = v, 0.02
            rio.data.bevel_factor_mapping_end = 'SPLINE'
            self.rios.append(rio)

    def animar(self, a, p, t, f):
        q = suave(p)
        fuerza = {'dormido': 0, 'erupcion': 25, 'lava': 12}.get(a, 6)
        brillo(self.LAVA, (1, 0.35, 0.05), fuerza, f)
        self.luz_lava.data.energy = {'dormido': 0, 'erupcion': 3000 + 1500 * math.sin(t * 20)}.get(a, 300)
        self.luz_lava.data.keyframe_insert('energy', frame=f)
        for b, d, v0, fase in self.bombas:
            if a == 'erupcion':
                u = (t * 0.7 + fase) % 1.0 * 1.6
                b.location = V(0, 0, 3.2) + d * u * 2 + V(0, 0, v0 * u - 4.9 * u * u * 0.5)
            else:
                b.location = (0, 0, -50)
            clave(b, 'location', f)
        for h, fase, x in self.humo:
            if a in ('humea', 'erupcion'):
                u = (t * (0.25 if a == 'humea' else 0.5) + fase) % 1.0
                h.location = (x + u * 0.8, 0.3 * x, 3.4 + u * (5 if a == 'humea' else 9))
                s = 0.3 + u * (1.2 if a == 'humea' else 2.2)
            else:
                h.location, s = (0, 0, -50), 0.1
            h.scale = (s, s, s)
            clave(h, 'location', f)
            clave(h, 'scale', f)
        for r in self.rios:
            r.data.bevel_factor_end = q if a == 'lava' else (1.0 if a == 'erupcion' else 0.0)
            r.data.keyframe_insert('bevel_factor_end', frame=f)

    def plano(self, a, p, q, t):
        if a == 'erupcion':
            return lerp(V(-5, -12, 2.5), V(-6, -15, 3.5), q), V(0, 0, 4.5), 40
        if a == 'lava':
            return lerp(V(4, -8, 4), V(3, -7, 3.2), q), V(0, -1.5, 1.8), 45
        if a == 'humea':
            return lerp(V(-4, -11, 3), V(-3, -10, 4), q), V(0, 0, 4.0), 45
        return None
