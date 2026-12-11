"""Celula animal por dentro: membrana de cristal, nucleo con nucleolo, mitocondrias que brillan y vesiculas.
Puede dividirse en dos."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'La celula entera, transparente, con todo lo de dentro.',
        'de_cerca': 'Primer plano del nucleo morado.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja y aparecen otras celulas alrededor (un tejido).',
        'mitocondria': 'Zoom a una mitocondria que se enciende (la energia de la celula).',
        'divide': 'La celula se estira y se separa en dos celulas iguales.',
        'nucleo': 'La camara entra hasta el nucleo, que late despacio.',
    }
    TAM = 2.0
    GIRO = 0.12

    def _celula(self, nombre, MEM, NUC, NUCL, MITO, VES):
        c = vacio(nombre)
        esfera(nombre + '_mem', 1.9, (0, 0, 0), MEM, 64).parent = c
        n = esfera(nombre + '_nuc', 0.6, (0.2, 0, 0.1), NUC, 48)
        n.parent = c
        esfera(nombre + '_nucl', 0.22, (0.3, -0.25, 0.2), NUCL, 24).parent = c
        mitos = []
        for k in range(7):
            d = V(random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.8, 0.8)).normalized() * random.uniform(0.95, 1.4)
            m = esfera('mito', 0.16, (0, 0, 0), MITO, 24)
            m.scale = (2.2, 1, 1)
            m.location = d
            m.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
            m.parent = c
            mitos.append(m)
        for k in range(14):
            d = V(random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)).normalized() * random.uniform(0.8, 1.6)
            esfera('ves', 0.07, d, VES, 12).parent = c
        return c, n, mitos

    def construir(self, opc):
        random.seed(4)
        MEM = mat('membrana', (0.7, 0.9, 1.0), 0, 0.1, (0.3, 0.6, 1), 0.15, alfa=0.22)
        NUC = ruido('nucleo', (0.35, 0.12, 0.55), (0.6, 0.3, 0.8), 6, 0, 0.35, bultos=0.3)
        NUCL = mat('nucleolo', (0.2, 0.05, 0.3), 0, 0.4)
        self.MITO = mat('mitocondria', (0.95, 0.45, 0.15), 0, 0.35, (1, 0.5, 0.1), 0.3)
        VES = mat('vesicula', (0.4, 0.9, 0.5), 0, 0.3, (0.3, 1, 0.4), 0.5)
        self.c1, self.nuc, self.mitos = self._celula('cel', MEM, NUC, NUCL, self.MITO, VES)
        self.c1.parent = self.piv
        self.mem = bpy.data.objects['cel_mem']
        self.c2, _, _ = self._celula('cel2', MEM, NUC, NUCL, self.MITO, VES)
        self.c2.parent = self.piv
        TEN = mat('tejido', (0.6, 0.8, 0.9), 0, 0.1, vidrio=0.8, alfa=0.3)
        self.otras = []
        for k in range(12):
            a = k / 12 * 2 * math.pi
            self.otras.append(esfera('otra', 1.8, (8 * math.cos(a), 5 + 6 * math.sin(a), random.uniform(-3, 3)), TEN, 32))

    def animar(self, a, p, t, f):
        q = suave(p)
        sep = q if a == 'divide' else 0.0
        self.c1.location = (-2.0 * sep, 0, 0)
        self.c2.location = (2.0 * sep, 0, 0)
        self.c2.hide_render = a != 'divide' or p < 0.02
        k = 1 - 0.25 * math.sin(math.pi * sep)
        for c in (self.c1, self.c2):
            c.scale = (1, k, k)
            clave(c, 'location', f)
            clave(c, 'scale', f)
        self.c2.keyframe_insert('hide_render', frame=f)
        self.mem.hide_render = a in ('de_cerca', 'mitocondria', 'nucleo')   # de cerca la membrana lo blanquea todo
        self.mem.keyframe_insert('hide_render', frame=f)
        for o in self.otras:                              # el tejido solo en los planos abiertos: en los cercanos tapa la camara
            o.hide_render = a not in ('general', 'gira', 'lejos')
            o.keyframe_insert('hide_render', frame=f)
        brillo(self.MITO, (1, 0.5, 0.1), 6 * q if a == 'mitocondria' else 0.3, f)
        late = 1 + (0.06 * math.sin(t * 4) if a == 'nucleo' else 0)
        self.nuc.scale = (late,) * 3
        clave(self.nuc, 'scale', f)

    def plano(self, a, p, q, t):
        if a == 'mitocondria':
            m = self.mitos[0].location
            return lerp(m + V(0.6, -3.4, 0.8), m + V(0.4, -2.6, 0.5), q), m, 60
        if a == 'de_cerca':
            return lerp(V(0.8, -3.6, 0.9), V(0.6, -3.0, 0.6), q), V(0.2, 0, 0.1), 60
        if a == 'nucleo':
            return lerp(V(0.5, -5.5, 0.8), V(0.3, -1.6, 0.2), q), V(0.2, 0, 0.1), 50
        if a == 'divide':
            return lerp(V(-1, -10, 2), V(-0.5, -11.5, 1.5), q), V(0, 0, 0), 50
        if a == 'lejos':
            return lerp(V(-1, -9, 1.5), V(-3, -26, 5), q), V(0, 3, 0), 50
        return None
