// Decorados propios de his039: la gasolinera de noche con los coches que llegan, su tienda, el porche de la casa y una estrella.
// gas_noche: "coche" = azul | viejo | negro | camioneta | cisterna | no (quien ha llegado al surtidor tres), "llega": true (entra rodando).
// tienda_gas: "cartel" = borroso | nuevo (la foto del tablon), "vasos" = cafes en el mostrador (0 a 3), "cruci" = letras del crucigrama (OWL, DAD o vacio).
// porche: "bombilla" = encendida | apagada, "puerta" = abierta | cerrada.
import {gasolinera as gasolineraBase} from '../decorados3.js';
import {cocina as cocinaBase} from '../decorados.js';
import {coche as cocheBase} from '../decorados2.js';
const PI = Math.PI;

export function gas_noche(P) {
  const {THREE, caja, cil, luz, brillo, foco} = P, s = gasolineraBase();
  const mio = s.children.find(o => o.isGroup && Math.abs(o.position.x - 0.3) < 0.01 && Math.abs(o.position.z - 1.2) < 0.01); mio.position.set(6.4, 0, -4.6); mio.rotation.y = 0.5;   // tu coche, aparcado
  const coches = {};
  for (const [k, c, alto] of [['azul', '#2a5ab0', 0], ['viejo', '#c8b48a', 0], ['negro', '#17181f', -0.08], ['camioneta', '#b03a2a', 0.2]]) {
    const g = new THREE.Group(), b = k === 'camioneta';
    g.add(caja(1.8, 0.6, b ? 4.6 : 3.9, c, 0, 0.65 + alto, 0)); g.add(caja(1.6, 0.6, b ? 1.5 : 2.1, c, 0, 1.22 + alto, b ? 0.5 : -0.2)); g.add(caja(1.62, 0.42, b ? 1.3 : 1.9, luz('#6a90b0', 0.7), 0, 1.24 + alto, b ? 0.5 : -0.2, false)); g.add(caja(1.4, 0.4, 0.04, luz('#9ac8e8', 0.7), 0, 1.24 + alto, b ? 1.27 : 0.87, false));
    if (b) { for (const x of [-0.86, 0.86]) g.add(caja(0.08, 0.35, 2.4, c, x, 1.3, -1.1)); g.add(caja(1.8, 0.35, 0.08, c, 0, 1.3, -2.26)); }
    g.add(caja(1.5, 0.16, 0.05, '#c8ccd4', 0, 0.5 + alto, b ? 2.32 : 1.97)); for (const a of [-0.92, 0.92]) for (const z of [-1.25, 1.3]) { const w = cil(0.36 + alto * 0.4, 0.36 + alto * 0.4, 0.22, '#1a1a1e', a, 0.36 + alto * 0.4, z, 14); w.rotation.z = PI / 2; g.add(w); }
    for (const x of [-0.62, 0.62]) { g.add(caja(0.32, 0.2, 0.06, luz('#fff4c8'), x, 0.75 + alto, b ? 2.32 : 1.97, false)); g.add(brillo('#fff0b8', 1.5, x, 0.75 + alto, (b ? 2.32 : 1.97) + 0.15, 0.75)); }
    s.add(g); coches[k] = g;
  }
  const cis = new THREE.Group(), tanque = cil(1.05, 1.05, 5.4, '#e8ecf2', 0, 1.95, -1.6, 24); tanque.rotation.x = PI / 2; cis.add(tanque); cis.add(caja(2.1, 0.3, 7.4, '#3a3a44', 0, 0.75, -0.6)); cis.add(caja(2.1, 1.9, 1.7, '#e8402e', 0, 1.75, 2.2)); cis.add(caja(1.8, 0.7, 0.05, luz('#9ac8e8', 0.9), 0, 2.15, 3.07, false));
  for (const a of [-1, 1]) for (const z of [-3.4, -2.3, 2.1]) { const w = cil(0.48, 0.48, 0.3, '#1a1a1e', a, 0.48, z, 16); w.rotation.z = PI / 2; cis.add(w); } cis.add(P.cartel(3, 0.8, (g, W, H) => { g.fillStyle = '#e8402e'; g.font = `700 ${H * 0.8}px Fredoka`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('GAS', W / 2, H / 2); }, 0, 0, 0)); cis.children.at(-1).position.set(-1.08, 2, -1.6); cis.children.at(-1).rotation.y = -PI / 2; const rot = cis.children.at(-1).clone(); rot.position.x = 1.08; rot.rotation.y = PI / 2; cis.add(rot);
  s.add(cis); coches.cisterna = cis;
  const faro = foco(s, '#fff0c0', 14, 1.4, 1, 4.6, 9);
  s.userData.mueve = (t, o = {}) => { const k = o.coche || 'no', x = o.llega ? Math.max(0, 1 - t / 1.3) ** 2 * 9 : 0; for (const c in coches) { coches[c].visible = c === k; coches[c].position.set(2.6 + x, 0, 0.9 - x * 0.35); coches[c].rotation.y = -0.45; } faro.intensity = k === 'no' ? 0 : 14; };
  Object.assign(s.userData.camaras, {
    general: {de: [5.4, 2.3, 9.2], a: [4.4, 2.1, 8.2], mira: [-0.4, 1.7, -1], fov: 46},
    careo: {de: [-0.75, 1.75, 6.6], a: [-0.75, 1.7, 5.7], mira: [-0.75, 1.5, 2], fov: 38},
    lejos: {de: [13, 3.4, 15], a: [11.5, 3.1, 13.5], mira: [0, 2.6, -2], fov: 44},
    surtidor: {de: [-0.6, 1.7, 4.4], a: [-1.0, 1.7, 3.6], mira: [-2.5, 1.3, -0.6], fov: 42},
  });
  Object.assign(s.userData.marcas, {yo: {p: [-1.8, 0, 2.6], ry: 0.75}, otro: {p: [0.35, 0, 2.5], ry: -0.75}, poste: {p: [-3.2, 0, 1.0], ry: 0.35}});
  return s;
}

