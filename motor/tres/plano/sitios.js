// Estilo plano (2D): escenarios dibujados con codigo, con los MISMOS nombres de sitio, marcas y camaras que el motor 3D,
// asi un guion de largos3d vale para los dos estilos.
// Escenario de 1920x1080. Marca = [x, y de los pies, escala, mira (1 derecha, -1 izquierda), sentado].
// Camara = {x, y, z}: centro del encuadre y zoom (1 = escenario entero).
// Cada sitio: {interior, fondo(g, c), delante?(g, c), marcas, camaras}; c = {hora, t, noche, luz}.
import {INK, tono, alfa, camino, trazo, forma, ovalo, caja, linea, personaje} from './personaje.js';

// ---------------- cielo, luz y utilidades ----------------
const CIELO = {
  dia: ['#7cc4f2', '#bfe4fb', '#eaf7ff'], tarde: ['#6a5aa8', '#f2906a', '#ffd9a0'], noche: ['#0c1030', '#1c2050', '#33306a'],
  amanecer: ['#8a9ae0', '#f7b0c0', '#ffe2b0'], madrugada: ['#0e2244', '#24527e', '#5a96b8'],
};
export const esNoche = h => h === 'noche' || h === 'madrugada';
const azar = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export function cielo(g, c, x, y, w, h, nubes = true) {
  const col = CIELO[c.hora] || CIELO.noche, gr = g.createLinearGradient(0, y, 0, y + h);
  col.forEach((k, i) => gr.addColorStop(i / (col.length - 1), k)); g.fillStyle = gr; g.fillRect(x, y, w, h);
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
  if (esNoche(c.hora)) {
    g.fillStyle = '#ffffff'; for (let i = 0; i < 60; i++) { g.globalAlpha = 0.4 + azar(i) * 0.6; g.fillRect(x + azar(i + 3) * w, y + azar(i + 7) * h * 0.7, 2.5, 2.5); }
    g.globalAlpha = 1; ovalo(g, x + w * 0.78, y + h * 0.22, 34, 34, '#fff4d8', 0); ovalo(g, x + w * 0.78 + 14, y + h * 0.22 - 8, 30, 30, col[1], 0);
  } else {
    const sy = c.hora === 'dia' ? 0.2 : 0.62, sc = c.hora === 'dia' ? '#fff6c8' : '#ffd08a';
    g.fillStyle = alfa(sc, 0.35); g.beginPath(); g.arc(x + w * 0.74, y + h * sy, 90, 0, 7); g.fill(); ovalo(g, x + w * 0.74, y + h * sy, 52, 52, sc, 0);
    if (nubes) for (let i = 0; i < 4; i++) { const nx = x + ((azar(i) * w + c.t * 6) % w), ny = y + h * (0.12 + azar(i + 9) * 0.3); g.fillStyle = 'rgba(255,255,255,.85)'; for (const [a, b, r] of [[0, 0, 34], [36, -14, 42], [76, 0, 32], [38, 8, 36]]) { g.beginPath(); g.arc(nx + a, ny + b, r, 0, 7); g.fill(); } }
  }
  g.restore();
}
// silueta de ciudad lejana con ventanas encendidas de noche
function skyline(g, c, x0, x1, base, alto, col, semilla = 1) {
  let x = x0, i = 0;
  while (x < x1) {
    const w = 70 + azar(i + semilla) * 90, h = alto * (0.4 + azar(i + semilla * 7) * 0.6);
    forma(g, [[x, base], [x, base - h], [x + w, base - h], [x + w, base]], col, 3);
    g.fillStyle = esNoche(c.hora) ? '#ffd27a' : alfa('#ffffff', 0.35);
    for (let wy = base - h + 16; wy < base - 18; wy += 26) for (let wx = x + 12; wx < x + w - 14; wx += 22) if (azar(wx * 3.1 + wy) < (esNoche(c.hora) ? 0.45 : 0.6)) g.fillRect(wx, wy, 9, 12);
    x += w + 6; i++;
  }
}
// pared con zocalo y suelo de tablas o baldosas
function cuarto(g, c, pared, suelo, o = {}) {
  const fy = o.fy ?? 760;
  g.fillStyle = pared; g.fillRect(-400, -400, 2720, fy + 400);
  if (o.papel) { g.strokeStyle = tono(pared, -0.06); g.lineWidth = 10; for (let x = -400; x < 2320; x += 70) { g.beginPath(); g.moveTo(x, -400); g.lineTo(x, fy); g.stroke(); } }
  if (o.azulejo) { g.strokeStyle = tono(pared, -0.1); g.lineWidth = 2; for (let y = fy - 330; y < fy; y += 46) { g.beginPath(); g.moveTo(-400, y); g.lineTo(2320, y); g.stroke(); } for (let x = -400; x < 2320; x += 46) { g.beginPath(); g.moveTo(x, fy - 330); g.lineTo(x, fy); g.stroke(); } }
  g.fillStyle = tono(pared, -0.12); g.fillRect(-400, fy - 26, 2720, 26); linea(g, [[-400, fy - 26], [2320, fy - 26]], 4, INK);
  g.fillStyle = suelo; g.fillRect(-400, fy, 2720, 1400 - fy);
  g.strokeStyle = tono(suelo, -0.12); g.lineWidth = 3;
  if (o.baldosa) { for (let y = fy + 50; y < 1400; y += 70 + (y - fy) * 0.25) { g.beginPath(); g.moveTo(-400, y); g.lineTo(2320, y); g.stroke(); } for (let x = -500; x < 2500; x += 160) { g.beginPath(); g.moveTo(960 + (x - 960) * 0.55, fy); g.lineTo(x, 1400); g.stroke(); } }
  else for (let y = fy + 40, k = 0; y < 1400; y += 42 + k * 10, k++) { g.beginPath(); g.moveTo(-400, y); g.lineTo(2320, y); g.stroke(); for (let x = -400 + (k % 2) * 130; x < 2320; x += 260) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 42 + k * 10); g.stroke(); } }
  linea(g, [[-400, fy], [2320, fy]], 5, INK);
  // luz de la ventana/techo: un degradado suave
  const gr = g.createRadialGradient(960, 200, 100, 960, 300, 1200); gr.addColorStop(0, 'rgba(255,255,255,.10)'); gr.addColorStop(1, 'rgba(0,0,0,.10)'); g.fillStyle = gr; g.fillRect(-400, -400, 2720, 1800);
}
function mueble(g, x, y, w, h, col, r = 8) { caja(g, x, y, w, h, col, r); g.fillStyle = 'rgba(0,0,0,.14)'; g.fillRect(x + w * 0.8, y + 5, w * 0.2 - 5, h - 10); g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(x + 6, y + 5, w * 0.06, h - 10); caja(g, x, y, w, h, null, r); }
const glow = (g, x, y, r, col, a = 0.5) => { g.save(); g.globalCompositeOperation = 'lighter'; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, alfa(col, a)); gr.addColorStop(1, alfa(col, 0)); g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2); g.restore(); };

