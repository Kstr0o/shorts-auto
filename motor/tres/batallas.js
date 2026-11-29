// Sitios de batalla (El Laboratorio del Y Si): llanura, muralla, desfiladero, playa y plaza, con ejercitos de monigotes.
// El guion mueve las tropas desde la escena: "tropas": [{n, filas, en: [x, z, giro], color, avanza, ...}] y "flechas": {de, a}.
import {THREE, clamp, rnd, rampa, mat, luz, malla, caja, cil, esf, brillo, escenario, foco} from './piezas.js';

export const MAX = 1600;
// Un ejercito son instancias: cuesta casi lo mismo pintar 50 soldados que 1.500. Cada soldado es el monigote del canal en pequeno
// (cabeza negra con aro del color de su bando) con escudo y lanza.
function tropas(s) {
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(0, 0, 0, 'YXZ'), V = new THREE.Vector3(), UNO = new THREE.Vector3(1, 1, 1), col = new THREE.Color();
  const inst = (geo, m, n = MAX) => { const i = new THREE.InstancedMesh(geo, m, n); i.castShadow = true; i.frustumCulled = false; i.count = 0; i.setColorAt(0, col.set('#fff')); s.add(i); return i; };
  const blanco = () => new THREE.MeshToonMaterial({color: '#ffffff', gradientMap: rampa}), tinta = luz('#0d0a0c');
  const torso = inst(new THREE.CylinderGeometry(0.2, 0.28, 0.7, 8), blanco()), cabeza = inst(new THREE.SphereGeometry(0.3, 10, 8), tinta), halo = inst(new THREE.SphereGeometry(0.33, 10, 8), new THREE.MeshBasicMaterial({color: '#ffffff', side: THREE.BackSide}));
  const pata = inst(new THREE.BoxGeometry(0.07, 0.94, 0.07), tinta, MAX * 4), escudo = inst(new THREE.BoxGeometry(0.62, 0.95, 0.07), blanco()), lanza = inst(new THREE.CylinderGeometry(0.025, 0.025, 2.6, 5), mat('#8a5a34'));
  const lomo = inst(new THREE.BoxGeometry(0.5, 0.6, 1.7), blanco(), 400), cuello = inst(new THREE.BoxGeometry(0.28, 0.75, 0.4), blanco(), 400), flecha = inst(new THREE.BoxGeometry(0.03, 0.03, 0.95), mat('#5a3a24'), 400);
  const todas = [torso, cabeza, halo, pata, escudo, lanza, lomo, cuello, flecha];
  let px, pz, cs, sn, rx0;
  const pon = (m, lx, ly, lz, rx = 0, rz = 0) => {   // pieza en el sitio (lx, ly, lz) del soldado que esta en (px, pz) mirando a `giro`
    if (m.count >= m.instanceMatrix.count) return;
    if (rx0) { const y = ly, z = lz; ly = 0.25 + z * 0.2; lz = -y; rx -= 1.5; }                       // caido: tumbado boca arriba
    E.set(rx, Math.atan2(sn, cs), rz); Q.setFromEuler(E); V.set(px + lx * cs + lz * sn, ly, pz - lx * sn + lz * cs); m.setMatrixAt(m.count++, M.compose(V, Q, UNO));
  };
  const tinte = (m, c) => m.setColorAt(m.count - 1, col.set(c));
  s.userData.tropas = true;
  return (lista = [], t = 0, fl = null) => {
    todas.forEach(m => { m.count = 0; });
    lista.forEach((g, gi) => {
      const tortuga = g.forma === 'tortuga', n = g.n || 60, filas = g.filas || Math.max(1, Math.round(Math.sqrt(n / 3))), cols = Math.ceil(n / filas), sep = g.sep || (tortuga ? 0.72 : g.monta ? 1.7 : 1.15), medio = Math.max(1, (cols - 1) / 2 * sep);
      const [x0, z0, giro = 0] = g.en || [0, 0, 0], d = Math.min(Math.max(0, t - (g.espera || 0)) * (g.avanza || 0), g.hasta ?? 1e9), anda = g.avanza && d < (g.hasta ?? 1e9) && t > (g.espera || 0);
      const r = rnd(31 + gi * 7), c = g.color || '#c8221f', ce = g.escudo || c, lz2 = g.lanza !== false && !tortuga;
      cs = Math.cos(giro); sn = Math.sin(giro);
      for (let i = 0; i < n; i++) {
        const f = Math.floor(i / cols), k = i % cols, a = r(), b = r(), q = r();
        const lx = (k - (cols - 1) / 2) * sep + (tortuga ? 0 : (a - 0.5) * 0.25), lz = -f * sep + d + (g.curva || 0) * (lx / medio) ** 2 + (tortuga ? 0 : (b - 0.5) * 0.25);
        px = x0 + lx * cs + lz * sn; pz = z0 - lx * sn + lz * cs; rx0 = q < (g.caidos || 0);
        const paso = anda && !rx0 ? Math.sin(t * (g.monta ? 9 : 6.5) + i * 1.7) : 0, sube = Math.abs(paso) * 0.04 + (g.monta && !rx0 ? 0.8 : 0);
        if (g.monta && !rx0) {
          pon(lomo, 0, 1.15, 0); tinte(lomo, g.caballo || '#8a5a34'); pon(cuello, 0, 1.6, 0.8, -0.5); tinte(cuello, g.caballo || '#8a5a34');
          for (const [ax, az, s2] of [[-0.18, 0.65, 1], [0.18, 0.65, -1], [-0.18, -0.65, -1], [0.18, -0.65, 1]]) pon(pata, ax, 0.47, az + paso * s2 * 0.2, paso * s2 * 0.5);
        } else { pon(pata, -0.1, 0.47, 0, paso * 0.5); pon(pata, 0.1, 0.47, 0, -paso * 0.5); }
        pon(torso, 0, 1.3 + sube, 0); tinte(torso, c); pon(cabeza, 0, 2.0 + sube, 0); pon(halo, 0, 2.0 + sube, 0); tinte(halo, g.halo || c);
        if (g.escudo !== false) { if (tortuga) pon(escudo, 0, 2.42, 0.05, -1.45); else pon(escudo, -0.24, 1.3 + sube, 0.26); tinte(escudo, ce); }
        if (lz2) pon(lanza, 0.3, 1.7 + sube, 0.1, g.carga ? 1.25 : 0.12);
      }
    });
    if (fl) {   // lluvia de flechas de un punto a otro, en parabola y sin parar
      const n = Math.min(fl.n || 160, 400), [ax, az] = fl.de, [bx, bz] = fl.a, r = rnd(5), L = Math.hypot(bx - ax, bz - az), alto = fl.alto || L * 0.3; rx0 = false;
      for (let i = 0; i < n; i++) {
        const u = (t * 0.45 + r()) % 1, lat = (r() - 0.5) * (fl.ancho || 14), fon = (r() - 0.5) * (fl.fondo || 8), y = 1.6 + 4 * alto * u * (1 - u), vy = 4 * alto * (1 - 2 * u) / L;
        cs = (bz - az) / L; sn = (bx - ax) / L; px = ax + (bx - ax) * u; pz = az + (bz - az) * u; pon(flecha, lat, y, fon, -Math.atan(vy));
      }
    }
    todas.forEach(m => { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; });
  };
}
const arbol = (s, x, z, k = 1) => { s.add(cil(0.18 * k, 0.24 * k, 2.2 * k, '#8a5a34', x, 1.1 * k, z, 6)); s.add(malla(new THREE.IcosahedronGeometry(1.5 * k, 0), ['#4f9a4a', '#62ad52', '#3f8a44'][Math.abs(Math.round(x + z)) % 3], x, 3.1 * k, z)); };
const loma = (s, x, y, z, r, c, ky = 0.3) => { const m = esf(r, c, x, y, z, 16); m.scale.y = ky; m.castShadow = false; s.add(m); return m; };
const casa = (s, x, z, w, h, c = '#e0cfae', tej = '#b2512f') => { s.add(caja(w, h, w, c, x, h / 2, z)); const t = malla(new THREE.ConeGeometry(w * 0.78, h * 0.55, 4), tej, x, h + h * 0.27, z); t.rotation.y = Math.PI / 4; s.add(t); };

