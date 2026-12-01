// Decorados propios de lab022 (caballo de Troya): el vientre del caballo por dentro. Vale también para sus anzuelos.
export function vientre(P) {
  const {caja, cil, luz, brillo, foco, escenario} = P;
  const s = escenario({n0: 10, n1: 40, sombra: 8, interior: true});
  const mad = '#7a4e28', mad2 = '#5e3a1c', mad3 = '#8f6034';
  s.add(caja(3.2, 0.15, 8, mad3, 0, -0.07, 0));                                     // suelo de tablas
  for (const x of [-1.6, 1.6]) s.add(caja(0.12, 2.8, 8, mad, x, 1.4, 0));           // paredes
  s.add(caja(3.3, 0.12, 8, mad, 0, 2.8, 0)); s.add(caja(3.2, 2.8, 0.12, mad2, 0, 1.4, -4)); s.add(caja(3.2, 2.8, 0.12, mad2, 0, 1.4, 4));
  for (let z = -3.5; z <= 3.5; z += 1) {                                            // costillas
    for (const x of [-1.5, 1.5]) s.add(caja(0.14, 2.7, 0.16, mad2, x, 1.35, z));
    s.add(caja(3.1, 0.16, 0.16, mad2, 0, 2.72, z));
  }
  for (const z of [-2.8, -0.6, 1.7]) s.add(caja(0.02, 0.05, 0.7, luz('#ffd9a0', 1.3), -1.52, 1.9, z, false));   // rendijas de luz
  for (const x of [-1.15, 1.15]) s.add(caja(0.6, 0.45, 7, mad3, x, 0.22, 0));       // bancos a los lados
  s.add(caja(1.0, 0.04, 1.0, mad2, 0, 0.01, 2.4, false));                           // trampilla
  s.add(cil(0.03, 0.03, 2.6, '#c8b07a', 0.35, 1.4, 2.4, 6));                       // cuerda
  s.add(cil(0.12, 0.14, 0.3, '#3a2a1c', 0, 2.45, -1, 8)); s.add(brillo('#ffb24a', 1.2, 0, 2.3, -1, 0.7)); foco(s, '#ffb05a', 6, 0, 2.2, -1, 7);   // farol
  s.userData.camaras = {
    general: {de: [0.9, 1.9, 3.8], a: [0.6, 1.7, 3.2], mira: [0, 1.0, -3], fov: 58},
    trampilla: {de: [-0.6, 2.5, 0.6], a: [-0.5, 2.4, 0.9], mira: [0, 0, 2.4], fov: 55},
  };
  s.userData.marcas = {
    fila1: {p: [-1.15, 0, -2], ry: Math.PI / 2, sentado: 0.45}, fila2: {p: [1.15, 0, -2], ry: -Math.PI / 2, sentado: 0.45},
    fila3: {p: [-1.15, 0, 0], ry: Math.PI / 2, sentado: 0.45}, fila4: {p: [1.15, 0, 0], ry: -Math.PI / 2, sentado: 0.45},
    trampilla: {p: [0, 0, 1.6], ry: Math.PI}, fondo: {p: [0, 0, -3.2], ry: 0},
  };
  return s;
}
