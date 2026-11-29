// Ejemplo de decorado propio de un largo. Cada funcion exportada es un sitio nuevo: recibe la biblioteca de piezas (P),
// monta el sitio y deja `camaras` (encuadres generales) y `marcas` (donde el guion coloca a los personajes). Se carga con EXTRA=ejemplo_extra.js.
export function parque(P) {
  const {THREE, escenario, caja, cil, malla, rnd} = P;
  const s = escenario({n0: 25, n1: 120, sombra: 18});
  s.add(caja(120, 0.2, 120, '#7fb85a', 0, -0.1, 0));
  s.add(caja(3.2, 0.02, 120, '#e2d2a8', 0, 0.01, 0, false));                     // camino
  const r = rnd(4);
  for (let i = 0; i < 26; i++) {                                                  // arboles a los dos lados, cada vez mas lejos
    const x = (i % 2 ? 1 : -1) * (4 + r() * 12), z = 8 - i * 3.2 + r() * 2, k = 0.9 + r() * 0.7;
    s.add(cil(0.18 * k, 0.24 * k, 2.2 * k, '#8a5a34', x, 1.1 * k, z, 8));
    s.add(malla(new THREE.IcosahedronGeometry(1.5 * k, 1), ['#4f9a4a', '#62ad52', '#3f8a44'][i % 3], x, 3.1 * k, z));
  }
  for (const z of [0, -9, -18]) { s.add(cil(0.06, 0.08, 3.4, '#3a3a44', 2.2, 1.7, z + 3, 8)); s.add(P.esf(0.2, P.luz('#fff0c0'), 2.2, 3.5, z + 3, 12)); s.add(P.brillo('#ffd9a0', 2.2, 2.2, 3.5, z + 3, 0.8)); P.foco(s, '#ffcf8a', 10, 2.2, 3.3, z + 3, 8); }
  s.add(caja(2.0, 0.08, 0.55, '#b9773f', -2.4, 0.52, 0)); s.add(caja(2.0, 0.5, 0.08, '#b9773f', -2.4, 0.86, -0.26));   // banco
  for (const x of [-3.2, -1.6]) s.add(caja(0.08, 0.5, 0.5, '#3a3a44', x, 0.25, 0));
  s.userData.camaras = {
    general: {de: [3.5, 2.2, 7], a: [2.6, 1.9, 6], mira: [-2, 1.2, -1], fov: 40},
    camino: {de: [0, 1.4, 9], a: [0, 2.2, 5], mira: [0, 1.6, -20], fov: 46},
  };
  s.userData.marcas = {banco: {p: [-2.4, 0, 0.12], ry: 0.35, sentado: 0.58}, camino: {p: [0.6, 0, -9], ry: 0}, arbol: {p: [3.6, 0, 1.5], ry: -0.9}};
  return s;
}