export function estrella(P) {
  const {THREE, caja, esf, luz, brillo, escenario, rnd} = P, s = escenario({n0: 300, n1: 900, sombra: 12}), r = rnd(31), est = [];
  s.add(new THREE.Mesh(new THREE.SphereGeometry(450, 16, 12), new THREE.MeshBasicMaterial({color: '#070a1c', side: THREE.BackSide, fog: false})));
  for (let i = 0; i < 900; i++) { const a = r() * PI * 2, y = r() * 380 - 40; est.push(400 * Math.cos(a), y, 400 * Math.sin(a)); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(est, 3)); s.add(new THREE.Points(geo, new THREE.PointsMaterial({color: '#cfe0ff', size: 2.4, sizeAttenuation: false, fog: false})));
  s.add(esf(1.5, luz('#eaf4ff'), 9, 15, -40, 32)); s.add(brillo('#9ac8ff', 13, 9, 15, -40, 0.95)); s.add(brillo('#ffffff', 5, 9, 15, -40, 0.9));
  const rayo = [...Array(26)].map((_, i) => { const b = brillo('#cfe6ff', 0.9 - i * 0.025, 0, 0, 0, 0.9 - i * 0.03); s.add(b); return b; });
  s.add(caja(160, 6, 30, '#0c0f1c', 0, -3.6, -20, false)); for (let i = 0; i < 16; i++) { const h = 1 + r() * 2.4; s.add(P.malla(new THREE.ConeGeometry(0.8 + r(), h * 1.6, 7), '#0a0d18', -24 + i * 3.2 + r() * 2, h * 0.6 - 0.6, -16 - r() * 6, false)); }
  s.userData.mueve = t => rayo.forEach((b, i) => { const k = Math.max(0, Math.min(1, t / 6 - i * 0.012)); b.position.set(9 - 10 * k, 15 - 13.2 * k, -40 + 38 * k); });
  s.userData.camaras = {general: {de: [-1, 1.4, 8], a: [-0.6, 1.5, 6.5], mira: [3.6, 7.2, -30], fov: 46}, cerca: {de: [2, 6, -8], a: [3.4, 8, -14], mira: [8.4, 14.4, -40], fov: 40}};
  s.userData.marcas = {centro: {p: [0, 0, 0], ry: PI}};
  return s;
}

