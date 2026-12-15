// Decorados propios de ysi222 (la puerta del coche helada): la calle con un coche aparcado dentro de una capa de hielo.
// Opcion de escena "hielo": capa (coche cubierto y carambanos), junta (brillo azul en la goma de la puerta), tirar (la puerta tiembla), sin (coche limpio).
import {calle as calleBase} from '../decorados.js';

export function calle_hielo(P) {
  const s = calleBase(P), {THREE} = P;
  const coche = new THREE.Group();
  coche.add(P.caja(4.0, 0.7, 1.7, '#3a6ad8', 0, 0.6, 0)); coche.add(P.caja(2.2, 0.6, 1.5, '#3a6ad8', -0.2, 1.2, 0));
  coche.add(P.caja(2.0, 0.44, 1.52, P.luz('#cfeaff', 0.8), -0.2, 1.22, 0, false));
  for (const a of [-1.3, 1.3]) for (const b of [-0.85, 0.85]) { const w = P.cil(0.34, 0.34, 0.2, '#16181c', a, 0.34, b, 14); w.rotation.x = Math.PI / 2; coche.add(w); }
  const puerta = P.caja(1.1, 0.9, 0.05, '#3266c8', 0.1, 0.9, 0.88); coche.add(puerta);
  const capa = P.malla(new THREE.BoxGeometry(4.3, 1.9, 2.0), new THREE.MeshStandardMaterial({color: '#dff6ff', transparent: true, opacity: 0.55, roughness: 0.05, metalness: 0.2}), 0, 0.95, 0, false);
  coche.add(capa);
  const junta = P.malla(new THREE.BoxGeometry(1.2, 1.0, 0.03), new THREE.MeshBasicMaterial({color: '#7fe8ff', transparent: true, opacity: 0.7, wireframe: true}), 0.1, 0.9, 0.9, false);
  coche.add(junta);
  const carambanos = []; const r = P.rnd(5);
  for (let i = 0; i < 14; i++) { const c = P.malla(new THREE.ConeGeometry(0.05, 0.25 + r() * 0.3, 6), new THREE.MeshStandardMaterial({color: '#e8fbff', transparent: true, opacity: 0.85}), -1.9 + i * 0.29, 0.1, 0.95, false); c.rotation.x = Math.PI; coche.add(c); carambanos.push(c); }
  coche.position.set(-1.2, 0, -0.4); s.add(coche);
  const m0 = s.userData.mueve;
  s.userData.mueve = (t, o = {}) => {
    m0?.(t, o); const modo = o.hielo || 'sin';
    coche.visible = !!o.hielo;
    capa.visible = modo !== 'sin'; carambanos.forEach(c => { c.visible = modo !== 'sin'; });
    junta.visible = modo === 'junta';
    puerta.position.z = 0.88 + (modo === 'tirar' ? Math.sin(t * 40) * 0.015 : 0);
  };
  return s;
}
