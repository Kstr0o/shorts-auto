"""Agujero negro: esfera negra con disco de acrecion naranja que gira y un anillo de luz encima (como se ve en las fotos).
Un objeto que cae se estira y desaparece."""
import bpy, math
from comun import *
from mecanismos._base import Base


class Mecanismo(Base):
    ACCIONES = {
        'general': 'El agujero negro con su disco brillante girando, un poco inclinado.',
        'de_cerca': 'Rozando el borde del disco: luz naranja pasando a toda velocidad.',
        'gira': 'La camara da media vuelta alrededor.',
        'lejos': 'Se aleja: un punto brillante entre estrellas.',
        'cae': 'Una roca cae hacia el centro, se estira como un espagueti y desaparece.',
        'horizonte': 'La camara se acerca al negro hasta que lo llena todo.',
        'crece': 'El agujero y su disco se hacen cada vez mas grandes.',
    }
    TAM = 3.0
    GIRO = 0.0
    FONDO = False

    def construir(self, opc):
        estrellas(400, 4)
        NEGRO = mat('negro', (0, 0, 0), 0, 1.0)
        NEGRO.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.0   # negro de verdad, sin reflejos
        self.DISCO = mat('disco', (0.3, 0.08, 0.01), 0, 0.5, (1, 0.45, 0.08), 1.1)
        nt = self.DISCO.node_tree
        b = nt.nodes['Principled BSDF']
        grad = nt.nodes.new('ShaderNodeTexGradient')
        grad.gradient_type = 'SPHERICAL'
        mapa = nt.nodes.new('ShaderNodeMapping')
        mapa.inputs['Scale'].default_value = (0.2, 0.2, 0.2)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (0.25, 0.02, 0.0, 1)         # borde de fuera rojo oscuro
        ramp.color_ramp.elements[1].position = 0.72
        ramp.color_ramp.elements[1].color = (1, 0.75, 0.35, 1)          # borde de dentro casi blanco
        mid = ramp.color_ramp.elements.new(0.45)
        mid.color = (1, 0.32, 0.03, 1)
        nt.links.new(tc.outputs['Object'], mapa.inputs['Vector'])
        nt.links.new(mapa.outputs['Vector'], grad.inputs['Vector'])
        ondas = nt.nodes.new('ShaderNodeTexWave')                      # vetas en espiral para que se note que gira
        ondas.wave_type = 'RINGS'
        ondas.inputs['Scale'].default_value = 0.15
        ondas.inputs['Distortion'].default_value = 4
        ondas.inputs['Detail'].default_value = 4
        mezcla = nt.nodes.new('ShaderNodeMath')
        mezcla.operation = 'MULTIPLY_ADD'
        mezcla.inputs[1].default_value = 0.15
        nt.links.new(tc.outputs['Object'], ondas.inputs['Vector'])
        nt.links.new(ondas.outputs['Fac'], mezcla.inputs[0])
        nt.links.new(grad.outputs['Fac'], mezcla.inputs[2])
        nt.links.new(mezcla.outputs['Value'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], b.inputs['Emission Color'])
        self.grupo = vacio('agujero')
        esfera('horizonte', 1.0, (0, 0, 0), NEGRO, 64).parent = self.grupo
        self.discos = []
        for k, (r1, r2) in enumerate(((1.5, 4.8), (1.3, 1.9))):        # el disco y el anillo fino de luz
            bpy.ops.mesh.primitive_circle_add(vertices=128, radius=r2, fill_type='NGON')
            d = bpy.context.object
            d.modifiers.new('s', 'SOLIDIFY').thickness = 0.02
            hueco = cil('hueco', r1, 1, (0, 0, 0))
            md = d.modifiers.new('b', 'BOOLEAN')
            md.operation, md.object = 'DIFFERENCE', hueco
            hueco.hide_render = True
            tx = bpy.data.textures.new('rayas', 'WOOD')
            tx.wood_type, tx.noise_scale = 'RINGNOISE', 0.3
            dm = d.modifiers.new('d', 'DISPLACE')
            dm.texture, dm.strength = tx, 0.03
            poner(d, self.DISCO)
            d.parent = self.grupo
            self.discos.append(d)
        # el anillo de arriba (la luz que da la vuelta por detras): de canto hacia la camara
        self.discos[1].rotation_euler = (math.radians(80), 0, 0)
        poner(self.discos[1], mat('anillo', (0.4, 0.12, 0.02), 0, 0.5, (1, 0.42, 0.07), 0.9))   # naranja liso: con el degradado del disco salia crema
        self.grupo.rotation_euler = (math.radians(12), 0, 0)
        self.roca = esfera('roca', 0.2, (0, 0, -60), ruido('roca', (0.3, 0.28, 0.25), (0.5, 0.45, 0.4), 6, 0, 0.8, bultos=0.5), 24)
        self.ang = 0.0

    def animar(self, a, p, t, f):
        q = suave(p)
        self.ang += 0.8 / FPS
        self.discos[0].rotation_euler = (0, 0, self.ang)
        clave(self.discos[0], 'rotation_euler', f)
        k = lerp(1, 2.2, q) if a == 'crece' else 1.0
        self.grupo.scale = (k, k, k)
        clave(self.grupo, 'scale', f)
        if a == 'cae':
            r = lerp(5.5, 1.0, q ** 1.5)
            ang = q * 5
            self.roca.location = (r * math.cos(ang), r * math.sin(ang) * 0.6, 0.6 * (1 - q))
            est = 1 + 5 * q ** 3
            self.roca.scale = (est, 1 / math.sqrt(est), 1 / math.sqrt(est))
            self.roca.rotation_euler = (0, 0, ang + math.pi / 2)
            self.roca.hide_render = q > 0.97
        else:
            self.roca.location, self.roca.scale, self.roca.hide_render = (0, 0, -60), (1, 1, 1), False
        for prop in ('location', 'scale', 'rotation_euler', 'hide_render'):
            self.roca.keyframe_insert(prop, frame=f)

    def plano(self, a, p, q, t):
        if a == 'general':
            return lerp(V(-2, -14, 2.5), V(-1, -13, 1.8), q), V(0, 0, 0), 40
        if a == 'de_cerca':
            return lerp(V(4.2, -2.5, 0.25), V(3.0, -3.4, 0.2), q), V(0, 0, 0), 35
        if a == 'horizonte':
            return lerp(V(0, -12, 1.5), V(0, -1.6, 0.15), q ** 2), V(0, 0, 0), 40
        if a == 'cae':
            return lerp(V(-3, -12, 4), V(-2, -11, 3), q), V(0, 0, 0), 40
        return None
