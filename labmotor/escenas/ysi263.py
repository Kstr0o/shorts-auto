# Escena: "¿Y si oyeras una explosión dentro de tu cabeza al quedarte dormido?" (14 frases)
# 0-2 dormitorio (te duermes, ¡pum!, silencio) · 3-10 el cerebro apaga sus zonas y la del oído se queda atrás
# 11 nombre · 12 mucha gente · 13 vuelve a dormir
from base import *

TX = {
 'es': dict(hook='¿Una explosión?', inside='Dentro de tu cerebro', titles={4: 'Se apagan las luces', 5: 'La zona del oído', 6: 'Se queda encendida',
        7: 'Disparan a la vez', 8: 'Un ruido que no existe', 9: 'Cómo suena', 10: 'No es peligroso', 11: 'Síndrome de la cabeza explosiva',
        12: 'Más común de lo que crees'},
        boom='¡PUM!', silence='Silencio', zones=['Vista', 'Movimiento', 'Pensar', 'Tacto'], ear='Oído', on='Encendida', off='Apagada',
        door='Portazo', thunder='Trueno', firecracker='Petardo', nopain='No duele', safe='Sin peligro',
        card1='¿Te ha pasado alguna vez?', card2='Respira y vuelve a dormir'),
}[LANG]

ROOM = painted('estallido.png', (40, 0, 472, 768))                # dormitorio de noche
INT = Image.blend(painted('estallido.png', (552, 768, 984, 1536)), Image.new('RGB', (1080, 1920), K), .45)

NAME_T = wt(11, -1) - .05
BOOM_T = wt(2, 3)                 # "estruendo"
ROOMCAM = (290, 560, 1.3)

def blanket():
    body([(110, 650), (250, 625), (420, 640), (520, 680), (540, 980), (90, 980)], '#4f9a86', '#7cc4ad', 4)
    for a, b, c in [((150, 720), (260, 700), (380, 740)), ((180, 820), (300, 790), (450, 830))]: curve(a, b, c, '#3f8270', 5)

def burst(x, y, r, a, t, c=Y):
    pts = []
    for k in range(16):
        ang = k * pi / 8 + .1 * sin(t * 9); rr = r * (1 if k % 2 else .55)
        pts.append((x + rr * cos(ang), y + rr * sin(ang)))
    poly(pts, col(c, a)); line(pts + pts[:1], col(K, a), 3)

def room_frame(t, i, u):
    if i == 2: camset(*mix(ROOMCAM, (300, 520, 1.55), e((t - BOOM_T) / .3)))
    else: camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    asleep = i <= 1 or (i == 2 and t < BOOM_T) or i == 13
    eyes = 0 if asleep else e(abs((t + .24) % 2.7 - 1.35) / .105)
    if i == 1: eyes = 0 if u > .45 else max(0, 1 - e(u / .45)) * .5     # se le cierran los ojos
    scare = .9 * e((t - BOOM_T) / .1) if i == 2 else 0
    tilt = .18 if asleep else 0
    look = 0
    if i == 2 and t > BOOM_T + .6: look = .8 * sin(t * 2.2)            # mira por el cuarto: no hay nada
    if i == 0: burst(300, 450, 150 + 12 * sin(t * 7), .45, t)
    boom = i == 2 and t > BOOM_T - .05
    if boom:
        k = clamp((t - BOOM_T) / .5); a = 1 - e((t - BOOM_T - .5) / .4)
        if a > 0: burst(300, 470, 170 + 60 * k, .6 * a, t); burst(300, 470, 120 + 40 * k, .85 * a, t, W_)
    person(300, 520 + 3 * sin(t * 1.6), .9, t, eyes=eyes, look=look, scare=scare, tilt=tilt, sit=1, smile=i == 13 and u > .5,
           lap=.6, grimace=.5 if i == 11 else 0)
    blanket()
    if asleep: zzz(390, 420, t)
    if boom:
        a = 1 - e((t - BOOM_T - .5) / .4)
        if a > 0: stxt(*screen(300, 330), TX['boom'], 60, col(Y, a), 4)
        if t > BOOM_T + .7:
            tag(150, 250, TX['silence'], '#9db0ea'); stxt(*screen(440, 330 + 4 * sin(t * 4)), '?', 56, Y, 4)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 40, Y, 4, 500)
    if i == N - 1: card(TX['card1'], TX['card2'])
    return im

# ---------- cerebro con zonas como luces ----------
ZONES = [(190, 330), (300, 280), (400, 340), (220, 450)]      # vista, movimiento, pensar, tacto
EAR = (360, 470)
def bulb(x, y, on, t, c=Y, r=28):
    if on > 0: dot(x, y, r * 2.1, col(c, .18 * on)); dot(x, y, r * 1.5, col(c, .22 * on))
    dot(x, y, r, tuple(round(v) for v in mix((90, 96, 120), tuple(bytes.fromhex(c[1:])), on)), 3)
    rect(x - r * .4, y + r * .8, r * .8, r * .6, '#9aa7b8', 3, 2)
