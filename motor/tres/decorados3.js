// Tanda 3 de sitios (10/12, pedido del dueno: "muchisimos mas escenarios para que los videos tengan mucha mas variedad").
// Mismo contrato que decorados.js y decorados2.js: cada uno devuelve una escena con `camaras`, `marcas` y, si algo se mueve, `mueve(t, opciones)`.
// Pensados sobre todo para Historias Sin Blanca y Broke Toons (dinero, trabajo, salir adelante) y para los Y si del Laboratorio.
// Lista: banco, empeno, lavanderia, supermercado, autobus, cocina_rest, restaurante, fabrica, obra, almacen, call_center, jefe, juzgado,
// cuartucho, caravana, mansion, piscina, gasolinera, hamburgueseria, cajero, plato_tv, consulta, granja, puerto, cementerio, feria,
// graduacion, carcel, selva, fondo_mar.
import {THREE, rnd, rampa, mat, luz, malla, caja, cil, esf, tex, cartel, brillo, escenario, foco, ventana} from './piezas.js';

const PI = Math.PI;
function habitacion(w, d, alto, suelo, fondo, lados, o = {}) {   // caja abierta hacia la camara (igual que en decorados2.js)
  const s = escenario({n0: 14, n1: 70, sombra: Math.max(w, d) * 0.9, interior: true, ...o});
  s.add(caja(w, 0.2, d, suelo, 0, -0.1, 0)); s.add(caja(w, alto, 0.2, fondo, 0, alto / 2, -d / 2)); for (const x of [-1, 1]) s.add(caja(0.2, alto, d, lados, x * w / 2, alto / 2, 0));
  return s;
}
function letrero(w, h, txt, fondo, color, x, y, z, ry = 0) { const m = cartel(w, h, (g, W, H) => { g.fillStyle = fondo; g.fillRect(0, 0, W, H); g.fillStyle = color; g.font = `700 ${Math.round(H * 0.6)}px Fredoka`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, W / 2, H / 2 + H * 0.04, W * 0.92); }, x, y, z); m.rotation.y = ry; return m; }
function arbol(s, x, z, k = 1, c = '#4f9a4a') { s.add(cil(0.16 * k, 0.22 * k, 2.2 * k, '#8a5a34', x, 1.1 * k, z, 8)); s.add(malla(new THREE.IcosahedronGeometry(1.4 * k, 1), c, x, 3.0 * k, z)); }
function silla(s, x, z, ry, c = '#7a4a26') { const g = new THREE.Group(); g.add(caja(0.5, 0.06, 0.5, c, 0, 0.5, 0)); g.add(caja(0.5, 0.6, 0.06, c, 0, 0.84, -0.24)); for (const a of [-0.2, 0.2]) for (const b of [-0.2, 0.2]) g.add(caja(0.05, 0.5, 0.05, c, a, 0.25, b)); g.position.set(x, 0, z); g.rotation.y = ry; s.add(g); return g; }
function mesa(s, x, z, w = 1.2, d = 0.8, c = '#8a5a34', h = 0.75) { s.add(caja(w, 0.06, d, c, x, h, z)); for (const a of [-1, 1]) for (const b of [-1, 1]) s.add(caja(0.06, h, 0.06, c, x + a * (w / 2 - 0.06), h / 2, z + b * (d / 2 - 0.06))); }
function lampara(s, x, y, z, c = '#fff0c0', k = 7) { s.add(cil(0.01, 0.01, 1, '#2a2020', x, y + 0.6, z, 6)); s.add(cil(0.05, 0.3, 0.22, '#2a2a30', x, y + 0.1, z, 14)); s.add(brillo(c, 1.2, x, y, z, 0.6)); return foco(s, c, k, x, y - 0.1, z, 9); }
function fluor(s, x, y, z, w = 2.4, c = '#eef6ff', k = 6) { s.add(caja(w, 0.06, 0.3, luz(c), x, y, z, false)); return foco(s, c, k, x, y - 0.3, z, 9); }
function estante(s, x, z, w, h, c, ry = 0, colores = ['#e8402e', '#f4c233', '#37c8b4', '#6a8ae8', '#ff7a2e'], semilla = 1) {
  const g = new THREE.Group(); const r = rnd(semilla); g.add(caja(w, h, 0.5, c, 0, h / 2, 0));
  for (let y = 0.35; y < h - 0.2; y += 0.5) for (let xx = -w / 2 + 0.2; xx < w / 2 - 0.1; xx += 0.26) { const hh = 0.15 + r() * 0.2; g.add(caja(0.2, hh, 0.3, colores[Math.floor(r() * colores.length)], xx, y + hh / 2, 0.15)); }
  g.position.set(x, 0, z); g.rotation.y = ry; s.add(g); return g;
}
function suelo(s, w, d, c, y = 0) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), mat(c)); m.rotation.x = -PI / 2; m.position.y = y; m.receiveShadow = true; s.add(m); return m; }
function edificios(s, semilla, n, z0, colores = ['#3a3448', '#4a3e52', '#2e2a3c']) { const r = rnd(semilla); for (let i = 0; i < n; i++) { const x = (r() - 0.5) * 160, z = z0 - r() * 60, h = 8 + r() * 30, w = 5 + r() * 7; s.add(caja(w, h, w, colores[i % colores.length], x, h / 2, z, false)); for (let k = 0; k < 5; k++) if (r() < 0.6) s.add(caja(w * 0.6, 0.5, 0.05, luz('#ffc070', 0.9), x, h * (0.2 + k * 0.15), z + w / 2 + 0.05, false)); } }
function coche(s, x, z, ry, c = '#c8504a') { const g = new THREE.Group(); g.add(caja(1.8, 0.6, 3.8, c, 0, 0.6, 0)); g.add(caja(1.6, 0.55, 2, c, 0, 1.15, -0.2)); g.add(caja(1.62, 0.4, 1.8, luz('#9ac8e8'), 0, 1.15, -0.2, false)); for (const a of [-0.9, 0.9]) for (const b of [-1.2, 1.2]) { const w = cil(0.34, 0.34, 0.2, '#1a1a1e', a, 0.34, b, 14); w.rotation.z = PI / 2; g.add(w); } g.position.set(x, 0, z); g.rotation.y = ry; s.add(g); return g; }

// ------------------------------------------------------------------ dinero y papeleo
export function banco() {
  const s = habitacion(12, 8, 4.4, '#d8d2c4', '#e8e0d0', '#ddd4c2');
  for (let i = 0; i < 6; i++) s.add(cil(0.3, 0.3, 4.4, '#f0ebe0', -5 + i * 2, 2.2, -3.6, 16));
  s.add(caja(9, 1.1, 0.8, '#5a3a28', 0, 0.55, -1.8)); s.add(caja(9, 0.08, 0.9, '#2a2a30', 0, 1.14, -1.8));
  for (let i = -3; i <= 3; i += 2) { s.add(caja(1.6, 1.2, 0.04, luz('#cfe8f0', 0.7), i * 1.3, 1.8, -1.6, false)); s.add(letrero(0.6, 0.25, String((i + 5) / 2), '#16324a', '#ffffff', i * 1.3, 2.6, -1.58)); }
  s.add(letrero(4, 0.7, 'BANK', '#16324a', '#f4c233', 0, 3.7, -3.85)); s.add(caja(1.8, 2.4, 0.3, '#8a8a92', 4.6, 1.2, -3.8)); s.add(cil(0.5, 0.5, 0.1, '#b8b8c0', 4.6, 1.3, -3.6, 24));
  for (let i = 0; i < 4; i++) { s.add(cil(0.04, 0.04, 0.9, '#c8a040', -4 + i * 0.9, 0.45, 1.2, 8)); } s.add(caja(2.8, 0.06, 0.06, '#c8402e', -2.65, 0.85, 1.2));
  for (const x of [-3, 0, 3]) fluor(s, x, 4.3, 0);
  s.userData.camaras = {general: {de: [4, 2.4, 7.5], a: [3, 2.2, 6.6], mira: [-0.6, 1.4, -2], fov: 44}, ventanilla: {de: [1.6, 1.7, 1.4], a: [1.3, 1.7, 1.0], mira: [-0.4, 1.5, -1.8], fov: 40}, cola: {de: [-6, 1.8, 4], a: [-5.4, 1.8, 3.6], mira: [-2, 1.2, 1.2], fov: 42}};
  s.userData.marcas = {ventanilla: {p: [-1.3, 0, -0.9], ry: PI}, cajero: {p: [-1.3, 0, -2.6], ry: 0}, cola: {p: [-3, 0, 1.8], ry: PI / 2}, cola2: {p: [-4.2, 0, 1.8], ry: PI / 2}, caja_fuerte: {p: [4.2, 0, -2.6], ry: PI}, entrada: {p: [3.6, 0, 2.6], ry: -2.4}};
  return s;
}

export function empeno() {
  const s = habitacion(8, 6, 3.4, '#6a5444', '#7a6a58', '#6e5e4c');
  s.add(caja(5, 1.0, 0.8, '#3a2a20', 0, 0.5, -1.4)); s.add(caja(5, 0.5, 0.8, luz('#cfe0e8', 0.4), 0, 1.25, -1.4, false));
  const r = rnd(9); for (let i = 0; i < 10; i++) s.add(esf(0.05, luz(['#f4c233', '#e8e8f0'][i % 2]), -2 + r() * 4, 1.1, -1.4 + (r() - 0.5) * 0.5, 8));
  for (const x of [-3.2, 3.2]) { s.add(caja(1.2, 3, 0.5, '#4a3424', x, 1.5, -2.6)); for (let y = 0.6; y < 3; y += 0.7) { s.add(caja(0.5, 0.35, 0.3, ['#8a2a2a', '#2a5a8a', '#c8a040', '#3a3a3a'][Math.floor(y * 3) % 4], x - 0.2, y + 0.18, -2.4)); s.add(cil(0.12, 0.12, 0.3, '#c0c0c8', x + 0.3, y + 0.15, -2.4, 10)); } }
  const guit = new THREE.Group(); guit.add(esf(0.3, '#c87a3a', 0, 0, 0, 16)); guit.add(caja(0.08, 0.8, 0.05, '#5a3424', 0, 0.5, 0)); guit.position.set(0, 2.4, -2.85); guit.scale.z = 0.3; s.add(guit);
  s.add(letrero(3, 0.6, 'PAWN · CASH', '#1a1a1a', '#f4c233', 0, 3.0, -2.88)); s.add(cil(0.3, 0.3, 0.06, luz('#f4c233'), 2, 3.0, -2.88, 3));
  lampara(s, 0, 2.6, -1.2, '#ffe0a0', 8);
  s.userData.camaras = {general: {de: [2.4, 2.0, 5.4], a: [1.8, 1.9, 4.8], mira: [-0.2, 1.3, -1.6], fov: 44}, mostrador: {de: [0.8, 1.6, 0.8], a: [0.6, 1.6, 0.5], mira: [0, 1.2, -1.4], fov: 40}, estantes: {de: [0, 1.8, 1.6], a: [0.3, 1.8, 1.2], mira: [3, 1.6, -2.4], fov: 42}};
  s.userData.marcas = {cliente: {p: [0, 0, -0.6], ry: PI}, dueno: {p: [0, 0, -2.2], ry: 0}, estante: {p: [2.4, 0, -1.6], ry: PI * 0.8}, puerta: {p: [-2.8, 0, 2], ry: 0.6}};
  return s;
}

