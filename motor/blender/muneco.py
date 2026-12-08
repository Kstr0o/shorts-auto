"""Muñeco 3D estilo juguete: el `prota` de motor/lab.py en 3D, con sus mismas poses, caras, heridas, sudor y lo que lleva.

Las medidas salen de las del dibujo 2D (pixeles del lienzo de lab.py) pasadas a metros con PX, para que una escena escrita
para el 2D quede igual de compuesta en 3D. El muñeco mira a camara (-Y); (0, 0, 0) son sus pies.
"""
import bpy, math, os, sys
import comun
from comun import V, mat, esfera, caja, enlazar, vacio, biselar

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # motor/ (lab.py)

PX = 1.7 / 590          # metros por pixel del lienzo de lab.py (el prota mide unos 590 px de los pies a la coronilla)
R_CAB = 105 * PX        # radio de la cabeza
Z_CAB = 485 * PX        # centro de la cabeza
HOMBRO = 122, 345       # hombro derecho en pixeles (x, altura): un poco mas fuera que en 2D para que el brazo no se meta en el cuerpo
Z_CUELLO = 400 * PX

# poses del brazo derecho: (codo, mano) en pixeles relativos a los pies, como en lab.py, y lo adelantada que va la mano (m)
_POSES = {'mira_mano': ((200, -300), (165, -470), 0.32), 'boca': ((165, -270), (55, -420), 0.30), 'cabeza': ((210, -420), (110, -590), 0.08),
          'tripa': ((150, -230), (40, -280), 0.30), 'arriba': ((160, -420), (176, -575), 0.0), 'agarra': ((180, -300), (250, -360), 0.38),
          'taza': ((150, -250), (66, -400), 0.30), 'apunta': (None, (220, -430), 0.25), 'frente': (None, (232, -330), 0.42),
          'saluda': (None, (178, -500), 0.05), 'abajo': ((140, -270), (146, -190), 0.0)}
_IZQ = {'abajo': ((-140, -270), (-146, -190), 0.0), 'arriba': ((-160, -420), (-176, -575), 0.0)}


def lineal(hexa):
    """'#rrggbb' (o nombre de color de lab.py) a color lineal de Blender."""
    import lab
    h = lab.col(hexa).lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def p3(x, y, adelante=0.0):
    """Punto del dibujo 2D (pixeles relativos a los pies, y hacia abajo) a coordenadas del muñeco."""
    return V(x * PX, -adelante, -y * PX)


def tubo(nombre, pts, r, m):
    cu = bpy.data.curves.new(nombre, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    o = enlazar(bpy.data.objects.new(nombre, cu))
    o.data.materials.append(m)
    return o


def en_cara(x, z, sale=0.006):
    """Punto sobre la superficie delantera de la cabeza (x, z relativos al centro de la cabeza)."""
    y = -math.sqrt(max(R_CAB ** 2 - x * x - z * z, 0.0)) - sale
    return (x, y, Z_CAB + z)


def segmento(nombre, r, m):
    """Cilindro de 1 m a lo largo de Z con el origen en un extremo (se estira con la escala Z)."""
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=1, location=(0, 0, 0.5), vertices=24, end_fill_type='NOTHING')  # las juntas son bolas
    o = bpy.context.object
    o.name = nombre
    bpy.ops.object.transform_apply(location=True)
    o.data.materials.append(m)
    return comun.liso(o)


def colgar(o, padre):
    o.parent = padre
    o.matrix_parent_inverse.identity()
    return o


