"""Cualquier Y si en 3D tal como lo describen sus capas, sin escribir nada mas: "blender": {"mecanismo": "auto"}.

- `escenario` -> el sitio en 3D (sitios.py) con su luz de dia, tarde o noche.
- `prota`     -> el muñeco (muneco.py) con su pose, cara, heridas y lo que lleva; si se mueve en x, anda.
- `persona`   -> otro muñeco mas pequeño (del color de la capa; `brazos: arriba` levanta los brazos).
- `gente`     -> un grupito de muñecos pequeños que se mueven como los puntos del 2D (mov).
- `objeto`    -> el emoji como pegatina recortada (pegatinas.py) con su animacion (flota, bote, gira, late, tiembla).
Lo demas (rotulos, marcadores, flechas, golpes...) lo dibuja montar.py encima, igual que en el 2D.
La escena 2D se respeta: lo que estaba en (x, y) del lienzo sale en el mismo sitio de la pantalla.
"""
import bpy, math, os, random, sys
from mathutils import Vector

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.dirname(AQUI))
import comun, lab, muneco, pegatinas, sitios
from comun import V

ACCIONES = {'auto': 'La escena tal cual la cuentan sus capas: sitio, prota y objetos en 3D; rotulos y demas encima.'}
EN_3D = {'escenario', 'prota', 'objeto', 'persona', 'gente'}

PX = muneco.PX
Y_A = -1.2                      # plano donde cae el lienzo 2D
D = 8.0                         # distancia de la camara a ese plano
LENS = 18 / (960 * PX / D)      # el lienzo entero (1920 px de alto) cabe en la imagen a distancia D
FUERA = -1000.0
# camara un poco alta mirando algo hacia abajo (aire de maqueta); el centro del lienzo cae en el centro de la imagen
C0 = V(0, Y_A - D, 2.1)
_FWD = (V(0, Y_A, 0.75) - C0).normalized()
_DER = V(1, 0, 0)
_ARR = _DER.cross(_FWD)
D_REF = (V(0, Y_A, 0.75) - C0).length
_TAN = 18 / LENS


def rayo(x, y):
    """Direccion (con componente 1 hacia delante) del pixel (x, y) del lienzo desde la camara."""
    return _FWD + _DER * ((x - 540) / 960 * _TAN) + _ARR * ((960 - y) / 960 * _TAN)


def punto(x, y, z_min=None, suelo=False):
    """Pixel (x, y) del lienzo -> (posicion 3D, escala) que sale en ese mismo sitio de la pantalla y con el mismo tamano.
    suelo: los pies (el punto va al suelo). Si no, cae en el plano y=Y_A; si quedaria bajo z_min, se acerca por el mismo rayo."""
    d = rayo(x, y)
    if suelo and d.z < -0.02:
        t = min(-C0.z / d.z, 30.0)
    else:
        t = (Y_A - C0.y) / d.y
        if z_min is not None and C0.z + d.z * t < z_min and d.z < 0:
            t = (z_min - C0.z) / d.z
    return C0 + d * t, t / D_REF


def resolver(c, p):
    return {k: (v if k in lab._NO_ANIMAR else lab.valor(v, p)) for k, v in c.items()}


def activo(c, p):
    return c.get('en', 0.0) <= p < c.get('sale', 9)


class Cambios:
    """Claves de 'antes en f-1, ahora en f' solo cuando un valor cambia (cosas que se encienden y apagan)."""

    def __init__(self):
        self.v = {}

    def poner(self, clave, obj, prop, valor, f, index=-1):
        viejo = self.v.get(clave)
        if viejo == valor:
            return
        if viejo is not None:
            setattr(obj, prop, viejo) if index < 0 else self._idx(obj, prop, index, viejo)
            obj.keyframe_insert(prop, frame=f - 1, index=index)
        setattr(obj, prop, valor) if index < 0 else self._idx(obj, prop, index, valor)
        obj.keyframe_insert(prop, frame=f, index=index)
        self.v[clave] = valor

    @staticmethod
    def _idx(obj, prop, i, val):
        getattr(obj, prop)[i] = val


