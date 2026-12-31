# python llamada/montar.py video_mudo.mp4 salida.mp4 [ancho]     rotulos (llamada, cuenta atras, subtitulos por personaje) + mezcla de sonido
import json, os, subprocess, sys; from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); V = AQ + '/voz/caso1/'; T = json.load(open(V + 'tiempos.json')); ent, sal = sys.argv[1:3]; w = int(sys.argv[3]) if len(sys.argv) > 3 else 1080; h = w*16//9; k = w/1080
FN = lambda n, s: ImageFont.truetype(f'{AQ}/../assets/fuentes/{n}.ttf', int(s*k)); COL = dict(nina=(255, 150, 190), operadora=(120, 205, 255), hombre=(255, 176, 84), abuela=(120, 205, 255))
LLEGA = T[12]['fin']+.12; RELOJ = T[3]['fin']+.05; ENTRA = T[14]['fin']+.18; FIN = T[15]['fin']+.06
def trozos():       # de 1 a 3 palabras por rotulo, con el texto del guion y los tiempos de la voz
    S = []
    for q, f in enumerate(T):
        P = f['texto'].split(); n = len(P); pal = f['pal']; ini = [pal[min(len(pal)-1, round(i*(len(pal)-1)/max(1, n-1)))][0] if len(pal) != n else pal[i][0] for i in range(n)]; G = [[]]
        for i, p in enumerate(P):
            if G[-1] and (len(G[-1]) == 3 or len(' '.join(P[j] for j in G[-1] + [i])) > 15 or P[G[-1][-1]][-1] in '.?!' or (P[G[-1][-1]][-1] == ',' and len(' '.join(P)) > 15)): G.append([])
            G[-1].append(i)
        for j, g in enumerate(G): S.append((0 if not S else f['ini'] if j == 0 else ini[g[0]], ini[G[j+1][0]] if j+1 < len(G) else f['fin']+.04, ' '.join(P[i] for i in g), COL[f['quien']], 1500 if q == 5 else 1275 if q == 12 and j < 2 else 1385))       # en los primeros planos de la operadora, fuera de su boca
    return [(a, min(b, S[i+1][0]) if i+1 < len(S) else b, s, c, y) for i, (a, b, s, c, y) in enumerate(S)]
S = trozos() + [(LLEGA + .18*i, LLEGA + .18*(i+1) + (.10 if i == 2 else 0), ' '.join(['KNOCK']*(i+1)), (255, 255, 255), 1385) for i in range(3)]
def pildora(d, t, fondo, tam=84):
    f = FN('Anton-Regular', tam); b = d.textbbox((0, 0), t, font=f); a = (b[2]-b[0])/2 + 40*k; y = 112*k; m = tam*.72*k; d.rounded_rectangle((w/2-a, y, w/2+a, y+2*m), 22*k, fill=fondo); d.text((w/2-(b[0]+b[2])/2, y+m-(b[1]+b[3])/2), t, font=f, fill='white')
def rotula(im, t):
    d = ImageDraw.Draw(im)
    if t < RELOJ or t >= ENTRA+2.85: pildora(d, '911 CALL', (214, 24, 30))
    elif t < ENTRA: r = max(0, LLEGA-t); s = int(-(-r//1)); pildora(d, f'POLICE IN 0:{s:02d}' if s else 'POLICE HERE', (24, 84, 214) if s > 5 else (214, 24, 30), 84 if s > 5 else 92)
    for a, b, s, c, y in S:
        if a <= t < b:
            e = 1 + .12*max(0, 1-(t-a)/.10); f = FN('Baloo2-ExtraBold', 118*e); x = d.textbbox((0, 0), s, font=f, stroke_width=int(11*k))
            if x[2]-x[0] > w*.94: f = FN('Baloo2-ExtraBold', 118*e*w*.94/(x[2]-x[0])); x = d.textbbox((0, 0), s, font=f, stroke_width=int(11*k))
            d.text((w/2-(x[0]+x[2])/2, y*k-(x[1]+x[3])/2), s, font=f, fill=c, stroke_width=int(11*k), stroke_fill=(8, 8, 14))
    return im
if __name__ == '__main__':
    fps = 24; L = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', ent, '-vf', f'fps={fps},scale={w}:{h}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    E = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-i', V + 'mezcla.wav', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', sal], stdin=subprocess.PIPE)
    i = 0
    while len(b := L.stdout.read(w*h*3)) == w*h*3: E.stdin.write(rotula(Image.frombytes('RGB', (w, h), b), i/fps).tobytes()); i += 1
    E.stdin.close(); E.wait(); print(i, 'fotogramas')
