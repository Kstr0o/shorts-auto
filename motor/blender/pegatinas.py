"""Emojis del guion como pegatinas recortadas en 3D (la `objeto` de lab.py y lo que `lleva` el prota).

Fuera de Blender (con la voz, donde hay cairosvg):  hacer(ep, carpeta) deja carpeta/emo_<codigo>.png de cada emoji.
Dentro de Blender:  pegatina(nombre, png, alto) hace una pieza con grosor: el contorno sigue la forma del emoji con un borde
blanco, la cara de delante lleva el emoji impreso y los lados y la espalda son blancos.
"""
import math, os


def codigo(e):
    return '-'.join(f'{ord(ch):x}' for ch in e if ord(ch) != 0xfe0f)


def emojis(ep):
    vistos = []
    for esc in ep['escenas']:
        for c in esc.get('capas', []):
            e = c.get('e', c.get('texto')) if c.get('t') == 'objeto' else (c.get('lleva') if c.get('t') == 'prota' else None)
            if e and str(e) not in vistos:
                vistos.append(str(e))
    return vistos


def hacer(ep, carpeta):
    import io, cairosvg
    from PIL import Image
    os.makedirs(carpeta, exist_ok=True)
    for e in emojis(ep):
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="640" height="640"><text x="320" y="440" font-family="Noto Color Emoji" '
               f'font-size="400" text-anchor="middle">{e}</text></svg>')
        img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode('utf-8')))).convert('RGBA')
        caja = img.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
        if not caja:
            continue
        img = img.crop(caja)
        lado = int(max(img.size) * 1.22)       # margen para el borde blanco
        fondo = Image.new('RGBA', (lado, lado), (0, 0, 0, 0))
        fondo.paste(img, ((lado - img.size[0]) // 2, (lado - img.size[1]) // 2))
        fondo.resize((512, 512), Image.LANCZOS).save(os.path.join(carpeta, f'emo_{codigo(e)}.png'))


def contorno(px, n, rayos=120, borde=0.075):
    """Silueta (lista de (x, z) en -0.5..0.5) del emoji: el radio mas lejano con color en cada direccion, mas el borde blanco."""
    import numpy as np
    a = (np.array(px, dtype=np.float32).reshape(n, n, 4)[..., 3] > 0.1)[::-1]    # Blender guarda las filas de abajo arriba
    paso = max(1, n // 128)
    a = a[::paso, ::paso]
    m = a.shape[0]
    ys, xs = np.nonzero(a)
    cx, cy = xs.mean(), ys.mean()
    rs = []
    for i in range(rayos):
        ang = 2 * math.pi * i / rayos
        dx, dy = math.cos(ang), math.sin(ang)
        r = 0.0
        for k in range(1, m):
            x, y = int(cx + dx * k), int(cy + dy * k)
            if x < 0 or y < 0 or x >= m or y >= m:
                break
            if a[y, x]:
                r = k
        rs.append(r)
    rs = np.array(rs)
    rs = np.maximum.reduce([np.roll(rs, s) for s in (-2, -1, 0, 1, 2)])                 # sin muescas
    rs = np.mean([np.roll(rs, s) for s in (-2, -1, 0, 1, 2)], axis=0) + borde * m          # suave y con borde
    return [((cx + math.cos(2 * math.pi * i / rayos) * r) / m - 0.5, 0.5 - (cy + math.sin(2 * math.pi * i / rayos) * r) / m)
            for i, r in enumerate(rs)]


_mats = {}


def _materiales(png):
    import bpy
    if png not in _mats:
        img = bpy.data.images.load(png, check_existing=True)
        m = bpy.data.materials.new('peg_' + os.path.basename(png))
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        tx = nt.nodes.new('ShaderNodeTexImage')
        tx.image = img
        tx.extension = 'CLIP'
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.inputs[6].default_value = (0.92, 0.92, 0.9, 1)
        nt.links.new(tx.outputs['Alpha'], mx.inputs[0])
        nt.links.new(tx.outputs['Color'], mx.inputs[7])
        nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.32
        if 'blanco' not in _mats:
            _mats['blanco'] = bpy.data.materials.new('peg_blanco')
            _mats['blanco'].use_nodes = True
            bb = _mats['blanco'].node_tree.nodes['Principled BSDF']
            bb.inputs['Base Color'].default_value = (0.92, 0.92, 0.9, 1)
            bb.inputs['Roughness'].default_value = 0.45
        _mats[png] = (m, img)
    return _mats[png][0], _mats['blanco'], _mats[png][1]


def pegatina(nombre, png, alto, grosor=None):
    """Pieza de alto x alto metros (el cuadrado del png) centrada en su origen, de cara a -Y."""
    import bpy, bmesh
    import comun
    m_cara, m_blanco, img = _materiales(png)
    pts = contorno(img.pixels[:], img.size[0])
    g = grosor if grosor is not None else max(0.012, alto * 0.05)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    del_ = [bm.verts.new((x * alto, -g / 2, z * alto)) for x, z in pts]
    atr = [bm.verts.new((x * alto, g / 2, z * alto)) for x, z in pts]
    cara = bm.faces.new(del_)
    cara.material_index = 0
    for l in cara.loops:
        l[uv].uv = (l.vert.co.x / alto + 0.5, l.vert.co.z / alto + 0.5)
    esp = bm.faces.new(list(reversed(atr)))
    esp.material_index = 1
    n = len(pts)
    for i in range(n):
        f = bm.faces.new((del_[i], atr[i], atr[(i + 1) % n], del_[(i + 1) % n]))
        f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = comun.malla(nombre, bm)
    o.data.materials.append(m_cara)
    o.data.materials.append(m_blanco)
    md = o.modifiers.new('bis', 'BEVEL')
    md.width = g * 0.35
    md.segments = 2
    md.limit_method = 'ANGLE'
    md.harden_normals = False
    return o
