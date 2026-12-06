// Sitios nuevos de historias (6/12, pedido del dueno: "muchisimos sitios mas, muchisimos ambientes distintos").
// Mismo contrato que decorados.js: cada uno devuelve una escena con `camaras`, `marcas` y, si algo se mueve, `mueve(t, opciones)`.
// Lista: bano, metro, azotea, bosque, costa, coche, ascensor, gimnasio, aeropuerto, biblioteca, fiesta, desierto, nieve,
// espacio, callejon, pasillo, sotano, interrogatorio, campamento.
import {THREE, rnd, rampa, mat, luz, malla, caja, cil, esf, tex, cartel, brillo, escenario, foco} from './piezas.js';

const PI = Math.PI;
function habitacion(w, d, alto, suelo, fondo, lados, o = {}) {   // caja abierta hacia la camara (igual que en decorados.js)
  const s = escenario({n0: 14, n1: 70, sombra: Math.max(w, d) * 0.9, interior: true, ...o});
  s.add(caja(w, 0.2, d, suelo, 0, -0.1, 0)); s.add(caja(w, alto, 0.2, fondo, 0, alto / 2, -d / 2)); for (const x of [-1, 1]) s.add(caja(0.2, alto, d, lados, x * w / 2, alto / 2, 0));
  return s;
}
function letrero(w, h, txt, fondo, color, x, y, z, ry = 0) { const m = cartel(w, h, (g, W, H) => { g.fillStyle = fondo; g.fillRect(0, 0, W, H); g.fillStyle = color; g.font = `700 ${Math.round(H * 0.6)}px Fredoka`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, W / 2, H / 2 + H * 0.04, W * 0.92); }, x, y, z); m.rotation.y = ry; return m; }
function azulejos(w, h, c1, c2, n = 8) { return tex(512, Math.round(512 * h / w), (g, W, H) => { const l = W / n; for (let i = 0; i < n; i++) for (let j = 0; j * l < H; j++) { g.fillStyle = (i + j) % 2 ? c1 : c2; g.fillRect(i * l, j * l, l - 3, l - 3); } }); }
function plano(w, h, t, x, y, z, rx = 0, ry = 0) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshToonMaterial({map: t, gradientMap: rampa})); m.position.set(x, y, z); m.rotation.set(rx, ry, 0); m.receiveShadow = true; return m; }
function pino(s, x, z, k = 1, c = '#3f7a4a', nieve = false) { s.add(cil(0.12 * k, 0.16 * k, 1.2 * k, '#6a4430', x, 0.6 * k, z, 8)); for (let i = 0; i < 3; i++) { s.add(malla(new THREE.ConeGeometry((1.3 - i * 0.3) * k, 1.4 * k, 9), c, x, (1.4 + i * 0.75) * k, z)); if (nieve) s.add(malla(new THREE.ConeGeometry((0.7 - i * 0.16) * k, 0.5 * k, 9), '#f4f8ff', x, (1.9 + i * 0.75) * k, z)); } }
function arbol(s, x, z, k = 1, c = '#4f9a4a') { s.add(cil(0.16 * k, 0.22 * k, 2.2 * k, '#8a5a34', x, 1.1 * k, z, 8)); s.add(malla(new THREE.IcosahedronGeometry(1.4 * k, 1), c, x, 3.0 * k, z)); }
function silla(s, x, z, ry, c = '#7a4a26') { const g = new THREE.Group(); g.add(caja(0.5, 0.06, 0.5, c, 0, 0.5, 0)); g.add(caja(0.5, 0.6, 0.06, c, 0, 0.84, -0.24)); for (const a of [-0.2, 0.2]) for (const b of [-0.2, 0.2]) g.add(caja(0.05, 0.5, 0.05, c, a, 0.25, b)); g.position.set(x, 0, z); g.rotation.y = ry; s.add(g); return g; }
function bombilla(s, x, y, z, c = '#ffd27a', k = 8) { s.add(cil(0.01, 0.01, 0.8, '#2a2020', x, y + 0.5, z, 6)); s.add(esf(0.1, luz('#fff0c0'), x, y, z, 12)); s.add(brillo(c, 1.4, x, y, z, 0.8)); return foco(s, c, k, x, y - 0.1, z, 9); }
function cielo(s, c1, c2, r = 180) {   // cupula de cielo pintada (para sitios abiertos que no usan el cielo de la hora)
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), new THREE.MeshBasicMaterial({side: THREE.BackSide, fog: false, map: tex(8, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, c1); gr.addColorStop(1, c2); g.fillStyle = gr; g.fillRect(0, 0, w, h); })})); s.add(m); return m;
}

export function bano() {
  const s = habitacion(7, 6, 3.6, '#e8eef0', '#bfe4dc', '#cfeae4');
  s.add(plano(7, 1.6, azulejos(7, 1.6, '#f4fbfa', '#e2f2ee', 14), 0, 0.8, -2.88));
  s.add(caja(2.4, 0.9, 0.7, '#f4f4f0', -0.8, 0.45, -2.55)); s.add(caja(2.5, 0.08, 0.8, '#ffffff', -0.8, 0.92, -2.55)); s.add(cil(0.3, 0.22, 0.12, '#dfe8ea', -0.8, 0.94, -2.5, 20));
  const espejo = caja(1.6, 1.2, 0.04, luz('#cfe8f0'), -0.8, 2.0, -2.86, false); s.add(espejo); s.add(caja(1.72, 1.32, 0.03, '#9ab0b8', -0.8, 2.0, -2.88));
  for (const [x, c] of [[-1.6, '#f0d8c8'], [-1.35, '#6ac8ff'], [0.2, '#ff7a2e']]) s.add(cil(0.07, 0.07, 0.24, c, x, 1.08, -2.6, 10));
  s.add(caja(0.08, 2.6, 2.2, '#5ab0c8', 2.2, 1.6, -1.6)); for (let i = 0; i < 7; i++) s.add(caja(0.1, 2.6, 0.06, '#8ad0e0', 2.18, 1.6, -2.6 + i * 0.33));
  s.add(caja(1.4, 0.5, 2.2, '#f4f4f0', 2.9, 0.25, -1.6)); s.add(caja(0.6, 0.9, 0.05, '#ff9a6a', 1.2, 1.7, -2.86)); s.add(caja(0.7, 0.4, 0.5, '#ffffff', -3.0, 0.2, -0.4));
  s.add(caja(1.2, 0.05, 0.6, luz('#f8ffff'), -0.8, 3.5, -1.2, false)); foco(s, '#f4fbff', 6, -0.8, 3.1, -1.0, 8);
  s.userData.camaras = {general: {de: [2.4, 2.2, 3.8], a: [1.8, 2.0, 3.2], mira: [-0.8, 1.4, -2.2], fov: 42}, espejo: {de: [-0.4, 1.8, 0.4], a: [-0.6, 1.8, 0.1], mira: [-0.8, 1.7, -2.9], fov: 40}, ducha: {de: [-2.6, 1.9, 2.4], a: [-2.2, 1.9, 2.0], mira: [2.0, 1.4, -1.6], fov: 42}};
  s.userData.marcas = {lavabo: {p: [-0.8, 0, -1.7], ry: PI}, espejo: {p: [-0.8, 0, -1.7], ry: 0}, ducha: {p: [2.9, 0.5, -1.4], ry: -0.4}, puerta: {p: [-2.6, 0, 1.6], ry: 0.8}, centro: {p: [0.4, 0, 0.6], ry: 0}};
  return s;
}