export function llanura() {
  const s = escenario({n0: 70, n1: 340, sombra: 70}), T = tropas(s);
  const suelo = caja(700, 0.2, 700, '#8fb860', 0, -0.1, 0, false); s.add(suelo); suelo.material = suelo.material.clone();
  const r = rnd(5); for (let i = 0; i < 60; i++) { const lado = r() < 0.5 ? -1 : 1; arbol(s, lado * (62 + r() * 60), -90 + r() * 170, 1 + r() * 0.9); }
  for (let i = 0; i < 9; i++) loma(s, -200 + i * 50, -4, -170 - r() * 50, 34 + r() * 26, ['#7aa860', '#6f9e5c', '#86b06a'][i % 3]);
  loma(s, -36, -0.6, 8, 12, '#86b06a', 0.3);
  s.userData.mueve = (t, o = {}) => { suelo.material.color.set({barro: '#8a6e4e', arena: '#d8c090', nieve: '#e8eef2'}[o.suelo] || '#8fb860'); T(o.tropas, t, o.flechas); };
  s.userData.camaras = {aerea: {de: [0, 46, 64], a: [0, 38, 52], mira: [0, 0, -6], fov: 42}, lado: {de: [-50, 3.4, 12], a: [-44, 3.8, 9], mira: [0, 2, -3], fov: 40}, frente: {de: [0, 3.4, 36], a: [0, 4.4, 30], mira: [0, 1.5, -20], fov: 46}, cenital: {de: [0, 96, 2], a: [0, 82, 2], mira: [0, 0, 0], fov: 40}};
  s.userData.marcas = {centro: {p: [0, 0, 0], ry: 0}, colina: {p: [-36, 2.95, 8], ry: 1.4}, filaA: {p: [0, 0, 24], ry: Math.PI}, filaB: {p: [0, 0, -24], ry: 0}};
  return s;
}

