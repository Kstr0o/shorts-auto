# Escena: los segundos antes de vomitar. El coche en el túnel (0-3, 15, 18-22) · por dentro (4-14, 16-17)
from base import *
from piezas import *
TX = {'es': dict(hook='¡PARA EL COCHE!', jefe='DECIDIDO', acido='Ácido', bic='Bicarbonato', atras='MARCHA ATRÁS', nariz='Nariz: cerrada', pulm='Pulmones: cerrados')}[LANG]
VD = '#a9c98a'

def interior(t, v=1.):
    rect(-20, 190, 580, 330, '#1a2036', 30, 8)
    for k in range(4): x = (k * 170 - t * 420 * v) % 680 - 80; rect(x, 230, 90, 26, '#ffcf55', 10, 0)
    rect(-20, 500, 580, 480, '#39406b', 0, 6); rect(70, 420, 400, 460, '#4a5386', 50, 6)
def chorro(m, x, y, t, n=3):
    for k in range(n): ph = (t * .9 + k / n) % 1; gota(x - 16 * m + 14 * m * k, y + (60 + 70 * ph) * m, (5 + 3 * ph) * m)
def f0(t, u): interior(t); gente(270, 440, 2.0, t, piel=VD, scare=.6, eyes=1); chorro(2.0, 270, 440, t); oval(270, 556, 40, 16, col('#8fd3ff', .8))
def tunel(t):
    rect(-60, 100, 700, 560, '#2a2c3d', 0); 
    for k in range(5): x = (k * 170 - t * 380) % 850 - 120; oval(x, 170, 44, 14, Y); poly([(x - 40, 180), (x + 40, 180), (x + 110, 640), (x - 110, 640)], col(Y, .10))
    rect(-60, 640, 700, 340, '#474b5e', 0, 6)
    for k in range(5): x = (k * 170 - t * 500) % 850 - 120; rect(x, 730, 90, 14, W_, 4)
def f1(t, u): tunel(t); coche(270, 700, 1.5, t); gente(238, 520, .3, t, piel=VD, scare=1); gente(300, 520, .32, t, scare=.6, **PAPA)
def f2(t, u):
    q = perfil(330, 420, 1.25, t, boca=.5, tapa=1 if u < .5 else 0); n = 1 - e(u / .4) if u < .5 else e((u - .5) / .4)
    body([(150, 540), (250, 512), (350, 520), (360, 545), (250, 560), (170, 566)], col('#8fd3ff', .35 + .6 * n), '#4f9fd0', 4)
def f3(t, u):
    q = perfil(330, 420, 1.25, t, boca=.8)
    for k in range(7): ph = (t * 1.1 + k / 7) % 1; gota(190 + 30 * k, 500 + 50 * ph, 9)
    body([(110, 560), (180, 530), (350, 522), (366, 550), (250, 584), (150, 640), (120, 640)], col('#8fd3ff', .9), '#4f9fd0', 4)
def f4(t, u): gente(270, 440, 2.0, t, piel=VD, grimace=.7); chorro(2.0, 270, 440, t, 4); stxt(*screen(440, 250), '!', 90, Y, 4)
def f5(t, u):
    estomago(270, 560, 1.2, .5, t=t); celula(270, 300, 92, t, '#b7a3e8', 'enfado'); rect(330, 210, 170, 60, W_, 6, 4); stxt(*screen(415, 240), TX['jefe'], 23, '#c2303c', 0)
    line([(290, 390), (276, 440)], K, 6)
def f6(t, u):
    p = tuple(round(v) for v in mix((255, 167, 114), (232, 236, 222), e(u))); gente(270, 440, 2.1, t, piel='#%02x%02x%02x' % p, scare=.3)
    for k in (-1, 1): arrow((270 + 110 * k, 470 + 40 * u), (270 + 110 * k, 610 + 40 * u), ROJO, 10)
def f7(t, u): estomago(290, 440, 1.7, .35, flojo=e(u), t=t); zzz(400, 330, t, e(u))
def f8(t, u):
    pts = intestino(270, 480, 1.25); 
    for k in range(5): q = camino(pts, 1 - ((t * .25 + k / 5) % 1)); dot(*q, 15, '#b7d65a', 4)
    a = t * 3; dot(270, 480, 66, W_, 7); 
    line([(270 + 40 * cos(-a), 480 + 40 * sin(-a)), (270, 480)], K, 8); arrow((330, 570), (210, 570), ROJO, 11)
    stag(270, 170, TX['atras'], ROJO, 30)
