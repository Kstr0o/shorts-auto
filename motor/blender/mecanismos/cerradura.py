"""Cerradura de pernos (bombin) cortada por la mitad, la puerta de casa y un muro de llaves."""
import bpy, bmesh, math, random
from comun import *

PX = [-0.8, -0.4, 0.0, 0.4, 0.8]          # pernos
LK = [0.5, 0.38, 0.58, 0.44, 0.36]        # largo de cada perno de abajo
LD = 0.35                                  # perno de arriba
SUELO, CORTE = -0.2, 0.5                   # donde descansan, linea de corte
H_BUENA = [CORTE - l for l in LK]
H_MALA = [H_BUENA[0], H_BUENA[1], 0.14, H_BUENA[3], 0.02]   # uno de mas y uno de menos
TAPA_MUELLE = 1.5
PU = V(0, 100, 0)        # la puerta
MU = V(200, 0, 0)        # el muro de llaves
COL_LINEA = {'blanca': (1, 1, 1), 'roja': (1, 0.08, 0.05), 'verde': (0.15, 1, 0.3)}


def perfil(h, x):
    """Altura del borde de arriba de la hoja en x (coordenadas de la llave metida)."""
    if x < -1.15:
        return None
    v = min([hi + 1.1 * abs(x - xi) for hi, xi in zip(h, PX)] + [0.16])
    return min(v, -0.25 + (x + 1.15) * 1.6)   # punta en rampa


