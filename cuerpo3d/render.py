# python render.py <ancho> <alto> <muestras> <paso> <carpeta> <parte> <partes> [plano[@seg],...]   pinta los fotogramas que le tocan
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from planos import *
w, h, m, paso, dest, parte, partes = *map(int, sys.argv[1:5]), sys.argv[5], int(sys.argv[6]), int(sys.argv[7]); solo = [(q.split('@') + [None])[:2] for q in sys.argv[8].split(',')] if len(sys.argv) > 8 else None
tex = os.environ.get('TEX', '/tmp/cuerpo_tex'); os.makedirs(dest, exist_ok=True); todos = list(range(0, TOTAL, paso)); mios = todos[parte::partes]; M = None; esc = None
for n, e, a, b, f in sorted(PLANOS, key=lambda p: p[1]):
    fs = [(k, f'{dest}/{k:05d}.jpg') for k in mios if a <= k < b] if solo is None or [n, None] in solo else [(a + int(float(s) * (b - a)), f'{dest}/{n}_{s}.jpg') for q, s in solo if q == n]
    for k, sal in fs:
        if os.path.exists(sal): continue
        if esc != e: M = {'A': lambda: A.monta(tex), 'B': lambda: S.monta(tex), 'C': C.monta}[e](); ajustes(w, h, m); esc = e
        t = time.time(); f(M, (k - a) / FPS, (b - a) / FPS); bpy.context.scene.cycles.seed = k; bpy.context.scene.render.filepath = sal; bpy.ops.render.render(write_still=True); print('HECHO', n, k, round(time.time() - t, 1), flush=True)