export function lavanderia() {
  const s = habitacion(9, 6, 3.2, '#e8e4dc', '#9ad0d8', '#a8d8de');
  const tambores = [];
  for (let i = 0; i < 6; i++) { const x = -3.5 + i * 1.4; s.add(caja(1.2, 1.3, 0.9, '#f4f4f0', x, 0.65, -2.4)); s.add(cil(0.4, 0.4, 0.05, '#8a9aa0', x, 0.75, -1.93, 24).rotateX(PI / 2)); const t = cil(0.34, 0.34, 0.06, luz('#7ab8d8', 0.7), x, 0.75, -1.9, 12); t.rotation.x = PI / 2; s.add(t); tambores.push(t); s.add(caja(0.3, 0.08, 0.04, '#ff7a2e', x + 0.3, 1.2, -1.94)); }
  for (let i = 0; i < 3; i++) s.add(caja(1.2, 1.2, 0.9, '#d8dce0', -3.5 + i * 1.4, 1.95, -2.4));
  s.add(caja(2.4, 0.06, 0.5, '#5a5a62', 2.8, 0.5, 1.0)); for (const a of [-1, 1]) s.add(caja(0.06, 0.5, 0.4, '#5a5a62', 2.8 + a * 1.1, 0.25, 1.0));
  s.add(letrero(2.6, 0.5, 'LAUNDRY 24H', '#1a6a8a', '#ffffff', 0, 2.85, -2.88)); s.add(caja(1.6, 0.5, 0.06, luz('#ffe080', 0.8), 3, 2.6, -2.88, false));
  for (const x of [-2.5, 1.5]) fluor(s, x, 3.15, -0.6);
  s.userData.mueve = (t) => { tambores.forEach((m, i) => { m.rotation.y = t * (3 + i * 0.4); }); };
  s.userData.camaras = {general: {de: [3, 2.0, 5.6], a: [2.2, 1.9, 5.0], mira: [-0.6, 1.0, -2], fov: 44}, maquinas: {de: [-1, 1.2, 0.6], a: [-0.8, 1.2, 0.3], mira: [-1.5, 0.8, -2], fov: 42}, banco: {de: [0, 1.6, 3.4], a: [0.4, 1.6, 3.0], mira: [2.8, 1.0, 0.8], fov: 42}};
  s.userData.marcas = {lavadora: {p: [-0.7, 0, -1.4], ry: PI}, banco: {p: [2.8, 0, 1.0], ry: 0, sentado: 0.52}, centro: {p: [0.5, 0, 0], ry: 0.3}, puerta: {p: [-3.6, 0, 2], ry: 0.6}};
  return s;
}

export function supermercado() {
  const s = habitacion(16, 14, 4.6, '#e4e2dc', '#f0ece4', '#e6e2da');
  for (let i = 0; i < 4; i++) estante(s, -5 + i * 3.4, -2, 8, 2.1, '#c8ccd0', PI / 2, undefined, i * 3 + 1);
  for (let i = 0; i < 3; i++) { s.add(caja(1.0, 0.9, 2.2, '#3a3a44', -4 + i * 3, 0.45, 4.6)); s.add(caja(1.0, 0.04, 2.2, '#1a1a1e', -4 + i * 3, 0.92, 4.6)); s.add(caja(0.05, 0.6, 0.05, '#c8c8d0', -4 + i * 3 + 0.4, 1.2, 4)); s.add(letrero(0.5, 0.3, String(i + 1), '#e8402e', '#ffffff', -4 + i * 3 + 0.4, 1.6, 4)); }
  const carro = new THREE.Group(); carro.add(caja(0.6, 0.45, 0.9, '#b8bcc4', 0, 0.75, 0)); carro.add(caja(0.6, 0.04, 0.04, '#e8402e', 0, 1.05, 0.5)); for (const a of [-0.25, 0.25]) for (const b of [-0.4, 0.4]) carro.add(cil(0.06, 0.06, 0.05, '#1a1a1e', a, 0.06, b, 8)); carro.position.set(1.4, 0, 1.4); s.add(carro);
  s.add(letrero(5, 0.8, 'SUPERMARKET', '#e8402e', '#ffffff', 0, 4.0, -6.9)); for (let x = -6; x <= 6; x += 3) fluor(s, x, 4.5, 0, 2.6, '#f4faff', 5);
  s.userData.camaras = {general: {de: [5, 3.0, 10], a: [4, 2.8, 9], mira: [-1, 1.2, -2], fov: 46}, pasillo: {de: [-1.6, 1.6, 4.8], a: [-1.6, 1.6, 4.0], mira: [-1.6, 1.2, -6], fov: 42}, caja: {de: [-1, 1.8, 7.6], a: [-1.4, 1.8, 7.0], mira: [-4, 1.0, 4.6], fov: 42}};
  s.userData.marcas = {pasillo: {p: [-1.6, 0, 1.2], ry: PI}, carro: {p: [1.4, 0, 2.2], ry: PI}, caja: {p: [-3.2, 0, 4.6], ry: -PI / 2}, cajera: {p: [-4.8, 0, 4.6], ry: PI / 2, sentado: 0.6}, estante: {p: [-3.4, 0, -1], ry: -PI / 2}};
  return s;
}

export function autobus() {
  const s = escenario({n0: 20, n1: 120, sombra: 8, interior: true});
  s.add(caja(2.6, 0.1, 12, '#5a5a62', 0, -0.05, 0)); s.add(caja(2.6, 0.1, 12, '#d8d8dc', 0, 2.35, 0)); for (const x of [-1.3, 1.3]) { s.add(caja(0.1, 0.9, 12, '#e8e4dc', x, 0.45, 0)); s.add(caja(0.1, 0.35, 12, '#e8e4dc', x, 2.2, 0)); }
  for (let z = -5; z <= 4; z += 1.4) for (const x of [-0.75, 0.75]) { s.add(caja(0.9, 0.12, 0.6, '#2a5ab0', x, 0.5, z)); s.add(caja(0.9, 0.7, 0.12, '#2a5ab0', x, 0.9, z + 0.3)); }
  for (const x of [-0.25, 0.25]) s.add(cil(0.025, 0.025, 2.3, '#f4c233', x, 1.15, -1, 8)); s.add(cil(0.02, 0.02, 10, '#c8c8d0', 0, 2.0, 0, 6).rotateX(PI / 2));
  const fuera = new THREE.Group(); edificios(fuera, 5, 40, -12); fuera.children.forEach(c => { c.position.x = (c.position.x > 0 ? 8 : -8) + c.position.x * 0.2; c.position.z = c.position.z * 2 + 40; }); s.add(fuera);
  fluor(s, 0, 2.28, -2, 0.5, '#f4faff', 4); fluor(s, 0, 2.28, 2, 0.5, '#f4faff', 4);
  s.userData.mueve = (t, o = {}) => { fuera.position.z = o.parado ? 0 : -((t * 10) % 80) + 20; };
  s.userData.camaras = {general: {de: [0.3, 1.9, -5.4], a: [0.3, 1.9, -5.0], mira: [0, 1.0, 3], fov: 50}, ventana: {de: [-0.4, 1.4, -0.6], a: [-0.3, 1.4, -0.4], mira: [1.4, 1.3, 1.4], fov: 42}, asiento: {de: [-0.3, 1.5, -1.6], a: [-0.3, 1.5, -1.3], mira: [0.75, 1.0, 0.6], fov: 42}};
  s.userData.marcas = {asiento: {p: [0.75, 0, 0.6], ry: PI, sentado: 0.55}, asiento2: {p: [-0.75, 0, -0.8], ry: PI, sentado: 0.55}, pie: {p: [0, 0, 1.6], ry: PI}, barra: {p: [0, 0, -1], ry: 0}};
  return s;
}

// ------------------------------------------------------------------ trabajos
export function cocina_rest() {
  const s = habitacion(9, 6, 3.2, '#c8c8cc', '#e0e4e6', '#d8dcde');
  s.add(caja(8, 0.95, 1, '#b8bcc4', 0, 0.475, -2.4)); for (let i = 0; i < 4; i++) { s.add(cil(0.3, 0.3, 0.04, '#1a1a1e', -3 + i * 1.2, 0.97, -2.3, 16)); s.add(cil(0.25, 0.22, 0.35, '#c8ccd4', -3 + i * 1.2, 1.15, -2.3, 16)); }
  s.add(caja(8, 1.0, 0.7, '#8a8e96', 0, 2.6, -2.55)); for (let i = 0; i < 6; i++) s.add(cil(0.12, 0.12, 0.04, luz('#ff6a1a', 0.8), -3 + i * 0.4, 0.99, -2.0, 10));
  s.add(caja(5, 0.95, 1, '#b8bcc4', 0, 0.475, 0.6)); s.add(caja(5, 0.05, 1.1, '#e8e8ec', 0, 0.97, 0.6)); for (let i = 0; i < 5; i++) s.add(cil(0.15, 0.15, 0.03, '#ffffff', -2 + i, 1.0, 0.6, 16));
  for (let i = 0; i < 5; i++) s.add(caja(0.2, 0.15, 0.02, luz('#fff8e0'), -1.6 + i * 0.8, 1.9, 0.9, false));
  for (const x of [-2.5, 2.5]) fluor(s, x, 3.15, -0.6);
  const humo = []; for (let i = 0; i < 6; i++) { const h = esf(0.2, new THREE.MeshBasicMaterial({color: '#ffffff', transparent: true, opacity: 0.25}), -3 + (i % 4) * 1.2, 1.5, -2.3, 10); s.add(h); humo.push(h); }
  s.userData.mueve = (t) => humo.forEach((h, i) => { const u = (t * 0.4 + i / 6) % 1; h.position.y = 1.4 + u * 1.2; h.scale.setScalar(0.6 + u * 1.4); h.material.opacity = 0.3 * (1 - u); });
  s.userData.camaras = {general: {de: [3, 2.2, 5.4], a: [2.2, 2.0, 4.8], mira: [-0.4, 1.2, -1.2], fov: 44}, fogones: {de: [-0.6, 1.8, -0.4], a: [-0.8, 1.8, -0.7], mira: [-1.8, 1.1, -2.3], fov: 42}, pase: {de: [0, 1.6, 3], a: [0, 1.6, 2.6], mira: [0, 1.2, 0.4], fov: 42}};
  s.userData.marcas = {fogon: {p: [-1.8, 0, -1.4], ry: PI}, fogon2: {p: [0.6, 0, -1.4], ry: PI}, pase: {p: [0, 0, -0.1], ry: 0}, camarero: {p: [0.8, 0, 1.6], ry: PI}, puerta: {p: [3.6, 0, 1.8], ry: -2.2}};
  return s;
}

