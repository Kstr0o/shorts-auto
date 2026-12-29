# Escena: la picadura en el labio. Tú y la mosquita (0-6) · el bebé (7-11) · la emboscada bajo la piel (12-17) · noche y foto (18-22)
from base import *
from piezas import *
TX = {'es': dict(hook='¡HOY NO! ¡HOY NO!', foto='MAÑANA: FOTO', baba='Baba', cero='0 bultos', lista='SE BUSCA', agua='Agua tuya', picor='Picor', cierra='Tú, cierra la boca')}[LANG]

def labio(m, x, y, k, c='#e0645c'):
    """el labio de abajo hinchado, k 0..1"""
    if k > .02: body([(x - 24 * m, y + 46 * m), (x, y + 42 * m), (x + (26 + 16 * k) * m, y + 44 * m), (x + (30 + 22 * k) * m, y + (56 + 18 * k) * m), (x + 8 * m, y + (54 + 34 * k) * m), (x - 24 * m, y + (52 + 8 * k) * m)], c, K, 4 * m); oval(x + 14 * m, y + 54 * m, 9 * m * k, 5 * m * k, '#ffc2ae')
def f0(t, u):
    gente(250, 470, 2.0, t, scare=.0, eyes=1, down=.8); labio(2.0, 250, 470, .25 + .1 * sin(t * 4)); mosquito(352, 470, 1.35, t, .7, pica=1); rect(60, 690, 230, 60, W_, 6, 5); stxt(*screen(175, 720), TX['foto'], 25, K, 0)
def f1(t, u):
    gente(230, 500, 1.7, t, scare=.5, look=.5); labio(1.7, 230, 500, .3); mosquito(420, 260 + 20 * sin(t * 4), 1.0, t, 1); dot(420, 270, 104, None, 9, ROJO); line([(348, 342), (492, 198)], ROJO, 11)
def f2(t, u): 
    mosquito(280, 420, 2.6, t, 0); poly([(170, 322), (150, 296), (150, 344)], '#ff7ab0', 4); poly([(170, 322), (190, 296), (190, 344)], '#ff7ab0', 4); dot(170, 322, 9, '#ff7ab0', 4)
    curve((156, 440), (180, 462), (206, 440), W_, 6); reloj(440, 230, 54, 7 + u * 2)
