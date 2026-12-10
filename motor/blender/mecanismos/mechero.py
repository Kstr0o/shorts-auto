"""Mechero de piedra en corte: dentro hay butano liquido a presion. La ruedecilla raspa la piedra y salta una chispa; a
la vez el pulsador levanta la valvula, sale gas, y la chispa lo enciende."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, muelle, cono, Flujo

ZT = 2.0                   # techo del deposito
RU = (0.0, 0, ZT + 0.45)   # eje de la ruedecilla


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El mechero de plastico con la ruedecilla arriba.',
        'por_dentro': 'Se abre por la mitad: butano, valvula, piedra y muelle.',
        'funciona': 'Gira la ruedecilla, salta la chispa, sale gas y se enciende.',
        'ruedecilla': 'La ruedecilla raspa la piedra y saltan chispas.',
        'gas': 'El pulsador levanta la valvula y sale el gas.',
        'llama': 'La chispa enciende el gas y sale la llama.',
        'piedra': 'Primer plano del muelle empujando la piedra contra la rueda.',
        'despiece': 'Cuerpo, valvula, ruedecilla, piedra y muelle se separan.',
        'de_cerca': 'Primer plano de la boquilla de la valvula.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'cuerpo_m': 'el cuerpo (deposito de butano)',
        'butano': 'el butano liquido',
        'ruedecilla': 'la ruedecilla',
        'piedra_m': 'la piedra (ferrocerio)',
        'muelle_m': 'el muelle de la piedra',
        'pulsador': 'el pulsador',
        'valvula_m': 'la valvula',
        'llama_m': 'la llama',
    }
    CENTRO = (0, 0, 1.6)
    TAM = 2.0

    def construir(self, opc):
        M = self.M
        AZ = mat('plastico_m', (0.15, 0.45, 0.85), 0, 0.15, alfa=0.55)
        cue = self.carcasa(caja_hueca('cuerpo_m', -0.6, 0.6, -0.3, 0.3, 0, ZT, 0.05, AZ))
        caja('butano', -0.55, 0.55, -0.25, 0.25, 0.05, 1.3, mat('butano_m', (0.75, 0.85, 1.0), 0, 0.1, alfa=0.45))
        caja('capuchon', -0.62, 0.62, -0.32, 0.32, ZT, ZT + 0.06, M['acero'])
        for s in (-1, 1):
            self.carcasa(caja(f'guarda{s}', -0.62, 0.62, s * 0.32 - 0.02, s * 0.32 + 0.02, ZT, ZT + 0.75, M['acero']))
        self.rue = cil('ruedecilla', 0.2, 0.18, (0, 0, 0), (math.pi / 2, 0, 0), M['acero'])
        self.rue.location = RU
        for k in range(12):
            r = caja(f'estria{k}', 0.19, 0.22, -0.09, 0.09, -0.015, 0.015, M['acero_o'])
            r.rotation_euler = (0, 2 * math.pi * k / 12, 0)
            r.parent = self.rue
        caja('tubo_piedra', 0.04, 0.16, -0.06, 0.06, 0.2, ZT + 0.2, mat('tubo_p', (0.6, 0.6, 0.62), 0.5, 0.4, alfa=0.5))
        self.pie = cil('piedra_m', 0.05, 0.18, (0, 0, 0), m=M['negro'])
        self.mu = muelle('muelle_m', 0.045, 1.0, 12, 0.01, M['acero'])
        self.mu.location = (0.1, 0, 0.6)
        self.mu.scale = (1, 1, ZT + 0.07 - 0.6)          # llega hasta la piedra
        self.pie.location = (0.1, 0, ZT + 0.16)
        self.val = cil('valvula_m', 0.06, 0.5, (0, 0, 0), m=M['laton'])
        self.val.location = (-0.35, 0, ZT + 0.1)
        self.pul = vacio('pulsador_piv', (0.25, 0, ZT + 0.2))
        caja('pulsador', -0.75, 0.0, -0.22, 0.22, 0, 0.08, M['negro']).parent = self.pul
        self.llama = cono('llama_m', 0.1, 0.0, 0.7, (0, 0, 0.35), m=M['fuego'])
        self.llama.location = (-0.35, 0, ZT + 0.75)
        CHI = mat('chispa_m', (1, 0.8, 0.3), 0, 0.3, (1, 0.75, 0.2), 0.95)
        self.chispas = [esfera(f'chispa{k}', 0.03, (0, 0, -60), CHI, 8) for k in range(8)]
        GAS = mat('gas_m', (0.7, 0.85, 1.0), 0, 0.2, (0.6, 0.8, 1), 0.35)
        self.gas = Flujo('gas_b', [(-0.35, 0, 1.2), (-0.35, 0, ZT + 0.35), (-0.35, 0, ZT + 0.9)], 10, GAS, 0.04)
        for o, d in ((cue, (0, 1.0, -0.3)), (self.rue, (0, -0.6, 0.8)), (self.pie, (0.6, -0.6, 0.5)), (self.mu, (0.9, -0.5, 0)), (self.val, (-0.6, -0.5, 0.6)), (self.pul, (0, 0, 1.0))):
            self.separa(o, d)

    def fases(self, a, p):
        """(giro de la rueda, chispas, pulsador 0..1, llama 0..1)"""
        if a == 'ruedecilla':
            return -3.0 * suave(p * 1.4), 0.15 < p < 0.6, 0.0, 0.0
        if a == 'gas':
            return 0.0, False, suave(p * 2), 0.0
        if a in ('llama', 'funciona'):
            if a == 'funciona' and p < 0.3:
                return -3.0 * suave(p * 3.3), p > 0.1, suave(p * 4), 0.0
            return -3.0, a == 'funciona' and p < 0.4, 1.0, suave((p - (0.3 if a == 'funciona' else 0.0)) * 4)
        if a == 'de_cerca':
            return 0.0, False, 1.0, 0.0
        return 0.0, False, 0.0, 0.0

    def animar(self, a, p, t, f):
        g, chispa, pul, ll = self.fases(a, p)
        self.rue.rotation_euler = (0, g, 0)
        clave(self.rue, 'rotation_euler', f)
        self.pul.rotation_euler = (0, -0.12 * pul, 0)
        clave(self.pul, 'rotation_euler', f)
        self.val.location = (-0.35, 0, ZT + 0.1 + 0.06 * pul)
        clave(self.val, 'location', f)
        k = max(0.01, ll) * (1 + 0.08 * math.sin(t * 19))
        self.llama.scale = (k, k, k)
        clave(self.llama, 'scale', f)
        for j, c in enumerate(self.chispas):
            u = (t * 2.5 + j / 8) % 1.0
            ang = 2.2 + 0.25 * math.sin(j * 7.1)
            c.location = (0.15 + math.cos(ang) * 1.2 * u, -0.05, RU[2] + math.sin(ang) * 1.2 * u - 0.6 * u * u) if chispa else (0, 0, -60)
            clave(c, 'location', f)
        self.gas.mover(t, f, 0.7, pul > 0.5 and ll < 0.2)

    def plano(self, a, p, q, t):
        if a in ('piedra', 'ruedecilla'):
            return lerp(V(1.0, -2.0, ZT + 0.8), V(0.8, -1.7, ZT + 0.7), q), V(0.05, 0, ZT + 0.25), 45
        if a in ('llama', 'gas', 'de_cerca'):
            return lerp(V(0.6, -2.6, ZT + 1.2), V(0.5, -2.2, ZT + 1.0), q), V(-0.2, 0, ZT + 0.5), 45
        return None
