# fuga.py h... : trozos de sonido sueltos (separados por silencio) al principio o al final de cada frase: restos de la frase vecina
import sys,json,numpy as np,soundfile as sf
for h in sys.argv[1:]:
    D='/root/voz/%s-tomas/'%h
    try: y,r=sf.read(D+'voz_fin.wav'); T=json.load(open(D+'guion_fin.json'))['frases']
    except Exception as e: print(h,'no',e); continue
    y=y if y.ndim==1 else y[:,0]; n=int(.01*r)
    for k,(a,b,t) in enumerate(T):
        s=y[int((a-.02)*r):int((b+.06)*r)]; m=len(s)//n; e=np.array([np.sqrt((s[i*n:i*n+n]**2).mean())+1e-9 for i in range(m)]); d=20*np.log10(e/e.max()); on=d>-38
        I=[];i=0
        while i<m:
            if on[i]:
                j=i
                while j<m and on[j]: j+=1
                I.append([i,j]); i=j
            else: i+=1
        J=[]
        for q in I:
            if J and q[0]-J[-1][1]<3: J[-1][1]=q[1]
            else: J.append(q)
        def z(q): v=s[q[0]*n:q[1]*n]; return (np.diff(np.sign(v))!=0).mean()*r/2
        for nom,q,o in (('INI',J[0],J[1] if len(J)>1 else None),('FIN',J[-1],J[-2] if len(J)>1 else None)):
            if o is None: continue
            du=(q[1]-q[0])*.01; g=(o[0]-q[1] if nom=='INI' else q[0]-o[1])*.01; zz=z(q)
            if du<.2 and g>=.03 and (zz>2500 or nom=='INI'): print('%-9s %2d %s dura %.2f hueco %.2f silbido %5.0f Hz nivel %.0f | %s'%(h,k,nom,du,g,zz,d[q[0]:q[1]].max(),t))
