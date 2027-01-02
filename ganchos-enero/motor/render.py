# Uso: python render.py --salida carpeta [--planos p01,p02] [--cada N] [--esc 25] [--muestras 128] [--gpu] [--voz tiempos.json] [--en 0,0.5] [--clip ffmpeg]
# Las texturas salen del Minecraft instalado (variable MC_JAR o %APPDATA%); aqui no hay ningun archivo del juego.
import sys, os, json, time, argparse, shutil, subprocess, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if os.environ.get('HISTORIA'): sys.path.insert(0, os.environ['HISTORIA'])       # carpeta de otra historia (su planos.py) con este mismo motor
import bpy
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
a = argparse.ArgumentParser(); a.add_argument('--salida', required=True); a.add_argument('--planos', default=''); a.add_argument('--cada', type=int, default=1); a.add_argument('--esc', type=int, default=100)
a.add_argument('--muestras', type=int, default=128); a.add_argument('--gpu', action='store_true'); a.add_argument('--voz'); a.add_argument('--en', default='', help='solo estos instantes (fraccion 0-1 del plano)'); a.add_argument('--png', action='store_true'); a.add_argument('--clip', help='ruta de ffmpeg: al acabar cada plano lo guarda en un mp4 casi sin perdida y borra sus imagenes'); a.add_argument('--libre', type=float, default=.6, help='GB minimos en disco para seguir')
A = a.parse_args(argv)
import planos as PL
t0 = time.time(); E = PL.construir(); print('escena lista en %.1f s' % (time.time() - t0), flush=True)
sc = E.sc; T = PL.tiempos(json.load(open(A.voz)) if A.voz else None); E.T = T; C = PL.cortes(T); E.ini = {n: i / PL.FPS for n, i, _ in C}
json.dump({'frases': [[*q, f] for q, f in zip(T, PL.FRASES)], 'planos': C}, open(os.path.join(A.salida, 'guion.json') if os.path.isdir(A.salida) else os.makedirs(A.salida) or os.path.join(A.salida, 'guion.json'), 'w'), indent=1)
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, A.esc; r.fps = PL.FPS; r.use_persistent_data = True
cy = sc.cycles; cy.samples = A.muestras; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 2; cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 4; cy.sample_clamp_direct = 0; cy.caustics_reflective = cy.caustics_refractive = False; cy.blur_glossy = 1
if A.gpu:
    p = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try: p.compute_device_type = t; p.get_devices(); break
        except Exception: pass
    for d in p.devices: d.use = d.type != 'CPU'
    cy.device = 'GPU'; cy.denoising_use_gpu = True
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
if os.environ.get('VISTA'): v = os.environ['VISTA'].split(','); sc.view_settings.view_transform = v[0]; sc.view_settings.look = v[1]; sc.view_settings.exposure = float(v[2])   # prueba de color: transformacion, aspecto, exposicion
ext = 'png' if A.png else 'webp'; r.image_settings.file_format = ext.upper(); r.image_settings.quality = 97; r.image_settings.compression = 30   # webp: ocupa unas 6 veces menos que png
sel = [p for p in A.planos.split(',') if p]
V = None
if os.environ.get('VIDA') == '1': import vida; V = vida.Vida(E, grano=False)         # caras, rebote, polvo, pulso de camara, y estela, encima de cualquier historia
for n, f0, f1 in C:
    if sel and n not in sel: continue
    clip = os.path.join(A.salida, n + '.mp4')
    if A.clip and os.path.exists(clip): continue
    pre, mov = PL.PLANOS[n]; pre(E); d = (f1 - f0) / PL.FPS
    if V: print(n, 'caidas', [(k, round(t, 2), round(f, 2)) for k, t, f, _ in V.plano(pre, mov, d)], flush=True)
    fs = [f0 + int(float(k) * (f1 - f0 - 1)) for k in A.en.split(',')] if A.en else range(f0, f1, A.cada)
    for f in fs:
        out = os.path.join(A.salida, '%s_%05d.%s' % (n, f, ext))
        if os.path.exists(out) and os.path.getsize(out) > 0: continue
        while shutil.disk_usage(A.salida).free < A.libre * 1e9: print('poco disco, espero', flush=True); time.sleep(60)
        t1 = time.time(); V.mueve((f - f0) / PL.FPS) if V else mov(E, (f - f0) / PL.FPS, d); r.filepath = out + '.tmp.' + ext; cy.seed = f; bpy.ops.render.render(write_still=True); os.replace(out + '.tmp.' + ext, out)
        print('%s %d/%d %.1f s' % (n, f, C[-1][2], time.time() - t1), flush=True)
    if A.clip and not A.en and A.cada == 1:
        im = sorted(glob.glob(os.path.join(A.salida, '%s_*.%s' % (n, ext)))); im = [x for x in im if '.tmp.' not in x]
        assert len(im) == f1 - f0, (n, len(im), f1 - f0)
        tmp = clip + '.tmp.mp4'
        subprocess.run([A.clip, '-v', 'error', '-y', '-framerate', str(PL.FPS), '-start_number', str(f0), '-i', os.path.join(A.salida, n + '_%05d.' + ext), '-c:v', 'libx264', '-preset', 'slow', '-crf', '8', '-pix_fmt', 'yuv444p', '-color_range', 'tv', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', tmp], check=True)
        k = subprocess.run([A.clip, '-v', 'error', '-i', tmp, '-map', '0:v', '-f', 'framemd5', '-'], capture_output=True, text=True, check=True).stdout
        assert sum(1 for q in k.splitlines() if q and q[0] != '#') == f1 - f0, 'el clip no tiene todas las imagenes'
        os.replace(tmp, clip); [os.remove(x) for x in im]; print('clip', clip, flush=True)
print('FIN', flush=True)
