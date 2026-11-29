// Decorados de la biblioteca. Son solo el sitio: cada uno devuelve una escena con `camaras` (encuadres generales con nombre),
// `marcas` (sitios donde el guion coloca a los personajes) y, si hace falta, `mueve(t, opciones)`.
import {THREE, W, camara, clamp, suave, mez, mez3, rnd, rampa, _mats, mat, luz, malla, caja, cil, esf, tex, cartel, texBrillo, brillo, escenario, HORAS, ANIMOS, _cielos, ambientar, ventana, foco, pega, monigote, sentar, brazo, alOido, cara, respira, movil, ondas, moverOndas} from './piezas.js';

// ------------------------------------------------------------------ decorados
function texVentanas(cols, filas, pared, enc, p, seed) { const r = rnd(seed); return tex(cols * 24, filas * 30, (g, w, h) => { g.fillStyle = pared; g.fillRect(0, 0, w, h); for (let i = 0; i < cols; i++) for (let j = 0; j < filas; j++) { g.fillStyle = r() < p ? enc : (pared === '#000000' ? '#000000' : '#3a2c34'); g.fillRect(i * 24 + 6, j * 30 + 8, 12, 16); } }); }

export function ciudad() {
  const s = escenario({n0: 40, n1: 190, sombra: 70});
  s.add(caja(400, 0.2, 400, '#5a4e50', 0, -0.1, 0, false));
  const r = rnd(7); const texs = [0, 1, 2, 3].map(i => texVentanas(6, 12, ['#a8705e', '#b98468', '#8f6258', '#c4957a'][i], ['#ffb050', '#ffd08a', '#ff8a4a', '#ffc070'][i], 0.28, 11 + i));
  const texsE = [0, 1, 2, 3].map(i => texVentanas(6, 12, '#000000', ['#ffb050', '#ffd08a', '#ff8a4a', '#ffc070'][i], 0.28, 11 + i));
  for (let x = -9; x <= 9; x++) for (let z = -10; z <= 4; z++) {
    if (Math.abs(x) < 1 && z > -3) continue;
    const h = 5 + r() * 16 + (r() < 0.12 ? 14 : 0), w = 4.2 + r() * 1.6, ti = Math.floor(r() * 4), t = texs[ti];
    const lado = new THREE.MeshToonMaterial({color: '#ffffff', map: t, gradientMap: rampa, emissive: '#ffffff', emissiveMap: texsE[ti], emissiveIntensity: 0.6}); s.userData.emis.push(lado);
    const techo = mat('#6a5450');
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, w), [lado, lado, techo, techo, lado, lado]); b.position.set(x * 7.2 + (r() - 0.5), h / 2, z * 7.2 + (r() - 0.5)); b.castShadow = b.receiveShadow = true; s.add(b);
  }
  for (let x = -9; x <= 9; x++) s.add(caja(0.12, 0.02, 400, luz('#ffb050', 0.5), x * 7.2 + 3.6, 0.02, 0, false));
  s.add(brillo('#ffd9a0', 26, -30, 46, -120, 0.9)); s.add(esf(5, luz('#ffe6c0'), -30, 46, -120));
  const llamadas = [[-10.8, 16, -21.6], [7.2, 22, -36], [18, 13, -14.4]].map(([x, y, z], i) => {
    const g = new THREE.Group(); g.position.set(x, y, z);
    g.add(brillo('#ffe2a0', 7, 0, 0, 0, 1)); const on = ondas(3, '#ffd27a', 0.6); on.rotation.z = Math.PI / 2; g.add(on); g.userData.on = on;
    const haz = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 60, 8), new THREE.MeshBasicMaterial({color: '#ffd27a', transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false})); haz.userData.haz = true; haz.position.y = 30; g.add(haz);
    s.add(g); return g;
  });
  s.userData.mueve = t => llamadas.forEach((g, i) => { moverOndas(g.userData.on, t + i * 0.3, 0.7, 3.5); g.userData.on.quaternion.copy(camara.quaternion); });
  s.userData.camaras = {aerea: {de: [0, 62, 50], a: [0, 44, 30], mira: [0, 8, -30], fov: 42}, ventana: {de: [-22, 20, -4], a: [-17, 18, -10], mira: [-10.8, 16, -21.6], miraA: [-6, 17, -26], fov: 34}};
  return s;
}

export function dormitorio() {
  const s = escenario({n0: 14, n1: 60, sombra: 8, interior: true});
  s.add(caja(9, 0.2, 8, '#a8704e', 0, -0.1, 0)); s.add(caja(9, 4.2, 0.2, '#e2c2ae', 0, 2.1, -3)); s.add(caja(0.2, 4.2, 8, '#d6b4a0', -4.2, 2.1, 0)); s.add(caja(0.2, 4.2, 8, '#d6b4a0', 4.2, 2.1, 0));
  s.add(caja(9, 0.14, 0.06, '#6a4030', 0, 0.07, -2.88));
  // cama, mesilla, alfombra, estanteria: cosas en varias distancias para que se note el fondo
  s.add(caja(2.3, 0.3, 3.3, '#6a4030', -1.3, 0.3, -1.2)); s.add(caja(2.2, 0.26, 3.2, '#c8504a', -1.3, 0.56, -1.2)); s.add(caja(2.3, 1.2, 0.14, '#6a4030', -1.3, 0.75, -2.85)); s.add(caja(1.5, 0.2, 0.6, '#f0d8c8', -1.3, 0.78, -2.3));
  s.add(caja(2.25, 0.3, 1.5, '#a03c38', -1.3, 0.6, -0.2));
  s.add(caja(0.7, 0.62, 0.6, '#6a4030', 0.45, 0.31, -2.55));
  const hora = cartel(0.5, 0.2, (g, w, h) => { g.fillStyle = '#140608'; g.fillRect(0, 0, w, h); g.fillStyle = '#ff4a36'; g.font = '700 150px Fredoka'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('2:14', w / 2, h / 2 + 8); }, 0.45, 0.75, -2.28); s.add(hora); s.add(caja(0.56, 0.26, 0.2, '#0d0a0c', 0.45, 0.75, -2.4));
  foco(s, '#ff4a36', 1.6, 0.45, 0.9, -1.9, 3);
  s.add(malla(new THREE.CylinderGeometry(1.5, 1.5, 0.02, 32), '#7a2e2a', 1.2, 0.01, 0.2, false));
  s.add(caja(1.6, 2.6, 0.4, '#6a4030', 2.9, 1.3, -2.7)); const r = rnd(5); for (let j = 0; j < 4; j++) for (let i = 0; i < 7; i++) s.add(caja(0.14, 0.34 + r() * 0.14, 0.26, ['#ff7a2e', '#37c8b4', '#f0d8c8', '#c8504a', '#ffb050'][Math.floor(r() * 5)], 2.3 + i * 0.2, 0.42 + j * 0.62, -2.52));
  // ventana con la ciudad fuera
  ventana(s, 1.9, 1.5, 1.9, 2.4, -2.89);
  
  s.userData.camaras = {general: {de: [3.6, 2.6, 4.4], a: [2.8, 2.2, 3.5], mira: [-0.4, 1.2, -0.9], fov: 40}, ventana: {de: [-2.6, 1.9, 3.2], a: [-2.0, 1.8, 2.6], mira: [1.2, 1.6, -2.4], fov: 42}};
  s.userData.marcas = {cama: {p: [-0.45, 0.2, -0.6], ry: 1.1, sentado: 0.55}, pie: {p: [1.3, 0, 0.4], ry: 0.5}, puerta: {p: [3.3, 0, 1.8], ry: -1.3}, ventana: {p: [1.9, 0, -1.9], ry: Math.PI}};
  return s;
}

