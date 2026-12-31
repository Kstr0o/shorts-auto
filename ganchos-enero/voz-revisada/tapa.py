# cuanto tapan la musica y los efectos a cada palabra (300-4000 Hz): tapa.py mezcla.wav voz.wav palabras.json   Palabras [ini, fin, texto, frase]
import json,sys,numpy as np,soundfile as sf
def lee(f):
    x,s=sf.read(f); x=x if x.ndim==1 else x.mean(1); n=int(len(x)*16000/s); X=np.fft.rfft(x); X=X[:n//2+1] if s>16000 else X; fr=np.arange(len(X))*16000/n; X[(fr<300)|(fr>4000)]=0; return np.fft.irfft(X,n)
m,v=lee(sys.argv[1]),lee(sys.argv[2]); N=2**int(np.ceil(np.log2(len(m)+len(v)))); c=np.fft.irfft(np.fft.rfft(m,N)*np.conj(np.fft.rfft(v,N)),N); d=int(c.argmax()); d=d-N if d>N//2 else d
v=np.roll(np.pad(v,(0,max(0,len(m)-len(v))))[:len(m)],d); r=[]
for a,b,w,f in json.load(open(sys.argv[3])):
    i,j=int(a*16000)+d,int(b*16000)+d; x,y=m[i:j],v[i:j]; k=(x@y)/(y@y+1e-9); q=x-k*y; r.append((round(10*np.log10((k*k*(y@y)+1e-9)/(q@q+1e-9)),1),w,round(a,1)))
print('desfase',d/16000,'mediana',np.median([z for z,_,_ in r]),'peores',[(float(z),w,t) for z,w,t in sorted(r)[:9]])