export function tienda_gas(P) {
  const {THREE, escenario, caja, cil, esf, luz, cartel, brillo, foco, rnd} = P;
  const s = escenario({n0: 14, n1: 70, sombra: 10, interior: true});
  s.add(caja(9, 0.2, 7, '#c9bfae', 0, -0.1, 0)); const pared = (w, c, x, z, ry) => { const m = P.malla(new THREE.PlaneGeometry(w, 3.4), c, x, 1.7, z, false); m.rotation.y = ry; m.receiveShadow = true; s.add(m); };   // de una cara: desde fuera no tapan
  pared(9, '#d8cdb8', 0, -3.42, 0); pared(7, '#cbbfa8', -4.5, 0, PI / 2); pared(7, '#cbbfa8', 4.5, 0, -PI / 2); pared(9, '#cbbfa8', 0, 3.5, PI); s.add(caja(4.6, 1.7, 0.04, luz('#16203c'), 0.6, 1.75, 3.46, false)); s.add(caja(4.8, 0.1, 0.1, '#e8402e', 0.6, 2.65, 3.42)); s.add(caja(4.8, 0.1, 0.1, '#e8402e', 0.6, 0.85, 3.42));
  s.add(caja(4.2, 1.0, 0.8, '#8a4a3a', 1.6, 0.5, -1.7)); s.add(caja(4.4, 0.07, 0.95, '#e8e0d0', 1.6, 1.03, -1.7));                        // mostrador
  s.add(caja(0.5, 0.4, 0.4, '#2a2a30', 3.2, 1.26, -1.7)); s.add(caja(0.42, 0.26, 0.02, luz('#9af2c8', 0.8), 3.2, 1.36, -1.49, false));      // caja registradora
  s.add(caja(0.55, 0.75, 0.45, '#3a3a44', 0.1, 1.44, -1.95)); s.add(caja(0.3, 0.06, 0.2, luz('#ff5a3a', 0.9), 0.1, 1.68, -1.71, false)); s.add(cil(0.13, 0.15, 0.24, '#4a2a1a', 0.1, 1.2, -1.78, 14));   // cafetera
  const r = rnd(9), cols = ['#e8603a', '#37c8b4', '#f4c233', '#8a6fd0', '#5aa0e0', '#62ad52'];
  for (let j = 0; j < 3; j++) { s.add(caja(4.2, 0.05, 0.35, '#8a6a4a', 1.8, 1.5 + j * 0.55, -3.25)); for (let x = -0.2; x < 3.8; x += 0.25) s.add(caja(0.17, 0.2 + r() * 0.18, 0.18, cols[Math.floor(r() * 6)], x, 1.65 + j * 0.55, -3.25)); }
  s.add(caja(2.2, 1.5, 0.06, '#b98a5a', -2.6, 1.9, -3.38)); s.add(caja(2.3, 0.07, 0.08, '#6a4a30', -2.6, 2.67, -3.36)); s.add(caja(2.3, 0.07, 0.08, '#6a4a30', -2.6, 1.14, -3.36));   // tablon
  const hoja = (w, h, x, y, pinta) => { const m = cartel(w, h, pinta, x, y, -3.33); s.add(m); return m; };
  const papel = (t, c) => (g, W, H) => { g.fillStyle = c; g.fillRect(0, 0, W, H); g.fillStyle = '#3a3a3a'; g.font = `700 ${H * 0.2}px Fredoka`; g.textAlign = 'center'; t.split('/').forEach((l, i) => g.fillText(l, W / 2, H * (0.38 + i * 0.28), W * 0.9)); };
  hoja(0.5, 0.42, -3.35, 2.25, papel('LOST/DOG', '#ffe9b0')); hoja(0.55, 0.42, -1.85, 2.3, papel('TRUCK/FOR SALE', '#cfe8ff')); hoja(0.5, 0.4, -1.85, 1.6, papel('YARD/SALE', '#ffd0d8'));
  const missing = nuevo => (g, W, H) => {
    g.fillStyle = nuevo ? '#ffffff' : '#e6dcc2'; g.fillRect(0, 0, W, H); g.fillStyle = nuevo ? '#c8201e' : '#cdbb9c'; g.font = `700 ${H * 0.15}px Fredoka`; g.textAlign = 'center'; g.fillText('MISSING', W / 2, H * 0.18, W * 0.9);
    g.fillStyle = nuevo ? '#cfe0f0' : '#ddd1b5'; g.fillRect(W * 0.14, H * 0.24, W * 0.72, H * 0.58);
    if (nuevo) { g.fillStyle = '#e8803a'; g.fillRect(W * 0.28, H * 0.66, W * 0.44, H * 0.16); g.fillStyle = '#ffffff'; g.beginPath(); g.arc(W / 2, H * 0.5, W * 0.19, 0, 7); g.fill(); g.lineWidth = 6; g.strokeStyle = '#2a1c18'; g.stroke(); g.fillStyle = '#6a3a1e'; g.beginPath(); g.arc(W / 2, H * 0.46, W * 0.2, PI, 0); g.fill(); g.fillStyle = '#1a1a1e'; for (const d of [-0.07, 0.07]) { g.beginPath(); g.arc(W * (0.5 + d), H * 0.52, W * 0.022, 0, 7); g.fill(); } }
    g.fillStyle = nuevo ? '#2a2a30' : '#cdbb9c'; g.font = `700 ${H * 0.09}px Fredoka`; g.fillText(nuevo ? 'AGE 17' : '. . .', W / 2, H * 0.93);
  };
  const viejo = hoja(0.62, 0.86, -2.6, 1.95, missing(false)), nuevo = hoja(0.62, 0.86, -2.6, 1.95, missing(true));
  const vasos = [0, 1, 2].map(i => { const g = new THREE.Group(); g.add(cil(0.075, 0.055, 0.2, '#ffffff', 0, 0.1, 0, 14)); g.add(cil(0.078, 0.07, 0.07, '#8a4a2a', 0, 0.1, 0, 14)); g.add(cil(0.08, 0.08, 0.02, '#3a2418', 0, 0.2, 0, 14)); g.position.set(0.75 + i * 0.32, 1.07, -1.5); s.add(g); return g; });
  const cruci = {}; for (const t of ['OWL', 'DAD', '']) { const m = cartel(0.62, 0.4, (g, W, H) => { g.fillStyle = '#f6f1e2'; g.fillRect(0, 0, W, H); g.fillStyle = '#4a4a4a'; g.font = `600 ${H * 0.13}px Fredoka`; g.textAlign = 'center'; g.fillText('STILL AWAKE AT 3 A.M.', W / 2, H * 0.2, W * 0.92); for (let i = 0; i < 3; i++) { const a = H * 0.5, x = W / 2 + (i - 1.5) * a, y = H * 0.36; g.fillStyle = '#fff'; g.fillRect(x, y, a, a); g.lineWidth = 7; g.strokeStyle = '#1a1a1e'; g.strokeRect(x, y, a, a); g.fillStyle = t === 'DAD' ? '#1f7a3a' : '#c8301e'; g.font = `700 ${H * 0.4}px Fredoka`; if (t) g.fillText(t[i], x + a / 2, y + a * 0.8); } }, 2.25, 1.085, -1.55); m.rotation.x = -PI / 2; s.add(m); cruci[t] = m; }
  for (const x of [-1.8, 1.8]) { s.add(caja(1.8, 0.06, 0.3, luz('#fff2d8'), x, 3.35, -0.8, false)); foco(s, '#ffe6b8', 6, x, 3.0, -0.8, 9); }
  s.userData.mueve = (t, o = {}) => { viejo.visible = o.cartel !== 'nuevo'; nuevo.visible = o.cartel === 'nuevo'; vasos.forEach((v, i) => { v.visible = i < (o.vasos || 0); }); for (const k in cruci) cruci[k].visible = k === (o.cruci || ''); };
  s.userData.camaras = {
    general: {de: [-2.6, 2.0, 3.3], a: [-2.2, 1.9, 2.8], mira: [0.6, 1.25, -1.9], fov: 48},
    charla: {de: [-0.9, 1.75, -0.2], a: [-0.6, 1.7, -0.45], mira: [2.0, 1.45, -1.75], fov: 42},
    tablon: {de: [-1.7, 1.75, -0.9], a: [-2.1, 1.85, -1.6], mira: [-2.6, 1.92, -3.4], fov: 42},
    vasos: {de: [0.2, 1.75, 0.3], a: [0.5, 1.65, 0.0], mira: [1.1, 1.12, -1.5], fov: 36},
    june: {de: [2.8, 2.0, -0.6], a: [2.75, 2.0, -0.85], mira: [2.4, 1.86, -2.55], fov: 40},
    contra: {de: [0.95, 2.0, -2.95], a: [0.95, 2.0, -2.8], mira: [0.95, 1.78, -0.7], fov: 52},
    crucigrama: {de: [2.2, 2.0, -0.6], a: [2.24, 1.9, -0.85], mira: [2.25, 1.08, -1.56], fov: 38},
  };
  s.userData.marcas = {mostrador: {p: [2.4, 0, -2.55], ry: 0}, cliente: {p: [1.6, 0, -0.75], ry: PI}, cliente2: {p: [0.3, 0, -0.7], ry: PI}, tablon: {p: [-3.75, 0, -2.6], ry: 0.9}, centro: {p: [-0.7, 0, 0.3], ry: 0.3}, puerta: {p: [-3.2, 0, 1.4], ry: 1.2}};
  return s;
}