export function oficina() {
  const s = escenario({n0: 18, n1: 75, sombra: 24, interior: true});
  s.add(caja(26, 0.2, 60, '#7a94a4', 0, -0.1, -20)); const techo = caja(26, 0.2, 60, '#e8f0f4', 0, 5.1, -20, false); techo.castShadow = false; s.add(techo);
  s.add(caja(0.2, 5.2, 60, '#a8c0cc', -13, 2.6, -20)); s.add(caja(0.2, 5.2, 60, '#a8c0cc', 13, 2.6, -20)); s.add(caja(26, 5.2, 0.2, '#98b2c0', 0, 2.6, -48));
  for (let z = 2; z > -48; z -= 6) for (const x of [-7, 0, 7]) { s.add(caja(3.4, 0.05, 1.0, luz('#eafaff'), x, 4.98, z, false)); }
  const cristal = luz('#ffb050'); s.userData.cristales.push(cristal); for (let z = -2; z > -48; z -= 8) { s.add(caja(0.12, 2.2, 3.4, cristal, -12.85, 2.6, z, false)); s.add(caja(0.12, 2.2, 3.4, cristal, 12.85, 2.6, z, false)); }
  // filas de mesas con pantallas y gente sentada (instancias: cuesta lo mismo pintar 10 que 120)
  const sitios = []; for (let z = -5; z > -44; z -= 3.4) for (const x of [-9.4, -6.6, -3.8, 3.8, 6.6, 9.4]) sitios.push([x, z]);
  const n = sitios.length, M4 = new THREE.Matrix4(), col = new THREE.Color(), r = rnd(21);
  const inst = (geo, m) => { const i = new THREE.InstancedMesh(geo, m, n); i.castShadow = i.receiveShadow = true; s.add(i); return i; };
  const mesas = inst(new THREE.BoxGeometry(2.4, 0.08, 1.2), mat('#c9d8e0')), patas = inst(new THREE.BoxGeometry(2.2, 0.76, 0.08), mat('#6c8898')), pant = inst(new THREE.BoxGeometry(0.9, 0.56, 0.05), luz('#9af2ff', 0.95)), marco = inst(new THREE.BoxGeometry(0.98, 0.64, 0.04), mat('#16242c'));
  const torsos = inst(new THREE.CylinderGeometry(0.2, 0.27, 0.66, 10), new THREE.MeshToonMaterial({color: '#ffffff', gradientMap: rampa})), cabezas = inst(new THREE.SphereGeometry(0.31, 16, 12), luz('#0d0a0c')), halos = inst(new THREE.SphereGeometry(0.335, 16, 12), new THREE.MeshBasicMaterial({color: '#3de0ff', side: THREE.BackSide})), sillas = inst(new THREE.BoxGeometry(0.6, 1.0, 0.1), mat('#22343e'));
  const ropa = ['#e8603a', '#37c8b4', '#f4c233', '#8a6fd0', '#e86a9a', '#5aa0e0', '#f0d8c8'];
  sitios.forEach(([x, z], i) => {
    mesas.setMatrixAt(i, M4.makeTranslation(x, 0.8, z)); patas.setMatrixAt(i, M4.makeTranslation(x, 0.38, z - 0.5));
    pant.setMatrixAt(i, M4.makeTranslation(x, 1.28, z - 0.34)); marco.setMatrixAt(i, M4.makeTranslation(x, 1.28, z - 0.37));
    torsos.setMatrixAt(i, M4.makeTranslation(x, 0.92, z + 0.75)); torsos.setColorAt(i, col.set(ropa[Math.floor(r() * ropa.length)]));
    cabezas.setMatrixAt(i, M4.makeTranslation(x, 1.6, z + 0.75)); halos.setMatrixAt(i, M4.makeTranslation(x, 1.6, z + 0.75)); sillas.setMatrixAt(i, M4.makeTranslation(x, 0.7, z + 1.08));
  });
  // el despacho de cristal del jefe al fondo del pasillo
  s.add(caja(6, 0.3, 5, '#2c4452', 0, 0.15, -43)); s.add(caja(3.2, 0.1, 1.3, '#16242c', 0, 1.2, -42)); s.add(caja(3, 0.9, 1.1, '#22343e', 0, 0.75, -42));
  for (const x of [-3, 3]) s.add(caja(0.1, 4.8, 5, new THREE.MeshBasicMaterial({color: '#9af2ff', transparent: true, opacity: 0.14}), x, 2.7, -43, false));
  for (const x of [-3, -1, 1, 3]) s.add(caja(0.08, 4.8, 0.08, '#16242c', x, 2.7, -40.5));
  s.add(cartel(2.6, 0.5, (g, w, h) => { g.fillStyle = '#16242c'; g.fillRect(0, 0, w, h); g.fillStyle = '#eafaff'; g.font = '700 62px Fredoka'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('MANAGER', w / 2, h / 2 + 4); }, 0, 4.4, -40.4));
  foco(s, '#eafaff', 3, 0, 4.2, -40, 9);
  // tu silla vacia, la unica con la pantalla en rojo
  s.add(caja(2.4, 0.08, 1.2, '#c9d8e0', 0, 0.8, -8)); s.add(caja(2.2, 0.76, 0.08, '#6c8898', 0, 0.38, -8.5)); const pr = luz('#ff4a36'); s.add(caja(0.9, 0.56, 0.05, pr, 0, 1.28, -8.34)); s.add(caja(0.98, 0.64, 0.04, '#16242c', 0, 1.28, -8.37)); s.add(caja(0.6, 1.0, 0.1, '#22343e', 0.2, 0.7, -6.9)); const lr = foco(s, '#ff4a36', 2.2, 0, 1.5, -7.6, 4);
  s.userData.mueve = (t, o = {}) => { pr.color.set(o.rojo ? '#ff4a36' : '#9af2ff'); lr.visible = !!o.rojo; };
  s.userData.camaras = {general: {de: [0, 3.6, 2], a: [0, 2.6, -8], mira: [0, 1.6, -30], fov: 46}, mesa: {de: [2.4, 1.7, -4.6], a: [1.8, 1.62, -5.4], mira: [0, 1.25, -8.3], fov: 34}, despacho: {de: [-2.2, 2.2, -35], a: [-1.6, 2.0, -36.8], mira: [0, 1.9, -40.9], fov: 32}};
  s.userData.marcas = {despacho: {p: [0, 0.3, -40.9], ry: 0}, mesa: {p: [0.05, 0.02, -7.2], ry: Math.PI, sentado: 0.5}, pasillo: {p: [1.9, 0, -3], ry: Math.PI}, entrada: {p: [0, 0, -1], ry: Math.PI}};
  return s;
}

