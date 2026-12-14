// Motor a reaccion (turbofan): port de motor/blender/mecanismos/turbina_avion.py (mismas acciones, piezas y camaras),
// colgado del ala izquierda de un avion de pasajeros aparcado en el aeropuerto de noche. Cada seccion con su color:
// ventilador azul, compresor verde, camara naranja, turbina roja y dorada. U = 1,45 unidades de maqueta por metro.
import * as THREE from 'three';
import { kit } from '../bl.js';
import { V, lerp, suave, integrar } from '../base.js';

const GX = Math.PI / 2, U = 1.45, ZS = -2.25;            // ZS = el suelo de la plataforma (el motor va 0,55 m por encima)
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'ventilador', 'compresor', 'combustion', 'turbina', 'arranca', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['ventilador', 'compresor', 'camara_comb', 'turbina', 'eje_motor', 'tobera', 'gondola', 'nucleo'];
export const CENTRO = [0, 0, 0], TAM = 2.4, ALEJA = 1.25, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = ZS + 0.4, ESCALA = 0.2;
export const ESCENARIO = 'aeropuerto', CAJA = {x0: -8, x1: 8, z0: -4, z1: 3, suelo: ZS * 0.2};

// prisma de 8 vertices (cara de abajo a0..a3, cara de arriba b0..b3): alas, estabilizadores, pilon
function prisma(v) {
  const caras = [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], pos = [];
  for (const [a, b, c, d] of caras) pos.push(...v[a], ...v[c], ...v[b], ...v[a], ...v[d], ...v[c]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); return g;
}
// ala (o estabilizador) entre dos perfiles: [x del borde de ataque, cuerda, y, z, grosor] en la raiz y en la punta
function ala([xa, ca, ya, za, ga], [xb, cb, yb, zb, gb]) {
  return prisma([[xa, ya, za - ga / 2], [xa + ca, ya, za - ga / 4], [xb + cb, yb, zb - gb / 4], [xb, yb, zb - gb / 2],
                 [xa, ya, za + ga / 2], [xa + ca, ya, za + ga / 4], [xb + cb, yb, zb + gb / 4], [xb, yb, zb + gb / 2]]);
}

