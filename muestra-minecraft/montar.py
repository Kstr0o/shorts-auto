# Une los 13 planos con la mezcla de sonido. Uso: python montar.py carpeta_clips mezcla.wav salida.mp4 [ffmpeg]
import sys, json, os, subprocess
d, wav, out = sys.argv[1:4]; ff = sys.argv[4] if len(sys.argv) > 4 else 'ffmpeg'
P = json.load(open(os.path.join(d, 'guion.json')))['planos']; l = os.path.join(d, 'lista.txt')
open(l, 'w').write(''.join("file '%s.mp4'\n" % n for n, _, _ in P))
subprocess.run([ff, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', wav, '-vf', 'vignette=PI/7,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True); print(out)