export function restaurante() {
  const s = habitacion(12, 9, 3.6, '#6a3a2a', '#8a2a2a', '#7a2626');
  for (const [x, z] of [[-3.5, -2], [0, -2], [3.5, -2], [-1.8, 1], [1.8, 1]]) { s.add(cil(0.6, 0.6, 0.05, '#f4f0e8', x, 0.78, z, 24)); s.add(cil(0.06, 0.06, 0.75, '#2a1a14', x, 0.38, z, 8)); s.add(cil(0.03, 0.03, 0.2, '#fff0c0', x, 0.9, z, 8)); s.add(brillo('#ffb050', 0.5, x, 1.05, z, 0.8)); silla(s, x - 0.8, z, PI / 2, '#3a2014'); silla(s, x + 0.8, z, -PI / 2, '#3a2014'); }
  for (let i = 0; i < 5; i++) s.add(caja(1.2, 0.8, 0.04, ['#c8a040', '#8a6a2a'][i % 2], -4.8 + i * 2.4, 2.2, -4.38));
  for (const x of [-3, 0, 3]) lampara(s, x, 2.6, -1.2, '#ffc070', 6);
  s.userData.camaras = {general: {de: [4, 2.2, 6.8], a: [3, 2.0, 6.0], mira: [-0.4, 1.0, -1.6], fov: 44}, mesa: {de: [-1.0, 1.4, 2.4], a: [-1.2, 1.4, 2.0], mira: [-1.8, 1.0, 1], fov: 40}, sala: {de: [-5.4, 2.6, 3.6], a: [-4.8, 2.4, 3.2], mira: [1, 0.8, -1.6], fov: 44}};
  s.userData.marcas = {mesa: {p: [-2.6, 0, 1], ry: PI / 2, sentado: 0.5}, mesa2: {p: [-1.0, 0, 1], ry: -PI / 2, sentado: 0.5}, camarero: {p: [0, 0, 2.6], ry: PI}, sola: {p: [2.7, 0, -2], ry: PI / 2, sentado: 0.5}, puerta: {p: [5, 0, 3.4], ry: -2.4}};
  return s;
}

export function fabrica() {
  const s = habitacion(20, 14, 7, '#7a7a7e', '#6a6e74', '#666a70', {n1: 90});
  const cinta = new THREE.Group(); s.add(caja(16, 0.9, 1.2, '#3a3a40', 0, 0.45, -1)); s.add(caja(16, 0.05, 1.0, '#1a1a1e', 0, 0.92, -1));
  for (let i = 0; i < 12; i++) cinta.add(caja(0.6, 0.45, 0.6, '#c79a5a', -8 + i * 1.4, 1.17, -1)); s.add(cinta);
  for (const x of [-4, 2, 7]) { s.add(caja(1.6, 2.6, 1.6, '#e8a02e', x, 1.3, -4)); s.add(caja(0.8, 0.8, 0.05, luz('#ff4a2e', 0.6), x, 1.9, -3.18, false)); s.add(cil(0.1, 0.1, 1.6, '#3a3a40', x, 2.4, -2.2, 8).rotateX(PI / 2)); }
  for (let x = -8; x <= 8; x += 4) { s.add(cil(0.2, 0.2, 7, '#e8c02e', x, 3.5, -6.6, 10)); s.add(caja(1, 0.08, 14, '#5a5a60', x, 6.6, 0)); }
  for (let x = -6; x <= 6; x += 4) fluor(s, x, 6.5, -1, 3, '#f8f4e8', 9);
  s.add(letrero(4, 0.7, 'LINE 3', '#e8c02e', '#1a1a1a', -6, 4.4, -6.88)); s.add(caja(0.6, 0.6, 0.05, luz('#ff3a2e'), 6, 4.4, -6.88, false));
  s.userData.mueve = (t, o = {}) => { cinta.position.x = o.parada ? 0 : (t * 0.8) % 1.4; };
  s.userData.camaras = {general: {de: [6, 3.2, 9], a: [5, 3.0, 8], mira: [-1, 1.2, -2], fov: 46}, cinta: {de: [-1.2, 1.7, 1.6], a: [-1.4, 1.7, 1.2], mira: [-3, 1.0, -1], fov: 42}, alta: {de: [-7, 5.6, 6], a: [-6, 5.2, 5.4], mira: [1, 0.6, -2], fov: 46}};
  s.userData.marcas = {cinta: {p: [-1.5, 0, 0], ry: PI}, cinta2: {p: [1.5, 0, 0], ry: PI}, maquina: {p: [2, 0, -2.6], ry: PI}, jefe: {p: [5, 0, 2.6], ry: -2.4}, taquillas: {p: [-7, 0, 3], ry: 1.2}};
  return s;
}

export function obra() {
  const s = escenario({n0: 30, n1: 160, sombra: 22});
  suelo(s, 200, 200, '#a8865a'); edificios(s, 31, 22, -40, ['#9aa4b0', '#8a96a4', '#b0b8c4']);
  for (let y = 0; y < 4; y++) for (let x = -3; x <= 3; x++) { s.add(cil(0.15, 0.15, 3, '#8a8a92', x * 2, y * 3 + 1.5, -6, 8)); s.add(caja(12.4, 0.3, 4.4, '#a8a8b0', 0, (y + 1) * 3, -6)); }
  const grua = new THREE.Group(); grua.add(caja(0.8, 22, 0.8, '#f4c233', 0, 11, 0)); const brazo = new THREE.Group(); brazo.add(caja(18, 0.6, 0.6, '#f4c233', 5, 0, 0)); brazo.add(caja(2, 1.2, 1.2, '#5a5a60', -4, -0.6, 0)); brazo.add(cil(0.02, 0.02, 8, '#2a2a2a', 10, -4, 0, 4)); brazo.add(caja(1.6, 0.6, 1.0, '#c8402e', 10, -8, 0)); brazo.position.y = 22; grua.add(brazo); grua.position.set(8, 0, -14); s.add(grua);
  for (let i = 0; i < 5; i++) s.add(caja(1.2, 0.4, 0.8, '#b85a3a', -6 + (i % 3) * 1.3, 0.2 + Math.floor(i / 3) * 0.4, 1.5));
  s.add(caja(1.4, 1.2, 1.0, '#e8e4dc', 4, 0.6, 2)); for (let i = 0; i < 6; i++) s.add(cil(0.25, 0.32, 0.7, '#ff7a1a', -2 + i * 1.2, 0.35, 4.2, 10));
  s.userData.mueve = (t) => { brazo.rotation.y = Math.sin(t * 0.15) * 0.6; };
  s.userData.camaras = {general: {de: [6, 2.6, 12], a: [5, 2.4, 11], mira: [-1, 3, -6], fov: 46}, andamio: {de: [-3, 4.6, 0], a: [-2.6, 4.4, -0.6], mira: [1, 3, -6], fov: 44}, grua: {de: [-2, 1.2, 8], a: [-1.6, 1.4, 7.4], mira: [8, 16, -14], fov: 50}};
  s.userData.marcas = {centro: {p: [0, 0, 2], ry: 0}, ladrillos: {p: [-4.6, 0, 2.4], ry: 0.3}, andamio: {p: [0, 3, -4.6], ry: 0}, caseta: {p: [4, 0, 3.2], ry: -0.4}, lejos: {p: [-2, 0, -2], ry: PI}};
  return s;
}

export function almacen() {
  const s = habitacion(18, 16, 8, '#8a8a8e', '#7a7e84', '#747880', {n1: 100});
  for (let i = 0; i < 4; i++) { const x = -6 + i * 4; for (let y = 0; y < 3; y++) { s.add(caja(0.1, 6, 10, '#e86a1a', x - 0.8, 3, -2)); s.add(caja(0.1, 6, 10, '#e86a1a', x + 0.8, 3, -2)); s.add(caja(1.6, 0.1, 10, '#3a5a9a', x, 0.3 + y * 2, -2)); for (let z = -6; z <= 2; z += 1.6) s.add(caja(1.3, 1.3, 1.3, ['#c79a5a', '#b88a4a', '#d8b070'][(i + y + Math.round(z)) % 3], x, 1.0 + y * 2, z)); } }
  const tor = new THREE.Group(); tor.add(caja(1.2, 1.2, 2, '#f4c233', 0, 0.8, 0)); tor.add(caja(1.1, 1.0, 0.9, '#2a2a30', 0, 1.9, 0.4)); for (const x of [-0.45, 0.45]) tor.add(caja(0.1, 2.6, 0.1, '#3a3a40', x, 1.3, -1.1)); tor.add(caja(1.0, 0.06, 1.0, '#5a5a60', 0, 0.5, -1.6)); tor.position.set(0, 0, 5); s.add(tor);
  for (let x = -6; x <= 6; x += 4) fluor(s, x, 7.9, 0, 3, '#f4f8ff', 9);
  s.userData.mueve = (t, o = {}) => { if (o.toro !== false) tor.position.z = 5 + Math.sin(t * 0.4) * 1.5; else tor.position.z = -50; };
  s.userData.camaras = {general: {de: [5, 3, 12], a: [4, 2.8, 11], mira: [-1, 2, -2], fov: 46}, pasillo: {de: [0, 1.7, 8], a: [0, 1.7, 7], mira: [0, 1.6, -8], fov: 42}, alta: {de: [-8, 7, 8], a: [-7, 6.6, 7.4], mira: [0, 0.6, -1], fov: 46}};
  s.userData.marcas = {pasillo: {p: [0, 0, 1], ry: PI}, pasillo2: {p: [4, 0, 2], ry: PI}, toro: {p: [0, 0.8, 5.2], ry: PI, sentado: 0.6}, cajas: {p: [-2, 0, 3], ry: -0.6}};
  return s;
}

export function call_center() {
  const s = habitacion(14, 10, 3.2, '#5a6470', '#c8d0d8', '#bcc4cc');
  for (let fila = 0; fila < 3; fila++) for (let i = 0; i < 4; i++) { const x = -4.5 + i * 3, z = -3 + fila * 2.4; s.add(caja(2.6, 1.3, 0.06, '#7a8aa0', x, 0.65, z - 0.6)); s.add(caja(0.06, 1.3, 1.2, '#7a8aa0', x - 1.3, 0.65, z)); mesa(s, x, z - 0.2, 2.2, 0.7, '#e8e4dc', 0.74); s.add(caja(0.6, 0.4, 0.04, luz(['#bfe6ff', '#cfe8d0'][(i + fila) % 2], 0.8), x, 1.05, z - 0.45, false)); silla(s, x, z + 0.4, PI, '#2a2a30'); }
  s.add(letrero(3, 0.6, 'CALLS WAITING: 47', '#1a1a1e', '#ff4a3a', 0, 2.6, -4.88));
  for (let x = -4; x <= 4; x += 4) for (const z of [-2, 1.5]) fluor(s, x, 3.15, z, 2.4, '#f0f6ff', 4);
  s.userData.camaras = {general: {de: [4, 2.6, 7], a: [3, 2.4, 6.2], mira: [-0.6, 1.0, -1.6], fov: 46}, puesto: {de: [-1.6, 1.5, 0.6], a: [-1.7, 1.5, 0.3], mira: [-1.5, 1.0, -0.8], fov: 40}, fila: {de: [-6.4, 1.8, 3], a: [-6, 1.8, 2.6], mira: [3, 1.0, -1.2], fov: 44}};
  s.userData.marcas = {puesto: {p: [-1.5, 0, -0.4], ry: PI, sentado: 0.5}, puesto2: {p: [1.5, 0, -0.4], ry: PI, sentado: 0.5}, jefe: {p: [0, 0, 3.6], ry: PI}, pasillo: {p: [3, 0, 3], ry: -1.2}};
  return s;
}

