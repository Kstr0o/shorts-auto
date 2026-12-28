# Escena: "¿Y si se te escapara un gallo en mitad de una exposición?" (14 frases)
# 0-2 aula (exposición delante de la clase, el gallo) · 3-10 la laringe: cuerdas gruesas/finas, nervios, salto de modo
# 11-13 vuelta al aula: nombre, respirar, reírse
from base import *

TX = {
 'es': dict(hook='¡¿Cuiiic?!', inside='Dentro de tu garganta', titles={4: 'Dos cuerdas vocales', 5: 'Grave: gruesas', 6: 'Agudo: finas',
        7: 'Los nervios tensan', 8: 'Salto de golpe', 9: 'El gallo', 10: 'Laringe creciendo', 11: 'Quiebre de voz',
        12: 'Respira hondo'},
        slide='MI TRABAJO', squeak='¡CUIIIC!', cords='Cuerdas', muscle='Músculo', nerves='Nervios', low='Grave', high='Agudo',
        card1='Y si sale, ríete', card2='a todo el mundo le ha pasado'),
}[LANG]

ROOM = fondo('96-auditorio')
INT = fondo('248-interior-traquea', .45)

NAME_T = wt(11, -1) - .05
CRACK_T = wt(2, 9)                # "dispara"
ROOMCAM = (270, 480, 1.)

def room_frame(t, i, u):
    camset(*ROOMCAM)
    im = background(ROOM); canvas(im)
    eyes = e(abs((t + .24) % 2.7 - 1.35) / .105)
    rect(60, 300, 200, 130, W_, 8, 4); stxt(*screen(160, 340), TX['slide'], 20, K, 0)
    for k in range(3): line([(85, 370 + 18 * k), (235, 370 + 18 * k)], '#9db0ea', 6)
    sq = (clamp((t - CRACK_T + .1) / .15) * (1 - clamp((t - CRACK_T - 1.) / .3))) if i == 2 else (.9 if i == 0 else 0)
    person(370, 470 + 2 * sin(t * 3), .8, t, eyes=eyes, scare=.6 * sq, grimace=.3 * (i in (1, 2)) * (1 - sq), smile=i in (12, 13),
           shake=.4 * (i == 1))
    if sq > 0:
        stxt(*screen(380, 330 + 6 * sin(t * 20)), TX['squeak'], 40, col(Y, sq), 4)
        for k in range(3): dot(370, 520, 40 + 25 * k + 20 * ((t * 3) % 1), None, 3, col(Y, sq * (1 - k / 3)))
    if i == 1:
        for k in range(3): stxt(*screen(300 + 20 * k, 330 - 10 * k), '~', 30, col('#9db0ea', .8), 2)
    if i == 13: stxt(*screen(160, 520), 'jaja', 36, Y, 3)
    if i == 0: hook(TX['hook'])
    if i == 11 and t >= NAME_T: stxt(270, 95, TX['titles'][11], 50, Y, 4)
    if i == 12: stxt(270, 95, TX['titles'][12], 40, W_, 3)
    if i == N - 1 and u > .3: card(TX['card1'], TX['card2'])
    return im

# ---------- por dentro: las cuerdas vocales vistas desde arriba ----------
C = (270, 470)
def larynx(thick, t, amp, crack=0):
    oval(*C, 170, 210, '#d9748c', 4)                          # laringe
    oval(*C, 120, 170, '#5b1f33', 3)                          # hueco
    gap = 6 + amp * 10 * abs(sin(t * (30 if thick > .5 else 60)))
    for s in (-1, 1):
        w = lerp(14, 40, thick)
        x0 = C[0] + s * (gap + w)
        poly([(C[0] + s * gap, C[1] - 150), (x0, C[1] - 150 + 30), (x0, C[1] + 120), (C[0] + s * gap, C[1] + 150)], '#f6e3e7', 3)
    if crack: bolt((C[0], C[1] - 160), (C[0], C[1] + 160), t, Y, 4, 1)
def wave(t, f, a, y=760, c=Y):
    line([(60 + 7 * k, y + a * sin(k * f / 10 + t * 8)) for k in range(61)], c, 4)

def inside_frame(t, i, u, p):
    def f(a, b): return e((p - a) / (b - a))
    if i == 3: camset(*mix((270, 470, 2.0), (270, 480, 1.0), e(u / .8)))
    else: camset(270, 480, 1.)
    im = background(INT); canvas(im)
    thick = {5: 1, 6: 0, 7: lerp(1, .3, f(7.2, 7.8)), 8: (1 if (t * 2) % 1 < .5 else 0)}.get(i, 1 - f(9.0, 9.2) if i == 9 else .7)
    larynx(thick, t, 1 if i >= 4 else 0, crack=i in (8, 9))
    if i == 4: tag(C[0] - 60, C[1], TX['cords'], '#f6e3e7', dx=-110, dy=-40)
    if i == 5: wave(t, 1.2, 30); tag(270, 760, TX['low'], Y, dy=-60)
    if i == 6:
        wave(t, 5, 20)
        for s in (-1, 1): arrow((C[0] + s * 140, C[1]), (C[0] + s * 200, C[1]), A, 6)
        tag(270, 760, TX['high'], Y, dy=-60); tag(C[0] + 200, C[1], TX['muscle'], A, dy=-60)
    if i == 7:
        for j in range(3): bolt((90, 230), (C[0] - 120, C[1]), t, '#ff6b6b', 3, j)
        tag(90, 230, TX['nerves'], '#ff6b6b', dy=-40)
    if i == 8: wave(t, 1.2 if (t * 2) % 1 < .5 else 6, 30)
    if i == 9:
        wave(t, lerp(1.2, 8, e(u / .3)), 30)
        stxt(*screen(270, 220), TX['squeak'], 46, Y, 4)
    if i == 10:
        s_ = 1 + .25 * e(u / .8)
        oval(*C, 170 * s_, 210 * s_, None, 4, col(A, .7)); arrow((C[0] + 190, C[1] - 120), (C[0] + 230, C[1] - 170), A, 5)
    tt = TX['inside'] if i == 3 else TX['titles'].get(i, '')
    if tt: stxt(270, 89, tt, 38, W_, 3)
    return im

def frame(t):
    i, u, p = phase(t)
    if 3 <= i <= 10:
        im = inside_frame(t, i, u, p)
        if i == 3 and u < .14: im = Image.blend(room_frame(t, 2, 1.), im, e(u / .14))
        return im
    return room_frame(t, i, u)

def sonidos(note, zap, rng):
    note(CRACK_T, .35, .03, 900, 1500)
    note(at(3, 0), .7, .016, 0, decay=3, noise=24)
    note(at(5, .2), .5, .02, 130); note(at(6, .2), .5, .015, 520)
    note(at(9, .2), .3, .03, 300, 1300)
    note(at(11, .4), .6, .014, 0, decay=3, noise=24)
    for a, h in [(.45, 587), (.6, 740)]: note(at(13, a), .45, .016, h)