export function porche(P) {
  const {THREE, escenario, caja, cil, esf, luz, brillo, foco, malla, rnd} = P;
  const s = escenario({n0: 24, n1: 120, sombra: 14});
  s.add(caja(120, 0.2, 120, '#7a9a5a', 0, -0.1, 0)); s.add(caja(2, 0.02, 16, '#c9bfa6', 0, 0.01, 9, false));
  s.add(caja(11, 4.2, 6, '#e4ddd0', 0, 2.1, -4.2)); for (let y = 0.5; y < 4.2; y += 0.35) s.add(caja(11.04, 0.03, 6.04, '#c4bcae', 0, y, -4.2, false));        // casa de tablas
  const tejado = malla(new THREE.CylinderGeometry(0.01, 7.6, 2.4, 4), '#7a4a3a', 0, 5.4, -4.2); tejado.rotation.y = PI / 4; tejado.scale.z = 0.75; s.add(tejado);
  s.add(caja(7, 0.3, 2.4, '#a88a68', 0, 0.15, 0)); s.add(caja(7.2, 0.16, 2.6, '#7a4a3a', 0, 3.3, 0)); for (const x of [-3.3, -1.3, 1.3, 3.3]) s.add(caja(0.14, 3, 0.14, '#f2ede2', x, 1.75, 1.05)); s.add(caja(2, 0.15, 0.6, '#a88a68', 0, 0.07, 1.5));
  for (const x of [-2.3, 2.3]) s.add(caja(2, 0.07, 0.07, '#f2ede2', x, 1.15, 1.05));
  const dentro = caja(1.1, 2.2, 0.06, luz('#ffd89a', 0.95), 0, 1.4, -1.2, false); s.add(dentro); s.add(caja(1.3, 0.1, 0.12, '#f2ede2', 0, 2.55, -1.16)); for (const x of [-0.62, 0.62]) s.add(caja(0.12, 2.3, 0.12, '#f2ede2', x, 1.42, -1.16));
  const puerta = new THREE.Group(); puerta.add(caja(1.1, 2.2, 0.08, '#8a3a2a', 0.55, 0, 0)); puerta.add(esf(0.05, '#e8c060', 0.98, -0.05, 0.08, 12)); puerta.position.set(-0.55, 1.4, -1.1); s.add(puerta);
  for (const x of [-2.6, 2.6]) { s.add(caja(1.3, 1.3, 0.08, '#f2ede2', x, 1.75, -1.18)); s.add(caja(1.1, 1.1, 0.1, '#33405a', x, 1.75, -1.17)); }
  s.add(cil(0.06, 0.09, 0.14, '#3a3a40', 1.35, 2.72, -1.05, 12)); const on = esf(0.12, luz('#fff0b0'), 1.35, 2.56, -1.0, 16), off = esf(0.12, '#6a6a70', 1.35, 2.56, -1.0, 16), halo = brillo('#ffcf70', 1.5, 1.35, 2.56, -0.9, 0.7); s.add(on, off, halo);
  const f = foco(s, '#ffcf80', 7, 1.35, 2.3, 0.1, 12), f2 = foco(s, '#ffd89a', 0, 0, 1.6, -0.6, 8);
  const r = rnd(6); for (let i = 0; i < 12; i++) { const x = (i % 2 ? 1 : -1) * (8 + r() * 14), z = -14 + r() * 14, k = 0.9 + r() * 0.8; s.add(cil(0.16 * k, 0.22 * k, 2.2 * k, '#7a5a3a', x, 1.1 * k, z, 8)); s.add(malla(new THREE.IcosahedronGeometry(1.5 * k, 1), ['#4f8a4a', '#5a9a52'][i % 2], x, 3.0 * k, z)); }
  s.add(cil(0.05, 0.05, 1.1, '#7a5a3a', -2.6, 0.55, 5, 8)); s.add(caja(0.35, 0.3, 0.6, '#c8402e', -2.6, 1.2, 5));                                             // buzon
  s.userData.mueve = (t, o = {}) => { const e = o.bombilla !== 'apagada'; on.visible = halo.visible = e; off.visible = !e; f.intensity = e ? 7 : 0; const a = o.puerta === 'abierta'; puerta.rotation.y = a ? 1.6 : 0; f2.intensity = a ? 3 : 0; };
  s.userData.camaras = {
    general: {de: [4.6, 2.2, 9.5], a: [3.8, 2.1, 8.2], mira: [0, 1.9, -1.5], fov: 44},
    bombilla: {de: [2.4, 1.8, 1.9], a: [2.2, 1.9, 1.3], mira: [1.3, 2.5, -1.0], fov: 34},
    puerta: {de: [2.7, 1.9, 4.4], a: [2.3, 1.85, 3.6], mira: [-0.2, 1.5, -0.6], fov: 42},
    visita: {de: [1.0, 2.2, -0.95], a: [0.9, 2.2, -0.8], mira: [-0.5, 2.08, 0.75], fov: 44},
    padre: {de: [1.15, 2.2, 1.9], a: [1.0, 2.2, 1.55], mira: [0.15, 2.05, -0.8], fov: 38},
    final: {de: [2.3, 2.25, 2.1], a: [2.2, 2.22, 1.7], mira: [2.0, 2.24, -0.1], fov: 34},
    lejos: {de: [-7, 3.2, 17], a: [-6, 3.0, 15.5], mira: [0, 2.2, -2], fov: 46},
  };
  s.userData.marcas = {puerta: {p: [0.2, 0.3, -0.8], ry: -0.2}, felpudo: {p: [-0.55, 0.3, 0.75], ry: 2.75}, escalon: {p: [-0.5, 0, 2.3], ry: PI}, camino: {p: [0.4, 0, 5.2], ry: PI}, banco: {p: [-2.3, 0.3, 0.2], ry: 0.3}, lado: {p: [2.0, 0.3, -0.1], ry: 0}};
  return s;
}