export function cocina() {
  const s = escenario({n0: 14, n1: 60, sombra: 8, interior: true});
  s.add(caja(10, 0.2, 8, '#8a5a3c', 0, -0.1, 0)); s.add(caja(10, 4, 0.2, '#e8c89a', 0, 2, -3)); s.add(caja(0.2, 4, 8, '#dcb888', -4.6, 2, 0)); s.add(caja(0.2, 4, 8, '#dcb888', 4.6, 2, 0));
  s.add(caja(10, 1.1, 0.06, '#c8504a', 0, 0.55, -2.88, false));
  // encimera, armarios, nevera, fogon
  s.add(caja(5.2, 0.95, 0.9, '#f0e0c8', -1.6, 0.47, -2.45)); s.add(caja(5.3, 0.08, 1.0, '#5a3424', -1.6, 0.98, -2.42));
  for (let i = 0; i < 5; i++) { s.add(caja(0.9, 0.7, 0.03, '#e0cba8', -3.7 + i * 1.04, 0.47, -1.98)); s.add(esf(0.035, luz('#5a3424'), -3.4 + i * 1.04, 0.6, -1.95, 8)); s.add(caja(0.95, 0.9, 0.5, '#f0e0c8', -3.7 + i * 1.04, 3.0, -2.65)); }
  s.add(caja(1.1, 2.5, 1.0, '#eaf2f0', 2.4, 1.25, -2.4)); s.add(caja(0.05, 0.6, 0.05, '#8a9a98', 1.98, 1.6, -1.88));
  s.add(cil(0.2, 0.24, 0.3, '#c8504a', -2.6, 1.17, -2.4)); s.add(cil(0.12, 0.12, 0.36, '#37c8b4', -0.4, 1.2, -2.5)); s.add(caja(0.5, 0.34, 0.3, '#f4c233', -1.4, 1.19, -2.5));
  ventana(s, 1.5, 1.2, 0.6, 2.5, -2.89, '#5a3424');
  // mesa con dos tazas (una sin tocar) y la lampara encima
  s.add(cil(1.15, 1.15, 0.08, '#b9773f', 0.6, 0.86, 0.6, 28)); s.add(cil(0.1, 0.36, 0.84, '#7a4a26', 0.6, 0.42, 0.6));
  s.add(cil(0.09, 0.07, 0.14, '#f0e0c8', 0.25, 0.97, 0.75)); s.add(cil(0.09, 0.07, 0.14, '#c8504a', 1.1, 0.97, 0.35));
  s.add(caja(0.5, 0.02, 0.36, '#fff0e0', 0.7, 0.91, 0.95, false));
  s.add(cil(0.012, 0.012, 1.3, '#2a1410', 0.6, 3.3, 0.6, 6)); s.add(malla(new THREE.ConeGeometry(0.42, 0.34, 20, 1, true), new THREE.MeshToonMaterial({color: '#c8504a', gradientMap: rampa, side: THREE.DoubleSide}), 0.6, 2.6, 0.6)); s.add(esf(0.1, luz('#fff0c0'), 0.6, 2.5, 0.6, 12)); s.add(brillo('#ffd9a0', 1.8, 0.6, 2.48, 0.6, 0.7));
  const l = foco(s, '#ffcf8a', 9, 0.6, 2.35, 0.6, 9); l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.bias = -0.003;
  for (const [x, z, ry] of [[-0.75, 0.6, Math.PI / 2], [1.95, 0.6, -Math.PI / 2]]) { const g = new THREE.Group(); g.add(caja(0.5, 0.06, 0.5, '#7a4a26', 0, 0.5, 0)); g.add(caja(0.5, 0.6, 0.06, '#7a4a26', 0, 0.84, -0.24)); for (const a of [-0.2, 0.2]) for (const b of [-0.2, 0.2]) g.add(caja(0.05, 0.5, 0.05, '#5a3424', a, 0.25, b)); g.position.set(x, 0, z); g.rotation.y = ry; s.add(g); }
  s.userData.mueve = t => { l.intensity = (9 + Math.sin(t * 13) * 0.2) * (0.35 + 0.65 * s.userData.f); };
  s.userData.camaras = {general: {de: [3.6, 2.5, 4.8], a: [2.4, 2.2, 4.6], mira: [0.2, 1.2, 0.2], fov: 40}, mesa: {de: [0.6, 2.6, 3.6], a: [0.6, 2.3, 3.1], mira: [0.6, 1.0, 0.4], fov: 38}};
  s.userData.marcas = {silla1: {p: [-0.72, 0, 0.6], ry: Math.PI / 2 - 0.25, sentado: 0.56}, silla2: {p: [1.92, 0, 0.6], ry: -Math.PI / 2 + 0.25, sentado: 0.56}, encimera: {p: [-1.6, 0, -1.55], ry: Math.PI}, puerta: {p: [3.4, 0, 2.6], ry: -2.3}};
  return s;
}

export function puente() {
  const s = escenario({n0: 16, n1: 130, sombra: 34});
  const rio = malla(new THREE.PlaneGeometry(400, 400), mat('#4a86a8'), 0, -9, 0, false); rio.rotation.x = -Math.PI / 2; s.add(rio);
  s.add(caja(9, 0.5, 160, '#7a6e70', 0, -0.25, -40)); for (let z = 20; z > -110; z -= 5) s.add(caja(0.16, 0.02, 2.2, luz('#ffb050', 0.6), 0, 0.02, z, false));
  for (const x of [-4.4, 4.4]) { s.add(caja(0.14, 0.14, 160, '#8a4a40', x, 1.15, -40)); const n = 80, p = new THREE.InstancedMesh(new THREE.BoxGeometry(0.1, 1.15, 0.1), mat('#8a4a40'), n), M = new THREE.Matrix4(); for (let i = 0; i < n; i++) p.setMatrixAt(i, M.makeTranslation(x, 0.57, 20 - i * 2)); p.castShadow = true; s.add(p); }
  for (const z of [-18, -78]) { for (const x of [-5, 5]) s.add(caja(1.1, 30, 1.1, '#d2482e', x, 13, z)); s.add(caja(11, 1.2, 1.1, '#d2482e', 0, 22, z)); s.add(caja(11, 1.2, 1.1, '#d2482e', 0, 27.4, z)); s.add(brillo('#ff4a36', 3, 5, 28.4, z, 0.9)); s.add(brillo('#ff4a36', 3, -5, 28.4, z, 0.9)); }
  for (const x of [-5, 5]) { const pts = []; for (let z = 30; z >= -126; z -= 2) { const k = ((z + 18 + 600) % 60) / 60; pts.push(new THREE.Vector3(x, 4 + 24 * Math.pow(Math.abs(k - 0.5) * 2, 2), z)); if (Math.round(z) % 6 === 0) { const y = pts[pts.length - 1].y; s.add(cil(0.03, 0.03, y - 1.1, '#d2482e', x, (y + 1.1) / 2, z, 5)); } } s.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 160, 0.09, 6), mat('#d2482e'))); }
  const conos = [];
  for (let i = 0, z = 6; z > -100; z -= 12, i++) { const x = i % 2 ? 4.1 : -4.1; s.add(cil(0.07, 0.09, 5, '#1c0c0e', x, 2.5, z, 8)); s.add(caja(1.0, 0.08, 0.1, '#1c0c0e', x - Math.sign(x) * 0.45, 5, z)); s.add(brillo('#ffc070', 2.6, x - Math.sign(x) * 0.9, 4.9, z, 0.95));
    const c = new THREE.Mesh(new THREE.ConeGeometry(2.3, 5, 24, 1, true), new THREE.MeshBasicMaterial({color: '#ffb050', transparent: true, opacity: 0.11, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide})); c.userData.haz = true; c.position.set(x - Math.sign(x) * 0.9, 2.5, z); s.add(c); conos.push(c);
    if (i < 4) foco(s, '#ffb050', 14, x - Math.sign(x) * 0.9, 4.6, z, 9); }
  const r = rnd(3); const tv = texVentanas(5, 10, '#000000', '#ff9a4a', 0.3, 5); for (let i = 0; i < 40; i++) { const h = 10 + r() * 30; const m = new THREE.MeshToonMaterial({color: '#b08a80', gradientMap: rampa, emissive: '#ffffff', emissiveMap: tv, emissiveIntensity: 0.6}); s.userData.emis.push(m); const b = new THREE.Mesh(new THREE.BoxGeometry(7, h, 7), m); b.position.set((r() - 0.5) * 240, h / 2 - 9, -130 - r() * 40); s.add(b); }
  const nb = []; for (let i = 0; i < 26; i++) { const b = brillo('#a04a3a', 14 + r() * 12, (r() - 0.5) * 30, 0.5 + r() * 3, 10 - r() * 80, 0.1); b.material.blending = THREE.NormalBlending; b.userData.fijo = true; s.add(b); nb.push(b); s.userData.bancos.push(b); }
  s.userData.mueve = t => { nb.forEach((b, i) => { b.position.x += Math.sin(i) * 0.004; }); if (s.userData.f === 1) conos[0].material.opacity = 0.11 + (Math.sin(t * 23) > 0.92 ? -0.07 : 0); };
  s.userData.camaras = {general: {de: [-2.5, 1.2, 9], a: [-1.7, 1.5, 4.5], mira: [2.6, 2.0, -6], fov: 38}, lejos: {de: [-2.5, 1.6, 12], a: [-1.2, 2.6, 7], mira: [0.5, 5, -18], fov: 44}, aerea: {de: [0, 4, 12], a: [0, 26, 36], mira: [0, 4, -20], miraA: [0, 12, -40], fov: 44}};
  s.userData.marcas = {farola: {p: [3.2, 0, -6], ry: -0.45}, acera: {p: [-3.2, 0, 4], ry: Math.PI}, centro: {p: [0, 0, 2], ry: 0}, lejos: {p: [-2.6, 0, -30], ry: 0}};
  return s;
}


