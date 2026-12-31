# MIL=<episodio> python mil/seco.py 0/1     ejecuta todos los fotogramas sin pintar: caza en dos minutos el fallo que en la nube tira media hora de 20 maquinas
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, time, collections; bpy.ops.wm.read_factory_settings(use_empty=True)
from comun import DC; sys.path.insert(0,DC); import planos as L; from base import cycles
k,tot=map(int,sys.argv[1].split('/')); X=[(p,i) for p in L.P for i in range(round(p[2]*24),round(p[3]*24))][k::tot]; E=None; mal=collections.Counter(); n=0; t0=time.time()
for (nn,es,a,b,f),i in sorted(X,key=lambda x:(x[0][1],x[1])):
    if E!=es:
        bpy.ops.wm.read_factory_settings(use_empty=True); L._M_limpia(); e=bpy.context.scene; c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); e.collection.objects.link(c); e.camera=c; cycles(270,480,1); S=getattr(L,es.capitalize())(); E=es
    try: f(S,c,max(a,i/24),a,b); n+=1
    except Exception as x: mal[nn,repr(x)]+=1
print(DC.split('/')[-1],k,'bien',n,'mal',dict(mal),round(time.time()-t0))