def f9(t, u):
    estomago(290, 330, 1.15, .3 + .5 * u, t=t); tube(smooth([(180, 400), (90, 470), (120, 600), (300, 620), (420, 700), (300, 780)], closed=False), '#f0a08c', 60, 5)
    P = smooth([(300, 780), (420, 700), (300, 620), (120, 600), (90, 470), (180, 400)], closed=False)
    for k in range(6): dot(*camino(P, (t * .4 + k / 6) % 1), 19, '#b7d65a', 4)
def f10(t, u):
    estomago(290, 430, 1.75, 1, t=t); rect(210, 440 + 30 * sin(t * 2), 130, 54, '#8a4a34', 20, 5)
    for k in range(6): dot(200 + 34 * k, 420 + 40 * ((t * .8 + k * .3) % 1), 9, '#e3f0a0', 2)
    tag(290, 690, TX['acido'], '#b7d65a', 28)
def dientes(t, cara='triste', ag=0.):
    for k in range(4): 
        diente(96 + 116 * k, 420, .72, 0, cara=cara)
        if ag: body([(40 + 116 * k, 430), (38 + 116 * k, 350), (62 + 116 * k, 316), (96 + 116 * k, 306), (130 + 116 * k, 316), (154 + 116 * k, 350), (152 + 116 * k, 430)], col('#ffd23a', .8 * ag), '#b98a10', 4); 
    rect(-60, 420, 700, 80, '#f08a92', 24, 5)
def f11(t, u):
    dientes(t); y = 760 - 160 * e(u); body([(-60, y), (90, y - 26 * sin(t * 4)), (270, y + 14), (430, y - 26 * cos(t * 4)), (600, y), (600, 1100), (-60, 1100)], '#b7d65a', '#6d8a24', 6)
    for k in range(3): arrow((130 + 140 * k, y + 60), (130 + 140 * k, y - 60), '#6d8a24', 11)
def f12(t, u):
    dientes(t, 'feliz'); 
    for k in range(9): ph = (t * .9 + k * .23) % 1; gota(50 + 56 * k, 190 + 150 * ph, 12)
def f13(t, u):
    for k in range(6):
        ph = (t * .5 + k / 6) % 1; x = 90 + 72 * k; gota(x, 200 + 230 * ph, 17)
        if ph > .85: golpe(x, 450, 30, t, '#dff3ff')
    body([(-60, 520), (120, 490 + 8 * sin(t * 4)), (300, 520), (460, 494), (600, 520), (600, 1100), (-60, 1100)], tuple(round(v) for v in mix((183, 214, 90), (143, 200, 220), u)), K, 6); tag(270, 250, TX['bic'], A, 28); tag(270, 640, TX['acido'], '#b7d65a', 28)
def f14(t, u): dientes(t, 'feliz', e(u / .5))
def f15(t, u):
    r = lerp(40, 230, e(u)); rect(-60, 100, 700, 880, '#23253a', 0); dot(270, 430, r + 26, '#6b6f86', 6); dot(270, 430, r, '#fff3c4')
    poly([(270 - r * .6, 430 + r * .8), (270 + r * .6, 430 + r * .8), (560, 980), (-20, 980)], '#474b5e', 5)
    for k in range(4): ph = (t * 1.4 + k / 4) % 1; oval(270, 430 + r + (520 - r) * ph, 5 + 12 * ph, 16 + 40 * ph, W_)
    for k in range(8): a = k * pi / 4 + .3; q = (t * 2 + k * .37) % 1; line([(270 + (r + 40 + 200 * q) * cos(a), 430 + (r + 40 + 200 * q) * sin(a)), (270 + (r + 90 + 240 * q) * cos(a), 430 + (r + 90 + 240 * q) * sin(a))], col(Y, .7), 6)
def f16(t, u):
    q = perfil(330, 420, 1.25, t, boca=.4, pal=e(u / .35), tapa=e((u - .5) / .3)); 
    tag(q['nariz'][0] + 60, q['nariz'][1] - 70, TX['nariz'], '#ff9fae', 22)
    if u > .5: tag(q['via'][0] - 120, q['via'][1] + 20, TX['pulm'], Y, 22)
def f17(t, u):
    s = 1 - .22 * abs(sin(t * 5)); estomago(290, 440, 1.6, 1, t=t)
    for k in (-1, 1):
        x = 270 + k * (250 - 50 * abs(sin(t * 5))); 
        for j in range(3): rect(x - 34, 330 + 90 * j, 68, 78, '#c9515c', 20, 5)
        arrow((270 + k * 262, 640), (270 + k * 160, 640), Y, 12)
    arrow((276, 240), (276, 130), ROJO, 12)
