# Paneles del simulador: letra de pixeles propia, contador, franja sol-noche, boton de girar y nombre de Moth. Los rotulos grandes se dibujan a 640x360 (x3) y los paneles a 480x270 (x4).
import json, os, math
from PIL import Image, ImageDraw
W, H = 640, 360
AZ, CR, AM, GR, RO, CI = (13, 15, 38, 226), (255, 246, 224, 255), (255, 190, 54, 255), (170, 174, 208, 255), (255, 84, 84, 255), (92, 240, 232, 255)
L = {'A': '0E11111F111111', 'B': '1E11111E11111E', 'C': '0E11101010110E', 'D': '1E11111111111E', 'E': '1F10101E10101F', 'F': '1F10101E101010', 'G': '0E11101711110F', 'H': '1111111F111111', 'I': '0E04040404040E', 'J': '0702020202120C', 'K': '11121418141211', 'L': '1010101010101F', 'M': '111B1515111111', 'N': '11191513111111', 'O': '0E11111111110E', 'P': '1E11111E101010', 'Q': '0E11111115120D', 'R': '1E11111E141211', 'S': '0F10100E01011E', 'T': '1F040404040404', 'U': '1111111111110E', 'V': '11111111110A04', 'W': '11111115151B11', 'X': '11110A040A1111', 'Y': '11110A04040404', 'Z': '1F01020408101F',
     '0': '0E11131519110E', '1': '040C040404040E', '2': '0E11010204081F', '3': '1F02040201110E', '4': '02060A121F0202', '5': '1F101E0101110E', '6': '0608101E11110E', '7': '1F010204080808', '8': '0E11110E11110E', '9': '0E11110F01020C', ':': '00040400040400', ',': '00000000040408', '.': '00000000000404', '-': '0000001F000000', '/': '01010204081010', '%': '18190204081303', '?': '0E110102040004', '!': '04040404040004', '\u00b0': '0C120C00000000', ' ': '00000000000000'}
def ancho(t, k=1): return len(t) * 6 * k - k
def letra(d, x, y, t, c=CR, k=1):
    for h in t:
        g = L[h]
        for j in range(7):
            b = int(g[2 * j:2 * j + 2], 16)
            for i in range(5):
                if b >> (4 - i) & 1: d.rectangle((x + i * k, y + j * k, x + i * k + k - 1, y + j * k + k - 1), fill=c)
        x += 6 * k
def caja(d, x, y, w, h, c=AM, f=AZ): d.rectangle((x + 1, y, x + w - 2, y + h - 1), fill=c); d.rectangle((x, y + 1, x + w - 1, y + h - 2), fill=c); d.rectangle((x + 1, y + 1, x + w - 2, y + h - 2), fill=(0, 0, 0, 0)); d.rectangle((x + 1, y + 1, x + w - 2, y + h - 2), fill=f)
def chapa(d, x, y, t, c=CR, k=1, borde=AM, f=AZ): w = ancho(t, k) + 12; caja(d, x, y, w, 7 * k + 10, borde, f); letra(d, x + 6, y + 5, t, c, k); return w
CURSOR = ['X', 'XX', 'XOX', 'XOOX', 'XOOOX', 'XOOOOX', 'XOOOOOX', 'XOOOOOOX', 'XOOOOXXX', 'XOXOOX', 'XX XOOX', 'X   XX']
def cursor(d, x, y):
    for j, l in enumerate(CURSOR):
        for i, h in enumerate(l):
            if h != ' ': d.point((x + i, y + j), fill=(10, 10, 24, 255) if h == 'X' else CR)
def su(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)


