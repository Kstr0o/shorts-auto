// Decorados propios de ysi111 (lluvia roja de Kerala): la calle y el parque con lluvia roja de verdad, en 3D.
import {calle as calleBase, parque as parqueBase} from '../decorados.js';

function lluviaRoja(P, s) {
  const {THREE} = P, n = 420, geo = new THREE.CylinderGeometry(0.012, 0.012, 0.55, 4);
  const gotas = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({color: '#c8221f', transparent: true, opacity: 0.85}), n);
  const r = P.rnd(11), base = [];
  for (let i = 0; i < n; i++) base.push([r() * 26 - 13, r() * 9, r() * 24 - 16, 6 + r() * 3]);
  const m = new THREE.Matrix4(); s.add(gotas);
  const m0 = s.userData.mueve;
  s.userData.mueve = (t, o = {}) => {
    m0?.(t, o); gotas.visible = !!o.lluvia_roja;
    if (!gotas.visible) return;
    base.forEach(([x, y, z, v], i) => { m.makeTranslation(x - 0.6 * ((y - t * v) % 9 + 9) % 9 * 0.05, ((y - t * v) % 9 + 9) % 9, z); gotas.setMatrixAt(i, m); });
    gotas.instanceMatrix.needsUpdate = true;
  };
  return s;
}
export function calle_roja(P) { return lluviaRoja(P, calleBase(P)); }
export function parque_rojo(P) {
  const s = lluviaRoja(P, parqueBase(P)), {THREE} = P;
  // esporas: bolitas rojas que suben flotando desde el arbol
  const n = 160, esp = new THREE.InstancedMesh(new THREE.SphereGeometry(0.035, 6, 6), new THREE.MeshBasicMaterial({color: '#e8402e'}), n), r = P.rnd(5), b = [];
  for (let i = 0; i < n; i++) b.push([3.6 + (r() - 0.5) * 3, r() * 4, 1.5 + (r() - 0.5) * 3, 0.3 + r() * 0.5, r() * 6]);
  s.add(esp); const m = new THREE.Matrix4(), m0 = s.userData.mueve;
  s.userData.mueve = (t, o = {}) => {
    m0?.(t, o); esp.visible = !!o.esporas; if (!esp.visible) return;
    b.forEach(([x, y, z, v, f], i) => { m.makeTranslation(x + Math.sin(t + f) * 0.3, 1.8 + (y + t * v) % 5, z + Math.cos(t * 0.8 + f) * 0.3); esp.setMatrixAt(i, m); });
    esp.instanceMatrix.needsUpdate = true;
  };
  return s;
}
