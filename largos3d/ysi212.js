// Decorados propios de ysi212 (el iceberg que se da la vuelta): el puerto con un iceberg en el mar.
// Opcion de escena "iceberg": quieto, debajo (se ve la parte sumergida), vuelca (rueda sobre si mismo), ola (ola que sale hacia el muelle).
import {puerto as puertoBase} from '../decorados3.js';

export function puerto_iceberg(P) {
  const s = puertoBase(P), {THREE} = P;
  const ice = new THREE.Group();
  const arriba = P.malla(new THREE.DodecahedronGeometry(2.2, 0), new THREE.MeshStandardMaterial({color: '#f2fbff', roughness: 0.35, flatShading: true}), 0, 1.2, 0);
  arriba.scale.set(1.4, 1.1, 1);
  const abajo = P.malla(new THREE.DodecahedronGeometry(4.2, 0), new THREE.MeshStandardMaterial({color: '#6ac8e8', roughness: 0.4, flatShading: true, transparent: true, opacity: 0.55}), 0.4, -3.6, 0, false);
  abajo.scale.set(1.3, 1, 1.1);
  ice.add(arriba); ice.add(abajo); ice.position.set(6, -0.6, -11); ice.scale.setScalar(1.3); s.add(ice);
  const ola = P.malla(new THREE.TorusGeometry(1, 0.35, 8, 40), new THREE.MeshStandardMaterial({color: '#d8f4ff', transparent: true, opacity: 0.8}), 6, -0.5, -11, false);
  ola.rotation.x = Math.PI / 2; s.add(ola);
  s.userData.camaras = {...s.userData.camaras, iceberg: {de: [6, 2.4, 5], a: [6, 2.1, 4], mira: [6, 1.6, -11], fov: 50}};
  const m0 = s.userData.mueve;
  s.userData.mueve = (t, o = {}) => {
    m0?.(t, o); const modo = o.iceberg || 'quieto';
    ice.visible = !!o.iceberg;
    abajo.material.opacity = modo === 'debajo' ? 0.75 : 0.12;
    const k = modo === 'vuelca' || modo === 'ola' ? Math.min(1, t / 2.5) : 0;
    ice.rotation.z = (modo === 'ola' ? 1 : P.suave(k)) * (modo === 'vuelca' || modo === 'ola' ? Math.PI : 0) + Math.sin(t * 0.7) * 0.02;
    ice.position.y = -0.6 + Math.sin(t * 0.9) * 0.08;
    ola.visible = modo === 'ola';
    const r = 1 + (modo === 'ola' ? (t % 4) * 4 : 0); ola.scale.set(r, r, 1 + r * 0.15);
  };
  return s;
}
