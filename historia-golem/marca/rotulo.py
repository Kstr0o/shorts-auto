# Rotulo del banner: marca.py banner fondo.png 20 && python rotulo.py
from PIL import Image,ImageFilter
G={'O':'01110 10001 10001 10001 10001 10001 01110','V':'10001 10001 10001 10001 10001 01010 00100','E':'11111 10000 10000 11110 10000 10000 11111','R':'11110 10001 10001 11110 10100 10010 10001','W':'10001 10001 10001 10101 10101 10101 01010','L':'10000 10000 10000 10000 10000 10000 11111','D':'11110 10001 10001 10001 10001 10001 11110','U':'10001 10001 10001 10001 10001 10001 01110','N':'10001 11001 11001 10101 10011 10011 10001','T':'11111 00100 00100 00100 00100 00100 00100','Y':'10001 10001 01010 00100 00100 00100 00100','M':'10001 11011 10101 10101 10001 10001 10001','B':'11110 10001 10001 11110 10001 10001 11110','H':'10001 10001 10001 11111 10001 10001 10001','A':'01110 10001 10001 11111 10001 10001 10001','S':'01111 10000 10000 01110 00001 00001 11110','C':'01110 10001 10000 10000 10000 10001 01110','.':'00000 00000 00000 00000 00000 00000 00100'}
def linea(im,t,x,y,p,col,som,borde):
    M=Image.new('L',(im.width//1,im.height),0);px=M.load();cx=x
    for ch in t:
        if ch==' ':cx+=4*p;continue
        for j,f in enumerate(G[ch].split()):
            for i,b in enumerate(f):
                if b=='1':
                    M.paste(255,(cx+i*p,y+j*p,cx+i*p+p,y+j*p+p))
        cx+=6*p
    k=borde*2+1;B=M.filter(ImageFilter.MaxFilter(k));S=Image.new('L',im.size,0);d=max(3,p//2)
    for q in range(1,d+1,2):S.paste(255,(0,q),B)
    im.paste((26,12,58),(0,0),S);im.paste((26,12,58),(0,0),B);C=Image.new('L',im.size,0);C.paste(255,(0,max(2,p//3)),M);im.paste(som,(0,0),C);im.paste(col,(0,0),M);return cx
im=Image.open('fondo.png').convert('RGB')
linea(im,'OVERWORLD',545,535,18,(255,250,240),(190,176,214),9);linea(im,'UNTOLD',545,697,18,(255,214,70),(226,140,30),9);linea(im,'EVERY MOB HAS A SECRET.',549,862,6,(255,250,240),(255,250,240),5)
im.save('banner.jpg',quality=93)
F=Image.new('RGB',(1600,1340),(15,15,15));F.paste(im.resize((1600,900),Image.LANCZOS),(0,0));F.paste(im.crop((507,508,2053,931)),(27,910));F.save('prueba2.jpg',quality=90)