function avion(B) {     // avion de pasajeros generico de un pasillo, sin marcas; el motor es el de la izquierda (y = 0)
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
  for (const [x, y, n] of [[-18.5, YC, 2], [2.2, YC - 2.6, 2]]) {
    P.push(B.cil(`pata${x}`, 0.12, ZC - R - ZS, [x, y, (ZC - R + ZS) / 2 + 0.3], [0, 0, 0], PA));
    for (let j = 0; j < n; j++) P.push(B.cil(`rueda${x}_${j}`, 0.55, 0.4, [x, y + (j - 0.5) * 0.7, ZS + 0.55], [GX, 0, 0], RU));
  }
  // luces: roja en la punta (lado izquierdo), destello blanco y baliza roja en el lomo
  const roja = B.esfera('luz_pos', 0.14, [7.6, YC - 24.9, ZC - 2.2 + 24.6 * 0.09 + 0.1], B.mat('luz_roja', [1, 0.1, 0.05], 0, 0.3, [1, 0.12, 0.05], 2.5), 12);
  const flash = B.esfera('luz_flash', 0.16, [8.4, YC - 24.9, ZC - 2.2 + 24.6 * 0.09 + 0.1], B.mat('luz_flash_m', [1, 1, 1], 0, 0.3, [1, 1, 1], 2.5), 12);
  const baliza = B.esfera('baliza', 0.2, [2, YC, ZC + R + 0.1], B.mat('baliza_m', [1, 0.1, 0.05], 0, 0.3, [1, 0.1, 0.04], 2.5), 12);
  P.push(roja, flash, baliza);
  P.forEach(o => { o.userData.op0 = o.material.opacity; });
  return {
    fundir(op) { P.forEach(o => { const m = o.material; m.opacity = op * o.userData.op0; m.transparent = true; m.depthWrite = m.opacity > 0.99; o.visible = m.opacity > 0.01; }); },
    luces(t) { flash.scale.setScalar(Math.sin(t * 6.3) > 0.85 ? 1 : 0.01); baliza.scale.setScalar(Math.sin(t * 4.2) > 0.3 ? 1 : 0.3); },
  };
}

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const A = avion(B);
  B.carcasa(B.tubo('gondola', 1.45, 1.36, 4.2, [-0.9, 0, 0], M.aluminio, [0, GX, 0]), 'metal');
  B.anillo('labio', 1.4, 0.07, [-3.0, 0, 0], B.mat('labio_m', [0.9, 0.92, 0.95], 1, 0.2), [0, GX, 0]);
  B.carcasa(B.tubo('nucleo', 0.82, 0.76, 4.4, [0.8, 0, 0], M.acero_o, [0, GX, 0]), 'metal');
  const rotor = B.vacio('rotor', [0, 0, 0]);
  hijo(rotor, B.cil('eje_motor', 0.1, 6.2, [0.4, 0, 0], [0, GX, 0], B.mat('eje_m', [0.95, 0.95, 0.92], 1, 0.2)));
  const FAN = B.mat('fan_m', [0.3, 0.7, 1], 1, 0.22);
  const fan = hijo(rotor, B.helice('ventilador', 18, 0.32, 1.33, 0.42, 0.03, 0.75, FAN, 'X', 1.3)); fan.position.set(-2.6, 0, 0);
  const nariz = hijo(rotor, B.cono('nariz', 0.34, 0.02, 0.6, [-2.95, 0, 0], [0, -GX, 0], B.mat('nariz_m', [0.08, 0.09, 0.11], 0.8, 0.3)));
  // espiral blanca pintada en la nariz: asi se ve si el motor gira (como en los de verdad)
  const esp = []; for (let i = 0; i <= 30; i++) { const u = i / 30, a = u * 1.6 * Math.PI; esp.push([-3.25 + 0.58 * u, 0.33 * u * Math.cos(a) * 1.02, 0.33 * u * Math.sin(a) * 1.02]); }
  hijo(rotor, B.curva('espiral', esp, 0.018, M.blanco));
  const etapas = [];
  for (let k = 0; k < 6; k++) {
    const r = 0.72 + (0.5 - 0.72) * k / 5, c = B.mat(`comp_m${k}`, [0.15 + 0.12 * k, 0.75, 0.25 - 0.02 * k], 0.8, 0.3);
    const e = hijo(rotor, B.helice(k === 0 ? 'compresor' : `compresor${k}`, 22, 0.28, r, 0.16, 0.02, 0.9, c)); e.position.set(-1.6 + k * 0.28, 0, 0); etapas.push(e);
    if (k < 5) B.helice(`estator${k}`, 26, 0.3 + 0.0, r + 0.05, 0.1, 0.015, -0.7, B.mat(`estator_m${k}`, [0.55, 0.6, 0.62], 0.8, 0.4)).position.set(-1.46 + k * 0.28, 0, 0);
  }
  hijo(rotor, B.cono('tambor', 0.27, 0.36, 1.6, [-0.85, 0, 0], [0, GX, 0], M.acero_o));
  const TURB = [];
  for (let k = 0; k < 3; k++) {
    const m = B.mat(`turb_m${k}`, [0.8, 0.12 + 0.12 * k, 0.04], 0.7, 0.3, [1, 0.15, 0.02], 0.3);
    const tu = hijo(rotor, B.helice(k === 0 ? 'turbina' : `turbina${k}`, 26, 0.36, 0.72, 0.18, 0.025, 0.65, m, 'X', 1, k)); tu.position.set(1.55 + k * 0.32, 0, 0); TURB.push(tu);
  }
  // camara de combustion: anillo naranja con 10 quemadores, inyectores dorados y llamas que tiemblan
  const cc = B.tubo('camara_comb', 0.66, 0.42, 0.9, [0.75, 0, 0], B.mat('cc_m', [0.6, 0.12, 0.01], 0.3, 0.5, [1, 0.15, 0], 0.3, 0, 0.3), [0, GX, 0]);   // translucida: se ven las llamas
  const llamas = [], nucleos = [], ORO = B.mat('inyector', [0.9, 0.7, 0.2], 1, 0.25);
  const FUEGO2 = B.mat('fuego_az', [0.01, 0.04, 0.2], 0, 0.4, [0.1, 0.3, 1], 1.2), FUEGO = B.mat('fuego_n', [0.2, 0.02, 0], 0, 0.5, [1, 0.1, 0], 1.3);
  for (let k = 0; k < 10; k++) {
    const a = 2 * Math.PI * k / 10, y = 0.55 * Math.cos(a), z = 0.55 * Math.sin(a);
    llamas.push(B.cono(`llama${k}`, 0.07, 0.01, 0.5, [0.85, y, z], [0, GX, 0], FUEGO));
    nucleos.push(B.cono(`llama_az${k}`, 0.035, 0.005, 0.22, [0.55, y, z], [0, GX, 0], FUEGO2));
    B.cil(`inyector${k}`, 0.025, 0.18, [0.33, y, z], [0, GX, 0], ORO);
  }
  const to = B.carcasa(B.cono('tobera', 0.8, 0.5, 0.9, [3.3, 0, 0], [0, GX, 0], M.acero_o), 'metal');
  B.carcasa(B.tubo('tobera_ext', 0.84, 0.78, 0.2, [2.9, 0, 0], M.acero_o, [0, GX, 0]), 'metal');
  const cola = B.cono('cola', 0.34, 0.05, 0.9, [3.2, 0, 0], [0, GX, 0], B.mat('cola_m', [0.55, 0.25, 0.75], 0.8, 0.3));
  // aire: el que rodea el nucleo (azul claro), el del nucleo (azul) y el chorro caliente; repartidos alrededor del eje
  const anillo = (n, f) => Array.from({length: n}, (_, j) => { const a = 2 * Math.PI * (j + 0.5) / n; return f(Math.cos(a), Math.sin(a), j); });
  const AIRE_F = B.mat('aire_f', [0.02, 0.15, 0.3], 0, 0.4, [0.15, 0.6, 1], 1.0), AIRE = B.mat('aire_n', [0.0, 0.03, 0.25], 0, 0.4, [0.05, 0.2, 1], 1.2), GAS = B.mat('gas_n', [0.2, 0.03, 0], 0, 0.4, [1, 0.15, 0], 1.3);
  const fuera = anillo(6, (c, s, j) => B.flujo(`aire_f${j}`, [[-4.6, 1.15 * c, 1.15 * s], [-2.3, 1.08 * c, 1.08 * s], [1.2, 1.0 * c, 1.0 * s], [3.4, 1.25 * c, 1.25 * s]], 7, AIRE_F, 0.035));
  const dentro = anillo(4, (c, s, j) => B.flujo(`aire_d${j}`, [[-4.6, 0.5 * c, 0.5 * s], [-1.7, 0.55 * c, 0.55 * s], [0.4, 0.45 * c, 0.45 * s]], 5, AIRE, 0.035));
  const chorro = anillo(6, (c, s, j) => B.flujo(`chorro${j}`, [[1.2, 0.5 * c, 0.5 * s], [2.6, 0.5 * c, 0.5 * s], [5.4, 0.35 * c, 0.35 * s]], 6, GAS, 0.06));
  // penacho de gas caliente detras de la tobera y brillo de la turbina
  const PEN = B.mat('penacho', [1, 0.35, 0.08], 0, 0.5, [1, 0.3, 0.05], 1.0, 0, 0.35);
  const penacho = B.cono('penacho', 0.45, 0.08, 2.6, [4.9, 0, 0], [0, GX, 0], PEN);
  const brillo = B.anillo('brillo_turb', 0.55, 0.12, [1.9, 0, 0], B.mat('brillo_m', [1, 0.2, 0.02], 0, 0.5, [1, 0.2, 0.02], 1.2, 0, 0.5), [0, GX, 0]);
  // chispas que salen del quemador y se apagan en la turbina
  const CH = B.mat('chispa', [1, 0.6, 0.15], 0, 0.3, [1, 0.55, 0.1], 1.3);
  const chispas = anillo(5, (c, s, j) => B.flujo(`chispa${j}`, [[0.6, 0.52 * c, 0.52 * s], [1.3, 0.5 * c, 0.5 * s], [2.2, 0.45 * c, 0.45 * s]], 4, CH, 0.02));
  const separa = [[fan, [-1.6, 0, 0]], [nariz, [-2.1, 0, 0]], [cc, [0, -1.4, 0]], [to, [1.5, 0, 0]], [cola, [1.8, 0, 0]], ...etapas.map((e, k) => [e, [-0.9 + k * 0.08, 0, 0]])];
  const vel = (a, p) => ({arranca: 9 * suave(p), general: 5, lejos: 5, despiece: 1.5}[a] ?? 7);
  let giro = null;
  return {
    grupo: B.raiz, piezas: B.n, separa,
    animar(a, p, t, k, guion) {
      giro ??= integrar(guion, vel);
      rotor.rotation.set(giro(k, p), 0, 0);
      A.fundir(['general', 'lejos'].includes(a) ? (k ? suave(p / 0.25) : 1) : a === 'por_dentro' ? Math.max(0, 1 - p / 0.35) ** 1.5 : 0);
      A.luces(t);
      const enc = !['general', 'lejos', 'despiece', 'arranca'].includes(a) ? 1 : a === 'arranca' ? suave((p - 0.5) / 0.25) : 0;
      llamas.forEach((l, j) => { const s = enc ? (0.8 + 0.3 * Math.sin(t * 23 + j * 1.7) + 0.15 * Math.sin(t * 41 + j)) * enc : 0.01; l.scale.set(s, s, s); });
      nucleos.forEach((l, j) => l.scale.setScalar(enc ? (0.9 + 0.2 * Math.sin(t * 31 + j * 2.3)) * enc : 0.01));
      TURB.forEach((tu, j) => { tu.material.emissiveIntensity = 0.15 + 0.6 * enc * (0.85 + 0.15 * Math.sin(t * 9 + j)); });
      brillo.visible = penacho.visible = enc > 0.02;
      brillo.material.opacity = 0.45 * enc;
      penacho.material.opacity = 0.3 * enc * (0.85 + 0.15 * Math.sin(t * 17));
      penacho.scale.set(1, 1, 0.9 + 0.12 * Math.sin(t * 13));
      const ver = ['funciona', 'compresor', 'combustion', 'turbina', 'ventilador', 'por_dentro', 'de_cerca', 'gira', 'arranca'].includes(a);
      fuera.forEach(f => f.mover(t, 0.35, ver));
      dentro.forEach(f => f.mover(t, 0.45, ver));
      chorro.forEach(f => f.mover(t, 0.7, ver && enc > 0.5));
      chispas.forEach(f => f.mover(t, 0.9, enc > 0.5 && a !== 'ventilador'));
    },
    plano(a, p, q) {
      if (a === 'general') return [lerp(V(-21, -21, 3.6), V(-19, -19, 3.2), q), V(2, 4, 0.8), 34];
      if (a === 'lejos') return [lerp(V(-24, -26, 4.5), V(-36, -40, 8), q), V(4, 5, 0.5), 32];
      if (a === 'por_dentro' || a === 'funciona') {
        const d = {por_dentro: [-4.5, -7.5, 2.0], funciona: [-2.5, -8.0, 1.6]}[a];
        return [lerp(V(...d), V(...d).multiplyScalar(0.92), q), V(0.2, 0, 0), 32];
      }
      if (a === 'ventilador') return [lerp(V(-7.5, -2.2, 0.6), V(-6.2, -1.8, 0.4), q), V(-2.6, 0, 0), 40];
      if (a === 'compresor') return [lerp(V(-1.6, -3.4, 0.9), V(-1.0, -3.0, 0.7), q), V(-1.0, 0, 0), 40];
      if (a === 'combustion') return [lerp(V(0.4, -3.2, 1.0), V(0.7, -2.7, 0.8), q), V(0.8, 0, 0), 40];
      if (a === 'turbina') return [lerp(V(2.6, -3.2, 1.0), V(2.3, -2.8, 0.8), q), V(1.9, 0, 0), 40];
      if (a === 'de_cerca') return [lerp(V(-1.2, -1.9, 0.5), V(-1.1, -1.6, 0.4), q), V(-1.2, 0, 0.3), 45];
      if (a === 'despiece') return [lerp(V(-3.0, -10, 3.0), V(-3.4, -11.5, 3.4), q), V(0, 0, 0), 32];
      return null;
    },
  };
}