// ------------------------------------------------------------------ mas sitios de historias (29/11): salon, calle, cafeteria, hospital, tienda, clase, laboratorio, parque
function silla(s, x, z, ry, c = '#7a4a26') { const g = new THREE.Group(); g.add(caja(0.5, 0.06, 0.5, c, 0, 0.5, 0)); g.add(caja(0.5, 0.6, 0.06, c, 0, 0.84, -0.24)); for (const a of [-0.2, 0.2]) for (const b of [-0.2, 0.2]) g.add(caja(0.05, 0.5, 0.05, c, a, 0.25, b)); g.position.set(x, 0, z); g.rotation.y = ry; s.add(g); return g; }
function letrero(w, h, txt, fondo, color, x, y, z, ry = 0) { const m = cartel(w, h, (g, W, H) => { g.fillStyle = fondo; g.fillRect(0, 0, W, H); g.fillStyle = color; g.font = `700 ${Math.round(H * 0.6)}px Fredoka`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, W / 2, H / 2 + H * 0.04, W * 0.92); }, x, y, z); m.rotation.y = ry; return m; }
function habitacion(w, d, alto, suelo, fondo, lados, o = {}) {   // caja abierta hacia la camara: suelo, pared del fondo y dos laterales
  const s = escenario({n0: 14, n1: 70, sombra: Math.max(w, d) * 0.9, interior: true, ...o});
  s.add(caja(w, 0.2, d, suelo, 0, -0.1, 0)); s.add(caja(w, alto, 0.2, fondo, 0, alto / 2, -d / 2)); for (const x of [-1, 1]) s.add(caja(0.2, alto, d, lados, x * w / 2, alto / 2, 0));
  return s;
}
function lampara(s, x, y, z, c = '#c8504a', k = 8) { s.add(cil(0.012, 0.012, 1.2, '#2a1410', x, y + 0.75, z, 6)); s.add(malla(new THREE.ConeGeometry(0.4, 0.32, 20, 1, true), new THREE.MeshToonMaterial({color: c, gradientMap: rampa, side: THREE.DoubleSide}), x, y + 0.1, z)); s.add(esf(0.09, luz('#fff0c0'), x, y, z, 12)); s.add(brillo('#ffd9a0', 1.6, x, y, z, 0.7)); return foco(s, '#ffcf8a', k, x, y - 0.1, z, 9); }
function planta(s, x, z, k = 1) { s.add(cil(0.2 * k, 0.15 * k, 0.4 * k, '#c8704a', x, 0.2 * k, z)); for (let i = 0; i < 5; i++) { const h = caja(0.1 * k, 0.9 * k, 0.03, '#4f9a4a', x, 0.8 * k, z); h.rotation.set(0.35, i * 1.26, 0.3); s.add(h); } }

export function salon() {
  const s = habitacion(10, 8, 4.2, '#b9875a', '#e8d4b8', '#dcc4a6');
  s.add(malla(new THREE.CylinderGeometry(1.9, 1.9, 0.02, 32), '#6a8fa8', -0.6, 0.01, -0.2, false));                   // alfombra
  s.add(caja(3.2, 0.45, 1.1, '#5a8a80', -1.0, 0.25, -3.1)); s.add(caja(3.2, 1.0, 0.3, '#4a7a70', -1.0, 0.75, -3.6)); for (const x of [-2.75, 0.75]) s.add(caja(0.3, 0.75, 1.1, '#4a7a70', x, 0.45, -3.1));   // sofa
  for (const x of [-1.9, -0.1]) s.add(caja(0.7, 0.4, 0.16, '#f4c233', x, 0.72, -3.38));
  s.add(caja(1.5, 0.08, 0.8, '#7a4a26', -1.0, 0.42, -1.5)); for (const a of [-0.65, 0.65]) for (const b of [-0.3, 0.3]) s.add(caja(0.06, 0.4, 0.06, '#5a3424', -1.0 + a, 0.2, -1.5 + b)); s.add(cil(0.07, 0.055, 0.12, '#f0e0c8', -0.7, 0.52, -1.4)); s.add(caja(0.34, 0.03, 0.24, '#c8504a', -1.3, 0.48, -1.6));
  s.add(caja(0.5, 0.6, 2.2, '#5a3424', 4.55, 0.3, -1.4)); s.add(caja(0.08, 1.2, 2.0, '#16181c', 4.5, 1.4, -1.4)); const tele = luz('#9ad4ff'); s.add(caja(0.02, 1.08, 1.86, tele, 4.45, 1.4, -1.4, false)); const lt = foco(s, '#9ad4ff', 3, 3.6, 1.4, -1.4, 6);   // tele
  ventana(s, 2.2, 1.6, 2.4, 2.5, -3.89, '#6a4030'); s.add(caja(1.0, 1.3, 0.05, '#f0e0c8', -3.3, 2.5, -3.86)); s.add(caja(0.8, 1.1, 0.02, '#e8603a', -3.3, 2.5, -3.82, false)); s.add(caja(0.6, 0.6, 0.05, '#f0e0c8', -2.2, 2.9, -3.86)); s.add(caja(0.46, 0.46, 0.02, '#37c8b4', -2.2, 2.9, -3.82, false));
  s.add(cil(0.03, 0.03, 1.7, '#3a3a44', -3.9, 0.85, -3.2, 8)); s.add(cil(0.16, 0.26, 0.34, '#f4e0b8', -3.9, 1.85, -3.2)); s.add(brillo('#ffd9a0', 1.8, -3.9, 1.8, -3.2, 0.7)); foco(s, '#ffcf8a', 7, -3.9, 1.8, -3.0, 8);
  planta(s, 3.9, -3.3, 1.3); s.add(caja(0.12, 2.3, 1.1, '#8a5a34', -4.9, 1.15, 1.6));                                  // puerta en la pared izquierda
  s.userData.mueve = (t, o = {}) => { tele.color.set(o.tele === false ? '#16181c' : '#9ad4ff').multiplyScalar(o.tele === false ? 1 : 0.85 + Math.sin(t * 9) * 0.1); lt.visible = o.tele !== false; };
  s.userData.camaras = {general: {de: [3.4, 2.6, 5.2], a: [2.6, 2.3, 4.4], mira: [-0.8, 1.1, -1.6], fov: 40}, sofa: {de: [-1.6, 1.8, 3.4], a: [-1.2, 1.7, 2.8], mira: [-1, 1.0, -3], fov: 38}, tele: {de: [-3.6, 2.1, 2.6], a: [-3.0, 2.0, 2.2], mira: [3.8, 1.2, -1.6], fov: 42}};
  s.userData.marcas = {sofa: {p: [-1.7, 0, -2.75], ry: 0, sentado: 0.56}, sofa2: {p: [-0.3, 0, -2.75], ry: 0, sentado: 0.56}, tele: {p: [2.4, 0, -1.2], ry: Math.PI / 2}, centro: {p: [0.9, 0, 0.4], ry: 0}, puerta: {p: [-3.9, 0, 1.6], ry: 1.2}, ventana: {p: [2.4, 0, -2.9], ry: Math.PI}};
  return s;
}

