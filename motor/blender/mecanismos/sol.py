"""El Sol de cerca: bola de plasma que hierve, manchas solares, llamaradas en arco y la Tierra diminuta para comparar."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El Sol entero ardiendo sobre el negro del espacio.',
        'de_cerca': 'Rozando la superficie: el plasma hirviendo.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'Se aleja: el Sol es una estrella mas.',
        'llamarada': 'Un arco de fuego sale de la superficie y vuelve a entrar.',
        'manchas': 'Aparecen manchas oscuras en la superficie.',
        'tierra': 'La Tierra, diminuta, pasa delante del Sol (para comparar tamanos).',
        'apaga': 'El Sol se va apagando y se vuelve rojo oscuro.',
        'gigante': 'El Sol se hincha hasta llenar toda la pantalla (gigante roja).',
    }
    TAM = 3.0
    GIRO = 0.04
    FONDO = False

    def construir(self, opc):
        random.seed(2)
        estrellas()
        self.SOL = ruido('plasma', (0.85, 0.12, 0.0), (1, 0.5, 0.06), 6, 0, 0.6, (1, 0.5, 0.1), 0.7, bultos=0.6, emis_ruido=True)
        self.bola = esfera('sol', 2.5, (0, 0, 0), self.SOL, 96)
        self.bola.parent = self.piv
        self.halo = esfera('corona', 2.75, (0, 0, 0), mat('corona', (1, 0.45, 0.1), 0, 0.5, (1, 0.4, 0.08), 0.8, alfa=0.12), 64)
        self.halo.parent = self.piv
        MANCHA = mat('mancha', (0.05, 0.02, 0.0), 0, 0.8)
        self.manchas = []
        for k in range(6):
            d = V(random.uniform(-0.5, 0.5), -1, random.uniform(-0.5, 0.5)).normalized()
            m = esfera('mancha', 0.18, d * 2.47, MANCHA, 16)
            m.scale = (1, 0.2, 1)
            m.rotation_euler = d.to_track_quat('Y', 'Z').to_euler()
            m.parent = self.piv
            self.manchas.append(m)
        self.LLAMA = mat('llama', (1, 0.5, 0.1), 0, 0.5, (1, 0.5, 0.1), 0)
        pts = [(2.0 * math.cos(a), -0.6, 2.0 * math.sin(a) + 1.0 * math.sin((a - 0.3) / 0.9 * math.pi) + 0.3) for a in [0.3 + 0.09 * k for k in range(11)]]
        self.arco = curva('llamarada', pts, 0.12, self.LLAMA)
        self.arco.data.bevel_factor_mapping_end = 'SPLINE'
        self.tierra = esfera('tierra', 0.05, (0, 0, -60), ruido('tierra', (0.05, 0.2, 0.6), (0.2, 0.45, 0.2), 4, 0, 0.5), 32)
        luz('relleno', 'POINT', (0, -6, 2), 300, (1, 0.8, 0.6))   # flojo: con mas, el plasma sale palido

    def animar(self, a, p, t, f):
        q = suave(p)
        col = (1, 0.5, 0.1)
        fz = 0.7                                       # por debajo de 1: AgX lo deja naranja y no lo quema a blanco
        if a == 'apaga':
            col, fz = (lerp(1, 0.6, q), lerp(0.5, 0.08, q), lerp(0.1, 0.02, q)), lerp(0.7, 0.12, q)
        brillo(self.SOL, col, fz, f)
        k = lerp(1, 3, q) if a == 'gigante' else 1.0
        self.piv.scale = (k, k, k)
        clave(self.piv, 'scale', f)
        for i, m in enumerate(self.manchas):
            s = suave(q * 2 - i * 0.2) if a == 'manchas' else 0.0
            m.scale = (s, 0.2 * s, s)
            clave(m, 'scale', f)
        self.arco.data.bevel_factor_end = math.sin(math.pi * q) if a == 'llamarada' else 0.0
        self.arco.data.keyframe_insert('bevel_factor_end', frame=f)
        brillo(self.LLAMA, (1, 0.5, 0.1), 25 if a == 'llamarada' else 0, f)
        self.tierra.location = (lerp(-2.2, 2.2, q), -4.0, 0.3) if a == 'tierra' else (0, 0, -60)
        clave(self.tierra, 'location', f)

    def plano(self, a, p, q, t):
        if a == 'general':
            return lerp(V(-1.5, -13, 1.5), V(-1, -12, 1), q), V(0, 0, 0), 40
        if a == 'de_cerca':
            return lerp(V(2.4, -2.2, 0.6), V(2.0, -2.4, 0.4), q), V(0.8, 0, 0.6), 30
        if a == 'llamarada':
            return lerp(V(4, -8, 2.5), V(3.5, -7.5, 2.2), q), V(1.4, -0.6, 2.0), 35
        if a == 'tierra':
            return V(0, -5.5, 0.4), V(0, 0, 0.2), 50
        if a == 'gigante':
            return V(0, -14, 1), V(0, 0, 0), 40
        return None