// ---------- decorados de los Shorts de his039 ----------
// cocina_vela: la cocina con la tarta. "vela" = todas | una | media | gota | no (cuanto queda de la sexta vela).
// comedor4: mesa para cuatro. "plato4" = vacio | sucio | comida, "vaso" = der | izq (el lado del cuarto plato), "pila" = platos en el aparador, "perro": true.
// vecinos: dos casas iguales de noche. "fuego" = suya | nuestra | no, "perro" = suyo | nuestro | sale | no.
// coche_gps: el coche con el navegador. "gps" = izquierda | para | ella | llegada (lo que pone en la pantalla; solo con la camara pantalla).
function hazPerro(P, c = '#b9773f') {
  const {THREE, caja, esf, cil} = P, g = new THREE.Group();
  g.add(caja(0.34, 0.32, 0.72, c, 0, 0.44, 0)); g.add(caja(0.34, 0.34, 0.34, c, 0, 0.78, 0.42)); g.add(caja(0.2, 0.16, 0.2, '#f0dcc0', 0, 0.7, 0.64)); g.add(esf(0.045, '#1a1014', 0, 0.76, 0.75, 10));
  for (const x of [-1, 1]) { g.add(caja(0.09, 0.24, 0.14, '#7a4a26', x * 0.2, 0.84, 0.36)); g.add(esf(0.035, '#1a1014', x * 0.09, 0.86, 0.6, 10)); for (const z of [-0.26, 0.26]) g.add(caja(0.1, 0.3, 0.1, c, x * 0.11, 0.15, z)); }
  const cola = cil(0.035, 0.05, 0.34, c, 0, 0.7, -0.42, 8); cola.rotation.x = -0.6; g.add(cola); g.userData.cola = cola; g.rotation.y = 0; return g;
}

export function cocina_vela(P) {
  const {THREE, cil, esf, luz, brillo, foco} = P, s = cocinaBase(), m0 = s.userData.mueve, velas = [], tx = 0.6, tz = 0.6;
  s.add(cil(0.5, 0.5, 0.03, '#ffffff', tx, 0.92, tz, 28)); s.add(cil(0.38, 0.38, 0.24, '#e86a9a', tx, 1.05, tz, 28)); s.add(cil(0.39, 0.39, 0.05, '#fff0f4', tx, 1.18, tz, 28));
  for (let i = 0; i < 6; i++) { const a = i * PI / 3 - 0.1, g = new THREE.Group(), palo = cil(0.03, 0.03, 0.3, ['#5aa0e0', '#e8402e', '#62ad52', '#f4c233', '#8a6fd0', '#37c8b4'][i], 0, 0.15, 0, 10), fuego = new THREE.Group(); palo.name = 'palo'; g.add(palo); fuego.add(P.malla(new THREE.ConeGeometry(0.045, 0.15, 10), luz('#ff9a2e'), 0, 0.08, 0, false)); fuego.add(esf(0.045, luz('#ffd060'), 0, 0.03, 0, 10)); fuego.add(brillo('#ffb040', 0.5, 0, 0.06, 0, 0.6)); g.add(fuego); g.position.set(tx + Math.cos(a) * 0.24, 1.2, tz + Math.sin(a) * 0.24); s.add(g); velas.push({palo, fuego}); }
  const l = foco(s, '#ffb050', 0, tx, 1.6, tz + 0.3, 5), K = {todas: 1, una: 0.75, media: 0.42, gota: 0.12, no: 0.1};
  s.userData.mueve = (t, o = {}) => { m0?.(t, o); const v = o.vela || 'no'; velas.forEach(({palo, fuego}, i) => { const viva = v === 'todas' || (i === 1 && v !== 'no'), k = v === 'todas' ? 1 : i === 1 ? K[v] : 0.35; palo.scale.y = k; palo.position.y = 0.15 * k; fuego.position.y = 0.3 * k; fuego.visible = viva; fuego.scale.setScalar(0.85 + 0.2 * Math.sin(t * 17 + i * 2) * Math.sin(t * 7)); }); l.intensity = v === 'no' ? 0 : (v === 'todas' ? 3 : 1) * (0.85 + 0.15 * Math.sin(t * 13)); };
  Object.assign(s.userData.camaras, {vela: {de: [1.65, 1.85, 2.6], a: [1.45, 1.75, 2.15], mira: [0.6, 1.2, 0.6], fov: 32}, tarta: {de: [0.6, 1.9, 4.0], a: [0.6, 1.8, 3.4], mira: [0.6, 1.2, 0.4], fov: 40}});
  Object.assign(s.userData.marcas, {soplar: {p: [0.6, 0, -0.75], ry: 0}, lado: {p: [2.5, 0, 1.6], ry: -2.0}});
  return s;
}

