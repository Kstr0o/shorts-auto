// Avion de pasajeros generico de un pasillo (sin marcas) para las maquetas de avion (motor a reaccion, tren de aterrizaje).
// Coordenadas de maqueta (Blender), U = 1,45 unidades por metro, el morro hacia -X, el motor izquierdo en (0, 0, 0) y el suelo en ZS.
import * as THREE from 'three';

export const U = 1.45, ZS = -2.25;
const GX = Math.PI / 2;
// prisma de 8 vertices (cara de abajo a0..a3, cara de arriba b0..b3): alas, estabilizadores, pilon
export function prisma(v) {
  const caras = [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], pos = [];
  for (const [a, b, c, d] of caras) pos.push(...v[a], ...v[c], ...v[b], ...v[a], ...v[d], ...v[c]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); return g;
}
// ala (o estabilizador) entre dos perfiles: [x del borde de ataque, cuerda, y, z, grosor] en la raiz y en la punta
export function ala([xa, ca, ya, za, ga], [xb, cb, yb, zb, gb]) {
  return prisma([[xa, ya, za - ga / 2], [xa + ca, ya, za - ga / 4], [xb + cb, yb, zb - gb / 4], [xb, yb, zb - gb / 2],
                 [xa, ya, za + ga / 2], [xa + ca, ya, za + ga / 4], [xb + cb, yb, zb + gb / 4], [xb, yb, zb + gb / 2]]);
}

