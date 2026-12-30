// Estilo plano: pinta un plano del guion (mismo formato que el motor 3D) en un lienzo 2D.
// Devuelve donde queda la cabeza del primer personaje en pantalla, como el motor 3D, para simbolos, anillos y bocadillos.
import {personaje, cabezaEn, alfa, caja, OBJETOS} from './personaje.js';
import SITIOS, {esNoche} from './sitios.js';
export {SITIOS, OBJETOS};

const suave = t => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
const azar = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const PXM = 120;
const ESC = 1.5;   // tamano de los personajes sobre las marcas   // pixeles por metro: andar (1,1 m/s) y correr (3,4 m/s) avanzan igual que en 3D
const TINTE_HORA = {tarde: ['#ff9a50', 0.14], amanecer: ['#ff9ab0', 0.12], noche: ['#3a4080', 0.3], madrugada: ['#3a5a90', 0.24]};

// valor en t de una lista de claves [[t, a, b, ...], ...] (para "mueve", "alfa" y la camara)
function claves(K, t) {
  if (t <= K[0][0]) return K[0].slice(1);
  for (let i = 1; i < K.length; i++) if (t < K[i][0]) { const u = suave((t - K[i - 1][0]) / (K[i][0] - K[i - 1][0])); return K[i].slice(1).map((v, j) => (K[i - 1][j + 1] ?? 0) + (v - (K[i - 1][j + 1] ?? 0)) * u); }
  return K.at(-1).slice(1);
}
// pinta aparte y pega de una vez con transparencia: sin esto se ven las piezas de dentro del personaje
let hoja;
function capa(g, alfa, dibuja) {
  if (alfa <= 0) return;
  hoja ||= document.createElement('canvas'); hoja.width = g.canvas.width; hoja.height = g.canvas.height;
  const h = hoja.getContext('2d'); h.setTransform(g.getTransform()); dibuja(h);
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = alfa; g.drawImage(hoja, 0, 0);
}
// "numero": [[0, 10], [1.2, 7]]: contador encima de la cabeza; cada cambio da un salto. "numeroTxt": lo que cuenta
function numero(g, a, t) {
  const N = a.q.numero.filter(n => n[0] <= t).at(-1) || a.q.numero[0], k = 1 + 0.45 * Math.exp(-(t - N[0]) * 7) * (N[0] > 0), r = 34 * a.s, l = r * (0.75 + 0.45 * String(N[1]).length), x = a.cab[0], y = a.cab[1] - 62 * a.s * (a.c.k || 1) - r;
  g.save(); g.translate(x, y); g.scale(k, k); g.textAlign = 'center'; g.textBaseline = 'middle';
  caja(g, -l, -r, l * 2, r * 2, N[1] < 5 ? '#e8402e' : '#ffd23a', r * 0.35, 6);
  g.fillStyle = N[1] < 5 ? '#ffffff' : '#232026'; g.font = `700 ${r * 1.7}px Fredoka`; g.fillText(N[1], 0, r * 0.1);
  if (a.q.numeroTxt) { g.font = `700 ${r * 0.52}px Fredoka`; g.lineWidth = r * 0.2; g.strokeStyle = '#232026'; g.lineJoin = 'round'; g.strokeText(a.q.numeroTxt, 0, -r * 1.38); g.fillStyle = '#ffffff'; g.fillText(a.q.numeroTxt, 0, -r * 1.38); }
  g.restore();
}