export function muralla() {
  const s = escenario({n0: 60, n1: 300, sombra: 60}), T = tropas(s), piedra = '#cdbb9c', osc = '#b3a184';
  s.add(caja(700, 0.2, 700, '#d8c090', 0, -0.1, 0, false));
  for (const x of [-36, 36]) s.add(caja(60, 9, 3, piedra, x, 4.5, -20)); s.add(caja(12, 3, 3, piedra, 0, 7.5, -20));
  const n = 110, alm = new THREE.InstancedMesh(new THREE.BoxGeometry(0.7, 0.8, 0.6), mat(piedra), n), M4 = new THREE.Matrix4(); for (let i = 0; i < n; i++) alm.setMatrixAt(i, M4.makeTranslation(-65.4 + i * 1.2, 9.4, -18.8)); alm.castShadow = true; s.add(alm);
  for (const x of [-9, 9, -44, 44]) { s.add(caja(6, 13, 6, osc, x, 6.5, -20)); for (const a of [-2.4, 0, 2.4]) for (const b of [-2.4, 2.4]) { s.add(caja(1, 0.9, 1, osc, x + a, 13.45, -20 + b)); s.add(caja(1, 0.9, 1, osc, x + b, 13.45, -20 + a)); } }
  s.add(caja(6, 6, 0.4, luz('#2a1c14'), 0, 3, -20.6, false)); const hojas = [-1, 1].map(k => { const h = caja(3, 6, 0.3, '#7a4a26', k * 1.5, 3, -18.6); s.add(h); return h; });
  const r = rnd(9); for (let i = 0; i < 46; i++) casa(s, -58 + r() * 116, -30 - r() * 46, 4 + r() * 3, 4 + r() * 7); s.add(caja(14, 16, 10, '#e8dcc0', 6, 8, -62)); for (let i = 0; i < 6; i++) s.add(cil(0.7, 0.8, 10, '#f0e8d4', -0.5 + i * 2.6, 5, -56.6, 10));
  for (let i = 0; i < 8; i++) loma(s, -210 + i * 60, -4, -170 - r() * 40, 40 + r() * 20, '#c8b088', 0.35);
  const cab = new THREE.Group(), mad = '#a8733c', mad2 = '#8a5a2c';   // el caballo de madera
  cab.add(caja(2.6, 2.4, 5.4, mad, 0, 5.0, 0)); for (const a of [-0.9, 0.9]) for (const b of [-2, 2]) cab.add(caja(0.6, 3.6, 0.7, mad2, a, 2.2, b)); const cu = caja(1.4, 3.6, 1.5, mad, 0, 7.4, 2.9); cu.rotation.x = 0.5; cab.add(cu); cab.add(caja(1.2, 1.3, 2.4, mad, 0, 9.0, 4.2)); cab.add(caja(0.3, 1.6, 2.6, mad2, 0, 8.0, 2.0)); cab.add(caja(3.6, 0.4, 7, mad2, 0, 0.5, 0)); for (const a of [-1.9, 1.9]) for (const b of [-2.4, 2.4]) { const w = cil(0.6, 0.6, 0.3, mad2, a, 0.6, b, 14); w.rotation.z = Math.PI / 2; cab.add(w); } s.add(cab);
  s.userData.mueve = (t, o = {}) => { const ab = o.puerta === 'abierta'; hojas.forEach((h, k) => { h.rotation.y = ab ? (k ? -1.4 : 1.4) : 0; h.position.set((k ? 1 : -1) * (ab ? 2.8 : 1.5), 3, ab ? -17.2 : -18.6); }); cab.visible = o.caballo != null; if (cab.visible) { cab.position.z = o.caballo - (o.caballoVel || 0) * t; cab.rotation.y = Math.PI; } T(o.tropas, t, o.flechas); };
  s.userData.camaras = {general: {de: [16, 4, 28], a: [12, 4.6, 21], mira: [0, 5, -20], fov: 44}, puerta: {de: [-5, 2.2, -2], a: [-3.6, 2.5, -6], mira: [0, 3.6, -20], fov: 42}, almena: {de: [12, 13.2, -17], a: [9, 12.6, -17.6], mira: [-6, 2, 16], fov: 48}, aerea: {de: [0, 52, 44], a: [0, 44, 32], mira: [0, 4, -24], fov: 44}};
  s.userData.marcas = {puerta: {p: [0, 0, -14], ry: 0}, almena: {p: [16, 9, -20], ry: 0}, almena2: {p: [-16, 9, -20], ry: 0}, campo: {p: [0, 0, 8], ry: Math.PI}, dentro: {p: [0, 0, -27], ry: 0}};
  return s;
}