export function jefe() {
  const s = habitacion(9, 7, 3.4, '#4a3a30', '#e8e0d4', '#ddd4c6');
  ventana(s, 6, 2.4, 0, 1.9, -3.38, '#2a2a30'); edificios(s, 12, 20, -20);
  s.add(caja(3, 0.1, 1.3, '#2a1a14', 0, 0.8, -1.4)); s.add(caja(2.9, 0.75, 1.2, '#3a2418', 0, 0.38, -1.4)); s.add(caja(0.5, 0.35, 0.04, luz('#cfe0ff', 0.8), 0.6, 1.05, -1.6, false)); s.add(cil(0.05, 0.06, 0.1, '#f0e0c8', -0.8, 0.9, -1.2, 10));
  const sillon = new THREE.Group(); sillon.add(caja(0.8, 0.15, 0.8, '#1a1a1e', 0, 0.55, 0)); sillon.add(caja(0.8, 1.2, 0.15, '#1a1a1e', 0, 1.1, -0.35)); sillon.position.set(0, 0, -2.4); s.add(sillon);
  silla(s, -0.6, -0.2, PI, '#5a3a28'); silla(s, 0.6, -0.2, PI, '#5a3a28');
  s.add(caja(1.2, 2.4, 0.4, '#3a2418', -3.6, 1.2, -3.1)); s.add(cil(0.3, 0.25, 0.6, '#8a5a3a', 3.6, 0.3, -2.8, 12)); s.add(malla(new THREE.IcosahedronGeometry(0.6, 1), '#3f7a4a', 3.6, 1.1, -2.8));
  s.add(letrero(0.9, 0.3, 'CEO', '#c8a040', '#1a1a1a', 0, 0.95, -0.76)); lampara(s, 0, 2.8, -1.2, '#fff0d0', 6);
  s.userData.camaras = {general: {de: [2.6, 2.0, 4.8], a: [2.0, 1.9, 4.2], mira: [-0.2, 1.2, -1.8], fov: 44}, mesa: {de: [1.2, 1.5, 0.8], a: [1.0, 1.5, 0.5], mira: [0, 1.2, -2.2], fov: 40}, jefe: {de: [-0.6, 1.4, -1.8], a: [-0.5, 1.4, -1.6], mira: [-0.3, 1.0, 0.2], fov: 40}};
  s.userData.marcas = {jefe: {p: [0, 0, -2.4], ry: 0, sentado: 0.55}, silla: {p: [-0.6, 0, -0.2], ry: PI, sentado: 0.5}, silla2: {p: [0.6, 0, -0.2], ry: PI, sentado: 0.5}, ventana: {p: [1.6, 0, -2.8], ry: PI}, puerta: {p: [-3.4, 0, 2.4], ry: 0.8}};
  return s;
}

export function juzgado() {
  const s = habitacion(14, 11, 5, '#6a4a32', '#8a6040', '#7a5436');
  s.add(caja(4, 1.4, 1.2, '#4a2e1c', 0, 0.7 + 0.6, -4.2)); s.add(caja(4.4, 0.6, 1.6, '#3a2418', 0, 0.3, -4.2)); s.add(caja(1.2, 1.6, 0.2, '#3a2418', 0, 3.2, -5.3));
  s.add(cil(0.6, 0.6, 0.05, luz('#c8a040', 0.7), 0, 3.6, -5.18, 24).rotateX(PI / 2));
  s.add(caja(1.4, 1.0, 1.0, '#4a2e1c', 3.6, 0.5, -3.4)); s.add(caja(3, 0.9, 0.8, '#5a3a24', -2.6, 0.45, -1.2)); s.add(caja(3, 0.9, 0.8, '#5a3a24', 2.6, 0.45, -1.2));
  for (let f = 0; f < 3; f++) { s.add(caja(5, 0.5, 0.6, '#4a2e1c', -3.4, 0.25, 1.4 + f * 1.4)); s.add(caja(5, 0.6, 0.1, '#4a2e1c', -3.4, 0.8, 1.7 + f * 1.4)); s.add(caja(5, 0.5, 0.6, '#4a2e1c', 3.4, 0.25, 1.4 + f * 1.4)); s.add(caja(5, 0.6, 0.1, '#4a2e1c', 3.4, 0.8, 1.7 + f * 1.4)); }
  for (const x of [-5, 5]) s.add(caja(0.8, 1.6, 0.05, '#2a3a8a', x, 3.4, -5.38));
  for (const x of [-3, 3]) lampara(s, x, 4.0, -2, '#fff0c8', 8);
  s.userData.camaras = {general: {de: [0, 2.6, 7.5], a: [0, 2.4, 6.8], mira: [0, 1.4, -3], fov: 46}, juez: {de: [-0.6, 1.8, -1.6], a: [-0.5, 1.8, -1.9], mira: [0, 2.2, -4.4], fov: 42}, acusado: {de: [-0.4, 1.6, 0.6], a: [-0.6, 1.6, 0.3], mira: [-2.6, 1.2, -1.2], fov: 40}};
  s.userData.marcas = {juez: {p: [0, 1.0, -4.6], ry: 0}, acusado: {p: [-2.6, 0, -0.5], ry: PI}, abogado: {p: [2.6, 0, -0.5], ry: PI}, testigo: {p: [3.6, 0.3, -3.4], ry: -0.4}, publico: {p: [-3.4, 0, 1.4], ry: PI, sentado: 0.45}};
  return s;
}

// ------------------------------------------------------------------ casas (pobre y rica)
export function cuartucho() {
  const s = habitacion(4.5, 4, 2.6, '#7a6a5a', '#9a8e78', '#8e826c');
  const r = rnd(4); for (let i = 0; i < 8; i++) s.add(caja(0.3 + r() * 0.6, 0.2 + r() * 0.5, 0.02, '#6e5e48', -2 + r() * 4, 0.4 + r() * 2, -1.89));
  s.add(caja(1.0, 0.18, 2.0, '#c8c0b0', -1.4, 0.09, -0.8)); s.add(caja(0.5, 0.1, 0.3, '#e8e4dc', -1.4, 0.23, -1.6)); s.add(caja(0.9, 0.04, 1.4, '#5a6a8a', -1.35, 0.2, -0.5));
  s.add(caja(0.6, 0.6, 0.5, '#c79a5a', 1.4, 0.3, -1.6)); s.add(cil(0.12, 0.1, 0.2, '#e8e0d0', 1.3, 0.7, -1.6, 10)); s.add(caja(0.4, 0.3, 0.3, '#3a3a40', 1.6, 0.15, -0.8));
  s.add(caja(1.0, 0.8, 0.04, luz('#4a5a7a', 0.5), 0.6, 1.8, -1.89, false)); s.add(caja(1.1, 0.06, 0.06, '#3a3a3a', 0.6, 2.2, -1.88));
  s.add(caja(0.8, 0.1, 0.06, '#e8e8f0', -0.6, 1.2, -1.88)); s.add(caja(0.12, 0.14, 0.08, '#c8402e', 1.9, 0.8, -1.8));
  const b = lampara(s, 0, 2.1, -0.4, '#ffd27a', 4);
  s.userData.mueve = (t, o = {}) => { b.intensity = o.parpadeo ? (Math.sin(t * 23) * Math.sin(t * 7) > 0.2 ? 0.5 : 4) : 4; };
  s.userData.camaras = {general: {de: [1.4, 1.7, 3.2], a: [1.1, 1.6, 2.8], mira: [-0.4, 0.7, -1], fov: 46}, colchon: {de: [-0.3, 1.0, 0.6], a: [-0.5, 1.0, 0.4], mira: [-1.4, 0.3, -0.8], fov: 42}, ventana: {de: [-1, 1.5, 1.2], a: [-0.8, 1.5, 0.9], mira: [0.6, 1.6, -1.9], fov: 40}};
  s.userData.marcas = {colchon: {p: [-1.4, 0.2, -0.6], ry: 0.6, sentado: 0.25}, caja: {p: [1.4, 0, -1.0], ry: PI}, centro: {p: [0.2, 0, 0.2], ry: 0.2}, ventana: {p: [0.6, 0, -1.3], ry: PI}};
  return s;
}

export function caravana() {
  const s = escenario({n0: 12, n1: 60, sombra: 6, interior: true});
  s.add(caja(2.4, 0.1, 7, '#8a7a5a', 0, -0.05, 0)); s.add(caja(2.4, 0.1, 7, '#e8dcc0', 0, 2.1, 0)); for (const x of [-1.2, 1.2]) s.add(caja(0.08, 2.1, 7, '#e8dcc0', x, 1.05, 0)); s.add(caja(2.4, 2.1, 0.08, '#d8ccb0', 0, 1.05, -3.5));
  s.add(caja(0.9, 0.9, 2.2, '#c8b890', -0.75, 0.45, -1.8)); s.add(caja(0.9, 0.1, 2.2, '#8a5a3a', -0.75, 0.92, -1.8)); s.add(cil(0.15, 0.15, 0.02, '#2a2a2a', -0.75, 0.95, -2.2, 12));
  s.add(caja(1.0, 0.45, 1.8, '#6a7a5a', 0.7, 0.23, 1.6)); s.add(caja(0.2, 0.5, 1.8, '#6a7a5a', 1.1, 0.7, 1.6)); mesa(s, 0.6, -0.2, 0.7, 0.7, '#a8885a', 0.7);
  for (const z of [-1, 1.6]) { s.add(caja(0.04, 0.6, 0.9, luz('#9ac0d8', 0.8), 1.18, 1.4, z, false)); s.add(caja(0.04, 0.6, 0.9, luz('#9ac0d8', 0.8), -1.18, 1.4, z, false)); }
  s.add(caja(0.6, 0.04, 0.6, luz('#fff0c0'), 0, 2.04, 0, false)); foco(s, '#ffe0a0', 4, 0, 1.8, 0, 6);
  s.userData.camaras = {general: {de: [0.2, 1.6, 3.4], a: [0.2, 1.6, 3.0], mira: [-0.1, 1.0, -2], fov: 52}, mesa: {de: [-0.4, 1.3, 1.0], a: [-0.4, 1.3, 0.8], mira: [0.6, 0.9, -0.2], fov: 44}, cocina: {de: [0.6, 1.5, 0.2], a: [0.5, 1.5, 0], mira: [-0.8, 1.0, -1.8], fov: 44}};
  s.userData.marcas = {cocina: {p: [-0.1, 0, -1.8], ry: -PI / 2}, mesa: {p: [0.6, 0, 0.5], ry: PI, sentado: 0.5}, sofa: {p: [0.7, 0, 1.6], ry: -PI / 2, sentado: 0.45}, centro: {p: [0, 0, 0.8], ry: 0}};
  return s;
}