export function metro() {
  const s = escenario({n0: 18, n1: 90, sombra: 26, interior: true});
  s.add(caja(80, 0.2, 7, '#a8a49a', 0, -0.1, 1.5)); s.add(caja(80, 0.06, 0.4, luz('#f4c233'), 0, 0.02, -1.6, false));
  s.add(caja(80, 1.2, 4, '#3a3a40', 0, -1.2, -4)); for (const z of [-3.2, -4.8]) s.add(caja(80, 0.1, 0.12, '#8a8a92', 0, -0.55, z, false));
  const az = azulejos(16, 5, '#ece8dc', '#d8d0c0', 16); az.wrapS = THREE.RepeatWrapping; az.repeat.set(5, 1); s.add(plano(80, 5, az, 0, 1.9, -6)); s.add(caja(80, 0.5, 0.1, '#2a6ab0', 0, 2.4, -5.94));
  s.add(caja(80, 0.3, 14, '#5a5a62', 0, 4.4, -1)); for (let x = -30; x <= 30; x += 6) { s.add(caja(2.6, 0.06, 0.5, luz('#f4fcff'), x, 4.24, 1.2, false)); }
  for (let x = -20; x <= 20; x += 10) foco(s, '#eaf4ff', 10, x, 3.8, 1.5, 11);
  s.add(letrero(3, 0.6, 'CENTRAL', '#2a6ab0', '#ffffff', -4, 3.0, -5.9)); s.add(letrero(1.6, 0.6, '2 min', '#16181c', '#f4c233', 4, 3.2, -1.0));
  for (const x of [-8, 8]) { s.add(caja(2.4, 0.08, 0.5, '#c8504a', x, 0.5, 3.6)); s.add(caja(2.4, 0.5, 0.08, '#c8504a', x, 0.8, 3.86)); }
  s.add(cil(0.25, 0.25, 4.4, '#d8d0c0', -2, 2.2, 3.0, 12)); s.add(cil(0.25, 0.25, 4.4, '#d8d0c0', 12, 2.2, 3.0, 12));
  const tren = new THREE.Group(); for (let i = 0; i < 4; i++) { const v = new THREE.Group(); v.add(caja(11.6, 2.8, 2.6, '#d8dce0', 0, 1.0, 0)); v.add(caja(11.6, 0.3, 2.62, '#2a6ab0', 0, 0.3, 0)); for (let k = -2; k <= 2; k++) v.add(caja(1.4, 0.9, 0.04, luz('#fff4d0'), k * 2.2, 1.5, 1.32, false)); v.position.x = i * 12; tren.add(v); } tren.position.set(-60, -0.6, -4); s.add(tren);
  s.userData.mueve = (t, o = {}) => { tren.visible = o.tren !== false; tren.position.x = o.tren === 'parado' ? -18 : -70 + ((t * 14) % 120); };
  s.userData.camaras = {general: {de: [6, 2.4, 7.5], a: [4.8, 2.2, 6.6], mira: [-2, 1.4, -2], fov: 44}, anden: {de: [-12, 1.7, 2.2], a: [-10.6, 1.7, 2.0], mira: [6, 1.4, 0.6], fov: 40}, vias: {de: [3, 1.2, 3.4], a: [2.4, 1.3, 2.8], mira: [-6, 0.4, -4], fov: 42}};
  s.userData.marcas = {borde: {p: [0, 0, -0.9], ry: 0}, banco: {p: [-8, 0, 3.3], ry: 0, sentado: 0.55}, banco2: {p: [8, 0, 3.3], ry: 0, sentado: 0.55}, columna: {p: [-1.2, 0, 2.6], ry: -0.4}, lejos: {p: [-10, 0, 1.0], ry: PI / 2}};
  return s;
}

export function azotea() {
  const s = escenario({n0: 40, n1: 200, sombra: 14});
  s.add(caja(14, 0.4, 12, '#8a7a72', 0, -0.2, 0)); for (const [x, z, w, d] of [[0, -6, 14, 0.3], [-7, 0, 0.3, 12], [7, 0, 0.3, 12]]) s.add(caja(w, 0.9, d, '#a8968a', x, 0.45, z));
  const r = rnd(3); for (let i = 0; i < 46; i++) { const x = (r() - 0.5) * 220, z = -30 - r() * 120, h = 10 + r() * 50, w = 6 + r() * 8; const b = caja(w, h, w, ['#3a3448', '#4a3e52', '#2e2a3c'][i % 3], x, h / 2 - 30, z, false); s.add(b); for (let k = 0; k < 4; k++) if (r() < 0.7) s.add(caja(w * 0.6, 0.6, 0.05, luz('#ffc070', 0.9), x, -30 + h * (0.3 + k * 0.15), z + w / 2 + 0.05, false)); }
  s.add(cil(1.1, 1.1, 2.2, '#8a5a34', 4.6, 1.9, -4.2, 16)); for (const [a, b] of [[-0.8, -0.8], [0.8, -0.8], [-0.8, 0.8], [0.8, 0.8]]) s.add(caja(0.12, 0.8, 0.12, '#3a3a44', 4.6 + a, 0.4, -4.2 + b));
  s.add(caja(1.6, 2.6, 1.6, '#9a8a80', -4.8, 1.3, -4.6)); s.add(caja(0.9, 2.0, 0.05, '#5a3a2a', -4.8, 1.0, -3.78));
  const cable = []; for (let i = 0; i < 12; i++) { const x = -6 + i * 1.1, y = 3.0 - Math.sin(i / 11 * PI) * 0.4; cable.push(x); s.add(esf(0.07, luz(['#ffd27a', '#ff7a9a', '#7ad0ff'][i % 3]), x, y, -5.4, 8)); s.add(brillo(['#ffd27a', '#ff7a9a', '#7ad0ff'][i % 3], 0.6, x, y, -5.4, 0.8)); }
  for (const x of [-6.2, 6.2]) s.add(cil(0.05, 0.05, 3.2, '#3a3a44', x, 1.6, -5.4, 6));
  s.add(caja(1.8, 0.4, 0.8, '#6a8fa8', 1.0, 0.2, -1)); s.add(caja(1.8, 0.4, 0.2, '#6a8fa8', 1.0, 0.5, -1.4));
  s.userData.camaras = {general: {de: [3.6, 2.4, 7.4], a: [2.8, 2.2, 6.4], mira: [-0.6, 1.4, -3], fov: 42}, borde: {de: [-2, 1.6, 2.4], a: [-1.6, 1.7, 1.8], mira: [2, 1.0, -30], fov: 40}, alta: {de: [0, 9, 9], a: [0, 7.6, 7.6], mira: [0, 0.5, -2], fov: 44}};
  s.userData.marcas = {borde: {p: [0.4, 0, -5.0], ry: PI}, sofa: {p: [1.0, 0, -0.85], ry: 0, sentado: 0.45}, puerta: {p: [-4.8, 0, -3.2], ry: 0.2}, centro: {p: [-1, 0, 1.4], ry: 0}, deposito: {p: [3.2, 0, -3.0], ry: -0.6}};
  return s;
}

export function bosque() {
  const s = escenario({n0: 10, n1: 55, sombra: 16});
  s.add(caja(120, 0.2, 120, '#4a6a3a', 0, -0.1, 0)); s.add(caja(2.4, 0.02, 120, '#8a7050', 0, 0.01, 0, false));
  const r = rnd(21); for (let i = 0; i < 90; i++) { const x = (r() - 0.5) * 50, z = 8 - r() * 60; if (Math.abs(x) < 2.2) continue; (i % 3 ? pino : arbol)(s, x, z, 0.9 + r() * 1.1, ['#2f6a3a', '#3f7a4a', '#4a8a52'][i % 3]); }
  for (let i = 0; i < 30; i++) s.add(malla(new THREE.IcosahedronGeometry(0.3 + r() * 0.4, 0), ['#3a7a3a', '#5a8a4a'][i % 2], (r() - 0.5) * 20, 0.2, 4 - r() * 30));
  s.add(caja(2.2, 0.4, 0.5, '#6a4430', 2.8, 0.2, -0.6)); s.add(cil(0.28, 0.32, 0.5, '#6a4430', -3.0, 0.25, -2.6, 10));
  const luci = []; for (let i = 0; i < 24; i++) { const b = brillo('#d8ff7a', 0.35, (r() - 0.5) * 12, 0.6 + r() * 2, 2 - r() * 14, 0.9); b.userData.fijo = true; luci.push([b, r() * 6]); s.add(b); }
  s.userData.mueve = t => luci.forEach(([b, f]) => { b.material.opacity = 0.2 + 0.7 * Math.abs(Math.sin(t * 1.3 + f)); b.position.y += Math.sin(t * 0.8 + f) * 0.002; });
  s.userData.camaras = {general: {de: [3, 2.0, 7], a: [2.2, 1.8, 6], mira: [-0.5, 1.4, -2], fov: 42}, camino: {de: [0, 1.5, 8], a: [0, 1.8, 5], mira: [0, 1.6, -20], fov: 46}, bajo: {de: [-2.6, 0.6, 3.2], a: [-2.2, 0.7, 2.8], mira: [1.4, 2.4, -6], fov: 46}};
  s.userData.marcas = {camino: {p: [0, 0, 0], ry: 0}, tronco: {p: [2.8, 0, -0.3], ry: -0.3, sentado: 0.42}, tocon: {p: [-3.0, 0, -2.4], ry: 0.4, sentado: 0.5}, lejos: {p: [0.3, 0, -9], ry: PI}, claro: {p: [-1.4, 0, 2.2], ry: 0.6}};
  return s;
}

