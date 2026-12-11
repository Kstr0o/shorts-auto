"""Base de las maquetas de ingenieria (Shorts "como funciona por dentro"): Base y ademas

- corte: las carcasas que se registran con self.carcasa(o) tienen la mitad de delante abierta en todas las acciones menos
  CERRADAS; en 'por_dentro' el corte baja de arriba abajo. La cara cortada sale en naranja, como en los dibujos tecnicos.
  Las carcasas tienen que ser huecas (tubo() y caja_hueca()) para que dentro se vean las piezas.
- despiece: cada pieza registrada con self.separa(o, (dx, dy, dz)) se aparta esa distancia en la accion 'despiece'
  (usa delta_location, asi no choca con lo que mueva animar()).
- flujos: Flujo(...) son bolitas que corren por un camino (aire, agua, gasolina, corriente).
- self.M: materiales comunes (acero, acero_o, aluminio, laton, cobre, goma, rojo, azul, amarillo, verde, blanco, negro,
  plastico, vidrio, agua, fuego, corte, aire, gas).
Cada maqueta escribe ACCIONES y PIEZAS enteros (validar.py los lee sin abrir Blender). Los nombres de PIEZAS son nombres
de objetos de Blender: unicos y sin usar pivote, clave, contra, relleno, fondo, cam, mira ni cortador.
"""
import bpy, bmesh, math
from mathutils import Matrix, Vector
from comun import *
from mecanismos._base import Base


def materiales():
    return {
        'acero': mat('acero', (0.75, 0.77, 0.8), 1, 0.25),
        'acero_o': mat('acero_o', (0.3, 0.32, 0.36), 1, 0.4),
        'aluminio': mat('aluminio', (0.85, 0.86, 0.88), 1, 0.35),
        'laton': mat('laton', (0.83, 0.58, 0.22), 1, 0.25),
        'cobre': mat('cobre', (0.85, 0.42, 0.25), 1, 0.3),
        'goma': mat('goma', (0.03, 0.03, 0.035), 0, 0.8),
        'rojo': mat('rojo', (0.75, 0.06, 0.04), 0.2, 0.35),
        'azul': mat('azul', (0.04, 0.2, 0.62), 0.2, 0.35),
        'amarillo': mat('amarillo', (0.95, 0.62, 0.04), 0.1, 0.4),
        'verde': mat('verde', (0.1, 0.5, 0.18), 0.1, 0.4),
        'blanco': mat('blanco', (0.85, 0.85, 0.83), 0, 0.35),
        'negro': mat('negro', (0.02, 0.02, 0.025), 0.2, 0.45),
        'plastico': mat('plastico', (0.55, 0.57, 0.6), 0, 0.45),
        'vidrio': mat('vidrio', (0.9, 0.95, 1.0), 0, 0.03, vidrio=1.0, alfa=0.25),
        'agua': mat('agua', (0.15, 0.45, 0.85), 0, 0.1, (0.1, 0.4, 0.9), 0.15, alfa=0.75),
        'fuego': mat('fuego', (1, 0.4, 0.05), 0, 0.5, (1, 0.42, 0.06), 0.9),
        'corte': mat('corte', (0.9, 0.32, 0.08), 0, 0.6),
        'aire': mat('aire', (0.05, 0.25, 0.9), 0, 0.4, (0.1, 0.4, 1), 0.55),          # flujos de aire frio / agua
        'gas': mat('gas_cal', (1, 0.4, 0.05), 0, 0.4, (1, 0.38, 0.05), 0.8),           # flujos de gas caliente
    }


def tubo(nombre, r, r_int, alto, loc=(0, 0, 0), m=None, v=64, rot=(0, 0, 0), fondo=False, tapa=False):
    """Cilindro hueco (pared r - r_int); fondo/tapa cierran los extremos con el grosor de la pared."""
    o = cil(nombre, r, alto, (0, 0, 0), m=m, v=v)
    g = r - r_int
    z0 = -alto / 2 - 0.01 + (g if fondo else 0)
    z1 = alto / 2 + 0.01 - (g if tapa else 0)
    hueco = cil('h', r_int, z1 - z0, (0, 0, 0), v=v)
    hueco.location.z = (z0 + z1) / 2
    restar(o, [hueco])
    o.rotation_euler = rot
    o.location = loc
    return o