def brain_big(t):
    oval(290, 400, 210, 160, '#e48aa9', 4)
    for a, b, c in [((110, 360), (170, 290), (240, 330)), ((240, 300), (310, 250), (390, 300)), ((130, 450), (220, 400), (300, 460)),
                    ((330, 380), (420, 420), (470, 390)), ((260, 520), (330, 490), (420, 530))]:
        curve(a, b, c, '#b65a80', 5)
    tube([(300, 540), (310, 640)], '#d97a9b', 46, 3)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((300, 470, 2.2), (270, 450, 1.05), e(u / .8)))
    elif 5 <= i <= 8: camset(*mix((270, 450, 1.05), (300, 450, 1.15), f(5, 5.4) * (1 - f(8.6, 9))))
    else: camset(270, 450, 1.05)
    im = background(INT); canvas(im)
    if i == 9:
        camset(270, 480, 1.)
        for k, (x, name) in enumerate([(110, TX['door']), (270, TX['thunder']), (430, TX['firecracker'])]):
            a = clamp((u - k * .25) / .15)
            if a <= 0: continue
            y = 420
            if k == 0: rect(x - 45, y - 90, 90, 170, '#2c5b62', 6, 4); dot(x + 28, y, 8, GOLD, 2); arrow((x - 80, y - 20), (x - 50, y - 20), Y, 4)
            if k == 1: bolt((x + 10, y - 110), (x - 20, y + 80), t, Y, 7, 3)
            if k == 2:
                rect(x - 14, y - 40, 28, 100, '#d94d4d', 6, 3); line([(x, y - 40), (x + 10, y - 70)], K, 3)
                burst(x + 12, y - 78, 34, .9, t)
            stag(*screen(x, y + 130), name, Y if k == 1 else W_, 24)
        return im
    brain_big(t)
    offs = [f(4.2 + .15 * k, 4.4 + .15 * k) for k in range(4)]
    for k, (x, y) in enumerate(ZONES):
        bulb(x, y, 1 - offs[k], t)
        if i == 4 and u > .1: tag(x, y, TX['zones'][k], W_ if offs[k] < .5 else '#9aa7b8', 18, dy=-50)
    ear_on = 1 - f(7.1, 7.25)
    fire = clamp(1.6 - abs(p - 7.55) / .25) if 7.1 < p < 8.0 else 0
    bulb(*EAR, max(ear_on, fire), t, A if fire < .2 else Y, 32)
    if 5 <= i <= 6:
        ring(*EAR, 48, t); tag(*EAR, TX['ear'], A, dx=90, dy=-60)
    if i == 6: tag(*EAR, TX['on'], Y, dx=-120, dy=80)
    if fire > 0:
        rng = np.random.default_rng(int(t * 20))
        for k in range(24):
            ang = rng.random() * 2 * pi; r0 = 40; r1 = 60 + 120 * fire * rng.random()
            line([(EAR[0] + r0 * cos(ang), EAR[1] + r0 * sin(ang)), (EAR[0] + r1 * cos(ang), EAR[1] + r1 * sin(ang))], [Y, W_, A][k % 3], 4)
    if i == 8:
        for k in range(4):     # ondas de un sonido que sale de dentro, no de fuera
            ph = (t * .9 + k / 4) % 1
            dot(*EAR, 50 + 200 * ph, None, 4, col(Y, 1 - ph))
        stxt(*screen(*EAR), TX['boom'], 46, Y, 4)
    if i == 10:
        k = e(u / .3)
        dot(290, 400, 240, col('#7cd992', .12 * k))
        tag(160, 600, TX['nopain'], '#7cd992'); tag(420, 600, TX['safe'], '#7cd992')
    tt = TX['inside'] if i == 3 else TX['titles'].get(i, '')
    if tt: stxt(270, 89, tt, 39, W_, 3)
    return im

def people_frame(t, u):
    camset(270, 480, 1.)
    im = background(INT); canvas(im)
    for k in range(10):
        x = 80 + (k % 5) * 95; y = 300 + (k // 5) * 260
        hit = k in (1, 7)
        person(x, y, .38, t + k, eyes=0 if not hit else 1, scare=.8 * hit * e(u / .3), tilt=.15 * (not hit))
        if hit and u > .2: burst(x, y - 60, 34 + 4 * sin(t * 8 + k), .8, t)
    stxt(270, 89, TX['titles'][12], 39, W_, 3)
    return im

def frame(t):
    i, u, p = phase(t)
    if i == 12: return people_frame(t, u)
    if 3 <= i <= 10:
        im = inside_frame(t, i, u, p)
        if i == 3 and u < .14: im = Image.blend(room_frame(t, 2, 1.), im, e(u / .14))
        return im
    return room_frame(t, i, u)

def sonidos(note, zap, rng):
    note(BOOM_T, .9, .09, 0, decay=4, noise=6); note(BOOM_T, .6, .07, 90, 35)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    for k in range(4): note(at(4, .2 + .15 * k), .12, .014, 700 - 90 * k)       # clics de luces
    note(at(6, .3), .8, .01, 880, 880, decay=1)
    note(at(7, .45), .5, .06, 0, decay=5, noise=8); note(at(7, .45), .4, .05, 110, 45)
    for k in range(3): note(at(9, .1 + .25 * k), .3, .04, 0, decay=5, noise=10 + 10 * k)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
