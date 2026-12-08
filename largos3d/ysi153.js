// Decorados propios de ysi153 (por que se pudren los CD): un CD gigante en el laboratorio (gira, se oxida o se abre en capas)
// y el objeto "cd" para llevarlo en la mano.
import {laboratorio as labBase} from '../decorados.js';
import {OBJETOS, THREE, cil, malla, luz, rnd} from '../piezas.js';

function disco(r, manchas = 0) {
  const g = new THREE.Group();
  const cara = new THREE.Mesh(new THREE.CylinderGeometry(r, r, r * 0.04, 48), new THREE.MeshStandardMaterial({color: '#dfe6f2', metalness: 0.9, roughness: 0.18}));
  g.add(cara);
  for (const [k, c] of [[0.98, '#c9a8ff'], [0.75, '#8fe8ff'], [0.52, '#ffd38a']]) { const a = new THREE.Mesh(new THREE.RingGeometry(r * k * 0.82, r * k, 48), new THREE.MeshBasicMaterial({color: c, transparent: true, opacity: 0.35, side: THREE.DoubleSide})); a.rotation.x = -Math.PI / 2; a.position.y = r * 0.021; g.add(a); }
  const ag = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.12, r * 0.12, r * 0.05, 24), luz('#1a1014')); g.add(ag);
  const ms = []; const q = rnd(7);
  for (let i = 0; i < manchas; i++) { const m = new THREE.Mesh(new THREE.CircleGeometry(r * (0.03 + q() * 0.06), 12), new THREE.MeshBasicMaterial({color: '#7a4a24'})); const a = q() * 6.28, d = r * (0.25 + q() * 0.7); m.rotation.x = -Math.PI / 2; m.position.set(Math.cos(a) * d, r * 0.023, Math.sin(a) * d); g.add(m); ms.push(m); }
  g.userData.manchas = ms; return g;
}
OBJETOS.cd = () => { const g = new THREE.Group(), d = disco(0.13); d.rotation.x = Math.PI / 2; d.position.set(0, 0.06, 0.06); g.add(d); return g; };

export function laboratorio_cd(P) {
  const s = labBase(P), cd = disco(0.75, 26);
  cd.position.set(-0.4, 1.75, -1.6); s.add(cd);
  // corte: las capas del CD una encima de otra (plastico gordo, aluminio finisimo, laca y la pegatina)
  const corte = new THREE.Group(), capas = [[0.36, '#bfe6ff', 0.55], [0.03, '#e8eef8', 1], [0.05, '#f4c233', 1], [0.06, '#e86a9a', 1]];
  let y = 0; capas.forEach(([h, c, op]) => { const b = new THREE.Mesh(new THREE.BoxGeometry(1.6, h, 0.8), new THREE.MeshStandardMaterial({color: c, transparent: op < 1, opacity: op, metalness: c === '#e8eef8' ? 0.9 : 0, roughness: 0.3})); b.position.y = y + h / 2; y += h + 0.04; corte.add(b); });
  corte.position.set(-0.4, 1.3, -1.4); s.add(corte);
  const gota = P.esf(0.09, '#6ac8ff', 0, 0, 0, 16); s.add(gota);
  const m0 = s.userData.mueve;
  s.userData.mueve = (t, o = {}) => {
    m0?.(t, o); const modo = o.cd;
    cd.visible = !!modo && modo !== 'corte'; corte.visible = modo === 'corte'; gota.visible = modo === 'oxido';
    cd.rotation.set(modo === 'gira' ? 1.1 : 0.9, modo === 'gira' ? t * 0.8 : 0.3, 0);
    cd.userData.manchas.forEach((m, i) => { m.visible = modo === 'oxido' && t > 0.8 + i * 0.12; m.scale.setScalar(Math.min(1, Math.max(0.2, (t - 0.8 - i * 0.12) * 1.5))); });
    gota.position.set(-1.6 + Math.min(1, t / 1.2) * 1.0, 2.8 - Math.min(1, t / 1.2) * 0.9, -1.2);
    corte.rotation.y = 0.5 + Math.sin(t * 0.5) * 0.15;
  };
  return s;
}