export function calle() {
  const s = escenario({n0: 30, n1: 150, sombra: 30});
  s.add(caja(200, 0.2, 9, '#5a5a62', 0, -0.1, -4)); s.add(caja(200, 0.3, 30, '#b8b0a4', 0, 0, 15.5)); s.add(caja(200, 0.3, 5, '#b8b0a4', 0, 0, -11));
  for (let x = -60; x < 60; x += 5) s.add(caja(2.2, 0.02, 0.16, luz('#f0e8d8', 0.8), x, 0.02, -4, false)); for (let i = 0; i < 7; i++) s.add(caja(0.6, 0.02, 7.6, luz('#f0e8d8', 0.85), 9 + i * 1.1, 0.02, -4, false));
  const r = rnd(12), tv = texVentanas(5, 6, '#000000', '#ffc070', 0.35, 31), cristal = luz('#cfeaff'); s.userData.cristales.push(cristal);
  const tiendas = [['BAKERY', '#e8603a'], ['BOOKS', '#37a8b4'], ['CAFE', '#f4c233'], ['MARKET', '#62ad52'], ['PHARMACY', '#5aa0e0'], ['FLOWERS', '#e86a9a'], ['BANK', '#8a6fd0'], ['LAUNDRY', '#37c8b4']];
  for (let i = -6; i < 8; i++) {                                                   // fila de edificios con una tienda en cada bajo
    const x = i * 8.4, h = 9 + r() * 9, pared = ['#d8a888', '#c9b49a', '#b89a8a', '#e0c4a0'][Math.floor(r() * 4)], [nombre, c] = tiendas[(i + 16) % 8];
    const lado = new THREE.MeshToonMaterial({color: pared, gradientMap: rampa, emissive: '#ffffff', emissiveMap: tv, emissiveIntensity: 0.6}); s.userData.emis.push(lado);
    const b = new THREE.Mesh(new THREE.BoxGeometry(8, h, 8), [mat(pared), mat(pared), mat('#6a5450'), mat(pared), lado, mat(pared)]); b.position.set(x, h / 2 + 3.4, -17.6); b.castShadow = b.receiveShadow = true; s.add(b);
    s.add(caja(8, 3.4, 8, pared, x, 1.7, -17.6)); s.add(caja(5.2, 2.2, 0.1, cristal, x - 0.9, 1.5, -13.58, false)); s.add(caja(1.1, 2.3, 0.1, '#5a3a2a', x + 2.9, 1.3, -13.58, false));
    const toldo = caja(7.4, 0.12, 1.8, c, x, 3.0, -12.8); toldo.rotation.x = 0.25; s.add(toldo); s.add(letrero(4.6, 0.7, nombre, '#fff6e6', '#2a1a14', x, 3.9, -13.55));
  }
  for (let x = -40; x <= 40; x += 16) { for (const z of [1.2, -9.2]) { s.add(cil(0.07, 0.09, 4.6, '#2a2a30', x + (z < 0 ? 8 : 0), 2.3, z, 8)); s.add(esf(0.22, luz('#fff0c0'), x + (z < 0 ? 8 : 0), 4.7, z, 12)); s.add(brillo('#ffd9a0', 2.6, x + (z < 0 ? 8 : 0), 4.7, z, 0.85)); } if (Math.abs(x) < 20) foco(s, '#ffcf8a', 12, x, 4.4, 1.2, 10); }
  for (let x = -34; x <= 38; x += 12) { s.add(cil(0.16, 0.2, 2.2, '#8a5a34', x, 1.2, 0.9, 8)); s.add(malla(new THREE.IcosahedronGeometry(1.4, 1), '#62ad52', x, 3.2, 0.9)); }
  s.add(caja(2.2, 0.08, 0.55, '#b9773f', -4, 0.67, 3.2)); s.add(caja(2.2, 0.5, 0.08, '#b9773f', -4, 1.0, 2.94)); for (const x of [-4.9, -3.1]) s.add(caja(0.08, 0.5, 0.5, '#3a3a44', x, 0.4, 3.2));   // banco de la parada
  s.add(cil(0.05, 0.05, 2.8, '#3a3a44', -5.6, 1.55, 2.9, 8)); s.add(letrero(0.7, 0.7, 'BUS', '#5aa0e0', '#ffffff', -5.6, 2.8, 2.95));
  const coche = (x, z, c) => { const g = new THREE.Group(); g.add(caja(4.0, 0.7, 1.7, c, 0, 0.6, 0)); g.add(caja(2.2, 0.6, 1.5, c, -0.2, 1.2, 0)); g.add(caja(2.0, 0.44, 1.52, luz('#cfeaff', 0.8), -0.2, 1.22, 0, false)); for (const a of [-1.3, 1.3]) for (const b of [-0.85, 0.85]) { const w = cil(0.34, 0.34, 0.2, '#16181c', a, 0.34, b, 14); w.rotation.x = Math.PI / 2; g.add(w); } g.position.set(x, 0, z); s.add(g); return g; };
  coche(-14, -1.2, '#e8603a'); coche(20, -6.8, '#5aa0e0'); const pasa = coche(-60, -5.6, '#f4c233');
  s.userData.mueve = (t, o = {}) => { pasa.visible = o.trafico !== false; pasa.position.x = -50 + ((t * 9) % 100); };
  s.userData.camaras = {general: {de: [6, 2.6, 11], a: [4.6, 2.3, 9.6], mira: [0, 2.2, -8], fov: 42}, acera: {de: [-10, 1.7, 4.4], a: [-8.6, 1.7, 4.2], mira: [3, 1.5, 2.2], fov: 38}, alta: {de: [-4, 15, 16], a: [-2, 12, 14], mira: [0, 1, -6], fov: 44}};
  s.userData.marcas = {acera: {p: [0.5, 0.15, 2.4], ry: 0}, parada: {p: [-4, 0.15, 3.3], ry: 0, sentado: 0.6}, escaparate: {p: [-1, 0.15, -12.2], ry: 0}, paso: {p: [12, 0, -1], ry: Math.PI}, lejos: {p: [-12, 0.15, 2.2], ry: Math.PI / 2}};
  return s;
}