class Hud:
    def __init__(s, G, moth):
        s.P = {n: (a / 24, b / 24) for n, a, b in G['planos']}; s.F = G['frases']; s.c3 = G['cortes3']; s.m = moth; P = s.P; a, c, b = P['p09'][0], P['p10'][0] + .4, P['p10'][1]; s.dias = [(a, c)] + [(c + (b - c - .9) * k / 10, c + (b - c - .9) * (k + 1) / 10 if k < 9 else P['p11'][0]) for k in range(10)]; s.giro = P['p07'][0] + 1.15; s.fin = P['p16'][1]
    def plano(s, t): return next((n for n, (a, b) in s.P.items() if a <= t < b), 'p16')
    def franja(s, d, t, n):
        """Tira del planeta: lado de sol, linea viva y lado de noche, con la marca de donde esta la manada."""
        w = 132; x, y = 480 - w - 9, 8; caja(d, x, y, w, 27); g = max(0., t - s.giro) / max(.1, s.P['p11'][1] - s.giro); q = .5 - .42 * min(1., g) ** 1.3 if n < 'p12' else .06
        for i in range(w - 12): u = i / (w - 13) - (1 - q); c = (255, 176, 46) if u > .06 else (238, 74, 104) if u > -.06 else (44, 54, 122); d.line((x + 6 + i, y + 5, x + 6 + i, y + 10), fill=(*c, 255))
        m = x + 6 + (w - 12) // 2; d.polygon([(m - 3, y + 2), (m + 3, y + 2), (m, y + 6)], fill=CR); on = t >= s.giro; letra(d, x + 6, y + 15, 'NIGHT', GR); letra(d, x + w - 6 - ancho('SUN'), y + 15, 'SUN', AM); letra(d, m - ancho('SPIN ON') // 2 - 0, y + 15, 'SPIN ON' if on else 'NO SPIN', CI if on else CR)
    def cuadro(s, t):
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ip = Image.new('RGBA', (480, 270), (0, 0, 0, 0)); e = ImageDraw.Draw(ip); n = s.plano(t); a, b = s.P[n]; q = t - a
        if n < 'p07' or t < s.giro: r = 'YEAR 1,000,000,000'
        elif n in ('p07', 'p08'): r = 'DAY 0'
        elif n in ('p09', 'p10', 'p11'): r = 'DAY %d' % (next((k + 1 for k, (u, v) in enumerate(s.dias) if u <= t < v), 11))
        else: r = 'NIGHT 1'
        chapa(d, 12, 10, r, CR, 2); s.franja(e, t, n)
        if n == 'p01' and q > .5: caja(e, 9, 29, 156, 17); letra(e, 15, 34, 'LOOKING AT THE SUN', GR); letra(e, 159 - ancho('100%'), 34, '100%', AM)
        if n == 'p03':
            R = [('SPIN', 'OFF', CR), ('SUN SIDE', '312\u00b0C', AM), ('DARK SIDE', '-140\u00b0C', CI)]; v = [r_ for r_, k in zip(R, (.04, *s.c3)) if q >= k * (b - a)]
            if v: caja(e, 9, 92, 150, 22 + 13 * len(v)); letra(e, 16, 98, 'WORLD 7', AM); [(letra(e, 16, 112 + 13 * k, x_[0], GR), letra(e, 152 - ancho(x_[1]), 112 + 13 * k, x_[1], x_[2])) for k, x_ in enumerate(v)]
        if n == 'p04' and q > .4: x = 150; caja(e, x, 234, 180, 17); letra(e, x + 6, 239, 'LIVABLE AREA', GR); letra(e, x + 174 - ancho('6% OF PLANET'), 239, '6% OF PLANET', AM)
        if n == 'p06': caja(e, 9, 29, 156, 30); letra(e, 15, 34, 'LOOKING AT THE SUN', GR); letra(e, 159 - ancho('240'), 34, '240', AM); letra(e, 15, 47, 'LOOKING AWAY', GR); letra(e, 159 - 5, 47, '0', CR)
        if n == 'p07':
            on = t >= s.giro; x, y = W // 2 - 98, 262; caja(d, x, y, 196, 54); letra(d, x + 9, y + 9, 'PLANET SPIN', GR); ap = 1 if 0 <= t - s.giro < .12 else 0; c = (54, 214, 128, 255) if on else (214, 62, 74, 255); d.rectangle((x + 9, y + 22 + ap, x + 186, y + 44 + ap), fill=c); d.rectangle((x + 9, y + 43 + ap, x + 186, y + 45), fill=(0, 0, 0, 90)); r = 'SPIN: ON' if on else 'SPIN: OFF'; letra(d, x + 98 - ancho(r, 2) // 2, y + 26 + ap, r, CR, 2)
            k = su((t - a) / (s.giro - a - .12)); cursor(d, int(500 + (x + 150 - 500) * k), int(350 + (y + 36 - 350) * k))
        if n == 'p08': g = max(0., 3. * (1 - q / max(.1, s.F[8][0] - a + .1))); caja(e, 9, 29, 156, 17, RO if g < 1 else AM); letra(e, 15, 34, 'SUN HEIGHT', GR); r = '%.1f\u00b0' % g; letra(e, 159 - ancho(r), 34, r, RO if g < 1 else CR)
        if n in ('p09', 'p10'): caja(e, 9, 29, 156, 30); letra(e, 15, 34, 'SUNSET SPEED', GR); letra(e, 159 - ancho('37 KM/H'), 34, '37 KM/H', CR); letra(e, 15, 47, 'HERD SPEED', GR); letra(e, 159 - ancho('37 KM/H'), 47, '37 KM/H', AM)
        if n == 'p11' and q > .8: caja(e, 9, 29, 156, 17, RO); letra(e, 15, 34, 'LAND LEFT', GR); letra(e, 159 - ancho('0 KM'), 34, '0 KM', RO)
        if n == 'p12' and q > .5 and int(q * 3) % 2 == 0: r = 'UNKNOWN SPECIES'; x = W // 2 - ancho(r, 2) // 2 - 6; chapa(d, x, 300, r, RO, 2, RO)
        if n in ('p13', 'p14'): caja(e, 9, 29, 156, 30, CI); letra(e, 15, 34, 'SPECIES', GR); letra(e, 159 - ancho('UNKNOWN'), 34, 'UNKNOWN', CI); letra(e, 15, 47, 'LIGHT', GR); r = 'ITS OWN' if n == 'p14' and q > .6 else '???'; letra(e, 159 - ancho(r), 47, r, CI)
        if n in ('p15', 'p16'):
            c = 0
            if n == 'p15': c = 1 if q > (b - a) * .85 else 0
            else: c = 1 + int(239 * su((q - .9) / 4.2) ** 1.4)
            caja(e, 9, 29, 156, 30); letra(e, 15, 34, 'FACING THE SEA', GR); r = str(240 - c); letra(e, 159 - ancho(r), 34, r, CR); letra(e, 15, 47, 'TURNED AROUND', GR); r = str(c); letra(e, 159 - ancho(r), 47, r, AM)
        m = s.m.get(int(t * 24 + 1e-6))
        if m and (n != 'p05' or q > .5) and .03 < m[0] < .97 and m[1] > .12 and not (n == 'p16' and q > (b - a) * .7): r = 'MOTH'; w = ancho(r) + 12; x, y = int(m[0] * 480), int(m[1] * 270) - 9; caja(e, x - w // 2, y - 17, w, 17, CR); letra(e, x - w // 2 + 6, y - 12, r, CR); e.polygon([(x - 3, y), (x + 3, y), (x, y + 4)], fill=CR)
        im = im.resize((1920, 1080), 0); im.alpha_composite(ip.resize((1920, 1080), 0)); return im


def lee_moth(f): return {q[0]: q[1:3] for q in map(json.loads, open(f))} if os.path.exists(f) else {}
if __name__ == '__main__':                                                     # prueba: python hud.py carpeta imagen... pega los paneles sobre fotos sueltas
    import sys, re
    d = sys.argv[1]; h = Hud(json.load(open(os.path.join(d, 'guion.json'))), lee_moth(os.path.join(d, 'moth.txt')))
    for f in sys.argv[2:]: k = int(re.search(r'_(\d+)\.', f).group(1)); im = Image.open(f).convert('RGBA'); im.alpha_composite(h.cuadro((k + .5) / 24).resize(im.size, 0 if im.width >= 1920 else 1)); im.convert('RGB').save(f[:-4] + '_hud.png')