// ---------------- piezas ----------------
const PZ = {
  ventana(g, c, x, y, w, h, o = {}) {
    caja(g, x - 14, y - 14, w + 28, h + 28, o.marco || '#f4efe6', 6);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); cielo(g, c, x, y, w, h); if (o.ciudad !== false) skyline(g, c, x - 20, x + w, y + h, h * 0.55, esNoche(c.hora) ? '#1a1c3a' : '#8aa4c4', x); g.restore();
    caja(g, x, y, w, h, null, 0); linea(g, [[x + w / 2, y], [x + w / 2, y + h]], 8, o.marco || '#f4efe6'); linea(g, [[x, y + h / 2], [x + w, y + h / 2]], 8, o.marco || '#f4efe6');
    caja(g, x - 24, y + h + 8, w + 48, 18, tono(o.marco || '#f4efe6', -0.1), 4);
    if (o.cortina) for (const [cx, d] of [[x - 50, 1], [x + w + 50, -1]]) forma(g, [[cx - 40, y - 40], [cx + 40, y - 40], [cx + 40 * d + d * 10, y + h + 60], [cx - 40 * d * 0 - (d > 0 ? 40 : -40), y + h + 60]], o.cortina, 4, (g) => { g.fillStyle = 'rgba(0,0,0,.12)'; for (let k = -30; k < 40; k += 22) g.fillRect(cx + k, y - 40, 8, h + 100); });
    if (o.cortina) linea(g, [[x - 110, y - 40], [x + w + 110, y - 40]], 8, INK);
  },
  puerta(g, c, x, y, o = {}) { const w = o.w || 170, h = o.h || 380, col = o.col || '#a8744a'; caja(g, x - 12, y - h - 12, w + 24, h + 12, tono(col, 0.35), 4); mueble(g, x, y - h, w, h, col, 4); for (const yy of [y - h + 30, y - h / 2 + 10]) caja(g, x + 24, yy, w - 48, h / 2 - 60, tono(col, -0.08), 4, 3); ovalo(g, x + w - 26, y - h / 2, 10, 10, '#f4c233', 3.5); },
  cuadro(g, c, x, y, w, h, col = '#5a9ac8') { caja(g, x, y, w, h, '#e8c27a', 4); caja(g, x + 12, y + 12, w - 24, h - 24, col, 2, 3); forma(g, [[x + 12, y + h - 12], [x + w * 0.4, y + h * 0.45], [x + w * 0.6, y + h * 0.65], [x + w * 0.75, y + h * 0.5], [x + w - 12, y + h - 12]], tono(col, -0.3), 3); },
  lampara(g, c, x, y, o = {}) { linea(g, [[x, y], [x, y - 120]], 6, INK); forma(g, [[x - 50, y - 120], [x + 50, y - 120], [x + 32, y - 190], [x - 32, y - 190]], o.col || '#f6e2a8', 4); caja(g, x - 30, y - 8, 60, 12, '#5a4a40', 4, 4); if (esNoche(c.hora) || c.luz) glow(g, x, y - 150, 300, '#ffcf7a', 0.45); },
  colgante(g, c, x, y = 0) { linea(g, [[x, -400], [x, y + 140]], 4, INK); forma(g, [[x - 60, y + 210], [x + 60, y + 210], [x + 26, y + 140], [x - 26, y + 140]], '#2f4f5a', 4); if (esNoche(c.hora)) glow(g, x, y + 230, 380, '#ffd890', 0.4); },
  fluor(g, c, x, y, w = 360) { caja(g, x - w / 2, y, w, 22, '#f6fbff', 6, 4); glow(g, x, y + 60, w * 0.8, '#eaf6ff', 0.25); },
  planta(g, c, x, y, s = 1) { const hj = '#4f9a56'; for (let i = 0; i < 7; i++) { const a = -Math.PI / 2 + (i - 3) * 0.32; forma(g, [[x, y - 70 * s], [x + Math.cos(a - 0.2) * 90 * s, y - 70 * s + Math.sin(a - 0.2) * 130 * s], [x + Math.cos(a) * 140 * s, y - 70 * s + Math.sin(a) * 170 * s], [x + Math.cos(a + 0.2) * 90 * s, y - 70 * s + Math.sin(a + 0.2) * 130 * s]], i % 2 ? hj : tono(hj, -0.18), 3.5); } forma(g, [[x - 44 * s, y - 80 * s], [x + 44 * s, y - 80 * s], [x + 32 * s, y], [x - 32 * s, y]], '#d0704a', 4); },
  estanteria(g, c, x, y, w, h, col = '#9a6a44') { mueble(g, x, y - h, w, h, col, 4); const n = Math.floor(h / 95); for (let i = 0; i < n; i++) { const yy = y - h + 18 + i * 95; caja(g, x + 14, yy, w - 28, 80, tono(col, -0.35), 2, 3); let bx = x + 20; let k = 0; while (bx < x + w - 40) { const bw = 14 + azar(bx + i) * 16, bh = 50 + azar(bx * 2 + i) * 26; caja(g, bx, yy + 80 - bh, bw, bh, ['#d9533a', '#3f7fc4', '#e8b83a', '#5aa86a', '#8a5ac8', '#e87aa0'][(k++ + i) % 6], 2, 2.5); bx += bw + 3; } } },
  cama(g, c, x, y, o = {}) { const w = o.w || 520, col = o.col || '#6a8ad0'; mueble(g, x - 20, y - 330, 40, 330, '#8a5a3a', 6); mueble(g, x, y - 130, w, 100, '#e9e2d4', 14); forma(g, [[x + 120, y - 150], [x + w + 10, y - 150], [x + w + 20, y - 30], [x + 110, y - 30]], col, 5, (g) => { g.fillStyle = tono(col, -0.18); g.fillRect(x + 110, y - 70, w, 50); }); ovalo(g, x + 64, y - 160, 64, 30, '#ffffff'); for (const xx of [x + 8, x + w - 20]) caja(g, xx, y - 34, 20, 34, '#6a4428', 3); },
  mesita(g, c, x, y) { mueble(g, x - 60, y - 140, 120, 140, '#a8744a', 6); linea(g, [[x - 60, y - 75], [x + 60, y - 75]], 4, INK); ovalo(g, x, y - 105, 8, 8, '#f4c233', 3); },
  alfombra(g, c, x, y, w, col = '#c85a5a') { ovalo(g, x, y, w / 2, 46, col, 4); ovalo(g, x, y, w / 2 - 28, 30, null, 0); g.strokeStyle = tono(col, 0.3); g.lineWidth = 6; g.beginPath(); g.ellipse(x, y, w / 2 - 28, 30, 0, 0, 7); g.stroke(); },
  sofa(g, c, x, y, w = 460, col = '#d0704a') { mueble(g, x, y - 230, w, 140, tono(col, -0.08), 30); mueble(g, x + 10, y - 120, w - 20, 70, col, 14); mueble(g, x - 30, y - 160, 70, 130, tono(col, -0.15), 24); mueble(g, x + w - 40, y - 160, 70, 130, tono(col, -0.15), 24); for (const xx of [x + 20, x + w - 40]) caja(g, xx, y - 52, 20, 52, '#4a3020', 3); },
  tele(g, c, x, y, o = {}) { mueble(g, x - 220, y - 110, 440, 110, '#6a4a3a', 6); caja(g, x - 190, y - 390, 380, 230, '#1c1c24', 10); g.fillStyle = (o.on ?? true) ? (esNoche(c.hora) ? '#5a8ad8' : '#3a5a90') : '#2a2a34'; g.fillRect(x - 172, y - 372, 344, 194); linea(g, [[x, y - 160], [x, y - 110]], 12, INK); if ((o.on ?? true) && esNoche(c.hora)) glow(g, x, y - 280, 460, '#7ab8ff', 0.3); },
  mesa(g, c, x, y, w = 360, col = '#b07a4a', alto = 150) { caja(g, x - w / 2, y - alto, w, 26, col, 6); g.fillStyle = 'rgba(0,0,0,.12)'; g.fillRect(x - w / 2 + 6, y - alto + 20, w - 12, 6); for (const xx of [x - w / 2 + 20, x + w / 2 - 40]) caja(g, xx, y - alto + 24, 20, alto - 24, tono(col, -0.2), 3); },
  mesaRed(g, c, x, y, r = 120, col = '#f2ede4') { caja(g, x - 10, y - 140, 20, 140, '#5a5a62', 3); caja(g, x - 50, y - 10, 100, 12, '#5a5a62', 4); ovalo(g, x, y - 146, r, 22, col); },
  silla(g, c, x, y, col = '#c0864a', f = 1) { const b = x - 46 * f; mueble(g, Math.min(b, b + 18 * f), y - 260, 18, 260, tono(col, -0.15), 4); caja(g, x - 50, y - 100, 100, 20, col, 5); for (const xx of [x - 44, x + 30]) caja(g, xx, y - 82, 14, 82, tono(col, -0.2), 3); },
  taburete(g, c, x, y, col = '#d0403a') { ovalo(g, x, y - 160, 40, 14, col); linea(g, [[x, y - 150], [x, y]], 10, INK); caja(g, x - 34, y - 8, 68, 10, '#5a5a62', 4); },
  encimera(g, c, x, y, w) { caja(g, x, y - 470, w, 170, '#f2ece0', 6); for (let xx = x; xx < x + w - 10; xx += 150) { caja(g, xx + 6, y - 464, 138, 158, '#e6dccb', 4, 3); ovalo(g, xx + 120, y - 330, 6, 6, '#7a6a5a', 0); } mueble(g, x, y - 170, w, 170, '#e6dccb', 4); caja(g, x - 10, y - 186, w + 20, 22, '#7a6a66', 4); for (let xx = x; xx < x + w - 10; xx += 150) { caja(g, xx + 6, y - 156, 138, 146, null, 3, 3); caja(g, xx + 60, y - 140, 26, 6, '#7a6a5a', 3, 0); } },
  nevera(g, c, x, y) { mueble(g, x, y - 420, 180, 420, '#eef2f6', 16); linea(g, [[x, y - 280], [x + 180, y - 280]], 4, INK); caja(g, x + 150, y - 380, 10, 70, '#9aa4b0', 4, 3); caja(g, x + 150, y - 250, 10, 90, '#9aa4b0', 4, 3); for (const [a, b, k] of [[30, 360, '#f4c233'], [70, 340, '#e86a6a']]) caja(g, x + a, y - b, 28, 22, k, 4, 3); },
  fogon(g, c, x, y, w = 180) { caja(g, x, y - 200, w, 16, '#3a3a44', 4, 4); for (const k of [0.3, 0.7]) ovalo(g, x + w * k, y - 202, 26, 6, '#1c1c24', 3); forma(g, [[x - 10, y - 540], [x + w + 10, y - 540], [x + w - 20, y - 470], [x + 20, y - 470]], '#c8ccd4', 4); },
  cuadroPizarra(g, c, x, y, w, h, txt = []) { caja(g, x - 14, y - 14, w + 28, h + 28, '#b07a4a', 6); caja(g, x, y, w, h, '#2f5a46', 2, 3); g.fillStyle = 'rgba(255,255,255,.75)'; g.font = '700 34px Fredoka'; txt.forEach((s, i) => g.fillText(s, x + 30, y + 60 + i * 50)); },
  escritorio(g, c, x, y, w = 420, pc = true) { caja(g, x - w / 2, y - 160, w, 24, '#eae2d4', 5); mueble(g, x - w / 2 + 10, y - 138, 130, 138, '#d8cebe', 4); caja(g, x + w / 2 - 30, y - 138, 18, 138, '#9a9aa4', 3); if (pc) { caja(g, x - 20, y - 340, 220, 140, '#22242c', 10); g.fillStyle = esNoche(c.hora) ? '#7ab0f0' : '#a8d0f4'; g.fillRect(x - 8, y - 328, 196, 112); caja(g, x + 80, y - 200, 20, 40, '#22242c', 0, 3); caja(g, x + 40, y - 168, 100, 10, '#22242c', 3, 3); if (esNoche(c.hora)) glow(g, x + 90, y - 270, 260, '#7ab0f0', 0.3); } },
  camaHosp(g, c, x, y, w = 520) { linea(g, [[x, y - 110], [x, y - 300]], 12, INK); linea(g, [[x, y - 110], [x, y - 300]], 6, '#c8d0dc'); linea(g, [[x + w, y - 110], [x + w, y - 220]], 12, INK); linea(g, [[x + w, y - 110], [x + w, y - 220]], 6, '#c8d0dc'); mueble(g, x, y - 140, w, 60, '#f4f6fa', 10); forma(g, [[x + 140, y - 160], [x + w, y - 160], [x + w + 6, y - 86], [x + 130, y - 86]], '#9ec8e8', 5); ovalo(g, x + 70, y - 168, 60, 26, '#ffffff'); for (const xx of [x + 20, x + w - 40]) { linea(g, [[xx + 10, y - 80], [xx + 10, y - 20]], 10, '#9aa4b0'); ovalo(g, xx + 10, y - 14, 14, 14, '#3a3a44', 3); } },
  monitor(g, c, x, y) { linea(g, [[x, y], [x, y - 300]], 8, INK); caja(g, x - 60, y - 420, 150, 110, '#2a2c34', 10); g.strokeStyle = '#5af08a'; g.lineWidth = 4; g.beginPath(); for (let i = 0; i < 26; i++) { const xx = x - 50 + i * 5, k = ((i + Math.floor(c.t * 8)) % 13); g.lineTo(xx, y - 360 - (k === 6 ? 34 : k === 7 ? -18 : 0)); } g.stroke(); caja(g, x - 40, y - 10, 80, 12, '#5a5a62', 4); },
  cortina(g, c, x, y, w, col = '#9ad0c8') { linea(g, [[x - 20, y - 620], [x + w + 20, y - 620]], 8, INK); for (let xx = x; xx < x + w; xx += 60) forma(g, [[xx, y - 616], [xx + 60, y - 616], [xx + 54, y - 60], [xx + 6, y - 60]], xx % 120 ? col : tono(col, -0.08), 3); },
  barra(g, c, x, y, w, col = '#7a4a30') { mueble(g, x, y - 190, w, 190, col, 6); caja(g, x - 16, y - 206, w + 32, 22, '#e8dccb', 5); g.strokeStyle = tono(col, -0.2); g.lineWidth = 3; for (let xx = x + 40; xx < x + w; xx += 80) { g.beginPath(); g.moveTo(xx, y - 180); g.lineTo(xx, y - 10); g.stroke(); } },
  cafetera(g, c, x, y) { mueble(g, x, y - 150, 180, 150, '#c8ccd4', 10); caja(g, x + 20, y - 120, 140, 40, '#2a2c34', 6, 3); ovalo(g, x + 60, y - 20, 16, 10, '#f6efe2', 3); },
  pizarraMenu(g, c, x, y) { caja(g, x, y, 300, 200, '#2a2c34', 8); g.fillStyle = '#f4ead8'; g.font = '700 30px Fredoka'; ['COFFEE', 'TEA', 'CAKE'].forEach((s, i) => { g.fillText(s, x + 30, y + 54 + i * 50); g.fillText('$' + (3 + i), x + 210, y + 54 + i * 50); }); },
  taquilla(g, c, x, y, n = 5, col = '#5a8ac8') { for (let i = 0; i < n; i++) { const xx = x + i * 92; mueble(g, xx, y - 400, 88, 400, i % 2 ? col : tono(col, -0.06), 3); for (let k = 0; k < 4; k++) linea(g, [[xx + 24, y - 370 + k * 10], [xx + 64, y - 370 + k * 10]], 3, tono(col, -0.3)); caja(g, xx + 66, y - 230, 8, 30, '#d8dce4', 3, 2.5); } },
  espejo(g, c, x, y, w, h) { caja(g, x, y, w, h, '#2a3a4a', 4); g.fillStyle = 'rgba(255,255,255,.12)'; camino(g, [[x + w * 0.2, y], [x + w * 0.45, y], [x + w * 0.1, y + h], [x - w * 0.15 + w * 0.2, y + h]]); g.fill(); caja(g, x, y, w, h, null, 4); },
  caja(g, c, x, y, w = 140, h = 110, col = '#c79a5a') { mueble(g, x, y - h, w, h, col, 4); linea(g, [[x, y - h + 26], [x + w, y - h + 26]], 3, tono(col, -0.25)); },
  caldera(g, c, x, y) { mueble(g, x, y - 360, 220, 360, '#8a8a94', 40); ovalo(g, x + 110, y - 210, 46, 46, '#3a3a44'); ovalo(g, x + 110, y - 210, 28, 28, esNoche(c.hora) ? '#ff8a3a' : '#c8602a', 0); linea(g, [[x + 60, y - 360], [x + 60, y - 700]], 40, INK); linea(g, [[x + 60, y - 360], [x + 60, y - 700]], 30, '#7a7a84'); glow(g, x + 110, y - 210, 160, '#ff8a3a', 0.35); },
  escalera(g, c, x, y, n = 8) { for (let i = 0; i < n; i++) mueble(g, x + i * 60, y - (i + 1) * 60, 60 * (n - i), 60, '#9a8a7a', 2); },
  farola(g, c, x, y, h = 560) { linea(g, [[x, y], [x, y - h], [x + 70, y - h - 30]], 16, INK); linea(g, [[x, y], [x, y - h], [x + 70, y - h - 30]], 8, '#3a4a5a'); forma(g, [[x + 50, y - h - 30], [x + 110, y - h - 30], [x + 98, y - h - 4], [x + 62, y - h - 4]], '#3a4a5a', 4); if (esNoche(c.hora) || c.hora === 'tarde') { glow(g, x + 80, y - h + 10, 340, '#ffd27a', 0.5); g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = 'rgba(255,220,140,.10)'; camino(g, [[x + 62, y - h], [x + 98, y - h], [x + 260, y], [x - 100, y]]); g.fill(); g.restore(); } },
  arbol(g, c, x, y, s = 1, col = '#5aa060') { forma(g, [[x - 18 * s, y], [x - 12 * s, y - 200 * s], [x + 12 * s, y - 200 * s], [x + 18 * s, y]], '#7a5038', 4); for (const [a, b, r] of [[0, -300, 120], [-90, -230, 90], [90, -230, 95], [-40, -380, 85], [50, -370, 80]]) ovalo(g, x + a * s, y + b * s, r * s, r * s * 0.9, col, 4.5); for (const [a, b, r] of [[60, -250, 60], [30, -360, 40]]) ovalo(g, x + a * s, y + b * s, r * s, r * s * 0.9, tono(col, -0.15), 0); },
  banco(g, c, x, y, col = '#a8744a') { for (let i = 0; i < 2; i++) caja(g, x - 140, y - 190 + i * 40, 280, 24, col, 5, 4); caja(g, x - 150, y - 104, 300, 22, col, 5, 4); for (const xx of [x - 130, x + 110]) caja(g, xx, y - 84, 20, 84, '#3a3a44', 3, 3.5); },
  edificio(g, c, x, y, w, h, col, o = {}) { forma(g, [[x, y], [x, y - h], [x + w, y - h], [x + w, y]], col, 5, (g) => { g.fillStyle = 'rgba(0,0,0,.12)'; g.fillRect(x + w * 0.82, y - h, w, h); }); caja(g, x - 10, y - h - 18, w + 20, 22, tono(col, -0.2), 3, 4); for (let yy = y - h + 40; yy < y - (o.tienda ? 260 : 80); yy += 110) for (let xx = x + 30; xx < x + w - 70; xx += 100) { const on = esNoche(c.hora) && azar(xx + yy) < 0.5; caja(g, xx, yy, 60, 74, on ? '#ffd27a' : (esNoche(c.hora) ? '#2a3050' : '#a8d4f0'), 3, 3.5); linea(g, [[xx + 30, yy], [xx + 30, yy + 74]], 3, INK); } },
  escaparate(g, c, x, y, w, col = '#d9533a', rotulo = 'SHOP') { caja(g, x, y - 260, w, 200, esNoche(c.hora) ? '#ffe6a8' : '#cfe6f4', 4); g.fillStyle = 'rgba(255,255,255,.3)'; camino(g, [[x + 30, y - 260], [x + 90, y - 260], [x + 40, y - 60], [x - 20 + 30, y - 60]]); g.fill(); for (let i = 0; i < 5; i++) forma(g, [[x + i * w / 5, y - 300], [x + (i + 1) * w / 5, y - 300], [x + (i + 1) * w / 5, y - 260], [x + i * w / 5, y - 260]], i % 2 ? col : '#f4f0e6', 3.5); caja(g, x + w / 2 - 110, y - 370, 220, 56, '#2a2c34', 8, 4); g.fillStyle = '#ffffff'; g.font = '700 36px Fredoka'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(rotulo, x + w / 2, y - 342); g.textAlign = 'left'; if (esNoche(c.hora)) glow(g, x + w / 2, y - 160, 300, '#ffd890', 0.3); },
  coche(g, c, x, y, col = '#d9533a', f = 1, pinchado = false) { g.save(); g.translate(x, y); g.scale(f, 1); if (pinchado) g.translate(0, 18); forma(g, [[-170, -40], [-170, -100], [-100, -110], [-60, -170], [70, -170], [120, -110], [175, -96], [180, -40]], col, 5, (g) => { g.fillStyle = 'rgba(0,0,0,.15)'; g.fillRect(-180, -70, 380, 40); }); forma(g, [[-48, -160], [0, -160], [0, -112], [-84, -112]], '#bfe0f4', 4); forma(g, [[12, -160], [62, -160], [104, -112], [12, -112]], '#bfe0f4', 4); for (const xx of [-100, 110]) { ovalo(g, xx, pinchado ? -30 : -36, pinchado ? 50 : 40, pinchado ? 14 : 40, '#2a2a30'); ovalo(g, xx, pinchado ? -33 : -36, 16, pinchado ? 7 : 16, '#c8ccd4', 3); } if (esNoche(c.hora)) glow(g, 190, -84, 140, '#fff0c0', 0.5); g.restore(); },
  parada(g, c, x, y) { linea(g, [[x, y], [x, y - 380]], 12, INK); linea(g, [[x + 320, y], [x + 320, y - 380]], 12, INK); caja(g, x - 20, y - 400, 360, 30, '#3a6a9a', 6); caja(g, x + 20, y - 360, 280, 230, 'rgba(200,230,250,.35)', 4, 3.5); caja(g, x + 60, y - 106, 200, 18, '#8a8a94', 4, 3.5); caja(g, x + 30, y - 340, 120, 180, '#f4c233', 4, 3); g.fillStyle = INK; g.font = '700 40px Fredoka'; g.fillText('BUS', x + 50, y - 240); if (esNoche(c.hora)) glow(g, x + 90, y - 250, 180, '#fff0c0', 0.4); },
  valla(g, c, x0, x1, y, h = 120, col = '#5a6a7a') { linea(g, [[x0, y - h], [x1, y - h]], 14, INK); linea(g, [[x0, y - h], [x1, y - h]], 8, col); for (let x = x0; x < x1; x += 46) linea(g, [[x, y - h], [x, y]], 6, col); linea(g, [[x0, y - 10], [x1, y - 10]], 8, col); },
  ascensorPuertas(g, c, x, y) { caja(g, x - 20, y - 470, 440, 470, '#b8bcc4', 4); caja(g, x, y - 450, 196, 450, '#d4d8e0', 2, 4); caja(g, x + 204, y - 450, 196, 450, '#d4d8e0', 2, 4); },
};

