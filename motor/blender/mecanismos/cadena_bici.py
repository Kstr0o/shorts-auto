"""Transmision de una bici: pedales, plato, cadena, pinones, cambio que la mueve de pinon y buje con rueda libre (trinquetes)."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, tubo, rueda_dentada, anillo, girar_alrededor, Flujo

R1 = 1.0                                   # plato
XR = 4.2                                   # eje de la rueda de atras
PIN = [(0.62, 22), (0.54, 19), (0.47, 16), (0.41, 14), (0.35, 12)]   # pinones (radio, dientes)
YP = [0.02 + 0.07 * i for i in range(5)]   # posicion de cada pinon a lo largo del eje


def camino(r2, y2):
    """Lazo de la cadena: media vuelta al plato, abajo hasta las ruedecitas del cambio y media vuelta al pinon."""
    pts = []
    for k in range(13):                                    # plato: de arriba a abajo por delante
        a = math.pi / 2 + math.pi * k / 12
        pts.append((R1 * math.cos(a), 0, R1 * math.sin(a)))
    pts += [(XR - 0.2, y2, -1.25), (XR - 0.1, y2, -1.3), (XR + 0.05, y2, -1.2), (XR + 0.1, y2, -0.75),
            (XR + 0.05, y2, -0.62), (XR - 0.1, y2, -0.6)]
    for k in range(10):                                    # pinon: de abajo a arriba por detras
        a = -math.pi / 2 + math.pi * k / 9
        pts.append((XR + r2 * math.cos(a), y2, r2 * math.sin(a)))
    return pts


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'La transmision de la bici de lado: pedales, plato, cadena, pinones y rueda.',
        'por_dentro': 'El buje de la rueda se abre: trinquetes y corona dentada.',
        'pedalea': 'Los pedales giran, la cadena corre y la rueda gira mas rapido que los pedales.',
        'marchas': 'El cambio lleva la cadena del pinon grande al pequeno: la rueda gira aun mas rapido.',
        'cambio': 'Primer plano del cambio moviendo la cadena de lado.',
        'plato': 'Primer plano de los dientes del plato metiendose en la cadena.',
        'rueda_libre': 'Dejas de pedalear: la rueda sigue girando y los trinquetes hacen clic.',
        'funciona': 'Pedaleo con cambio de marcha.',
        'despiece': 'Plato, cadena, pinones, cambio y rueda se separan.',
        'de_cerca': 'Primer plano de la cadena pasando por los pinones.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'plato_b': 'el plato',
        'biela': 'la biela',
        'pedal': 'el pedal',
        'eslabon0': 'la cadena',
        'pinon0': 'el pinon grande',
        'pinon4': 'el pinon pequeno',
        'cambio_b': 'el cambio',
        'buje': 'el buje',
        'trinquete0': 'un trinquete (rueda libre)',
        'cubierta': 'la rueda',
    }
    CENTRO = (2.1, 0, 0.0)
    TAM = 3.4
    ALEJA = 1.35

    def construir(self, opc):
        M = self.M
        self.plato = vacio('plato_piv')
        pl = rueda_dentada('plato_b', R1, 32, 0.06, M['aluminio'], eje='Y')
        pl.parent = self.plato
        restar(pl, [cil('h', 0.6, 1, (0, 0, 0), rot=(math.pi / 2, 0, 0))])
        for k in range(5):
            r = caja(f'brazo_plato{k}', 0.1, 0.65, -0.04, 0.04, -0.05, 0.05, M['aluminio'])
            girar_alrededor(r, 'Y', k * 2 * math.pi / 5).parent = self.plato
        b1 = caja('biela', -0.08, 0.08, -0.25, -0.15, -1.3, 0, M['negro'])
        b1.parent = self.plato
        caja('pedal', -0.3, 0.3, -0.75, -0.25, -1.38, -1.22, M['negro']).parent = self.plato
        cil('eje_pedalier', 0.12, 0.7, (0, 0.1, 0), rot=(math.pi / 2, 0, 0), m=M['acero']).parent = self.plato
        self.rueda = vacio('rueda_piv', (XR, 0, 0))
        self.cas = vacio('casete_piv', (XR, 0, 0))
        for i, ((r, n), y) in enumerate(zip(PIN, YP)):
            pi_ = rueda_dentada(f'pinon{i}', r, n, 0.035, M['acero'], eje='Y')
            pi_.location = (0, y, 0)
            pi_.parent = self.cas
        bu = tubo('buje', 0.3, 0.24, 0.5, (0, 0.2, 0), M['aluminio'], rot=(math.pi / 2, 0, 0))
        bu.parent = self.rueda
        self.carcasa(bu)
        co = rueda_dentada('corona_buje', 0.235, 18, 0.2, M['acero_o'], eje='Y')
        restar(co, [cil('h', 0.19, 1, (0, 0, 0), rot=(math.pi / 2, 0, 0))])
        co.location = (0, 0.25, 0)
        co.parent = self.rueda
        cil('nucleo_cas', 0.15, 0.45, (0, 0.22, 0), rot=(math.pi / 2, 0, 0), m=M['acero_o']).parent = self.cas
        self.trinq = []
        for k in range(3):
            tq = caja(f'trinquete{k}', 0, 0.09, 0.18, 0.32, -0.02, 0.02, M['amarillo'])
            tq.location = (0.15, 0, 0)
            girar_alrededor(tq, 'Y', k * 2 * math.pi / 3).parent = self.cas
            self.trinq.append(tq)
        anillo('cubierta', 2.2, 0.12, (0, 0.2, 0), M['goma'], (math.pi / 2, 0, 0)).parent = self.rueda
        anillo('llanta', 2.05, 0.05, (0, 0.2, 0), M['aluminio'], (math.pi / 2, 0, 0)).parent = self.rueda
        for k in range(16):
            a = k * 2 * math.pi / 16
            curva(f'radio{k}', [(0.3 * math.cos(a), 0.2 + (0.2 if k % 2 else -0.2), 0.3 * math.sin(a)),
                                (2.02 * math.cos(a + 0.4), 0.2, 2.02 * math.sin(a + 0.4))], 0.012, M['acero'], liso_=False).parent = self.rueda
        CU = mat('cuadro', (0.85, 0.15, 0.2), 0.3, 0.35)
        curva('vaina', [(0, 0.45, 0), (XR, 0.45, 0)], 0.07, CU, liso_=False)
        curva('tirante', [(XR, 0.45, 0), (1.6, 0.45, 2.6)], 0.06, CU, liso_=False)
        curva('tubo_sillin', [(0, 0.45, 0), (1.8, 0.45, 3.0)], 0.09, CU, liso_=False)
        self.cam = vacio('cambio_piv', (XR, 0, 0))
        caja('cambio_b', -0.05, 0.05, -0.08, 0.08, -0.9, -0.3, M['negro']).parent = self.cam
        for z in (-0.65, -1.25):
            cil(f'ruedecita{z}', 0.1, 0.05, (0.0 if z > -1 else -0.05, 0, z), rot=(math.pi / 2, 0, 0), m=M['negro']).parent = self.cam
        self.cad = Flujo('eslabon', camino(PIN[0][0], YP[0]), 70, mat('cadena', (0.25, 0.25, 0.27), 1, 0.35), 0.06, cerrado=True)
        self.ang_p, self.ang_r, self.ang_c, self.pos = 0.0, 0.0, 0.0, 0.0
        for o, d in ((self.plato, (-1.2, -0.6, 0)), (self.rueda, (1.6, 0.8, 0)), (self.cas, (0.4, -1.2, 0)), (self.cam, (0.5, -1.5, -0.8))):
            self.separa(o, d)

    def poner_cadena(self, sel):
        """sel: pinon elegido (puede ser decimal mientras cambia)."""
        i = min(3, int(sel))
        k = sel - i
        r2 = lerp(PIN[i][0], PIN[i + 1][0], k)
        y2 = lerp(YP[i], YP[i + 1], k)
        c = self.cad
        c.pts = [V(*p) for p in camino(r2, y2)]
        c.pts.append(c.pts[0])
        c.largos = [(b - a).length for a, b in zip(c.pts, c.pts[1:])]
        c.total = sum(c.largos)
        return r2, y2

    def animar(self, a, p, t, f):
        w = 0.0 if a in ('general', 'lejos', 'despiece') else 2.2       # vueltas del pedal (rad/s)
        sel = 0.0
        if a == 'marchas' or a == 'cambio':
            sel = 4 * suave((p - 0.2) / 0.5)
        elif a == 'funciona':
            sel = 2 * suave((p - 0.3) / 0.3)
        libre = a == 'rueda_libre' and p > 0.35
        r2, y2 = self.poner_cadena(sel)
        if libre:
            w = 0.0
        self.ang_p += w / FPS
        v = w * R1                                    # velocidad de la cadena
        self.pos += v / FPS
        wr = w * R1 / r2 if not libre else 2.2 * R1 / PIN[0][0]
        self.ang_r += wr / FPS
        self.plato.rotation_euler = (0, -self.ang_p, 0)
        self.rueda.rotation_euler = (0, -self.ang_r, 0)
        if not libre:
            self.ang_c = self.ang_r                   # sin pedalear, el casete se queda quieto y la rueda sigue
        self.cas.rotation_euler = (0, -self.ang_c, 0)
        self.cam.location = (XR, y2, 0)
        for o in (self.plato, self.rueda, self.cas):
            clave(o, 'rotation_euler', f)
        clave(self.cam, 'location', f)
        for i, tq in enumerate(self.trinq):
            tq.delta_rotation_euler = (0, 0.25 * abs(math.sin(self.ang_r * 9 + i)) if libre else 0, 0)
            clave(tq, 'delta_rotation_euler', f)
        c = self.cad
        for i, b in enumerate(c.bolas):
            b.location = c.punto(self.pos / c.total + i / c.n)
            clave(b, 'location', f)

    def plano(self, a, p, q, t):
        if a == 'cambio':
            return lerp(V(XR + 2.4, -2.8, -1.0), V(XR + 2.1, -2.4, -0.9), q), V(XR, 0.15, -0.6), 40
        if a == 'plato':
            return lerp(V(-1.6, -3.0, 1.4), V(-1.4, -2.6, 1.2), q), V(-0.4, 0, 0.6), 40
        if a in ('de_cerca', 'por_dentro', 'rueda_libre'):
            return lerp(V(XR + 1.2, -3.2, 0.9), V(XR + 1.0, -2.8, 0.8), q), V(XR, 0.15, 0), 40
        return None