class Mecanismo:
    ACCIONES = {
        'puerta': 'La llave se acerca a la cerradura de una puerta de madera al atardecer (plano de apertura).',
        'puerta_cerca': 'Primer plano de los dientes de la llave y vuelve al plano de la puerta (cierre en bucle con "puerta").',
        'por_dentro': 'La camara gira y se ve la cerradura cortada: bombin, cinco pernos partidos y muelles.',
        'bloqueado': 'Sin llave, el bombin intenta girar y no puede: la linea de corte parpadea en rojo.',
        'entra_llave': 'Entra la llave buena y los pernos suben cada uno a su altura.',
        'gira': 'Con la llave buena, la linea de corte se pone verde y el bombin gira.',
        'llave_mala': 'Entra otra llave, un perno queda alto y otro bajo: tiembla y no gira (rojo).',
        'muchas_llaves': 'Muro de cientos de llaves distintas y la camara se aleja.',
    }

    # piezas a las que puede apuntar un rotulo "llamada" (nombre del objeto en Blender: que es)
    PIEZAS = {
        'tambor': 'el bombin (el cilindro que gira con la llave)',
        'cuerpo': 'la carcasa fija de la cerradura',
        'kp2': 'perno de abajo del medio (cada uno de largo distinto); kp0..kp4 de izquierda a derecha',
        'dp2': 'perno de arriba del medio (todos iguales); dp0..dp4',
        'mu2': 'muelle del medio (empuja los pernos hacia abajo); mu0..mu4',
        'linea': 'la linea de corte entre bombin y carcasa',
        'buena': 'la llave buena',
        'mala': 'la llave mala (cabeza roja)',
    }

    def __init__(self, opc):
        mundo()
        self.LATON = mat('laton', (0.83, 0.58, 0.22), 1, 0.25)
        self.LATON_C = mat('laton_claro', (0.95, 0.75, 0.38), 1, 0.18)
        self.ACERO = mat('acero', (0.78, 0.8, 0.84), 1, 0.2)
        self.ACERO_O = mat('acero_oscuro', (0.36, 0.38, 0.43), 1, 0.38)
        self.MUELLE = mat('muelle', (0.7, 0.72, 0.76), 1, 0.15)
        self.ROJO = mat('rojo', (0.8, 0.08, 0.06), 0.3, 0.35)
        self._cerradura()
        self._puerta()
        self._muro()
        estudio((0, 0, 0.4))
        luz('farol_l', 'POINT', (1.9, PU.y - 0.4, 2.3), 120, (1, 0.65, 0.3))
        luz('cielo_p', 'AREA', (-3, PU.y - 6, 4), 500, (0.55, 0.65, 1.0), 6, (0.5, PU.y, 1))
        luz('sol_p', 'AREA', (5, PU.y - 4, 2), 450, (1, 0.6, 0.35), 3, (0.6, PU.y, 1))
        luz('m1', 'AREA', MU + V(-10, -25, 15), 40000, (1, 0.95, 0.9), 20, MU)
        luz('m2', 'AREA', MU + V(15, 10, 10), 30000, (0.3, 0.75, 1.0), 20, MU)

    # ---------- piezas ----------
    def _perno(self, nombre, largo, m, punta=False):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.085, radius2=0.085, depth=largo)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, largo / 2))  # origen abajo
        if punta:
            for v in bm.verts:
                if v.co.z < 0.001:
                    v.co.x *= 0.45
                    v.co.y *= 0.45
        return biselar(malla(nombre, bm, m), 0.012)

    def _muelle(self, nombre):
        cu = bpy.data.curves.new(nombre, 'CURVE')
        cu.dimensions = '3D'
        sp = cu.splines.new('POLY')
        n = 9 * 24
        sp.points.add(n - 1)
        for i in range(n):
            a = i / 24 * 2 * math.pi
            sp.points[i].co = (0.07 * math.cos(a), 0.07 * math.sin(a), -i / (n - 1), 1)   # de 0 a -1: origen arriba
        cu.bevel_depth = 0.012
        cu.bevel_resolution = 3
        o = enlazar(bpy.data.objects.new(nombre, cu))
        o.data.materials.append(self.MUELLE)
        return o

    def _llave(self, nombre, h, m_hoja, m_cabeza):
        xs = [-1.15 + i * 0.01 for i in range(int((1.45 + 1.15) / 0.01) + 1)]
        poly = [(-1.15, -0.25)] + [(x, max(perfil(h, x), -0.22)) for x in xs] + [(1.45, -0.25)]
        hoja = biselar(extruir(nombre, poly, 0.11, m_hoja), 0.008, 2)
        caja(nombre + '_surco', -1.0, 1.4, -0.075, -0.045, -0.17, -0.11, self.ACERO_O).parent = hoja
        hombro = biselar(caja(nombre + '_hombro', 1.4, 1.62, -0.08, 0.08, -0.32, 0.3, m_cabeza), 0.03)
        hombro.parent = hoja
        bpy.ops.mesh.primitive_torus_add(major_radius=0.48, minor_radius=0.14, location=(2.1, 0, 0), rotation=(math.radians(90), 0, 0))
        aro = liso(poner(bpy.context.object, m_cabeza))
        aro.parent = hoja
        return hoja

    def _cerradura(self):
        self.rotor = vacio('rotor')
        tambor = cil('tambor', 0.5, 2.5, (0, 0, 0), (0, math.radians(90), 0), self.LATON, 96)
        cs = [caja('c', -2, 2, -1, 0.1, -1, 1), caja('c', -1.35, 1.4, -0.2, 0.22, -0.3, 0.2)]
        restar(tambor, cs + [cil('c', 0.1, 1.0, (x, 0.1, 0.25)) for x in PX])
        biselar(tambor, 0.01).parent = self.rotor
        cuerpo = caja('cuerpo', -1.35, 1.35, 0.1, 0.75, -0.75, 1.7, self.ACERO_O)
        restar(cuerpo, [cil('c', 0.505, 3, (0, 0, 0), (0, math.radians(90), 0))] + [cil('c', 0.1, 1.4, (x, 0.1, 1.05)) for x in PX])
        biselar(cuerpo, 0.03)
        self.LINEA = mat('linea', (1, 1, 1), 0, 0.5, (1, 1, 1), 0.0)
        caja('linea', -1.36, 1.36, 0.07, 0.09, CORTE - 0.022, CORTE + 0.022, self.LINEA)
        self.kp = [self._perno(f'kp{i}', LK[i], self.LATON_C, True) for i in range(5)]
        self.dp = [self._perno(f'dp{i}', LD, self.ACERO) for i in range(5)]
        self.mu = [self._muelle(f'mu{i}') for i in range(5)]
        for i, x in enumerate(PX):
            self.kp[i].parent = self.rotor
            self.kp[i].location = (x, 0, SUELO)
            self.mu[i].location = (x, 0, TAPA_MUELLE)
        self.buena = self._llave('buena', H_BUENA, self.LATON, self.LATON)
        self.mala = self._llave('mala', H_MALA, self.ACERO, self.ROJO)
        for k in (self.buena, self.mala):
            k.parent = self.rotor

    def _puerta(self):
        MADERA = mat('madera', (0.13, 0.045, 0.02), 0, 0.4)
        caja('pared', -6, 6, PU.y + 0.1, PU.y + 0.4, -1, 7, mat('pared', (0.78, 0.72, 0.62), 0, 0.85))
        caja('suelo', -6, 6, PU.y - 6, PU.y + 0.4, -1.1, -1, mat('suelo', (0.2, 0.18, 0.17), 0, 0.6))
        biselar(caja('puerta', -1.0, 1.0, PU.y - 0.05, PU.y + 0.1, -1, 3.2, MADERA), 0.02)
        for zz in (0.1, 1.9):
            caja('cuart', -0.75, 0.75, PU.y - 0.09, PU.y - 0.04, zz, zz + 1.0, MADERA)
        for xx in (-1.12, 1.12):
            caja('marco', xx - 0.1, xx + 0.1, PU.y - 0.12, PU.y + 0.12, -1, 3.35, MADERA)
        caja('marco_a', -1.22, 1.22, PU.y - 0.12, PU.y + 0.12, 3.2, 3.42, MADERA)
        L = V(0.65, PU.y - 0.06, 1.0)
        biselar(cil('escudo', 0.16, 0.05, L + V(0, -0.02, 0), (math.radians(90), 0, 0), self.LATON, 64), 0.01)
        cil('cara', 0.11, 0.05, L + V(0, -0.05, 0), (math.radians(90), 0, 0), self.LATON_C, 64)
        caja('ranura', L.x - 0.012, L.x + 0.012, L.y - 0.09, L.y - 0.07, L.z - 0.07, L.z + 0.05, self.ACERO_O)
        esfera('pomo', 0.11, L + V(0, -0.12, -0.45), self.LATON)
        cil('cuello', 0.05, 0.12, L + V(0, -0.07, -0.45), (math.radians(90), 0, 0), self.LATON)
        cil('farol', 0.12, 0.35, (1.9, PU.y - 0.15, 2.4), m=mat('farol', (1, 0.8, 0.5), 0, 0.3, (1, 0.7, 0.35), 25))
        self.llaveP = copia(self.buena)
        self.llaveP.scale = (0.17, 0.17, 0.17)
        self.llaveP.rotation_euler = (0, 0, math.radians(-90))
        self.LLAVE_A, self.LLAVE_B = V(1.15, PU.y - 1.0, 1.0), V(0.65, PU.y - 0.33, 1.0)
        self.CAM_A, self.MIRA_A = V(2.1, PU.y - 2.5, 1.35), V(0.85, PU.y - 0.4, 1.0)

    def _muro(self):
        random.seed(7)
        variantes = []
        for v in range(10):
            h = [random.choice([-0.1, -0.04, 0.02, 0.08, 0.14]) for _ in range(5)]
            mcab = [self.LATON, self.ACERO, self.ROJO, self.LATON_C][v % 4]
            variantes.append(self._llave(f'var{v}', h, [self.LATON, self.ACERO][v % 2], mcab))
        filas, cols = 34, 14
        self.copias = []
        for f in range(filas):
            for c in range(cols):
                o = copia(variantes[(f * 7 + c * 3) % 10], MU + V((c - cols / 2) * 3.9, random.uniform(-0.6, 0.6), (f - filas / 2) * 1.35))
                o.rotation_euler = (random.uniform(-0.25, 0.25), 0, random.uniform(-0.12, 0.12))
                self.copias.append((o, random.uniform(0, 6.28)))
        for v in variantes:
            v.location = (0, 1000, 0)   # las originales fuera de plano

    # ---------- animacion ----------
    def fotograma(self, b3d, p, t, f):
        a = b3d['accion']
        rot, off_b, off_m, linea, lens = 0.0, 9.0, 9.0, ('blanca', 0.4), 50
        q = suave(p)
        tiembla = lambda env: math.radians(5) * math.sin(t * 38) * env
        if a == 'puerta':
            llp = lerp(self.LLAVE_A, self.LLAVE_B, q)
            c, m = lerp(self.CAM_A, V(1.55, PU.y - 1.75, 1.2), q), lerp(self.MIRA_A, V(0.75, PU.y - 0.3, 1.0), q)
        elif a == 'puerta_cerca':
            llp = self.LLAVE_A
            c, m = lerp(self.LLAVE_A + V(1.1, -0.45, 0.22), self.CAM_A, q), lerp(self.LLAVE_A + V(0, 0.05, 0.02), self.MIRA_A, q)
        else:
            llp = self.LLAVE_A
        if a == 'por_dentro':
            ang, d = lerp(-0.75, -0.08, q), lerp(7.5, 8.6, q)
            c, m = V(math.sin(ang) * d, -math.cos(ang) * d, lerp(2.6, 0.9, q)), V(0, 0, lerp(0.7, 0.95, q))
        elif a == 'bloqueado':
            c, m = V(-0.3, -6.2, 1.0), V(0, 0, 0.95)
            rot = tiembla(math.sin(math.pi * min(1, p * 1.15)))
            linea = ('roja', 12 + 10 * abs(math.sin(t * 12)))
        elif a == 'entra_llave':
            off_b = lerp(3.2, 0.0, suave(p / 0.85))
            c, m = lerp(V(1.6, -8.0, 0.9), V(0.4, -7.2, 0.7), q), lerp(V(1.2, 0, 0.85), V(0.3, 0, 0.95), q)
        elif a == 'gira':
            off_b = 0.0
            linea = ('verde', 18.0 if p > 0.12 else 0.4)
            rot = math.radians(-75) * suave((p - 0.3) / 0.5)
            c, m = lerp(V(0.4, -7.2, 0.7), V(-2.4, -6.0, 1.9), q), V(0.2, 0, 0.9)
        elif a == 'llave_mala':
            off_m = lerp(3.2, 0.0, suave(p / 0.4))
            env = max(0.0, math.sin(math.pi * min(1, (p - 0.45) / 0.55))) if p > 0.45 else 0
            rot = tiembla(env)
            linea = ('roja', 12 + 10 * abs(math.sin(t * 12))) if p > 0.45 else linea
            c, m = lerp(V(0.9, -6.4, 0.6), V(0.0, -5.6, 0.55), q), V(0.3, 0, 0.9)
        elif a == 'muchas_llaves':
            c, m = MU + lerp(V(0.6, -4.5, 0.4), V(-2, -58, 6), q ** 1.3), MU + lerp(V(0.6, 0, 0.2), V(0, 0, 0), q)
            lens = lerp(50, 35, q)

        self.rotor.rotation_euler = (rot, 0, 0)
        clave(self.rotor, 'rotation_euler', f)
        mala = a == 'llave_mala'
        self.buena.location = (9.0 if mala else off_b, 0, 0)
        self.mala.location = (off_m if mala else 9.0, 0, 0)
        clave(self.buena, 'location', f)
        clave(self.mala, 'location', f)
        h, off = (H_MALA, off_m) if mala else (H_BUENA, off_b)
        for i in range(5):
            z = perfil(h, PX[i] - off)
            zb = SUELO if z is None else max(SUELO, z)
            self.kp[i].location.z = zb
            clave(self.kp[i], 'location', f)
            zd = zb + LK[i]     # el perno de arriba se queda en el cuerpo
            self.dp[i].location = (PX[i], 0, zd)
            clave(self.dp[i], 'location', f)
            self.mu[i].scale = (1, 1, TAPA_MUELLE - (zd + LD))
            clave(self.mu[i], 'scale', f)
        brillo(self.LINEA, COL_LINEA[linea[0]], linea[1], f)
        self.llaveP.location = llp
        clave(self.llaveP, 'location', f)
        for o, fase in self.copias:
            o.rotation_euler.x = 0.25 * math.sin(t * 1.3 + fase)
            clave(o, 'rotation_euler', f, 0)
        return c, m, lens
