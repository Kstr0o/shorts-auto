"""Microondas en corte: magnetron, guia de ondas, ondas que rebotan dentro, plato giratorio y moleculas de agua que se agitan."""
import math
from comun import *
from mecanismos._maqueta import Maqueta, caja_hueca, tubo


class Mecanismo(Maqueta):
    ACCIONES = {
        'general': 'El microondas cerrado, con la luz encendida.',
        'por_dentro': 'Se abre por delante: la cavidad, el plato y el magnetron al lado.',
        'funciona': 'El magnetron lanza ondas, rebotan en las paredes y la taza se calienta mientras gira.',
        'magnetron': 'Primer plano del magnetron con sus aletas y su antena.',
        'ondas': 'Las ondas (lineas que brillan) rebotando por la cavidad.',
        'plato': 'El plato gira para que todo pase por los puntos calientes.',
        'moleculas': 'Dentro de la taza: las moleculas de agua bailan y se calientan.',
        'despiece': 'Carcasa, magnetron, guia y plato se separan.',
        'de_cerca': 'Primer plano de la taza humeante.',
        'gira': 'La camara da media vuelta.',
        'lejos': 'La camara se aleja.',
    }
    PIEZAS = {
        'magnetron': 'el magnetron (fabrica las microondas)',
        'guia_ondas': 'la guia de ondas (lleva las ondas a la cavidad)',
        'cavidad': 'la cavidad de metal (las ondas rebotan)',
        'plato_mo': 'el plato giratorio',
        'taza': 'la taza con agua',
        'molecula': 'una molecula de agua',
        'transformador_mo': 'el transformador de alto voltaje',
    }
    CENTRO = (0.4, 0, 0.9)
    ALEJA = 1.55
    TAM = 1.7

    def construir(self, opc):
        M = self.M
        self.carcasa(caja_hueca('carcasa_mo', -1.6, 2.6, -1.1, 1.1, 0, 2.0, 0.06, M['blanco']))
        # frente (solo se ve cerrado): puerta con ventana oscura y panel de botones
        self.carcasa(caja('ventana_mo', -1.35, 1.15, -1.15, -1.09, 0.3, 1.7, mat('cristal_mo', (0.05, 0.06, 0.07), 0.2, 0.1)))
        self.carcasa(caja('panel_mo', 1.5, 2.45, -1.15, -1.09, 0.2, 1.8, M['negro']))
        for k in range(6):
            self.carcasa(caja(f'boton_mo{k}', 1.62 + (k % 2) * 0.4, 1.92 + (k % 2) * 0.4, -1.18, -1.14, 0.35 + (k // 2) * 0.3, 0.55 + (k // 2) * 0.3, M['plastico']))
        self.carcasa(caja('pantalla_mo', 1.62, 2.32, -1.18, -1.14, 1.35, 1.65, mat('pant_mo', (0.05, 0.2, 0.1), 0, 0.3, (0.2, 0.9, 0.4), 0.5)))
        self.carcasa(caja_hueca('cavidad', -1.45, 1.4, -1.0, 1.0, 0.15, 1.85, 0.04, M['aluminio']))
        self.LUZ = mat('luz_mo', (1, 0.85, 0.5), 0, 0.3, (1, 0.8, 0.45), 0.4)
        caja('bombillita', -1.0, -0.8, 0.5, 0.7, 1.80, 1.84, self.LUZ)
        mg = cil('magnetron', 0.3, 0.5, (2.0, 0.1, 1.2), m=M['acero_o'])
        for k in range(5):
            cil(f'aleta_mg{k}', 0.42, 0.03, (0, 0, -0.18 + k * 0.09), m=M['aluminio']).parent = mg
        cil('antena', 0.05, 0.4, (0, 0, 0.45), m=M['cobre']).parent = mg
        self.carcasa(caja_hueca('guia_ondas', 1.4, 2.3, -0.25, 0.25, 1.5, 1.9, 0.03, M['aluminio']))
        caja('transformador_mo', 1.7, 2.4, -0.5, 0.6, 0.1, 0.7, mat('trafo', (0.3, 0.3, 0.32), 0.6, 0.5))
        self.plato = vacio('plato_piv', (0, 0, 0.2))
        pl = cil('plato_mo', 0.85, 0.04, (0, 0, 0.05), m=mat('cristal_mo', (0.85, 0.9, 0.95), 0, 0.05, alfa=0.6))
        pl.parent = self.plato
        self.CALOR = mat('taza_m', (0.8, 0.2, 0.15), 0, 0.3, (1, 0.35, 0.05), 0.0)
        ta = tubo('taza', 0.32, 0.27, 0.6, (0.35, 0, 0.4), self.CALOR, fondo=True)
        ta.parent = self.plato
        anillo_asa = bpy.ops.mesh.primitive_torus_add(major_radius=0.15, minor_radius=0.04, location=(0.7, 0, 0.42), rotation=(math.pi / 2, 0, 0))
        bpy.context.object.name = 'asa'
        poner(bpy.context.object, self.CALOR).parent = self.plato
        AGUA = mat('agua_mo', (0.2, 0.5, 0.9), 0, 0.1, alfa=0.7)
        cil('agua_taza', 0.27, 0.4, (0.35, 0, 0.35), m=AGUA).parent = self.plato
        self.moleculas = []
        for k in range(6):
            mo = esfera('molecula' if k == 0 else f'molecula{k}', 0.05, (0.35 + 0.15 * math.cos(k), 0.15 * math.sin(k), 0.3 + 0.05 * k), M['rojo'], 12)
            for s in (-1, 1):
                esfera(f'h{k}{s}', 0.03, (s * 0.05, 0, 0.03), M['blanco'], 10).parent = mo
            mo.parent = self.plato
            self.moleculas.append((mo, V(*mo.location)))
        self.ONDA = mat('onda_mo', (1, 0.85, 0.2), 0, 0.3, (1, 0.85, 0.2), 0.8)
        self.ondas = []
        for k in range(4):
            pts = [(1.4 - i * 0.12, -0.1 * k, 1.5 + 0.12 * math.sin(i * 1.3 + k)) for i in range(24)]
            o = curva(f'onda_mo{k}', pts, 0.015, self.ONDA)
            self.ondas.append(o)
        self.vapor = [esfera(f'vapor{k}', 0.08, (0, 0, -60), mat('vapor', (1, 1, 1), 0, 0.5, alfa=0.35), 12) for k in range(5)]
        for o, d in ((self._carcasas[0], (0, 2.2, 0)), (mg, (1.3, 0, 0.8)), (self.plato, (0, -1.4, -0.6))):
            self.separa(o, d)
        self.ang = 0.0

    def animar(self, a, p, t, f):
        on = a not in ('despiece', 'lejos')
        self.ang += (0.8 if on else 0) / FPS
        self.plato.rotation_euler = (0, 0, self.ang)
        clave(self.plato, 'rotation_euler', f)
        brillo(self.LUZ, (1, 0.8, 0.45), 0.6 if on else 0, f)
        ver = on and a not in ('general', 'moleculas')
        for k, o in enumerate(self.ondas):
            u = (t * 0.7 + k / 4) % 1.0
            o.location = (-u * 1.4, 0.15 * k * math.sin(t + k), -u * 1.1 * (1 if k % 2 else 0.6)) if ver else (0, 0, -60)
            clave(o, 'location', f)
        agita = 0.04 if a in ('moleculas', 'funciona', 'de_cerca') else 0.01
        for k, (mo, base) in enumerate(self.moleculas):
            mo.location = base + V(math.sin(t * 40 + k), math.cos(t * 37 + 2 * k), math.sin(t * 33 + k * 3)) * agita
            mo.rotation_euler = (t * 20 + k, t * 15, 0)
            clave(mo, 'location', f)
            clave(mo, 'rotation_euler', f)
        brillo(self.CALOR, (1, 0.35, 0.05), 0.35 * suave(p) if a in ('funciona', 'moleculas', 'de_cerca') else 0.0, f)
        for k, v in enumerate(self.vapor):
            u = (t * 0.4 + k / 5) % 1.0
            mx = V(0.35 * math.cos(self.ang), 0.35 * math.sin(self.ang), 0.2 + 0.75 + u * 0.7)
            v.location = mx if a in ('de_cerca', 'funciona') else V(0, 0, -60)
            v.scale = (1 + u, 1 + u, 1 + u)
            clave(v, 'location', f)
            clave(v, 'scale', f)

    def plano(self, a, p, q, t):
        if a == 'magnetron':
            return lerp(V(3.6, -2.6, 2.4), V(3.3, -2.2, 2.2), q), V(2.0, 0, 1.2), 45
        if a in ('moleculas', 'de_cerca'):
            return lerp(V(0.0, -1.5, 1.4), V(0.1, -1.2, 1.2), q), V(0.25, 0, 0.6), 50
        if a == 'plato':
            return lerp(V(-1.2, -2.4, 2.6), V(-1.0, -2.0, 2.3), q), V(0, 0, 0.4), 45
        return None
