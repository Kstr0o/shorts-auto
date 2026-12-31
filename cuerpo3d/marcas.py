# Donde cae en pantalla cada cosa que lleva rotulo (sin pintar nada): marcas.json
import json
from planos import *
from bpy_extras.object_utils import world_to_camera_view as wcv
nada = lambda *a, **k: None
for m, ns in ((A, 'pinta_piel pinta_dedos'), (S, 'pinta vasos piel_frente derrame'), (C, 'pinta_tira escamas_sueltas')):
    for n in ns.split(): setattr(m, n, nada)
limpia(); mundo((0, 0, 0), 0); bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = 1920, 1080; dedos_corte = nada
import planos; planos.dedos_corte = nada; planos.hilo2 = nada
R9 = S.ZC; PTS = dict(bolsa=dict(pared=(.86, -.05, R9 + .52), punto=(0, 0, .24)), tira=dict(piel=(.6, 0, .50), pared=(1.70, 0, -1.62)), fuera=dict(piel=(-.6, 0, .55)), hacia=dict(pared=(1.75, 0, 1.45)), queda=dict(pared=(.80, -.05, R9 + .42)))
sal = {}
for n, e, a, b, f in PLANOS:
    if n in PTS:
        for k in range(a, b):
            f(dict(pasta=None), (k - a) / FPS, (b - a) / FPS); bpy.context.view_layer.update(); sal[k] = {q: [round(c, 4) for c in wcv(bpy.context.scene, D.objects['cam'], Vector(p))[:2]] for q, p in PTS[n].items()}
json.dump(dict(planos=[[n, a, b] for n, e, a, b, f in PLANOS], pos=sal, total=TOTAL), open(AQ + '/marcas.json', 'w')); print(TOTAL, [(n, a, b) for n, e, a, b, f in PLANOS])
