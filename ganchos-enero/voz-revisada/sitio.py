# sitio_tmp.py historia : personajes que se ven en un plano que no los ha colocado (se quedan en su sitio de partida, metidos en otro)
# previa.py historia plano:t,t,t [plano:t,t] [--e 22] [--m 8] : fotogramas sueltos en pequeno, en CPU, con texturas inventadas. Salida /root/m/out/<historia>_<plano>_<t>.png y una hoja
import sys, os; A0 = sys.argv[1:]; sys.path.insert(0, '/root/m'); import stub
h = A0[0]; esc = int(os.environ.get('E', 22)); mu = int(os.environ.get('M', 8)); D = '/root/m/historia-'; sys.path[:0] = [D + h, D + 'golem', D + 'zombi', D + 'esqueleto']
import bpy, mc
def _est(nom):
    sx, sy, sz = 7, 7, 6; o = {}
    for x in range(sx):
        for y in range(sy):
            for z in range(sz):
                if z == 0: o[(x, y, z)] = ('cobblestone', {})
                elif x in (0, sx - 1) or y in (0, sy - 1) or z == sz - 1: o[(x, y, z)] = ('oak_planks' if z < sz - 1 else 'oak_log', {})
    return o, (sx, sy, sz)
mc.estructura = _est
if h in ('hambre', 'sombra', 'olvido', 'pensar', 'puertas', 'dolor', 'suelo', 'gallina', 'manos', 'pasos', 'risa', 'cofre', 'luna', 'cerdos', 'palabra'): stub.CAJA['oak_door'] = ([13, 0, 0], [16, 16, 16])
import planos as PL, time
os.makedirs('/root/m/out', exist_ok=True); E = PL.construir(); sc = E.sc; TF = '/root/voz/%s-tomas/tiempos_fin.json' % h; T = PL.tiempos(__import__('json').load(open(TF)) if os.path.exists(TF) else None); E.T = T; C = PL.cortes(T); E.ini = {n: i / 30 for n, i, _ in C}; DU = {n: (b - a) / 30 for n, a, b in C}
import vida, os
if os.environ.get('VIEJA'): import vida_vieja as vida
from bpy_extras.object_utils import world_to_camera_view as wc
V = vida.Vida(E, estela=False, grano=False)
DU = {n: (b - a) / 30 for n, a, b in C}
hijos = {n: [o for o in q.raiz.children_recursive if o.type == 'MESH'] for n, q in E.gente.items()}; LL = set()
for n, q in E.gente.items(): q.en = (lambda *a, n=n, f=q.en, **k: (LL.add(n), f(*a, **k))[1])
for p in PL.PLANOS:
    LL.clear(); ba = {n: tuple(q.raiz.location) for n, q in E.gente.items()}; V.plano(*PL.PLANOS[p], DU[p]); V.mueve(DU[p] / 2); m = []
    for n, L in hijos.items():
        q = E.gente[n]
        if n in LL or tuple(q.raiz.location) != ba[n]: continue
        vis = [o for o in L if not o.hide_render and max(abs(v) for v in o.matrix_world.to_scale()) > .002]; c = [wc(sc, E.cam, o.matrix_world.translation) for o in vis]
        if any(-.05 < u.x < 1.05 and -.05 < u.y < 1.05 and u.z > 0 for u in c): m.append((n, q.raiz.name, tuple(round(v, 2) for v in q.raiz.location)))
    if m: print(p, m, flush=True)
print('FIN')
