# Corta cada frase de la toma elegida y la coloca en la linea de tiempo: voz.wav + tiempos.json (frase, inicio, fin, palabras)
import json, os, sys, subprocess, numpy as np, soundfile as sf
AQ=os.path.dirname(os.path.abspath(__file__)); V=AQ+'/voz/caso1/'; C=json.load(open(AQ+'/caso1.json'))['frases']
TOMA=dict(nina='nina_200',hombre='hombre_002',operadora='operadora_212',abuela='abuela_100'); TOMA.update(dict(a.split('=') for a in sys.argv[1:]))
HUECO=[.0,.12,.16,.22,.75,.14,.16,.24,.55,.18,.12,.222,.42,.78,1.15,3.7,.0]; VEL=dict(nina=1.06,hombre=1.12,operadora=1.08,abuela=1.08)
OTRA={10:('nina_202',1.62)}       # frase que en la toma elegida no se entendia ("And he" sonaba a "Can you"): sale de otra toma, con esta duracion
D={q:(sf.read(V+t+'.flac',dtype='float32'),json.load(open(V+t+'.json'))) for q,t in TOMA.items()}; it={q:0 for q in TOMA}; norm=lambda s: ''.join(c for c in s.lower() if c.isalnum()); T=[]; t=.08; piezas=[]
for k,(q,txt) in enumerate(C):
    (a,sr),P=D[q]; obj=norm(txt).replace('911',''); i=it[q]; ac=''; j=i
    while j<len(P) and len(ac)<len(obj): ac+=norm(P[j][2]).replace('911','').replace('9','').replace('1',''); j+=1
    while txt.endswith('911.') and j<len(P) and norm(P[j][2]) in('1','11','911','9'): j+=1
    it[q]=j
    if k in OTRA:
        (a,sr),P=(sf.read(V+OTRA[k][0]+'.flac',dtype='float32'),json.load(open(V+OTRA[k][0]+'.json'))); L=[norm(p[2]) for p in P]; O=[norm(w) for w in txt.split()]; i=next(x for x in range(len(L)) if L[x:x+len(O)]==O); j=i+len(O)
    W=P[i:j]; e=np.sqrt(np.convolve(a**2,np.ones(int(.02*sr))/int(.02*sr),'same')); lo=P[i-1][1] if i else 0; hi=P[j][0] if j<len(P) else len(a)/sr
    s0=max(lo,W[0][0]-.25); s1=min(hi,W[-1][1]+.35); z=np.where(e[int(s0*sr):int(s1*sr)]>.012)[0]; s0,s1=s0+max(0,z[0]/sr-.03),s0+z[-1]/sr+.06
    x=a[int(s0*sr):int(s1*sr)].copy(); n=int(.01*sr); x[:n]*=np.linspace(0,1,n); n=int(.04*sr); x[-n:]*=np.linspace(1,0,n); v=(s1-s0)/OTRA[k][1] if k in OTRA else VEL[q]
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af',f'aresample=48000,atempo={v}','-f','f32le','-'],input=x.tobytes(),capture_output=True,check=True).stdout,'<f4').copy(); x*=.10/np.sqrt((x[abs(x)>.02]**2).mean())
    t+=HUECO[k]; T.append(dict(quien=q,texto=txt,ini=round(t,3),fin=round(t+len(x)/48000,3),oido=' '.join(w[2] for w in W),pal=[[round(t+max(0,w[0]-s0)/v,3),round(t+(w[1]-s0)/v,3),w[2]] for w in W])); piezas.append((t,x)); t=T[-1]['fin']; print(k,q,T[-1]['ini'],T[-1]['fin'],round(T[-1]['fin']-T[-1]['ini'],2),T[-1]['oido'])
json.dump(T,open(V+'tiempos.json','w'),indent=0); A=np.zeros(int((t+.3)*48000),np.float32)
for u,x in piezas: A[int(u*48000):int(u*48000)+len(x)]+=x
sf.write(V+'voz.flac',A,48000); print('total',round(t,2))
