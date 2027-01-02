# Aplica una vez a bichos.py, despues de rodillas.py: un rodillo del color del pantalon en la cadera, a lo ancho, para que al echar el cuerpo atras no se vea la raya negra entre camiseta y pantalon.
# Uso: python cintura.py <carpeta donde esta bichos.py>
import sys, os
p = os.path.join(sys.argv[1], 'bichos.py'); t = open(p, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in t else '\n'; t = t.replace('\r\n', '\n')
L = "        s.manoI = vacio(nombre + 'manoI', s.j['antI'], (0, Q, -6 * Q))"
if "'rotcad'" in t: sys.exit('bichos.py ya estaba')
assert t.count(L) == 1, t.count(L)
open(p, 'w', encoding='utf-8', newline='').write(t.replace(L, "        seres.rotula(nombre + 'rotcad', tuple(a[pv + 9:pv + 11, pu + 4:pu + 8, :3].reshape(-1, 3).mean(0)), s.cad, 0, 1.93, 7.88)\n" + L).replace('\n', nl)); print('bichos.py cambiado')
