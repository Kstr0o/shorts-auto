# python mil/arte.py foto|banner salida.png ancho muestras     foto y banner del canal con los munecos de siempre (el banner lleva el titulo en el centro, donde lo ensena el movil)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
os.environ['MIL'] = 'hermanos'; from comun import DC; sys.path.insert(0, DC); from planos import *; import planos as L; from base import cycles; from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter
que, sal, w, m = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); h = w if que == 'foto' else w*9//16
e = bpy.context.scene; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); e.collection.objects.link(c); e.camera = c; cycles(w, h, m); e.view_settings.view_transform = 'AgX'; e.view_settings.look = 'AgX - Punchy'; e.view_settings.exposure = .6; S = L.Jardin(); S.limpia(); AZ, AM = (255, 176, 10), (28, 98, 240)
if que == 'foto':       # frente con frente sobre los dos colores del marcador
    frente(S, 0); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.type == 'MESH' and o.name not in ('h_pequeno', 'h_mayor')]; e.render.film_transparent = True; cam(c, (0, -2.6, 1.42), (0, 0, 1.36), 62)
else:
    G = dict(ceja_ang=.9, ceja=-.02, abre=.75, curva=.5, an=1.2, diente_abajo=1.2); S.cabeza('pequeno', (-1.02, 0, 1.42), 14, dict(torso=(8, 0, 0), cab=(-4, 0, -6), mi=(.45, -.2, .9), md=(.35, -.3, -.6)), G); S.cabeza('mayor', (1.02, 0, 1.42), -14, dict(torso=(6, 0, 0), cab=(-2, 0, 6), mi=(.35, -.3, -.6), md=(.45, -.2, .9)), G)
    X, Y = bloque(25, 40, .60, .62, S.P.j); S.P.pon('anima_p', -7.4 + X, 1.5 + Y, .25, hacia(-7.4 + X, 1.5 + Y, 1.5, 0), 3., 2.2); X, Y = bloque(25, 40, .66, .66, S.M.j); S.M.pon('anima_m', 8.2 + X, 1.5 + Y, 0, hacia(8.2 + X, 1.5 + Y, -1.5, 0), 3., 2.2); cam(c, (0, -6.2, 1.75), (0, 0, 1.44), 50)
f_ = e.render.image_settings; f_.file_format = 'PNG'; f_.color_mode = 'RGBA'; e.render.filepath = os.path.abspath(sal); bpy.ops.render.render(write_still=True); im = ImageOps.mirror(Image.open(sal).convert('RGBA')); al = im.getchannel('A'); im = ImageEnhance.Contrast(ImageEnhance.Color(im.convert('RGB')).enhance(1.35)).enhance(1.06)
if que == 'foto': g = al.filter(ImageFilter.MaxFilter(w//40//2*2 + 1)).filter(ImageFilter.GaussianBlur(w/500)).point(lambda v: min(255, v*2)); fo = Image.new('RGB', (w, w), AZ); fo.paste(AM, (w//2, 0, w, w)); fo.paste((255, 255, 255), (0, 0), g); fo.paste(im, (0, 0), al); im = fo
if que == 'banner':
    k = w/2560; d = ImageDraw.Draw(im); F = lambda n, s: ImageFont.truetype(f'{L.AQ}/../assets/fuentes/{n}.ttf', int(s*k))
    for s, t, y, c_ in (('DOS MIL', 190, 640, (255, 255, 255)), ('CABEZONES', 190, 812, (255, 214, 40))): f = F('Baloo2-ExtraBold', t); b = d.textbbox((0, 0), s, font=f); d.text((w/2 - (b[0]+b[2])/2, y*k - (b[1]+b[3])/2), s, font=f, fill=c_, stroke_width=int(16*k), stroke_fill=(12, 12, 22))
im.save(sal)
