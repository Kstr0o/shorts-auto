# tirones: planos casi quietos en los que la imagen cambia de golpe en pocos fotogramas sin ser un corte
import sys, subprocess, numpy as np
f=sys.argv[1]; a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','scale=180:320,format=gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,320,180).astype(np.float32)
a=a[:, :215]; d=abs(np.diff(a,axis=0)).mean((1,2)); o=[]
for k in range(9,len(d)-6):
    b=np.median(d[k-9:k-1]); m=d[k:k+4].mean()
    if d[k]>2.6*b and m>2.4*b and d[k]>7 and d[k]<30 and d[k-9:k].max()<25 and (not o or k-o[-1][0]>12): o.append((k,round(b,1),round(float(d[k:k+4].max()),1)))
print(f.split('/')[-2], ' '.join('%.2fs(%s>%s)'%((k+1)/30,b,m) for k,b,m in o))