// quien sale, donde y mirando a quien
function reparto(S, e, guion, t) {
  const qs = (e.quien || []).filter(q => !q.reflejo);
  const A = qs.map((q, i) => {
    const m = S.marcas[q.en] || [960, 950, 1, 1], vel = q.vel ?? (q.pose === 'andar' ? 1.1 : q.pose === 'correr' ? 3.4 : 0);
    return {q, c: guion.reparto?.[q.id] || {}, x: m[0] + m[3] * 420 * (1 - Math.exp(-vel * PXM * t / 420)), y: m[1], s: m[2] * ESC, facing: m[3], sentado: q.sentado ?? m[4], vel, semilla: i * 1.7};
  });
  // sin moverse, cada uno mira hacia los demas
  A.forEach(a => { if (a.vel || A.length < 2) return; const otros = A.filter(b => b !== a), mx = otros.reduce((s, b) => s + b.x, 0) / otros.length; if (Math.abs(mx - a.x) > 20) a.facing = mx > a.x ? 1 : -1; });
  A.forEach(a => { a.fija = {x: a.x, y: a.y, s: a.s, cab: cabezaEn(a.c, {x: a.x, y: a.y, s: a.s, facing: a.facing, pose: a.q.pose, sentado: a.sentado, t: 0})}; const [mx, my, mg, me] = claves(a.q.mueve || [[0, 0, 0]], t); a.x += mx; a.y += my; a.s *= me ?? 1; a.o = {giro: mg || 0, x: a.x, y: a.y, s: a.s, facing: a.facing, pose: a.q.pose, sentado: a.sentado, e: a.q.e, mira: a.q.mira, objeto: a.q.objeto, mano: a.q.mano, habla: a.q.habla, t, semilla: a.semilla}; a.cab = cabezaEn(a.c, a.o); });
  return A;
}
function encuadre(o, A, n) {
  if (!o.auto) return {x: o.x, y: o.y, z: o.z};
  const [tipo, ids] = o.auto.split(':'), B = ids.split(',').map(id => A.find(a => a.q.id === id)).filter(Boolean).map(a => a.q.mueve ? {...a, ...a.fija} : a);   // la camara no persigue lo que se mueve con "mueve"
  const a = B[0], k = (a.c.k || 1) * a.s;
  if (tipo === 'dos' && B[1]) { const dx = Math.abs(B[1].x - a.x), z = Math.max(1, Math.min(1.8, 1500 / (dx + 600))); return {x: (a.x + B[1].x) / 2, y: (a.cab[1] + B[1].cab[1]) / 2 + 150, z, dx}; }
  if (tipo === 'cara') return {x: a.cab[0] + a.facing * 60 * k * (n % 2 ? -1 : 1) * 0.5, y: a.cab[1] + 90 * k, z: 2.3 / k};
  return {x: a.x + a.facing * 40, y: a.cab[1] + 170 * k, z: 1.45 / k};
}
// "reflejo": true en un personaje: sale dentro del cristal o espejo del sitio (S.cristal = [x, y, ancho, alto]), no de pie en el cuarto
function reflejo(g, S, q, c, t) {
  const [x, y, w, h] = S.cristal, o = {x: 0, y: 0, s: h / 190, facing: q.facing ?? 1, pose: q.pose, e: q.e, mira: q.mira, objeto: q.objeto, t, semilla: 0.4, sombra: false}, cab = cabezaEn(c, o);
  o.x = x + w * (q.cx ?? 0.5) - cab[0]; o.y = y + h * 0.42 - cab[1];
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.globalAlpha = 0.9; personaje(g, c, o); g.globalAlpha = 1; g.fillStyle = 'rgba(150,200,240,.22)'; g.fillRect(x, y, w, h); g.restore();
}
function luz(g, tipo, x, y, t) {
  const ruido = (f, k = 0) => azar(Math.floor(t * f) + k), gl = (gx, gy, r, col, a) => { g.save(); g.globalCompositeOperation = 'lighter'; const gr = g.createRadialGradient(gx, gy, 0, gx, gy, r); gr.addColorStop(0, alfa(col, a)); gr.addColorStop(1, alfa(col, 0)); g.fillStyle = gr; g.fillRect(gx - r, gy - r, r * 2, r * 2); g.restore(); };
  const oscuro = a => { g.fillStyle = `rgba(8,6,20,${a})`; g.fillRect(0, 0, g.canvas.width, g.canvas.height); };
  switch (tipo) {
    case 'parpadeo': if (ruido(11) < 0.22) oscuro(0.45); break;
    case 'tele': oscuro(0.2); gl(x + 200, y, 600, '#7ab8ff', 0.35 * (0.65 + 0.35 * ruido(9))); break;
    case 'fuego': oscuro(0.25); gl(x + 120, y + 200, 700, '#ff8a2e', 0.4 * (0.75 + 0.25 * Math.sin(t * 17))); break;
    case 'sirena': { const on = Math.floor(t * 3) % 2; gl(on ? 200 : 1700, 300, 900, on ? '#ff2a2a' : '#2a5aff', 0.45); break; }
    case 'fiesta': oscuro(0.3); for (let i = 0; i < 3; i++) gl(960 + Math.cos(t * 1.6 + i * 2.09) * 700, 400, 600, ['#ff3ab0', '#3ae0ff', '#ffe23a'][i], 0.35); break;
    case 'foco': { g.save(); const gr = g.createRadialGradient(x, y + 150, 120, x, y + 150, 520); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(6,4,14,.82)'); g.fillStyle = gr; g.fillRect(0, 0, g.canvas.width, g.canvas.height); g.restore(); break; }
    case 'relampago': return ruido(3) > 0.82 && (t * 3 % 1) < 0.35 ? 1 : 0;
    case 'neon': oscuro(0.25); gl(x - 300, y, 600, '#ff3aa0', 0.35); gl(x + 300, y, 600, '#3ae8ff', 0.35); break;
    case 'velas': oscuro(0.45); gl(x + 120, y + 120, 500, '#ffb050', 0.45 * (0.8 + 0.2 * ruido(15))); break;
  }
  return 0;
}
function ondas(g, x, y, r, t) {
  g.save(); g.lineCap = 'round';
  for (const d of [-1, 1]) for (let i = 0; i < 3; i++) { const f = (t * 1.2 + i / 3) % 1; g.strokeStyle = alfa(d > 0 ? '#ff7a2e' : '#ffd27a', 1 - f); g.lineWidth = 6; g.beginPath(); g.arc(x + d * r * 1.1, y, r * (0.5 + f * 1.2), d > 0 ? -0.7 : Math.PI - 0.7, d > 0 ? 0.7 : Math.PI + 0.7); g.stroke(); }
  g.restore();
}

// p = plano de la linea de tiempo {e, ini, dur, eIni, o}; grado = ANIMOS[animo]
export function pintar(g, p, t, guion, grado, W, H) {
  const e = p.e, S = SITIOS[e.sitio], te = t - p.eIni, tl = t - p.ini, k = suave(tl / p.dur) * 0.5 + (tl / p.dur) * 0.5;
  const c = {hora: e.hora || 'noche', t, te, luz: e.luz, e}, A = reparto(S, e, guion, te);
  const cam = encuadre(p.o, A, p.o.n ?? Math.round(p.ini * 7)), lado = (Math.round(p.ini * 10) % 2 ? -1 : 1);
  if (H > W) { if (!p.o.auto && !p.o.fijo && A.length) cam.x = A.reduce((s, a) => s + a.x, 0) / A.length; cam.z *= p.o.auto ? 0.72 : p.o.fijo ? 1 : 0.85; if (cam.dx) cam.z = Math.max(0.64, Math.min(cam.z, 607 / (cam.dx + 230))); }   // 'dos' en vertical: caben los dos enteros
  if (H > W && !p.o.fijo && p.o.auto && p.o.zoom) cam.y = (A.find(a => p.o.auto.endsWith(':' + a.q.id)) || A[0]).fija.cab[1] + 190 / (cam.z * p.o.zoom[1] * H / 1080);   // cara grande: la cabeza a un 40 % de alto
  else if (H > W && !p.o.fijo) cam.y = Math.max(cam.y, 760);   // en vertical los pies quedan por encima del subtitulo   // en vertical el encuadre sigue a los personajes
  let z = cam.z * (H / 1080) * (1 + 0.06 * k), x = cam.x + lado * 24 * k, y = cam.y;
  const vw = W / z / 2, vh = H / z / 2;
  x = Math.max(vw - 300, Math.min(1920 + 300 - vw, x)); y = Math.max(vh - 350, Math.min(1080 + 300 - vh, y));
  const zoom = e.transicion === 'zoom' && te < 0.4 ? 1 + 0.18 * (1 - suave(te / 0.4)) : 1, tiembla = (e.transicion === 'rebobinar' || e.transicion === 'avance') ? (azar(Math.floor(t * 20)) - 0.5) * 14 : 0;
  // del plano: "zoom" y "giro" son [de, a] y entran en 0,5 s (o en el tercer numero); "golpes": [t] temblores
  const u = suave(tl / ((p.o.zoom || p.o.giro || [])[2] || 0.5)), giro = p.o.giro ? (p.o.giro[0] + (p.o.giro[1] - p.o.giro[0]) * u) * Math.PI / 180 : 0;
  if (p.o.zoom) z *= p.o.zoom[0] + (p.o.zoom[1] - p.o.zoom[0]) * u;
  const golpe = (p.o.golpes || []).reduce((s, b) => tl < b ? s : s + Math.exp(-(tl - b) * 9) * Math.sin((tl - b) * 70), 0) * 34;
  z *= zoom; y += Math.sin(t * 1.7) * 1.5;
  g.save(); g.setTransform(1, 0, 0, 1, W / 2 + tiembla + golpe * 0.4, H / 2 + golpe); g.rotate(giro); g.scale(z, z); g.translate(-x, -y);
  const M = g.getTransform();
  S.fondo(g, c);
  for (const q of (e.quien || []).filter(q => q.reflejo)) reflejo(g, S, q, guion.reparto?.[q.id] || {}, te);
  [...A].sort((a, b) => a.fija.y - b.fija.y).forEach(a => { g.save(); if (a.c.sombra) { g.filter = 'brightness(0)'; g.globalAlpha = 0.82; } if (a.q.alfa) capa(g, claves(a.q.alfa, te)[0], h => personaje(h, a.c, a.o)); else personaje(g, a.c, a.o); g.restore(); if (a.q.fx === 'ondas') ondas(g, a.cab[0], a.cab[1], 40 * a.s * (a.c.k || 1), te); });
  S.delante?.(g, c);
  A.forEach(a => { if (a.q.numero) numero(g, a, te); });
  g.restore();
  const aPant = ([px, py]) => { const q = M.transformPoint({x: px, y: py}); return [q.x, q.y]; };
  const cab = A[0] ? aPant(A[0].cab) : null;
  // hora, luz y sentimiento
  const th = TINTE_HORA[c.hora];
  if (th) { g.globalCompositeOperation = esNoche(c.hora) ? 'multiply' : 'soft-light'; g.globalAlpha = th[1] * (esNoche(c.hora) ? 1 : 2); g.fillStyle = th[0]; g.fillRect(0, 0, W, H); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; }
  const destello = e.luz ? luz(g, e.luz, ...(cab || [W / 2, H / 2]), t) : 0;
  if (grado.k < 1) { g.fillStyle = `rgba(6,4,16,${(1 - grado.k) * 0.9})`; g.fillRect(0, 0, W, H); }
  const sat = grado.sat * (tiembla ? 0.6 : 1);
  if (sat < 1) { g.globalCompositeOperation = 'saturation'; g.globalAlpha = 1 - sat; g.fillStyle = '#808080'; g.fillRect(0, 0, W, H); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; }
  return {cab, destello, ey: p.o.ey};
}
