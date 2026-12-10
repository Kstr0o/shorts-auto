"""Panel solar: la luz atraviesa el cristal y llega a las celulas de silicio; cada foton suelta un electron en la union
entre la capa N y la capa P, y los electrones salen por los hilos como corriente que enciende una bombilla."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, Flujo

INC = math.radians(28)
Z0 = 1.2
CEL = (5.2, 0, 1.4)          # celula aumentada


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El panel al sol sobre su soporte.',
        'por_dentro': 'El marco se abre y se ven las capas del panel.',
        'funciona': 'Llega la luz, salen electrones y la bombilla se enciende.',
        'celula': 'Una celula aumentada: la luz suelta electrones entre la capa N y la P.',
        'corriente': 'Los electrones salen por los hilos y vuelven: es la corriente.',
        'nube': 'Pasa una nube y la bombilla baja.',
        'despiece': 'Marco, cristal, celulas y caja de conexiones se separan.',
        'de_cerca': 'Primer plano de las celulas y sus hilos.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'cristal_s': 'el cristal',
        'celulas': 'las celulas de silicio',
        'marco_s': 'el marco de aluminio',
        'caja_conexion': 'la caja de conexiones',
        'capa_n': 'la capa N (le sobran electrones)',
        'capa_p': 'la capa P (le faltan electrones)',
        'bombilla_s': 'la bombilla',
        'sol': 'el sol',
    }
    CENTRO = (1.8, 0, 1.4)
    TAM = 4.0

    def construir(self, opc):
        M = self.M
        AZUL = mat('celula', (0.03, 0.08, 0.35), 0.4, 0.25)
        self.pan = vacio('panel_piv', (0, 0, Z0))
        self.pan.rotation_euler = (0, -INC, 0)
        piezas = [
            (self.carcasa(caja_hueca('marco_s', -1.6, 1.6, -1.0, 1.0, -0.1, 0.12, 0.06, M['aluminio'], abierta_arriba=True)), 0.0),
            (caja('lamina_atras', -1.54, 1.54, -0.94, 0.94, -0.04, -0.02, M['blanco']), -0.5),
            (caja('celulas', -1.5, 1.5, -0.9, 0.9, -0.01, 0.02, AZUL), 0.4),
            (caja('cristal_s', -1.54, 1.54, -0.94, 0.94, 0.05, 0.08, M['vidrio']), 0.9),
        ]
        for o, d in piezas:
            o.parent = self.pan
            self.separa(o, (0, 0, d * 1.4))            # en el plano del panel: se separan por su normal
        for i in range(1, 6):
            caja(f'hilo_x{i}', -1.5 + i * 0.5 - 0.008, -1.5 + i * 0.5 + 0.008, -0.9, 0.9, 0.02, 0.03, M['acero']).parent = self.pan
        for j in range(1, 3):
            caja(f'hilo_y{j}', -1.5, 1.5, -0.9 + j * 0.6 - 0.01, -0.9 + j * 0.6 + 0.01, 0.02, 0.03, M['acero']).parent = self.pan
        cj = caja('caja_conexion', -0.3, 0.3, -0.2, 0.2, -0.22, -0.1, M['negro'])
        cj.parent = self.pan
        self.separa(cj, (0, 0, -0.9))
        caja('soporte_s', -0.08, 0.08, -0.08, 0.08, 0, Z0, M['acero_o'])
        self.sol = esfera('sol', 0.6, (-3.5, 1.5, 5.5), mat('sol_m', (1, 0.8, 0.2), 0, 0.5, (1, 0.75, 0.15), 0.95))
        LUZ = mat('foton', (1, 0.85, 0.2), 0, 0.3, (1, 0.85, 0.2), 0.9)
        self.fotones = [Flujo(f'foton{k}_', [(-3.2 + 0.3 * k, 1.4 - 0.5 * k, 5.2), (-0.8 + 0.5 * k, 0.6 - 0.4 * k, Z0 + 0.45 - 0.25 * k)], 4, LUZ, 0.06) for k in range(4)]
        # celula aumentada al lado: capa N arriba, P abajo, dedos de metal y el circuito con la bombilla
        caja('capa_n', CEL[0] - 1.0, CEL[0] + 1.0, -0.6, 0.6, CEL[2] + 0.2, CEL[2] + 0.5, mat('n_m', (0.15, 0.3, 0.8), 0.2, 0.4))
        caja('capa_p', CEL[0] - 1.0, CEL[0] + 1.0, -0.6, 0.6, CEL[2] - 0.6, CEL[2] + 0.2, mat('p_m', (0.75, 0.25, 0.2), 0.2, 0.4))
        caja('contacto_atras', CEL[0] - 1.0, CEL[0] + 1.0, -0.6, 0.6, CEL[2] - 0.7, CEL[2] - 0.6, M['aluminio'])
        for k in range(4):
            caja(f'dedo{k}', CEL[0] - 0.8 + k * 0.5, CEL[0] - 0.74 + k * 0.5, -0.6, 0.6, CEL[2] + 0.5, CEL[2] + 0.58, M['acero'])
        circ = [(CEL[0] + 0.9, 0, CEL[2] + 0.55), (CEL[0] + 1.6, 0, CEL[2] + 1.4), (CEL[0] + 1.6, 0, CEL[2] + 2.0), (CEL[0] - 1.6, 0, CEL[2] + 2.0), (CEL[0] - 1.6, 0, CEL[2] - 0.65), (CEL[0] - 1.0, 0, CEL[2] - 0.65)]
        curva('circuito', circ, 0.03, M['cobre'], False)
        self.BOM = mat('bombilla_m', (1, 0.95, 0.8), 0, 0.2, (1, 0.85, 0.4), 0.0, alfa=0.8)
        esfera('bombilla_s', 0.25, (CEL[0], 0, CEL[2] + 2.0), self.BOM)
        ELE = mat('electron', (0.2, 0.5, 1.0), 0, 0.3, (0.2, 0.5, 1.0), 0.8)
        self.elec = Flujo('electron', [(CEL[0] - 0.3, 0, CEL[2] + 0.15), (CEL[0] - 0.3, 0, CEL[2] + 0.5)] + circ[1:] + [(CEL[0] - 0.3, 0, CEL[2] - 0.5), (CEL[0] - 0.3, 0, CEL[2] + 0.15)], 14, ELE, 0.05)
        self.foton_c = Flujo('foton_cel', [(CEL[0] - 1.2, 0, CEL[2] + 3.2), (CEL[0] - 0.3, 0, CEL[2] + 0.15)], 4, LUZ, 0.06)
        self.nube = esfera('nube_s', 0.9, (-8, 1.0, 4.8), M['blanco'], 24)
        self.nube.scale = (1.8, 1, 0.7)

    def animar(self, a, p, t, f):
        luz = 0.0 if a in ('general', 'lejos', 'despiece') else 1.0
        if a == 'nube':
            x = lerp(-8, 2, p)
            self.nube.location = (x, 1.0, 4.8)
            luz = 1.0 - 0.8 * max(0.0, 1 - abs(x + 3.0) / 2.5)
        else:
            self.nube.location = (-8, 1.0, -60)
        clave(self.nube, 'location', f)
        for fl in self.fotones:
            fl.mover(t, f, 0.8, luz > 0.3)
        self.foton_c.mover(t, f, 0.6, luz > 0.3 and a in ('celula', 'funciona', 'corriente', 'nube'))
        self.elec.mover(t, f, 0.18 * luz, luz > 0.1)
        brillo(self.BOM, (1, 0.85, 0.4), 0.9 * luz, f)

    def plano(self, a, p, q, t):
        if a in ('celula', 'corriente', 'nube'):
            return lerp(V(CEL[0] + 0.4, -6.0, CEL[2] + 1.4), V(CEL[0] + 0.3, -5.4, CEL[2] + 1.2), q), V(CEL[0], 0, CEL[2] + 0.7), 45
        if a == 'de_cerca':
            return lerp(V(-0.6, -3.4, 3.2), V(-0.4, -3.0, 3.0), q), V(0.2, 0, Z0 + 0.2), 45
        if a in ('general', 'funciona'):
            return lerp(V(-2.6, -6.4, 4.2), V(-2.0, -5.8, 3.8), q), V(0.6, 0, Z0 + 0.4), 50
        return None
