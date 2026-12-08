// Decorados propios de ysi140 (el dia sin sombra): la calle y el parque con el Sol justo encima (las sombras caen debajo de los pies).
import {calle as calleBase, parque as parqueBase} from '../decorados.js';

function cenit(P, s) {
  const {THREE} = P, sol = P.brillo('#fff6c8', 9, 0, 40, 0, 1); sol.userData.fijo = true; s.add(sol);
  const m0 = s.userData.mueve;
  s.userData.mueve = (t, o = {}) => {
    m0?.(t, o); sol.visible = o.sol !== 'lado';
    if (o.sol === 'lado') return;
    s.userData.sol.position.set(0.3, 40, 0.3); s.userData.sol.intensity *= 1.15;   // mediodia en el tropico: Sol en vertical
  };
  return s;
}
export function calle_cenit(P) { return cenit(P, calleBase(P)); }
export function parque_cenit(P) {
  const s = cenit(P, parqueBase(P)), {THREE} = P;
  // la Tierra girando sobre la fuente, con la franja entre los dos tropicos marcada
  const g = new THREE.Group(), r = 1.1;
  g.add(P.esf(r, '#3d7ad8', 0, 0, 0, 32));
  const banda = P.malla(new THREE.CylinderGeometry(r * 1.01, r * 1.01, r * 0.8, 40, 1, true), new THREE.MeshBasicMaterial({color: '#f4c233', transparent: true, opacity: 0.55, side: THREE.DoubleSide}), 0, 0, 0, false);
  g.add(banda); const rr = P.rnd(9);
  for (let i = 0; i < 9; i++) { const c = P.esf(r * (0.25 + rr() * 0.2), '#5aa84a', 0, 0, 0, 12); const a = rr() * 6.28, e = (rr() - 0.5) * 2; c.position.set(Math.cos(a) * Math.cos(e) * r * 0.85, Math.sin(e) * r * 0.85, Math.sin(a) * Math.cos(e) * r * 0.85); c.scale.set(1, 0.5, 1); g.add(c); }
  g.position.set(3.4, 2.4, 0.2); g.rotation.z = 0.41; s.add(g);
  const m0 = s.userData.mueve;
  s.userData.mueve = (t, o = {}) => { m0?.(t, o); g.visible = !!o.tierra; g.rotation.y = t * 0.6; };
  return s;
}