export function desfiladero() {
  const s = escenario({n0: 50, n1: 260, sombra: 50}), T = tropas(s), r = rnd(14);
  s.add(caja(18, 0.4, 260, '#c8b48a', 0, -0.2, -20)); const mar = malla(new THREE.PlaneGeometry(600, 600), mat('#4a86a8'), 300, -1.4, 0, false); mar.rotation.x = -Math.PI / 2; s.add(mar); s.add(caja(5, 0.3, 260, '#e0d2b0', 10.5, -0.6, -20, false));
  for (let z = 60; z > -150; z -= 9) { const h = 20 + r() * 16, w = 14 + r() * 10; s.add(caja(w, h, 10 + r() * 3, ['#b09a80', '#a48e76', '#baa488'][Math.floor(r() * 3)], -9 - w / 2 + r() * 1.5, h / 2 - 1, z)); if (r() < 0.5) s.add(caja(3 + r() * 2, 2 + r() * 3, 3, '#a48e76', -8.6, 1, z + 3)); }
  loma(s, -70, 10, -40, 70, '#9a8870', 0.6);
  for (const x of [-5.5, 5.5]) s.add(caja(5, 1.5, 1.2, '#b8a890', x, 0.75, 0)); for (let i = 0; i < 5; i++) s.add(caja(0.8 + r(), 0.6 + r() * 0.6, 0.8 + r(), '#a89880', 6 + r() * 2.5, 0.3, -30 + i * 14));
  s.add(caja(2.6, 2, 2.6, '#a48e76', -6.6, 1, 8));
  s.userData.mueve = (t, o = {}) => T(o.tropas, t, o.flechas);
  s.userData.camaras = {general: {de: [6, 3, 24], a: [4.6, 3.6, 18], mira: [-1, 2, -12], fov: 44}, aerea: {de: [24, 40, 36], a: [19, 34, 28], mira: [0, 0, -8], fov: 44}, paso: {de: [0, 9, -44], a: [0, 8, -38], mira: [0, 1.6, 2], fov: 44}, mar: {de: [34, 6, 10], a: [29, 6, 8], mira: [0, 3, -4], fov: 40}};
  s.userData.marcas = {muro: {p: [0, 0, 3], ry: Math.PI}, roca: {p: [-6.6, 2, 8], ry: 2.5}, paso: {p: [0, 0, -22], ry: 0}, orilla: {p: [9.6, -0.45, 10], ry: -2.2}};
  return s;
}