export function costa() {
  const s = escenario({n0: 40, n1: 220, sombra: 18});
  s.add(caja(200, 0.2, 40, '#ecd6a4', 0, -0.1, 8)); const mar = new THREE.Mesh(new THREE.PlaneGeometry(400, 200, 60, 20), new THREE.MeshToonMaterial({color: '#3aa0c8', gradientMap: rampa})); mar.rotation.x = -PI / 2; mar.position.set(0, -0.05, -110); s.add(mar);
  const espuma = caja(200, 0.04, 0.6, luz('#f4fbff', 0.9), 0, 0.01, -11.6, false); s.add(espuma);
  const palmera = (x, z, k) => { for (let i = 0; i < 6; i++) { const t = cil(0.16 * k, 0.18 * k, 0.9 * k, '#9a7048', x + i * 0.08 * k, (0.45 + i * 0.85) * k, z, 8); t.rotation.z = -0.08 * i; s.add(t); } for (let i = 0; i < 7; i++) { const h = caja(2.2 * k, 0.05, 0.5 * k, '#3f9a4a', x + 0.5 * k, 5.2 * k, z); h.rotation.set(0, i * 0.9, -0.45); h.geometry.translate(1.0 * k, 0, 0); s.add(h); } };
  palmera(-6, -2, 1); palmera(7.5, -5, 1.2); palmera(-14, -7, 0.9);
  s.add(cil(0.04, 0.04, 2.4, '#f4f0e0', 2.6, 1.2, -1.2, 6)); s.add(malla(new THREE.ConeGeometry(1.5, 0.6, 12, 1, true), new THREE.MeshToonMaterial({color: '#e8603a', gradientMap: rampa, side: THREE.DoubleSide}), 2.6, 2.4, -1.2));
  s.add(caja(1.8, 0.04, 0.8, '#5ab0c8', 2.0, 0.03, 0.2, false)); s.add(caja(0.9, 0.5, 0.6, '#3a7ac8', -1.8, 0.25, 1.2));
  s.add(brillo('#fff0c0', 30, 30, 22, -150, 0.9));
  const pos = mar.geometry.attributes.position, base = Float32Array.from(pos.array);
  s.userData.mueve = t => { for (let i = 0; i < pos.count; i++) pos.array[i * 3 + 2] = base[i * 3 + 2] + Math.sin(base[i * 3] * 0.08 + t * 1.4) * 0.25 + Math.cos(base[i * 3 + 1] * 0.1 + t) * 0.2; pos.needsUpdate = true; espuma.position.z = -11.6 + Math.sin(t * 0.9) * 0.6; };
  s.userData.camaras = {general: {de: [4, 2.4, 9], a: [3, 2.1, 8], mira: [-0.6, 1.2, -4], fov: 42}, mar: {de: [0, 1.6, 4], a: [0, 1.7, 3.2], mira: [0, 1.4, -60], fov: 44}, palmera: {de: [-8.6, 1.8, 3], a: [-8.0, 1.8, 2.4], mira: [0.4, 1.4, -1], fov: 40}};
  s.userData.marcas = {toalla: {p: [2.0, 0, 0.2], ry: 0.2, sentado: 0.1}, sombrilla: {p: [2.8, 0, -0.6], ry: -0.3}, orilla: {p: [-0.6, 0, -9.6], ry: PI}, arena: {p: [-1.2, 0, 2.4], ry: 0.2}, palmera: {p: [-5.0, 0, -1.2], ry: 0.8}};
  return s;
}

export function coche() {
  const s = escenario({n0: 30, n1: 160, sombra: 10});
  const via = new THREE.Group(); s.add(via); via.add(caja(14, 0.2, 400, '#4a4a52', 0, -0.1, -150)); via.add(caja(60, 0.18, 400, '#5a8a4a', -36, -0.12, -150)); via.add(caja(60, 0.18, 400, '#5a8a4a', 36, -0.12, -150));
  const lineas = []; for (let z = 10; z > -300; z -= 8) { const l = caja(0.2, 0.02, 3.4, luz('#f0e8d8', 0.8), 0, 0.01, z, false); via.add(l); lineas.push(l); }
  const r = rnd(8), lados = []; for (let z = 0; z > -300; z -= 10) for (const x of [-11, 11]) { const g = new THREE.Group(); if (r() < 0.6) { g.add(cil(0.2, 0.26, 2.4, '#8a5a34', 0, 1.2, 0, 8)); g.add(malla(new THREE.IcosahedronGeometry(1.6, 1), '#4f9a4a', 0, 3.2, 0)); } else { g.add(cil(0.07, 0.09, 5, '#2a2a30', 0, 2.5, 0, 6)); g.add(esf(0.2, luz('#fff0c0'), 0, 5.0, 0, 10)); } g.position.set(x + (r() - 0.5) * 2, 0, z); via.add(g); lados.push(g); }
  const c = new THREE.Group(); s.add(c);   // el coche por dentro: la camara va en los asientos
  c.add(caja(2.2, 0.5, 1.2, '#2a2a30', 0, 1.0, -1.1)); c.add(caja(2.3, 0.2, 0.3, '#16181c', 0, 1.32, -1.5)); const vol = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.035, 8, 24), mat('#16181c')); vol.position.set(-0.5, 1.45, -0.62); vol.rotation.x = -0.6; c.add(vol);
  for (const x of [-0.5, 0.5]) { c.add(caja(0.7, 0.18, 0.7, '#5a3a30', x, 0.55, 0.3)); c.add(caja(0.7, 0.9, 0.18, '#5a3a30', x, 1.0, 0.72)); }
  c.add(caja(2.4, 0.08, 2.6, '#3a3a40', 0, 2.0, 0.2)); for (const x of [-1.15, 1.15]) { c.add(caja(0.08, 0.9, 0.08, '#2a2a30', x, 1.55, -1.3)); c.add(caja(0.06, 0.5, 2.4, '#3a3a40', x, 0.8, 0.2)); }
  c.add(caja(0.26, 0.1, 0.06, '#16181c', 0, 1.88, -0.9)); const pant = luz('#7ae8ff'); c.add(caja(0.34, 0.22, 0.03, pant, 0.3, 1.22, -0.82, false)); c.add(foco(s, '#ffd8a0', 2.4, 0, 1.9, 0.2, 3));
  c.position.y = 0.2;
  s.userData.mueve = (t, o = {}) => { const v = o.parado ? 0 : (o.vel || 16); via.position.z = (t * v) % 10; c.position.y = 0.2 + Math.sin(t * 9) * 0.008 * (v > 0); };
  s.userData.camaras = {general: {de: [0.1, 1.8, -1.6], a: [0, 1.78, -1.7], mira: [0, 1.5, 0.4], fov: 52}, conductor: {de: [0.6, 1.7, -1.5], a: [0.55, 1.7, -1.6], mira: [-0.5, 1.6, 0.3], fov: 40}, carretera: {de: [0, 1.95, 1.7], a: [0, 1.9, 1.4], mira: [0, 1.4, -8], fov: 50}};
  s.userData.marcas = {conductor: {p: [-0.5, 0.2, 0.3], ry: PI, sentado: 0.6}, copiloto: {p: [0.5, 0.2, 0.3], ry: PI, sentado: 0.6}};
  return s;
}

