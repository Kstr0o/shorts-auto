// Decorados propios de los Shorts de his035: la cocina con el telefono del abuelo, el cuarto con el castillo y el rincon de la abuela que teje.
// cocina_tel: "suena": true (el telefono tiembla y brilla). cuarto_castillo: "castillo": 0 a 3 (pisos montados).
// cuarto_lampara y salon_luz: "apagado": true (la lampara se apaga).
// rincon: "prenda" = escayola | calcetines | guante | vestido (lo que cuelga del perchero), "lana" = color del ovillo, "teje": true (mueve las agujas).
import {cocina as cocinaBase, dormitorio as dormitorioBase, salon as salonBase} from '../decorados.js';
const PI = Math.PI;

export function cocina_tel(P) {
  const {THREE, caja, cil, esf, brillo, foco, luz, malla} = P, s = cocinaBase(), m0 = s.userData.mueve;
  const tel = new THREE.Group();                                             // telefono amarillo de pared, con el cable suelto
  tel.add(caja(0.1, 0.62, 0.42, '#f4c233', 0, 0, 0)); tel.add(caja(0.09, 0.2, 0.3, '#fff0c0', 0.06, 0.08, 0)); for (let i = 0; i < 9; i++) tel.add(caja(0.03, 0.045, 0.06, '#6a4a1a', 0.08, 0.02 - Math.floor(i / 3) * 0.08 - 0.08, (i % 3 - 1) * 0.09, false));
  const auri = new THREE.Group(); auri.add(caja(0.1, 0.09, 0.56, '#e0a820', 0.12, 0.25, 0)); for (const z of [-0.23, 0.23]) auri.add(esf(0.09, '#e0a820', 0.1, 0.25, z, 14)); tel.add(auri);
  tel.position.set(-4.42, 1.65, 0.5); s.add(tel);
  s.add(cil(0.016, 0.016, 0.7, '#2a2020', -4.42, 1.0, 0.42, 8)); for (const d of [-0.05, 0, 0.05]) { const h = cil(0.006, 0.006, 0.12, '#e8803a', -4.42, 0.6, 0.42 + d, 6); h.rotation.x = d * 6; s.add(h); }   // cable cortado
  s.add(caja(0.02, 0.22, 0.16, '#fff0e0', -4.49, 0.42, 0.85)); s.add(caja(0.03, 0.05, 0.02, '#3a2020', -4.48, 0.44, 0.82, false)); s.add(caja(0.03, 0.05, 0.02, '#3a2020', -4.48, 0.44, 0.88, false));      // enchufe vacio
  const halo = brillo('#ffe08a', 1.7, -4.2, 1.7, 0.5, 0.45), f = foco(s, '#ffd870', 0, -3.8, 1.8, 0.6, 6); s.add(halo);
  s.userData.mueve = (t, o = {}) => { m0?.(t, o); const k = o.suena && (t % 1.4) < 0.8; tel.rotation.x = k ? Math.sin(t * 70) * 0.05 : 0; auri.position.y = k ? Math.abs(Math.sin(t * 55)) * 0.03 : 0; halo.visible = !!k; f.intensity = k ? 2 : 0; auri.visible = !o.descolgado; };
  Object.assign(s.userData.camaras, {telefono: {de: [-1.9, 1.8, 1.5], a: [-2.3, 1.75, 1.3], mira: [-4.4, 1.5, 0.5], fov: 34}, junto: {de: [-0.4, 1.9, 3.0], a: [-0.8, 1.85, 2.7], mira: [-3.7, 1.55, 0.3], fov: 38}, cable: {de: [-2.6, 0.9, 1.3], a: [-3.0, 0.8, 1.1], mira: [-4.42, 0.65, 0.55], fov: 34}});
  Object.assign(s.userData.marcas, {tel: {p: [-3.55, 0, -0.35], ry: 0.95}, tel2: {p: [-2.35, 0, -0.95], ry: -0.2}, mira: {p: [1.6, 0, 2.2], ry: -1.9}});
  return s;
}