def aguja(t, y, gotas=0):
    for k, c in enumerate(['#8b93a8', '#c7ccd6', '#ff9f6b', '#7cd992', '#c7ccd6', '#8b93a8']):
        x = 165 + 42 * k; L = y + 14 * sin(t * 9 + k) * (k in (0, 1, 4, 5)); rect(x - 11, 90, 22, L - 90, c, 4, 4); poly([(x - 11, L - 4), (x + 11, L - 4), (x, L + 34)], c, 4)
        if k in (0, 5): [line([(x + 11 * (1 if k else -1), 200 + 34 * j), (x + 24 * (1 if k else -1), 212 + 34 * j)], K, 5) for j in range(int((L - 220) // 34))]
def f3(t, u): piel(560, t); aguja(t, 520 + 90 * u)
def f4(t, u):
    piel(420, t); aguja(t, 520)
    for k in range(6): ph = (t * .8 + k / 6) % 1; gota(292 + 30 * sin(k), 570 + 130 * ph, 13, '#c6f0a0')
    tag(400, 640, TX['baba'], '#c6f0a0', 28)
def f5(t, u):
    rect(-60, 250, 700, 420, '#8d1f2c', 0, 8); rect(240, 60, 60, 470, '#ff9f6b', 10, 6); rect(256, 60, 28, 480, '#7a3a2c', 4)
    for k in range(9): ph = (t * .5 + k / 9) % 1; q = (270, 530 - 420 * (ph - .6) / .4) if ph > .6 else mix((40 + 60 * k, 640), (270, 540), ph / .6); oval(*q, 22, 14, SANGRE, 3)
    for k in range(5): gota(130 + 70 * k, 600 + 14 * sin(t * 3 + k), 11, '#c6f0a0')
def f6(t, u):
    q = e(u / .5); gente(180, 560, 1.25, t, smile=1); 
    x, y = mix((270, 600), (440, 220), e((u - .5) / .5)); mosquito(x, y, .9 + .3 * q, t, q, pica=1 - e((u - .5) / .1))
def f7(t, u):
    gota(270, 460, 120, '#c6f0a0', 0); line([(270, 220), (270, 220)], K, 1); 
    for k in (-1, 1): dot(270 + 40 * k, 440, 17, W_, 4); dot(270 + 40 * k, 444, 8, K)
    curve((236, 510), (270, 486), (304, 510), K, 8)
    for k in range(4): x, y = [(70, 300), (470, 300), (60, 620), (480, 620)][k]; arrow((x, y), mix((x, y), (270, 460), .42 + .05 * sin(t * 8)), ROJO, 13)
def bebe(t, x=270, y=470, m=1.6):
    gente(x, y, m, t, pelo='#ffa772', piel='#ffbf98', coat='#8fc6e8', smile=1); curve((x, y - 92 * m), (x + 26 * m, y - 128 * m), (x + 6 * m, y - 112 * m), '#7a4a2c', 7); body([(x - 70 * m, y + 78 * m), (x, y + 62 * m), (x + 70 * m, y + 78 * m), (x + 52 * m, y + 136 * m), (x, y + 152 * m), (x - 52 * m, y + 136 * m)], W_, K, 5)
def f8(t, u): bebe(t); mosquito(410, 400, 1.1, t, .8, pica=1 if u < .6 else 0)
def f9(t, u): bebe(t, 270, 500, 1.8); dot(384, 520, 9, '#e58a72'); stag(270, 190, TX['cero'], VERDE, 36)
def hoja(x, y, s, t):
    rect(x - 70 * s, y - 90 * s, 140 * s, 180 * s, '#f1dfb0', 5, 5 * s); stxt(*screen(x, y - 66 * s), TX['lista'], 22 * s, K, 0); gota(x, y + 14 * s, 27 * s, '#c6f0a0'); dot(x - 9 * s, y + 6 * s, 5 * s, K); dot(x + 9 * s, y + 6 * s, 5 * s, K)
def f10(t, u):
    gota(140, 470, 60, '#c6f0a0'); celula(360, 450, 110, t, '#b7a3e8', 'normal'); rect(300, 560, 130, 90, W_, 4, 5)
    for j in range(int(4 * u) + 1): line([(316, 580 + 18 * j), (412, 580 + 18 * j)], K, 4)
    a = 8 * sin(t * 14); line([(420 + a, 600), (460 + a, 540)], Y, 12)
def f11(t, u):
    for k in range(6): hx, hy = 110 + 160 * (k % 3), 330 + 250 * (k // 3); 
    [hoja(110 + 160 * (k % 3), 320 + 250 * (k // 3), .9, t) for k in range(6)] if u > .5 else hoja(270, 460, 2.0, t)
def f12(t, u):
    piel(330, t); gota(270, lerp(300, 500, e(u)), 30, '#c6f0a0'); [celula(90 + 120 * k, 640 + 20 * (k % 2), 52, t, '#b7a3e8', 'enfado', k) for k in range(4)]; hoja(450, 470, .5, t)
def f13(t, u): 
    s = 1 + .5 * e((u - .4) / .5); gota(270, 330, 24, '#c6f0a0')
    [celula(270 + 170 * cos(a), 500 + 130 * sin(a), 62 * s, t * (1 + 2 * s), '#ff8f9f' if s > 1.1 else '#b7a3e8', 'enfado', k) for k, a in enumerate([.2, 1.3, 2.5, 3.6, 5.6])]
def f14(t, u):
    piel(290, t)
    for k in range(4):
        x, y = 90 + 120 * k, 470 + 50 * (k % 2); golpe(x, y, 60 + 14 * sin(t * 10 + k), t + k, '#ff8f9f', 8)
        for j in range(7): a = j * .9 + k; r = 40 + 130 * ((t * .7 + j * .14) % 1); dot(x + r * cos(a), y + r * sin(a), 9, Y, 2)
    rect(-60, 620, 700, 60 + 60 * u, '#d8434f', 30, 6)
def bulto(t, h):
    y = 480; pts = [(x, y - h * math.exp(-((x - 270) / 120) ** 2)) for x in range(-60, 621, 20)]; poly(pts + [(620, 1000), (-60, 1000)], '#ffb48c'); line(pts, K, 7)
    body([(120, 640), (180, 640 - .9 * h), (270, 640 - 1.25 * h), (360, 640 - .9 * h), (420, 640), (270, 690)], '#8fd3ff', '#4f9fd0', 5); rect(-60, 690, 700, 300, '#e98c70', 0)
def f15(t, u):
    bulto(t, 60 + 170 * e(u / .6)); gota(270, 620, 11, '#c6f0a0'); tag(270, 740, TX['agua'], '#8fd3ff', 26)
    for k in (-1, 1): arrow((270 + 220 * k, 640), (270 + 130 * k, 640), W_, 10)
def f16(t, u):
    bulto(t, 230); 
    for k in range(6): a = 270 + 40 * (k - 2.5); bolt((a, 560), (a + 14 * (k - 2.5), 330), t, Y, 4, k)
    sirena(270, 170, 1.0, t); tag(270, 740, TX['picor'], Y, 28)
def f17(t, u):
    gente(250, 460, 2.0, t, grimace=.4); labio(2.0, 250, 460, .5 + .3 * u); x = 330 + 16 * sin(t * 26); tube([(520, 760), (x + 50, 610)], '#259b9e', 60, 5); dot(x + 40, 600, 34, SKIN, 5); tube([(x + 20, 580), (x - 14, 560)], SKIN, 20, 4)
    golpe(x - 40, 520, 26, t, ROJO)
def f18(t, u): 
    rect(-60, 660, 700, 400, '#6d8fd0', 30, 6); gente(250, 480, 2.0, t, eyes=.45); labio(2.0, 250, 480, 1.15 + .06 * sin(t * 5))
def f19(t, u):
    rect(-60, 130, 700, 40, '#5a3a24', 0, 6); mosquito(270, 260, 2.0, t, 1, pica=1); zzz(400, 210, t)
    gente(270, 700, .8, t, look=0, eyes=1); labio(.8, 270, 700, 1.2)
def grada(t, yo=1.2):
    for k in range(4): gente(80 + 128 * k, 420, .72, t + k, smile=1, **[AMIGO, HERMANO, MAMA, PAPA][k])
    for k in range(3): gente(110 + 160 * k, 610, .8, t + k * 2, smile=1, **[HERMANO, PAPA, AMIGO][k])
def f20(t, u):
    gente(270, 330, .8, t, scare=.3, look=.5 * sin(t * 3)); labio(.8, 270, 330, 1.3); gente(270, 500, 1.3, t, smile=1, **HERMANO); 
    oval(338, 392, 34, 26, '#e0645c', 4)
def f21(t, u):
    gente(270, 560, 1.25, t, **ABUELA); rect(180, 480, 190, 130, '#23253a', 14, 6); dot(275, 545, 48, '#0d1220', 7, '#c7ccd6'); dot(262, 532, 12, W_); rect(300, 456, 50, 30, '#23253a', 6, 5)
    if u > .25: bocadillo(270, 300, TX['cierra'], 34)
def f22(t, u):
    gente(260, 470, 2.1, t, eyes=1, look=0); labio(2.1, 260, 470, 1.35); 
    if .35 < u < .5: rect(-60, -60, 700, 1100, col('#ffffff', .8), 0)

PI = '49-interior-piel'; CU = '61-cuarto-infantil'; NO = '65-dormitorio-madrugada'; PAT = '23-patio-colegio'
PLANOS = [plano(f0, '78-balcon-amanecer', .1, (270, 480, 1.0), (300, 470, 1.18)), plano(f1, '78-balcon-amanecer', .1), plano(f2, '79-jardin-casa', .25), plano(f3, PI, .1), plano(f4, PI, .1), plano(f5, '46-interior-sangre', .1), plano(f6, '78-balcon-amanecer', .1),
          plano(f7, PI, .1), plano(f8, CU), plano(f9, CU), plano(f10, PI, .1), plano(f11, PI, .1), plano(f12, PI, .1), plano(f13, PI, .1), plano(f14, PI, .1), plano(f15, PI, .1), plano(f16, PI, .1),
          plano(f17, NO, .2), plano(f18, NO, .2), plano(f19, NO, .2), plano(f20, PAT), plano(f21, PAT), plano(f22, PAT, .1, (260, 480, 1.0), (280, 560, 1.4))]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(0, 1.6, .012, 620, 640, .5); note(at(2, .1), 1.2, .01, 600, 680, 1); note(at(4, .1), .12, .04, 400, 200)
    note(at(6, .5), .9, .012, 520, 760, 1); note(at(13, .4), .7, .016, 200, 500)
    for k in range(4): note(at(14, .05 + .12 * k), .18, .04, 0, decay=7, noise=5)
    note(at(15, .1), .8, .015, 220, 460); note(at(21, .1), .12, .03, 1200); note(at(22, .35), .1, .05, 0, decay=8, noise=2)