export function ascensor() {
  const s = habitacion(3.4, 3.2, 3.2, '#5a5a62', '#b8c0c8', '#a8b0b8');
  s.add(caja(3.4, 0.05, 3.2, luz('#f8fcff'), 0, 3.15, 0, false)); foco(s, '#f4f8ff', 5, 0, 2.8, 0, 6);
  s.add(caja(0.05, 0.08, 3.2, '#8a9aa0', -1.6, 0.95, 0)); s.add(caja(0.05, 0.08, 3.2, '#8a9aa0', 1.6, 0.95, 0)); s.add(caja(3.4, 0.08, 0.05, '#8a9aa0', 0, 0.95, -1.5));
  s.add(caja(0.5, 0.9, 0.04, '#3a3a44', 1.58, 1.4, 0.8)); const botones = []; for (let i = 0; i < 8; i++) { const b = esf(0.04, luz(i === 5 ? '#ff9a3a' : '#e8e8e8'), 1.55, 1.1 + Math.floor(i / 2) * 0.16, 0.7 + (i % 2) * 0.18, 8); s.add(b); botones.push(b); }
  const piso = cartel(0.6, 0.3, (g, w, h) => { g.fillStyle = '#16181c'; g.fillRect(0, 0, w, h); }, 0, 2.75, -1.48); s.add(piso);
  const num = tex(256, 128, () => {}); const pantalla = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 0.26), new THREE.MeshBasicMaterial({map: num, transparent: true})); pantalla.position.set(0, 2.75, -1.47); s.add(pantalla);
  s.add(caja(3.0, 2.4, 0.04, luz('#cfd8e0', 0.9), 0, 1.6, -1.56, false));
  let ultimo = -1;
  s.userData.mueve = (t, o = {}) => { const p = Math.max(0, Math.floor((o.planta ?? 3) + t * (o.sube ?? 0.5))); if (p !== ultimo) { ultimo = p; const c = num.image, g = c.getContext('2d'); g.clearRect(0, 0, c.width, c.height); g.fillStyle = '#ff4a36'; g.font = '700 100px Fredoka'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(p), c.width / 2, c.height / 2 + 6); num.needsUpdate = true; } };
  s.userData.camaras = {general: {de: [0.9, 2.2, 3.6], a: [0.7, 2.0, 3.0], mira: [0, 1.4, -0.8], fov: 46}, techo: {de: [0.2, 3.0, 1.4], a: [0.1, 3.0, 1.2], mira: [0, 0.4, -0.6], fov: 60}, botones: {de: [-0.8, 1.6, 1.6], a: [-0.6, 1.6, 1.4], mira: [1.5, 1.4, 0.6], fov: 40}};
  s.userData.marcas = {centro: {p: [0, 0, 0.2], ry: 0}, fondo: {p: [-0.7, 0, -0.9], ry: 0.2}, botones: {p: [0.9, 0, 0.7], ry: PI / 2}, esquina: {p: [-1.0, 0, 0.9], ry: 0.6}};
  return s;
}

export function gimnasio() {
  const s = habitacion(14, 10, 4.6, '#3a3a40', '#d8dce0', '#c8ccd2');
  s.add(caja(12, 2.6, 0.04, luz('#cfe0e8', 0.85), 0, 2.0, -4.86, false)); for (let x = -5; x <= 5; x += 2.5) s.add(caja(1.6, 0.05, 0.6, luz('#f8fcff'), x, 4.56, -1, false));
  for (const x of [-4.5, -2.5]) { s.add(caja(0.9, 0.3, 2.0, '#2a2a30', x, 0.15, -3.0)); s.add(caja(0.8, 0.03, 1.8, '#4a4a52', x, 0.31, -3.0)); s.add(caja(0.06, 1.2, 0.06, '#8a9aa0', x - 0.4, 0.9, -3.9)); s.add(caja(0.06, 1.2, 0.06, '#8a9aa0', x + 0.4, 0.9, -3.9)); s.add(caja(0.9, 0.3, 0.2, '#16181c', x, 1.5, -3.9)); }
  s.add(caja(2.0, 0.08, 0.5, '#5a5a62', 2.4, 0.5, -1.4)); for (const x of [1.6, 3.2]) s.add(caja(0.08, 0.5, 0.08, '#3a3a44', x, 0.25, -1.4));
  const barra = new THREE.Group(); barra.add(cil(0.03, 0.03, 2.2, '#c8d0d8', 0, 0, 0, 8).rotateZ(PI / 2)); for (const x of [-0.95, 0.95]) barra.add(cil(0.3, 0.3, 0.12, '#16181c', x, 0, 0, 16).rotateZ(PI / 2)); barra.position.set(2.4, 1.4, -1.6); s.add(barra);
  for (const x of [1.9, 2.9]) s.add(caja(0.08, 1.4, 0.08, '#8a9aa0', x, 0.7, -1.7));
  s.add(caja(3, 0.4, 0.6, '#3a3a44', 5.4, 0.2, -4.4)); for (let i = 0; i < 6; i++) s.add(caja(0.2, 0.2, 0.36, ['#e8603a', '#37c8b4', '#f4c233'][i % 3], 4.4 + i * 0.4, 0.52, -4.4));
  s.add(letrero(3.4, 0.7, 'NO PAIN NO GAIN', '#e8603a', '#ffffff', 0, 3.8, -4.88));
  s.userData.camaras = {general: {de: [4, 2.6, 6], a: [3.2, 2.3, 5.2], mira: [-0.6, 1.2, -2.6], fov: 44}, cinta: {de: [-1.4, 1.8, 0], a: [-1.6, 1.8, -0.4], mira: [-4.5, 1.2, -3.2], fov: 40}, pesas: {de: [0.4, 1.3, 1.6], a: [0.8, 1.4, 1.2], mira: [2.4, 1.2, -1.6], fov: 40}};
  s.userData.marcas = {cinta: {p: [-4.5, 0.3, -2.8], ry: PI}, cinta2: {p: [-2.5, 0.3, -2.8], ry: PI}, banco: {p: [2.4, 0, -1.4], ry: 0, sentado: 0.55}, espejo: {p: [0, 0, -3.6], ry: PI}, centro: {p: [0, 0, 1], ry: 0}};
  return s;
}

