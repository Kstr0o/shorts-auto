"""Excavadora: orugas, torreta que gira, pluma, balancin y cazo movidos por tres cilindros hidraulicos que se estiran con aceite."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, rueda_dentada, girar_alrededor

P0 = (0.7, 1.7)        # pivote de la pluma (x, z) en la torreta
L1, L2 = 3.2, 2.2      # pluma y balancin


def u(a):
    return V(math.cos(a), 0, math.sin(a))


def nrm(a):
    return V(-math.sin(a), 0, math.cos(a))


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La excavadora entera con el brazo recogido.',
        'por_dentro': 'Los cilindros hidraulicos se abren: piston, vastago y aceite.',
        'levanta': 'El cilindro de la pluma se estira y el brazo sube.',
        'cava': 'El cazo baja, se clava y recoge tierra.',
        'cilindro': 'Primer plano de un cilindro: entra aceite y empuja el piston.',
        'funciona': 'Cava, levanta, gira y descarga.',
        'gira_torreta': 'Toda la parte de arriba gira sobre las orugas.',
        'orugas': 'Las orugas ruedan y la maquina avanza.',
        'cazo': 'Primer plano del cazo con sus dientes.',
        'despiece': 'Cabina, brazo, cilindros y orugas se separan.',
        'de_cerca': 'Primer plano de la cabina y el arranque de la pluma.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'pluma': 'la pluma (primer tramo del brazo)',
        'balancin': 'el balancin (segundo tramo)',
        'cazo': 'el cazo',
        'cil1_cuerpo': 'el cilindro hidraulico de la pluma',
        'cil1_vastago': 'el vastago (sale empujado por el aceite)',
        'cil1_aceite': 'el aceite a presion',
        'cabina_ex': 'la cabina',
        'oruga_d': 'la oruga',
        'torreta': 'la torreta (gira sobre las orugas)',
        'contrapeso_ex': 'el contrapeso',
    }
    CENTRO = (2.0, 0, 2.2)
    ALEJA = 1.4
    TAM = 4.6

    def construir(self, opc):
        M = self.M
        AM = M['amarillo']
        caja('suelo_ex', -14, 16, -10, 12, -0.1, 0, mat('tierra_ex', (0.42, 0.33, 0.24), 0, 0.95))
        self.base = vacio('base_piv')
        self.ruedas = []
        for s in (-1, 1):
            n = 'oruga_d' if s < 0 else 'oruga_i'
            o = caja(n, -1.6, 1.6, s * 1.25 - 0.3, s * 1.25 + 0.3, 0.05, 0.75, M['negro'])
            o.parent = self.base
            for x in (-1.6, 1.6):
                cil(f'{n}_punta{x}', 0.35, 0.6, (x, s * 1.25, 0.4), rot=(math.pi / 2, 0, 0), m=M['negro']).parent = self.base
            for k, x in enumerate((-1.6, -0.55, 0.55, 1.6)):
                r = rueda_dentada(f'{n}_rueda{k}', 0.3, 10, 0.62, M['acero_o'], eje='Y')
                r.location = (x, s * 1.25, 0.4)
                r.parent = self.base
                self.ruedas.append(r)
        caja('chasis_ex', -1.0, 1.0, -0.9, 0.9, 0.5, 0.95, M['acero_o']).parent = self.base
        self.torre = vacio('torreta_piv', (0, 0, 0))
        self.torre.parent = self.base
        def T(o):
            o.parent = self.torre
            return o
        T(cil('corona_ex', 0.8, 0.15, (0, 0, 1.02), m=M['acero_o']))
        T(caja('torreta', -1.7, 1.2, -1.1, 1.1, 1.1, 1.75, AM))
        T(caja('contrapeso_ex', -2.0, -1.4, -1.05, 1.05, 1.1, 2.1, AM))
        T(caja('motor_tapa', -1.7, -0.2, 0.0, 1.05, 1.75, 2.1, AM))
        cab = T(caja('cabina_ex', -0.4, 1.0, -1.05, -0.05, 1.75, 3.0, AM))
        T(caja('cabina_cristal', 0.98, 1.03, -0.95, -0.15, 2.0, 2.9, M['vidrio']))
        T(caja('cabina_lado', -0.3, 0.9, -1.07, -1.03, 2.1, 2.9, M['vidrio']))
        T(caja('asiento_ex', -0.1, 0.4, -0.8, -0.3, 1.8, 2.2, M['negro']))
        # brazo: pivotes anidados en el plano XZ de la torreta
        self.pluma = T(vacio('pluma_piv', (P0[0], 0, P0[1])))
        caja('pluma', -0.2, L1 + 0.15, -0.22, 0.22, -0.22, 0.22, AM).parent = self.pluma
        self.bal = vacio('balancin_piv', (L1, 0, 0))
        self.bal.parent = self.pluma
        caja('balancin', -0.6, L2 + 0.1, -0.17, 0.17, -0.17, 0.17, AM).parent = self.bal
        self.cz = vacio('cazo_piv', (L2, 0, 0))
        self.cz.parent = self.bal
        cz = caja('cazo', -0.05, 0.75, -0.45, 0.45, -0.85, 0.0, M['acero_o'])
        restar(cz, [caja('h', 0.07, 0.9, -0.38, 0.38, -0.75, 0.1)])
        cz.parent = self.cz
        for k in range(4):
            caja(f'diente{k}', 0.72, 0.95, -0.35 + k * 0.233 - 0.05, -0.35 + k * 0.233 + 0.05, -0.85, -0.78, M['acero']).parent = self.cz
        self.tierra = esfera('tierra_cazo', 0.42, (0.42, 0, -0.42), mat('tierra_c', (0.35, 0.25, 0.16), 0, 1), 16)
        self.tierra.scale = (1, 0.9, 0.7)
        self.tierra.parent = self.cz
        # cilindros: cuerpo desde A, vastago desde B; el aceite llena el cuerpo hasta el piston
        self.ACE = mat('aceite_ex', (0.9, 0.55, 0.05), 0, 0.2, (1, 0.6, 0.05), 0.35)
        self.cils = []
        for i in range(3):
            ea, eb = T(vacio(f'cil{i + 1}_a')), T(vacio(f'cil{i + 1}_b'))
            self.cils.append([ea, eb])
        self.pose(0.6, -1.9, -1.2)
        for i, c in enumerate(self.cils, 1):
            D = (c[1].location - c[0].location).length
            lb, lv = 0.62 * D, 0.62 * D
            cu = tubo(f'cil{i}_cuerpo', 0.14, 0.1, lb, (0, 0, lb / 2), M['acero_o'], v=32, fondo=True)
            cu.parent = c[0]
            self.carcasa(cu)
            ac = cil(f'cil{i}_aceite', 0.095, 1.0, (0, 0, 0.5), m=self.ACE, v=24)
            ac.parent = c[0]
            cil(f'cil{i}_vastago', 0.06, lv, (0, 0, lv / 2), m=M['acero'], v=24).parent = c[1]
            cil(f'cil{i}_piston', 0.1, 0.06, (0, 0, lv), m=M['rojo'], v=24).parent = c[1]
            c.append((ac, lv))
        for o, d in ((cab, (0, -1.4, 0.6)), (self.pluma, (0, -1.8, 0.6)), (self.torre, (0, 0, 1.2))):
            self.separa(o, d)

    def pose(self, a1, a2, a3):
        """a1 pluma sobre la horizontal; a2 y a3 relativos (negativo = dobla hacia abajo)."""
        self.pluma.rotation_euler = (0, -a1, 0)
        self.bal.rotation_euler = (0, -a2, 0)
        self.cz.rotation_euler = (0, -a3, 0)
        b2, b3 = a1 + a2, a1 + a2 + a3
        p0 = V(P0[0], 0, P0[1])
        p1 = p0 + u(a1) * L1
        p2 = p1 + u(b2) * L2
        pts = ((V(1.1, 0, 1.2), p0 + u(a1) * 1.5 - nrm(a1) * 0.3),
               (p0 + u(a1) * 1.7 + nrm(a1) * 0.35, p1 - u(b2) * 0.55 + nrm(b2) * 0.3),
               (p1 + u(b2) * 0.3 + nrm(b2) * 0.3, p2 + u(b3) * 0.3 + nrm(b3) * 0.15))
        for c, (A, B) in zip(self.cils, pts):
            d = B - A
            ang = math.atan2(d.x, d.z)
            c[0].location, c[1].location = A, B
            c[0].rotation_euler = (0, ang, 0)
            c[1].rotation_euler = (0, ang + math.pi, 0)
            if len(c) > 2:
                ac, lv = c[2]
                lleno = max(0.02, d.length - lv)
                ac.scale = (1, 1, lleno)

    def animar(self, a, p, t, f):
        recog = (0.6, -1.9, -1.2)
        arriba = (0.85, -1.1, -0.9)
        cavar = (0.05, -0.9, -0.2)
        llena = (0.05, -1.0, -1.7)
        pose, g, x, tierra = recog, 0.0, 0.0, False
        if a == 'levanta':
            pose = [lerp(i, j, suave(p * 1.3)) for i, j in zip(cavar, arriba)]
        elif a in ('cava', 'cazo'):
            k = suave(p * 1.3)
            pose = [lerp(i, j, k) for i, j in zip(cavar, llena)]
            tierra = k > 0.6
        elif a in ('cilindro', 'por_dentro'):
            k = 0.5 + 0.5 * math.sin(t * 1.2)
            pose = [lerp(i, j, k) for i, j in zip(recog, arriba)]
        elif a == 'funciona':
            fases = (recog, cavar, llena, arriba, arriba, recog)
            s = min(4.999, p * 5)
            i = int(s)
            pose = [lerp(m, n, suave(s - i)) for m, n in zip(fases[i], fases[i + 1])]
            tierra = 2 <= s < 4.5
            g = 1.3 * (suave(s - 3) if s < 4 else 1 - suave(s - 4))
        elif a == 'gira_torreta':
            pose, g = arriba, lerp(0, 2.2, suave(p))
        elif a == 'orugas':
            x = lerp(-1.5, 2.0, p)
        self.pose(*pose)
        for c in self.cils:
            for o in (c[0], c[1]):
                clave(o, 'location', f)
                clave(o, 'rotation_euler', f)
            clave(c[2][0], 'location', f)
            clave(c[2][0], 'scale', f)
        for o in (self.pluma, self.bal, self.cz):
            clave(o, 'rotation_euler', f)
        self.torre.rotation_euler = (0, 0, g)
        clave(self.torre, 'rotation_euler', f)
        self.base.location = (x, 0, 0)
        clave(self.base, 'location', f)
        for r in self.ruedas:
            r.rotation_euler = (0, x / 0.3, 0)
            clave(r, 'rotation_euler', f)
        self.tierra.scale = (1, 0.9, 0.7) if tierra else (0.01, 0.01, 0.01)
        clave(self.tierra, 'scale', f)

    def plano(self, a, p, q, t):
        if a in ('cilindro', 'por_dentro'):
            return lerp(V(0.6, -5.4, 3.4), V(0.9, -4.8, 3.1), q), V(1.6, 0, 2.2), 40
        if a == 'cazo':
            return lerp(V(2.8, -5.6, 1.6), V(3.0, -5.0, 1.4), q), V(4.2, 0, 0.6), 40
        if a == 'de_cerca':
            return lerp(V(3.6, -5.6, 3.4), V(3.2, -5.0, 3.0), q), V(0.4, 0, 2.1), 40
        if a == 'orugas':
            return lerp(V(-2.5, -6.5, 1.4), V(-1.5, -6.0, 1.2), q), V(0.5, 0, 0.6), 40
        return None