export function playa() {
  const s = escenario({n0: 60, n1: 300, sombra: 55}), T = tropas(s), r = rnd(23);
  s.add(caja(700, 0.2, 700, '#e0cc98', 0, -0.1, 0, false)); const mar = malla(new THREE.PlaneGeometry(900, 400), mat('#3f88b0'), 0, 0.03, -222, false); mar.rotation.x = -Math.PI / 2; s.add(mar); s.add(caja(900, 0.02, 2.5, luz('#eaf6fa', 0.9), 0, 0.04, -21.5, false));
  const barcos = new THREE.Group(); for (let i = 0; i < 11; i++) { const g = new THREE.Group(), casco = cil(1.7, 0.9, 1.6, '#5a3a24', 0, 0.9, 0, 10); casco.scale.z = 4.2; g.add(casco); g.add(cil(0.12, 0.14, 7, '#7a4a26', 0, 4.6, 0, 6)); g.add(caja(5.4, 3.4, 0.08, i % 3 ? '#f0e6cc' : '#c8504a', 0, 5.6, 0.2)); g.add(caja(0.3, 2.2, 0.3, '#5a3a24', 0, 2.2, 7)); g.position.set(-55 + i * 11 + r() * 2, 0, -25 - r() * 5); g.rotation.y = (r() - 0.5) * 0.3; barcos.add(g); } s.add(barcos);
  const fuegos = []; for (let i = 0; i < 14; i++) { const x = -40 + r() * 80, z = 2 + r() * 26; const t = malla(new THREE.ConeGeometry(2.2, 3.2, 6), ['#e8d8b4', '#d8c49a', '#c8a878'][i % 3], x, 1.6, z); s.add(t); s.add(caja(0.9, 1.5, 0.1, luz('#3a2a1c'), x, 0.75, z + 1.96, false)); }
  for (const [x, z] of [[3, 4], [-14, 12], [20, 16]]) { s.add(cil(0.5, 0.6, 0.2, '#5a4a3c', x, 0.1, z, 8)); const b = brillo('#ff9a3a', 2.4, x, 0.8, z, 0.95); s.add(b); fuegos.push([b, foco(s, '#ff9a3a', 16, x, 1.2, z, 12)]); }
  for (let i = 0; i < 7; i++) loma(s, -150 + i * 50, -3, 70 + r() * 30, 30 + r() * 16, '#d8c490', 0.3); loma(s, 14, -1.5, 14, 8, '#e0cc98', 0.4);
  s.userData.mueve = (t, o = {}) => { barcos.visible = o.barcos !== false; fuegos.forEach(([b], i) => { b.scale.setScalar(2.4 + Math.sin(t * 11 + i) * 0.3); }); T(o.tropas, t, o.flechas); };
  s.userData.camaras = {general: {de: [10, 4, 30], a: [8, 4.2, 23], mira: [0, 2, -18], fov: 44}, orilla: {de: [-24, 3.4, -8], a: [-20, 3.6, -9.5], mira: [8, 2.4, -24], fov: 42}, aerea: {de: [0, 46, 50], a: [0, 38, 38], mira: [0, 0, -12], fov: 44}};
  s.userData.marcas = {orilla: {p: [0, 0, -15], ry: Math.PI}, tienda: {p: [-6, 0, 9], ry: 0.5}, fuego: {p: [4.6, 0, 4.6], ry: -2.3}, duna: {p: [14, 1.7, 14], ry: Math.PI}};
  return s;
}

