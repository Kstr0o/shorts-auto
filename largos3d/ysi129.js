// Decorados propios de ysi129 (las abejas votan donde vivir): el parque y la calle con un enjambre de abejas en 3D.
import {parque as parqueBase, calle as calleBase} from '../decorados.js';

function abeja(P) {
  const {THREE, esf, cil, luz} = P, g = new THREE.Group();
  const cuerpo = esf(0.07, '#f4c233', 0, 0, 0, 10); cuerpo.scale.set(1.5, 1, 1); g.add(cuerpo);
  for (const x of [-0.03, 0.04]) { const r = cil(0.071, 0.071, 0.025, '#1a1014', x, 0, 0, 10); r.rotation.z = Math.PI / 2; g.add(r); }
  for (const z of [-1, 1]) { const a = P.malla(new THREE.SphereGeometry(0.06, 8, 6), luz('#ffffff'), 0, 0.06, z * 0.05, false); a.scale.set(1, 0.25, 0.7); g.add(a); }
  return g;
}
// modos (campo "abejas" de la escena): rama (bola colgando del arbol), vuelan (exploradoras de un sitio a otro),
// baile (una baila en ocho delante de las demas), muchas (varias bailan a la vez), despegan (todo el enjambre se va)
function enjambre(P, s, centro, n = 90) {
  const r = P.rnd(3), bs = [];
  for (let i = 0; i < n; i++) { const b = abeja(P); s.add(b); bs.push({b, a: r() * 6.28, e: r() * 6.28, d: 0.15 + r() * 0.45, f: r() * 6.28}); }
  const m0 = s.userData.mueve;
  s.userData.mueve = (t, o = {}) => {
    m0?.(t, o); const modo = o.abejas, [cx, cy, cz] = o.abejas_en || centro;
    bs.forEach((q, i) => {
      const b = q.b; b.visible = !!modo;
      if (!modo) return;
      let x, y, z;
      if (modo === 'rama') { x = cx + Math.cos(q.a) * Math.cos(q.e) * q.d; y = cy - 0.3 + Math.sin(q.e) * q.d * 1.3; z = cz + Math.sin(q.a) * Math.cos(q.e) * q.d; x += Math.sin(t * 9 + q.f) * 0.02; y += Math.cos(t * 11 + q.f) * 0.02; }
      else if (modo === 'vuelan') { if (i > 24) { b.visible = false; return; } const k = (t * 0.25 + q.f / 6.28) % 1; x = cx - 5 + k * 10; y = cy + Math.sin(k * 6.28 + q.f) * 0.8; z = cz + Math.sin(q.a) * 1.5; }
      else if (modo === 'baile' || modo === 'muchas') {
        const baila = modo === 'baile' ? i === 0 : i < 5;
        if (baila) { const k = t * 1.6 + q.f * (modo === 'muchas' ? 1 : 0), ox = modo === 'muchas' ? (i - 2) * 0.9 : 0; x = cx + ox + Math.sin(k) * 0.35; y = cy + Math.sin(2 * k) * 0.18; z = cz + 0.6; b.rotation.z = Math.sin(t * 30) * 0.4; }
        else { const ang = q.a; x = cx + Math.cos(ang) * (1.1 + q.d); y = cy - 0.2 + Math.sin(q.e) * 0.5; z = cz + Math.sin(ang) * 0.6 - 0.3; }
      } else if (modo === 'despegan') { const k = Math.max(0, t - 0.6) * (0.4 + q.d * 0.6); x = cx + Math.cos(q.a) * q.d * (1 + k) + k * 2.5; y = cy + Math.sin(q.e) * q.d + k * 1.4; z = cz + Math.sin(q.a) * q.d * (1 + k) - k * 3; }
      b.position.set(x, y, z); b.rotation.y = q.a + t * (modo === 'rama' ? 0 : 2);
    });
  };
  return s;
}
export function parque_abejas(P) { return enjambre(P, parqueBase(P), [3.2, 2.5, 1.2], 110); }
export function calle_abejas(P) { return enjambre(P, calleBase(P), [0.5, 2.6, 1.0], 30); }