export function cuarto_lampara(P) {
  const {THREE, cil, esf, luz, brillo, foco, malla} = P, s = dormitorioBase(), m0 = s.userData.mueve;
  s.add(cil(0.012, 0.012, 1.5, '#2a1410', -0.6, 3.2, -0.6, 6)); s.add(malla(new THREE.ConeGeometry(0.46, 0.4, 20, 1, true), new THREE.MeshToonMaterial({color: '#f4c233', side: THREE.DoubleSide}), -0.6, 2.4, -0.6));   // la ultima lampara, sobre la cama
  const on = esf(0.13, luz('#fff4c8'), -0.6, 2.26, -0.6, 14), off = esf(0.13, '#5a5a62', -0.6, 2.26, -0.6, 14), h = brillo('#ffd98a', 2.4, -0.6, 2.24, -0.5, 0.75), f = foco(s, '#ffd08a', 14, -0.5, 2.1, 0.1, 8); s.add(on, off, h);
  s.userData.mueve = (t, o = {}) => { m0?.(t, o); const a = !o.apagado; on.visible = h.visible = a; off.visible = !a; f.intensity = a ? (o.duda ? 14 * (0.45 + 0.55 * Math.abs(Math.sin(t * 9) * Math.sin(t * 23))) : 14) : 0; };
  s.userData.camaras.lampara = {de: [1.5, 1.5, 2.8], a: [1.2, 1.5, 2.3], mira: [-0.6, 2.2, -0.6], fov: 38};
  Object.assign(s.userData.camaras, {cuarto: {de: [2.2, 2.0, 5.4], a: [1.9, 1.9, 4.7], mira: [0.4, 1.3, -0.4], fov: 42}, suelo: {de: [1.6, 1.4, 4.6], a: [1.5, 1.35, 4.1], mira: [1.0, 0.8, 0.4], fov: 38}});
  Object.assign(s.userData.marcas, {suelo1: {p: [0.65, 0, 0.7], ry: 0.45, sentado: 0.16}, suelo2: {p: [1.55, 0, 0.6], ry: -0.35, sentado: 0.16}, yo: {p: [1.9, 0, -0.3], ry: -0.3}});
  return s;
}

export function salon_luz(P) {
  const s = salonBase(), m0 = s.userData.mueve, L = [];
  s.traverse(o => { if ((o.isPointLight || o.isSprite) && Math.abs(o.position.x + 3.9) < 0.05) L.push([o, o.isPointLight ? o.intensity : 1]); });   // la lampara de pie del salon
  s.userData.mueve = (t, o = {}) => { m0?.(t, o); for (const [l, k] of L) { if (l.isPointLight) l.intensity = o.apagado ? 0 : k; else l.visible = !o.apagado; } };
  return s;
}

export function cuarto_castillo(P) {
  const {THREE, caja, cil, malla} = P, s = dormitorioBase(), pisos = [], C = ['#5aa0e0', '#f4c233', '#e8603a'];
  for (let j = 0; j < 3; j++) { const g = new THREE.Group(), r = 0.52 - j * 0.14, y = 0.02 + j * 0.34; for (const x of [-r, r]) for (const z of [-r, r]) { g.add(cil(0.1, 0.1, 0.34, C[j], x, y + 0.17, z, 12)); g.add(malla(new THREE.ConeGeometry(0.14, 0.16, 12), C[(j + 2) % 3], x, y + 0.42, z)); } g.add(caja(r * 2, 0.26, r * 2, C[(j + 1) % 3], 0, y + 0.13, 0)); g.position.set(1.35, 0, 0.75); s.add(g); pisos.push(g); }
  for (const [x, z, c] of [[0.3, 1.5, 0], [2.3, 1.6, 1], [0.6, 0.0, 2], [2.4, 0.2, 0]]) s.add(caja(0.2, 0.14, 0.14, C[c], x, 0.07, z));
  s.userData.mueve = (t, o = {}) => pisos.forEach((g, i) => { g.visible = i < (o.castillo ?? 3); });
  Object.assign(s.userData.camaras, {suelo: {de: [1.35, 1.9, 6.6], a: [1.35, 1.7, 5.8], mira: [1.35, 0.95, 0.6], fov: 40}, castillo: {de: [2.4, 1.1, 3.0], a: [2.1, 1.0, 2.6], mira: [1.35, 0.5, 0.75], fov: 36}, puerta: {de: [-0.4, 1.8, 5.6], a: [-0.1, 1.75, 5.1], mira: [2.3, 1.15, 1.3], fov: 42}});
  Object.assign(s.userData.marcas, {suelo1: {p: [0.35, 0, 0.75], ry: 0.75, sentado: 0.16}, suelo2: {p: [2.35, 0, 0.75], ry: -0.75, sentado: 0.16}, entra: {p: [2.9, 0, 2.2], ry: -1.2}});
  return s;
}

