// Decorados de la biblioteca. Cada uno devuelve una escena con `camaras` (encuadres con nombre) y `mueve(t, opciones)`.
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
  
  const tu = monigote({color: '#37c8b4', halo: '#ff7a2e'}); tu.position.set(-0.45, 0.2, -0.6); tu.rotation.y = 1.1; sentar(tu, 0.55); brazo(tu, 1, -0.75, -1.25, 0.05); brazo(tu, 0, -0.15, -0.3);
  const mv = movil(); mv.position.set(0, -0.38, 0.03); mv.rotation.x = 1.0; tu.userData.codos[1].add(mv); s.add(tu);
  const pl = foco(s, '#bfe6ff', 2.6, 0.2, 1.3, -0.3, 3.4);
  const izq = ondas(3, '#ffd27a', 0.3), der = ondas(3, '#ff7a2e', 0.3); izq.position.set(-0.55, 1.65, 0); izq.rotation.y = Math.PI; der.position.set(0.55, 1.65, 0); tu.add(izq, der); izq.visible = der.visible = false;
  s.userData.mueve = (t, o = {}) => { respira(tu, t, o.e === 'feliz' ? 0.8 : 1.6); cara(tu, o.e || (o.cerca ? 'miedo' : 'preocupado'), t, o.cerca ? [Math.sin(t * 3.1) * 1.2, 0] : [0.4, -0.6]); tu.userData.cabeza.rotation.x = o.cerca ? 0 : o.e === 'feliz' ? 0.05 : 0.28; tu.userData.cabeza.rotation.y = o.cerca ? Math.sin(t * 3.1) * 0.16 : 0;
    pl.intensity = (2.2 + Math.sin(t * 9) * 0.25) * s.userData.f; izq.visible = der.visible = !!o.cerca; if (o.cerca) { moverOndas(izq, t, 1.1, 1.3); moverOndas(der, t + 0.4, 1.1, 1.3); } };
  s.userData.camaras = {general: {de: [3.6, 2.6, 4.4], a: [2.8, 2.2, 3.5], mira: [-0.4, 1.2, -0.9], fov: 40}, primer: {de: [1.75, 1.7, 0.5], a: [1.3, 1.78, 0.28], mira: [-0.45, 1.83, -0.6], fov: 30, cerca: true}, lado: {de: [0.7, 1.55, 1.5], a: [0.4, 1.6, 1.2], mira: [-0.45, 1.8, -0.6], fov: 34, cerca: true}};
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
  const jefe = monigote({color: '#2c3e50', halo: '#3de0ff', pelo: 'corto', peloColor: '#b9c4cc', corbata: '#e8402e', k: 1.12}); jefe.position.set(0, 0.3, -40.9); alOido(jefe, 1); brazo(jefe, 0, 0.25, -0.5); const mv = movil('#eafaff'); mv.position.set(0, -0.36, 0); jefe.userData.codos[1].add(mv); s.add(jefe);
  foco(s, '#eafaff', 3, 0, 4.2, -40, 9);
  // tu silla vacia, la unica con la pantalla en rojo
  s.add(caja(2.4, 0.08, 1.2, '#c9d8e0', 0, 0.8, -8)); s.add(caja(2.2, 0.76, 0.08, '#6c8898', 0, 0.38, -8.5)); const pr = luz('#ff4a36'); s.add(caja(0.9, 0.56, 0.05, pr, 0, 1.28, -8.34)); s.add(caja(0.98, 0.64, 0.04, '#16242c', 0, 1.28, -8.37)); s.add(caja(0.6, 1.0, 0.1, '#22343e', 0.2, 0.7, -6.9)); const lr = foco(s, '#ff4a36', 2.2, 0, 1.5, -7.6, 4);
  s.userData.mueve = (t, o = {}) => { pr.color.set(o.rojo ? '#ff4a36' : '#9af2ff'); lr.visible = !!o.rojo; respira(jefe, t); cara(jefe, o.e || 'mueca', t); jefe.userData.cabeza.rotation.y = Math.sin(t * 0.8) * 0.25; jefe.rotation.y = Math.sin(t * 0.5) * 0.2; };
  s.userData.camaras = {general: {de: [0, 3.6, 2], a: [0, 2.6, -8], mira: [0, 1.6, -30], fov: 46}, mesa: {de: [2.4, 1.7, -4.6], a: [1.8, 1.62, -5.4], mira: [0, 1.25, -8.3], fov: 34}, jefe: {de: [-2.2, 2.2, -35], a: [-1.6, 2.0, -36.8], mira: [0, 1.9, -40.9], fov: 32}};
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
  const mama = monigote({color: '#e86a9a', halo: '#ffb050', pelo: 'coleta', peloColor: '#5a2e1c'}); mama.position.set(-0.72, 0, 0.6); mama.rotation.y = Math.PI / 2 - 0.25; sentar(mama, 0.56); alOido(mama, 1); brazo(mama, 0, -0.55, -1.0, 0.1);
  const mv = movil('#fff0e0'); mv.position.set(0, -0.36, 0); mama.userData.codos[1].add(mv); s.add(mama);
  s.userData.mueve = (t, o = {}) => { const fz = o.e === 'feliz'; respira(mama, t, 0.8); cara(mama, o.e || 'triste', t, fz ? [0.3, 0] : [0.2, -0.8]); mama.userData.cabeza.rotation.x = fz ? Math.sin(t * 3) * 0.06 : 0.2 + Math.sin(t * 0.7) * 0.05; l.intensity = (9 + Math.sin(t * 13) * 0.2) * (0.35 + 0.65 * s.userData.f); };
  s.userData.camaras = {general: {de: [3.6, 2.5, 4.8], a: [2.4, 2.2, 4.6], mira: [0.2, 1.2, 0.2], fov: 40}, primer: {de: [1.9, 1.5, 1.4], a: [1.6, 1.55, 1.15], mira: [-0.72, 1.55, 0.6], fov: 30}};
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
  const el = monigote({color: '#3a2a2c', halo: '#ff3d2e', pelo: 'sombrero', peloColor: '#1c1012', gabardina: true, k: 1.15}); el.position.set(3.2, 0, -6); el.rotation.y = -0.45; alOido(el, 0); brazo(el, 1, 0.1, -0.2); const mv = movil('#ff8a6a'); mv.position.set(0, -0.36, 0); el.userData.codos[0].add(mv); s.add(el);
  const nb = []; for (let i = 0; i < 26; i++) { const b = brillo('#a04a3a', 14 + r() * 12, (r() - 0.5) * 30, 0.5 + r() * 3, 10 - r() * 80, 0.1); b.material.blending = THREE.NormalBlending; b.userData.fijo = true; s.add(b); nb.push(b); s.userData.bancos.push(b); }
  s.userData.mueve = (t, o = {}) => { el.visible = !o.vacio; respira(el, t, 0.7); cara(el, 'serio', t); el.userData.cabeza.rotation.y = suave((t - 3) / 1.2) * 0.75; nb.forEach((b, i) => { b.position.x += Math.sin(i) * 0.004; }); if (s.userData.f === 1) conos[0].material.opacity = 0.11 + (Math.sin(t * 23) > 0.92 ? -0.07 : 0); };
  s.userData.camaras = {general: {de: [-2.5, 1.2, 9], a: [-1.7, 1.5, 4.5], mira: [2.6, 2.0, -6], fov: 38}, primer: {de: [1.6, 1.9, -2.6], a: [1.9, 1.95, -3.4], mira: [3.2, 2.15, -6], fov: 28}, lejos: {de: [-2.5, 1.6, 12], a: [-1.2, 2.6, 7], mira: [0.5, 5, -18], fov: 44}, aerea: {de: [0, 4, 12], a: [0, 26, 36], mira: [0, 4, -20], miraA: [0, 12, -40], fov: 44}};
  return s;
}