export function mansion() {
  const s = habitacion(16, 12, 6, '#f0ece4', '#f4efe6', '#ece6da');
  for (let i = 0; i < 5; i++) s.add(cil(0.35, 0.35, 6, '#ffffff', -6 + i * 3, 3, -5.4, 16));
  ventana(s, 5, 4, 0, 2.6, -5.88, '#c8a040'); s.add(caja(4.4, 0.06, 2.8, '#a8c0d8', 0, 0.01, 0.4));
  s.add(caja(4, 0.6, 1.1, '#f4f0e8', 0, 0.3, -2.2)); s.add(caja(4, 0.9, 0.25, '#f4f0e8', 0, 0.75, -2.7)); for (const x of [-2, 2]) s.add(caja(0.3, 0.8, 1.1, '#f4f0e8', x, 0.4, -2.2));
  s.add(caja(1.8, 0.1, 0.9, luz('#cfe8f0', 0.5), 0, 0.45, -0.6, false)); for (const a of [-0.8, 0.8]) s.add(cil(0.03, 0.03, 0.4, '#c8a040', a, 0.22, -0.6, 8));
  const lamp = new THREE.Group(); for (let i = 0; i < 8; i++) { const a = i / 8 * PI * 2; lamp.add(esf(0.1, luz('#fff4d0'), Math.cos(a) * 0.8, 0, Math.sin(a) * 0.8, 10)); } lamp.add(cil(0.9, 0.2, 0.6, '#c8a040', 0, 0.3, 0, 16)); lamp.position.set(0, 4.8, -1); s.add(lamp); s.add(brillo('#fff0c0', 3, 0, 4.7, -1, 0.6)); foco(s, '#fff0d0', 14, 0, 4.4, -1, 14);
  s.add(caja(0.9, 1.4, 0.06, '#c8a040', -5, 3, -5.86)); s.add(caja(0.8, 1.3, 0.04, '#3a6a8a', -5, 3, -5.84)); s.add(cil(0.4, 0.3, 1, '#ffffff', 5.5, 0.5, -4.4, 14)); s.add(malla(new THREE.IcosahedronGeometry(0.8, 1), '#3f7a4a', 5.5, 1.6, -4.4));
  s.userData.camaras = {general: {de: [4, 2.6, 8], a: [3, 2.4, 7], mira: [-0.4, 1.6, -2.4], fov: 46}, sofa: {de: [1.0, 1.4, 1.6], a: [0.8, 1.4, 1.2], mira: [0, 0.9, -2.2], fov: 42}, lampara: {de: [0, 1.0, 3], a: [0, 1.2, 2.6], mira: [0, 4.6, -1], fov: 50}};
  s.userData.marcas = {sofa: {p: [-0.8, 0, -2.1], ry: 0, sentado: 0.62}, sofa2: {p: [0.8, 0, -2.1], ry: 0, sentado: 0.62}, centro: {p: [0, 0, 0.6], ry: 0}, ventana: {p: [1.6, 0, -4.6], ry: PI}, puerta: {p: [-6, 0, 3.6], ry: 0.8}};
  return s;
}

export function piscina() {
  const s = escenario({n0: 40, n1: 200, sombra: 16});
  suelo(s, 200, 200, '#e8dcc4'); s.add(caja(10, 0.1, 5, '#e8dcc4', 0, 0.0, -2));
  const agua = new THREE.Mesh(new THREE.PlaneGeometry(8, 4, 30, 15), new THREE.MeshToonMaterial({color: '#3ac8e8', gradientMap: rampa, transparent: true, opacity: 0.88})); agua.rotation.x = -PI / 2; agua.position.set(0, 0.06, -2); s.add(agua);
  s.add(caja(8.4, 0.12, 0.2, '#ffffff', 0, 0.06, -4.1)); s.add(caja(8.4, 0.12, 0.2, '#ffffff', 0, 0.06, 0.1));
  const casa = new THREE.Group(); casa.add(caja(14, 4, 6, '#f4f4f0', 0, 2, 0)); casa.add(caja(15, 0.3, 7, '#3a3a40', 0, 4.15, 0)); casa.add(caja(10, 3, 0.05, luz('#a8d0e8', 0.6), 0, 1.6, 3.02, false)); casa.position.set(0, 0, -11); s.add(casa);
  for (const x of [-3, 3]) { s.add(caja(0.8, 0.2, 2, '#ffffff', x, 0.35, 2)); s.add(caja(0.8, 0.6, 0.2, '#ffffff', x, 0.6, 1.0)); }
  s.add(cil(0.05, 0.05, 2.6, '#ffffff', 5.5, 1.3, 1.5, 8)); s.add(malla(new THREE.ConeGeometry(1.6, 0.6, 12), '#e8402e', 5.5, 2.7, 1.5));
  for (const x of [-8, 8]) { s.add(cil(0.2, 0.3, 6, '#9a7a5a', x, 3, -6, 8)); for (let i = 0; i < 6; i++) { const h = caja(3, 0.06, 0.6, '#3f8a3a', x + Math.cos(i) * 1.4, 6, -6 + Math.sin(i) * 1.4); h.rotation.y = i; h.rotation.z = -0.4; s.add(h); } }
  const p = agua.geometry.attributes.position; s.userData.mueve = (t) => { for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 2 + t * 2) * 0.03 + Math.cos(p.getY(i) * 3 + t) * 0.02); p.needsUpdate = true; };
  s.userData.camaras = {general: {de: [5, 2.4, 8], a: [4, 2.2, 7], mira: [-0.6, 0.8, -3], fov: 46}, tumbona: {de: [-1, 1.2, 4.4], a: [-1.3, 1.2, 4.0], mira: [-3, 0.6, 1.6], fov: 42}, casa: {de: [0, 1.4, 4], a: [0, 1.5, 3.4], mira: [0, 2, -11], fov: 46}};
  s.userData.marcas = {tumbona: {p: [-3, 0.3, 2], ry: 0, sentado: 0.4}, tumbona2: {p: [3, 0.3, 2], ry: 0, sentado: 0.4}, borde: {p: [0, 0, 0.6], ry: PI}, agua: {p: [1, -0.8, -2], ry: 0}, sombrilla: {p: [5, 0, 2.4], ry: -0.6}};
  return s;
}

// ------------------------------------------------------------------ calle de noche y comida
export function gasolinera() {
  const s = escenario({n0: 30, n1: 160, sombra: 16});
  suelo(s, 200, 200, '#3a3a40'); s.add(caja(14, 0.5, 8, '#e8e8ec', 0, 5, -1)); s.add(caja(14, 0.4, 8.1, '#e8402e', 0, 4.65, -1)); for (const x of [-5, 5]) s.add(cil(0.3, 0.3, 4.5, '#d8d8dc', x, 2.25, -1, 10));
  for (let x = -5; x <= 5; x += 2.5) s.add(caja(1.4, 0.04, 0.8, luz('#f4faff'), x, 4.74, -1, false)); for (const x of [-4, 0, 4]) foco(s, '#eef6ff', 12, x, 4.2, -1, 12);
  for (const x of [-2.5, 2.5]) { s.add(caja(1, 1.8, 0.6, '#e8e4dc', x, 0.9, -1)); s.add(caja(0.8, 0.5, 0.05, luz('#7ad0ff', 0.7), x, 1.4, -0.68, false)); s.add(caja(1.2, 0.2, 0.8, '#e8402e', x, 1.9, -1)); }
  const tienda = new THREE.Group(); tienda.add(caja(10, 3.4, 5, '#d8d4cc', 0, 1.7, 0)); tienda.add(caja(6, 2.2, 0.05, luz('#fff4d0', 0.8), 0, 1.4, 2.52, false)); tienda.add(caja(10, 0.6, 0.1, '#e8402e', 0, 3.2, 2.55)); tienda.position.set(0, 0, -11); s.add(tienda);
  s.add(letrero(3, 0.6, '24/7', '#e8402e', '#ffffff', 0, 3.2, -8.38)); coche(s, 0.3, 1.2, 0.1, '#2a5ab0');
  s.add(cil(0.15, 0.15, 7, '#3a3a40', 9, 3.5, -4, 8)); s.add(caja(2.2, 2.6, 0.3, '#1a1a1e', 9, 7.4, -4)); for (let i = 0; i < 3; i++) s.add(letrero(1.8, 0.6, ['1.89', '1.97', '2.05'][i], '#1a1a1e', '#ffd040', 9, 8.2 - i * 0.8, -3.82));
  s.userData.camaras = {general: {de: [7, 2.6, 10], a: [6, 2.4, 9], mira: [-0.6, 1.6, -2.4], fov: 46}, surtidor: {de: [-0.6, 1.6, 2.6], a: [-0.9, 1.6, 2.2], mira: [-2.5, 1.2, -1], fov: 42}, tienda: {de: [2, 1.7, 1], a: [1.6, 1.7, 0.4], mira: [0, 1.4, -8.6], fov: 44}};
  s.userData.marcas = {surtidor: {p: [-2.5, 0, 0], ry: PI}, coche: {p: [1.6, 0, 1.6], ry: -PI / 2}, tienda: {p: [0, 0, -7.4], ry: PI}, centro: {p: [0, 0, 3.6], ry: 0}};
  return s;
}

