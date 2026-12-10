"""Submarino en corte: para bajar abre las valvulas y los tanques de lastre se llenan de agua (pesa mas que el agua que
desplaza); para subir, el aire comprimido de las botellas empuja ese agua fuera y vuelve a flotar."""
import math, bpy
from comun import *
from mecanismos._maqueta import Maqueta, helice, Flujo

SUP = 2.6                  # superficie del mar
TANQUES = (-2.2, 2.0)      # x de los dos tanques


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El submarino flotando en la superficie.',
        'por_dentro': 'El casco se abre: tanques de lastre, botellas de aire y motor.',
        'funciona': 'Se llenan los tanques y baja; sale el agua con aire y sube.',
        'sumerge': 'Se abren las valvulas, entra agua en los tanques y se hunde.',
        'emerge': 'El aire comprimido vacia los tanques y sube.',
        'tanques': 'Primer plano de un tanque llenandose.',
        'timones': 'Los timones de profundidad se inclinan para bajar de morro.',
        'despiece': 'Casco, tanques, botellas y helice se separan.',
        'de_cerca': 'Primer plano de la helice.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'casco': 'el casco',
        'tanque_lastre0': 'el tanque de lastre',
        'agua_tanque0': 'el agua de lastre',
        'botella_aire0': 'la botella de aire comprimido',
        'helice_sub': 'la helice',
        'timon_p': 'el timon de profundidad',
        'vela_sub': 'la torreta',
    }
    CENTRO = (0, 0, 1.2)
    TAM = 4.6

    def construir(self, opc):
        M = self.M
        GR = mat('gris_sub', (0.2, 0.22, 0.25), 0.4, 0.45)
        self.sub = vacio('sub_piv', (0, 0, SUP))
        cas = esfera('casco', 1.0, (0, 0, 0), GR, 64)
        restar(cas, [esfera('hueco_sub', 0.94, (0, 0, 0), None, 64)])
        cas.scale = (4.0, 1.0, 1.0)
        self.carcasa(cas)
        vela = self.carcasa(caja('vela_sub', -0.9, 0.3, -0.25, 0.25, 0.7, 1.7, GR))
        self.niveles = []
        for k, x in enumerate(TANQUES):
            t = caja(f'tanque_lastre{k}', x - 0.6, x + 0.6, -0.02, 0.6, -0.7, 0.4, mat(f'tq{k}', (0.6, 0.62, 0.65), 0.3, 0.4, alfa=0.35))
            a = caja(f'agua_tanque{k}', x - 0.57, x + 0.57, 0.0, 0.57, 0, 1, M['agua'])
            a.location = (0, 0, -0.68)
            self.niveles.append(a)
            cil(f'botella_aire{k}', 0.14, 0.9, (0, 0, 0), (0, math.pi / 2, 0), M['verde']).location = (x + (1.0 if k == 0 else -1.0), 0.3, -0.4)
        cil('motor_sub', 0.35, 0.9, (0, 0, 0), (0, math.pi / 2, 0), M['acero_o']).location = (3.0, 0.2, 0)
        self.hel = helice('helice_sub', 5, 0.08, 0.55, 0.22, 0.03, 0.6, M['laton'], 'X')
        self.hel.location = (4.15, 0, 0)
        self.tim = []
        for x, n in ((-2.6, 'timon_p'), (3.3, 'timon_p2')):
            piv = vacio(f'{n}_piv', (x, 0, 0))
            caja(n, -0.3, 0.3, -1.6, 1.6, -0.03, 0.03, GR).parent = piv
            self.tim.append(piv)
        objs = [cas, vela, self.hel] + self.niveles + self.tim + [bpy.data.objects[n] for n in ('tanque_lastre0', 'tanque_lastre1', 'botella_aire0', 'botella_aire1', 'motor_sub')]
        for o in objs:
            o.parent = self.sub
        caja('mar', -14, 14, -8, 8, -3.0, SUP, mat('mar', (0.05, 0.3, 0.5), 0, 0.1, alfa=0.25))
        caja('fondo_mar', -14, 14, -8, 8, -3.2, -3.0, mat('arena_sub', (0.6, 0.55, 0.4), 0, 0.9))
        self.burbujas = [Flujo(f'burbuja{k}_', [(x, 0.3, 0.6), (x, 0.3, 4.0)], 5, mat('burb', (0.85, 0.95, 1.0), 0, 0.1, alfa=0.6), 0.08) for k, x in enumerate(TANQUES)]
        for b in self.burbujas:
            for o in b.bolas:
                o.parent = self.sub
        for o, d in ((cas, (0, 1.8, 0)), (vela, (0, 0, 1.2)), (self.hel, (1.2, 0, 0)), (self.niveles[0], (0, -0.8, 0)), (self.niveles[1], (0, -0.8, 0))):
            self.separa(o, d)

    def estado(self, a, p):
        """(lleno 0..1, profundidad, timon, burbujas)"""
        if a == 'funciona':
            if p < 0.5:
                k = suave(p * 2.2)
                return k, -2.2 * suave((p - 0.15) * 2.8), -0.3 * k, False
            k = 1 - suave((p - 0.5) * 2.5)
            return k, -2.2 * k, 0.25 * (1 - k), p < 0.85
        if a in ('sumerge', 'tanques'):
            k = suave(p * 1.3)
            return k, -2.2 * suave((p - 0.3) * 1.6) if a == 'sumerge' else 0.0, -0.3 * k, False
        if a == 'emerge':
            k = 1 - suave(p * 1.3)
            return k, -2.2 * (1 - suave((p - 0.2) * 1.4)), 0.25, p < 0.7
        if a == 'timones':
            return 0.5, -1.0, -0.35 * math.sin(p * math.pi), False
        if a in ('por_dentro', 'de_cerca'):
            return 0.5, 0.0, 0.0, False
        return 0.0, 0.0, 0.0, False

    def animar(self, a, p, t, f):
        lleno, z, tim, burb = self.estado(a, p)
        self.sub.location = (0, 0, SUP - 0.55 + z)
        self.sub.rotation_euler = (0, -tim * 0.25, 0)
        clave(self.sub, 'location', f)
        clave(self.sub, 'rotation_euler', f)
        for a_ in self.niveles:
            a_.scale = (1, 1, max(0.02, 1.05 * lleno))
            clave(a_, 'scale', f)
        for piv in self.tim:
            piv.rotation_euler = (0, tim, 0)
            clave(piv, 'rotation_euler', f)
        self.hel.rotation_euler = (t * 6 if a not in ('general', 'lejos', 'despiece') else 0, 0, 0)
        clave(self.hel, 'rotation_euler', f)
        for b in self.burbujas:
            b.mover(t, f, 0.6, burb)

    def plano(self, a, p, q, t):
        z = SUP - 0.55 + self.estado(a, p)[1]
        if a == 'tanques':
            return lerp(V(-1.0, -4.2, z + 1.0), V(-1.2, -3.8, z + 0.9), q), V(TANQUES[0], 0, z), 45
        if a == 'de_cerca':
            return lerp(V(5.6, -3.0, z + 1.0), V(5.2, -2.6, z + 0.8), q), V(4.1, 0, z), 45
        if a in ('funciona', 'sumerge', 'emerge', 'timones'):
            return lerp(V(-2.0, -12.0, 2.0), V(-1.6, -11.0, 1.6), q), V(0, 0, 0.8), 45
        return None
