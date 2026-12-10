"""Cisterna del vater en corte: pulsador, cadena, tapon de goma, flotador y valvula de llenado; el agua baja y vuelve a subir."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, tubo, cono, Flujo

ZF = 2.6           # fondo de la cisterna
ALTO = 1.5         # nivel lleno sobre el fondo


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El vater entero con la cisterna cerrada.',
        'por_dentro': 'La cisterna se abre por delante: agua, flotador y tapon.',
        'funciona': 'Se tira de la cadena, el agua cae a la taza y la cisterna se vuelve a llenar sola.',
        'descarga': 'La palanca levanta el tapon de goma y el agua se va de golpe.',
        'llena': 'Entra agua por la valvula y el nivel sube.',
        'flotador': 'El flotador sube con el agua y, arriba del todo, cierra la valvula.',
        'tapon': 'Primer plano del tapon de goma tapando el agujero.',
        'rebosadero': 'El tubo rebosadero: si el agua sube de mas, se va por ahi.',
        'despiece': 'Tapa, flotador, valvula y tapon se separan.',
        'de_cerca': 'Primer plano de la valvula de llenado.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'tapon_goma': 'el tapon de goma (deja salir el agua)',
        'cadena': 'la cadena',
        'palanca': 'la palanca del pulsador',
        'flotador': 'el flotador',
        'valvula_llen': 'la valvula de llenado',
        'rebosadero': 'el tubo rebosadero',
        'agua_cis': 'el agua de la cisterna',
        'tanque': 'la cisterna',
        'taza': 'la taza del vater',
    }
    CENTRO = (0, 0, 2.6)
    ALEJA = 1.4
    TAM = 1.8

    def construir(self, opc):
        M = self.M
        self.carcasa(caja_hueca('tanque', -1.4, 1.4, -0.55, 0.55, ZF - 0.1, ZF + 2.0, 0.07, M['blanco']))
        cono('taza', 0.5, 1.0, 1.3, (0, -0.9, 1.2), (0, 0, 0), M['blanco'])
        cil('pie', 0.5, 0.6, (0, -0.9, 0.3), m=M['blanco'])
        bpy.ops.mesh.primitive_torus_add(major_radius=0.85, minor_radius=0.1, location=(0, -0.9, 1.9))
        poner(bpy.context.object, M['blanco']).name = 'aro'
        cil('desague_cis', 0.18, 0.8, (0, 0, ZF - 0.4), m=M['blanco'])
        self.tapon = vacio('tapon_piv', (0, 0, ZF))
        cil('tapon_goma', 0.24, 0.1, (0, 0, 0.05), m=M['goma']).parent = self.tapon
        self.carcasa(tubo('rebosadero', 0.1, 0.07, 1.6, (0.5, 0, ZF + 0.8), M['plastico']))
        self.palanca = vacio('palanca_piv', (-0.9, -0.2, ZF + 1.75))
        caja('palanca', -0.05, 0.95, -0.04, 0.04, -0.03, 0.03, M['acero']).parent = self.palanca
        cil('pulsador', 0.12, 0.25, (-0.3, -0.35, 0.05), (math.pi / 2, 0, 0), M['aluminio']).parent = self.palanca
        self.cadena = cil('cadena', 0.015, 1.0, (0, 0, 0), m=M['acero'])
        cil('valvula_llen', 0.12, 1.5, (-1.0, 0.1, ZF + 0.75), m=M['plastico'])
        self.brazo = vacio('brazo_flot', (-1.0, 0.1, ZF + 1.5))
        caja('varilla_flot', 0, 0.9, -0.02, 0.02, -0.02, 0.02, M['acero']).parent = self.brazo
        fl = esfera('flotador', 0.22, (0.95, 0, 0), M['azul'], 32)
        fl.parent = self.brazo
        self.agua = caja('agua_cis', -1.32, 1.32, 0.0, 0.47, -0.5, 0.5, M['agua'])     # solo la mitad de atras: se ve azul al abrir
        self.cae = Flujo('agua_cae', [(0, 0, ZF + 0.1), (0, 0, ZF - 0.7), (0, -0.6, 1.9), (0, -0.9, 1.0)], 8, M['aire'], 0.07)
        self.entra = Flujo('agua_entra', [(-1.0, 0.1, ZF - 0.5), (-1.0, 0.1, ZF + 1.5), (-0.9, 0.1, ZF + 1.3), (-0.9, 0.1, ZF + 0.4)], 6, M['aire'], 0.05)
        for o, d in ((self._carcasas[0], (0, 1.6, 0.6)), (self.brazo, (0, -1.2, 0.6)), (self.tapon, (0, -1.2, -0.2)), (self.palanca, (0, -1.0, 1.0))):
            self.separa(o, d)

    def animar(self, a, p, t, f):
        if a == 'descarga':
            nivel, tira = 1 - suave(p * 1.6), suave(p * 5)
        elif a == 'llena':
            nivel, tira = suave(p), 0.0
        elif a == 'funciona':
            nivel = 1 - suave(p * 3) if p < 0.4 else suave((p - 0.4) / 0.6)
            tira = suave(p * 10) * (1 if p < 0.3 else 0)
        elif a == 'rebosadero':
            nivel, tira = 1.08, 0.0
        else:
            nivel, tira = 1.0, 0.0
        h = max(0.02, ALTO * nivel)
        self.agua.location = (0, 0, ZF + h / 2)
        self.agua.scale = (1, 1, h)
        clave(self.agua, 'location', f)
        clave(self.agua, 'scale', f)
        self.palanca.rotation_euler = (0, -0.35 * tira, 0)
        clave(self.palanca, 'rotation_euler', f)
        tapon_abierto = tira > 0.5 or (a in ('descarga', 'funciona') and nivel > 0.05 and nivel < 0.99 and tira > 0)
        self.tapon.rotation_euler = (0, 0.9 if tira > 0.3 else 0.0, 0)
        clave(self.tapon, 'rotation_euler', f)
        punta = V(-0.9 + 0.9 * math.cos(0.35 * tira), -0.2, ZF + 1.75 + 0.9 * math.sin(0.35 * tira))
        base = V(0, 0, ZF + 0.12)
        self.cadena.location = (punta + base) / 2
        d = punta - base
        self.cadena.scale = (1, 1, d.length)
        self.cadena.rotation_euler = (math.atan2(-d.y, d.z), math.atan2(d.x, d.z), 0)
        for prop in ('location', 'scale', 'rotation_euler'):
            clave(self.cadena, prop, f)
        zf = ZF + h - (ZF + 1.5)
        self.brazo.rotation_euler = (0, -math.asin(max(-0.9, min(0.9, zf / 0.95))), 0)
        clave(self.brazo, 'rotation_euler', f)
        self.cae.mover(t, f, 0.8, a in ('descarga', 'funciona') and tira > 0.3)
        self.entra.mover(t, f, 0.6, (a == 'llena' and p < 0.9) or (a == 'funciona' and p > 0.4))

    def plano(self, a, p, q, t):
        if a == 'general':
            return lerp(V(-3.2, -7.5, 4.0), V(-2.8, -7.0, 3.7), q), V(0, -0.4, 2.0), 40
        if a == 'flotador':
            return lerp(V(-1.4, -2.8, ZF + 2.2), V(-1.2, -2.4, ZF + 2.0), q), V(-0.3, 0, ZF + 1.3), 45
        if a == 'tapon':
            return lerp(V(0.9, -2.2, ZF + 1.0), V(0.8, -1.9, ZF + 0.8), q), V(0, 0, ZF + 0.1), 45
        if a == 'de_cerca':
            return lerp(V(-2.2, -2.2, ZF + 1.6), V(-2.0, -1.9, ZF + 1.4), q), V(-1.0, 0.1, ZF + 0.9), 45
        if a == 'rebosadero':
            return lerp(V(1.4, -2.4, ZF + 2.0), V(1.2, -2.0, ZF + 1.8), q), V(0.5, 0, ZF + 1.2), 45
        if a == 'despiece':
            return lerp(V(-3.0, -7.5, ZF + 2.4), V(-3.4, -8.5, ZF + 2.8), q), V(0, -0.5, ZF + 0.6), 40
        return None
