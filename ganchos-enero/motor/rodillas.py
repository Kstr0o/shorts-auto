# Aplica una vez a seres.py y bichos.py: un rodillo del color de la ropa en codos y rodillas, para que al doblar no se vea el hueco oscuro.
# Uso: python rodillas.py <carpeta donde estan seres.py y bichos.py>
import sys, os
d = sys.argv[1]
def cambia(f, a, b):
    p = os.path.join(d, f); t = open(p, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in t else '\n'; t = t.replace('\r\n', '\n')
    if 'rotula(' in t: print(f, 'ya estaba'); return
    assert t.count(a) == 1, (f, t.count(a)); open(p, 'w', encoding='utf-8', newline='').write(t.replace(a, b).replace('\n', nl)); print(f, 'cambiado')
cambia('seres.py', "class Ser:\n", '''def rotula(nombre, rgb, padre, y=0., r=1.93, w=3.88, n=16):
    """Codo o rodilla: un rodillo del color de la ropa en la bisagra, para que al doblar no se vea el hueco. y: centro, en pixeles."""
    C = [(r * Q * math.cos(2 * PI * k / n), s * w * Q / 2 + y * Q, r * Q * math.sin(2 * PI * k / n)) for s in (-1, 1) for k in range(n)]; F = [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)] + [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    me = bpy.data.meshes.new(nombre); me.from_pydata(C, [], F); me.validate(); me.materials.append(mc.liso(nombre, rgb, .85)); o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); o.parent = padre; return o


class Ser:
''')
L = "{'corte': (6, 12), 'inf': -.03, **e})], (0, 6, 0), b)\n"
cambia('bichos.py', L, L + "            for m, u, v, y in (('ant', bu, bv, sg), ('pan', pu, pv, 0)): seres.rotula(nombre + 'rot' + m + n, tuple(a[v + 9:v + 11, u + 4:u + 8, :3].reshape(-1, 3).mean(0)), s.j[m + n], y)\n")