export function hamburgueseria() {
  const s = habitacion(11, 8, 3.4, '#e8d8c8', '#f4c233', '#e8402e');
  s.add(caja(7, 1.05, 0.8, '#c8402e', 0, 0.53, -1.6)); s.add(caja(7, 0.06, 0.9, '#e8e4dc', 0, 1.08, -1.6)); for (const x of [-2, 0, 2]) { s.add(caja(0.4, 0.35, 0.3, '#2a2a30', x, 1.28, -1.6)); s.add(caja(0.34, 0.24, 0.02, luz('#bfe6ff'), x, 1.32, -1.44, false)); }
  for (let i = 0; i < 4; i++) { s.add(caja(1.6, 0.9, 0.05, luz(['#ffe08a', '#ffc070'][i % 2], 0.9), -3.3 + i * 2.2, 2.6, -3.88, false)); s.add(cil(0.25, 0.28, 0.12, '#c87a2a', -3.3 + i * 2.2, 2.6, -3.84, 14).rotateX(PI / 2)); }
  s.add(caja(5, 1.4, 0.9, '#b8bcc4', 0, 1.2, -3.4)); s.add(cil(0.2, 0.2, 0.05, luz('#ff6a1a', 0.7), -1, 1.93, -3.3, 12));
  for (const [x, z] of [[-3.5, 1.6], [3.5, 1.6]]) { mesa(s, x, z, 1.2, 0.8, '#e8e4dc', 0.74); s.add(caja(1.2, 0.45, 0.4, '#e8402e', x, 0.23, z - 0.7)); s.add(caja(1.2, 0.45, 0.4, '#e8402e', x, 0.23, z + 0.7)); }
  for (const x of [-3, 0, 3]) fluor(s, x, 3.35, -0.4, 2, '#fff8e8', 5);
  s.userData.camaras = {general: {de: [3, 2.0, 5.8], a: [2.2, 1.9, 5.2], mira: [-0.4, 1.3, -1.8], fov: 44}, mostrador: {de: [0.6, 1.6, 0.6], a: [0.4, 1.6, 0.3], mira: [0, 1.3, -1.8], fov: 40}, mesa: {de: [-1.6, 1.4, 3.4], a: [-1.9, 1.4, 3.0], mira: [-3.5, 0.9, 1.6], fov: 42}};
  s.userData.marcas = {cliente: {p: [0, 0, -0.6], ry: PI}, cajero: {p: [0, 0, -2.4], ry: 0}, plancha: {p: [-1, 0, -2.6], ry: PI}, mesa: {p: [-3.5, 0, 0.9], ry: 0, sentado: 0.45}, puerta: {p: [4.4, 0, 3], ry: -2.4}};
  return s;
}

export function cajero() {
  const s = escenario({n0: 18, n1: 90, sombra: 10});
  suelo(s, 200, 200, '#3a3a42'); s.add(caja(30, 0.15, 3, '#6a6a72', 0, 0.075, 1.6)); edificios(s, 8, 20, -18);
  s.add(caja(12, 5, 1, '#8a6a5a', 0, 2.5, -1)); s.add(caja(1.2, 1.9, 0.3, '#2a2a30', 0, 1.15, -0.4)); s.add(caja(0.6, 0.45, 0.04, luz('#7ad0ff', 0.9), 0, 1.45, -0.24, false)); s.add(caja(0.4, 0.06, 0.06, '#1a1a1e', 0, 1.05, -0.22));
  s.add(letrero(1.2, 0.3, 'ATM', '#1a6a3a', '#ffffff', 0, 2.3, -0.24)); s.add(caja(1.4, 0.1, 0.8, '#2a2a30', 0, 2.55, -0.1)); foco(s, '#cfeaff', 5, 0, 2.2, 0.6, 5);
  s.add(caja(3, 1.6, 0.05, luz('#ffd890', 0.5), -4, 1.6, -0.48, false)); s.add(cil(0.08, 0.08, 4.5, '#2a2a30', 5, 2.25, 2.6, 8)); s.add(esf(0.25, luz('#ffd890'), 5, 4.5, 2.6, 12)); foco(s, '#ffd890', 10, 5, 4.2, 2.6, 12);
  s.userData.camaras = {general: {de: [3, 1.8, 6], a: [2.4, 1.7, 5.4], mira: [-0.2, 1.2, -0.4], fov: 44}, pantalla: {de: [0.5, 1.7, 0.9], a: [0.3, 1.65, 0.6], mira: [0, 1.4, -0.24], fov: 38}, calle: {de: [-6, 1.6, 4], a: [-5.4, 1.6, 3.6], mira: [1, 1.2, 0], fov: 44}};
  s.userData.marcas = {cajero: {p: [0, 0, 0.5], ry: PI}, espera: {p: [1.6, 0, 1.2], ry: -0.6}, farola: {p: [4.4, 0, 2.2], ry: -0.4}, acera: {p: [-3, 0, 1.4], ry: 0.4}};
  return s;
}

// ------------------------------------------------------------------ sitios especiales
export function plato_tv() {
  const s = habitacion(16, 10, 6, '#1a1a2a', '#1a1a3a', '#1a1a30');
  s.add(cil(3, 3, 0.3, '#3a3a6a', 0, 0.15, -2, 32)); s.add(cil(3.02, 3.02, 0.06, luz('#4ac8ff'), 0, 0.31, -2, 32));
  for (const x of [-2, 2]) { s.add(caja(1.2, 1.1, 0.7, '#e8402e', x, 0.85, -2.2)); s.add(caja(1.2, 0.2, 0.05, luz('#f4c233'), x, 1.0, -1.83, false)); s.add(esf(0.12, luz('#ff3a2e'), x, 1.45, -2.0, 12)); }
  const pantalla = caja(8, 3.4, 0.1, luz('#2a4ab0', 0.8), 0, 3.4, -4.88, false); s.add(pantalla); s.add(letrero(5, 0.9, '$1,000,000', '#0a1440', '#f4c233', 0, 3.6, -4.8));
  const focos = []; for (let i = 0; i < 6; i++) { const c = ['#ff4ac8', '#4ac8ff', '#f4c233'][i % 3]; s.add(esf(0.2, luz(c), -6 + i * 2.4, 5.6, 0, 10)); focos.push(foco(s, c, 6, -6 + i * 2.4, 5, 0, 10)); }
  for (let f = 0; f < 2; f++) for (let i = 0; i < 10; i++) s.add(caja(0.5, 0.5, 0.5, '#2a2a40', -5 + i * 1.1, 0.25 + f * 0.4, 3 + f * 1));
  s.userData.mueve = (t) => { focos.forEach((l, i) => { l.intensity = 4 + 3 * Math.sin(t * 3 + i); }); };
  s.userData.camaras = {general: {de: [0, 3, 9], a: [0, 2.8, 8], mira: [0, 1.6, -2.5], fov: 46}, atril: {de: [-0.4, 1.6, 0.6], a: [-0.6, 1.6, 0.3], mira: [-2, 1.4, -2], fov: 40}, publico: {de: [0, 2, -1], a: [0, 2, -0.6], mira: [0, 0.8, 4], fov: 46}};
  s.userData.marcas = {atril: {p: [-2, 0.3, -1.4], ry: 0}, atril2: {p: [2, 0.3, -1.4], ry: 0}, presentador: {p: [0, 0.3, -0.6], ry: 0}, publico: {p: [-1.1, 0.45, 3], ry: PI, sentado: 0.3}};
  return s;
}

export function consulta() {
  const s = habitacion(7, 6, 3, '#d8e4e8', '#eef4f4', '#e4eeee');
  mesa(s, -1.4, -1.6, 1.6, 0.8, '#f4f4f0', 0.75); s.add(caja(0.5, 0.35, 0.04, luz('#cfe8ff', 0.8), -1.6, 1.05, -1.85, false)); silla(s, -1.4, -2.4, 0, '#3a6a8a'); silla(s, -1.4, -0.8, PI, '#3a6a8a');
  s.add(caja(0.7, 0.6, 1.9, '#9ac8c8', 2, 0.3, -1.6)); s.add(caja(0.7, 0.08, 1.9, '#f4f4f4', 2, 0.64, -1.6)); s.add(caja(0.5, 0.15, 0.4, '#ffffff', 2, 0.74, -2.3));
  s.add(caja(1.0, 1.4, 0.04, luz('#e8f4ff', 0.7), 0.6, 1.8, -2.88, false)); for (let i = 0; i < 3; i++) s.add(caja(0.12, 0.6, 0.01, '#ffffff', 0.35 + i * 0.25, 1.9, -2.85));
  s.add(caja(0.6, 1.6, 0.4, '#f4f4f0', -3.1, 0.8, -2.6)); s.add(cil(0.08, 0.08, 1.8, '#c8c8d0', 3.1, 0.9, 0.2, 8));
  fluor(s, 0, 2.95, -1, 2.2, '#f4faff', 6);
  s.userData.camaras = {general: {de: [2, 1.8, 4.2], a: [1.5, 1.7, 3.6], mira: [-0.4, 1.0, -1.6], fov: 46}, mesa: {de: [0.4, 1.4, 0.4], a: [0.2, 1.4, 0.1], mira: [-1.4, 1.1, -1.6], fov: 40}, camilla: {de: [0.4, 1.6, 0.6], a: [0.6, 1.6, 0.2], mira: [2, 0.8, -1.6], fov: 42}};
  s.userData.marcas = {medico: {p: [-1.4, 0, -2.4], ry: 0, sentado: 0.5}, paciente: {p: [-1.4, 0, -0.8], ry: PI, sentado: 0.5}, camilla: {p: [2, 0.2, -1.6], ry: -PI / 2, sentado: 0.45}, radiografia: {p: [0.6, 0, -2.2], ry: PI}};
  return s;
}

export function granja() {
  const s = escenario({n0: 40, n1: 220, sombra: 22});
  suelo(s, 300, 300, '#7aa84a'); s.add(caja(6, 0.02, 40, '#a8865a', 0, 0.01, -10));
  const gr = new THREE.Group(); gr.add(caja(8, 5, 7, '#a8322a', 0, 2.5, 0)); for (const sx of [-1, 1]) { const t = caja(5.4, 0.25, 7.4, '#5a3a2a', sx * 2.2, 6.0, 0); t.rotation.z = -sx * 0.6; gr.add(t); } gr.add(caja(3, 3.4, 0.1, '#ffffff', 0, 1.7, 3.52)); gr.add(caja(2.8, 3.2, 0.1, '#7a2a22', 0, 1.7, 3.55)); gr.position.set(-6, 0, -12); s.add(gr);
  s.add(cil(1.4, 1.4, 9, '#c8c8d0', 0, 4.5, -16, 16)); s.add(malla(new THREE.SphereGeometry(1.4, 16, 8, 0, PI * 2, 0, PI / 2), '#a8a8b0', 0, 9, -16));
  for (let x = -14; x <= 14; x += 2) { s.add(caja(0.12, 1.1, 0.12, '#8a6a4a', x, 0.55, 2)); } s.add(caja(28, 0.1, 0.06, '#8a6a4a', 0, 0.9, 2)); s.add(caja(28, 0.1, 0.06, '#8a6a4a', 0, 0.5, 2));
  const r = rnd(19); for (let i = 0; i < 5; i++) { const v = new THREE.Group(); v.add(caja(1.4, 0.8, 0.7, '#f4f4f0', 0, 1, 0)); v.add(caja(0.5, 0.5, 0.5, '#f4f4f0', 0.9, 1.3, 0)); v.add(caja(0.4, 0.3, 0.71, '#1a1a1e', -0.2, 1.1, 0)); for (const a of [-0.5, 0.5]) for (const b of [-0.25, 0.25]) v.add(caja(0.15, 0.6, 0.15, '#f4f4f0', a, 0.3, b)); v.position.set(4 + r() * 10, 0, -4 - r() * 14); v.rotation.y = r() * 6; s.add(v); }
  for (let i = 0; i < 8; i++) arbol(s, -20 + r() * 40, -30 - r() * 30, 1 + r());
  const tr = new THREE.Group(); tr.add(caja(1.6, 1, 2.4, '#3a8a3a', 0, 1, 0)); tr.add(caja(1.2, 1.1, 1, '#3a8a3a', 0, 2, -0.4)); for (const a of [-0.8, 0.8]) { const w = cil(0.7, 0.7, 0.4, '#1a1a1e', a, 0.7, -0.6, 14); w.rotation.z = PI / 2; tr.add(w); const w2 = cil(0.4, 0.4, 0.3, '#1a1a1e', a, 0.4, 0.9, 12); w2.rotation.z = PI / 2; tr.add(w2); } tr.position.set(3, 0, -2); tr.rotation.y = -0.6; s.add(tr);
  s.userData.camaras = {general: {de: [5, 2.4, 10], a: [4, 2.2, 9], mira: [-2, 2, -8], fov: 46}, granero: {de: [-3, 1.6, -2], a: [-3.4, 1.7, -2.6], mira: [-6, 2, -8.5], fov: 44}, campo: {de: [0, 1.5, 4.4], a: [0.6, 1.6, 4], mira: [8, 1, -10], fov: 44}};
  s.userData.marcas = {camino: {p: [0, 0, 0], ry: 0}, granero: {p: [-6, 0, -7.6], ry: 0}, valla: {p: [1.6, 0, 1.4], ry: PI}, tractor: {p: [2.2, 0, -0.6], ry: -0.4}, lejos: {p: [0, 0, -14], ry: PI}};
  return s;
}

