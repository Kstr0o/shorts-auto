import math, cairosvg
NAVY1, NAVY2, ORO, NAR, BL = '#0c1838', '#1b3a6b', '#e2a23a', '#ff6a2b', '#ffffff'
def engranaje(cx, cy, R, n=12, prof=0.16):
    pts = []
    for i in range(n * 4):
        a = 2 * math.pi * i / (n * 4) - math.pi / 2
        r = R if i % 4 in (1, 2) else R * (1 - prof)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z'
def logo(cx, cy, R):
    g = engranaje(cx, cy, R)
    s = f'<clipPath id="izq"><rect x="{cx-R*1.2}" y="{cy-R*1.2}" width="{R*1.2}" height="{R*2.4}"/></clipPath>'
    s += f'<clipPath id="der"><rect x="{cx}" y="{cy-R*1.2}" width="{R*1.2}" height="{R*2.4}"/></clipPath>'
    # mitad izquierda: pieza entera (oro); mitad derecha: corte naranja con rayado
    s += f'<path d="{g}" fill="{ORO}" clip-path="url(#izq)"/>'
    s += f'<clipPath id="eng"><path d="{g}"/></clipPath>'
    s += f'<g clip-path="url(#der)"><g clip-path="url(#eng)"><path d="{g}" fill="{NAR}"/>'
    for k in range(-12, 13):
        x = cx + k * R * 0.12
        s += f'<line x1="{x}" y1="{cy+R*1.2}" x2="{x+R*1.2}" y2="{cy-R*1.2}" stroke="#c94a17" stroke-width="{R*0.035}"/>'
    s += '</g></g>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{R*0.34}" fill="{NAVY1}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{R*0.34}" fill="none" stroke="{BL}" stroke-width="{R*0.05}"/>'
    s += f'<line x1="{cx}" y1="{cy-R*1.12}" x2="{cx}" y2="{cy+R*1.12}" stroke="{BL}" stroke-width="{R*0.045}" stroke-dasharray="{R*0.12},{R*0.08}"/>'
    return s
def fondo(w, h):
    s = f'<defs><radialGradient id="fg" cx="50%" cy="40%" r="75%"><stop offset="0" stop-color="{NAVY2}"/><stop offset="1" stop-color="{NAVY1}"/></radialGradient></defs>'
    s += f'<rect width="{w}" height="{h}" fill="url(#fg)"/>'
    paso = 64
    for x in range(0, w, paso):
        s += f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="#ffffff" stroke-opacity="0.05" stroke-width="2"/>'
    for y in range(0, h, paso):
        s += f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="#ffffff" stroke-opacity="0.05" stroke-width="2"/>'
    return s
# perfil 800x800
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800">{fondo(800,800)}{logo(400,400,250)}</svg>'
cairosvg.svg2png(bytestring=svg.encode(), write_to='/tmp/marca/perfil.png')
# banner 2560x1440 (zona segura central 1546x423)
W, H = 2560, 1440
t = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{fondo(W,H)}'
for (x, y, r, o) in ((260, 360, 300, 0.10), (2330, 1120, 360, 0.10), (2250, 300, 160, 0.08), (330, 1150, 180, 0.08)):
    t += f'<path d="{engranaje(x,y,r)}" fill="none" stroke="#ffffff" stroke-opacity="{o*3}" stroke-width="4"/>'
t += logo(640, 720, 150)
F = "font-family='Inter' font-weight='900'"
t += f"<text x='840' y='705' {F} font-size='118' fill='{BL}' letter-spacing='4'>A DEEPER LOOK</text>"
t += f"<text x='846' y='790' {F} font-size='58' fill='{ORO}' letter-spacing='14'>INTO ENGINEERING</text>"
t += f"<text x='848' y='850' font-family='Inter' font-weight='600' font-size='34' fill='#c9d6ee'>How big machines and structures work, cut open in 3D</text>"
t += '</svg>'
cairosvg.svg2png(bytestring=t.encode(), write_to='/tmp/marca/banner.png')