// ---------------- los sitios ----------------
// marcas: [x, y, escala, mira, sentado]. Cuanto mas al fondo, menos y y menos escala.
const SITIOS = {
  // pasillo de una casa (29/12). Opciones de la escena: `puerta` ("cerrada", "abierta", "raya" o nada) = puerta verde entre el bano y el armario;
  // `fotos` (1-5) = en que marco esta la abuela (0 = todos vacios); `escalones` = cuantos tiene la escalera
  pasillo_casa: {
    interior: true,
    fondo(g, c) {
      const o = c.e || {}, ab = o.puerta; cuarto(g, c, '#d9cba8', '#a87a52', {papel: true}); PZ.puerta(g, c, 60, 760, {col: '#f4f0e6'});
      if (!o.escalones) PZ.puerta(g, c, 1690, 760, {col: '#c89a6a'});
      if (ab === 'raya') { caja(g, 790, 748, 300, 12, '#ffe9a0', 4, 0); glow(g, 940, 750, 300, '#ffd27a', 0.5); }
      else if (ab) {
        caja(g, 772, 296, 336, 464, '#24513a', 6);
        if (ab === 'abierta') { caja(g, 794, 318, 292, 442, '#ffe9a0', 2, 4); glow(g, 940, 520, 620, '#ffd27a', 0.6); forma(g, [[794, 318], [700, 350], [700, 810], [794, 760]], '#3f9a5a', 5); ovalo(g, 716, 580, 9, 11, '#f4c233', 3.5); }
        else { mueble(g, 794, 318, 292, 442, '#3f9a5a', 4); for (const y of [350, 560]) for (const x of [826, 950]) caja(g, x, y, 100, 166, '#35854d', 4, 3.5); ovalo(g, 1056, 560, 14, 14, '#f4c233', 4); caja(g, 800, 752, 280, 8, '#ffe9a0', 3, 0); glow(g, 940, 760, 260, '#ffd27a', 0.55); }
      }
      if (o.fotos !== undefined) for (let i = 1; i <= 5; i++) {
        const x = 330 + (i - 1) * 270, y = 200, w = 200, h = 260; if (o.vuelta && i !== o.fotos) { caja(g, x, y, w, h, '#a8804e', 6); linea(g, [[x + 30, y + 40], [x + w / 2, y + 14], [x + w - 30, y + 40]], 4, INK); for (const d of [0.3, 0.7]) linea(g, [[x + 6, y + h * d], [x + w - 6, y + h * d]], 3, '#8a6238'); continue; } caja(g, x, y, w, h, '#8a5a34', 6); caja(g, x + 16, y + 16, w - 32, h - 32, o.rota === i ? '#2a2430' : '#e8e0cc', 2, 3); if (o.rota === i) { for (const [dx, dy, d] of [[-70, 60, 24], [-20, 90, 34], [40, 70, 22], [90, 100, 30], [130, 64, 18], [10, 130, 20]]) forma(g, [[x + 60 + dx, 760 + dy], [x + 60 + dx + d, 750 + dy], [x + 60 + dx + d * 0.7, 772 + dy]], '#cfe8f4', 3); forma(g, [[x + 16, y + 16], [x + 90, y + 16], [x + 50, y + 70], [x + 16, y + 110]], '#cfe8f4', 3); forma(g, [[x + w - 16, y + h - 16], [x + w - 80, y + h - 16], [x + w - 50, y + h - 60], [x + w - 16, y + h - 90]], '#cfe8f4', 3); }
        if (i === o.fotos) { g.save(); g.beginPath(); g.rect(x + 16, y + 16, w - 32, h - 32); g.clip(); personaje(g, {color: '#8a5ab0', pelo: 'mono', peloColor: '#e8e8ec', gafas: '#5a3a2a'}, {x: x + 90, y: y + h + 38, s: 1, facing: 1, pose: o.foto_pose || 'quieto', e: o.foto_cara || 'miedo', objeto: o.foto_objeto, t: c.t, sombra: false}); g.restore(); }
      }
      if (o.escalones) { const n = o.escalones, a = Math.min(48, 640 / n), l = Math.min(66, 860 / n); for (let i = n - 1; i >= 0; i--) mueble(g, 1050 + i * l, 860 - (i + 1) * a, l * (n - i) + 400, a * (i + 1), i % 2 ? '#a8744a' : '#b88454', 2); linea(g, [[1050, 700], [1050 + n * l, 700 - n * a]], 16, INK); linea(g, [[1050, 700], [1050 + n * l, 700 - n * a]], 9, '#8a5a34'); }
      if (o.fotos === undefined) PZ.cuadro(g, c, 420, 250, 200, 150, '#7aa8d8'); PZ.colgante(g, c, 960, -60);
      if (o.sofa) { const [a, b, ta, tb] = o.sofa; PZ.sofa(g, c, a + (b - a) * Math.max(0, Math.min(1, (c.te - ta) / (tb - ta))), 850, 460, '#4a7ac0'); }
    },
    marcas: {centro: [1180, 950, 1, -1], puerta: [640, 930, 1, 1], lado: [1290, 930, 1, -1], izquierda: [330, 900, 0.95, 1], derecha: [1560, 900, 0.95, -1], suelo: [640, 940, 1, 1, true], suelo2: [1230, 940, 1, -1, true], pie: [900, 950, 1, 1], foto: [780, 950, 1, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, puerta: {x: 940, y: 600, z: 1.4}, fotos: {x: 900, y: 420, z: 1.35}, foto1: {x: 430, y: 430, z: 1.8, fijo: true, ey: 0.6}, foto2: {x: 700, y: 430, z: 1.8, fijo: true, ey: 0.6}, foto3: {x: 970, y: 430, z: 1.8, fijo: true, ey: 0.6}, foto4: {x: 1240, y: 430, z: 1.8, fijo: true, ey: 0.6}, foto5: {x: 1510, y: 430, z: 1.8, fijo: true, ey: 0.6}, final: {x: 1440, y: 640, z: 0.92, fijo: true, ey: 0.41}, primeras: {x: 600, y: 640, z: 0.92, fijo: true, ey: 0.41}, escalera: {x: 1230, y: 640, z: 0.77, fijo: true}},
  },
  // la foto de familia de la escalera, llenando el encuadre: los personajes van DENTRO del marco (marcas padre, madre, hijo, yo)
  retrato: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#d9cba8', '#a87a52', {papel: true}); caja(g, 620, 170, 680, 620, '#bfe0f0', 0); ovalo(g, 1130, 300, 60, 60, '#ffe08a', 0); g.fillStyle = '#9ccf7a'; g.beginPath(); g.ellipse(960, 800, 520, 190, 0, 0, Math.PI * 2); g.fill(); },
    delante(g, c) { g.fillStyle = '#d9cba8'; g.fillRect(0, 770, 1920, 560); g.fillRect(0, 0, 610, 1300); g.fillRect(1310, 0, 610, 1300); for (const [x, y, w, h] of [[580, 130, 760, 50], [580, 770, 760, 50], [580, 130, 50, 690], [1290, 130, 50, 690]]) caja(g, x, y, w, h, '#c8862e', 4); linea(g, [[620, 176], [1300, 176]], 5, '#f4c86a'); },
    marcas: {bebe: [965, 1010, 1.3, -1], padre: [800, 830, 1.35, 1], madre: [1150, 850, 1.3, -1], hijo: [1090, 960, 1.3, -1], yo: [930, 990, 1.3, 1]},
    camaras: {foto: {x: 960, y: 640, z: 0.78, fijo: true}, cerca: {x: 875, y: 610, z: 1.1, fijo: true}},
  },
  dormitorio: {
    interior: true, cristal: [1260, 180, 380, 320],
    fondo(g, c) { cuarto(g, c, (c.e || {}).pared || '#b8c8e0', '#c89a6a', {papel: true}); PZ.ventana(g, c, 1260, 180, 380, 320, {cortina: '#e8a0a8'}); PZ.cuadro(g, c, 420, 200, 200, 150, '#e89a6a'); PZ.estanteria(g, c, 1720, 760, 200, 470); PZ.cama(g, c, 240, 860, {w: 560}); PZ.mesita(g, c, 150, 860); PZ.lampara(g, c, 150, 720); PZ.alfombra(g, c, 1050, 930, 560); PZ.puerta(g, c, -150, 760); },
    delante(g, c) { if (!(c.e || {}).cuna) return; for (const x of [980, 1330]) caja(g, x - 9, 640, 18, 290, '#c89a5a', 5); for (const y of [690, 890]) caja(g, 975, y, 360, 16, '#c89a5a', 5); for (let x = 1022; x < 1320; x += 43) linea(g, [[x, 706], [x, 890]], 7, '#c89a5a'); },
    marcas: {cama: [520, 870, 1, 1, true], pie: [980, 930, 1, -1], puerta: [60, 900, 0.95, 1], ventana: [1400, 860, 0.9, -1], cuna: [1140, 890, 1, -1, true], lado: [820, 940, 1, 1], tumbado: [560, 740, 1, -1], encima: [640, 716, 1, -1, true], debajo: [900, 990, 1, -1, true], final: [840, 860, 1, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, ventana: {x: 1260, y: 600, z: 1.45}},
  },
  salon: {
    interior: true, cristal: [140, 170, 360, 340],
    fondo(g, c) { cuarto(g, c, '#e8d6b8', '#a87a52'); PZ.ventana(g, c, 140, 170, 360, 340, {cortina: '#5a8a8a'}); PZ.cuadro(g, c, 760, 170, 260, 180, '#7aa8d8'); PZ.planta(g, c, 1840, 780); PZ.estanteria(g, c, 1560, 760, 200, 420, '#8a6040'); PZ.alfombra(g, c, 960, 960, 900, '#c86a4a'); PZ.sofa(g, c, 640, 860, 560, '#4a7ab0'); PZ.lampara(g, c, 1330, 780); PZ.puerta(g, c, -230, 760, {col: '#8a6040'}); },
    delante(g, c) { PZ.tele(g, c, 1700, 1180); },
    marcas: {sofa: [780, 870, 1, 1, true], sofa2: [1050, 870, 1, -1, true], tele: [1460, 930, 1, -1], centro: [1180, 950, 1.02, -1], puerta: [0, 890, 0.95, 1], ventana: [300, 880, 0.95, 1], lado: [1300, 950, 1.02, -1], suelo: [560, 960, 1, 1, true]},
    camaras: {general: {x: 960, y: 560, z: 1}, sofa: {x: 900, y: 640, z: 1.5}, familia: {x: 910, y: 640, z: 0.72, fijo: true}, cristal: {x: 530, y: 620, z: 0.84, fijo: true}, tele: {x: 1400, y: 640, z: 1.35}},
  },
  cocina: {
    interior: true, cristal: [760, 160, 300, 230],
    fondo(g, c) { cuarto(g, c, '#f4e8c8', '#d8d0c4', {azulejo: true, baldosa: true}); PZ.ventana(g, c, 760, 160, 300, 230, {marco: '#ffffff'}); PZ.encimera(g, c, 200, 780, 600); PZ.fogon(g, c, 1100, 780); PZ.encimera(g, c, 1100, 780, 300); PZ.nevera(g, c, 1440, 780); PZ.colgante(g, c, 960, 120); PZ.puerta(g, c, 1700, 760, {col: '#ffffff'}); if ((c.e || {}).mesa === 'no') return; PZ.silla(g, c, 680, 960, '#c0864a', 1); PZ.silla(g, c, 1240, 960, '#c0864a', -1); },
    delante(g, c) { if ((c.e || {}).mesa !== 'no') PZ.mesa(g, c, 960, 990, 420, '#b07a4a', 150); },
    marcas: {silla1: [740, 960, 1, 1, true], silla2: [1180, 960, 1, -1, true], encimera: [420, 860, 0.95, 1], puerta: [1780, 880, 0.95, -1], suelo: [860, 1010, 1, 1]},
    camaras: {general: {x: 960, y: 560, z: 1}, mesa: {x: 960, y: 640, z: 1.5}, cristal: {x: 960, y: 670, z: 0.9, fijo: true, ey: 0.35}},
  },
  calle: {
    interior: false,
    fondo(g, c) { cielo(g, c, -400, -400, 2720, 1200); skyline(g, c, -400, 2320, 560, 300, esNoche(c.hora) ? '#2a2c50' : '#9ab0cc', 3); PZ.edificio(g, c, -300, 740, 560, 700, '#d8a07a'); PZ.edificio(g, c, 300, 740, 520, 620, '#8aa8c8', {tienda: true}); PZ.escaparate(g, c, 330, 740, 460, '#d9533a', 'BAKERY'); PZ.edificio(g, c, 860, 740, 560, 760, '#c8b88a'); PZ.edificio(g, c, 1460, 740, 600, 660, '#a8c09a', {tienda: true}); PZ.escaparate(g, c, 1500, 740, 500, '#3f7fc4', 'MARKET'); g.fillStyle = '#c8c4bc'; g.fillRect(-400, 740, 2720, 300); linea(g, [[-400, 740], [2320, 740]], 5, INK); g.strokeStyle = '#b0aca4'; g.lineWidth = 3; for (let x = -400; x < 2320; x += 120) { g.beginPath(); g.moveTo(x, 740); g.lineTo(x - 60, 1040); g.stroke(); } caja(g, -400, 1030, 2720, 26, '#9a968e', 0); g.fillStyle = '#4a4c56'; g.fillRect(-400, 1056, 2720, 400); g.fillStyle = '#f4f0e6'; for (let x = -400; x < 2320; x += 220) g.fillRect(x + ((c.t * 0) % 220), 1150, 120, 14); PZ.farola(g, c, 1240, 900); PZ.parada(g, c, 1460, 900); PZ.arbol(g, c, 140, 880, 0.9); if ((c.e || {}).coche) { g.save(); g.translate(c.e.coche[0], c.e.coche[1]); g.scale(1.45, 1.45); PZ.coche(g, c, 0, 0, '#3f7fc4', 1, true); g.restore(); } },
    marcas: {acera: [760, 950, 1, 1], parada: [1640, 930, 1, -1], escaparate: [560, 900, 0.95, 1], paso: [1040, 1000, 1.05, 1], lejos: [300, 840, 0.8, 1]},
    camaras: {general: {x: 960, y: 560, z: 1}, acera: {x: 860, y: 640, z: 1.5}, alta: {x: 960, y: 500, z: 0.94}},
  },
  hospital: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#cfe6e0', '#e4e6ea', {baldosa: true}); PZ.ventana(g, c, 1340, 170, 340, 300, {marco: '#ffffff'}); PZ.fluor(g, c, 700, 40); PZ.fluor(g, c, 1300, 40); PZ.cortina(g, c, -100, 760, 300); PZ.monitor(g, c, 330, 760); PZ.camaHosp(g, c, 440, 880, 560); PZ.silla(g, c, 1180, 920, '#6a9ab0', -1); PZ.puerta(g, c, 1700, 760, {col: '#d8e4ec', w: 200}); PZ.planta(g, c, 1120, 760, 0.8); },
    marcas: {cama: [600, 860, 1, 1, true], silla: [1150, 920, 1, -1, true], pie: [1300, 950, 1.02, -1], puerta: [1790, 900, 0.95, -1], ventana: [1500, 860, 0.92, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, cama: {x: 800, y: 640, z: 1.45}, puerta: {x: 1600, y: 620, z: 1.4}},
  },
  cafeteria: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#e8c8a0', '#8a5a3a', {papel: true}); PZ.ventana(g, c, 80, 160, 520, 380, {marco: '#3a3a44', ciudad: true}); PZ.pizarraMenu(g, c, 1220, 150); PZ.colgante(g, c, 500, 100); PZ.colgante(g, c, 1100, 100); PZ.cafetera(g, c, 1580, 590); PZ.barra(g, c, 1300, 780, 620); for (const x of [1420, 1560, 1700]) PZ.taburete(g, c, x, 860); PZ.planta(g, c, 900, 780, 0.9); PZ.silla(g, c, 260, 950, '#3a3a44', 1); PZ.silla(g, c, 700, 950, '#3a3a44', -1); },
    delante(g, c) { PZ.mesaRed(g, c, 480, 1000, 130); ovalo(g, 440, 856, 18, 8, '#f6efe2', 3); ovalo(g, 530, 856, 18, 8, '#f6efe2', 3); },
    marcas: {mesa1: [330, 950, 1, 1, true], mesa2: [640, 950, 1, -1, true], sola: [1120, 960, 1, -1], barra: [1520, 880, 0.95, -1], camarero: [1650, 720, 0.85, -1], puerta: [1840, 900, 0.95, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, mesa: {x: 500, y: 640, z: 1.55}, barra: {x: 1480, y: 600, z: 1.4}},
  },
  oficina: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#d8dce4', '#8a8c96', {baldosa: true}); PZ.ventana(g, c, 120, 150, 640, 380, {marco: '#5a5c66'}); PZ.fluor(g, c, 700, 40); PZ.fluor(g, c, 1300, 40); caja(g, 1180, 200, 500, 560, '#c8d8e8', 4); linea(g, [[1430, 200], [1430, 760]], 6, INK); PZ.puerta(g, c, 1760, 760, {col: '#8a6040'}); PZ.planta(g, c, 860, 780); PZ.estanteria(g, c, 1220, 760, 170, 300, '#6a6c76'); PZ.silla(g, c, 420, 940, '#3a3a44', 1); },
    delante(g, c) { PZ.escritorio(g, c, 560, 1000, 460); PZ.escritorio(g, c, 1420, 960, 400, false); caja(g, 1340, 760, 70, 40, '#f6efe2', 4, 3); },
    marcas: {mesa: [500, 940, 1, 1, true], despacho: [1500, 900, 0.95, -1], pasillo: [1000, 960, 1, 1], entrada: [1840, 900, 0.95, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, mesa: {x: 600, y: 620, z: 1.5}, despacho: {x: 1420, y: 600, z: 1.45}},
  },
  puente: {
    interior: false,
    fondo(g, c) { cielo(g, c, -400, -400, 2720, 1100); skyline(g, c, -400, 2320, 620, 360, esNoche(c.hora) ? '#262a4c' : '#8aa0c0', 7); const agua = esNoche(c.hora) ? '#1a2a4a' : '#5a9ac8'; g.fillStyle = agua; g.fillRect(-400, 620, 2720, 400); g.strokeStyle = 'rgba(255,255,255,.3)'; g.lineWidth = 4; for (let i = 0; i < 24; i++) { const x = azar(i) * 2400 - 300 + Math.sin(c.t + i) * 10, y = 650 + azar(i + 4) * 160; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 60, y); g.stroke(); } linea(g, [[-400, 620], [2320, 620]], 4, INK); g.fillStyle = '#9a9aa4'; g.fillRect(-400, 820, 2720, 300); linea(g, [[-400, 820], [2320, 820]], 5, INK); PZ.valla(g, c, -400, 2320, 820, 150, '#4a5a6a'); PZ.farola(g, c, 380, 940, 620); PZ.farola(g, c, 1500, 940, 620); },
    marcas: {farola: [560, 960, 1, 1], acera: [1200, 980, 1.02, -1], centro: [900, 960, 1, 1], lejos: [1700, 880, 0.85, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, lejos: {x: 960, y: 500, z: 0.94}, aerea: {x: 960, y: 520, z: 1.08}},
  },
  pasillo: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#e8e2c8', '#c8b898', {baldosa: true}); PZ.fluor(g, c, 500, 40); PZ.fluor(g, c, 1400, 40); PZ.taquilla(g, c, 80, 760, 6, '#4a7ac0'); PZ.cuadroPizarra(g, c, 820, 230, 300, 200, ['NOTICE', '- exams']); PZ.taquilla(g, c, 1230, 760, 7, '#c8504a'); },
    marcas: {centro: [960, 950, 1, 1], taquilla: [500, 900, 0.95, 1], taquilla2: [1500, 900, 0.95, -1], fondo: [1100, 820, 0.8, -1], lejos: [1700, 830, 0.78, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, taquilla: {x: 600, y: 600, z: 1.45}, fondo: {x: 1200, y: 560, z: 1.3}},
  },
  interrogatorio: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#8a9098', '#5a5c66', {baldosa: true}); PZ.espejo(g, c, 1120, 170, 640, 360); PZ.puerta(g, c, 120, 760, {col: '#6a6c76'}); PZ.colgante(g, c, 960, 160); PZ.silla(g, c, 680, 960, '#4a4c56', 1); PZ.silla(g, c, 1240, 960, '#4a4c56', -1); },
    delante(g, c) { PZ.mesa(g, c, 960, 1000, 460, '#7a7c86', 150); },
    marcas: {silla: [740, 960, 1, 1, true], frente: [1180, 960, 1, -1, true], espejo: [1500, 880, 0.92, -1], puerta: [220, 900, 0.95, 1]},
    camaras: {general: {x: 960, y: 560, z: 1}, espejo: {x: 1380, y: 560, z: 1.35}, mesa: {x: 960, y: 640, z: 1.5}},
  },
  azotea: {
    interior: false,
    fondo(g, c) { cielo(g, c, -400, -400, 2720, 1200); skyline(g, c, -400, 2320, 720, 420, esNoche(c.hora) ? '#22264a' : '#8aa0c0', 5); g.fillStyle = '#a8a49c'; g.fillRect(-400, 760, 2720, 600); linea(g, [[-400, 760], [2320, 760]], 5, INK); caja(g, -400, 720, 2720, 50, '#c8c4bc', 0); PZ.valla(g, c, -400, 2320, 730, 110, '#5a5c66'); mueble(g, 1500, 440, 300, 320, '#8a8c96', 6); caja(g, 1560, 520, 180, 240, '#5a5c66', 4); mueble(g, 120, 480, 260, 280, '#c8b8a0', 60); PZ.sofa(g, c, 520, 900, 360, '#8a6a4a'); },
    marcas: {borde: [1000, 900, 1, 1], sofa: [680, 900, 1, 1, true], puerta: [1640, 880, 0.95, -1], centro: [1200, 960, 1.02, -1], deposito: [300, 880, 0.95, 1]},
    camaras: {general: {x: 960, y: 560, z: 1}, borde: {x: 1000, y: 560, z: 1.4}, alta: {x: 960, y: 500, z: 0.94}},
  },
  sotano: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#7a6e64', '#5a524a'); g.strokeStyle = '#6a5e54'; g.lineWidth = 3; for (let y = -400; y < 740; y += 60) for (let x = -400 + (y / 60 % 2) * 60; x < 2320; x += 120) g.strokeRect(x, y, 120, 60); linea(g, [[-400, 120], [2320, 120]], 26, INK); linea(g, [[-400, 120], [2320, 120]], 18, '#9a8a6a'); PZ.colgante(g, c, 900, 60); PZ.escalera(g, c, 1400, 760, 8); PZ.caldera(g, c, 120, 760); PZ.caja(g, c, 520, 860, 160, 130); PZ.caja(g, c, 600, 730, 120, 100, '#b88a4a'); PZ.caja(g, c, 1120, 820, 140, 110); },
    marcas: {centro: [900, 950, 1, 1], cajas: [760, 920, 0.98, 1], caldera: [380, 900, 0.95, 1], escalera: [1500, 900, 0.95, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, escalera: {x: 1500, y: 560, z: 1.35}, cajas: {x: 700, y: 640, z: 1.45}},
  },
  metro: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#e8e2d4', '#b8b4aa', {azulejo: true, baldosa: true, fy: 700}); PZ.fluor(g, c, 500, 40); PZ.fluor(g, c, 1400, 40); caja(g, 700, 190, 520, 90, '#2a4a8a', 8); g.fillStyle = '#fff'; g.font = '700 54px Fredoka'; g.textAlign = 'center'; g.fillText('CENTRAL', 960, 254); g.textAlign = 'left'; g.fillStyle = '#3a3a44'; g.fillRect(-400, 980, 2720, 400); g.fillStyle = '#f4c233'; g.fillRect(-400, 960, 2720, 22); linea(g, [[-400, 960], [2320, 960]], 4, INK); PZ.banco(g, c, 420, 820); PZ.banco(g, c, 1400, 820); caja(g, 900, 300, 60, 400, '#c8c4bc', 2); },
    marcas: {borde: [960, 940, 1, 1], banco: [380, 820, 0.92, 1, true], banco2: [1440, 820, 0.92, -1, true], columna: [1050, 880, 0.95, -1], lejos: [1750, 820, 0.8, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, anden: {x: 1000, y: 600, z: 1.4}, vias: {x: 960, y: 640, z: 1.2}},
  },
  biblioteca: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#c8b08a', '#8a6040'); for (let x = -200; x < 2100; x += 290) PZ.estanteria(g, c, x, 760, 270, 620, '#7a5030'); PZ.colgante(g, c, 700, 140); PZ.colgante(g, c, 1300, 140); PZ.silla(g, c, 700, 960, '#7a5030', 1); PZ.silla(g, c, 1240, 960, '#7a5030', -1); },
    delante(g, c) { PZ.mesa(g, c, 960, 1000, 480, '#9a6a40', 150); PZ.lampara(g, c, 1080, 850, {col: '#5aa86a'}); },
    marcas: {mesa: [760, 960, 1, 1, true], mesa2: [1180, 960, 1, -1, true], frente: [1500, 940, 1, -1], estante: [300, 900, 0.95, 1], pasillo: [1700, 880, 0.9, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, mesa: {x: 960, y: 640, z: 1.5}, pasillo: {x: 1500, y: 560, z: 1.3}},
  },
  tienda: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#f2ece0', '#d8d4cc', {baldosa: true}); PZ.fluor(g, c, 600, 40); PZ.fluor(g, c, 1300, 40); for (let x = -100; x < 1100; x += 300) PZ.estanteria(g, c, x, 760, 280, 480, '#d8dce4'); PZ.ventana(g, c, 1380, 170, 420, 320, {marco: '#5a5c66'}); PZ.puerta(g, c, 1850, 760, {col: '#9ac8d8'}); },
    delante(g, c) { PZ.barra(g, c, 1200, 1000, 460, '#c85a4a'); caja(g, 1300, 720, 120, 80, '#2a2c34', 6); },
    marcas: {caja: [1430, 900, 0.95, -1], cliente: [1080, 960, 1, 1], cola: [880, 960, 1, 1], pasillo: [500, 920, 0.97, 1], estante: [250, 900, 0.95, 1], entrada: [1880, 900, 0.95, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, caja: {x: 1250, y: 600, z: 1.45}, pasillo: {x: 500, y: 600, z: 1.4}},
  },
  aeropuerto: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#dfe4ec', '#c8ccd4', {baldosa: true}); PZ.ventana(g, c, -200, 90, 1500, 560, {marco: '#5a5c66', ciudad: false}); g.save(); g.beginPath(); g.rect(-200, 90, 1500, 560); g.clip(); g.fillStyle = '#7a7c86'; g.fillRect(-200, 560, 1500, 90); forma(g, [[200, 520], [700, 500], [780, 480], [820, 500], [800, 540], [200, 560]], '#f4f6fa', 4); forma(g, [[420, 520], [560, 420], [610, 420], [560, 530]], '#d8dce4', 4); g.restore(); caja(g, 1420, 140, 420, 260, '#1c1c24', 8); g.fillStyle = '#f4c233'; g.font = '700 30px Fredoka'; ['LONDON   ON TIME', 'PARIS    DELAYED', 'TOKYO    BOARDING'].forEach((s, i) => g.fillText(s, 1450, 200 + i * 60)); for (let x = 200; x < 1300; x += 130) { caja(g, x, 790, 110, 70, '#3a6a9a', 10); caja(g, x + 40, 860, 20, 60, '#5a5c66', 3, 3); } },
    marcas: {asiento: [420, 860, 0.95, 1, true], asiento2: [810, 860, 0.95, -1, true], cristal: [1100, 950, 1, 1], panel: [1600, 940, 1, -1], maleta: [1350, 960, 1, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, pista: {x: 600, y: 480, z: 1.25}, panel: {x: 1560, y: 520, z: 1.4}},
  },
  parque: {
    interior: false,
    fondo(g, c) { cielo(g, c, -400, -400, 2720, 1200); skyline(g, c, -400, 2320, 600, 260, esNoche(c.hora) ? '#262a4c' : '#a0b4cc', 11); g.fillStyle = esNoche(c.hora) ? '#2f5a3a' : '#7ac06a'; g.fillRect(-400, 600, 2720, 800); linea(g, [[-400, 600], [2320, 600]], 4, INK); forma(g, [[700, 600], [1100, 600], [1800, 1400], [200, 1400]], '#e8d0a0', 4); for (const [x, s] of [[120, 1.1], [1500, 1], [1880, 0.8], [400, 0.7]]) PZ.arbol(g, c, x, 640 + s * 140, s, esNoche(c.hora) ? '#3a7a4a' : '#5aa060'); ovalo(g, 1640, 930, 150, 36, '#c8ccd4'); ovalo(g, 1640, 920, 120, 24, '#7ab8e8', 3); linea(g, [[1640, 920], [1640, 820]], 10, INK); PZ.banco(g, c, 520, 860); PZ.farola(g, c, 1240, 860); },
    marcas: {banco: [460, 860, 0.95, 1, true], banco2: [600, 860, 0.95, -1, true], camino: [960, 960, 1.02, 1], arbol: [220, 920, 1, 1], fuente: [1480, 960, 1, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, camino: {x: 960, y: 620, z: 1.35}, alta: {x: 960, y: 500, z: 0.94}},
  },
  fiesta: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#3a2a5a', '#2a2040', {fy: 720}); for (let i = 0; i < 6; i++) { g.save(); g.globalCompositeOperation = 'lighter'; const a = Math.sin(c.t * 1.4 + i) * 0.5; g.fillStyle = alfa(['#ff3ab0', '#3ae0ff', '#ffe23a'][i % 3], 0.16); camino(g, [[300 + i * 280, -20], [300 + i * 280 + 30, -20], [300 + i * 280 + Math.sin(a) * 600 + 200, 1100], [300 + i * 280 + Math.sin(a) * 600 - 200, 1100]]); g.fill(); g.restore(); } for (let x = 0; x < 9; x++) for (let y = 0; y < 3; y++) caja(g, 560 + x * 90, 860 + y * 60, 90, 60, alfa(['#ff3ab0', '#3ae0ff', '#ffe23a', '#8a5aff'][(x + y + Math.floor(c.t * 3)) % 4], 0.5), 0, 2); mueble(g, 1400, 520, 400, 200, '#1c1c24', 8); caja(g, 1460, 470, 120, 50, '#3a3a44', 6, 3); caja(g, 1620, 470, 120, 50, '#3a3a44', 6, 3); for (let i = 0; i < 12; i++) { const x = 200 + i * 140; linea(g, [[x, 60], [x + 70, 90]], 4, ['#ff3ab0', '#3ae0ff', '#ffe23a'][i % 3]); } },
    marcas: {pista: [900, 960, 1, 1], pista2: [1120, 960, 1, -1], pista3: [700, 940, 0.98, 1], dj: [1600, 760, 0.9, -1], barra: [300, 900, 0.95, 1]},
    camaras: {general: {x: 960, y: 560, z: 1}, dj: {x: 1580, y: 520, z: 1.4}, pista: {x: 960, y: 640, z: 1.35}},
  },
  callejon: {
    interior: false,
    fondo(g, c) { cielo(g, c, -400, -400, 2720, 900); PZ.edificio(g, c, -400, 800, 900, 1200, '#8a6a5a'); PZ.edificio(g, c, 1420, 800, 900, 1200, '#6a6a7a'); forma(g, [[500, 800], [500, 200], [1420, 300], [1420, 800]], '#5a5050', 4); g.fillStyle = '#5a5a62'; g.fillRect(-400, 800, 2720, 600); linea(g, [[-400, 800], [2320, 800]], 5, INK); mueble(g, 600, 640, 320, 200, '#3a7a4a', 6); PZ.caja(g, c, 1220, 900, 150, 120); PZ.caja(g, c, 1280, 780, 110, 90, '#b88a4a'); PZ.farola(g, c, 1080, 860, 520); linea(g, [[540, 300], [540, 800]], 10, '#3a3a44'); },
    marcas: {centro: [960, 960, 1, 1], contenedor: [760, 900, 0.95, 1], cajas: [1180, 940, 1, -1], fondo: [1000, 830, 0.8, -1], pared: [300, 940, 1, 1]},
    camaras: {general: {x: 960, y: 560, z: 1}, alta: {x: 960, y: 500, z: 0.94}, fondo: {x: 980, y: 560, z: 1.35}},
  },
  coche: {
    interior: true,
    fondo(g, c) { cielo(g, c, -400, -400, 2720, 900); skyline(g, c, -400 - (c.t * 220 % 600), 2900, 560, 300, esNoche(c.hora) ? '#262a4c' : '#9ab0cc', 13); g.fillStyle = '#4a4c56'; g.fillRect(-400, 560, 2720, 300); for (let i = 0; i < 6; i++) { const x = (i * 420 - c.t * 900) % 2520 + 2120; caja(g, x - 2520, 680, 180, 14, '#f4f0e6', 0, 0); }
      forma(g, [[-400, 160], [2320, 160], [2320, -400], [-400, -400]], '#2a2a30', 0); forma(g, [[-400, 160], [2320, 160]], null, 6); g.fillStyle = '#3a3a44'; g.fillRect(-400, 640, 2720, 800); forma(g, [[-400, 180], [140, 180], [240, 620], [-400, 620]], '#3a3a44', 5); forma(g, [[1780, 180], [2320, 180], [2320, 620], [1680, 620]], '#3a3a44', 5); mueble(g, 260, 700, 560, 400, '#5a3a30', 60); mueble(g, 1100, 700, 560, 400, '#5a3a30', 60); mueble(g, 340, 420, 400, 300, '#6a4a3e', 60); mueble(g, 1180, 420, 400, 300, '#6a4a3e', 60); },
    delante(g, c) { forma(g, [[-400, 1000], [2320, 1000], [2320, 1400], [-400, 1400]], '#2a2a30', 5); ovalo(g, 560, 900, 160, 160, null, 0); g.lineWidth = 26; g.strokeStyle = INK; g.beginPath(); g.arc(560, 960, 150, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); },
    marcas: {conductor: [540, 960, 1.05, 1, true], copiloto: [1380, 960, 1.05, -1, true]},
    camaras: {general: {x: 960, y: 600, z: 1}, conductor: {x: 620, y: 600, z: 1.5}, carretera: {x: 960, y: 420, z: 1.2}},
  },
  ascensor: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#c8b898', '#8a8c96', {baldosa: true}); caja(g, -100, 0, 2120, 30, '#f6fbff', 0, 4); glow(g, 960, 40, 700, '#fff6e0', 0.3); for (let x = 0; x < 1920; x += 240) linea(g, [[x, 40], [x, 740]], 4, tono('#c8b898', -0.15)); caja(g, 260, 300, 400, 6, '#a8a49c', 0, 3); PZ.ascensorPuertas(g, c, 740, 760); caja(g, 1340, 360, 90, 200, '#b8bcc4', 8); for (let i = 0; i < 4; i++) ovalo(g, 1385, 390 + i * 44, 14, 14, i === 1 ? '#ffb347' : '#f4f6fa', 3); caja(g, 860, 230, 200, 60, '#1c1c24', 6); g.fillStyle = '#ff6a3a'; g.font = '700 40px Fredoka'; g.textAlign = 'center'; g.fillText(String(3 + Math.floor(c.t * 0.5) % 9), 960, 274); g.textAlign = 'left'; },
    marcas: {centro: [960, 960, 1.05, 1], fondo: [700, 880, 0.92, 1], botones: [1300, 920, 1, -1], esquina: [400, 940, 1, 1]},
    camaras: {general: {x: 960, y: 560, z: 1}, techo: {x: 960, y: 520, z: 0.96}, botones: {x: 1260, y: 580, z: 1.45}},
  },
  laboratorio: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#e4ecf2', '#c8ccd4', {baldosa: true}); PZ.fluor(g, c, 600, 40); PZ.fluor(g, c, 1300, 40); PZ.cuadroPizarra(g, c, 160, 200, 440, 280, ['E = ?', 'x + 2y']); caja(g, 1220, 180, 560, 330, '#1c1c24', 10); g.fillStyle = '#3ac8b4'; g.fillRect(1240, 200, 520, 290); g.strokeStyle = '#ffffff'; g.lineWidth = 4; g.beginPath(); for (let i = 0; i < 40; i++) g.lineTo(1260 + i * 12, 360 + Math.sin(i * 0.5 + c.t * 2) * 60); g.stroke(); PZ.estanteria(g, c, 760, 760, 240, 420, '#d8dce4'); PZ.taburete(g, c, 560, 960); },
    delante(g, c) { PZ.mesa(g, c, 1000, 1010, 640, '#3a4a5a', 150); for (const [x, col] of [[820, '#5af08a'], [900, '#ff6a9a'], [1150, '#5ac8ff']]) { forma(g, [[x - 18, 860], [x + 18, 860], [x + 34, 830], [x + 8, 790], [x + 8, 740], [x - 8, 740], [x - 8, 790], [x - 34, 830]], '#eef6ff', 3.5); forma(g, [[x - 26, 846], [x + 26, 846], [x + 34, 830], [x + 20, 810], [x - 20, 810], [x - 34, 830]], col, 0); } },
    marcas: {mesa: [1000, 900, 0.95, 1], delante: [700, 960, 1, 1], pantalla: [1500, 900, 0.95, -1], pizarra: [380, 900, 0.95, 1], taburete: [560, 960, 1, 1, true]},
    camaras: {general: {x: 960, y: 560, z: 1}, mesa: {x: 1000, y: 620, z: 1.45}, pantalla: {x: 1460, y: 500, z: 1.4}},
  },
  campamento: {
    interior: false,
    fondo(g, c) { cielo(g, c, -400, -400, 2720, 1100); for (const [x, h, col] of [[-300, 300, '#4a5a7a'], [600, 380, '#5a6a8a'], [1400, 320, '#4a5a7a']]) forma(g, [[x, 640], [x + 500, 640 - h], [x + 1000, 640]], esNoche(c.hora) ? tono(col, -0.4) : col, 4); g.fillStyle = esNoche(c.hora) ? '#2a4a30' : '#6aa05a'; g.fillRect(-400, 640, 2720, 800); linea(g, [[-400, 640], [2320, 640]], 4, INK); for (let i = 0; i < 14; i++) { const x = -300 + i * 180, s = 0.5 + azar(i) * 0.3; forma(g, [[x, 660], [x + 60 * s, 660 - 260 * s], [x + 120 * s, 660]], esNoche(c.hora) ? '#1f3a28' : '#3a7a4a', 3.5); } forma(g, [[1300, 860], [1530, 520], [1760, 860]], '#e8803a', 5, (g) => { g.fillStyle = 'rgba(0,0,0,.2)'; g.fillRect(1530, 500, 300, 400); }); forma(g, [[1490, 860], [1530, 640], [1570, 860]], '#3a2a20', 4); caja(g, 500, 880, 280, 50, '#7a5038', 20); caja(g, 1080, 900, 260, 50, '#7a5038', 20);
      const fx = 960, fy = 960; for (let i = 0; i < 4; i++) caja(g, fx - 70 + i * 30, fy - 20, 20, 30, '#6a4428', 4, 3); for (let i = 0; i < 3; i++) { const h = 90 + Math.sin(c.t * 9 + i * 2) * 18; forma(g, [[fx - 50 + i * 30, fy - 20], [fx - 30 + i * 30 + Math.sin(c.t * 7 + i) * 8, fy - 20 - h], [fx - 10 + i * 30, fy - 20]], i === 1 ? '#ffd23a' : '#ff7a2e', 3); } glow(g, fx, fy - 60, 520, '#ff9a3a', 0.45); },
    marcas: {tronco: [640, 900, 0.98, 1, true], tronco2: [1210, 920, 0.98, -1, true], tienda: [1500, 880, 0.95, -1], lejos: [300, 800, 0.8, 1]},
    camaras: {general: {x: 960, y: 560, z: 1}, fuego: {x: 960, y: 660, z: 1.45}, tienda: {x: 1480, y: 600, z: 1.4}},
  },
  clase: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#e8d8b0', '#b8895a'); PZ.cuadroPizarra(g, c, 520, 170, 880, 380, ['Today: history', 'page 42']); PZ.ventana(g, c, 1580, 180, 280, 300); PZ.fluor(g, c, 960, 30); mueble(g, 1080, 640, 280, 130, '#9a6a40', 6); PZ.puerta(g, c, 100, 760, {col: '#8a6040'}); },
    delante(g, c) { for (const x of [620, 1240]) { caja(g, x - 150, 830, 300, 20, '#d8b888', 5); caja(g, x - 120, 850, 20, 150, '#5a5c66', 3, 3); caja(g, x + 100, 850, 20, 150, '#5a5c66', 3, 3); } },
    marcas: {pizarra: [960, 880, 0.95, -1], profe: [1200, 880, 0.95, -1], pupitre: [560, 990, 1.02, 1, true], pupitre2: [1180, 990, 1.02, -1, true], fondo: [1600, 860, 0.9, -1], puerta: [190, 890, 0.95, 1]},
    camaras: {general: {x: 960, y: 560, z: 1}, pizarra: {x: 960, y: 480, z: 1.3}, pupitres: {x: 900, y: 660, z: 1.4}},
  },
  bano: {
    interior: true, cristal: [600, 200, 360, 300],
    fondo(g, c) { cuarto(g, c, '#cfe6f0', '#e8e8ec', {azulejo: true, baldosa: true}); PZ.espejo(g, c, 600, 200, 360, 300); mueble(g, 580, 600, 400, 160, '#f4f6fa', 10); ovalo(g, 780, 620, 120, 20, '#dfe4ec'); linea(g, [[780, 600], [780, 560], [820, 560]], 10, '#9aa4b0'); caja(g, 1260, 120, 500, 640, 'rgba(200,230,250,.4)', 6); linea(g, [[1500, 120], [1500, 300], [1560, 320]], 10, INK); PZ.puerta(g, c, 120, 760, {col: '#ffffff'}); PZ.colgante(g, c, 780, 0); },
    marcas: {lavabo: [780, 900, 1, 1], espejo: [700, 900, 1, 1], ducha: [1500, 880, 0.95, -1], puerta: [200, 900, 0.95, 1], centro: [1060, 950, 1.02, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, espejo: {x: 780, y: 640, z: 1.15, fijo: true, ey: 0.28}, ducha: {x: 1480, y: 560, z: 1.35}},
  },
  gimnasio: {
    interior: true,
    fondo(g, c) { cuarto(g, c, '#d8dce4', '#3a3a44', {baldosa: true}); PZ.espejo(g, c, 200, 150, 1500, 420); PZ.fluor(g, c, 600, 30); PZ.fluor(g, c, 1300, 30); for (const x of [380, 820]) { forma(g, [[x - 120, 900], [x + 140, 900], [x + 140, 860], [x - 100, 860]], '#2a2c34', 4); linea(g, [[x + 120, 860], [x + 90, 640]], 14, INK); caja(g, x + 40, 610, 110, 50, '#2a2c34', 8, 4); } caja(g, 1320, 820, 300, 30, '#c85a4a', 8, 4); for (let i = 0; i < 6; i++) caja(g, 1260 + i * 70, 720, 50, 30, '#3a3a44', 8, 3); },
    marcas: {cinta: [380, 860, 0.95, 1], cinta2: [820, 860, 0.95, 1], banco: [1460, 820, 0.95, -1, true], espejo: [1100, 920, 1, -1], centro: [1100, 960, 1.02, -1]},
    camaras: {general: {x: 960, y: 560, z: 1}, cinta: {x: 600, y: 580, z: 1.4}, pesas: {x: 1440, y: 600, z: 1.4}},
  },
  ciudad: {
    interior: false,
    fondo(g, c) { cielo(g, c, -400, -400, 2720, 1300); skyline(g, c, -400, 2320, 800, 420, esNoche(c.hora) ? '#2a2e54' : '#a8bcd8', 2); skyline(g, c, -400, 2320, 1000, 620, esNoche(c.hora) ? '#1a1c3a' : '#7a94b8', 9); g.fillStyle = esNoche(c.hora) ? '#14162c' : '#5a6a88'; g.fillRect(-400, 1000, 2720, 400); },
    marcas: {},
    camaras: {aerea: {x: 960, y: 540, z: 1}, ventana: {x: 960, y: 560, z: 1.3}},
  },
};
export default SITIOS;
