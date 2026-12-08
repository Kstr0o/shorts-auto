"""La Tierra en el espacio: oceanos, continentes, nubes, atmosfera, la Luna en orbita y el Sol. Opciones del mecanismo:
"oceanos": false (planeta seco), "luna_dist": 8 (distancia de la Luna; menos = mas cerca), "hielo": true (planeta helado)."""
import bpy, math
from comun import *

RT = 2.0


def nodos(m):
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return nt, nt.nodes, nt.links


class Mecanismo:
    ACCIONES = {
        'general': 'La Tierra girando despacio, de tres cuartos, con el Sol de lado.',
        'de_cerca': 'Camara rozando el borde del planeta: nubes, mar y la capa azul de la atmosfera.',
        'luna': 'Plano abierto: la Tierra y la Luna dando vueltas alrededor.',
        'luna_cerca': 'Primer plano de la Luna con la Tierra detras.',
        'alejarse': 'La camara se aleja hasta que la Tierra es un punto azul.',
        'noche': 'El lado oscuro del planeta con el Sol asomando por el borde.',
        'acercarse': 'Desde lejos hasta llenar la pantalla con el planeta.',
    }

    def __init__(self, opc):
        self._estrellas()
        self.tierra = esfera('tierra', RT, (0, 0, 0), self._mat_tierra(opc), 128)
        nub = esfera('nubes', RT * 1.012, (0, 0, 0), self._mat_nubes(), 128)
        nub.parent = self.tierra
        esfera('atmosfera', RT * 1.045, (0, 0, 0), self._mat_atmos(), 128)
        self.luna = esfera('luna', 0.55, (0, 0, 0), self._mat_luna(), 96)
        self.luna_d = opc.get('luna_dist', 8.0)
        self.tierra.rotation_euler = (math.radians(23), 0, 0)
        sol = luz('sol', 'SUN', (0, 0, 0), 4.5, (1, 0.97, 0.92), mira=(-0.95, 0.7, -0.25))
        sol.data.angle = math.radians(0.6)
        self.SOL = V(60, -24, 12)
        esfera('disco_sol', 2.2, self.SOL, mat('sol', (1, 1, 1), 0, 0.5, (1, 0.92, 0.75), 60))
        self.giro, self.orb = 0.0, 0.6

    def _estrellas(self):
        w = mundo((0, 0, 0), 1)
        nt, N, L = nodos(w)
        tc = N.new('ShaderNodeTexCoord')
        vo = N.new('ShaderNodeTexVoronoi')
        vo.inputs['Scale'].default_value = 300
        mr = N.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = 0.0
        mr.inputs['From Max'].default_value = 0.06
        mr.inputs['To Min'].default_value = 3.0
        mr.inputs['To Max'].default_value = 0.0
        bg = N.new('ShaderNodeBackground')
        out = N.new('ShaderNodeOutputWorld')
        L.new(tc.outputs['Generated'], vo.inputs['Vector'])
        L.new(vo.outputs['Distance'], mr.inputs['Value'])
        L.new(mr.outputs['Result'], bg.inputs['Strength'])
        bg.inputs['Color'].default_value = (0.8, 0.85, 1, 1)
        L.new(bg.outputs['Background'], out.inputs['Surface'])

    def _mat_tierra(self, opc):
        m = bpy.data.materials.new('tierra')
        m.use_nodes = True
        nt, N, L = nodos(m)
        ns = N.new('ShaderNodeTexNoise')
        ns.inputs['Scale'].default_value = 1.6
        ns.inputs['Detail'].default_value = 10
        ns.inputs['Roughness'].default_value = 0.62
        cr = N.new('ShaderNodeValToRGB')
        r = cr.color_ramp
        mar = (0.02, 0.09, 0.32, 1) if opc.get('oceanos', True) else (0.38, 0.24, 0.12, 1)
        r.elements[0].position, r.elements[0].color = 0.0, (0.01, 0.04, 0.18, 1) if opc.get('oceanos', True) else (0.3, 0.17, 0.08, 1)
        r.elements[1].position, r.elements[1].color = 0.52, mar
        for pos, col in ((0.535, (0.6, 0.52, 0.32, 1)), (0.56, (0.12, 0.3, 0.08, 1)), (0.68, (0.25, 0.3, 0.12, 1)), (0.78, (0.5, 0.42, 0.3, 1))):
            e = r.elements.new(pos)
            e.color = col
        if opc.get('hielo'):
            for e in r.elements:
                e.color = (0.75 + 0.2 * e.position, 0.85, 0.95, 1)
        # casquetes polares: blanco cuando |z| es alto
        sep = N.new('ShaderNodeSeparateXYZ')
        tc = N.new('ShaderNodeTexCoord')
        ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
        po = N.new('ShaderNodeMapRange')
        po.inputs['From Min'].default_value, po.inputs['From Max'].default_value = 0.82, 0.9
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        mx.inputs[7].default_value = (0.9, 0.93, 0.97, 1)
        bs = N.new('ShaderNodeBsdfPrincipled')
        bs.inputs['Roughness'].default_value = 0.55
        out = N.new('ShaderNodeOutputMaterial')
        L.new(tc.outputs['Object'], ns.inputs['Vector'])
        L.new(ns.outputs['Fac'], cr.inputs['Fac'])
        L.new(tc.outputs['Normal'], sep.inputs['Vector'])
        L.new(sep.outputs['Z'], ab.inputs[0])
        L.new(ab.outputs[0], po.inputs['Value'])
        L.new(po.outputs['Result'], mx.inputs[0])
        L.new(cr.outputs['Color'], mx.inputs[6])
        L.new(mx.outputs[2], bs.inputs['Base Color'])
        L.new(bs.outputs['BSDF'], out.inputs['Surface'])
        return m

    def _mat_nubes(self):
        m = bpy.data.materials.new('nubes')
        m.use_nodes = True
        nt, N, L = nodos(m)
        tc = N.new('ShaderNodeTexCoord')
        ns = N.new('ShaderNodeTexNoise')
        ns.inputs['Scale'].default_value = 3.2
        ns.inputs['Detail'].default_value = 8
        mr = N.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.52, 0.68
        bs = N.new('ShaderNodeBsdfPrincipled')
        bs.inputs['Base Color'].default_value = (1, 1, 1, 1)
        tr = N.new('ShaderNodeBsdfTransparent')
        mix = N.new('ShaderNodeMixShader')
        out = N.new('ShaderNodeOutputMaterial')
        L.new(tc.outputs['Object'], ns.inputs['Vector'])
        L.new(ns.outputs['Fac'], mr.inputs['Value'])
        L.new(mr.outputs['Result'], mix.inputs['Fac'])
        L.new(tr.outputs['BSDF'], mix.inputs[1])
        L.new(bs.outputs['BSDF'], mix.inputs[2])
        L.new(mix.outputs['Shader'], out.inputs['Surface'])
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
        return m

    def _mat_atmos(self):
        m = bpy.data.materials.new('atmos')
        m.use_nodes = True
        nt, N, L = nodos(m)
        lw = N.new('ShaderNodeLayerWeight')
        lw.inputs['Blend'].default_value = 0.35
        pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'
        pw.inputs[1].default_value = 2.2
        em = N.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = (0.25, 0.55, 1, 1)
        em.inputs['Strength'].default_value = 2.5
        tr = N.new('ShaderNodeBsdfTransparent')
        mix = N.new('ShaderNodeMixShader')
        out = N.new('ShaderNodeOutputMaterial')
        L.new(lw.outputs['Facing'], pw.inputs[0])
        L.new(pw.outputs[0], mix.inputs['Fac'])
        L.new(tr.outputs['BSDF'], mix.inputs[1])
        L.new(em.outputs['Emission'], mix.inputs[2])
        L.new(mix.outputs['Shader'], out.inputs['Surface'])
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
        return m

    def _mat_luna(self):
        m = bpy.data.materials.new('luna')
        m.use_nodes = True
        nt, N, L = nodos(m)
        tc = N.new('ShaderNodeTexCoord')
        ns = N.new('ShaderNodeTexNoise')
        ns.inputs['Scale'].default_value = 6
        ns.inputs['Detail'].default_value = 12
        cr = N.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].color = (0.18, 0.18, 0.19, 1)
        cr.color_ramp.elements[1].color = (0.62, 0.61, 0.6, 1)
        bump = N.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = 0.5
        bs = N.new('ShaderNodeBsdfPrincipled')
        bs.inputs['Roughness'].default_value = 0.9
        out = N.new('ShaderNodeOutputMaterial')
        L.new(tc.outputs['Object'], ns.inputs['Vector'])
        L.new(ns.outputs['Fac'], cr.inputs['Fac'])
        L.new(ns.outputs['Fac'], bump.inputs['Height'])
        L.new(cr.outputs['Color'], bs.inputs['Base Color'])
        L.new(bump.outputs['Normal'], bs.inputs['Normal'])
        L.new(bs.outputs['BSDF'], out.inputs['Surface'])
        return m

    def fotograma(self, b3d, p, t, f):
        a = b3d['accion']
        q = suave(p)
        self.giro += 0.12 / FPS
        self.orb += 0.18 / FPS
        self.tierra.rotation_euler = (math.radians(23), 0, self.giro)
        d = b3d.get('luna_dist', self.luna_d)
        self.luna.location = (d * math.cos(self.orb), d * math.sin(self.orb), 0.6 * math.sin(self.orb))
        clave(self.tierra, 'rotation_euler', f)
        clave(self.luna, 'location', f)
        lens, L = 50, self.luna.location.copy()
        if a == 'general':
            c, m = lerp(V(4, -11, 3), V(2.5, -10, 2), q), V(0, 0, 0)
        elif a == 'de_cerca':
            c, m = lerp(V(1.2, -3.3, 1.6), V(0.6, -3.0, 1.9), q), V(-0.6, 0, 1.6)
            lens = 35
        elif a == 'luna':
            c, m = lerp(V(0, -26, 9), V(-4, -24, 6), q), V(0, 0, 0)
            lens = 35
        elif a == 'luna_cerca':
            dirx = L.normalized()
            c, m = L + V(1.4, -2.2, 0.5), L
            lens = 60
        elif a == 'alejarse':
            c, m = lerp(V(2, -10, 1.5), V(30, -220, 40), q ** 1.6), V(0, 0, 0)
        elif a == 'noche':
            c, m = lerp(V(-3, 10, 1), V(-1.5, 10.5, 1.5), q), V(2.5, 0, 0.3)
        else:   # acercarse
            c, m = lerp(V(20, -120, 25), V(2.5, -9, 1.6), q ** 0.6), V(0, 0, 0)
        return c, m, lens