export function plaza() {
  const s = escenario({n0: 60, n1: 300, sombra: 46}), T = tropas(s), r = rnd(41), adobe = ['#dcc098', '#d0b088', '#e4cca4'];
  s.add(caja(700, 0.2, 700, '#b8a888', 0, -0.1, 0, false)); s.add(caja(44, 0.06, 44, '#cfc0a4', 0, 0.02, 0, false));
  for (let i = 0; i < 4; i++) for (let k = -3; k <= 3; k++) {   // edificios bajos alrededor, con una puerta oscura cada uno
    if (i === 2 && k === 0) continue; const h = 4 + r() * 2, g = new THREE.Group(); g.add(caja(6.2, h, 7, adobe[Math.floor(r() * 3)], 0, h / 2, 0)); g.add(caja(6.8, 0.5, 7.6, '#b8904a', 0, h + 0.25, 0)); g.add(caja(1.4, 2.6, 0.1, luz('#2a1c14'), 0, 1.3, 3.52, false));
    g.position.set(k * 6.3, 0, -25.5); const piv = new THREE.Group(); piv.add(g); piv.rotation.y = i * Math.PI / 2; s.add(piv);
  }
  s.add(caja(8, 0.6, 8, '#a89880', 0, 0.3, 0)); s.add(caja(6, 0.6, 6, '#b8a890', 0, 0.9, 0)); for (const a of [-2.6, 2.6]) for (const b of [-2.6, 2.6]) s.add(cil(0.2, 0.2, 2.4, '#8a6a3c', a, 2.4, b, 6));
  for (let i = 0; i < 9; i++) { const x = -220 + i * 55, h = 60 + r() * 50, m = malla(new THREE.ConeGeometry(50 + r() * 20, h, 5), '#8a9a8a', x, h / 2 - 4, -210 - r() * 40, false); s.add(m); s.add(malla(new THREE.ConeGeometry(14, h * 0.26, 5), '#f0f4f4', x, h * 0.87 - 4, m.position.z, false)); }
  s.userData.mueve = (t, o = {}) => T(o.tropas, t, o.flechas);
  s.userData.camaras = {general: {de: [15, 6.4, 21], a: [12.5, 6, 17.5], mira: [0, 2, -2], fov: 46}, aerea: {de: [0, 54, 38], a: [0, 46, 30], mira: [0, 0, 0], fov: 44}, puerta: {de: [5, 2, -9], a: [4, 2.2, -12], mira: [-2, 2, -22], fov: 42}, centro: {de: [-9, 3.2, 11], a: [-7.4, 3.2, 9], mira: [0, 2.6, 0], fov: 38}};
  s.userData.marcas = {centro: {p: [0, 1.2, 0], ry: 0}, puerta: {p: [0, 0, -20], ry: 0}, esquina: {p: [-17, 0, 17], ry: 2.4}, entrada: {p: [0, 0, 19], ry: Math.PI}};
  return s;
}
