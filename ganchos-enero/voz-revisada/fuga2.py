# fuga2.py h... : para cada frase cortada dentro de una toma, lista los silencios alrededor del corte y avisa si el corte no cae en el mas largo
import sys,json; H=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'/root/voz')
from elige import *
for h in H:
    D='/root/voz/%s-tomas'%h
    try: J=json.load(open(D+'/frases.json')); Q=json.load(open(D+'/voz.json')); TI=json.load(open(D+'/tiempos_fin.json')); y,R=sf.read(D+'/voz_fin.wav')
    except Exception as e: print(h,e); continue
    for k,(a,b_) in enumerate(TI):
        B=[(i,p) for i,p in enumerate(J['BL']) if p[0]<=k<=p[1]]
        if not B: continue
        b=B[0][0]; j=k-B[0][1][0]; c=[]
        for q in [q for q in Q if q['b']==b and len(q['frases'])>j]:
            s,r=sf.read('%s/b%d_%d.wav'%(D,b,q['t'])); i,f=trozo(s,r,q['frases'],j); z=rapido(s[int(i*r):int(f*r)],r); e=env(z,48000); on=np.where(e>e.max()*10**-3.5)[0]; a0=max(0,on[0]-480); c.append((abs((on[-1]-a0)/48000-(b_-a)),q['t'],i,f,s,r))
        c=sorted(c,key=lambda u:u[0])[0]; _,t,i,f,s,r=c; n=int(.005*r); pk=20*np.log10(max(np.sqrt((s[u:u+n*4]**2).mean()) for u in range(0,len(s)-4*n,n*4)))
        for nom,x in (('INI',i),('FIN',f)):
            if x<=.02 or x>=len(s)/r-.02: continue
            A=int((x-.3)*r); A=max(A,0); L=[20*np.log10(np.sqrt((s[u:u+n]**2).mean())+1e-6)-pk for u in range(A,min(len(s)-n,A+int(.6*r)),n)]; S=[];u=0
            while u<len(L):
                if L[u]<-32:
                    v=u
                    while v<len(L) and L[v]<-32: v+=1
                    if (v-u)*5>=20: S.append((round(A/r+u*.005-x,3),round(A/r+v*.005-x,3)))
                    u=v
                else: u+=1
            if not S: print(h,k,nom,'SIN SILENCIO'); continue
            m=max(S,key=lambda q:q[1]-q[0]); en=m[0]-.01<=0<=m[1]+.01
            if len(S)>1 or not en: print('%-8s %2d %s toma %d dif %.3f corte en 0; silencios %s %s| %s'%(h,k,nom,t,c[0],S,'' if en else '<<< FUERA DEL MAS LARGO ',J['F'][k]))