export function puerto() {
  const s = escenario({n0: 40, n1: 220, sombra: 20});
  const mar = new THREE.Mesh(new THREE.PlaneGeometry(300, 300, 40, 40), mat('#2a6a9a')); mar.rotation.x = -PI / 2; mar.position.y = -0.8; s.add(mar);
  s.add(caja(6, 1, 30, '#8a7a6a', -6, -0.3, -5)); s.add(caja(18, 0.3, 3, '#8a6a4a', 4, 0.05, 0)); for (let x = -4; x <= 12; x += 2) s.add(cil(0.15, 0.15, 2, '#5a4a3a', x, -0.6, 1.4, 8));
  for (const x of [0, 6]) s.add(cil(0.18, 0.22, 0.5, '#2a2a30', x, 0.45, 1.2, 10));
  const barcos = []; for (const [x, z, c] of [[3, -3, '#e8e4dc'], [9, -4, '#c8402e'], [-1, -12, '#2a5ab0']]) { const b = new THREE.Group(); b.add(caja(2, 0.8, 5, c, 0, 0, 0)); b.add(caja(1.4, 1, 1.6, '#f4f4f0', 0, 0.9, 0.6)); b.add(cil(0.05, 0.05, 4, '#d8d8dc', 0, 2.4, -0.8, 6)); b.position.set(x, -0.5, z); s.add(b); barcos.push(b); }
  for (let i = 0; i < 4; i++) s.add(caja(2.4, 2.4, 6, ['#c8402e', '#2a7a5a', '#2a5ab0', '#e8a02e'][i], -6.5, 1.2 + (i % 2) * 2.4, -6 - Math.floor(i / 2) * 6.5));
  s.add(cil(0.4, 0.5, 9, '#f4f4f0', 14, 4.5, -18, 12)); s.add(cil(0.6, 0.6, 1, luz('#fff4c0'), 14, 9.4, -18, 12)); s.add(brillo('#fff4c0', 4, 14, 9.4, -18, 0.8));
  const p = mar.geometry.attributes.position; s.userData.mueve = (t) => { for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 0.3 + t) * 0.12); p.needsUpdate = true; barcos.forEach((b, i) => { b.position.y = -0.5 + Math.sin(t + i) * 0.08; b.rotation.z = Math.sin(t * 0.8 + i) * 0.03; }); };
  s.userData.camaras = {general: {de: [10, 2.8, 9], a: [9, 2.6, 8], mira: [1, 0.6, -4], fov: 46}, muelle: {de: [-2.6, 1.7, 3.4], a: [-2.2, 1.7, 3.0], mira: [6, 1, 0], fov: 44}, mar: {de: [6, 1.4, 2.4], a: [6, 1.5, 2.0], mira: [6, 0.8, -30], fov: 46}};
  s.userData.marcas = {muelle: {p: [3, 0.2, 0.4], ry: PI}, bolardo: {p: [0.4, 0.2, 0.8], ry: 0.4}, contenedor: {p: [-3.6, 0.2, -6], ry: -PI / 2}, borde: {p: [6, 0.2, 1.1], ry: PI}};
  return s;
}

export function cementerio() {
  const s = escenario({n0: 14, n1: 90, sombra: 16});
  suelo(s, 200, 200, '#4a6a3a'); const r = rnd(23);
  for (let i = 0; i < 28; i++) { const x = -10 + (i % 7) * 3.2 + r() * 0.4, z = -2 - Math.floor(i / 7) * 3 - r() * 0.4; if (Math.abs(x) < 1.2 && z > -4) continue; const t = new THREE.Group(); t.add(caja(0.9, 1.1, 0.2, '#9a9aa2', 0, 0.55, 0)); t.add(cil(0.45, 0.45, 0.2, '#9a9aa2', 0, 1.1, 0, 14).rotateX(PI / 2)); t.position.set(x, 0, z); t.rotation.z = (r() - 0.5) * 0.1; s.add(t); }
  for (let i = 0; i < 6; i++) arbol(s, -14 + r() * 28, -16 - r() * 10, 1 + r() * 0.6, '#2a3a2a');
  s.add(caja(3, 3.4, 2.4, '#7a7a82', 6, 1.7, -12)); s.add(malla(new THREE.ConeGeometry(2.2, 1.4, 4), '#6a6a72', 6, 4.1, -12).rotateY(PI / 4));
  for (let x = -16; x <= 16; x += 0.6) s.add(caja(0.05, 1.6, 0.05, '#1a1a1e', x, 0.8, 3)); s.add(caja(32, 0.06, 0.06, '#1a1a1e', 0, 1.5, 3));
  s.add(caja(0.6, 0.5, 0.05, '#c8a040', 0, 1.3, -1.9)); s.add(cil(0.08, 0.06, 0.2, '#e8402e', 0.4, 0.1, -1.6, 8));
  s.userData.camaras = {general: {de: [4, 2.2, 7], a: [3, 2.0, 6], mira: [-1, 1, -4], fov: 46}, tumba: {de: [0.8, 1.4, 1.4], a: [0.6, 1.4, 1.0], mira: [0, 0.9, -2], fov: 40}, lejos: {de: [-8, 3, 2], a: [-7, 2.8, 1.6], mira: [3, 0.6, -8], fov: 46}};
  s.userData.marcas = {tumba: {p: [0, 0, -0.6], ry: PI}, lado: {p: [1.4, 0, -0.8], ry: -2.4}, camino: {p: [0, 0, 1.8], ry: PI}, panteon: {p: [6, 0, -10.2], ry: 0}};
  return s;
}

export function feria() {
  const s = escenario({n0: 30, n1: 180, sombra: 20});
  suelo(s, 300, 300, '#6a5a4a'); const noria = new THREE.Group(); noria.position.set(-6, 9, -16); s.add(noria);
  for (let i = 0; i < 12; i++) { const a = i / 12 * PI * 2; const rr = caja(0.15, 8, 0.15, '#e8e8f0', Math.cos(a) * 4, Math.sin(a) * 4, 0); rr.rotation.z = a + PI / 2; noria.add(rr); const c = caja(1, 0.8, 0.8, ['#e8402e', '#f4c233', '#37c8b4', '#6a8ae8'][i % 4], Math.cos(a) * 8, Math.sin(a) * 8 - 0.6, 0); noria.add(c); noria.add(esf(0.15, luz('#fff4c0'), Math.cos(a) * 8, Math.sin(a) * 8, 0.3, 8)); }
  noria.add(malla(new THREE.TorusGeometry(8, 0.12, 6, 48), '#e8e8f0')); for (const sx of [-1, 1]) { const p = caja(0.4, 11, 0.4, '#c8c8d0', sx * 2.4, -4.5, 0); p.rotation.z = sx * 0.25; noria.add(p); }
  for (let i = 0; i < 3; i++) { const x = 1 + i * 4; s.add(caja(3, 2.4, 2, ['#e8402e', '#37c8b4', '#f4c233'][i], x, 1.2, -4)); for (let k = 0; k < 5; k++) { const t = caja(0.62, 0.1, 2.2, k % 2 ? '#ffffff' : ['#e8402e', '#37c8b4', '#f4c233'][i], x - 1.24 + k * 0.62, 2.6, -4); t.rotation.x = -0.3; s.add(t); } s.add(caja(2.6, 0.9, 0.05, luz('#fff0c0', 0.7), x, 1.5, -2.98, false)); }
  for (let x = -12; x <= 14; x += 1.2) s.add(esf(0.1, luz(['#ff4a4a', '#ffd040', '#4ac8ff'][Math.abs(Math.round(x / 1.2)) % 3]), x, 4 + Math.sin(x * 0.5) * 0.4, -2, 8));
  for (const [x, c] of [[-3, '#ff8ac0'], [10, '#ffd040']]) foco(s, c, 10, x, 4, 0, 14);
  s.userData.mueve = (t, o = {}) => { noria.rotation.z = o.noria === false ? 0 : t * 0.12; };
  s.userData.camaras = {general: {de: [6, 2.4, 10], a: [5, 2.2, 9], mira: [-1, 3, -8], fov: 48}, caseta: {de: [2.6, 1.6, 1.4], a: [2.4, 1.6, 1.0], mira: [5, 1.4, -3.4], fov: 42}, noria: {de: [-2, 1.2, 4], a: [-2.4, 1.4, 3.4], mira: [-6, 9, -16], fov: 52}};
  s.userData.marcas = {centro: {p: [0, 0, 0.6], ry: 0}, caseta: {p: [5, 0, -2.4], ry: PI}, caseta2: {p: [1, 0, -2.4], ry: PI}, noria: {p: [-5, 0, -8], ry: PI}, lejos: {p: [8, 0, -8], ry: PI}};
  return s;
}

