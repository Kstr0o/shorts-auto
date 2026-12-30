// Estilo plano (2D): personaje de cabeza blanca con contorno negro, ropa con sombra, pelo, barba y complementos.
// Espacio local: pies en y=0, arriba es -y, mira hacia +x. Mide unos 420 px con k=1.
// El guion es el mismo que el del motor 3D: reparto (color, pelo, peloColor, gabardina, corbata, gafas, barba, mochila,
// delantal, casco, k) y en cada escena pose, objeto, e (cara), mano, mira.
export const INK = '#232026';
const LW = 5;

// ---------- utilidades ----------
export const mez = (a, b, k) => a + (b - a) * k;
export const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
function hex(c) { const n = parseInt(c.slice(1), 16); return c.length === 4 ? [((n >> 8) & 15) * 17, ((n >> 4) & 15) * 17, (n & 15) * 17] : [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
export function tono(c, k) { const [r, g, b] = hex(c), o = k < 0 ? 0 : 255, a = Math.abs(k); return `rgb(${Math.round(mez(r, o, a))},${Math.round(mez(g, o, a))},${Math.round(mez(b, o, a))})`; }
export function alfa(c, a) { const [r, g, b] = hex(c); return `rgba(${r},${g},${b},${a})`; }
export function camino(g, pts, cerrar = true) { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); if (cerrar) g.closePath(); }
export function trazo(g, lw = LW) { g.lineJoin = 'round'; g.lineCap = 'round'; g.strokeStyle = INK; g.lineWidth = lw; g.stroke(); }
export function forma(g, pts, relleno, lw = LW, sombra) { camino(g, pts); if (relleno) { g.fillStyle = relleno; g.fill(); } if (sombra) { g.save(); g.clip(); sombra(g); g.restore(); camino(g, pts); } if (lw) trazo(g, lw); }
export function ovalo(g, x, y, rx, ry, relleno, lw = LW, rot = 0) { g.beginPath(); g.ellipse(x, y, rx, ry, rot, 0, Math.PI * 2); if (relleno) { g.fillStyle = relleno; g.fill(); } if (lw) trazo(g, lw); }
export function caja(g, x, y, w, h, relleno, r = 0, lw = LW) { g.beginPath(); g.roundRect(x, y, w, h, r); if (relleno) { g.fillStyle = relleno; g.fill(); } if (lw) trazo(g, lw); }
export function linea(g, pts, w, col) { g.strokeStyle = col; g.lineWidth = w; g.lineCap = 'round'; g.lineJoin = 'round'; camino(g, pts, false); g.stroke(); }
// tubo con contorno y un lado en sombra: brazos y piernas con volumen
function tubo(g, pts, w, col) { linea(g, pts, w + LW * 2, INK); linea(g, pts, w, tono(col, -0.22)); g.save(); g.translate(-w * 0.16, -w * 0.06); linea(g, pts, w * 0.62, col); g.restore(); }

// ---------- poses (puntos de cada articulacion) ----------
const B = { cab: [4, -212], hom: [0, -176], cad: [0, -100], cD: [10, -138], mD: [14, -100], cT: [-8, -138], mT: [-10, -100], rD: [6, -50], pD: [4, 0], rT: [-6, -50], pT: [-10, 0] };
const P = (o) => ({ ...B, ...o });
const FIJAS = {
  quieto: P({}),
  sentado: P({ cab: [6, -184], hom: [2, -148], cad: [0, -72], cD: [18, -112], mD: [44, -92], cT: [10, -112], mT: [34, -90], rD: [52, -74], pD: [54, 0], rT: [46, -72], pT: [46, 0] }),
  telefono: P({ cD: [20, -150], mD: [-4, -212] }),   // en la oreja, no delante de la cara
  movil: P({ cab: [8, -208], cD: [22, -134], mD: [40, -152] }),
  senalar: P({ cD: [40, -174], mD: [80, -178] }),
  arriba: P({ cD: [50, -196], mD: [74, -262], cT: [-48, -196], mT: [-70, -260] }),
  susto: P({ cab: [-4, -210], hom: [-4, -176], cD: [34, -196], mD: [66, -236], cT: [-38, -196], mT: [-72, -236], rD: [10, -50], pD: [14, 0], rT: [-12, -50], pT: [-20, 0] }),
  pensar: P({ cab: [6, -210], cD: [30, -150], mD: [36, -178], cT: [16, -132], mT: [8, -140] }),
  cruzado: P({ cD: [20, -144], mD: [-8, -150], cT: [14, -146], mT: [18, -154] }),
  caido: P({ cab: [12, -186], hom: [8, -150], cad: [0, -60], cD: [30, -110], mD: [50, -40], cT: [-20, -110], mT: [-36, -40], rD: [40, -40], pD: [70, 0], rT: [30, -30], pT: [56, 0] }),
  abrazo: P({ cD: [34, -150], mD: [52, -132], cT: [30, -150], mT: [48, -136] }),
  teclear: P({ cab: [8, -186], hom: [4, -148], cad: [0, -72], cD: [26, -112], mD: [56, -118], cT: [20, -112], mT: [50, -120], rD: [52, -74], pD: [54, 0], rT: [46, -72], pT: [46, 0] }),
  llevar: P({ cD: [24, -132], mD: [42, -146], cT: [20, -134], mT: [40, -148] }),
  saludar: P({ cD: [30, -196], mD: [40, -238] }),
};
export const POSES = ['quieto', 'sentado', 'telefono', 'movil', 'andar', 'correr', 'senalar', 'arriba', 'susto', 'pensar', 'cruzado', 'caido', 'abrazo', 'saludar', 'teclear', 'llevar'];
function rodilla(a, b, L, dir = 1) { const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.min(Math.hypot(dx, dy), L * 2 - 0.01), an = Math.atan2(dy, dx) - dir * Math.acos(cl(d / (2 * L), -1, 1)); return [a[0] + Math.cos(an) * L, a[1] + Math.sin(an) * L]; }
function paso(t, correr) {
  const f = t * (correr ? 11 : 6.4), zan = correr ? 44 : 24, alt = correr ? 30 : 12, bote = correr ? 7 : 3, inc = correr ? 14 : 3;
  const cy = -100 - Math.abs(Math.sin(f)) * bote, cad = [0, cy], hom = [inc, cy - 76], cab = [inc + 5, cy - 112];
  const pie = (ph) => [zan * Math.sin(ph), -alt * Math.max(0, Math.cos(ph))], pD = pie(f), pT = pie(f + Math.PI);
  const mano = (ph) => correr ? [inc + 26 * Math.sin(ph) + 8, cy - 44 - Math.cos(ph) * 12] : [inc * 0.5 - 18 * Math.sin(ph) + 4, cy - 2];
  const mD = mano(f + Math.PI), mT = mano(f);
  return { cab, hom, cad, rD: rodilla(cad, pD, 52), pD, rT: rodilla(cad, pT, 52), pT, mD, mT, cD: [mez(hom[0], mD[0], 0.5) - 6, mez(hom[1], mD[1], 0.5) + 6], cT: [mez(hom[0], mT[0], 0.5) - 6, mez(hom[1], mT[1], 0.5) + 6] };
}
export function pose(nombre, t, o = {}) {
  let p = nombre === 'andar' || nombre === 'correr' ? paso(t, nombre === 'correr') : { ...(FIJAS[nombre] || FIJAS.quieto) };
  if ((o.sentado || nombre === 'teclear') && nombre !== 'sentado' && nombre !== 'teclear' && nombre !== 'caido') { const s = FIJAS.sentado; p = { ...p, cab: [p.cab[0], s.cab[1]], hom: [p.hom[0], s.hom[1]], cad: s.cad, rD: s.rD, pD: s.pD, rT: s.rT, pT: s.pT, cD: [p.cD[0], p.cD[1] + 28], mD: [p.mD[0], p.mD[1] + 28], cT: [p.cT[0], p.cT[1] + 28], mT: [p.mT[0], p.mT[1] + 28] }; }
  const r = Math.sin(t * 2.1 + (o.semilla || 0)) * 1.6 * (o.nervios || 1), lado = Math.sin(t * 0.9 + (o.semilla || 0)) * 1.2;
  for (const k of ['cab', 'hom', 'cD', 'mD', 'cT', 'mT']) p[k] = [p[k][0] + lado * (k === 'cab' ? 1.2 : 0.5), p[k][1] + r];
  if (nombre === 'saludar') p.mD = [p.mD[0] + Math.sin(t * 9) * 14, p.mD[1]];
  if (nombre === 'teclear') { p.mD = [p.mD[0], p.mD[1] + Math.abs(Math.sin(t * 15)) * 6]; p.mT = [p.mT[0], p.mT[1] + Math.abs(Math.sin(t * 15 + 2)) * 6]; }
  if (nombre === 'susto') for (const k of ['mD', 'mT', 'cab']) p[k] = [p[k][0] + Math.sin(t * 40 + k.length) * 2, p[k][1]];
  return p;
}

// ---------- objetos en la mano ----------
export const OBJETOS = {
  movil: (g, t) => { caja(g, -9, -30, 20, 34, '#1d1d22', 4, 3.5); g.fillStyle = '#9fdcff'; g.fillRect(-6, -27, 14, 26); },
  telefono: (g) => { caja(g, -9, -30, 20, 34, '#f2f2f2', 4, 3.5); g.fillStyle = '#cfe8ff'; g.fillRect(-6, -27, 14, 24); },
  taza: (g) => { caja(g, -6, -28, 26, 30, '#f6efe2', 4, 3.5); g.beginPath(); g.arc(24, -14, 8, -1.4, 1.4); trazo(g, 3.5); },
  papel: (g) => { forma(g, [[-6, -46], [28, -50], [32, 4], [-2, 8]], '#fffaf0', 3.5); for (let i = 0; i < 4; i++) linea(g, [[2, -36 + i * 9], [22, -38 + i * 9]], 2, '#b8b0a0'); },
  carta: (g) => { forma(g, [[-8, -30], [34, -34], [36, 0], [-6, 4]], '#fff3dc', 3.5); linea(g, [[-8, -30], [14, -12], [34, -34]], 3, INK); },
  llave: (g) => { ovalo(g, 6, -10, 9, 9, '#f4c233', 3.5); linea(g, [[14, -10], [36, -10], [36, -2]], 4, '#f4c233'); },
  billetes: (g) => { for (let i = 0; i < 3; i++) forma(g, [[-10, -24 + i * 6], [32, -28 + i * 6], [34, -8 + i * 6], [-8, -4 + i * 6]], i % 2 ? '#62ad52' : '#7cc866', 3); },
  maleta: (g) => { caja(g, -30, 10, 70, 52, '#8a5a34', 8, 4); caja(g, -6, 0, 22, 12, null, 4, 4); },
  caja: (g) => { caja(g, -30, -40, 70, 56, '#c79a5a', 4, 4); linea(g, [[-30, -26], [40, -26]], 3, '#a07840'); },
  linterna: (g, t) => { caja(g, -4, -10, 34, 14, '#3a3a44', 4, 3.5); g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = 'rgba(255,240,190,.22)'; camino(g, [[30, -6], [260, -70], [260, 60]]); g.fill(); g.restore(); },
  tarjeta: (g) => { caja(g, -6, -24, 36, 24, '#2a5ab0', 4, 3.5); g.fillStyle = '#f4c233'; g.fillRect(0, -18, 8, 6); },
  bolsa: (g) => { caja(g, -24, 4, 52, 56, '#e8dcc0', 4, 4); g.beginPath(); g.arc(2, 6, 12, Math.PI, 0); trazo(g, 3.5); },
  hamburguesa: (g) => { ovalo(g, 8, -16, 20, 10, '#d89a4a', 3.5); caja(g, -12, -12, 40, 7, '#5a3020', 3, 3); ovalo(g, 8, -2, 20, 6, '#d89a4a', 3.5); },
  trofeo: (g) => { forma(g, [[-8, -46], [28, -46], [22, -20], [-2, -20]], '#f4c233', 3.5); caja(g, 2, -20, 12, 14, '#f4c233', 2, 3); caja(g, -6, -6, 28, 8, '#3a2a20', 2, 3); },
  vigila: (g, t) => { caja(g, -10, -34, 28, 40, '#f4f0ea', 6, 3.5); for (let i = 0; i < 3; i++) linea(g, [[-3, -12 + i * 5], [11, -12 + i * 5]], 2.2, '#8a8a92'); linea(g, [[12, -34], [12, -50]], 4, INK); ovalo(g, 4, -24, 4.5, 4.5, Math.floor(t * 4) % 2 ? '#ff4a36' : '#7a1f18', 2); },
  venda: (g) => { ovalo(g, 0, 0, 14, 14, '#ffffff', 4); for (const d of [-5, 1, 7]) linea(g, [[-12, d + 3], [12, d - 3]], 2.4, '#b8b0a0'); ovalo(g, 3, -2, 4, 4, '#d9402e', 0); },
  bebe: (g) => { ovalo(g, 14, -6, 34, 17, '#ffe08a', 4); ovalo(g, 40, -20, 17, 16, '#ffffff', 4); for (const x of [36, 47]) ovalo(g, x, -21, 2.4, 3, '#1a1a1e', 0); },
  libro: (g) => { caja(g, -6, -36, 34, 42, '#8a2a2a', 3, 3.5); linea(g, [[-2, -32], [-2, 2]], 3, '#f2e6c8'); },
  huevos: (g) => { ovalo(g, 20, 0, 52, 17, '#ffffff', 4); for (const x of [2, 38]) { ovalo(g, x, -6, 19, 9, '#fffdf4', 3); ovalo(g, x, -9, 8, 6, '#ffc22e', 2.5); } },
  palo: (g) => { linea(g, [[0, 40], [10, -120], [40, -132]], 13, INK); linea(g, [[0, 40], [10, -120], [40, -132]], 7, '#d89a4a'); },
  regalo: (g) => { caja(g, -18, -44, 50, 44, '#e8402e', 4, 4); g.fillStyle = '#f4c233'; g.fillRect(2, -44, 10, 44); },
};

// ---------- caras ----------
const CARAS = ['normal', 'feliz', 'preocupado', 'miedo', 'triste', 'serio', 'mueca', 'pensar', 'susto'];
function cara(g, x, y, R, e, t, o) {
  const fx = x + R * 0.36, ey = y - R * 0.06, mira = o.mira || [0, 0], par = ((t * 0.31 + 0.5 + (o.semilla || 0) * 0.37) % 1) < 0.035;   // +0.5: nadie empieza el video con los ojos cerrados
  const ojos = [fx - R * 0.26, fx + R * 0.32];
  g.fillStyle = INK; g.strokeStyle = INK; g.lineCap = 'round';
  ojos.forEach((ox, i) => {
    const s = i ? 1 : 0.88, mx = mira[0] * R * 0.06, my = mira[1] * R * 0.06;
    if (par) return linea(g, [[ox - R * 0.12 * s, ey], [ox + R * 0.12 * s, ey]], R * 0.08, INK);
    if (e === 'feliz') { g.lineWidth = R * 0.09; g.beginPath(); g.arc(ox, ey + R * 0.06, R * 0.13 * s, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); }
    else if (e === 'miedo' || e === 'susto') { ovalo(g, ox, ey, R * 0.19 * s, R * 0.21, '#ffffff', R * 0.06); ovalo(g, ox + mx, ey + my, R * 0.07, R * 0.07, INK, 0); }
    else { ovalo(g, ox + mx, ey + my, R * 0.12 * s, R * (e === 'serio' || e === 'mueca' ? 0.1 : 0.13), INK, 0); ovalo(g, ox + mx + R * 0.04, ey + my - R * 0.04, R * 0.035, R * 0.035, '#ffffff', 0); }
  });
  // cejas (dicen mucho del animo)
  const cy0 = ey - R * 0.32, ceja = (ox, a, w = 0.15) => linea(g, [[ox - R * w, cy0 + a], [ox + R * w, cy0 - a]], R * 0.075, INK);
  if (e === 'preocupado' || e === 'triste' || e === 'miedo') { ceja(ojos[0], R * 0.07); ceja(ojos[1], -R * 0.07); }
  else if (e === 'serio' || e === 'mueca') { ceja(ojos[0], -R * 0.08); ceja(ojos[1], R * 0.08); }
  else if (e === 'pensar') { ceja(ojos[0], 0); g.lineWidth = R * 0.07; g.beginPath(); g.arc(ojos[1], cy0 + R * 0.1, R * 0.15, Math.PI * 1.2, Math.PI * 1.8); g.stroke(); }
  else if (e === 'susto') ojos.forEach(ox => { g.lineWidth = R * 0.07; g.beginPath(); g.arc(ox, cy0 + R * 0.06, R * 0.15, Math.PI * 1.2, Math.PI * 1.8); g.stroke(); });
  else ojos.forEach(ox => ceja(ox, 0, 0.12));
  // boca
  const bx = fx + R * 0.04, by = y + R * 0.4, habla = o.habla || 0;
  if (habla > 0.05) ovalo(g, bx, by, R * 0.15, R * (0.05 + 0.18 * habla), INK, 0);
  else if (e === 'feliz') { g.beginPath(); g.moveTo(bx - R * 0.28, by - R * 0.06); g.quadraticCurveTo(bx, by + R * 0.38, bx + R * 0.28, by - R * 0.06); g.closePath(); g.fillStyle = INK; g.fill(); }
  else if (e === 'miedo' || e === 'susto') ovalo(g, bx, by + R * 0.02, R * 0.1, R * 0.15, INK, 0);
  else if (e === 'triste' || e === 'preocupado') { g.lineWidth = R * 0.08; g.beginPath(); g.arc(bx, by + R * 0.2, R * 0.18, Math.PI + 0.5, Math.PI * 2 - 0.5); g.stroke(); }
  else if (e === 'mueca') { g.lineWidth = R * 0.08; g.beginPath(); g.moveTo(bx - R * 0.16, by + R * 0.02); g.quadraticCurveTo(bx + R * 0.04, by + R * 0.06, bx + R * 0.22, by - R * 0.1); g.stroke(); }
  else if (e === 'serio' || e === 'pensar') linea(g, [[bx - R * 0.14, by], [bx + R * 0.14, by]], R * 0.08, INK);
  else { g.lineWidth = R * 0.08; g.beginPath(); g.arc(bx, by - R * 0.14, R * 0.18, 0.4, Math.PI - 0.4); g.stroke(); }
  if (e === 'miedo' || e === 'susto') ovalo(g, x - R * 0.55, y - R * 0.5, R * 0.08, R * 0.13, '#8fd0ff', 3);
  if (e === 'triste' && Math.sin(t * 2) > 0) ovalo(g, ojos[0], ey + R * 0.3, R * 0.05, R * 0.1, '#8fd0ff', 0);
  ovalo(g, x + R * 0.62, y + R * 0.36, R * 0.2, R * 0.12, 'rgba(255,130,130,.45)', 0);
}

// ---------- cabeza: pelo, barba, gafas, sombreros (recortado al craneo para que no salgan bultos) ----------
function cabeza(g, c, x, y, R, e, t, o) {
  const pelo = c.peloColor || '#3b2618', pd = tono(pelo, -0.25), tipo = c.pelo || 'corto';
  // detras de la cabeza
  if (tipo === 'coleta') { forma(g, [[x - R * 0.7, y - R * 0.4], [x - R * 1.5, y - R * 0.2], [x - R * 1.45, y + R * 0.7], [x - R * 0.9, y + R * 0.4]], pelo, 4.5); }
  if (tipo === 'largo') forma(g, [[x - R * 0.8, y - R * 0.6], [x - R * 1.25, y + R * 0.3], [x - R * 1.15, y + R * 1.7], [x - R * 0.3, y + R * 1.6], [x + R * 0.15, y + R * 0.2]], pelo, 4.5, (g) => { g.fillStyle = pd; g.fillRect(x - R * 1.4, y + R * 0.9, R, R); });
  if (tipo === 'rizos') for (let i = 0; i < 9; i++) { const a = Math.PI * (0.75 + i * 0.16); ovalo(g, x + Math.cos(a) * R * 0.98, y + Math.sin(a) * R * 0.98, R * 0.32, R * 0.32, pelo, 4); }
  if (tipo === 'mono') ovalo(g, x - R * 0.55, y - R * 0.95, R * 0.4, R * 0.36, pelo, 4.5);
  // cara
  ovalo(g, x, y, R, R * 1.02, c.piel || '#ffffff', LW);
  g.save(); g.beginPath(); g.ellipse(x, y, R, R * 1.02, 0, 0, Math.PI * 2); g.clip(); g.fillStyle = 'rgba(120,130,160,.12)'; g.beginPath(); g.ellipse(x - R * 0.55, y + R * 0.2, R * 0.6, R, 0, 0, Math.PI * 2); g.fill(); g.restore();
  if (c.barba) { const b = c.barba === true ? pelo : c.barba, bd = tono(b, -0.22); forma(g, [[x - R * 0.3, y + R * 0.3], [x - R * 0.05, y + R * 0.75], [x + R * 0.3, y + R * 0.85], [x + R * 0.62, y + R * 0.8], [x + R * 0.86, y + R * 0.6], [x + R * 0.97, y + R * 0.4], [x + R * 0.96, y + R * 0.95], [x + R * 0.7, y + R * 1.35], [x + R * 0.45, y + R * 1.5], [x + R * 0.15, y + R * 1.35], [x - R * 0.2, y + R * 1.1], [x - R * 0.42, y + R * 0.65]], b, 4.5, (g) => { g.fillStyle = bd; g.fillRect(x - R, y + R * 0.8, R * 0.85, R); }); }
  // pelo de arriba
  if (!['sombrero', 'gorro', 'casco_obra', 'calvo', 'none'].includes(tipo)) {
    g.save(); g.beginPath(); g.ellipse(x, y, R + 3, R * 1.02 + 3, 0, 0, Math.PI * 2); g.clip();
    g.beginPath(); g.moveTo(x - R - 6, y + R * 0.35); g.lineTo(x - R - 6, y - R - 6); g.lineTo(x + R + 6, y - R - 6);
    if (tipo === 'cresta') { g.lineTo(x + R * 0.2, y - R - 6); g.lineTo(x + R * 0.2, y - R * 0.8); g.lineTo(x - R * 0.5, y - R * 0.6); g.lineTo(x - R * 0.6, y + R * 0.1); }
    else if (tipo === 'largo' || tipo === 'coleta' || tipo === 'mono') { g.lineTo(x + R + 6, y - R * 0.3); g.quadraticCurveTo(x + R * 0.5, y - R * 0.78, x + R * 0.1, y - R * 0.56); g.quadraticCurveTo(x - R * 0.15, y - R * 0.2, x - R * 0.4, y + R * 0.18); }
    else { g.lineTo(x + R + 6, y - R * 0.44); for (const [a, b] of [[0.92, -0.56], [0.74, -0.36], [0.6, -0.54], [0.42, -0.32], [0.24, -0.52], [0.04, -0.3], [-0.16, -0.46], [-0.3, -0.05], [-0.5, 0.18]]) g.lineTo(x + R * a, y + R * b); }
    g.closePath(); g.fillStyle = pelo; g.fill(); trazo(g, 4.5);
    g.strokeStyle = pd; g.lineWidth = 3; for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(x - R * 0.62 + i * 13, y - R * 0.82 + i * 2); g.quadraticCurveTo(x - R * 0.56 + i * 13, y - R * 0.68, x - R * 0.68 + i * 13, y - R * 0.48); g.stroke(); }
    g.restore();
  }
  g.beginPath(); g.ellipse(x, y, R, R * 1.02, 0, 0, Math.PI * 2); trazo(g, LW);
  if (tipo === 'cresta') forma(g, [[x - R * 0.4, y - R * 0.9], [x - R * 0.2, y - R * 1.5], [x + R * 0.05, y - R * 1.05], [x + R * 0.25, y - R * 1.45], [x + R * 0.35, y - R * 0.95]], pelo, 4);
  if (tipo === 'gorra') { forma(g, [[x - R * 1.02, y - R * 0.25], [x - R * 0.9, y - R * 0.85], [x, y - R * 1.12], [x + R * 0.9, y - R * 0.8], [x + R * 1.02, y - R * 0.3]], c.gorraColor || '#d93a2f', 4.5); forma(g, [[x + R * 0.6, y - R * 0.38], [x + R * 1.7, y - R * 0.3], [x + R * 1.6, y - R * 0.18], [x + R * 0.6, y - R * 0.22]], tono(c.gorraColor || '#d93a2f', -0.25), 4); }
  if (tipo === 'gorro') { forma(g, [[x - R * 1.05, y - R * 0.2], [x - R * 0.95, y - R * 0.9], [x, y - R * 1.2], [x + R * 0.95, y - R * 0.9], [x + R * 1.05, y - R * 0.2]], pelo, 4.5); caja(g, x - R * 1.08, y - R * 0.42, R * 2.16, R * 0.3, tono(pelo, -0.2), 8, 4); ovalo(g, x - R * 0.1, y - R * 1.28, R * 0.24, R * 0.22, tono(pelo, 0.3), 4); }
  if (tipo === 'sombrero') { ovalo(g, x, y - R * 0.55, R * 1.75, R * 0.28, pelo === '#3b2618' ? '#3a3036' : pelo, 4.5); caja(g, x - R * 0.8, y - R * 1.45, R * 1.6, R * 0.95, pelo === '#3b2618' ? '#3a3036' : pelo, 10, 4.5); caja(g, x - R * 0.8, y - R * 0.8, R * 1.6, R * 0.18, '#8a2a2a', 2, 3); }
  if (c.casco) { g.beginPath(); g.moveTo(x - R * 1.1, y - R * 0.45); g.quadraticCurveTo(x - R * 1.1, y - R * 1.65, x, y - R * 1.5); g.quadraticCurveTo(x + R * 1.1, y - R * 1.65, x + R * 1.1, y - R * 0.45); g.closePath(); g.fillStyle = c.casco === true ? '#f4c233' : c.casco; g.fill(); trazo(g, 4.5); caja(g, x - R * 1.25, y - R * 0.55, R * 2.5, R * 0.16, tono(c.casco === true ? '#f4c233' : c.casco, -0.2), 6, 4); }
  cara(g, x + 2, y + 2, R, CARAS.includes(e) ? e : 'normal', t, o);
  if (c.barba) { const b = c.barba === true ? pelo : c.barba; forma(g, [[x + R * 0.28, y + R * 0.36], [x + R * 0.5, y + R * 0.24], [x + R * 0.66, y + R * 0.3], [x + R * 0.84, y + R * 0.24], [x + R * 0.98, y + R * 0.42], [x + R * 0.8, y + R * 0.4], [x + R * 0.64, y + R * 0.44], [x + R * 0.46, y + R * 0.4], [x + R * 0.28, y + R * 0.5]], b, 3.5); }
  if (c.gafas) { const col = c.gafas === true ? INK : c.gafas; g.strokeStyle = col; g.lineWidth = 4; for (const dx of [-0.26, 0.32]) { g.beginPath(); g.arc(x + R * (0.38 + dx), y - R * 0.04, R * 0.2, 0, Math.PI * 2); g.stroke(); } linea(g, [[x + R * 0.32, y - R * 0.06], [x + R * 0.5, y - R * 0.06]], 3, col); linea(g, [[x - R * 0.08, y - R * 0.08], [x - R * 0.7, y - R * 0.16]], 3, col); }
}

