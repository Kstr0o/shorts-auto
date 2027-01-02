"""Mas color para los videos nuevos (receta d). python color.py entrada salida : imagen o video sin sonido. Va sobre VISTA="Standard,None,-0.5".
Sube la luz un poco y da mas color a lo apagado que a lo vivo; en las pieles y maderas (r > g > b), la tercera parte."""
import sys, numpy as np


def color(x, luz=.88, fuerza=.69, piel=.33):
    """x: imagen RGB de 0 a 255, en uint8 o float. Devuelve uint8."""
    x = (np.asarray(x, np.float32) / 255).clip(0, 1) ** luz; l = (x * np.float32([.2126, .7152, .0722])).sum(2, keepdims=True); s = x.max(2, keepdims=True) - x.min(2, keepdims=True)
    k = np.where((x[..., :1] > x[..., 1:2]) & (x[..., 1:2] > x[..., 2:]), fuerza * piel, fuerza).astype(np.float32)
    return ((l + (x - l) * (1 + k * (1 - s))).clip(0, 1) * 255).round().astype(np.uint8)


if __name__ == '__main__':
    e, o = sys.argv[1:3]
    if e.lower().endswith(('.png', '.webp', '.jpg')):
        from PIL import Image; Image.fromarray(color(Image.open(e).convert('RGB'))).save(o); sys.exit()
    import subprocess as sp, os
    ff = os.environ.get('FFMPEG', 'ffmpeg'); q = sp.run([ff.replace('ffmpeg.exe', 'ffprobe.exe') if ff.endswith('.exe') else 'ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'csv=p=0', e], capture_output=True, text=True, check=True).stdout.strip().strip(',').split(',')
    W, H = int(q[0]), int(q[1]); a = sp.Popen([ff, '-v', 'error', '-i', e, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=sp.PIPE)
    b = sp.Popen([ff, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', q[2], '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', o], stdin=sp.PIPE); n = 0
    while len(d := a.stdout.read(W * H * 3)) == W * H * 3: b.stdin.write(color(np.frombuffer(d, np.uint8).reshape(H, W, 3)).tobytes()); n += 1
    b.stdin.close(); assert b.wait() == 0 and a.wait() == 0 and n, (n, 'fallo ffmpeg'); print(n, 'fotogramas', o)