export function comedor4(P) {
  const {THREE, escenario, caja, cil, esf, luz, brillo, foco, malla, ventana} = P, s = escenario({n0: 14, n1: 60, sombra: 9, interior: true});
  s.add(caja(9, 0.2, 9, '#8a6248', 0, -0.1, 0.5)); const pared = (w, c, x, z, ry) => { const m = malla(new THREE.PlaneGeometry(w, 8), c, x, 4, z, false); m.rotation.y = ry; m.receiveShadow = true; s.add(m); };
  pared(9, '#c8d0b4', 0, -2.7, 0); pared(9, '#b8c2a4', -3.8, 0.5, PI / 2); pared(9, '#b8c2a4', 3.8, 0.5, -PI / 2); s.add(caja(9, 0.9, 0.05, '#8a9a78', 0, 0.45, -2.68, false)); s.add(caja(9, 0.07, 0.09, '#f0ead8', 0, 0.93, -2.66, false));
  ventana(s, 1.5, 1.3, -1.7, 2.3, -2.6, '#f0ead8');
  s.add(caja(2.7, 0.09, 1.25, '#b9773f', 0, 0.84, 0)); for (const x of [-1.15, 1.15]) for (const z of [-0.45, 0.45]) s.add(caja(0.1, 0.8, 0.1, '#7a4a26', x, 0.4, z));
  const silla = (x, z, ry) => { const g = new THREE.Group(); g.add(caja(0.5, 0.06, 0.5, '#7a4a26', 0, 0.5, 0)); g.add(caja(0.5, 0.7, 0.06, '#7a4a26', 0, 0.88, -0.25)); for (const a of [-0.2, 0.2]) for (const b of [-0.2, 0.2]) g.add(caja(0.05, 0.5, 0.05, '#5a3424', a, 0.25, b)); g.position.set(x, 0, z); g.rotation.y = ry; s.add(g); };
  silla(-1.75, 0.05, PI / 2); silla(1.75, 0.05, -PI / 2); silla(-0.62, -1.05, 0); silla(0.62, -1.05, 0);
  const plato = (x, y, z, comida) => { const g = new THREE.Group(); g.add(cil(0.23, 0.16, 0.035, '#ffffff', 0, 0.018, 0, 26)); g.add(cil(0.15, 0.15, 0.01, '#dfe6ea', 0, 0.038, 0, 26)); if (comida) { g.add(esf(0.07, '#8a4a2a', -0.05, 0.06, 0.02, 12)); g.add(esf(0.055, '#f4d870', 0.07, 0.055, -0.03, 12)); g.add(esf(0.045, '#62ad52', 0.03, 0.05, 0.08, 12)); } g.position.set(x, y, z); s.add(g); return g; };
  const vasoDe = (x, z) => { const g = new THREE.Group(); g.add(cil(0.07, 0.055, 0.2, '#bfe6f4', 0, 0.1, 0, 14)); g.add(cil(0.062, 0.062, 0.02, '#ffffff', 0, 0.19, 0, 14)); g.position.set(x, 0.89, z); s.add(g); return g; };
  plato(-1.0, 0.89, 0.05, true); plato(1.0, 0.89, 0.05, true); plato(-0.62, 0.89, -0.32, true); vasoDe(-1.05, -0.28); vasoDe(1.05, 0.4); vasoDe(-0.95, -0.42);
  const v = {vacio: plato(0.62, 0.89, -0.32), comida: plato(0.62, 0.89, -0.32, true), sucio: plato(0.62, 0.89, -0.32)}; for (const [x, z] of [[-0.05, 0.02], [0.06, 0.05], [0.0, -0.07]]) v.sucio.add(esf(0.035, '#8a4a2a', x, 0.045, z, 8));
  const vaso = vasoDe(0.27, -0.42), migas = plato(2.6, 1.09, -2.15); s.add(caja(1.7, 1.05, 0.7, '#7a5238', 2.6, 0.53, -2.25)); s.add(caja(1.8, 0.06, 0.78, '#5a3a28', 2.6, 1.07, -2.25)); migas.visible = false;   // aparador
  const pila = [0, 1, 2, 3].map(i => { const p = plato(2.55, 1.1 + i * 0.06, -2.1); for (let j = 0; j < 4; j++) p.add(esf(0.035, ['#8a4a2a', '#d9702e'][j % 2], Math.cos(j * 1.7 + i) * 0.1, 0.045, Math.sin(j * 1.7 + i) * 0.1, 8)); p.rotation.y = i; p.position.x += Math.sin(i * 2) * 0.03; return p; });
  s.add(cil(0.012, 0.012, 5, '#2a1410', 0, 5.2, 0, 6)); s.add(malla(new THREE.ConeGeometry(0.5, 0.36, 20, 1, true), new THREE.MeshToonMaterial({color: '#e8a03a', side: THREE.DoubleSide}), 0, 2.72, 0)); s.add(esf(0.1, luz('#fff0c0'), 0, 2.6, 0, 12)); s.add(brillo('#ffd9a0', 1.8, 0, 2.58, 0, 0.7)); foco(s, '#ffd8a0', 10, 0, 2.4, 0.4, 9);
  const perro = hazPerro(P); perro.position.set(-1.5, 0, 1.25); perro.rotation.y = 0.7; s.add(perro);
  s.userData.mueve = (t, o = {}) => { for (const k in v) v[k].visible = k === (o.plato4 || 'vacio'); vaso.position.x = o.vaso === 'izq' ? 0.97 : 0.27; pila.forEach((p, i) => { p.visible = i < (o.pila || 0); }); perro.visible = !!o.perro; perro.userData.cola.rotation.z = Math.sin(t * 14) * 0.6; };
  s.userData.camaras = {
    general: {de: [0.4, 2.35, 6.0], a: [0.25, 2.25, 5.5], mira: [0, 1.25, -0.4], fov: 44},
    ellos: {de: [0.5, 1.95, 3.1], a: [0.35, 1.85, 2.6], mira: [0.05, 1.3, -0.95], fov: 40},
    plato: {de: [0.2, 2.05, 1.75], a: [0.3, 1.95, 1.4], mira: [0.62, 1.14, -0.6], fov: 38},
    pila: {de: [1.7, 1.75, 0.0], a: [1.95, 1.65, -0.4], mira: [2.55, 1.2, -2.1], fov: 36},
    mama: {de: [0.6, 1.75, 2.2], a: [0.3, 1.7, 1.8], mira: [-1.6, 1.3, 0], fov: 40},
  };
  s.userData.marcas = {izq: {p: [-1.7, 0, 0.05], ry: PI / 2 - 0.3, sentado: 0.56}, der: {p: [1.7, 0, 0.05], ry: -PI / 2 + 0.3, sentado: 0.56}, fondo1: {p: [-0.62, 0, -1.0], ry: 0.12, sentado: 0.56}, fondo2: {p: [0.62, 0, -1.0], ry: -0.05, sentado: 0.56}, trona: {p: [0.62, 0.3, -0.95], ry: -0.12, sentado: 0.56}, aparador: {p: [1.5, 0, -1.6], ry: 0.6}, pie: {p: [-2.3, 0, 1.2], ry: 1.0}, puerta: {p: [-2.6, 0, -1.4], ry: 0.6}};
  return s;
}

