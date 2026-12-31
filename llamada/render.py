# python llamada/render.py <planos con comas | cuarto | central | cuarto:p03,p20> ancho alto muestras paso salida [parte/total]     pinta a 24 por segundo, 1 de cada "paso" fotogramas
# python llamada/render.py todos     lista los planos
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, time; bpy.ops.wm.read_factory_settings(use_empty=True)
import planos as L; from base import cycles
if sys.argv[1] == 'todos': print('PLANOS', ' '.join(f'{n}:{round((b-a)*24)}' for n, e, a, b, f in L.P), 'FIN', L.FIN); sys.exit()
q, w, h, m, paso, D = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]; k, tot = map(int, (sys.argv[7] if len(sys.argv) > 7 else '0/1').split('/')); os.makedirs(D, exist_ok=True); e = bpy.context.scene
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); e.collection.objects.link(c); e.camera = c; cycles(w, h, m); E = {}
esc_q, _, sub = q.partition(':'); X = [(p, i) for p in L.P if p[0] in q.split(',') or p[1] == esc_q and (not sub or p[0] in sub.split(',')) for i in range(round(p[2]*24), round(p[3]*24)) if i % paso == 0]
for (n, esc_, a, b, f), i in X[k::tot]:
    S = E.get(esc_) or E.setdefault(esc_, L.Cuarto() if esc_ == 'cuarto' else L.Central()); n_ = f'{D}/f{i:05d}.jpg'
    if os.path.exists(n_): continue
    t0 = time.time(); f(S, c, i/24, a, b); t1 = time.time(); e.cycles.seed = i; e.render.filepath = n_; bpy.ops.render.render(write_still=True); print('HECHO', n, i, round(t1-t0, 1), round(time.time()-t1, 1), flush=True)