def f18(t, u):
    coche(210 + 0 * u, 720, 1.25, t, rueda=0); gente(190, 570, .27, t, piel=VD, scare=1)
    if u > .4: gente(lerp(300, 400, e((u - .4) / .5)), 560, .8, t, step=1, scare=.8, **PAPA)
    for k in range(3): line([(40 + 30 * k, 736), (0 + 30 * k, 752)], col(W_, .8), 6)
def f19(t, u):
    rect(-60, 250, 300, 500, '#d7553f', 40, 7); gente(150, 430, 1.35, t, piel=VD, scare=1, eyes=0); gente(420, 390, 1.05, t, scare=1, **PAPA)
    P = [(170, 500), (260, 480), (340, 560), (372, 680)]; P = smooth(P, closed=False); n = int(len(P) * e(u / .5)) + 2; tube(P[:n], '#b7d65a', 50, 5)
    for k in range(6): dot(*[v + 16 * sin(k * 2.2 + t * 5) for v in camino(P, min(n / len(P), 1) * k / 6)], 10, '#8aa63a')
def f20(t, u):
    dientes(t, 'feliz', .85); y = 190; body([(-60, y), (120, y + 30 * sin(t * 6)), (300, y + 20), (460, y + 30 * cos(t * 6)), (600, y), (600, y + 80), (400, y + 96), (200, y + 84), (-60, y + 90)], '#b7d65a', '#6d8a24', 6); arrow((400, 236), (130, 236), '#4d6414', 11)
def f21(t, u):
    gente(270, 450, 2.1, t, smile=1)
    for k in range(5): rect(226 + 18 * k, 540, 17, 26, '#ffffff', 5, 2)
    golpe(338, 520, 20 + 8 * sin(t * 8), t, '#ffffff', 5)
def f22(t, u):
    for k in (-1, 1):
        x = 270 + 110 * k; tube([(x, 60), (x, 470)], '#233862', 110, 6); body([(x - 62, 470), (x + 62, 470), (x + 74, 590), (x + 60, 640), (x - 78, 640), (x - 84, 580)], '#7a4a2c', K, 7)
        body([(x - 74, 520), (x - 20, 494), (x + 60, 520), (x + 80, 600), (x + 40, 652), (x - 40, 640), (x - 90, 652)], '#b7d65a', '#6d8a24', 5); dot(x, 560, 13, '#e58a3a', 3); dot(x + 30, 590, 10, '#e05a4a', 3)
    for k in range(4): ph = (t * .7 + k / 4) % 1; gota(180 + 60 * k, 650 + 60 * ph, 8, '#b7d65a')

E_ = '48-interior-estomago'; O_ = '250-interior-diente'; T = '155-tunel-carretera'
PLANOS = [plano(f0, T, .2, (270, 480, 1.0), (270, 470, 1.18)), plano(f1, T, 0), plano(f2, E_, .1), plano(f3, E_, .1), plano(f4, T, .4), plano(f5, E_, 0), plano(f6, T, .4), plano(f7, E_, 0), plano(f8, '247-interior-intestino', 0), plano(f9, E_, 0),
          plano(f10, E_, 0), plano(f11, O_, .1), plano(f12, O_, .1), plano(f13, O_, .1), plano(f14, O_, .1, (270, 400, 1.2), (270, 400, 1.35)), plano(f15), plano(f16, E_, .1), plano(f17, E_, 0),
          plano(f18, '154-carretera-desierto', 0), plano(f19, '154-carretera-desierto', 0), plano(f20, O_, .1), plano(f21, '154-carretera-desierto', .1), plano(f22, '154-carretera-desierto', .1, (270, 500, 1.0), (270, 560, 1.3))]
frame = pelicula(PLANOS, TX['hook'])

def sonidos(note, zap, rng):
    note(0, 3, .008, 0, decay=.5, noise=40); note(at(2, .2), .2, .03, 300, 160); note(at(5, .3), .25, .04, 180, 120)
    note(at(7, .1), .9, .02, 400, 120); note(at(8, .1), .8, .014, 240, 160); note(at(13, .2), .9, .012, 0, decay=2, noise=8)
    note(at(15, 0), .9, .014, 200, 700, 1); note(at(16, .3), .12, .04, 160); note(at(16, .7), .12, .04, 130)
    note(at(18, .15), .5, .02, 1400, 700, 3); note(at(19, .05), 1.0, .03, 0, decay=3, noise=30)