export function aeropuerto() {
  const s = escenario({n0: 30, n1: 140, sombra: 26, interior: true});
  s.add(caja(40, 0.2, 24, '#c8ccd0', 0, -0.1, 0)); const techo = caja(40, 0.2, 24, '#eef2f4', 0, 6, 0, false); techo.castShadow = false; s.add(techo);
  const cristal = luz('#cfeaff'); s.userData.cristales.push(cristal); s.add(caja(40, 5.8, 0.1, cristal, 0, 2.9, -12, false)); for (let x = -18; x <= 18; x += 4) s.add(caja(0.2, 6, 0.3, '#5a6a72', x, 3, -11.9));
  s.add(caja(200, 0.1, 80, '#5a5a62', 0, -0.3, -60)); for (let x = -60; x < 60; x += 10) s.add(caja(5, 0.02, 0.3, luz('#f4c233'), x, -0.24, -30, false));
  const avion = new THREE.Group(); avion.add(cil(1.6, 1.6, 26, '#f4f6f8', 0, 0, 0, 16).rotateZ(PI / 2)); avion.add(malla(new THREE.ConeGeometry(1.6, 4, 16), '#f4f6f8', 15, 0, 0).rotateZ(-PI / 2)); avion.add(caja(5, 0.3, 26, '#dfe4e8', -1, -0.5, 0)); avion.add(caja(3, 4, 0.3, '#e8603a', -12, 2.4, 0)); for (let i = -9; i < 11; i += 1.4) avion.add(caja(0.5, 0.4, 0.05, luz('#2a3a54'), i, 0.5, 1.58, false));
  avion.position.set(0, 2, -40); s.add(avion);
  const fila = (z, c) => { for (let i = 0; i < 8; i++) { s.add(caja(0.6, 0.08, 0.6, c, -6 + i * 0.7, 0.5, z)); s.add(caja(0.6, 0.6, 0.08, c, -6 + i * 0.7, 0.8, z - 0.3)); } s.add(caja(5.6, 0.06, 0.2, '#8a9aa0', -3.55, 0.2, z)); };
  fila(-2, '#2a6ab0'); fila(1.5, '#2a6ab0'); fila(5, '#2a6ab0');
  s.add(caja(4.6, 1.6, 0.2, '#16181c', 6, 4.2, -8)); s.add(cartel(4.4, 1.4, (g, w, h) => { g.fillStyle = '#16181c'; g.fillRect(0, 0, w, h); g.font = '700 40px Fredoka'; const v = [['LONDON', 'ON TIME', '#62e08a'], ['TOKYO', 'DELAYED', '#ff6a4a'], ['NEW YORK', 'BOARDING', '#f4c233'], ['PARIS', 'CANCELLED', '#ff3a3a']]; v.forEach(([a, b, c], i) => { g.fillStyle = '#f4f0e0'; g.fillText(a, 24, 50 + i * 44); g.fillStyle = c; g.fillText(b, 300, 50 + i * 44); }); }, 6, 4.2, -7.88));
  for (let x = -12; x <= 12; x += 6) s.add(caja(3, 0.05, 1, luz('#f8fcff'), x, 5.9, 0, false));
  s.userData.mueve = (t, o = {}) => { avion.position.x = o.avion === 'quieto' ? 0 : -60 + ((t * 6) % 120); };
  s.userData.camaras = {general: {de: [7, 2.6, 9], a: [6, 2.4, 8], mira: [-2, 1.6, -4], fov: 44}, pista: {de: [-2, 1.7, 0], a: [-1.6, 1.8, -0.6], mira: [2, 2.2, -40], fov: 40}, panel: {de: [2, 1.6, -3], a: [2.4, 1.7, -3.4], mira: [6, 4.0, -8], fov: 42}};
  s.userData.marcas = {asiento: {p: [-4.6, 0, -1.7], ry: 0, sentado: 0.5}, asiento2: {p: [-3.9, 0, -1.7], ry: 0, sentado: 0.5}, cristal: {p: [0, 0, -10.6], ry: PI}, panel: {p: [5, 0, -6], ry: PI - 0.3}, maleta: {p: [3, 0, 2], ry: -0.6}};
  return s;
}

export function biblioteca() {
  const s = habitacion(13, 11, 5.4, '#8a5a3a', '#c8a888', '#b89878');
  const r = rnd(14), lib = ['#c8504a', '#37a8b4', '#f4c233', '#5a8a4a', '#8a6fd0', '#e8a05a', '#f0d8c8'];
  const estante = (x, z, ry) => { const g = new THREE.Group(); g.add(caja(3.2, 4.6, 0.5, '#5a3424', 0, 2.3, 0)); for (let j = 0; j < 6; j++) { g.add(caja(3.0, 0.05, 0.45, '#4a2a1c', 0, 0.3 + j * 0.75, 0.02)); let x0 = -1.4; while (x0 < 1.4) { const w = 0.08 + r() * 0.08, h = 0.45 + r() * 0.2; g.add(caja(w, h, 0.34, lib[Math.floor(r() * lib.length)], x0 + w / 2, 0.33 + j * 0.75 + h / 2, 0.06, false)); x0 += w + 0.01; } } g.position.set(x, 0, z); g.rotation.y = ry; s.add(g); };
  for (const x of [-4.5, -1.2, 2.1, 5.2]) estante(x, -5.1, 0); for (const z of [-2, 1.4]) { estante(-6.2, z, PI / 2); estante(6.2, z, -PI / 2); }
  s.add(caja(3.6, 0.1, 1.4, '#7a4a26', 0, 0.9, -0.6)); for (const a of [-1.6, 1.6]) s.add(caja(0.1, 0.9, 1.2, '#5a3424', a, 0.45, -0.6)); silla(s, -0.9, 0.4, PI); silla(s, 0.9, 0.4, PI); silla(s, 0, -1.6, 0);
  for (const x of [-1.1, 1.1]) { s.add(cil(0.03, 0.03, 0.4, '#3a3a2a', x, 1.15, -0.8, 6)); s.add(malla(new THREE.ConeGeometry(0.2, 0.18, 16, 1, true), new THREE.MeshToonMaterial({color: '#3a8a5a', gradientMap: rampa, side: THREE.DoubleSide}), x, 1.38, -0.8)); s.add(brillo('#ffd9a0', 1.0, x, 1.3, -0.8, 0.8)); foco(s, '#ffcf8a', 4, x, 1.3, -0.6, 5); }
  s.add(caja(0.5, 0.06, 0.36, '#f0e0c8', -0.4, 0.97, -0.4)); s.add(caja(0.5, 0.06, 0.36, '#c8504a', 0.6, 0.97, -0.6));
  s.userData.camaras = {general: {de: [4, 3.0, 6.4], a: [3.2, 2.7, 5.6], mira: [-0.4, 1.6, -2], fov: 44}, mesa: {de: [0, 1.8, 2.6], a: [0, 1.7, 2.0], mira: [0, 1.1, -1.2], fov: 40}, pasillo: {de: [-3, 1.7, 3], a: [-3, 1.8, 2.2], mira: [-3, 2.0, -5], fov: 44}};
  s.userData.marcas = {mesa: {p: [-0.9, 0, 0.42], ry: PI, sentado: 0.55}, mesa2: {p: [0.9, 0, 0.42], ry: PI, sentado: 0.55}, frente: {p: [0, 0, -1.62], ry: 0, sentado: 0.55}, estante: {p: [-3, 0, -4.2], ry: PI}, pasillo: {p: [-3, 0, 0.4], ry: 0}};
  return s;
}

export function fiesta() {
  const s = habitacion(14, 11, 4.6, '#16141e', '#2a1e3a', '#241a30');
  const pista = [], cols = ['#ff3ab0', '#3ae0ff', '#ffe23a', '#8a5aff', '#3aff8a']; for (let i = -3; i <= 3; i++) for (let j = -2; j <= 2; j++) { const m = luz(cols[(i + j + 10) % 5], 0.7); pista.push([m, i, j]); s.add(caja(1.08, 0.04, 1.08, m, i * 1.1, 0.02, j * 1.1 - 0.4, false)); }
  const bola = esf(0.5, new THREE.MeshToonMaterial({color: '#e8eef4', gradientMap: rampa, emissive: '#8a8a9a', emissiveIntensity: 0.4}), 0, 3.8, -0.6, 10); s.add(bola); s.add(brillo('#ffffff', 2.5, 0, 3.8, -0.6, 0.6));
  s.add(caja(3.6, 1.1, 1.0, '#2a2a34', 0, 0.55, -4.6)); s.add(caja(3.6, 0.06, 1.0, luz('#3ae0ff', 0.8), 0, 1.12, -4.6, false)); for (const x of [-1.0, 1.0]) s.add(cil(0.3, 0.3, 0.04, '#16181c', x, 1.17, -4.6, 18));
  for (const x of [-6, 6]) { s.add(caja(1.0, 2.0, 0.9, '#16181c', x, 1.0, -4.5)); for (const y of [0.6, 1.4]) { const c = cil(0.3, 0.3, 0.05, '#3a3a44', x, y, -4.04, 18); c.rotation.x = PI / 2; s.add(c); } }
  s.add(letrero(4, 0.8, 'PARTY', '#16141e', '#ff3ab0', 0, 3.4, -5.38));
  const conos = [0, 1, 2, 3].map(i => { const c = new THREE.Mesh(new THREE.ConeGeometry(1.2, 4.2, 18, 1, true), new THREE.MeshBasicMaterial({color: cols[i], transparent: true, opacity: 0.18, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide})); c.userData.haz = true; c.userData.fijo = true; c.position.set(-4.5 + i * 3, 2.4, -2); s.add(c); return c; });
  s.userData.mueve = t => { pista.forEach(([m, i, j]) => m.color.set(cols[(i + j + Math.floor(t * 2.5) + 10) % 5]).multiplyScalar(0.7)); bola.rotation.y = t * 1.2; conos.forEach((c, i) => { c.rotation.z = Math.sin(t * 1.4 + i) * 0.5; c.rotation.x = Math.cos(t * 1.1 + i) * 0.3; }); };
  s.userData.camaras = {general: {de: [4.4, 2.6, 6.6], a: [3.6, 2.4, 5.8], mira: [0, 1.4, -1.4], fov: 44}, dj: {de: [0, 1.8, 0.8], a: [0, 1.8, 0.3], mira: [0, 1.4, -4.6], fov: 40}, pista: {de: [-4.6, 3.4, 3.2], a: [-4, 3.2, 2.8], mira: [0, 0.6, -0.6], fov: 46}};
  s.userData.marcas = {pista: {p: [0, 0, -0.4], ry: 0}, pista2: {p: [1.3, 0, 0.2], ry: -0.6}, pista3: {p: [-1.3, 0, 0.1], ry: 0.6}, dj: {p: [0, 0, -5.3], ry: 0}, barra: {p: [-5.4, 0, 2.2], ry: 1.2}};
  return s;
}

