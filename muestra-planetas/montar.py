# Une los 16 planos: brillo suave en las luces, rotulos pequenos, grano fino y la mezcla de sonido.
# Uso: python montar.py carpeta_clips mezcla.wav salida.mp4 [ffmpeg] [fuente.ttf]
import sys, json, os, subprocess
from PIL import Image, ImageDraw, ImageFont
d, wav, out = sys.argv[1:4]; ff = sys.argv[4] if len(sys.argv) > 4 else 'ffmpeg'; fu = sys.argv[5] if len(sys.argv) > 5 else 'C:/Windows/Fonts/bahnschrift.ttf'
G = json.load(open(os.path.join(d, 'guion.json'))); P = {n: (a / 24, b / 24) for n, a, b in G['planos']}; l = os.path.join(d, 'lista.txt')
open(l, 'w').write(''.join("file '%s.mp4'\n" % n for n, _, _ in G['planos']))
R = [('YEAR 1,000,000,000', P['p01'][0] + .5, P['p01'][1]), ('SPIN: OFF', P['p07'][0], P['p07'][0] + .5), ('SPIN: ON', P['p07'][0] + .5, P['p07'][1]), ('NIGHT 1', P['p12'][0] + .3, P['p12'][1])]
a, b = P['p09'][0], P['p10'][1]; c = P['p10'][0] + .4; R.append(('DAY 1', a, c)); R += [('DAY %d' % (k + 2), c + (b - c - .9) * k / 10, c + (b - c - .9) * (k + 1) / 10 if k < 9 else b) for k in range(10)]
ent, fil = [], "[0:v]format=gbrp,split[a][b];[b]curves=all='0/0 0.62/0 1/1',scale=480:-2,gblur=sigma=11,scale=1920:1080:flags=bicubic,format=gbrp[g];[a][g]blend=all_mode=screen:all_opacity=0.42,format=yuv444p[v0]"
for k, (t, a, b) in enumerate(R):
    im = Image.new('RGBA', (900, 90), (0, 0, 0, 0)); q = ImageDraw.Draw(im); f = ImageFont.truetype(fu, 40); x = 4
    for h in t:                                                                # letras un poco separadas, con sombra muy suave
        q.text((x + 1, 21), h, font=f, fill=(0, 0, 0, 110)); q.text((x, 20), h, font=f, fill=(255, 250, 240, 225)); x += q.textlength(h, font=f) + 3
    r = os.path.join(d, 'rotulo%02d.png' % k); im.save(r); ent += ['-i', r]; fil += ";[v%d][%d:v]overlay=92:948:enable='between(t,%.3f,%.3f)'[v%d]" % (k, k + 2, a, b - .021, k + 1)
fil += ';[v%d]vignette=PI/6.5,noise=alls=3:allf=t,format=yuv420p[v]' % len(R)
subprocess.run([ff, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', wav, *ent, '-filter_complex', fil, '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-maxrate', '24M', '-bufsize', '48M', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True); print(out)