def caja_hueca(nombre, x0, x1, y0, y1, z0, z1, g=0.06, m=None, abierta_arriba=False):
    o = caja(nombre, x0, x1, y0, y1, z0, z1, m)
    restar(o, [caja('h', x0 + g, x1 - g, y0 + g, y1 - g, z0 + g, z1 + (0.1 if abierta_arriba else -g))])
    return o


def anillo(nombre, r, grosor, loc=(0, 0, 0), m=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=grosor, major_segments=64, minor_segments=12)
    o = bpy.context.object
    o.name = nombre
    liso(o)
    o.rotation_euler = rot
    o.location = loc
    return poner(o, m) if m else o


def muelle(nombre, r, alto, vueltas, grosor, m=None):
    """Muelle en espiral a lo largo de Z, de 0 a alto (escalar en Z para comprimirlo)."""
    pts = []
    n = int(vueltas * 24)
    for i in range(n + 1):
        a = i / 24 * 2 * math.pi
        pts.append((r * math.cos(a), r * math.sin(a), alto * i / n))
    return curva(nombre, pts, grosor, m, liso_=False)


def rueda_dentada(nombre, r, dientes, ancho, m=None, eje='Z', alto_diente=None):
    """Engranaje recto: disco con dientes de caja alrededor (centrado en el origen, eje Z o Y)."""
    h = alto_diente or r * 0.16
    o = cil(nombre, r - h * 0.5, ancho, (0, 0, 0), m=m, v=max(32, dientes * 2))
    for k in range(dientes):
        a = 2 * math.pi * k / dientes
        d = caja('d', -h * 0.55, h * 0.55, -r * math.pi / dientes * 0.5, r * math.pi / dientes * 0.5, -ancho / 2, ancho / 2)
        d.location = ((r - h * 0.3) * math.cos(a), (r - h * 0.3) * math.sin(a), 0)
        d.rotation_euler = (0, 0, a)
        md = o.modifiers.new('u', 'BOOLEAN')
        md.operation, md.object = 'UNION', d
        md.solver = 'FLOAT' if 'FLOAT' in md.bl_rna.properties['solver'].enum_items.keys() else 'FAST'   # Blender 5 lo llama FLOAT
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=md.name)
        bpy.data.objects.remove(d)
    if eje == 'Y':
        o.rotation_euler = (math.pi / 2, 0, 0)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.transform_apply(rotation=True)
    elif eje == 'X':
        o.rotation_euler = (0, math.pi / 2, 0)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.transform_apply(rotation=True)
    return o


def helice(nombre, n, r_in, r_out, cuerda, grosor=0.03, paso=0.6, m=None, eje='X', afilar=1.0, fase=0.0):
    """n palas radiales alrededor del eje (ventiladores, turbinas, helices, rodetes) en una sola malla.
    paso: giro de cada pala sobre si misma (0 = de canto al flujo, pi/2 = plana); afilar: cuerda en la punta / en la raiz."""
    bm = bmesh.new()
    rot_eje = {'X': Matrix.Identity(4), 'Y': Matrix.Rotation(math.pi / 2, 4, 'Z'), 'Z': Matrix.Rotation(-math.pi / 2, 4, 'Y')}[eje]
    caras = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    for k in range(n):
        T = rot_eje @ Matrix.Rotation(fase + 2 * math.pi * k / n, 4, 'X') @ Matrix.Rotation(paso, 4, 'Z')
        vs = [bm.verts.new(T @ Vector((x, y, z)))
              for z, c in ((r_in, cuerda), (r_out, cuerda * afilar)) for x in (-c / 2, c / 2) for y in (-grosor / 2, grosor / 2)]
        for cara in caras:
            bm.faces.new([vs[i] for i in cara])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return malla(nombre, bm, m)


def cono(nombre, r1, r2, prof, loc=(0, 0, 0), rot=(0, 0, 0), m=None, v=48):
    """Cono o tronco de cono a lo largo de Z (r1 abajo, r2 arriba)."""
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=prof, vertices=v)
    o = bpy.context.object
    o.name = nombre
    liso(o)
    o.rotation_euler = rot
    o.location = loc
    return poner(o, m) if m else o


def girar_alrededor(o, eje, a, centro=(0, 0, 0)):
    """Gira el objeto (posicion y orientacion) un angulo a alrededor de un eje 'X'/'Y'/'Z' que pasa por centro."""
    R = Matrix.Rotation(a, 3, eje)
    c = Vector(centro)
    o.location = c + R @ (Vector(o.location) - c)
    o.rotation_euler = (R @ o.rotation_euler.to_matrix()).to_euler()
    return o