export function rincon(P) {
  const {THREE, escenario, caja, cil, esf, luz, brillo, foco, malla, ventana, mat} = P, s = escenario({n0: 14, n1: 60, sombra: 9, interior: true});
  s.add(caja(9, 0.2, 7, '#9a6a4a', 0, -0.1, 0)); s.add(caja(9, 4, 0.2, '#c9d4c0', 0, 2, -3)); for (const x of [-4.2, 4.2]) s.add(caja(0.2, 4, 7, '#b9c6b0', x, 2, 0)); s.add(malla(new THREE.CylinderGeometry(1.9, 1.9, 0.02, 32), '#a8506a', -0.4, 0.01, 0, false));
  s.add(caja(1.3, 0.5, 1.0, '#7a5a9a', -1.2, 0.27, -0.9)); s.add(caja(1.3, 1.5, 0.25, '#6a4a8a', -1.2, 0.85, -1.4)); for (const x of [-1.9, -0.5]) s.add(caja(0.22, 0.8, 1.0, '#6a4a8a', x, 0.42, -0.9));                          // sillon
  s.add(cil(0.03, 0.03, 1.8, '#3a3a44', -2.6, 0.9, -1.6, 8)); s.add(cil(0.18, 0.3, 0.36, '#f4e0b8', -2.6, 1.95, -1.6)); s.add(brillo('#ffd9a0', 1.8, -2.6, 1.9, -1.6, 0.6)); foco(s, '#ffcf8a', 8, -2.4, 1.9, -1.2, 9);
  s.add(cil(0.34, 0.26, 0.3, '#b98a4a', -0.05, 0.15, 0.1, 16)); const bola = (c, x, y, z) => { const b = esf(0.15, c, x, y, z, 14); s.add(b); return b; }; bola('#e8603a', -0.15, 0.36, 0.05); bola('#f4c233', 0.08, 0.36, 0.18); bola('#5aa0e0', -0.02, 0.38, -0.05);
  ventana(s, 1.5, 1.3, -2.6, 2.6, -2.88, '#5a3424');
  for (const x of [0.85, 2.55]) s.add(cil(0.035, 0.035, 2.5, '#6a4a30', x, 1.25, -1.2, 8)); s.add(cil(0.03, 0.03, 1.8, '#6a4a30', 1.7, 2.45, -1.2, 8).rotateZ(PI / 2)); for (const x of [0.85, 2.55]) s.add(caja(0.08, 0.06, 0.8, '#6a4a30', x, 0.03, -1.2));   // perchero
  const pr = {}, grupo = k => { const g = new THREE.Group(); g.position.set(1.7, 1.55, -1.15); s.add(g); return pr[k] = g; }, hilo = (g, x, y) => g.add(cil(0.008, 0.008, 0.9 - y, '#e8e0d0', x, 0.45 + y / 2, 0, 6));
  { const g = grupo('escayola'), b = cil(0.2, 0.17, 0.75, '#f6f2e8', -0.18, 0.02, 0, 16), a = cil(0.17, 0.14, 0.62, '#f6f2e8', 0.12, -0.36, 0.0, 16); a.rotation.z = PI / 2; g.add(b, a); g.add(esf(0.2, '#f6f2e8', -0.18, -0.36, 0, 16)); for (let i = 0; i < 5; i++) g.add(malla(new THREE.TorusGeometry(0.195 - i * 0.005, 0.014, 6, 20), '#d8cfba', -0.18, 0.32 - i * 0.14, 0).rotateX(PI / 2)); hilo(g, -0.18, 0.4); }
  { const g = grupo('calcetines'); for (const x of [-0.26, 0.26]) { g.add(cil(0.12, 0.12, 0.4, '#ffd84a', x, 0.1, 0, 14)); const p = cil(0.12, 0.11, 0.26, '#ffd84a', x + 0.1, -0.13, 0, 14); p.rotation.z = PI / 2; g.add(p); g.add(cil(0.135, 0.135, 0.09, '#ffffff', x, 0.28, 0, 14)); g.add(esf(0.115, '#ffffff', x + 0.23, -0.13, 0, 12)); hilo(g, x, 0.32); } }
  { const g = grupo('guante'); g.add(caja(0.42, 0.44, 0.16, '#d8402e', 0, -0.05, 0)); for (let i = 0; i < 4; i++) g.add(cil(0.05, 0.05, 0.3, '#d8402e', -0.155 + i * 0.103, -0.4, 0, 10)); const d = cil(0.055, 0.055, 0.28, '#d8402e', 0.29, -0.12, 0, 10); d.rotation.z = 0.7; g.add(d); g.add(cil(0.23, 0.23, 0.16, '#ffffff', 0, 0.24, 0, 14)); hilo(g, 0, 0.3); }
  { const g = grupo('vestido'); g.add(cil(0.2, 0.62, 1.15, '#1a1a22', 0, -0.72, 0, 20)); g.add(cil(0.26, 0.2, 0.5, '#1a1a22', 0, 0.05, 0, 18)); for (const x of [-1, 1]) { const m = cil(0.09, 0.13, 0.85, '#1a1a22', x * 0.4, -0.12, 0, 12); m.rotation.z = x * 0.42; g.add(m); } g.add(cil(0.21, 0.21, 0.05, '#4a4a58', 0, -0.18, 0, 18)); g.add(malla(new THREE.TorusGeometry(0.13, 0.02, 8, 18), '#8a8a98', 0, 0.31, 0).rotateX(PI / 2)); hilo(g, 0, 0.32); }
  const ag = new THREE.Group(), a1 = cil(0.012, 0.012, 0.62, luz('#f0e8d8'), 0, 0, 0, 6), a2 = a1.clone(), pano = caja(0.4, 0.34, 0.03, '#1a1a22', 0, -0.2, 0.02); ag.add(a1, a2, pano); ag.position.set(-1.2, 1.12, -0.35); s.add(ag); const ovillo = esf(0.17, '#1a1a22', -0.75, 0.17, 0.25, 16); s.add(ovillo);
  s.userData.mueve = (t, o = {}) => { for (const k in pr) { pr[k].visible = k === o.prenda; pr[k].rotation.y = Math.sin(t * 1.1) * 0.12; } ag.visible = ovillo.visible = !!o.lana; if (o.lana) { pano.material = mat(o.lana); ovillo.material = mat(o.lana); } const v = o.teje ? 11 : 0; a1.rotation.z = 0.9 + Math.sin(t * v) * 0.18; a2.rotation.z = -0.9 - Math.sin(t * v + 1) * 0.18; ovillo.rotation.x = t * (o.teje ? 3 : 0); };
  s.userData.camaras = {
    general: {de: [2.6, 2.2, 5.0], a: [2.1, 2.0, 4.4], mira: [0.1, 1.15, -1.0], fov: 42},
    teje: {de: [-0.7, 1.7, 2.0], a: [-0.85, 1.6, 1.6], mira: [-1.2, 1.15, -0.7], fov: 38},
    perchero: {de: [1.9, 1.7, 2.6], a: [1.8, 1.6, 2.1], mira: [1.7, 1.35, -1.2], fov: 40},
  };
  s.userData.marcas = {sillon: {p: [-1.2, 0, -0.75], ry: 0, sentado: 0.58}, lado: {p: [0.55, 0, 0.35], ry: -0.7}, perchero: {p: [0.75, 0, 0.3], ry: 2.6}, vestido: {p: [1.7, 0, -0.5], ry: 0}, puerta: {p: [3.2, 0, 1.4], ry: -1.0}, frente: {p: [-0.1, 0, 0.9], ry: 0.2}};
  return s;
}