export function cafeteria() {
  const s = habitacion(12, 9, 4.2, '#8a6a52', '#e6d2b4', '#d8c0a0');
  s.add(caja(6.4, 1.1, 0.8, '#6a4030', -2.2, 0.55, -3.3)); s.add(caja(6.6, 0.08, 1.0, '#f0e0c8', -2.2, 1.14, -3.3)); s.add(caja(1.0, 0.7, 0.6, '#3a3a44', -4.2, 1.5, -3.4)); s.add(cil(0.05, 0.05, 0.3, '#c9d8e0', -4.2, 1.3, -3.0, 8));
  s.add(caja(1.6, 0.5, 0.7, new THREE.MeshBasicMaterial({color: '#eafaff', transparent: true, opacity: 0.3}), -1.2, 1.43, -3.3, false)); for (let i = 0; i < 4; i++) s.add(cil(0.14, 0.14, 0.1, ['#e8a05a', '#c8504a', '#f4c233', '#e86a9a'][i], -1.8 + i * 0.4, 1.25, -3.3, 12));
  s.add(caja(6.4, 0.08, 0.4, '#6a4030', -2.2, 2.3, -4.2)); const r = rnd(8); for (let i = 0; i < 12; i++) s.add(cil(0.09, 0.08, 0.2 + r() * 0.12, ['#f0e0c8', '#c8504a', '#37c8b4', '#f4c233'][i % 4], -5 + i * 0.5, 2.48, -4.2, 10));
  s.add(cartel(3.2, 1.0, (g, W, H) => { g.fillStyle = '#2a3a34'; g.fillRect(0, 0, W, H); g.fillStyle = '#fff6e6'; g.font = '700 46px Fredoka'; g.fillText('COFFEE  2.50', 24, 50); g.fillText('TEA     2.00', 24, 100); g.fillStyle = '#f4c233'; g.fillText('CAKE    3.00', 24, 150); }, -2.2, 3.3, -4.38));
  ventana(s, 2.6, 1.9, 3.8, 2.3, -4.39, '#6a4030');
  for (const [x, z] of [[2.4, -0.6], [-2.6, 0.4], [3.6, 2.4]]) { s.add(cil(0.75, 0.75, 0.06, '#b9773f', x, 0.86, z, 24)); s.add(cil(0.08, 0.3, 0.84, '#5a3424', x, 0.42, z)); silla(s, x - 1.1, z, Math.PI / 2); silla(s, x + 1.1, z, -Math.PI / 2); s.add(cil(0.08, 0.065, 0.13, '#f0e0c8', x - 0.3, 0.96, z + 0.1)); }
  const l = lampara(s, 2.4, 2.7, -0.6); lampara(s, -2.6, 2.7, 0.4, '#37a8b4', 6); planta(s, 5.3, -3.6, 1.4);
  s.add(caja(0.12, 2.4, 1.2, '#8a5a34', -5.9, 1.2, 2.4));
  s.userData.camaras = {general: {de: [5, 2.7, 6.2], a: [4, 2.4, 5.4], mira: [0, 1.2, -1.2], fov: 42}, mesa: {de: [2.4, 2.2, 3.4], a: [2.4, 2.0, 2.8], mira: [2.4, 1.0, -0.8], fov: 38}, barra: {de: [1.6, 1.9, 0.8], a: [1.0, 1.8, 0.4], mira: [-2.6, 1.4, -3.4], fov: 40}};
  s.userData.marcas = {mesa1: {p: [1.33, 0, -0.6], ry: Math.PI / 2 - 0.2, sentado: 0.56}, mesa2: {p: [3.47, 0, -0.6], ry: -Math.PI / 2 + 0.2, sentado: 0.56}, barra: {p: [-2.4, 0, -2.3], ry: Math.PI}, camarero: {p: [-3.0, 0, -3.95], ry: 0}, puerta: {p: [-4.8, 0, 2.4], ry: 1.3}, sola: {p: [-3.67, 0, 0.4], ry: Math.PI / 2 - 0.2, sentado: 0.56}};
  return s;
}

export function hospital() {
  const s = habitacion(9, 8, 4, '#b8ccd0', '#e4f0ee', '#d4e6e4');
  s.add(caja(9, 0.9, 0.06, '#a8d0c8', 0, 1.0, -3.88, false));
  s.add(caja(1.3, 0.2, 2.5, '#c9d8e0', -1.4, 0.55, -2.4)); s.add(caja(1.25, 0.2, 2.4, '#f4f8f8', -1.4, 0.74, -2.4)); s.add(caja(1.25, 0.14, 1.5, '#8ac0d8', -1.4, 0.87, -1.95)); s.add(caja(0.9, 0.16, 0.5, '#ffffff', -1.4, 0.9, -3.3)); s.add(caja(1.3, 1.0, 0.08, '#c9d8e0', -1.4, 0.9, -3.68));
  for (const x of [-2.0, -0.8]) for (const z of [-3.5, -1.3]) s.add(cil(0.04, 0.04, 0.5, '#8a9aa0', x, 0.25, z, 8));
  s.add(cil(0.025, 0.025, 2.2, '#8a9aa0', -2.6, 1.1, -3.2, 8)); s.add(caja(0.22, 0.34, 0.08, new THREE.MeshBasicMaterial({color: '#cfeaff', transparent: true, opacity: 0.7}), -2.6, 2.0, -3.2, false));
  s.add(caja(0.6, 1.1, 0.5, '#e8f0f4', 0.2, 0.55, -3.5)); s.add(caja(0.8, 0.6, 0.1, '#16242c', 0.2, 1.5, -3.5)); const lat = cartel(0.72, 0.52, (g, W, H) => { g.fillStyle = '#0a1a14'; g.fillRect(0, 0, W, H); g.strokeStyle = '#4af08a'; g.lineWidth = 8; g.beginPath(); g.moveTo(0, H * 0.6); for (let i = 0; i < 4; i++) { const x = i * W / 4; g.lineTo(x + 40, H * 0.6); g.lineTo(x + 56, H * 0.2); g.lineTo(x + 72, H * 0.85); g.lineTo(x + 88, H * 0.6); } g.lineTo(W, H * 0.6); g.stroke(); }, 0.2, 1.5, -3.44); s.add(lat); foco(s, '#4af08a', 1.4, 0.2, 1.5, -3.0, 3);
  ventana(s, 2.0, 1.6, 2.6, 2.4, -3.89, '#c9d8e0'); silla(s, 0.6, -1.6, -Math.PI / 2 - 0.4, '#5a8a98');
  const cortina = caja(0.06, 2.6, 2.4, '#a8d0c8', -3.2, 1.9, -2.4); s.add(cortina); s.add(caja(0.12, 2.4, 1.2, '#f4f8f8', 4.4, 1.2, 1.4)); s.add(letrero(0.9, 0.34, '214', '#16242c', '#eafaff', 4.33, 2.8, 1.4, -Math.PI / 2));
  for (const x of [-2, 2]) s.add(caja(2.4, 0.05, 0.8, luz('#f4fcff'), x, 3.98, -0.5, false));
  s.userData.camaras = {general: {de: [3.4, 2.5, 4.6], a: [2.8, 2.2, 3.8], mira: [-0.8, 1.1, -2.2], fov: 40}, cama: {de: [-1.0, 2.6, 1.2], a: [-1.2, 2.3, 0.6], mira: [-1.4, 0.9, -2.6], fov: 38}, puerta: {de: [-3.2, 1.8, 2.8], a: [-2.6, 1.8, 2.4], mira: [3.6, 1.4, 0.6], fov: 42}};
  s.userData.marcas = {cama: {p: [-1.4, 0.38, -2.9], ry: 0, sentado: 0.56}, silla: {p: [0.55, 0, -1.6], ry: -Math.PI / 2 - 0.4, sentado: 0.56}, pie: {p: [-0.4, 0, -0.2], ry: Math.PI + 0.5}, puerta: {p: [3.5, 0, 1.4], ry: -Math.PI / 2}, ventana: {p: [2.6, 0, -2.9], ry: Math.PI}};
  return s;
}