export function graduacion() {
  const s = habitacion(18, 14, 7, '#6a4a3a', '#2a3a6a', '#2a3460', {n1: 90});
  s.add(caja(12, 1.0, 4, '#4a2e1c', 0, 0.5, -4.6)); s.add(caja(1, 1.3, 0.6, '#3a2418', 0, 1.65, -3.4)); s.add(caja(8, 3, 0.05, '#7a1a2a', 0, 4.4, -6.88)); s.add(letrero(6, 0.8, 'CLASS OF 2026', '#7a1a2a', '#f4c233', 0, 5.4, -6.8));
  for (const x of [-5, 5]) { s.add(caja(0.05, 3.4, 1.6, '#c8a040', x, 3.4, -6.7)); }
  for (let f = 0; f < 4; f++) for (let i = 0; i < 12; i++) { const x = -6.6 + i * 1.2 + (i > 5 ? 1.2 : 0); s.add(caja(0.6, 0.06, 0.6, '#2a2a30', x, 0.5, 0 + f * 1.4)); s.add(caja(0.6, 0.6, 0.06, '#2a2a30', x, 0.8, 0.3 + f * 1.4)); }
  const gorros = []; for (let i = 0; i < 10; i++) { const g = new THREE.Group(); g.add(caja(0.5, 0.04, 0.5, '#1a1a1e', 0, 0, 0)); g.add(cil(0.15, 0.18, 0.12, '#1a1a1e', 0, -0.08, 0, 10)); g.position.set(-6 + i * 1.3, -20, 1); s.add(g); gorros.push(g); }
  foco(s, '#fff4d0', 18, 0, 5, -2, 14); foco(s, '#fff0c0', 8, -4, 5, 2, 10); foco(s, '#fff0c0', 8, 4, 5, 2, 10);
  s.userData.mueve = (t, o = {}) => { gorros.forEach((g, i) => { if (o.gorros) { const u = (t * 0.5 + i * 0.13) % 1.4; g.position.y = 1 + 7 * Math.sin(Math.min(u, 1) * PI); g.rotation.set(t * 2 + i, t + i, 0); } else g.position.y = -20; }); };
  s.userData.camaras = {general: {de: [0, 3.2, 10], a: [0, 3.0, 9], mira: [0, 1.6, -4], fov: 48}, atril: {de: [1.2, 2.0, -1.4], a: [1.0, 2.0, -1.7], mira: [0, 1.9, -3.8], fov: 40}, publico: {de: [0, 2.6, -3], a: [0, 2.6, -2.6], mira: [0, 1.0, 3], fov: 46}};
  s.userData.marcas = {atril: {p: [0, 1.0, -3.9], ry: 0}, escenario: {p: [-2.4, 1.0, -4.2], ry: 0}, escenario2: {p: [2.4, 1.0, -4.2], ry: 0}, publico: {p: [-1.8, 0, 0], ry: PI, sentado: 0.45}, pasillo: {p: [0, 0, 3], ry: PI}};
  return s;
}

export function carcel() {
  const s = habitacion(5, 4.5, 3, '#7a7a7e', '#8a8a8e', '#848488');
  for (let x = -2.3; x <= 2.3; x += 0.22) s.add(cil(0.035, 0.035, 3, '#3a3a40', x, 1.5, 2.0, 8)); s.add(caja(4.8, 0.12, 0.1, '#3a3a40', 0, 2.9, 2.0)); s.add(caja(4.8, 0.12, 0.1, '#3a3a40', 0, 0.1, 2.0));
  s.add(caja(0.9, 0.5, 2, '#5a5a62', -1.6, 0.25, -1.1)); s.add(caja(0.85, 0.12, 1.9, '#8a9aa8', -1.6, 0.56, -1.1)); s.add(cil(0.22, 0.2, 0.4, '#e8e8ec', 1.8, 0.2, -1.8, 14));
  s.add(caja(0.6, 0.4, 0.04, luz('#c8d8f0', 0.6), 0, 2.3, -2.2, false)); for (let x = -0.24; x <= 0.24; x += 0.12) s.add(caja(0.03, 0.4, 0.03, '#2a2a2a', x, 2.3, -2.18));
  for (let i = 0; i < 4; i++) s.add(caja(0.02, 0.3, 0.005, '#2a2a2a', 1.0 + i * 0.08, 1.4, -2.2)); s.add(caja(0.36, 0.02, 0.005, '#2a2a2a', 1.12, 1.4, -2.2));
  s.add(cil(0.05, 0.05, 6, '#3a3a40', 0, -0.05, 3, 4)); foco(s, '#d8e8ff', 4, 0, 2.6, 0, 6); foco(s, '#e8f0ff', 6, 0, 2.6, 4, 8);
  s.userData.camaras = {general: {de: [1, 1.7, 5], a: [0.8, 1.7, 4.5], mira: [-0.4, 1.0, -1], fov: 46}, barrotes: {de: [-0.4, 1.6, 0.8], a: [-0.3, 1.6, 0.6], mira: [0.4, 1.4, 3.5], fov: 42}, cama: {de: [0.4, 1.3, 0.4], a: [0.2, 1.3, 0.1], mira: [-1.6, 0.6, -1.1], fov: 42}};
  s.userData.marcas = {cama: {p: [-1.6, 0, -0.6], ry: PI / 2, sentado: 0.6}, barrotes: {p: [0.4, 0, 1.5], ry: 0}, fuera: {p: [0.4, 0, 3], ry: PI}, rincon: {p: [1.6, 0, -1.4], ry: -2.4}};
  return s;
}

export function selva() {
  const s = escenario({n0: 10, n1: 60, sombra: 14});
  suelo(s, 200, 200, '#3a5a2a'); const r = rnd(61);
  for (let i = 0; i < 40; i++) { const x = (r() - 0.5) * 40, z = 2 - r() * 40; if (Math.abs(x) < 2 && z > -10) continue; const k = 1 + r() * 1.5; s.add(cil(0.2 * k, 0.3 * k, 7 * k, '#5a4a2a', x, 3.5 * k, z, 8)); for (let j = 0; j < 3; j++) s.add(malla(new THREE.IcosahedronGeometry(1.6 * k, 0), ['#2a6a2a', '#3a7a2a', '#1f5a2a'][j], x + (r() - 0.5) * 2, 7 * k + j * 0.6, z + (r() - 0.5) * 2)); }
  for (let i = 0; i < 30; i++) { const x = (r() - 0.5) * 20, z = 3 - r() * 16; if (Math.abs(x) < 1.2) continue; for (let j = 0; j < 5; j++) { const h = caja(0.25, 0.02, 1.2, '#3a8a3a', x, 0.4, z); h.rotation.set(-0.6, j * 1.25, 0); h.position.y = 0.35; s.add(h); } }
  for (let i = 0; i < 8; i++) { const l = cil(0.03, 0.03, 6, '#3a6a2a', -6 + i * 1.6, 5, -4 - r() * 6, 5); l.rotation.z = (r() - 0.5) * 0.3; s.add(l); }
  s.add(cil(1.2, 1.2, 0.1, mat('#4a8ab0'), 3, 0.02, -6, 20)); const moscas = []; for (let i = 0; i < 12; i++) { const m = esf(0.04, luz('#e8ff8a'), 0, 1, 0, 6); s.add(m); moscas.push(m); }
  s.userData.mueve = (t) => moscas.forEach((m, i) => m.position.set(Math.sin(t * 0.5 + i) * 3, 1 + Math.sin(t + i * 2) * 0.5, -3 + Math.cos(t * 0.4 + i) * 2));
  s.userData.camaras = {general: {de: [2, 1.8, 6], a: [1.6, 1.7, 5.2], mira: [-0.4, 1.4, -6], fov: 46}, bajo: {de: [-1, 0.6, 2], a: [-0.8, 0.7, 1.6], mira: [0, 4, -8], fov: 54}, charca: {de: [1.4, 1.5, -2.6], a: [1.6, 1.5, -3], mira: [3, 0.2, -6], fov: 42}};
  s.userData.marcas = {camino: {p: [0, 0, 0], ry: 0}, lejos: {p: [0, 0, -8], ry: PI}, charca: {p: [1.6, 0, -5], ry: 1.2}, tronco: {p: [-1.4, 0, -2.4], ry: 0.6}};
  return s;
}

export function fondo_mar() {
  const s = escenario({n0: 4, n1: 40, sombra: 12});
  s.fog.color.set('#0a3a5a'); suelo(s, 200, 200, '#c8b088'); const r = rnd(71);
  for (let i = 0; i < 30; i++) { const x = (r() - 0.5) * 24, z = 2 - r() * 20; if (Math.abs(x) < 1.5 && z > -6) continue; const c = ['#ff6a8a', '#ff9a4a', '#c86aff', '#4ac8a8'][i % 4]; for (let j = 0; j < 4; j++) { const b = cil(0.06, 0.1, 0.6 + r(), c, x + (r() - 0.5) * 0.4, 0.4, z + (r() - 0.5) * 0.4, 6); b.rotation.set((r() - 0.5) * 0.8, 0, (r() - 0.5) * 0.8); s.add(b); } }
  for (let i = 0; i < 6; i++) s.add(malla(new THREE.DodecahedronGeometry(0.8 + r() * 1.4, 0), '#6a6a72', (r() - 0.5) * 20, 0.3, -4 - r() * 14));
  const algas = []; for (let i = 0; i < 16; i++) { const a = cil(0.05, 0.08, 3 + r() * 3, '#2a7a3a', (r() - 0.5) * 18, 1.6, -2 - r() * 14, 5); s.add(a); algas.push(a); }
  const peces = []; for (let i = 0; i < 18; i++) { const p = new THREE.Group(); p.add(esf(0.18, ['#f4c233', '#ff7a2e', '#4ac8ff'][i % 3], 0, 0, 0, 10)); p.children[0].scale.set(1.6, 1, 0.6); p.add(malla(new THREE.ConeGeometry(0.14, 0.24, 4), ['#f4c233', '#ff7a2e', '#4ac8ff'][i % 3], -0.36, 0, 0).rotateZ(PI / 2)); s.add(p); peces.push(p); }
  const rayos = []; for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 20), new THREE.MeshBasicMaterial({color: '#bfefff', transparent: true, opacity: 0.08, side: THREE.DoubleSide, fog: false})); m.position.set(-6 + i * 3, 8, -6); m.rotation.z = 0.25; s.add(m); rayos.push(m); }
  s.userData.mueve = (t) => { peces.forEach((p, i) => { const a = t * 0.3 + i * 0.7; p.position.set(Math.cos(a) * (3 + i % 4), 1 + (i % 5) * 0.5, -5 + Math.sin(a) * (2 + i % 3)); p.rotation.y = -a - PI / 2; }); algas.forEach((a, i) => { a.rotation.z = Math.sin(t + i) * 0.12; }); rayos.forEach((m, i) => { m.material.opacity = 0.06 + 0.04 * Math.sin(t * 0.7 + i); }); };
  s.userData.camaras = {general: {de: [2, 1.8, 5], a: [1.6, 1.7, 4.4], mira: [-0.4, 1.2, -5], fov: 48}, arrecife: {de: [-1.6, 0.8, 0.6], a: [-1.4, 0.8, 0.2], mira: [-3, 0.4, -4], fov: 44}, arriba: {de: [0, 0.6, 2], a: [0, 0.7, 1.6], mira: [0, 9, -6], fov: 54}};
  s.userData.marcas = {centro: {p: [0, 0, 0], ry: 0}, flota: {p: [0.6, 1.2, -2], ry: 0.4}, roca: {p: [-2, 0, -3], ry: 0.6}, lejos: {p: [0, 0, -8], ry: PI}};
  return s;
}
