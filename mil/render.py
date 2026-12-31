# python mil/render.py <planos con comas | salon | jardin | todo> ancho alto muestras paso salida [parte/total] [segundo relativo 0..1]     pinta a 24 por segundo, 1 de cada "paso" fotogramas
# python mil/render.py todos     lista los planos y deja sus tiempos en voz/planos.json (los usan sonido.py y montar.py)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, time; bpy.ops.wm.read_factory_settings(use_empty=True)
from comun import DC; sys.path.insert(0, DC); import planos as L; from base import cycles
if sys.argv[1] == 'todos':
    import json; json.dump({n: [round(a, 3), round(b, 3)] for n, e, a, b, f in L.P}, open(DC + '/voz/planos.json', 'w')); print('PLANOS', ' '.join(f'{n}:{round((b-a)*24)}' for n, e, a, b, f in L.P), 'FIN', L.FIN); sys.exit()
q, w, h, m, paso, D = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]; k, tot = map(int, (sys.argv[7] if len(sys.argv) > 7 else '0/1').split('/')); suelto = [float(x) for x in sys.argv[8].split(',')] if len(sys.argv) > 8 else None; os.makedirs(D, exist_ok=True)
X = [(p, i) for p in L.P if q == 'todo' or p[0] in q.split(',') or p[1] == q for i in (range(round(p[2]*24), round(p[3]*24)) if suelto is None else [round((p[2] + (p[3]-p[2])*u)*24) for u in suelto]) if suelto is not None or i % paso == 0]; X = X[k::tot]; S = E = None
for (n, esc_, a, b, f), i in sorted(X, key=lambda x: (x[0][1], x[1])):
    if E != esc_:       # una escena cada vez
        bpy.ops.wm.read_factory_settings(use_empty=True); L._M_limpia(); e = bpy.context.scene; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); e.collection.objects.link(c); e.camera = c; cycles(w, h, m); e.view_settings.view_transform = 'AgX'; e.view_settings.look = 'AgX - Punchy'; e.view_settings.exposure = .6; S = L.Salon() if esc_ == 'salon' else L.Jardin(); E = esc_
    n_ = f'{D}/f{i:05d}.jpg'
    if os.path.exists(n_): continue
    t0 = time.time(); f(S, c, max(a, i/24), a, b); t1 = time.time(); e.cycles.seed = i; e.render.filepath = os.path.abspath(n_); bpy.ops.render.render(write_still=True); print('HECHO', n, i, round(t1-t0, 1), round(time.time()-t1, 1), flush=True)