class Flujo:
    """n bolitas que corren por un camino de puntos (cerrado o no). mover() en cada fotograma."""

    def __init__(self, nombre, pts, n, m, r=0.05, cerrado=False):
        self.pts = [V(*p) for p in pts]
        if cerrado:
            self.pts.append(self.pts[0])
        self.largos = [(b - a).length for a, b in zip(self.pts, self.pts[1:])]
        self.total = sum(self.largos)
        self.bolas = [esfera(f'{nombre}{i}', r, (0, 0, -80), m, 12) for i in range(n)]
        self.n = n

    def punto(self, u):
        d = (u % 1.0) * self.total
        for a, b, l in zip(self.pts, self.pts[1:], self.largos):
            if d <= l:
                return a.lerp(b, d / l if l else 0)
            d -= l
        return self.pts[-1]

    def mover(self, t, f, vel=0.25, visible=True, padre=None):
        for i, b in enumerate(self.bolas):
            b.location = self.punto(t * vel + i / self.n) if visible else V(0, 0, -80)
            clave(b, 'location', f)


class Maqueta(Base):
    GIRO = 0.0
    CERRADAS = ('general', 'lejos')     # acciones en las que la carcasa se ve entera
    ALEJA = 1.0                         # >1 aleja todas las camaras (objetos grandes)
    CERCA = 1.6                         # ninguna camara a menos de CERCA*TAM*ALEJA (lente 50) de lo que mira

    def __init__(self, opc):
        self._carcasas, self._sep = [], []
        self.M = materiales()
        super().__init__(opc)
        if self._carcasas:
            C, R = V(*self.CENTRO), self.TAM
            self.cortador = caja('cortador', C.x - 60, C.x + 60, C.y - 60, C.y, C.z - 60, C.z + 60, self.M['corte'])
            self.cortador.hide_render = True
            self.cortador.display_type = 'WIRE'
            self._alto_corte = 60 + 3 * R
            for o in self._carcasas:
                if self.M['corte'].name not in [s.name for s in o.data.materials if s]:
                    o.data.materials.append(self.M['corte'])
                md = o.modifiers.new('corte', 'BOOLEAN')
                md.operation, md.object, md.solver = 'DIFFERENCE', self.cortador, 'EXACT'
                if hasattr(md, 'material_mode'):
                    md.material_mode = 'TRANSFER'          # la cara cortada se pinta con el naranja del cortador

    def carcasa(self, o):
        self._carcasas.append(o)
        return o

    def separa(self, o, d):
        self._sep.append((o, V(*d)))
        return o

    def fotograma(self, b3d, p, t, f):
        r = super().fotograma(b3d, p, t, f)
        a = b3d['accion']
        if self._carcasas:
            if a == 'por_dentro':
                dz = (1 - suave((p - 0.1) / 0.5)) * self._alto_corte
            else:
                dz = self._alto_corte if a in self.CERRADAS else 0.0
            self.cortador.location = (0, 0, dz)
            clave(self.cortador, 'location', f)
        k = suave(p * 1.4) if a == 'despiece' else 0.0
        for o, d in self._sep:
            o.delta_location = d * k
            clave(o, 'delta_location', f)
        cam, mira, lente = r                             # ALEJA: todas un poco mas lejos; CERCA: sin planos pegados
        d = (V(*cam) - V(*mira)) * self.ALEJA
        minimo = self.CERCA * self.TAM * self.ALEJA * lente / 50
        if d.length < minimo:
            d *= minimo / d.length
        return V(*mira) + d, mira, lente

    def camara(self, a, p, q):
        C, R = V(*self.CENTRO), self.TAM
        if a == 'por_dentro':
            return lerp(C + V(-1.5, -4.4, 1.3) * R, C + V(-0.8, -3.0, 0.7) * R, q), C, 50
        if a == 'despiece':
            return lerp(C + V(-1.4, -4.4, 1.4) * R, C + V(-2.0, -5.6, 1.8) * R, q), C, 50
        if a == 'funciona':
            return lerp(C + V(-0.9, -3.6, 0.8) * R, C + V(-0.6, -3.2, 0.6) * R, q), C, 50
        return super().camara(a, p, q)