class Muneco:
    def __init__(self, nombre, ropa='turquesa', pelo='#3a2a4a', piel='#f7c49a', largo=False):
        self.n = nombre
        self.m_ropa = mat(nombre + '_ropa', lineal(ropa), 0, 0.55)
        self.m_pelo = mat(nombre + '_pelo', lineal(pelo), 0, 0.45)
        self.m_piel = mat(nombre + '_piel', lineal(piel), 0, 0.42)
        self.m_herida = mat(nombre + '_herida', lineal('#ff5a5f'), 0, 0.35, emis=lineal('#ff5a5f'), fuerza=0.0)
        m_pant = mat(nombre + '_pant', lineal('#22335e'), 0, 0.6)
        m_zap = mat(nombre + '_zap', lineal('#f1f6ff'), 0, 0.5)
        m_blanco = mat(nombre + '_ojo', (0.95, 0.95, 0.95), 0, 0.15)
        m_negro = mat(nombre + '_pupila', lineal('#1b2340'), 0, 0.12)
        m_gota = mat(nombre + '_gota', lineal('#8fd3ff'), 0, 0.05, vidrio=0.6)
        m_calor = mat(nombre + '_calor', lineal('#ff9f43'), 0, 0.5, emis=lineal('#ff9f43'), fuerza=6)
        m_ampolla = mat(nombre + '_ampolla', lineal('#fff4e0'), 0, 0.2)
        self.raiz = vacio(nombre)
        self.torso = colgar(vacio(nombre + '_torso'), self.raiz)
        self.cuello = colgar(vacio(nombre + '_cuello', (0, 0, Z_CUELLO)), self.torso)     # la cabeza gira aqui
        self.cabeza = colgar(vacio(nombre + '_cabeza', (0, 0, -Z_CUELLO)), self.cuello)
        # piernas (giran en la cadera para andar) con su zapato
        self.piernas = []
        for lado in (-1, 1):
            cad = colgar(vacio(f'{nombre}_cadera{lado}', (lado * 36 * PX, 0, 170 * PX)), self.raiz)
            pi = colgar(segmento(f'{nombre}_pierna{lado}', 26 * PX, m_pant), cad)
            pi.location, pi.rotation_euler, pi.scale = (0, 0, -150 * PX), (0, 0, 0), (1, 1, 150 * PX)
            z = colgar(caja(f'{nombre}_zap{lado}', -34 * PX, 34 * PX, -0.15, 0.07, -170 * PX, -140 * PX, m_zap), cad)
            biselar(z, 0.035, 4)
            self.piernas.append(cad)
        # cuerpo: caja redondeada como el rect de rx 70 del dibujo
        cu = colgar(caja(nombre + '_cuerpo', -105 * PX, 105 * PX, -0.17, 0.17, 130 * PX, 405 * PX, self.m_ropa), self.torso)
        biselar(cu, 0.15, 8)
        # cabeza, pelo (casquete con flequillo) y melena si 'largo'
        esfera(nombre + '_cab', R_CAB, (0, 0, Z_CAB), self.m_piel)
        colgar(bpy.context.object, self.cabeza)
        pe = esfera(nombre + '_pelo', R_CAB * 1.06, (0, 0.012, Z_CAB), self.m_pelo)
        c1 = caja('c1', -1, 1, -1, 1, Z_CAB - 2, Z_CAB - 0.035)
        c2 = caja('c2', -1, 1, -1, -0.11, Z_CAB - 2, Z_CAB + 0.13)
        comun.restar(pe, [c1, c2])
        comun.liso(pe)
        colgar(pe, self.cabeza)
        if largo:
            me = colgar(caja(nombre + '_melena', -122 * PX, 122 * PX, -0.02, 0.2, Z_CAB - 0.45, Z_CAB + 0.05, self.m_pelo), self.cabeza)
            biselar(me, 0.12, 6)
        # cara: ojos (blanco + pupila), bocas y cejas que se encienden segun 'cara'
        self.ojos, self.pupilas = [], []
        for lado in (-1, 1):
            o = esfera(f'{nombre}_ojo{lado}', 21 * PX, en_cara(lado * 40 * PX, -12 * PX, -0.012), m_blanco, 32)
            o.scale = (1, 0.45, 1)
            self.ojos.append(colgar(o, self.cabeza))
            pu = esfera(f'{nombre}_pupila{lado}', 10 * PX, en_cara(lado * 40 * PX, -14 * PX, 0.012), m_negro, 24)
            pu.scale = (1, 0.45, 1)
            self.pupilas.append(colgar(pu, self.cabeza))
        zb = -62 * PX
        arco = lambda s: [en_cara(x * PX, zb + s * (1 - (x / 26) ** 2) * 14 * PX) for x in range(-26, 27, 4)]
        self.bocas = {
            'normal': tubo(nombre + '_boca_n', [en_cara(x * PX, zb) for x in range(-18, 19, 6)], 4.5 * PX, m_negro),
            'sonrie': tubo(nombre + '_boca_s', arco(-1), 4.5 * PX, m_negro),
            'triste': tubo(nombre + '_boca_t', arco(1), 4.5 * PX, m_negro),
        }
        bo = esfera(nombre + '_boca_o', 15 * PX, en_cara(0, zb - 4 * PX, -0.008), m_negro, 24)
        bo.scale = (1, 0.4, 1.3)
        self.bocas['sorpresa'] = bo
        # cejas como en lab.py: triste/miedo inclinadas (alta por dentro), seria rectas; (x, z) en pixeles desde el centro de la cabeza
        formas = {'triste': lambda ex, l: ((ex - 20 * l, 32), (ex + 16 * l, 22)), 'seria': lambda ex, l: ((ex - 20, 24), (ex + 20, 24))}
        self.cejas = {}
        for tipo, forma in formas.items():
            for lado in (-1, 1):
                pts = [en_cara(x * PX, z * PX, 0.004) for x, z in forma(lado * 40, lado)]
                self.cejas.setdefault(tipo, []).append(tubo(f'{nombre}_ceja_{tipo}{lado}', pts, 4 * PX, self.m_pelo))
        for o in list(self.bocas.values()) + sum(self.cejas.values(), []):
            colgar(o, self.cabeza)
        self.lengua = colgar(esfera(nombre + '_lengua', 20 * PX, en_cara(0, zb - 24 * PX, 0.0), self.m_herida, 24), self.cabeza)
        self.lengua.scale = (1, 0.5, 1.4)
        self.sangre = colgar(esfera(nombre + '_sangre', 7 * PX, en_cara(6 * PX, zb - 58 * PX, 0.01), self.m_herida, 16), self.cabeza)
        self.gotas = [colgar(esfera(f'{nombre}_sudor{lado}', 17 * PX, (lado * 112 * PX, -0.12, Z_CAB), m_gota, 16), self.cabeza) for lado in (-1, 1)]
        # brazos: hombro -> codo -> mano, con bolas en las juntas
        self.brazos = []
        for lado in (-1, 1):
            b = {'arriba': colgar(segmento(f'{nombre}_brazo{lado}', 23 * PX, self.m_ropa), self.torso),
                 'ante': colgar(segmento(f'{nombre}_ante{lado}', 23 * PX, self.m_ropa), self.torso),
                 'codo': colgar(esfera(f'{nombre}_codo{lado}', 23 * PX, (0, 0, 0), self.m_ropa, 24), self.torso),
                 'hombro': colgar(esfera(f'{nombre}_hombro{lado}', 25 * PX, p3(lado * HOMBRO[0], -HOMBRO[1]), self.m_ropa, 24), self.torso),
                 'mano': colgar(esfera(f'{nombre}_mano{lado}', 26 * PX, (0, 0, 0), self.m_piel, 32), self.torso)}
            self.brazos.append(b)
        # quemadura de la mano derecha: mano roja, ampollas y calor que sube
        mano = self.brazos[1]['mano']
        self.mano_q = colgar(esfera(nombre + '_mano_q', 27 * PX, (0, 0, 0), self.m_herida, 32), mano)
        self.ampollas = [colgar(esfera(f'{nombre}_ampolla{i}', r * PX, (dx * PX, -22 * PX, dz * PX), m_ampolla, 16), mano)
                         for i, (dx, dz, r) in enumerate(((-9, 8, 10), (10, -6, 7)))]
        self.calor = [colgar(esfera(f'{nombre}_calor{i}', 8 * PX, (0, 0, 0), m_calor, 16), mano) for i in range(3)]
        # tobillo hinchado
        self.tobillo = colgar(esfera(nombre + '_tobillo', 40 * PX, (0, -0.02, -120 * PX), self.m_herida, 24), self.piernas[0])
        self.lleva = None

    def pegar(self, o):
        """Objeto que lleva en la mano derecha (una pegatina de emoji)."""
        self.lleva = colgar(o, self.brazos[1]['mano'])
        o.location = (30 * PX, -0.05, 20 * PX)
        return o

    def _brazo(self, b, hombro, codo, mano, f):
        if codo is None:
            codo = (hombro + mano) / 2 + V(0, -0.03, -0.02)
        for parte, a, z in (('arriba', hombro, codo), ('ante', codo, mano)):
            o = b[parte]
            d = z - a
            o.location = a
            o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = d.to_track_quat('Z', 'Y')
            o.scale = (1, 1, max(d.length, 1e-3))
            for prop in ('location', 'rotation_quaternion', 'scale'):
                o.keyframe_insert(prop, frame=f)
        b['codo'].location = codo
        b['mano'].location = mano
        b['codo'].keyframe_insert('location', frame=f)
        b['mano'].keyframe_insert('location', frame=f)

    def puntos(self, c, t, dy):
        """(codo, mano) de los dos brazos para la capa c en el instante t."""
        brazo = c.get('brazo', 'abajo')
        cd, mn, adel = _POSES.get(brazo, _POSES['abajo'])
        mx, my = mn
        if brazo == 'saluda':
            my += 14 * math.sin(t * 9)
        if brazo == 'mira_mano' and c.get('tiembla'):
            mx += 6 * math.sin(t * 7)
        der = (p3(*cd, adel * 0.6) if cd else None, p3(mx, my, adel))
        cdi, mni, adi = _IZQ['arriba' if brazo == 'arriba' else 'abajo']
        izq = (p3(*cdi, adi), p3(*mni, adi))
        return [izq, der]

    def pose(self, f, t, c, antes=None, mezcla=1.0):
        """Deja el muñeco en el fotograma f con los parametros de la capa c (ya resueltos en ese instante).
        antes: capa anterior del mismo personaje, para pasar de una pose a otra en 'mezcla' (0..1)."""
        quieto = c.get('quieto')
        fase = c.get('x', 0) * 0.013
        dy = 0.0 if quieto else -5 * math.sin(t * 2.4 + fase)
        self.torso.location = (0, 0, -dy * PX)
        self.cuello.location = (0, 0, Z_CUELLO - dy * 0.4 * PX)
        mira = c.get('mira', 1 if c.get('brazo') == 'mira_mano' else 0)
        self.cuello.rotation_euler = (0.18 if c.get('brazo') == 'mira_mano' else 0, 0, 0.25 * mira)
        for o in (self.torso, self.cuello):
            o.keyframe_insert('location', frame=f)
        self.cuello.keyframe_insert('rotation_euler', frame=f)
        nuevos = self.puntos(c, t, dy)
        if antes is not None and mezcla < 1:
            viejos = self.puntos(antes, t, dy)
            q = comun.suave(mezcla)
            nuevos = [tuple(None if (a is None or b is None) else a.lerp(b, q) for a, b in zip(v, n)) for v, n in zip(viejos, nuevos)]
        for lado, b, (codo, mano) in zip((-1, 1), self.brazos, nuevos):
            self._brazo(b, p3(lado * HOMBRO[0], -HOMBRO[1]), codo, mano, f)
        # andar: si el muñeco se mueve en x, las piernas van y vienen
        anda = c.get('_anda', 0.0)
        for lado, cad in zip((-1, 1), self.piernas):
            cad.rotation_euler = (lado * 0.45 * math.sin(t * 9) * anda, 0, 0)
            cad.keyframe_insert('rotation_euler', frame=f)
        # cara: parpadeo, boca y cejas
        cara = c.get('cara', 'normal')
        cerr = (t + fase * 7) % 3.3 < 0.12 and cara != 'sorpresa' and not quieto
        grande = 1.25 if cara in ('sorpresa', 'miedo') else 1.0
        for o in self.ojos + self.pupilas:
            o.scale = (grande, 0.45, 0.12 if cerr else grande)
            o.keyframe_insert('scale', frame=f)
        for i, (o, lado) in enumerate(zip(self.pupilas, (-1, 1))):
            o.location = en_cara((lado * 40 + 7 * mira) * PX, -14 * PX, 0.012)
            o.keyframe_insert('location', frame=f)
        sin_cara = c.get('sin_cara', 0) > 0.5
        boca = {'sonrie': 'sonrie', 'triste': 'triste', 'sorpresa': 'sorpresa', 'miedo': 'sorpresa'}.get(cara, 'normal')
        for k, o in self.bocas.items():
            self._ver(o, k == boca and not sin_cara, f)
        for k, os_ in self.cejas.items():
            for o in os_:
                self._ver(o, not sin_cara and ((k == 'triste' and cara in ('triste', 'miedo')) or (k == 'seria' and cara == 'seria')), f)
        for o in self.ojos + self.pupilas:
            self._ver(o, not sin_cara, f)
        # heridas y sudor
        herida = c.get('herida')
        self._ver(self.lengua, herida == 'lengua', f)
        self._ver(self.sangre, herida == 'lengua', f)
        if herida == 'lengua':
            self.sangre.location = en_cara(6 * PX, -62 * PX - (58 + (t * 40) % 50) * PX, 0.01)
            self.sangre.keyframe_insert('location', frame=f)
        quemada = herida == 'mano'
        self._ver(self.mano_q, quemada, f)
        for o in self.ampollas:
            self._ver(o, quemada, f)
        for i, o in enumerate(self.calor):
            ph = (t * 1.4 + i * 0.33) % 1
            o.location = ((i - 1) * 22 * PX, -0.02, (40 + 60 * ph) * PX)
            s = max(0.05, 1 - ph)
            o.scale = (s, s, s * 1.8)
            self._ver(o, quemada, f)
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('scale', frame=f)
        hinchado = herida == 'tobillo'
        self._ver(self.tobillo, hinchado, f)
        if hinchado:
            s = 1 + 0.12 * math.sin(t * 8)
            self.tobillo.scale = (s, s * 0.8, s * 0.75)
            self.tobillo.keyframe_insert('scale', frame=f)
        for i, (o, lado) in enumerate(zip(self.gotas, (-1, 1))):
            ph = (t * 0.9 + i * 0.5) % 1
            o.location = (lado * 112 * PX, -0.12, Z_CAB + (40 - 60 * ph) * PX)
            o.scale = (1 - ph * 0.6,) * 3
            self._ver(o, bool(c.get('suda')), f)
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('scale', frame=f)
        if self.lleva is not None:
            self._ver(self.lleva, bool(c.get('lleva')), f)

    def _ver(self, o, si, f):
        """Enciende o apaga una pieza (solo pone clave cuando cambia)."""
        antes = o.get('_visto')
        if antes is None or bool(antes) != si:
            if antes is not None:
                o.hide_render = not bool(antes)
                o.keyframe_insert('hide_render', frame=f - 1)
            o.hide_render = not si
            o.keyframe_insert('hide_render', frame=f)
            o['_visto'] = si
