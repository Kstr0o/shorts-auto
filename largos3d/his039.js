// Decorados propios de his039: la gasolinera de noche con los coches que llegan, su tienda, el porche de la casa y una estrella.
// gas_noche: "coche" = azul | viejo | negro | camioneta | cisterna | no (quien ha llegado al surtidor tres), "llega": true (entra rodando).
// tienda_gas: "cartel" = borroso | nuevo (la foto del tablon), "vasos" = cafes en el mostrador (0 a 3), "cruci" = letras del crucigrama (OWL, DAD o vacio).
// porche: "bombilla" = encendida | apagada, "puerta" = abierta | cerrada.
import {gasolinera as gasolineraBase} from '../decorados3.js';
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
