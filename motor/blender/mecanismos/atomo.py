"""Atomo de modelo clasico: nucleo de protones (rojos) y neutrones (grises) y electrones azules brillantes en tres orbitas.
Opciones: "electrones" (cuantos, 3 por defecto, hasta 6)."""
import bpy, math, random
from comun import *


class Mecanismo:
    ACCIONES = {
        'general': 'El atomo entero: nucleo en el centro y electrones dando vueltas con su estela.',
        'nucleo': 'Camara muy cerca del nucleo: bolitas rojas y grises apretadas.',
        'electrones': 'Plano siguiendo a un electron por su orbita.',
        'excitado': 'Los electrones se aceleran y brillan mucho mas (energia, calor).',
        'se_parte': 'Fision: destello blanco y el nucleo se rompe en dos trozos que salen despedidos.',
        'vacio': 'Camara lejos: casi todo es espacio vacio, el nucleo es un punto diminuto.',
    }

    def __init__(self, opc):
        mundo((0.005, 0.01, 0.03))
        random.seed(7)
        PROT = mat('proton', (0.85, 0.12, 0.1), 0.0, 0.3)
        NEUT = mat('neutron', (0.55, 0.58, 0.62), 0.3, 0.35)
        self.ELEC = mat('electron', (0.3, 0.7, 1), 0, 0.2, (0.3, 0.7, 1), 8)
        ORB = mat('orbita', (0.4, 0.7, 1), 0, 0.3, (0.3, 0.6, 1), 1.2)
        self.FLASH = mat('flash', (1, 1, 1), 0, 0.5, (1, 0.95, 0.85), 0)
        # nucleo: dos mitades (para la fision) de bolitas apretadas
        self.mitades = [vacio('mitad0'), vacio('mitad1')]
        for i in range(26):
            d = V(random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1)).normalized() * random.uniform(0, 0.42)
            b = esfera('nucleon', 0.17, d, PROT if i % 2 else NEUT, 24)
            b.parent = self.mitades[0 if d.x < 0 else 1]
        # orbitas inclinadas con sus electrones
        n = max(1, min(6, opc.get('electrones', 3)))
        self.orbitas = []
        for k in range(n):
            piv = vacio(f'orbita{k}')
            piv.rotation_euler = (math.radians(70), 0, math.pi * k / n)
            bpy.ops.mesh.primitive_torus_add(major_radius=2.6, minor_radius=0.012, major_segments=128, minor_segments=8)
            anillo = poner(bpy.context.object, ORB)
            anillo.parent = piv
            e = esfera(f'e{k}', 0.13, (2.6, 0, 0), self.ELEC, 24)
            e.parent = piv
            le = luz(f'le{k}', 'POINT', (2.6, 0, 0), 15, (0.3, 0.7, 1))
            le.data.shadow_soft_size = 0.1
            le.parent = piv
            self.orbitas.append((piv, e, le, k * 2.1))
        self.flash = esfera('flash', 0.6, (0, 0, 0), self.FLASH, 32)
        luz('nucleo_luz', 'POINT', (0, -1.2, 0.8), 40, (1, 0.8, 0.6))
        estudio((0, 0, 0), 8)
        self.ang = 0.0

    def fotograma(self, b3d, p, t, f):
        a = b3d['accion']
        q = suave(p)
        vel = 4.0 if a == 'excitado' else 1.2
        self.ang += vel / FPS
        for piv, e, le, fase in self.orbitas:
            u = self.ang * (1 + 0.15 * fase) + fase
            e.location = le.location = (2.6 * math.cos(u), 2.6 * math.sin(u), 0)
            clave(e, 'location', f)
            clave(le, 'location', f)
        brillo(self.ELEC, (0.3, 0.7, 1), 30 if a == 'excitado' else 8, f)
        sep = suave((p - 0.3) / 0.6) if a == 'se_parte' else 0.0
        for s, m in zip((-1, 1), self.mitades):
            m.location = (s * 3.5 * sep, 0, s * 0.6 * sep)
            m.rotation_euler = (0, s * 1.5 * sep, 0)
            clave(m, 'location', f)
            clave(m, 'rotation_euler', f)
        fl = math.exp(-((p - 0.32) / 0.06) ** 2) if a == 'se_parte' else 0.0
        self.flash.scale = (0.2 + 3 * fl,) * 3
        clave(self.flash, 'scale', f)
        brillo(self.FLASH, (1, 0.95, 0.85), 80 * fl, f)
        lens = 50
        if a in ('general', 'excitado', 'se_parte'):
            c, m = lerp(V(-3, -9, 3), V(-1.5, -9.5, 1.5), q), V(0, 0, 0)
        elif a == 'nucleo':
            c, m = lerp(V(0.8, -2.6, 0.6), V(0.5, -1.9, 0.3), q), V(0, 0, 0)
            lens = 60
        elif a == 'electrones':
            piv, e, le, _ = self.orbitas[0]
            pe = piv.rotation_euler.to_matrix() @ V(*e.location)
            c, m = pe * 1.6 + V(0, -1.5, 0.8), pe
        else:   # vacio
            c, m = lerp(V(-2, -9, 2), V(-8, -40, 8), q), V(0, 0, 0)
        return c, m, lens