export function tienda() {
  const s = escenario({n0: 18, n1: 80, sombra: 20, interior: true});
  s.add(caja(24, 0.2, 40, '#d8d4c8', 0, -0.1, -12)); const techo = caja(24, 0.2, 40, '#f0f0ea', 0, 4.6, -12, false); techo.castShadow = false; s.add(techo); s.add(caja(24, 4.6, 0.2, '#c8dcd4', 0, 2.3, -32)); for (const x of [-12, 12]) s.add(caja(0.2, 4.6, 40, '#d4e4dc', x, 2.3, -12));
  for (let z = 2; z > -30; z -= 5) for (const x of [-6, 0, 6]) s.add(caja(3.2, 0.05, 0.8, luz('#f8fcff'), x, 4.48, z, false));
  const filas = [-8.5, -4.2, 4.2, 8.5], prod = [], r = rnd(17), cols = ['#e8603a', '#37c8b4', '#f4c233', '#8a6fd0', '#e86a9a', '#5aa0e0', '#62ad52', '#f0d8c8'];
  for (const x of filas) { s.add(caja(1.2, 2.2, 20, '#e8e4d8', x, 1.1, -18)); for (let j = 0; j < 4; j++) { s.add(caja(1.5, 0.05, 20, '#b8b4a8', x, 0.5 + j * 0.55, -18)); for (let z = -8.4; z > -27.8; z -= 0.42) for (const sx of [-1, 1]) prod.push([x + sx * 0.6, 0.68 + j * 0.55, z]); } }
  const im = new THREE.InstancedMesh(new THREE.BoxGeometry(0.2, 0.3, 0.3), new THREE.MeshToonMaterial({color: '#ffffff', gradientMap: rampa}), prod.length), M4 = new THREE.Matrix4(), col = new THREE.Color(); prod.forEach(([x, y, z], i) => { im.setMatrixAt(i, M4.makeTranslation(x, y, z)); im.setColorAt(i, col.set(cols[Math.floor(i / 6 + r() * 1.6) % cols.length])); }); s.add(im);
  s.add(caja(1.0, 0.95, 3.2, '#5a6a72', 2.2, 0.47, -2.4)); s.add(caja(0.8, 0.04, 2.2, '#16181c', 2.2, 0.97, -2.0)); s.add(caja(0.5, 0.4, 0.4, '#e8f0f4', 2.2, 1.2, -3.6)); const pant = luz('#9af2ff'); s.add(caja(0.4, 0.3, 0.04, pant, 2.2, 1.6, -3.7, false)); s.add(cil(0.03, 0.03, 1.2, '#8a9aa0', 2.7, 1.6, -3.8, 6)); s.add(letrero(0.5, 0.5, '3', '#e8603a', '#ffffff', 2.7, 2.4, -3.8));
  for (const [x, c] of [[1.9, '#e8603a'], [2.2, '#62ad52'], [2.5, '#f4c233']]) s.add(caja(0.2, 0.26, 0.2, c, x, 1.12, -1.6));
  s.add(letrero(5, 0.9, 'SALE  -50%', '#e8402e', '#fff6e6', 0, 3.6, -31.85)); const carro = new THREE.Group(); carro.add(caja(0.6, 0.5, 0.9, '#8a9aa0', 0, 0.75, 0)); carro.add(caja(0.04, 0.3, 0.04, '#8a9aa0', 0, 1.1, 0.5)); carro.add(caja(0.6, 0.04, 0.04, '#e8603a', 0, 1.24, 0.5)); for (const a of [-0.25, 0.25]) for (const b of [-0.35, 0.35]) carro.add(esf(0.07, '#16181c', a, 0.07, b, 8)); carro.position.set(0.4, 0, -6.2); s.add(carro);
  s.userData.camaras = {general: {de: [-3, 3.2, 3.5], a: [-2.2, 2.8, 2], mira: [1, 1.3, -10], fov: 46}, caja: {de: [5.2, 2.0, 0.4], a: [4.8, 1.9, -0.2], mira: [2.2, 1.2, -2.8], fov: 38}, pasillo: {de: [0, 1.7, -4], a: [0, 1.9, -7], mira: [0, 1.4, -28], fov: 44}};
  s.userData.marcas = {caja: {p: [3.2, 0, -2.6], ry: -Math.PI / 2}, cliente: {p: [1.2, 0, -2.2], ry: Math.PI / 2}, cola: {p: [1.2, 0, -0.6], ry: Math.PI}, pasillo: {p: [0.4, 0, -7.0], ry: Math.PI}, estante: {p: [-2.9, 0, -12], ry: -Math.PI / 2}, entrada: {p: [-2, 0, 1], ry: Math.PI}};
  return s;
}

export function clase() {
  const s = habitacion(11, 11, 4.2, '#b89a72', '#e6dcc0', '#dcd0b0');
  s.add(caja(5.2, 1.7, 0.08, '#6a4030', 0, 2.2, -5.36)); s.add(cartel(5, 1.5, (g, W, H) => { g.fillStyle = '#2f5a48'; g.fillRect(0, 0, W, H); g.strokeStyle = '#eaf4ea'; g.lineWidth = 5; g.font = '700 54px Fredoka'; g.fillStyle = '#eaf4ea'; g.fillText('?', 60, 80); g.beginPath(); g.moveTo(140, 110); g.lineTo(300, 40); g.lineTo(420, 120); g.stroke(); g.beginPath(); g.arc(120, 100, 0, 0, 7); g.stroke(); for (let i = 0; i < 3; i++) g.fillRect(30, 30 + i * 0, 0, 0); }, 0, 2.2, -5.31));
  s.add(caja(5.2, 0.06, 0.12, '#6a4030', 0, 1.32, -5.26)); s.add(caja(2.2, 0.08, 1.0, '#8a5a34', 3.0, 0.9, -3.6)); s.add(caja(2.0, 0.86, 0.06, '#7a4a26', 3.0, 0.45, -3.2)); s.add(cil(0.2, 0.2, 0.26, '#e8603a', 3.6, 1.07, -3.6));
  const sitios = []; for (let j = 0; j < 4; j++) for (const x of [-3.3, -1.1, 1.1, 3.3]) sitios.push([x, -1.4 + j * 1.7]);
  const n = sitios.length, M4 = new THREE.Matrix4(), inst = (geo, c) => { const i = new THREE.InstancedMesh(geo, mat(c), n); i.castShadow = i.receiveShadow = true; s.add(i); return i; };
  const tab = inst(new THREE.BoxGeometry(1.2, 0.06, 0.7), '#d8b888'), pat = inst(new THREE.BoxGeometry(1.1, 0.74, 0.05), '#7a8a92'), as = inst(new THREE.BoxGeometry(0.5, 0.06, 0.5), '#5a8a98'), re = inst(new THREE.BoxGeometry(0.5, 0.5, 0.06), '#5a8a98');
  sitios.forEach(([x, z], i) => { tab.setMatrixAt(i, M4.makeTranslation(x, 0.78, z)); pat.setMatrixAt(i, M4.makeTranslation(x, 0.38, z - 0.3)); as.setMatrixAt(i, M4.makeTranslation(x, 0.5, z + 0.7)); re.setMatrixAt(i, M4.makeTranslation(x, 0.8, z + 0.95)); });
  const cristal = luz('#cfeaff'); s.userData.cristales.push(cristal); for (const z of [-3, 0, 3]) { s.add(caja(0.1, 1.8, 2.2, cristal, -5.38, 2.4, z, false)); s.add(caja(0.14, 0.08, 2.4, '#f4f0e0', -5.36, 1.48, z)); }
  s.add(cil(0.3, 0.3, 0.05, '#f4f0e0', 4.0, 3.4, -5.3, 20).rotateX(Math.PI / 2)); s.add(caja(0.12, 2.4, 1.2, '#8a5a34', 5.4, 1.2, -3.2)); for (const x of [-2.5, 2.5]) for (const z of [-2, 2.5]) s.add(caja(2.2, 0.05, 0.7, luz('#fcfcf4'), x, 4.18, z, false));
  s.userData.camaras = {general: {de: [3.8, 2.8, 5.2], a: [3.0, 2.5, 4.2], mira: [-0.5, 1.3, -3], fov: 44}, pizarra: {de: [-1.6, 1.8, -0.4], a: [-1.2, 1.8, -1.2], mira: [0.6, 1.8, -5], fov: 38}, pupitres: {de: [-3.6, 2.2, -4.4], a: [-3.0, 2.0, -3.8], mira: [1.2, 1.0, 1.6], fov: 44}};
  s.userData.marcas = {pizarra: {p: [-1.2, 0, -4.4], ry: 0.3}, profe: {p: [3.0, 0, -4.4], ry: 0}, pupitre: {p: [-1.1, 0, 0.98], ry: Math.PI, sentado: 0.56}, pupitre2: {p: [1.1, 0, 0.98], ry: Math.PI, sentado: 0.56}, fondo: {p: [3.3, 0, 4.38], ry: Math.PI, sentado: 0.56}, puerta: {p: [4.5, 0, -3.2], ry: -Math.PI / 2}};
  return s;
}