export function desierto() {
  const s = escenario({n0: 50, n1: 260, sombra: 20});
  const suelo = new THREE.Mesh(new THREE.PlaneGeometry(400, 400, 80, 80), mat('#e8b878')); suelo.rotation.x = -PI / 2; suelo.receiveShadow = true;
  const p = suelo.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), d = Math.hypot(x, y); p.setZ(i, d < 12 ? 0 : Math.sin(x * 0.05) * 3 + Math.cos(y * 0.07 + x * 0.02) * 4 * Math.min(1, (d - 12) / 30)); } suelo.geometry.computeVertexNormals(); s.add(suelo);
  const cactus = (x, z, k) => { s.add(cil(0.3 * k, 0.32 * k, 3 * k, '#4a8a4a', x, 1.5 * k, z, 10)); s.add(esf(0.3 * k, '#4a8a4a', x, 3 * k, z, 10)); for (const sx of [-1, 1]) { s.add(cil(0.2 * k, 0.2 * k, 0.8 * k, '#4a8a4a', x + sx * 0.5 * k, 1.4 * k, z, 8).rotateZ(sx * PI / 2)); s.add(cil(0.2 * k, 0.2 * k, 1.0 * k, '#4a8a4a', x + sx * 0.85 * k, 1.9 * k, z, 8)); } };
  cactus(-5, -4, 1); cactus(8, -12, 1.4); cactus(-14, -20, 1.2); for (let i = 0; i < 12; i++) s.add(malla(new THREE.DodecahedronGeometry(0.3 + (i % 3) * 0.3, 0), '#b8885a', -10 + i * 2.2, 0.2, -2 - (i % 4) * 3));
  s.add(caja(0.5, 0.4, 0.3, '#f0e0c8', 1.6, 0.2, 0.6)); s.add(brillo('#fff4c0', 40, 0, 40, -160, 0.95));
  s.userData.camaras = {general: {de: [4, 2.2, 9], a: [3, 2.0, 8], mira: [-0.4, 1.4, -6], fov: 42}, horizonte: {de: [0, 1.2, 5], a: [0, 1.3, 4], mira: [0, 2.0, -80], fov: 44}, bajo: {de: [-3, 0.5, 3.4], a: [-2.6, 0.6, 3], mira: [1, 2.2, -4], fov: 46}};
  s.userData.marcas = {centro: {p: [0, 0, 0], ry: 0}, cactus: {p: [-4, 0, -3.2], ry: 0.6}, lejos: {p: [2, 0, -14], ry: PI}, roca: {p: [1.6, 0, 0.6], ry: -0.4, sentado: 0.3}};
  return s;
}

export function nieve() {
  const s = escenario({n0: 30, n1: 160, sombra: 20});
  const suelo = new THREE.Mesh(new THREE.PlaneGeometry(300, 300, 60, 60), mat('#f4f8ff')); suelo.rotation.x = -PI / 2; suelo.receiveShadow = true;
  const p = suelo.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, y > 30 ? (y - 30) * 0.4 + Math.sin(x * 0.08) * 4 : Math.sin(x * 0.2 + y * 0.1) * 0.15); } suelo.geometry.computeVertexNormals(); s.add(suelo);
  const r = rnd(41); for (let i = 0; i < 46; i++) { const x = (r() - 0.5) * 60, z = 4 - r() * 50; if (Math.abs(x) < 3 && z > -8) continue; pino(s, x, z, 0.9 + r() * 1.2, '#2f5a44', true); }
  const cab = new THREE.Group(); cab.add(caja(4, 2.6, 3.4, '#8a5a34', 0, 1.3, 0)); for (const sx of [-1, 1]) { const t = caja(2.6, 0.2, 3.8, '#f4f8ff', sx * 1.05, 3.1, 0); t.rotation.z = -sx * 0.6; cab.add(t); } cab.add(caja(0.9, 1.6, 0.05, '#5a3424', -0.8, 0.8, 1.72)); cab.add(caja(0.9, 0.7, 0.05, luz('#ffc060'), 0.9, 1.4, 1.72, false)); cab.add(cil(0.25, 0.25, 1.4, '#6a6a72', 1.2, 3.4, -0.6, 8)); cab.position.set(-4.5, 0, -7); s.add(cab); foco(s, '#ffb050', 6, -3.6, 1.4, -5, 6);
  s.add(esf(0.45, '#ffffff', 2.4, 0.45, -0.6, 16)); s.add(esf(0.34, '#ffffff', 2.4, 1.1, -0.6, 16)); s.add(esf(0.24, '#ffffff', 2.4, 1.6, -0.6, 16)); s.add(caja(0.06, 0.06, 0.22, '#ff7a2e', 2.4, 1.6, -0.36));
  s.userData.camaras = {general: {de: [4, 2.2, 8], a: [3, 2.0, 7], mira: [-1.2, 1.4, -4], fov: 42}, cabana: {de: [0, 1.7, -1], a: [-0.6, 1.7, -1.6], mira: [-4.5, 1.4, -7], fov: 40}, montana: {de: [0, 1.4, 5], a: [0, 1.6, 4], mira: [0, 8, -60], fov: 44}};
  s.userData.marcas = {centro: {p: [0, 0, 0], ry: 0}, cabana: {p: [-5.3, 0, -4.9], ry: 0.2}, muneco: {p: [1.6, 0, 0.2], ry: -0.8}, lejos: {p: [1, 0, -12], ry: PI}};
  return s;
}