class Mecanismo:
    def __init__(self, opc):
        self.ep = opc['_ep']
        self.emojis = opc.get('_emojis', '')
        self.cambios = Cambios()
        self.k = None
        self.mundo = comun.mundo((0.05, 0.08, 0.15), 1.0)
        self.fondo = self.mundo.node_tree.nodes['Background']
        self.escenas = [self._montar(i, esc) for i, esc in enumerate(self.ep['escenas'])]

    # ---------- montaje de cada escena (todas en el mismo sitio; solo la activa esta en su lugar) ----------
    def _montar(self, i, esc):
        raiz = comun.vacio(f'esc{i}', (0, 0, FUERA))
        capas = esc.get('capas', [])
        esc_capa = next((c for c in capas if c.get('t') == 'escenario'), None)
        if esc_capa:
            cielo, fuerza = sitios.sitio(raiz, esc_capa.get('lugar', 'salon'), esc_capa.get('hora', 'dia'))
        else:
            cielo, fuerza = self._estudio(raiz, esc.get('cielo', 'espacio'))
        soles = [o for o in raiz.children if o.type == 'LIGHT' and o.data.type == 'SUN']
        E = {'raiz': raiz, 'cielo': cielo, 'fuerza': fuerza, 'soles': [(o, o.data.energy) for o in soles], 'capas': capas,
             'pistas': [], 'objetos': [], 'gente': [], 'cam': esc.get('cam')}
        # prota: una pista por personaje (misma ropa, pelo y piel); sus capas se suceden con 'en' / 'sale'
        for c in capas:
            if c.get('t') == 'persona':
                # otra persona: un muñeco mas pequeño con su color, como en el 2D
                c = dict(c, t='prota', ropa=c.get('color', 'turquesa'), brazo='arriba' if c.get('brazos') == 'arriba' else 'abajo',
                         y=c.get('y', 1250), _esc=0.6, _sola=len(E['pistas']))
            if c.get('t') != 'prota':
                continue
            clave = (str(c.get('ropa', 'turquesa')), str(c.get('pelo', '#3a2a4a')), str(c.get('piel', 'piel')), bool(c.get('largo')),
                     c.get('_sola'))
            pista = next((p for p in E['pistas'] if p['clave'] == clave), None)
            if pista is None:
                piel = '#f7c49a' if clave[2] == 'piel' else clave[2]
                m = muneco.Muneco(f'e{i}_m{len(E["pistas"])}', clave[0], clave[1], piel, clave[3])
                self._colgar(m.raiz, raiz)
                pista = {'clave': clave, 'm': m, 'capas': [], 'lleva': {}}
                E['pistas'].append(pista)
            pista['capas'].append(c)
            if c.get('lleva') and str(c['lleva']) not in pista['lleva']:
                # cada emoji que lleva va en la mano; solo se ve el de la capa activa (lo enciende _prota)
                o = self._pegatina(f'e{i}_lleva', str(c['lleva']), c.get('tam_lleva', 120) * PX * 1.25)
                if o is not None:
                    pista['m'].pegar(o)
                    pista['m'].lleva = None
                    pista['lleva'][str(c['lleva'])] = o
        for j, c in enumerate(capas):
            if c.get('t') == 'gente':
                E['gente'].append((c, self._grupo(raiz, c, f'e{i}_g{j}')))
            if c.get('t') == 'objeto':
                tam = c.get('tam', 220)
                o = self._pegatina(f'e{i}_obj{j}', str(c.get('e', c.get('texto', '❓'))), tam * PX * 1.2)
                if o is not None:
                    self._colgar(o, raiz)
                    E['objetos'].append((c, o))
        return E

    def _grupo(self, raiz, c, nombre):
        """Muñequitos simples (cuerpo, cabeza y piernas) para la gente; uno por cada ~10 puntos del 2D, entre 5 y 12."""
        r = random.Random(c.get('semilla', 3))
        cols = ['#ff5a5f', '#4a6cd4', '#ffd60a', '#35e0c2', '#9b6bff', '#ff9f43', '#4cc06f', '#f1f6ff']
        figs = []
        for k in range(max(5, min(12, int(c.get('n', 120)) // 10))):
            g = comun.vacio(f'{nombre}_{k}')
            self._colgar(g, raiz)
            ropa = sitios.M('gente' + cols[k % len(cols)], cols[(k + r.randint(0, 7)) % len(cols)], 0.6)
            cu = comun.caja('cuerpo', -0.2, 0.2, -0.12, 0.12, 0.42, 1.05, ropa)
            comun.biselar(cu, 0.1, 5)
            ca = comun.esfera('cabeza', 0.17, (0, 0, 1.25), sitios.M('piel_g', ['#f7c49a', '#c68642', '#8d5524'][k % 3], 0.45), 24)
            pi = [comun.cil('pierna', 0.06, 0.45, (dx, 0, 0.22), m=sitios.M('pant', '#22335e', 0.6), v=16) for dx in (-0.09, 0.09)]
            for o in [cu, ca] + pi:
                self._colgar(o, g)
            figs.append(g)
        return figs

    def _gente(self, c, figs, p, t, f):
        """Como gente() de lab.py: cada figura va de su sitio en la zona a uno de los destinos segun 'mov'."""
        r = random.Random(c.get('semilla', 3))
        vivo = activo(c, p)
        rc = resolver(c, p)
        mov = max(0.0, min(1.0, rc.get('mov', 0.0)))
        x0, y0, an, al = rc.get('x', 140), rc.get('y', 520), rc.get('ancho', 800), rc.get('alto', 420)
        dest = c.get('destinos') or [[540, 1100]]
        for i, g in enumerate(figs):
            ax, ay = x0 + r.uniform(0, an), y0 + r.uniform(0, al)
            d = dest[i % len(dest)]
            ang, rad = r.uniform(0, 6.28), c.get('radio', 70) * math.sqrt(r.uniform(0, 1))
            bx, by = d[0] + rad * math.cos(ang), d[1] + rad * math.sin(ang) * 0.7
            q = comun.suave(max(0.0, min(1.0, mov * 1.35 - r.uniform(0, 0.35))))
            fase = r.uniform(0, 6.28)
            x, y = ax + (bx - ax) * q, ay + (by - ay) * q
            pos, s = punto(min(max(x, -200), 1280), max(y, 1150), suelo=True)
            g.location = pos + V(0, 0, 0.03 * abs(math.sin(t * 5 + fase)))
            g.rotation_euler = (0, 0, 0.3 * math.sin(fase))
            e = s * 0.4 if vivo else 0.0      # los puntos del 2D son gente lejana: muñequitos pequeños
            g.scale = (e, e, e)
            for prop in ('location', 'rotation_euler', 'scale'):
                g.keyframe_insert(prop, frame=f)

    def _colgar(self, o, padre):
        o.parent = padre
        o.matrix_parent_inverse.identity()

    def _pegatina(self, nombre, e, alto):
        png = os.path.join(self.emojis, f'emo_{pegatinas.codigo(e)}.png')
        if not os.path.exists(png):
            print('falta la pegatina de', e)
            return None
        return pegatinas.pegatina(nombre, png, alto)

    def _estudio(self, raiz, cielo):
        """Escena sin sitio: el fondo azul del canal con suelo, como un plato de television."""
        o = sitios.Obra(raiz, 'dia')
        o.bloque('suelo', -20, 20, -12, 30, -0.2, 0, sitios.M('suelo_est', '#1f3f8a', 0.6), 0)
        o.bloque('fondo', -20, 20, 6, 6.3, 0, 30, sitios.M('fondo_est', '#152a63', 0.8), 0)
        o.luz('clave', 'AREA', (-4, -7, 5), 1800, (1, 0.95, 0.88), 5, (0, Y_A, 1))
        o.luz('contra', 'AREA', (4, 2, 4), 900, (0.35, 0.8, 1.0), 4, (0, Y_A, 1))
        return muneco.lineal('#0a1230'), 0.5

    # ---------- cada fotograma ----------
    def _cambiar(self, k, f):
        for j, E in enumerate(self.escenas):
            self.cambios.poner(('raiz', j), E['raiz'], 'location', 0.0 if j == k else FUERA, f, index=2)
            for o, energia in E['soles']:
                self.cambios.poner(('sol', o.name), o.data, 'energy', energia if j == k else 0.0, f)
        E = self.escenas[k]
        for n, val in enumerate(E['cielo']):
            self.cambios.poner(('cielo', n), self.fondo.inputs['Color'], 'default_value', val, f, index=n)
        self.cambios.poner('fuerza', self.fondo.inputs['Strength'], 'default_value', E['fuerza'], f)
        self.k = k

    def fotograma(self, b3d, p, t, f):
        k = b3d.get('_k', 0)
        self.dur = b3d.get('_dur', 6.0)
        if k != self.k:
            self._cambiar(k, f)
        E = self.escenas[k]
        for pista in E['pistas']:
            self._prota(E, pista, p, t, f)
        for c, o in E['objetos']:
            self._objeto(c, o, p, t, f)
        for c, figs in E['gente']:
            self._gente(c, figs, p, t, f)
        return self._camara(E, p, t)

    def _prota(self, E, pista, p, t, f):
        m = pista['m']
        vivas = [c for c in pista['capas'] if activo(c, p)]
        if not vivas:
            m.raiz.location = (0, 0, FUERA)
            m.raiz.keyframe_insert('location', frame=f)
            return
        c = vivas[-1]
        r = resolver(c, p)
        # pose anterior del mismo personaje, para pasar de una a otra en 0,25 s
        antes, mezcla = None, 1.0
        idx = pista['capas'].index(c)
        if idx > 0 and c.get('en', 0) > 0:
            q = (p - c['en']) * self.dur / 0.25
            if q < 1:
                antes, mezcla = resolver(pista['capas'][idx - 1], p), max(0.0, q)
        adelante = resolver(c, min(p + 0.02, 1.0))
        r['_anda'] = 1.0 if abs(adelante.get('x', 0) - r.get('x', 0)) > 0.5 else 0.0
        pos, s = punto(r.get('x', 540), r.get('y', 1380), suelo=True)
        m.raiz.location = pos
        m.raiz.rotation_euler = (0, math.radians(r.get('rot', 0)), 0)
        e = s * r.get('escala', 1.0) * r.get('_esc', 1.0)
        m.raiz.scale = (e, e, e)
        for prop in ('location', 'rotation_euler', 'scale'):
            m.raiz.keyframe_insert(prop, frame=f)
        for emo, o in pista['lleva'].items():
            o.scale = (1, 1, 1) if str(r.get('lleva')) == emo else (0, 0, 0)
            o.rotation_euler = (0, 0, 0.3 * math.sin(t * 1.3))
            o.keyframe_insert('scale', frame=f)
            o.keyframe_insert('rotation_euler', frame=f)
        m.pose(f, t, r, antes, mezcla)

    def _objeto(self, c, o, p, t, f):
        if not activo(c, p):
            o.scale = (0, 0, 0)
            o.keyframe_insert('scale', frame=f)
            return
        r = resolver(c, p)
        tam = r.get('tam', 220)
        x, y = r.get('x', 540), r.get('y', 900)
        a = r.get('anim', 'flota')
        giro, rot, esc = 0.25 * math.sin(t * 1.1 + x * 0.01), r.get('rot', 0), 1.0
        if a == 'flota':
            y += 10 * math.sin(t * 2.2 + x * 0.01)
        elif a == 'bote':
            y -= 60 * abs(math.sin(t * 3.2))
        elif a == 'gira':
            giro = t * math.pi
        elif a == 'late':
            esc = 1 + 0.08 * max(0.0, math.sin(t * 7)) ** 2
        elif a == 'tiembla':
            x += 6 * math.sin(t * 40)
        elif a == 'quieto':
            giro = 0.0
        en = c.get('en', 0.0)
        if en > 0:
            q = min(1.0, (p - en) * self.dur / 0.28)
            esc *= 1 + 0.18 * math.sin(q * math.pi) * (1 - q) - 0.35 * (1 - q) ** 2 if q < 1 else 1
            esc *= min(1.0, q * 2.5)
        pos, s = punto(x, y, tam * PX * 0.6)
        o.location = pos
        o.rotation_euler = (0, math.radians(rot), giro)
        e = s * esc
        o.scale = (e, e, e)
        for prop in ('location', 'rotation_euler', 'scale'):
            o.keyframe_insert(prop, frame=f)

    def _camara(self, E, p, t):
        cam = E['cam']
        z, cx, cy = 1.0, 540.0, 960.0
        if cam:
            z, cx, cy = lab.valor(cam.get('z', 1.0), p), lab.valor(cam.get('x', 540), p), lab.valor(cam.get('y', 960), p)
        # un poco de vida: la camara se acerca despacio y se desliza de lado durante la escena
        q = comun.suave(p)
        c = C0 + V(0.18 * (q - 0.5), D * 0.05 * q, 0)
        return c, c + rayo(cx, cy) * D_REF, LENS * z