export function laboratorio() {
  const s = habitacion(11, 8, 4.2, '#8a9aa8', '#dce8ec', '#ccdce2');
  s.add(caja(5.0, 0.95, 1.2, '#e8f0f4', -1.2, 0.47, -1.2)); s.add(caja(5.2, 0.08, 1.4, '#3a4a54', -1.2, 0.99, -1.2));
  const liq = ['#4af08a', '#ff7a2e', '#9a6aff', '#37c8ff', '#f4c233'].map(c => luz(c)); liq.forEach((m, i) => { const x = -3.0 + i * 0.75; s.add(cil(0.05, 0.05, 0.22, new THREE.MeshBasicMaterial({color: '#eafaff', transparent: true, opacity: 0.35}), x, 1.4, -1.3, 10)); s.add(esf(0.16, m, x, 1.2, -1.3, 14)); s.add(brillo(m.color, 0.9, x, 1.2, -1.3, 0.5)); });
  s.add(caja(0.5, 0.5, 0.4, '#5a6a72', 0.8, 1.28, -1.3)); s.add(cil(0.04, 0.04, 0.5, '#8a9aa0', 0.8, 1.7, -1.2, 8).rotateX(0.6));
  s.add(caja(3.4, 2.0, 0.1, '#16242c', 2.6, 2.3, -3.86)); const pant = luz('#7ae8ff'); s.add(caja(3.2, 1.8, 0.02, pant, 2.6, 2.3, -3.8, false)); foco(s, '#7ae8ff', 4, 2.6, 2.3, -2.8, 8);
  s.add(cartel(2.8, 1.6, (g, W, H) => { g.fillStyle = '#2f5a48'; g.fillRect(0, 0, W, H); g.fillStyle = '#eaf4ea'; g.font = '700 150px Fredoka'; g.textAlign = 'center'; g.fillText('?', W / 2, H * 0.68); g.strokeStyle = '#eaf4ea'; g.lineWidth = 6; g.strokeRect(20, 20, W - 40, H - 40); }, -2.8, 2.4, -3.88));
  s.add(caja(1.6, 3.0, 0.5, '#e8f0f4', -4.6, 1.5, -3.5)); const r = rnd(6); for (let j = 0; j < 4; j++) for (let i = 0; i < 5; i++) s.add(cil(0.08, 0.08, 0.2 + r() * 0.14, ['#4af08a', '#ff7a2e', '#9a6aff', '#f0d8c8'][Math.floor(r() * 4)], -5.2 + i * 0.3, 0.55 + j * 0.72, -3.2, 8));
  s.add(cil(0.22, 0.22, 0.06, '#3a4a54', 1.4, 0.7, 0.4, 16)); s.add(cil(0.04, 0.16, 0.7, '#8a9aa0', 1.4, 0.35, 0.4, 8));
  for (const x of [-2.5, 2.5]) s.add(caja(2.4, 0.05, 0.8, luz('#f4fcff'), x, 4.18, -0.5, false));
  s.userData.mueve = (t, o = {}) => { pant.color.set(o.pantalla || '#7ae8ff'); };
  s.userData.camaras = {general: {de: [3.8, 2.6, 5.0], a: [3.0, 2.3, 4.2], mira: [-0.6, 1.3, -1.6], fov: 42}, mesa: {de: [-1.2, 1.9, 2.6], a: [-1.2, 1.7, 2.0], mira: [-1.2, 1.2, -1.3], fov: 36}, pantalla: {de: [-1.6, 1.9, 1.6], a: [-1.0, 1.9, 1.2], mira: [2.6, 2.1, -3.8], fov: 40}};
  s.userData.marcas = {mesa: {p: [-1.2, 0, -2.2], ry: 0}, delante: {p: [-0.6, 0, 0.2], ry: 0}, pantalla: {p: [1.6, 0, -2.6], ry: 0.5}, pizarra: {p: [-2.8, 0, -2.9], ry: 0.2}, taburete: {p: [1.4, 0.16, 0.4], ry: 0, sentado: 0.56}};
  return s;
}

export function parque() {
  const s = escenario({n0: 25, n1: 120, sombra: 18});
  s.add(caja(120, 0.2, 120, '#7fb85a', 0, -0.1, 0)); s.add(caja(3.2, 0.02, 120, '#e2d2a8', 0, 0.01, 0, false));
  const r = rnd(4);
  for (let i = 0; i < 26; i++) { const x = (i % 2 ? 1 : -1) * (4 + r() * 12), z = 8 - i * 3.2 + r() * 2, k = 0.9 + r() * 0.7; s.add(cil(0.18 * k, 0.24 * k, 2.2 * k, '#8a5a34', x, 1.1 * k, z, 8)); s.add(malla(new THREE.IcosahedronGeometry(1.5 * k, 1), ['#4f9a4a', '#62ad52', '#3f8a44'][i % 3], x, 3.1 * k, z)); }
  for (const z of [0, -9, -18]) { s.add(cil(0.06, 0.08, 3.4, '#3a3a44', 2.2, 1.7, z + 3, 8)); s.add(esf(0.2, luz('#fff0c0'), 2.2, 3.5, z + 3, 12)); s.add(brillo('#ffd9a0', 2.2, 2.2, 3.5, z + 3, 0.8)); foco(s, '#ffcf8a', 10, 2.2, 3.3, z + 3, 8); }
  s.add(caja(2.0, 0.08, 0.55, '#b9773f', -2.4, 0.52, 0)); s.add(caja(2.0, 0.5, 0.08, '#b9773f', -2.4, 0.86, -0.26)); for (const x of [-3.2, -1.6]) s.add(caja(0.08, 0.5, 0.5, '#3a3a44', x, 0.25, 0));
  s.add(malla(new THREE.CylinderGeometry(4, 4, 0.04, 32), '#6aa8c8', 9, 0.02, -8, false)); s.add(cil(0.9, 1.1, 0.5, '#c9c0b0', 9, 0.25, -8, 20));
  s.userData.camaras = {general: {de: [3.5, 2.2, 7], a: [2.6, 1.9, 6], mira: [-2, 1.2, -1], fov: 40}, camino: {de: [0, 1.4, 9], a: [0, 2.2, 5], mira: [0, 1.6, -20], fov: 46}, alta: {de: [10, 12, 14], a: [8, 10, 12], mira: [0, 1, -4], fov: 44}};
  s.userData.marcas = {banco: {p: [-1.9, 0, 0.12], ry: 0.3, sentado: 0.58}, banco2: {p: [-2.9, 0, 0.12], ry: 0.1, sentado: 0.58}, camino: {p: [0.6, 0, -9], ry: 0}, arbol: {p: [3.6, 0, 1.5], ry: -0.9}, fuente: {p: [6.4, 0, -6.4], ry: 0.8}};
  return s;
}