export function espacio() {
  const s = escenario({n0: 300, n1: 900, sombra: 12});
  s.background = null; const est = []; const r = rnd(77), geo = new THREE.BufferGeometry(); for (let i = 0; i < 1500; i++) { const a = r() * PI * 2, b = Math.acos(2 * r() - 1), R = 400; est.push(R * Math.sin(b) * Math.cos(a), R * Math.cos(b), R * Math.sin(b) * Math.sin(a)); }
  geo.setAttribute('position', new THREE.Float32BufferAttribute(est, 3)); const puntos = new THREE.Points(geo, new THREE.PointsMaterial({color: '#ffffff', size: 1.6, sizeAttenuation: false, fog: false})); s.add(puntos);
  const fondo = new THREE.Mesh(new THREE.SphereGeometry(450, 16, 12), new THREE.MeshBasicMaterial({color: '#05060f', side: THREE.BackSide, fog: false})); s.add(fondo);
  const planeta = new THREE.Mesh(new THREE.SphereGeometry(60, 48, 32), new THREE.MeshToonMaterial({gradientMap: rampa, map: tex(512, 256, (g, w, h) => { g.fillStyle = '#2a7ad8'; g.fillRect(0, 0, w, h); const q = rnd(5); g.fillStyle = '#4ab85a'; for (let i = 0; i < 40; i++) { g.beginPath(); g.ellipse(q() * w, h * 0.2 + q() * h * 0.6, 10 + q() * 40, 6 + q() * 20, q() * 3, 0, 7); g.fill(); } g.fillStyle = 'rgba(255,255,255,.6)'; for (let i = 0; i < 30; i++) { g.beginPath(); g.ellipse(q() * w, q() * h, 20 + q() * 50, 3 + q() * 6, 0, 0, 7); g.fill(); } })}));
  planeta.position.set(0, -68, -40); s.add(planeta); s.add(brillo('#7ac8ff', 150, 0, -68, -40, 0.35));
  const est2 = new THREE.Group(); est2.add(caja(7, 0.3, 4, '#c8d0d8', 0, -0.15, 0)); for (const x of [-3.4, 3.4]) est2.add(caja(0.1, 1.0, 4, '#8a9aa0', x, 0.5, 0)); est2.add(caja(7, 1.0, 0.1, '#8a9aa0', 0, 0.5, -2)); for (const x of [-6, 6]) { est2.add(caja(4, 0.06, 2, '#2a4a8a', x * 1.2, 0.6, -1)); } s.add(est2);
  s.add(brillo('#fff4e0', 18, 80, 30, -200, 1));
  s.userData.mueve = t => { planeta.rotation.y = t * 0.03; puntos.rotation.y = t * 0.004; };
  s.userData.camaras = {general: {de: [3, 2.2, 7], a: [2.4, 2.0, 6.2], mira: [-0.4, 0.8, -4], fov: 46}, planeta: {de: [0, 2.6, 3], a: [0, 2.4, 2.2], mira: [0, -20, -40], fov: 50}, lado: {de: [-6, 1.4, 2], a: [-5.4, 1.5, 1.6], mira: [2, 1.0, -2], fov: 42}};
  s.userData.marcas = {borde: {p: [0, 0, 1.4], ry: PI}, centro: {p: [0, 0, 0], ry: 0}, pared: {p: [-2.4, 0, -1.4], ry: 0.4}, flota: {p: [1.6, 1.4, -0.6], ry: -0.5}};
  return s;
}

export function callejon() {
  const s = escenario({n0: 12, n1: 60, sombra: 14});
  s.add(caja(6, 0.2, 60, '#3a3a40', 0, -0.1, -20)); const ladr = tex(256, 256, (g, w, h) => { g.fillStyle = '#5a3a34'; g.fillRect(0, 0, w, h); g.fillStyle = '#7a4a3a'; for (let j = 0; j < 16; j++) for (let i = 0; i < 8; i++) g.fillRect(i * 32 + (j % 2) * 16, j * 16, 29, 13); });
  ladr.wrapS = ladr.wrapT = THREE.RepeatWrapping; ladr.repeat.set(10, 3);
  for (const x of [-3, 3]) { const m = plano(60, 12, ladr, x, 6, -20, 0, x < 0 ? PI / 2 : -PI / 2); s.add(m); }
  s.add(caja(1.8, 1.3, 1.1, '#2a5a3a', -2.0, 0.65, -3)); s.add(caja(1.9, 0.1, 1.2, '#1a3a2a', -2.0, 1.35, -3)); for (let i = 0; i < 4; i++) s.add(caja(0.5, 0.4, 0.5, ['#8a6a4a', '#6a5a4a'][i % 2], 2.0 - (i % 2) * 0.4, 0.2 + Math.floor(i / 2) * 0.4, -6 - i * 0.6));
  for (let k = 0; k < 3; k++) { const y = 3 + k * 2.6; s.add(caja(1.2, 0.06, 2.4, '#2a2a30', 2.4, y, -9)); for (let i = 0; i < 8; i++) s.add(caja(1.2, 0.03, 0.03, '#2a2a30', 2.4, y + 0.9, -10.2 + i * 0.34)); }
  const neon = letrero(2.2, 0.7, 'OPEN 24H', '#16141e', '#ff3aa0', -2.88, 3.4, -10, PI / 2); s.add(neon); s.add(brillo('#ff3aa0', 3, -2.6, 3.4, -10, 0.7)); foco(s, '#ff3aa0', 6, -2.2, 3.2, -10, 8);
  bombilla(s, 2.6, 3.6, -2, '#ffd27a', 7); s.add(caja(0.4, 0.3, 0.3, '#6a6a72', 2.85, 3.8, -2));
  const charco = new THREE.Mesh(new THREE.CircleGeometry(1.2, 24), new THREE.MeshBasicMaterial({color: '#3a4a6a', transparent: true, opacity: 0.6})); charco.rotation.x = -PI / 2; charco.position.set(0.4, 0.01, -1.2); s.add(charco);
  s.userData.camaras = {general: {de: [1.2, 2.0, 6], a: [1.0, 1.9, 5], mira: [-0.2, 1.4, -6], fov: 42}, alta: {de: [2.2, 7, 2], a: [2.0, 6.5, 1.6], mira: [-0.4, 0, -4], fov: 46}, fondo: {de: [-1.2, 1.6, -14], a: [-1, 1.7, -13], mira: [0.4, 1.4, 0], fov: 42}};
  s.userData.marcas = {centro: {p: [0, 0, -1], ry: 0}, contenedor: {p: [-1.6, 0, -1.9], ry: 0.4}, cajas: {p: [1.3, 0, -5.2], ry: -0.5}, fondo: {p: [-0.4, 0, -10], ry: 0}, pared: {p: [2.3, 0, -1.4], ry: -PI / 2}};
  return s;
}

export function pasillo() {
  const s = habitacion(5, 30, 3.6, '#b8a888', '#e8e0cc', '#dcd0b8');
  const r = rnd(9); for (const x of [-2.3, 2.3]) for (let z = 12; z > -14; z -= 0.75) { const c = ['#2a6ab0', '#c8504a', '#37a8b4', '#f4c233'][Math.floor(r() * 4)]; s.add(caja(0.35, 1.9, 0.7, c, x, 0.95, z)); s.add(caja(0.02, 0.2, 0.3, '#16181c', x + (x < 0 ? 0.18 : -0.18), 1.6, z)); }
  for (let z = 12; z > -14; z -= 3) s.add(caja(1.6, 0.05, 0.5, luz('#f8fcff'), 0, 3.56, z, false)); for (let z = 6; z > -14; z -= 8) foco(s, '#f4f8ff', 6, 0, 3.2, z, 9);
  s.add(caja(1.8, 2.6, 0.1, '#5a8a98', 0, 1.3, -14.9)); s.add(letrero(1.4, 0.4, 'EXIT', '#2a8a4a', '#ffffff', 0, 3.0, -14.85)); s.add(letrero(1.6, 0.5, 'ROOM 12', '#f4f0e0', '#2a1a14', 2.24, 2.4, -4, -PI / 2));
  s.userData.camaras = {general: {de: [0.9, 1.9, 9], a: [0.8, 1.8, 7.6], mira: [-0.2, 1.4, -10], fov: 46}, taquilla: {de: [-0.4, 1.7, 1.6], a: [-0.2, 1.7, 1.2], mira: [2.2, 1.5, -1.4], fov: 40}, fondo: {de: [0, 1.7, -12], a: [0, 1.7, -11], mira: [0, 1.4, 6], fov: 44}};
  s.userData.marcas = {centro: {p: [0, 0, 0], ry: 0}, taquilla: {p: [1.6, 0, -1.4], ry: -PI / 2}, taquilla2: {p: [-1.6, 0, 0.6], ry: PI / 2}, fondo: {p: [0, 0, -11], ry: 0}, lejos: {p: [-0.4, 0, -6], ry: PI}};
  return s;
}

