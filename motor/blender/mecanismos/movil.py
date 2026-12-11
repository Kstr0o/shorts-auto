"""Telefono movil moderno: pantalla que se enciende con iconos de colores, notificaciones que caen, bateria baja y se rompe."""
import bpy, math, random
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El movil de pie, ligeramente girado, con la pantalla encendida.',
        'de_cerca': 'Primer plano de la pantalla.',
        'gira': 'La camara da media vuelta: se ve la parte de atras con las camaras.',
        'lejos': 'Se aleja.',
        'apagado': 'La pantalla negra, el movil apagado.',
        'enciende': 'La pantalla pasa de negro a encendida.',
        'notificaciones': 'Caen burbujas de notificacion que se apilan en la pantalla.',
        'bateria': 'La pantalla se pone roja (bateria baja) y parpadea.',
        'roto': 'La pantalla se agrieta.',
        'vibra': 'El movil tiembla (vibra) sobre si mismo.',
    }
    CENTRO = (0, 0, 0)
    TAM = 1.5
    GIRO = 0.0

    def construir(self, opc):
        random.seed(12)
        CARC = mat('carcasa', (0.12, 0.13, 0.16), 1, 0.25)
        self.PANT = mat('pantalla', (0.0, 0.0, 0.0), 0, 0.05, (0.2, 0.45, 0.95), 0)
        LENTE = mat('lente', (0.02, 0.02, 0.03), 0, 0.02)
        self.tel = vacio('movil')
        self.tel.parent = self.piv
        biselar(caja('cuerpo', -0.75, 0.75, -0.08, 0.08, -1.55, 1.55, CARC), 0.06, 4).parent = self.tel
        caja('pantalla', -0.7, 0.7, -0.085, -0.08, -1.5, 1.5, self.PANT).parent = self.tel
        for k in range(3):
            cam = cil('camara', 0.12, 0.06, (0, 0, 0), (math.pi / 2, 0, 0), LENTE, 32)
            cam.location = (-0.4 + (k % 2) * 0.28, 0.1, 1.2 - (k // 2) * 0.28)
            cam.parent = self.tel
        self.iconos = []
        cols = [(1, 0.3, 0.3), (0.3, 0.9, 0.4), (0.3, 0.6, 1), (1, 0.8, 0.2), (0.8, 0.4, 1), (1, 0.5, 0.2)]
        for i in range(12):
            m = mat(f'icono{i}', cols[i % 6], 0, 0.3, cols[i % 6], 0)
            ic = biselar(caja('icono', -0.12, 0.12, -0.1, -0.09, -0.12, 0.12, m), 0.03, 2)
            ic.location = (-0.42 + (i % 4) * 0.28, 0, 0.9 - (i // 4) * 0.34)
            ic.parent = self.tel
            self.iconos.append(m)
        self.notis = []
        for i in range(4):
            n = biselar(caja('noti', -0.62, 0.62, -0.11, -0.1, -0.13, 0.13, mat(f'noti{i}', (0.95, 0.95, 0.97), 0, 0.3, (0.9, 0.9, 1), 0.6)), 0.04, 2)
            n.parent = self.tel
            self.notis.append(n)
        self.GRIETA = mat('grieta', (0.9, 0.95, 1), 0, 0.2, (0.8, 0.9, 1), 0)
        self.grietas = []
        for k in range(7):
            pts = [(0.15, -0.095, -0.4)]
            ang = k * 0.9
            for j in range(1, 5):
                pts.append((0.15 + j * 0.2 * math.cos(ang) + random.uniform(-.05, .05), -0.095, -0.4 + j * 0.25 * math.sin(ang) + random.uniform(-.05, .05)))
            g = curva('grieta', pts, 0.006, self.GRIETA, liso_=False)
            g.parent = self.tel
            g.data.bevel_factor_mapping_end = 'SPLINE'
            self.grietas.append(g)

    def animar(self, a, p, t, f):
        q = suave(p)
        luz_p = {'apagado': 0, 'enciende': q, 'roto': 0.6}.get(a, 1.0)
        rojo = a == 'bateria'
        parp = 0.5 + 0.5 * math.sin(t * 8) if rojo else 1
        brillo(self.PANT, (1, 0.1, 0.05) if rojo else (0.2, 0.45, 0.95), 1.2 * luz_p * parp, f)
        for m in self.iconos:
            col = tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3]
            brillo(m, col, 2.5 * luz_p * (0 if rojo else 1), f)
        for i, n in enumerate(self.notis):
            if a == 'notificaciones':
                u = suave(q * 2.2 - i * 0.35)
                n.location = (0, 0, lerp(2.2, 1.15 - i * 0.32, u))
            else:
                n.location = (0, 0, -50)
            clave(n, 'location', f)
        for g in self.grietas:
            g.data.bevel_factor_end = suave(q * 3) if a == 'roto' else 0.0
            g.data.keyframe_insert('bevel_factor_end', frame=f)
        brillo(self.GRIETA, (0.8, 0.9, 1), 3 if a == 'roto' else 0, f)
        temb = (math.sin(t * 90) * 0.04, 0, 0) if a == 'vibra' else (0, 0, 0)
        self.tel.location = temb
        self.tel.rotation_euler = (0, 0, -0.35 if a != 'gira' else 0)
        clave(self.tel, 'location', f)
        clave(self.tel, 'rotation_euler', f)

    def plano(self, a, p, q, t):
        if a == 'gira':
            ang = lerp(0.3, math.pi - 0.3, q)
            return V(math.sin(ang) * 6, -math.cos(ang) * 6, 0.8), V(0, 0, 0), 50
        if a in ('notificaciones', 'roto', 'bateria', 'de_cerca'):
            return lerp(V(0.6, -4.2, 0.5), V(0.4, -3.6, 0.4), q), V(0, 0, 0.2), 50
        return None