export function vecinos(P) {
  const {THREE, escenario, caja, cil, esf, luz, brillo, foco, malla} = P, s = escenario({n0: 30, n1: 140, sombra: 16}), fuegos = {};
  s.add(caja(120, 0.2, 120, '#5f8a4a', 0, -0.1, 0)); s.add(caja(120, 0.03, 6, '#4a4a52', 0, 0.01, 13, false)); s.add(caja(120, 0.06, 1.6, '#b8b0a4', 0, 0.02, 9, false));
  for (const [k, X] of [['suya', -4.3], ['nuestra', 4.3]]) {
    s.add(caja(5.6, 3.4, 4.6, '#e8dcc4', X, 1.7, -4.6)); for (let y = 0.4; y < 3.4; y += 0.34) s.add(caja(5.63, 0.03, 4.63, '#cdbfa4', X, y, -4.6, false));
    const tej = malla(new THREE.CylinderGeometry(0.01, 4.7, 2.0, 4), '#8a4238', X, 4.4, -4.6); tej.rotation.y = PI / 4; tej.scale.z = 0.85; s.add(tej); s.add(caja(0.6, 1.4, 0.6, '#9a5a4a', X - 1.5, 4.7, -5.2));
    s.add(caja(1.0, 2.1, 0.08, '#3a6a8a', X, 1.05, -2.28)); s.add(caja(1.2, 0.1, 0.12, '#ffffff', X, 2.15, -2.26)); s.add(esf(0.05, '#e8c060', X + 0.36, 1.05, -2.2, 10)); s.add(caja(1.6, 0.14, 0.8, '#b8b0a4', X, 0.07, -1.95));
    for (const d of [-1.8, 1.8]) { s.add(caja(1.3, 1.2, 0.08, '#ffffff', X + d, 1.65, -2.28)); s.add(caja(1.12, 1.02, 0.1, luz('#ffd89a', 0.9), X + d, 1.65, -2.26, false)); s.add(caja(0.05, 1.02, 0.12, '#ffffff', X + d, 1.65, -2.25)); }
    const f = new THREE.Group(); for (let i = 0; i < 9; i++) { const c = malla(new THREE.ConeGeometry(0.16 + (i % 3) * 0.06, 0.8 + (i % 4) * 0.25, 7), luz(['#ff7a1e', '#ffb030', '#ffe070'][i % 3]), -0.5 + (i % 5) * 0.25, 0.3 + (i % 2) * 0.12, (i % 2) * 0.12, false); f.add(c); }
    f.add(brillo('#ff8a2e', 3.4, 0, 0.6, 0.3, 0.8)); const humo = [...Array(7)].map((_, i) => { const h = esf(0.3 + i * 0.09, luz('#2a2430'), 0, 1.4 + i * 0.55, 0, 12); f.add(h); return h; }); f.position.set(X + 1.8, 1.25, -2.05); s.add(f); fuegos[k] = {f, humo, l: foco(s, '#ff7a2e', 0, X + 1.8, 2, 0, 12)};
    s.add(caja(1.7, 0.55, 3.6, '#c84a3a', X > 0 ? 8.6 : -8.6, 0.6, 1.2)); s.add(caja(1.5, 0.5, 1.8, '#c84a3a', X > 0 ? 8.6 : -8.6, 1.1, 1.0)); for (const a of [-0.85, 0.85]) for (const z of [0, 2.4]) { const w = cil(0.34, 0.34, 0.2, '#1a1a1e', (X > 0 ? 8.6 : -8.6) + a, 0.34, z, 14); w.rotation.z = PI / 2; s.add(w); }
  }
  for (let z = -2; z < 5; z += 0.8) s.add(malla(new THREE.IcosahedronGeometry(0.55, 1), '#3f7a3e', 0, 0.42, z));                                     // seto
  foco(s, '#ffdca0', 6, 4.3, 3.2, 3.6, 12); foco(s, '#ffdca0', 5, -4.3, 3.2, 3.2, 12);
  const perro = hazPerro(P); s.add(perro); const D = {suyo: [-2.5, 0, 1.0, 0.2], nuestro: [6.0, 0, 2.0, -0.3], sale: [4.3, 0.1, -1.0, 0.1]};
  s.userData.mueve = (t, o = {}) => {
    for (const k in fuegos) { const {f, humo, l} = fuegos[k], on = o.fuego === k; f.visible = on; l.intensity = on ? 16 * (0.8 + 0.2 * Math.sin(t * 21) * Math.sin(t * 9)) : 0; if (on) { f.children.slice(0, 9).forEach((c, i) => { c.scale.y = 0.75 + 0.4 * Math.abs(Math.sin(t * (7 + i) + i)); }); humo.forEach((h, i) => { h.position.set(Math.sin(t + i) * 0.2, 1.3 + ((t * 0.6 + i * 0.55) % 3.8), 0); }); } }
    const d = D[o.perro]; perro.visible = !!d; if (d) { perro.position.set(d[0], d[1], d[2]); perro.rotation.y = d[3]; } perro.userData.cola.rotation.z = Math.sin(t * 14) * 0.6;
  };
  s.userData.camaras = {
    general: {de: [1.4, 3.4, 15.5], a: [0.9, 3.1, 14], mira: [0, 1.9, -3], fov: 46},
    suya: {de: [-1.4, 2.1, 7.6], a: [-2.0, 2.0, 6.8], mira: [-3.9, 1.6, -1.6], fov: 44},
    familia: {de: [2.9, 2.0, 7.6], a: [3.3, 1.9, 7.0], mira: [4.2, 1.35, 1.6], fov: 42},
    nuestra: {de: [2.4, 2.3, 9.4], a: [2.9, 2.2, 8.4], mira: [4.5, 1.8, -2.4], fov: 46},
    puerta: {de: [6.9, 2.0, 4.6], a: [6.4, 1.9, 3.9], mira: [4.35, 1.15, -0.6], fov: 40},
    corre: {de: [6.6, 2.1, 7.4], a: [6.2, 2.0, 6.2], mira: [4.3, 1.3, -0.6], fov: 42}, grito: {de: [-0.9, 1.9, 7.4], a: [-1.3, 1.85, 6.6], mira: [-3.3, 1.7, -0.6], fov: 42},
    seto: {de: [3.4, 1.9, 5.4], a: [3.0, 1.85, 4.8], mira: [0.2, 1.4, 0.4], fov: 42},
  };
  s.userData.marcas = {c1: {p: [2.9, 0, 1.9], ry: -0.35}, c2: {p: [3.75, 0, 1.6], ry: -0.2}, c3: {p: [4.6, 0, 1.6], ry: -0.1}, c4: {p: [5.3, 0, 2.0], ry: -0.25}, seto: {p: [1.2, 0, 1.4], ry: -1.0}, s1: {p: [-5.4, 0, 0.8], ry: 0.3}, s2: {p: [-4.5, 0, 0.6], ry: 0.2}, s3: {p: [-3.6, 0, 1.0], ry: 0.2}, mira: {p: [-1.9, 0, 3.2], ry: -2.6}, entrada: {p: [4.3, 0.14, -1.5], ry: PI}, corre: {p: [4.3, 0, 4.4], ry: PI}, vuelto: {p: [4.3, 0, 0.2], ry: 0.35}};
  return s;
}

