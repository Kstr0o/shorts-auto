"""Sitios en 3D para las escenas de los Y si (la capa `escenario` de lab.py): maquetas de juguete con luz de dia, tarde o noche.

    sitio(raiz, lugar, hora) -> (color_cielo, fuerza_cielo, [soles])
Todo cuelga de `raiz`. El suelo esta en z=0; la accion (prota y objetos) pasa hacia y=-1.2 y la camara mira desde -y,
asi que los muebles van detras (y > 0) o a los lados (|x| > 1.8) para no tapar.
"""
import bpy, math, random
import comun
from comun import V

_M = {}


def M(nombre, hexa, rug=0.55, metal=0.0, emis=None, fuerza=0.0, vidrio=0.0):
    k = (nombre, hexa, emis, fuerza)
    if k not in _M:
        import muneco
        _M[k] = comun.mat(nombre, muneco.lineal(hexa), metal, rug, muneco.lineal(emis) if emis else None, fuerza, vidrio)
    return _M[k]


def suelo_dibujo(nombre, hex1, hex2, tipo='tablas'):
    """Suelo con dibujo: 'tablas' de madera o 'baldosa' (cuadros)."""
    k = ('dibujo', nombre)
    if k in _M:
        return _M[k]
    import muneco
    m = comun.mat(nombre, muneco.lineal(hex1), 0, 0.55)
    nt = m.node_tree
    co = nt.nodes.new('ShaderNodeTexCoord')
    if tipo == 'tablas':
        tx = nt.nodes.new('ShaderNodeTexBrick')
        tx.offset = 0.5
        tx.inputs['Color1'].default_value = (*muneco.lineal(hex1), 1)
        tx.inputs['Color2'].default_value = (*muneco.lineal(hex2), 1)
        tx.inputs['Mortar'].default_value = (*[c * 0.6 for c in muneco.lineal(hex2)], 1)
        tx.inputs['Scale'].default_value = 1.0
        tx.inputs['Mortar Size'].default_value = 0.006
        tx.inputs['Brick Width'].default_value = 1.3
        tx.inputs['Row Height'].default_value = 0.2
    else:
        tx = nt.nodes.new('ShaderNodeTexChecker')
        tx.inputs['Color1'].default_value = (*muneco.lineal(hex1), 1)
        tx.inputs['Color2'].default_value = (*muneco.lineal(hex2), 1)
        tx.inputs['Scale'].default_value = 1.25
    nt.links.new(co.outputs['Object'], tx.inputs['Vector'])
    nt.links.new(tx.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    _M[k] = m
    return m


class Obra:
    """Ayudante para construir colgando todo de la raiz del sitio."""

    def __init__(self, raiz, hora):
        self.r, self.hora = raiz, hora
        self.noche = hora == 'noche'

    def P(self, o):
        o.parent = self.r
        o.matrix_parent_inverse.identity()
        return o

    def bloque(self, n, x0, x1, y0, y1, z0, z1, m, bis=0.025):
        o = comun.caja(n, x0, x1, y0, y1, z0, z1, m)
        if bis:
            comun.biselar(o, bis, 3)
        return self.P(o)

    def cil(self, n, r, z0, z1, x, y, m, v=32):
        return self.P(comun.cil(n, r, z1 - z0, (x, y, (z0 + z1) / 2), m=m, v=v))

    def bola(self, n, r, loc, m, esc=(1, 1, 1)):
        o = comun.esfera(n, r, loc, m, 32)
        o.scale = esc
        return self.P(o)

    def luz(self, n, tipo, loc, energia, color, tam=1.0, mira=None):
        o = comun.luz(n, tipo, loc, energia, color, tam, mira)
        return self.P(o)

    # ---- piezas que se repiten ----
    def cielo_hex(self):
        return {'dia': '#9fd2ff', 'tarde': '#ffb36b', 'noche': '#1b2a5a'}[self.hora]

    def ventana(self, x, z, an, al, y, marco='#ffffff'):
        mm = M('marco', marco, 0.4)
        vid = M('vidrio_' + self.hora, self.cielo_hex(), 0.1, emis=self.cielo_hex(), fuerza=0.6 if self.noche else 2.5)
        self.bloque('vidrio', x - an / 2, x + an / 2, y - 0.01, y + 0.01, z, z + al, vid, 0)
        g = 0.07
        for a in ((x - an / 2 - g, x - an / 2, z - g, z + al + g), (x + an / 2, x + an / 2 + g, z - g, z + al + g),
                  (x - an / 2, x + an / 2, z - g, z), (x - an / 2, x + an / 2, z + al, z + al + g),
                  (x - 0.025, x + 0.025, z, z + al)):
            self.bloque('marco', a[0], a[1], y - 0.06, y + 0.02, a[2], a[3], mm, 0.01)

    def lampara(self, x, y, z, color='#ffd9a0', fuerza=1.0):
        """Bombilla con pantalla; de noche alumbra."""
        self.bola('pantalla', 0.16, (x, y, z), M('pantalla', '#fff1d6', 0.5, emis='#ffd9a0', fuerza=4 if self.noche else 0.3), (1, 1, 0.8))
        if z > 2.5:   # de techo: con su cable
            self.cil('cable', 0.012, z + 0.1, 7, x, y, M('cable', '#2b3550', 0.5))
        if self.noche:
            self.luz('lamp', 'POINT', (x, y - 0.1, z - 0.05), 320 * fuerza, (1, 0.78, 0.5), 0.2)

    def planta(self, x, y, s=1.0):
        self.cil('maceta', 0.16 * s, 0, 0.3 * s, x, y, M('maceta', '#d9774b', 0.6))
        for i, (dx, dz, r) in enumerate(((0, 0.55, 0.22), (-0.12, 0.42, 0.16), (0.13, 0.45, 0.17), (0.03, 0.72, 0.14))):
            self.bola('hoja', r * s, (x + dx * s, y, dz * s), M('hoja', '#4cc06f', 0.6))

    def cuadro(self, x, z, an, al, y, hexa):
        self.bloque('cuadro', x - an / 2, x + an / 2, y - 0.04, y, z, z + al, M('marco_cuadro', '#3a2a4a', 0.5), 0.01)
        self.bloque('lamina', x - an / 2 + 0.05, x + an / 2 - 0.05, y - 0.05, y - 0.04, z + 0.05, z + al - 0.05, M('lamina' + hexa, hexa, 0.7), 0)

    def arbol(self, x, y, s=1.0, hoja='#4cc06f'):
        self.cil('tronco', 0.12 * s, 0, 1.4 * s, x, y, M('tronco', '#8a5a3c', 0.7))
        for dx, dz, r in ((0, 1.9, 0.75), (-0.45, 1.55, 0.5), (0.45, 1.6, 0.52), (0.1, 2.4, 0.5)):
            self.bola('copa', r * s, (x + dx * s, y, dz * s), M('copa' + hoja, hoja, 0.65))

    def farola(self, x, y):
        self.cil('farola', 0.06, 0, 3.6, x, y, M('farola', '#2b3550', 0.4, metal=0.6))
        self.bola('farol', 0.2, (x, y, 3.7), M('farol', '#fff4d6', 0.3, emis='#ffd9a0', fuerza=8 if self.noche else 0.2), (1, 1, 0.8))
        if self.noche:
            self.luz('farol', 'POINT', (x, y - 0.2, 3.5), 900, (1, 0.8, 0.55), 0.3)

    def pared_y_suelo(self, pared, suelo, fondo=2.2, zocalo='#ffffff', dibujo=None):
        m = suelo_dibujo('suelo_' + suelo + str(dibujo), suelo, dibujo[0], dibujo[1]) if dibujo else M('suelo' + suelo, suelo, 0.5)
        self.bloque('suelo', -7, 7, -12, fondo, -0.2, 0, m, 0)
        self.bloque('pared', -7, 7, fondo, fondo + 0.2, 0, 6, M('pared' + pared, pared, 0.85), 0)
        self.bloque('zocalo', -7, 7, fondo - 0.04, fondo, 0, 0.12, M('zocalo', zocalo, 0.5), 0.01)
        # luz de dentro: techo blando + la ventana
        self.luz('techo', 'AREA', (0, -1.5, 3.4), 350 if not self.noche else 260, (1, 0.95, 0.88) if not self.noche else (1, 0.85, 0.65), 4, (0, -1.2, 0))


def _sol(o, hora, interior):
    if hora == 'noche':
        o.luz('luna', 'SUN', (0, 0, 10), 0.8, (0.55, 0.65, 1.0), mira=(2, 6, 0))
        return
    col = (1, 0.95, 0.85) if hora == 'dia' else (1, 0.62, 0.35)
    alto = 8 if hora == 'dia' else 2.5
    o.luz('sol', 'SUN', (-6, -4, alto), 3.2 if not interior else 2.2, col, mira=(0, 0, 0))


def salon(o):
    o.pared_y_suelo('#f4d7b5', '#b9825a', dibujo=('#a8724d', 'tablas'))
    o.ventana(-0.6, 1.0, 1.6, 1.5, 2.17)
    o.cuadro(1.7, 1.6, 0.9, 0.7, 2.17, '#35e0c2')
    # sofa
    sof = M('sofa', '#4a6cd4', 0.75)
    o.bloque('sofa_base', -2.9, -1.3, 0.9, 1.9, 0.15, 0.55, sof, 0.08)
    o.bloque('sofa_resp', -2.9, -1.3, 1.6, 1.95, 0.5, 1.1, sof, 0.1)
    for x in (-2.95, -1.45):
        o.bloque('sofa_brazo', x, x + 0.2, 0.9, 1.95, 0.15, 0.8, sof, 0.08)
    o.bloque('cojin', -2.5, -1.95, 1.35, 1.55, 0.55, 0.95, M('cojin', '#ffd60a', 0.8), 0.07)
    # mueble de la tele
    o.bloque('mueble', 1.0, 3.2, 1.5, 2.1, 0, 0.6, M('mueble', '#ffffff', 0.4), 0.03)
    o.bloque('tele', 1.3, 2.9, 1.85, 1.95, 0.75, 1.65, M('tele', '#1b2340', 0.2), 0.03)
    o.bloque('pantalla', 1.36, 2.84, 1.84, 1.85, 0.8, 1.6, M('pantalla_tv', '#2f7fe0', 0.2, emis='#5aa8ff', fuerza=2.5 if o.noche else 0.8), 0)
    o.cil('pie_lampara', 0.03, 0, 1.6, 3.4, 1.2, M('metal', '#2b3550', 0.3, metal=0.7))
    o.lampara(3.4, 1.2, 1.7)
    o.bloque('alfombra', -2.2, 2.2, -3.2, 1.0, 0, 0.015, M('alfombra', '#ff9f43', 0.9), 0)
    o.planta(-3.5, 1.6)


def dormitorio(o):
    o.pared_y_suelo('#c9d8ff', '#c49a74', dibujo=('#b38a64', 'tablas'))
    o.ventana(1.4, 1.1, 1.3, 1.4, 2.17)
    # cama
    o.bloque('cama', -3.2, -0.9, -0.2, 2.1, 0.1, 0.45, M('cama', '#8a5a3c', 0.6), 0.04)
    o.bloque('cabecero', -3.2, -0.9, 1.95, 2.15, 0.1, 1.2, M('cama', '#8a5a3c', 0.6), 0.05)
    o.bloque('colchon', -3.1, -1.0, -0.1, 2.0, 0.45, 0.65, M('sabana', '#ffffff', 0.8), 0.07)
    o.bloque('manta', -3.12, -0.98, -0.12, 1.2, 0.5, 0.7, M('manta', '#9b6bff', 0.85), 0.08)
    o.bloque('almohada', -2.9, -1.2, 1.45, 1.9, 0.62, 0.85, M('almohada', '#f1f6ff', 0.85), 0.09)
    # mesilla y lampara
    o.bloque('mesilla', -0.7, -0.1, 1.5, 2.1, 0, 0.6, M('mueble', '#ffffff', 0.4), 0.03)
    o.cil('pie_lampara', 0.03, 0.6, 0.95, -0.4, 1.8, M('metal', '#2b3550', 0.3, metal=0.7))
    o.lampara(-0.4, 1.8, 1.0)
    # armario
    o.bloque('armario', 2.4, 3.8, 1.3, 2.15, 0, 2.3, M('armario', '#f4d7b5', 0.5), 0.03)
    o.bloque('puerta_arm', 3.08, 3.12, 1.27, 1.3, 0.1, 2.2, M('marco_cuadro', '#3a2a4a', 0.5), 0)
    o.bloque('alfombra', -0.5, 2.0, -2.8, 0.5, 0, 0.015, M('alfombra_d', '#35e0c2', 0.9), 0)
    o.cuadro(-2.05, 1.55, 0.8, 0.55, 2.17, '#ff9f43')


def cocina(o):
    o.pared_y_suelo('#fff1d6', '#e6ecf7', dibujo=('#9fb0d8', 'baldosa'))
    # azulejos detras de la encimera
    o.bloque('azulejo', -4, 4, 2.1, 2.17, 0.9, 1.6, M('azulejo', '#35e0c2', 0.25), 0)
    enc = M('encimera', '#ffffff', 0.4)
    o.bloque('muebles_bajos', -4, 4, 1.4, 2.15, 0, 0.88, M('mueble_coc', '#4a6cd4', 0.5), 0.03)
    o.bloque('encimera', -4.05, 4.05, 1.35, 2.17, 0.88, 0.95, enc, 0.01)
    o.bloque('fogon', -0.8, 0.4, 1.5, 2.05, 0.95, 0.98, M('fogon', '#1b2340', 0.2), 0.01)
    for x in (-0.5, 0.1):
        o.cil('quemador', 0.14, 0.98, 1.0, x, 1.78, M('quemador', '#3a3a3a', 0.4, metal=0.6))
    o.bloque('nevera', 2.6, 3.8, 1.3, 2.15, 0, 2.2, M('nevera', '#e8eef8', 0.3), 0.06)
    o.bloque('tirador', 2.7, 2.75, 1.26, 1.3, 1.1, 1.7, M('metal', '#2b3550', 0.3, metal=0.7), 0.01)
    o.bloque('muebles_altos', -4, 2.4, 1.85, 2.15, 1.75, 2.5, M('mueble_coc', '#4a6cd4', 0.5), 0.03)
    o.ventana(-2.6, 1.1, 1.0, 0.55, 2.17)
    o.cil('olla', 0.22, 0.98, 1.3, 0.1, 1.78, M('olla', '#ff5a5f', 0.3))
    o.lampara(0, 0.8, 3.0)


def bano(o):
    o.pared_y_suelo('#dff4ff', '#ffffff', dibujo=('#cfe6ff', 'baldosa'))
    for i in range(14):
        for j in range(6):
            if (i + j) % 2 == 0:
                o.bloque('azul', -3.5 + i * 0.5, -3.0 + i * 0.5, 2.18, 2.19, j * 0.5, j * 0.5 + 0.5, M('azulejo_b', '#8fd3ff', 0.2), 0)
    o.bloque('banera', -3.6, -1.2, 1.2, 2.15, 0, 0.6, M('loza', '#ffffff', 0.2), 0.12)
    o.bloque('agua', -3.45, -1.35, 1.32, 2.0, 0.5, 0.52, M('agua', '#8fd3ff', 0.05, vidrio=0.5), 0)
    o.bloque('lavabo', 1.4, 2.4, 1.6, 2.15, 0.8, 0.95, M('loza', '#ffffff', 0.2), 0.06)
    o.cil('pie_lavabo', 0.12, 0, 0.8, 1.9, 1.9, M('loza', '#ffffff', 0.2))
    o.bloque('espejo', 1.45, 2.35, 2.12, 2.16, 1.2, 2.1, M('espejo', '#cfe6ff', 0.02, metal=1.0), 0.02)
    o.bloque('toalla', 2.9, 3.5, 2.05, 2.15, 0.8, 1.5, M('toalla', '#ff9f43', 0.9), 0.04)


def oficina(o):
    o.pared_y_suelo('#e6ecf7', '#9fb0d8', dibujo=('#8a9cc6', 'tablas'))
    o.ventana(-1.9, 1.0, 1.8, 1.6, 2.17)
    for i in range(6):   # persiana
        o.bloque('lama', -2.8, -1.0, 2.05, 2.08, 1.35 + i * 0.22, 1.38 + i * 0.22, M('lama', '#ffffff', 0.4), 0)
    o.bloque('mesa', 0.6, 3.2, 1.0, 2.0, 0.72, 0.78, M('mesa_of', '#ffffff', 0.35), 0.02)
    for x in (0.7, 3.05):
        o.bloque('pata', x, x + 0.06, 1.05, 1.95, 0, 0.72, M('metal', '#2b3550', 0.3, metal=0.7), 0.01)
    o.bloque('monitor', 1.3, 2.5, 1.55, 1.62, 0.95, 1.65, M('tele', '#1b2340', 0.2), 0.02)
    o.bloque('pantalla', 1.35, 2.45, 1.54, 1.55, 1.0, 1.6, M('pantalla_of', '#35e0c2', 0.2, emis='#7ff0dc', fuerza=1.5), 0)
    o.cil('pie_monitor', 0.04, 0.78, 0.95, 1.9, 1.6, M('metal', '#2b3550', 0.3, metal=0.7))
    o.bloque('silla', 1.4, 2.2, 0.1, 0.8, 0.45, 0.55, M('silla', '#ff5a5f', 0.6), 0.04)
    o.bloque('respaldo', 1.4, 2.2, 0.0, 0.1, 0.5, 1.15, M('silla', '#ff5a5f', 0.6), 0.04)
    o.bloque('estanteria', -4.2, -3.0, 1.6, 2.15, 0, 2.4, M('mueble', '#ffffff', 0.4), 0.02)
    cols = ['#ff5a5f', '#ffd60a', '#4a6cd4', '#35e0c2', '#9b6bff']
    for j in range(3):
        for i in range(5):
            o.bloque('carpeta', -4.1 + i * 0.22, -3.92 + i * 0.22, 1.65, 1.95, 0.3 + j * 0.75, 0.75 + j * 0.75, M('carpeta' + cols[(i + j) % 5], cols[(i + j) % 5], 0.6), 0.01)
    o.planta(3.7, 1.6, 1.2)


def laboratorio(o):
    o.pared_y_suelo('#cfeaf7', '#e6ecf7', dibujo=('#b9c7e0', 'baldosa'))
    o.bloque('franja', -7, 7, 2.15, 2.18, 1.0, 1.15, M('franja', '#35e0c2', 0.4), 0)
    o.bloque('franja2', -7, 7, 2.15, 2.18, 2.9, 3.0, M('franja2', '#4a6cd4', 0.4), 0)
    # campana de gases y microscopio
    o.bloque('campana', 2.4, 4.2, 1.5, 2.15, 0.98, 2.6, M('campana', '#e8eef8', 0.3), 0.04)
    o.bloque('cristal_c', 2.5, 4.1, 1.47, 1.5, 1.05, 2.0, M('vidrio_c', '#cfe6ff', 0.05, vidrio=0.8), 0.01)
    o.cil('micro_base', 0.14, 0.98, 1.03, -0.9, 1.7, M('micro', '#2b3550', 0.3, metal=0.5))
    o.cil('micro_tubo', 0.05, 1.03, 1.5, -0.9, 1.8, M('micro', '#2b3550', 0.3, metal=0.5))
    o.bola('micro_ojo', 0.07, (-0.9, 1.75, 1.55), M('micro', '#2b3550', 0.3, metal=0.5))
    o.bloque('banco', -4, 4, 1.3, 2.15, 0, 0.9, M('banco_lab', '#e8eef8', 0.4), 0.03)
    o.bloque('encimera_lab', -4.05, 4.05, 1.25, 2.17, 0.9, 0.98, M('encimera_lab', '#1b2340', 0.3), 0.01)
    random.seed(4)
    liquidos = ['#35e0c2', '#ff5a5f', '#9b6bff', '#ffd60a', '#2f7fe0']
    vidrio = M('vidrio_lab', '#ffffff', 0.05, vidrio=1.0)
    for i, x in enumerate((-3.3, -2.8, -2.4, 2.3, 2.75, 3.3)):
        r, h = random.uniform(0.09, 0.14), random.uniform(0.3, 0.55)
        o.cil('frasco', r, 0.98, 0.98 + h, x, 1.7, vidrio)
        c = liquidos[i % 5]
        o.cil('liquido', r * 0.85, 0.99, 0.98 + h * 0.6, x, 1.7, M('liq' + c, c, 0.2, emis=c, fuerza=1.2))
    o.bloque('pizarra', -1.4, 1.4, 2.12, 2.16, 1.4, 2.6, M('pizarra', '#ffffff', 0.3), 0.02)
    for j, w in enumerate((1.8, 1.2, 1.5)):
        o.bloque('trazo', -1.1, -1.1 + w, 2.1, 2.11, 2.3 - j * 0.3, 2.34 - j * 0.3, M('trazo', '#2f7fe0', 0.5), 0)
    o.bloque('estante', -4, -1.8, 1.9, 2.15, 1.9, 1.95, M('mueble', '#ffffff', 0.4), 0.01)
    for i in range(5):
        c = liquidos[i]
        o.cil('bote', 0.08, 1.95, 2.25, -3.8 + i * 0.4, 2.02, M('bote' + c, c, 0.3))
    o.lampara(0, 0.5, 3.2)


def hospital(o):
    o.pared_y_suelo('#d7f3ee', '#e6ecf7', dibujo=('#c9d8e8', 'baldosa'))
    o.ventana(2.4, 1.1, 1.2, 1.3, 2.17)
    o.bloque('cama_h', -3.4, -1.0, 0.0, 2.1, 0.45, 0.7, M('sabana', '#ffffff', 0.8), 0.06)
    o.bloque('manta_h', -3.42, -0.98, -0.02, 1.3, 0.55, 0.75, M('manta_h', '#8fd3ff', 0.85), 0.07)
    o.bloque('almohada', -3.1, -1.3, 1.5, 1.95, 0.7, 0.88, M('almohada', '#f1f6ff', 0.85), 0.08)
    met = M('metal', '#2b3550', 0.3, metal=0.7)
    for x in (-3.4, -1.05):
        o.bloque('barra', x, x + 0.05, -0.05, 2.1, 0.2, 0.9, met, 0.01)
    o.bloque('monitor_h', -0.7, 0.3, 1.9, 2.05, 1.5, 2.2, M('tele', '#1b2340', 0.2), 0.03)
    o.bloque('pantalla_h', -0.65, 0.25, 1.88, 1.9, 1.55, 2.15, M('pantalla_h', '#0c1838', 0.2), 0)
    pts = [(-0.6 + i * 0.05, 1.86, 1.85 + (0.18 if i == 8 else -0.12 if i == 9 else 0)) for i in range(17)]
    import muneco
    o.P(muneco.tubo('latido', pts, 0.012, M('verde', '#4cc06f', 0.3, emis='#6bff9a', fuerza=5)))
    o.cil('gotero', 0.025, 0, 2.0, 0.0, 1.0, met)
    o.bloque('bolsa', -0.12, 0.12, 0.95, 1.05, 1.6, 1.95, M('bolsa', '#cfe6ff', 0.1, vidrio=0.5), 0.04)
    for i in range(8):   # cortina
        x = 3.2 + i * 0.12
        o.bloque('cortina', x, x + 0.1, 1.6 + (i % 2) * 0.08, 1.7 + (i % 2) * 0.08, 0, 2.6, M('cortina', '#9fb0d8', 0.9), 0.03)
    o.lampara(0, 0.0, 3.2)


def clase(o):
    o.pared_y_suelo('#fff1d6', '#c49a74', dibujo=('#b38a64', 'tablas'))
    o.bloque('pizarra_c', -2.3, 2.3, 2.12, 2.17, 1.0, 2.4, M('encerado', '#1f4d3a', 0.6), 0.02)
    o.bloque('marco_p', -2.4, 2.4, 2.1, 2.17, 0.92, 1.0, M('mueble', '#8a5a3c', 0.5), 0.01)
    for j, w in enumerate((2.2, 1.4, 1.8)):
        o.bloque('tiza', -2.0, -2.0 + w, 2.1, 2.11, 2.1 - j * 0.35, 2.14 - j * 0.35, M('tiza', '#f1f6ff', 0.8), 0)
    for x in (-3.6, 3.0):
        o.bloque('pupitre', x, x + 0.9, 0.4, 1.0, 0.7, 0.76, M('mesa_c', '#ffd9a0', 0.5), 0.02)
        o.bloque('pata', x + 0.4, x + 0.5, 0.65, 0.75, 0, 0.7, M('metal', '#2b3550', 0.3, metal=0.7), 0.01)
    o.cil('reloj', 0.3, 2.1, 2.15, 3.0, 2.15, M('reloj', '#ffffff', 0.3)).rotation_euler = (math.pi / 2, 0, 0)


def calle(o):
    gris = suelo_dibujo('acera', '#c9cfdb', '#b8bfcf', 'baldosa')
    o.bloque('acera', -9, 9, -12, 0.6, -0.3, 0, gris, 0)
    o.bloque('bordillo', -9, 9, 0.55, 0.7, -0.3, 0.0, M('bordillo', '#9fb0d8', 0.7), 0.02)
    o.bloque('asfalto', -30, 30, 0.7, 6.5, -0.3, -0.14, M('asfalto', '#3a4256', 0.9), 0)
    for i in range(-6, 7):
        o.bloque('raya', i * 2.4, i * 2.4 + 1.2, 3.5, 3.7, -0.14, -0.13, M('raya', '#ffffff', 0.6), 0)
    o.bloque('acera2', -30, 30, 6.5, 8.5, -0.3, 0, gris, 0)
    random.seed(7)
    cols = ['#ff9f43', '#4a6cd4', '#f4d7b5', '#35e0c2', '#ff5a5f', '#9b6bff', '#ffd60a']
    x = -16.0
    i = 0
    while x < 16:
        an = random.uniform(2.6, 4.2)
        al = random.uniform(3.0, 5.6)
        c = cols[i % len(cols)]
        o.bloque('edificio', x, x + an - 0.15, 8.5, 12, 0, al, M('edif' + c, c, 0.75), 0.05)
        ven = M('ventana_c' + o.hora, o.cielo_hex(), 0.1, emis='#ffd9a0' if o.noche else o.cielo_hex(), fuerza=3 if o.noche else 0.4)
        for fz in range(int((al - 1) // 1.4)):
            for fx in range(int((an - 0.6) // 0.9)):
                if o.noche and random.random() < 0.45:
                    continue
                vx, vz = x + 0.45 + fx * 0.9, 1.2 + fz * 1.4
                o.bloque('ven', vx, vx + 0.5, 8.46, 8.5, vz, vz + 0.75, ven, 0)
        x += an
        i += 1
    # al fondo, mas ciudad azulada para que se vea lejos
    for k in range(9):
        bx, ba = -20 + k * 5 + random.uniform(-1, 1), random.uniform(7, 14)
        o.bloque('lejos', bx, bx + random.uniform(2.5, 4), 26, 29, 0, ba, M('lejos' + o.hora, '#9fb0d8' if not o.noche else '#2b3550', 0.9), 0)
    for fx in (-2.7, 2.9):
        o.farola(fx, 0.35)
    # banco y papelera en esta acera
    o.bloque('banco_asiento', -4.6, -3.2, 0.0, 0.45, 0.45, 0.52, M('madera', '#c98f4a', 0.6), 0.02)
    o.bloque('banco_resp', -4.6, -3.2, 0.42, 0.5, 0.55, 0.95, M('madera', '#c98f4a', 0.6), 0.02)
    o.cil('papelera', 0.22, 0, 0.8, 3.9, 0.2, M('papelera', '#35a058', 0.5))
    o.arbol(-4.2, 7.4, 0.9)
    o.arbol(4.6, 7.4, 1.0)
    # coche aparcado al otro lado de la calle
    car = M('coche', '#ff5a5f', 0.3)
    o.bloque('coche', 3.0, 5.4, 5.0, 6.2, 0.15, 0.75, car, 0.15)
    o.bloque('cabina', 3.5, 4.9, 5.1, 6.1, 0.7, 1.15, car, 0.15)
    o.bloque('lunas', 3.55, 4.85, 5.08, 6.12, 0.75, 1.1, M('lunas', '#1b2340', 0.1), 0.1)
    for rx in (3.5, 4.9):
        for ry in (4.98, 6.12):
            r = o.cil('rueda', 0.24, -0.1, 0.1, 0, 0, M('rueda', '#1b2340', 0.6))
            r.rotation_euler = (math.pi / 2, 0, 0)
            r.location = (rx, ry, 0.1)


def parque(o):
    o.bloque('cesped', -40, 40, -12, 60, -0.2, 0, M('cesped', '#5fcf7a', 0.85), 0)
    o.bloque('camino', -1.4, 1.4, -12, 60, -0.2, 0.01, M('camino', '#e2b06a', 0.9), 0)
    for (x, y, s) in ((-3.4, 2.5, 1.1), (3.6, 3.5, 1.2), (-6, 8, 1.4), (7, 10, 1.5), (-1.8, 14, 1.3), (3.5, 18, 1.4)):
        o.arbol(x, y, s)
    o.bloque('banco_asiento', 2.2, 3.8, 0.8, 1.3, 0.45, 0.52, M('madera', '#c98f4a', 0.6), 0.02)
    o.bloque('banco_resp', 2.2, 3.8, 1.25, 1.32, 0.55, 0.95, M('madera', '#c98f4a', 0.6), 0.02)
    for x in (2.3, 3.6):
        o.bloque('banco_pata', x, x + 0.08, 0.85, 1.25, 0, 0.45, M('metal', '#2b3550', 0.3, metal=0.7), 0.01)
    for x, y in ((-2.5, 0.8), (-2.0, 1.2), (5.5, 1.5)):
        o.bola('arbusto', 0.45, (x, y, 0.3), M('arbusto', '#35a058', 0.7), (1.3, 1, 0.8))
    for x, y, r in ((-25, 45, 14), (10, 55, 18), (35, 50, 15)):
        o.bola('colina', r, (x, y, -r * 0.6), M('colina', '#7fd68f', 0.9))
    o.farola(-2.6, 0.2)


def playa(o):
    o.bloque('arena', -40, 40, -12, 3, -0.2, 0, M('arena', '#f3cf8f', 0.9), 0)
    o.bloque('orilla', -40, 40, 3, 4, -0.25, -0.05, M('orilla', '#e2b06a', 0.7), 0)
    o.bloque('mar', -400, 400, 3.5, 400, -0.3, -0.08, M('mar', '#2f9fe0', 0.08), 0)
    o.cil('palo', 0.04, 0, 2.2, 2.8, 0.8, M('palo', '#ffffff', 0.4))
    sombr = comun.cil('sombrilla', 1.3, 0.35, (2.8, 0.8, 2.2), m=M('sombrilla', '#ff5a5f', 0.6), v=12)
    sombr.scale = (1, 1, 1)
    o.P(sombr)
    bpy.context.view_layer.objects.active = sombr
    o.bloque('toalla', 1.4, 3.6, -0.6, 0.4, 0, 0.03, M('toalla_p', '#35e0c2', 0.9), 0.01)
    o.cil('tronco_p', 0.15, 0, 3.8, -3.4, 2.0, M('tronco', '#8a5a3c', 0.7))
    for a in range(6):
        ang = a * math.pi / 3
        o.bola('hoja_p', 0.9, (-3.4 + math.cos(ang) * 0.8, 2.0 + math.sin(ang) * 0.5, 3.8), M('hoja', '#4cc06f', 0.6), (1.2, 0.5, 0.15))
    o.bola('pelota', 0.25, (-1.8, 0.3, 0.25), M('pelota', '#ffd60a', 0.4))


SITIOS = {'salon': salon, 'dormitorio': dormitorio, 'cocina': cocina, 'bano': bano, 'oficina': oficina, 'laboratorio': laboratorio,
          'hospital': hospital, 'clase': clase, 'calle': calle, 'parque': parque, 'playa': playa}
FUERA = {'calle', 'parque', 'playa'}


def sitio(raiz, lugar, hora='dia'):
    """Monta el sitio bajo raiz. Devuelve (color del cielo, fuerza) para el fondo del mundo en esa escena."""
    o = Obra(raiz, hora if hora in ('dia', 'tarde', 'noche') else 'dia')
    SITIOS.get(lugar, salon)(o)
    _sol(o, o.hora, lugar not in FUERA)
    import muneco
    cielo = muneco.lineal(o.cielo_hex())
    return cielo, (0.9 if o.hora == 'dia' else 0.6 if o.hora == 'tarde' else 0.25)