export function sotano() {
  const s = habitacion(9, 8, 3.2, '#5a5a56', '#7a7a72', '#6a6a64');
  s.add(cil(0.7, 0.7, 2.4, '#8a6a4a', 3, 1.2, -2.8, 16)); s.add(cil(0.12, 0.12, 2.0, '#8a8a92', 3, 2.6, -2.8, 8)); for (let i = 0; i < 4; i++) s.add(cil(0.06, 0.06, 9, '#8a8a92', 0, 2.7 - i * 0.12, -3.7 + i * 0.1, 6).rotateZ(PI / 2));
  for (let i = 0; i < 6; i++) s.add(caja(0.8, 0.6, 0.6, ['#a8885a', '#8a6a4a'][i % 2], -3.4 + (i % 3) * 0.85, 0.3 + Math.floor(i / 3) * 0.6, -3.3));
  s.add(caja(1.6, 1.6, 0.05, '#3a3a40', -1.2, 2.6, -3.88)); s.add(caja(1.4, 0.4, 0.04, luz('#3a4a6a'), -1.2, 2.9, -3.85, false));
  for (let i = 0; i < 7; i++) s.add(caja(1.2, 0.14, 0.4, '#5a4030', 3.6, 0.1 + i * 0.4, 1.4 - i * 0.35));
  const l = bombilla(s, 0, 2.4, -0.6, '#ffc870', 9);
  s.userData.mueve = (t, o = {}) => { l.intensity = 9 * (o.apagon ? 0 : 1) * (0.9 + 0.1 * Math.sin(t * 6)); };
  s.userData.camaras = {general: {de: [3.2, 2.2, 4.4], a: [2.6, 2.0, 3.6], mira: [-0.6, 1.0, -2], fov: 42}, escalera: {de: [3.4, 3.0, 2.6], a: [3.2, 2.8, 2.2], mira: [-1, 0.8, -1], fov: 46}, cajas: {de: [-0.6, 1.4, 1.2], a: [-0.8, 1.4, 0.8], mira: [-3, 0.8, -3.2], fov: 40}};
  s.userData.marcas = {centro: {p: [0, 0, 0], ry: 0}, cajas: {p: [-2.6, 0, -2.2], ry: PI}, caldera: {p: [2.0, 0, -1.6], ry: -0.8}, escalera: {p: [3.4, 0, 2.0], ry: PI}};
  return s;
}

export function interrogatorio() {
  const s = habitacion(7, 7, 3.4, '#4a4a50', '#8a8a86', '#7a7a76');
  s.add(caja(2.2, 0.08, 1.2, '#8a8a92', 0, 0.85, -0.8)); for (const [a, b] of [[-1, -0.5], [1, -0.5], [-1, 0.5], [1, 0.5]]) s.add(caja(0.06, 0.85, 0.06, '#5a5a62', a, 0.42, -0.8 + b));
  silla(s, 0, 0.1, PI, '#5a5a62'); silla(s, 0, -1.7, 0, '#5a5a62');
  s.add(caja(3.6, 1.6, 0.05, luz('#1a2028'), 0, 1.8, -3.38, false)); s.add(caja(3.8, 1.8, 0.04, '#3a3a40', 0, 1.8, -3.42));
  s.add(caja(0.3, 0.04, 0.4, '#f0e0c8', -0.4, 0.9, -0.8)); s.add(caja(0.2, 0.12, 0.3, '#16181c', 0.5, 0.92, -0.8));
  s.add(cil(0.01, 0.01, 1.4, '#16181c', 0, 2.7, -0.8, 6)); s.add(malla(new THREE.ConeGeometry(0.35, 0.3, 16, 1, true), new THREE.MeshToonMaterial({color: '#3a3a40', gradientMap: rampa, side: THREE.DoubleSide}), 0, 2.0, -0.8)); s.add(brillo('#fff4d0', 1.2, 0, 1.9, -0.8, 0.8));
  const sp = new THREE.SpotLight('#fff4d0', 40, 6, 0.6, 0.5, 1.2); sp.position.set(0, 1.9, -0.8); sp.target.position.set(0, 0, -0.8); sp.castShadow = true; s.add(sp, sp.target);
  s.add(caja(0.12, 2.3, 1.1, '#5a5a62', 3.4, 1.15, 1.6));
  s.userData.camaras = {general: {de: [2.6, 2.2, 3.4], a: [2.1, 2.0, 2.8], mira: [0, 1.0, -0.8], fov: 42}, espejo: {de: [0.6, 1.5, -2.9], a: [0.4, 1.5, -2.8], mira: [0, 1.1, 0.4], fov: 42}, mesa: {de: [-1.6, 1.4, 0.8], a: [-1.4, 1.4, 0.6], mira: [0.6, 1.1, -1.4], fov: 38}};
  s.userData.marcas = {silla: {p: [0, 0, 0.05], ry: PI, sentado: 0.55}, frente: {p: [0, 0, -1.65], ry: 0, sentado: 0.55}, espejo: {p: [-1.2, 0, -2.6], ry: PI}, puerta: {p: [2.8, 0, 1.6], ry: -PI / 2}};
  return s;
}

export function campamento() {
  const s = escenario({n0: 14, n1: 70, sombra: 12});
  s.add(caja(120, 0.2, 120, '#4a5a3a', 0, -0.1, 0));
  const r = rnd(33); for (let i = 0; i < 40; i++) { const a = r() * PI * 2, d = 10 + r() * 20; pino(s, Math.cos(a) * d, Math.sin(a) * d - 4, 1 + r(), '#2a4a34'); }
  for (let i = 0; i < 8; i++) { const a = i / 8 * PI * 2; s.add(malla(new THREE.DodecahedronGeometry(0.22, 0), '#7a7a80', Math.cos(a) * 0.6, 0.1, Math.sin(a) * 0.6 - 0.4)); }
  for (let i = 0; i < 4; i++) { const t = cil(0.06, 0.06, 0.9, '#6a4430', 0, 0.12, -0.4, 6); t.rotation.set(PI / 2, i * PI / 4, 0.3); s.add(t); }
  const llamas = [0, 1, 2].map(i => { const m = malla(new THREE.ConeGeometry(0.22 - i * 0.05, 0.7 - i * 0.15, 8), luz(['#ff6a1a', '#ffa23a', '#ffe07a'][i]), 0, 0.4, -0.4, false); s.add(m); return m; });
  s.add(brillo('#ff9a3a', 3, 0, 0.5, -0.4, 0.9)); const fuego = foco(s, '#ff8a3a', 14, 0, 0.8, -0.4, 10);
  const tienda = new THREE.Mesh(new THREE.ConeGeometry(1.6, 1.8, 4), mat('#e8803a')); tienda.position.set(-3.2, 0.9, -2.6); tienda.rotation.y = PI / 4; tienda.castShadow = true; s.add(tienda);
  for (const x of [1.6, -1.6]) s.add(caja(1.8, 0.35, 0.4, '#6a4430', x, 0.18, 0.4).rotateY(x > 0 ? -0.5 : 0.5));
  s.userData.mueve = t => { llamas.forEach((m, i) => { m.scale.set(1, 0.8 + 0.3 * Math.abs(Math.sin(t * 9 + i * 2)), 1); m.rotation.y = t * 3 + i; }); fuego.intensity = 14 * (0.75 + 0.25 * Math.abs(Math.sin(t * 13))); };
  s.userData.camaras = {general: {de: [3.2, 2.0, 5.4], a: [2.6, 1.8, 4.6], mira: [-0.4, 0.8, -0.8], fov: 42}, fuego: {de: [0, 0.9, 2.4], a: [0, 0.9, 2.0], mira: [0, 0.6, -2], fov: 44}, tienda: {de: [1.6, 1.6, 1.6], a: [1.2, 1.5, 1.2], mira: [-3.2, 0.9, -2.6], fov: 42}};
  s.userData.marcas = {tronco: {p: [1.6, 0, 0.55], ry: -0.5 + PI, sentado: 0.42}, tronco2: {p: [-1.6, 0, 0.55], ry: 0.5 + PI, sentado: 0.42}, tienda: {p: [-2.2, 0, -1.6], ry: 0.6}, lejos: {p: [2.4, 0, -4], ry: -0.6}};
  return s;
}