export function coche_gps(P) {
  const {THREE, caja, cartel, brillo} = P, s = cocheBase(), m0 = s.userData.mueve, grupo = new THREE.Group(), pant = {};
  const dib = (flecha, txt) => (g, W, H) => { g.fillStyle = '#16324a'; g.fillRect(0, 0, W, H); g.strokeStyle = '#2f5a7a'; g.lineWidth = 16; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(i * W / 4, 0); g.lineTo(i * W / 4 - 60, H); g.stroke(); g.beginPath(); g.moveTo(0, i * H / 4); g.lineTo(W, i * H / 4 + 40); g.stroke(); } g.fillStyle = '#ffffff'; g.textAlign = 'center'; g.textBaseline = 'middle'; if (flecha) { g.strokeStyle = '#ffd23a'; g.lineWidth = H * 0.11; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(W * 0.62, H * 0.62); g.lineTo(W * 0.62, H * 0.3); g.lineTo(W * 0.36, H * 0.3); g.stroke(); g.beginPath(); g.moveTo(W * 0.46, H * 0.15); g.lineTo(W * 0.33, H * 0.3); g.lineTo(W * 0.46, H * 0.45); g.stroke(); } g.font = `700 ${H * (flecha ? 0.17 : 0.2)}px Fredoka, sans-serif`; txt.split('/').forEach((l, i, a) => g.fillText(l, W / 2, flecha ? H * 0.83 : H * (0.5 + (i - (a.length - 1) / 2) * 0.24), W * 0.9)); };
  grupo.add(caja(0.86, 0.6, 0.05, '#16181c', 0, 0, -0.03)); for (const [k, f, t] of [['izquierda', true, 'TURN LEFT'], ['para', false, 'PULL OVER,/HONEY'], ['ella', false, 'IS SHE/NICE?'], ['llegada', false, 'YOU HAVE/ARRIVED']]) { const m = cartel(0.78, 0.52, dib(f, t), 0, 0, 0); grupo.add(m); pant[k] = m; }
  grupo.add(brillo('#7ac8ff', 1.4, 0, 0, 0.05, 0.25)); grupo.position.set(0.05, 1.78, -1.0); grupo.rotation.x = -0.12; s.add(grupo);
  s.userData.mueve = (t, o = {}) => { m0?.(t, o); grupo.visible = !!o.gps; for (const k in pant) pant[k].visible = k === o.gps; };
  s.userData.camaras.atras = {de: [0, 2.02, 2.35], a: [0, 1.97, 2.0], mira: [0.02, 1.66, -1.6], fov: 42}; s.userData.camaras.pantalla = {de: [0.3, 1.95, 0.35], a: [0.2, 1.9, 0.15], mira: [0.05, 1.77, -1.0], fov: 38};
  return s;
}