// ---------- el personaje entero ----------
// o: {x, y, s (escala en pantalla), mira (1|-1), pose, objeto, mano, e, t, habla, mira, sombra}
export function personaje(g, c, o) {
  if (c.perro) return perro(g, c, o);
  const k = (c.k || 1) * (o.s ?? 1), f = o.facing ?? 1, t = o.t || 0, R = 40;
  const p = pose(o.pose, t, { sentado: o.sentado, semilla: o.semilla, nervios: o.e === 'miedo' ? 1.6 : 1 });
  const top = c.color || '#d93a2f', legs = c.piernas || '#3d64b0', zap = c.zapatos || '#f2f2f2';
  g.save(); g.translate(o.x, o.y); g.rotate((o.giro || 0) * Math.PI / 180); g.scale(f * k, k);
  if (o.pose === 'caido') { g.translate(0, -8); g.rotate(-1.35); g.translate(60, 0); }
  if (o.sombra !== false && o.pose !== 'caido') { g.fillStyle = 'rgba(30,30,60,.16)'; g.beginPath(); g.ellipse(4, 4, 56, 10, 0, 0, Math.PI * 2); g.fill(); }
  const [hx, hy] = p.hom, [cx, cy] = p.cad;
  if (c.mochila) caja(g, hx - 48, hy + 4, 34, 70, c.mochila === true ? '#3a6a4a' : c.mochila, 10, 4.5);
  // pierna y brazo de atras
  tubo(g, [p.cad, p.rT, p.pT], 19, tono(legs, -0.2)); zapato(g, p.pT, tono(zap, -0.15));
  tubo(g, [[hx, hy + 6], p.cT, p.mT], 17, tono(top, -0.2)); ovalo(g, p.mT[0], p.mT[1], 11, 11, '#eeeeee', 4.5);
  if (o.objeto && o.mano === 'izq' && OBJETOS[o.objeto]) { g.save(); g.translate(p.mT[0], p.mT[1]); OBJETOS[o.objeto](g, t); g.restore(); }
  // torso (o gabardina)
  const largo = c.gabardina, bot = cy + (largo ? 80 : 14), tp = hy - 6;
  forma(g, [[hx - 25, tp + 8], [hx - 10, tp - 4], [hx + 12, tp - 4], [hx + 26, tp + 8], [cx + (largo ? 36 : 27), bot - 6], [cx + 22, bot], [cx - 22, bot], [cx - (largo ? 36 : 27), bot - 6]], largo ? (c.gabardina === true ? '#8a6a48' : c.gabardina) : top, 5,
    (g) => { g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(cx + 8, tp - 10, 50, bot - tp + 20); g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(cx - 30, tp - 10, 9, bot - tp + 20); });
  if (largo) { forma(g, [[hx - 12, tp - 2], [hx + 12, tp - 2], [hx + 2, tp + 40]], top, 3.5); caja(g, cx - 30, cy - 8, 60, 10, tono(c.gabardina === true ? '#8a6a48' : c.gabardina, -0.3), 3, 3.5); }
  else { caja(g, cx - 26, bot - 12, 52, 12, tono(top, -0.25), 5, 4); forma(g, [[hx - 22, tp + 6], [hx - 30, tp - 12], [hx - 6, tp - 20], [hx + 14, tp - 8], [hx + 4, tp + 4]], tono(top, -0.12), 4); }
  if (c.barriga) { ovalo(g, cx + 20, cy - 22, 35, 32, top, 5); caja(g, cx - 22, cy - 34, 34, 26, top, 6, 0); }
  if (c.corbata) forma(g, [[hx + 4, tp - 2], [hx + 12, tp - 2], [hx + 14, tp + 46], [hx + 8, tp + 56], [hx + 2, tp + 46]], c.corbata, 3.5);
  if (c.delantal) forma(g, [[hx - 16, tp + 26], [hx + 22, tp + 26], [cx + 26, bot + 6], [cx - 22, bot + 6]], c.delantal === true ? '#f4f0e6' : c.delantal, 4);
  // pierna y brazo de delante
  tubo(g, [p.cad, p.rD, p.pD], 20, legs); zapato(g, p.pD, zap);
  tubo(g, [[hx, hy + 6], p.cD, p.mD], 18, largo ? (c.gabardina === true ? '#8a6a48' : c.gabardina) : top); ovalo(g, p.mD[0], p.mD[1], 11, 11, '#ffffff', 4.5);
  if (o.objeto && o.mano !== 'izq' && OBJETOS[o.objeto]) { g.save(); g.translate(p.mD[0], p.mD[1]); OBJETOS[o.objeto](g, t); g.restore(); }
  cabeza(g, c, p.cab[0], p.cab[1] - 10, R, o.e || 'normal', t, o);
  g.restore();
  // donde queda la cabeza en pantalla (para simbolos, camaras y bocadillos)
  const hp = o.pose === 'caido' ? [o.x + 150 * f * k, o.y - 70 * k] : [o.x + p.cab[0] * f * k, o.y + (p.cab[1] - 10) * k];
  return { cabeza: hp, r: R * k, pies: [o.x, o.y] };
}
// "perro": color. Sentado (o de pie con pose "andar"/"correr"); la cabeza queda a la misma altura que mide cabezaEn
function perro(g, c, o) {
  const k = (c.k || 1) * (o.s ?? 1), f = o.facing ?? 1, t = o.t || 0, col = c.perro, osc = tono(col, -0.3), cla = tono(col, 0.55), e = o.e || 'normal', R = 46, [hx, hy] = PERRO, cola = Math.sin(t * (e === 'feliz' ? 16 : 5)) * 14, susto = e === 'miedo' || e === 'susto';
  g.save(); g.translate(o.x, o.y); g.rotate((o.giro || 0) * Math.PI / 180); g.scale(f * k, k);
  g.fillStyle = 'rgba(30,30,60,.16)'; g.beginPath(); g.ellipse(-6, 4, 78, 11, 0, 0, Math.PI * 2); g.fill();
  linea(g, [[-52, -22], [-84, -40], [-92 + cola, -76]], 24, INK); linea(g, [[-52, -22], [-84, -40], [-92 + cola, -76]], 14, osc);
  forma(g, [[-60, 0], [-66, -34], [-46, -78], [-14, -124], [28, -120], [40, -70], [36, 0]], col, 5, (g) => { g.fillStyle = cla; g.beginPath(); g.ellipse(30, -66, 24, 50, 0, 0, Math.PI * 2); g.fill(); });
  ovalo(g, -30, -22, 32, 24, col, 5); ovalo(g, -8, -4, 26, 11, col, 4.5);
  tubo(g, [[22, -70], [26, -34], [26, -6]], 19, col); ovalo(g, 34, -4, 19, 10, cla, 4.5);
  caja(g, -16, -126, 54, 14, c.collar || '#d93a2f', 6, 4); ovalo(g, 26, -108, 9, 9, '#f4c233', 3.5);
  // cabeza
  const oy = susto ? -10 : 0;
  ovalo(g, hx, hy, R * 1.05, R, col, LW);
  forma(g, [[hx + 6, hy - 44], [hx + 30, hy - 40], [hx + 44, hy - 6], [hx + 26, hy + 20], [hx + 8, hy + 4]], cla, 0);
  ovalo(g, hx + 40, hy + 18, 34, 24, cla, LW); ovalo(g, hx + 64, hy + 4, 12, 9, INK, 0);
  forma(g, [[hx - 34, hy - 36], [hx - 60, hy - 30 + oy], [hx - 68, hy + 30 + oy * 3], [hx - 44, hy + 40 + oy * 3], [hx - 18, hy - 4]], osc, 4.5);
  for (const [x, s] of [[hx + 2, 0.9], [hx + 34, 1]]) { const mira = o.mira || [0, 0], y = hy - 14; ovalo(g, x, y, (susto ? 13 : 10) * s, susto ? 15 : 12, '#ffffff', 3.5); ovalo(g, x + 2 + mira[0] * 4, y + mira[1] * 4, susto ? 4.5 : 6, susto ? 4.5 : 7, INK, 0); linea(g, e === 'serio' ? [[x - 11, y - 22], [x + 9, y - 16]] : [[x - 11, y - 17], [x + 9, y - 23]], 5, INK); }
  const ab = o.habla ? Math.abs(Math.sin(t * 14)) * 15 + 3 : susto ? 12 : 0;
  if (ab) ovalo(g, hx + 42, hy + 32, 16, ab, '#5a1a1e', 4); else { g.beginPath(); g.moveTo(hx + 22, hy + 28); g.quadraticCurveTo(hx + 42, hy + (e === 'feliz' ? 46 : 30), hx + 62, hy + 24); trazo(g, 4.5); }
  if (e === 'feliz') ovalo(g, hx + 44, hy + 46, 9, 13, '#f07a8a', 3.5);
  g.restore();
  return { cabeza: [o.x + hx * f * k, o.y + hy * k], r: R * k, pies: [o.x, o.y] };
}
const PERRO = [22, -158];
function zapato(g, p, col) { forma(g, [[p[0] - 12, p[1] - 14], [p[0] + 10, p[1] - 16], [p[0] + 28, p[1] - 8], [p[0] + 31, p[1] + 1], [p[0] - 14, p[1] + 1]], col, 4.5); }
// donde queda la cabeza sin pintar (para colocar la camara antes de pintar)
export function cabezaEn(c, o) {
  const k = (c.k || 1) * (o.s ?? 1), f = o.facing ?? 1, p = pose(o.pose, o.t || 0, { sentado: o.sentado, semilla: o.semilla });
  if (c.perro) return [o.x + PERRO[0] * f * k, o.y + PERRO[1] * k];
  return o.pose === 'caido' ? [o.x + 150 * f * k, o.y - 70 * k] : [o.x + p.cab[0] * f * k, o.y + (p.cab[1] - 10) * k];
}
