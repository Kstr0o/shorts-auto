# Une los 16 planos: brillo suave en las luces, paneles del simulador (hud.py) y la mezcla de sonido.
# Uso: python montar.py carpeta_clips mezcla.wav salida.mp4 [ffmpeg]
import sys, json, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hud import Hud, lee_moth
d, wav, out = sys.argv[1:4]; ff = sys.argv[4] if len(sys.argv) > 4 else 'ffmpeg'
G = json.load(open(os.path.join(d, 'guion.json'))); l = os.path.join(d, 'lista.txt'); h = Hud(G, lee_moth(os.path.join(d, 'moth.txt')))
open(l, 'w').write(''.join("file '%s.mp4'\n" % n for n, _, _ in G['planos']))
fil = "[0:v]format=gbrp,split[a][b];[b]curves=all='0/0 0.70/0 1/1',scale=480:-2,gblur=sigma=9,scale=1920:1080:flags=bicubic,format=gbrp[g];[a][g]blend=all_mode=screen:all_opacity=0.28,format=yuv444p,vignette=PI/8[v0];[v0][2:v]overlay=0:0:format=auto,format=yuv420p[v]"
p = subprocess.Popen([ff, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', wav, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', '24', '-i', '-', '-filter_complex', fil, '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-maxrate', '30M', '-bufsize', '60M', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                      '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
try: [p.stdin.write(h.cuadro((k + .5) / 24).tobytes()) for k in range(G['planos'][-1][2])]
except BrokenPipeError: pass
p.stdin.close(); assert p.wait() == 0, 'ffmpeg ha fallado'; print(out)