export function avion(B, {sinTren = false, motor = false} = {}) {     // el motor de la izquierda esta en y = 0 (motor = gondola sencilla)
  const P = [], BL = B.mat('fuselaje', [0.86, 0.88, 0.9], 0.2, 0.35), GR = B.mat('ala_m', [0.62, 0.65, 0.7], 0.5, 0.35);
  const YC = 8.0, ZC = ZS + 3.6 * U, R = 2.0 * U;        // eje del fuselaje y su radio (2 m)
  const perfil = [[-22, 0], [-21.6, 0.9], [-20.6, 1.8], [-19, 2.5], [-17, 2.85], [-14, R], [18, R], [24, 2.3], [29, 1.3], [33, 0.35], [33.4, 0]];
  const fus = B.malla('fuselaje', new THREE.LatheGeometry(perfil.map(([x, r]) => new THREE.Vector2(r, x)), 48).rotateZ(-Math.PI / 2), BL);
  fus.position.set(0, YC, ZC); P.push(fus);
  // cola levantada: la parte de atras del fuselaje sube como en los aviones de verdad
  fus.geometry.attributes.position.array.forEach((_, i, a) => { if (i % 3 === 0 && a[i] > 18) a[i + 2] += (a[i] - 18) ** 1.6 * 0.018; });
  fus.geometry.computeVertexNormals();
  P.push(B.caja('franja', -14, 18, YC - R - 0.01, YC - R + 0.02, ZC - 0.7, ZC - 0.45, B.mat('franja_m', [0.1, 0.32, 0.75], 0.2, 0.4)));
  const VENT = B.mat('ventanilla', [0.08, 0.1, 0.14], 0.6, 0.1, [1, 0.85, 0.55], 0.8);
  for (let x = -12.5; x < 16.5; x += 0.75) P.push(B.caja(`ventana${x}`, x, x + 0.3, YC - R - 0.03, YC - R, ZC + 0.35, ZC + 0.75, VENT));
  P.push(B.caja('cabina_cristal', -20.8, -19.2, YC - 1.95, YC + 1.95, ZC + 0.9, ZC + 1.35, B.mat('cabina_m', [0.05, 0.07, 0.1], 0.7, 0.05)));
  for (const x of [-16, 12.5]) P.push(B.caja(`puerta${x}`, x, x + 1.2, YC - R - 0.025, YC - R + 0.01, ZC - 1.2, ZC + 1.0, B.mat('puerta_m', [0.7, 0.72, 0.75], 0.2, 0.4)));
  // ala con flecha y diedro (raiz en el fuselaje, punta a 17 m del eje), aleta en la punta, pilon que sujeta el motor
  P.push(B.malla('ala', ala([-4.3, 8.7, YC, ZC - 2.2, 0.55], [7.3, 2.2, YC - 24.6, ZC - 2.2 + 24.6 * 0.09, 0.18]), GR));
  P.push(B.malla('aleta_punta', ala([7.3, 2.2, YC - 24.6, ZC - 2.2 + 24.6 * 0.09, 0.15], [9.2, 0.9, YC - 25.0, ZC + 1.6, 0.08]), GR));
  P.push(B.malla('flap', ala([3.6, 1.1, YC - 3, ZC - 2.25, 0.18], [6.5, 0.9, YC - 14, ZC - 2.25 + 11 * 0.09, 0.12]), B.mat('flap_m', [0.5, 0.52, 0.56], 0.5, 0.4)));
  P.push(B.malla('pilon', prisma([[-1.6, -0.16, 1.2], [2.6, -0.16, 1.2], [2.6, 0.16, 1.2], [-1.6, 0.16, 1.2], [-0.4, -0.16, ZC - 1.95 + 0.72], [3.4, -0.16, ZC - 1.95 + 0.72], [3.4, 0.16, ZC - 1.95 + 0.72], [-0.4, 0.16, ZC - 1.95 + 0.72]]), GR));
  // cola: deriva vertical y estabilizador horizontal
  P.push(B.malla('deriva', prisma([[24, YC - 0.15, ZC + 1.6], [32.5, YC - 0.15, ZC + 1.9], [32.5, YC + 0.15, ZC + 1.9], [24, YC + 0.15, ZC + 1.6],
                                   [31, YC - 0.08, ZC + 10], [33.8, YC - 0.08, ZC + 10], [33.8, YC + 0.08, ZC + 10], [31, YC + 0.08, ZC + 10]]), BL));
  P.push(B.malla('estab', ala([27, 4.5, YC, ZC + 0.8, 0.3], [31.5, 1.6, YC - 9, ZC + 1.6, 0.1]), GR));
  // tren de aterrizaje: patas y ruedas en el suelo (morro y principal)
  const RU = B.mat('rueda_av', [0.05, 0.05, 0.06], 0, 0.8), PA = B.mat('pata_av', [0.7, 0.72, 0.75], 0.8, 0.3);
  for (const [x, y, n] of sinTren ? [[-18.5, YC, 2]] : [[-18.5, YC, 2], [2.2, YC - 2.6, 2]]) {
    P.push(B.cil(`pata${x}`, 0.12, ZC - R - ZS, [x, y, (ZC - R + ZS) / 2 + 0.3], [0, 0, 0], PA));
    for (let j = 0; j < n; j++) P.push(B.cil(`rueda${x}_${j}`, 0.55, 0.4, [x, y + (j - 0.5) * 0.7, ZS + 0.55], [GX, 0, 0], RU));
  }
  // luces: roja en la punta (lado izquierdo), destello blanco y baliza roja en el lomo
  const roja = B.esfera('luz_pos', 0.14, [7.6, YC - 24.9, ZC - 2.2 + 24.6 * 0.09 + 0.1], B.mat('luz_roja', [1, 0.1, 0.05], 0, 0.3, [1, 0.12, 0.05], 2.5), 12);
  const flash = B.esfera('luz_flash', 0.16, [8.4, YC - 24.9, ZC - 2.2 + 24.6 * 0.09 + 0.1], B.mat('luz_flash_m', [1, 1, 1], 0, 0.3, [1, 1, 1], 2.5), 12);
  const baliza = B.esfera('baliza', 0.2, [2, YC, ZC + R + 0.1], B.mat('baliza_m', [1, 0.1, 0.05], 0, 0.3, [1, 0.1, 0.04], 2.5), 12);
  P.push(roja, flash, baliza);
  if (motor) {
    P.push(B.cil('gondola_av', 1.45, 4.2, [-0.9, 0, 0], [0, Math.PI / 2, 0], B.mat('gondola_av_m', [0.8, 0.82, 0.86], 0.6, 0.3)));
    P.push(B.cil('fan_av', 1.36, 0.05, [-3.0, 0, 0], [0, Math.PI / 2, 0], B.mat('fan_av_m', [0.08, 0.09, 0.11], 0.8, 0.3)));
    P.push(B.cono('tobera_av', 0.82, 0.5, 1.6, [2.0, 0, 0], [0, Math.PI / 2, 0], B.mat('tobera_av_m', [0.3, 0.32, 0.36], 0.8, 0.4)));
  }
  P.forEach(o => { o.userData.op0 = o.material.opacity; });
  return {
    partes: P, YC, ZC, R,
    fundir(op) { P.forEach(o => { const m = o.material; m.opacity = op * o.userData.op0; m.transparent = true; m.depthWrite = m.opacity > 0.99; o.visible = m.opacity > 0.01; }); },
    luces(t) { flash.scale.setScalar(Math.sin(t * 6.3) > 0.85 ? 1 : 0.01); baliza.scale.setScalar(Math.sin(t * 4.2) > 0.3 ? 1 : 0.3); },
  };
}

